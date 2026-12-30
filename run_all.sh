#!/usr/bin/env bash
# Ejecuta el pipeline completo, en orden, parando al primer fallo.
#
#   bash run_all.sh                 # todo
#   bash run_all.sh 06 07 09        # solo esos módulos
#
# Tiempos aproximados en 8 hilos: 01 descarga unos 40 min la primera vez,
# 06 unos 50 min por el diseño de tcdA, 08 unos 10 min. El resto, minutos.
# Los módulos reutilizan lo ya calculado, así que una segunda pasada es rápida.
set -euo pipefail

cd "$(dirname "$0")"
# El 09 aparece dos veces, y no es una errata. El módulo 21 busca el segundo
# crRNA de cada gen dentro del amplicón que el panel ya amplifica, de modo que
# necesita el panel que el 09 elige; y el 09 incorpora a la lista de síntesis
# los cócteles que el 21 propone. Esa dependencia va en los dos sentidos, así
# que el 09 se ejecuta antes de calcularlos y otra vez para recogerlos. La
# segunda pasada es de segundos: no vuelve a medir nada (D48, D49).
#
# El modulo 17 aparece dos veces por la misma razon que el 09. La primera pasada
# mide los seis crRNA del panel; el modulo 21 anade luego el segundo crRNA de
# cada canal, y el 17 sabe medir el coctel pero en la primera pasada todavia no
# existe. Sin la segunda, la cobertura a escala RefSeq que el informe publica es
# la del primer crRNA solo, que en tcdA es el 89,69 % frente a lo que el par
# alcanza (D104).
#
# Los módulos 37 y 38 no están en esta lista a propósito. El 37 necesita BADGERS,
# que vive en otro entorno, y el 38 descarga unos 31 GB de AllTheBacteria. Quien
# quiera reproducir el diseño no debería tener que pagar ninguna de las dos
# cosas; se ejecutan a mano cuando hacen falta (D93).
MODULOS=(01_download 02_typing 03_extract_cds 04_align 05_accessibility
         06_design 07_oligos 08_specificity 09_report 10_discriminant
         11_control 12_controls 13_folding 14_holdout 15_16S_catalog 16_subtypes
         17_refseq_scale 18_amplicon_insilico 19_paralogs 21_cocktail 09_report 17_refseq_scale 09_report
         20_provenance 24_strain_metadata 26_domains 22_public_report
         27_full_report 25_figures 23_package 28_publish_panel 46_order_sheet 47_assay_chain 48_commitments 32_clade_coverage 33_toxinotype_check 34_panel_dimers 35_crrna_interference 36_mismatch_tolerance 39_pseudogene_hits 40_transcript_accessibility)

