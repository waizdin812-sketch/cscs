# CSCS 动作与装备

在 UE5 编辑器的内容浏览器打开 `Content/CSCS/AnRen`，双击 `A_CSCS_ref_shoot_onehanded` 可看手枪射击，双击 `A_CSCS_move_Pistol_RunShoot` 可看跑动射击。用 `Content/CAST/AnRen/SK_AnRen` 预览。AnRen 的全身片段与第一人称枪械分别播放。全身片段本身不携带第三人称武器网格。

## 默认与专属

动作名描述用途。选定角色的专属版本时传入 `Variant`，平时留空，找不到专属时回到默认。CSCS 已覆盖的动作优先使用 CSCS，其余按用途补齐。持枪步态与空手步态分别选取。步枪装填、手枪装填也各自选择。

| 全身动作 | 默认来源 | 可指定的备选 |
|---|---|---|
| `Pistol.Shoot`、`Pistol.Reload`、`Pistol.Idle`、`Pistol.Aim` | CSCS 单手枪组 | `CAST` |
| `Rifle.WalkShoot`、`Pistol.RunShoot` 等 | CSCS 腿部步态和对应武器上身射击组合 | `CAST` |
| `Grenade.Throw`、`Knife.Cut` | CSCS | `CAST` |
| `Death.Default` 和各方向死亡 | CSCS | `Death.back`、`Death.forward`、`Death.left` 可选 `CAST` |
| `Unarmed.Walk` | CAST 空手走路 | `U2283`、`F0580`、`F2357` |
| `Unarmed.Run` | CAST 空手跑步 | `U2279`、`U1771`、`F1588` |
| `Unarmed.Sit`、`Unarmed.Interact`、`Unarmed.LieDown` 等 | CAST 日常动作 | 可另加 |

在蓝图调用 **Body Action**，传入角色的 Skeletal Mesh、动作名和可选版本。C++ 调用示例如下。

```cpp
auto* Shot = URidgeActions::BodyAction(Mesh, TEXT("Pistol.Shoot"), NAME_None);
auto* Alt = URidgeActions::BodyAction(Mesh, TEXT("Pistol.Shoot"), TEXT("CAST"));
auto* Walk = URidgeActions::BodyAction(Mesh, TEXT("Unarmed.Walk"), NAME_None);
```

[动作选择表](../../Content/RidgeData/Actions.tsv) 以制表符分隔名称和 UE 路径，名称不区分大小写。第一列 `body.动作` 是默认项，`body.动作.版本` 是备选。添加新角色只要复用同一 UE Skeleton 就能调用同一表。骨名相同但指向另一套 Skeleton 的角色需要先重定向。函数会检查骨架，遇到不匹配返回空。骨长和体型变化还要复查握把、脚底和肩部。普通 Play 的公路特警有单独的骨架和控制器。

## 第一人称

106 个主副武器 ID 的第一人称重制版采用男手 `_0` 和女手 `_1` 两套网格。两套手型共用枪体造型、涂装和法线贴图。M4A1 沿用 `HDView` 骨架和动画，其他枪沿用各自的 `View` 骨架和动画。

- 105 个 ID 使用 [Surface63](../../Content/CSCS/Surface63/) 的 `SK_R63_<id>_<手型>`。基础 M4A1 保留 062 的主体形状和原可拆附件。四款 M4A1 变体分别适配附件与配色，其余 100 款从 061 轮廓继续处理。保留原版可见面的折线、涂装和局部磨损，在补面和凸边上增加遮蔽与材质变化。原模型未提供的部分依照可见面推断。
- 两套手共用每款的 `MI_<id>`。母材质 `M_Finish63` 使用三组 UV。UV0 平铺金属、聚合物、木纹和法线，依赖 [RidgeM4](../../Content/CSCS/RidgeM4/) 的 T_Alloy、T_Carbon、T_Grain 和本目录的 T_Timber、T_Oxide。UV1 读取 2048 × 2048 的 sRGB 底色 BC 和 1024 × 1024 的线性 Finish，后者的 RGB 依次控制木质区域、粗糙度和金属度。UV2 记录局部遮蔽与凸边磨损权重。修改材质或重新导入时保留三组 UV、骨架和手部材质槽。
- USP 使用 [USP60](../../Content/CSCS/USP60/) 的 `SK_R60_usp_<手型>`，沿用确认过的斜面、顶部开口、低矮照门和 4096 × 4096 贴图。
- [M4Contour62](../../Content/CSCS/M4Contour62/)、[Contour61](../../Content/CSCS/Contour61/)、[Finish59](../../Content/CSCS/Finish59/)、[Arsenal360](../../Content/CSCS/Arsenal360/) 和 [ArsenalHD](../../Content/CSCS/ArsenalHD/) 保留早期资源。

