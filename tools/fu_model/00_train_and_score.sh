#!/usr/bin/env bash
# Entrena el modelo de Fu et al. 2025 en GPU y puntúa con él los candidatos de
# este proyecto. Hace de una vez los seis pasos que el README describe a mano,
# porque uno de ellos es editar un fichero de otra gente y a mano se olvida.
#
#   conda activate fu-gpu
#   bash tools/fu_model/00_train_and_score.sh
#
# Es idempotente: si el repositorio ya está clonado no lo vuelve a clonar, y si
# el modelo ya está entrenado no lo reentrena. Para reentrenar, borrar el .pt.
set -euo pipefail

REPO_RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FU_WORKDIR="${FU_WORKDIR:-$HOME/fu_work}"
FU_REPO="$FU_WORKDIR/Dual-Branch-Neural-Network_Cas13a"
# Su script elige el nombre del .pt; no se adivina, se busca después de entrenar.
pesos_entrenados() { find "$FU_REPO" -name '*.pt' -o -name '*.pth' | head -1; }

fallar() { echo "ERROR: $*" >&2; exit 1; }
paso()   { echo; echo "=== $* ==="; }

paso "Comprobando que la GPU está visible"
python - <<'PY' || fallar "PyTorch no ve la GPU. El entorno resolvió a una compilación de CPU: rehacerlo y comprobar que 'conda list pytorch' muestra un build que empieza por cuda."
import sys, torch
if not torch.cuda.is_available():
    sys.exit(1)
print(f"  {torch.cuda.get_device_name(0)}, CUDA {torch.version.cuda}, PyTorch {torch.__version__}")
PY

paso "Clonando el repositorio de Fu et al. 2025"
mkdir -p "$FU_WORKDIR"
if [ -d "$FU_REPO/.git" ]; then
  echo "  ya está en $FU_REPO"
else
  git clone --depth 1 https://github.com/Drjiashun/Dual-Branch-Neural-Network_Cas13a "$FU_REPO"
fi
GUION="$FU_REPO/code/LwaCas13a_Regression_Model.py"
[ -f "$GUION" ] || fallar "no encuentro $GUION. El repositorio puede haber cambiado de estructura; mirar qué hay en $FU_REPO/code/"

paso "Dejando que el entrenamiento guarde el modelo"
# Su script entrena y descarta los pesos: la línea que los guardaría está
# comentada. Sin descomentarla el entrenamiento corre entero y no deja nada.
if grep -qE '^\s*torch\.save' "$GUION"; then
  echo "  ya guarda el modelo"
elif grep -qE '^\s*#\s*torch\.save' "$GUION"; then
  cp -n "$GUION" "$GUION.original"
  sed -i -E 's/^(\s*)#\s*(torch\.save)/\1\2/' "$GUION"
  echo "  descomentada la línea torch.save (original en $GUION.original)"
else
  fallar "no encuentro ninguna línea torch.save en $GUION, ni comentada ni activa. Sin ella el entrenamiento no deja pesos que usar. Revisar el guion a mano."
fi

paso "Entrenando"
YA="$(pesos_entrenados)"
if [ -n "$YA" ]; then
  echo "  ya hay pesos en $YA; borrarlos para reentrenar"
else
  ( cd "$FU_REPO/code" && python LwaCas13a_Regression_Model.py )
  YA="$(pesos_entrenados)"
  [ -n "$YA" ] || fallar "el entrenamiento terminó pero no dejó ningún .pt ni .pth. La línea torch.save puede guardar en otra ruta, o el guion puede haber fallado sin devolver error. Mirar su salida."
  echo "  pesos en $YA"
fi

paso "Preparando los candidatos de este proyecto"
python "$REPO_RAIZ/tools/fu_model/01_prepare_csv.py"

paso "Codificando con sus encoders"
ENCODER="$(find "$FU_REPO" -name '*ncod*' -name '*.py' | head -1)"
[ -n "$ENCODER" ] || fallar "no encuentro el guion de codificación en $FU_REPO. Mirar qué ficheros hay y seguir el README a mano desde aquí."
echo "  usando $(basename "$ENCODER")"
( cd "$(dirname "$ENCODER")" && python "$(basename "$ENCODER")" )

paso "Prediciendo"
python "$REPO_RAIZ/tools/fu_model/02_predict.py"

paso "Puntuando el panel"
python "$REPO_RAIZ/workflow/31_fu_activity.py" --predicciones "$FU_WORKDIR/predicciones_fu.csv"

echo
echo "Listo. El informe queda en docs/reports/fu_activity.md"
