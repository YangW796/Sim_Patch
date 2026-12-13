# RoboDojo · Headless PhysX 与 Warp RGB-D

[渲染对照](render_comparison.md)按任务并排展示官方首帧、自研 Warp 和 Newton Warp。共 54 项，有 32 项官方首帧。只保留最新一次同快照验收的头部、左腕、右腕三视角。53 项有双后端结果，随机倒液仅列未验收原因。可在 GitHub 直接查看，离线阅读请保留同级的 `img/` 目录。

## 目录与入口

- 根目录保留外部调用入口。仿真端通过 `patch.py` 安装采集补丁，`localize_stand.py` 准备相机支架，隔离进程通过 `render.py` 加载选定后端。
- `dojo_runtime/` 管理任务布局、瓶体碰撞绑定和进程通信。`rendering/` 负责共享的 USD 几何、形变数据、材质、相机与照明。`custom_warp/` 和 `newton_warp/` 分别实现各自的渲染后端。
- `probes/` 放置原生任务验收、资产审计、批处理和对比工具。运行时无需导入验收代码。
- 从补丁根目录运行下文的 `-m` 命令。新增后端测试放在 `tests/custom/` 或 `tests/newton/`，命名为 `test_*.py`。每组自动发现本组测试，再用同一后端执行共享反射检查。每项检查独立启动进程，失败即停止。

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
"$DOJO_WARP_PYTHON" -m tests custom
```

自研组在 CPU 上检查隔离、光照、投影与反射，投影测试也读取真实 USDZ、材质和贴图。若要单独核查资产，可运行 `"$DOJO_WARP_PYTHON" -m probes.audit_assets "$WORK/dojo-assets.json"`。新终端需恢复 PATCH、WORK、ROBODOJO_ROOT 和两套解释器变量。

### 可选的 Newton Warp 后端

- `custom_warp/` 是默认后端，使用自研 Warp 光线追踪、材质、环境光与阴影，支持原有粒子检查。原来的启动命令不变。
- `newton_warp/` 用 Newton SensorCamera 批量渲染固定布局的场景。依旧由 RoboDojo 的 Isaac Sim PhysX 推进物理，使用原生控制和相机。布料和液体通过原生表面同步，见第 4 节。
- `patch.py` 和 `dojo_runtime/worker.py` 管理相机、隔离进程及数据交换。两套后端共用 `rendering/usd_geometry.py`、`rendering/surface.py` 和 `rendering/camera_rays.py`。不可在同一解释器中混装两种 Warp 版本。

从补丁目录执行以下命令，保留上面的原生仿真和自研渲染环境，另建一个渲染解释器。

```bash
uv venv --python 3.12 "$WORK/dojo-newton-env"
export DOJO_NEWTON_PYTHON="$WORK/dojo-newton-env/bin/python"
uv pip install --python "$DOJO_NEWTON_PYTHON" -r newton_warp/requirements.txt
"$DOJO_NEWTON_PYTHON" -m tests newton
export DOJO_RENDERER=newton_warp
```

然后执行第 3 节，日志中核对 `Newton cuda:0` 和 `views`、`batches`。恢复默认时执行 `export DOJO_RENDERER=custom_warp`，重启采集进程。切换时请使用不同输出目录。两种模式都需要 DOJO_WARP_PYTHON 准备相机支架。

Newton 首帧从 USD 建立视觉模型，纯刚体场景随后只同步各网格世界变换，重新拟合 BVH。相机使用实时外参，内参与尺寸相同的视角一次提交，不同环境通过 world_indices 隔离。使用 forward_depth_image 输出米制光轴深度。切换布局、网格、比例、可见性或材质后必须调用 `capture_manager.reset()`，再采集首帧。每次 reset 会重建渲染进程，异步局部重置尚未验证。

### 光照、遮挡与反射

两套后端共用 `rendering/usd_lights.py`、`rendering/usd_dome.py`、`rendering/studio.py` 和 `rendering/display.py`。Newton SensorCamera 输出首交点的材质色、世界法线、形状编号与光轴深度，二次射线查询当前世界的 Newton 网格 BVH。自研 Warp 直接查询快照网格。共用着色逻辑不会修改物理状态或深度。

- 每条主射线对矩形灯分层采样 4 次，另发射 4 条短射线估计接触遮挡。在材质和深度边界内过滤光照噪声。两套后端在 GPU 上均默认使用 3 × 3 主射线超采样。
- 两个后端都从 USD 材质实例读取 `diffuse_tint`，与原始底色贴图在线性空间相乘。传送带边框和深灰配件共用白色金属贴图，核查时需同时检查贴图路径与实例颜色。
- 从 DomeLight 提取不同模糊程度的 HDR 环境贴图。无旋转的 Z 朝上场景采用 RoboDojo 摄影棚方向，显式旋转的场景使用 USD 变换。背景与反射共用方向约定。
- 对地板、桌面朝上的表面追踪一次粗糙反射。近物体返回近似材质色，玻璃按不透明度透出环境，远处间接光用环境贴图估算。地板和桌面的高频纹理预滤至最长边 1024 像素，相机尺寸保持原值。这里没有完整执行 MDL 清漆、法线贴图、多次反射或 RTX 全局光照。
- 支架和关节的着色使用 USD 金属度、基色与粗糙度。镜面射线与矩形灯求交，检查中间遮挡。深色金属反射强度与 Mahogany 木材通道增益按官方示范近似校准，未修改原始 USD。只在识别出房间窗玻璃时按其实际范围约束地板上的透窗亮区。
- Newton 在 CPU 上默认单采样。可用 `DOJO_NEWTON_SSAA=3` 开启 9 条主射线，或用 `DOJO_NEWTON_SSAA=1` 优先吞吐。RGB 采用 Lanczos 缩回相机分辨率，深度和网格编号取中心射线，不做插值。提高采样率会增加显存和计算开销，同标定视图按像素预算分批。近远裁剪对首交点深度生效。腕部斜视、透明容器与反光高光仍需逐场景核查。
- Newton 对命中半透明材质的子像素沿原相机光线继续查询，只为这些子像素合成后方颜色。玻璃后的墙板保留材质与木纹，未命中时采样环境贴图。最多追加 16 层，剩余透光率低于 0.2% 时结束。深度与物体编号始终保留首交点。支持固定不透明度，不模拟折射、焦散或逐像素透明贴图。可用 `"$DOJO_NEWTON_PYTHON" -m tests.newton.test_transmission` 核对两个环境中不同底色、两层玻璃和首层深度。

灯光配置可查 `materials.json`。两套后端都支持 `DOJO_WARP_EV`，调整灯光后须 reset。升级 Newton 后，复查 `newton_warp/lighting.py` 使用的网格、活动叶节点和分世界 BVH 接口。运行上面的反向灯光、动态表面和反射测试。反射测试在相机视锥外左右移动红色物体，检查地面倒影方向与深度不变。比较性能时分开统计首次转换、预热后的更新、读回和 PNG 写盘耗时。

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
grep -E 'cuda:0 .*triangles|Newton cuda:0' "$out/smoke/run.log"
```

