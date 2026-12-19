# 雨后松林

Godot 4.4.1，使用兼容渲染器。在 Godot 中导入同目录的 `project.godot`。按 F5，或打开 [雨后场景](scenes/pine_rain.tscn) 按 F6，WASD 行走、鼠标转向、Esc 释放。原版 [pine_house.tscn](scenes/pine_house.tscn) 单独保留。运行时不需要 Python 和下载服务。

## 同机位对照

- [原图](show/morning/porch.png) 和 [雨后](show/rain/porch.png) 使用相同的 1440 × 810 画幅、相机 (6.55, 2.018, 10.59)、目标 (0, 1.69, 0.65)、垂直视角 56° 和曝光 1.04。
- [近景](show/rain/knee.png) 在平台前方。[横移短片](show/rain/slide.mp4) 固定朝向，以便对照前后遮挡。截图工具直接读取运行中的游戏视口。
- 编辑器导入后在工程根目录执行 `godot --path . --script tools/capture_rain.gd` 复拍两张。命令末尾加 `-- slide` 生成横移帧，保存到 `show/drafts/slide`。需要图形渲染驱动。

## 网格与材质

- 屋顶保留原下层与檐板，在上方增加 [分缝石板瓦](rain/courses.obj)。两坡各 18 排、门廊 10 排，瓦片宽约 29 cm，错半幅，出露进深约 22 cm。表面使用原屋瓦贴图的局部采样，粗糙度依瓦片、表面纹理和积水区域变化。非金属。零星苔色取自已有的 forest_leaves_02。
- 分区 MultiMesh 保存在场景的 Windrows 节点中。地表采样与地形三角面相同，落叶根据离树根、台沿、踩踏线的距离成堆铺设。叶脉、卷曲、叶梗和翘边是实体网格，重用六种叶形。枯枝、树皮和瓦缝间的叶片也参与深度与投影。停留在地表的小散物不阻挡玩家。
- 使用一个方向光、远景 HDR 林地和深度雾。局部光来自室内灯和壁灯。树冠、屋檐的阴影由引擎计算。玻璃延用原来的视角相关全景反射，无法映出移动的近物。

## 新素材

以下素材来自 [Poly Haven，CC0](https://polyhaven.com/license)，木屋、家具、蕨类、石头、树皮及林地等原素材见 [HOUSE.md](HOUSE.md)。

| 来源 | 作者 | 本工程中的使用方式 |
|---|---|---|
| [Dry Decay Leaves](https://polyhaven.com/a/dry_decay_leaves) | Amal Kumar | house/dry_decay_leaves 下的 2K 底色、OpenGL 法线和粗糙度。rain/beech0.obj 至 beech5.obj 为本工程按扫描图叶片位置制作的曲面网格 |
| [Dry Branches Medium 01](https://polyhaven.com/a/dry_branches_medium_01) | Rico Cilliers | house/dry_branches_medium_01，三个网格分拆并重设原点，rain/twig0.obj 至 twig2.obj，使用原底色、法线、ARM |
| [Bark Debris 01](https://polyhaven.com/a/bark_debris_01) | Greg Zaal、Jenelle van Heerden | house/bark_debris_01，提取第一块树皮为 rain/barkChip.obj，使用原底色、法线、ARM |

## 拍摄与运行

两张静帧直接取自 1440 × 810 的视口。横移约 1.44 米，36 张独立视口帧以 15 fps 编成 864 × 486 的 H.264 视频，时长 2.4 秒。拍摄脚本关闭多重采样，改用引擎内 3D 分辨率缩放，避免软件 OpenGL 驱动在多重采样时长时间停顿。视频帧率仅为回放速度。运行游戏使用项目原有的抗锯齿设置。

可用下列命令将横移帧编码为视频。

```sh
ffmpeg -framerate 15 -i show/drafts/slide/%03d.png -an -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart show/rain/slide.mp4
```
