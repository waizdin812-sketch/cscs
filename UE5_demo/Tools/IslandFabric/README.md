# 澜湾群岛的建筑、道路与聚落生成

`RidgeIsland` 在原 Union 地形、Furniture 和 Streetcraft 之后载入 `Fabric.rdg`。建筑、道路、家具都由可编辑的构件与放置规则生成。运行时只读 Content，不需要这个目录、Python 或外部缓存。米制坐标依次为面宽、进深和高度，落盘仍用 Union 的 X、Z、Y。

## 从地基重建

本目录脚本在目标机 CPU 队列中使用。让启动脚本设置临时目录和缓存，预检并遮蔽 CUDA。测试过的版本是 Python 3.11.9、NumPy 1.26.4、SciPy 1.15.1、Pillow 11.0.0、OpenCV 4.11.0 和 UE 5.6.1。令 U 指向 UE5_demo，OUT 为尚不存在的独立目录。在可用环境内调用

```bash
"$PY" -Bu "$U/Tools/IslandFabric/rebuild.py" "$U/Content/RidgeData" "$OUT" "$U/../assets/ui/NotoSansSC.ttf"
```

* `initial.zip` 保存第一次扩建前的 Route、Roof、Blocks 和 Chart。每次从这套地基重烘，避免把新房重复计入导航网格。其他输入直接取项目的基础图层和现有门牌，不改基础数据。
* `lots.json` 是选定地块，按聚落、主入口到街尾排序。每行依次记录聚落、X、Y、室内标高、面宽单位向量两分量、距路肩距离、等值线号、线内位置、地势高差、坡度指标。入口在局部 Y = −4 米。可以用 `--lots` 传另一份布局。确认旧索引、任务和道路保留再更新。sites.py 提供候选地筛选、道路向量和高程采样，单独执行不代表已选的全部高地和村落。
* `inventory.py` 解码实际生效的图层。buildings 改窗墙、雨棚、挑檐和家具，joinery 负责窗套、阳台、街灯和码头构件。village、domestic、market、grounds 组合平面、门廊、室内、院路和覆土。roads 按路段、店面接入和高差铺设沟底、降缘及碎石路肩。pack 写流送页和附表。validate 检查坐标、法线、索引、原道路图例、路网连通性、居民路线和建筑轮廓。
* 检查 `compiled/instances.tsv` 和 `parcels.tsv`。在独立工程中把 Fabric.rdg 与 Shops.png 放到 RidgeData/Union，把 Route.bin、Chart.png、Navigator/Roof.bin、Relief/Blocks.bin 分放到 RidgeData/Lanwan。错误时禁止只换一层。

## 材质

`Tide_R.png` 是源道路蒙版，可用 export_mask.py 将 /Game/Cape/Tide_R 导出成 Saved/shore132.tga 再取红通道。samples.py 合成反射变化、高度和粗糙度三个通道。LW_Courts 另存院落压土、碎石前场和菜畦覆盖。UE 的 UV2 为表面实际米数，UV3 标记遮蔽、排水和踩踏。外部用局部朝向、几何部位和天候湿度，板材采用长轴。

在干净的目标机工程副本中，将 `$OUT/Art/Fabric` 放到工程 Art 目录下。运行 UE PythonScript commandlet，传入本目录的 materials.py，写出 /Game/Cape/Lanwan。重做贴图时须用还未导入该组 LW 纹理的工作副本，已有的同名纹理会复用。保持原有 M_Tide、M_Roadbed、M_Tar 等素材，派生版本依赖原图中的道路过渡和法线。安装前需检查材质编译日志和游戏实拍，禁用 RHI 的编辑器只用于生成资源、逻辑及碰撞测试。

## 扩建注意事项

8132 二进制与基础模型及页顺序相关，读取端检查基数以及替换目标尺寸。不要在导出之间重排基础层。31 槽为商号，32 槽只提供楼梯坡度碰撞。保留 238 个活动门的原铰链，开放门廊和楼梯尾表仅做室内引导。新住宅、旧楼家具和路肩沿用同一套流送半径与高度门限。验收相机、全灰材质、测试日志和历史构建不随游戏发布。
