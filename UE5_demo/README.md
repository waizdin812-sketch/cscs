# Ridge · 松岭前哨

Windows 使用 [编译UE5.bat](../编译UE5.bat) 打包，或用 [打开UE5编辑器.bat](../打开UE5编辑器.bat) 编译编辑器模块后打开工程。见 [首次安装与试玩](Windows试玩说明.txt)。每次打包到独立的 `build\Ridge\时间戳\Windows`。两条入口调用 [BuildWindows.ps1](Tools/BuildWindows.ps1)。首次安装 UE 需登录 Epic。脚本在 Linux 上做过流程模拟，Windows 构建、画质和性能待实机验证。

UE 5.6.1 单人第一人称射击原型。使用配好 C++ 工具链的图形工作站编译 RidgeEditor，打开 [Ridge.uproject](Ridge.uproject) 和默认关卡 Ridge，点击 Play。Linux 隔离环境执行 [build.sh](Tools/build.sh)，启动游戏时使用 -vulkan -sm5。项目共享代码机仅编辑文本，构建、运行及资源操作遵循上级 AGENTS.md。

### 澜湾街区与感染警报（135）

新行动首次补充感染者在 72 个岛内分钟后，正常游玩约 3 分钟。新手引导、电话送货和普通委托都不会触发刷怪。再次登岛会保留外围幸存的感染者，继续行动会保留原有时间表和现场。休息跳时也会推进警报。

每波最多补充 8 只，常规出生点离玩家至少 180 米，感染者之间至少间隔 60 米。携带者可以在袭击地点转化居民。附近出现进入追击状态的感染者时，巡警会赶来支援。伤人被通缉时，警方优先追捕玩家。[波次、选址和街区测试记录](../tmp/任务tasks/135_街区与发丝/README.md)

跨机同步居民外观时带齐 `Content/CSCS/Lobby` 下的 `M_ResidentHair`、`T_ResidentHair0–2`、`M_ResidentLash` 和 `Content/RidgeData/Citizens` 下的模型与睫毛数据。

### 枪械与街区细节（116）

按住 W 默认跑动。M4A1 的基础上限是 584.2 厘米每秒，生存负重、疲劳、瞄准和蹲姿会影响实速。左 Ctrl 蹲下，普通枪按住右键举枪，狙击槽用右键切换两档倍率和退出。R 装填，按发装填时有弹可用左键打断。空仓且无备弹会干扣。枪口抬升、散布恢复与瞄准独立计算，伤害按命中部位、距离和穿透情况结算。

[射击规则](Source/Ridge/RidgeBallistics.h) 读取 [106 行武器数据](Source/Ridge/CombatCatalog.inl)。当前默认注册的 295 个枪械条目中有 127 个对应表中型号或同款变体，另 168 个沿用枪型参数及各自的武器配置。特殊装填动作仍以原动画事件为准。人物命中反馈使用 UE 实时网格、材质及项目已有音效。

岛内加载顺序为 Union/Map、Furniture.rdg、Streetcraft.rdg，入口牌与室内织物分别用 Addresses.png、Weave.png。车辆使用 Lanwan 下的 Saloon.bin、Tourer.bin、Van.bin。完整交付需要保留这些文件。详见 [渲染、验收和已知限制](../tmp/任务tasks/116_枪械与岛城细节/README.md)。

### 澜湾群岛生存（112）

在大厅选择角色，点击「进入海岛」或按 Enter。已有行动时显示「继续行动」。城中心、群岛、松岭公路和镇区共用一局、一个岛内时钟和同一套天气。按 M 后可查找 239 号松岭检查站、240 号镇中心、241 号急救站、242 号补给站和 243 号山谷旅馆。

**操作速查**　大厅点击「游戏设置」，局内按 Esc。游戏设置展示当前模式的快捷键。UE 编辑器内 Esc 可能由编辑器优先接收，可使用独立游戏窗口。

