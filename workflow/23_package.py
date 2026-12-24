#!/usr/bin/env python3
"""Reúne en una sola carpeta las secuencias del diseño, ordenadas para el banco.

El pipeline deja lo que produce repartido por `data/NN_*/`, que es cómodo para
depurar y no para trabajar: quien va a pedir los oligos o a repetir el diseño
tiene que saber en qué módulo mirar. Este módulo copia lo que importa a
`entrega/`, con una carpeta por asunto y un LEEME que dice qué es cada fichero y
de dónde salió.

No calcula nada ni reescribe secuencias: copia y organiza. Así, si algo no cuadra
con lo que midió el pipeline, el fallo está en el pipeline y no aquí.

**La carpeta no se versiona.** Contiene los oligos del panel, y este repositorio
es público (D01). El .gitignore la excluye; el código que la genera sí se
versiona, de modo que cualquiera puede reconstruirla ejecutando el pipeline.

    python workflow/23_package.py [--config RUTA] [--destino RUTA]
"""
from __future__ import annotations

import argparse
import shutil
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_config, log, repo_root, stage_dir  # noqa: E402


def copiar(origen: Path, destino: Path, nota: list, que: str) -> bool:
    """Copia un fichero si está, y anota el resultado en el inventario."""
    if not origen.is_file():
        nota.append(f"- **{destino.name}** — NO disponible: falta "
                    f"`{origen.relative_to(repo_root())}`. {que}")
        return False
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origen, destino)
    kb = destino.stat().st_size / 1024
    nota.append(f"- **{destino.name}** ({kb:.0f} KB) — {que}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--destino", type=Path, default=None,
                    help="carpeta de salida; por omisión entrega/ en el repo")
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")
    raiz = args.destino or (repo_root() / "sequences")
    ref = cfg["align"]["reference"]

    if raiz.exists():
        shutil.rmtree(raiz)
    raiz.mkdir(parents=True)

    L: list = []
    A = L.append
    A(f"# Secuencias del diseño — {cfg['organism']['name']}")
    A("")
    A(f"Generado por `workflow/23_package.py` el {date.today()}. Copia ordenada "
      "de lo que el pipeline dejó repartido por `data/`; no recalcula nada.")
    A("")
    A("> **Esta carpeta no está en el repositorio.** Contiene los oligos del "
      "panel, y el repositorio es público: el diseño no se publica desde él "
      "(D01). Para reconstruirla, ejecuta el pipeline y este módulo.")
    A("")

    # --- 1. lo que se pide a síntesis ---
    A("## 1_panel — lo que se pide a síntesis")
    A("")
    A("Los oligos del panel elegido, uno por fila, con su gen, tipo, longitud y "
      "química. Es la hoja con la que se hace el pedido.")
    A("")
    n1: list = []
    copiar(data / "09_report" / "sintesis.tsv", raiz / "1_panel" / "panel.tsv",
           n1, "los oligos a pedir: crRNA, partidores y segundos crRNA")
    copiar(data / "09_report" / "report.md",
           raiz / "1_panel" / "informe_completo.md", n1,
           "el informe con las secuencias, las posiciones y el porqué de cada "
           "elección")
    L += n1
    A("")

    # --- 2. candidatos alternativos ---
    A("## 2_candidatos — todos los candidatos aptos")
    A("")
    A("Cada gen con todos sus diseños que pasan los filtros, en orden de "
      "preferencia y con sus secuencias. Es lo que se pide si el primero no "
      "rinde en el banco (D51, D52).")
    A("")
    n2: list = []
    copiar(data / "09_report" / "alternativas.tsv",
           raiz / "2_candidatos" / "candidatos_aptos.tsv", n2,
           "los aptos de cada gen, ordenados, con crRNA y partidores")
    copiar(data / "07_oligos" / "oligos.tsv",
           raiz / "2_candidatos" / "todos_los_disenos.tsv", n2,
           "los 46 diseños que ADAPT produjo, aptos o no, con sus "
           "comprobaciones geométricas")
    copiar(data / "08_specificity" / "specificity.tsv",
           raiz / "2_candidatos" / "especificidad.tsv", n2,
           "margen frente a las 65 especies de exclusión y amplicones espurios, "
           "por diseño")
    copiar(data / "13_folding" / "folding.tsv",
           raiz / "2_candidatos" / "plegado.tsv", n2,
           "horquilla del repeat y spacer libre, por diseño")
    L += n2
    A("")

    # --- 3. controles del piloto ---
    A("## 3_controles — moldes sintéticos")
    A("")
    A("Los moldes de DNA de doble hebra con promotor T7 para transcribir in "
      "vitro: un positivo por canal, el negativo de alelo y el de especie. Son "
      "lo que permite fijar el umbral de positividad en el piloto (D25).")
    A("")
    n3: list = []
    copiar(data / "12_controls" / "controles.tsv",
           raiz / "3_controles" / "moldes.tsv", n3,
           "los moldes, con su secuencia y qué comprueba cada uno")
    L += n3
    A("")

    # --- 4. secuencias con las que se diseñó ---
    A("## 4_diseno — las secuencias de partida")
    A("")
    A("Sobre esto se diseñó. Los CDS extraídos y validados de cada gen, uno por "
      "aislado, y su alineamiento. Quien quiera rehacer el diseño o comprobar "
      "una conservación empieza aquí, no en los genomas completos.")
    A("")
    n4: list = []
    cds = raiz / "4_diseno" / "cds_por_gen"
    aln = raiz / "4_diseno" / "alineamientos"
    genes = list(cfg["align"]["genes"])
    hay_cds = hay_aln = 0
    for g in genes:
        if (data / "03_cds" / f"{g}.fasta").is_file():
            cds.mkdir(parents=True, exist_ok=True)
            shutil.copy2(data / "03_cds" / f"{g}.fasta", cds / f"{g}.fasta")
            hay_cds += 1
        if (data / "04_align" / f"{g}.aln.fasta").is_file():
            aln.mkdir(parents=True, exist_ok=True)
            shutil.copy2(data / "04_align" / f"{g}.aln.fasta",
                         aln / f"{g}.aln.fasta")
            hay_aln += 1
    n4.append(f"- **cds_por_gen/** — {hay_cds} de {len(genes)} genes: las "
              f"secuencias codificantes validadas, una por aislado que lleva "
              f"el gen")
    n4.append(f"- **alineamientos/** — {hay_aln} de {len(genes)} genes: el "
              f"alineamiento MAFFT del que sale la conservación por ventanas")
    copiar(data / "03_cds" / "cds_report.tsv",
           raiz / "4_diseno" / "extraccion_de_cds.tsv", n4,
           "cuántos aislados aportó cada gen y por qué se excluyó el resto "
           "(pseudogén, otro producto anotado)")
    copiar(data / "04_align" / "summary.tsv",
           raiz / "4_diseno" / "conservacion.tsv", n4,
           "columnas idénticas y ventanas de 28 nt idénticas, por gen")
    L += n4
    A("")

    # --- 5. de dónde salieron los genomas ---
    A("## 5_procedencia — qué genomas y de cuándo")
    A("")
    A("Las accesiones exactas, su calidad y la fecha de descarga. Sin esto las "
      "cifras de cobertura no se pueden reproducir ni refutar, porque las bases "
      "públicas crecen (D43).")
    A("")
    n5: list = []
    copiar(data / "01_download" / "manifest.tsv",
           raiz / "5_procedencia" / "genomas_usados.tsv", n5,
           "las accesiones del conjunto de diseño, con su origen")
    copiar(data / "01_download" / "calidad.tsv",
           raiz / "5_procedencia" / "calidad_de_los_genomas.tsv", n5,
           "completitud, contaminación y verificación taxonómica por ANI, de "
           "NCBI (D35)")
    copiar(data / "20_provenance" / "manifiesto.json",
           raiz / "5_procedencia" / "versiones_y_fecha.json", n5,
           "versiones de las herramientas, fecha de descarga y huellas de los "
           "ficheros del resultado")
    copiar(data / "02_typing" / "typing.tsv",
           raiz / "5_procedencia" / "clado_por_aislado.tsv", n5,
           "el clado asignado a cada aislado por identidad de tcdB (D07)")
    L += n5
    A("")

    # --- 6. validación ---
    A("## 6_validacion — las cifras")
    A("")
    A("Lo medido sobre genomas que el diseño no vio. Las mismas cifras están en "
      "`docs/validation_report.md`, que sí se versiona; aquí van los datos en "
      "bruto, aislado a aislado.")
    A("")
    n6: list = []
    copiar(data / "14_holdout" / "holdout.tsv",
           raiz / "6_validacion" / "holdout_150.tsv", n6,
           "cobertura en 150 ensamblados independientes")
    copiar(data / "17_refseq_scale" / "cobertura.tsv",
           raiz / "6_validacion" / "escala_refseq.tsv", n6,
           "cobertura de cada diseño sobre 3.134 genomas de RefSeq")
    copiar(data / "17_refseq_scale" / "fallos.tsv",
           raiz / "6_validacion" / "escala_fallos.tsv", n6,
           "cada genoma en que el gen está y el sitio cambió, con su accesión")
    copiar(data / "16_subtypes" / "subtipos.tsv",
           raiz / "6_validacion" / "grupos_de_secuencia.tsv", n6,
           "cobertura por grupo de identidad de nucleótido, no por clado (D34)")
    copiar(data / "18_amplicon_insilico" / "amplicones.tsv",
           raiz / "6_validacion" / "amplicones_espurios.tsv", n6,
           "amplicones posibles en las especies de exclusión, por pares de "
           "partidores")
    copiar(data / "18_amplicon_insilico" / "dimeros.tsv",
           raiz / "6_validacion" / "dimeros.tsv", n6,
           "estabilidad de cada par de oligos del panel (primer3)")
    copiar(data / "19_paralogs" / "crrna_vs_otros_genes.tsv",
           raiz / "6_validacion" / "cruces_entre_canales.tsv", n6,
           "desajustes de cada crRNA frente a los genes que no son el suyo")
    L += n6
    A("")

    A("## Qué NO está aquí")
    A("")
    A(f"- Los **genomas completos** ({cfg['organism']['name']}, "
      f"referencia {ref}). Son 151 MB y se vuelven a bajar con el módulo 01; "
      "lo que hace falta para rehacer el diseño son los CDS de `4_diseno/`.")
    A("- Los **ficheros intermedios** de BLAST y de plegado, que ocupan mucho y "
      "se regeneran.")
    A("- El **umbral de positividad**: no es un dato computacional. Sale de "
      "medir los positivos frente a los negativos sin molde en el piloto (D25).")
    A("")

    (raiz / "LEEME.md").write_text("\n".join(L) + "\n")
    n_fich = sum(1 for _ in raiz.rglob("*") if _.is_file())
    mb = sum(f.stat().st_size for f in raiz.rglob("*") if f.is_file()) / 1e6
    log(f"{n_fich} ficheros, {mb:.1f} MB en {raiz}")
    log(f"Inventario: {raiz / 'LEEME.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
