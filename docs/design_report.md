# Panel de crRNA para *Clostridioides difficile* toxigénico

Generado el 2026-12-24 por el pipeline sherlock_v2. Cada cifra de este informe procede de una comprobación sobre los genomas descargados, no de una predicción sin verificar.

## Resumen: un candidato por gen

| Gen | Papel | Rango | Cobertura | Margen | Amplicón | Actividad |
|---|---|---|---|---|---|---|
| cdtA | toxina binaria, componente enzimático | 1 | 110/111 (99.1 %) | 8 | 92 nt | 3.4567 |
| cdtB | toxina binaria, componente de unión | 2 | 112/112 (100.0 %) | 8 | 92 nt | 3.5027 |
| gluD | marcador de especie, antígeno GDH del cribado clínico | 2 | 329/329 (100.0 %) | 4 | 92 nt | 3.408 |
| tcdA | toxina A, enterotoxina | 3 | 242/242 (100.0 %) | 8 | 93 nt | 3.5758 |
| tcdB | toxina B, citotoxina | 7 | 271/274 (98.91 %) | 3 | 123 nt | 3.403 |
| tcdC | regulador negativo del PaLoc | 2 | 269/269 (100.0 %) | 6 | 96 nt | 3.4759 |

**Cobertura**: aislados del conjunto en que el spacer aparece sin un solo desajuste. **Margen**: desajustes mínimos frente a 29 especies no blanco; cuanto más alto, mejor. Un margen de 0 significa que el crRNA no distingue la especie por sí solo.


## Mapa de los blancos sobre cada gen

```
  cdtA  1──────────────────────────────────────────────────────────────1392
                 *                                                       rango  2 pos   229  cob   111/111  margen  8
                                     *                                   rango  3 pos   653  cob   104/111  margen  7
                                                    *                    rango  1 pos  1000  cob   110/111  margen  8
                                                           *             rango  4 pos  1139  cob   110/111  margen  7
                                                                  *      rango  5 pos  1295  cob   111/111  margen  3

  cdtB  1──────────────────────────────────────────────────────────────2631
                       *                                                 rango  8 pos   664  cob   112/112  margen  6
                          *                                              rango  1 pos   785  cob   112/112  margen  9
                              *                                          rango  6 pos   949  cob   112/112  margen  8
                                   *                                     rango  7 pos  1161  cob   112/112  margen  4
                                          *                              rango  2 pos  1459  cob   112/112  margen  8
                                                  *                      rango  5 pos  1786  cob   105/112  margen  6
                                                         *               rango  9 pos  2083  cob   105/112  margen  9
                                                            *            rango 10 pos  2219  cob    68/112  margen  7
                                                                 *       rango  4 pos  2415  cob   112/112  margen  9
                                                                     *   rango  3 pos  2569  cob   112/112  margen  7

  gluD  1──────────────────────────────────────────────────────────────1266
        *                                                                rango  3 pos    34  cob   329/329  margen  3
                       *                                                 rango  2 pos   325  cob   329/329  margen  4
                                   *                                     rango  4 pos   564  cob   289/329  margen  6
                                                   *                     rango  1 pos   877  cob   329/329  margen  4
                                                              *          rango  5 pos  1107  cob   327/329  margen  2
                                                                   #     rango  6 pos  1205  cob   328/329  margen  3

  tcdA  1──────────────────────────────────────────────────────────────8133
       *                                                                 rango 10 pos    53  cob   242/242  margen  4
           *                                                             rango  1 pos   557  cob   242/242  margen  2
             *                                                           rango  8 pos   880  cob   178/242  margen  3
                *                                                        rango  5 pos  1188  cob   242/242  margen  2
                 *                                                       rango  3 pos  1360  cob   242/242  margen  8
                  *                                                      rango  2 pos  1491  cob   242/242  margen  6
                     *                                                   rango  6 pos  1796  cob   204/242  margen  3
                      *                                                  rango  9 pos  1950  cob   211/242  margen  5
                                             *                           rango  7 pos  4854  cob   242/242  margen  4
                                                     *                   rango  4 pos  5921  cob   242/242  margen  8

  tcdB  1──────────────────────────────────────────────────────────────7101
          #                                                              rango  4 pos   363  cob   256/274  margen  4
                          *                                              rango  5 pos  2170  cob   257/274  margen  0
                             #                                           rango  6 pos  2472  cob   221/274  margen  2
                                 *                                       rango  1 pos  2972  cob   237/274  margen  0
                                   #                                     rango  2 pos  3190  cob    74/274  margen  1
                                        *                                rango  3 pos  3662  cob   272/274  margen  3
                                             *                           rango 10 pos  4245  cob   266/274  margen  4
                                                   #                     rango  9 pos  4986  cob   273/274  margen  2
                                                          *              rango  8 pos  5714  cob   207/274  margen  7
                                                                      *  rango  7 pos  6995  cob   271/274  margen  3

  tcdC  1──────────────────────────────────────────────────────────────680
                           *                                             rango  1 pos   217  cob   269/269  margen  5
                                             *                           rango  2 pos   413  cob   269/269  margen  6
                                                         *               rango  3 pos   532  cob   233/269  margen  6

```

