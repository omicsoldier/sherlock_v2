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


class TestCoordenadas(unittest.TestCase):
    """Pruebas del mapa entre columnas del alineamiento y la referencia (A6)."""

    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "m04", Path(__file__).resolve().parent.parent / "workflow" / "04_align.py")
        self.m04 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m04)

    def test_mapa_sin_huecos(self):
        self.assertEqual(self.m04.column_to_reference("ACGT"), [1, 2, 3, 4])

    def test_mapa_con_huecos(self):
        # La referencia no avanza en las columnas de inserción.
        self.assertEqual(self.m04.column_to_reference("A--CG"), [1, None, None, 2, 3])

    def test_el_mapa_cubre_toda_la_referencia(self):
        row = "AC--GT-A"
        mapping = self.m04.column_to_reference(row)
        posiciones = [p for p in mapping if p is not None]
        self.assertEqual(posiciones, list(range(1, len(row.replace("-", "")) + 1)))

    def test_ventanas_conservadas(self):
        rows = [{"identica": "si"} for _ in range(10)]
        # Ventanas deslizantes: con 10 columnas idénticas y tamaño 5 hay 6.
        self.assertEqual(len(self.m04.conserved_windows(rows, 5)), 6)
        self.assertEqual(len(self.m04.conserved_windows(rows, 10)), 1)
        self.assertEqual(len(self.m04.conserved_windows(rows, 11)), 0)

    def test_una_columna_variable_corta_las_ventanas(self):
        rows = [{"identica": "si"} for _ in range(10)]
        rows[5]["identica"] = "no"
        # Quedan los tramos 1-5 y 7-10; solo el primero alcanza para 5 columnas.
        self.assertEqual(self.m04.conserved_windows(rows, 5), [(1, 5)])
        self.assertEqual(self.m04.conserved_windows(rows, 4), [(1, 4), (2, 5), (7, 10)])

    def test_entropia(self):
        from collections import Counter
        self.assertAlmostEqual(self.m04.entropy(Counter({"A": 4}), 4), 0.0)
        self.assertAlmostEqual(self.m04.entropy(Counter({"A": 2, "C": 2}), 4), 1.0)


class TestCoincidencias(unittest.TestCase):
    def test_desajustes(self):
        self.assertEqual(common.mismatches("ACGT", "ACGT"), 0)
        self.assertEqual(common.mismatches("ACGT", "ACGA"), 1)
        with self.assertRaises(ValueError):
            common.mismatches("ACG", "ACGT")

    def test_mejor_coincidencia_exacta(self):
        self.assertEqual(common.best_match("CGT", "AACGTAA"), (0, 3))

    def test_mejor_coincidencia_aproximada(self):
        d, pos = common.best_match("CGT", "AACTTAA")
        self.assertEqual(d, 1)
        self.assertEqual(pos, 3)

    def test_sonda_mas_larga_que_el_blanco(self):
        self.assertEqual(common.best_match("ACGTACGT", "ACGT"), (8, -1))


class TestOrientacion(unittest.TestCase):
    """El spacer hibrida con el transcrito, no coincide con él (D01, A1)."""

    # Secuencia deliberadamente asimétrica: una que coincidiera con su propio
    # complemento reverso no distinguiría un spacer correcto de uno invertido.
    MRNA = "TTAGC" + "A" * 12 + "C" * 16 + "ATCGA"

    def test_el_spacer_correcto_no_aparece_en_el_mrna(self):
        blanco = self.MRNA[5:33]
        spacer = common.revcomp(blanco)
        self.assertEqual(len(blanco), 28)
        self.assertNotIn(spacer, self.MRNA)      # el spacer no coincide,
        self.assertIn(common.revcomp(spacer), self.MRNA)   # hibrida

    def test_un_spacer_invertido_se_delata(self):
        blanco = self.MRNA[5:33]
        invertido = blanco  # el error del v1: usar la secuencia del blanco
        self.assertIn(invertido, self.MRNA)
        self.assertNotEqual(invertido, common.revcomp(blanco))


