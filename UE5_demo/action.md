# 松岭前哨 · 动作图鉴

**四人通用**指 Gign、Gsg9、HarperLane、AnRen 都已有对应展示。移动动作并排展示男女两种步态，其他动作选一位代表，点动图或 **MP4** 看大图。想确认进入游戏后能直接看到哪些动作，请看公路特警和第一人称两栏。

## 目录

| 范围 | 按动作查找 |
| :--- | :--- |
| 四人全身展示 · 持枪 | [手枪站姿与操作 6](#a-手枪站姿与操作)　·　[步枪警戒与蹲行 9](#b-步枪警戒与蹲行)　·　[步枪加速与翻越 8](#c-步枪加速与翻越)　·　[手枪横移与跑跳 12](#d-手枪横移与跑跳) |
| 四人全身展示 · 其他 | [日常与交互 19](#e-日常与交互)　·　[徒手、投掷与受击 9](#f-徒手投掷与受击) |
| 全身动作扩展 | [移动开火与装备 9](#p-移动开火与装备)　·　[死亡变体 3](#q-死亡变体)　·　[角色专属警戒 4](#r-角色专属警戒) |
| 公路特警 | [公路特警实战 11](#g-公路特警实战)　·　[特警独立试拍 3](#h-特警独立试拍) |
| 第一人称玩家 | [移动与反馈 8](#j-第一人称移动与反馈)　·　[步枪 6](#k-第一人称步枪)　·　[手枪 6](#l-第一人称手枪)　·　[狙击枪 6](#m-第一人称狙击枪)　·　[刀与手雷 5](#n-刀与手雷) |

共 **124 个条目**。四人全身展示有 75 个通用动作和 4 个角色专属动作，另有公路特警 11 个实战状态、特警试拍独有的 3 个动作，以及玩家视角的 31 项操作与反馈。部分操作共用动画，例如特警起身会倒放下蹲片段。

**怎么看**　空手移动动图连续循环，其他动图末帧稍作停留。短于一秒的动作放慢到一秒，时长标注为原片时间。视频均为无声片段。四人全身动作使用离线预览，玩家与特警使用 UE5 游戏画面。只下载或随工程附带、尚未接入或试拍的素材不计入本页。

## A 手枪站姿与操作

AnRen 演示。六项都用四角色新版手枪动画，双脚共用落点，肩膀随举枪抬起。复瞄和第二枪可以单独播放。特警对照用的是早期试拍姿势。

### A01 双手握枪待机

| AnRen · [MP4](Docs/actions/pistol-idle.mp4) · 原片 0.77 秒 | 四人通用 · 新版站姿 |
| :--- | :--- |
| [![AnRen · 双手握枪待机](Docs/actions/pistol-idle.webp)](Docs/actions/pistol-idle.mp4) | 双脚固定，观察锁骨和手臂随呼吸的微动。<br><br>`Pistol_Idle_Loop`<br><br>[特警试拍](Docs/actions/test-pistol-idle.mp4) |

### A02 向下瞄准

| AnRen · [MP4](Docs/actions/aim-down.mp4) · 原片 0.20 秒 | 四人通用 · 新版站姿 |
| :--- | :--- |
| [![AnRen · 向下瞄准](Docs/actions/aim-down.webp)](Docs/actions/aim-down.mp4) | 枪口向下，观察双臂随肩部降低。<br><br>`Pistol_Aim_Down`<br><br>[特警试拍](Docs/actions/test-aim-down.mp4) |

### A03 平瞄

| AnRen · [MP4](Docs/actions/aim-level.mp4) · 原片 0.20 秒 | 四人通用 · 新版站姿 |
| :--- | :--- |
| [![AnRen · 平瞄](Docs/actions/aim-level.webp)](Docs/actions/aim-level.mp4) | 从下瞄回到水平，观察肩部抬起和双脚接地。<br><br>`Pistol_Aim_Neutral`<br><br>[上瞄后复瞄](Docs/actions/return.mp4) · [特警试拍](Docs/actions/test-aim-level.mp4) |

### A04 射击与后坐

| AnRen · [MP4](Docs/actions/pistol-shot.mp4) · 原片 0.67 秒 | 四人通用 · 新版站姿 |
| :--- | :--- |
| [![AnRen · 射击与后坐](Docs/actions/pistol-shot.webp)](Docs/actions/pistol-shot.mp4) | 枪口上跳后回落，展示手臂和手腕的响应。<br><br>`Pistol_Shoot`<br><br>[再次射击](Docs/actions/again.mp4) · [特警试拍](Docs/actions/test-pistol-shot.mp4) |

### A05 手枪换弹

| AnRen · [MP4](Docs/actions/pistol-reload.mp4) · 原片 1.70 秒 | 四人通用 · 新版站姿 |
| :--- | :--- |
| [![AnRen · 手枪换弹](Docs/actions/pistol-reload.webp)](Docs/actions/pistol-reload.mp4) | 右手维持握枪，左手离开握把配合装填，再回到支撑位。<br><br>`Pistol_Reload`<br><br>[特警试拍](Docs/actions/test-pistol-reload.mp4) |

### A06 向上瞄准

| AnRen · [MP4](Docs/actions/aim-up.mp4) · 原片 0.20 秒 | 四人通用 · 新版站姿 |
| :--- | :--- |
| [![AnRen · 向上瞄准](Docs/actions/aim-up.webp)](Docs/actions/aim-up.mp4) | 从换弹末尾向上举枪，观察肩肘联动。<br><br>`Pistol_Aim_Up`<br><br>[特警试拍](Docs/actions/test-aim-up.mp4) |

[返回目录](#目录)

## B 步枪警戒与蹲行

Gign、Gsg9、HarperLane 和 AnRen 都有这组步枪动作。比较转身时的支撑脚，以及下蹲、起身时的重心变化。

### B01 站姿警戒

| Gign · [MP4](Docs/actions/rifle-ready.mp4) · 原片 0.90 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 站姿警戒](Docs/actions/rifle-ready.webp)](Docs/actions/rifle-ready.mp4) | 枪托抵肩，双脚错开，保持枪口方向。<br><br>`Rifle/Stand_Idle_Loop` |

### B02 向右转 90°

| Gsg9 · [MP4](Docs/actions/turn-right.mp4) · 原片 1.30 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 向右转 90°](Docs/actions/turn-right.webp)](Docs/actions/turn-right.mp4) | 留意支撑脚和迈步脚如何交换。<br><br>`Rifle/Stand_Turn_090_R` |

### B03 向左转 90°

| Gsg9 · [MP4](Docs/actions/turn-left.mp4) · 原片 1.23 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 向左转 90°](Docs/actions/turn-left.webp)](Docs/actions/turn-left.mp4) | 从侧身转回正面，观察躯干和枪口的跟随。<br><br>`Rifle/Stand_Turn_090_L` |

### B04 蹲下

| HarperLane · [MP4](Docs/actions/crouch.mp4) · 原片 1.07 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 蹲下](Docs/actions/crouch.webp)](Docs/actions/crouch.mp4) | 保持持枪姿势，髋部下降，膝盖弯曲。<br><br>`Rifle/Transition_Stand_to_Crouch` |

### B05 蹲姿警戒

| HarperLane · [MP4](Docs/actions/crouched.mp4) · 原片 0.70 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 蹲姿警戒](Docs/actions/crouched.webp)](Docs/actions/crouched.mp4) | 在低重心下稳住步枪，双脚不再前进。<br><br>`Rifle/Crouch_Idle_Loop` |

### B06 从蹲姿站起