`*` candidato apto · `#` marcado con riesgo por el módulo 08

## Secuencias del panel

No se reproducen aquí. Este repositorio es público y el panel no se publica desde él (D01): las secuencias están en `data/09_report/sintesis.tsv`, que genera el módulo 09 al ejecutar el pipeline, junto con los candidatos alternativos en `alternativas.tsv`. Lo que sí está completo en este informe son las posiciones, las coberturas, los márgenes y los motivos de cada decisión.

## El panel recomendado

El proyecto compromete 4 crRNA. Por orden de justificación (ver D06):

| # | Blanco | Papel | Verificación |
|---|---|---|---|
| 1 | **tcdB** | toxina B, citotoxina | 271/274 aislados, margen 3 |
| 2 | **tcdA** | toxina A, enterotoxina | 242/242 aislados, margen 8 |
| 3 | **control_16S** | control de reacción y confirmación de especie | 320/320 genomas — partidores universales: si; amplicón 121 nt |
| 4 | **tcdC_RT027** | discrimina el ribotipo 027 | 67/67 del grupo, 202/202 del resto — sitio en la posición 524, 1 desajuste frente a su alelo y 2 frente al otro |
| 5 | cdtB *(fuera de los 4)* | toxina binaria, componente de unión | 112/112 aislados, margen 8 |
| 6 | cdtA *(fuera de los 4)* | toxina binaria, componente enzimático | 110/111 aislados, margen 8 |
| 7 | tcdC *(fuera de los 4)* | regulador negativo del PaLoc | 269/269 aislados, margen 6 |

## Candidatos aptos de cada gen

Se listan **todos** los que pasan los filtros duros, no un número fijo: cuántos hay es en sí un dato del gen, y recortar la lista a tres escondía que en *tcdC* no hay más de tres y que en *cdtB* hay diez. Orden de preferencia según el criterio del panel: cobertura a escala, margen de especificidad, horquilla del repeat, composición del partidor. Las secuencias están en `alternativas.tsv`, que no se publica.

