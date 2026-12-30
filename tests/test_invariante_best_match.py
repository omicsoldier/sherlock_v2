"""best_match nunca devuelve una posición donde el sitio no quepa entero.

Cuatro módulos cuentan diferencias con zip(sitio, frag), donde frag sale de
cortar el texto en la posición que devuelve best_match. Un corte de Python que
se pasa del final no da error: devuelve menos caracteres, y entonces zip empareja
solo esos y las posiciones que faltan no se cuentan como diferencias. El sitio
parecería más conservado de lo que es, en la dirección que favorece al candidato.

Esos cuatro zip llevan strict=True, que convierte ese caso en un error ruidoso.
Esta prueba fija la invariante de la que depende: que el caso no ocurre (D161).
"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workflow"))
from common import best_match  # noqa: E402


class InvarianteBestMatch(unittest.TestCase):
    def test_la_posicion_deja_sitio_para_el_largo_entero(self):
        rng = random.Random(11)
        comprobados = 0
        for _ in range(500):
            largo = rng.choice((28, 32, 38))
            sitio = "".join(rng.choice("ACGT") for _ in range(largo))
            # textos que terminan en un trozo del sitio: el caso que truncaría
            cola = rng.randint(1, largo - 1)
            texto = ("".join(rng.choice("ACGT") for _ in range(rng.randint(30, 80)))
                     + sitio[:cola])
            _, pos1 = best_match(sitio, texto)
            if pos1 <= 0:
                continue
            frag = texto[pos1 - 1:pos1 - 1 + largo]
            self.assertEqual(
                len(frag), largo,
                f"best_match devolvió {pos1} en un texto de {len(texto)} nt: "
                f"el fragmento sale de {len(frag)} nt y el sitio mide {largo}")
            comprobados += 1
        self.assertGreater(comprobados, 100, "la prueba no llegó a comprobar nada")


if __name__ == "__main__":
    unittest.main()
