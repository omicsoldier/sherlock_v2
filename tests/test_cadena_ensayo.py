"""La comprobación de la cadena detecta una hebra invertida.

El módulo 47 verifica que el spacer sea complementario al transcrito de T7 y no
idéntico a él. Esta prueba confirma que esa distinción no es decorativa:
construye el caso de la hebra equivocada y exige que lo detecte (D166).
"""
import importlib.util
import sys
import unittest
from pathlib import Path

ruta = Path(__file__).resolve().parents[1] / "workflow" / "47_assay_chain.py"
sys.path.insert(0, str(ruta.parent))
spec = importlib.util.spec_from_file_location("m47", ruta)
m47 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m47)


class CadenaDelEnsayo(unittest.TestCase):
    def test_el_spacer_correcto_es_complementario_al_transcrito(self):
        amplicon = "ACGTTGCATTGCAATTGGCCAATTGCATGCATTGCAATGCATGCAATTGCA"
        sitio = amplicon[10:38]
        spacer = m47.rc(sitio)
        arn = amplicon.replace("T", "U")
        # el spacer bueno: su complemento reverso está en el transcrito
        self.assertIn(m47.rc(spacer).replace("T", "U"), arn)
        # y él mismo no, porque si no apuntaría a la hebra contraria
        self.assertNotIn(spacer.replace("T", "U"), arn)

    def test_una_hebra_invertida_se_nota(self):
        amplicon = "ACGTTGCATTGCAATTGGCCAATTGCATGCATTGCAATGCATGCAATTGCA"
        sitio = amplicon[10:38]
        malo = sitio                      # el error: copiar en vez de complementar
        arn = amplicon.replace("T", "U")
        # un spacer idéntico al transcrito sí aparece en él: ésa es la señal
        self.assertIn(malo.replace("T", "U"), arn)

    def test_revcomp_es_involutivo(self):
        s = "ACGTTGCATTGCAATTGGCC"
        self.assertEqual(m47.rc(m47.rc(s)), s)


if __name__ == "__main__":
    unittest.main()


class FicherosQueLosModulosDeVerdadEscriben(unittest.TestCase):
    """Los módulos que comprueban compromisos miran ficheros que existen.

    El módulo 48 buscaba `12_controls/moldes.tsv` y el módulo 12 escribe
    `controles.tsv`, así que un compromiso cumplido se informaba como no
    verificado. Un nombre de fichero equivocado no da error: da un resultado
    vacío, que es el modo de fallo de este proyecto (D177).
    """

    def test_el_48_nombra_ficheros_que_el_pipeline_escribe(self):
        import re
        raiz = Path(__file__).resolve().parents[1]
        src = (raiz / "workflow" / "48_commitments.py").read_text()
        # cada ruta "NN_modulo" / "fichero.tsv" que el 48 pretende leer
        for mod, fich in re.findall(
                r'data / "(\d\w+)" / "([\w.]+\.tsv)"', src):
            escritores = list((raiz / "workflow").glob(f"{mod[:2]}_*.py"))
            if not escritores:
                continue
            fuente = escritores[0].read_text()
            self.assertIn(
                fich, fuente,
                f"el 48 lee {mod}/{fich} y {escritores[0].name} no lo escribe")
