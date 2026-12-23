# Ridge · 松岭前哨

Windows 使用 [编译UE5.bat](../编译UE5.bat) 打包，或用 [打开UE5编辑器.bat](../打开UE5编辑器.bat) 编译编辑器模块后打开工程。见 [首次安装与试玩](Windows试玩说明.txt)。每次打包到独立的 `build\Ridge\时间戳\Windows`。两条入口调用 [BuildWindows.ps1](Tools/BuildWindows.ps1)。首次安装 UE 需登录 Epic。脚本在 Linux 上做过流程模拟，Windows 构建、画质和性能待实机验证。

UE 5.6.1 单人第一人称射击原型。使用配好 C++ 工具链的图形工作站编译 RidgeEditor，打开 [Ridge.uproject](Ridge.uproject) 和默认关卡 Ridge，点击 Play。Linux 隔离环境执行 [build.sh](Tools/build.sh)，启动游戏时使用 -vulkan -sm5。项目共享代码机仅编辑文本，构建、运行及资源操作遵循上级 AGENTS.md。

| 操作 | 按键 |
|---|---|
| 移动、环视、跳跃 | WASD、鼠标、空格 |
| 切换装备 | 1 步枪、2 手枪、3 刀、4 狙击枪、5 手雷 |
| 举枪瞄准或开镜 | 按住鼠标右键 |
| 开火、挥刀、投掷 | 鼠标左键，步枪可按住连射 |
| 换弹 | R 或空仓再次扣动扳机 |

步枪、半自动手枪和狙击枪分别有 30、15、5 发弹匣，切枪保留余弹。右键降低移动和转向速度，狙击镜使用 22° 视野。刀在挥动中段进行近距离判定。手雷有 3 枚，释放后独立模拟飞行与碰撞，最后一枚投出后自动切回步枪。未设置计分、补给、联网或可驾驶车辆。

### 公路特警

普通 Play 默认在出生点前方约 4.6 米的沙袋前生成一名敌对特警。玩家和特警各有 100 点生命。特警会在公路短距离巡逻，发现玩家后接近、举枪、站射、屈膝射击、起身和换弹。失去视线后会走向最后一次看到玩家的位置并搜索。每轮六发，按演示节奏每三发有一发偏离，其余命中各扣 8 点。玩家生命耗尽后重新载入地图。特警受击会中断当前动作，倒地后停止攻击并关闭碰撞。

- [Sentry.cpp](Source/Ridge/Sentry.cpp) 控制视线、移动和战斗。移动使用地面射线和前方胶囊扫掠，适合当前短巡逻路线，不能绕开复杂建筑。伤害按胶囊判定，未细分头部和四肢。
- [sentry.py](Tools/sentry.py) 生成特警、装备和 30 Hz 动画。通过 Quaternius 免费版的待机、步行、慢跑、胸部受击和倒地动作采样关节轨迹，保留步枪独立的握点、装填和后坐动作。只重建特警时在已准备好近景输入、[UAL1.glb](../tmp/任务tasks/016_特警/motion_source/UAL1.glb) 和 Patrol 材质的独立工程执行 field.py --sentry，再在隔离环境运行 [import_sentry.sh](Tools/import_sentry.sh)，导入到空的 /Game/Sentry。
- [sentry_demo.sh](Tools/sentry_demo.sh) 使用 -SentryDemo 自动跟踪并开四枪，保存 345 个 1080p 帧到 Saved/Encounter。用 encode_reel.py 合成视频。-NoFrames 仅供此演示做逻辑回归。[sentry_side.sh](Tools/sentry_side.sh) 增加 -SentrySide，用固定相机观察全身动作，隐藏玩家武器和 HUD，射线仍从玩家视点发出。两者使用不同的空输出目录。[Sentry.cpp](Source/Ridge/Sentry.cpp) 每次状态切换缓存当前局部骨骼姿势，按动作类型在 75–190 毫秒内过渡。普通游戏不自动转向或开火。-NoSentry 可关闭特警。历史武器演示保持独立。见 [016 验收](../tmp/任务tasks/016_特警/)。

### CAST 角色的默认动画修复

新增角色时使用同一套 [cast_bake.py](Tools/cast_bake.py)，由 `CAST_ACTOR` 选择角色。肩部和脚踝修复不需要按角色配置开关。旧 FBX 和已经导入 UE 的资源需要重新烘焙、导入才会更新。这里的 CAST 是角色动作展示流程，普通 Play 的公路特警使用另一套资源。

