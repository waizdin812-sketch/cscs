# CSCS 离线 FPS 重建

在 64 位 Windows 上双击 [CSCS.exe](build/windows-x64/CSCS.exe)。选“爆破 · 2 对 2”“歼灭 · 1 对 1”或“生化 · 4 人”，选择 CT 或 T 和角色，点击“开始比赛”。可执行文件内嵌 cf_dust、角色、武器、音效与中文字体，可以单独复制到另一台机器。

## 操作

| 输入 | 用途 |
| --- | --- |
| WASD、鼠标、空格 | 移动、转向、跳跃 |
| 左键、右键、R | 开火或挥动、使用武器副功能、换弹。副功能随武器而变，包括开镜、消音器、连发模式等 |
| B | 打开或关闭局内商店。普通模式初始资金为 800，CT 的 USP 为 12＋24，T 的 Glock 为 20＋40。可购买弹药、护甲；爆破 CT 可买拆除工具 |
| 1、2、3、4、5 | 主武器、副武器、近战、投掷物、携带中的任务道具 |
| G、E | 丢弃手中允许丢弃的装备、拾取近处装备 |
| 按住 E | T 携带道具进入任一目标区后激活，CT 在已激活的道具旁解除。持道具时也可按住左键激活 |
| V、Esc | 切换第三人称检查外观、暂停或返回菜单 |

爆破赛中，一名玩家和三名机器人分成两队。阵亡后可以观察存活队友；目标已经激活时，最后一名 T 阵亡仍可能由目标倒计时决定胜负。生化模式先以人类身份开局，倒计时后出现首名感染者，其余角色可以在局中被感染。

## 分阶段试玩

| 入口 | 试玩内容 |
| --- | --- |
| [第一阶段](build/milestones/CSCS-Phase1.exe) | 保留原已交付的 Windows 构建 |
| [第二阶段](build/milestones/CSCS-Phase2.exe) | 固定机位练习。F1/F2 切换 GSG9 与安娜限定版，1/2 切换 M4A1 与刀 |
| [第三阶段](build/milestones/CSCS-Phase3.exe) | 四人名单、局内购买、弹药归属、固定路线对手和连续回合 |
| [第四阶段](build/milestones/CSCS-Phase4.exe) | 12 人、52 把枪、近战与投掷物、自主搜索的敌方 AI |
| [第五阶段 A](build/milestones/CSCS-Phase5A.exe) | 12 人名单下的离线 2 对 2 爆破赛 |
| [第五阶段 B](build/milestones/CSCS-Phase5B.exe) | 16 人名单与目标赛武器操作 |
| [第五阶段完整试玩](build/windows-x64/CSCS.exe) | 16 人、三种离线比赛及模式切换 |

第二阶段以后的试玩入口共用同一份经过校验的游戏程序，入口文件名选择角色名单和开放模式。单独复制阶段 EXE 时保留文件名。也可用启动参数选择同一入口，例如 `CSCS.exe -- --stage=4`。

## 构建

从本目录执行。需要 Python、Pillow、Godot 4.4.1 和同版本 Windows x64 导出模板。

```sh
python tools/build_assets.py
python tools/build_catalog.py
python tools/build_nav.py
python tools/build_catalog.py --verify
godot --headless --editor --import
godot --path .
godot --headless --export-release "Windows Desktop" build/windows-x64/CSCS.exe
python tools/check_windows_package.py build/windows-x64/CSCS.exe
python tools/publish_windows.py build/windows-x64/CSCS.exe
```

转换器以只读方式打开相邻原游戏目录，将结果写入本工程。地图、模型、配置和音效的来源可查 [第一阶段素材清单](assets/source_manifest.json)、[扩充素材清单](assets/catalog_sources.json) 和 [NAV 清单](assets/maps/cf_dust_routes_manifest.json)。菜单使用单独随包的 Noto Sans SC 字体。[字体许可证](assets/ui/OFL.txt)

## 验证与差距

- 第一阶段的场景和四组基准图保留在工程中。[原版核对记录](逆向分析记录.md)
- 第二阶段按同一组输入重放原版与 Godot，对比 6 组轨迹、动作和弹量。[动态测量表](tmp/phase2/动态测量对照.md)
- 第三至第五阶段的离线功能、原版实测和 Windows 验证见[实现与验收记录](第二至第五阶段实现与验收.md)及[第四阶段差距](第四阶段完成度与原版差距.md)。

在项目目录用 `godot --headless --fixed-fps 60 --script res://tests/match_test.gd` 运行菜单和回合测试，`godot --headless --fixed-fps 60 --script res://tests/nav_test.gd` 运行地图寻路测试。测量表使用的独立原版副本和 Windows 检查方法分别见 `tools/reference/`、`tools/check_windows_match.sh`。截图和实测画面都在 `tmp/` 及其分阶段子目录。
