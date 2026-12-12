# RoboDojo · Headless PhysX 与 Warp RGB-D

[离线渲染对照](render_comparison.html)涵盖 54 个任务的三视角与移动后复采，含 32 组官方示范、早期和当前 Warp 头部图像对照。下载到本地后用浏览器打开。

## 适用范围

本目录提供独立的双臂 ARX X5 验收入口。上游 RoboDojo 创建物体、控制机器臂并运行物理仿真。补丁在进程内选择 headless Kit，关闭默认画面输出，将仿真状态写回 USD，交给独立的 Warp CUDA 进程渲染头部和双腕 RGB-D。无需修改上游资产或安装另一个补丁。

已知组合为 Linux x86_64、H200、Python 3.11、Isaac Sim 5.1、Isaac Lab 2.3、cuRobo v2。建议先用一张可见 GPU、一个 Kit 进程和一个环境验证。需要 NVIDIA 驱动、可用 CUDA、Bash、GNU coreutils、Git LFS、uv，以及上游构建要求的工具链。

| 能力 | 验证边界 |
|---|---|
| 刚体、关节和传送带 | 原适配在 H200 上验证了 40 + 7 + 2 项的重置、三视角、右臂移动与复采 |
| 布料 | 两项折衣任务的局部扰动与动态网格通过 |
| 液体 | 普通和按语言倒液的受控抬瓶及出瓶通过，未验证倒杯成功率 |
| 随机倒液 | GPU 粒子与部分凸碰撞网格不兼容，默认排除 pour_liquid_into_cup_random |

上述数字来自原适配。独立版改写了启动和控制入口，部署后请重新跑下方单任务及批次。探针不会运行策略、统计官方回报或证明所有种子可用。近似光照、透明材质和无 UV 贴图与 RTX 有差异。

## 1. 取得源码和资产

以下命令用 Bash，在本文件所在目录开始。把上游代码和运行结果放在独立工作目录。可将 WORK 改成自己的可写目录。

```bash
export PATCH="$(pwd -P)"
export WORK="$HOME/sim-work"
mkdir -p "$WORK"
export ROBODOJO_ROOT="$WORK/RoboDojo"
git clone https://github.com/RoboDojo-Benchmark/RoboDojo.git "$ROBODOJO_ROOT"
cd "$ROBODOJO_ROOT"
git checkout 2184bf8844ea9d205382c4aefa3a694311418251
git submodule update --init --recursive
```