- 在独立工作目录准备 `角色名.glb` 和 `scene/Ridge/Art/`。使用 [cast_source.py](Tools/cast_source.py) 生成动作样本和贴图，已有同版本 UAL 样本可复用。身体网格优先匹配 `角色名_V2`，名称不同可识别唯一绑定到该骨架的网格。工具会检查骨骼层级和关键关节，对不同骨架先做映射或重定向。每人独立输出以免覆盖同名文件。
- 默认完整时间轴使用原有 UAL、GaspFix、原生动作样本和步枪模型。只看手枪站姿设 `CAST_PISTOL_ONLY=1`，只看环拍设 `CAST_ORBIT=1`，这两个入口只需角色 GLB 和 `ual.json` 就能烘焙。直接从本目录的 Tools 运行，无需裁剪脚本或修改帧号。角色贴图需另备。
- 所有手枪动作先按手腕目标驱动锁骨，再求解双臂。动作混合后，[cast_plant.py](Tools/cast_plant.py) 依据每个角色的腿长和鞋底解算 UAL 手枪待机、下瞄、平瞄、上瞄、射击、换弹共六种固定站姿。它们共用双脚落点，每帧单独求解膝盖。[环拍](Tools/cast_orbit.py) 直接取这套动作中的平瞄。转身、跑跳等动作保留原有脚步。增加新动作时核对支撑脚和移动轨迹，避免把移动动作归入固定站姿。
- 在同一工作目录用 Blender Python 运行 [cast_check.py](Tools/cast_check.py) 重新导入 FBX。逐帧检查静止段的脚踝、脚尖和右腕至手枪挂点的距离，平瞄时检查锁骨转角、鞋尖方向、后跟和前掌距拟合地面的高度。配套使用 `Art/route.csv` 中的角色根高度。测量针对当前 Ridge 固定方向路段，切换场地需重新采样。见 [四角色验收](../tmp/任务tasks/041_全角色动画/README.md)。

### 录制

[AnRen 平瞄环拍](../tmp/任务tasks/040_接地投影/README.md) 使用独立的 Ridge 角色和光照副本。启用 `CAST_ORBIT=1` 时，将 [cast_plant.py](Tools/cast_plant.py) 与 [cast_orbit.py](Tools/cast_orbit.py) 一起放在烘焙工具目录。可在独立工程的 `Art/height.csv` 提供游戏内射线采样，每行依次为世界坐标 X、Y、Z（厘米）和命中对象名，无表头。缺少采样时按 Ridge 路面两侧边缘插值估算。此功能用于当前路面的固定站姿。切换场地后需重新采样。环拍日照设置见 [light.py](../tmp/任务tasks/040_接地投影/light.py)，它会保存地图，只在独立副本执行。

截图可使用 [weapon_shots.sh](Tools/weapon_shots.sh) 通过普通按键操作和 UE 的 Shot 命令检查五种武器。截图保存在 Saved/Screenshots 下。该脚本、check_fps.sh 和 reel.sh 读取 RIDGE_ADAPTER 指定 Vulkan 适配器序号，默认 0。当前 ue561_h20_01 的离屏测试用 RIDGE_ADAPTER=1。提交前同时核对该序号与获准 GPU 的 UUID，CUDA_VISIBLE_DEVICES 不能代替 Vulkan 的选卡参数。

在隔离运行环境用 [reel.sh](Tools/reel.sh) 加载关卡。仅当传入 -RidgeReel 时，角色执行预设演示并在 Saved/Reel 写出 696 帧 BGRA。前 144 个模拟帧预热。正常 Play 不触发录制。每次录制使用独立输出目录，约需 6 GB。用 [encode_reel.py](Tools/encode_reel.py) 传入 FFmpeg、工程、运行日志、视频目录四个路径。离屏录制关闭音频设备，按游戏输出的 CUE 时间戳混合相同 WAV 资源。录制和编码均在目标机完成。

额外武器、特效卡片和音效由 [arsenal.py](Tools/arsenal.py) 生成。特效包括枪口闪光和局部照明、命中碎屑、火球、冲击环与上升的烟尘。素材和演示见 [013](../tmp/任务tasks/013_武器/)。

## 工程

