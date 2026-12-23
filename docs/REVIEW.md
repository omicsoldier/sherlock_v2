# Revisión científica del pipeline

Fecha: 2026-12-23. Revisa el pipeline completo contra la literatura, resuelve
las decisiones que quedaban abiertas y evalúa si se cumple el propósito del
proyecto. Cada recomendación va con su referencia o con la medición que la
sostiene.

---

## 1. Veredicto general

El pipeline es correcto en lo que hace y está verificado paso a paso, pero la
revisión encontró **cuatro errores propios** y **un error heredado de la
bibliografía del proyecto**, todos ya corregidos:

| Hallazgo | Dónde | Estado |
|---|---|---|
| Regla de la región semilla tomada de un trabajo sobre **Cas13d**, no Cas13a | D05 | corregido |
| PMID de Gootenberg 2017 erróneo en la bibliografía del proyecto | REFERENCES | corregido |
| Suponer que la referencia es también el blanco del diseño | módulo 06 | corregido |
| Descartar todos los partidores del conjunto menos el primero | módulo 06 | corregido |
| Contar una copia de 16S por genoma habiendo doce | D04 | corregido |

Los dos últimos solo aparecieron al ejecutar sobre los genes reales. Con un
solo gen de prueba el pipeline parecía correcto.

---

## 2. Lo que la literatura respalda

**La plataforma y el ortólogo.** LwCas13a es la elección correcta: Abudayyeh et
al. 2017 lo identifican como el más efectivo de quince ortólogos evaluados
(doi:10.1038/nature24049) y Gootenberg et al. 2017 confirman que supera a
LshCas13a (doi:10.1126/science.aam9321). El esquema RPA + T7 + Cas13a es el de
SHERLOCK, con sensibilidad attomolar y especificidad de una sola base.

**Detectar transcritos y no DNA es una ventaja, no un capricho.** Es el punto
más fuerte del diseño y conviene que figure en la justificación del proyecto.
Los métodos de amplificación de ácidos nucleicos sobre DNA *"are confounded by
the presence of asymptomatic colonization of toxigenic C. difficile and lead to
overdiagnosis of CDI"*, mientras que la detección de la toxina como proteína
tiene baja sensibilidad (Koya et al. 2019,
doi:10.1016/j.jss.2019.06.039). Un ensayo de RT-RPA sobre el mRNA de las toxinas
se sitúa entre ambos: informa de expresión activa, no de mera presencia del gen.

**La elección de blancos.** Las cepas toxina A negativa y toxina B positiva son
clínicamente relevantes y cada vez más frecuentes, de modo que los métodos
diagnósticos deben *"detect both TcdA and TcdB"* (Drudy et al. 2007,
doi:10.1016/j.ijid.2006.04.003; King et al. 2015, doi:10.2217/fmb.14.115). Los
datos de este trabajo lo confirman:

| Perfil | Aislados |
|---|---|
| tcdA y tcdB | 239 |
| **tcdB sin tcdA** (A⁻B⁺) | **35** |
| tcdA sin tcdB (A⁺B⁻) | 3 |
| ninguno de los dos | 52 |

Un ensayo con *tcdA* solo dejaría fuera 35 aislados toxigénicos; con *tcdB* solo,
3. **tcdB es el marcador primario y no es sustituible.**

---

## 3. Decisiones resueltas

Donde antes decía "pendiente de confirmación del equipo", ahora va una
recomendación con su fundamento. Siguen siendo decisiones del equipo, pero ya
no quedan sin respuesta.

### D03 — ¿pan-tcdB o dos crRNA para tcdB?
**Recomendación: un solo crRNA pan-tcdB.** Hay 244 ventanas de 28 nt con
cobertura del 100 % y el candidato elegido cubre 272 de 274 aislados. Un segundo
crRNA para el mismo gen añadiría coste sin cubrir casi nada; lo que falta cubrir
no son variantes de *tcdB*, sino los 3 aislados A⁺B⁻, y ésos los cubre *tcdA*.

### D04 — ¿16S o rpoB como control?
**Recomendación: 16S.** No por la medición inicial, que estaba mal hecha, sino
porque el propio artículo de SHERLOCK lo usa en esta plataforma para distinguir
especies, con partidores universales en los flancos conservados y discriminación
en la región variable (doi:10.1126/science.aam9321). Eso da dos controles en uno
(D23), cosa que *rpoB*, de copia única y no universal, no puede dar. El coste es
la heterogeneidad entre copias, que el módulo 11 mide y maneja (D22).

### D05 — crRNA discriminante de RT027
**Resuelto y diseñado** (D20). La regla aplicable es la de Cas13a —sitio en la
posición 3 del spacer, desajuste sintético en la posición 5—, no la de Cas13d
que se había citado por error.

