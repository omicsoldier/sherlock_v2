# Decisiones de diseño

> Las decisiones que quedaban abiertas se resolvieron en la revisión científica
> del 2026-12-23, con su fundamento.

Cada decisión registra el contexto, la evidencia que la sustenta y la referencia
bibliográfica correspondiente. El estado indica si está confirmada por el equipo
o si es una propuesta a la espera de revisión.

Las referencias completas están en la sección References del
[README](../README.md).

> **Sobre la numeración.** No existen D20 ni D21: son números que quedaron sin
> usar al reorganizar el documento, no decisiones retiradas. Las referencias que
> apuntaban a ellos se corrigieron hacia donde el contenido está de verdad.

---

## D01 — El spacer es el complemento reverso del transcrito

**Estado:** confirmada

**Contexto.** El crRNA se compone de un *direct repeat* en 5' seguido de un spacer
de 28 nt. Para que la Cas13a corte, el spacer debe hibridar con el RNA blanco, es
decir debe ser su complemento reverso.

**Evidencia.** ADAPT entrega las guías en el mismo sentido que las secuencias de
entrada. Su documentación lo advierte de forma explícita: *"Synthesized guide
sequences should be reverse complements of the output sequences"*. Tomar
la columna `target-sequences` y la usaba tal cual: los 32 diseños quedaron
invertidos y ninguno habría hibridado con el mRNA.

**Referencia.** Metsky et al. 2022, *Nat Biotechnol* 40:1123-1131,
doi:10.1038/s41587-022-01213-5. Protocolo de síntesis del crRNA: Kellner et al.
2019, *Nat Protoc*, doi:10.1038/s41596-019-0210-2.

**Decisión.** El pipeline aplica el complemento reverso al salir de ADAPT, y una
prueba automática verifica que cada spacer hibrida en antisentido contra el CDS
de referencia. Un spacer en sentido es un error que detiene la ejecución.

---

## D02 — Las coordenadas que entrega ADAPT son absolutas

**Estado:** confirmada

**Contexto.** En modo `sliding-window`, ADAPT informa la posición del blanco en
la columna `target-sequence-positions`. Hay que saber si es relativa a la ventana
o al alineamiento completo para ubicar el spacer dentro del amplicón RT-RPA.

**Evidencia.** La posición es absoluta respecto del alineamiento de entrada. El
sumarle el inicio de la ventana desplaza cada coordenada. Verificado de
forma empírica: para el candidato de *tcdA* mejor rankeado, el spacer está en la
posición 752 del CDS, pero sus partidores amplifican desde la 1243; la diferencia
coincide exactamente con el inicio de la ventana. Con las coordenadas corregidas,
con el desplazamiento, la mayoría de los diseños caerían fuera de su propio
amplicón.

**Decisión.** Las coordenadas se usan sin corrección. Una prueba comprueba que
cada spacer queda contenido entre sus partidores y sin solaparlos.

---

## D03 — Un solo crRNA pan-*tcdB*

**Estado:** resuelta en la revisión del 2026-12-23: un solo crRNA pan-tcdB.
Ver el README, sección 3

**Contexto.** Cabe dividir *tcdB* en dos crRNA, uno por clado, con el argumento de que
un crRNA único bajaría la sensibilidad a ≤86 %.

**Evidencia.** Sobre las 277 secuencias de *tcdB* recuperadas, existen 244
ventanas de 28 nt presentes en el 100 % de las cepas sin ninguna diferencia, de
las cuales 119 cumplen además GC 25-65 %, sin homopolímeros de T y sin G inicial.
La cobertura incluye las 11 cepas chilenas con *tcdB*. El bloque conservado más
largo abarca 56 nt. La cifra del ≤86 % provenía de grupos mal clasificados
(ver D07), de modo que la justificación para dividir no se sostiene.

**Decisión propuesta.** Un crRNA pan-*tcdB*, elegido dentro del bloque más
conservado. La diferenciación de RT027 no recae en *tcdB* sino en *cdtAB* y
*tcdC*. Se sintetiza un segundo candidato de respaldo sin incluirlo en el
multiplex.

---

## D04 — El control interno es 16S

**Estado:** resuelta en la revisión del 2026-12-23: 16S, por cumplir dos
funciones a la vez (D23). Ver el README, sección 3

**Contexto.** El proyecto financiado define el control interno como rRNA 16S de
*C. difficile*, con el fin de distinguir un negativo verdadero de un falso
negativo por inhibidores de la matriz fecal. Una alternativa es *rpoB*
aduciendo reactividad cruzada con la microbiota.

**Evidencia.** Se midieron ambos genes con el mismo criterio, buscando ventanas
de 28 nt presentes en todas las cepas de *C. difficile* y ausentes en 24 especies
intestinales, incluidas las Peptostreptococcaceae más emparentadas
(*Romboutsia*, *Paraclostridium*, *Terrisporobacter*, *Intestinibacter*):

| | 16S | rpoB |
|---|---|---|
| Genomas con el gen anotado | 316/329 | 289/329 |
| Ventanas en el 100 % de las cepas | 1 191 | 710 |
| Ausentes en las otras 24 especies | 309 | 623 |
| Tras filtros de GC, poli-T y G inicial | 190 | 411 |

*rpoB* ofrece más ventanas específicas, pero basta una y el 16S ofrece 190. El
argumento que motivó el cambio es evitable eligiendo bien la región, no una
propiedad inevitable del gen.

El criterio decisivo es la abundancia del molde. El rRNA 16S constituye del orden
del 80 % del RNA total bacteriano, mientras que un mRNA como el de *rpoB* está en
pocas copias por célula. Ante inhibición parcial —el escenario que el control debe
detectar— el 16S conserva señal y *rpoB* puede perderla.

**Respaldo en la literatura.** El artículo original de SHERLOCK usa precisamente
este gen para distinguir especies bacterianas: *"We targeted the 16S rRNA gene V3
region, where conserved flanking regions allow universal RPA primers to be used
across bacterial species and the variable internal region allows for
differentiation of species"* (Gootenberg et al. 2017,
doi:10.1126/science.aam9321). Con ese diseño discriminaron *E. coli* de
*Pseudomonas aeruginosa* y clasificaron correctamente cinco patógenos con baja
reactividad cruzada. Es decir, el 16S no solo sirve como control de inhibición:
en esta misma plataforma ya se ha usado para identificar especie.

**Decisión propuesta.** Volver al 16S, con dos condiciones: dirigir la guía a una
región variable con flancos conservados, siguiendo ese diseño, y validar la
ventana elegida contra el catálogo UHGG antes de sintetizar, ya que aquí solo se
probaron 24 especies.

---

## D05 — *tcdC*: la deleción de la posición 117, con la diferencia en la semilla

**Estado:** resuelta: el diseño está hecho y verificado en el módulo 10, con la
regla de Cas13a y no la de Cas13d que se había citado por error, y medido con los
descriptores del modelo de LwaCas13a en D40

**Contexto.** RT027 presenta dos lesiones en *tcdC*: una deleción puntual en la
posición 117 y una deleción de 18 nt. Hay que elegir cuál sirve para discriminar.

**Evidencia.** La deleción de 18 nt cae dentro de una repetición
(`GCTGAAGAAGCTAAAAAAGCTGAAGAAGCT`): ninguna ventana de 28 nt sobre ella difiere en
más de 2 bases respecto del alelo silvestre, por lo que no discrimina. La deleción
de la posición 117 genera un corrimiento del marco de lectura que produce hasta 8
diferencias en una ventana de 28 nt.

**Referencias.** Wolff et al. 2009 muestran que la deleción en la posición 117
*"is well conserved in all PCR ribotype 027 isolates"* y la usan como blanco
discriminante (doi:10.1007/s10096-009-0731-7).

**Corrección sobre dónde situar la diferencia.** Una versión anterior de esta
decisión situaba la diferencia discriminante en las posiciones 15-21 del spacer,
citando a Wessels et al. 2020 (doi:10.1038/s41587-020-0456-9). Esa cita no
corresponde: ese trabajo caracteriza **Cas13d**, y la plataforma de este proyecto
usa **LwCas13a**. La fuente correcta es el artículo original de SHERLOCK, que para
LwCas13a establece lo contrario de una región semilla central:

> "Cas13a detection achieves maximal specificity while maintaining on-target
> sensitivity when a mutation is in position 3 of the spacer and the synthetic
> mismatch is in position 5"
> — Gootenberg et al. 2017, doi:10.1126/science.aam9321

Es decir, la discriminación de una sola base en Cas13a no se consigue colocando
la diferencia en el centro, sino cerca del extremo 5' del spacer **y añadiendo
un segundo desajuste artificial** en la posición 5. Ese segundo desajuste
desestabiliza el dúplex lo justo para que el alelo incorrecto no active la
enzima, mientras el correcto sí.

**Decisión propuesta (corregida).** Un crRNA dirigido al alelo RT027 en la
posición 117, construido de modo que:

1. la diferencia respecto del alelo silvestre caiga en la **posición 3** del
   spacer;
2. se introduzca un **desajuste sintético en la posición 5**, que no
   corresponde a ninguna de las dos variantes naturales.

Esto no lo hace ADAPT: su modelo busca guías de máxima actividad, no pares
discriminantes con desajuste añadido. Hay que construirlo y verificarlo aparte,
comprobando contra los alelos reales de ambos grupos que el crRNA distingue.
Señal positiva significa RT027.

**Comprobación posterior.** Al ejecutar el módulo 05 apareció una prueba
independiente y más concluyente. Tomando R20291 (RT027) como referencia, las
ventanas de 28 nt que abarcan la deleción de 18 nt resultaron estar presentes
**literalmente** en el 100 % de las secuencias de *tcdC*, alelos silvestres
incluidos. La causa es que la deleción ocurre dentro de una repetición en
tándem: quitar una copia deja una secuencia que sigue contenida en la versión
larga. Un crRNA diseñado sobre esa deleción daría señal en cepas no RT027.



---

## D06 — Panel de cuatro crRNA más control interno

**Estado:** resuelta en la revisión del 2026-12-23: tcdB, tcdA, control de
16S y el discriminante de RT027. Ver el README, sección 3

**Contexto.** Es fácil llegar a 9 blancos repartidos en dos reacciones, incluyendo
*tpiA*, que el proyecto no contempla.

**Evidencia.** El proyecto financiado compromete *"multiplexación con 4 crRNAs"*
dirigidos a los transcritos de *tcdA*, *tcdB* y *cdtAB* y al regulador *tcdC*, más
*"un crRNA como control interno de especie (rRNA 16s C. difficile)"*.

**Decisión propuesta.**

