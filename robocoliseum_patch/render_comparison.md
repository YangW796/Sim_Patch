# RoboColiseum 渲染对照

[安装与运行](AGENTS.md) · 145 个任务 · 145 组场景对照 · 1 个在线重置样例

[g2op（84）](#g2op) · [agilex（6）](#agilex) · [arxone（6）](#arxone) · [g1（6）](#g1) · [g2crsb90d（38）](#g2crsb90d) · [g2crsbwuji（5）](#g2crsbwuji)

## 验收口径

每个 Genie Sim 任务选一个实例。左右两栏都由 Warp 渲染，分别展示初始关节姿态与 PhysX 步进后场景，便于检查视角、物体落位和遮挡。133 组最终画面使用 CUDA，12 组使用 CPU 复渲染。点击图片查看 640 × 400 或 640 × 480 原尺寸 WebP。

74 个场景指定了目标且掩码内有可见像素，71 个场景未指定目标。只有 [g2op_if_pick_block_color](#g2op_if_pick_block_color) 的实例 1 验证了在线重置，目标可见 444 像素。其余场景的在线控制尚未验证。以上结果不衡量策略成功率。

## g2op

84 个任务 · [返回顶部](#robocoliseum-渲染对照)

### g2op_if_pick_block_color

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 443 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 | PiEnv.reset · 在线首帧 |
|---|---|---|
| [![g2op_if_pick_block_color 初始关节姿态 · 场景组合](img/f33a555cc7d964d6.webp)](img/f33a555cc7d964d6.webp) | [![g2op_if_pick_block_color PhysX 步进后](img/90e3c42988958b20.webp)](img/90e3c42988958b20.webp) | [![g2op_if_pick_block_color PiEnv.reset · 在线首帧](img/027ef9f8eb3cd474.webp)](img/027ef9f8eb3cd474.webp) |

### g2op_crsemb_hang_cups_on_cup_tree

640 × 400　·　CUDA　·　4,876,102 三角面　·　目标掩码 2,897 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_crsemb_hang_cups_on_cup_tree 初始关节姿态 · 场景组合](img/70bbf464ad2a3801.webp)](img/70bbf464ad2a3801.webp) | [![g2op_crsemb_hang_cups_on_cup_tree PhysX 步进后](img/99aae215231c0bf9.webp)](img/99aae215231c0bf9.webp) |

### g2op_crsemb_keyboard_keycap_swap

640 × 400　·　CUDA　·　4,699,292 三角面　·　目标掩码 105 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_crsemb_keyboard_keycap_swap 初始关节姿态 · 场景组合](img/06e9017780640134.webp)](img/06e9017780640134.webp) | [![g2op_crsemb_keyboard_keycap_swap PhysX 步进后](img/f76f03f75fcfaefb.webp)](img/f76f03f75fcfaefb.webp) |

### g2op_crsemb_open_short_trash_can_and_throw_garbage

640 × 400　·　CUDA　·　4,719,355 三角面　·　目标掩码 6,417 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_crsemb_open_short_trash_can_and_throw_garbage 初始关节姿态 · 场景组合](img/fef14f1b3e44e6c5.webp)](img/fef14f1b3e44e6c5.webp) | [![g2op_crsemb_open_short_trash_can_and_throw_garbage PhysX 步进后](img/ba7dbe942d93ea67.webp)](img/ba7dbe942d93ea67.webp) |

### g2op_crsemb_pour_50ml_into_graduated_cylinder

640 × 400　·　CUDA　·　1,444,177 三角面　·　目标掩码 2,065 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_crsemb_pour_50ml_into_graduated_cylinder 初始关节姿态 · 场景组合](img/219bf6fc01fb1455.webp)](img/219bf6fc01fb1455.webp) | [![g2op_crsemb_pour_50ml_into_graduated_cylinder PhysX 步进后](img/bb8170949be70f06.webp)](img/bb8170949be70f06.webp) |

### g2op_crsemb_scrape_chicken_bone_into_bin

640 × 400　·　CUDA　·　4,713,582 三角面　·　目标掩码 387 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_crsemb_scrape_chicken_bone_into_bin 初始关节姿态 · 场景组合](img/a2b9b647a6e26a33.webp)](img/a2b9b647a6e26a33.webp) | [![g2op_crsemb_scrape_chicken_bone_into_bin PhysX 步进后](img/f55c98c211660de2.webp)](img/f55c98c211660de2.webp) |

### g2op_crsemb_write_uppercase_letter_with_pen

640 × 400　·　CUDA　·　1,620,181 三角面　·　目标掩码 372 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_crsemb_write_uppercase_letter_with_pen 初始关节姿态 · 场景组合](img/55f063c69da62ef9.webp)](img/55f063c69da62ef9.webp) | [![g2op_crsemb_write_uppercase_letter_with_pen PhysX 步进后](img/c08bae06284158d4.webp)](img/c08bae06284158d4.webp) |

### g2op_if_pick_billiards_color

640 × 400　·　CUDA　·　4,699,792 三角面　·　目标掩码 448 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_billiards_color 初始关节姿态 · 场景组合](img/0f979a71a5662c69.webp)](img/0f979a71a5662c69.webp) | [![g2op_if_pick_billiards_color PhysX 步进后](img/c2c546ac92bc0e6e.webp)](img/c2c546ac92bc0e6e.webp) |

### g2op_if_pick_block_number

640 × 400　·　CUDA　·　4,727,044 三角面　·　目标掩码 282 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_block_number 初始关节姿态 · 场景组合](img/472b8ee6187a16f0.webp)](img/472b8ee6187a16f0.webp) | [![g2op_if_pick_block_number PhysX 步进后](img/ac8f99ceb69de79a.webp)](img/ac8f99ceb69de79a.webp) |

### g2op_if_pick_block_shape

640 × 400　·　CUDA　·　4,698,236 三角面　·　目标掩码 825 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_block_shape 初始关节姿态 · 场景组合](img/8c81be27445c8a1c.webp)](img/8c81be27445c8a1c.webp) | [![g2op_if_pick_block_shape PhysX 步进后](img/2b7da81978c3f77b.webp)](img/2b7da81978c3f77b.webp) |

### g2op_if_pick_block_size

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 852 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_block_size 初始关节姿态 · 场景组合](img/288bbc7752f6b487.webp)](img/288bbc7752f6b487.webp) | [![g2op_if_pick_block_size PhysX 步进后](img/16fb64c3c5cfa05a.webp)](img/16fb64c3c5cfa05a.webp) |

### g2op_if_pick_common_sense

640 × 400　·　CUDA　·　4,811,012 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_common_sense 初始关节姿态 · 场景组合](img/8d9d21e20634f9a6.webp)](img/8d9d21e20634f9a6.webp) | [![g2op_if_pick_common_sense PhysX 步进后](img/7c688f4cb02fd8bc.webp)](img/7c688f4cb02fd8bc.webp) |

### g2op_if_pick_follow_logic_or

640 × 400　·　CUDA　·　5,240,022 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_follow_logic_or 初始关节姿态 · 场景组合](img/d22a5ed012e253c3.webp)](img/d22a5ed012e253c3.webp) | [![g2op_if_pick_follow_logic_or PhysX 步进后](img/2108f9fc0bb9caf1.webp)](img/2108f9fc0bb9caf1.webp) |

### g2op_if_pick_object_type

640 × 400　·　CUDA　·　4,831,524 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_object_type 初始关节姿态 · 场景组合](img/c6c23c6f031bc8e4.webp)](img/c6c23c6f031bc8e4.webp) | [![g2op_if_pick_object_type PhysX 步进后](img/9b745bc42feb24cb.webp)](img/9b745bc42feb24cb.webp) |

### g2op_if_pick_specific_object

640 × 400　·　CUDA　·　5,270,132 三角面　·　目标掩码 1,484 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_pick_specific_object 初始关节姿态 · 场景组合](img/039804b5f6a9a15c.webp)](img/039804b5f6a9a15c.webp) | [![g2op_if_pick_specific_object PhysX 步进后](img/f451feb2eb9f68c1.webp)](img/f451feb2eb9f68c1.webp) |

### g2op_if_straighten_object

