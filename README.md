# sherlock_v2

Diseño de crRNA y partidores RT-RPA para la detección de cepas toxigénicas de
*Clostridioides difficile* mediante CRISPR-Cas13a (SHERLOCK).

El pipeline parte de los genomas públicos de la especie, mide conservación y
especificidad sobre todos ellos, diseña el panel y verifica cada pieza antes de
proponerla para síntesis. No produce candidatos para que alguien los revise
después: produce candidatos ya comprobados, o se detiene.

## Principios

1. **Toda decisión de diseño queda documentada con su evidencia y su
   referencia** en [docs/DECISIONS.md](docs/DECISIONS.md). Nada se decide por
   costumbre.
2. **Cada módulo verifica su propia salida** y se detiene si algo falla, en vez
   de dejar una advertencia que nadie lee. Un diseño que no supera las
   comprobaciones no llega al informe.
3. **Las verificaciones se prueban contra fallos reales.** A un verificador que
   nunca falla no se le puede creer, así que se le dan entradas rotas a
   propósito y se comprueba que las detecta
   (`tests/prueba_negativa_12.py`, D13).
4. **Nada se mide sobre una sola referencia.** Las cifras de cobertura salen de
   contar sobre los 329 aislados, no de predecirlas.

## Cómo se ejecuta

```bash
conda env create -f env/sherlock.yml
conda activate sherlock
conda env create -f env/adapt.yml     # ADAPT pide versiones aparte

bash run_all.sh                       # todo, unas 2 h la primera vez
bash run_all.sh 06 07 09              # solo algunos módulos
```

`run_all.sh` comprueba las herramientas antes de empezar y para al primer
fallo, porque cada módulo usa la salida del anterior.

## Los módulos

| Módulo | Qué hace |
|---|---|
| `01_download.py` | Descarga y cura los ensamblados de la especie |
| `02_typing.py` | Agrupa los aislados por el alelo de *tcdB* (D07) |
| `03_extract_cds.py` | Extrae los CDS blanco y valida identidad y marco |
| `04_align.py` | Alinea con MAFFT y mapea coordenadas a la referencia |
| `05_accessibility.py` | Accesibilidad del RNA diana con RNAplfold |
| `06_design.py` | Guías y partidores con ADAPT (`complete-targets`) |
| `07_oligos.py` | Verifica cada diseño de forma independiente |
| `08_specificity.py` | Especificidad frente a 29 especies, en dos capas |
| `09_report.py` | Selecciona el panel y emite el informe |
| `10_discriminant.py` | crRNA discriminante del ribotipo 027 |
| `11_control.py` | Control interno sobre el 16S, con barrnap de respaldo (D32) |
| `12_controls.py` | Moldes sintéticos para el piloto |
| `13_folding.py` | Plegado del crRNA completo con RNAfold (D26) |
| `15_16S_catalog.py` | Contrasta el control de 16S con 27.657 cepas tipo de NCBI (D33) |
| `14_holdout.py` | Valida el panel en genomas que el diseño no usó (D30) |

## El panel

Seis blancos, con *tcdB* como marcador primario de toxigenicidad y *tpiA* como
marcador de especie. El orden de prioridad y su fundamento están en D06 y D28.

| Blanco | Papel |
|---|---|
| *tcdB* | Marcador primario. Insustituible: hay aislados A⁻B⁺ |
| *tcdA* | Recomendado junto a *tcdB* por la literatura clínica |
| *tpiA* | Marcador de especie establecido (Lemee et al. 2004) |
| *tcdC* | Base del crRNA discriminante del ribotipo 027 |
| *cdtA*, *cdtB* | Toxina binaria, marcador de hipervirulencia |

## Qué está hecho y qué no

Lo computacional está completo y verificado. **Nada se ha probado en
laboratorio**: las actividades predichas vienen del modelo de ADAPT, no de una
medición. El estado cláusula por cláusula frente a los objetivos del proyecto
está en [docs/REVIEW.md](docs/REVIEW.md).

Antes de sintetizar hay que confirmar la secuencia del direct repeat (D08), que
afecta a todos los crRNA a la vez.

## Datos y privacidad

`data/` no se versiona. **Las secuencias del diseño no entran en este
repositorio**, que es público: ni oligos, ni moldes, ni genomas, ni documentos
del proyecto. Solo código y documentación.