步枪使用 [Patrol](Content/Patrol/) 中的骨骼网格、骨架和动画序列。双手、前臂、十指和可动枪件共 41 根骨骼。原有 Carbine 和 Support 保留为资源缺失时的回退。其他四个武器槽沿用之前的静态方案。[014 记录](../tmp/任务tasks/014_近景/) 保存上一版同机位实拍。

[patrol_rig.py](Tools/patrol_rig.py) 对双手分配权重，生成 60 Hz 动画。第 0–120 帧为呼吸，124–136 为射击，140–260 为换弹，264–288 为举枪。左手在抽出和插入期间跟随弹匣，出画后复用该弹匣。只重建骨骼时在独立工作区准备 fetch_close.py 的产物、已有 Field 资源和编译好的模块，运行 field.py --rig，再用 [import_rig.sh](Tools/import_rig.sh) 导入到空的 /Game/Patrol。材质副本单独开启骨骼网格支持。

[patrol_demo.sh](Tools/patrol_demo.sh) 通过 -PatrolDemo 演示腰射、举枪、点射、换弹和复瞄。Saved/Patrol 输出 216 帧，使用同一 encode_reel.py 编码。见 [015 记录](../tmp/任务tasks/015_骨骼/)。

[fetch_close.py](Tools/fetch_close.py) 下载并核对模型、贴图和转码器，调用 [decode_close.cjs](Tools/decode_close.cjs) 解开网格与贴图。重建时由 rebuild.sh 调用。只重做第一人称网格时，在独立工作目录调用 fetch_close.py 和 field.py --close。使用独立工程副本和空的 Art 目录，移出同名网格及近景专用材质贴图再运行 import.sh。导入器读到 close 标记时保留旧地图。

[closeup.py](Tools/closeup.py) 生成步枪、持枪双手、袖口与圆筒式瞄具。标牌依赖 /usr/share/fonts/dejavu/DejaVuSans-Bold.ttf。相机局部 X 轴对准瞄准线。手套、枪身分别使用织物、金属的法线与粗糙度贴图。[carrier.py](Tools/carrier.py) 制作装甲车尾门、备胎、捆扎件和灯组。灯光、曝光及分段调色参数在 [level.py](Tools/level.py) 末尾。对比机位记录见 [012](../tmp/任务tasks/012_精修/)。

- [Ridge.cpp](Source/Ridge/Ridge.cpp) 实现角色、枪械状态、镜头、点伤害和 HUD。步枪按输入和弹药状态在同一动画序列中采样，换弹持续两秒。
- [field.py](Tools/field.py) 生成山谷与公路周边布景。[viewmodel.py](Tools/viewmodel.py) 生成共用贴图、弹痕与合成声音。[shoulder.py](Tools/shoulder.py) 混合公路、碎石和草地，生成轮迹、裂缝及粗糙度图。[finishes.py](Tools/finishes.py) 绘制织物与车辆表面。
- [level.py](Tools/level.py) 创建材质、碰撞、日光、雾和后处理。草叶、针叶与烟柱通过世界位置偏移随时间摆动，烟柱采用交错透明面片。装甲车和破坏物为静态布景。
- [来源说明](CREDITS.md)。重建资源在独立空工作区使用 Python 3.11、bpy 4.3.0、NumPy 1.26、Pillow、zstandard、curl、Node.js 22，指定 PY 和 TMPDIR 后运行 [rebuild.sh](Tools/rebuild.sh)。将生成的 scene/Ridge 放入目标机隔离挂载中的 /opt/Ridge，引擎挂载在 /opt/UE561。依次运行 build.sh、[import.sh](Tools/import.sh)、[import_rig.sh](Tools/import_rig.sh) 和 [import_sentry.sh](Tools/import_sentry.sh)。导入器会复用同名资产，资源改动须在空 Content 中验证。
- [验收入口](Tools/check_fps.sh) 在固定步长下自动输入按键并截取 6 帧。第六帧切换到水塔附近调试机位。[任务记录](../tmp/任务tasks/010_FPS/) 包含实际启动脚本、状态和截图。旧版 capture.sh 仅供历史机位复核。

当前目标机 Vulkan SM6 缺少 VK_KHR_compute_shader_derivatives，使用 SM5、屏幕空间全局光照和反射、级联阴影与体积雾。未启用 Lumen、Nanite、虚拟阴影贴图或硬件光追。离屏运行关闭声音，不代表已试听或达到实时帧率。未验证 Windows 构建。

