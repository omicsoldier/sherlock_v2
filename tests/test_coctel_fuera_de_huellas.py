"""El segundo crRNA no puede caer en la huella de un partidor.

Esa región del transcrito la impone el partidor, no el gen: si el partidor
hibrida, el sitio está; si no hibrida, no hay amplicón que leer. Un segundo
crRNA ahí no detecta nada que el primero no detectara ya.

Al quitar el filtro de horquilla (D174) estos sitios dejaron de estar tapados
por casualidad y cuatro de los cinco cócteles cayeron en una huella. Esta
prueba fija la condición que el módulo 21 aplica ahora (D175).
"""
import unittest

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


if __name__ == "__main__":
    unittest.main()
