# 雨后木屋 · 起居区与窗光

双击 index.html 对比。Godot 4.4.1 打开 Godot/project.godot，首次导入完成后按 F5。入口仍在门廊外，F4 进入起居区，鼠标转向，WASD 移动，Esc 释放鼠标。F1 中性日光，F2 森林晨光，F3 单独开关室内灯。不要在 F1 与 F2 之间判断开关灯差异，太阳高度也会切换。

## 看图

- before 与 after 是两版的开灯图，after_off 只关闭新版室内灯。before_off 是旧版辅助参考，旧灯罩本身仍偏白，旧版隐藏整个灯组也包含门外壁灯。判断窗光请对照新版两张。
- 固定机位为 (0.32, 1.48, 2.92)，看向 (-3.13, 1.13, -0.24)，垂直视角 68°，ACES 曝光 1.04，1440 × 810。照片由 Godot 以 1.55 倍 3D 比例渲染到原尺寸，普通游玩为默认比例。
- walk.mp4 由 Godot 内第一人称相机沿通道向沙发转身逐帧采集。960 × 540，48 帧，12 fps，无插帧。路径按脚本控制，未验证手动碰撞全程或目标 GPU 的实时帧率。
- kit_day 与 kit_wet 来自只有工程配置和 render_kit 的独立带窗测试房。迁移步骤见 REUSE.md。

## 改动

保留木屋结构、主家具位置和原方向光。新增受光层限制的窗边冷光和地板暖反射近似，灯罩随角度和开关变化。降低墙面斑驳、地板局部对比与柜门金色，顶板按坡面分缝。新增压在沙发前脚下的织毯、双色靠垫、搭毯和束帘。重排茶具，茶几下放打开和合上的笔记本，靠墙设置书画搁板。料理区以砧板、柠檬、木勺、调料罐和挂锅为主。

## 资源

本轮用到下列 [Poly Haven](https://polyhaven.com/license) CC0 资产，按目录名列出。原场景资产见 Godot/HOUSE.md 和 Godot/RAIN.md。living 下的 OBJ 是本轮按实际摆位制作的织物、搁板、固定件与调味罐。茶具、靠垫、书籍、笔记本用原始网格和贴图，单独选取节点并重新排布。

- [house/brass_pan_01](https://polyhaven.com/a/brass_pan_01) · Rico Cilliers
- [house/ceramic_pot](https://polyhaven.com/a/ceramic_pot) · Aron Łyczek
- [house/wooden_cutting_board](https://polyhaven.com/a/wooden_cutting_board) · Kuutti Siitonen
- [house/wooden_spoon](https://polyhaven.com/a/wooden_spoon) · Ronnie Barter
- [house/lemon](https://polyhaven.com/a/lemon) · Kuutti Siitonen
- [house/book_encyclopedia_set_01](https://polyhaven.com/a/book_encyclopedia_set_01) · John Malcolm
- [house/binder_notebook](https://polyhaven.com/a/binder_notebook) · DaDrood
- [house/tea_set_01](https://polyhaven.com/a/tea_set_01) · James Ray Cock, Rico Cilliers, Jurita Burger
- [house/throw_pillows_01](https://polyhaven.com/a/throw_pillows_01) · Serhii Khromov
- [house/fern_02](https://polyhaven.com/a/fern_02) · Rob Tuytel, Rico Cilliers
- [house/hanging_picture_frame_02](https://polyhaven.com/a/hanging_picture_frame_02) · James Ray Cock
- [house/dirty_carpet](https://polyhaven.com/a/dirty_carpet) · Rohit Seervi
- [house/terry_cloth](https://polyhaven.com/a/terry_cloth) · colormass, Rico Cilliers
- [house/rough_linen](https://polyhaven.com/a/rough_linen) · colormass, Rico Cilliers

## 实测范围与限制

在本目录 Godot/ 从空导入缓存启动 Godot 4.4.1，Linux 虚拟显示器、Mesa llvmpipe、GL Compatibility。导入 307 项时 dummy 纹理存储层记录了 62 次 Parameter "t" is null。运行时有 X11 符号与垂直同步警告。最终两张静帧均保存成功，运行日志没有资源加载或脚本错误，已检查可见贴图，未逐材质核对所有纹理通道。首轮试拍时建筑着色器卡在首帧，已改用连续的原始 UV 和线性 mipmap 采样。没有使用后期修图。新图可用 tools/living.gd 调用，末尾用户参数 walk 录制行走帧，输出在 res://show/living/。
 
窗边亮度与暖色回光来自手动局部补光，未烘焙全局光照。窗外保留原有森林与太阳，没有给岩石单独打灯。帘褶仍偏规整，远侧窗外地面亮度过渡、壁灯中心高光和小物件接触阴影还有改善余地。挂锅和小物用于场景陈设，没有交互逻辑。F4 通过角色移位接近验收视角，实机图用脚本固定精确坐标。键盘操作、其他平台和硬件表现未验证。