| HarperLane · [MP4](Docs/actions/stand.mp4) · 原片 1.33 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 从蹲姿站起](Docs/actions/stand.webp)](Docs/actions/stand.mp4) | 双腿伸展，枪托随肩部回升。<br><br>`Rifle/Transition_Crouch_to_Stand` |

### B07 蹲姿起步

| AnRen · [MP4](Docs/actions/crouch-start.mp4) · 原片 1.20 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 蹲姿起步](Docs/actions/crouch-start.webp)](Docs/actions/crouch-start.mp4) | 左脚先迈出，保持身体低姿。<br><br>`Rifle/Crouch_Start_F_Lfoot` |

### B08 蹲行

| AnRen · [MP4](Docs/actions/crouch-walk.mp4) · 原片 1.07 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 蹲行](Docs/actions/crouch-walk.webp)](Docs/actions/crouch-walk.mp4) | 双腿交替推进，观察枪身的上下起伏。<br><br>`Rifle/Crouch_Loop_F` |

### B09 蹲行刹停

| AnRen · [MP4](Docs/actions/crouch-stop.mp4) · 原片 1.70 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 蹲行刹停](Docs/actions/crouch-stop.webp)](Docs/actions/crouch-stop.mp4) | 吸收前冲惯性，停下后维持蹲姿。<br><br>`Rifle/Crouch_Stop_F_Lfoot` |

[返回目录](#目录)

## C 步枪加速与翻越

先看步行到冲刺，再看从跑动跨越到刹停。跨越样片使用预先安排的箱体和路线。

### C01 持步枪起步

| Gign · [MP4](Docs/actions/walk-start.mp4) · 原片 1.10 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 持步枪起步](Docs/actions/walk-start.webp)](Docs/actions/walk-start.mp4) | 从原地迈出左脚，进入步行。<br><br>`Rifle/Walk_Start_F_Lfoot` |

### C02 步行转跑步

| Gign · [MP4](Docs/actions/walk-run.mp4) · 原片 1.57 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 步行转跑步](Docs/actions/walk-run.webp)](Docs/actions/walk-run.mp4) | 身体前倾，步频和步幅同时变化。<br><br>`Rifle/Transition_Walk_to_Run_Lfoot` |

### C03 跑步转冲刺

| Gign · [MP4](Docs/actions/run-sprint.mp4) · 原片 1.37 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 跑步转冲刺](Docs/actions/run-sprint.webp)](Docs/actions/run-sprint.mp4) | 加速时步枪离开原来的警戒高度。<br><br>`Rifle/Transition_Run_to_Sprint_Lfoot` |

### C04 全速冲刺

| Gign · [MP4](Docs/actions/sprint.mp4) · 原片 0.63 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 全速冲刺](Docs/actions/sprint.webp)](Docs/actions/sprint.mp4) | 观察腾空、落脚和摆臂的节奏。<br><br>`Rifle/Sprint_Loop_F` |

### C05 冲刺急停

| Gign · [MP4](Docs/actions/sprint-stop.mp4) · 原片 1.97 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 冲刺急停](Docs/actions/sprint-stop.webp)](Docs/actions/sprint-stop.mp4) | 跨步制动，躯干回正，恢复持枪站姿。<br><br>`Rifle/Sprint_Stop_F_Lfoot` |

### C06 持步枪起跑

| Gsg9 · [MP4](Docs/actions/run-start.mp4) · 原片 1.30 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 持步枪起跑](Docs/actions/run-start.webp)](Docs/actions/run-start.mp4) | 以左脚启动，直接进入跑动。<br><br>`Rifle/Run_Start_F_Lfoot` |

### C07 跑动跨越装备箱

| Gsg9 · [MP4](Docs/actions/vault.mp4) · 原片 1.50 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 跑动跨越装备箱](Docs/actions/vault.webp)](Docs/actions/vault.mp4) | 观察起跳、收腿、越过箱体和落脚。此处使用固定路线。<br><br>`Rifle/Traversal_Hurdle_1_0_run_F_Lfoot` |

### C08 落地后减速

| Gsg9 · [MP4](Docs/actions/run-stop.mp4) · 原片 1.70 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 落地后减速](Docs/actions/run-stop.webp)](Docs/actions/run-stop.mp4) | 右脚支撑，缩短步幅，恢复警戒。<br><br>`Rifle/Run_Stop_F_Rfoot` |

[返回目录](#目录)

## D 手枪横移与跑跳

这些片段保留移动中的抬脚与换步。注意区分原地转身、倒跑和跑动中反向。此组画面来自四角色转身修正版本，早于手枪肩部修正。

### D01 横移前待机

| HarperLane · [MP4](Docs/actions/lateral-ready.mp4) · 原片 0.63 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 横移前待机](Docs/actions/lateral-ready.webp)](Docs/actions/lateral-ready.mp4) | 这是侧移序列的起始姿势，和 A 组原地手枪待机使用不同片段。<br><br>`Pistol/Stand_Idle_Loop` |

### D02 向左起步

| HarperLane · [MP4](Docs/actions/lateral-start.mp4) · 原片 1.20 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 向左起步](Docs/actions/lateral-start.webp)](Docs/actions/lateral-start.mp4) | 视线和手枪朝前，左脚向侧面迈出。<br><br>`Pistol/Walk_Start_LL_Lfoot` |

### D03 侧步跟枪

| HarperLane · [MP4](Docs/actions/strafe.mp4) · 原片 0.87 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 侧步跟枪](Docs/actions/strafe.webp)](Docs/actions/strafe.mp4) | 持续向左平移，两手维持瞄准方向。<br><br>`Pistol/Walk_Loop_LL` |

### D04 侧移停步

| HarperLane · [MP4](Docs/actions/strafe-stop.mp4) · 原片 1.37 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 侧移停步](Docs/actions/strafe-stop.webp)](Docs/actions/strafe-stop.mp4) | 右脚接住重心，结束侧移。<br><br>`Pistol/Walk_Stop_LL_Rfoot` |

### D05 左转 180°

| AnRen · [MP4](Docs/actions/turn-around.mp4) · 原片 1.33 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 左转 180°](Docs/actions/turn-around.webp)](Docs/actions/turn-around.mp4) | 观察髋部转动、靴子转向和上身跟枪。<br><br>`Pistol/Stand_Turn_180_L` |

### D06 持手枪起跑

| Gsg9 · [MP4](Docs/actions/pistol-run.mp4) · 原片 1.17 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 持手枪起跑](Docs/actions/pistol-run.webp)](Docs/actions/pistol-run.mp4) | 右脚启动，持枪向前加速。<br><br>`Pistol/Run_Start_F_Rfoot` |

### D07 前冲急停反向

| Gsg9 · [MP4](Docs/actions/pivot.mp4) · 原片 1.43 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 前冲急停反向](Docs/actions/pivot.webp)](Docs/actions/pivot.mp4) | 右脚制动后向后移动，枪口仍朝原方向。<br><br>`Pistol/Run_Pivot_F_B_Rfoot` |

### D08 倒跑

| Gsg9 · [MP4](Docs/actions/backpedal.mp4) · 原片 0.70 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 倒跑](Docs/actions/backpedal.webp)](Docs/actions/backpedal.mp4) | 躯干朝前，脚步连续向后。<br><br>`Pistol/Run_Loop_B` |

### D09 后退停稳

| Gsg9 · [MP4](Docs/actions/back-stop.mp4) · 原片 1.37 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 后退停稳](Docs/actions/back-stop.webp)](Docs/actions/back-stop.mp4) | 收住后退惯性，恢复稳定重心。<br><br>`Pistol/Run_Stop_B_Rfoot` |