| crRNA | Blanco | Función |
|---|---|---|
| 1 | *tcdA* | Toxina A |
| 2 | *tcdB* pan | Toxina B, todas las cepas |
| 3 | *cdtA*/*cdtB* | Toxina binaria |
| 4 | *tcdC* pos. 117 | Identifica RT027 |
| CI | 16S | Inhibición y especie |

---

## D07 — El clado se asigna por identidad de *tcdB*, no por presencia de toxina binaria

**Estado:** confirmada

**Contexto.** Una opción es agrupar las cepas según tengan o no toxina binaria y
trataba ese grupo como si fuera el linaje RT027.

**Evidencia.** La toxina binaria no es exclusiva de RT027: RT078, de otro clado,
también la porta. Al medir la similitud de *tcdB* (Jaccard de k-meros, k=21) contra
R20291 (RT027) y CD630Derm (RT012), el grupo con toxina binaria resultó mezclado:

| Grupo por toxina binaria | *tcdB* tipo RT027 | *tcdB* tipo 630 | *tcdB* divergente |
|---|---|---|---|
| A (binaria +) | 66 | 0 | 43 |
| B | 0 | 147 | 18 |
| C | 1 | 2 | 0 |

43 de 109 cepas del grupo "RT027" no lo eran. Todo diseño derivado de esa
partición heredaba la contaminación.

**Decisión.** La asignación de clado se hace por identidad de *tcdB* contra
referencias ancla, y la presencia de toxina binaria se registra como un atributo
aparte, no como criterio de agrupación.

---

## D08 — Secuencia del *direct repeat*

**Estado:** **resuelta**. La corrección se aplicó y se midió su efecto; el
`direct_repeat` de `config/config.yaml` ya es el que aquí se recomienda.

**Contexto.** El protocolo del proyecto emplea
`GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC`, con dos G adicionales respecto de la
secuencia del protocolo de referencia
(`gauuuagacuaccccaaaaacgaagggg acuaaaac`, Kellner et al. 2019,
doi:10.1038/s41596-019-0210-2). Esa variante coincide con la publicada por el
grupo en Calderón et al. 2024 (doi:10.3390/microorganisms12020283).

**Evidencia nueva.** La formulación del proyecto especifica el *direct repeat*
de forma explícita: `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGACUAAAAC`, de 40 nt. Otras
variantes en circulación
usaba uno de 41 nt, con una G de más en la posición 33. Es decir, los oligos del
no coinciden con lo que el propio proyecto define.

**Verificación en el genoma de *L. wadei*.** Como las tres versiones difieren
entre sí, se fue a la fuente biológica: el locus CRISPR-Cas13a del que procede
esta repetición. De los 23 ensamblados RefSeq de *Leptotrichia wadei*
(taxón 157687), 11 llevan un array tipo VI-A junto a un gen Cas13a de 1155-1161
aminoácidos. Las repeticiones miden **36 nt**, van separadas por espaciadores de
31-32 nt y son idénticas entre sí dentro de cada array. Entre aislados hay diez
variantes, que difieren en las posiciones 9, 10, 15, 20, 21, 22 y 27:

| Repetición | Veces |
|---|---|
| `GATTTAGAGTACCCCAAAAATGAAGGGGACTAAAAC` | 11 |
| `GATTTAGAGCACCCCAAAAGTGAAGGGGACTAAAAC` | 8 |
| **`GATTTAGACTACCCCAAAAACGAAGGGGACTAAAAC`** | **4** |
| `GATTTAGAGCACCCCAAAAATGAAGGGGACTAAAAC` | 4 |
| `GATTTAGAGTACCCCAAAAATAAAGGGGACTAAAAC` | 4 |
| (otras cinco) | 1-3 |

El catálogo completo está en `config/lwadei_direct_repeats.txt`.

**Qué resuelve esto.** El núcleo de la secuencia del proyecto, una vez quitadas
las G del extremo 5', es **una repetición natural auténtica**: la tercera más
frecuente, presente en cuatro aislados. Las posiciones 9 y 21, donde difiere de
la variante mayoritaria, son justamente dos de las siete que varían de forma
natural. No es, por tanto, una secuencia inventada ni un ortólogo equivocado.

Lo que no cuadra es la longitud del tramo poli-G:

```
natural  (36 nt)  GATTTAGACTACCCCAAAAACGAAGGGG ACTAAAAC     4 apariciones
proyecto (37 nt)  GATTTAGACTACCCCAAAAACGAAGGGGGACTAAAAC     0 apariciones
con 6 G  (38 nt)  GATTTAGACTACCCCAAAAACGAAGGGGGGACTAAAAC    0 apariciones
```

Ninguna de las dos versiones en uso aparece en ningún aislado. El patrón —cada
versión con una G más que la anterior, en un homopolímero— es el de un error de
copia que se fue acumulando al transcribir la secuencia a mano.

**Decisión propuesta.** Usar `GGG` seguido del núcleo natural de 36 nt, es decir
**39 nt**:

```
GGGGAUUUAGACUACCCCAAAAACGAAGGGGACUAAAAC
```

Las tres G iniciales se conservan porque favorecen la iniciación de la T7 si el
crRNA se produce por transcripción in vitro; si se sintetiza químicamente son
prescindibles, pero no estorban.

**Lo que esta verificación no demuestra.** El *direct repeat* tiene que ser
compatible con la proteína concreta que se use en el ensayo. Si se trabaja con
LwaCas13a recombinante de una construcción publicada, la secuencia que manda es
la de su material suplementario, que no se ha podido consultar aquí: el texto
completo en PMC no incluye las tablas. El análisis genómico es evidencia fuerte
e independiente de que sobra una G, pero **antes de sintetizar conviene
contrastar con el suplementario de Kellner et al. 2019 o con el proveedor de la
enzima**. Hay además un motivo técnico para corregirlo: un tramo de cinco o seis
G seguidas complica la síntesis química del oligo y favorece estructuras
G-cuádruplex.

**Mientras tanto.** El `config.yaml` conserva la secuencia del proyecto, por ser
el documento de referencia, y el módulo 07 contrasta su núcleo con el catálogo y
avisa en cada ejecución:

```
AVISO: el núcleo del direct repeat (37 nt) no coincide con ninguna
repetición natural conocida.
  en uso:    GATTTAGACTACCCCAAAAACGAAGGGGGACTAAAAC
  más común: GATTTAGAGTACCCCAAAAATGAAGGGGACTAAAAC  (36 nt)
  revisa D08 antes de mandar a sintetizar.
```

Cambiar la secuencia es decisión del equipo, no del pipeline: afecta a los cinco
crRNA a la vez.

---


### Resolución

Faltaban dos cosas: decidir cuántas G lleva el extremo 5' y comprobar qué efecto
tiene cada opción. Ambas están ya resueltas.

**De dónde salen las G del 5': del T7, no de la biología.** En el genoma, el
repeat no va precedido de G: los contextos de las cuatro apariciones del núcleo
son `TTGGATGG`, `GATATAAA`, `TTCTACAT` y `TTTACCAG`. Las G se añaden porque el
crRNA se produce por transcripción *in vitro* y la T7 RNA polimerasa inicia en
una G. Así lo describe el trabajo que caracterizó esta enzima: los crRNA se
encargan *"as DNA ... with an additional 5′ T7 promoter sequence"* y se
transcriben (Abudayyeh et al. 2017, doi:10.1038/nature24049). El mismo trabajo
confirma el spacer de 28 nt que usa este diseño, *"shorter than the 29-30 nt
length found in the native L. wadei CRISPR array"*.

**Cuántas G convienen: las menos posibles.** Medido con RNAfold sobre los seis
crRNA del panel, tomando como referencia la estructura del repeat aislado:

| Prefijo | Horquilla conservada | Spacer libre |
|---|---|---|
| ninguno | **91 %** | **71 %** |
| una G | 90 % | 68 % |
| dos G | 52 % | 52 % |
| tres G | 59 % | 49 % |
| cuatro G | 80 % | 57 % |

El prefijo de cuatro G que traía el protocolo era la peor de las opciones
razonables. Y basta **una** G para transcribir: es la que la T7 pone en +1, y
apenas cambia el plegado. Las demás se añaden por costumbre, para subir el
rendimiento de la transcripción, a costa de la estructura.

**Qué se puso en su lugar.** De las diez variantes del array se eligió la que
mejor conserva la horquilla con los spacers del panel, sin prefijo:

```
GAUUUAGACUACCCCAAAAAUGAAGGGGACUAAAAC      36 nt
```

No es la más frecuente en *L. wadei* —esa aparece once veces y rinde un 68 %—
pero el criterio aquí es estructural y no de frecuencia: Cas13a reconoce la
horquilla, y las diez variantes pertenecen al mismo array, de modo que la enzima
procesa todas. Si el crRNA se transcribe en lugar de comprarse como RNA, se le
antepone una sola G.

**Efecto medido sobre los 40 diseños.** No es un cambio cosmético:

| Medida | Antes | Después |
|---|---|---|
| Diseños con avisos de plegado | 31 | **16** |
| Horquilla conservada al 100 % | 26 | **31** |
| Veredicto «ok» | 9 | **24** |
| Con apareamientos cruzados spacer-repeat | 30 | **14** |
| Spacer entero accesible | 2 | **8** |

Once diseños mejoran la horquilla y cuatro empeoran. El panel elegido no cambia:
los mismos seis genes con las mismas coberturas.

**Una matización honesta sobre el alcance de esto.** RNAfold predice la
estructura del RNA **libre**, y en la reacción el crRNA está unido a la proteína,
que impone su propia conformación al repeat. Que el prefijo de cuatro G
empeorara la predicción no significa que no funcionara: los protocolos
publicados lo usan y detectan. El argumento de peso para cambiarlo no es el
plegado sino el otro, el de secuencia: **la G de más no existe en ninguna de las
diez variantes naturales**. El plegado solo sirvió para elegir entre las diez, y
para decidir el prefijo.

**Respaldo posterior en la literatura, y una advertencia que viene con él.** Una
revisión bibliográfica posterior localizó el trabajo que más directamente sostiene
esta decisión: East-Seletsky et al. 2017, *Mol Cell* 66:373-383
(doi:10.1016/j.molcel.2017.04.008, PMID 28475872). Aporta tres cosas.

1. **La familia Cas13a se divide en dos grupos funcionales que reconocen
   conjuntos ortogonales de crRNA.** El repeat de un ortólogo no sirve para otro.
   Tomar el repeat del genoma de *L. wadei*, que es el ortólogo que este ensayo
   usa, era por tanto lo correcto, y no un detalle de pulcritud.
2. **El procesamiento del pre-crRNA no es imprescindible para cortar ssRNA**
   (*"Cas13a pre-crRNA processing is not essential for ssRNA cleavage"*). Un
   crRNA maduro, que es lo que se encarga a síntesis, no necesita que la enzima
   lo procese. Esto respalda usar el repeat maduro de 36 nt.
3. **La advertencia:** esas distinciones funcionales *"could not be
   bioinformatically predicted"*. Conviene ser preciso sobre a qué alcanza esto.
   El trabajo compara **ortólogos distintos**, y ahí la predicción falla. Lo que
   aquí se eligió fue entre **diez variantes del mismo array del mismo
   organismo**, que es un problema distinto y mucho más acotado. Aun así, el
   criterio de plegado con que se escogió entre ellas no tiene validación
   experimental, y esa cita es la razón para no presentarlo como más de lo que
   es.

**Lo que sigue correspondiendo al equipo.** Confirmar contra el protocolo que ya
tengan validado en el laboratorio, si lo hay, antes de encargar la síntesis. La
recomendación de aquí está fundada en el genoma y en la estructura, no en datos
de actividad propios.
## D09 — Los genes hallados por alias de producto se validan por identidad

**Estado:** confirmada

**Contexto.** Para localizar un gen en un GFF se puede usar el atributo `gene`,
que es anotación curada, o buscar términos en el campo `product`. Lo segundo hace
falta cuando el gen no lleva nombre, pero los términos son genéricos.

**Evidencia.** Al medir la contención de k-meros (k=21) de cada candidato contra
las referencias ancla, la separación resultó total:

| Gen | Hallados por `gene` | Contención mínima | Hallados por alias | Contención máxima |
|---|---|---|---|---|
| tcdA | 257 | 0,771 | 0 | — |
| tcdB | 277 | 0,411 | 6 | 0,000 |
| tcdC | 269 | 0,659 | 0 | — |
| tcdR | 276 | 0,542 | 53 | 0,000 |
| tcdE | 273 | 0,840 | 53 | 0,237 |
| cdtA | 115 | 0,638 | 99 | 0,385 |
| cdtB | 114 | 0,697 | 0 | — |
| cdtR | 263 | 0,589 | 65 | 0,000 |

Ningún candidato capturado por alias alcanzó el rango de los verdaderos: los
alias no aportaron un solo gen legítimo y sí 276 falsos positivos. Los casos
concretos lo explican: "ADP-ribosyltransferase family protein" no es *cdtA*,
"DNA-binding response regulator" no es *cdtR* y "anti-sigma factor antagonist"
no es *tcdR*. Sin este filtro, *cdtA* entraba al conjunto de diseño con 99
secuencias ajenas sobre 210.

**Decisión.** Los alias se siguen consultando, porque un gen real sin nombre
debe poder encontrarse, pero lo que hallan se acepta solo si su contención
contra las referencias llega a 0,40. Los candidatos hallados por el atributo
`gene` no se filtran: esa anotación es curada y un alelo divergente pero
legítimo no debe perderse. El umbral queda holgado entre ambos grupos: 0,385 es
el máximo de los falsos y 0,411 el mínimo de los verdaderos.

**Comprobación.** Entre los rechazados figura la propia referencia CD630Derm
para *cdtA*, con contención 0,39. Es el resultado correcto: su locus CdtLoc está
degradado y lo que el GFF anota no es *cdtA*.

---

## D10 — La accesibilidad se calcula con plegamiento local, no sobre el gen entero

**Estado:** confirmada

**Contexto.** La Cas13a solo corta donde el RNA está accesible, de modo que
conviene preferir blancos con baja estructura secundaria. Queda decidir sobre
qué molécula se calcula esa estructura.

**Evidencia.** En el ensayo la Cas13a no encuentra el mRNA completo: encuentra el
transcrito del amplicón RT-RPA, de unos pocos cientos de nucleótidos. Plegar el
gen entero predeciría apareamientos entre bases separadas por miles de
nucleótidos, que no pueden existir en la molécula que se va a detectar. Es,
además, el motivo por el que esto no contradice la objeción habitual al 16S
(ver D04): lo que se pliega no es el rRNA dentro del ribosoma.

**Referencia.** RNAplfold calcula las probabilidades de apareamiento local
*"independent of the exact positions of the sequence window"* (Bernhart et al.
2006, doi:10.1093/bioinformatics/btk014), que es la propiedad que hace falta
cuando los límites exactos del amplicón todavía no están fijados.

**Decisión.** El plegamiento se calcula con RNAplfold sobre una ventana del
orden del amplicón (`accessibility.window`, 240 nt por omisión), y se informa la
probabilidad de que el tramo de 28 nt completo esté desapareado. El valor se usa
para ordenar candidatos, no como umbral: en un genoma con 29 % de GC las
probabilidades absolutas son bajas en todo el gen, y lo informativo es la
comparación entre ventanas del mismo blanco.

---

## D11 — Partidores y guía se diseñan a la vez, no por separado

**Estado:** confirmada

**Contexto.** ADAPT admite el modo `sliding-window`, que
luego buscaba los partidores aparte. Nada garantizaba que la guía quedara dentro
del amplicón, de modo que la mayoría de los diseños acabarían fuera.

**Evidencia.** ADAPT ofrece un segundo modo, `complete-targets`, que según su
propia descripción busca *"primer pairs and guides between them"*, de modo que
cada blanco contiene por construcción los partidores que acotan el amplicón y el
conjunto de guías contenido en él. El problema desaparece en el diseño en lugar
de tener que detectarse después.

**Referencia.** Metsky et al. 2022, doi:10.1038/s41587-022-01213-5.

**Decisión.** Se usa `complete-targets`. El módulo 07 vuelve a comprobarlo de
forma independiente, reconstruyendo el amplicón por búsqueda de los partidores
sobre la referencia, sin reutilizar ninguna coordenada del módulo 06.

**Consecuencia añadida.** `complete-targets` admite `--specific-against-fastas`,
que permite exigir que una guía no reconozca un conjunto dado de secuencias. Es
el mecanismo con el que se abordará el crRNA discriminante de *tcdC* (D05).

---

## D12 — ADAPT informa guías y partidores en el sentido del blanco

**Estado:** confirmada

**Contexto.** Al construir los oligos hay que saber, para cada secuencia que
ADAPT entrega, si se sintetiza tal cual o invertida.

**Evidencia.** Las tres columnas relevantes se llaman `guide-target-sequences`,
`left-primer-target-sequences` y `right-primer-target-sequences`: las tres dan la
secuencia **del blanco**, no la del oligo. Comprobado sobre la referencia: el
partidor izquierdo aparece tal cual en el CDS, y el derecho también aparece tal
cual, no como complemento reverso. Por tanto:

| Oligo | Cómo se sintetiza |
|---|---|
| Spacer del crRNA | complemento reverso de `guide-target-sequences` |
| Partidor forward | `left-primer-target-sequences` tal cual, con el promotor T7 en 5' |
| Partidor reverso | complemento reverso de `right-primer-target-sequences` |

**Decisión.** Las tres conversiones son explícitas en el código y se verifican:
el spacer debe hibridar con el transcrito y ambos partidores deben localizarse
sobre la referencia en las orientaciones esperadas.

---

## D13 — Las comprobaciones detienen el pipeline y se prueban con casos negativos

**Estado:** confirmada

**Contexto.** Un módulo de validación puede dar por buenos diseños inservibles
si comprueba lo que no toca: por ejemplo, buscar el spacer en ambas hebras,
con lo que la inversión le resultaba invisible, y comprobaba que los partidores
amplificaran pero no que la guía quedara entre ellos.

**Decisión.** Un fallo en cualquiera de las cuatro comprobaciones del módulo 07
—hibridación, orientación, posición dentro del amplicón e hibridación con el
transcrito simulado— detiene la ejecución con código de salida distinto de cero.
No se emite como advertencia.

**Comprobación.** Una verificación que nunca falla no verifica nada, así que se
probó con diseños defectuosos construidos a propósito. Un spacer sin complementar
se detecta con cuatro fallos y cobertura 0/269; un spacer desplazado
fuera del amplicón se detecta con dos fallos y cobertura 66/269. En ambos casos
el pipeline se detiene.

---

## D14 — La referencia fija las coordenadas; no es el blanco del diseño

**Estado:** confirmada

**Contexto.** El pipeline usa R20291 como referencia para expresar posiciones.
Es tentador suponer además que las guías que ADAPT entrega coinciden con esa
secuencia, y el módulo 06 lo daba por hecho en su primera versión.

**Evidencia.** Al ejecutar el diseño sobre *tcdA* la comprobación se disparó en
el octavo blanco. La guía resultó diferir de R20291 en una sola base:

La guía difería de R20291 en una sola base, la vigesimosegunda de las 28. La
variante elegida está en 178 de 242 aislados y la de R20291 no: ADAPT había
escogido la mayoritaria, que es lo correcto, porque su objetivo es cubrir el
conjunto y no reproducir una secuencia arbitraria. La comprobación era
demasiado estricta, no el diseño.

La variante elegida está en 178 de 242 aislados y la de R20291 no: ADAPT había
escogido la mayoritaria, que es lo correcto, porque su objetivo es cubrir el
conjunto y no reproducir una secuencia arbitraria. La comprobación era demasiado
estricta, no el diseño.

**Decisión.** La referencia se usa solo para dar coordenadas comparables entre
módulos. Las comprobaciones se hacen contra los aislados reales:

- El módulo 06 exige que la guía aparezca en esa columna en **alguna** secuencia
  del alineamiento, cuenta en cuántas y registra si coincide o no con la
  referencia. Que no aparezca en ninguna sí sería un error de índices.
- El módulo 07 elige una **secuencia testigo**, un aislado que lleve a la vez el
  blanco de la guía y ambos partidores, y verifica orientación, amplicón y
  transcrito sobre ella.

**Consecuencia.** Conviene mirar la columna `igual_a_referencia` al revisar los
diseños: un candidato que no coincide con R20291 no es sospechoso, pero sí
conviene saberlo antes de comparar con trabajos que usen esa cepa.

---

## D15 — Un extremo puede necesitar varios partidores, y hay que sintetizarlos todos

**Estado:** confirmada

**Contexto.** ADAPT informa los partidores en las columnas
`left-primer-target-sequences` y `right-primer-target-sequences`. El módulo 06
tomaba de cada una la primera secuencia, con `.split()[0]`, suponiendo que había
una sola.

**Evidencia.** Al verificar el panel completo, dos blancos de *tcdB* no pasaron:
ningún aislado llevaba a la vez la guía y los partidores elegidos. La causa no
era un defecto del diseño, sino que el campo contenía **dos** partidores:

```
left-primer-num-primers        2
left-primer-target-sequences   <32 nt, ver data/06_design/>
                               <32 nt, ver data/06_design/>
```

Son dos oligos distintos, no un partidor degenerado con bases mixtas. ADAPT los
propone porque en esa posición la población se reparte entre dos variantes, y
cada partidor cubre una. Al quedarme con el primero descartaba la mitad de la
cobertura prevista, y el partidor que conservaba no correspondía a los mismos
aislados que la guía: de ahí que no coincidieran en ninguna secuencia.

**Decisión.** Se conserva el conjunto completo. El módulo 06 guarda todos los
partidores separados por `;` y registra cuántos hay por extremo; el módulo 07
busca la combinación que aparece junto a la guía, verifica que **ningún**
partidor del conjunto sea inútil —cada uno debe existir en algún aislado, o
sería un oligo que no hibrida con nada— y emite todos, cada forward con su
promotor T7.

**Consecuencia práctica para la síntesis.** Un blanco con dos partidores forward
y dos reversos son **cuatro oligos**, no dos, y se mezclan en la misma reacción.
Hay que contarlo al presupuestar la síntesis. En el panel actual, 8 de 38
diseños están en ese caso, 7 de ellos en *tcdB*, que es el gen más variable del
conjunto (84,0 % de columnas idénticas frente a 91-97 % en los demás).

**Comprobación añadida.** El módulo 07 informa `cobertura_amplicon`: en cuántos
aislados la guía queda flanqueada por alguna combinación del conjunto. En los 38
diseños coincide exactamente con la cobertura del spacer, lo que indica que el
factor limitante es siempre la guía y nunca los partidores.

---

## D16 — Para *tcdB* el orden por actividad no es el criterio correcto

**Estado:** resuelta por el criterio de D19, que ordena por cobertura y deja
la actividad como desempate

**Contexto.** El módulo 07 ordena los candidatos por actividad esperada, que es
el objetivo que ADAPT maximiza. Para un blanco cuyo propósito es **cobertura
pan-específica**, ese orden puede engañar.

**Evidencia.** En *tcdB* el candidato de mayor actividad no es el de mayor
cobertura:

| Rango | Actividad | Cobertura | Amplicón |
|---|---|---|---|
| 5 | 3,613 | 257/274 (93,8 %) | 145 nt |
| 9 | 3,418 | **273/274 (99,6 %)** | 119 nt |

El rango 9 deja fuera un solo aislado de 274, a cambio de un 5 % menos de
actividad predicha. Para un ensayo que debe dar positivo en cualquier cepa
toxigénica, perder 16 aislados de cobertura es peor que perder algo de señal.

**Decisión propuesta.** Para *tcdA*, *tcdB*, *cdtA* y *cdtB*, elegir por
cobertura y usar la actividad solo para desempatar. Para el crRNA discriminante
de *tcdC* (D05) el criterio es el contrario: ahí manda la especificidad.

---

## D17 — La especificidad se evalúa en dos capas, no en una

**Estado:** confirmada

**Contexto.** La especificidad es el punto donde más fácil es engañarse: marcar
un blanco como problemático en un informe no sirve de nada si eso no detiene el
pipeline. El
criterio era una sola pregunta: ¿se parece el crRNA a algo de otra especie?

**Por qué una sola capa no basta.** Un falso positivo en SHERLOCK necesita dos
cosas a la vez:

1. que la pareja de partidores **amplifique** algo en la especie no blanco, y
2. que el spacer **reconozca** ese amplicón.

Si no hay amplicón no hay molde para la T7, y sin molde no hay RNA que el crRNA
pueda reconocer, por muy parecido que sea. Evaluar solo el parecido del crRNA
produce alarmas que no corresponden a falsos positivos reales, y —más grave—
puede dar por buena una pareja de partidores que amplifica de más.

**Decisión.** El módulo 08 evalúa las dos capas por separado contra una base de
29 especies y solo declara riesgo cuando coinciden en la misma especie: hay
amplicón espurio **y** el spacer lo reconoce.

**Qué especies importan.** No las más abundantes del intestino, sino las que
llevan homólogos de las mismas toxinas: *Paeniclostridium sordellii* (TcsL y
TcsH, homólogas de TcdB y TcdA), *Clostridium perfringens* (toxina iota,
homóloga de CDT) y *Clostridium novyi* (TcnA, homóloga de TcdA). La base las
incluye en primer lugar.

**Resultado.** De los 38 diseños, 4 quedan marcados con riesgo, todos de *tcdB*
y todos frente a *P. sordellii*. Que el análisis señale justo la especie que
lleva el homólogo de TcdB, y ninguna de las 25 especies de microbiota sin
parentesco, indica que está midiendo lo que debe.

---

## D18 — En *tcdA* y *tcdB* la especie no la distingue el crRNA, sino los partidores

**Estado:** resuelta por el criterio de D19, que filtra por margen antes de
ordenar. El candidato elegido de tcdB tiene margen 3 en lugar de 0

**Evidencia.** Al medir el margen de cada spacer frente a la base de exclusión
—el mínimo de desajustes contra cualquier especie no blanco— la diferencia entre
genes es grande:

| Gen | Margen mínimo | Mediana |
|---|---|---|
| tcdB | **0** | 2 |
| tcdA | **2** | 5 |
| tcdC | 5 | 6 |
| cdtA | 5 | 8 |
| cdtB | 6 | 8 |

Dos spacers de *tcdB* son **idénticos, 28 de 28 nt**, a secuencias de
*P. sordellii*. Se comprobó buscándolos literalmente en su genoma, sin pasar por
BLAST:

Los spacers de los rangos 1 y 5 aparecen **completos y exactos** en el genoma de
*P. sordellii*: los 28 nt sin una sola diferencia. Las secuencias no se
reproducen aquí porque este repositorio es público; están en
`data/07_oligos/oligos.tsv`, y la comprobación se repite ejecutando el módulo 08.

El rango 5 es el candidato **de mayor actividad** de *tcdB*. Su crRNA no
distingue *C. difficile* de *P. sordellii* en absoluto: lo único que evita el
falso positivo es que sus partidores no amplifican en esa especie. Es una
protección de una sola capa, y RPA es conocida por tolerar desajustes
(Piepenburg et al. 2006, doi:10.1371/journal.pbio.0040204).

**Lectura.** *tcdB* y *tcsL* son homólogos, y las regiones que ADAPT elige por
estar conservadas dentro de *C. difficile* tienden a ser también las conservadas
entre ambos genes. Maximizar cobertura y maximizar especificidad de especie
empujan en direcciones opuestas en este gen.

**Proporción.** *P. sordellii* no es un habitante habitual del intestino: causa
sobre todo infecciones de tejidos blandos y sepsis puerperal. La probabilidad de
encontrarlo en una muestra fecal es baja, de modo que esto no invalida el
ensayo. Pero es un riesgo evitable sin coste: hay candidatos con margen.

**Decisión propuesta.** Para *tcdB*, elegir con los tres criterios a la vez en
lugar de por actividad:

| Rango | Actividad | Cobertura | Margen del spacer | Amplicones espurios |
|---|---|---|---|---|
| 5 | 3,613 | 257/274 | **0** | 0 |
| 9 | 3,418 | 273/274 | 2 | **4** |
| **10** | **3,456** | **266/274** | **4** | **0** |
| 8 | 3,218 | 207/274 | 6 | 0 |

**Corrección tras aplicar el criterio sistemático.** Arriba se proponía a mano
el rango 10. Al integrar las tres medidas en el módulo 09 aparece un candidato
mejor que se había pasado por alto, el rango 3: cubre **272 de 274** aislados,
seis más que el rango 10, con margen 3 y ningún amplicón espurio. Es el que el
pipeline elige.

| Rango | Actividad | Cobertura | Margen | Amplicones |
|---|---|---|---|---|
| 5 | 3,613 | 257/274 | **0** | 0 |
| 10 | 3,456 | 266/274 | 4 | 0 |
| **3** | 3,173 | **272/274** | 3 | 0 |

Los tres son compromisos distintos y la diferencia no es trivial: el rango 3 da
la mejor cobertura pero la actividad más baja de los tres, y su margen de 3 es
el más justo del panel. **Esta es una elección que conviene que tome el equipo**,
no el orden por defecto: si en el ensayo piloto la señal de *tcdB* resulta
débil, el rango 10 es la alternativa, con seis aislados menos de cobertura y un
9 % más de actividad predicha.

---

## D19 — La selección es un orden lexicográfico, no una suma de pesos

**Estado:** confirmada

**Contexto.** Una forma habitual de ordenar candidatos es una suma ponderada cuyos pesos
sumaban 0,80, y uno de los términos —la accesibilidad— no se usaba en absoluto
se fijan a mano.

**Por qué no se repite ese esquema.** Más allá del error aritmético, una suma de
pesos tiene un defecto de fondo para este problema: permite que mucha actividad
compense poca especificidad. Un candidato con margen 0 frente a *P. sordellii*
puede acabar primero si su actividad predicha es alta, que es exactamente lo que
pasaba con el rango 5 de *tcdB*. La especificidad no es una cualidad que se
pueda compensar: o el ensayo distingue la especie, o no sirve.

**Decisión.** Dos filtros duros y después un orden lexicográfico:

1. Se descarta lo marcado con riesgo por el módulo 08.
2. Se descarta lo que tenga margen menor que `min_margen_spacer` (hoy 3).
3. De lo que queda: cobertura, luego margen, y la actividad solo desempata.

Todo queda declarado en `config.yaml` bajo `report`, y el informe lista los 38
candidatos con sus tres medidas, de modo que el equipo puede ver qué se descartó
y por qué. Si ningún candidato de un gen pasa los filtros, el informe lo dice en
lugar de callarlo.

**Efecto medible.** El panel que resulta no es el que daría ordenar por
actividad. En *tcdA* el candidato más activo tiene margen 2 y el elegido tiene
margen **10**, con la misma cobertura del 100 %. En *tcdB*, margen 3 en lugar de
0. Ordenar por actividad habría puesto en la hoja de síntesis dos crRNA que no
distinguen *C. difficile* de *P. sordellii*.

---

## D22 — El 16S tiene varias copias por genoma y no son idénticas

**Estado:** confirmada

**Contexto.** Los genes anteriores son de copia única. El 16S no: en los 316
ensamblados con el gen anotado hay **3515 copias**, doce en la mayoría de los
genomas.

**Lo que se midió.** En **269 de 316** genomas las copias **no son todas
idénticas**; hay casos con cinco copias y cinco variantes distintas. La
consecuencia es tajante:

> De las 1447 ventanas de 28 nt de una copia de referencia, las que están
> presentes en las 3515 copias son **cero**.

Ninguna ventana de 28 nt del 16S está en todas las copias de todos los
aislados. Esto invalida el modo en que se midió este gen en la primera
exploración de D04, que contaba una sola copia por genoma y daba 1191 ventanas
"al 100 %": esa cifra describía genomas, no copias.

**Por qué no es un impedimento.** Con doce copias, basta con que **alguna** lleve
el blanco para que haya señal; de hecho la multicopia favorece la sensibilidad.
El criterio correcto es por genoma, no por copia. Con él quedan 1163 ventanas,
277 ausentes en las 29 especies de exclusión y 180 tras los filtros de oligo.
Las mejores están en 3511 de las 3515 copias, un 99,9 %.

**Lo que sí hay que comprobar, y es nuevo.** El sitio del crRNA y los partidores
tienen que estar en **la misma copia**. Si están en copias distintas, lo que se
amplifica no es lo que se reconoce. El módulo 11 lo verifica copia a copia y lo
informa en `copias_completas`; sin esa comprobación el diseño parecería válido
cuando podría no serlo.

---

## D23 — El control del 16S: de dos funciones a una

**Estado:** resuelta, con una de las dos funciones retirada tras verificarla (D33)

**El diseño.** Siguiendo a Gootenberg et al. 2017
(doi:10.1126/science.aam9321), partidores en los flancos conservados y crRNA en
la región variable. El mejor candidato queda en la **posición 104** del 16S, con
un amplicón de 92 nt:

| Medida | Resultado |
|---|---|
| Genomas con una copia completa (crRNA y ambos partidores) | **315/316** |
| Copias completas | 3424/3515 (97,4 %) |
| crRNA presente en especies de exclusión | no |
| Partidores presentes en especies de exclusión | **sí** |

**Por qué esa última fila es lo interesante.** Que los partidores aparezcan
también en las otras 29 especies no es un defecto: es lo que convierte este
blanco en dos controles en uno.

1. **Control de la reacción.** Los partidores son universales, así que
   amplifican el 16S de cualquier bacteria de la muestra. Una muestra fecal
   siempre lleva bacterias: si no hay amplificación, la reacción falló o hay
   inhibición, y eso se distingue de un negativo verdadero.
2. **Confirmación de especie.** El crRNA solo reconoce el 16S de
   *C. difficile*, de modo que da señal cuando la especie está presente, lleve
   o no las toxinas.

**Valor clínico de la segunda función.** Permite separar tres situaciones que
sin ella se confunden: no hay *C. difficile*; lo hay pero no es toxigénico; y lo
hay y expresa toxinas. Un panel que solo mire las toxinas no distingue la
primera de la segunda.

**Lo que faltaba por verificar, y ya está verificado: la segunda función no se
sostiene.** Esta decisión anticipaba que 29 especies de exclusión eran pocas para
un gen tan conservado, y nombraba los géneros a comprobar: *Romboutsia*,
*Paraclostridium*, *Terrisporobacter*, *Intestinibacter*. Contrastado con las
27.657 secuencias de cepas tipo de NCBI (módulo 15), **el crRNA no es exclusivo
de *C. difficile***: dos especies más llevan el sitio y ambos partidores, y una de
ellas es *Romboutsia hominis*, exactamente el género que esta decisión señalaba.
El detalle está en D33.

**Qué queda en pie y qué no.** La primera función —control de la reacción— se
confirma y es sólida: el partidor directo es exacto en 8567 especies de 1491
géneros, de modo que amplifica el 16S de cualquier bacteria de la muestra. La
segunda —confirmación de especie— **se retira**: no puede defenderse que el
crRNA del 16S confirme *C. difficile*. Esa función la cumple **tpiA** (D28), que
es marcador de especie validado para esto (Lemee et al. 2004,
doi:10.1128/JCM.42.12.5710-5714.2004) y que en este conjunto cubre 329 de 329
genomas y 150 de 150 ensamblados de validación.

---

## D24 — Qué hacer con la accesibilidad que calcula el módulo 05

**Estado:** resuelta

**El problema.** El módulo 05 calcula con RNAplfold la
probabilidad de que cada ventana esté desapareada, y esa información **no
entraba en la selección final**: el módulo 09 ordenaba por cobertura, margen y
actividad. Es exactamente el defecto que se le reprochó a la primera versión en
un fallo fácil de cometer: dejar en el código un término que se cree aplicado y
no lo está. Calcular algo y no usarlo es lo mismo que no calcularlo, solo que
más engañoso.

**Lo que se midió antes de decidir.** Si la accesibilidad fuese redundante con el
modelo de actividad de ADAPT, lo correcto sería dejar de calcularla. No lo es:

> Correlación de Pearson entre accesibilidad y actividad predicha, sobre los 38
> diseños: **r = 0,14**.

Son casi independientes, de modo que la accesibilidad aporta información que la
actividad no contiene.

**Por qué aun así no es un criterio principal.** El modelo de actividad de ADAPT
está entrenado con datos experimentales de Cas13a (Metsky et al. 2022,
doi:10.1038/s41587-022-01213-5), mientras que la relación entre la accesibilidad
predicha por RNAplfold y la actividad real de Cas13a no está establecida en la
literatura consultada. Darle peso sería dar por válida una relación que no se ha
comprobado.

Hay además una razón numérica. Los valores van de 0,0000 a 0,0035, con mediana
0,0001: la probabilidad de que 28 nucleótidos estén desapareados a la vez es
ínfima en cualquier RNA plegado. Solo el orden relativo significa algo; la
magnitud, no.

**Decisión.** Se usa como **último desempate**, después de cobertura, margen y
actividad, y se informa en la tabla de candidatos para que quede a la vista.
Con los datos actuales no cambia el panel elegido, porque no hay empates en los
tres primeros criterios. Lo que importa es que sea una decisión tomada y
escrita, no un peso que se cree aplicado y no lo está.

---


### Nota añadida: la accesibilidad no tiene validación experimental

Una revisión bibliográfica posterior buscó el respaldo de este criterio y el
resultado conviene dejarlo escrito sin suavizarlo: **ningún estudio publicado
relaciona RNAplfold, ni ninguna otra medida de accesibilidad, con la tasa de
corte de Cas13a ni con el límite de detección de un ensayo.** La idea de evitar
estructura en el blanco circula como asentada, pero su origen rastreable es una
frase heurística y texto de patente, no un experimento.

Hay además un dato que viene del propio ADAPT y que pesa: al entrenar sobre
19.209 pares guía-blanco de LwaCas13a, el modelo que mejor funcionó fue una red
convolucional **sobre la secuencia cruda**, que superó a los nueve modelos
probados, incluidos los que llevaban rasgos construidos a mano. El modelo de
ADAPT **no usa estructura como entrada**
(doi:10.1038/s41587-022-01213-5).

Esto no obliga a quitar la accesibilidad del pipeline, pero sí a no presentarla
como más de lo que es. Queda como está —último desempate, por detrás de todo lo
demás— y etiquetada como **no validada**. La correlación de 0,137 que se midió
aquí entre accesibilidad y actividad predicha concuerda con esa lectura: son casi
independientes.
## D25 — Qué moldes sintéticos hacen falta y de qué tipo

**Estado:** resuelta

**Por qué son RNA y no DNA.** El molde se construye como DNA de doble hebra con
su propio promotor T7, para transcribirlo in vitro y obtener RNA. Un control de
DNA entraría en la reacción **después** de la retrotranscripción y dejaría sin
validar justamente el primer paso del ensayo, que es el que distingue este
diseño de un NAAT convencional. El control tiene que recorrer el mismo camino
que recorrerá la muestra.

**Los nueve moldes.**

| Molde | Para qué sirve |
|---|---|
| Cinco positivos, uno por crRNA de toxina | que cada crRNA dé señal |
| Positivo del control de 16S | que el control interno funcione |
| Positivo del alelo RT027 | que el discriminante dé señal con su ribotipo |
| **Negativo de alelo** | que el discriminante **no** la dé con el otro alelo |
| **Negativo de especie** | que el panel no responda a *P. sordellii* |

Los dos negativos son los que deciden si el diseño sirve. El de alelo es el
único que demuestra que el crRNA discriminante distingue el ribotipo en lugar
de limitarse a detectar *tcdC*: es el mismo molde con **una sola base** cambiada
en el sitio discriminante. El de especie ataca el riesgo que encontró el módulo
08: la región homóloga de *P. sordellii*, con un 86,6 % de identidad frente al
amplicón de *tcdB*, localizada con BLAST. Como el crRNA de *tcdB* no separa las
dos especies por sí solo (D18) y RPA tolera desajustes (Higgins et al. 2019,
doi:10.1093/bioinformatics/bty701), que los partidores no amplifiquen ahí es una
predicción del pipeline, no un hecho: este molde es lo que la pone a prueba.

**El flanco de 25 nt** a cada lado del amplicón es secuencia genómica real, no
relleno. La recombinasa de RPA invade el dúplex para colocar el partidor, de
modo que un partidor que empieza en el extremo exacto del molde tiene menos
sitio donde hacerlo.

**Lo que se verifica sobre el molde ya construido**, y no sobre coordenadas:
las huellas de ambos partidores están completas; el sitio del crRNA está en el
transcrito; **el spacer complementa al transcrito y no al molde**, que es el
error que invalida un diseño entero sin dar ninguna señal; y ningún par de
partidores amplifica un
molde ajeno, porque si dos controles se amplifican cruzadamente una
contaminación entre tubos pasa por señal legítima. Los nueve moldes pasan las
cuatro y la comprobación de ortogonalidad.

**La prueba negativa.** Un verificador que nunca falla no verifica nada, así que
se le dieron cuatro moldes rotos a propósito: sin promotor, con el cuerpo
invertido, truncado sobre la huella de un partidor, y con el sitio del crRNA
borrado. **Los cuatro se detectan**, y el invertido produce el aviso exacto de
inversión. Queda en `tests/prueba_negativa_12.py`.

**Un detalle que salió al construirlos.** El molde del control de 16S se tomó de
CD630Derm y no del genoma de referencia del proyecto, porque el filtro del
módulo no localizaba la copia en este último. (Una versión anterior de esta nota
decía que a la referencia le faltaba el 16S; es falso, sí lo tiene: ver D31.) No afecta al diseño, porque lo que se
sintetiza es la ventana conservada y no el genoma, pero conviene saberlo si
alguien intenta reproducir ese molde desde la referencia y no lo encuentra.

**Lo que estos moldes todavía no resuelven.** El umbral de positividad. Qué
señal de fluorescencia cuenta como positiva, con cuántas réplicas y con qué
tiempo de lectura, no se decide en el ordenador: sale de medir los positivos
frente a los negativos sin molde en el propio piloto. Los moldes son la
condición para fijar ese umbral, no el umbral.

---

## D26 — Falta comprobar que el crRNA se pliegue bien

**Estado:** resuelta, con módulo nuevo (13)

**Lo que no se miraba.** El crRNA no es una secuencia cualquiera: el direct
repeat forma una horquilla que la enzima reconoce para cargar la guía, y el
spacer tiene que quedar disponible para aparearse con la diana. Si al unir ambos
el spacer se aparea con el repeat, el crRNA puede no cargarse o no reconocer su
blanco, por perfecto que sea el spacer sobre el papel. **Ningún módulo lo
comprobaba.** El módulo 05 mide la accesibilidad del RNA *diana*, que es otra
pregunta: allí se mira si el sitio del transcrito está libre; aquí, si la propia
guía está bien formada.

**Cómo se mide**, con RNAfold (Lorenz et al. 2011,
doi:10.1186/1748-7188-6-26): se pliega el repeat solo para tener su estructura
de referencia, se pliega el crRNA completo, y se compara **posición a posición**
cuáles de las bases apareadas del repeat siguen apareadas con la misma pareja.
Además se cuentan las bases del spacer que quedan libres y las que se aparean
con el repeat.

**Que el criterio separa candidatos se vio en el primer gen al que se aplicó.**
En *tpiA*, el candidato de **mejor cobertura (329/329)** deja la horquilla del
repeat **completamente deformada**, con 9 bases del spacer apareadas al repeat y
solo el 39 % del spacer libre; el de 326/329 la conserva intacta. Sin esta
comprobación se habría elegido el primero por cobertura.

**Hasta dónde llega esta predicción, y hasta dónde no.** RNAfold pliega el
crRNA **libre en solución**, y en el ensayo el crRNA va unido a la proteína, que
estabiliza la horquilla y puede rehacer un plegado desfavorable. Por eso esto
**no descarta** un candidato: avisa. Tiene, eso sí, una diferencia con la
accesibilidad de D24: aquí hay un mecanismo concreto y conocido detrás —la
horquilla es el elemento que la enzima reconoce—, no solo una correlación sin
comprobar. Se informa como aviso y entra en la selección por delante de la
accesibilidad, pero por detrás de cobertura y margen.

---

## D27 — Los partidores tienen poco GC, y no puede ser de otro modo

**Estado:** resuelta, es información para el banco

**El hallazgo.** Cinco de los diez partidores del panel están **por debajo del
30 % de GC**, y el más bajo llega al 21,9 %. El límite inferior configurado es
0,20, cuando lo que suele recomendarse para RPA es 30-70 %.

**Por qué no es un descuido.** Medido sobre los propios datos:

| | GC |
|---|---|
| Genoma completo de R20291 | **28,9 %** |
| Conjunto de los genes blanco | **28,0 %** |
| *tcdA* | 27,3 % |

*C. difficile* es un organismo AT-rico. Exigir partidores al 30-70 % de GC sobre
un genoma al 28,9 % dejaría fuera la mayor parte del gen, y en las regiones más
conservadas probablemente no habría ninguno. Un partidor al 25 % de GC **está en
línea con el organismo**, no fuera de norma.

**Lo que esto implica para el piloto**, que es la parte accionable: los
partidores quedan en el extremo bajo del rango habitual para RPA, de modo que si
el rendimiento de amplificación resulta pobre, la causa más probable no es el
diseño sino la composición, y lo que hay que ajustar es la temperatura de
reacción o la concentración de partidor, no buscar otras secuencias. Conviene
que el laboratorio lo sepa de antemano para no descartar un diseño correcto.

---

## D28 — Incluir *tpiA* como marcador de especie

**Estado:** resuelta, recomendada e incorporada al panel

**Por qué se plantea.** El control de especie estaba resuelto con el 16S (D04,
D23), pero *tpi* es **el marcador de especie establecido** para *C. difficile*
en diagnóstico molecular, no una alternativa cualquiera:

- Lemee et al. 2004 (doi:10.1128/JCM.42.12.5710-5714.2004) diseñan una PCR
  múltiple sobre *tpi* como *"species-specific internal fragment"* junto a
  *tcdA* y *tcdB*, validada con 72 cepas de *C. difficile* y 11 especies de
  *Clostridium*. Es, cláusula por cláusula, el mismo panel que este proyecto.
- Kilic et al. 2015 (doi:10.3343/alm.2015.35.3.306) lo llevan a PCR múltiple en
  tiempo real con *tpi*, *cdtA*, *tcdA* y *tcdB*, con 95,6 % de sensibilidad y
  98,6 % de especificidad frente a cultivo toxigénico.

**Lo que se midió aquí.**

| Medida | Resultado |
|---|---|
| Aislados con *tpiA* anotado y validado | **329 / 329** |
| Excluidos por identidad o por ORF | **0** |
| Columnas idénticas en el alineamiento | 92,1 % |
| Ventanas de 28 nt idénticas en los 329 | 116 |
| Cobertura del candidato elegido | **329 / 329** |
| Margen frente a las 29 especies de exclusión | **6** |

Es **el único gen del panel presente en los 329 aislados sin una sola
exclusión**, que es justo lo que se espera de un marcador de especie. Y aunque
sea un gen housekeeping —presente en muchas bacterias— el crRNA conserva un
margen de 6 desajustes frente a las especies de exclusión, de modo que la
especificidad no se resiente.

**Qué aporta sobre el 16S.** Las dos ventajas que decidieron la recomendación:

1. **Es de copia única.** Se libra por completo del problema de D22: no hay 12
   copias por genoma, ni 269 de 316 aislados con copias distintas entre sí, ni
   que comprobar que crRNA y partidores caigan en la misma copia.
2. **Está validado como marcador de especie** en dos estudios clínicos
   independientes, mientras que el uso del 16S para esto es una adaptación del
   artículo de SHERLOCK, correcta pero no específica de *C. difficile*.

**Lo que el 16S hace y *tpiA* no.** Los partidores del 16S son universales, así
que amplifican cualquier bacteria de la muestra y delatan una inhibición total
(D23). *tpiA* no puede hacer eso: si da negativo, no distingue «no hay
*C. difficile*» de «la reacción falló».

**Recomendación.** *tpiA* **entra en el panel como el marcador de especie**, y el
16S se mantiene como control de inhibición si el presupuesto admite un crRNA
más. Si hubiera que elegir solo uno, *tpiA*: confirmar la especie con el
marcador establecido pesa más que detectar una inhibición total, que además es
el caso menos frecuente frente a la inhibición parcial, que ninguno de los dos
detecta. Para la inhibición, lo metodológicamente correcto no es un gen de la
muestra sino un control externo añadido a ella, y eso queda fuera del diseño
computacional.

---

## D29 — Un pseudogén no es un gen distinto, y el informe debe decirlo

**Estado:** resuelta

**Lo que se veía.** El informe del módulo 03 marcaba 82 aislados de *cdtA* como
«descartado por identidad (0,39)», justo por debajo del umbral de 0,40. Que
ochenta y pico casos caigan todos al borde del umbral no parece casualidad, y la
primera lectura es que el filtro está perdiendo genes válidos por tres
centésimas.

**Lo que son en realidad.** Miden **526 nt frente a los 1392** del *cdtA*
completo, y comparten el 45 % de sus k-meros. No son otro gen: son **el mismo
gen degenerado**. Uno de ellos es CD630, un RT012 sin toxina binaria funcional.
Está descrito: hay cepas que llevan *"cdtAB pseudogenes"*, y aquellas en las que
ni siquiera eso queda tienen el CdtLoc entero sustituido por una secuencia
conservada de 68 pb (Carter et al. 2007, doi:10.1128/JB.00731-07).

**El filtro acierta, el mensaje engaña.** Descartar un pseudogén truncado es
exactamente lo que debe hacer: incluirlo metería un fragmento en el alineamiento
y falsearía la conservación. Pero llamarlo «descartado por identidad» hace
pensar que se perdió algo recuperable.

**Lo que se cambió.** El informe ahora distingue dos situaciones, por la
longitud relativa a la referencia y la identidad:

| Caso | Mensaje | *cdtA* |
|---|---|---|
| Corto y con homología | «fragmento del gen, probable pseudogén» | **84** |
| Longitud normal, sin homología | «otro gen con el mismo producto anotado» | **15** |

Los 15 del segundo grupo tienen identidad 0,00 y longitudes de 1305 a 1419 nt:
son ADP-ribosiltransferasas distintas a las que la anotación dio el mismo
producto. Ese grupo sí justifica por sí solo el filtro de identidad.

---

## D30 — Validar el panel en genomas que el diseño no vio

**Estado:** resuelta, con módulo nuevo (14)

**El problema.** Toda la cobertura del informe se mide sobre los mismos 329
ensamblados con los que se diseñó el panel. No es un error —la conservación se
mide donde se mide— pero deja una pregunta sin responder: si las ventanas se
eligieron **por** estar conservadas en ese conjunto, ¿lo seguirán estando en
aislados que el diseño no vio? Medir el acierto sobre los datos con que se
ajustó algo lo sobreestima siempre.

**Qué se puede usar.** El módulo 01 descarta los ensamblados de nivel scaffold y
contig, con razón: un gen de 8 kb puede estar partido entre contigs y dar un CDS
truncado. Pero para preguntar si una ventana de **28 nt** está presente no hace
falta que el gen esté completo. Esos miles de ensamblados descartados sirven
justo para eso.

**El resultado**, sobre 150 ensamblados tomados al azar entre los que el diseño
no usó:

| Gen | Con el sitio | Con el amplicón | Entre los que llevan el gen |
|---|---|---|---|
| ***tpiA*** | **150/150** | **150** | **1,000** |
| *cdtA* | 40/150 | 40 | **1,000** |
| *cdtB* | 40/150 | 40 | **1,000** |
| *tcdA* | 128/150 | 126 | **1,000** |
| *tcdC* | 128/150 | 126 | **1,000** |
| *tcdB* | 127/150 | **127** | 0,992 |

Lo que sostiene: **la cobertura se mantiene fuera del conjunto de diseño**. Entre
los aislados que llevan cada gen, el sitio está en el 99,2 % al 100 %. *tpiA*
aparece en **los 150**, lo que confirma de forma independiente su valor como
marcador de especie (D28).

> **Corrección de una cifra y de su explicación.** La primera medición daba
> **0,360** para *cdtA* y **0,977** para *tcdB*, y esta decisión llegó a explicar
> el 0,360 por el pseudogén truncado de D29: las anclas caerían dentro del
> fragmento y contarían como evidencia del gen, mientras que el sitio del crRNA
> ya no existiría. La explicación era plausible y **era falsa**. La causa real
> eran dos defectos del módulo, no la biología: una de las cuatro anclas de
> *cdtA* aparece en 111 de los 150 ensamblados cuando el gen está en 40, de modo
> que por sí sola metía 71 genomas sin el gen en el denominador; y el amplicón de
> *tcdB* se contaba sobre un separador equivocado, lo que lo dejaba en 0 de 150
> cuando está en 127. Corregidos —se exige el sitio o **dos** anclas, y se lee el
> separador que el módulo 07 escribe de verdad—, las cifras son las de la tabla.
> Se deja escrito porque una explicación biológica convincente fue durante un
> tiempo la razón por la que no se buscó el fallo (D39).

**Lo que esta validación no puede decir.** Un sitio ausente en un ensamblado
fragmentado puede faltar de verdad o caer en un hueco, así que cada cifra es un
**suelo**, no una medida exacta. Por eso se informa la fracción entre los
aislados con evidencia del gen, que es la que no depende de lo completo que esté
el ensamblado.

**Un detalle metodológico que costó dos intentos.** La primera versión decidía si
el gen estaba presente buscando un tramo del propio spacer, lo que es circular:
un sitio ausente arrastra al ancla y el gen parece faltar siempre que falta el
sitio. La segunda usó anclas fijas de 30 nt del CDS, y tampoco sirve en un gen
variable como *tcdB*, con solo el 84 % de columnas idénticas: dio una fracción
de 6,25, imposible por definición, que delató el error. La versión final acepta
cualquier evidencia del gen —ancla, sitio o huella de partidor—, con lo que la
fracción no puede pasar de 1 por construcción.

---

## D31 — ¿Reanotar con Bakta?

**Estado:** resuelta — **no**, y la medición es la razón

**La pregunta.** El pipeline depende de la anotación que traen los ensamblados
(PGAP para RefSeq, la del autor para GenBank), y hay bastantes genes que figuran
como «no anotado»: 72 en *tcdA*, 60 en *tcdC*, 115 en *cdtA*, 215 en *cdtB*. Una
reanotación uniforme con Bakta (Schwengers et al. 2021,
doi:10.1099/mgen.0.000685) —que es independiente de taxón y, según sus autores,
*"outperforms other tools in terms of functional annotations"*— podría recuperar
genes que la anotación original perdió, y de paso dar nomenclatura consistente.

**Cómo se decidió.** No por opinión: comprobando si esos genes están realmente en
la secuencia. Si están y no figuran, la anotación es el problema y reanotar
ayudaría; si no están, la anotación acierta y reanotar solo añadiría una
dependencia pesada.

**Primera medición, con sondas internas.** Parecía prometedor: en *tcdA*, 6 de 12
aislados con el gen «no anotado» tenían secuencia interna del gen. Las sondas se
comprobaron antes contra los parálogos para descartar un artefacto —*tcdA* y
*tcdB* comparten solo 12 k-meros de 21 nt, el 0,17 %, de modo que a nivel de
nucleótido no se confunden.

**Segunda medición, y la que decide: buscar también los extremos.** Un gen que
aparece por dentro pero cuyos extremos no se localizan **no está completo**. Al
exigir los dos extremos, de 125 casos probados solo **2** dieron un ORF completo.

**La comprobación más concreta, sobre las cepas chilenas**, que son las que más
importan a este proyecto. Siete de las doce vienen de GenBank, con anotación
menos uniforme, y entre ellas suman 13 genes del panel sin anotar:

| Veredicto | Casos |
|---|---|
| **Ausente de verdad** (0/3 sondas internas, 0/2 extremos) | **12** |
| Presente y completo, fallo de anotación real | **1** |

Una de ellas, GCA_049907385.1, no tiene **ninguno** de los cinco genes de toxina
en su secuencia: es una cepa no toxigénica, que es biología, no un fallo de
anotación.

**Decisión.** Bakta no mejoraría el diseño. Los genes que faltan, faltan: la
anotación está acertando, y reanotar produciría los mismos resultados tras
instalar la herramienta y descargar su base de datos. Un gen recuperable de
trece en las cepas chilenas, y dos de ciento veinticinco en la muestra global,
no justifican esa dependencia. Además, el módulo 03 ya valida por identidad de
secuencia, de modo que la anotación es solo el mecanismo de búsqueda, no el
criterio de inclusión.

**Dónde sí habría ganancia, y qué conviene en su lugar.** En los rRNA: de los 13
genomas sin 16S anotado, **11 de 12 comprobados sí lo tienen en la secuencia**, y
siete de ellos son los chilenos de GenBank. Ahí la anotación falla de verdad.
Pero para eso no hace falta Bakta: le bastaría a `barrnap`, que es lo que Bakta
usa internamente para rRNA y pesa una fracción. No se ha añadido porque el
módulo 11 funciona con los 316 genomas que sí lo traen y su criterio es por
genoma, no por copia (D22); queda anotado por si en algún momento interesa
recuperar esos trece.

**Corrección.** Una nota anterior de D25 decía que el genoma de referencia del
proyecto no tenía 16S anotado. **Es falso: sí lo tiene.** El molde del control se
tomó de CD630Derm por otra razón, un filtro del módulo 12 que no encontraba la
copia, no porque a la referencia le faltara el gen.

---

## D32 — barrnap para los genomas sin 16S anotado: qué aportó y qué no

**Estado:** resuelta, con el resultado medido

**El punto de partida.** D31 dejó anotado que la anotación sí falla en los rRNA:
de 13 genomas sin 16S anotado, 11 de 12 comprobados lo tienen en la secuencia, y
siete son aislados chilenos depositados en GenBank. Se añadió `barrnap`, que
localiza rRNA con los modelos de covarianza de Rfam y es lo que los anotadores
completos usan para esto.

**El resultado, dicho sin adornos: barrnap no rescató ninguna copia.** Al
ejecutarlo sobre los genomas sin anotación, lo que encuentra en ellos son trozos
de 500 a 700 nt, no copias de 1500. La razón es del ensamblado, no de la
herramienta: en un ensamblado fragmentado las repeticiones de rRNA colapsan y el
16S queda partido entre contigs. El filtro de longitud los descarta, y hace bien.

**Lo que sí recuperó cuatro genomas fue otra cosa: el umbral.** Midiendo las
3547 copias anotadas del conjunto —mediana 1503 nt, el 98,9 % entre 1450 y
1550— se vio que el límite inferior de 1400 dejaba fuera copias legítimas de
**1398 y 1399 nt**, recortadas uno o dos nucleótidos por la predicción. Bajarlo a
1350 las admite sin dar entrada a los fragmentos reales, que en los casos vistos
no pasan de 1186 nt.

| | Genomas con copia completa |
|---|---|
| Antes | 316 / 329 |
| Con el umbral a 1350 | **320 / 329** |
| Aportación de barrnap | **0** |

**Dónde barrnap sí resultó útil, aunque no fuera para lo que se añadió.** Los
fragmentos que descarta el diseño sirven para responder una pregunta distinta:
¿está el sitio del crRNA en esos aislados? Para eso no hace falta la copia
entera. De los 9 genomas sin copia completa, **el sitio está presente en 8**:

> **Cobertura efectiva del sitio: 328 de 329 genomas.**

El amplicón completo no se confirma en ninguno de esos 8, pero no porque falte:
los contigs están cortados justo donde van los partidores. Es una limitación del
ensamblado, no del diseño.

**Decisión.** Se mantiene `barrnap` como respaldo, por dos razones: hace esa
verificación, que mejora la cifra de cobertura que se puede defender, y servirá
para ensamblados futuros que estén mejor cerrados pero sin anotar. Es opcional:
si no está instalado, el módulo lo dice y sigue con los genomas anotados.

**Conviene no confundir las dos cifras.** 320 de 329 es el conjunto sobre el que
se mide la conservación, que es lo que debe usarse para diseñar. 328 de 329 es la
cobertura del sitio, que es lo que importa para saber a cuántos aislados
detectaría el control. La primera es más conservadora a propósito.

---

## D33 — El control del 16S contrastado con el catálogo de cepas tipo

**Estado:** resuelta — cierra la brecha que D23 dejaba abierta, con un resultado
que obliga a corregirla

**Por qué hacía falta.** El control interno se diseñó sobre el 16S y se validó
contra 29 especies de exclusión. Para el gen más conservado de la bacteria eso es
poco: 29 especies no dicen nada sobre las miles que viven en un intestino. D23
dejó anotado que antes de sintetizar había que contrastarlo con un catálogo
amplio.

**Con qué se contrastó.** `16S_ribosomal_RNA` de NCBI, la base curada de
secuencias de 16S de cepas tipo de bacterias y arqueas: **27.657 secuencias**. Se
eligió esta y no un catálogo metagenómico porque está curada por cepa tipo, es
decir, cada entrada tiene una identificación taxonómica fiable, que es lo que
hace falta para nombrar a los que den señal. Queda automatizado en el módulo 15.

**La pregunta correcta.** No cuántas especies comparten *algún* tramo —en un gen
así siempre serán miles— sino cuántas llevan **a la vez** el sitio del crRNA y
los dos partidores, que son las únicas que podrían dar señal completa.

| Elemento | Especies con alineamiento parcial | Con coincidencia exacta |
|---|---|---|
| Sitio del crRNA (28 nt) | 3447 | **5** |
| Partidor directo | 20720 | **8567** |
| Partidor reverso | 2253 | **7** |

**El resultado que importa: tres especies llevan los tres elementos.**

> *Clostridioides difficile*, ***Asaccharospora irregularis*** y
> ***Romboutsia hominis***.

Admitiendo un desajuste en cualquiera de los tres, se suman *Intestinibacter
bartlettii*, *Peptacetobacter hiranonis* y *Peptacetobacter hominis*: **seis en
total**. Todas son Peptostreptococcaceae, la familia de *C. difficile*, lo que
era de esperar y confirma que el resultado no es un artefacto.

**Por qué esto importa clínicamente.** *Romboutsia hominis* no es una bacteria
ambiental cualquiera: es *"the first human gut-derived representative of the
genus Romboutsia, isolated from ileostoma effluent"* (Gerritsen et al. 2018,
doi:10.1099/ijsem.0.003012). Vive en el intestino humano, que es justo la muestra
donde se busca *C. difficile*. Un crRNA que no la distingue no puede presentarse
como confirmación de especie.

**Consecuencia sobre el diseño.** Ninguna sobre el control en sí: sigue siendo
válido y necesario como **control de la reacción**, y para esa función el
resultado es inmejorable —el partidor directo cubre 8567 especies de 1491
géneros, así que cualquier muestra fecal dará señal y una ausencia significa
fallo de extracción o inhibición, no un negativo verdadero. Lo que se retira es
la **segunda función** que D23 le atribuía.

**Y por qué eso no abre un hueco.** Porque la confirmación de especie ya está
cubierta, y mejor, por **tpiA** (D28): un gen de copia única, marcador validado
para este fin (Lemee et al. 2004, doi:10.1128/JCM.42.12.5710-5714.2004), con
cobertura de 329/329 en el conjunto de diseño y 150/150 en la validación
independiente. La función no se pierde; cambia de blanco a uno que sí la
sostiene.

**Lección de método.** El contraste se hizo porque la propia decisión que
proponía el diseño anotó su punto débil en lugar de darlo por bueno. Conviene que
las decisiones de este repositorio sigan declarando qué les falta comprobar.

---

## D34 — Cobertura por grupos de secuencia, no por clado

**Estado:** resuelta — comprobación añadida (módulo 16) y superada

**El problema que plantea la literatura.** El módulo 02 agrupa los aislados por
clado y el 06 diseña sobre el conjunto completo, pero ninguno responde una
pregunta que dos trabajos de 2020 plantean expresamente para *tcdB*: si el sitio
de cada crRNA cubre la diversidad real del gen, que **no sigue la filogenia de la
cepa**.

Shen et al. (*Commun Biol* 3:347, doi:10.1038/s42003-020-1078-y, PMID 32620855)
subtipifican TcdB sobre 3.269 genomas y concluyen que *"the distribution of TcdB
subtypes was not completely aligned with the phylogeny of C. difficile"*, porque
los genes *tcdB* *"not only frequently mutate, but also continuously transfer and
exchange among C. difficile strains"*. Mansfield et al. (*PLoS Pathog*
16:e1009181, doi:10.1371/journal.ppat.1009181, PMID 33370413), sobre 8.839
genomas, describen que *"TcdB has diversified through extensive homologous
recombination throughout its entire sequence"*, mientras que TcdA varía sobre
todo en el número de repeticiones de su región C-terminal. Los mismos autores
escriben que *"toxin sequence variation poses major challenges for the
development of diagnostic assays"*, que es exactamente el riesgo que este
pipeline tiene que descartar.

**La consecuencia concreta.** Seleccionar genomas por clado no garantiza haber
cubierto la diversidad de *tcdB*. Una cobertura global del 99 % podría esconder
un grupo de secuencia entero sin el sitio.

**Qué se añadió.** El módulo 16 agrupa los aislados por **identidad de
nucleótidos del propio gen** —Jaccard de 21-meros ≥ 0,90, sin mirar la
tipificación— y mide la cobertura del sitio dentro de cada grupo. Un grupo entero
sin el sitio se avisa aunque sea pequeño, porque es un punto ciego y no un
redondeo.

**Resultado:**

| Gen | Secuencias | Grupos | Grupos cubiertos por completo | Cobertura |
|---|---|---|---|---|
| *tpiA* | 329 | 13 | **13/13** | 100,0 % |
| *tcdC* | 269 | 6 | **6/6** | 100,0 % |
| *tcdA* | 242 | 4 | **4/4** | 100,0 % |
| *cdtB* | 112 | 4 | **4/4** | 100,0 % |
| *cdtA* | 111 | 3 | **3/3** | 100,0 % |
| *tcdB* | 274 | 8 | 6/8 | 99,3 % |

Ningún punto ciego. En *tcdB*, que es el gen que la literatura señala como más
recombinante, los dos grupos que fallan son **secuencias únicas**, no linajes: 272
de 274 llevan el sitio. *tpiA* se reparte en trece grupos y los cubre todos, lo
que refuerza su papel como marcador de especie (D28).

**Lo que este módulo no hace.** No reproduce ninguno de los dos esquemas de
subtipos publicados, y conviene decir por qué. Son clasificaciones de
**aminoácidos** y **no son intercambiables**: Shen define B1-B8 sobre 3.269
genomas; Mansfield, B1-B12 sobre 8.839. Cualquier subtipo que se declare debe
nombrar su esquema. Aquí se mide diversidad de **nucleótidos**, que es sobre lo
que actúan el crRNA y los partidores, de modo que los grupos de este módulo no
equivalen a subtipos y no deben presentarse como tales.

---

## D35 — Calidad de los ensamblados: se audita, no se recorta

**Estado:** resuelta — auditoría añadida al módulo 01, conjunto intacto

**Qué se añadió y por qué.** NCBI Datasets publica, por ensamblado y sin coste
alguno, dos métricas que hasta ahora el pipeline ignoraba: `checkm_info`
—completeness y contamination, calculadas con CheckM v1.2.4 usando el conjunto de
marcadores de la propia especie— y
`average_nucleotide_identity.taxonomy_check_status`, que indica si la
identificación taxonómica del ensamblado concuerda con su ANI frente a los
genomas tipo. Se consultan ahora en el módulo 01 y se guardan en
`calidad.tsv`. No hace falta instalar CheckM para tenerlas.

**Lo que dicen del conjunto.** De los 329 ensamblados, **15 no pasarían un filtro
habitual** (completeness < 95 %, contamination > 5 % o ANI distinto de `OK`).
Entre ellos, cuatro tienen la comprobación taxonómica por ANI en **`Failed`**, lo
que significa que su identificación como *C. difficile* es dudosa, y uno baja a
**84,2 % de completeness**. La mediana del conjunto, en cambio, es buena:
completeness 98,89 % y contamination 0,40 %.

**La decisión: no se recorta el conjunto.** La razón no es comodidad, es que se
midió el efecto y no hay ninguno:

| Gen | Con los 329 | Excluyendo los dudosos |
|---|---|---|
| *tpiA* | 329/329 | 316/316 |
| *tcdC* | 269/269 | 264/264 |
| *tcdA* | 242/242 | 241/241 |
| *cdtB* | 112/112 | 109/109 |
| *cdtA* | 111/111 | 108/108 |
| *tcdB* | 272/274 | 266/267 |

Ninguna cobertura cambia de forma apreciable. Y hay un argumento de fondo:
recortar el conjunto **mejoraría las cifras sin hacerlas más ciertas**, porque
reduce el denominador. Un ensamblado incompleto que *sí* lleva el sitio del
crRNA es evidencia perfectamente válida de que ese sitio existe en esa cepa; la
incompletitud solo puede hacer perder sitios, no inventarlos. Mantener el
conjunto es, por tanto, el criterio conservador.

**Un detalle que la auditoría sí explica.** De los dos ensamblados de *tcdB* que
no llevan el sitio del crRNA, **uno —`GCF_945861085.1`— es precisamente uno de
los cuatro con ANI en `Failed`**. Es decir, parte del único fallo de cobertura
del panel probablemente no es variación biológica de *C. difficile* sino un
problema del ensamblado o de su identificación. La cifra honesta sigue siendo
272/274, pero ahora se sabe qué hay detrás de los dos.

**Qué queda declarado.** Las métricas se publican en `calidad.tsv` para que quien
revise el diseño pueda aplicar el filtro que prefiera y ver por sí mismo que las
conclusiones no dependen de esa elección. Eso es preferible a tomar la decisión
por él sin decírselo.

---

## D36 — Composición de los partidores en un genoma al 28,9 % de GC

**Estado:** resuelta — se mide y se avisa; el panel no cambia, y se explica por
qué

**El punto de partida.** Una revisión bibliográfica señaló dos cosas sobre los
partidores de RPA en este organismo. La primera: **no existe fuente primaria que
explique por qué la RPA falla en moldes ricos en AT**; las reglas que circulan
—GC del 30 al 60 %, evitar por debajo del 30 %— son material de fabricante, no
resultado publicado. La segunda, que sí es verificable y más útil: **ninguna de
las herramientas de diseño de partidores RPA al uso filtra homopolímeros por
defecto**, y en un genoma al 28,9 % de GC los tramos poli-A y poli-T son
frecuentes.

**Qué hay en el panel.** Medido sobre la parte que hibrida, sin contar el
promotor T7:

| | Panel | Los 40 diseños |
|---|---|---|
| Partidores por debajo del 30 % de GC | **4 de 12** | 35 de 40 diseños |
| Con un homopolímero de 5 bases o más | **3 de 12** | 15 de 40 diseños |
| Homopolímero más largo | 6 nt | — |

El partidor más expuesto es `cdtA_rv1`: 25,0 % de GC **y** un tramo de seis bases
iguales.

**Por qué no se usa como filtro.** El umbral del pipeline ya era `[0.2, 0.7]`,
más permisivo que el de los fabricantes (0,30) y que el del propio ADAPT (0,35).
Subirlo al 30 % dejaría sin partidores a buena parte de un genoma que está al
28,9 %: sería exigir al diseño una composición que el organismo no tiene. Lo que
se hizo fue medirlo, avisarlo y usarlo como desempate.

**Dónde va el desempate, y por qué ahí.** Por delante del plegado del crRNA, lo
que puede parecer contraintuitivo y tiene una razón concreta: el plegado predicho
corresponde al **RNA libre**, y la enzima impone su propia conformación al repeat
al unirlo, de modo que una predicción mala puede no tener consecuencia alguna. La
amplificación por RPA, en cambio, ocurre **sin ninguna proteína que corrija** un
partidor al 25 % de GC o con seis bases iguales seguidas. Y por detrás de
cobertura y margen, que es lo que decide el resultado.

**El panel no cambia, y el motivo es el correcto.** Existen alternativas de
composición perfecta, pero todas pierden en un criterio superior:

| Gen | Elegido | Alternativa mejor compuesta | Por qué pierde |
|---|---|---|---|
| *cdtA* | r2: 111/111, margen 8 | r4: 0 GC bajos, homopolímero 4 | 110/111: un genoma menos |
| *cdtB* | r1: 112/112, margen 10 | r7: composición perfecta | margen 6 frente a 10 |
| *tcdA* | r3: 242/242, margen 10 | r8 | 178/242 |
| *tcdB* | r3: 272/274, margen 3 | r2 | 74/274 |
| *tcdC*, *tpiA* | — | ninguna | — |

Sacrificar cobertura o margen de especificidad por la composición de un partidor
sería un mal negocio, y el orden de criterios lo impide. El caso de *cdtA* es el
único discutible: se acepta un homopolímero de seis bases a cambio de **un solo
genoma** de cobertura. Queda anotado por si el laboratorio prefiere la otra
opción, que es una decisión legítima.

**Lo que esto aporta, siendo exactos.** No un panel distinto, sino que quien
encargue los oligos sepa de antemano cuáles son los cuatro partidores que caen
por debajo de la recomendación del fabricante y cuál lleva el tramo largo. Si
alguno falla en el piloto, el primer sospechoso ya está señalado y no habrá que
buscarlo.

---

## D37 — Si algún día se usa UHGG como base de exclusión, hay que podarla

**Estado:** anotada por adelantado; no afecta al pipeline actual

**Por qué se escribe esto ahora.** La base de exclusión actual son 29 especies
elegidas a mano, listadas en `exclusion_species` del fichero de configuración, y
una mejora evidente es sustituirla por un catálogo de
microbiota intestinal humana. El candidato natural es **UHGG**, de MGnify: la
versión 2.0.2 ofrece 4.744 representantes de especie, que es un tamaño manejable.
Antes de hacerlo hay que saber una cosa que no es obvia.

**La trampa.** **UHGG contiene *Clostridioides difficile***. Hay dos clústeres:

- `MGYG000002369` — *s__Clostridioides difficile*, 377 genomas
- `MGYG000002370` — *s__Clostridioides difficile_A*, la segunda especie en que
  GTDB divide el taxón

Usarla tal cual como base de exclusión haría que **todas** las guías del panel
parecieran inespecíficas, porque estarían acertando sobre su propio blanco. El
fallo no daría error: daría un resultado limpio y equivocado, que es la peor
clase de fallo. Hay que eliminar **los dos** clústeres, no solo el primero.

**Lo que además conviene hacer.** La exclusión debería **cambiar según el gen
blanco**, porque los organismos peligrosos no son los mismos:

- Para los genes de toxina, los que importan son los portadores de homólogos de
  las toxinas clostridiales grandes —*Paeniclostridium sordellii* (TcsL, TcsH),
  *Clostridium perfringens* (toxina iota), *Clostridium novyi* (TcnA)—, que son
  taxonómicamente lejanos pero llevan los homólogos de nucleótido más próximos.
  Los tres están ya en la base actual, y el módulo 08 detecta precisamente a
  *P. sordellii* frente a *tcdB*, lo que confirma que el panel actual apunta
  donde debe.
- Para blancos ribosómicos mandan los vecinos taxonómicos, y para eso el módulo
  15 ya usa las 27.657 cepas tipo de NCBI, que es mejor instrumento que UHGG.

**Estado actual.** No se ha migrado. La base de 29 especies cubre las dos
categorías que la literatura señala y el panel pasa sus comprobaciones. Esta
decisión existe para que, el día que se amplíe, la poda no se olvide.

---
## D38 — Validación contra todo RefSeq: tres errores de medida y un panel mejor

**Estado:** aplicada — módulo 17; el panel cambia en tres genes y sus fallos se
reducen a la mitad

**El punto de partida.** El pipeline diseñaba sobre 329 genomas y validaba sobre
150 más. De los 38.624 ensamblados públicos de la especie estaba usando el 1 %.

**Qué conjunto, y por qué no los 38.624.** De esos, **34.455 son contigs**:
ensamblados de vigilancia fragmentados, en los que un gen puede quedar partido
entre dos. Contarlos como fallo del diseño sería atribuir al crRNA un defecto del
ensamblado. El conjunto correcto es **RefSeq**: 3.547 ensamblados curados, de los
que **3.514 pasan** el filtro de calidad (completitud ≥ 95 %, contaminación
≤ 5 %, verificación taxonómica por ANI correcta). Descontando los ya usados
quedan **3.207 genomas nuevos**, diez veces el conjunto de diseño.

**La medición no necesita anotación**, basta buscar el sitio en las dos hebras,
pero sí necesita un denominador correcto, y ahí estuvo la dificultad. Un genoma
puede no dar señal porque **el gen no está** —cepa no toxigénica, o sin el locus
binario—, que no es un fallo, o porque **el gen está y el sitio cambió**, que sí
lo es. Separarlos bien costó tres intentos, y conviene dejar escrito por qué,
porque las tres versiones daban resultados plausibles y dos eran falsas.

**Error 1: cada diseño medido contra su propio denominador.** La primera versión
daba por presente el gen si el diseño que se estaba midiendo encontraba su sitio
o su partidor. Así cada diseño se mide contra un denominador distinto, y sale
favorecido precisamente el que menos genomas reconoce, porque los que no
reconoce no entran en su denominador en lugar de contar como fallo. Con ese
método *cdtB* r6 daba **100,00 %** y parecía el mejor del gen. Con denominador
común tiene cuatro fallos y hay seis diseños mejores.

**Error 2: unión de sondas.** La segunda versión tomaba el gen por presente si
**cualquier** diseño del gen lo encontraba. Basta entonces un diseño cuyo sitio
aparezca fuera del gen para inflar el denominador de todos los demás, y con
*cdtB* ocurre: su diseño r10 acierta en el 92 % de los genomas cuando la toxina
binaria está en una cuarta parte de las cepas. Resultado: coberturas del 31 % en
diseños correctos.

**Error 3: la mayoría, y un partidor contado diez veces.** La tercera versión
pedía mayoría de las sondas, con dos defectos. Con dos candidatos, «mayoría»
equivale a unanimidad, y por eso *tpiA* —housekeeping, presente en casi todas las
cepas— salía ausente en 291 genomas. Y el recurso al partidor cuando ningún sitio
aparece contaba **un voto por candidato**, cuando todos los candidatos de un gen
comparten el partidor del panel: diez votos de golpe, suficientes para declarar
presente un gen del que no aparece ni un solo sitio. Eso inflaba el denominador
de *cdtB* en 65 genomas. Se comprobó descargándolos: **65 de 67 no tienen ningún
sitio de *cdtA* ni de *cdtB***, es decir, no llevan el locus binario.

**El criterio que quedó.** El gen está si lo encuentran **al menos un tercio** de
las sondas del gen, nunca menos de una, y el recurso al partidor cuenta **una
vez**. Es robusto a los dos extremos: ni exige unanimidad con pocos candidatos,
ni deja que un diseño anómalo decida por los demás. La comprobación de que
funciona es que *cdtA* y *cdtB*, que van en el mismo locus, dan ahora
denominadores casi iguales —725 y 730— cuando antes diferían en 70.

**El panel resultante, y lo que cambia:**

| Gen | Antes | Fallos | Horquilla | | Ahora | Fallos | Horquilla | Margen |
|---|---|---|---|---|---|---|---|---|
| *cdtA* | r2 | 2 | 0,444 | → | **r5** | **0** | **1,000** | 5 |
| *cdtB* | r1 | 27 | 1,000 | → | **r7** | **2** | 1,000 | 6 |
| *tcdB* | r3 | 58 | 1,000 | → | **r7** | **38** | 1,000 | 3 |
| *tcdA* | r3 | 2 | 1,000 | = | r3 | 2 | 1,000 | 10 |
| *tcdC* | r2 | 5 | 1,000 | = | r2 | 5 | 1,000 | 8 |
| *tpiA* | r1 | 0 | 1,000 | = | r1 | 0 | 1,000 | 6 |

**Los fallos del panel pasan de 94 a 47**, y las seis horquillas quedan intactas,
cuando antes la de *cdtA* estaba degradada a 0,444.

**Un ajuste del criterio de selección, con fundamento.** La cobertura a escala
entra por delante de todo lo demás, en tramos de medio punto para que una
diferencia de uno o dos genomas no sacrifique especificidad. Y el margen de
especificidad se **satura en 5**: por encima de cuatro o cinco desajustes ningún
modelo publicado de Cas13a distingue nada —Gootenberg demuestra discriminación
con dos, uno sintético y uno natural, y el modelo de Leski se entrena sobre cero
a cuatro—, de modo que un margen de 9 no es mejor que uno de 8 en ningún sentido
medible. Tratarlos como distintos hacía que una unidad de holgura sobrante
pesara más que un homopolímero de cinco bases en un partidor, que sí tiene efecto
conocido. Con la saturación, *cdtB* elige r7, el único diseño del gen con
composición de partidores impecable: ninguno por debajo del 30 % de GC y ningún
tramo de más de tres bases iguales.

**Un fallo del pipeline que esto destapó.** Al entrar en el panel un diseño con
**dos variantes de partidor reverso** —que difieren en un nucleótido, porque la
población tiene las dos—, el módulo 12 declaró inválido el molde sintético de
*tcdB*. No lo era: el molde se construye de una cepa, que lleva una de las dos, y
el módulo comprobaba siempre la primera. Ahora exige que **alguna** esté
completa. El fallo llevaba ahí desde el principio, sin manifestarse porque ningún
diseño del panel anterior tenía más de una variante.

**Estado.** 6 crRNA de 64 nt, todos con la repetición directa; 13 partidores
—uno más, por la segunda variante de *tcdB*—; 10 moldes sin fallos; 31 pruebas en
verde.


---

## D39 — Un mismo error, tres veces: una sonda no basta como evidencia

**Estado:** corregido en los módulos 12, 14 y 17

**El patrón.** Al llevar la validación a escala apareció tres veces el mismo
error, con tres disfraces, y conviene dejarlo escrito porque es fácil de repetir
y no da ningún síntoma: **decidir un hecho biológico con una sola sonda**.

| Dónde | Qué se decidía con una sonda | Qué salía mal |
|---|---|---|
| Módulo 12 | si el molde sintético contiene el partidor | declaraba inválido un molde correcto, porque comprobaba solo la primera de las dos variantes del partidor y la cepa del molde lleva la otra |
| Módulo 14 | si un ensamblado lleva el gen | una de las cuatro anclas de *cdtA* aparece en 111 de los 150 ensamblados cuando el gen está en 40, y por sí sola metía 71 genomas sin el gen en el denominador: la cifra caía de 1,000 a 0,36 |
| Módulo 17 | si un genoma lleva el gen | el recurso al partidor contaba un voto por cada candidato cuando todos comparten el mismo, y diez votos de golpe daban por presente un gen del que no aparece ni un solo sitio: 65 genomas sin locus binario contados como fallos de *cdtB* |

**Por qué no se ve.** En los tres casos el resultado es plausible. Un molde que
«falla» una comprobación, una cobertura de 0,36 en un gen accesorio, un gen
accesorio presente en más cepas de lo esperado: ninguna de las tres cifras grita
que algo va mal. La primera versión de la medida a escala llegó incluso a dar
**100,00 %** a un diseño que, medido bien, es el séptimo de diez de su gen.

**La regla que queda.** Donde se decide si algo está presente, se exige
**concurrencia**: dos anclas en el módulo 14, un tercio de las sondas en el 17,
cualquiera de las variantes en el 12. Y los oligos del propio diseño no sirven
como evidencia de que el gen está, porque un tramo de 30 nt puede aparecer fuera
de su gen y porque hace la medida circular.

**Cómo se comprueba que ahora está bien.** Tres contrastes, ninguno de ellos
basado en la propia medida:

- *cdtA* y *cdtB* van en el mismo locus, de modo que sus denominadores deben ser
  casi iguales: lo son, 725 y 730, cuando antes diferían en setenta.
- La toxina binaria debe aparecer en torno a una cuarta parte de las cepas: sale
  en el 23 % de los ensamblados de RefSeq y en 40 de los 150 del holdout.
- *tpiA* es housekeeping y debe estar en prácticamente todos: 3.198 de 3.207.

**Efecto sobre las cifras publicadas.** El holdout pasa a 1,000 en cinco de los
seis genes y 0,992 en *tcdB*, y el amplicón de *tcdB* pasa de encontrarse en 0 de
los 150 ensamblados a encontrarse en 127, que era el mismo error del separador
corregido en el módulo 12.

---

## D40 — El crRNA discriminante, medido con el segundo modelo de LwaCas13a

**Estado:** aplicada — el módulo 10 reporta los descriptores; el diseño no cambia

**Por qué este modelo y no otro.** Solo existen dos modelos de actividad
entrenados sobre **LwaCas13a**, que es la enzima de este ensayo: el de ADAPT, que
el pipeline ya usa para diseñar, y el de Leski et al. 2023, un clasificador
RuleFit de 95 % de exactitud y AUC 0,97 sobre actividad colateral
(doi:10.1038/s41598-023-33494-4, PMID 37081092). Todo lo demás que circula
—cas13design, TIGER, DeepCas13— está entrenado sobre **RfxCas13d**, que es otro
ortólogo, y no sirve aquí.

**Qué mide ese modelo.** Según el trabajo, los descriptores que más pesan en que
un par guía-blanco dé señal son, por orden: el **número de desajustes**; el
**rango intercuartílico de sus posiciones**, donde 14 significa reparto uniforme
a lo largo del spacer y apartarse de 14 significa que están agrupados; la
**posición del desajuste más cercano al extremo 5'**; y la **identidad del
nucleótido en el primer sitio flanqueante del protoespaciador**.

**El crRNA discriminante de *tcdC*, medido así:**

| | Frente a su propio alelo (RT027) | Frente al otro alelo |
|---|---|---|
| Desajustes | 1, el sintético | 2 |
| Posición del más 5' | 5 | 3 |
| Distancia entre extremos | — | 2 |
| IQR | — | **1,0**, frente a 14 |
| PFS #1 | A | A |

El PFS es favorable: LwaCas13a prefiere que ese nucleótido no sea G. Y no hay
tres desajustes seguidos en la región semilla, configuración con la que, en ese
trabajo, **ningún par dio señal positiva**.

**El hallazgo que importa.** El trabajo sitúa las regiones del spacer que más
pesan, y una de ellas es la **5-8**, que identifica como *"the HEPN-nuclease
switch 5-8 region responsible for inducing collateral RNase activity"*. El
desajuste sintético de este diseño está en la **posición 5**, es decir, dentro de
ese interruptor.

Eso no contradice la regla de Gootenberg que lo puso ahí (D10): la explica. La
posición 5 funciona para discriminar precisamente porque toca el mecanismo que
genera la señal, de modo que un desajuste la rebaja y dos la suprimen. Pero tiene
una consecuencia que conviene tener escrita antes del experimento: **el diseño
rebaja también la señal de su propio blanco**, no solo la del alelo que quiere
excluir. Cuánto, no lo dice ningún cálculo. Si en el piloto la señal del RT027
resulta demasiado baja, el primer parámetro que conviene mover es la posición del
desajuste sintético, hacia fuera de la región 5-8 y sin entrar en la semilla
central 8-16.

**Lo que no se hace, y por qué.** No se predice actividad con este modelo. Está
entrenado sobre un virus —Lassa—, igual que el de ADAPT, y no se publica en forma
directamente utilizable. Lo que el módulo hace es dejar escritos los descriptores
con los que se mediría y avisar de en qué regiones críticas caen los desajustes,
que es información accionable sin fingir una predicción que no se tiene.

---

## D41 — Amplificación in silico: lo que el análisis oligo a oligo no ve

**Estado:** aplicada — módulo 18; aparece un amplicón inespecífico real y se
demuestra que no daría señal

**El hueco.** El módulo 08 comprueba que **cada oligo por separado** no se
parezca a nada de la base de exclusión, y el panel lo pasaba. Pero una RPA no
amplifica por un oligo: amplifica cuando **dos** caen en el mismo molde,
enfrentados y a una distancia que la polimerasa recorre. Dos oligos que
individualmente parecen inocuos pueden formar entre ellos un amplicón en un
organismo que no es el blanco, y esa comprobación no estaba.

**Por qué no se usa isPcr.** Es la herramienta habitual —la emplea PathoGD, por
ejemplo— y no está disponible en los canales de conda de este entorno, pero el
motivo de fondo es otro: **isPcr simula una PCR**. Exige coincidencia casi exacta
en el extremo 3' porque es lo que la Taq necesita para extender. La RPA trabaja
con recombinasa, tolera más desajustes y no depende de esa coincidencia terminal,
de modo que isPcr daría una respuesta optimista. El módulo usa BLAST con umbral
laxo —80 % de identidad sobre al menos tres cuartos del oligo— e impone después
las condiciones geométricas, que es lo que la reacción exige de verdad:
orientación convergente y menos de 1.000 nt entre los dos sitios, el límite que
el fichero de configuración ya fijaba para amplicones espurios.

**Lo que encuentra.** De los 13 partidores del panel, 21 sitios en 12 secuencias
de la base de exclusión, y **un amplicón posible**: los dos partidores del
marcador de especie amplificarían 92 nt en *Romboutsia ilealis* con un 96,9 % de
identidad. Ese organismo está en la base de exclusión precisamente por ser un
comensal intestinal, y el módulo 08 no lo detectaba porque ninguno de los dos
oligos, por separado, pasa su umbral.

**Por qué no invalida el panel, y cómo se comprueba.** Un falso positivo necesita
que fallen **las dos capas**: que la RPA amplifique y que el crRNA reconozca lo
amplificado. El módulo mide la segunda, en vez de suponerla: el sitio del crRNA
tiene **5 desajustes** en ese organismo, repartidos a lo largo de las 28
posiciones y no agrupados en un extremo. Con cinco desajustes Cas13a no corta
—la discriminación descrita por Gootenberg opera con uno o dos, y el modelo de
Leski se entrena sobre cero a cuatro—, de modo que **la reacción amplificaría sin
dar señal**.

Lo que sí implica, y queda anotado para el piloto: si *R. ilealis* es abundante
en una muestra fecal, **consumiría partidores del control de especie** sin
producir señal, lo que puede rebajar su sensibilidad justo en las muestras más
cargadas. Es un efecto de competencia, no de especificidad, y se detecta en el
piloto comparando la señal del control entre muestras.

**Dímeros.** Se evalúan los 91 pares de oligos del panel con primer3, el oligo
consigo mismo incluido. El más estable es un partidor consigo mismo, con ΔG de
−9,68 kcal/mol y Tm de 32,6 °C. **No se descarta ninguno**: las reglas de ΔG que
circulan son de PCR y no hay umbral validado para RPA, que trabaja a 37-42 °C con
proteínas de unión a hebra simple que alteran por completo el equilibrio. Lo que
el módulo hace es ordenarlos y nombrar los más estables, para que el laboratorio
sepa cuál mirar primero si una reacción da señal sin molde.

---

## D42 — Parálogos: la pregunta de pangenoma que este panel necesitaba

**Estado:** aplicada — módulo 19; se mide en vez de instalar un pangenoma entero

**El hueco.** Todo el análisis de especificidad miraba **hacia fuera**: los oligos
contra otras especies (módulo 08) y los pares de partidores contra ellas (módulo
18, D41). Faltaba mirar hacia dentro. Si *C. difficile* lleva en su propio genoma
un parálogo de un gen blanco, un crRNA podría reconocer las dos copias, y entonces
la señal de ese canal ya no significa lo que el panel dice.

La pregunta no era ociosa. *tcdA* y *tcdB* son parálogos reconocidos: las dos son
glucosiltransferasas grandes de la misma familia y comparten arquitectura de
dominios. Y *cdtA* y *cdtB* son los dos componentes de una toxina binaria con
homólogos descritos en otras especies de *Clostridium*.

**Por qué no se instaló Panaroo ni PPanGGOLiN.** Panaroo no está en los canales de
conda de este entorno; PPanGGOLiN sí. Pero el motivo de fondo es que lo que
aportarían aquí no compensa lo que cuestan. Ambos exigen **reanotar el conjunto
entero** y devuelven una clasificación —persistente, concha, nube— que este
pipeline ya tiene medida directamente y con más genomas: el marcador de especie
aparece en 329 de 329 genomas del diseño y en 3.198 de 3.198 de la validación a
escala (D38), y los genes de toxina en los subconjuntos que la biología predice.
Lo que esas herramientas añadirían sobre eso es precisamente la detección de
parálogos, y eso se mide sobre las secuencias sin anotación intermedia. Se hace
así, y queda dicho que la clasificación del pangenoma se obtuvo por otra vía.

**Primer resultado, y es el inesperado.** Ningún par de genes blanco alcanza el
70 % de identidad de nucleótido sobre 100 nt o más —tampoco *tcdA* con *tcdB*.
Son parálogos a nivel de proteína y de arquitectura de dominios, pero a nivel de
nucleótido han divergido lo bastante como para que un BLAST permisivo no los
empareje. Para un ensayo que trabaja sobre RNA, que es lo que aquí importa, esa
divergencia es la que cuenta.

**Segundo resultado, el que decide.** Lo que importa no es si los genes se
parecen, sino si **algún crRNA del panel reconoce un gen que no es el suyo**. Se
miden los 48 pares posibles de crRNA contra gen ajeno:

| crRNA | gen mirado | Desajustes mínimos |
|---|---|---|
| *tcdB* | *cdtB* | 7 |
| *tcdC* | *cdtB* | 8 |
| *tcdC* | *tcdE* | 8 |

El mínimo sobre los 48 pares es de **7 desajustes**. El pipeline exige 3 frente a
otras especies (`min_margen_spacer`) y avisa por debajo de 5
(`max_mismatches_spacer`), de modo que 7 queda holgadamente por encima de ambos
umbrales. Con esa distancia Cas13a no corta: **la señal de cada canal significa lo
que el panel dice que significa.**

**Nota sobre los umbrales.** La primera versión de este módulo avisaba por debajo
de 8, un número que no salía de ninguna parte: lo había elegido yo. Con él, el par
*tcdB*/*cdtB* disparaba una alarma falsa. Los umbrales se leen ahora del fichero
de configuración, que es donde el resto del pipeline los tiene, y no se vuelven a
escribir a mano en cada módulo.

