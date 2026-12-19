# 松林摄影小屋

在 Godot 4.4.1 导入同目录的 `project.godot`，首次等待导入纹理后按 F5。本页对应原场景 `res://scenes/pine_house.tscn`，选中后按 F6 对照。当前 F5 启动[雨后版本](RAIN.md)。使用 WASD 行走，鼠标转向，Esc 释放鼠标，单击重新捕获。沿门廊进入，左侧是起居和餐厨，右侧为独立卧室。可在院内绕屋行走。院外松林是全景环境，远山不可抵达。

主屋室内轮廓 9.6 × 6.5 米，门口高出林地约 13 厘米。门洞保持敞开。完整仓库中的原修理厂可在 `res://scenes/garage_lookdev.tscn` 单独按 F6 运行，原素材见 [ASSETS.md](ASSETS.md)。

## 工程结构

- `architecture/` 保存本屋墙体、门窗洞口、勒脚、木构架、屋面、窗玻璃及场地的静态 OBJ。单位为米。碰撞与画面网格分开。
- `scenes/cabin.gdshader` 使用实测尺度 UV、底色、OpenGL 法线、粗糙度。门廊边沿表现潮湿，房间内使用干燥木地板。墙角和部分家具下的柔和遮蔽按固定位置设置，改动布局时需同步调整。
- `scenes/walk.gd` 只处理行走、视角及跨越低台阶。
- `show/morning/` 为 Godot 兼容渲染器实拍。软件渲染只用于本机出图，工程不依赖本机辅助工具。

## [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets)

以下模型以原 GLB 实例化，红椅在场景中覆盖织物材质，贴图由原物件提取，具体版权说明随模型保留在相邻 README 中。模型采用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。古董相机上的 UX3D 标记另有[使用说明](house/AntiqueCamera/LicenseRef-LegalMark-UX3D.txt)，没有另行提取或使用该标记。
- [house/AntiqueCamera/AntiqueCamera.glb](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/AntiqueCamera) · UX3D
- [house/SheenChair/SheenChair.glb](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/SheenChair) · Wayfair, LLC
- [house/BoomBox/BoomBox.glb](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/BoomBox) · Public
- [house/Avocado/Avocado.glb](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Avocado) · Public

## [Poly Haven，CC0](https://polyhaven.com/license)

模型目录保留 glTF、二进制网格和引用的贴图。建筑贴图目录含 2K 的 diff、nor_gl 和 rough 三张 JPG。