### D10 跳跃前助跑

| AnRen · [MP4](Docs/actions/approach.mp4) · 原片 0.77 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 跳跃前助跑](Docs/actions/approach.webp)](Docs/actions/approach.mp4) | 观察连续跑动时双臂和步伐的配合。<br><br>`Pistol/Run_Loop_F` |

### D11 跑动起跳

| AnRen · [MP4](Docs/actions/leap.mp4) · 原片 1.03 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 跑动起跳](Docs/actions/leap.webp)](Docs/actions/leap.mp4) | 左脚蹬地，身体向前上方腾空。<br><br>`Pistol/Jump_F_Start_Run_Lfoot` |

### D12 轻落地接跑

| AnRen · [MP4](Docs/actions/land.mp4) · 原片 1.00 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 轻落地接跑](Docs/actions/land.webp)](Docs/actions/land.mp4) | 右脚先接地，屈膝缓冲后继续跑动。<br><br>`Pistol/Jump_F_Land_Run_Light_Rfoot` |

[返回目录](#目录)

## E 日常与交互

Gign 和 Gsg9 用男性步态，HarperLane 和 AnRen 用女性步态。走、跑、冲刺、蹲行分别使用两套 Mixamo 源动作。脚步按每个角色的腿长和鞋底重算，站立和蹲姿使用同一对落脚点。其余日常交互保留 UAL 版本。坐、卧和下蹲都拆成进入、保持和退出，方便单独调用。

### E01 空手自然站立

| AnRen · [MP4](Docs/actions/cast-relaxed.mp4) · 原片 2.53 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Relaxed.fbx) |
| :--- | :--- |
| [![AnRen · 空手自然站立](Docs/actions/cast-relaxed.webp)](Docs/actions/cast-relaxed.mp4) | 双手自然垂在身侧，保留呼吸与重心微调。与 F06 受击后的短暂停顿分开使用。<br><br>`Relaxed` |

### E02 空手行走

四人适用 · 3.43 秒 · `Walk_Loop`。自然步行，比较落脚宽度、摆臂和肩髋转动。

| 男性 · Gign · [MP4](Docs/actions/cast-walk-loop.mp4) · [FBX](Animations/CAST/Gign/Walk_Loop.fbx) | 女性 · AnRen · [MP4](Docs/actions/cast-walk-loop-alt.mp4) · [FBX](Animations/CAST/AnRen/Walk_Loop.fbx) |
| :--- | :--- |
| [![Gign · 空手行走](Docs/actions/cast-walk-loop.webp)](Docs/actions/cast-walk-loop.mp4) | [![AnRen · 空手行走](Docs/actions/cast-walk-loop-alt.webp)](Docs/actions/cast-walk-loop-alt.mp4) |
| Mixamo `Walking_21` | Mixamo `Walking_6` |

### E03 空手跑步

四人适用 · 3.23 秒 · `Jog_Fwd_Loop`。跑步时能看到前脚承重、后脚折叠和双脚腾空。

| 男性 · Gsg9 · [MP4](Docs/actions/cast-jog-fwd-loop.mp4) · [FBX](Animations/CAST/Gsg9/Jog_Fwd_Loop.fbx) | 女性 · HarperLane · [MP4](Docs/actions/cast-jog-fwd-loop-alt.mp4) · [FBX](Animations/CAST/HarperLane/Jog_Fwd_Loop.fbx) |
| :--- | :--- |
| [![Gsg9 · 空手跑步](Docs/actions/cast-jog-fwd-loop.webp)](Docs/actions/cast-jog-fwd-loop.mp4) | [![HarperLane · 空手跑步](Docs/actions/cast-jog-fwd-loop-alt.webp)](Docs/actions/cast-jog-fwd-loop-alt.mp4) |
| Mixamo `Running_6` | Mixamo `Run_Forward` |

### E04 空手冲刺

四人适用 · 3.03 秒 · `Sprint_Loop`。步频提高，抬膝和向后蹬地幅度加大。

| 男性 · Gign · [MP4](Docs/actions/cast-sprint-loop-alt.mp4) · [FBX](Animations/CAST/Gign/Sprint_Loop.fbx) | 女性 · HarperLane · [MP4](Docs/actions/cast-sprint-loop.mp4) · [FBX](Animations/CAST/HarperLane/Sprint_Loop.fbx) |
| :--- | :--- |
| [![Gign · 空手冲刺](Docs/actions/cast-sprint-loop-alt.webp)](Docs/actions/cast-sprint-loop-alt.mp4) | [![HarperLane · 空手冲刺](Docs/actions/cast-sprint-loop.webp)](Docs/actions/cast-sprint-loop.mp4) |
| Mixamo `Sprint` | Mixamo `Fast_Run` |

### E05 下蹲

| AnRen · [MP4](Docs/actions/cast-squat-down.mp4) · 原片 0.93 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Squat_Down.fbx) |
| :--- | :--- |
| [![AnRen · 下蹲](Docs/actions/cast-squat-down.webp)](Docs/actions/cast-squat-down.mp4) | 从自然站立向后屈髋屈膝，保持脚底贴地。<br><br>`Squat_Down` |

### E06 保持蹲姿

| Gign · [MP4](Docs/actions/cast-squat-hold.mp4) · 原片 2.97 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/Squat_Hold.fbx) |
| :--- | :--- |
| [![Gign · 保持蹲姿](Docs/actions/cast-squat-hold.webp)](Docs/actions/cast-squat-hold.mp4) | 屈膝保持低重心，两脚固定，双手放在膝前。<br><br>`Squat_Hold` |

### E07 空手蹲行

四人适用 · 2.83 秒 · `Squat_Walk`。压低重心交替迈步。原片的手势改为徒手平衡姿势。

| 男性 · Gsg9 · [MP4](Docs/actions/cast-squat-walk.mp4) · [FBX](Animations/CAST/Gsg9/Squat_Walk.fbx) | 女性 · HarperLane · [MP4](Docs/actions/cast-squat-walk-alt.mp4) · [FBX](Animations/CAST/HarperLane/Squat_Walk.fbx) |
| :--- | :--- |
| [![Gsg9 · 空手蹲行](Docs/actions/cast-squat-walk.webp)](Docs/actions/cast-squat-walk.mp4) | [![HarperLane · 空手蹲行](Docs/actions/cast-squat-walk-alt.webp)](Docs/actions/cast-squat-walk-alt.mp4) |
| Mixamo `Sneak_Walk` | Mixamo `Sneak_Walk_2` |

### E08 蹲姿站起

| HarperLane · [MP4](Docs/actions/cast-squat-up.mp4) · 原片 0.93 秒 | 四人通用 · [动画 FBX](Animations/CAST/HarperLane/Squat_Up.fbx) |
| :--- | :--- |
| [![HarperLane · 蹲姿站起](Docs/actions/cast-squat-up.webp)](Docs/actions/cast-squat-up.mp4) | 从低姿蹬地，伸膝回到自然站立。<br><br>`Squat_Up` |

### E09 坐下

| AnRen · [MP4](Docs/actions/cast-sitting-enter.mp4) · 原片 1.33 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Sitting_Enter.fbx) |
| :--- | :--- |
| [![AnRen · 坐下](Docs/actions/cast-sitting-enter.webp)](Docs/actions/cast-sitting-enter.mp4) | 先把脚收回座位前，再向后落座。预览使用约 45 厘米高的箱子。<br><br>`Sitting_Enter` |

### E10 坐姿休息