---

## D43 — Reproducibilidad: versiones, accesiones, fecha y una métrica comparable

**Estado:** aplicada — módulo 20, y la métrica de ADAPT añadida al módulo 14

**Lo que faltaba para que otro pueda repetir esto.** Un diseño in silico no es
reproducible por tener el código publicado. Hacen falta tres cosas más, y ninguna
estaba escrita: las **versiones exactas** de las herramientas que lo produjeron,
la lista de **accesiones** sobre las que se calculó, y la **fecha** en que se
descargaron, porque las bases públicas crecen y el mismo comando, mañana, no
devuelve el mismo conjunto. Sin la fecha, la cifra de cobertura no se puede
reproducir ni refutar.

El módulo 20 escribe las tres, más la huella SHA-256 de los ficheros que definen
el resultado y el commit del código, con aviso si hay cambios sin confirmar:

| | |
|---|---|
| ADAPT | v1.6.0 (en su propio entorno, D06) |
| MAFFT | 7.526 |
| BLAST+ | 2.17.0+ |
| ViennaRNA (RNAfold, RNAplfold) | 2.8.0 |
| primer3 | 2.6.1 (core), 2.4.0 (python) |
| seqkit / datasets / barrnap | 2.14.0 / 18.44.1 / 1.10.5 |
| Biopython | 1.88 |
| Genomas | 329 accesiones, descargadas hasta 2026-12-23 |

