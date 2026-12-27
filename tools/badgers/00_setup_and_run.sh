#!/usr/bin/env bash
# Monta BADGERS (Mantena et al. 2025, doi:10.1038/s41587-024-02422-w) y lo corre
# sobre la entrada que el módulo 37 deja preparada.
#
#   python3 workflow/37_badgers_tcdc.py     # primero, para escribir la entrada
#   conda activate badgers
#   bash tools/badgers/00_setup_and_run.sh
#   python3 workflow/37_badgers_tcdc.py     # otra vez, para leer la salida
#
# Es idempotente: no vuelve a clonar ni a instalar lo que ya esté.
set -euo pipefail

REPO_RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORKDIR="${BADGERS_WORKDIR:-$HOME/badgers_work}"
BADGERS="$WORKDIR/badgers-cas13"
ENTRADA="$REPO_RAIZ/data/37_badgers/entrada"
RESULTADOS="$WORKDIR/resultados"
OBJETIVO="${1:-diff}"
ALGORITMO="${2:-both}"

fallar() { echo "ERROR: $*" >&2; exit 1; }
paso()   { echo; echo "=== $* ==="; }

paso "Comprobando el entorno"
python -c 'import sys; v=sys.version_info; print(f"  Python {v.major}.{v.minor}.{v.micro}")'
python -c 'import sys; sys.exit(0 if sys.version_info[:2]==(3,7) else 1)' \
  || echo "  AVISO: BADGERS pide Python 3.7. Con otra version puede fallar al importar."
git lfs version >/dev/null 2>&1 \
  || fallar "falta git-lfs. Su repositorio guarda los pesos del WGAN como objetos LFS: sin el, la clonacion deja punteros de texto y el fallo no aparece hasta cargar el modelo. Esta en env/badgers.yml."

paso "Comprobando la entrada del modulo 37"
if [ ! -d "$ENTRADA" ]; then
  if [ -f "$REPO_RAIZ/data/04_align/tcdC.aln.fasta" ]; then
    fallar "no existe $ENTRADA, pero el alineamiento de tcdC si esta. Desde el entorno sherlock:  python3 workflow/37_badgers_tcdc.py"
  fi
  fallar "no existe $ENTRADA, y tampoco data/04_align/tcdC.aln.fasta, que es de donde el modulo 37 saca las secuencias. BADGERS va despues del pipeline, no antes. Desde el entorno sherlock:  bash run_all.sh  (unas 3 horas en frio) y luego  python3 workflow/37_badgers_tcdc.py"
fi
N="$(find "$ENTRADA" -name '*.fasta' | wc -l)"
[ "$N" -ge 2 ] || fallar "el objetivo 'diff' necesita dos o mas FASTA en $ENTRADA, y hay $N"
python - "$ENTRADA" <<'PY' || fallar "los FASTA de la entrada no tienen todos la misma longitud. El objetivo 'diff' los exige alineados entre si."
import sys, glob
largos = set()
ficheros = glob.glob(sys.argv[1] + "/*.fasta")
for f in ficheros:
    s, act = [], 0
    for ln in open(f):
        if ln.startswith(">"):
            if act: s.append(act)
            act = 0
        else:
            act += len(ln.strip())
    if act: s.append(act)
    largos |= set(s)
print("  %d ficheros, longitud %s" % (len(ficheros), sorted(largos)))
sys.exit(0 if len(largos) == 1 else 1)
PY

paso "Clonando BADGERS"
mkdir -p "$WORKDIR"
if [ -d "$BADGERS/.git" ]; then
  echo "  ya esta en $BADGERS"
else
  # Su README dice `git lfs clone`, obsoleto desde git-lfs 2.x: con el filtro
  # instalado, git clone ya trae los objetos.
  git lfs install
  git clone https://github.com/broadinstitute/badgers-cas13 "$BADGERS"
fi
GUION="$BADGERS/design_guides.py"
[ -f "$GUION" ] || fallar "no encuentro $GUION. El repositorio puede haber cambiado de estructura; mirar que hay en $BADGERS"

paso "Comprobando que los pesos del WGAN son modelos y no punteros"
PUNTEROS=0
while IFS= read -r f; do
  if head -c 40 "$f" 2>/dev/null | grep -q '^version https://git-lfs'; then
    PUNTEROS=$((PUNTEROS+1))
  fi
done < <(find "$BADGERS" -type f \( -name '*.pt' -o -name '*.pth' -o -name '*.h5' -o -name '*.pkl' \))
if [ "$PUNTEROS" -gt 0 ]; then
  echo "  $PUNTEROS fichero(s) son punteros LFS, no modelos. Recuperandolos:"
  ( cd "$BADGERS" && git lfs pull )
else
  echo "  sin punteros pendientes"
fi

paso "Instalando sus dependencias"
if python -c "import flexs" 2>/dev/null && python -c "import adapt" 2>/dev/null; then
  echo "  adapt y flexs ya estan"
elif [ -x "$BADGERS/setup.sh" ]; then
  ( cd "$BADGERS" && ./setup.sh )
else
  ( cd "$BADGERS" && pip install -r requirements.txt && pip install . )
fi

paso "Disenando ($OBJETIVO, $ALGORITMO)"
echo "  esto puede tardar: 'both' corre el WGAN-AM y el algoritmo evolutivo"
mkdir -p "$RESULTADOS"
( cd "$BADGERS" && python design_guides.py "$OBJETIVO" "$ALGORITMO" "$ENTRADA" "$RESULTADOS" )

paso "Resultados"
find "$RESULTADOS" -maxdepth 1 -name 'results_compiled_*.tsv' -printf '  %p (%s bytes)\n' || true
echo
echo "Ahora, desde el entorno sherlock:"
echo "  python3 workflow/37_badgers_tcdc.py"