### D06 — ¿qué cuatro crRNA?
El proyecto compromete cuatro. El panel verificado tiene siete candidatos.
**Recomendación, por orden de justificación:**

1. **tcdB** — marcador primario de toxigenicidad. Insustituible (35 aislados
   A⁻B⁺).
2. **tcdA** — recomendado explícitamente por la literatura junto a tcdB; añade
   3 aislados.
3. **16S** — control de reacción y confirmación de especie a la vez (D23). Sin
   él, un negativo no se distingue de una reacción inhibida.
4. **tcdC / RT027** — el discriminante del ribotipo, que es un objetivo
   declarado del proyecto y no se obtiene de ningún otro blanco.

*cdtA* y *cdtB* quedan fuera de los cuatro: marcan hipervirulencia, pero de los
112 aislados con toxina binaria, 108 llevan también *tcdB* y solo 4 no, de modo
que aportan poca información que el panel no tenga ya. Son los primeros
candidatos a añadir si el presupuesto admite un quinto y un sexto.

### D08 — direct repeat
**Recomendación: corregirlo a 39 nt**, quitando la G sobrante del tramo poli-G.
El núcleo de 36 nt es una repetición auténtica de *L. wadei*, pero la versión en
uso, con cinco G, no aparece en ninguno de los 23 ensamblados examinados, y la
la variante con seis G tampoco. Antes de sintetizar hay que contrastarlo con el
suplementario del protocolo o con el proveedor de la enzima, que es lo que fija
la compatibilidad real.

### D16 y D18 — criterio de selección en tcdB
**Resuelto** con el orden lexicográfico de D19. El candidato elegido cubre 272
de 274 con margen 3 frente a especies no blanco. Queda anotado que el rango 10
es la alternativa si la señal resulta débil en el piloto.

---

## 4. ¿Se cumple el propósito del proyecto?

El propósito es detectar *C. difficile* toxigénico con CRISPR-Cas13a. **En la
parte computacional, sí.** El panel detecta toxigenicidad, distingue el ribotipo
027, incluye un control que separa inhibición de negativo verdadero, y cada
cifra procede de una comprobación sobre 329 genomas, no de una predicción.

Lo que **no** está cumplido, y conviene decirlo con claridad:

1. **Nada se ha probado en el laboratorio.** Todo el trabajo es computacional.
   Las actividades predichas vienen del modelo de ADAPT, no de una medición.
2. **El direct repeat sigue sin confirmar** (D08). Afecta a todos los crRNA a la
   vez y es lo único que bloquea la síntesis.
3. **El control de 16S necesita un catálogo amplio** antes de sintetizarse: 29
   especies son pocas para el gen más conservado de la bacteria (D23).
4. **Faltan los controles sintéticos** para el piloto: los moldes positivos y
   negativos con los que validar cada crRNA antes de tocar una muestra clínica.
5. **El umbral de decisión no está definido.** Qué cuenta como positivo en
   términos de señal de fluorescencia, y con cuántas réplicas, es una decisión
   que depende del piloto.

---

## 5. Un riesgo de diseño que conviene tener presente

*tcdC* es un **regulador negativo** del PaLoc y se expresa poco comparado con las
toxinas. Como el ensayo parte de RNA, detectar su transcrito puede ser más
difícil que detectar los de *tcdA* o *tcdB*. Para el crRNA discriminante de
RT027 esto importa: si la señal resulta insuficiente, la alternativa es
construir el discriminante sobre un sitio de *tcdB*, que se expresa mucho más,
aunque allí no hay una diferencia de ribotipo tan limpia como el SNP de la
posición 524 de *tcdC*. Es un riesgo que solo el piloto puede resolver.

---

## 6. Segunda vuelta: lo que quedaba sin verificar

La primera vuelta dejó tres puntos marcados como no comprobados. Se comprobaron.

### 6.1 El tamaño del amplicón: mi reparo era infundado

En la primera vuelta señalé que los amplicones de 92 a 100 nt podían quedarse
cortos, suponiendo un rango habitual de 100 a 200 nt. **Es al revés.** Según el
artículo de PrimedRPA, en RPA *"the sequence for primers and a probe to bind
should create as small an amplicon as possible"*, porque todo el DNA de la
reacción que no es el blanco actúa como fondo (Higgins et al. 2019,
doi:10.1093/bioinformatics/bty701). Los amplicones cortos del panel son
entonces una virtud, no un defecto, y el de 166 nt de *cdtA* es el que más
convendría acortar si hubiera que elegir.

### 6.2 RPA tolera desajustes: D18 queda reforzada