已有原生环境时直接将 ROBODOJO_ROOT 指向现有仓库，跳过 clone 和重装。先阅读 [上游安装文档](https://robodojo-benchmark.com/doc/usage/install-and-download/) 与 scripts/install.sh。该脚本可能安装系统软件、配置 Conda 和接受上游条款。仅在认可这些操作的新环境执行。

```bash
bash scripts/install.sh --install
# 若刚安装 Conda，先初始化 shell，并恢复上一步环境变量
conda activate RoboDojo
export ROBODOJO_PYTHON="$(command -v python)"
bash scripts/init_assets.sh
```

也可自行准备 Python 3.11 原生解释器并设置 ROBODOJO_PYTHON。上游资产来自 [RoboDojo 数据集](https://huggingface.co/datasets/RoboDojo-Benchmark/RoboDojo)。保留 Assets 内目录结构和子模块。检查下列路径均指向实际文件，避免残留 LFS 指针。

```bash
cd "$ROBODOJO_ROOT"
"$ROBODOJO_PYTHON" -V
test -f third_party/IsaacLab/apps/isaaclab.python.headless.kit
test -d third_party/curobo && test -d XPolicyLab
test -f Assets/Object/RoboDojo/Geometry/camera_stand/00000/object.usd
test -f Assets/Eval_Layout/RoboDojo/arx_x5/0/stack_bowls_0.json
```

## 2. 隔离渲染依赖

Kit 自带的 USD 和 Warp 与独立渲染环境版本不同。不要把 requirements.txt 装进 Isaac Sim 环境。以下命令创建新的 Python 3.12 环境。

```bash
cd "$PATCH"
uv venv --python 3.12 "$WORK/dojo-warp-env"
export DOJO_WARP_PYTHON="$WORK/dojo-warp-env/bin/python"
uv pip install --python "$DOJO_WARP_PYTHON" -r requirements.txt
"$DOJO_WARP_PYTHON" test_projection.py
"$DOJO_WARP_PYTHON" test_lighting.py
```

前两个测试在 CPU 上运行，投影测试也读取真实 USDZ、材质和贴图。若要单独核查资产，可运行 `"$DOJO_WARP_PYTHON" audit_assets.py "$WORK/dojo-assets.json"`。新终端需恢复 PATCH、WORK、ROBODOJO_ROOT 和两套解释器变量。

## 3. 运行首个任务

请先阅读并接受适用的 NVIDIA 软件条款。仅在已接受时设置确认变量。不要将这些设置写入公共登录脚本。运行时保持仿真目录可读，输出目录可写。

```bash
cd "$PATCH"
nvidia-smi
export OMNI_KIT_ACCEPT_EULA=YES
export ACCEPT_EULA=YES
out="$(mktemp -d "$WORK/dojo-run.XXXXXXXX")"
echo "$out"
bash run.sh "$out/smoke" stack_bowls
cat "$out/smoke/report.json"
grep 'cuda:0 .*triangles' "$out/smoke/run.log"
```

检查 front、wrist_left、wrist_right 和 after 的 PNG 与 NPY。前三张为头部与双腕，最后一张为右臂向上执行 2 cm IK 指令后复采的右腕。默认 640×480，深度为光轴距离，单位米。views.json 保存相机内参及 GL 世界位姿。report.json 记录实际布局、文件校验值、末端与腕相机位移和耗时。探针要求两者移动至少 1 cm，位移差不超过 3 mm，且深度发生变化。

## 4. 批量验收

```bash
cd "$PATCH"
for suite in rigid particles; do
  dir="$out/$suite"
  args=()
  if [ "$suite" = particles ]; then args+=(--particles); fi
  "$ROBODOJO_PYTHON" batch.py "$dir" --plan "${args[@]}" || break
  DOJO_KEEP_STAGE=0 "$ROBODOJO_PYTHON" batch.py "$dir" --parallel 1 || echo "请检查 $dir"
  "$DOJO_WARP_PYTHON" review.py "$dir"
done
```

- 先核对 tasks.json，确认范围后再增加并发。每个并发独占一个 Kit 和一个渲染进程。已有 result.json 的条目包括失败项都会跳过。复测请换新目录。
- 打开 index.html 和 review.json，沿每个 result.json 的 path 找到尝试目录。粒子任务还需检查 motion.json、物理错误和四个运动快照。进程退出码为零也可能有碰撞错误。
- DOJO_LAYOUT_INDEX 默认 0，对应 seed 0 目录下按文件尾号排序的索引。初始场景不稳定时最多尝试三个布局。按实际 layout_file 和 layout_sha256 复现。
- DOJO_KEEP_STAGE=0 关闭额外的初始 USD 保存。DOJO_WARP_EV 调整曝光，默认为 0。快照、运行日志和材质清单可能含本机资产路径，请勿直接提交。

## 5. 扩展与排障

以 run.sh 和 check.py 作为最小接入示例。native.py 管理官方配置、重置和右臂探针。启动前仅调用一次 patch.install，首次导入仿真模块须在 Kit 启动后。自定义控制时使用 Probe.task_env 访问原生环境，用 Probe.capture 采集，最终调用 close。不要把验收专用的 lift_right 和 particles.experiment 放进策略循环。

- 启动失败先看 run.log 和 error.log，确认运行的是原生解释器且动态库可见。相机支架本地化检查失败时核对资产版本。worker.py 的单次采集超时为 240 秒，run.sh 的单任务限时为 420 秒。
- 禁用 Vulkan 后 Kit 可能记录图形探测失败。需检查 Warp CUDA 帧、物理状态及复采，不要忽略 GPU 设备丢失、黑帧或 PhysX 碰撞错误。
- 保持 Fabric 关闭并启用物理和粒子状态回写。上游场景管理器使用 CPU 接口才能创建液体，粒子计算仍需要 GPU。不能在动作后复用旧几何。
- 变更 SDK、资产、控制或渲染实现后重新验证真实任务。不要分发上游资产、SDK、环境、带路径的日志或系统凭据。
