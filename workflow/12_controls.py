#!/usr/bin/env python3
"""Moldes sintéticos para validar el panel antes de tocar una muestra clínica.

Cada crRNA del panel necesita un molde que dé señal (positivo) y, donde la
decisión clínica depende de distinguir dos cosas parecidas, otro que no la dé
(negativo). Sin ellos no hay forma de saber si un resultado negativo en el
piloto significa que la diana no está o que el ensayo no funciona.

Qué construye, y por qué cada cosa:

  POSITIVOS, uno por crRNA. Molde de DNA de doble hebra con un promotor T7
  propio, para transcribir in vitro y obtener el RNA que entra en la RT-RPA
  como si fuera la muestra. Se hace de RNA y no de DNA a propósito: un control
  de DNA entraría después de la retrotranscripción y dejaría sin validar
  justamente el primer paso del ensayo.

  NEGATIVO DE ALELO, para el crRNA discriminante. El mismo molde con la otra
  base en el sitio discriminante. Es el único control que demuestra que el
  crRNA distingue el ribotipo y no simplemente detecta tcdC.

  NEGATIVO DE ESPECIE, para tcdB. La región homóloga de Paeniclostridium
  sordellii, que es donde el módulo 08 encontró el riesgo. Como el crRNA de
  tcdB no separa las dos especies por sí solo (D18) y RPA tolera desajustes
  (Higgins et al. 2019, doi:10.1093/bioinformatics/bty701), que los partidores
  no amplifiquen ahí es una suposición que hay que comprobar en el banco, no
  dar por buena.

Y verifica, sobre los moldes ya construidos:

  1. Las huellas de los dos partidores están completas.
  2. El sitio del crRNA está presente y dentro del amplicón.
  3. El spacer es el complemento reverso del transcrito, no del molde. Es el
     error más costoso posible, porque invalida el diseño entero sin dar
     ninguna señal, y aquí se comprueba sobre el producto final y no sobre una
     coordenada.
  4. Ningún par de partidores amplifica un molde que no es el suyo. Si dos
     controles se amplifican cruzadamente, una contaminación entre tubos pasa
     por señal legítima.
"""
import csv
import sys
from pathlib import Path

from common import (die, find_assemblies, load_config, log,
                    read_fasta, revcomp, stage_dir,
                    write_fasta)

# Promotor T7 para la transcripción in vitro del molde. Es el mismo que llevan
# los partidores forward: en el molde sirve para fabricar el RNA control, y en
# el partidor para la transcripción dentro del ensayo. Son usos distintos del
# mismo elemento, no una duplicación.
FLANCO = 25   # nt de secuencia genómica real a cada lado del amplicón


def gc(s):
    s = s.upper()
    return (s.count("G") + s.count("C")) / len(s) if s else 0.0


def molde(ref, ini, fin, t7):
    """Construye el molde: T7 + flanco + amplicón + flanco.

    El flanco es secuencia genómica real, no relleno arbitrario. La recombinasa
    de RPA invade el dúplex para colocar el partidor, de modo que un partidor
    que empieza en el extremo exacto del molde tiene menos sitio donde hacerlo.
    """
    a = max(0, ini - 1 - FLANCO)
    b = min(len(ref), fin + FLANCO)
    cuerpo = ref[a:b]
    return t7 + cuerpo, a + 1, b


def transcrito(mol, t7):
    """Lo que el T7 produce: todo lo que sigue al promotor, en sentido."""
    i = mol.find(t7)
    return mol[i + len(t7):] if i >= 0 else ""