| 场景 | 操作 |
|---|---|
| 大厅 | Enter 进入或续玩，Tab 商城，F4 仓库。A–Z 按英文首字母查角色，左右键、PgUp、PgDn 或滚轮翻页，左拖旋转、右键复位 |
| 移动与车辆 | WASD 移动或驾驶，左 Shift 冲刺，空格跳跃或刹车，V 租车和上下车 |
| 武器 | 左键使用，R 换弹。普通枪械按住右键瞄准，狙击枪每点一次右键依次进入低倍、高倍、收镜 |
| 档案与仓库 | Tab 或 B 开关档案，滚轮或上下键选择，左键拖动物品，R 旋转，E 使用、装备或存取 |
| 交互 | E 拾取、交谈、取货或签收，F 开关门或使用松岭柜台，G 搜遗物，H 休息或倒地求助 |
| 电话与补给 | P 打开电话，1–9 和 0 对应各项服务。J 打开补给，方向键上下选择，E 购买 |
| 地图 | M 开关，数字输入楼号，退格删除，上下选择，Enter 定位。滚轮缩放或滚动列表，左键拖动平移，点击目的地导航，右键取消 |
| 结束与保存 | F2 在撤离点撤离。Esc 可继续、保存并回主界面或退出游戏。保存退出会保留当前行动，继续后仍需到撤离点结算 |

新账号从四名基础角色中选择，初始无枪、无钱，有固定的 2×2 背包。现实 150 秒对应一个岛内小时。第一次送货可先留出四格，在电话中选择第一项领取面包，前往 39 号医院附近按 E 签收。攻击居民会降低信誉并招来巡警。

存档位于 `Saved/Lanwan`，两份文件轮换写入。新版本读取旧档后写入版本 9，回退旧版前请保留旧档。跨机同步须带齐 `Source/Ridge` 和 `Content/RidgeData`，尤其是 Union、Citizens 和 Lanwan 子目录。[本次变更和验收](../tmp/任务tasks/112_单岛生活/README.md)。

### 武器与开发演示存档

下面早期记录中的演示枪位、地图切换、飞行、跳时和手动天气键仅作开发参考。正常大厅统一进入生存，日常操作以上表及游戏设置为准。


### 二战主题武器

在大厅的「武器配置」中按类别选枪。列表超过四款时，点标题旁的左右箭头翻页，也可用滚轮或方向键。手枪进图按 2，主武器按 1，莫辛狙击步枪按 4。原有 M1911 仍用 6。

- 手枪新增 C96 和 P08，霰弹枪新增 M1887。
- 冲锋枪新增 MP 40、M1928 GOLD、JADE DRUM、STEN、VOLT SIDE 和 LANCE。
- 步枪栏新增半自动 M1 GARAND、自动 STG 44 和手动的有坂三八式 TYPE 38。狙击步枪新增 MOSIN PU，右键全屏开镜。
- 机关枪新增 M1918 BAR、MG 42、M2 HEAVY 和捷克式 ZB-26。

名称用于区分游戏中的外观和动作，部分型号根据画面推断。参考片中的装饰款使用自制外观。STEN、VOLT SIDE 和 LANCE 在第一人称中用左手握侧置弹匣。持枪、拔枪、开火和换弹均有男女手版本，复用角色手模选择和大厅的暗刃托枪姿势。模型和声音在 `Content/CSCS/Heritage`，图标在 `Content/RidgeData/Lobby`，武器参数及音效时间点见 [RidgeHeritage.cpp](Source/Ridge/RidgeHeritage.cpp)。[实拍与制作记录](../tmp/任务tasks/078_二战武器/README.md)。


### 扩展武器 26 款

在大厅武器页用鼠标滚轮或左右箭头翻页。新旧 M3 分列在两个类别中。TYPE 56 SEMI 与 SKS 各自可选。以下名称与大厅卡片一致。

| 大厅分类 | 武器 | 局内键位 |
| --- | --- | --- |
| 霰弹枪 | AUTO-5、M870 | 1 |
| 冲锋枪 | M3 SMG、MP 28、SMG-45、PP-19 BIZON、PP-19-01 | 1 |
| 步枪 | KAR98K、LEE-ENFIELD、M1903、G43、SVT-40、QBZ-95、TYPE 53、TYPE 56 SEMI、QBZ-191、K416、M14、MINI-14、M7、SR-3M、SKS | 1 |
| 狙击枪 | VSS、M700 | 4 |
| 机关枪 | BREN MK I、DP-28 | 1 |

VSS 和 M700 右键全屏开镜，VSS 可连续点射。布伦使用偏置机瞄。Auto-5 和 M870 有多点散布，R 播放一段装填动画，按剩余备弹一次结算补充量。男女手模沿用角色配置。武器清单在 `Source/Ridge/RidgeHeritage.cpp`，新增资源位于 `Content/CSCS/Expansion`，菜单图标位于 `Content/RidgeData/Lobby`。


### 历史演示操作（开发参考）