| Gign · [MP4](Docs/actions/cast-sitting-idle-loop.mp4) · 原片 1.70 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/Sitting_Idle_Loop.fbx) |
| :--- | :--- |
| [![Gign · 坐姿休息](Docs/actions/cast-sitting-idle-loop.webp)](Docs/actions/cast-sitting-idle-loop.mp4) | 坐稳后放松双臂，适合衔接坐下和离座。<br><br>`Sitting_Idle_Loop` |

### E11 坐着交谈

| Gsg9 · [MP4](Docs/actions/cast-sitting-talking-loop.mp4) · 原片 2.97 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gsg9/Sitting_Talking_Loop.fbx) |
| :--- | :--- |
| [![Gsg9 · 坐着交谈](Docs/actions/cast-sitting-talking-loop.webp)](Docs/actions/cast-sitting-talking-loop.mp4) | 保持坐姿，双手在身前配合说话做手势。<br><br>`Sitting_Talking_Loop` |

### E12 离座站起

| HarperLane · [MP4](Docs/actions/cast-sitting-exit.mp4) · 原片 1.07 秒 | 四人通用 · [动画 FBX](Animations/CAST/HarperLane/Sitting_Exit.fbx) |
| :--- | :--- |
| [![HarperLane · 离座站起](Docs/actions/cast-sitting-exit.webp)](Docs/actions/cast-sitting-exit.mp4) | 上身前倾，重心回到脚上再站直。<br><br>`Sitting_Exit` |

### E13 屈膝撑地躺下

| AnRen · [MP4](Docs/actions/cast-lie-down.mp4) · 原片 2.20 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Lie_Down.fbx) |
| :--- | :--- |
| [![AnRen · 屈膝撑地躺下](Docs/actions/cast-lie-down.webp)](Docs/actions/cast-lie-down.mp4) | 由地面起身片段反向重排、放慢，先屈膝，再以手撑地仰卧。<br><br>`Lie_Down` |

### E14 仰卧呼吸

| Gign · [MP4](Docs/actions/cast-lie-rest.mp4) · 原片 2.53 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/Lie_Rest.fbx) |
| :--- | :--- |
| [![Gign · 仰卧呼吸](Docs/actions/cast-lie-rest.webp)](Docs/actions/cast-lie-rest.mp4) | 保持仰卧，肩颈随呼吸小幅起伏。背部接触按各自网格校准。<br><br>`Lie_Rest` |

### E15 从地面起身

| Gsg9 · [MP4](Docs/actions/cast-laytoidle.mp4) · 原片 1.57 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gsg9/LayToIdle.fbx) |
| :--- | :--- |
| [![Gsg9 · 从地面起身](Docs/actions/cast-laytoidle.webp)](Docs/actions/cast-laytoidle.mp4) | 收腿、手臂支撑、转移重心，再站回原位。<br><br>`LayToIdle` |

### E16 站立交谈

| HarperLane · [MP4](Docs/actions/cast-idle-talking-loop.mp4) · 原片 2.97 秒 | 四人通用 · [动画 FBX](Animations/CAST/HarperLane/Idle_Talking_Loop.fbx) |
| :--- | :--- |
| [![HarperLane · 站立交谈](Docs/actions/cast-idle-talking-loop.webp)](Docs/actions/cast-idle-talking-loop.mp4) | 站在原地，前臂和手掌配合交谈。<br><br>`Idle_Talking_Loop` |

### E17 伸手交互

| AnRen · [MP4](Docs/actions/cast-interact.mp4) · 原片 2.03 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Interact.fbx) |
| :--- | :--- |
| [![AnRen · 伸手交互](Docs/actions/cast-interact.webp)](Docs/actions/cast-interact.mp4) | 单手向前探出再收回，可用于按钮或门把手。<br><br>`Interact` |

### E18 从桌面高度取物

| Gign · [MP4](Docs/actions/cast-pickup-table.mp4) · 原片 0.87 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/PickUp_Table.fbx) |
| :--- | :--- |
| [![Gign · 从桌面高度取物](Docs/actions/cast-pickup-table.webp)](Docs/actions/cast-pickup-table.mp4) | 身体稍向前倾，从腰部附近高度取回物品。未绑定实际道具。<br><br>`PickUp_Table` |

### E19 跪地检修

| Gsg9 · [MP4](Docs/actions/cast-fixing-kneeling.mp4) · 原片 5.23 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gsg9/Fixing_Kneeling.fbx) |
| :--- | :--- |
| [![Gsg9 · 跪地检修](Docs/actions/cast-fixing-kneeling.webp)](Docs/actions/cast-fixing-kneeling.mp4) | 从站立降到单膝支撑，双手操作后站起。<br><br>`Fixing_Kneeling` |

[返回目录](#目录)

## P 移动开火与装备

步枪与手枪各有步行、跑动、蹲行三种射击。枪口亮点标记开火帧，刀和手雷使用简化模型。时间从每条动画第 0 帧算起。

### P01 步枪步行开火

| HarperLane · [MP4](Docs/actions/cast-rifle-walk-fire.mp4) · 原片 3.43 秒 | 四人通用 · [动画 FBX](Animations/CAST/HarperLane/Rifle_Walk_Fire.fbx) |
| :--- | :--- |
| [![HarperLane · 步枪步行开火](Docs/actions/cast-rifle-walk-fire.webp)](Docs/actions/cast-rifle-walk-fire.mp4) | 步行时打出两组三连发，保持枪口朝前。<br><br>`Rifle_Walk_Fire` |

### P02 步枪跑动开火

| AnRen · [MP4](Docs/actions/cast-rifle-run-fire.mp4) · 原片 3.23 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Rifle_Run_Fire.fbx) |
| :--- | :--- |
| [![AnRen · 步枪跑动开火](Docs/actions/cast-rifle-run-fire.webp)](Docs/actions/cast-rifle-run-fire.mp4) | 跑动中短点射，肩部和枪身跟随步幅起伏。<br><br>`Rifle_Run_Fire` |

### P03 步枪蹲行开火

| Gign · [MP4](Docs/actions/cast-rifle-crouch-fire.mp4) · 原片 2.83 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/Rifle_Crouch_Fire.fbx) |
| :--- | :--- |
| [![Gign · 步枪蹲行开火](Docs/actions/cast-rifle-crouch-fire.webp)](Docs/actions/cast-rifle-crouch-fire.mp4) | 低姿向前推进时短点射。<br><br>`Rifle_Crouch_Fire` |

### P04 手枪步行开火

| Gsg9 · [MP4](Docs/actions/cast-pistol-walk-fire.mp4) · 原片 3.43 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gsg9/Pistol_Walk_Fire.fbx) |
| :--- | :--- |
| [![Gsg9 · 手枪步行开火](Docs/actions/cast-pistol-walk-fire.webp)](Docs/actions/cast-pistol-walk-fire.mp4) | 走路时分两次扣动扳机，枪口上跳后复位。<br><br>`Pistol_Walk_Fire` |

### P05 手枪跑动开火

| HarperLane · [MP4](Docs/actions/cast-pistol-run-fire.mp4) · 原片 3.23 秒 | 四人通用 · [动画 FBX](Animations/CAST/HarperLane/Pistol_Run_Fire.fbx) |
| :--- | :--- |
| [![HarperLane · 手枪跑动开火](Docs/actions/cast-pistol-run-fire.webp)](Docs/actions/cast-pistol-run-fire.mp4) | 跨步中连续两次单发，保留跑步腾空。<br><br>`Pistol_Run_Fire` |

### P06 手枪蹲行开火