| Gen | Orden | Rango | Cobertura diseño | A escala | Margen | Amplicones espurios | Horquilla | Actividad | A tener en cuenta |
|---|---|---|---|---|---|---|---|---|---|
| cdtA | 1º **←** | 1 | 110/111 | 100.00 % | 8 | 0 | 100 % | 3.4567 | 1 partidor(es) con GC bajo |
| cdtA | 2º | 4 | 110/111 | 100.00 % | 7 | 0 | 44 % | 3.4014 | horquilla al 44 % |
| cdtA | 3º | 5 | 111/111 | 100.00 % | 3 | 0 | 100 % | 3.4825 | margen en el mínimo; 1 partidor(es) con GC bajo |
| cdtA | 4º | 2 | 111/111 | 99.72 % | 8 | 0 | 44 % | 3.4656 | horquilla al 44 %; 1 partidor(es) con GC bajo; homopolímero de 6 |
| cdtA | 5º | 3 | 104/111 | 94.47 % | 7 | 0 | 100 % | 3.4185 | 2 partidor(es) con GC bajo; homopolímero de 5 |
| cdtB | 1º **←** | 2 | 112/112 | 99.58 % | 8 | 0 | 100 % | 3.5027 | 1 partidor(es) con GC bajo |
| cdtB | 2º | 3 | 112/112 | 99.58 % | 7 | 0 | 100 % | 3.5004 | 1 partidor(es) con GC bajo |
| cdtB | 3º | 4 | 112/112 | 99.72 % | 9 | 0 | 100 % | 3.4843 | 2 partidor(es) con GC bajo; homopolímero de 5 |
| cdtB | 4º | 8 | 112/112 | 99.30 % | 6 | 0 | 100 % | 3.4316 | 1 partidor(es) con GC bajo |
| cdtB | 5º | 6 | 112/112 | 99.44 % | 8 | 0 | 44 % | 3.5174 | horquilla al 44 %; 2 partidor(es) con GC bajo; homopolímero de 5 |
| cdtB | 6º | 7 | 112/112 | 99.72 % | 4 | 0 | 100 % | 3.459 | — |
| cdtB | 7º | 1 | 112/112 | 96.20 % | 9 | 0 | 100 % | 3.5214 | 1 partidor(es) con GC bajo; homopolímero de 5 |
| cdtB | 8º | 5 | 105/112 | 94.51 % | 6 | 0 | 100 % | 3.4688 | 2 partidor(es) con GC bajo; homopolímero de 5 |
| cdtB | 9º | 9 | 105/112 | 94.65 % | 9 | 0 | 44 % | 3.5599 | horquilla al 44 %; 2 partidor(es) con GC bajo; homopolímero de 5 |
| cdtB | 10º | 10 | 68/112 | 56.34 % | 7 | 0 | 100 % | 3.3826 | 1 partidor(es) con GC bajo |
| gluD | 1º **←** | 2 | 329/329 | 99.97 % | 4 | 0 | 100 % | 3.408 | — |
| gluD | 2º | 1 | 329/329 | 99.97 % | 4 | 0 | 44 % | 3.5202 | horquilla al 44 %; 1 partidor(es) con GC bajo |
| gluD | 3º | 3 | 329/329 | 99.90 % | 3 | 0 | 100 % | 3.2244 | margen en el mínimo |
| gluD | 4º | 4 | 289/329 | 89.78 % | 6 | 1 | 100 % | 3.2371 | — |
| tcdA | 1º **←** | 3 | 242/242 | 99.93 % | 8 | 0 | 100 % | 3.5758 | 1 partidor(es) con GC bajo; homopolímero de 5 |
| tcdA | 2º | 2 | 242/242 | 99.93 % | 6 | 0 | 0 % | 3.5935 | horquilla al 0 %; 2 partidor(es) con GC bajo; homopolímero de 6 |
| tcdA | 3º | 7 | 242/242 | 99.59 % | 4 | 0 | 100 % | 3.512 | 1 partidor(es) con GC bajo |
| tcdA | 4º | 10 | 242/242 | 99.34 % | 4 | 0 | 100 % | 3.4805 | 1 partidor(es) con GC bajo |
| tcdA | 5º | 4 | 242/242 | 89.72 % | 8 | 0 | 100 % | 3.5573 | — |
| tcdA | 6º | 9 | 211/242 | 89.43 % | 5 | 0 | 100 % | 3.5084 | 1 partidor(es) con GC bajo; homopolímero de 6 |
| tcdA | 7º | 6 | 204/242 | 87.85 % | 3 | 0 | 44 % | 3.5661 | horquilla al 44 %; margen en el mínimo; 1 partidor(es) con GC bajo |
| tcdA | 8º | 8 | 178/242 | 87.55 % | 3 | 0 | 44 % | 3.4958 | horquilla al 44 %; margen en el mínimo |
| tcdB | 1º | 10 | 266/274 | 98.68 % | 4 | 0 | 100 % | 3.4562 | 4 partidor(es) con GC bajo |
| tcdB | 2º **←** | 7 | 271/274 | 98.64 % | 3 | 0 | 100 % | 3.403 | margen en el mínimo; 1 partidor(es) con GC bajo |
| tcdB | 3º | 3 | 272/274 | 97.94 % | 3 | 0 | 100 % | 3.1728 | margen en el mínimo; 1 partidor(es) con GC bajo |
| tcdB | 4º | 8 | 207/274 | 86.18 % | 7 | 0 | 100 % | 3.2179 | 2 partidor(es) con GC bajo |
| tcdC | 1º **←** | 2 | 269/269 | 99.82 % | 6 | 0 | 100 % | 3.4759 | 1 partidor(es) con GC bajo |
| tcdC | 2º | 1 | 269/269 | 99.96 % | 5 | 0 | 100 % | 3.4499 | 1 partidor(es) con GC bajo; homopolímero de 6 |
| tcdC | 3º | 3 | 233/269 | 88.49 % | 6 | 0 | 100 % | 3.4328 | 1 partidor(es) con GC bajo |

### Por qué no hay más candidatos en cada gen

Un gen con pocos aptos no es un fallo del pipeline: es lo que ADAPT encontró y lo que los filtros dejaron pasar. Esta tabla dice de dónde sale cada número, para que no haya que deducirlo.