640 × 400　·　CUDA　·　4,776,300 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_if_straighten_object 初始关节姿态 · 场景组合](img/372ece9abcb324c4.webp)](img/372ece9abcb324c4.webp) | [![g2op_if_straighten_object PhysX 步进后](img/c03f505e00e026e0.webp)](img/c03f505e00e026e0.webp) |

### g2op_manip_bimanual_hold_pot

640 × 400　·　CUDA　·　1,565,265 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_bimanual_hold_pot 初始关节姿态 · 场景组合](img/0a062eec6e81edf5.webp)](img/0a062eec6e81edf5.webp) | [![g2op_manip_bimanual_hold_pot PhysX 步进后](img/f8d9ed1bff2ec6b6.webp)](img/f8d9ed1bff2ec6b6.webp) |

### g2op_manip_clean_the_desktop

640 × 400　·　CUDA　·　2,334,031 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_clean_the_desktop 初始关节姿态 · 场景组合](img/8dfad17640b63c2a.webp)](img/8dfad17640b63c2a.webp) | [![g2op_manip_clean_the_desktop PhysX 步进后](img/ac763cbda76e4cba.webp)](img/ac763cbda76e4cba.webp) |

### g2op_manip_open_door

640 × 400　·　CUDA　·　3,071,364 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_open_door 初始关节姿态 · 场景组合](img/8e84b10866487f71.webp)](img/8e84b10866487f71.webp) | [![g2op_manip_open_door PhysX 步进后](img/63c36530ec916274.webp)](img/63c36530ec916274.webp) |

### g2op_manip_place_block_into_box

640 × 400　·　CUDA　·　1,427,121 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_place_block_into_box 初始关节姿态 · 场景组合](img/e978ad063c2130af.webp)](img/e978ad063c2130af.webp) | [![g2op_manip_place_block_into_box PhysX 步进后](img/a7068e34f4ba5631.webp)](img/a7068e34f4ba5631.webp) |

### g2op_manip_pour_workpiece

640 × 400　·　CUDA　·　9,605,015 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_pour_workpiece 初始关节姿态 · 场景组合](img/0ead047d34fcaeb5.webp)](img/0ead047d34fcaeb5.webp) | [![g2op_manip_pour_workpiece PhysX 步进后](img/a6d809cded0963bc.webp)](img/a6d809cded0963bc.webp) |

### g2op_manip_scoop_popcorn

640 × 400　·　CUDA　·　2,888,910 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_scoop_popcorn 初始关节姿态 · 场景组合](img/7682afcfa273c29b.webp)](img/7682afcfa273c29b.webp) | [![g2op_manip_scoop_popcorn PhysX 步进后](img/2d579247fa648bf6.webp)](img/2d579247fa648bf6.webp) |

### g2op_manip_sorting_packages

640 × 400　·　CUDA　·　1,514,575 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_sorting_packages 初始关节姿态 · 场景组合](img/ec9a5aacae02742a.webp)](img/ec9a5aacae02742a.webp) | [![g2op_manip_sorting_packages PhysX 步进后](img/bff4dd199fc136b1.webp)](img/bff4dd199fc136b1.webp) |

### g2op_manip_sorting_packages_continuous

640 × 400　·　CUDA　·　1,514,623 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_sorting_packages_continuous 初始关节姿态 · 场景组合](img/b0abd7aa6dec7057.webp)](img/b0abd7aa6dec7057.webp) | [![g2op_manip_sorting_packages_continuous PhysX 步进后](img/6e027429c6dc3768.webp)](img/6e027429c6dc3768.webp) |

### g2op_manip_stock_and_straighten_shelf

640 × 400　·　CUDA　·　9,489,617 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_stock_and_straighten_shelf 初始关节姿态 · 场景组合](img/2dfc45d1a94d1bdf.webp)](img/2dfc45d1a94d1bdf.webp) | [![g2op_manip_stock_and_straighten_shelf PhysX 步进后](img/248225d29b534cbf.webp)](img/248225d29b534cbf.webp) |

### g2op_manip_take_wrong_item_shelf

640 × 400　·　CUDA　·　3,430,935 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_manip_take_wrong_item_shelf 初始关节姿态 · 场景组合](img/cfc385f6ec53577d.webp)](img/cfc385f6ec53577d.webp) | [![g2op_manip_take_wrong_item_shelf PhysX 步进后](img/3b0387f846099e7c.webp)](img/3b0387f846099e7c.webp) |

### g2op_robust_backgen_pick_billiards_color

640 × 400　·　CUDA　·　1,427,157 三角面　·　目标掩码 448 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_billiards_color 初始关节姿态 · 场景组合](img/73948d8ae843ab46.webp)](img/73948d8ae843ab46.webp) | [![g2op_robust_backgen_pick_billiards_color PhysX 步进后](img/ecc99df2925acd45.webp)](img/ecc99df2925acd45.webp) |

### g2op_robust_backgen_pick_block_color

640 × 400　·　CUDA　·　1,423,857 三角面　·　目标掩码 443 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_block_color 初始关节姿态 · 场景组合](img/bb7f39f65a15a870.webp)](img/bb7f39f65a15a870.webp) | [![g2op_robust_backgen_pick_block_color PhysX 步进后](img/2aa046f3aa3f3917.webp)](img/2aa046f3aa3f3917.webp) |

### g2op_robust_backgen_pick_block_number

640 × 400　·　CUDA　·　1,454,409 三角面　·　目标掩码 282 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_block_number 初始关节姿态 · 场景组合](img/7a3b3da2dc22c3e7.webp)](img/7a3b3da2dc22c3e7.webp) | [![g2op_robust_backgen_pick_block_number PhysX 步进后](img/faf02c4cf3f9b21f.webp)](img/faf02c4cf3f9b21f.webp) |

### g2op_robust_backgen_pick_block_shape

640 × 400　·　CUDA　·　1,425,601 三角面　·　目标掩码 825 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_block_shape 初始关节姿态 · 场景组合](img/0d0175d183e41d52.webp)](img/0d0175d183e41d52.webp) | [![g2op_robust_backgen_pick_block_shape PhysX 步进后](img/4b9e733dce4bc276.webp)](img/4b9e733dce4bc276.webp) |

### g2op_robust_backgen_pick_block_size

640 × 400　·　CUDA　·　1,423,857 三角面　·　目标掩码 852 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_block_size 初始关节姿态 · 场景组合](img/7dece018c87d3d95.webp)](img/7dece018c87d3d95.webp) | [![g2op_robust_backgen_pick_block_size PhysX 步进后](img/57090f9a8a11ff8d.webp)](img/57090f9a8a11ff8d.webp) |

### g2op_robust_backgen_pick_common_sense

640 × 400　·　CUDA　·　1,538,377 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_common_sense 初始关节姿态 · 场景组合](img/233e076f464def92.webp)](img/233e076f464def92.webp) | [![g2op_robust_backgen_pick_common_sense PhysX 步进后](img/9c0ecaf131558813.webp)](img/9c0ecaf131558813.webp) |

### g2op_robust_backgen_pick_follow_logic_or

640 × 400　·　CUDA　·　1,967,387 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_follow_logic_or 初始关节姿态 · 场景组合](img/0c5aedaba1c3b1ca.webp)](img/0c5aedaba1c3b1ca.webp) | [![g2op_robust_backgen_pick_follow_logic_or PhysX 步进后](img/557c00a4389f8531.webp)](img/557c00a4389f8531.webp) |

### g2op_robust_backgen_pick_object_type

640 × 400　·　CUDA　·　1,558,889 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_object_type 初始关节姿态 · 场景组合](img/4dda7ecac928a2a9.webp)](img/4dda7ecac928a2a9.webp) | [![g2op_robust_backgen_pick_object_type PhysX 步进后](img/0233be2e362bed65.webp)](img/0233be2e362bed65.webp) |

### g2op_robust_backgen_pick_specific_object

640 × 400　·　CUDA　·　1,997,497 三角面　·　目标掩码 1,484 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_pick_specific_object 初始关节姿态 · 场景组合](img/84040122123d19d0.webp)](img/84040122123d19d0.webp) | [![g2op_robust_backgen_pick_specific_object PhysX 步进后](img/4d554f5006a6367b.webp)](img/4d554f5006a6367b.webp) |

### g2op_robust_backgen_straighten_object

