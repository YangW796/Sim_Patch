# RoboDojo 渲染对照

[安装与运行](AGENTS.md) · 54 个任务 · 53 个通过双后端渲染验收 · 32 个有官方头部首帧

每个任务的第一行比较头部视角，下面两行分别比较左腕和右腕。点击图片可查看原尺寸。官方首帧来自 RoboDojo-Benchmark/RoboDojo 的 ARX X5 示范 `episode_0000000.hdf5`。布局和种子未经配对，画面差异可能来自场景随机化。

[刚体（40）](#刚体) · [关节（7）](#关节) · [传送带（2）](#传送带) · [布料（2）](#布料) · [液体（3）](#液体)

## 验收口径

两套后端使用同一份原生 USD 重置快照和相机标定。头部与双腕均为 640 × 480，采用 3 × 3 超采样，中心射线给出光轴深度。头部深度差仅统计两边均有效的像素。53 项头部平均灰度的中位数分别为自研 Warp 87.5 和 Newton Warp 84.8（0–255）。

机械臂和支架的高光依据 USD 金属度和粗糙度计算。木材颜色和透窗环境光经过近似校准。Newton 对玻璃后的场景沿原视线追加采样，深度仍取首交点。间接反射、折射和精细纹理仍有差异。渲染验收不代表策略任务成功。

### 有官方首帧的 32 项光照对照

表中每项取相同头部区域的跨任务中位数。左右灰度差为正表示左侧更亮。官方帧统计使用 WebP，仿真帧统计使用原始 PNG。报告图片均为 WebP。

| 指标 | 官方示范 | 自研 Warp | Newton Warp |
|---|---:|---:|---:|
| 整图平均灰度 | 86.0 | 87.2 | 84.6 |
| 地板左右灰度差 | 65.4 | 75.0 | 75.1 |
| 桌面左右灰度差 | 57.1 | 46.4 | 52.1 |
| 地板平均灰度 | 117.8 | 115.7 | 115.5 |
| 地板亮区占比 | 40.8% | 30.4% | 30.3% |
| 基座区域平均灰度 | 23.7 | 34.7 | 34.7 |
| 左臂区域平均灰度 | 34.7 | 33.2 | 33.0 |

<details>
<summary>查看采样区域</summary>

以 640 × 480 为准。地板取 y 45–77、x 150–239 与 340–429，桌面取 y 110–179、x 130–219 与 420–509。地板灰度与亮区占比取 x 90–539、y 40–77，亮区阈值为灰度 140。基座取 x 236–396、y 426–479，左臂取 x 22–99、y 348–449。区域可能包含道具，这些数值仅用于检查光照方向和强弱。

</details>

## 刚体

40 个任务 · [返回顶部](#robodojo-渲染对照)

### build_tower

头部平均灰度　自研 91.7 · Newton 89.2　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![build_tower 官方示范 · 首帧](img/build_tower-reference.webp)](img/build_tower-reference.webp) | [![build_tower 自研 Warp · 头部](img/build_tower-warp-head.webp)](img/build_tower-warp-head.webp) | [![build_tower Newton Warp · 头部](img/build_tower-newton-head.webp)](img/build_tower-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![build_tower 自研 Warp · 左腕](img/build_tower-warp-left.webp)](img/build_tower-warp-left.webp) | [![build_tower Newton Warp · 左腕](img/build_tower-newton-left.webp)](img/build_tower-newton-left.webp) |
| 右腕 | [![build_tower 自研 Warp · 右腕](img/build_tower-warp-right.webp)](img/build_tower-warp-right.webp) | [![build_tower Newton Warp · 右腕](img/build_tower-newton-right.webp)](img/build_tower-newton-right.webp) |

### arrange_largest_number

头部平均灰度　自研 87.2 · Newton 84.5　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![arrange_largest_number 官方示范 · 首帧](img/arrange_largest_number-reference.webp)](img/arrange_largest_number-reference.webp) | [![arrange_largest_number 自研 Warp · 头部](img/arrange_largest_number-warp-head.webp)](img/arrange_largest_number-warp-head.webp) | [![arrange_largest_number Newton Warp · 头部](img/arrange_largest_number-newton-head.webp)](img/arrange_largest_number-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![arrange_largest_number 自研 Warp · 左腕](img/arrange_largest_number-warp-left.webp)](img/arrange_largest_number-warp-left.webp) | [![arrange_largest_number Newton Warp · 左腕](img/arrange_largest_number-newton-left.webp)](img/arrange_largest_number-newton-left.webp) |
| 右腕 | [![arrange_largest_number 自研 Warp · 右腕](img/arrange_largest_number-warp-right.webp)](img/arrange_largest_number-warp-right.webp) | [![arrange_largest_number Newton Warp · 右腕](img/arrange_largest_number-newton-right.webp)](img/arrange_largest_number-newton-right.webp) |

### classify_objects

头部平均灰度　自研 85.3 · Newton 83.1　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![classify_objects 官方示范 · 首帧](img/classify_objects-reference.webp)](img/classify_objects-reference.webp) | [![classify_objects 自研 Warp · 头部](img/classify_objects-warp-head.webp)](img/classify_objects-warp-head.webp) | [![classify_objects Newton Warp · 头部](img/classify_objects-newton-head.webp)](img/classify_objects-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![classify_objects 自研 Warp · 左腕](img/classify_objects-warp-left.webp)](img/classify_objects-warp-left.webp) | [![classify_objects Newton Warp · 左腕](img/classify_objects-newton-left.webp)](img/classify_objects-newton-left.webp) |
| 右腕 | [![classify_objects 自研 Warp · 右腕](img/classify_objects-warp-right.webp)](img/classify_objects-warp-right.webp) | [![classify_objects Newton Warp · 右腕](img/classify_objects-newton-right.webp)](img/classify_objects-newton-right.webp) |

### cover_blocks

头部平均灰度　自研 87.5 · Newton 84.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![cover_blocks 官方示范 · 首帧](img/cover_blocks-reference.webp)](img/cover_blocks-reference.webp) | [![cover_blocks 自研 Warp · 头部](img/cover_blocks-warp-head.webp)](img/cover_blocks-warp-head.webp) | [![cover_blocks Newton Warp · 头部](img/cover_blocks-newton-head.webp)](img/cover_blocks-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![cover_blocks 自研 Warp · 左腕](img/cover_blocks-warp-left.webp)](img/cover_blocks-warp-left.webp) | [![cover_blocks Newton Warp · 左腕](img/cover_blocks-newton-left.webp)](img/cover_blocks-newton-left.webp) |
| 右腕 | [![cover_blocks 自研 Warp · 右腕](img/cover_blocks-warp-right.webp)](img/cover_blocks-warp-right.webp) | [![cover_blocks Newton Warp · 右腕](img/cover_blocks-newton-right.webp)](img/cover_blocks-newton-right.webp) |

### deposit_coin

头部平均灰度　自研 87.7 · Newton 85.2　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![deposit_coin 官方示范 · 首帧](img/deposit_coin-reference.webp)](img/deposit_coin-reference.webp) | [![deposit_coin 自研 Warp · 头部](img/deposit_coin-warp-head.webp)](img/deposit_coin-warp-head.webp) | [![deposit_coin Newton Warp · 头部](img/deposit_coin-newton-head.webp)](img/deposit_coin-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![deposit_coin 自研 Warp · 左腕](img/deposit_coin-warp-left.webp)](img/deposit_coin-warp-left.webp) | [![deposit_coin Newton Warp · 左腕](img/deposit_coin-newton-left.webp)](img/deposit_coin-newton-left.webp) |
| 右腕 | [![deposit_coin 自研 Warp · 右腕](img/deposit_coin-warp-right.webp)](img/deposit_coin-warp-right.webp) | [![deposit_coin Newton Warp · 右腕](img/deposit_coin-newton-right.webp)](img/deposit_coin-newton-right.webp) |