| 操作 | 按键 |
|---|---|
| 默认跑步、环视、跳跃 | WASD、鼠标、空格。生存模式按 Esc 可调整视角灵敏度，1.00 对应 CSCS 默认值 |
| 切换装备 | 1 主武器、2 手枪、3 刀、4 狙击枪、5 手雷、6 M1911 |
| 蹲下 | 按住左 Ctrl，松开后有空间时站起 |
| 举枪瞄准或开镜 | 普通枪按住右键，狙击槽按右键循环低倍率、高倍率和退出 |
| 开火、挥刀、投掷 | 鼠标左键，步枪可按住连射 |
| 换弹 | R 或空仓再次扣动扳机。M3、XM1014 和支持逐发装填的步枪已有弹药时可按左键打断装填 |
| 夜视仪（已携带时） | N |
| 重新选择角色、装备和地图 | F2 |
| 松岭与林间木屋快速往返，群岛返回松岭 | F6 |
| 海岛上一个地点、下一个地点 | F7、F8 |
| 海岛飞行、落地 | F9，飞行时用鼠标指向，按 W 前进 |
| 海岛、群岛时间 | T 跳过 3 小时 |
| 三张地图切换天气并保持 | Y |
| 风力 | U 循环无风、微风、中风、强风、烈风、跟随天气 |
| 温度偏移 | K 降低 2°C，L 升高 2°C |
| 恢复自动天气并清除风力、温度偏移 | I |
| 显示或隐藏天气信息 | O |

**枪械手感（115，待实机验证）**　连发时准星扩张，停火后逐步收拢。跑动与跳跃增加散布，急停后随实际速度下降恢复精度。命中人物时显示白色叉号，爆头增加上方短横线，击杀显示红叉。墙面弹着不显示命中叉。武器参数与验证范围见 [115 记录](../tmp/任务tasks/115_枪械重构/README.md)。

**天气**　松岭公路、海岛和群岛在进入游戏时默认自动轮换，每 210 秒切换一次目标。按 Y 依次选择晴、多云、雾、毛毛雨、中雨、暴雨、雨夹雪、小雪、中雪、暴雪。云雾、雨雪和风速渐变，切换后要等几秒才会稳定。HUD 右上角显示当前实际天气、环境温度、来风方向和瞬时风速。AUTO 表示自动轮换，HOLD 表示手动保持天气，WIND LOCK 表示单独指定风力，COVER 表示上方有遮挡。温度偏移范围为 ±30°C。状态仅在本局生效。

时刻、海拔和天气共同影响环境温度。气温低于 −0.7°C 时降水全为雪，高于 2.1°C 时全为雨，中间按温度混合。风档基准为 0、2、5.5、10 和 17 米每秒，叠加阵风。风改变雨雪轨迹。露天湿滑和结霜会降低行走摩擦，停雨和回暖后逐步恢复。遮挡根据玩家头顶射线判断。没有体温、冻伤、积雪网格或弹道风偏。松岭与海岛共用昼夜和天气，群岛有独立的昼夜周期。开发用的固定机位 CoastTour 沿用原先拍摄脚本。

启动时可加 `-NoLobby -Weather=Snow -WindLevel=2` 直接在松岭试雪，或 `-Archipelago -Weather=Downpour` 在群岛试暴雨。Weather 可选 Clear、Cloudy、Fog、Drizzle、Rain、Downpour、Sleet、Flurries、Snow、Blizzard。WindLevel 可选 0 到 4。

