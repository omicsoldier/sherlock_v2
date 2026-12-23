# Referencias

Verificadas en PubMed. Cada entrada indica dónde se usa.

## Plataforma SHERLOCK y Cas13a

- **Gootenberg JS et al. 2017.** Nucleic acid detection with CRISPR-Cas13a/C2c2.
  *Science* 356:438-442. doi:[10.1126/science.aam9321](https://doi.org/10.1126/science.aam9321).
  PMID **28408723**. — Base de la plataforma. Fuente de tres cosas que este
  pipeline usa: que el ortólogo elegido es LwCas13a, por su mayor actividad
  frente a LshCas13a; que la discriminación de una sola base se logra con la
  mutación en la posición 3 del spacer y un desajuste sintético en la posición 5
  (D05); y que el 16S es un blanco viable para identificar especie en esta misma
  plataforma (D04).

  Nota: la bibliografía del proyecto cita este trabajo con el PMID 28408077, que
  corresponde a un artículo de cirugía pediátrica sin relación. El correcto es
  28408723; el DOI sí era el adecuado.

- **Abudayyeh OO et al. 2016.** C2c2 is a single-component programmable
  RNA-guided RNA-targeting CRISPR effector. *Science* 353:aaf5573.
  doi:[10.1126/science.aaf5573](https://doi.org/10.1126/science.aaf5573).
  PMID 27256883. — Caracterización original del efector.

- **Abudayyeh OO et al. 2017.** RNA targeting with CRISPR-Cas13. *Nature*
  550:280-284. doi:[10.1038/nature24049](https://doi.org/10.1038/nature24049).
  PMID 28976959. — Identifica LwaCas13a, de *Leptotrichia wadei*, como el
  ortólogo más efectivo de quince evaluados.

- **Kellner MJ et al. 2019.** SHERLOCK: nucleic acid detection with CRISPR
  nucleases. *Nat Protoc*.
  doi:[10.1038/s41596-019-0210-2](https://doi.org/10.1038/s41596-019-0210-2).
  — Protocolo de síntesis del crRNA y secuencia del *direct repeat*. Ver D01, D08.

- **Wessels HH et al. 2020.** Massively parallel Cas13 screens reveal principles
  for guide RNA design. *Nat Biotechnol* 38:722-727.
  doi:[10.1038/s41587-020-0456-9](https://doi.org/10.1038/s41587-020-0456-9).
  PMID 32518401. — **Atención: caracteriza Cas13d, no Cas13a.** Sus reglas de
  diseño, incluida la intolerancia a desajustes en las posiciones 15-21 del
  spacer, no son trasladables sin más a la plataforma de este proyecto. Se cita
  aquí para dejar constancia de la distinción, no como base de ninguna decisión.

- **Calderón IL et al. 2024.** Detection of nucleic acids of the fish pathogen
  *Yersinia ruckeri* with a CRISPR/Cas13a-based assay. *Microorganisms* 12:283.
  doi:[10.3390/microorganisms12020283](https://doi.org/10.3390/microorganisms12020283).
  PMID 38399687. — Protocolo del grupo. Ver D08.

## Diseño de guías y partidores

- **Metsky HC et al. 2022.** Designing sensitive viral diagnostics with machine
  learning. *Nat Biotechnol* 40:1123-1131.
  doi:[10.1038/s41587-022-01213-5](https://doi.org/10.1038/s41587-022-01213-5).
  PMID 35241837. — ADAPT. Las guías salen en el mismo sentido que la entrada.
  Ver D01, D02.

- **Piepenburg O et al. 2006.** DNA detection using recombination proteins.
  *PLoS Biol* 4:e204.
  doi:[10.1371/journal.pbio.0040204](https://doi.org/10.1371/journal.pbio.0040204).
  PMID 16756388. — Descripción original de RPA.

- **Higgins M et al. 2019.** PrimedRPA: primer design for recombinase polymerase
  amplification assays. *Bioinformatics* 35:682-684.
  doi:[10.1093/bioinformatics/bty701](https://doi.org/10.1093/bioinformatics/bty701).
  PMID 30101342. — Diseño de partidores RT-RPA.

## *Clostridioides difficile*

- **Wolff D et al. 2009.** Rapid detection of the *Clostridium difficile* ribotype
  027 tcdC gene frame shift mutation at position 117 by real-time PCR and melt
  curve analysis. *Eur J Clin Microbiol Infect Dis* 28:959-962.
  doi:[10.1007/s10096-009-0731-7](https://doi.org/10.1007/s10096-009-0731-7).
  PMID 19333630. — La deleción en la posición 117 está conservada en todos los
  aislados RT027. Ver D05.

- **Aguayo C et al. 2015.** Rapid spread of *Clostridium difficile* NAP1/027/ST1
  in Chile confirms the emergence of the epidemic strain in Latin America.
  *Epidemiol Infect* 143:3069-3073.
  doi:[10.1017/S0950268815000023](https://doi.org/10.1017/S0950268815000023).
  PMID 25687254. — Epidemiología chilena.

- **Plaza-Garrido Á et al. 2016.** Predominance of *Clostridium difficile*
  ribotypes 012, 027 and 046 in a university hospital in Chile, 2012.
  *Epidemiol Infect* 144:976-979.
  doi:[10.1017/S0950268815002459](https://doi.org/10.1017/S0950268815002459).
  PMID 26489717. — RT012 predominante en Chile, sin deleción en *tcdC*.

## Herramientas

- **Katoh K, Standley DM. 2013.** MAFFT multiple sequence alignment software
  version 7: improvements in performance and usability. *Mol Biol Evol*
  30:772-780. doi:[10.1093/molbev/mst010](https://doi.org/10.1093/molbev/mst010).
  PMID 23329690. — Alineamiento múltiple, módulo 04.

- **Bernhart SH, Hofacker IL, Stadler PF. 2006.** Local RNA base pairing
  probabilities in large sequences. *Bioinformatics* 22:614-615.
  doi:[10.1093/bioinformatics/btk014](https://doi.org/10.1093/bioinformatics/btk014).
  PMID 16368769. — RNAplfold. Calcula el apareamiento local "independent of the
  exact positions of the sequence window", que es justamente lo que se necesita
  cuando el transcrito a detectar es un amplicón de límites no fijados. Ver D10.

- **Lorenz R et al. 2011.** ViennaRNA Package 2.0. *Algorithms Mol Biol* 6:26.
  doi:[10.1186/1748-7188-6-26](https://doi.org/10.1186/1748-7188-6-26).
  PMID 22115189. — Paquete que incluye RNAplfold, módulo 05.

Pendiente de registrar al integrarlas: BLAST+, seqkit, Primer3, bowtie2. Se
añadirán con su cita al escribir el módulo que las use.