检查 front、wrist_left、wrist_right 和 after 的 PNG 与 NPY。前三张为头部与双腕，最后一张为右臂向上执行 2 cm IK 指令后复采的右腕。默认 640×480，深度为光轴距离，单位米。views.json 保存相机内参及 GL 世界位姿。report.json 记录实际布局、文件校验值、末端与腕相机位移和耗时。探针要求两者移动至少 1 cm，位移差不超过 3 mm，且深度发生变化。

如保留了 reset.usdc 和 views.json，且配置了两个渲染解释器，可对同一份重置快照做逐像素比较。左列自研，右列 Newton。替换输出路径以避免覆盖已有结果。CPU 模式在命令末尾加 `--device cpu`，自研后端在 CPU 上只做单采样。

```bash
"$DOJO_WARP_PYTHON" -m probes.compare_renderers "$out/smoke" "$out/comparison"
cat "$out/comparison/depth.json"
```

检查两套后端共同有效的深度覆盖率、单边失效像素数、深度差的第 99 百分位和超过 1 mm 的像素数。这只能说明两套后端之间的一致性。需另外检查 `custom-left-newton-right.png` 中的材质、阴影与遮挡。

## 4. 批量验收

```bash
cd "$PATCH"
for suite in rigid particles; do
  dir="$out/$suite"
  args=()
  if [ "$suite" = particles ]; then args+=(--particles); fi
  "$ROBODOJO_PYTHON" -m probes.batch "$dir" --plan "${args[@]}" || break
  DOJO_KEEP_STAGE=0 "$ROBODOJO_PYTHON" -m probes.batch "$dir" --parallel 1 || echo "请检查 $dir"
  "$DOJO_WARP_PYTHON" -m probes.review "$dir"
done
```

- 先核对 tasks.json，确认范围后再增加并发。每个并发独占一个 Kit 和一个渲染进程。已有 result.json 的条目包括失败项都会跳过。复测请换新目录。
- 打开 index.html 和 review.json，沿每个 result.json 的 path 找到尝试目录。粒子任务还需检查 motion.json、物理错误和四个运动快照。进程退出码为零也可能有碰撞错误。
- DOJO_LAYOUT_INDEX 默认 0，对应 seed 0 目录下按文件尾号排序的索引。初始场景不稳定时最多尝试三个布局。按实际 layout_file 和 layout_sha256 复现。
- DOJO_KEEP_STAGE=0 关闭额外的初始 USD 保存。DOJO_WARP_EV 调整曝光，默认为 0。快照、运行日志和材质清单可能含本机资产路径，请勿直接提交。

### Newton 关节和传送带探针

在 Newton 模式下可对关节或传送带任务单独开启固定头部相机复采。只在专用验收环境使用，不能用于策略执行。请同时检查 object-motion.json、object-before.png 和 object-after.png。常规验收不会执行额外扰动。

