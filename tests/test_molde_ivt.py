"""El molde de IVT transcribe el crRNA exacto, sin un nucleótido de más.

El pipeline v1 construía el molde con el promotor T7 de los partidores RPA,
que termina en GGGTCCA; transcribirlo deja esos siete nucleótidos pegados al 5'
del crRNA. D08 midió que un prefijo de dos G ya baja del 91 % al 52 % los
diseños que conservan la horquilla del repeat. Esta prueba fija que el molde
del módulo 46 no añade nada (D165).
"""
import importlib.util
import sys
import unittest
from pathlib import Path

ruta = Path(__file__).resolve().parents[1] / "workflow" / "46_order_sheet.py"
sys.path.insert(0, str(ruta.parent))
spec = importlib.util.spec_from_file_location("m46", ruta)
m46 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m46)


class MoldeIVT(unittest.TestCase):
    def test_devuelve_el_crrna_sin_anadir_nada(self):
        cr = ("GAUUUAGACUACCCCAAAAAUGAAGGGGACUAAAAC"
              "CAGUUAAAUUAGUUGGAAUAGGUUCACG")
        molde = m46.revcomp(m46.T7_MINIMO + m46.a_dna(cr))
        self.assertEqual(m46.transcribe(molde), cr)

    def test_el_t7_de_los_partidores_si_anade(self):
        # la razón de no copiar el v1: queda constancia de qué hacía
        t7_rpa = "AATTCTAATACGACTCACTATAGGGTCCA"
        cr = "GAUUUAGACUACCCCAAAAAUGAAGGGGACUAAAAC"
        molde = m46.revcomp(t7_rpa + m46.a_dna(cr))
        salida = m46.transcribe(molde)
        self.assertNotEqual(salida, cr)
        self.assertTrue(salida.startswith("GGGUCCA"),
                        f"esperaba el prefijo GGGUCCA, salió {salida[:12]}")
        self.assertEqual(len(salida) - len(cr), 7)

    def test_el_crrna_empieza_por_g(self):
        # de eso depende que el promotor pueda terminar en la T anterior
        from common import load_config
        dr = load_config()["oligos"]["direct_repeat"]
        self.assertTrue(dr.upper().startswith("G"))


if __name__ == "__main__":
    unittest.main()