| AnRen · [MP4](Docs/actions/cast-pistol-crouch-fire.mp4) · 原片 2.83 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Pistol_Crouch_Fire.fbx) |
| :--- | :--- |
| [![AnRen · 手枪蹲行开火](Docs/actions/cast-pistol-crouch-fire.webp)](Docs/actions/cast-pistol-crouch-fire.mp4) | 保持低姿，前进途中两次单发。<br><br>`Pistol_Crouch_Fire` |

### P07 跨步投掷手雷

| Gign · [MP4](Docs/actions/cast-grenade-throw.mp4) · 原片 1.37 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/Grenade_Throw.fbx) |
| :--- | :--- |
| [![Gign · 跨步投掷手雷](Docs/actions/cast-grenade-throw.webp)](Docs/actions/cast-grenade-throw.mp4) | 右手持雷，跨步引臂，第 10 帧离手，随后沿抛物线飞出。原地空手示范见 F05。<br><br>`Grenade_Throw` |

### P08 持刀斜斩

| Gsg9 · [MP4](Docs/actions/cast-knife-cut.mp4) · 原片 1.43 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gsg9/Knife_Cut.fbx) |
| :--- | :--- |
| [![Gsg9 · 持刀斜斩](Docs/actions/cast-knife-cut.webp)](Docs/actions/cast-knife-cut.mp4) | 从低处斜向上挥刀，再收势。建议接触窗口为第 6 至 8 帧。<br><br>`Knife_Cut` |

### P09 持刀反向回斩

| HarperLane · [MP4](Docs/actions/cast-knife-return.mp4) · 原片 1.60 秒 | 四人通用 · [动画 FBX](Animations/CAST/HarperLane/Knife_Return.fbx) |
| :--- | :--- |
| [![HarperLane · 持刀反向回斩](Docs/actions/cast-knife-return.webp)](Docs/actions/cast-knife-return.mp4) | 由另一侧挥回，带动腰部旋转。建议接触窗口为第 6 至 9 帧。<br><br>`Knife_Return` |

[返回目录](#目录)

## Q 死亡变体

加上 [F09 原有倒地](#f09-失去支撑倒地)，共四种全身死亡表现。后摔取自击退动作，前扑和侧倒在受击后加入手工关键姿势。

### Q01 受冲击向后摔落

| AnRen · [MP4](Docs/actions/cast-death-blast.mp4) · 原片 1.97 秒 | 四人通用 · [动画 FBX](Animations/CAST/AnRen/Death_Blast.fbx) |
| :--- | :--- |
| [![AnRen · 受冲击向后摔落](Docs/actions/cast-death-blast.webp)](Docs/actions/cast-death-blast.mp4) | 受冲击后向后腾空，触地回弹，双臂落在身体两侧。<br><br>`Death_Blast` |

### Q02 双膝跪地后前扑

| Gign · [MP4](Docs/actions/cast-death-front.mp4) · 原片 1.80 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gign/Death_Front.fbx) |
| :--- | :--- |
| [![Gign · 双膝跪地后前扑](Docs/actions/cast-death-front.webp)](Docs/actions/cast-death-front.mp4) | 双膝先着地，再以双臂缓冲，最后俯卧。<br><br>`Death_Front` |

### Q03 失衡侧倒

| Gsg9 · [MP4](Docs/actions/cast-death-side.mp4) · 原片 1.67 秒 | 四人通用 · [动画 FBX](Animations/CAST/Gsg9/Death_Side.fbx) |
| :--- | :--- |
| [![Gsg9 · 失衡侧倒](Docs/actions/cast-death-side.webp)](Docs/actions/cast-death-side.mp4) | 重心移向一侧，髋部先着地，上身随后侧卧。<br><br>`Death_Side` |

[返回目录](#目录)

## R 角色专属警戒

四条均为 GaspFix 手枪站姿变化。每人保留通用持枪待机，额外分配一个警戒片段。可以在 [角色配置](Tools/cast_library.py) 中改派。

### R01 Gign 手枪警戒

| Gign · [MP4](Docs/actions/cast-stand-idle-break-v01.mp4) · 原片 4.77 秒 | Gign 专属 · [动画 FBX](Animations/CAST/Gign/Stand_Idle_Break_v01.fbx) |
| :--- | :--- |
| [![Gign · Gign 手枪警戒](Docs/actions/cast-stand-idle-break-v01.webp)](Docs/actions/cast-stand-idle-break-v01.mp4) | 小幅调整双手高度，枪口保持大致朝前。<br><br>`Stand_Idle_Break_v01` |

### R02 Gsg9 手枪警戒

| Gsg9 · [MP4](Docs/actions/cast-stand-idle-break-v04.mp4) · 原片 7.83 秒 | Gsg9 专属 · [动画 FBX](Animations/CAST/Gsg9/Stand_Idle_Break_v04.fbx) |
| :--- | :--- |
| [![Gsg9 · Gsg9 手枪警戒](Docs/actions/cast-stand-idle-break-v04.webp)](Docs/actions/cast-stand-idle-break-v04.mp4) | 持枪时转动上身，侧向调整重心再回正。<br><br>`Stand_Idle_Break_v04` |

### R03 HarperLane 手枪警戒

| HarperLane · [MP4](Docs/actions/cast-stand-idle-break-v03.mp4) · 原片 5.07 秒 | HarperLane 专属 · [动画 FBX](Animations/CAST/HarperLane/Stand_Idle_Break_v03.fbx) |
| :--- | :--- |
| [![HarperLane · HarperLane 手枪警戒](Docs/actions/cast-stand-idle-break-v03.webp)](Docs/actions/cast-stand-idle-break-v03.mp4) | 双手带枪横向扫视，随后收回到正前。<br><br>`Stand_Idle_Break_v03` |

### R04 AnRen 手枪警戒

| AnRen · [MP4](Docs/actions/cast-stand-idle-break-v06.mp4) · 原片 6.97 秒 | AnRen 专属 · [动画 FBX](Animations/CAST/AnRen/Stand_Idle_Break_v06.fbx) |
| :--- | :--- |
| [![AnRen · AnRen 手枪警戒](Docs/actions/cast-stand-idle-break-v06.webp)](Docs/actions/cast-stand-idle-break-v06.mp4) | 上身明显侧倾观察，再回到持枪警戒姿势。<br><br>`Stand_Idle_Break_v06` |

[返回目录](#目录)

## F 徒手、投掷与受击

四人都已做过全身动作展示。刺拳和过肩投掷展示身体动作，游戏里实际使用刀和手雷的画面见 [N 组](#n-刀与手雷)。

### F01 前手刺拳

| Gign · [MP4](Docs/actions/jab.mp4) · 原片 0.90 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 前手刺拳](Docs/actions/jab.webp)](Docs/actions/jab.mp4) | 前手快速探出再收回。<br><br>`Punch_Jab`<br><br>[特警试拍](Docs/actions/test-jab.mp4) |

### F02 后手直拳

| Gign · [MP4](Docs/actions/cross.mp4) · 原片 1.03 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gign · 后手直拳](Docs/actions/cross.webp)](Docs/actions/cross.mp4) | 躯干旋转带动后手向前出拳。<br><br>`Punch_Cross`<br><br>[特警试拍](Docs/actions/test-cross.mp4) |

### F03 勾拳

| HarperLane · [MP4](Docs/actions/hook.mp4) · 原片 0.50 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 勾拳](Docs/actions/hook.webp)](Docs/actions/hook.mp4) | 拳头沿弧线横向打出。<br><br>`Melee_Hook` |

### F04 勾拳收势

| HarperLane · [MP4](Docs/actions/recover.mp4) · 原片 0.63 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![HarperLane · 勾拳收势](Docs/actions/recover.webp)](Docs/actions/recover.mp4) | 接续勾拳，手臂撤回，躯干回正。<br><br>`Melee_Hook_Rec` |

