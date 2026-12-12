# Sim Patch

在无窗口 Linux 环境使用 NVIDIA Warp 生成仿真 RGB-D。两个目录独立使用，分别安装依赖。上游仓库、仿真运行时、资产和预训练权重均需自行获取，使用时请遵守各自的许可和数据条款。

| 补丁 | 用途 | 安装与验证 |
|---|---|---|
| RoboDojo | 双臂 ARX X5 原生重置、右腕控制探针、三相机和粒子动态观测 | [robodojo_patch](robodojo_patch/AGENTS.md) |
| RoboColiseum | Genie Sim 实例解析、USD 场景组合、PhysX 步进、Warp 相机及单任务在线首帧探针 | [robocoliseum_patch](robocoliseum_patch/AGENTS.md) |

离线渲染对照可直接下载 [RoboDojo · 54 个任务](https://raw.githubusercontent.com/YangW796/Sim_Patch/main/robodojo_patch/render_comparison.html) 和 [RoboColiseum · 145 个任务](https://raw.githubusercontent.com/YangW796/Sim_Patch/main/robocoliseum_patch/render_comparison.html)。将文件保存为 HTML 后在浏览器打开，所有预览图均已内嵌。

建议先运行各自的 CPU 测试，再使用一张支持 CUDA 的 GPU 验证单任务。图像通过、物理通过和官方任务成功是三个独立结论。本文档中的测试范围不代表策略基准成绩。

请把本地虚拟环境、日志、相机输出、场景快照和下载的资产放在发布目录之外。运行结果可能包含本机文件名和资产路径。公开问题报告前请先脱敏。