El mismo artículo lo dice sin rodeos: *"RPA is permissive to the presence of
SNPs"*. Esto apuntala la decisión de no fiar la especificidad de especie a los
partidores (D18) y justifica el filtro por margen del crRNA que introdujo D19.
Un diseño cuyo crRNA no distingue *C. difficile* de *P. sordellii* y que depende
de que los partidores no amplifiquen en esa especie descansa sobre una
propiedad que la propia técnica no garantiza.

### 6.3 La tipificación por similitud de tcdB es válida

El módulo 02 asigna clado comparando k-meros de *tcdB*, que no es un método
estándar: lo habitual sería MLST o ribotipado. Como todo el diseño discriminante
depende de esa asignación, se contrastó contra tres marcadores independientes de
RT027 —toxina binaria, *tcdC* de 680 nt por las dos deleciones, y el alelo del
SNP discriminante:

| Grupo | Toxina binaria | tcdC de 680 nt | Los tres a la vez |
|---|---|---|---|
| Clado 2 (n=67) | 98,5 % | 98,5 % | **97,0 %** |
| El resto (n=262) | 17,6 % | 0 % | **0 %** |

La concordancia es prácticamente total y la separación, limpia. La asignación
por *tcdB* no sustituye a un ribotipado, pero para lo que se usa aquí —separar
el grupo sobre el que se diseña el discriminante— está validada.

---

## 7. Una advertencia metodológica que conviene dejar escrita

Al verificar el diseño discriminante por segunda vez, una comprobación hecha a
mano dio un resultado alarmante: el alelo de RT027 aparecía en el 61 % de los
aislados del resto, lo que habría invalidado el crRNA. **La comprobación estaba
mal, no el diseño.**

La causa: comparar la posición 524 de secuencias de distinta longitud. *tcdC*
mide 680 nt en RT027 y 699 en el clado 1, de modo que la posición 524 de una no
es la misma base que la 524 de la otra; hay 19 nt de desfase por las deleciones.
Hecha por **contexto** —buscando la secuencia que rodea al sitio en lugar de
contar posiciones— el resultado es el correcto: C en 66 de 67 del grupo y T en
**202 de 202** del resto.

El módulo 10 compara por contexto, que es lo que lo hace robusto. Quien revise
este diseño debe hacerlo igual: **en un gen con indels, un índice absoluto no
identifica la misma base en dos secuencias distintas**. Es el mismo error que
ocurre al cruzar coordenadas entre un alineamiento y una secuencia sin
alinear, en otra forma.
## Evaluación frente al proyecto

> «Diseño e implementación de una plataforma de detección molecular sensible y
> específica de cepas toxigénicas de *Clostridioides difficile* desde muestras
> clínicas, mediante un sistema CRISPR-Cas»

Se evalúa el título cláusula por cláusula, porque cada una compromete algo
distinto y no todas están en el mismo estado.

| Cláusula | Estado | Qué lo sostiene |
|---|---|---|
| «Diseño» | **cumplido** | 40 candidatos verificados sobre 329 genomas, panel seleccionado con criterio escrito |
| «mediante un sistema CRISPR-Cas» | **cumplido** | LwCas13a, el ortólogo mejor respaldado |
| «específica» | **in silico** | 29 especies de exclusión, 428 040 alineamientos; falta contraste en banco |
| «de cepas toxigénicas» | **cumplido en el diseño** | tcdB como marcador primario, con tcdA por las A⁻B⁺ |
| «sensible» | **no demostrado** | la sensibilidad se mide, no se predice |
| «implementación de una plataforma» | **parcial** | existe el pipeline computacional, no el ensayo montado |
| **«desde muestras clínicas»** | **no abordado** | ver abajo |

### La cláusula que falta por completo

«Desde muestras clínicas» no está tratado en ninguna parte del pipeline, y no es
un detalle de ejecución: es una fuente de fallo conocida que afecta al diseño.

1. **La matriz.** Las heces contienen inhibidores de la amplificación —sales
   biliares, polisacáridos, hemoglobina, restos de alimento— que afectan a RPA.
   Nada en el diseño actual los tiene en cuenta.
2. **El RNA.** El ensayo detecta transcritos, que se degradan deprisa. El
   procedimiento de recogida, conservación y extracción de RNA desde heces
   condiciona si hay algo que detectar, y no está definido.
3. **Qué significa un negativo.** El control de 16S distingue inhibición de
   ausencia, pero solo si la inhibición es total. Una inhibición parcial baja la
   señal de todo el panel sin anular el control.
4. **El umbral.** Qué fluorescencia cuenta como positiva en esa matriz, y con
   cuántas réplicas, no se decide en el ordenador.

Esto no invalida lo hecho: el diseño es la condición previa. Pero conviene
decirlo sin rodeos, porque la diferencia entre «diseñado» y «validado desde
muestra clínica» es justamente donde fracasan los ensayos moleculares que
funcionan bien con molde sintético.
