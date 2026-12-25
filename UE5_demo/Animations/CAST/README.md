# CAST 全身动作扩展

[动态图鉴](../../action.md) · [Gign](Gign/) · [Gsg9](Gsg9/) · [HarperLane](HarperLane/) · [AnRen](AnRen/)

每个角色目录下有 32 个独立 FBX，按角色比例烘焙，30 帧/秒。文件只含骨架和动画。使用角色对应的 CAST 骨架，需包含 Origin、Carbine、Sidearm、Magazine、muzzle、Blade、Grenade。不要导入到普通 Play 的公路特警骨架。每人的带皮肤总片、贴图和分段动画还保存在共享工作区的 `tmp/任务tasks/047_日常步态/CAST_047.zip`。

| 图鉴 | 数量 | 包含 |
| --- | ---: | --- |
| E | 19 | 站立、走跑、冲刺、蹲姿、坐卧、交谈、拾取和检修 |
| P | 9 | 两类枪在三种移动速度下开火，带道具的投掷和两种挥刀 |
| Q | 3 | 后摔、跪地前扑和侧倒。原有 F09 仍在完整时间轴上 |
| R | 每人 1 | 站姿警戒变化，作为通用待机之外的可选动作 |

## 选取与接入

- 按 [图鉴](../../action.md) 中的英文名选择文件。例如 AnRen 的跑动步枪射击是 [Rifle_Run_Fire.fbx](AnRen/Rifle_Run_Fire.fbx)。同名文件可在其他三人目录中找到。R 组默认按 Gign → v01、Gsg9 → v04、HarperLane → v03、AnRen → v06 分配。
- 按 [takes.csv](AnRen/takes.csv) 最后两列截取同角色 route.csv 的相应行，首尾均计入，从零计数。独立 FBX 是原地动作。移动时减去起始行的世界位置，按前两列的位移驱动角色，单位为厘米。第三列和相机参数用于 Ridge 路段审片。座面按约 45 厘米设计，进入关卡后需对齐座位。
- [events.csv](AnRen/events.csv) 的 frame 是片段内从零计的帧，timeline_frame 是总片帧。fire 表示枪口闪光，release 为手雷脱手，刀的有效区间从 active 到 recover 之前。FBX 已含手雷演示轨迹，实际使用游戏投射物时在 release 切换模型，避免重复显示。开火闪光是预览标记。事件表不会自动触发游戏伤害。
- [共享动作定义](../../Tools/cast_library.py) 控制表演与事件，[烘焙器](../../Tools/cast_bake.py) 负责骨架适配，[装备与接地](../../Tools/cast_equipment.py) 负责道具挂接和倒地时的网格高度。暂未生成 UE 的 AnimSequence 资产。

## 重建

在每个角色的独立空目录准备 `角色名.glb`、贴图、`scene/Ridge/Art/` 和 [采样器](../../Tools/cast_source.py) 生成的新版 ual.json。输入为两包 UAL 的 Standard GLB。专属警戒及原有 GaspFix 章节还需要 [gasp_sample.py](../../Tools/gasp_sample.py) 用 `--cast` 生成的 samples.json。缺少步枪模型时使用简化步枪。运行环境使用 Python 3.11、bpy 4.3、NumPy 和 Pillow。

| 烘焙参数 | 用途 |
| --- | --- |
| `CAST_ACTOR=AnRen` | 指定角色，未列入专属映射的新角色仍使用通用动作 |
| `CAST_LIBRARY_ONLY=1` | 单独生成本次扩展。省略时生成完整时间轴 |
| `CAST_SPLIT=1` | 在总片外，另存本次扩展的逐条动画到 Art/Clips。请在空输出目录执行 |
| `CAST_CLIP=Rifle_Run_Fire` | 仅生成一个指定扩展动作 |
| `CAST_IDLE_BREAK=3` | 选用 v03 警戒。设为 0 关闭专属段。默认映射可在 IDLE_BREAKS 中调整 |

使用上述环境变量运行 cast_bake.py。单动作与完整时间轴的帧号不同，使用对应输出的 CSV。手枪六姿势和环拍仍使用原有单独入口。

## 为新角色选择步态

[步态配置](../../Tools/cast_gait.py) 的 `PROFILES` 将 Gign、Gsg9 指向 `male`，HarperLane、AnRen 指向 `female`。兼容骨架的新角色默认用 `male`，可在映射中指定，或用 `CAST_GAIT=female` 临时覆盖。两套都经过相同的膝盖和鞋底接地计算。烘焙时要同时更新动作和该角色的 route.csv，否则会出现脚步与移动速度不一致。

| 动作 | 男性源动作 | 女性源动作 | 每周期帧数 | 男 / 女每周期前进距离（厘米） |
| --- | --- | --- | ---: | ---: |
| 行走 | Walking_21 | Walking_6 | 34 | 134 / 125 |
| 跑步 | Running_6 | Run_Forward | 24 | 215 / 200 |
| 冲刺 | Sprint | Fast_Run | 18 | 278 / 254 |
| 蹲行 | Sneak_Walk | Sneak_Walk_2 | 42 | 104 / 98 |

E02、E03、E04、E07 从 Mixamo 提取肩髋运动、重心和摆臂，蹲行另调手势。下肢按支撑与摆动阶段重建，脚尖抬起时保持足部朝向稳定。E01、E05、E06、E08 共用站立落脚点。P01 至 P06 复用相应步态并叠加持枪瞄准与后坐。

烘焙器默认读取 [locomotion.json](locomotion.json)。若把工具复制到独立目录，将 `CAST_MOTION_FILE` 设为该文件的绝对路径。只有更换素材时才需解压共享工作区的 `tmp/任务tasks/047_日常步态/Mixamo.zip`，调整 [采样器](../../Tools/cast_mixamo.py) 的源片名和左脚支撑相位，运行 `python cast_mixamo.py /path/to/animation new.json` 生成新文件。

## 后续枪型的复用范围

目前 CAST 持枪分手枪、步枪。第一人称狙击枪见图鉴 M 组。以下方案等选定枪模后制作，不计入现有动作。

长枪优先共用走跑蹲和转向。按枪模对齐扳机手、前握点、枪托和瞄线，再决定哪些动作需要单做。冲锋枪先试短枪托和收臂，霰弹枪按供弹方式区分逐发装填与换匣，泵动式单做前护木动作。狙击步枪按型号处理贴腮、拉栓和复瞄，机枪突出负重和供弹方式。双手枪需两个武器挂点、独立左右臂与后坐，分开记录交替开火、同时开火和换弹。
