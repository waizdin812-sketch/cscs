# XXXX · 海岛漫游

在 CSCS 默认本地大厅点击「XXXX · 海岛漫游」。此模式加载 Tidefall 群岛的运行时地图，范围为 4096 × 4096 米（含海域）。地图保留原有分区加载、碰撞和漫游控制，不接入战斗规则。楼层按建筑层数和玩家所在高度加载。

WASD 移动，Shift 加速，空格跳跃，V 切换视角。靠近门按 F 开关门，远离门按 F 切换飞行，E 上升，Q 下降。M 查看全岛，Tab 打开地点目录。Esc 先关闭目录，在漫游时按 Esc 返回大厅。

数字键 0 至 9 依次前往木屋、港湾街道、商场、博物馆、庄园、酒店、影院、警局、榕河镇和酒吧。F1 中性光，F2 晨光，F4 午后，F5 傍晚。

Godot 4.8 Forward+ 使用 CSCS 的环境特效。俯瞰高度超过地面 360 米时关闭体积雾和实时日光阴影。导出时需保留 world 下的 bin 和 json 文件。

## 素材来源

车辆使用 [Tevy](https://tevy.dev/models.json) 的 CC0 模型，已合并进地图数据，见 urban/traffic/licences.json。以下为原地图的素材记录。
* 木屋和林地随附原始 [建筑](credits/HOUSE.md)、[雨林材质](credits/RAIN.md)、[起居区](credits/LIVING.md) 记录。历史说明中路径及启动步骤属于旧项目。
* [Poly Haven CC0](https://polyhaven.com/license) 资源按同名资产 ID 存放。urban 中 brick_wall_04、concrete_wall_007、pavement_02、asphalt_02、sandy_gravel、coast_sand_01、rock_face_03 使用 2K 贴图。天空为 [Kloofendal](https://polyhaven.com/a/kloofendal_48d_partly_cloudy)，另有 street_lamp_01、outdoor_table_chair_set_01、bar_chair_round_01。
* [CarConcept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept)，Darmstadt Graphics Group GmbH，Eric Chadwick，2024，场景中调整车漆。[CesiumMan](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CesiumMan)，Cesium，2017，调整比例与材质作为行走测试角色。两者采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，商标等限制详见 urban/CarConcept.json 和 actor/CesiumMan.json。

### 建筑室内

门洞数据见 `world/openings.json`，按 `world.json` 的地块编号减一索引，每项是入口净宽和一楼卧室隔墙的局部 Z 坐标（0 代表没有隔墙）。建筑的层高、朝向、外墙和一楼原有家具沿用原地图。楼梯、门、楼板及家具随玩家位置加载，房门开关状态持续到离开海岛。

本轮使用 Island/reference 的 12 张参考图。下表用文件名前八位定位原图，图片本身不参与运行或导出。

| 场景 | 图片前缀 | 对应细节 |
| --- | --- | --- |
| 住宅与木屋 | 118b8679、6bbc2cdd、941acdb8 | 木门框、护墙板、横梁、车花栏杆、带地毯的会客角 |
| 咖啡馆与街铺 | 533aee82、c16c1782、fe18b802 | 砖墙、细黑铁栏杆、餐椅、吊灯、绿植 |
| 办公与公共建筑 | 3ab7dd94、ce519a0a、ca8388e5 | 玻璃门和护栏、开放踏步、黑钢梯梁、办公桌组 |
| 酒店与礼堂 | 2e19dbdc、b3b453d7、b4b6798c | 黄铜拉手、拱形窗格、石阶、地毯、装饰立柱 |

`tests/island_interiors.gd` 用原地图碰撞数据和漫游角色检查十座建筑的开门、上下楼、室内通行和高层加载。可用 Godot 4.8 运行 `godot --headless --fixed-fps 60 --script tests/island_interiors.gd`。

### 任务 003 · 建筑室内配置

`world/interior_plans.json` 使用地块编号作为键，值依次为用途、入口门型编号和布局变体。选取 159 栋，优先选择宽度至少 14 米、进深至少 10 米、入口到隔墙距离足够的建筑。未选中地块保留原有门和布局。配置属于运行时资源，Windows 导出依赖 `island/world/*.json`。

| 用途 | 栋数 | 参考图前缀 | 设计要点 |
| --- | ---: | --- | --- |
| hearth | 32 | 6bbc2cdd、941acdb8 | 壁炉对向沙发、茶桌、地毯和阅读位 |
| coffee | 15 | 533aee82、c16c1782、fe18b802 | 高脚凳、背柜、瓶架、独立餐桌和暖色灯 |
| retail | 32 | 48f30b50、5dd10b15、ca8388e5 | 货柜、展台、顾客动线，大型商场中庭回廊 |
| studio | 31 | ce519a0a、3ab7dd94 | 双屏工位、资料柜、会客区和玻璃栏杆 |
| concierge | 11 | b3b453d7、2e19dbdc、b4b6798c | 前台、金属饰条、等候座位和酒店中庭吊灯 |
| gallery | 18 | dd95f4e3、941acdb8 | 玻璃展柜、书架和阅览座位 |
| service | 20 | 06a20df3、eadd59d4 | 玻璃服务窗、等候区与通行带 |

参考图用于空间组织和构件设计。原图不随游戏导出。每栋按尺寸安排可容纳的组合，小开间优先放置主功能区。楼梯东侧、入口和半层平台预留通行空间。首层陈设进入距离为 12 米，卸载距离为 16 米。大型挑空位于首层与二层之间，楼板碰撞和四边护栏随二层加载。

门型编号使用 00–35。00–05 为木框镶板，06–11 为斜撑板门，12–17 为带上亮的咖啡馆玻璃门，18–23 为横档店门，24–29 为带观察窗的办公门，30–35 为黄铜扇形窗门。门扇按洞宽分单扇和双扇，店门和大于 2.85 米的宽门平移，其余选中入口向室内平开。按 F 操作，原门洞碰撞和跨楼层状态保存机制继续生效。

开发验证在目标机 CPU 队列使用 Godot 4.8，分别以 `--headless --fixed-fps 60 --script res://tests/island_fitout.gd` 和 `--headless --fixed-fps 60 --script res://tests/island_interiors.gd` 运行。前者检查配置地块、门型、家具、楼梯预留区和挑空，后者用角色实际行走。环境变量 `ISLAND_REPORT` 可指定首层布局记录输出路径。

## 游戏内实景复核

[004 机位、参考图及渲染设置](../tmp/任务tasks/004_2026-12-19_23-02_Island实景重制/README.md)记录了目标机的软件渲染条件。[实景对照页](../tmp/任务tasks/004_2026-12-19_23-02_Island实景重制/验收/实景对照.html)可离线查看。检查 72 号楼的楼梯和门扇时留意梯段底面、扶手和门套。检查 1807 号酒店和 1693 号商场时从上下层确认中庭视线，避免旧外壳网格再次封住楼板洞口。

## 电梯与楼层验收

159 栋名单沿用 `world/interior_plans.json`。多层建筑在中央走廊尽头设置电梯，入口朝向建筑正门。进入轿厢后用 ↑ / ↓ 选层，Home 到首层，End 到顶层，F 确认。关门后锁定角色，按楼层推进指示，到站切换至对应轿厢，加载附近楼层再开门。轿厢按站点实现，井道内不做连续物理运动。原有 F 开关门、飞行操作在轿厢外继续生效。单层建筑的短梯和升降平台共用室内高台，靠近平台按 F 呼叫，走到平台中央按 F 升降。

高层的分隔间距、房间用途和深套间家具组合按地块、楼层、左右翼共同计算。楼梯和电梯位置上下对齐。原地图层数保持不变。重复检查按同栋的房间用途、位置和方向进行，不使用门牌、层号或配色充当布局差异。

目标机运行 `tests/island_floors.gd` 时设置 `FLOOR_LOG` 到任务目录内的 JSONL 路径。运行 `tests/island_routes.gd` 时设置 `ROUTE_LOG`，可用 `ROUTE_IDS` 传入逗号分隔的建筑编号。两项均用 Godot 4.8 和 `--headless --fixed-fps 60`。[005 验收目录](../tmp/任务tasks/005_Island逐层验收/)保存脚本、结果和图片。
