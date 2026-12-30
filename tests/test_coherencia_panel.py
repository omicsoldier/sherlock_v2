#!/usr/bin/env python3
"""Coherencia científica del panel, comprobada sobre los ficheros del pipeline.

Las comprobaciones que el pipeline hace van dentro de cada módulo, sobre lo que
ese módulo acaba de calcular. Faltaba la otra mitad: que el panel **ya escrito**
siga siendo coherente con las decisiones que lo justifican. Un cambio de
criterio, un reemplazo de gen o una edición del config pueden dejar la hoja de
síntesis en un estado que ningún módulo vuelve a mirar.

Esto se revisó a mano una vez y pasó entero. Queda como prueba para que no haya
que acordarse de repetirlo (D59).

Se salta sola si no hay datos: en un clon recién hecho no hay panel que
comprobar, y fallar ahí sería ruido, no información.
"""
from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "workflow"))

from common import load_config, revcomp  # noqa: E402

DATA = RAIZ / "data"
T7 = "TAATACGACTCACTATAG"


def leer(p: Path) -> list:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def cds(gen: str) -> list:
    f = DATA / "03_cds" / f"{gen}.fasta"
    if not f.is_file():
        return []
    seqs, buf = [], []
    for linea in f.read_text().splitlines():
        if linea.startswith(">"):
            if buf:
                seqs.append("".join(buf))
                buf = []
        else:
            buf.append(linea.strip())
    if buf:
        seqs.append("".join(buf))
    return [s.upper() for s in seqs]