640 × 400　·　CUDA　·　1,503,665 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_backgen_straighten_object 初始关节姿态 · 场景组合](img/f2aa8f98463b626f.webp)](img/f2aa8f98463b626f.webp) | [![g2op_robust_backgen_straighten_object PhysX 步进后](img/665ea2455bcc65fa.webp)](img/665ea2455bcc65fa.webp) |

### g2op_robust_camposgen_pick_billiards_color

640 × 400　·　CUDA　·　4,699,792 三角面　·　目标掩码 448 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_billiards_color 初始关节姿态 · 场景组合](img/0f979a71a5662c69.webp)](img/0f979a71a5662c69.webp) | [![g2op_robust_camposgen_pick_billiards_color PhysX 步进后](img/c2c546ac92bc0e6e.webp)](img/c2c546ac92bc0e6e.webp) |

### g2op_robust_camposgen_pick_block_color

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 443 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_block_color 初始关节姿态 · 场景组合](img/f33a555cc7d964d6.webp)](img/f33a555cc7d964d6.webp) | [![g2op_robust_camposgen_pick_block_color PhysX 步进后](img/90e3c42988958b20.webp)](img/90e3c42988958b20.webp) |

### g2op_robust_camposgen_pick_block_number

640 × 400　·　CUDA　·　4,727,044 三角面　·　目标掩码 282 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_block_number 初始关节姿态 · 场景组合](img/472b8ee6187a16f0.webp)](img/472b8ee6187a16f0.webp) | [![g2op_robust_camposgen_pick_block_number PhysX 步进后](img/ac8f99ceb69de79a.webp)](img/ac8f99ceb69de79a.webp) |

### g2op_robust_camposgen_pick_block_shape

640 × 400　·　CUDA　·　4,698,236 三角面　·　目标掩码 825 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_block_shape 初始关节姿态 · 场景组合](img/8c81be27445c8a1c.webp)](img/8c81be27445c8a1c.webp) | [![g2op_robust_camposgen_pick_block_shape PhysX 步进后](img/2b7da81978c3f77b.webp)](img/2b7da81978c3f77b.webp) |

### g2op_robust_camposgen_pick_block_size

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 852 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_block_size 初始关节姿态 · 场景组合](img/288bbc7752f6b487.webp)](img/288bbc7752f6b487.webp) | [![g2op_robust_camposgen_pick_block_size PhysX 步进后](img/16fb64c3c5cfa05a.webp)](img/16fb64c3c5cfa05a.webp) |

### g2op_robust_camposgen_pick_common_sense

640 × 400　·　CUDA　·　4,811,012 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_common_sense 初始关节姿态 · 场景组合](img/8d9d21e20634f9a6.webp)](img/8d9d21e20634f9a6.webp) | [![g2op_robust_camposgen_pick_common_sense PhysX 步进后](img/7c688f4cb02fd8bc.webp)](img/7c688f4cb02fd8bc.webp) |

### g2op_robust_camposgen_pick_follow_logic_or

640 × 400　·　CUDA　·　5,240,022 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_follow_logic_or 初始关节姿态 · 场景组合](img/d22a5ed012e253c3.webp)](img/d22a5ed012e253c3.webp) | [![g2op_robust_camposgen_pick_follow_logic_or PhysX 步进后](img/2108f9fc0bb9caf1.webp)](img/2108f9fc0bb9caf1.webp) |

### g2op_robust_camposgen_pick_object_type

640 × 400　·　CUDA　·　4,831,524 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_object_type 初始关节姿态 · 场景组合](img/c6c23c6f031bc8e4.webp)](img/c6c23c6f031bc8e4.webp) | [![g2op_robust_camposgen_pick_object_type PhysX 步进后](img/9b745bc42feb24cb.webp)](img/9b745bc42feb24cb.webp) |

### g2op_robust_camposgen_pick_specific_object

640 × 400　·　CUDA　·　5,270,132 三角面　·　目标掩码 1,484 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_pick_specific_object 初始关节姿态 · 场景组合](img/039804b5f6a9a15c.webp)](img/039804b5f6a9a15c.webp) | [![g2op_robust_camposgen_pick_specific_object PhysX 步进后](img/f451feb2eb9f68c1.webp)](img/f451feb2eb9f68c1.webp) |

### g2op_robust_camposgen_straighten_object

640 × 400　·　CUDA　·　4,776,300 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camposgen_straighten_object 初始关节姿态 · 场景组合](img/372ece9abcb324c4.webp)](img/372ece9abcb324c4.webp) | [![g2op_robust_camposgen_straighten_object PhysX 步进后](img/c03f505e00e026e0.webp)](img/c03f505e00e026e0.webp) |

### g2op_robust_camqualgen_pick_billiards_color

640 × 400　·　CUDA　·　4,699,792 三角面　·　目标掩码 448 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_billiards_color 初始关节姿态 · 场景组合](img/0f979a71a5662c69.webp)](img/0f979a71a5662c69.webp) | [![g2op_robust_camqualgen_pick_billiards_color PhysX 步进后](img/c2c546ac92bc0e6e.webp)](img/c2c546ac92bc0e6e.webp) |

### g2op_robust_camqualgen_pick_block_color

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 443 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_block_color 初始关节姿态 · 场景组合](img/f33a555cc7d964d6.webp)](img/f33a555cc7d964d6.webp) | [![g2op_robust_camqualgen_pick_block_color PhysX 步进后](img/90e3c42988958b20.webp)](img/90e3c42988958b20.webp) |

### g2op_robust_camqualgen_pick_block_number

640 × 400　·　CUDA　·　4,727,044 三角面　·　目标掩码 282 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_block_number 初始关节姿态 · 场景组合](img/472b8ee6187a16f0.webp)](img/472b8ee6187a16f0.webp) | [![g2op_robust_camqualgen_pick_block_number PhysX 步进后](img/ac8f99ceb69de79a.webp)](img/ac8f99ceb69de79a.webp) |

### g2op_robust_camqualgen_pick_block_shape

640 × 400　·　CUDA　·　4,698,236 三角面　·　目标掩码 825 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_block_shape 初始关节姿态 · 场景组合](img/8c81be27445c8a1c.webp)](img/8c81be27445c8a1c.webp) | [![g2op_robust_camqualgen_pick_block_shape PhysX 步进后](img/2b7da81978c3f77b.webp)](img/2b7da81978c3f77b.webp) |

### g2op_robust_camqualgen_pick_block_size

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 852 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_block_size 初始关节姿态 · 场景组合](img/288bbc7752f6b487.webp)](img/288bbc7752f6b487.webp) | [![g2op_robust_camqualgen_pick_block_size PhysX 步进后](img/16fb64c3c5cfa05a.webp)](img/16fb64c3c5cfa05a.webp) |

### g2op_robust_camqualgen_pick_common_sense

640 × 400　·　CUDA　·　4,811,012 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_common_sense 初始关节姿态 · 场景组合](img/8d9d21e20634f9a6.webp)](img/8d9d21e20634f9a6.webp) | [![g2op_robust_camqualgen_pick_common_sense PhysX 步进后](img/7c688f4cb02fd8bc.webp)](img/7c688f4cb02fd8bc.webp) |

### g2op_robust_camqualgen_pick_follow_logic_or

640 × 400　·　CUDA　·　5,240,022 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_follow_logic_or 初始关节姿态 · 场景组合](img/d22a5ed012e253c3.webp)](img/d22a5ed012e253c3.webp) | [![g2op_robust_camqualgen_pick_follow_logic_or PhysX 步进后](img/2108f9fc0bb9caf1.webp)](img/2108f9fc0bb9caf1.webp) |

### g2op_robust_camqualgen_pick_object_type

640 × 400　·　CUDA　·　4,831,524 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_object_type 初始关节姿态 · 场景组合](img/c6c23c6f031bc8e4.webp)](img/c6c23c6f031bc8e4.webp) | [![g2op_robust_camqualgen_pick_object_type PhysX 步进后](img/9b745bc42feb24cb.webp)](img/9b745bc42feb24cb.webp) |

### g2op_robust_camqualgen_pick_specific_object

640 × 400　·　CUDA　·　5,270,132 三角面　·　目标掩码 1,484 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_pick_specific_object 初始关节姿态 · 场景组合](img/039804b5f6a9a15c.webp)](img/039804b5f6a9a15c.webp) | [![g2op_robust_camqualgen_pick_specific_object PhysX 步进后](img/f451feb2eb9f68c1.webp)](img/f451feb2eb9f68c1.webp) |