### F05 过肩投掷

| Gsg9 · [MP4](Docs/actions/overhand.mp4) · 原片 1.37 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![Gsg9 · 过肩投掷](Docs/actions/overhand.webp)](Docs/actions/overhand.mp4) | 抬臂、引手、向前挥出。这里只展示空手动作。<br><br>`OverhandThrow`<br><br>[特警试拍](Docs/actions/test-overhand.mp4) |

### F06 徒手待机

| AnRen · [MP4](Docs/actions/unarmed.mp4) · 原片 0.63 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 徒手待机](Docs/actions/unarmed.webp)](Docs/actions/unarmed.mp4) | 放松站立，也用于两次受击后恢复平衡。<br><br>`Idle_Loop`<br><br>[胸部受击后站稳](Docs/actions/steady.mp4) · [头部受击后恢复](Docs/actions/balance.mp4) · [特警试拍](Docs/actions/test-unarmed.mp4) |

### F07 胸部受击

| AnRen · [MP4](Docs/actions/chest.mp4) · 原片 0.37 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 胸部受击](Docs/actions/chest.webp)](Docs/actions/chest.mp4) | 上身受力后仰，双臂随之摆动。<br><br>`Hit_Chest` |

### F08 头部受击

| AnRen · [MP4](Docs/actions/head.mp4) · 原片 0.47 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 头部受击](Docs/actions/head.webp)](Docs/actions/head.mp4) | 头颈和上身出现短促的后仰。<br><br>`Hit_Head`<br><br>[特警试拍](Docs/actions/test-head.mp4) |

### F09 失去支撑倒地

| AnRen · [MP4](Docs/actions/fall.mp4) · 原片 2.43 秒 | 四人通用 · 共用动作源 |
| :--- | :--- |
| [![AnRen · 失去支撑倒地](Docs/actions/fall.webp)](Docs/actions/fall.mp4) | 观察从站立到触地的全过程，属于预制动画。<br><br>`Death01` |

[返回目录](#目录)

## G 公路特警实战

在 Ridge 地图内录制。为拍到完整的停步观察，演示副本从观察状态开始，随后恢复巡逻。正式对局从巡逻开始。下面按实战中的状态分段。

### G01 停步观察

| 公路特警 · [MP4](Docs/actions/npc-scan.mp4) · 原片 1.90 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 停步观察](Docs/actions/npc-scan.webp)](Docs/actions/npc-scan.mp4) | 在原地保持警戒，视线丢失时会进入此状态。<br><br>`Scan` |

### G02 巡逻步行

| 公路特警 · [MP4](Docs/actions/npc-patrol.mp4) · 原片 1.10 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 巡逻步行](Docs/actions/npc-patrol.webp)](Docs/actions/npc-patrol.mp4) | 沿公路短距离步行，接近路线端点时会停下。<br><br>`Patrol` |

### G03 加速追击

| 公路特警 · [MP4](Docs/actions/npc-chase.mp4) · 原片 0.93 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 加速追击](Docs/actions/npc-chase.webp)](Docs/actions/npc-chase.mp4) | 发现玩家后转身并加速靠近，失去视线会前往最后目击点。<br><br>`Chase` |

### G04 举枪接敌

| 公路特警 · [MP4](Docs/actions/npc-raise.mp4) · 原片 0.60 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 举枪接敌](Docs/actions/npc-raise.webp)](Docs/actions/npc-raise.mp4) | 从行进姿势收步、抬枪，准备射击。<br><br>`Raise` |

### G05 站姿点射

| 公路特警 · [MP4](Docs/actions/npc-burst.mp4) · 原片 0.90 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 站姿点射](Docs/actions/npc-burst.webp)](Docs/actions/npc-burst.mp4) | 站立连续射击三次，观察枪口后坐和恢复。<br><br>`Burst` |

### G06 屈膝下沉

| 公路特警 · [MP4](Docs/actions/npc-kneel.mp4) · 原片 0.53 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 屈膝下沉](Docs/actions/npc-kneel.webp)](Docs/actions/npc-kneel.mp4) | 第一组三发后降低身位，枪口仍锁定玩家。<br><br>`Kneel` |

### G07 低姿点射

| 公路特警 · [MP4](Docs/actions/npc-low.mp4) · 原片 0.97 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 低姿点射](Docs/actions/npc-low.webp)](Docs/actions/npc-low.mp4) | 保持低姿，打出本轮剩余三发。<br><br>`LowBurst` |

### G08 从低姿起身

| 公路特警 · [MP4](Docs/actions/npc-stand.mp4) · 原片 0.53 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 从低姿起身](Docs/actions/npc-stand.webp)](Docs/actions/npc-stand.mp4) | 空仓后恢复站姿，再进入换弹。使用下蹲片段的反向采样。<br><br>`Stand` |

### G09 步枪换弹

| 公路特警 · [MP4](Docs/actions/npc-reload.mp4) · 原片 2.07 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 步枪换弹](Docs/actions/npc-reload.webp)](Docs/actions/npc-reload.mp4) | 左手离开护木完成装填，约两秒后恢复射击。<br><br>`Reload` |

### G10 中弹硬直

| 公路特警 · [MP4](Docs/actions/npc-hurt.mp4) · 原片 0.50 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 中弹硬直](Docs/actions/npc-hurt.webp)](Docs/actions/npc-hurt.mp4) | 未致命的一次命中会打断射击，随后重新判断目标。<br><br>`Hurt` |

### G11 中弹倒地

| 公路特警 · [MP4](Docs/actions/npc-fall.mp4) · 原片 2.57 秒 | 公路特警专用 · 实战 AI |
| :--- | :--- |
| [![公路特警 · 中弹倒地](Docs/actions/npc-fall.webp)](Docs/actions/npc-fall.mp4) | 生命耗尽后停止攻击和碰撞，倒地后停在末帧。<br><br>`Fall` |

[返回目录](#目录)

## H 特警独立试拍

以下三个动作只在特警试拍副本里演示过。其余十一段试拍与四人动作同源，放在 [A 组](#a-手枪站姿与操作) 和 [F 组](#f-徒手投掷与受击) 的「特警试拍」链接里。正式对局中的特警使用步枪。

### H01 空手蹲姿待机

| 特警试拍版 · [MP4](Docs/actions/test-ready.mp4) · 原片 0.57 秒 | 特警试拍版专用 · 未接入实战 |
| :--- | :--- |
| [![特警试拍版 · 空手蹲姿待机](Docs/actions/test-ready.webp)](Docs/actions/test-ready.mp4) | 手枪段转到蹲姿，观察重心下降。此处没有收枪过渡。<br><br>`Crouch_Idle_Loop` |

### H02 空手蹲行

| 特警试拍版 · [MP4](Docs/actions/test-creep.mp4) · 原片 2.00 秒 | 特警试拍版专用 · 未接入实战 |
| :--- | :--- |
| [![特警试拍版 · 空手蹲行](Docs/actions/test-creep.webp)](Docs/actions/test-creep.mp4) | 屈膝向前移动，双手不持步枪。<br><br>`Crouch_Fwd_Loop` |

### H03 被击退倒地

| 特警试拍版 · [MP4](Docs/actions/test-knockback.mp4) · 原片 0.83 秒 | 特警试拍版专用 · 未接入实战 |
| :--- | :--- |
| [![特警试拍版 · 被击退倒地](Docs/actions/test-knockback.webp)](Docs/actions/test-knockback.mp4) | 受力后向后退倒，和实战特警的倒地是不同动作。<br><br>`Hit_Knockback` |

[返回目录](#目录)

## J 第一人称移动与反馈

镜头代表玩家本人。移动、环视和跳跃作用于玩家控制器与角色，受击通过画面和生命值反馈。

### J01 环视

| 玩家视角 · [MP4](Docs/actions/fp-look.mp4) · 原片 1.13 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 环视](Docs/actions/fp-look.webp)](Docs/actions/fp-look.mp4) | 鼠标左右和上下移动，观察视野转动。 |

### J02 向前移动

| 玩家视角 · [MP4](Docs/actions/fp-forward.mp4) · 原片 0.90 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 向前移动](Docs/actions/fp-forward.webp)](Docs/actions/fp-forward.mp4) | 按 W 前进，手臂随步伐摆动。 |