No sustituye a un contenedor ni a un depósito con DOI: los prepara. Lo que
escribe es exactamente lo que hay que archivar o citar.

**Una métrica que se pueda comparar.** El pipeline medía su cobertura con un
criterio propio. ADAPT, que es la herramienta que diseñó las guías, reporta la
suya como **fracción de genomas detectados con un objetivo del 85 % o más**
(Metsky 2022). El módulo 14 contrasta ahora las dos, de modo que la cifra del
holdout sea legible para quien conozca ADAPT y no solo para quien lea este
repositorio: **los 6 de 6 genes alcanzan ese objetivo** en los 150 ensamblados
independientes, con el más bajo en 0,992.

**Lo que esto no arregla.** Las versiones quedan registradas, no fijadas: el
módulo las lee, no las impone. Fijarlas de verdad exige un contenedor o un
fichero de entorno resuelto, y eso es trabajo de empaquetado, no de diseño.

---

## D44 — Un segundo crRNA para *tcdB*, dentro del amplicón que ya se amplifica

**Estado:** propuesta, con los filtros del panel pasados; integrarla al panel es
decisión del laboratorio

**El hueco.** Tres aislados de 274 no llevan el sitio de *tcdB* del panel, y son
los que mantienen su cobertura en 98,9 % mientras los otros cinco genes están en
100 %. Pertenecen a dos grupos de subtipo que el módulo 16 ya señalaba.