class PruebasDiscriminante(unittest.TestCase):
    """El crRNA discriminante: la posición del sitio es lo delicado, porque el
    spacer es el complemento reverso del blanco y es fácil contar al revés."""

    def setUp(self):
        import importlib.util
        ruta = Path(__file__).resolve().parent.parent / "workflow" / "10_discriminant.py"
        spec = importlib.util.spec_from_file_location("disc", ruta)
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)
        self.revcomp = common.revcomp

    def test_el_sitio_queda_en_la_posicion_3_del_spacer(self):
        # referencia con el sitio discriminante en la posición 40
        ref = "ACGT" * 15                      # 60 nt
        sitio = 40
        nat, mmv, ini = self.m.construir_spacer(ref, sitio, 28)
        self.assertEqual(len(nat), 28)
        # la base 3 del spacer es el complemento de la base del sitio
        self.assertEqual(nat[2], self.revcomp(ref[sitio - 1]))
        # y el spacer es el complemento reverso exacto de la ventana
        self.assertEqual(nat, self.revcomp(ref[ini - 1:ini - 1 + 28]))

    def test_el_desajuste_sintetico_va_en_la_posicion_5(self):
        ref = "ACGT" * 15
        nat, mmv, _ = self.m.construir_spacer(ref, 40, 28)
        difs = [i for i in range(28) if nat[i] != mmv[i]]
        self.assertEqual(difs, [4])            # índice 4 = posición 5

    def test_un_desajuste_con_su_alelo_y_dos_con_el_otro(self):
        ref = "ACGT" * 15
        sitio = 40
        nat, mmv, ini = self.m.construir_spacer(ref, sitio, 28)
        blanco = ref[ini - 1:ini - 1 + 28]
        otro = list(blanco)
        otro[28 - 3] = "A" if blanco[28 - 3] != "A" else "C"
        propio = sum(1 for a, b in zip(mmv, self.revcomp(blanco)) if a != b)
        ajeno = sum(1 for a, b in zip(mmv, self.revcomp("".join(otro))) if a != b)
        self.assertEqual(propio, 1)
        self.assertEqual(ajeno, 2)

    def test_el_desajuste_es_una_transversion(self):
        # una transversión desestabiliza más que una transición
        purinas, pirimidinas = set("AG"), set("CT")
        for base, cambio in self.m.TRANSVERSION.items():
            mismo_tipo = ({base, cambio} <= purinas) or ({base, cambio} <= pirimidinas)
            self.assertFalse(mismo_tipo, f"{base}->{cambio} no es transversión")

    def test_sin_espacio_devuelve_vacio(self):
        # un sitio demasiado cerca del extremo no admite spacer
        nat, mmv, ini = self.m.construir_spacer("ACGTACGTAC", 2, 28)
        self.assertEqual(nat, "")
        self.assertEqual(ini, -1)


class PruebasComparacionDePosiciones(unittest.TestCase):
    """En un gen con deleciones, un índice absoluto no señala la misma base en
    dos secuencias distintas. Esta prueba fija el modo correcto de comparar,
    que es por contexto, para que no vuelva a hacerse por índice (REVIEW §7)."""

    # dos alelos del mismo gen: el segundo tiene 3 nt de más antes del sitio
    CORTO = "AAAACCCCGGGG" + "T" + "ACGTACGTACGT"
    LARGO = "AAAACCCCGGGG" + "GGG" + "C" + "ACGTACGTACGT"

    def test_el_indice_absoluto_enganna(self):
        # el sitio está en la posición 13 del corto y en la 16 del largo
        self.assertEqual(self.CORTO[12], "T")
        self.assertEqual(self.LARGO[12], "G")      # no es el sitio
        self.assertNotEqual(self.CORTO[12], self.LARGO[15])

    def test_por_contexto_acierta(self):
        izq, der = "CCCCGGGG", "ACGTACGT"
        def base_en(seq):
            for b in "ACGT":
                if izq + b + der[:8] in seq:
                    return b
            return None
        # el contexto izquierdo inmediato difiere, así que se usa el derecho
        def base_por_derecha(seq):
            i = seq.find(der)
            return seq[i - 1] if i > 0 else None
        self.assertEqual(base_por_derecha(self.CORTO), "T")
        self.assertEqual(base_por_derecha(self.LARGO), "C")
        self.assertNotEqual(base_por_derecha(self.CORTO),
                            base_por_derecha(self.LARGO))
