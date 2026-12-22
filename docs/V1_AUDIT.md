# Auditoría del pipeline anterior

Hallazgos sobre `omicsoldier/sherlock` (v1) y sobre los 32 diseños que produjo.
Cada punto indica el módulo afectado y cómo lo aborda el v2.

## Errores que invalidan los diseños

**A1. Los 32 spacers están invertidos.** M06 toma la columna `target-sequences`
de ADAPT sin aplicar el complemento reverso. Ninguno de los 32 crRNA habría
hibridado con el mRNA. → D01.

**A2. 29 de 32 spacers caen fuera de su amplicón.** M06/M07 calculan
`crna_position = window_start + pos_in_window`, pero la coordenada de ADAPT ya es
absoluta. Resultado medido: 29 fuera del amplicón, 2 solapando un partidor, 1
correcto. → D02.

**A3. M10 arma mal el molde de transcripción.** `make_ivt_template()` produce
`T7 + RC(crRNA)`, que transcribe el complemento del crRNA en lugar del crRNA.
M09 sí lo construye bien (`RC(T7 + DR + spacer)`), de modo que los dos módulos se
contradicen.

**A4. La agrupación por clado mezcla linajes.** M02 define el grupo por presencia
de toxina binaria. 43 de 109 cepas del grupo tratado como RT027 no pertenecen a
ese linaje. → D07.

## Errores que degradan el diseño sin invalidarlo

**A5. `detect_tcdC_deletion()` nunca da positivo.** Usa un umbral de longitud de
500 pb, pero el *tcdC* de R20291 mide 680 pb. Además su resultado se pasa a
`classify_genome()`, que ignora el parámetro.

**A6. Desajuste de coordenadas entre M05 y M04.** `derive_consensus()` elimina las
columnas con más de 50 % de gaps, por lo que las posiciones del consenso no
corresponden a las del alineamiento; `window_accessibility()` las cruza como si
sí lo hicieran.

**A7. El blanco `tcdC_junction` no discrimina.** Su único candidato se ubica en la
posición 56, lejos de la deleción, y es idéntico en RT012. → D05.

**A8. El ranking de M09 no suma 1.** Los pesos suman 0,80 y `accessibility`
aparece en la configuración pero no se usa.

**A9. M12 no detecta ninguno de los errores anteriores.** Busca el spacer en ambas
hebras, de modo que no ve la inversión, y comprueba que los partidores amplifiquen
pero no que el crRNA quede dentro del amplicón.

## Problemas de mantenimiento

**A10. Rutas fijas a una máquina.** `config.yaml` apuntaba a `/home/labinfo/sherlock`,
lo que rompía el pipeline en cualquier otro equipo.

**A11. M03 tiene bloques duplicados** (`GENE_PRODUCT_ALIASES` y `GENE_FEATURE_TYPES`
repetidos), relee el genoma completo por cada gen y asume anotación `COMPLETE`
para *rpoB*, *tpiA* y *sodA* sin verificarla.

**A12. Especificidad no resuelta.** El propio reporte del v1 marca como FAIL los
candidatos mejor rankeados de *cdtA* (contra UHGG) y de *tpiA* (contra
enteropatógenos). *tpiA* no tenía candidato alternativo.

## Consecuencia

Los 32 diseños del v1 no deben sintetizarse. Los errores A1 y A2 bastan para
invalidarlos, y son independientes entre sí.