**Por qué un cóctel definido y no una base degenerada.** No existe ninguna
evaluación publicada de posiciones degeneradas en crRNA de Cas13a. Una posición
degenerada en un oligo sintetizado es físicamente una mezcla con estequiometría
descontrolada y sin predicción de actividad por miembro, de modo que el miembro
más débil fija el límite de detección sin que se sepa cuál es. Dos oligos
separados tienen cada uno su actividad y su cobertura conocidas.

**La restricción que se impuso, y por qué.** El módulo busca el segundo sitio
**solo dentro del amplicón que el panel ya amplifica**. Un segundo crRNA en otra
región del gen existe —el candidato r10 de ADAPT, en 4213-4362, también alcanza a
los tres— pero exigiría **dos partidores propios y una segunda región a
amplificar en la misma reacción**, con competencia entre amplicones de por medio.
Eso es una decisión distinta, y no se toma aquí.

**La trampa, que es la parte instructiva.** De las 11 ventanas del amplicón que
alcanzan a los tres huérfanos, **tres cubren los 274 aislados**, que es cobertura
perfecta. Las tres tienen **margen de especificidad 0**: están conservadas
también fuera de la especie, que es justamente por qué están tan conservadas
dentro. Si el criterio hubiera sido la cobertura, se habría elegido un sitio que
no distingue *C. difficile* de sus vecinos.