class CoherenciaDelPanel(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.sint = leer(DATA / "09_report" / "sintesis.tsv")
        if not cls.sint:
            raise unittest.SkipTest("no hay panel: ejecuta el módulo 09")
        cls.cfg = load_config()
        cls.ol = leer(DATA / "07_oligos" / "oligos.tsv")
        cls.dr = cls.cfg["oligos"]["direct_repeat"].upper()
        cls.crs = [r for r in cls.sint
                   if "crRNA" in r["tipo"] or "crrna" in r["tipo"]]

    # Si el repeat del config cambia, estas dos fallan hasta que el panel se
    # vuelve a generar. Eso es lo que deben hacer: el catálogo publicado y el
    # config no pueden decir cosas distintas sobre lo que se va a sintetizar.
    _COMO_ARREGLARLO = ("el panel se generó con otro direct repeat; "
                        "vuelve a ejecutar: bash run_all.sh 09 21 28")

    def test_todo_crrna_lleva_el_repeat_del_config(self):
        for r in self.crs:
            self.assertTrue(
                r["secuencia"].upper().startswith(self.dr),
                f"{r['nombre']} no empieza por el direct repeat del config "
                f"({len(self.dr)} nt) — {self._COMO_ARREGLARLO}")

    def test_largo_de_repeat_mas_28(self):
        for r in self.crs:
            self.assertEqual(
                len(r["secuencia"]), len(self.dr) + 28,
                f"{r['nombre']} mide {len(r['secuencia'])} y el config pide "
                f"{len(self.dr)} + 28 — {self._COMO_ARREGLARLO}")

    def test_quimica(self):
        for r in self.sint:
            esperada = "RNA" if "crRNA" in r["tipo"] or "crrna" in r["tipo"] \
                else "DNA"
            self.assertEqual(r["quimica"], esperada, r["nombre"])

    def test_el_spacer_es_el_complemento_reverso_del_blanco(self):
        """D01: un spacer en sentido no hibrida con el transcrito."""
        for r in self.crs:
            spacer = r["secuencia"].upper()[len(self.dr):].replace("U", "T")
            seqs = cds(r["gen"])
            if not seqs:
                continue
            blanco = revcomp(spacer)
            self.assertTrue(any(blanco in s for s in seqs),
                            f"{r['nombre']}: su blanco no aparece en el CDS")

    def test_promotor_t7_solo_en_los_forward(self):
        """D12: el T7 va en el forward; en el reverso sobra."""
        for r in self.sint:
            if "partidor_fw" in r["tipo"]:
                self.assertIn(T7, r["secuencia"].upper(), r["nombre"])
            elif "partidor_rv" in r["tipo"]:
                self.assertNotIn(T7, r["secuencia"].upper(), r["nombre"])

    def test_el_sitio_queda_dentro_de_su_amplicon(self):
        """D02 y D11: fuera del amplicón no hay nada que detectar."""
        for r in self.crs:
            if r["tipo"] != "crRNA":
                continue
            spacer = r["secuencia"].upper()[len(self.dr):].replace("U", "T")
            f = next((x for x in self.ol if x["gene"] == r["gen"]
                      and x["spacer_dna"].upper() == spacer), None)
            if not f:
                continue
            a = int(f["amplicon_ref_inicio"])
            b = int(f["amplicon_ref_fin"])
            p = int(f["pos_ref_inicio"])
            self.assertLess(a, p, f"{r['nombre']}: el sitio pisa el forward")
            self.assertLess(p + 28, b, f"{r['nombre']}: el sitio pisa el reverso")

    def test_ningun_canal_por_debajo_del_margen_minimo(self):
        """D19: la especificidad es filtro duro, no un peso que se compense."""
        esp = {(r["gene"], r["rango"]): r
               for r in leer(DATA / "08_specificity" / "specificity.tsv")}
        if not esp:
            self.skipTest("sin datos del módulo 08")
        minimo = int(self.cfg["report"]["min_margen_spacer"])
        for r in self.crs:
            if r["tipo"] != "crRNA":
                continue
            spacer = r["secuencia"].upper()[len(self.dr):].replace("U", "T")
            f = next((x for x in self.ol if x["gene"] == r["gen"]
                      and x["spacer_dna"].upper() == spacer), None)
            if not f:
                continue
            e = esp.get((r["gen"], f["rango"]))
            if not e or not e["spacer_min_desajustes"].lstrip("-").isdigit():
                continue
            self.assertGreaterEqual(
                int(e["spacer_min_desajustes"]), minimo,
                f"{r['gen']}: margen por debajo del mínimo del panel")

    def test_sin_amplicones_espurios(self):
        """D41: dos partidores en el mismo molde ajeno sí amplifican."""
        f = DATA / "18_amplicon_insilico" / "amplicones.tsv"
        if not f.is_file():
            self.skipTest("sin datos del módulo 18")
        self.assertEqual(
            len(leer(f)), 0,
            "hay amplicones posibles en especies de exclusión; "
            "mira data/18_amplicon_insilico/amplicones.tsv")


class ElCatalogoPublicadoEsElDisenoVigente(unittest.TestCase):
    """docs/panel/ se versiona, así que puede quedarse atrás sin que nada avise.

    Tras cambiar el direct repeat, el repositorio siguió publicando durante
    varias corridas un catálogo de 27 oligos con crRNA de 64 nt y cinco
    cócteles que ya no existían. Quien lo descargara habría sintetizado el
    diseño anterior. El fichero de datos se regenera en cada corrida; el
    publicado solo cambia si alguien hace commit (D178).
    """

    def test_el_catalogo_publicado_lleva_el_repeat_del_config(self):
        cat = (Path(__file__).resolve().parents[1]
               / "docs" / "panel" / "oligos.tsv")
        if not cat.is_file():
            self.skipTest("no hay catálogo publicado todavía")
        dr = load_config()["oligos"]["direct_repeat"].upper()
        with cat.open() as fh:
            filas = list(csv.DictReader(fh, delimiter="\t"))
        crs = [r for r in filas if "crrna" in r["tipo"].lower()]
        self.assertTrue(crs, "el catálogo publicado no tiene ningún crRNA")
        malos = [r["nombre"] for r in crs
                 if not r["secuencia"].upper().startswith(dr)]
        self.assertEqual(
            malos, [],
            f"docs/panel/oligos.tsv se generó con otro direct repeat "
            f"({len(malos)} de {len(crs)} crRNA): ejecuta el módulo 28 y haz "
            f"commit de docs/panel/, o el repositorio publica un diseño que "
            f"ya no es el vigente")

    def test_el_publicado_coincide_con_el_de_sintesis(self):
        raiz = Path(__file__).resolve().parents[1]
        cat = raiz / "docs" / "panel" / "oligos.tsv"
        f_sint = DATA / "09_report" / "sintesis.tsv"
        if not cat.is_file() or not f_sint.is_file():
            self.skipTest("falta alguno de los dos")
        with cat.open() as fh:
            pub = {r["nombre"] for r in csv.DictReader(fh, delimiter="\t")}
        with f_sint.open() as fh:
            local = {r["nombre"] for r in csv.DictReader(fh, delimiter="\t")}
        # el 28 añade el 16S al publicar, así que el publicado puede tener más
        self.assertTrue(
            local <= pub,
            f"hay oligos en la síntesis que no están publicados: "
            f"{sorted(local - pub)[:4]} — ejecuta el módulo 28")


if __name__ == "__main__":
    unittest.main()
