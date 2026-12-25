# CSCS 离线 FPS 重建

**大素材**　Windows 构建和打开 UE5 编辑器的批处理会还原缺失的素材。直接打开工程前，请先阅读[分片说明](asset_parts/README.md)。

在 64 位 Windows 上双击 [CSCS.exe](build/windows-x64/CSCS.exe)。选择模式、阵营和角色，设定局数后点击“开始比赛”。爆破可选 2 对 2 或 5 对 5，生化Ⅲ可选 4、8 或 16 人，其余位置由本机 AI 填充。第十阶段共五张地图。爆破支持 `cf_dust`、`de_dust2`、`de_inferno`、`de_nuke`，生化Ⅲ支持 `cf_dust`、`de_dust2`、`zm_abyss`。在 `de_dust2` 的生化比赛中可寻找地图补给箱。EXE 内嵌地图、角色、武器、音频与中文字体。

默认对局里选择 CT 阵营的「露西亚」或「Nina」可使用新版角色。露西亚在默认高清画质下使用 phase19 的 v3，Nina 使用 phase20 发束修复后的 v3。按 V 可在第三人称查看角色。正式模型、三档网格、贴图、骨骼与动作收在 [正式角色资源目录](assets/catalog/characters/)。

默认对局也包含 phase21–36 的 16 个角色模型。已有角色沿用原选角名和阵营，孟瑶对应 chngirl01，ritisuka 对应 ritsuka。Yangning、Runan、Qianyu、PC、White、Blue、Double 在 CT 菜单中选择。可用 `-- --stage=20` 启动之前的角色阵容。

## 操作

| 输入 | 用途 |
| --- | --- |
| WASD、鼠标、空格 | 移动、转向、跳跃 |
| 左键、右键、R | 开火或挥动、使用武器副功能、换弹。副功能随武器而变，包括开镜、消音器、连发模式等 |
| B | 打开或关闭局内商店。普通模式初始资金为 800，CT 的 USP 为 12＋24，T 的 Glock 为 20＋40。可购买弹药、护甲；爆破 CT 可买拆除工具 |
| 1、2、3、4、5 | 主武器、副武器、近战、投掷物、携带中的任务道具 |
| G、E | 丢弃手中允许丢弃的装备、拾取近处装备 |
| 按住 E | T 携带道具进入任一目标区后激活，CT 在已激活的道具旁解除。持道具时也可按住左键激活 |
| F、N | 使用感染类别技能、切换已购买的夜视镜 |
| V、Esc | 切换第三人称检查外观、暂停或返回菜单 |

爆破赛按所选人数分队，任务道具每回合只分配给一名 T。阵亡后可以观察存活队友；目标已经激活时，最后一名 T 阵亡仍可能由目标倒计时决定胜负。生化模式先以人类身份开局，准备结束后按人数抽取首名感染者和英雄，其余人类可以在局中被感染。买入 CT 战术盾牌后，持副武器时右键可举盾。音乐音量可在大厅或暂停菜单调整。组合武器按右键切换形态，有独立瞄具时用中键开镜。M4A1 + M203 切至发射器后，中键切换高爆弹与气体弹，商店可补弹。

## 分阶段试玩

| 入口 | 试玩内容 |
| --- | --- |
| [第一阶段](build/milestones/CSCS-Phase1.exe) | 保留原已交付的 Windows 构建 |
| [第二阶段](build/milestones/CSCS-Phase2.exe) | 固定机位练习。F1/F2 切换 GSG9 与安娜限定版，1/2 切换 M4A1 与刀 |
| [第三阶段](build/milestones/CSCS-Phase3.exe) | 四人名单、局内购买、弹药归属、固定路线对手和连续回合 |
| [第四阶段](build/milestones/CSCS-Phase4.exe) | 12 人、52 把枪、近战与投掷物、自主搜索的敌方 AI |
| [第五阶段 A](build/milestones/CSCS-Phase5A.exe) | 12 人名单下的离线 2 对 2 爆破赛 |
| [第五阶段 B](build/milestones/CSCS-Phase5B.exe) | 16 人名单与目标赛武器操作 |
| [第五阶段完整试玩](build/milestones/CSCS-Phase5.exe) | 16 人、三种离线比赛及模式切换 |
| [第六阶段](build/milestones/CSCS-Phase6.exe) | 54 名普通角色，菜单 BGM 与独立音乐音量 |
| [第七阶段](build/milestones/CSCS-Phase7.exe) | 扩充局内商店，5 对 5 爆破，可选比赛局数与整场结算 |
| [第八阶段](build/milestones/CSCS-Phase8.exe) | 生化Ⅲ六类感染者、人数决定的英雄与首名感染者、地图补给 |
| [第九阶段](build/milestones/CSCS-Phase9.exe) | 完整离线入口，包含生化自定义身份 |
| [第十阶段](build/milestones/CSCS-Phase10.exe) | 五图大厅、可交互地图实体和逐枪开火效果 |
| [第十一阶段试玩](build/phase11/CSCS-Phase11.exe) | 进入大厅，打开「高清画质」并选择 CT 露西亚。第二轮返工覆盖抬腿、裤口、膝部和换弹后仰。[本轮对比图和试玩记录](tmp/phase11/rework2/收尾/交付.md) |