**El resultado.** De las 11 ventanas, nueve se descartan: seis por margen 0, dos
por alterar la horquilla del repeat, una por tener G en el sitio flanqueante, que
es el nucleótido que LwaCas13a peor tolera. Queda el sitio **+91 del amplicón**:

| | Valor |
|---|---|
| Cobertura por sí solo | 273/274 |
| **Cobertura del cóctel con el crRNA actual** | **274/274** |
| Margen de especificidad | 4 (el panel exige 3) |
| Horquilla del repeat | **intacta, 36/36** |
| Sitio flanqueante #1 | A (favorable: no es G) |
| Desajustes frente al gen más próximo del panel | 7 (*tcdA*) |
| Desajustes frente al otro sitio del cóctel | 22 |
| Separación entre los dos sitios | 50 nt, sin solape |
| Coste | **un oligo**; comparte los partidores del panel |

**Lo que no se ha hecho.** No se ha integrado al fichero de síntesis. La
interferencia entre crRNA coincubados en una reacción de Cas13a **no está medida
en ningún estudio publicado** —competencia por la proteína, cinética de
agotamiento del reporter—, de modo que el cóctel gana cobertura in silico a cambio
de una incógnita experimental. Dos crRNA que comparten amplicón y están separados
50 nt es la configuración menos arriesgada posible, pero la decisión de
sintetizarlo es del laboratorio, no del pipeline.