def verifica(nombre, mol, t7, fw, rv, spacer, sitio):
    """Las cuatro comprobaciones. Devuelve la lista de fallos."""
    fallos = []
    tr = transcrito(mol, t7)
    if not tr:
        fallos.append("el molde no lleva el promotor T7")
        return fallos

    # 1. huellas de los partidores. Un diseño puede llevar varias variantes de
    # un partidor, porque la población tiene varias; el molde se construye de
    # una cepa, que lleva una de ellas. Basta por tanto con que **alguna**
    # variante esté completa en el molde: exigir la primera descartaría un
    # diseño correcto solo porque el genoma de referencia lleva la segunda
    # (D38).
    for etiq, ps in (("fw", fw), ("rv", rv)):
        variantes = ps if isinstance(ps, (list, tuple)) else [ps]
        if etiq == "fw":
            ok = any(p in mol or p in tr for p in variantes)
        else:
            # el reverse se une a la otra hebra: su secuencia aparece
            # complementada e invertida en el molde que escribimos
            ok = any(revcomp(p) in tr or p in tr for p in variantes)
        if not ok:
            fallos.append(
                f"la huella del partidor {etiq} no está completa"
                + (f" en ninguna de sus {len(variantes)} variantes"
                   if len(variantes) > 1 else ""))

    # 2. el sitio del crRNA está, y está en el transcrito
    if sitio not in tr:
        fallos.append("el sitio del crRNA no está en el transcrito")

    # 3. el spacer complementa al transcrito, que es lo que ve la enzima
    if revcomp(spacer) not in tr:
        if spacer in tr:
            fallos.append("INVERTIDO: el spacer es igual al transcrito, "
                          "no su complemento reverso")
        else:
            fallos.append("el spacer no complementa al transcrito")
    return fallos


def cruzado(moldes, partidores):
    """Busca amplificación cruzada: partidores de un blanco sobre otro molde.

    Un par de partidores amplifica un molde si ambos encuentran sitio en él.
    Si eso ocurre entre dos controles, una contaminación entre tubos produce
    señal que parece legítima.
    """
    def mismo_blanco(a, b):
        """Los alelos de un mismo blanco comparten amplicón a propósito: el
        negativo de alelo existe justamente para amplificar igual y dar otra
        lectura en la detección."""
        raiz = lambda x: x.split("_")[0] if "_" in x else x
        return raiz(a) == raiz(b) or a in b or b in a

    avisos = []
    for gen_p, (fw, rv) in partidores.items():
        for gen_m, mol in moldes.items():
            if gen_m == gen_p or mismo_blanco(gen_p, gen_m):
                continue
            if (fw in mol) and (revcomp(rv) in mol or rv in mol):
                avisos.append((gen_p, gen_m))
    return avisos