第六至九阶段的试玩入口共用同一份游戏程序，入口文件名选择角色名单和开放模式。单独复制阶段 EXE 时保留文件名。也可用启动参数选择同一入口，例如 `CSCS.exe -- --stage=4`。

## 构建

Windows x64 上双击 `编译CSCS.bat`，或在命令行运行 `编译CSCS.bat --no-pause`。需要保留 `tools/build_windows.ps1`，使用 Windows PowerShell 5.1。脚本会导入现有资源、检查雪原城区并导出 `build/windows-x64/CSCS.exe`。运行游戏无需安装编辑器。

脚本优先使用 `GODOT_BIN` 指定的官方 Godot 4.8 stable，其次检查用户缓存和 PATH。缺失时从 Godot 官方 GitHub Releases 下载并校验 SHA-512，解压至 `%LOCALAPPDATA%\CSCS\Godot\4.8.stable`，无需管理员权限。默认模板位置为 `%APPDATA%\Godot\export_templates\4.8.stable`。首次自动安装需下载约 1.4 GB，后续可离线复用。桌面默认使用 Forward+，Windows 使用 Vulkan。移动端保留 Compatibility。

以下命令用于从源素材重新生成资源和手动构建，需要 Python、Pillow、Godot 4.8 stable 和对应的 Windows x64 导出模板。

```sh
python tools/build_assets.py
python tools/build_catalog.py
python tools/build_nav.py cf_dust
python tools/build_nav.py de_dust2
for map in de_inferno de_nuke zm_abyss; do python tools/build_nav.py "$map"; done
python tools/build_muzzles.py
python tools/build_catalog.py --verify
godot --headless --editor --import
godot --path .
mkdir -p build/phase10
godot --headless --export-release "Windows Desktop" build/phase10/CSCS.exe
python tools/check_windows_package.py build/phase10/CSCS.exe
python tools/publish_windows.py build/phase10/CSCS.exe
```

转换器以只读方式打开相邻原游戏目录，将结果写入本工程。地图、模型、配置和音效的来源可查 [第一阶段素材清单](assets/source_manifest.json)、[扩充素材清单](assets/catalog_sources.json) 和 [NAV 清单](assets/maps/cf_dust_routes_manifest.json)。菜单使用单独随包的 Noto Sans SC 字体。[字体许可证](assets/ui/OFL.txt)

局内物品共 106 把主副枪、10 件近战、16 件投掷物及 C4。僵尸手雷要求感染者身份。扩展型号的价格、资源复用和未确认线索见[逐件目录](第六至九阶段装备总表.csv)及[候选去重说明](第六至九阶段装备候选去重.md)。角色、武器、感染形态和辅助装备的画面见[逐项截图索引](tmp/第六至九阶段截图索引.md)。

## 验证与差距

第十阶段的五图配置、原版对照、Wine 回归和已知差异见[第十阶段实现与验收](第十阶段实现与验收.md)。

第六至九阶段的 Windows 构建散列、54 人逐角数据、商店实测、跨模式比赛和录音见[实现与验收记录](第六至九阶段实现与验收.md)。

- 第一阶段的场景和四组基准图保留在工程中。[原版核对记录](逆向分析记录.md)
- 第二阶段按同一组输入重放原版与 Godot，对比 6 组轨迹、动作和弹量。[动态测量表](tmp/phase2/动态测量对照.md)
- 第三至第五阶段的离线功能、原版实测和 Windows 验证见[实现与验收记录](第二至第五阶段实现与验收.md)及[第四阶段差距](第四阶段完成度与原版差距.md)。

在项目目录用 `godot --headless --fixed-fps 60 --script res://tests/match_test.gd` 运行菜单和回合测试，`godot --headless --fixed-fps 60 --script res://tests/nav_test.gd` 运行地图寻路测试。测量表使用的独立原版副本和 Windows 检查方法分别见 `tools/reference/`、`tools/check_windows_match.sh`。截图和实测画面都在 `tmp/` 及其分阶段子目录。

逐项截图可用 `bash tools/check_windows_match.sh catalog-gallery` 从发布版复拍。取该命令输出的运行目录名，执行 `python tools/index_gallery.py tmp/phase9/目录名`，核对原图并重建索引和分类总览。