### J03 向后移动

| 玩家视角 · [MP4](Docs/actions/fp-backward.mp4) · 原片 0.97 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 向后移动](Docs/actions/fp-backward.webp)](Docs/actions/fp-backward.mp4) | 按 S 退回，观察地面和枪口的相对运动。 |

### J04 向右横移

| 玩家视角 · [MP4](Docs/actions/fp-strafe-right.mp4) · 原片 0.70 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 向右横移](Docs/actions/fp-strafe-right.webp)](Docs/actions/fp-strafe-right.mp4) | 按 D 平移，枪口仍指向前方。 |

### J05 向左横移

| 玩家视角 · [MP4](Docs/actions/fp-strafe-left.mp4) · 原片 0.87 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 向左横移](Docs/actions/fp-strafe-left.webp)](Docs/actions/fp-strafe-left.mp4) | 按 A 返回，松键时身体减速。 |

### J06 起跳与落地

| 玩家视角 · [MP4](Docs/actions/fp-jump.mp4) · 原片 1.33 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 起跳与落地](Docs/actions/fp-jump.webp)](Docs/actions/fp-jump.mp4) | 按空格起跳，留意地平线升降和落地回稳。 |

### J07 切换装备

| 玩家视角 · [MP4](Docs/actions/fp-swap.mp4) · 原片 0.90 秒 | 玩家通用 · 五个装备槽 |
| :--- | :--- |
| [![玩家视角 · 切换装备](Docs/actions/fp-swap.webp)](Docs/actions/fp-swap.mp4) | 数字键 1–5 换装。示例从步枪切到手枪，枪身先下沉再抬起。 |

### J08 中弹反馈

| 玩家视角 · [MP4](Docs/actions/fp-hurt.mp4) · 原片 0.97 秒 | 玩家通用 · 视效反馈 |
| :--- | :--- |
| [![玩家视角 · 中弹反馈](Docs/actions/fp-hurt.webp)](Docs/actions/fp-hurt.mp4) | 观察画面泛红和左下角生命值下降。生命归零后重载地图。<br><br>`ReceiveRound` |