| Gen | Candidatos de ADAPT | Aptos | Descartados por riesgo de especificidad | Descartados por margen bajo |
|---|---|---|---|---|
| cdtA | 5 | **5** | 0 | 0 |
| cdtB | 10 | **10** | 0 | 0 |
| gluD | 6 | **4** | 1 | 1 |
| tcdA | 10 | **8** | 0 | 2 |
| tcdB | 10 | **4** | 4 | 2 |
| tcdC | 3 | **3** | 0 | 0 |
| tpiA | 2 | **0** | 1 | 1 |

Los descartados por riesgo son los que el módulo 08 marca porque en alguna especie de exclusión coinciden las dos capas: hay amplicón espurio **y** el spacer lo reconoce. Los descartados por margen bajo quedan por debajo de 3 desajustes frente a las 65 especies, que es el mínimo que el panel exige. Ninguno de los dos grupos es rescatable afinando parámetros: son diseños que no distinguen *C. difficile* de sus vecinos.

## Todos los candidatos evaluados

| Gen | Rango | Cobertura | A escala | Margen | Amplicones espurios | Actividad | Horquilla | Spacer libre | Accesibilidad | Veredicto |
|---|---|---|---|---|---|---|---|---|---|---|
| cdtA | 5 | 111/111 | 100.00 % | 3 | 0 | 3.4825 | 100 % | 36 % | 0.0000 | ok |
| cdtA | 2 | 111/111 | 99.72 % | 8 | 0 | 3.4656 | 44 % | 54 % | 0.0035 | ok |
| cdtA | 1 **←** | 110/111 | 100.00 % | 8 | 0 | 3.4567 | 100 % | 54 % | 0.0026 | ok |
| cdtA | 4 | 110/111 | 100.00 % | 7 | 0 | 3.4014 | 44 % | 61 % | 0.0001 | ok |
| cdtA | 3 | 104/111 | 94.47 % | 7 | 0 | 3.4185 | 100 % | 50 % | 0.0007 | ok |
| cdtB | 1 | 112/112 | 96.20 % | 9 | 0 | 3.5214 | 100 % | 64 % | 0.0001 | ok |
| cdtB | 6 | 112/112 | 99.44 % | 8 | 0 | 3.5174 | 44 % | 57 % | 0.0000 | ok |
| cdtB | 2 **←** | 112/112 | 99.58 % | 8 | 0 | 3.5027 | 100 % | 50 % | 0.0001 | ok |
| cdtB | 3 | 112/112 | 99.58 % | 7 | 0 | 3.5004 | 100 % | 57 % | 0.0001 | ok |
| cdtB | 4 | 112/112 | 99.72 % | 9 | 0 | 3.4843 | 100 % | 50 % | 0.0000 | ok |
| cdtB | 7 | 112/112 | 99.72 % | 4 | 0 | 3.459 | 100 % | 71 % | 0.0006 | ok |
| cdtB | 8 | 112/112 | 99.30 % | 6 | 0 | 3.4316 | 100 % | 79 % | 0.0008 | ok |
| cdtB | 9 | 105/112 | 94.65 % | 9 | 0 | 3.5599 | 44 % | 68 % | 0.0007 | ok |
| cdtB | 5 | 105/112 | 94.51 % | 6 | 0 | 3.4688 | 100 % | 100 % | 0.0003 | ok |
| cdtB | 10 | 68/112 | 56.34 % | 7 | 0 | 3.3826 | 100 % | 50 % | 0.0002 | ok |
| gluD | 1 | 329/329 | 99.97 % | 4 | 0 | 3.5202 | 44 % | 36 % | 0.0000 | ok |
| gluD | 2 **←** | 329/329 | 99.97 % | 4 | 0 | 3.408 | 100 % | 57 % | 0.0000 | ok |
| gluD | 3 | 329/329 | 99.90 % | 3 | 0 | 3.2244 | 100 % | 50 % | 0.0006 | ok |
| gluD | 6 | 328/329 | 100.00 % | 3 | 9 | 3.2726 | 100 % | 57 % | 0.0000 | RIESGO |
| gluD | 5 | 327/329 | 100.00 % | 2 | 2 | 3.3812 | 0 % | 36 % | 0.0024 | ok |
| gluD | 4 | 289/329 | 89.78 % | 6 | 1 | 3.2371 | 100 % | 71 % | 0.0000 | ok |
| tcdA | 1 | 242/242 | 99.96 % | 2 | 0 | 3.6507 | 44 % | 61 % | 0.0001 | ok |
| tcdA | 2 | 242/242 | 99.93 % | 6 | 0 | 3.5935 | 0 % | 32 % | 0.0033 | ok |
| tcdA | 3 **←** | 242/242 | 99.93 % | 8 | 0 | 3.5758 | 100 % | 71 % | 0.0000 | ok |
| tcdA | 4 | 242/242 | 89.72 % | 8 | 0 | 3.5573 | 100 % | 71 % | 0.0000 | ok |
| tcdA | 5 | 242/242 | 90.72 % | 2 | 0 | 3.5339 | 100 % | 71 % | 0.0008 | ok |
| tcdA | 7 | 242/242 | 99.59 % | 4 | 0 | 3.512 | 100 % | 64 % | 0.0001 | ok |
| tcdA | 10 | 242/242 | 99.34 % | 4 | 0 | 3.4805 | 100 % | 57 % | 0.0007 | ok |
| tcdA | 9 | 211/242 | 89.43 % | 5 | 0 | 3.5084 | 100 % | 50 % | 0.0001 | ok |
| tcdA | 6 | 204/242 | 87.85 % | 3 | 0 | 3.5661 | 44 % | 57 % | 0.0001 | ok |
| tcdA | 8 | 178/242 | 87.55 % | 3 | 0 | 3.4958 | 44 % | 71 % | 0.0001 | ok |
| tcdB | 9 | 273/274 | 99.89 % | 2 | 4 | 3.418 | 44 % | 39 % | 0.0000 | RIESGO |
| tcdB | 3 | 272/274 | 97.94 % | 3 | 0 | 3.1728 | 100 % | 71 % | 0.0000 | ok |
| tcdB | 7 **←** | 271/274 | 98.64 % | 3 | 0 | 3.403 | 100 % | 100 % | 0.0004 | ok |
| tcdB | 10 | 266/274 | 98.68 % | 4 | 0 | 3.4562 | 100 % | 50 % | 0.0000 | ok |
| tcdB | 5 | 257/274 | 90.74 % | 0 | 0 | 3.6134 | 100 % | 100 % | 0.0003 | ok |
| tcdB | 4 | 256/274 | 89.38 % | 4 | 1 | 3.4078 | 100 % | 100 % | 0.0000 | RIESGO |
| tcdB | 1 | 237/274 | 87.39 % | 0 | 0 | 3.4879 | 100 % | 64 % | 0.0003 | ok |
| tcdB | 6 | 221/274 | 79.41 % | 2 | 2 | 3.4206 | 100 % | 100 % | 0.0000 | RIESGO |
| tcdB | 8 | 207/274 | 86.18 % | 7 | 0 | 3.2179 | 100 % | 75 % | 0.0000 | ok |
| tcdB | 2 | 74/274 | 14.67 % | 1 | 1 | 3.5274 | 100 % | 100 % | 0.0002 | RIESGO |
| tcdC | 2 **←** | 269/269 | 99.82 % | 6 | 0 | 3.4759 | 100 % | 100 % | 0.0001 | ok |
| tcdC | 1 | 269/269 | 99.96 % | 5 | 0 | 3.4499 | 100 % | 43 % | 0.0004 | ok |
| tcdC | 3 | 233/269 | 88.49 % | 6 | 0 | 3.4328 | 100 % | 57 % | 0.0001 | ok |
| tpiA | 1 | 329/329 | 100.00 % | 3 | 9 | 3.4718 | 100 % | 64 % | 0.0000 | RIESGO |
| tpiA | 2 | 326/329 | 99.01 % | 1 | 0 | 3.53 | 100 % | 100 % | 0.0005 | ok |

## Antes de sintetizar

1. **Direct repeat (D08)**: la secuencia en uso lleva una G de más en el tramo poli-G respecto de las repeticiones naturales de *L. wadei*. Afecta a todos los crRNA a la vez.
2. **tcdB (D18)**: la discriminación de especie en este gen no la aporta el crRNA sino los partidores. Conviene el candidato con margen.
3. **tcdC (D05, D40)**: el crRNA discriminante de RT027 está diseñado y verificado en el módulo 10, con el desajuste sintético en la posición 5 que ADAPT no produce. Su desajuste cae en la región 5-8, el interruptor de la nucleasa HEPN, así que rebaja también la señal de su propio blanco: si en el piloto resulta débil, ese es el primer parámetro a mover.
4. **Control de especie (D47)**: es *gluD*, el antígeno GDH del cribado clínico, no el 16S ni *tpiA*. Sin amplicones espurios en las 65 especies de exclusión.
5. **Controles negativos del piloto (D45)**: *Romboutsia hominis* y *R. maritimum*, los dos parientes más próximos de la familia.
6. **Umbral de positividad (D25)**: no sale del ordenador. Se fija midiendo los moldes positivos frente a los negativos sin molde en el propio piloto.