### fasten_screws

头部平均灰度　自研 86.4 · Newton 83.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![fasten_screws 官方示范 · 首帧](img/fasten_screws-reference.webp)](img/fasten_screws-reference.webp) | [![fasten_screws 自研 Warp · 头部](img/fasten_screws-warp-head.webp)](img/fasten_screws-warp-head.webp) | [![fasten_screws Newton Warp · 头部](img/fasten_screws-newton-head.webp)](img/fasten_screws-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![fasten_screws 自研 Warp · 左腕](img/fasten_screws-warp-left.webp)](img/fasten_screws-warp-left.webp) | [![fasten_screws Newton Warp · 左腕](img/fasten_screws-newton-left.webp)](img/fasten_screws-newton-left.webp) |
| 右腕 | [![fasten_screws 自研 Warp · 右腕](img/fasten_screws-warp-right.webp)](img/fasten_screws-warp-right.webp) | [![fasten_screws Newton Warp · 右腕](img/fasten_screws-newton-right.webp)](img/fasten_screws-newton-right.webp) |

### fill_pen_holder

头部平均灰度　自研 86.3 · Newton 83.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.001%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![fill_pen_holder 官方示范 · 首帧](img/fill_pen_holder-reference.webp)](img/fill_pen_holder-reference.webp) | [![fill_pen_holder 自研 Warp · 头部](img/fill_pen_holder-warp-head.webp)](img/fill_pen_holder-warp-head.webp) | [![fill_pen_holder Newton Warp · 头部](img/fill_pen_holder-newton-head.webp)](img/fill_pen_holder-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![fill_pen_holder 自研 Warp · 左腕](img/fill_pen_holder-warp-left.webp)](img/fill_pen_holder-warp-left.webp) | [![fill_pen_holder Newton Warp · 左腕](img/fill_pen_holder-newton-left.webp)](img/fill_pen_holder-newton-left.webp) |
| 右腕 | [![fill_pen_holder 自研 Warp · 右腕](img/fill_pen_holder-warp-right.webp)](img/fill_pen_holder-warp-right.webp) | [![fill_pen_holder Newton Warp · 右腕](img/fill_pen_holder-newton-right.webp)](img/fill_pen_holder-newton-right.webp) |

### hang_mugs

头部平均灰度　自研 88.1 · Newton 85.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![hang_mugs 官方示范 · 首帧](img/hang_mugs-reference.webp)](img/hang_mugs-reference.webp) | [![hang_mugs 自研 Warp · 头部](img/hang_mugs-warp-head.webp)](img/hang_mugs-warp-head.webp) | [![hang_mugs Newton Warp · 头部](img/hang_mugs-newton-head.webp)](img/hang_mugs-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![hang_mugs 自研 Warp · 左腕](img/hang_mugs-warp-left.webp)](img/hang_mugs-warp-left.webp) | [![hang_mugs Newton Warp · 左腕](img/hang_mugs-newton-left.webp)](img/hang_mugs-newton-left.webp) |
| 右腕 | [![hang_mugs 自研 Warp · 右腕](img/hang_mugs-warp-right.webp)](img/hang_mugs-warp-right.webp) | [![hang_mugs Newton Warp · 右腕](img/hang_mugs-newton-right.webp)](img/hang_mugs-newton-right.webp) |

### imitate_sorting_sequence

头部平均灰度　自研 91.3 · Newton 88.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.001%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![imitate_sorting_sequence 官方示范 · 首帧](img/imitate_sorting_sequence-reference.webp)](img/imitate_sorting_sequence-reference.webp) | [![imitate_sorting_sequence 自研 Warp · 头部](img/imitate_sorting_sequence-warp-head.webp)](img/imitate_sorting_sequence-warp-head.webp) | [![imitate_sorting_sequence Newton Warp · 头部](img/imitate_sorting_sequence-newton-head.webp)](img/imitate_sorting_sequence-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![imitate_sorting_sequence 自研 Warp · 左腕](img/imitate_sorting_sequence-warp-left.webp)](img/imitate_sorting_sequence-warp-left.webp) | [![imitate_sorting_sequence Newton Warp · 左腕](img/imitate_sorting_sequence-newton-left.webp)](img/imitate_sorting_sequence-newton-left.webp) |
| 右腕 | [![imitate_sorting_sequence 自研 Warp · 右腕](img/imitate_sorting_sequence-warp-right.webp)](img/imitate_sorting_sequence-warp-right.webp) | [![imitate_sorting_sequence Newton Warp · 右腕](img/imitate_sorting_sequence-newton-right.webp)](img/imitate_sorting_sequence-newton-right.webp) |

### insert_key

头部平均灰度　自研 87.1 · Newton 84.4　｜　标定一致 · 深度差超过 1 mm 的像素占 0.001%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![insert_key 官方示范 · 首帧](img/insert_key-reference.webp)](img/insert_key-reference.webp) | [![insert_key 自研 Warp · 头部](img/insert_key-warp-head.webp)](img/insert_key-warp-head.webp) | [![insert_key Newton Warp · 头部](img/insert_key-newton-head.webp)](img/insert_key-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![insert_key 自研 Warp · 左腕](img/insert_key-warp-left.webp)](img/insert_key-warp-left.webp) | [![insert_key Newton Warp · 左腕](img/insert_key-newton-left.webp)](img/insert_key-newton-left.webp) |
| 右腕 | [![insert_key 自研 Warp · 右腕](img/insert_key-warp-right.webp)](img/insert_key-warp-right.webp) | [![insert_key Newton Warp · 右腕](img/insert_key-newton-right.webp)](img/insert_key-newton-right.webp) |

### insert_tubes

头部平均灰度　自研 87.3 · Newton 84.7　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![insert_tubes 官方示范 · 首帧](img/insert_tubes-reference.webp)](img/insert_tubes-reference.webp) | [![insert_tubes 自研 Warp · 头部](img/insert_tubes-warp-head.webp)](img/insert_tubes-warp-head.webp) | [![insert_tubes Newton Warp · 头部](img/insert_tubes-newton-head.webp)](img/insert_tubes-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![insert_tubes 自研 Warp · 左腕](img/insert_tubes-warp-left.webp)](img/insert_tubes-warp-left.webp) | [![insert_tubes Newton Warp · 左腕](img/insert_tubes-newton-left.webp)](img/insert_tubes-newton-left.webp) |
| 右腕 | [![insert_tubes 自研 Warp · 右腕](img/insert_tubes-warp-right.webp)](img/insert_tubes-warp-right.webp) | [![insert_tubes Newton Warp · 右腕](img/insert_tubes-newton-right.webp)](img/insert_tubes-newton-right.webp) |

### make_kong

头部平均灰度　自研 90.0 · Newton 87.4　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![make_kong 官方示范 · 首帧](img/make_kong-reference.webp)](img/make_kong-reference.webp) | [![make_kong 自研 Warp · 头部](img/make_kong-warp-head.webp)](img/make_kong-warp-head.webp) | [![make_kong Newton Warp · 头部](img/make_kong-newton-head.webp)](img/make_kong-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![make_kong 自研 Warp · 左腕](img/make_kong-warp-left.webp)](img/make_kong-warp-left.webp) | [![make_kong Newton Warp · 左腕](img/make_kong-newton-left.webp)](img/make_kong-newton-left.webp) |
| 右腕 | [![make_kong 自研 Warp · 右腕](img/make_kong-warp-right.webp)](img/make_kong-warp-right.webp) | [![make_kong Newton Warp · 右腕](img/make_kong-newton-right.webp)](img/make_kong-newton-right.webp) |