def main():
    cfg = load_config()
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "12_controls")
    t7 = cfg["oligos"]["t7_promoter"].upper()
    ref_acc = cfg["align"]["reference"]

    filas = []
    moldes = {}
    partidores = {}

    # --- positivos de los crRNA del panel de toxinas ---
    f_sel = data / "09_report" / "sintesis.tsv"
    if not f_sel.exists():
        die("falta data/09_report/sintesis.tsv: ejecuta antes 09_report.py")
    ol = list(csv.DictReader(open(data / "07_oligos" / "oligos.tsv"),
                             delimiter="\t"))
    elegidos = {}
    # el panel elegido está en sintesis.tsv por nombre de gen
    genes_panel = sorted({r["gen"] for r in
                          csv.DictReader(open(f_sel), delimiter="\t")})
    for gen in genes_panel:
        cand = [r for r in ol if r["gene"] == gen and r["veredicto_ok"] == "si"] \
            if ol and "veredicto_ok" in ol[0] else [r for r in ol if r["gene"] == gen]
        if not cand:
            continue
        # el elegido por el módulo 09: el de mayor cobertura y margen
        esp = next((r for r in csv.DictReader(open(f_sel), delimiter="\t")
                    if r["gen"] == gen and r["tipo"] == "crRNA"), None)
        if not esp:
            continue
        # identificar el rango por el spacer que aparece en el crRNA elegido
        crrna = esp["secuencia"].upper().replace("U", "T")
        fila = next((r for r in cand if r["spacer_dna"].upper() in crrna), None)
        if not fila:
            log(f"{gen}: no se pudo emparejar el crRNA elegido con su diseño")
            continue
        elegidos[gen] = fila

    # Segundo canal: tiene su propio amplicón y sus propios partidores, así que
    # necesita su propio molde. Sin él, el piloto no puede comprobar ese canal, y
    # un canal del panel sin control positivo es un canal que no se valida (D50).
    base_de = {g: g for g in elegidos}
    for r in csv.DictReader(open(f_sel), delimiter="\t"):
        if r["tipo"] != "crRNA_canal2":
            continue
        gen = r["gen"]
        crrna = r["secuencia"].upper().replace("U", "T")
        fila = next((x for x in ol if x["gene"] == gen
                     and x["spacer_dna"].upper() in crrna), None)
        if fila:
            clave = f"{gen}_b"
            elegidos[clave] = fila
            base_de[clave] = gen
            log(f"{clave}: molde del segundo canal, amplicón "
                f"{fila['amplicon_ref_inicio']}-{fila['amplicon_ref_fin']}")

    seqs_gen = {}
    for gen, r in elegidos.items():
        f = data / "03_cds" / f"{base_de.get(gen, gen)}.fasta"
        s = {n.split("|")[0]: v for n, v in read_fasta(f).items()}
        ref = s.get(ref_acc)
        if not ref:
            ref = next(iter(s.values()))
        ref = ref.upper()
        seqs_gen[gen] = ref
        ini, fin = int(r["amplicon_ref_inicio"]), int(r["amplicon_ref_fin"])
        mol, a, b = molde(ref, ini, fin, t7)
        fw = r["primer_fw_T7"].upper().replace(t7, "")
        fws = [x.replace(t7, "")
               for x in r["primer_fw_T7"].upper().split() if x]
        rvs = [x for x in r["primer_rv"].upper().split() if x]
        fw, rv = fws[0], rvs[0]
        spacer = r["spacer_dna"].upper()
        sitio = revcomp(spacer)
        fallos = verifica(gen, mol, t7, fws, rvs, spacer, sitio)
        moldes[gen] = mol
        partidores[gen] = (fw, rv)
        filas.append({
            "nombre": f"POS_{gen}", "tipo": "positivo", "para": gen,
            "largo": len(mol), "gc": f"{gc(mol):.3f}",
            "region_ref": f"{a}-{b}", "transcrito_largo": len(mol) - len(t7),
            "secuencia": mol,
            "fallos": "; ".join(fallos) if fallos else "",
            "veredicto": "ok" if not fallos else "FALLA"})

    # --- positivo y negativo de alelo para el crRNA discriminante ---
    f_d = data / "10_discriminant" / "discriminant.tsv"
    if f_d.exists():
        d = list(csv.DictReader(open(f_d), delimiter="\t"))
        if d:
            r = d[0]
            ref = seqs_gen.get("tcdC")
            if ref is None:
                s = {n.split("|")[0]: v for n, v in
                     read_fasta(data / "03_cds" / "tcdC.fasta").items()}
                ref = (s.get(ref_acc) or next(iter(s.values()))).upper()
            ini, fin = int(r["amplicon_ini"]), int(r["amplicon_fin"])
            sitio_pos = int(r["sitio"])
            spacer = r["spacer_con_desajuste"].upper()
            natural = r["spacer_natural"].upper()
            fw = r["primer_fw"].upper().split()[0]
            rv = r["primer_rv"].upper().split()[0]
            mol, a, b = molde(ref, ini, fin, t7)
            sitio = revcomp(natural)
            fallos = verifica("RT027", mol, t7, fw, rv, natural, sitio)
            moldes["tcdC_RT027"] = mol
            partidores["tcdC_RT027"] = (fw, rv)
            filas.append({
                "nombre": "POS_tcdC_RT027", "tipo": "positivo_alelo_RT027",
                "para": "tcdC_RT027", "largo": len(mol), "gc": f"{gc(mol):.3f}",
                "region_ref": f"{a}-{b}", "transcrito_largo": len(mol) - len(t7),
                "secuencia": mol,
                "fallos": "; ".join(fallos) if fallos else "",
                "veredicto": "ok" if not fallos else "FALLA"})
            # el mismo molde con la otra base: es el control que demuestra
            # que el crRNA discrimina el ribotipo y no solo detecta tcdC
            off = sitio_pos - 1 - (a - 1)
            mol_neg = list(mol)
            idx = len(t7) + off
            if 0 <= idx < len(mol_neg) and mol_neg[idx] == r["base_grupo"].upper():
                mol_neg[idx] = r["base_resto"].upper()
                mol_neg = "".join(mol_neg)
                # Debe diferir del positivo en exactamente una base. El zip va
                # con strict: si los dos moldes no midieran lo mismo, el
                # recuento se quedaría corto en silencio y un control negativo
                # mal construido pasaría la comprobación (D49).
                difs = sum(1 for x, y in zip(mol, mol_neg, strict=True)
                           if x != y)
                nota = "" if difs == 1 else f"difiere en {difs} bases, no en 1"
                filas.append({
                    "nombre": "NEG_tcdC_noRT027", "tipo": "negativo_alelo",
                    "para": "tcdC_RT027", "largo": len(mol_neg),
                    "gc": f"{gc(mol_neg):.3f}", "region_ref": f"{a}-{b}",
                    "transcrito_largo": len(mol_neg) - len(t7),
                    "secuencia": mol_neg, "fallos": nota,
                    "veredicto": "ok" if not nota else "FALLA"})
                moldes["tcdC_noRT027"] = mol_neg
            else:
                log("no se pudo situar el sitio discriminante en el molde")

    # --- negativo de especie para tcdB ---
    f_ex = data / "08_specificity" / "exclusion.fasta"
    if f_ex.exists() and "tcdB" in elegidos:
        r = elegidos["tcdB"]
        spacer = r["spacer_dna"].upper()
        sitio = revcomp(spacer)
        # La región homóloga se localiza con BLAST, no por k-meros: los
        # desajustes del spacer están repartidos, de modo que un k-mero largo
        # puede no coincidir en ninguna posición aunque la región sea homóloga.
        import subprocess
        import tempfile
        ini_a, fin_a = int(r["amplicon_ref_inicio"]), int(r["amplicon_ref_fin"])
        amp = seqs_gen["tcdB"][ini_a - 1:fin_a]
        objetivo = None
        with tempfile.NamedTemporaryFile("w", suffix=".fasta",
                                         delete=False) as fh:
            fh.write(f">amplicon_tcdB\n{amp}\n")
            q = fh.name
        try:
            pr = subprocess.run(
                ["blastn", "-query", q, "-db",
                 str(data / "08_specificity" / "exclusion"),
                 "-outfmt", "6 sseqid pident length sstart send",
                 "-evalue", "10", "-max_target_seqs", "5"],
                capture_output=True, text=True, timeout=600)
            for linea in pr.stdout.splitlines():
                c = linea.split("\t")
                if len(c) < 5:
                    continue
                sid, pid = c[0], float(c[1])
                a_, b_ = sorted((int(c[3]), int(c[4])))
                objetivo = (sid, a_, b_, pid)
                break
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            log(f"no se pudo correr blastn para el negativo de especie: {e}")
        if objetivo:
            sid, a_, b_, pid = objetivo
            sub = read_fasta(f_ex)
            clave = next((k for k in sub if k.startswith(sid)), None)
            trozo = sub[clave].upper()[max(0, a_ - 1 - 100):b_ + 100] if clave else ""
            if trozo:
                mol = t7 + trozo
                fw, rv = partidores["tcdB"]
                amplifica = (fw in mol) and (revcomp(rv) in mol or rv in mol)
                reconoce = revcomp(spacer) in mol or spacer in mol
                notas = []
                if amplifica:
                    notas.append("los partidores de tcdB amplifican este molde")
                if reconoce:
                    notas.append("el crRNA de tcdB reconoce este molde")
                filas.append({
                    "nombre": "NEG_tcdB_sordellii", "tipo": "negativo_especie",
                    "para": "tcdB", "largo": len(mol), "gc": f"{gc(mol):.3f}",
                    "region_ref": f"{sid}:{a_}-{b_} ({pid:.1f}% id)",
                    "transcrito_largo": len(mol) - len(t7), "secuencia": mol,
                    "fallos": "; ".join(notas),
                    "veredicto": "revisar" if notas else "ok"})
                log(f"negativo de especie: {sid}, {pid:.1f}% de identidad "
                    f"con el amplicón de tcdB")
        else:
            log("no se encontró región homóloga en la base de exclusión")

    # --- positivo del control interno de 16S ---
    f_c = data / "11_control" / "control_16S.tsv"
    if f_c.exists():
        c = [x for x in csv.DictReader(open(f_c), delimiter="\t")
             if x.get("primer_fw")]
        if c:
            mejor = max(c, key=lambda x: int(x["genomas_completos"].split("/")[0]))
            # la copia de 16S se re-extrae del genoma de referencia con el
            # mismo criterio del módulo 11
            # El genoma de referencia del proyecto no tiene 16S anotado: es
            # uno de los 13 de los 329 en esa situación. Para este molde sirve
            # cualquier aislado que lleve una copia con el blanco, porque lo
            # que se sintetiza es la ventana conservada, no el genoma.
            # El genoma de referencia del proyecto no tiene 16S anotado: es
            # uno de los 13 de los 329 en esa situación. Para este molde sirve
            # cualquier aislado que lleve una copia con el blanco, porque lo
            # que se sintetiza es la ventana conservada, no el genoma.
            # Se reutiliza la extracción del módulo 11 en lugar de repetirla:
            # parse_gff no conserva el producto de los rRNA.
            import importlib.util as _ilu
            _sp = _ilu.spec_from_file_location(
                "m11", Path(__file__).resolve().parent / "11_control.py")
            _m11 = _ilu.module_from_spec(_sp)
            _sp.loader.exec_module(_m11)
            blanco = mejor["secuencia_blanco"].upper()
            copia = None
            for asm in find_assemblies(data / "01_download").values():
                try:
                    cs = _m11.copias_16s(asm.gff, read_fasta(asm.fna))
                except Exception:
                    continue
                hit = next((x for x in cs if blanco in x), None)
                if hit:
                    copia = hit
                    log(f"molde de 16S tomado de {asm.accession}, que sí lo "
                        f"tiene anotado")
                    break
            if copia:
                ini, fin = int(mejor["amplicon_ini"]), int(mejor["amplicon_fin"])
                mol, a, b = molde(copia, ini, fin, t7)
                fw = mejor["primer_fw"].upper().split()[0]
                rv = mejor["primer_rv"].upper().split()[0]
                spacer = mejor["spacer"].upper().replace("U", "T")
                sitio = mejor["secuencia_blanco"].upper()
                fallos = verifica("control_16S", mol, t7, fw, rv, spacer, sitio)
                moldes["control_16S"] = mol
                partidores["control_16S"] = (fw, rv)
                filas.append({
                    "nombre": "POS_control_16S", "tipo": "positivo_control",
                    "para": "control_16S", "largo": len(mol),
                    "gc": f"{gc(mol):.3f}", "region_ref": f"16S:{a}-{b}",
                    "transcrito_largo": len(mol) - len(t7), "secuencia": mol,
                    "fallos": "; ".join(fallos) if fallos else "",
                    "veredicto": "ok" if not fallos else "FALLA"})
            else:
                log("no se pudo re-extraer la copia de 16S de la referencia")

    if not filas:
        die("no se construyó ningún molde")

    # --- ortogonalidad entre moldes ---
    avisos = cruzado(moldes, partidores)

    f_out = out / "controles.tsv"
    campos = ["nombre", "tipo", "para", "largo", "gc", "region_ref",
              "transcrito_largo", "fallos", "veredicto", "secuencia"]
    with open(f_out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter="\t")
        w.writeheader()
        for f in filas:
            w.writerow({k: f.get(k, "") for k in campos})
    write_fasta(out / "controles.fasta",
                {f["nombre"]: f["secuencia"] for f in filas})

    print()
    print(f"{'molde':<22} {'tipo':<22} {'largo':>6} {'GC':>6}  veredicto")
    for f in filas:
        print(f"  {f['nombre']:<20} {f['tipo']:<22} {f['largo']:>6} "
              f"{float(f['gc'])*100:>5.1f}%  {f['veredicto']}")
        if f["fallos"]:
            print(f"      {f['fallos']}")
    print()
    if avisos:
        print("AMPLIFICACIÓN CRUZADA entre moldes:")
        for a, b in avisos:
            print(f"  los partidores de {a} amplifican el molde de {b}")
    else:
        print("ortogonalidad: ningún par de partidores amplifica un molde ajeno")
    malos = [f for f in filas if f["veredicto"] == "FALLA"]
    print(f"\n{len(filas)} moldes, {len(malos)} con fallos")
    print(f"escrito en {f_out}")
    if malos:
        sys.exit(1)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