### g2op_robust_camqualgen_straighten_object

640 × 400　·　CUDA　·　4,776,300 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_camqualgen_straighten_object 初始关节姿态 · 场景组合](img/372ece9abcb324c4.webp)](img/372ece9abcb324c4.webp) | [![g2op_robust_camqualgen_straighten_object PhysX 步进后](img/c03f505e00e026e0.webp)](img/c03f505e00e026e0.webp) |

### g2op_robust_instructgen_pick_billiards_color

640 × 400　·　CUDA　·　4,699,792 三角面　·　目标掩码 448 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_billiards_color 初始关节姿态 · 场景组合](img/0f979a71a5662c69.webp)](img/0f979a71a5662c69.webp) | [![g2op_robust_instructgen_pick_billiards_color PhysX 步进后](img/c2c546ac92bc0e6e.webp)](img/c2c546ac92bc0e6e.webp) |

### g2op_robust_instructgen_pick_block_color

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 443 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_block_color 初始关节姿态 · 场景组合](img/f33a555cc7d964d6.webp)](img/f33a555cc7d964d6.webp) | [![g2op_robust_instructgen_pick_block_color PhysX 步进后](img/90e3c42988958b20.webp)](img/90e3c42988958b20.webp) |

### g2op_robust_instructgen_pick_block_number

640 × 400　·　CUDA　·　4,727,044 三角面　·　目标掩码 282 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_block_number 初始关节姿态 · 场景组合](img/472b8ee6187a16f0.webp)](img/472b8ee6187a16f0.webp) | [![g2op_robust_instructgen_pick_block_number PhysX 步进后](img/ac8f99ceb69de79a.webp)](img/ac8f99ceb69de79a.webp) |

### g2op_robust_instructgen_pick_block_shape

640 × 400　·　CUDA　·　4,698,236 三角面　·　目标掩码 825 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_block_shape 初始关节姿态 · 场景组合](img/8c81be27445c8a1c.webp)](img/8c81be27445c8a1c.webp) | [![g2op_robust_instructgen_pick_block_shape PhysX 步进后](img/2b7da81978c3f77b.webp)](img/2b7da81978c3f77b.webp) |

### g2op_robust_instructgen_pick_block_size

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 852 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_block_size 初始关节姿态 · 场景组合](img/288bbc7752f6b487.webp)](img/288bbc7752f6b487.webp) | [![g2op_robust_instructgen_pick_block_size PhysX 步进后](img/16fb64c3c5cfa05a.webp)](img/16fb64c3c5cfa05a.webp) |

### g2op_robust_instructgen_pick_common_sense

640 × 400　·　CUDA　·　4,811,012 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_common_sense 初始关节姿态 · 场景组合](img/8d9d21e20634f9a6.webp)](img/8d9d21e20634f9a6.webp) | [![g2op_robust_instructgen_pick_common_sense PhysX 步进后](img/7c688f4cb02fd8bc.webp)](img/7c688f4cb02fd8bc.webp) |

### g2op_robust_instructgen_pick_follow_logic_or

640 × 400　·　CUDA　·　5,240,022 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_follow_logic_or 初始关节姿态 · 场景组合](img/d22a5ed012e253c3.webp)](img/d22a5ed012e253c3.webp) | [![g2op_robust_instructgen_pick_follow_logic_or PhysX 步进后](img/2108f9fc0bb9caf1.webp)](img/2108f9fc0bb9caf1.webp) |

### g2op_robust_instructgen_pick_object_type

640 × 400　·　CUDA　·　4,831,524 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_object_type 初始关节姿态 · 场景组合](img/c6c23c6f031bc8e4.webp)](img/c6c23c6f031bc8e4.webp) | [![g2op_robust_instructgen_pick_object_type PhysX 步进后](img/9b745bc42feb24cb.webp)](img/9b745bc42feb24cb.webp) |

### g2op_robust_instructgen_pick_specific_object

640 × 400　·　CUDA　·　5,270,132 三角面　·　目标掩码 1,484 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_pick_specific_object 初始关节姿态 · 场景组合](img/039804b5f6a9a15c.webp)](img/039804b5f6a9a15c.webp) | [![g2op_robust_instructgen_pick_specific_object PhysX 步进后](img/f451feb2eb9f68c1.webp)](img/f451feb2eb9f68c1.webp) |

### g2op_robust_instructgen_straighten_object

640 × 400　·　CUDA　·　4,776,300 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_instructgen_straighten_object 初始关节姿态 · 场景组合](img/372ece9abcb324c4.webp)](img/372ece9abcb324c4.webp) | [![g2op_robust_instructgen_straighten_object PhysX 步进后](img/c03f505e00e026e0.webp)](img/c03f505e00e026e0.webp) |

### g2op_robust_posegen_pick_billiards_color

640 × 400　·　CUDA　·　4,699,792 三角面　·　目标掩码 448 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_billiards_color 初始关节姿态 · 场景组合](img/0f979a71a5662c69.webp)](img/0f979a71a5662c69.webp) | [![g2op_robust_posegen_pick_billiards_color PhysX 步进后](img/c2c546ac92bc0e6e.webp)](img/c2c546ac92bc0e6e.webp) |

### g2op_robust_posegen_pick_block_color

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 443 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_block_color 初始关节姿态 · 场景组合](img/f33a555cc7d964d6.webp)](img/f33a555cc7d964d6.webp) | [![g2op_robust_posegen_pick_block_color PhysX 步进后](img/90e3c42988958b20.webp)](img/90e3c42988958b20.webp) |

### g2op_robust_posegen_pick_block_number

640 × 400　·　CUDA　·　4,727,044 三角面　·　目标掩码 282 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_block_number 初始关节姿态 · 场景组合](img/472b8ee6187a16f0.webp)](img/472b8ee6187a16f0.webp) | [![g2op_robust_posegen_pick_block_number PhysX 步进后](img/ac8f99ceb69de79a.webp)](img/ac8f99ceb69de79a.webp) |

### g2op_robust_posegen_pick_block_shape

640 × 400　·　CUDA　·　4,698,236 三角面　·　目标掩码 825 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_block_shape 初始关节姿态 · 场景组合](img/8c81be27445c8a1c.webp)](img/8c81be27445c8a1c.webp) | [![g2op_robust_posegen_pick_block_shape PhysX 步进后](img/2b7da81978c3f77b.webp)](img/2b7da81978c3f77b.webp) |

### g2op_robust_posegen_pick_block_size

640 × 400　·　CUDA　·　4,696,492 三角面　·　目标掩码 852 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_block_size 初始关节姿态 · 场景组合](img/288bbc7752f6b487.webp)](img/288bbc7752f6b487.webp) | [![g2op_robust_posegen_pick_block_size PhysX 步进后](img/16fb64c3c5cfa05a.webp)](img/16fb64c3c5cfa05a.webp) |

### g2op_robust_posegen_pick_common_sense

640 × 400　·　CUDA　·　4,811,012 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_common_sense 初始关节姿态 · 场景组合](img/8d9d21e20634f9a6.webp)](img/8d9d21e20634f9a6.webp) | [![g2op_robust_posegen_pick_common_sense PhysX 步进后](img/7c688f4cb02fd8bc.webp)](img/7c688f4cb02fd8bc.webp) |

### g2op_robust_posegen_pick_follow_logic_or

640 × 400　·　CUDA　·　5,240,022 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_follow_logic_or 初始关节姿态 · 场景组合](img/d22a5ed012e253c3.webp)](img/d22a5ed012e253c3.webp) | [![g2op_robust_posegen_pick_follow_logic_or PhysX 步进后](img/2108f9fc0bb9caf1.webp)](img/2108f9fc0bb9caf1.webp) |

### g2op_robust_posegen_pick_object_type

640 × 400　·　CUDA　·　4,831,524 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_object_type 初始关节姿态 · 场景组合](img/c6c23c6f031bc8e4.webp)](img/c6c23c6f031bc8e4.webp) | [![g2op_robust_posegen_pick_object_type PhysX 步进后](img/9b745bc42feb24cb.webp)](img/9b745bc42feb24cb.webp) |

### g2op_robust_posegen_pick_specific_object