### organize_table

头部平均灰度　自研 97.0 · Newton 94.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![organize_table 官方示范 · 首帧](img/organize_table-reference.webp)](img/organize_table-reference.webp) | [![organize_table 自研 Warp · 头部](img/organize_table-warp-head.webp)](img/organize_table-warp-head.webp) | [![organize_table Newton Warp · 头部](img/organize_table-newton-head.webp)](img/organize_table-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![organize_table 自研 Warp · 左腕](img/organize_table-warp-left.webp)](img/organize_table-warp-left.webp) | [![organize_table Newton Warp · 左腕](img/organize_table-newton-left.webp)](img/organize_table-newton-left.webp) |
| 右腕 | [![organize_table 自研 Warp · 右腕](img/organize_table-warp-right.webp)](img/organize_table-warp-right.webp) | [![organize_table Newton Warp · 右腕](img/organize_table-newton-right.webp)](img/organize_table-newton-right.webp) |

### pack_objects_into_box

头部平均灰度　自研 86.2 · Newton 83.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![pack_objects_into_box 官方示范 · 首帧](img/pack_objects_into_box-reference.webp)](img/pack_objects_into_box-reference.webp) | [![pack_objects_into_box 自研 Warp · 头部](img/pack_objects_into_box-warp-head.webp)](img/pack_objects_into_box-warp-head.webp) | [![pack_objects_into_box Newton Warp · 头部](img/pack_objects_into_box-newton-head.webp)](img/pack_objects_into_box-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![pack_objects_into_box 自研 Warp · 左腕](img/pack_objects_into_box-warp-left.webp)](img/pack_objects_into_box-warp-left.webp) | [![pack_objects_into_box Newton Warp · 左腕](img/pack_objects_into_box-newton-left.webp)](img/pack_objects_into_box-newton-left.webp) |
| 右腕 | [![pack_objects_into_box 自研 Warp · 右腕](img/pack_objects_into_box-warp-right.webp)](img/pack_objects_into_box-warp-right.webp) | [![pack_objects_into_box Newton Warp · 右腕](img/pack_objects_into_box-newton-right.webp)](img/pack_objects_into_box-newton-right.webp) |

### play_Xylophone

头部平均灰度　自研 87.1 · Newton 84.5　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![play_Xylophone 官方示范 · 首帧](img/play_Xylophone-reference.webp)](img/play_Xylophone-reference.webp) | [![play_Xylophone 自研 Warp · 头部](img/play_Xylophone-warp-head.webp)](img/play_Xylophone-warp-head.webp) | [![play_Xylophone Newton Warp · 头部](img/play_Xylophone-newton-head.webp)](img/play_Xylophone-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![play_Xylophone 自研 Warp · 左腕](img/play_Xylophone-warp-left.webp)](img/play_Xylophone-warp-left.webp) | [![play_Xylophone Newton Warp · 左腕](img/play_Xylophone-newton-left.webp)](img/play_Xylophone-newton-left.webp) |
| 右腕 | [![play_Xylophone 自研 Warp · 右腕](img/play_Xylophone-warp-right.webp)](img/play_Xylophone-warp-right.webp) | [![play_Xylophone Newton Warp · 右腕](img/play_Xylophone-newton-right.webp)](img/play_Xylophone-newton-right.webp) |

### play_stacking_toy

头部平均灰度　自研 88.2 · Newton 85.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![play_stacking_toy 官方示范 · 首帧](img/play_stacking_toy-reference.webp)](img/play_stacking_toy-reference.webp) | [![play_stacking_toy 自研 Warp · 头部](img/play_stacking_toy-warp-head.webp)](img/play_stacking_toy-warp-head.webp) | [![play_stacking_toy Newton Warp · 头部](img/play_stacking_toy-newton-head.webp)](img/play_stacking_toy-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![play_stacking_toy 自研 Warp · 左腕](img/play_stacking_toy-warp-left.webp)](img/play_stacking_toy-warp-left.webp) | [![play_stacking_toy Newton Warp · 左腕](img/play_stacking_toy-newton-left.webp)](img/play_stacking_toy-newton-left.webp) |
| 右腕 | [![play_stacking_toy 自研 Warp · 右腕](img/play_stacking_toy-warp-right.webp)](img/play_stacking_toy-warp-right.webp) | [![play_stacking_toy Newton Warp · 右腕](img/play_stacking_toy-newton-right.webp)](img/play_stacking_toy-newton-right.webp) |

### play_tic_tac_toe

头部平均灰度　自研 86.1 · Newton 83.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![play_tic_tac_toe 官方示范 · 首帧](img/play_tic_tac_toe-reference.webp)](img/play_tic_tac_toe-reference.webp) | [![play_tic_tac_toe 自研 Warp · 头部](img/play_tic_tac_toe-warp-head.webp)](img/play_tic_tac_toe-warp-head.webp) | [![play_tic_tac_toe Newton Warp · 头部](img/play_tic_tac_toe-newton-head.webp)](img/play_tic_tac_toe-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![play_tic_tac_toe 自研 Warp · 左腕](img/play_tic_tac_toe-warp-left.webp)](img/play_tic_tac_toe-warp-left.webp) | [![play_tic_tac_toe Newton Warp · 左腕](img/play_tic_tac_toe-newton-left.webp)](img/play_tic_tac_toe-newton-left.webp) |
| 右腕 | [![play_tic_tac_toe 自研 Warp · 右腕](img/play_tic_tac_toe-warp-right.webp)](img/play_tic_tac_toe-warp-right.webp) | [![play_tic_tac_toe Newton Warp · 右腕](img/play_tic_tac_toe-newton-right.webp)](img/play_tic_tac_toe-newton-right.webp) |

### plug_in_charger

头部平均灰度　自研 87.2 · Newton 84.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![plug_in_charger 官方示范 · 首帧](img/plug_in_charger-reference.webp)](img/plug_in_charger-reference.webp) | [![plug_in_charger 自研 Warp · 头部](img/plug_in_charger-warp-head.webp)](img/plug_in_charger-warp-head.webp) | [![plug_in_charger Newton Warp · 头部](img/plug_in_charger-newton-head.webp)](img/plug_in_charger-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![plug_in_charger 自研 Warp · 左腕](img/plug_in_charger-warp-left.webp)](img/plug_in_charger-warp-left.webp) | [![plug_in_charger Newton Warp · 左腕](img/plug_in_charger-newton-left.webp)](img/plug_in_charger-newton-left.webp) |
| 右腕 | [![plug_in_charger 自研 Warp · 右腕](img/plug_in_charger-warp-right.webp)](img/plug_in_charger-warp-right.webp) | [![plug_in_charger Newton Warp · 右腕](img/plug_in_charger-newton-right.webp)](img/plug_in_charger-newton-right.webp) |

### pour_balls_into_vase

头部平均灰度　自研 87.6 · Newton 85.0　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![pour_balls_into_vase 官方示范 · 首帧](img/pour_balls_into_vase-reference.webp)](img/pour_balls_into_vase-reference.webp) | [![pour_balls_into_vase 自研 Warp · 头部](img/pour_balls_into_vase-warp-head.webp)](img/pour_balls_into_vase-warp-head.webp) | [![pour_balls_into_vase Newton Warp · 头部](img/pour_balls_into_vase-newton-head.webp)](img/pour_balls_into_vase-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![pour_balls_into_vase 自研 Warp · 左腕](img/pour_balls_into_vase-warp-left.webp)](img/pour_balls_into_vase-warp-left.webp) | [![pour_balls_into_vase Newton Warp · 左腕](img/pour_balls_into_vase-newton-left.webp)](img/pour_balls_into_vase-newton-left.webp) |
| 右腕 | [![pour_balls_into_vase 自研 Warp · 右腕](img/pour_balls_into_vase-warp-right.webp)](img/pour_balls_into_vase-warp-right.webp) | [![pour_balls_into_vase Newton Warp · 右腕](img/pour_balls_into_vase-newton-right.webp)](img/pour_balls_into_vase-newton-right.webp) |