```bash
DOJO_VERIFY_OBJECTS=1 bash run.sh "$out/joints" press_by_number
DOJO_VERIFY_OBJECTS=1 bash run.sh "$out/belt" match_and_pick_from_conveyor
```

关节任务直接在关节限位内设置测试位置后推进仿真。传送带任务自然推进两秒。网格变化来自物体的 USD 世界变换，深度和颜色差异统计整幅图。只验证物体与相机更新，不证明抓取、按压或传送带表面纹理动画正确。

Newton 1.9 对数组贴图的默认缓存键只抽样部分像素，可能把不同的数字牌误判成同一张图。补丁在建模前对每个纹理源的完整像素计算一次摘要，将形状与数据类型一并计入缓存键。升级依赖后需要重新运行 `"$DOJO_NEWTON_PYTHON" -m tests.newton.test_texture`，并检查数字卡、随机背景与衣物图案。

### Newton 布料与液体

使用上文独立环境，设置 `DOJO_RENDERER=newton_warp`。最小验收可分别执行

```bash
bash run.sh "$out/cloth" fold_clothes
bash run.sh "$out/fluid" pour_liquid_into_cup
```

- 保留原生 PhysX 的粒子仿真和 USD 回写。Newton 接收可见表面，不另行计算碰撞、流体或布料动力学。不能用这个选项修复原生粒子接触失败。
- 每次观测从当前 USD 时刻同步衣物顶点，按初始材质分区保留三角面角点与 UV。液体沿用每个粒子系统的 Isosurface，同时更新顶点和三角形索引。不同环境独立选择对应表面。动态网格更新后重建形状 BVH，其他网格继续沿用首次加载的材质。仅支持固定拓扑的衣物和单材质的三角化液面。液面贴图使用 Newton 的立方投影，避免沿用拓扑改变前的 UV 索引。
- `motion.json` 保存四个时刻的物理状态统计和按形状首交点计算的可见像素，`motion-*.png` 和 `motion-*.npy` 为对应 RGB 和光轴深度。验收时核对 `diagnostics.json` 的非刚性位移、可见像素、抬瓶时随动比例、倾倒后瓶内比例和液体高度变化。多瓶场景分别查看各表面可见性。批次以 `review.json` 为准，单次进程退出码不能证明物理正常。
- 受控扰动与倾倒探针不验证策略能完成叠衣或将水倒入目标杯。随机倒液仍因上游粒子接触问题从批次中排除。

## 5. 扩展与排障

以 run.sh 和 probes/check.py 作为最小接入示例。probes/native.py 管理官方配置、重置和右臂探针。启动前仅调用一次 patch.install，首次导入仿真模块须在 Kit 启动后。自定义控制时使用 Probe.task_env 访问原生环境，用 Probe.capture 采集，最终调用 close。不要把验收专用的 lift_right 和 probes.particles.experiment 放进策略循环。

- 启动失败先看 run.log 和 error.log，确认运行的是原生解释器且动态库可见。相机支架本地化检查失败时核对资产版本。dojo_runtime/worker.py 的单次采集超时为 240 秒，run.sh 的单任务限时为 420 秒。
- 禁用 Vulkan 后 Kit 可能记录图形探测失败。需检查 Warp CUDA 帧、物理状态及复采，不要忽略 GPU 设备丢失、黑帧或 PhysX 碰撞错误。
- 保持 Fabric 关闭并启用物理和粒子状态回写。上游场景管理器使用 CPU 接口才能创建液体，粒子计算仍需要 GPU。不能在动作后复用旧几何。
- 变更 SDK、资产、控制或渲染实现后重新验证真实任务。不要分发上游资产、SDK、环境、带路径的日志或系统凭据。

## 单 Kit 多环境采集

独立入口默认仍运行单环境。接入原生多环境任务时，先用相同任务、布局和相机列表验证。由上游同时创建各环境、设置布局、推进物理。每次观测传入所需环境和相机下标，例如

```python
env_ids = list(range(8))
names = list(env.camera_manager.camera_names[0])
cam_ids = [names.index(name) for name in ("cam_head", "cam_left_wrist", "cam_right_wrist")]
frames = env.capture_manager.step(env_ids=env_ids, cam_ids=cam_ids)
head_rgb = frames[0]["rgb"][3]["data"]  # 第四个选中环境的头部图
head_depth = frames[0]["distance_to_image_plane"][3]["data"]
```

返回顺序为相机、标注类型、所选环境顺序。每个环境使用自己的世界系相机外参。反投影至单环境局部坐标时须处理该环境的原点偏移。自研后端每批只导出一份 USD，在独立渲染进程中逐环境选择 /World/envs/env_N 并屏蔽同级其他副本，保留公共场景和灯光。所有相机共享本批物理时刻，出图仍按环境和相机依次进行。单场景的材料报告只覆盖首个渲染环境。

可在补丁目录用 `"$DOJO_WARP_PYTHON" -m tests.custom.test_isolation` 检查不同环境重叠几何的光轴深度。该测试不运行仿真。原生多环境已在 H200 的 stack_bowls 同布局上做受控移动验证，未验证异步重置、多任务混排或粒子跨环境隔离。