640 × 400　·　CUDA　·　5,270,132 三角面　·　目标掩码 1,484 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_pick_specific_object 初始关节姿态 · 场景组合](img/039804b5f6a9a15c.webp)](img/039804b5f6a9a15c.webp) | [![g2op_robust_posegen_pick_specific_object PhysX 步进后](img/f451feb2eb9f68c1.webp)](img/f451feb2eb9f68c1.webp) |

### g2op_robust_posegen_straighten_object

640 × 400　·　CUDA　·　4,776,300 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_robust_posegen_straighten_object 初始关节姿态 · 场景组合](img/372ece9abcb324c4.webp)](img/372ece9abcb324c4.webp) | [![g2op_robust_posegen_straighten_object PhysX 步进后](img/c03f505e00e026e0.webp)](img/c03f505e00e026e0.webp) |

### g2op_spatial_pick_object_absolute_position

640 × 400　·　CUDA　·　1,659,715 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_pick_object_absolute_position 初始关节姿态 · 场景组合](img/b44fedbbb773a788.webp)](img/b44fedbbb773a788.webp) | [![g2op_spatial_pick_object_absolute_position PhysX 步进后](img/84ff54b9b96b5a0d.webp)](img/84ff54b9b96b5a0d.webp) |

### g2op_spatial_pick_object_relative_position

640 × 400　·　CUDA　·　1,528,385 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_pick_object_relative_position 初始关节姿态 · 场景组合](img/f918286b534433b6.webp)](img/f918286b534433b6.webp) | [![g2op_spatial_pick_object_relative_position PhysX 步进后](img/f068a9a55191e804.webp)](img/f068a9a55191e804.webp) |

### g2op_spatial_place_beverage_to_anothers_position

640 × 400　·　CUDA　·　1,528,903 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_place_beverage_to_anothers_position 初始关节姿态 · 场景组合](img/30c03a2f3f0c9c50.webp)](img/30c03a2f3f0c9c50.webp) | [![g2op_spatial_place_beverage_to_anothers_position PhysX 步进后](img/e96d373d94fe12e4.webp)](img/e96d373d94fe12e4.webp) |

### g2op_spatial_place_object_relative_position

640 × 400　·　CUDA　·　1,584,551 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_place_object_relative_position 初始关节姿态 · 场景组合](img/dbb7d7af26f2700e.webp)](img/dbb7d7af26f2700e.webp) | [![g2op_spatial_place_object_relative_position PhysX 步进后](img/1d47cf4bc0859f00.webp)](img/1d47cf4bc0859f00.webp) |

### g2op_spatial_sort_cubes_by_size

640 × 400　·　CUDA　·　1,422,713 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_sort_cubes_by_size 初始关节姿态 · 场景组合](img/c37544edce5dcb0e.webp)](img/c37544edce5dcb0e.webp) | [![g2op_spatial_sort_cubes_by_size PhysX 步进后](img/37c7c68bd8f9f5f8.webp)](img/37c7c68bd8f9f5f8.webp) |

### g2op_spatial_sort_number

640 × 400　·　CUDA　·　1,441,643 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_sort_number 初始关节姿态 · 场景组合](img/9287970fdb1c9df4.webp)](img/9287970fdb1c9df4.webp) | [![g2op_spatial_sort_number PhysX 步进后](img/a8a35ba0930173e2.webp)](img/a8a35ba0930173e2.webp) |

### g2op_spatial_stack_bowls

640 × 400　·　CUDA　·　1,565,481 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_stack_bowls 初始关节姿态 · 场景组合](img/f75431e79961a62c.webp)](img/f75431e79961a62c.webp) | [![g2op_spatial_stack_bowls PhysX 步进后](img/1073018d256721f6.webp)](img/1073018d256721f6.webp) |

### g2op_spatial_stack_three_building_blocks

640 × 400　·　CUDA　·　1,422,873 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2op_spatial_stack_three_building_blocks 初始关节姿态 · 场景组合](img/47f73ab5138004f7.webp)](img/47f73ab5138004f7.webp) | [![g2op_spatial_stack_three_building_blocks PhysX 步进后](img/88792023933cf9e4.webp)](img/88792023933cf9e4.webp) |

## agilex

6 个任务 · [返回顶部](#robocoliseum-渲染对照)

### agilex_crsemb_hang_cups_on_cup_tree

640 × 480　·　CPU　·　3,502,548 三角面　·　目标掩码 3,932 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![agilex_crsemb_hang_cups_on_cup_tree 初始关节姿态 · 场景组合](img/66f7c9a454c91c70.webp)](img/66f7c9a454c91c70.webp) | [![agilex_crsemb_hang_cups_on_cup_tree PhysX 步进后](img/368bb44c9183f2e6.webp)](img/368bb44c9183f2e6.webp) |

### agilex_crsemb_keyboard_keycap_swap

640 × 480　·　CPU　·　3,325,738 三角面　·　目标掩码 154 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![agilex_crsemb_keyboard_keycap_swap 初始关节姿态 · 场景组合](img/e625bc721750bdb4.webp)](img/e625bc721750bdb4.webp) | [![agilex_crsemb_keyboard_keycap_swap PhysX 步进后](img/9215ae48df15dc0d.webp)](img/9215ae48df15dc0d.webp) |

### agilex_crsemb_open_short_trash_can_and_throw_garbage

640 × 480　·　CPU　·　3,345,801 三角面　·　目标掩码 11,608 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![agilex_crsemb_open_short_trash_can_and_throw_garbage 初始关节姿态 · 场景组合](img/3ad97d8d11786eca.webp)](img/3ad97d8d11786eca.webp) | [![agilex_crsemb_open_short_trash_can_and_throw_garbage PhysX 步进后](img/9f37d1559805d193.webp)](img/9f37d1559805d193.webp) |

### agilex_crsemb_pour_50ml_into_graduated_cylinder

640 × 480　·　CPU　·　70,599 三角面　·　目标掩码 4,910 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![agilex_crsemb_pour_50ml_into_graduated_cylinder 初始关节姿态 · 场景组合](img/29092a0ecf58984e.webp)](img/29092a0ecf58984e.webp) | [![agilex_crsemb_pour_50ml_into_graduated_cylinder PhysX 步进后](img/c4d4350c239aac75.webp)](img/c4d4350c239aac75.webp) |

### agilex_crsemb_scrape_chicken_bone_into_bin

640 × 480　·　CPU　·　3,340,028 三角面　·　目标掩码 937 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![agilex_crsemb_scrape_chicken_bone_into_bin 初始关节姿态 · 场景组合](img/c1b224385bc65575.webp)](img/c1b224385bc65575.webp) | [![agilex_crsemb_scrape_chicken_bone_into_bin PhysX 步进后](img/c4531104995d5020.webp)](img/c4531104995d5020.webp) |

### agilex_crsemb_write_uppercase_letter_with_pen

640 × 480　·　CPU　·　246,627 三角面　·　目标掩码 2,146 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![agilex_crsemb_write_uppercase_letter_with_pen 初始关节姿态 · 场景组合](img/e5292148ec901b35.webp)](img/e5292148ec901b35.webp) | [![agilex_crsemb_write_uppercase_letter_with_pen PhysX 步进后](img/4b38625eeec2ebd8.webp)](img/4b38625eeec2ebd8.webp) |

## arxone

6 个任务 · [返回顶部](#robocoliseum-渲染对照)

### arxone_crsemb_hang_cups_on_cup_tree

640 × 480　·　CPU　·　3,434,583 三角面　·　目标掩码 2,196 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![arxone_crsemb_hang_cups_on_cup_tree 初始关节姿态 · 场景组合](img/6e82fc8e050597f5.webp)](img/6e82fc8e050597f5.webp) | [![arxone_crsemb_hang_cups_on_cup_tree PhysX 步进后](img/21a3dc71b44a3004.webp)](img/21a3dc71b44a3004.webp) |

### arxone_crsemb_keyboard_keycap_swap

640 × 480　·　CPU　·　3,297,063 三角面　·　目标掩码 120 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![arxone_crsemb_keyboard_keycap_swap 初始关节姿态 · 场景组合](img/e549139cf4a2205a.webp)](img/e549139cf4a2205a.webp) | [![arxone_crsemb_keyboard_keycap_swap PhysX 步进后](img/523c38827b0ad13f.webp)](img/523c38827b0ad13f.webp) |