### push_T

头部平均灰度　自研 86.6 · Newton 83.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![push_T 官方示范 · 首帧](img/push_T-reference.webp)](img/push_T-reference.webp) | [![push_T 自研 Warp · 头部](img/push_T-warp-head.webp)](img/push_T-warp-head.webp) | [![push_T Newton Warp · 头部](img/push_T-newton-head.webp)](img/push_T-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![push_T 自研 Warp · 左腕](img/push_T-warp-left.webp)](img/push_T-warp-left.webp) | [![push_T Newton Warp · 左腕](img/push_T-newton-left.webp)](img/push_T-newton-left.webp) |
| 右腕 | [![push_T 自研 Warp · 右腕](img/push_T-warp-right.webp)](img/push_T-warp-right.webp) | [![push_T Newton Warp · 右腕](img/push_T-newton-right.webp)](img/push_T-newton-right.webp) |

### put_bottles_into_dustbin

头部平均灰度　自研 82.5 · Newton 80.3　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![put_bottles_into_dustbin 官方示范 · 首帧](img/put_bottles_into_dustbin-reference.webp)](img/put_bottles_into_dustbin-reference.webp) | [![put_bottles_into_dustbin 自研 Warp · 头部](img/put_bottles_into_dustbin-warp-head.webp)](img/put_bottles_into_dustbin-warp-head.webp) | [![put_bottles_into_dustbin Newton Warp · 头部](img/put_bottles_into_dustbin-newton-head.webp)](img/put_bottles_into_dustbin-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![put_bottles_into_dustbin 自研 Warp · 左腕](img/put_bottles_into_dustbin-warp-left.webp)](img/put_bottles_into_dustbin-warp-left.webp) | [![put_bottles_into_dustbin Newton Warp · 左腕](img/put_bottles_into_dustbin-newton-left.webp)](img/put_bottles_into_dustbin-newton-left.webp) |
| 右腕 | [![put_bottles_into_dustbin 自研 Warp · 右腕](img/put_bottles_into_dustbin-warp-right.webp)](img/put_bottles_into_dustbin-warp-right.webp) | [![put_bottles_into_dustbin Newton Warp · 右腕](img/put_bottles_into_dustbin-newton-right.webp)](img/put_bottles_into_dustbin-newton-right.webp) |

### sort_nesting_dolls_by_size

头部平均灰度　自研 87.6 · Newton 85.0　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![sort_nesting_dolls_by_size 官方示范 · 首帧](img/sort_nesting_dolls_by_size-reference.webp)](img/sort_nesting_dolls_by_size-reference.webp) | [![sort_nesting_dolls_by_size 自研 Warp · 头部](img/sort_nesting_dolls_by_size-warp-head.webp)](img/sort_nesting_dolls_by_size-warp-head.webp) | [![sort_nesting_dolls_by_size Newton Warp · 头部](img/sort_nesting_dolls_by_size-newton-head.webp)](img/sort_nesting_dolls_by_size-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![sort_nesting_dolls_by_size 自研 Warp · 左腕](img/sort_nesting_dolls_by_size-warp-left.webp)](img/sort_nesting_dolls_by_size-warp-left.webp) | [![sort_nesting_dolls_by_size Newton Warp · 左腕](img/sort_nesting_dolls_by_size-newton-left.webp)](img/sort_nesting_dolls_by_size-newton-left.webp) |
| 右腕 | [![sort_nesting_dolls_by_size 自研 Warp · 右腕](img/sort_nesting_dolls_by_size-warp-right.webp)](img/sort_nesting_dolls_by_size-warp-right.webp) | [![sort_nesting_dolls_by_size Newton Warp · 右腕](img/sort_nesting_dolls_by_size-newton-right.webp)](img/sort_nesting_dolls_by_size-newton-right.webp) |

### stack_blocks

头部平均灰度　自研 86.5 · Newton 83.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![stack_blocks 官方示范 · 首帧](img/stack_blocks-reference.webp)](img/stack_blocks-reference.webp) | [![stack_blocks 自研 Warp · 头部](img/stack_blocks-warp-head.webp)](img/stack_blocks-warp-head.webp) | [![stack_blocks Newton Warp · 头部](img/stack_blocks-newton-head.webp)](img/stack_blocks-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![stack_blocks 自研 Warp · 左腕](img/stack_blocks-warp-left.webp)](img/stack_blocks-warp-left.webp) | [![stack_blocks Newton Warp · 左腕](img/stack_blocks-newton-left.webp)](img/stack_blocks-newton-left.webp) |
| 右腕 | [![stack_blocks 自研 Warp · 右腕](img/stack_blocks-warp-right.webp)](img/stack_blocks-warp-right.webp) | [![stack_blocks Newton Warp · 右腕](img/stack_blocks-newton-right.webp)](img/stack_blocks-newton-right.webp) |

### stack_bowls

头部平均灰度　自研 88.0 · Newton 85.4　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![stack_bowls 官方示范 · 首帧](img/stack_bowls-reference.webp)](img/stack_bowls-reference.webp) | [![stack_bowls 自研 Warp · 头部](img/stack_bowls-warp-head.webp)](img/stack_bowls-warp-head.webp) | [![stack_bowls Newton Warp · 头部](img/stack_bowls-newton-head.webp)](img/stack_bowls-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![stack_bowls 自研 Warp · 左腕](img/stack_bowls-warp-left.webp)](img/stack_bowls-warp-left.webp) | [![stack_bowls Newton Warp · 左腕](img/stack_bowls-newton-left.webp)](img/stack_bowls-newton-left.webp) |
| 右腕 | [![stack_bowls 自研 Warp · 右腕](img/stack_bowls-warp-right.webp)](img/stack_bowls-warp-right.webp) | [![stack_bowls Newton Warp · 右腕](img/stack_bowls-newton-right.webp)](img/stack_bowls-newton-right.webp) |

### swap_T

头部平均灰度　自研 86.5 · Newton 83.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![swap_T 官方示范 · 首帧](img/swap_T-reference.webp)](img/swap_T-reference.webp) | [![swap_T 自研 Warp · 头部](img/swap_T-warp-head.webp)](img/swap_T-warp-head.webp) | [![swap_T Newton Warp · 头部](img/swap_T-newton-head.webp)](img/swap_T-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![swap_T 自研 Warp · 左腕](img/swap_T-warp-left.webp)](img/swap_T-warp-left.webp) | [![swap_T Newton Warp · 左腕](img/swap_T-newton-left.webp)](img/swap_T-newton-left.webp) |
| 右腕 | [![swap_T 自研 Warp · 右腕](img/swap_T-warp-right.webp)](img/swap_T-warp-right.webp) | [![swap_T Newton Warp · 右腕](img/swap_T-newton-right.webp)](img/swap_T-newton-right.webp) |

### sweep_blocks

头部平均灰度　自研 88.6 · Newton 85.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![sweep_blocks 官方示范 · 首帧](img/sweep_blocks-reference.webp)](img/sweep_blocks-reference.webp) | [![sweep_blocks 自研 Warp · 头部](img/sweep_blocks-warp-head.webp)](img/sweep_blocks-warp-head.webp) | [![sweep_blocks Newton Warp · 头部](img/sweep_blocks-newton-head.webp)](img/sweep_blocks-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![sweep_blocks 自研 Warp · 左腕](img/sweep_blocks-warp-left.webp)](img/sweep_blocks-warp-left.webp) | [![sweep_blocks Newton Warp · 左腕](img/sweep_blocks-newton-left.webp)](img/sweep_blocks-newton-left.webp) |
| 右腕 | [![sweep_blocks 自研 Warp · 右腕](img/sweep_blocks-warp-right.webp)](img/sweep_blocks-warp-right.webp) | [![sweep_blocks Newton Warp · 右腕](img/sweep_blocks-newton-right.webp)](img/sweep_blocks-newton-right.webp) |

