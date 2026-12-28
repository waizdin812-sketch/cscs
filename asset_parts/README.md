# 087 大素材分片

地表数据的三个 gzip 分片和[独立清单](../UE5_demo/Content/RidgeData/DistrictSurfaces.parts.json)随 UE5 工程保存在 RidgeData 目录。缺少 DistrictSurfaces.bin 时，游戏直接从同目录读取分片。

[清单](manifest.json)记录各素材的相对路径、字节数、SHA-256 和分片顺序。历史统计见 [092 校验记录](../tmp/任务tasks/092_M4精简/verify.log)。087 初始清单曾有 101 个素材。每片独立 gzip 压缩。分片为项目源数据，请与清单一起保留。Godot 不应导入此目录。

Windows 的编译 CSCS、编译 UE5 和打开 UE5 编辑器三个批处理会在启动前自动还原对应的缺失文件，跳过已有文件。更新分片前请妥善保存本地修改。跨版本切换前可用下述收起命令，避免沿用旧文件。

直接开工程或用 Linux 时，从项目根目录运行 Python 3.11 以上版本的 `python tools/asset_parts.py`。程序还原并校验原件，对已有不同内容报错并保留。用 `--output 目录` 可以还原到独立目录。

编辑过素材后，用 `python tools/asset_parts.py --pack 素材路径` 更新分片和清单。新增路径还需加入根目录 .gitignore。修改过的原件受忽略规则保护，务必更新分片才能交付修改。

**首次提交分片前**，若已还原工程，先关闭编辑器，在项目根执行 `python tools/asset_parts.py --park`。它验证分片能独立恢复且本地文件未改变后，移除还原的副本，保留分片。087 的首次迁移记录中，原先被 Git 跟踪的六个文件需显示删除才能停止跟踪。提交前请确认分片和清单已纳入变更，并考虑单次推送总量限制。
