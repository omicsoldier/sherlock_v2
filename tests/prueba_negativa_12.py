#!/usr/bin/env python3
"""Prueba negativa del módulo 12: comprueba que las verificaciones detectan
moldes mal construidos. Un verificador que nunca falla no verifica nada.

Uso: python3 tests/prueba_negativa_12.py
Sale con 1 si algún molde defectuoso pasa desapercibido.
"""
import csv
import importlib.util
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "workflow"))
import common  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "m12", RAIZ / "workflow" / "12_controls.py")
m12 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m12)


def main():
    cfg = common.load_config()
    data = Path(cfg["paths"]["data"])
    t7 = cfg["oligos"]["t7_promoter"].upper()
    f_c = data / "12_controls" / "controles.tsv"
    if not f_c.exists():
        print("falta data/12_controls/controles.tsv: ejecuta antes "
              "workflow/12_controls.py")
        return 2
    r = next(x for x in csv.DictReader(open(f_c), delimiter="\t")
             if x["nombre"] == "POS_tcdB")
    mol = r["secuencia"].upper()
    ol = list(csv.DictReader(open(data / "07_oligos" / "oligos.tsv"),
                             delimiter="\t"))
    sin = [x for x in csv.DictReader(open(data / "09_report" / "sintesis.tsv"),
                                     delimiter="\t")
           if x["gen"] == "tcdB" and x["tipo"] == "crRNA"]
    crrna = sin[0]["secuencia"].upper().replace("U", "T")
    d = next(x for x in ol if x["gene"] == "tcdB"
             and x["spacer_dna"].upper() in crrna)
    # Las variantes van separadas por espacios, no por punto y coma, y se le
    # pasan a verifica() como lista: el módulo acepta que **alguna** esté en el
    # molde, porque un diseño puede llevar varias y el molde se construye de una
    # cepa, que lleva una de ellas (D38). Partir por ';' devolvía las dos
    # pegadas en una cadena de 65 nt que no está en ningún molde, así que esta
    # prueba fallaba en su primer paso y nunca llegaba a probar los casos
    # negativos, que son su único cometido (D113).
    fw = [x.replace(t7, "") for x in d["primer_fw_T7"].upper().split()]
    rv = d["primer_rv"].upper().split()
    spacer = d["spacer_dna"].upper()
    sitio = common.revcomp(spacer)

    fallos = m12.verifica("control", mol, t7, fw, rv, spacer, sitio)
    if fallos:
        print(f"el molde correcto no pasa: {fallos}")
        return 1
    print("el molde correcto pasa las cuatro comprobaciones\n")

    cuerpo = mol[len(t7):]
    casos = [
        ("molde sin el promotor T7", mol.replace(t7, "", 1)),
        ("cuerpo en orientación invertida", t7 + common.revcomp(cuerpo)),
        ("truncado, corta la huella del reverse", mol[:len(mol) - 40]),
    ]
    i = cuerpo.find(sitio)
    if i >= 0:
        casos.append(("sitio del crRNA borrado",
                      t7 + cuerpo[:i] + "A" * len(sitio)
                      + cuerpo[i + len(sitio):]))
    det = 0
    for nom, m in casos:
        f = m12.verifica(nom, m, t7, fw, rv, spacer, sitio)
        det += bool(f)
        print(f"{nom}: {'detectado' if f else 'NO DETECTADO'}")
        for x in f:
            print(f"    {x}")
    print(f"\n{det} de {len(casos)} moldes defectuosos detectados")
    return 0 if det == len(casos) else 1


if __name__ == "__main__":
    sys.exit(main())