### align_blocks

头部平均灰度　自研 86.1 · Newton 83.5　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![align_blocks 自研 Warp · 头部](img/align_blocks-warp-head.webp)](img/align_blocks-warp-head.webp) | [![align_blocks Newton Warp · 头部](img/align_blocks-newton-head.webp)](img/align_blocks-newton-head.webp) |
| 左腕 | [![align_blocks 自研 Warp · 左腕](img/align_blocks-warp-left.webp)](img/align_blocks-warp-left.webp) | [![align_blocks Newton Warp · 左腕](img/align_blocks-newton-left.webp)](img/align_blocks-newton-left.webp) |
| 右腕 | [![align_blocks 自研 Warp · 右腕](img/align_blocks-warp-right.webp)](img/align_blocks-warp-right.webp) | [![align_blocks Newton Warp · 右腕](img/align_blocks-newton-right.webp)](img/align_blocks-newton-right.webp) |

### arrange_largest_number_random

头部平均灰度　自研 136.9 · Newton 136.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![arrange_largest_number_random 自研 Warp · 头部](img/arrange_largest_number_random-warp-head.webp)](img/arrange_largest_number_random-warp-head.webp) | [![arrange_largest_number_random Newton Warp · 头部](img/arrange_largest_number_random-newton-head.webp)](img/arrange_largest_number_random-newton-head.webp) |
| 左腕 | [![arrange_largest_number_random 自研 Warp · 左腕](img/arrange_largest_number_random-warp-left.webp)](img/arrange_largest_number_random-warp-left.webp) | [![arrange_largest_number_random Newton Warp · 左腕](img/arrange_largest_number_random-newton-left.webp)](img/arrange_largest_number_random-newton-left.webp) |
| 右腕 | [![arrange_largest_number_random 自研 Warp · 右腕](img/arrange_largest_number_random-warp-right.webp)](img/arrange_largest_number_random-warp-right.webp) | [![arrange_largest_number_random Newton Warp · 右腕](img/arrange_largest_number_random-newton-right.webp)](img/arrange_largest_number_random-newton-right.webp) |

### classify_objects_by_language

头部平均灰度　自研 85.4 · Newton 83.1　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![classify_objects_by_language 自研 Warp · 头部](img/classify_objects_by_language-warp-head.webp)](img/classify_objects_by_language-warp-head.webp) | [![classify_objects_by_language Newton Warp · 头部](img/classify_objects_by_language-newton-head.webp)](img/classify_objects_by_language-newton-head.webp) |
| 左腕 | [![classify_objects_by_language 自研 Warp · 左腕](img/classify_objects_by_language-warp-left.webp)](img/classify_objects_by_language-warp-left.webp) | [![classify_objects_by_language Newton Warp · 左腕](img/classify_objects_by_language-newton-left.webp)](img/classify_objects_by_language-newton-left.webp) |
| 右腕 | [![classify_objects_by_language 自研 Warp · 右腕](img/classify_objects_by_language-warp-right.webp)](img/classify_objects_by_language-warp-right.webp) | [![classify_objects_by_language Newton Warp · 右腕](img/classify_objects_by_language-newton-right.webp)](img/classify_objects_by_language-newton-right.webp) |

### general_pickup

头部平均灰度　自研 88.1 · Newton 85.7　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![general_pickup 自研 Warp · 头部](img/general_pickup-warp-head.webp)](img/general_pickup-warp-head.webp) | [![general_pickup Newton Warp · 头部](img/general_pickup-newton-head.webp)](img/general_pickup-newton-head.webp) |
| 左腕 | [![general_pickup 自研 Warp · 左腕](img/general_pickup-warp-left.webp)](img/general_pickup-warp-left.webp) | [![general_pickup Newton Warp · 左腕](img/general_pickup-newton-left.webp)](img/general_pickup-newton-left.webp) |
| 右腕 | [![general_pickup 自研 Warp · 右腕](img/general_pickup-warp-right.webp)](img/general_pickup-warp-right.webp) | [![general_pickup Newton Warp · 右腕](img/general_pickup-newton-right.webp)](img/general_pickup-newton-right.webp) |

### hang_mugs_random

头部平均灰度　自研 117.7 · Newton 117.4　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![hang_mugs_random 自研 Warp · 头部](img/hang_mugs_random-warp-head.webp)](img/hang_mugs_random-warp-head.webp) | [![hang_mugs_random Newton Warp · 头部](img/hang_mugs_random-newton-head.webp)](img/hang_mugs_random-newton-head.webp) |
| 左腕 | [![hang_mugs_random 自研 Warp · 左腕](img/hang_mugs_random-warp-left.webp)](img/hang_mugs_random-warp-left.webp) | [![hang_mugs_random Newton Warp · 左腕](img/hang_mugs_random-newton-left.webp)](img/hang_mugs_random-newton-left.webp) |
| 右腕 | [![hang_mugs_random 自研 Warp · 右腕](img/hang_mugs_random-warp-right.webp)](img/hang_mugs_random-warp-right.webp) | [![hang_mugs_random Newton Warp · 右腕](img/hang_mugs_random-newton-right.webp)](img/hang_mugs_random-newton-right.webp) |

### pack_objects_into_box_random

头部平均灰度　自研 119.0 · Newton 118.7　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![pack_objects_into_box_random 自研 Warp · 头部](img/pack_objects_into_box_random-warp-head.webp)](img/pack_objects_into_box_random-warp-head.webp) | [![pack_objects_into_box_random Newton Warp · 头部](img/pack_objects_into_box_random-newton-head.webp)](img/pack_objects_into_box_random-newton-head.webp) |
| 左腕 | [![pack_objects_into_box_random 自研 Warp · 左腕](img/pack_objects_into_box_random-warp-left.webp)](img/pack_objects_into_box_random-warp-left.webp) | [![pack_objects_into_box_random Newton Warp · 左腕](img/pack_objects_into_box_random-newton-left.webp)](img/pack_objects_into_box_random-newton-left.webp) |
| 右腕 | [![pack_objects_into_box_random 自研 Warp · 右腕](img/pack_objects_into_box_random-warp-right.webp)](img/pack_objects_into_box_random-warp-right.webp) | [![pack_objects_into_box_random Newton Warp · 右腕](img/pack_objects_into_box_random-newton-right.webp)](img/pack_objects_into_box_random-newton-right.webp) |

### push_T_random

头部平均灰度　自研 121.5 · Newton 121.3　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![push_T_random 自研 Warp · 头部](img/push_T_random-warp-head.webp)](img/push_T_random-warp-head.webp) | [![push_T_random Newton Warp · 头部](img/push_T_random-newton-head.webp)](img/push_T_random-newton-head.webp) |
| 左腕 | [![push_T_random 自研 Warp · 左腕](img/push_T_random-warp-left.webp)](img/push_T_random-warp-left.webp) | [![push_T_random Newton Warp · 左腕](img/push_T_random-newton-left.webp)](img/push_T_random-newton-left.webp) |
| 右腕 | [![push_T_random 自研 Warp · 右腕](img/push_T_random-warp-right.webp)](img/push_T_random-warp-right.webp) | [![push_T_random Newton Warp · 右腕](img/push_T_random-newton-right.webp)](img/push_T_random-newton-right.webp) |

### solve_equation

