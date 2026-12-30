# What the funded project specifies, verbatim

Source: *Formulario de postulación, Concurso Endowment I+D Investigación Clínica
para la Salud 2025*, Universidad Andrés Bello. Director: Iván Calderón Lizana.
Co-investigators: Lillian Acuña Olivares, Paola Pidal Méndez, Erna Cona Trujillo.
Associated institution: Clínica Indisa.

This file exists because until now nothing in the repository recorded the
commitments in the proposal's own words; compliance was checked against a
paraphrase (D167). Quotations are reproduced exactly; the English notes are this
repository's.

## Objective and scope

> **Objetivo General:** Diseñar e implementar un ensayo molecular basado en el
> sistema SHERLOCK capaz de detectar y diferenciar cepas toxigénicas de
> *Clostridioides difficile* a partir de muestras clínicas, con alta sensibilidad
>
> **OE1.** Diseñar *in sílico* los crRNAs para la detección y diferenciación de
> cepas toxigénicas de *Clostridioides difficile*

**OE1 is what this repository does.** OE2 — assembling and evaluating the
platform — is bench work.

## The design specification (OE1, methodology 1.1 and 1.2)

> se contempla una secuencia génica de 28 nt (*protospacer*) que permitirá la
> detección específica de los transcritos. Asimismo, el crRNA debe ser la
> secuencia complementaria inversa del transcrito objetivo.

> Además, esta secuencia del crRNA contendrá una secuencia de repetición directa
> añadida en el extremo 5' (DR,
> 5'-GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC-3'), necesaria para el
> reconocimiento por Cas13a.

> Los crRNA se obtendrán de Integrated DNA Technologies (IDT, Iowa, EEUU) los
> cuales tendrán los 28 nt que detectarán de manera específica a los RNAs
> objetivos de las toxinas *tcdA*, *tcdB*, y *cdtA/B*, y el regulador *tcdC*.
> También se incluirá un crRNA como control interno de especie (rRNA 16s
> *C. difficile*).

> el diseño de los partidores compatibles con la amplificación por polimerasa
> recombinasa inversa (RT-RPA) [...] y la incorporación de la secuencia promotora
> de la polimerasa T7 (5'-AATTCTAATACGACTCACTATAGGGTCCA-3') al extremo 5' de cada
> partidor *forward*.

> Para analizar la conservación y variabilidad de los genes y transcritos (ej.
> *tcdA*, *tcdB*, *tcdC*, *cdtAB* y 16s) se extraerán las secuencias de bases de
> datos públicas (NCBI) y se realizarán alineamientos de las secuencias entre
> diversos ribotipos de *C. difficile* utilizando herramientas bioinformáticas
> para la comparación de secuencias (ej. ClustalW, MAFFT). Adicionalmente, para
> procurar que las secuencias sean exclusivas no sean intraribotipos sino
> interespecies, se contempla una genómica comparativa BLAST a través del
> servidor RAST, entre las secuencias de *C. difficile* contra las secuencias de
> otras especies o géneros de la microbiota.

> el análisis *in sílico* se centrará en los determinantes de virulencia clave de
> las cepas toxigénicas RT027 y RT12, es decir, las toxinas.

## Expected results

> una estrategia de **multiplexación con 4 crRNAs** específicos para los
> transcritos *tcdA*, *tcdB* y *tcdC*

Note the discrepancy inside the proposal itself: methodology 1.2 lists crRNA for
*tcdA*, *tcdB*, *cdtA/B* and *tcdC* plus the 16S control — five or six channels —
while the expected-results section says four crRNA for *tcdA*, *tcdB* and *tcdC*.
The panel built here covers the wider of the two readings.

## Reagents and protein named

> Disponemos del vector de expresión (pC013-huLwCas13a), en el cual está clonado
> el gen de la enzima *lw*Cas13a, un ortólogo de *Leptotrichia wadei*.

> el reportero de flujo lateral estará flanqueado por fluoresceína y biotina en
> extremos separados sintetizado en IDT
> (5'/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/-3')

> Se utilizarán los reactivos RT-RPA del kit TwistAmp® Basic RT (TwistDx) [...]
> y se utilizará el kit HybriDetect (Milenia Biotec)

## Target performance

> El límite de detección podría incluso estar en el rango de atomolar (aM)

> El tiempo total del ensayo, incluyendo la doble amplificación [...] podría
> completarse en aproximadamente 60 a 90 minutos.