按 6 装备 M1911，或使用 `-M1911 -BareHands` 启动。M1911 使用独立弹量、动画和声音。声音取自 Freesound 上 areniporgen 的 [Colt 1911](https://freesound.org/people/areniporgen/sounds/740897/) 和 nioczkus 的 [1911 Reload](https://freesound.org/people/nioczkus/sounds/396331/)，均为 CC0。

### 群岛街区（069）

从公路按 **F10** 进入群岛，默认出生在 THE ATRIUM 门前。F7、F8 在机位之间切换，F9 切换飞行和落地，靠近并对准门扇按 F 开关。T 跳过 3 小时，Y 切换天气。F6 返回公路。原有 F6 海岛独立保留。

**对照参考图**　从默认出生点按两次 F7 可到 89 号。也可以在启动游戏时加 `-Archipelago -CoastStart=17` 直接到 18 号广场，数字取参考编号减一。1–89 号依次对应图片，之后是原有的广场与群岛机位。按键切换沿用当前天气和时间，因此手动探访时光照可能与图册不同。部分机位位于高空，使用 F9 落地前先找到有实地的位置。

**建议路线**　18 号广场看天桥、喷泉和露台。27 号商场从中庭进入二楼。39 和 67 号俯看环形街区。54 号进入老街。9 和 47 号分别是海峡桥和山谷桥。普通住宅和办公楼的楼梯多设在中部，左侧上半层后转向右侧继续。大中庭两侧另有楼梯。上层露台、装饰电梯、机场和车辆以展示为主。

程序读取 `Content/RidgeData/Harbor*.rdg`、`/Game/Cape/M_HarborGlass` 和 `/Game/Cape/M_HarborPane`。这是按参考图扩建的开发版，部分场景共用建筑模块。反射为近似光照，尚未完成逐图写实精修。详见 [任务记录和图册](../tmp/任务tasks/069_群岛街区/README.md)。



### 历史版本（067，已由 069 替换）

从公路按 F10 或启动时加 `-Archipelago` 进入新群岛，出生在 THE ATRIUM 门前。按 F7 到广场拍摄机位。按 F8 前往下一个机位。F9 切换飞行，F6 返回公路，T 跳时，Y 切换天气。公路直接按 F6 仍进入 065 旧海岛。两个场景独立。

**步行探索**　走近入口，距离 2.35 米内对准玻璃门扇按 F 开关。门扇在转动中遇到角色会停下。楼梯在各楼层中央，左侧上半层，在转角平台向右折返，再上半层。广场中央大楼的 5 楼连通两侧建筑。Aurora 两塔在 19 楼相连，Delta 双塔的连廊在 8、12、16、20、25、28、31 楼。顶层是最高的室内楼层。屋顶绿化不属于开放楼层。

沿用 066 的不规则海岸和路网，东岛新增三个相邻地块。13 栋楼共 224 层，使用真实阶梯碰撞。室内包括大堂、休息区、办公区、会议和餐饮陈设。大部分是开放式平面。街区以外仍以道路、山地和植被为主，未完成全岛城市。旧版读取 `Content/RidgeData/Arcadia*.rdg` 与 `/Game/Cape` 材质，无须在玩家机器生成模型。旧版数据仍保留。

[群岛地形](../tmp/任务tasks/066_海岛地形与室内/README.md) · [广场实拍和通行检查](../tmp/任务tasks/067_天桥广场/README.md)


### 松岭镇（081）

松岭出生后顺着车队向前步行约 190 米进入主街，或按 F8 快速到镇口。加启动参数 `-Island -CoastStart=100` 也可直接进镇。主街中段向南经过喷泉市集可到住宅街。最后一栋南侧旅店挂有 PINE INN 招牌。

走近服务点时左下角显示英文提示。按 F 使用服务，各地点独立等待 30 秒后可再次使用。

| 地点 | 提示 | 效果 |
|---|---|---|
| 北侧药房 | FIRST AID | 恢复到 100 生命值 |
| 南侧护林站 | FIELD SUPPLY | 主武器、手枪、狙击枪和 M1911 的备用弹药补至至少四个弹匣 |
| 住宅支路东端旅店 | REST 6H | 海岛时钟向前调整 6 小时 |

咖啡馆、面包店、市集、酒馆按游戏时刻显示店员。白天有一名沿主街往返的行人，强降水时停止显示。人员为环境角色，停靠车辆不能驾驶。时间调整不模拟离线生产或交易。详见[实拍与测试](../tmp/任务tasks/081_松岭镇深化/README.md)。

### 海岛与第一人称手模

公路仍是默认出生点。按 F6 快速前往海岛林间木屋，也可以加 `-Island` 直接进入。按 F7 或 F8 会传送，有些观景点落在空中，会自动进入飞行模式。飞行时 F9 会让角色从当前位置下落。松岭和海岛是同一张地图的两个出生点。从松岭朝车队方向沿公路走约 190 米可到松岭镇，穿过主街顺弯道向南到海岛北区。背向车队走西侧山口也能进入同一片城区。松岭出生保留原哨兵，林间木屋出生仍用于自由探索。按 F8 可从松岭直接前往镇口。海岛上每 100 秒经过一个游戏小时，每 210 秒切换天气。左下角显示上一次传送的地点和时钟，天气信息在右上角。

[海岛控制器](Source/Ridge/RidgeIsland.cpp) 在 Play 时读取 `Content/RidgeData/Pine*.rdg` 和 `Pine.hulls`。松岭北部山谷接入 Cape 原有地形，追加公路、街巷和 16 栋单层建筑。可用 `-Island -CoastStart=100` 直达镇口。开发用固定坐标的动作演示保留独立布景。`Content/Cape` 提供新材质和纹理，`Content/Coast` 提供天气、海浪、声音和灰色女手等资源。旧地图数据保留在工程中，运行时不再读取。运行不依赖 Godot。

手模跟随角色。开发调试时带上 `-NoLobby`，可再加 `-BareHands`、`-GreyHands` 或 `-EmberHands` 查看裸手、灰色露指或红黑全指手套。正常游玩不提供 H 键换手。

[机位表](../tmp/任务tasks/065_原创海岛/route.tsv) 按参考图文件名排序，前 89 个机位用于对照，后 10 个用于检查车库、海滨、天气、火车站和机场。加 `-Island -CoastStart=89` 可直达车库入口。参数从 0 计数，比图册编号小 1。车库位于部分塔楼旁，绝大多数楼宇只制作了外观。车辆、客机和列车为场景模型，没有行驶和驾驶功能。按 F7、F8 传送不会自动改变时间和天气。适配手套和关卡的验证范围见[任务记录](../tmp/任务tasks/065_原创海岛/)。

步枪、半自动手枪和狙击枪分别有 30、15、5 发弹匣，切枪保留余弹。右键降低移动和转向速度，狙击镜使用 22° 视野。刀在挥动中段进行近距离判定。手雷有 3 枚，释放后独立模拟飞行与碰撞，最后一枚投出后自动切回步枪。未设置计分、补给、联网或可驾驶车辆。

### 公路特警

普通 Play 默认在出生点前方约 4.6 米的沙袋前生成一名敌对特警。玩家和特警各有 100 点生命。特警会在公路短距离巡逻，发现玩家后接近、举枪、站射、屈膝射击、起身和换弹。失去视线后会走向最后一次看到玩家的位置并搜索。每轮六发，按演示节奏每三发有一发偏离，其余命中各扣 8 点。玩家生命耗尽后重新载入地图。特警受击会中断当前动作，倒地后停止攻击并关闭碰撞。

- [Sentry.cpp](Source/Ridge/Sentry.cpp) 控制视线、移动和战斗。移动使用地面射线和前方胶囊扫掠，适合当前短巡逻路线，不能绕开复杂建筑。
- [RidgeImpact.cpp](Source/Ridge/RidgeImpact.cpp) 将特警的命中区域绑定到动画骨骼。普通命中生成飞溅，致命的定点命中可分离头、上肢或下肢，身体和脱离部分各有带厚度的断面。躯干命中和没有指定部位的范围伤害不会随机截肢。该效果使用公路特警的骨骼命名和尺寸。
- [sentry.py](Tools/sentry.py) 生成特警、装备和 30 Hz 动画。通过 Quaternius 免费版的待机、步行、慢跑、胸部受击和倒地动作采样关节轨迹，保留步枪独立的握点、装填和后坐动作。只重建特警时在已准备好近景输入、[UAL1.glb](../tmp/任务tasks/016_特警/motion_source/UAL1.glb) 和 Patrol 材质的独立工程执行 field.py --sentry，再在隔离环境运行 [import_sentry.sh](Tools/import_sentry.sh)，导入到空的 /Game/Sentry。
- [sentry_demo.sh](Tools/sentry_demo.sh) 使用 -SentryDemo 自动跟踪并开四枪，保存 345 个 1080p 帧到 Saved/Encounter。用 encode_reel.py 合成视频。-NoFrames 仅供此演示做逻辑回归。[sentry_side.sh](Tools/sentry_side.sh) 增加 -SentrySide，用固定相机观察全身动作，隐藏玩家武器和 HUD，射线仍从玩家视点发出。两者使用不同的空输出目录。[Sentry.cpp](Source/Ridge/Sentry.cpp) 每次状态切换缓存当前局部骨骼姿势，按动作类型在 75–190 毫秒内过渡。普通游戏不自动转向或开火。-NoSentry 可关闭特警。历史武器演示保持独立。见 [016 验收](../tmp/任务tasks/016_特警/)。

### CAST 全身动作库

按动作优先使用 CSCS，空手步态、日常交互等缺项由 CAST 补齐。同类旧动作保留作专属备选。新增角色或动画也沿用此规则。选择时先区分空手与持械、武器类型、移动状态和视角，再检查骨架。[迁移记录](../tmp/任务tasks/050_CSCS迁移/README.md) 说明交付状态。迁移包安装后在 `Animations/CSCS/README.md` 查看男女手型和武器调用，在 `Content/RidgeData/Actions.tsv` 查看默认选择。

[动作图鉴与动图](action.md) 保留原演示及动作名称。[动画目录](Animations/CAST/README.md) 存放四个角色各自的 FBX 和事件表。UE 中的全身动作以 AnRen 的 CAST 骨架为预览目标，普通 Play 的玩家使用第一人称武器动画，公路特警保留自己的控制器。

### CAST 角色的默认动画修复

新增角色时使用同一套 [cast_bake.py](Tools/cast_bake.py)，由 `CAST_ACTOR` 选择角色。肩部和脚踝修复不需要按角色配置开关。旧 FBX 和已经导入 UE 的资源需要重新烘焙、导入才会更新。这里的 CAST 是角色动作展示流程，普通 Play 的公路特警使用另一套资源。

- 在独立工作目录准备 `角色名.glb` 和 `scene/Ridge/Art/`。使用 [cast_source.py](Tools/cast_source.py) 生成动作样本和贴图，已有同版本 UAL 样本可复用。身体网格优先匹配 `角色名_V2`，名称不同可识别唯一绑定到该骨架的网格。工具会检查骨骼层级和关键关节，对不同骨架先做映射或重定向。每人独立输出以免覆盖同名文件。
- 默认完整时间轴使用两包 UAL 和 GaspFix。旧版 ual.json 缺少日常动作，需重新采样。GaspFix 用 [gasp_sample.py](Tools/gasp_sample.py) 加 `--cast` 生成。角色自带的旧日常动作已移出时间轴，不再读取 native.json。只生成扩展段设 `CAST_LIBRARY_ONLY=1`，生成独立动画再设 `CAST_SPLIT=1`。只看手枪站姿设 `CAST_PISTOL_ONLY=1`，只看环拍设 `CAST_ORBIT=1`，后两个入口只需角色 GLB 和手枪版 `ual.json` 就能烘焙。角色贴图需另备。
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

- [Ridge.cpp](Source/Ridge/Ridge.cpp) 实现角色、枪械状态、镜头、点伤害和 HUD。步枪按输入和弹药状态在同一动画序列中采样，换弹时长随型号和装填方式变化。
- [field.py](Tools/field.py) 生成山谷与公路周边布景。[viewmodel.py](Tools/viewmodel.py) 生成共用贴图、弹痕与合成声音。[shoulder.py](Tools/shoulder.py) 混合公路、碎石和草地，生成轮迹、裂缝及粗糙度图。[finishes.py](Tools/finishes.py) 绘制织物与车辆表面。
- [level.py](Tools/level.py) 创建材质、碰撞、日光、雾和后处理。草叶、针叶与烟柱通过世界位置偏移随时间摆动，烟柱采用交错透明面片。装甲车和破坏物为静态布景。
- [来源说明](CREDITS.md)。重建资源在独立空工作区使用 Python 3.11、bpy 4.3.0、NumPy 1.26、Pillow、zstandard、curl、Node.js 22，指定 PY 和 TMPDIR 后运行 [rebuild.sh](Tools/rebuild.sh)。将生成的 scene/Ridge 放入目标机隔离挂载中的 /opt/Ridge，引擎挂载在 /opt/UE561。依次运行 build.sh、[import.sh](Tools/import.sh)、[import_rig.sh](Tools/import_rig.sh) 和 [import_sentry.sh](Tools/import_sentry.sh)。导入器会复用同名资产，资源改动须在空 Content 中验证。
- [验收入口](Tools/check_fps.sh) 在固定步长下自动输入按键并截取 6 帧。第六帧切换到水塔附近调试机位。[任务记录](../tmp/任务tasks/010_FPS/) 包含实际启动脚本、状态和截图。旧版 capture.sh 仅供历史机位复核。

当前目标机 Vulkan SM6 缺少 VK_KHR_compute_shader_derivatives，使用 SM5、屏幕空间全局光照和反射、级联阴影与体积雾。未启用 Lumen、Nanite、虚拟阴影贴图或硬件光追。离屏运行关闭声音，不代表已试听或达到实时帧率。未验证 Windows 构建。

