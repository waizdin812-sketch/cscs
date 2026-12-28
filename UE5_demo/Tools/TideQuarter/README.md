# 盐湾滨海街区

本工具对应 [132 / 0048](../../../tmp/任务tasks/132_群岛构造/0048_城乡夜行/README.md) 的 UE 5.6.1 独立开发副本。按 CSCS 的 AGENTS.md，通过目标机 CPU 队列运行任务目录的 bay.inc。它依赖已完成的 summer 副本以及 0047 的地表采样。不能对正在使用的项目或同一副本重复执行 join.py。

- quarter.py 读取实测地表、原有房屋和道路格网。沿 Y 轴放样，X 向东。三处过街小路避开建筑占地，接路口或止于院落。每次写出 row.tsv、quarter.bin、row.u8。
- houses.py 生成开门的首层、橱窗、百叶窗、挑台、檐沟、落水管及不同层数的店屋。楼上暂作外景。窗墙分块共用立面 UV。
- surface.py 输出 Salt.png、四张法线、四张粗糙度和 dune.npz。地表层保留原地面、抬升量、汇流量和限制区。只对岸上局部网格求取冲刷沉积，保留主地形、车道以及原水面。接入的 M_LanScan 只读取 Albedo，法线与粗糙度预留给后续支持相应输入的材质。
- join.py 检查前版海滩数据后替换沙面，保持躺椅、伞和手推车分组，合并植被避让区并添加沿街行人和验收视点。新增网格的材质 52 是本副本私有的墙面图集。映射使用的 51 是原标牌图集。

本次使用项目现有的建模与 UE 导入链路。没有运行 Blender 或 Gaea，没有导入视频中的地图，也没有替换 UE 版本。可核实的参考包括 [Blender Cycles 烘焙说明](https://docs.blender.org/manual/en/5.0/render/cycles/baking.html)、[Gaea 侵蚀输出](https://docs.quadspinner.com/Reference/Erosion/Erosion.html) 和 [相近流程的作者说明](https://www.reddit.com/r/gamedev/comments/1ypdpdy/we_built_a_2_km_alpine_valley_in_gaea_30_and/)。三个 B 站视频未能取得画面。
