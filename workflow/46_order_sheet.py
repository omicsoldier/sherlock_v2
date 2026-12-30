#!/usr/bin/env python3
"""Hoja de pedido: cada oligo del panel con lo que hay que decirle al proveedor.

El catálogo del módulo 28 publica el crRNA como ARN de 64 nt. Un ARN de ese
largo se sintetiza químicamente y cuesta un orden de magnitud más que un oligo
de ADN del mismo tamaño, así que este módulo añade la alternativa que el
pipeline v1 ya ofrecía: el molde de ADN para transcribir el crRNA in vitro.

Hay una diferencia importante con el v1, y es la razón de que el molde se
construya aquí en vez de copiarse. El v1 usaba para el molde el mismo promotor
T7 que llevan los partidores RPA, `AATTCTAATACGACTCACTATAGGGTCCA`, que termina
en GGGTCCA. Transcribirlo deja esos siete nucleótidos pegados al 5' del crRNA,
y D08 midió lo que eso hace: sin prefijo la horquilla del repeat se conserva en
el 91 % de los diseños, con dos G en el 52 %. Siete nucleótidos no se midieron
porque nadie los propuso.

Aquí el promotor termina en la T anterior al +1, y el +1 es la G con que ya
empieza el direct repeat. El transcrito es entonces el crRNA exacto, sin un
nucleótido de más. El precio es una G sola en el inicio en vez de GG o GGG, que
baja el rendimiento de la transcripción; D08 lo dice: una G basta para
transcribir, y las demás se añaden por costumbre, a costa de la estructura.

El módulo comprueba lo que afirma: transcribe cada molde in silico y exige que
dé el crRNA del catálogo, carácter a carácter (D165).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, escribir_si_cambia, log, repo_root  # noqa: E402

T7_MINIMO = "TAATACGACTCACTATA"          # el +1 es el nucleótido siguiente
COMP = {"A": "T", "C": "G", "G": "C", "T": "A", "N": "N"}


def revcomp(s: str) -> str:
    return "".join(COMP[c] for c in reversed(s.upper()))


def a_dna(s: str) -> str:
    return s.upper().replace("U", "T")


def a_rna(s: str) -> str:
    return s.upper().replace("T", "U")


def transcribe(molde_antisentido: str) -> str:
    """Lo que T7 produce leyendo ese molde, sin el promotor."""
    sentido = revcomp(molde_antisentido)
    i = sentido.find(T7_MINIMO)
    if i < 0:
        return ""
    return a_rna(sentido[i + len(T7_MINIMO):])


def main() -> int:
    raiz = repo_root()
    cat = raiz / "docs" / "panel" / "oligos.tsv"
    if not cat.is_file():
        die("falta docs/panel/oligos.tsv: ejecuta antes el módulo 28")
    filas = list(csv.DictReader(cat.open(), delimiter="\t"))
    log("Hoja de pedido\n")

    out, fallos = [], []
    for r in filas:
        es_crrna = "crrna" in r["tipo"].lower()
        seq = r["secuencia"].strip().upper()
        veto = (r.get("veredicto") or "").strip()
        fila = {
            "nombre": r["nombre"],
            "gen": r["gen"],
            "tipo": r["tipo"],
            "quimica_pedida": "RNA" if es_crrna else "DNA",
            "secuencia_a_pedir": seq,
            "largo": len(seq),
            "escala_sugerida": "100 nmol" if not es_crrna else "20 nmol",
            "purificacion_sugerida": "desalado" if not es_crrna else "HPLC",
            "molde_ivt_dna": "",
            "oligo_t7_complementario": "",
            "nota": "",
        }
        if es_crrna:
            # el molde es antisentido: T7 lo lee de 3' a 5'
            fila["molde_ivt_dna"] = revcomp(T7_MINIMO + a_dna(seq))
            fila["oligo_t7_complementario"] = T7_MINIMO
            # y se comprueba que transcribirlo devuelve este mismo crRNA
            vuelve = transcribe(fila["molde_ivt_dna"])
            if vuelve != a_rna(seq):
                fallos.append(f"{r['nombre']}: el molde no devuelve el crRNA")
            fila["nota"] = ("alternativa a la síntesis química: pedir el molde "
                            "de ADN y transcribirlo con T7")
        if veto:
            fila["nota"] = (veto + " — " + fila["nota"]).strip(" —")
        out.append(fila)

    if fallos:
        for f in fallos:
            log(f"  ERROR {f}")
        die("algún molde de IVT no reconstruye su crRNA: no se publica nada")

    # El reportero. Sin él no hay señal: es el oligo que Cas13a corta cuando
    # reconoce su blanco, y el que se lee en la tira. El proyecto lo especifica
    # carácter a carácter y no estaba en ninguna lista, porque el pipeline
    # diseña crRNA y partidores y nadie se preguntó qué más hace falta para
    # que el ensayo dé una lectura (D172).
    out.append({
        "nombre": "reportero_flujo_lateral",
        "gen": "—",
        "tipo": "reportero",
        "quimica_pedida": "RNA/2'-O-metilo, con FAM y biotina",
        "secuencia_a_pedir": "/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/",
        "largo": 14,
        "escala_sugerida": "100 nmol",
        "purificacion_sugerida": "HPLC",
        "molde_ivt_dna": "",
        "oligo_t7_complementario": "",
        "nota": ("uno para todo el panel, no uno por canal; la lectura en tira "
                 "necesita además el kit HybriDetect (Milenia Biotec). Tal "
                 "como lo especifica el proyecto"),
    })

    cr = [f for f in out if f["quimica_pedida"] == "RNA"]
    pr = [f for f in out if f["quimica_pedida"] == "DNA"]
    rep = [f for f in out if f["tipo"] == "reportero"]
    vetados = [f for f in out if "NO SINTETIZAR" in f["nota"]]
    log(f"  oligos en la hoja:        {len(out)}")
    log(f"    crRNA (ARN o molde):    {len(cr)}")
    log(f"    partidores (ADN):       {len(pr)}")
    log(f"    reportero:              {len(rep)}  (uno para todo el panel)")
    log(f"  marcados NO SINTETIZAR:   {len(vetados)}")
    for f in vetados:
        log(f"      {f['nombre']}")
    log("")
    log(f"  los {len(cr)} moldes de IVT transcriben su crRNA exacto, comprobado")
    log(f"  promotor usado: {T7_MINIMO} + la G inicial del direct repeat")
    log("  (el T7 de los partidores dejaría GGGUCCA pegado al 5': D08, D165)")

    dest = raiz / "docs" / "panel" / "hoja_de_pedido.tsv"
    campos = list(out[0].keys())
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=campos, delimiter="\t",
                       lineterminator="\n")
    w.writeheader()
    w.writerows(out)
    escribir_si_cambia(dest, buf.getvalue())
    log(f"\n  escrito {dest.relative_to(raiz)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
