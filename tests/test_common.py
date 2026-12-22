"""Pruebas de las utilidades compartidas.

Ejecutar:  python -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "workflow"))
import common


class TestSequences(unittest.TestCase):
    def test_revcomp(self):
        self.assertEqual(common.revcomp("AACCGGTT"), "AACCGGTT")
        self.assertEqual(common.revcomp("ATGC"), "GCAT")
        self.assertEqual(common.revcomp("AAAA"), "TTTT")

    def test_revcomp_es_involutivo(self):
        s = "ATGAAACCCGGGTTTTAG"
        self.assertEqual(common.revcomp(common.revcomp(s)), s)

    def test_kmers_y_jaccard(self):
        self.assertEqual(common.kmers("ACGTA", 3), {"ACG", "CGT", "GTA"})
        self.assertEqual(common.jaccard({"A", "B"}, {"A", "B"}), 1.0)
        self.assertEqual(common.jaccard({"A"}, {"B"}), 0.0)
        self.assertEqual(common.jaccard(set(), {"A"}), 0.0)

    def test_containment(self):
        ref = [common.kmers("ATGAAACCCGGGTTT", 5)]
        self.assertEqual(common.containment("ATGAAACCCGGGTTT", ref, 5), 1.0)
        self.assertEqual(common.containment("TTTTTTTTTTTTTTT", ref, 5), 0.0)


class TestOrf(unittest.TestCase):
    def test_orf_completo(self):
        self.assertTrue(common.check_orf("ATGAAACCCTAA").complete)
        self.assertTrue(common.check_orf("GTGAAACCCTAG").complete)
        self.assertTrue(common.check_orf("TTGAAACCCTGA").complete)

    def test_sin_codon_de_parada(self):
        r = common.check_orf("ATGAAACCCAAA")
        self.assertFalse(r.complete)
        self.assertTrue(any("parada final" in x for x in r.reasons))

    def test_parada_interna(self):
        r = common.check_orf("ATGTAAAAATAA")
        self.assertFalse(r.complete)
        self.assertTrue(any("parada interna" in x for x in r.reasons))

    def test_longitud_no_multiplo_de_tres(self):
        r = common.check_orf("ATGAAACCCTAAA")
        self.assertFalse(r.complete)
        self.assertTrue(any("múltiplo de 3" in x for x in r.reasons))

    def test_inicio_invalido(self):
        r = common.check_orf("CCCAAACCCTAA")
        self.assertFalse(r.complete)
        self.assertTrue(any("inicio" in x for x in r.reasons))


class TestFasta(unittest.TestCase):
    def test_ida_y_vuelta(self):
        import tempfile
        seqs = {"a": "ACGT" * 30, "b": "TTTT"}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.fasta"
            common.write_fasta(p, seqs)
            self.assertEqual(common.read_fasta(p), seqs)


class TestConfig(unittest.TestCase):
    def test_rutas_absolutas(self):
        cfg = common.load_config()
        for key in ("data", "results"):
            self.assertTrue(Path(cfg["paths"][key]).is_absolute(),
                            f"{key} debería resolverse a una ruta absoluta")

    def test_la_raiz_contiene_el_proyecto(self):
        root = common.repo_root()
        self.assertTrue((root / "config" / "config.yaml").is_file())
        self.assertTrue((root / "workflow" / "common.py").is_file())


if __name__ == "__main__":
    unittest.main()
