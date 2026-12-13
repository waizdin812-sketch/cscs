# 雪原素材和复现说明

- [CesiumMan](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CesiumMan) © 2017 Cesium，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。Cesium 标志 © 2015 Cesium，商标权归原权利人。源自 Khronos glTF Sample Assets，转换为 Godot 打包场景，内嵌纹理，调整缩放、颜色、步行动画循环、速度和移动路线。二十四名中立行人使用同一个模型。
- [ambientCG](https://ambientcg.com/) 的 Asphalt012、Concrete034、Gravel023、PavingStones092、Road007、Rocks025、Wood049，按 [CC0](https://creativecommons.org/publicdomain/zero/1.0/) 使用。原始下载地址按 https://ambientcg.com/get?file=Asphalt012_1K-JPG.zip 中的资源编号替换。
- [Poly Haven brick_4](https://polyhaven.com/a/brick_4) 来自工程所附素材库，CC0。以上材质取颜色贴图、调整尺寸、生成多级纹理后转换为 Godot 资源。
- 原文件在 tmp/phase11/全新高清地图2/素材库。地图使用既有 polder.glb 地形。建筑与道路由脚本组合，未下载第三方城市地图。

在工程根目录按顺序执行以下命令可重建布局和导航。需要 Godot 4.5、NumPy、SciPy、NetworkX 与可写的 /tmp。烘焙时门视作可打开。路网连通只表示采样点之间存在路径，角色实际通行还受动态碰撞和转向影响。

```sh
godot --headless -s tools/winter_height.gd
python tools/winter_layout.py
godot --headless -s tools/winter_nav.gd
python tools/winter_connected.py
godot --headless -s tools/survival_routes.gd
python tools/connected_routes.py
godot --rendering-method gl_compatibility --resolution 1280x720 -s tools/winter_photos.gd
```

截图使用实际地图、独立日光和无界面观察相机。游戏对局内的光照随时间变化。
