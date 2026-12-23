# sherlock_v2

Diseño de crRNA y partidores RT-RPA para la detección de cepas toxigénicas de
*Clostridioides difficile* mediante CRISPR-Cas13a (SHERLOCK).

Reescritura completa del pipeline anterior. Los diseños que produjo la versión 1
**no deben sintetizarse**: dos errores independientes los invalidan (los spacers
quedaron invertidos y la mayoría cae fuera de su propio amplicón). El detalle está
en [docs/V1_AUDIT.md](docs/V1_AUDIT.md).

## Principios

1. **Toda decisión de diseño queda documentada con su evidencia y su referencia**
   en [docs/DECISIONS.md](docs/DECISIONS.md). Nada se decide por costumbre.
2. **Cada módulo valida su propia salida.** Un spacer en sentido equivocado o
   fuera del amplicón detiene la ejecución en lugar de propagarse al reporte.
3. **Reproducible en cualquier máquina.** Sin rutas fijas; entornos declarados en
   `env/`.

## Estado

En construcción, módulo por módulo. Ver [docs/DECISIONS.md](docs/DECISIONS.md)
para saber qué está confirmado y qué espera revisión del equipo.

## Entornos

Tres entornos separados, porque ADAPT exige TensorFlow 2.3.2 y con ello Python 3.8
y protobuf<3.20, incompatibles con el resto de las herramientas.

```bash
conda env create -f env/sherlock.yml   # alineamiento, estructura, BLAST
conda env create -f env/adapt.yml      # diseño de guías
conda env create -f env/rpa.yml        # diseño de partidores
```

## Datos

Los genomas, resultados y diseños **no se versionan**: este repositorio es
público. El pipeline los descarga y los deja en `data/`, excluido por
`.gitignore`.

## Referencias

En [docs/REFERENCES.md](docs/REFERENCES.md), verificadas en PubMed con su DOI.

- `workflow/12_controls.py` — moldes sintéticos para el piloto: un positivo por crRNA, un negativo de alelo para el discriminante y un negativo de especie frente a *P. sordellii* (D25).
