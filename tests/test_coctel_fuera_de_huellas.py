"""El segundo crRNA no puede caer en la huella de un partidor.

Esa región del transcrito la impone el partidor, no el gen: si el partidor
hibrida, el sitio está; si no hibrida, no hay amplicón que leer. Un segundo
crRNA ahí no detecta nada que el primero no detectara ya.

Al quitar el filtro de horquilla (D174) estos sitios dejaron de estar tapados
por casualidad y cuatro de los cinco cócteles cayeron en una huella. Esta
prueba fija la condición que el módulo 21 aplica ahora (D175).
"""
import re
import unittest
from pathlib import Path

LARGO_SPACER = 28


def permitido(i: int, largo_amp: int, largo_fw: int, largo_rv: int) -> bool:
    """La misma condición que el módulo 21, aislada para poder probarla."""
    return not (i < largo_fw or i + LARGO_SPACER > largo_amp - largo_rv)


class CoctelFueraDeHuellas(unittest.TestCase):
    # un amplicón típico del panel: 32 + 28 + 32
    AMP, FW, RV = 92, 32, 32

    def test_el_sitio_pegado_al_forward_se_rechaza(self):
        self.assertFalse(permitido(0, self.AMP, self.FW, self.RV))
        self.assertFalse(permitido(31, self.AMP, self.FW, self.RV))

    def test_el_sitio_pegado_al_reverse_se_rechaza(self):
        # con 92 nt y 32 de rv, la última posición válida empieza en 32
        self.assertFalse(permitido(33, self.AMP, self.FW, self.RV))
        self.assertFalse(permitido(60, self.AMP, self.FW, self.RV))

    def test_el_sitio_central_se_acepta(self):
        self.assertTrue(permitido(32, self.AMP, self.FW, self.RV))

    def test_un_amplicon_mas_largo_deja_sitio(self):
        # tcdB usa 123 nt: ahí sí hay ventanas interiores de sobra
        libres = [i for i in range(123 - LARGO_SPACER + 1)
                  if permitido(i, 123, 32, 32)]
        self.assertGreater(len(libres), 20)
        self.assertEqual(min(libres), 32)
        self.assertEqual(max(libres), 63)

    def test_sin_partidores_conocidos_no_filtra(self):
        # si el módulo no encontró la fila del 07, las huellas son 0 y el
        # filtro no excluye nada: mejor no filtrar que filtrar a ciegas
        self.assertTrue(permitido(0, self.AMP, 0, 0))


class ElEmparejamientoQueAlimentaElFiltro(unittest.TestCase):
    """La vez anterior la fórmula era correcta y el filtro no hacía nada.

    El módulo buscaba la fila del módulo 07 comparando el sitio en el gen con
    la columna del spacer, que es su complemento reverso: no casaba nunca, las
    huellas quedaban vacías y el filtro se desactivaba sin decirlo. Probar la
    fórmula aislada no lo detectó, porque la fórmula estaba bien. Esta prueba
    comprueba la conexión, que es donde estaba el fallo (D176).
    """

    COMP = {"A": "T", "C": "G", "G": "C", "T": "A"}

    def rc(self, x):
        return "".join(self.COMP[c] for c in reversed(x))

    def test_el_sitio_casa_con_el_revcomp_del_spacer(self):
        spacer = "GTACTAATAAAGTTTGGATAAGACAGTG"
        sitio = self.rc(spacer)
        filas = [{"gene": "cdtA", "spacer_dna": spacer}]
        # la comparación que fallaba
        vieja = [o for o in filas if o["spacer_dna"] == sitio]
        self.assertEqual(vieja, [], "si esto casara, el fallo no habría sido")
        # la que se usa ahora
        nueva = [o for o in filas if self.rc(o["spacer_dna"]) == sitio]
        self.assertEqual(len(nueva), 1)

    def test_sin_fila_el_modulo_debe_parar_no_seguir(self):
        # la rama que desactivaba el filtro en silencio ya no existe: se
        # comprueba que la ausencia de fila es un caso de error, no un
        # valor por defecto vacío
        src = (Path(__file__).resolve().parents[1]
               / "workflow" / "21_cocktail.py").read_text()
        i = src.find("fila07 = next(")
        self.assertGreater(i, 0)
        trozo = src[i:i + 700]
        self.assertIn("die(", trozo,
                      "sin fila del 07 el módulo tiene que parar")
        self.assertNotIn('fw_cuerpo = rv_sec = ""', trozo,
                         "la rama muda que desactivaba el filtro sigue ahí")
        self.assertIsNotNone(re.search(r"fila07 is None", trozo))


if __name__ == "__main__":
    unittest.main()
