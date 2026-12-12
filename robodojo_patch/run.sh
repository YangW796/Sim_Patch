#!/bin/bash
set -eo pipefail
here=$(dirname "$(realpath "$0")")
out=$(realpath -m "${1:?output}")
mkdir -p "$out"
test ! -e "$out/report.json"
exec >"$out/run.log" 2>&1
cd "${ROBODOJO_ROOT:?Set ROBODOJO_ROOT to the RoboDojo checkout}"
export ROBODOJO_ROOT="$PWD"
export ROBODOJO_PYTHON="${ROBODOJO_PYTHON:-$PWD/.venv/bin/python}"
export DOJO_WARP_LD=${LD_LIBRARY_PATH:-}
export CUROBO_KERNEL_BACKEND=cuda_core
export WARP_CACHE_PATH="$out/cache/warp"
export DOJO_WARP_PYTHON=${DOJO_WARP_PYTHON:-$here/.venv/bin/python}
export DOJO_LOCAL_STAND="$out/camera-stand.usd"
export DOJO_MATERIAL_REPORT="$out/materials.json"
if [[ ${DOJO_KEEP_STAGE:-1} == 1 ]]; then export DOJO_SNAPSHOT="$out/reset.usdc"; fi
unset PYTHONPATH PYTHONHOME
export PYTHONUNBUFFERED=1
for file in "$ROBODOJO_PYTHON" "$DOJO_WARP_PYTHON" third_party/IsaacLab/apps/isaaclab.python.headless.kit; do
    if [[ ! -f "$file" ]]; then echo "Missing prerequisite: $file" >&2; exit 1; fi
done
: "${OMNI_KIT_ACCEPT_EULA:?Review and accept the Isaac Sim license before running}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PXR_WORK_THREAD_LIMIT=3 MKL_NUM_THREADS=1
export HOME="$out/home" XDG_CONFIG_HOME="$out/config" XDG_CACHE_HOME="$out/cache"
mkdir -p "$HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
export VK_DRIVER_FILES=/dev/null VK_ICD_FILENAMES=/dev/null
nvidia-smi --query-gpu=name,driver_version --format=csv
"$DOJO_WARP_PYTHON" -I "$here/localize_stand.py" "$PWD/Assets/Object/RoboDojo/Geometry/camera_stand/00000/object.usd" "$DOJO_LOCAL_STAND"
cd "$here"
timeout -k 15 420 "$ROBODOJO_PYTHON" -m probes.check "$out" "${2:-stack_bowls}"
test -s "$out/report.json"
