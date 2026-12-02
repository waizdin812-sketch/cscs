# Windows x64 离线试玩包验收

此次运行使用 2026 年 12 月 1 日导出的嵌入式 Windows EXE。SHA-256 为 `2f9a44252207439f5fd129827de5ba033bb9858d7ba174bdb8b756bf5aa5b0c1`。包内 2,983 个 PCK 条目逐一通过摘要验证，项目设置的 ECFG 标头读取成功。[程序和测试脚本散列](inputs.sha256)

Wine 10 在无网络的独立 Linux 命名空间中运行 Windows Godot 4.4.1。EXE 和测试脚本以只读方式挂载。图形场景使用 Mesa llvmpipe OpenGL 4.5，截图为 1280×720。交互场景使用同一 Windows 程序的 headless 模式及固定 60 物理帧，全部 8 个场景检查通过，启动器退出码为 0。[启动器日志](runner.log) · [退出状态](exit.txt)

| 场景 | 实际检查 |
| --- | --- |
| 角色 | 16 个角色作为玩家和 AI 均进入对局，核对阵营、全身模型与男女两套手模。[查看角色明细](match-Windows-roles.json) |
| 枪械 | 52 把独立枪械，共 89 笔符合阵营条件的购买交易。核对余额、手模、开火、换弹、换枪、丢弃和拾取。[查看交易明细](match-Windows-guns.json) |
| 近战与投掷 | 5 种刀和 5 种投掷物逐件通过各自操作检查。[查看装备明细](match-Windows-gear.json) |
| 胜负与计分 | 12 次歼灭、2 对 2 目标赛及感染赛结算，另一次携带工具解除成功。覆盖队友继承任务、阵亡后观战及跨回合恢复。[回合记录](match-Windows-rules.json) · [拆除工具](match-Windows-kit.json) |
| 感染 | AI 从近距离站位自主近战，第 23、48、73 帧时感染数达到 2、3、4；玩家在首轮接触中转化。另测五秒复活及爆头阻止复活。[AI 接触](godot-infection-ai.log) · [复活规则](match-Windows-bio-revive.json) |
| 图形 | 原场景中可见 cf_dust 地图纹理、不同手部、持枪队员、露西亚帽徽与制服、目标道具和暗影芭比双手，中文菜单与角色预览可读。[Windows 截图索引图](render-review.jpg) · [场景记录](match-Windows-gallery.json) |
| AWP 瞄准 | 使用同一 EXE 另走正式购买与右键输入，实测视野 40、10、90，分别检查瞄具与手模的可见性。原版在屏幕顶部和底部留有黑边，重建版圆形视野及中央刻度较大。[原版与 Windows 对照](../windows-2f9a44252207-20261201T155804Z-3167993/awp-visual-check.jpg) · [独立运行记录](../windows-2f9a44252207-20261201T155804Z-3167993/match-Windows-gallery.json) |

枪械测试在购买区按用例补足资金，并在 R 键触发后推进换弹计时。部分快到临界点的回合采用固定站位、致死事件或缩短剩余时间。以上为 Wine 运行 Windows 程序的结果，实体 Windows 机器和实体 GPU 尚未复核。

单独从默认入口启动、渲染并在第六帧自动退出时，Godot 报告仍有一项资源在使用，进程退出码为 0。常规测试分别保存了运行和退出记录。[快速启动日志](godot-boot.log)