[返回目录](#目录)

## K 第一人称步枪

按 1 选择 R-7 自动步枪。双手、枪身和弹匣由第一人称 Patrol 骨架驱动。弹匣容量 30 发。

### K01 步枪持握待机

| 玩家视角 · [MP4](Docs/actions/fp-rifle-idle.mp4) · 原片 0.97 秒 | 玩家专用 · Patrol 步枪骨架 |
| :--- | :--- |
| [![玩家视角 · 步枪持握待机](Docs/actions/fp-rifle-idle.webp)](Docs/actions/fp-rifle-idle.mp4) | 不按射击键，观察双手和瞄具随呼吸轻摆。 |

### K02 步枪举瞄

| 玩家视角 · [MP4](Docs/actions/fp-rifle-ads.mp4) · 原片 0.87 秒 | 玩家专用 · Patrol 步枪骨架 |
| :--- | :--- |
| [![玩家视角 · 步枪举瞄](Docs/actions/fp-rifle-ads.webp)](Docs/actions/fp-rifle-ads.mp4) | 按住右键，红点移到屏幕中心。 |

### K03 步枪放低

| 玩家视角 · [MP4](Docs/actions/fp-rifle-lower.mp4) · 原片 0.47 秒 | 玩家专用 · Patrol 步枪骨架 |
| :--- | :--- |
| [![玩家视角 · 步枪放低](Docs/actions/fp-rifle-lower.webp)](Docs/actions/fp-rifle-lower.mp4) | 松开右键，视野恢复，步枪回到腰射位置。 |

### K04 步枪单发

| 玩家视角 · [MP4](Docs/actions/fp-rifle-shot.mp4) · 原片 0.50 秒 | 玩家专用 · Patrol 步枪骨架 |
| :--- | :--- |
| [![玩家视角 · 步枪单发](Docs/actions/fp-rifle-shot.webp)](Docs/actions/fp-rifle-shot.mp4) | 轻点左键，观察枪口闪光和后坐回正。 |

### K05 步枪瞄准连射

| 玩家视角 · [MP4](Docs/actions/fp-rifle-auto.mp4) · 原片 0.93 秒 | 玩家专用 · Patrol 步枪骨架 |
| :--- | :--- |
| [![玩家视角 · 步枪瞄准连射](Docs/actions/fp-rifle-auto.webp)](Docs/actions/fp-rifle-auto.mp4) | 按住右键举瞄，再按住左键，观察连续后坐。 |

### K06 步枪换弹

| 玩家视角 · [MP4](Docs/actions/fp-rifle-reload.mp4) · 原片 2.33 秒 | 玩家专用 · Patrol 步枪骨架 |
| :--- | :--- |
| [![玩家视角 · 步枪换弹](Docs/actions/fp-rifle-reload.webp)](Docs/actions/fp-rifle-reload.mp4) | 按 R，左手取下旧弹匣、送入弹匣，随后恢复握持。 |

[返回目录](#目录)

## L 第一人称手枪

按 2 选择 K-9 半自动手枪。弹匣容量 15 发。这里展示玩家所见的枪身和套筒运动。第三人称的双手持枪动作见 [A 组](#a-手枪站姿与操作)。

### L01 手枪拔出与持握

| 玩家视角 · [MP4](Docs/actions/fp-pistol-draw.mp4) · 原片 0.80 秒 | 玩家专用 · K-9 手枪 |
| :--- | :--- |
| [![玩家视角 · 手枪拔出与持握](Docs/actions/fp-pistol-draw.webp)](Docs/actions/fp-pistol-draw.mp4) | 按 2 切到手枪，枪身从画面下方抬起。 |

### L02 手枪腰射

| 玩家视角 · [MP4](Docs/actions/fp-pistol-hip.mp4) · 原片 0.57 秒 | 玩家专用 · K-9 手枪 |
| :--- | :--- |
| [![玩家视角 · 手枪腰射](Docs/actions/fp-pistol-hip.webp)](Docs/actions/fp-pistol-hip.mp4) | 轻点左键，观察套筒后移和枪口上扬。 |

### L03 手枪举瞄

| 玩家视角 · [MP4](Docs/actions/fp-pistol-ads.mp4) · 原片 0.50 秒 | 玩家专用 · K-9 手枪 |
| :--- | :--- |
| [![玩家视角 · 手枪举瞄](Docs/actions/fp-pistol-ads.webp)](Docs/actions/fp-pistol-ads.mp4) | 按住右键，使手枪对准画面中央。 |

### L04 手枪连续点射

| 玩家视角 · [MP4](Docs/actions/fp-pistol-double.mp4) · 原片 0.73 秒 | 玩家专用 · K-9 手枪 |
| :--- | :--- |
| [![玩家视角 · 手枪连续点射](Docs/actions/fp-pistol-double.webp)](Docs/actions/fp-pistol-double.mp4) | 每次按下左键发射一枪，画面中连续扣动两次。 |

### L05 手枪放低

| 玩家视角 · [MP4](Docs/actions/fp-pistol-lower.mp4) · 原片 0.40 秒 | 玩家专用 · K-9 手枪 |
| :--- | :--- |
| [![玩家视角 · 手枪放低](Docs/actions/fp-pistol-lower.webp)](Docs/actions/fp-pistol-lower.mp4) | 松开右键，手枪从瞄准位退回。 |

### L06 手枪装填

| 玩家视角 · [MP4](Docs/actions/fp-pistol-mag.mp4) · 原片 2.03 秒 | 玩家专用 · K-9 手枪 |
| :--- | :--- |
| [![玩家视角 · 手枪装填](Docs/actions/fp-pistol-mag.webp)](Docs/actions/fp-pistol-mag.mp4) | 按 R，枪身侧倾后恢复。此处使用整枪位移。 |

[返回目录](#目录)

## M 第一人称狙击枪

按 4 选择 S-4 狙击枪。弹匣容量 5 发。注意比较镜外射击和开镜射击后的视野变化。

### M01 狙击枪取出与持握

| 玩家视角 · [MP4](Docs/actions/fp-sniper-ready.mp4) · 原片 1.43 秒 | 玩家专用 · S-4 狙击枪 |
| :--- | :--- |
| [![玩家视角 · 狙击枪取出与持握](Docs/actions/fp-sniper-ready.webp)](Docs/actions/fp-sniper-ready.mp4) | 按 4 切换到狙击枪，镜身和托枪手进入视野。 |

### M02 狙击枪腰射

| 玩家视角 · [MP4](Docs/actions/fp-sniper-hip.mp4) · 原片 0.60 秒 | 玩家专用 · S-4 狙击枪 |
| :--- | :--- |
| [![玩家视角 · 狙击枪腰射](Docs/actions/fp-sniper-hip.webp)](Docs/actions/fp-sniper-hip.mp4) | 在镜外按左键，观察开火与枪身偏转。 |

### M03 狙击枪射后复位

| 玩家视角 · [MP4](Docs/actions/fp-cycle.mp4) · 原片 1.13 秒 | 玩家专用 · S-4 狙击枪 |
| :--- | :--- |
| [![玩家视角 · 狙击枪射后复位](Docs/actions/fp-cycle.webp)](Docs/actions/fp-cycle.mp4) | 枪身侧倾再回正，期间不能连续开火。没有单独的枪栓骨骼动作。 |

### M04 开镜

| 玩家视角 · [MP4](Docs/actions/fp-scope.mp4) · 原片 0.60 秒 | 玩家专用 · S-4 狙击枪 |
| :--- | :--- |
| [![玩家视角 · 开镜](Docs/actions/fp-scope.webp)](Docs/actions/fp-scope.mp4) | 按住右键，视野收窄到 22°，出现圆形分划镜。 |

### M05 镜内开火与退镜

| 玩家视角 · [MP4](Docs/actions/fp-scoped-shot.mp4) · 原片 1.07 秒 | 玩家专用 · S-4 狙击枪 |
| :--- | :--- |
| [![玩家视角 · 镜内开火与退镜](Docs/actions/fp-scoped-shot.webp)](Docs/actions/fp-scoped-shot.mp4) | 在镜内按左键，开火后自动退镜并开始复位。 |

### M06 狙击枪装填

| 玩家视角 · [MP4](Docs/actions/fp-sniper-mag.mp4) · 原片 2.03 秒 | 玩家专用 · S-4 狙击枪 |
| :--- | :--- |
| [![玩家视角 · 狙击枪装填](Docs/actions/fp-sniper-mag.webp)](Docs/actions/fp-sniper-mag.mp4) | 按 R，观察枪身倾斜和备弹数变化。 |

[返回目录](#目录)

## N 刀与手雷

按 3 持刀，按 5 取手雷。近战与投掷都由左键触发。最后一项展示投出后的弹道与爆炸。

### N01 持刀

| 玩家视角 · [MP4](Docs/actions/fp-knife-draw.mp4) · 原片 0.97 秒 | 玩家专用 · 刀 |
| :--- | :--- |
| [![玩家视角 · 持刀](Docs/actions/fp-knife-draw.webp)](Docs/actions/fp-knife-draw.mp4) | 按 3 换刀，观察刀身抬起到待机位。 |

### N02 挥刀

| 玩家视角 · [MP4](Docs/actions/fp-cut.mp4) · 原片 1.03 秒 | 玩家专用 · 刀 |
| :--- | :--- |
| [![玩家视角 · 挥刀](Docs/actions/fp-cut.webp)](Docs/actions/fp-cut.mp4) | 按左键挥砍，动作中段做近距离命中判定。 |

### N03 手雷取出与持握

| 玩家视角 · [MP4](Docs/actions/fp-grenade.mp4) · 原片 0.90 秒 | 玩家专用 · 手雷 |
| :--- | :--- |
| [![玩家视角 · 手雷取出与持握](Docs/actions/fp-grenade.webp)](Docs/actions/fp-grenade.mp4) | 按 5 切换手雷，观察握持位置。 |

### N04 投出手雷

| 玩家视角 · [MP4](Docs/actions/fp-toss.mp4) · 原片 1.43 秒 | 玩家专用 · 手雷 |
| :--- | :--- |
| [![玩家视角 · 投出手雷](Docs/actions/fp-toss.webp)](Docs/actions/fp-toss.mp4) | 按左键后手臂蓄力、前挥、松手，再恢复持握。 |

### N05 手雷落地与爆炸

| 玩家视角 · [MP4](Docs/actions/fp-blast.mp4) · 原片 2.07 秒 | 玩家专用 · 手雷 |
| :--- | :--- |
| [![玩家视角 · 手雷落地与爆炸](Docs/actions/fp-blast.webp)](Docs/actions/fp-blast.mp4) | 投出后由游戏模拟飞行、反弹和爆炸。这是投掷结果，非独立人物动画。 |

[返回目录](#目录)

## 版本与对应代码

- E、P、Q、R 为本次 CAST 扩展。每人有 31 条通用和 1 条专属的 [独立动画与事件表](Animations/CAST/README.md)。预览来自各自的 FBX。移动和射击可以同时表现，尚未接到普通 Play 的公路特警或玩家控制器。
- GaspFix 每种枪有 879 个文件，包含方向、左右脚、起停和瞄准偏移。图鉴选用了 17 条步枪和 12 条手枪基础动作，另选 4 条手枪专属警戒。P01 至 P06 使用与 E 组相同的男女步态，叠加 UAL 瞄准和开火后坐。

- 四人动作可对照 [动作时间轴](Tools/cast_timeline.py)。A 组使用 [新版握枪](Tools/cast_bake.py) 和 [脚踝接地](Tools/cast_plant.py) 的烘焙结果。B、C、D、F 组使用四人同机位样片。换用新骨架或新鞋型时，仍需重新烘焙并检查。
- [公路特警](Source/Ridge/Sentry.cpp) 有独立的状态与步枪动作。[特警试拍](Tools/sentry_showcase.py) 用于试验动作移植，不能据此认定实战特警已能使用手枪。
- [玩家控制与装备](Source/Ridge/Ridge.cpp) 负责移动、换装、开火和受击等行为。[第一人称步枪](Tools/patrol_rig.py) 有独立骨架，其他装备主要由代码控制模型位置和旋转。

复制本文时请同时保留 [Docs/actions](Docs/actions/) 目录。