头部平均灰度　自研 86.9 · Newton 84.4　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![solve_equation 自研 Warp · 头部](img/solve_equation-warp-head.webp)](img/solve_equation-warp-head.webp) | [![solve_equation Newton Warp · 头部](img/solve_equation-newton-head.webp)](img/solve_equation-newton-head.webp) |
| 左腕 | [![solve_equation 自研 Warp · 左腕](img/solve_equation-warp-left.webp)](img/solve_equation-warp-left.webp) | [![solve_equation Newton Warp · 左腕](img/solve_equation-newton-left.webp)](img/solve_equation-newton-left.webp) |
| 右腕 | [![solve_equation 自研 Warp · 右腕](img/solve_equation-warp-right.webp)](img/solve_equation-warp-right.webp) | [![solve_equation Newton Warp · 右腕](img/solve_equation-newton-right.webp)](img/solve_equation-newton-right.webp) |

### sort_nesting_dolls_by_size_random

头部平均灰度　自研 140.3 · Newton 140.0　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![sort_nesting_dolls_by_size_random 自研 Warp · 头部](img/sort_nesting_dolls_by_size_random-warp-head.webp)](img/sort_nesting_dolls_by_size_random-warp-head.webp) | [![sort_nesting_dolls_by_size_random Newton Warp · 头部](img/sort_nesting_dolls_by_size_random-newton-head.webp)](img/sort_nesting_dolls_by_size_random-newton-head.webp) |
| 左腕 | [![sort_nesting_dolls_by_size_random 自研 Warp · 左腕](img/sort_nesting_dolls_by_size_random-warp-left.webp)](img/sort_nesting_dolls_by_size_random-warp-left.webp) | [![sort_nesting_dolls_by_size_random Newton Warp · 左腕](img/sort_nesting_dolls_by_size_random-newton-left.webp)](img/sort_nesting_dolls_by_size_random-newton-left.webp) |
| 右腕 | [![sort_nesting_dolls_by_size_random 自研 Warp · 右腕](img/sort_nesting_dolls_by_size_random-warp-right.webp)](img/sort_nesting_dolls_by_size_random-warp-right.webp) | [![sort_nesting_dolls_by_size_random Newton Warp · 右腕](img/sort_nesting_dolls_by_size_random-newton-right.webp)](img/sort_nesting_dolls_by_size_random-newton-right.webp) |

### stack_blocks_by_language

头部平均灰度　自研 86.6 · Newton 83.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![stack_blocks_by_language 自研 Warp · 头部](img/stack_blocks_by_language-warp-head.webp)](img/stack_blocks_by_language-warp-head.webp) | [![stack_blocks_by_language Newton Warp · 头部](img/stack_blocks_by_language-newton-head.webp)](img/stack_blocks_by_language-newton-head.webp) |
| 左腕 | [![stack_blocks_by_language 自研 Warp · 左腕](img/stack_blocks_by_language-warp-left.webp)](img/stack_blocks_by_language-warp-left.webp) | [![stack_blocks_by_language Newton Warp · 左腕](img/stack_blocks_by_language-newton-left.webp)](img/stack_blocks_by_language-newton-left.webp) |
| 右腕 | [![stack_blocks_by_language 自研 Warp · 右腕](img/stack_blocks_by_language-warp-right.webp)](img/stack_blocks_by_language-warp-right.webp) | [![stack_blocks_by_language Newton Warp · 右腕](img/stack_blocks_by_language-newton-right.webp)](img/stack_blocks_by_language-newton-right.webp) |

### stack_blocks_random

头部平均灰度　自研 128.2 · Newton 127.7　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![stack_blocks_random 自研 Warp · 头部](img/stack_blocks_random-warp-head.webp)](img/stack_blocks_random-warp-head.webp) | [![stack_blocks_random Newton Warp · 头部](img/stack_blocks_random-newton-head.webp)](img/stack_blocks_random-newton-head.webp) |
| 左腕 | [![stack_blocks_random 自研 Warp · 左腕](img/stack_blocks_random-warp-left.webp)](img/stack_blocks_random-warp-left.webp) | [![stack_blocks_random Newton Warp · 左腕](img/stack_blocks_random-newton-left.webp)](img/stack_blocks_random-newton-left.webp) |
| 右腕 | [![stack_blocks_random 自研 Warp · 右腕](img/stack_blocks_random-warp-right.webp)](img/stack_blocks_random-warp-right.webp) | [![stack_blocks_random Newton Warp · 右腕](img/stack_blocks_random-newton-right.webp)](img/stack_blocks_random-newton-right.webp) |

### stack_bowls_random

头部平均灰度　自研 117.4 · Newton 117.1　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![stack_bowls_random 自研 Warp · 头部](img/stack_bowls_random-warp-head.webp)](img/stack_bowls_random-warp-head.webp) | [![stack_bowls_random Newton Warp · 头部](img/stack_bowls_random-newton-head.webp)](img/stack_bowls_random-newton-head.webp) |
| 左腕 | [![stack_bowls_random 自研 Warp · 左腕](img/stack_bowls_random-warp-left.webp)](img/stack_bowls_random-warp-left.webp) | [![stack_bowls_random Newton Warp · 左腕](img/stack_bowls_random-newton-left.webp)](img/stack_bowls_random-newton-left.webp) |
| 右腕 | [![stack_bowls_random 自研 Warp · 右腕](img/stack_bowls_random-warp-right.webp)](img/stack_bowls_random-warp-right.webp) | [![stack_bowls_random Newton Warp · 右腕](img/stack_bowls_random-newton-right.webp)](img/stack_bowls_random-newton-right.webp) |

### store_tools_in_toolbox

头部平均灰度　自研 85.7 · Newton 83.3　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![store_tools_in_toolbox 自研 Warp · 头部](img/store_tools_in_toolbox-warp-head.webp)](img/store_tools_in_toolbox-warp-head.webp) | [![store_tools_in_toolbox Newton Warp · 头部](img/store_tools_in_toolbox-newton-head.webp)](img/store_tools_in_toolbox-newton-head.webp) |
| 左腕 | [![store_tools_in_toolbox 自研 Warp · 左腕](img/store_tools_in_toolbox-warp-left.webp)](img/store_tools_in_toolbox-warp-left.webp) | [![store_tools_in_toolbox Newton Warp · 左腕](img/store_tools_in_toolbox-newton-left.webp)](img/store_tools_in_toolbox-newton-left.webp) |
| 右腕 | [![store_tools_in_toolbox 自研 Warp · 右腕](img/store_tools_in_toolbox-warp-right.webp)](img/store_tools_in_toolbox-warp-right.webp) | [![store_tools_in_toolbox Newton Warp · 右腕](img/store_tools_in_toolbox-newton-right.webp)](img/store_tools_in_toolbox-newton-right.webp) |

### sweep_blocks_random

头部平均灰度　自研 165.1 · Newton 164.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.001%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![sweep_blocks_random 自研 Warp · 头部](img/sweep_blocks_random-warp-head.webp)](img/sweep_blocks_random-warp-head.webp) | [![sweep_blocks_random Newton Warp · 头部](img/sweep_blocks_random-newton-head.webp)](img/sweep_blocks_random-newton-head.webp) |
| 左腕 | [![sweep_blocks_random 自研 Warp · 左腕](img/sweep_blocks_random-warp-left.webp)](img/sweep_blocks_random-warp-left.webp) | [![sweep_blocks_random Newton Warp · 左腕](img/sweep_blocks_random-newton-left.webp)](img/sweep_blocks_random-newton-left.webp) |
| 右腕 | [![sweep_blocks_random 自研 Warp · 右腕](img/sweep_blocks_random-warp-right.webp)](img/sweep_blocks_random-warp-right.webp) | [![sweep_blocks_random Newton Warp · 右腕](img/sweep_blocks_random-newton-right.webp)](img/sweep_blocks_random-newton-right.webp) |

