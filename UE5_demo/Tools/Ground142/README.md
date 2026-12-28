# 群岛地表生成

游戏从 Content 读取已生成的资源。下列工具用于离线重建，开发时在此目录维护。历史输入包括 0048 的原始 Preview.bin、海岸测量和地块表、0047 的地形图层与对应的 Union、Lanwan 数据。运行游戏无需这些历史输入。

1. 用 bake.py 处理原始几何，接着用 local.py 修正局部坐标。littoral.py 使用 0048 目录、局部网格和输出目录生成海岸及 Beds48.inl。grains.py 使用海岸结果生成沙和帆布的两组贴图。yard.py 移除七个车位的旧网格。车场实例由 Source/Ridge/Convoy142.inl 加载。
2. 把上一步车场输出作为生成输入目录的 Preview.bin。将 Tools/IslandFabric 加入 PYTHONPATH，向 ground.py 依次传入 0048 目录、生成输入目录和地表原画目录。当前工作目录输出的 Preview.bin 对应 Content/RidgeData/DistrictSurfaces.bin。LW_ReliefMap.png 和 LW_Fracture.png 对应 Art/Ground142。
3. 使用 UE 5.6.1 的 PythonScript 命令生成材质。material.py 创建 Review142 下的磨损材质。用 Bash 执行 [assemble.sh](assemble.sh)，将标准输出保存为 UE 的 Python 输入脚本，其中包含 IslandFabric 的公共函数、法线表达式和 ground_material.py。生成器按首次创建资产编写，已有同名资产时需要先处理重复命名。保留正式资产备份。

在目标机队列中执行生成和验证，向系统和子进程传递任务专属临时路径。历史运行记录见 [任务 142](../../../tmp/任务tasks/142_城乡夜行质感优化/README.md)。