### arxone_crsemb_open_short_trash_can_and_throw_garbage

640 × 480　·　CPU　·　3,317,126 三角面　·　目标掩码 8,999 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![arxone_crsemb_open_short_trash_can_and_throw_garbage 初始关节姿态 · 场景组合](img/8eb1b713a1521ff1.webp)](img/8eb1b713a1521ff1.webp) | [![arxone_crsemb_open_short_trash_can_and_throw_garbage PhysX 步进后](img/c9d20dc42b1cbcf9.webp)](img/c9d20dc42b1cbcf9.webp) |

### arxone_crsemb_pour_50ml_into_graduated_cylinder

640 × 480　·　CPU　·　41,948 三角面　·　目标掩码 2,597 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![arxone_crsemb_pour_50ml_into_graduated_cylinder 初始关节姿态 · 场景组合](img/7a2fc97d48a3003e.webp)](img/7a2fc97d48a3003e.webp) | [![arxone_crsemb_pour_50ml_into_graduated_cylinder PhysX 步进后](img/1f89660c60acee82.webp)](img/1f89660c60acee82.webp) |

### arxone_crsemb_scrape_chicken_bone_into_bin

640 × 480　·　CPU　·　3,311,353 三角面　·　目标掩码 571 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![arxone_crsemb_scrape_chicken_bone_into_bin 初始关节姿态 · 场景组合](img/dcb9f34102878ef0.webp)](img/dcb9f34102878ef0.webp) | [![arxone_crsemb_scrape_chicken_bone_into_bin PhysX 步进后](img/0f774ee6288ad971.webp)](img/0f774ee6288ad971.webp) |

### arxone_crsemb_write_uppercase_letter_with_pen

640 × 480　·　CPU　·　217,952 三角面　·　目标掩码 1,330 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![arxone_crsemb_write_uppercase_letter_with_pen 初始关节姿态 · 场景组合](img/65d753046b5706da.webp)](img/65d753046b5706da.webp) | [![arxone_crsemb_write_uppercase_letter_with_pen PhysX 步进后](img/c03c879c9e3a8e5c.webp)](img/c03c879c9e3a8e5c.webp) |

## g1

6 个任务 · [返回顶部](#robocoliseum-渲染对照)

### g1_crsemb_hang_cups_on_cup_tree

640 × 400　·　CUDA　·　4,151,646 三角面　·　目标掩码 3,231 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g1_crsemb_hang_cups_on_cup_tree 初始关节姿态 · 场景组合](img/683c3624c067f62c.webp)](img/683c3624c067f62c.webp) | [![g1_crsemb_hang_cups_on_cup_tree PhysX 步进后](img/d4b3b7fb821d42ec.webp)](img/d4b3b7fb821d42ec.webp) |

### g1_crsemb_keyboard_keycap_swap

640 × 400　·　CUDA　·　4,019,322 三角面　·　目标掩码 135 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g1_crsemb_keyboard_keycap_swap 初始关节姿态 · 场景组合](img/8d80cefd16f9d773.webp)](img/8d80cefd16f9d773.webp) | [![g1_crsemb_keyboard_keycap_swap PhysX 步进后](img/03c0c80dfcfea76e.webp)](img/03c0c80dfcfea76e.webp) |

### g1_crsemb_open_short_trash_can_and_throw_garbage

640 × 400　·　CUDA　·　4,039,385 三角面　·　目标掩码 11,874 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g1_crsemb_open_short_trash_can_and_throw_garbage 初始关节姿态 · 场景组合](img/6787f511a00a66c2.webp)](img/6787f511a00a66c2.webp) | [![g1_crsemb_open_short_trash_can_and_throw_garbage PhysX 步进后](img/29ef22a0a9698f4d.webp)](img/29ef22a0a9698f4d.webp) |

### g1_crsemb_pour_50ml_into_graduated_cylinder

640 × 400　·　CUDA　·　764,195 三角面　·　目标掩码 3,868 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g1_crsemb_pour_50ml_into_graduated_cylinder 初始关节姿态 · 场景组合](img/f6cdce357825cee3.webp)](img/f6cdce357825cee3.webp) | [![g1_crsemb_pour_50ml_into_graduated_cylinder PhysX 步进后](img/d0e216324eba47e5.webp)](img/d0e216324eba47e5.webp) |

### g1_crsemb_scrape_chicken_bone_into_bin

640 × 400　·　CUDA　·　4,033,612 三角面　·　目标掩码 592 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g1_crsemb_scrape_chicken_bone_into_bin 初始关节姿态 · 场景组合](img/7d6419c27e10d36a.webp)](img/7d6419c27e10d36a.webp) | [![g1_crsemb_scrape_chicken_bone_into_bin PhysX 步进后](img/e455d4178cd9d1f0.webp)](img/e455d4178cd9d1f0.webp) |

### g1_crsemb_write_uppercase_letter_with_pen

640 × 400　·　CUDA　·　940,211 三角面　·　目标掩码 1,682 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g1_crsemb_write_uppercase_letter_with_pen 初始关节姿态 · 场景组合](img/750f4bcafb923a23.webp)](img/750f4bcafb923a23.webp) | [![g1_crsemb_write_uppercase_letter_with_pen PhysX 步进后](img/863e31dff6522690.webp)](img/863e31dff6522690.webp) |

## g2crsb90d

38 个任务 · [返回顶部](#robocoliseum-渲染对照)

### g2crsb90d_finemanip_insert_building_block

640 × 400　·　CUDA　·　302,469 三角面　·　目标掩码 512 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_insert_building_block 初始关节姿态 · 场景组合](img/f0c2fea381264d26.webp)](img/f0c2fea381264d26.webp) | [![g2crsb90d_finemanip_insert_building_block PhysX 步进后](img/0836e340156f5167.webp)](img/0836e340156f5167.webp) |

### g2crsb90d_finemanip_insert_coin_into_money_box

640 × 400　·　CUDA　·　328,921 三角面　·　目标掩码 125 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_insert_coin_into_money_box 初始关节姿态 · 场景组合](img/e2f2a8bbcc0dea23.webp)](img/e2f2a8bbcc0dea23.webp) | [![g2crsb90d_finemanip_insert_coin_into_money_box PhysX 步进后](img/6d9409cc2f097409.webp)](img/6d9409cc2f097409.webp) |

### g2crsb90d_finemanip_insert_ethernet_cable

640 × 400　·　CUDA　·　527,728 三角面　·　目标掩码 802 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_insert_ethernet_cable 初始关节姿态 · 场景组合](img/4d06998320f60b04.webp)](img/4d06998320f60b04.webp) | [![g2crsb90d_finemanip_insert_ethernet_cable PhysX 步进后](img/da4a624babc36e9a.webp)](img/da4a624babc36e9a.webp) |

### g2crsb90d_finemanip_insert_straw_into_milk_tea_cup

640 × 400　·　CUDA　·　296,975 三角面　·　目标掩码 439 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_insert_straw_into_milk_tea_cup 初始关节姿态 · 场景组合](img/8dd16cf714f1202d.webp)](img/8dd16cf714f1202d.webp) | [![g2crsb90d_finemanip_insert_straw_into_milk_tea_cup PhysX 步进后](img/0bfc4b4cc0183665.webp)](img/0bfc4b4cc0183665.webp) |

### g2crsb90d_finemanip_install_bearing_shaft_seat5mm

640 × 400　·　CUDA　·　338,159 三角面　·　目标掩码 587 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_install_bearing_shaft_seat5mm 初始关节姿态 · 场景组合](img/113f622783f4ef37.webp)](img/113f622783f4ef37.webp) | [![g2crsb90d_finemanip_install_bearing_shaft_seat5mm PhysX 步进后](img/9fd8f0b647462aa3.webp)](img/9fd8f0b647462aa3.webp) |

### g2crsb90d_finemanip_phone_packaging

640 × 400　·　CUDA　·　298,669 三角面　·　目标掩码 1,362 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_phone_packaging 初始关节姿态 · 场景组合](img/b7f21429226463c0.webp)](img/b7f21429226463c0.webp) | [![g2crsb90d_finemanip_phone_packaging PhysX 步进后](img/18b5bee71bb046f2.webp)](img/18b5bee71bb046f2.webp) |

### g2crsb90d_finemanip_plug_charging_cable_into_phone

