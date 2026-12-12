# RoboColiseum · Genie Sim 场景与 Warp RGB-D

[渲染对照](render_comparison.md)涵盖 145 个任务的场景组合与物理步进后画面，含 1 个在线重置首帧。可在 GitHub 直接查看，离线阅读请保留同级的 `img/` 目录。

## 选择运行路径

| 入口 | 所需环境 | 能验证的内容 |
|---|---|---|
| check_camera.py、check_shadow.py | 独立 Python 3.12，支持 CPU | 针孔投影、像素比例、深度、掩码、阴影及抗锯齿 |
| render_stage.py | 同上，另备可解析引用的 USD | 给定相机、给定时刻的 RGB-D |
| run.sh catalog | Genie Sim 源码、官方资产、Isaac Sim 独立 SDK、可用 NVIDIA GPU | 组合任务实例与机器人，使用精简 Kit 步进并导出，独立 Warp 出图 |
| run.sh reset | 另需完整原生 Genie Sim 环境和 ROS 2 | 一个指定任务的 PiEnv.reset 首次观测，返回后退出 |

原适配在 H200 上完成了 145 个 Isaac 任务各一个实例的场景步进与出图。在线首帧探针只覆盖 g2op_if_pick_block_color 的实例 1。没有验证所有实例的在线控制、任务随机化或官方成功率。独立版改动了入口和路径，使用前请在目标机器重测。不要将 catalog 的 rendered 当作在线 reset 成功。

## 1. 安装渲染环境并运行 CPU 回归

使用 Linux x86_64、Bash、GNU coreutils、Git 和 uv。以下命令在本文件所在目录开始，保持同一个 Bash 会话。可替换 WORK，所有资产和结果留在补丁目录之外。

```bash
export PATCH="$(pwd -P)"
export WORK="$HOME/sim-work"
mkdir -p "$WORK"
uv venv --python 3.12 "$WORK/coliseum-warp-env"
export WARP_PYTHON="$WORK/coliseum-warp-env/bin/python"
uv pip install --python "$WARP_PYTHON" -r requirements.txt
"$WARP_PYTHON" check_camera.py --device cpu
"$WARP_PYTHON" check_shadow.py
```

若已有 USD，设置 STAGE 为实际场景文件、CAMERA 为该文件的 USD 相机 prim 路径，然后运行下列命令。按实际相机设置宽高，示例尺寸只对应示例相机。输入场景须包含机器人、任务物体和相机，确保外部文件引用可读。

```bash
"$WARP_PYTHON" render_stage.py "$STAGE" "$CAMERA" "$WORK/frame" --size 640 400 --device cpu
```

## 2. 准备真实场景

