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
