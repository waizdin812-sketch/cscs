# 雨后修理厂 · 固定机位

用 Godot 4.4.1 导入同目录的 `project.godot`，等待首次导入结束，按 F5。主场景为 `res://scenes/garage_lookdev.tscn`，使用 Compatibility 渲染器，1440 × 810。场景没有运行脚本。室外墙体的两个收边面仅用于预览遮挡，卷帘门和完整门框留待确认画面后再做。

## 模型和纹理

所有第三方场景素材均为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，Poly Haven 的授权见[素材许可](https://polyhaven.com/license)。以下路径相对于 `res://assets/`。

| 用途 | 文件 | 来源及作者 |
|---|---|---|
| 木架吊链提灯 | `Lantern.glb` | [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Lantern) · Microsoft / sbtron，原许可说明保存在 [Lantern.md](assets/Lantern.md) |
| 旧钢制工作桌 | `metal_office_desk/metal_office_desk_2k.gltf` | [Metal Office Desk](https://polyhaven.com/a/metal_office_desk) · Ulan Cabanilla |
| 桌边台钳 | `bench_vice_01/bench_vice_01_2k.gltf` | [Bench Vice 01](https://polyhaven.com/a/bench_vice_01) · Antanas Kep、Yann Kervran |
| 工业吊灯 | `hanging_industrial_lamp/hanging_industrial_lamp_2k.gltf` | [Hanging Industrial Lamp](https://polyhaven.com/a/hanging_industrial_lamp) · Kuutti Siitonen |
| 旧混凝土墙 | `concrete_wall_008/` | [Concrete Wall 008](https://polyhaven.com/a/concrete_wall_008) · Dario Barresi、Charlotte Baglioni |
| 磨损混凝土地坪 | `worn_concrete_floor/` | [Worn Concrete Floor](https://polyhaven.com/a/worn_concrete_floor) · Dimitrios Savva |

提灯由 [glTF-Binary/Lantern.glb](https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/Lantern/glTF-Binary/Lantern.glb) 完整实例化，缩放至约 56 厘米高。自带发光贴图，没有附加光源。工作台使用原尺寸两米宽的旧金属抽屉桌，加装台钳，桌面离地 78.75 厘米。吊灯按原尺寸的 76% 放置，调整了 glTF 内的发光颜色与强度，灯罩在场景中使用暖色磨砂玻璃材质，沿用原模型的玻璃法线。唯一室内光源位于灯罩下方。室外用冷色补光模拟阴天天光。

墙面每 2.71 米重复，地坪每 2 米重复。两组均使用 2K 底色、OpenGL 法线及粗糙度贴图。`scenes/sill.gdshader` 根据距入口的距离及地面纹理改变湿度、反射粗糙度和法线强度。相机到入口平面的垂直距离为 3 米。

## 文件明细

下列清单包含 glTF 引用的几何缓冲区和贴图。Lantern_0 至 Lantern_3 为 Godot 从原 GLB 提取的贴图。

- `assets/Lantern.glb`
- `assets/Lantern_0.png`
- `assets/Lantern_1.png`
- `assets/Lantern_2.png`
- `assets/Lantern_3.png`
- `assets/bench_vice_01/bench_vice_01.bin`
- `assets/bench_vice_01/bench_vice_01_2k.gltf`
- `assets/bench_vice_01/textures/bench_vice_01_arm_2k.jpg`
- `assets/bench_vice_01/textures/bench_vice_01_diff_2k.jpg`
- `assets/bench_vice_01/textures/bench_vice_01_nor_gl_2k.jpg`
- `assets/concrete_wall_008/concrete_wall_008_diff_2k.jpg`
- `assets/concrete_wall_008/concrete_wall_008_nor_gl_2k.jpg`
- `assets/concrete_wall_008/concrete_wall_008_rough_2k.jpg`
- `assets/hanging_industrial_lamp/hanging_industrial_lamp.bin`
- `assets/hanging_industrial_lamp/hanging_industrial_lamp_2k.gltf`
- `assets/hanging_industrial_lamp/textures/hanging_industrial_lamp_arm_2k.jpg`
- `assets/hanging_industrial_lamp/textures/hanging_industrial_lamp_diff_2k.jpg`
- `assets/hanging_industrial_lamp/textures/hanging_industrial_lamp_emissive_2k.jpg`
- `assets/hanging_industrial_lamp/textures/hanging_industrial_lamp_glass_nor_gl_2k.jpg`
- `assets/hanging_industrial_lamp/textures/hanging_industrial_lamp_nor_gl_2k.jpg`
- `assets/metal_office_desk/metal_office_desk.bin`
- `assets/metal_office_desk/metal_office_desk_2k.gltf`
- `assets/metal_office_desk/textures/metal_office_desk_arm_2k.jpg`
- `assets/metal_office_desk/textures/metal_office_desk_diff_2k.jpg`
- `assets/metal_office_desk/textures/metal_office_desk_nor_gl_2k.jpg`
- `assets/worn_concrete_floor/worn_concrete_floor_diff_2k.jpg`
- `assets/worn_concrete_floor/worn_concrete_floor_nor_gl_2k.jpg`
- `assets/worn_concrete_floor/worn_concrete_floor_rough_2k.jpg`