640 × 400　·　CUDA　·　416,283 三角面　·　目标掩码 2,332 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_plug_charging_cable_into_phone 初始关节姿态 · 场景组合](img/052c8edf14a7f00b.webp)](img/052c8edf14a7f00b.webp) | [![g2crsb90d_finemanip_plug_charging_cable_into_phone PhysX 步进后](img/5b2be0c28ab7daa5.webp)](img/5b2be0c28ab7daa5.webp) |

### g2crsb90d_finemanip_put_the_cap_on_the_pen_new

640 × 400　·　CUDA　·　304,943 三角面　·　目标掩码 588 px

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_finemanip_put_the_cap_on_the_pen_new 初始关节姿态 · 场景组合](img/fa0786648c11d7e9.webp)](img/fa0786648c11d7e9.webp) | [![g2crsb90d_finemanip_put_the_cap_on_the_pen_new PhysX 步进后](img/615a37f8d6d10397.webp)](img/615a37f8d6d10397.webp) |

### g2crsb90d_sandbox_home_clear_table

640 × 400　·　CUDA　·　10,393,505 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_home_clear_table 初始关节姿态 · 场景组合](img/2c0907247513a529.webp)](img/2c0907247513a529.webp) | [![g2crsb90d_sandbox_home_clear_table PhysX 步进后](img/2c0907247513a529.webp)](img/2c0907247513a529.webp) |

### g2crsb90d_sandbox_home_deliver_breakfast

640 × 400　·　CUDA　·　10,452,285 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_home_deliver_breakfast 初始关节姿态 · 场景组合](img/8dab283567e017be.webp)](img/8dab283567e017be.webp) | [![g2crsb90d_sandbox_home_deliver_breakfast PhysX 步进后](img/61ae3930c7e2ee18.webp)](img/61ae3930c7e2ee18.webp) |

### g2crsb90d_sandbox_home_open_bedroom_doors

640 × 400　·　CUDA　·　10,365,415 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_home_open_bedroom_doors 初始关节姿态 · 场景组合](img/21e4a662db24d001.webp)](img/21e4a662db24d001.webp) | [![g2crsb90d_sandbox_home_open_bedroom_doors PhysX 步进后](img/f606fa87f4c93048.webp)](img/f606fa87f4c93048.webp) |

### g2crsb90d_sandbox_home_store_bowls

640 × 400　·　CUDA　·　10,401,835 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_home_store_bowls 初始关节姿态 · 场景组合](img/0f3ea30081ebf7c9.webp)](img/0f3ea30081ebf7c9.webp) | [![g2crsb90d_sandbox_home_store_bowls PhysX 步进后](img/2fa90ea6acb73dcd.webp)](img/2fa90ea6acb73dcd.webp) |

### g2crsb90d_sandbox_home_tidy_sofa

640 × 400　·　CUDA　·　10,442,053 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_home_tidy_sofa 初始关节姿态 · 场景组合](img/4ac7f347821a22b7.webp)](img/4ac7f347821a22b7.webp) | [![g2crsb90d_sandbox_home_tidy_sofa PhysX 步进后](img/a23ba8070a73f6bd.webp)](img/a23ba8070a73f6bd.webp) |

### g2crsb90d_sandbox_hotel_deliver_cola

640 × 400　·　CUDA　·　3,945,999 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_hotel_deliver_cola 初始关节姿态 · 场景组合](img/34424150101f0fca.webp)](img/34424150101f0fca.webp) | [![g2crsb90d_sandbox_hotel_deliver_cola PhysX 步进后](img/721cedf01990f400.webp)](img/721cedf01990f400.webp) |

### g2crsb90d_sandbox_hotel_discard_tissue

640 × 400　·　CUDA　·　3,943,110 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_hotel_discard_tissue 初始关节姿态 · 场景组合](img/59c2b7093718fe68.webp)](img/59c2b7093718fe68.webp) | [![g2crsb90d_sandbox_hotel_discard_tissue PhysX 步进后](img/0d6f9d7913ddb3e4.webp)](img/0d6f9d7913ddb3e4.webp) |

### g2crsb90d_sandbox_hotel_retrieve_umbrella

640 × 400　·　CUDA　·　3,917,626 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_hotel_retrieve_umbrella 初始关节姿态 · 场景组合](img/c0602794d5a71cad.webp)](img/c0602794d5a71cad.webp) | [![g2crsb90d_sandbox_hotel_retrieve_umbrella PhysX 步进后](img/c0602794d5a71cad.webp)](img/c0602794d5a71cad.webp) |

### g2crsb90d_sandbox_hotel_tidy_lounge

640 × 400　·　CUDA　·　5,018,703 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_hotel_tidy_lounge 初始关节姿态 · 场景组合](img/8784093ef349ab75.webp)](img/8784093ef349ab75.webp) | [![g2crsb90d_sandbox_hotel_tidy_lounge PhysX 步进后](img/8784093ef349ab75.webp)](img/8784093ef349ab75.webp) |

### g2crsb90d_sandbox_office_deliver_folder

640 × 400　·　CUDA　·　950,349 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_office_deliver_folder 初始关节姿态 · 场景组合](img/9c56489382ad1853.webp)](img/9c56489382ad1853.webp) | [![g2crsb90d_sandbox_office_deliver_folder PhysX 步进后](img/eabd622aed800f4b.webp)](img/eabd622aed800f4b.webp) |

### g2crsb90d_sandbox_office_discard_papers

640 × 400　·　CUDA　·　2,542,525 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_office_discard_papers 初始关节姿态 · 场景组合](img/a3a8e4dae5ed2c23.webp)](img/a3a8e4dae5ed2c23.webp) | [![g2crsb90d_sandbox_office_discard_papers PhysX 步进后](img/67cc2cbbc620c154.webp)](img/67cc2cbbc620c154.webp) |

### g2crsb90d_sandbox_office_supply_pens

640 × 400　·　CUDA　·　990,969 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_office_supply_pens 初始关节姿态 · 场景组合](img/81bbbaa237090590.webp)](img/81bbbaa237090590.webp) | [![g2crsb90d_sandbox_office_supply_pens PhysX 步进后](img/4ae72b422955df07.webp)](img/4ae72b422955df07.webp) |

### g2crsb90d_sandbox_office_supply_water

640 × 400　·　CUDA　·　951,437 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_office_supply_water 初始关节姿态 · 场景组合](img/1f5182e7fa9289dd.webp)](img/1f5182e7fa9289dd.webp) | [![g2crsb90d_sandbox_office_supply_water PhysX 步进后](img/8e62c18d9312ee4a.webp)](img/8e62c18d9312ee4a.webp) |

### g2crsb90d_sandbox_office_tuck_chairs

640 × 400　·　CUDA　·　1,128,627 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_office_tuck_chairs 初始关节姿态 · 场景组合](img/0b004d666dd7c43f.webp)](img/0b004d666dd7c43f.webp) | [![g2crsb90d_sandbox_office_tuck_chairs PhysX 步进后](img/301c9f3d6ad0639e.webp)](img/301c9f3d6ad0639e.webp) |

### g2crsb90d_sandbox_restaurant_clear_cup

640 × 400　·　CUDA　·　6,340,777 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_restaurant_clear_cup 初始关节姿态 · 场景组合](img/2674b68e09f4d479.webp)](img/2674b68e09f4d479.webp) | [![g2crsb90d_sandbox_restaurant_clear_cup PhysX 步进后](img/327f5d790c94a37b.webp)](img/327f5d790c94a37b.webp) |

### g2crsb90d_sandbox_restaurant_deliver_juice

640 × 400　·　CUDA　·　6,204,223 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_restaurant_deliver_juice 初始关节姿态 · 场景组合](img/b07c6990caf14ca0.webp)](img/b07c6990caf14ca0.webp) | [![g2crsb90d_sandbox_restaurant_deliver_juice PhysX 步进后](img/d89d2e315cd4651c.webp)](img/d89d2e315cd4651c.webp) |

### g2crsb90d_sandbox_restaurant_replace_plate

640 × 400　·　CUDA　·　6,164,767 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_restaurant_replace_plate 初始关节姿态 · 场景组合](img/1f618a52f5b84b7c.webp)](img/1f618a52f5b84b7c.webp) | [![g2crsb90d_sandbox_restaurant_replace_plate PhysX 步进后](img/b254e1cf8fde1cf7.webp)](img/b254e1cf8fde1cf7.webp) |