## 关节

7 个任务 · [返回顶部](#robodojo-渲染对照)

### fill_egg_holder

头部平均灰度　自研 89.1 · Newton 86.7　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![fill_egg_holder 官方示范 · 首帧](img/fill_egg_holder-reference.webp)](img/fill_egg_holder-reference.webp) | [![fill_egg_holder 自研 Warp · 头部](img/fill_egg_holder-warp-head.webp)](img/fill_egg_holder-warp-head.webp) | [![fill_egg_holder Newton Warp · 头部](img/fill_egg_holder-newton-head.webp)](img/fill_egg_holder-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![fill_egg_holder 自研 Warp · 左腕](img/fill_egg_holder-warp-left.webp)](img/fill_egg_holder-warp-left.webp) | [![fill_egg_holder Newton Warp · 左腕](img/fill_egg_holder-newton-left.webp)](img/fill_egg_holder-newton-left.webp) |
| 右腕 | [![fill_egg_holder 自研 Warp · 右腕](img/fill_egg_holder-warp-right.webp)](img/fill_egg_holder-warp-right.webp) | [![fill_egg_holder Newton Warp · 右腕](img/fill_egg_holder-newton-right.webp)](img/fill_egg_holder-newton-right.webp) |

### make_toast

头部平均灰度　自研 87.5 · Newton 85.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![make_toast 官方示范 · 首帧](img/make_toast-reference.webp)](img/make_toast-reference.webp) | [![make_toast 自研 Warp · 头部](img/make_toast-warp-head.webp)](img/make_toast-warp-head.webp) | [![make_toast Newton Warp · 头部](img/make_toast-newton-head.webp)](img/make_toast-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![make_toast 自研 Warp · 左腕](img/make_toast-warp-left.webp)](img/make_toast-warp-left.webp) | [![make_toast Newton Warp · 左腕](img/make_toast-newton-left.webp)](img/make_toast-newton-left.webp) |
| 右腕 | [![make_toast 自研 Warp · 右腕](img/make_toast-warp-right.webp)](img/make_toast-warp-right.webp) | [![make_toast Newton Warp · 右腕](img/make_toast-newton-right.webp)](img/make_toast-newton-right.webp) |

### press_by_number

头部平均灰度　自研 87.0 · Newton 84.4　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![press_by_number 官方示范 · 首帧](img/press_by_number-reference.webp)](img/press_by_number-reference.webp) | [![press_by_number 自研 Warp · 头部](img/press_by_number-warp-head.webp)](img/press_by_number-warp-head.webp) | [![press_by_number Newton Warp · 头部](img/press_by_number-newton-head.webp)](img/press_by_number-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![press_by_number 自研 Warp · 左腕](img/press_by_number-warp-left.webp)](img/press_by_number-warp-left.webp) | [![press_by_number Newton Warp · 左腕](img/press_by_number-newton-left.webp)](img/press_by_number-newton-left.webp) |
| 右腕 | [![press_by_number 自研 Warp · 右腕](img/press_by_number-warp-right.webp)](img/press_by_number-warp-right.webp) | [![press_by_number Newton Warp · 右腕](img/press_by_number-newton-right.webp)](img/press_by_number-newton-right.webp) |

### store_laptop_and_headphones

头部平均灰度　自研 83.8 · Newton 81.5　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![store_laptop_and_headphones 官方示范 · 首帧](img/store_laptop_and_headphones-reference.webp)](img/store_laptop_and_headphones-reference.webp) | [![store_laptop_and_headphones 自研 Warp · 头部](img/store_laptop_and_headphones-warp-head.webp)](img/store_laptop_and_headphones-warp-head.webp) | [![store_laptop_and_headphones Newton Warp · 头部](img/store_laptop_and_headphones-newton-head.webp)](img/store_laptop_and_headphones-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![store_laptop_and_headphones 自研 Warp · 左腕](img/store_laptop_and_headphones-warp-left.webp)](img/store_laptop_and_headphones-warp-left.webp) | [![store_laptop_and_headphones Newton Warp · 左腕](img/store_laptop_and_headphones-newton-left.webp)](img/store_laptop_and_headphones-newton-left.webp) |
| 右腕 | [![store_laptop_and_headphones 自研 Warp · 右腕](img/store_laptop_and_headphones-warp-right.webp)](img/store_laptop_and_headphones-warp-right.webp) | [![store_laptop_and_headphones Newton Warp · 右腕](img/store_laptop_and_headphones-newton-right.webp)](img/store_laptop_and_headphones-newton-right.webp) |

### swap_blocks

头部平均灰度　自研 87.1 · Newton 84.5　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![swap_blocks 官方示范 · 首帧](img/swap_blocks-reference.webp)](img/swap_blocks-reference.webp) | [![swap_blocks 自研 Warp · 头部](img/swap_blocks-warp-head.webp)](img/swap_blocks-warp-head.webp) | [![swap_blocks Newton Warp · 头部](img/swap_blocks-newton-head.webp)](img/swap_blocks-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![swap_blocks 自研 Warp · 左腕](img/swap_blocks-warp-left.webp)](img/swap_blocks-warp-left.webp) | [![swap_blocks Newton Warp · 左腕](img/swap_blocks-newton-left.webp)](img/swap_blocks-newton-left.webp) |
| 右腕 | [![swap_blocks 自研 Warp · 右腕](img/swap_blocks-warp-right.webp)](img/swap_blocks-warp-right.webp) | [![swap_blocks Newton Warp · 右腕](img/swap_blocks-newton-right.webp)](img/swap_blocks-newton-right.webp) |

### make_toast_random

头部平均灰度　自研 106.5 · Newton 106.2　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![make_toast_random 自研 Warp · 头部](img/make_toast_random-warp-head.webp)](img/make_toast_random-warp-head.webp) | [![make_toast_random Newton Warp · 头部](img/make_toast_random-newton-head.webp)](img/make_toast_random-newton-head.webp) |
| 左腕 | [![make_toast_random 自研 Warp · 左腕](img/make_toast_random-warp-left.webp)](img/make_toast_random-warp-left.webp) | [![make_toast_random Newton Warp · 左腕](img/make_toast_random-newton-left.webp)](img/make_toast_random-newton-left.webp) |
| 右腕 | [![make_toast_random 自研 Warp · 右腕](img/make_toast_random-warp-right.webp)](img/make_toast_random-warp-right.webp) | [![make_toast_random Newton Warp · 右腕](img/make_toast_random-newton-right.webp)](img/make_toast_random-newton-right.webp) |

### store_laptop_and_headphones_random

头部平均灰度　自研 125.1 · Newton 124.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![store_laptop_and_headphones_random 自研 Warp · 头部](img/store_laptop_and_headphones_random-warp-head.webp)](img/store_laptop_and_headphones_random-warp-head.webp) | [![store_laptop_and_headphones_random Newton Warp · 头部](img/store_laptop_and_headphones_random-newton-head.webp)](img/store_laptop_and_headphones_random-newton-head.webp) |
| 左腕 | [![store_laptop_and_headphones_random 自研 Warp · 左腕](img/store_laptop_and_headphones_random-warp-left.webp)](img/store_laptop_and_headphones_random-warp-left.webp) | [![store_laptop_and_headphones_random Newton Warp · 左腕](img/store_laptop_and_headphones_random-newton-left.webp)](img/store_laptop_and_headphones_random-newton-left.webp) |
| 右腕 | [![store_laptop_and_headphones_random 自研 Warp · 右腕](img/store_laptop_and_headphones_random-warp-right.webp)](img/store_laptop_and_headphones_random-warp-right.webp) | [![store_laptop_and_headphones_random Newton Warp · 右腕](img/store_laptop_and_headphones_random-newton-right.webp)](img/store_laptop_and_headphones_random-newton-right.webp) |

