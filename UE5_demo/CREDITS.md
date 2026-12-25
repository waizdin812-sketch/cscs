# Ridge · 资产来源

模型和贴图来自 [Poly Haven](https://polyhaven.com/license) 的 CC0 资源。林冠取自 [fir_tree_01](https://polyhaven.com/a/fir_tree_01) 和 [pine_sapling_medium](https://polyhaven.com/a/pine_sapling_medium) 的几何投影。近景枝条及针叶由生成器绘制。灌木和草簇使用 [wild_rooibos_bush](https://polyhaven.com/a/wild_rooibos_bush) 和 [grass_medium_01](https://polyhaven.com/a/grass_medium_01)。

地表使用 [forest_floor](https://polyhaven.com/a/forest_floor)、[grass_path_2](https://polyhaven.com/a/grass_path_2)、[rocky_trail_02](https://polyhaven.com/a/rocky_trail_02) 以及独立从 Poly Haven 下载的 [asphalt_02](https://polyhaven.com/a/asphalt_02)、[rock_face_03](https://polyhaven.com/a/rock_face_03)。山谷、公路、装甲车、水塔、营房、路障、沙袋、电线和烟柱由 Tools/field.py 生成。

本版使用自编 C++ 控制器和 HUD。步枪、持枪双手、袖口和瞄具的制作入口见 [closeup.py](Tools/closeup.py)。[viewmodel.py](Tools/viewmodel.py) 保留共用材质、弹痕及合成声音。其他武器及其持握模型见 [arsenal.py](Tools/arsenal.py)。

### 近景素材

- [Tevy Assault Rifle v1](https://tevy.dev/models/assault-rifle) 的 LOD0 和 PBR 图集，CC0。调整为相机局部坐标，移除竖起的机械瞄具，安装自制圆筒式瞄具。导出为静态网格。
- [Blender Human Base Meshes 1.2.0](https://download.blender.org/demo/asset-bundles/human-base-meshes/) 内 Dan Ulrich 的 Hand – Realistic，CC0。授权信息保存在 [资产元数据记录](../tmp/任务tasks/014_近景/readme.log)。按左右手分别变形并绘制手套分区。
- Poly Haven 的 [Brown Leather](https://polyhaven.com/a/brown_leather)、[Denim Fabric 05](https://polyhaven.com/a/denim_fabric_05) 和 [Metal Plate](https://polyhaven.com/a/metal_plate)，CC0。调整色调、法线强度及粗糙度。输入文件校验值见 [closeup.sha256](Tools/closeup.sha256)。
- 解码工具在独立构建目录使用 meshoptimizer 0.24.0 和 three.js 0.171.0 提供的 Basis Universal 转码器。运行游戏不依赖这些工具。未接入 Fab 商品。

参考 [视频一](https://www.bilibili.com/video/BV1VTCXzhE3a/) 的开镜视角、战术界面与树荫，以及 [视频二](https://www.bilibili.com/video/BV1sKUazuESk/) 的公路、前哨与车辆构图。视频帧没有纳入工程。


步枪双手沿用上述 CC0 手模与枪械。骨架、蒙皮权重和动作曲线由 [patrol_rig.py](Tools/patrol_rig.py) 生成。未使用外部动作捕捉数据或商业动画包。


[公路特警](Tools/sentry.py) 的服装、头盔、护目镜、护具、背心和步枪动作在本项目制作。手部和步枪沿用上面的 CC0 输入，部分材质引用 Patrol 和 Field。没有导入第三方游戏角色、警徽或动捕动画。


全身动画使用 [Quaternius Universal Animation Library Standard](https://quaternius.com/packs/universalanimationlibrary.html)，CC0，来源为 [原始 GLB 镜像](https://github.com/WaviestSun/atelier-packs/releases/tag/characters-1)。使用不带根运动的 Idle_Loop、Walk_Loop、Jog_Fwd_Loop、Hit_Chest、Death01。由 sentry.py 核对 SHA-256，采样骨骼坐标并适配角色比例、装备厚度及握持姿势。没有将源人偶放进游戏。


CAST 扩展使用 Quaternius [UAL 1](https://quaternius.com/packs/universalanimationlibrary.html) 和 [UAL 2](https://quaternius.com/packs/universalanimationlibrary2.html) 的 Standard 全身动作，经重定向、分层和关键姿势调整。角色专属警戒源自已有 GaspFix 手枪 Stand_Idle_Break 的 v01、v03、v04、v06。简化步枪、刀和手雷由 [cast_equipment.py](Tools/cast_equipment.py) 生成。

CAST 的[两套移动步态](Animations/CAST/README.md#为新角色选择步态)使用 Adobe Mixamo 动作，取自 [Linzhan 整理的素材快照](https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters)。项目采样肩髋、手臂与重心，重新计算步幅、膝盖和鞋底接触。Mixamo 的使用说明见 [Adobe FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html)。原始动作库单独保存在任务目录中。

[AnRen 的专属走跑动作](Content/CAST/AnRen/Exclusive/)使用同一份 Mixamo 素材中的 Unarmed_Walk_Forward、Female_Walk、Walking_6、Unarmed_Run_Forward、Slow_Run 和 Run_Forward。项目保留源动作的步频，按 AnRen 的身材和鞋底重新计算关节与接地。每条 UE 动画的 source 和 speed_cm_s 元数据分别记录来源和建议移动速度。