普通 Play 的 4 号键选择 AWP，内部槽位编号为 3。狙击类开镜时使用全屏镜内画面。相机缩窄视野，`IsScopeVisible()` 同时控制枪身、双手的隐藏和圆形遮罩、十字刻度的显示。制作对照图时按 `Weapons.json` 的 `sniper` 分类让各款进入该槽位并触发正常开镜，保留完整画面。其他武器的背面检查可用独立观察机位。

制作新枪时，先从原版持枪视角核对可见面的轮廓、斜面、配色、纹理位置和装饰，不额外印枪名。按活动件分开重建，针对缺失的另一侧和端面补全体积，保留原有非对称结构以及照门、表尺、提把等位置的开口。使用单面材质，检查背面、顶部、底部和侧面。在同一视角和动画进度下并排核对原版与新版的持枪、瞄准和换弹画面。

[动作选择表](../../Content/RidgeData/Actions.tsv) 中 `<id>.<手型>.hd.mesh` 选择重制网格，`<id>.<手型>.hd.<动作名>` 指向相匹配的原动画。`Weapons.json` 记录导入时的源资产。重建选择表时须保留上述 hd 条目。第三人称和掉落物仍用原有模型。

普通 Play 保留 1 至 5 键与弹药、伤害判定。默认展示 M4A1、USP、刀、AWP 和手雷。默认男手，`-FemaleHands` 使用女手。枪械默认用重制版，`-StandardHands` 选标准版，`-LegacyArms` 恢复原演示装备。五个槽位不包含购买菜单。其余武器可按 [武器表](Weapons.json) 的 id 在蓝图调用 **Weapon Mesh** 和 **Weapon Action**。两次调用应使用相同的武器、手型和高清选项。

```cpp
auto* Arms = URidgeActions::WeaponMesh(TEXT("m4a1"), true, true);
auto* Load = URidgeActions::WeaponAction(TEXT("m4a1"), true, true, TEXT("reload"));
```

第一人称网格包含已绑定的手和枪。按 `idle`、`draw`、`shoot`、`reload` 等名称选择，特殊片段也可以用 `clip.源片名` 点选。同一手型的不同武器可能使用不同的手臂骨骼，换枪要一起切换模型与动画。旧工程弹匣容量、准星、开镜倍率、命中和投掷仍由 Ridge 控制。

## 资源组织

- [Weapons.json](Weapons.json) 记录 133 个条目。106 件枪械、16 件投掷物、10 件近战和 1 件任务装备。9 把近战没有独立掉落模型，其 world 字段为空。
- [Clips.tsv](Clips.tsv) 逐行记录来源分组、原名、实际时长和 UE 路径。Motion 的 81 组仅有骨架和动画，保留 2,595 个源片段及同名变体。没有导入 Godot 的人物网格、脸或服装贴图。导入的角色动作与 AnRen 的重定向版本分开存放。
- View 为标准第一人称，HDView 为高清第一人称，Held 为第三人称手持模型，World 为掉落模型。Hands 只保留手和指甲。LegacyView、Equipment 另存早期版本与盾牌配套资源。
- [Effects.json](Effects.json) 记录声音和枪口事件。实际播放使用动画通知。枪口闪光按骨骼、局部偏移和延时发出，连发和双枪可有多个事件。换弹里的手、弹匣和枪机运动来自原片段，声音按事件时间触发。Effects 目录也包含单独的烟雾、瞄准镜和爆炸图集，图集入库不代表额外实现了原游戏的所有玩法。
- [Falls.json](Falls.json) 保存 Godot 倒地库的 9 组原始轨道。适配 AnRen 时使用能对应的关节，原角色专用的辅助骨没有强行套用。
- 全身重定向按 30 Hz 烘焙，移动速度与位移应由角色控制器驱动。移动射击片段把原来的腿部循环和一次上半身射击组合起来，持续射击由游戏触发。实际瞄准、脚底贴坡、武器挂点与角色手指接触仍需在具体角色和武器组合上调整。