| 路径 | 作者 | 重复周期或类别 |
|---|---|---|
| [house/GothicBed_01](https://polyhaven.com/a/GothicBed_01) | Kirill Sannikov | 1K glTF 模型 |
| [house/alarm_clock_01](https://polyhaven.com/a/alarm_clock_01) | Yann Kervran、James Ray Cock | 1K glTF 模型 |
| [house/dark_wood](https://polyhaven.com/a/dark_wood) | Dario Barresi、Dimitrios Savva、Rico Cilliers | 2.00 米 |
| [house/dining_chair_02](https://polyhaven.com/a/dining_chair_02) | James Ray Cock | 1K glTF 模型 |
| [house/dining_table](https://polyhaven.com/a/dining_table) | Aron Łyczek | 1K glTF 模型 |
| [house/drawer_cabinet](https://polyhaven.com/a/drawer_cabinet) | Ulan Cabanilla | 1K glTF 模型 |
| [house/electric_stove](https://polyhaven.com/a/electric_stove) | Kuutti Siitonen | 1K glTF 模型 |
| [house/fern_02](https://polyhaven.com/a/fern_02) | Rob Tuytel、Rico Cilliers | 1K glTF 模型 |
| [house/forest_ground_05](https://polyhaven.com/a/forest_ground_05) | Charlotte Baglioni | 2.00 米 |
| [house/forest_ground_06](https://polyhaven.com/a/forest_ground_06) | Charlotte Baglioni | 2.11 米 |
| [house/forest_leaves_02](https://polyhaven.com/a/forest_leaves_02) | Rob Tuytel | 3.00 米 |
| [house/hanging_picture_frame_02](https://polyhaven.com/a/hanging_picture_frame_02) | James Ray Cock | 1K glTF 模型 |
| [house/herringbone_parquet](https://polyhaven.com/a/herringbone_parquet) | Jenelle van Heerden、Sergej Majboroda | 3.40 米 |
| [house/industrial_wall_lamp](https://polyhaven.com/a/industrial_wall_lamp) | Kuutti Siitonen | 1K glTF 模型 |
| [house/misty_pines_4k.hdr](https://polyhaven.com/a/misty_pines) | Greg Zaal | 4K HDR 全景 |
| [house/misty_pines_4k.hdr.import](https://polyhaven.com/a/misty_pines) | Greg Zaal | 4K HDR 全景 |
| [house/modern_ceiling_lamp_01](https://polyhaven.com/a/modern_ceiling_lamp_01) | James Ray Cock | 1K glTF 模型 |
| [house/modern_coffee_table_01](https://polyhaven.com/a/modern_coffee_table_01) | Amin | 1K glTF 模型 |
| [house/modern_wooden_cabinet](https://polyhaven.com/a/modern_wooden_cabinet) | Patrik Pangerl | 1K glTF 模型 |
| [house/pine_bark](https://polyhaven.com/a/pine_bark) | Dimitrios Savva | 2.00 米 |
| [house/pine_roots](https://polyhaven.com/a/pine_roots) | Rob Tuytel | 1K glTF 模型 |
| [house/pine_sapling_small](https://polyhaven.com/a/pine_sapling_small) | Rob Tuytel、Rico Cilliers | 1K glTF 模型 |
| [house/pot_enamel_01](https://polyhaven.com/a/pot_enamel_01) | Kuutti Siitonen | 1K glTF 模型 |
| [house/potted_plant_01](https://polyhaven.com/a/potted_plant_01) | Rico Cilliers | 1K glTF 模型 |
| [house/potted_plant_04](https://polyhaven.com/a/potted_plant_04) | James Ray Cock | 1K glTF 模型 |
| [house/rock_07](https://polyhaven.com/a/rock_07) | Jenelle van Heerden | 1K glTF 模型 |
| [house/roof_slates_02](https://polyhaven.com/a/roof_slates_02) | Rob Tuytel | 3.00 米 |
| [house/shrub_01](https://polyhaven.com/a/shrub_01) | Rico Cilliers | 1K glTF 模型 |
| [house/side_table_01](https://polyhaven.com/a/side_table_01) | James Ray Cock | 1K glTF 模型 |
| [house/sofa_02](https://polyhaven.com/a/sofa_02) | Kirill Sannikov | 1K glTF 模型 |
| [house/stone_01](https://polyhaven.com/a/stone_01) | Dario Barresi、Rico Cilliers | 1K glTF 模型 |
| [house/tea_set_01](https://polyhaven.com/a/tea_set_01) | James Ray Cock、Rico Cilliers、Jurita Burger | 1K glTF 模型 |
| [house/throw_pillows_01](https://polyhaven.com/a/throw_pillows_01) | Serhii Khromov | 1K glTF 模型 |
| [house/vintage_electric_kettle](https://polyhaven.com/a/vintage_electric_kettle) | SV Garip | 1K glTF 模型 |
| [house/weathered_plank_siding](https://polyhaven.com/a/weathered_plank_siding) | Dimitrios Savva | 1.57 米 |
| [house/weathered_planks](https://polyhaven.com/a/weathered_planks) | Dario Barresi、Dimitrios Savva | 2.00 米 |
| [house/weed_plant_02](https://polyhaven.com/a/weed_plant_02) | Rob Tuytel、Rico Cilliers | 1K glTF 模型 |
| [house/white_plaster_02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | 1.00 米 |
| [house/wooden_stool_01](https://polyhaven.com/a/wooden_stool_01) | Kuutti Siitonen | 1K glTF 模型 |
| [house/pine_sprays](https://polyhaven.com/a/pine_tree_01) | Rob Tuytel、Rico Cilliers | 仅采用针叶的颜色、遮罩、法线与粗糙度，树形和枝干网格为本项目制作 |
| [assets/concrete_wall_008](https://polyhaven.com/a/concrete_wall_008) | Dario Barresi、Charlotte Baglioni | 支墩 |

蕨、幼松、露根和林下草从原 glTF 拆出单株，复用网格和贴图。壁灯降低发光强度。相框两张图片为本项目早期 Godot 实拍。表内纹理尺寸为素材覆盖范围，实际铺设见场景和各着色器。

## 清晨实拍

[原机位](show/morning/porch.png) · [平台边缘](show/morning/edge.png) · [斜看窗户](show/morning/window.png)

以 1.73 米角色和 1.595 米视高核对尺度。门洞 1.29 × 2.39 米，左窗台高 0.62 米，柱宽 17 厘米，露台板宽 197 毫米，板间留 5 毫米，红椅座面约 34–36 厘米，木凳高约 44 厘米，茶几高 39 厘米，餐桌高约 75 厘米。屋面为分排石板瓦，带金属收边。地形与碰撞来自同一网格，三种林地贴图在 duff.gdshader 中按路径、滴水线和地势混合。

太阳与树冠共享动态阴影，环境光和局部灯分开控制。窗户按视角采样林地 HDR 全景，不反射实时移动的近物。近中景树木为可横移观察的网格，最远树林为全景。固定家具接触暗部不会随家具移动。

首次在编辑器导入项目后，可在项目根目录运行 `godot --path . --script tools/capture_morning.gd` 重新拍摄，覆盖上述三张 PNG。需要可渲染的图形设备或软件 OpenGL。原机位保持在 (6.55, 2.018, 10.59)，看向 (0, 1.69, 0.65)，垂直视角 56°。截图未在引擎外调色或合成。