if [ $# -gt 0 ]; then
  pedidos=()
  for n in "$@"; do
    antes=${#pedidos[@]}
    for m in "${MODULOS[@]}"; do
      [[ "$m" == "$n"* ]] && pedidos+=("$m")
    done
    if [ "${#pedidos[@]}" -eq "$antes" ]; then
      echo "ERROR: '$n' no corresponde a ningún módulo de este guion." >&2
      echo >&2
      echo "Los que no están aquí se ejecutan directamente, porque necesitan" >&2
      echo "otro entorno o no forman parte de la corrida normal:" >&2
      echo "  python3 workflow/29_primedrpa_crosscheck.py   (entorno prpa)" >&2
      echo "  python3 workflow/30_activity_features.py" >&2
      echo "  python3 workflow/31_fu_activity.py            (entorno fu-gpu)" >&2
      echo "  python3 workflow/33b_cryptic_clades.py --genomas RUTA" >&2
      echo "  python3 workflow/37_badgers_tcdc.py           (entorno badgers)" >&2
      echo "  python3 workflow/38_atb_scale.py              (descarga, ~4 h)" >&2
      echo "  python3 workflow/41_site_paralogs.py          (descarga, ~10 min)" >&2
      echo "  python3 workflow/42_annotated_pseudogenes.py  (descarga GBFF)" >&2
      echo >&2
      echo "Los de este guion: ${MODULOS[*]}" >&2
      exit 1
    fi
  done
  # Sin repeticiones. El 09 figura tres veces en la lista y el 17 dos, porque en
  # una corrida completa cada pasada ve datos que la anterior no tenía: el 09
  # elige el panel, el 17 lo mide a escala RefSeq, el 21 arma los cócteles y el
  # 09 vuelve a integrar. Pedido suelto, eso ya está en disco, así que repetirlo
  # solo reescribe lo mismo tres veces (D124). Se conserva la última aparición,
  # que es la que ve los datos más completos.
  unicos=()
  for i in "${!pedidos[@]}"; do
    ultimo=1
    for ((j=i+1; j<${#pedidos[@]}; j++)); do
      [ "${pedidos[j]}" = "${pedidos[i]}" ] && ultimo=0 && break
    done
    [ "$ultimo" = 1 ] && unicos+=("${pedidos[i]}")
  done
  MODULOS=("${unicos[@]}")
fi

# Comprueba las herramientas antes de empezar, no a mitad: un fallo en el
# módulo 13 tras una hora de cómputo por falta de RNAfold es tiempo perdido.
faltan=()
for h in mafft RNAplfold RNAfold blastn datasets seqkit primer3_core; do
  command -v "$h" >/dev/null 2>&1 || faltan+=("$h")
done
# barrnap es opcional: el módulo 11 lo usa de respaldo para los genomas sin
# 16S anotado y avisa si no está, en lugar de fallar.
command -v barrnap >/dev/null 2>&1 || \
  echo "Nota: barrnap no está instalado. El módulo 11 seguirá con los genomas"$'\n'"      que traen el 16S anotado (ver D32)."$'\n'

if [ ${#faltan[@]} -gt 0 ]; then
  echo "Faltan estas herramientas en el PATH: ${faltan[*]}"
  echo
  echo "Activa el entorno antes de ejecutar:"
  echo "  conda env create -f env/sherlock.yml   # solo la primera vez"
  echo "  conda activate sherlock"
  echo
  echo "El diseño de guías (módulo 06) usa además su propio entorno, porque"
  echo "ADAPT pide versiones incompatibles con el resto:"
  echo "  conda env create -f env/adapt.yml"
  exit 1
fi

inicio_total=$SECONDS
# Cuántas veces va a correr el 17 en esta invocación. Fuera de cualquier if: con
# `set -u`, definirla solo cuando hay argumentos mata la corrida completa, que es
# justo donde hace falta.
veces_17=0
for _m in "${MODULOS[@]}"; do
  [ "$_m" = "17_refseq_scale" ] && veces_17=$((veces_17 + 1))
done

for m in "${MODULOS[@]}"; do
  echo "=============================================================="
  echo "  $m"
  echo "=============================================================="
  inicio=$SECONDS
  # El modulo 17 necesita --candidatos en su primera pasada. Sin esa bandera
  # mide solo las seis sondas del panel, y entonces el modulo 09 no tiene
  # cobertura a escala para los demas candidatos, de modo que su primer
  # criterio de ranking -- el que la seccion 3 de DESIGN_RULES declara como
  # numero uno -- queda sin aplicar y el orden cae al de respaldo. En la
  # segunda pasada no hace falta: ahi lo que se mide es el panel ya elegido,
  # con su coctel (D107).
  # Solo en la corrida donde el 17 va dos veces. Antes bastaba con que fuera la
  # primera, así que `bash run_all.sh 17` disparaba --candidatos y medía los 46
  # candidatos en vez del panel: media hora larga en lugar de unos minutos, sin
  # que nadie lo hubiera pedido (D113, D149).
  extra=()
  if [ "$m" = "17_refseq_scale" ] && [ "$veces_17" -gt 1 ] \
     && [ "${hecho_17:-}" != "si" ]; then
    extra=(--candidatos)
    hecho_17=si
  fi
  if ! python3 "workflow/${m}.py" "${extra[@]}"; then
    echo
    echo "FALLÓ en $m. El pipeline se detiene aquí a propósito: los módulos"
    echo "siguientes usan su salida y seguir daría resultados sin sentido."
    exit 1
  fi
  echo "  ($m terminó en $((SECONDS - inicio)) s)"
  echo
done

echo "=============================================================="
echo "  pruebas"
echo "=============================================================="
python3 -m unittest discover -s tests

echo
echo "Pipeline completo en $(( (SECONDS - inicio_total) / 60 )) min."
echo "El informe queda en data/09_report/report.html"
echo "Las secuencias del diseño quedan en data/, que no se versiona."