---

## D45 — La familia entera en la base de exclusión, y lo que destapó

**Estado:** aplicada — 29 especies pasan a 65; el panel no cambia, pero el
control de especie tiene ahora un riesgo medido

**Por qué la familia y no un catálogo de microbiota.** El plan era ampliar la
base de exclusión con un catálogo intestinal, UHGG o HumGut. Sus servidores no
están permitidos desde este entorno, y `nt_prok` son **120 GB** frente a los 45 GB
libres (metadata de NCBI consultada en vivo: 8.990.813 secuencias, 43 volúmenes,
2026-12-07). Pero había una opción mejor para el riesgo que de verdad importa:
**Peptostreptococcaceae**, la familia de *C. difficile*. Un pariente próximo se
parece en secuencia mucho más que un organismo intestinal cualquiera, y la lista
anterior solo recogía cinco de ellos. NCBI sirve 41 especies de referencia; 37 no
estaban. La base pasa de 29 a **65 especies**.

**Lo que no cambió.** Ninguna de las 37 especies nuevas pone en riesgo los cinco
canales que deciden el diagnóstico. Los genes de toxina son privativos de
*C. difficile*, y eso se confirma ahora contra sus parientes más cercanos:
**cero amplicones espurios** para *tcdA*, *tcdB*, *tcdC*, *cdtA* y *cdtB*.

**Lo que sí cambió, y es el hallazgo.** El crRNA del **control de especie** pasa a
`RIESGO`. Los nueve amplicones espurios que el módulo 18 encuentra con la base
ampliada son **todos suyos**, y todos en la familia:

| Organismo | Desajustes del crRNA |
|---|---|
| *Romboutsia maritimum* | **3** |
| *Romboutsia hominis* | **3** |
| *Romboutsia sedimentorum* | 4 |
| *Asaccharospora irregularis* | 4 |
| *Romboutsia ilealis* | 5 |
| *Faecalimicrobium dakarense* | 5 |
| *Romboutsia timonensis* | 6 |
| *Romboutsia weinsteinii* | 6 |
| *Tepidibacter mesophilus* | 7 |

Era previsible y es inherente: *tpiA* es un gen housekeeping, y un housekeeping
está conservado precisamente entre parientes. Lo que antes era una suposición
ahora es una medida.

**Los dos casos de 3 desajustes, con los descriptores de D40.** En *R. hominis*
los desajustes caen en las posiciones 11, 14 y 23, con IQR 6,0. Dos de los tres
están dentro de la **semilla central 8-16**, que Leski et al. describen como
hipersensible a desajustes, lo que juega a favor: son las posiciones que más
penalizan el corte. Pero el modelo de ese trabajo se entrena sobre 0-4 desajustes
y clasifica con 95 % de exactitud, lo que significa que **algunos pares con tres
desajustes sí dan señal**. No se predice el resultado: se deja medido.

**Por qué no se cambia el diseño.** *tpiA* solo tiene dos candidatos, y ninguno
cumple las dos condiciones. El del panel cubre **329/329** con margen de spacer 3,
pero amplifica en nueve parientes. El otro no amplifica en ninguno, pero pierde
tres genomas y su spacer queda a **un solo desajuste** de 26 especies, de modo que
confía toda la especificidad a que los partidores nunca fallen. Entre un riesgo
acotado a dos especies, con los desajustes en la región que peor los tolera, y
uno repartido sobre 26 que depende de una sola capa, se mantiene el primero.

**Lo accionable.** *Romboutsia hominis* y *Romboutsia maritimum* son los dos
**controles negativos obligados del piloto**. Si el control de especie da señal
con ellos, hay que cambiarlo de gen, no de ventana. Y conviene recordar que el
diagnóstico no cuelga de este canal: un control positivo con los cinco canales de
toxina negativos se informa como ausencia de *C. difficile* toxigénico, que es la
conclusión correcta aunque el control haya reaccionado con un pariente.

---

## D46 — Un partidor no hace un amplicón: el mismo error, por cuarta vez

**Estado:** corregido; el panel cambia de diseño en *cdtB* y la cobertura a
escala mejora en todos los genes

**Cómo apareció.** Al ampliar la base de exclusión (D45) los márgenes de
especificidad cambiaron, y el criterio de selección —cobertura, luego margen,
luego actividad (D19)— eligió para *cdtB* un candidato distinto: el que antes
tenía margen 6 bajó a 4 con las 36 especies nuevas, y otro con **margen 8** pasó
a encabezar, con la misma cobertura de 112/112 y la horquilla igual de intacta.
El panel cambió un crRNA y dos partidores.

Revalidando a escala, *cdtB* se desplomó a **29,91 %**. Pero el numerador no
había caído: 708 genomas con el sitio, frente a los 705 de *cdtA*. Lo que había
crecido era el denominador, de 730 a **2.367**.

**El contraste que lo delató** es el mismo que D38 dejó establecido: *cdtA* y
*cdtB* son los dos componentes del mismo locus binario, de modo que **un genoma
que lleva uno lleva el otro**. *cdtA* medía 705 con cero fallos; *cdtB* afirmaba
tener el gen en 1.662 genomas más. Imposible.

**La causa.** Se descargaron cuatro de los genomas señalados como fallo y se
miraron uno a uno: ninguno tiene el sitio de *cdtA*, ni el de *cdtB*, ni los
partidores de *cdtA*. Lo único que tienen es **uno de los dos partidores de
*cdtB***. El módulo los contaba como «el gen está» por esa sola coincidencia, y
los metía en el denominador como fallos del diseño.

El fallo estaba en dos sitios del código, y es el mismo de siempre:

1. Al leer el panel solo se guardaba el partidor **forward** (`partidor_fw_T7`);
   el reverso no se leía nunca.
2. El respaldo preguntaba con `any(...)` por los partidores guardados, es decir,
   **bastaba uno**.

Sin los dos partidores no hay amplicón. Corregido: se leen ambos y se exigen
ambos. (Con un centinela, además, porque un partidor ausente deja una cadena
vacía y `"" in texto` es siempre cierto, lo que habría dejado el fallo abierto
por otra vía.)

