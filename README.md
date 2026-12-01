# CSCS 第一阶段重建

工程使用 Godot 4。角色模型、第一人称模型和地图转换产物均由相邻原游戏目录中的文件生成，`assets/source_manifest.json` 记录源路径与 SHA-256。

## Windows 试玩

在 64 位 Windows 上双击 [CSCS.exe](build/windows-x64/CSCS.exe) 启动。这个版本包含 cf_dust、GSG9、yuri2、M4A1 和默认刀。游戏资源已嵌入 EXE，可以单独复制到其他目录运行。

## 构建与运行

在 `cscs/` 目录执行：

```sh
python tools/build_assets.py
godot --headless --editor --path . --import --quit
godot --path .
```

`build_assets.py` 只读取 `cscs/` 上一级游戏目录中的素材和逆向分析文件，并将转换产物写入 `assets/`。

已配置 Windows 导出预设。使用 Godot 4.4.1 及同版本导出模板，在项目目录运行 `godot --headless --export-release "Windows Desktop"` 可重新生成试玩版。

## 操作

- `WASD` 移动，鼠标转向，空格跳跃
- 鼠标左键开火或挥刀，`R` 换弹
- `1` 切换 M4A1，`2` 切换默认刀
- `F1` 选择 GSG9，`F2` 选择 yuri2（安娜 Limited Edition）
- `V` 查看第三人称角色模型，`Esc` 释放鼠标，点击画面重新捕获

当前地图选用原目录中的 `cstrike/maps/cf_dust.bsp`。地图几何使用 BSP 纹理和光照数据重建，静态碰撞由导出的地图三角面生成。已在原版 cf_dust 同机位核对两角色与两武器组合。[查看原版与 Godot 对照图](tmp/first-person-comparison.jpg)。

运行逻辑冒烟测试：

```sh
godot --headless --path . --script res://tests/game_smoke_test.gd
```


## 画面与验证

F2 对应原始模型 `yuri2/yuri2.mdl`（安娜 Limited Edition）。第一人称保留原 MDL 待机、射击、换弹与挥刀骨骼动画，手和武器共用独立深度缓冲。地图命中后显示原 `decals.wad` 中的弹孔，射击和挥刀使用原 WAV。雷达底图与弹药数字来自随包 HUD 精灵。

在有图形显示的环境中可记录指定组合，例如：

```sh
godot --path . -- --role=yuri2 --weapon=knife --capture=tmp/yuri2_knife.png
```

角色参数可用 `gsg9`、`yuri2`，武器参数可用 `m4a1`、`knife`。附加 `--camera=third` 可检查角色全身。四组实拍保存在 `tmp/current_*.png`。