### g2crsb90d_sandbox_restaurant_serve_tray

640 × 400　·　CUDA　·　6,229,043 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_restaurant_serve_tray 初始关节姿态 · 场景组合](img/b96de3e9a0096f55.webp)](img/b96de3e9a0096f55.webp) | [![g2crsb90d_sandbox_restaurant_serve_tray PhysX 步进后](img/641e05d17ee8f030.webp)](img/641e05d17ee8f030.webp) |

### g2crsb90d_sandbox_store_checkout_juice

640 × 400　·　CUDA　·　33,201,001 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_store_checkout_juice 初始关节姿态 · 场景组合](img/2d9d736887a32e48.webp)](img/2d9d736887a32e48.webp) | [![g2crsb90d_sandbox_store_checkout_juice PhysX 步进后](img/ffcd7de4657f48b3.webp)](img/ffcd7de4657f48b3.webp) |

### g2crsb90d_sandbox_store_discard_rubbish

640 × 400　·　CUDA　·　33,453,687 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_store_discard_rubbish 初始关节姿态 · 场景组合](img/de5538158f3f9e7b.webp)](img/de5538158f3f9e7b.webp) | [![g2crsb90d_sandbox_store_discard_rubbish PhysX 步进后](img/bbb1dce4cbeb9972.webp)](img/bbb1dce4cbeb9972.webp) |

### g2crsb90d_sandbox_store_return_juice

640 × 400　·　CUDA　·　33,201,001 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_store_return_juice 初始关节姿态 · 场景组合](img/b0dfaf574ea02f9b.webp)](img/b0dfaf574ea02f9b.webp) | [![g2crsb90d_sandbox_store_return_juice PhysX 步进后](img/08e4d85a0e3d4963.webp)](img/08e4d85a0e3d4963.webp) |

### g2crsb90d_sandbox_store_stack_crates

640 × 400　·　CUDA　·　32,929,163 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_sandbox_store_stack_crates 初始关节姿态 · 场景组合](img/502cd76c50c87743.webp)](img/502cd76c50c87743.webp) | [![g2crsb90d_sandbox_store_stack_crates PhysX 步进后](img/502cd76c50c87743.webp)](img/502cd76c50c87743.webp) |

### g2crsb90d_wbc_clean_the_blackboard

640 × 400　·　CUDA　·　1,322,372 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_clean_the_blackboard 初始关节姿态 · 场景组合](img/c388838788aff131.webp)](img/c388838788aff131.webp) | [![g2crsb90d_wbc_clean_the_blackboard PhysX 步进后](img/a14d6a2032afb2c3.webp)](img/a14d6a2032afb2c3.webp) |

### g2crsb90d_wbc_match_and_pick_from_conveyor

640 × 400　·　CUDA　·　16,551,087 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_match_and_pick_from_conveyor 初始关节姿态 · 场景组合](img/65a50a75019fd1ed.webp)](img/65a50a75019fd1ed.webp) | [![g2crsb90d_wbc_match_and_pick_from_conveyor PhysX 步进后](img/af9c498b65e1e053.webp)](img/af9c498b65e1e053.webp) |

### g2crsb90d_wbc_open_the_door

640 × 400　·　CUDA　·　307,989 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_open_the_door 初始关节姿态 · 场景组合](img/b83b65747fb13f09.webp)](img/b83b65747fb13f09.webp) | [![g2crsb90d_wbc_open_the_door PhysX 步进后](img/ba28cba275f8ddf1.webp)](img/ba28cba275f8ddf1.webp) |

### g2crsb90d_wbc_open_the_roller_shutter

640 × 400　·　CUDA　·　1,844,967 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_open_the_roller_shutter 初始关节姿态 · 场景组合](img/3c95e32ad3b3062f.webp)](img/3c95e32ad3b3062f.webp) | [![g2crsb90d_wbc_open_the_roller_shutter PhysX 步进后](img/156d7a59b5d5b569.webp)](img/156d7a59b5d5b569.webp) |

### g2crsb90d_wbc_pick_up_trash

640 × 400　·　CUDA　·　318,334 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_pick_up_trash 初始关节姿态 · 场景组合](img/d9d3b892c3b505d9.webp)](img/d9d3b892c3b505d9.webp) | [![g2crsb90d_wbc_pick_up_trash PhysX 步进后](img/d9d3b892c3b505d9.webp)](img/d9d3b892c3b505d9.webp) |

### g2crsb90d_wbc_put_the_plates_on_the_shelf

640 × 400　·　CUDA　·　1,947,509 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_put_the_plates_on_the_shelf 初始关节姿态 · 场景组合](img/53f8d04e27cc117f.webp)](img/53f8d04e27cc117f.webp) | [![g2crsb90d_wbc_put_the_plates_on_the_shelf PhysX 步进后](img/b80ff5b6262b6dba.webp)](img/b80ff5b6262b6dba.webp) |

### g2crsb90d_wbc_sending_food

640 × 400　·　CUDA　·　319,287 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_sending_food 初始关节姿态 · 场景组合](img/540416b96c0228b8.webp)](img/540416b96c0228b8.webp) | [![g2crsb90d_wbc_sending_food PhysX 步进后](img/9d221635447d78b8.webp)](img/9d221635447d78b8.webp) |

### g2crsb90d_wbc_transport_cartons_to_table

640 × 400　·　CUDA　·　2,134,547 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsb90d_wbc_transport_cartons_to_table 初始关节姿态 · 场景组合](img/50903512f92c4237.webp)](img/50903512f92c4237.webp) | [![g2crsb90d_wbc_transport_cartons_to_table PhysX 步进后](img/afec6cbea7b1d76c.webp)](img/afec6cbea7b1d76c.webp) |

## g2crsbwuji

5 个任务 · [返回顶部](#robocoliseum-渲染对照)

### g2crsbwuji_dexmanip_cover_cup_lid

640 × 400　·　CUDA　·　509,528 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsbwuji_dexmanip_cover_cup_lid 初始关节姿态 · 场景组合](img/010d6606bcd2fe0d.webp)](img/010d6606bcd2fe0d.webp) | [![g2crsbwuji_dexmanip_cover_cup_lid PhysX 步进后](img/0120e807fcae53ab.webp)](img/0120e807fcae53ab.webp) |

### g2crsbwuji_dexmanip_pick_up_a_package

640 × 400　·　CUDA　·　502,996 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsbwuji_dexmanip_pick_up_a_package 初始关节姿态 · 场景组合](img/4fb97167e72915c2.webp)](img/4fb97167e72915c2.webp) | [![g2crsbwuji_dexmanip_pick_up_a_package PhysX 步进后](img/05d13f588f24a967.webp)](img/05d13f588f24a967.webp) |

### g2crsbwuji_dexmanip_stack_bowls

640 × 400　·　CUDA　·　521,272 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsbwuji_dexmanip_stack_bowls 初始关节姿态 · 场景组合](img/11bcfa072084c5be.webp)](img/11bcfa072084c5be.webp) | [![g2crsbwuji_dexmanip_stack_bowls PhysX 步进后](img/77fb55e2ccbe265c.webp)](img/77fb55e2ccbe265c.webp) |

### g2crsbwuji_dexmanip_take_the_book

640 × 400　·　CUDA　·　499,924 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsbwuji_dexmanip_take_the_book 初始关节姿态 · 场景组合](img/a6fbc37da17e9ea8.webp)](img/a6fbc37da17e9ea8.webp) | [![g2crsbwuji_dexmanip_take_the_book PhysX 步进后](img/6a220bac609e81a0.webp)](img/6a220bac609e81a0.webp) |

### g2crsbwuji_dexmanip_take_the_scissors

640 × 400　·　CUDA　·　505,868 三角面　·　未指定目标掩码

| 初始关节姿态 · 场景组合 | PhysX 步进后 |
|---|---|
| [![g2crsbwuji_dexmanip_take_the_scissors 初始关节姿态 · 场景组合](img/b17cf342cf8010ab.webp)](img/b17cf342cf8010ab.webp) | [![g2crsbwuji_dexmanip_take_the_scissors PhysX 步进后](img/b19e144b9d6dc4b2.webp)](img/b19e144b9d6dc4b2.webp) |
