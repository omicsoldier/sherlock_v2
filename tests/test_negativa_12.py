#!/usr/bin/env python3
"""El verificador de moldes del módulo 12, probado con moldes rotos.

`prueba_negativa_12.py` hace exactamente esto, pero vive fuera de unittest y
solo lo ejecuta `run_all.sh`. Eso basta para que no se ejecute casi nunca: el
bug que D113 encontró llevaba ahí desde que los diseños pueden tener varias
variantes de partidor, y lo descubrió la primera corrida de `run_all.sh` de toda
la sesión. Una prueba que solo corre en la corrida larga es una prueba que no
corre.

Se salta sin datos, como las del panel.
"""
from __future__ import annotations

import csv
import importlib.util
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "workflow"))
import common  # noqa: E402


def _m12():
    spec = importlib.util.spec_from_file_location(
        "m12", RAIZ / "workflow" / "12_controls.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class VerificadorDeMoldes(unittest.TestCase):
    def setUp(self):
        cfg = common.load_config()
        data = RAIZ / cfg["paths"]["data"]
        self.t7 = cfg["oligos"]["t7_promoter"].upper()
        f_c = data / "12_controls" / "controles.tsv"
        f_o = data / "07_oligos" / "oligos.tsv"
        f_s = data / "09_report" / "sintesis.tsv"
        if not (f_c.is_file() and f_o.is_file() and f_s.is_file()):
            self.skipTest("sin datos de los módulos 07, 09 y 12")
        self.m12 = _m12()
        # Con `with`, no con open() suelto: unittest recolecta los objetos
        # durante la corrida y Python avisa de cada fichero sin cerrar, lo que
        # llenaba la salida de run_all.sh de ResourceWarning (D114).
        with open(f_c) as fh:
            self.mol = next(
                x for x in csv.DictReader(fh, delimiter="\t")
                if x["nombre"] == "POS_tcdB")["secuencia"].upper()
        with open(f_o) as fh:
            ol = list(csv.DictReader(fh, delimiter="\t"))
        with open(f_s) as fh:
            sin = [x for x in csv.DictReader(fh, delimiter="\t")
                   if x["gen"] == "tcdB" and x["tipo"] == "crRNA"]
        crrna = sin[0]["secuencia"].upper().replace("U", "T")
        d = next(x for x in ol if x["gene"] == "tcdB"
                 and x["spacer_dna"].upper() in crrna)
        # Variantes separadas por espacios, y como lista: el módulo acepta que
        # alguna esté en el molde (D38, D113).
        self.fw = [x.replace(self.t7, "")
                   for x in d["primer_fw_T7"].upper().split()]
        self.rv = d["primer_rv"].upper().split()
        self.spacer = d["spacer_dna"].upper()
        self.sitio = common.revcomp(self.spacer)

    def _verifica(self, molde):
        return self.m12.verifica("prueba", molde, self.t7, self.fw, self.rv,
                                 self.spacer, self.sitio)

    def test_el_molde_bueno_pasa(self):
        self.assertEqual(self._verifica(self.mol), [])

    def test_sin_promotor_t7(self):
        self.assertTrue(self._verifica(self.mol.replace(self.t7, "", 1)))

    def test_cuerpo_invertido(self):
        cuerpo = self.mol[len(self.t7):]
        self.assertTrue(self._verifica(self.t7 + common.revcomp(cuerpo)))

    def test_truncado_corta_el_reverse(self):
        self.assertTrue(self._verifica(self.mol[:len(self.mol) - 40]))

    def test_sitio_del_crrna_borrado(self):
        cuerpo = self.mol[len(self.t7):]
        i = cuerpo.find(self.sitio)
        if i < 0:
            self.skipTest("el sitio no está en este molde")
        roto = cuerpo[:i] + "A" * len(self.sitio) + cuerpo[i + len(self.sitio):]
        self.assertTrue(self._verifica(self.t7 + roto))


if __name__ == "__main__":
    unittest.main()