参考 [RoboColiseum 本地基准](https://github.com/RoboColiseum/RoboColiseum#local-benchmark)、[Genie Sim](https://github.com/AgibotTech/genie_sim) 和 [GenieSimAssets](https://huggingface.co/datasets/agibot-world/GenieSimAssets)。参考组合为 Genie Sim 3.6.0、Isaac Sim 6.2.0 Linux 独立 SDK 和 CUDA GPU。SDK 与 RoboDojo 的 Isaac 环境分开安装。使用已有仓库时跳过下载并显式导出对应变量。

```bash
export SIM_REPO_ROOT="$WORK/genie_sim"
export SIM_ASSETS="$WORK/geniesim_assets"
export ISAAC_SIM_ROOT="$WORK/isaac-sim"
git clone https://github.com/AgibotTech/genie_sim.git "$SIM_REPO_ROOT"
git -C "$SIM_REPO_ROOT" checkout 4b0790ead644863c380e7b9e2c1ea25b2a57087e
uvx --from huggingface_hub hf download agibot-world/GenieSimAssets \
  --repo-type dataset --revision 12f41e388a953cc2aeb0fe5b8eb516750c8321d9 \
  --local-dir "$SIM_ASSETS"
```

下载完整资产可能需要较大磁盘空间。按上游说明完成分包解压和校验，SIM_ASSETS 指向已展开的根目录。仅有训练数据或策略权重无法组合评测场景。另行从 NVIDIA 获取对应 SDK，解包至 ISAAC_SIM_ROOT，确保它的直接子目录包含 kit、exts 和 extscache。不要向 SDK 自带 Python 注入独立渲染环境的 USD 包。

```bash
cd "$PATCH"
test -x "$ISAAC_SIM_ROOT/python.sh"
test -f "$ISAAC_SIM_ROOT/kit/kit_app.py"
test -d "$SIM_REPO_ROOT/source/geniesim_benchmark/src/geniesim_benchmark"
"$WARP_PYTHON" task_inputs.py --entry g2op_if_pick_block_color --instance 1
```

检查 missing 为空，再确认机器人、背景、前景实例及其间接引用存在。task_inputs.py 只检查入口文件。若要获取完整任务清单，使用上游 CLI，建议额外隔离环境。

```bash
uv venv --python 3.12 "$WORK/coliseum-cli"
uv pip install --python "$WORK/coliseum-cli/bin/python" -e "$SIM_REPO_ROOT/source/geniesim_cli"
export GENIESIM_ASSETS_PATH="$SIM_ASSETS"
GENIESIM_SKIP_AUTOBOOT=1 "$WORK/coliseum-cli/bin/geniesim" assets list --source huggingface > "$WORK/tasks.txt"
"$WARP_PYTHON" task_inputs.py --catalog "$WORK/tasks.txt" > "$WORK/resolved.json"
head "$WORK/resolved.json"
```

清单应为纯文本，每行首列是任务 ID，包含 `[isaac;` 的行才会选入。若 CLI 版本改变了格式，先检查 total 和 missing，或改用 --entry 指定任务。默认选择实例 1，缺少时选择最小可用编号。

## 3. 单任务与批量运行

确认 GPU 驱动和 NVIDIA SDK 许可。只有接受适用条款后才设置许可变量。先运行一个实例。

```bash
cd "$PATCH"
nvidia-smi
export OMNI_KIT_ACCEPT_EULA=YES
"$WARP_PYTHON" check_camera.py --device cuda:0
out="$(mktemp -d "$WORK/coliseum-run.XXXXXXXX")"
echo "$out"
bash run.sh catalog "$out/single" --entry g2op_if_pick_block_color --instance 1 --workers 1
"$WARP_PYTHON" verify_red_block.py "$out/single/g2op_if_pick_block_color"
```

verify_red_block.py 只针对该实例的目标 ID、640×400 图像、掩码和深度。其他任务按各自的第一台记录相机运行。保留相机配置、镜头畸变和像素比例，避免后处理强行拉伸。

```bash
bash run.sh catalog "$out/catalog" --catalog "$WORK/tasks.txt" --workers 1
"$WARP_PYTHON" render_authored.py "$out/catalog" "$out/posed" --workers 1 --device cuda:0
```

- catalog-results.json 汇总各阶段状态。每个任务目录包含 inputs.json、source.json、组合场景、步进后的 USD、rgb.png、depth_m.npy 和 frame.json。深度为米。只有可解析目标的任务才有目标掩码。近似材质与阴影不保证和 RTX 一致。
- pick_scene.py 读取官方场景与关节目标。step_stage.py 以 physx.kit 启动精简 Kit，默认步进 20 次，每次 1/120 秒。render_stage.py 独立采图。render_authored.py 将步进后的机器人姿态放回初始物体布局，可用于检查初始悬空、穿模和遮挡，不能当成物体已稳定的结果。
- 先单并发，再按显存、内存与 CPU 余量调整。再次执行同一命令会跳过已有完整结果的成功项。任务、实例、设备、资产或代码变化时使用新目录。步骤日志分别为 compose.log、physics.log 和 render.log。
- --device cpu 只改变 Warp 渲染设备。若 PhysX 报无法创建 CUDA 上下文，请检查 GPU 和 SDK。没有 GPU 时使用已有快照出图，避免把 CPU 回归当成原生验收。

## 4. 可选的在线首次观测

此入口与上面的精简 Kit 路径独立。按上游原生安装说明准备能加载 Isaac Sim、Genie Sim、ROS 2 Jazzy、rclpy、tf2_ros 及 coverage 的 Python 3.12 环境。需要时初始化相应 ROS 环境并将其额外模块目录通过 ROS_PYTHONPATH 提供。将 GENIESIM_PY_CMD 设置为原生 Python 可执行文件。官方在线资产引用要求将 SIM_ASSETS 映射到上游约定的 `/geniesim_assets`。脚本只核对该映射，不写系统目录。普通 catalog 无需该挂载。

```bash
cd "$PATCH"
"$GENIESIM_PY_CMD" -V
bash run.sh reset "$out/reset"
cat "$out/reset/returned.json"
```

check_native_reset.py 在原生重置请求观测时导出 USD，使用 Warp 替换头部 RGB，保留原生状态组，写完 returned.json 即结束进程。核对 isaac.log、reset.json 和 frame/visibility.json。该探针不能直接用作连续执行策略的控制器。Kit 仍可能探测图形设备，不能据此推断所有在线路径都已绕开 Vulkan。

## 5. 维护约定

本目录独立维护。修改场景拼装、相机、材质或渲染后，先做 CPU 回归，再检查真实物体、相机位姿、掩码、深度和原生步骤日志。不要提交 SDK、官方资产、带绝对路径的任务输入、快照、日志或环境配置。外部依赖与数据遵循上游许可。
