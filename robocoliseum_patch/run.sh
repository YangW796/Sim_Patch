#!/usr/bin/env bash
set -eo pipefail
here=$(dirname "$(realpath "$0")")
export WARP_PYTHON=${WARP_PYTHON:-$here/.venv/bin/python}
: "${SIM_REPO_ROOT:?Set the Genie Sim checkout}" "${SIM_ASSETS:?Set the extracted assets}" "${ISAAC_SIM_ROOT:?Set the Isaac Sim SDK root}"
SIM_REPO_ROOT=$(realpath "$SIM_REPO_ROOT")
SIM_ASSETS=$(realpath "$SIM_ASSETS")
export GENIESIM_ASSETS_PATH="$SIM_ASSETS"
ISAAC_SIM_ROOT=$(realpath "$ISAAC_SIM_ROOT")
export SIM_REPO_ROOT SIM_ASSETS ISAAC_SIM_ROOT
export PYTHONPATH="$SIM_REPO_ROOT/source/geniesim_benchmark/src"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PXR_WORK_THREAD_LIMIT=3
test -d "$PYTHONPATH/geniesim_benchmark" && test -d "$SIM_ASSETS" && test -x "$ISAAC_SIM_ROOT/python.sh" || {
    echo "Check SIM_REPO_ROOT, SIM_ASSETS and ISAAC_SIM_ROOT" >&2; exit 2;
}
: "${OMNI_KIT_ACCEPT_EULA:?Review and accept the Kit license before starting the SDK}"
mode=${1:?use catalog or reset}
out=$(realpath -m "${2:?pass a new output directory}")
shift 2
mkdir -p "$out"
case "$mode" in
    catalog)
        exec "$WARP_PYTHON" "$here/validate_catalog.py" "$out" "$@"
        ;;
    reset)
        : "${GENIESIM_PY_CMD:?Set the native Genie Sim interpreter}"
        if [[ ! /geniesim_assets -ef "$SIM_ASSETS" ]]; then
            echo "Native reset needs the asset root mounted at /geniesim_assets" >&2; exit 2
        fi
        if [[ -e "$out/reset.json" || -e "$out/returned.json" ]]; then
            echo "Use a fresh reset directory" >&2; exit 2
        fi
        export ROBOCOLISEUM_RESET_OUTPUT="$out"
        ros="$ISAAC_SIM_ROOT/exts/isaacsim.ros2.core/jazzy"
        export PYTHONPATH="$ros/rclpy:$PYTHONPATH${ROS_PYTHONPATH:+:$ROS_PYTHONPATH}"
        export LD_LIBRARY_PATH="$ros/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
        export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
        "$GENIESIM_PY_CMD" -c 'import rclpy,tf2_ros,coverage'
        timeout -k 15 900 "$GENIESIM_PY_CMD" "$here/check_native_reset.py" >"$out/isaac.log" 2>&1
        test -s "$out/returned.json"
        "$WARP_PYTHON" "$here/verify_red_block.py" "$out/frame"
        ;;
    *) echo "Expected catalog or reset" >&2; exit 2 ;;
esac