**Esta es la cuarta vez.** D39 ya recogía tres apariciones del mismo error en
tres módulos: una sonda, un ancla, un partidor contado por candidato. Ahora, un
partidor de dos. En las cuatro, la cifra resultante era verosímil y el error solo
salió por un contraste externo que no dependía de la propia medida. La regla de
D39 —exigir concurrencia, y comprobar con algo ajeno— no bastó porque se aplicó a
los sitios y no a los partidores.

**Las cifras, antes y después.** La medición vieja tenía el denominador inflado en
todos los genes, no solo en *cdtB*; el criterio corregido quita los genomas que
entraban por un partidor suelto:

| Gen | Cobertura antes | Cobertura ahora | Qué cambió |
|---|---|---|---|
| *cdtA* | 100,00 % | 100,00 % | nada |
| ***cdtB*** | 99,73 % | **100,00 %** | diseño **y** criterio |
| *tcdA* | 99,93 % | 99,96 % | solo el criterio |
| ***tcdB*** | 98,63 % | **99,26 %** | solo el criterio |
| *tcdC* | 99,82 % | 99,96 % | solo el criterio |
| *tpiA* | 100,00 % | 100,00 % | nada |

Los fallos totales del panel pasan de **47 a 22**. La atribución es separable
porque solo *cdtB* cambió de diseño: la mejora de los demás es enteramente del
criterio corregido. En *tcdB*, por ejemplo, el denominador baja de 2.718 a 2.703,
que son los quince genomas que entraban por un partidor suelto.

## D47 — El marcador de especie pasa de tpiA a gluD, y dos defectos del criterio de selección

**Decisión.** El control de especie deja de ser *tpiA* y pasa a ser *gluD*, el gen de
la glutamato deshidrogenasa. Al revisarlo se encontraron además dos errores en el
orden con que el módulo 09 elige entre candidatos; corregirlos cambió el diseño
elegido en cuatro de los seis genes del panel y mejoró la cobertura de todos ellos.

**Por qué se revisó.** D45 dejó un cabo suelto: los nueve amplicones espurios que el
módulo 18 encuentra al ampliar la base de exclusión a 65 especies eran **todos de
tpiA**, y todos dentro de la propia familia Peptostreptococcaceae. En dos especies
—*Romboutsia hominis* y *Faecalimicrobium dakarense*— el crRNA quedaba a solo tres
desajustes. Como se escribió entonces: si el control de especie da señal con ellos,
hay que cambiarlo de gen, no de ventana. D28 había justificado *tpiA* diciendo que
«el crRNA conserva un margen de 6 desajustes frente a las especies de exclusión, de
modo que la especificidad no se resiente». Esa premisa se midió contra 29 especies y
dejó de sostenerse con 65.

**Qué se comparó.** Se midieron cinco genes de copia única anotados en los
ensamblados —*gluD*, *recA*, *gyrB*, *slpA* y el propio *tpiA*— por presencia en los
329 genomas, número de ventanas de 28 nt idénticas en todos ellos y mejor margen
frente a las 65 especies de exclusión:

| Gen | Genomas | Ventanas idénticas | Mejor margen | Mediana |
|---|---|---|---|---|
| **gluD** | 327 anotados | **361** | **11** | 4 |
| recA | 327 | 65 | 8 | 2 |
| tpiA | 329 | 116 | 6 | 1 |
| gyrB | 329 | 73 | 2 | 0 |
| slpA | 327 | 0 | — | — |

*slpA* queda descartado de entrada: no tiene una sola ventana de 28 nt idéntica en
todos los genomas, lo que era de esperar porque es el gen que se usa para tipificar
cepas, hipervariable por diseño. *gyrB* es el peor pese a estar anotado en los 329.

**Los dos genomas sin anotación.** *gluD* figuraba en 327 de 329 GFF, dos menos que
*tpiA*. No es ausencia del gen: en GCF_000152665.1 y GCF_001447175.1 los tres
fragmentos del gen de referencia que se buscaron están presentes en el ensamblado.
Es un fallo de anotación, no de contenido, y el módulo 03 extrae *gluD* de los 329
con cero exclusiones. La única desventaja aparente de *gluD* no existía.

**Respaldo clínico.** *gluD* codifica el antígeno GDH, que es el primer escalón de los
algoritmos de dos etapas recomendados para diagnóstico de *C. difficile*: Davies et
al. 2015 lo validan como test de cribado con sensibilidad por encima del 93 % y 95 %
de concordancia (doi:10.1128/JCM.00649-15, PubMed PMID 25788549). Más pertinente
todavía, Kouhsari et al. 2019 validan en heces una PCR múltiple en tiempo real con
**exactamente el panel de este proyecto** —gluD, tcdA, tcdB y cdtB— sobre 250
pacientes: 91,45 % de sensibilidad, 99,54 % de especificidad, y 100 % de
especificidad analítica contra cepas entéricas y no-*C. difficile*
(doi:10.7754/Clin.Lab.2018.180735, PubMed PMID 30969066). *tpiA* también está
validado (Lemee 2004, Kilic 2015), así que el cambio no sustituye un marcador
dudoso por otro: sustituye uno validado por otro validado que además mide mejor.

**El resultado que cierra la pregunta.** Con *gluD* en el panel, el módulo 18 no
encuentra **ningún** amplicón espurio en las 65 especies de exclusión, frente a los
nueve de *tpiA*. En el conjunto independiente del módulo 14 cubre 150 de 150. A
escala de RefSeq cubre el 99,97 %. *tpiA* se conserva en el config con rol de
contexto: se sigue diseñando y midiendo, porque sirve de comparación, pero no entra
en la lista de síntesis.

**Primer defecto del criterio: la cobertura del conjunto pequeño desempataba antes
que el margen.** La clave de orden empezaba por la cobertura a escala, y seguía por
la cobertura en el conjunto de diseño antes que por el margen de especificidad. En
*cdtA* eso separaba dos candidatos por **un solo genoma de 111** —uno cubría 110 y el
otro 111— y bastaba para preferir un margen de 3 sobre uno de 8, cuando a escala los
dos cubren 705 de 705. La diferencia de nueve décimas de punto en el conjunto chico
era ruido; los cinco desajustes de holgura no. Ahora, cuando existe medida a escala y
empata, la cobertura del conjunto de diseño pasa por detrás del margen; cuando no la
hay, sigue al frente, porque entonces es la única medida de cobertura disponible.

**Segundo defecto: el plegado del crRNA iba por detrás de la composición del
partidor.** D26 dice que el plegado entra «por delante de la accesibilidad, pero por
detrás de cobertura y margen», y el comentario del código lo repetía, pero en la
tupla de orden quedó después del GC y del homopolímero de los partidores. La
consecuencia se vio en *cdtA*: el criterio elegía un diseño con la horquilla del
repeat deformada al 44 % y once bases del spacer apareadas contra el repeat, a cambio
de unos partidores mejor compuestos. La horquilla es lo que la enzima reconoce para
cargar la guía: si se deforma no hay reacción que un GC cómodo rescate, mientras que
un partidor al 25 % de GC amplifica peor pero amplifica. El plegado pasa ahora por
delante de la composición. Los seis crRNA del panel conservan la horquilla al 100 %.

**Por qué los dos defectos aparecieron juntos.** Ninguno se veía con la base de 29
especies, porque los márgenes eran más holgados y los empates, menos frecuentes.
Ampliar la base a 65 especies apretó los márgenes, los empates se multiplicaron y el
orden de desempate pasó a decidir de verdad. Los dos errores llevaban en el código
desde D36 y D38 sin consecuencia visible.

**Panel resultante.** Cambia el diseño elegido en *cdtA*, *gluD*, *tcdA* y *tcdB*;
*cdtB* y *tcdC* se mantienen. En el conjunto independiente del módulo 14 los seis
genes cubren ahora 1,000 —antes *tcdB* se quedaba en 0,992— y los seis superan el
85 % que ADAPT pone como objetivo.

**Tercer defecto, y el que más engañaba: el denominador de la validación a escala
dependía del diseño que se estaba midiendo.** El módulo 17 decide si un gen está en
un genoma por votación de las sondas del gen. Midiendo todos los candidatos hay diez
por gen y el denominador sale común, que es lo que D38 buscaba. Pero midiendo solo el
panel hay **una sola sonda por gen**, de modo que el gen se declaraba presente si ese
mismo diseño lo encontraba: un genoma donde el diseño falla salía del denominador en
lugar de contar como fallo, y el diseño que peor cubría era el que mejor porcentaje
sacaba. Con *tcdB* la diferencia eran 36 genomas y el mismo diseño daba **100,00 %**
midiendo el panel y **98,68 %** midiendo todos los candidatos. La segunda es la buena.
Ahora la presencia del gen la votan siempre los 46 diseños del módulo 07, se midan o
no, y las dos formas de medir dan la misma cifra.

Esto obliga a rectificar las cifras publicadas antes: los 22 fallos que figuraban en
el README se midieron con el denominador circular y el verdadero es **47**. El número
sube porque la medida dejó de ocultar fallos, no porque el panel cubra menos.

**Comparación con la misma vara.** Medidos los dos paneles con el denominador común,
el cambio de criterio y de control deja:

| Gen | Panel anterior | Panel nuevo | Diferencia |
|---|---|---|---|
| *cdtA* | 99,72 % | **100,00 %** | +0,28 |
| *cdtB* | 99,58 % | 99,58 % | = |
| control | *tpiA* 100,00 % | *gluD* 99,97 % | −0,03 |
| *tcdA* | 89,72 % | **99,93 %** | **+10,21** |
| *tcdB* | 97,94 % | **98,68 %** | +0,74 |
| *tcdC* | 99,82 % | 99,82 % | = |

La ganancia grande está en *tcdA*, donde el diseño anterior perdía diez puntos por
haberse elegido con la cobertura del conjunto chico por delante del margen. El control
cede tres centésimas de punto a cambio de pasar de nueve amplicones espurios a
ninguno, que era el motivo de la revisión.

**Un efecto colateral que queda abierto, y es decisión del laboratorio.** Con el
criterio corregido *tcdB* pasa al diseño r10, que gana a r7 por un desajuste más de
margen (4 frente a 3). El coste no es despreciable y conviene verlo junto:

| | r7 | r10 (elegido) |
|---|---|---|
| Cobertura a escala | 98,64 % | 98,68 % |
| Cobertura en el conjunto de diseño | 271/274 | 266/274 |
| Grupos de secuencia (módulo 16) | 6/8; falla un grupo de 2 | 6/8; falla un grupo de **7** |
| Segundo crRNA de rescate | **sí**: llega a 274/274 | no: la única ventana que alcanza a los ocho huérfanos tiene la horquilla a 34/36 y PFS G, que LwaCas13a desfavorece |

A escala la diferencia entre los dos es de **un genoma de 2.720**, ruido; la diferencia
en rescatabilidad es cualitativa. Con r7 el módulo 21 encontraba una ventana que
completa la cobertura al 100 % compartiendo los mismos partidores, y con r10 no hay
ninguna. La recomendación es **r7 más su segundo crRNA**, porque un canal que se
completa con un oligo más vale más que un desajuste de holgura adicional; pero
cambiarlo altera la lista de síntesis, así que se deja planteado y no se fuerza en el
código, que sigue eligiendo por el criterio escrito. El criterio automático no puede
ver la rescatabilidad: evalúa cada diseño por separado y el cóctel es una propiedad
del par.

## D48 — tcdB vuelve a r7 con su segundo crRNA, y el cóctel entra en la lista de síntesis

**Decisión.** *tcdB* queda fijado en el diseño r7 y el segundo crRNA que el módulo 21
propone para él pasa a formar parte del panel. La lista de síntesis sube de 19 a 20
oligos: 7 crRNA y 13 partidores. El cóctel comparte los partidores del primero, así
que el canal no cambia de química ni de amplicón.

**Por qué, y qué cuesta.** El criterio corregido en D47 llevaba *tcdB* a r10, que gana
a r7 por un desajuste de margen (4 frente a 3). A escala los separa **un genoma de
2.720**, ruido; pero r10 falla un grupo de secuencia de 7 miembros donde r7 falla uno
de 2, y sobre todo no admite rescate: la única ventana que alcanza a sus ocho
huérfanos tiene la horquilla a 34/36 y PFS G, que LwaCas13a desfavorece. Con r7 el
módulo 21 encuentra la ventana +91: cobertura conjunta **274/274**, margen 4,
horquilla **36/36** intacta, PFS A, 22 desajustes respecto del primer sitio y 50 nt de
separación sin solape, y 7 desajustes frente a *tcdA*, el gen ajeno más próximo.

**Cómo se fija, para que siga siendo reproducible.** No se tocó el criterio: se añadió
`panel.fijados` al config, que nombra el diseño y escribe la razón al lado. Un diseño
fijado gana al orden automático **solo si sigue pasando los filtros duros** —fijar a
mano desempata entre candidatos aptos, no se salta la especificidad—, y si no los
pasa, el módulo avisa y usa el criterio. La razón de que esto no pueda resolverlo el
orden automático es de fondo: evalúa cada candidato por separado y la rescatabilidad
es una propiedad del par, no del diseño.

**Qué cóctel entra se decide también en el config.** El módulo 21 propone un segundo
crRNA siempre que encuentre ventana viable, y con el panel actual propone dos: el de
*tcdB* y uno para *cdtA*, que llevaría ese canal de 110/111 a 111/111 con margen 9.
Cada uno es un oligo más que pedir, así que `panel.coctel` nombra los que entran. Por
ahora solo *tcdB*; el de *cdtA* queda propuesto y medido, sin pedirse.

**Tres fallos de medición que esto destapó, los tres del mismo tipo: el panel que se
mide no era el panel que se sintetiza.**

- **La cobertura a escala se sobreescribía.** El módulo 17 reemplazaba su fichero en
  cada pasada, así que medir solo el panel borraba las medidas de los demás
  candidatos, y el módulo 09 se quedaba sin el dato con que compara alternativas:
  volvía a decidir por la cobertura del conjunto de diseño y **recuperaba los diseños
  que esa misma comparación había descartado** —*tcdA* volvía al r4 del 89,72 %—. Las
  medidas se acumulan ahora, y cada clave se reescribe solo si la pasada la vuelve a
  medir.
- **El holdout no veía el cóctel.** Tomaba únicamente las filas de tipo `crRNA`, de
  modo que el segundo crRNA no contaba y los aislados que existe para rescatar
  seguían contando como fallos.
- **La validación a escala tampoco lo veía.** Igual que el holdout.

**Lo que el cóctel aporta de verdad, medido en los tres conjuntos.** En el de diseño
completa la cobertura a 274/274, que es para lo que se eligió. En el conjunto
independiente del módulo 14 **no rescata nada**: el único ensamblado que el primer
crRNA de *tcdB* no alcanza se le escapa también al segundo, y la cifra se queda en
0,992. A escala de RefSeq, en cambio, sí rescata: *tcdB* pasa de **98,64 %** con el
primer crRNA a **99,38 %** con los dos, recuperando **20 de los 37 genomas** que el
primero no alcanza. Esa es la cifra que decide la comparación con r10, que se queda en
98,68 % y no admite segundo crRNA:

| | r10 (criterio automático) | r7 + cóctel (fijado) |
|---|---|---|
| Cobertura a escala | 98,68 % | **99,38 %** |
| Conjunto de diseño | 266/274 | **274/274** |
| Grupos de secuencia | falla uno de 7 | falla uno de 2 |
| Oligos | 19 | 20 |

Medir el cóctel era necesario para saber esto: con el módulo 14 solo, la conclusión
habría sido que no aporta nada, y con el conjunto de diseño solo, que lo completa al
100 %. Ninguna de las dos describe bien lo que hace.

**Añadido después: el segundo crRNA de cdtA.** A petición expresa entra también el
cóctel de *cdtA*, con lo que el panel queda en 21 oligos: 8 crRNA y 13 partidores. Su
aporte es mucho menor que el de *tcdB* y conviene dejarlo escrito sin adornarlo:

| | *tcdB* | *cdtA* |
|---|---|---|
| Conjunto de diseño | 271/274 → **274/274** | 110/111 → **111/111** |
| Holdout (módulo 14) | 0,992 → 0,992 | 1,000 → 1,000 |
| Escala RefSeq (módulo 17) | 98,64 % → **99,38 %** | 100,00 % → 100,00 % |

El de *tcdB* recupera veinte genomas de 2.720 a escala; el de *cdtA* no recupera
ninguno, porque su primer crRNA ya cubre el 100 % de los 705 genomas que llevan el
gen. Lo que aporta es un aislado del conjunto de diseño y un margen de 9 desajustes
como respaldo del canal. Se mide y se deja dicho: no es un oligo que la cobertura
exija, es holgura comprada con un oligo.
