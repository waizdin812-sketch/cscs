# 第一人称手套

游戏直接读取 `Content/CSCS/View/knife_0/SK_knife_0` 和 `Content/CSCS/View/knife_1/SK_knife_1`。女性灰色和红黑手套使用同一套骨骼。专属裸手保留角色原有设置。手势数据只包含掌心相对道具的位置、掌面朝向和各指节的旋转。指骨长度、手背轮廓和手指网格来自原角色。

## 仓库内的文件

- `Source/Ridge/GloveHands.inl` 对原骨骼应用手势，`GloveActions.inl` 和 `PhoneView.inl` 控制各个动作。
- `Source/Ridge/GlovePoses.inl` 是编译进游戏的手势表。每项依次为男式手套、两种女式手套和专属裸手。
- `Content/RidgeData/Lanwan/Gloves/knife_0.weights` 和 `knife_1.weights` 用于交互组件的 LOD0。头部为 GVA1、顶点数、手套起始顶点。每个顶点 12 字节，包括四个骨骼号、四个权重、三个切线空间法线分量和一个前臂标记。项目内保留完整文件。
- `Content/Cape/Lanwan/GloveActions/M_Grip_*.uasset` 引用已有颜色、法线和粗糙度贴图。对应材质的生成脚本是 `finish.py`，在包含原贴图且目标目录为空的 UE 编辑器工作区中使用。
- 项目启动、编译与打包直接使用以上文件，无需 Python 或额外下载。

## 修改手势

`poses.json` 里 R、L 表示左右手。M、F、B 分别是男手套、女手套和专属裸手。每个数组从上到下的含义如下。

| 行数，从 1 开始 | 内容 |
|---|---|
| 1 | 道具局部坐标系中的掌指关节中心，单位为厘米 |
| 2、3 | 手腕朝指根的方向，以及掌面内由小指指向食指的方向 |
| 4 至 18 | 从拇指到小指，每指由近到远三节的目标方向 |
| 19 至 23 | 每指三个关节的附加轴向旋转，单位为度 |

左右手使用同一套掌面坐标。编译器依据目标手的原始绑定轴向转换旋转。校准样本单独放在 `calibration`，用于离线调整关节附近的蒙皮权重。

在开发编辑器的自动化测试中运行 `Ridge.FirstPerson.Gloves`。增加参数 `-ExportGloveRig` 可把当前原手模的绑定数据导出至项目 `Saved/GloveRig`。导出需要带编辑器数据的构建。

在 UE 项目根目录，用带 NumPy 和 SciPy 的 Python 3 执行以下命令核对可重生成性。

```text
python Tools/GloveActions/compile_gloves.py --check --weights
```

去掉 `--check` 会写入项目内的手势表。仅在需要重新计算关节蒙皮和法线时带上 `--weights`。重新导入原手模后，先确认骨架、LOD0 顶点顺序、材质槽和顶点数，重新生成后检查实际游戏画面。