## 传送带

2 个任务 · [返回顶部](#robodojo-渲染对照)

### match_and_pick_from_conveyor

头部平均灰度　自研 61.2 · Newton 60.7　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 官方示范 · 头部 | 自研 Warp · 头部 | Newton Warp · 头部 |
|---|---|---|
| [![match_and_pick_from_conveyor 官方示范 · 首帧](img/match_and_pick_from_conveyor-reference.webp)](img/match_and_pick_from_conveyor-reference.webp) | [![match_and_pick_from_conveyor 自研 Warp · 头部](img/match_and_pick_from_conveyor-warp-head.webp)](img/match_and_pick_from_conveyor-warp-head.webp) | [![match_and_pick_from_conveyor Newton Warp · 头部](img/match_and_pick_from_conveyor-newton-head.webp)](img/match_and_pick_from_conveyor-newton-head.webp) |

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 左腕 | [![match_and_pick_from_conveyor 自研 Warp · 左腕](img/match_and_pick_from_conveyor-warp-left.webp)](img/match_and_pick_from_conveyor-warp-left.webp) | [![match_and_pick_from_conveyor Newton Warp · 左腕](img/match_and_pick_from_conveyor-newton-left.webp)](img/match_and_pick_from_conveyor-newton-left.webp) |
| 右腕 | [![match_and_pick_from_conveyor 自研 Warp · 右腕](img/match_and_pick_from_conveyor-warp-right.webp)](img/match_and_pick_from_conveyor-warp-right.webp) | [![match_and_pick_from_conveyor Newton Warp · 右腕](img/match_and_pick_from_conveyor-newton-right.webp)](img/match_and_pick_from_conveyor-newton-right.webp) |

### pick_from_conveyor_by_image

头部平均灰度　自研 68.3 · Newton 67.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![pick_from_conveyor_by_image 自研 Warp · 头部](img/pick_from_conveyor_by_image-warp-head.webp)](img/pick_from_conveyor_by_image-warp-head.webp) | [![pick_from_conveyor_by_image Newton Warp · 头部](img/pick_from_conveyor_by_image-newton-head.webp)](img/pick_from_conveyor_by_image-newton-head.webp) |
| 左腕 | [![pick_from_conveyor_by_image 自研 Warp · 左腕](img/pick_from_conveyor_by_image-warp-left.webp)](img/pick_from_conveyor_by_image-warp-left.webp) | [![pick_from_conveyor_by_image Newton Warp · 左腕](img/pick_from_conveyor_by_image-newton-left.webp)](img/pick_from_conveyor_by_image-newton-left.webp) |
| 右腕 | [![pick_from_conveyor_by_image 自研 Warp · 右腕](img/pick_from_conveyor_by_image-warp-right.webp)](img/pick_from_conveyor_by_image-warp-right.webp) | [![pick_from_conveyor_by_image Newton Warp · 右腕](img/pick_from_conveyor_by_image-newton-right.webp)](img/pick_from_conveyor_by_image-newton-right.webp) |

## 布料

2 个任务 · [返回顶部](#robodojo-渲染对照)

### fold_clothes

头部平均灰度　自研 88.7 · Newton 86.3　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![fold_clothes 自研 Warp · 头部](img/fold_clothes-warp-head.webp)](img/fold_clothes-warp-head.webp) | [![fold_clothes Newton Warp · 头部](img/fold_clothes-newton-head.webp)](img/fold_clothes-newton-head.webp) |
| 左腕 | [![fold_clothes 自研 Warp · 左腕](img/fold_clothes-warp-left.webp)](img/fold_clothes-warp-left.webp) | [![fold_clothes Newton Warp · 左腕](img/fold_clothes-newton-left.webp)](img/fold_clothes-newton-left.webp) |
| 右腕 | [![fold_clothes 自研 Warp · 右腕](img/fold_clothes-warp-right.webp)](img/fold_clothes-warp-right.webp) | [![fold_clothes Newton Warp · 右腕](img/fold_clothes-newton-right.webp)](img/fold_clothes-newton-right.webp) |

### fold_clothes_random

头部平均灰度　自研 142.8 · Newton 142.6　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![fold_clothes_random 自研 Warp · 头部](img/fold_clothes_random-warp-head.webp)](img/fold_clothes_random-warp-head.webp) | [![fold_clothes_random Newton Warp · 头部](img/fold_clothes_random-newton-head.webp)](img/fold_clothes_random-newton-head.webp) |
| 左腕 | [![fold_clothes_random 自研 Warp · 左腕](img/fold_clothes_random-warp-left.webp)](img/fold_clothes_random-warp-left.webp) | [![fold_clothes_random Newton Warp · 左腕](img/fold_clothes_random-newton-left.webp)](img/fold_clothes_random-newton-left.webp) |
| 右腕 | [![fold_clothes_random 自研 Warp · 右腕](img/fold_clothes_random-warp-right.webp)](img/fold_clothes_random-warp-right.webp) | [![fold_clothes_random Newton Warp · 右腕](img/fold_clothes_random-newton-right.webp)](img/fold_clothes_random-newton-right.webp) |

## 液体

3 个任务 · [返回顶部](#robodojo-渲染对照)

### pour_by_language

头部平均灰度　自研 86.3 · Newton 83.8　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![pour_by_language 自研 Warp · 头部](img/pour_by_language-warp-head.webp)](img/pour_by_language-warp-head.webp) | [![pour_by_language Newton Warp · 头部](img/pour_by_language-newton-head.webp)](img/pour_by_language-newton-head.webp) |
| 左腕 | [![pour_by_language 自研 Warp · 左腕](img/pour_by_language-warp-left.webp)](img/pour_by_language-warp-left.webp) | [![pour_by_language Newton Warp · 左腕](img/pour_by_language-newton-left.webp)](img/pour_by_language-newton-left.webp) |
| 右腕 | [![pour_by_language 自研 Warp · 右腕](img/pour_by_language-warp-right.webp)](img/pour_by_language-warp-right.webp) | [![pour_by_language Newton Warp · 右腕](img/pour_by_language-newton-right.webp)](img/pour_by_language-newton-right.webp) |

### pour_liquid_into_cup

头部平均灰度　自研 86.5 · Newton 83.9　｜　标定一致 · 深度差超过 1 mm 的像素占 0.000%

| 相机 | 自研 Warp | Newton Warp |
|---|---|---|
| 头部 | [![pour_liquid_into_cup 自研 Warp · 头部](img/pour_liquid_into_cup-warp-head.webp)](img/pour_liquid_into_cup-warp-head.webp) | [![pour_liquid_into_cup Newton Warp · 头部](img/pour_liquid_into_cup-newton-head.webp)](img/pour_liquid_into_cup-newton-head.webp) |
| 左腕 | [![pour_liquid_into_cup 自研 Warp · 左腕](img/pour_liquid_into_cup-warp-left.webp)](img/pour_liquid_into_cup-warp-left.webp) | [![pour_liquid_into_cup Newton Warp · 左腕](img/pour_liquid_into_cup-newton-left.webp)](img/pour_liquid_into_cup-newton-left.webp) |
| 右腕 | [![pour_liquid_into_cup 自研 Warp · 右腕](img/pour_liquid_into_cup-warp-right.webp)](img/pour_liquid_into_cup-warp-right.webp) | [![pour_liquid_into_cup Newton Warp · 右腕](img/pour_liquid_into_cup-newton-right.webp)](img/pour_liquid_into_cup-newton-right.webp) |

### pour_liquid_into_cup_random

**未验收**　随机倒液存在原生 PhysX 粒子碰撞问题，本批未渲染。
