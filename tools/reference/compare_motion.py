"""Rebuild the four filmstrips, six trajectory overlays and phase-2 comparison."""
import csv
import itertools
import math
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from summarize_motion import folder, summarize

roles = {"gsg9":"GSG9", "yuri2":"ANNA LIMITED EDITION"}
timing={r["frame"]:float(r["server_before_capture"]) for r in csv.DictReader((folder/"original-keyframes.csv").open())}
font_file="/usr/share/fonts/dejavu/DejaVuSans.ttf"
font=ImageFont.truetype(font_file,19)
small=ImageFont.truetype(font_file,15)

def strip(role,weapon,actions):
    tw,th=448,252
    sheet=Image.new("RGB",(120+tw*len(actions),93+2*th),(26,32,37))
    draw=ImageDraw.Draw(sheet)
    draw.text((14,10),f"{roles[role]}  /  {weapon.upper()}",fill="white",font=font)
    for i,(action,label) in enumerate(actions):
        key=f"{role}-{action}"
        x=120+i*tw
        draw.text((x+5,48),f"{label}   {timing[key]:.3f} s",fill="#b7d7eb",font=small)
        for j,(source,name) in enumerate([("original","GoldSrc"),("godot","Godot")]):
            y=78+j*th
            if i==0:draw.text((12,y+th//2),name,fill="white",font=font)
            with Image.open(folder/f"{source}-{key}.png") as frame:
                sheet.paste(frame.convert("RGB").resize((tw,th),Image.Resampling.LANCZOS),(x,y))
    sheet.save(folder/f"compare-{role}-{weapon}.jpg",quality=92,subsampling=0)

for role in roles:
    strip(role,"m4a1",[("stride-03","Stride"),("first-shot","Tap"),("fire","Burst"),("reload","Reload")])
    strip(role,"knife",[("draw-knife","Equip knife"),("knife","Swing"),("draw-rifle","Return to rifle")])

def groups(name):
    reader=csv.DictReader((folder/name).open())
    return {int(k):list(v) for k,v in itertools.groupby(reader,lambda r:r["run"]) if k!="1"}

orig=groups("cscs-trace.csv")
remake=groups("godot-trace.csv")
fig,axes=plt.subplots(2,3,figsize=(10.8,6.2),sharex=True,sharey=True,layout="constrained")
for ax,(n,ref) in zip(axes.flat,orig.items()):
    for rs,style,label in [(ref,"-","GoldSrc"),(remake[n],"--","Godot")]:
        pts=[(float(r["x"]),float(r["y"])) for r in rs if float(r["t"])<=2.8]
        ax.plot(*zip(*pts),style,linewidth=2,label=label)
        ax.scatter(*pts[-1],s=15)
    ax.set_title(f'{"GSG9" if n<20 else "Anna LE"} / trial {n%10}')
    ax.set_aspect("equal")
    ax.grid(alpha=.24)
    ax.set_xlabel("X (GoldSrc units)")
    ax.set_ylabel("Y (GoldSrc units)")
axes[0][0].legend()
fig.suptitle("Forward, release and strafe at the first CT spawn")
fig.savefig(folder/"trajectory-overlay.png",dpi=146)
plt.close(fig)

a=summarize("cscs-trace.csv")
b=summarize("godot-trace.csv")
metrics=[
    ("distance_held","从静止按前进到松开（地图单位）",15.5),("braking_distance","松键后到静止（地图单位）",15.5),
    ("braking_s","松键到静止（秒）",.067),("speed","水平最高速（单位/秒）",1.0),
    ("strafe_distance","侧移含减速（地图单位）",15.5),("jump_height","原地跳最高增高（地图单位）",1.0),
    ("airborne_s","离地到接地（秒）",.067),("first_response","首发按钮到减弹（秒）",.067),
    ("kick_peak","点射俯仰后坐峰值（度）",.12),("kick_settle_s","点射视角回零（秒）",.067),
    ("median_cadence_s","持续射击间隔中位数（秒）",.017),("reload_s","首次换弹输入到弹量更新（秒）",.14),
    ("reequipped_to_shot_s","切回 M4 到可再次开火（秒）",.067)]
lines=["# 第二阶段原版与 Godot 动态对照","",
       "两名角色从 cf_dust 的首个 CT 出生点起步，固定中心 (816, 1488, −471.968)、yaw 255°、初始 M4A1 30/90。GoldSrc 用实际客户端命令，服务端在 PlayerPostThink 后采样。Godot 以 60 Hz 重放原版按钮变化与实际持械切换。原版 6 轮的采样中位 26.2–35.1 毫秒，最慢一轮的第 95 百分位为 49.5 毫秒。画面 1280×720，截图时标是读取的最近一次服务端时钟。没有重新配准或寻找像素差最小的帧。","",
       "采样误差预算按一个原版第 95 百分位采样间隔加一个 Godot 物理步长取 67 毫秒。以原版最高速度换算，水平距离预算 15.5 单位。换弹包含按下与弹量提交两个边沿，取 0.14 秒。点射峰值用 0.12° 工程阈值，持续射击的中位间隔取一个物理步长。弹量逐项精确对账。一地图单位为 0.0254 米。","",
       "| 指标 | 原版六轮范围 | Godot 六轮范围 | 同轮最大绝对误差 | 容限 | 判定 |",
       "| --- | ---: | ---: | ---: | ---: | --- |"]
for field,label,tol in metrics:
    ref=[r[field] for r in a];got=[r[field] for r in b];delta=max(abs(x-y) for x,y in zip(ref,got))
    fmt=lambda x:f"{x:.3f}"
    lines.append(f"| {label} | {fmt(min(ref))}–{fmt(max(ref))} | {fmt(min(got))}–{fmt(max(got))} | {fmt(delta)} | {fmt(tol)} | {'通过' if delta<=tol else '有差异'} |")
lines += ["","| 角色/轮 | 点射及连射到空，原/重建 | 打断换弹前，原/重建 | 切回首帧，原/重建 | 末帧，原/重建 | 路线终点距离误差 |",
          "| --- | --- | --- | --- | --- | ---: |"]
for o,g in zip(a,b):
    qty=lambda row,c:f"{int(row[c])}/{int(row['penultimate_reserve'])}"
    lines.append(f"| {o['role']}/{o['run']} | {o['tap']}+{o['hold_shots']} / {g['tap']}+{g['hold_shots']} | {qty(o,'knife_before_clip')} · {qty(g,'knife_before_clip')} | {qty(o,'reequipped_clip')} · {qty(g,'reequipped_clip')} | {int(o['final_clip'])}/{int(o['final_reserve'])} · {int(g['final_clip'])}/{int(g['final_reserve'])} | {math.hypot(o['x_end']-g['x_end'],o['y_end']-g['y_end']):.2f} |")
lines += ["","两版均出现点射 1 发、继续按住 29 发到空，以及首次完整换弹后 30/60。第二次换弹中切刀，切回当帧与各自切刀前弹量一致。短按和最后一段连射的精确数量见逐轮对账。俯仰回零来自 GoldSrc 的 punchangle 与 Godot 后坐角，枪口模型的动画相位可在下面的同时间画面中对照。","",
          "[六轮水平轨迹](trajectory-overlay.png) · [GSG9 步枪](compare-gsg9-m4a1.jpg) · [GSG9 默认刀](compare-gsg9-knife.jpg) · [安娜步枪](compare-yuri2-m4a1.jpg) · [安娜默认刀](compare-yuri2-knife.jpg)","",
          "[逐帧原版](cscs-trace.csv) · [逐帧 Godot](godot-trace.csv) · [原版测量](original-motion-summary.csv) · [Godot 测量](godot-motion-summary.csv) · [原版截图时刻](original-keyframes.csv)","",
          "另一次原版实测将玩家依次放到 BSP 的 40 个出生点，短按各自视线的前进键；40/40 起点和终点均接地并产生位移。另从 Godot 验证过的原坐标各测 3 次坡道、台阶，在相同水平距离做线性插值：前进 0.82484 米，原坡面上升 0.30723–0.30724 米，Godot 上升 0.30790 米。前进 0.82444 米，原跨阶上升 0.20320 米，Godot 上升 0.20316 米。原版起点与输入、逐帧轨迹、结果见[地形测试](reference-terrain/terrain-summary.csv)及[重建端地形日志](terrain_test.log)。"]
lines += ["","原版画面与重建版的 UI、光照、弹孔和动作相位仍可区分。以全幅 1280×720 左上角为原点，按对照图的 35% 缩略图读数回算：GSG9 点射约 4.09 秒，两版枪口均约在 (793, 499)，原版该帧有枪口火光。GSG9 挥刀约 14.80 秒，原版刀尖约 (170, 380)、握刀手腕约 (790, 590)，Godot 刀尖约 (343, 249)、手腕约 (825, 615)。右侧双层箱的左上角原版约 (1015, 246)，Godot 约 (1003, 245)。特征点为人工估读，预计 ±15 像素；手腕取贴近前臂的手套边缘。安娜挥刀约 14.78 秒的原版刀尖已离开视野，Godot 仍可见。原版客户端骨骼时间与服务端输入存在预测差异，本次没有测量本机音频同步。"]
lines += ["","连续匀速步态固定首个 CT 出生点和原版朝向，正常按住前进，每 0.05 游戏秒请求一张 X11 全屏画面。两组各 17 个采样，覆盖 0.817、0.818 秒，均超过配置中的 cl_bobcycle 0.8 秒；画面实际时间与目标时刻有量化，两组均全程接地。GSG9/M4 全段 230 单位/秒，枪口采样点 y=487.0–494.1、腕带 y=609.0–632.6。安娜/刀全段 250 单位/秒，刀柄铆点 y=414.0–446.8、腕带 y=616.8–651.1。两组同时追踪墙上固定纹理角点，地图透视与手模摆动可分辨。采样以逐帧双向光流处理原始 1280×720 图像，记录了往返误差；该误差只衡量匹配自洽性。两次相同画面的时间标记仍保留在清单中。","", "[GSG9 完整步态](reference-gait/cycle-gsg9.jpg) · [安娜完整步态](reference-gait/cycle-yuri2.jpg) · [原版逐帧地标位置](reference-gait/landmarks.csv) · [步态服务器轨迹](reference-gait/cscs-trace.csv)"]
lines += ["","Godot 用同一练习场、角色、武器、出生位置、朝向与前进按钮历史重放；先预热 90 个物理帧。按每个原版实拍时间向上取最近的 Godot 固定物理帧，共实拍 34 张。下表以同一实物细节的原生屏幕坐标配对。原版帧内用双向光流追踪，跨引擎按每帧 27×27 灰度块的归一化相关系数匹配，低于 0.75 的点计为不可辨，不参与误差统计。","",
"| 角色 / 物件 | 原版 y 范围 | Godot y 范围 | 有效对数 / 17 | 同时刻 y 绝对差中位 / 最大（像素） |","| --- | ---: | ---: | ---: | ---: |",
"| GSG9 / 枪口 | 487.0–494.1 | 426–518 | 17 | 27.0 / 63.8 |","| GSG9 / 腕带 | 609.0–632.6 | 537–678 | 10 | 26.1 / 74.0 |",
"| GSG9 / 墙面纹理角点 | 247.1–306.0 | 241–304 | 17 | 3.2 / 7.4 |",
"| 安娜 / 刀柄铆点 | 414.0–446.8 | 325–478 | 13 | 53.3 / 118.8 |","| 安娜 / 腕带 | 616.8–651.1 | 469–702 | 13 | 57.2 / 148.3 |",
"| 安娜 / 墙面纹理角点 | 249.2–308.0 | 252–309 | 17 | 1.7 / 2.8 |","",
"固定物理步长回放的两组水平速度分别为 226.28–229.92 和 241.84–250.00 单位/秒。暖机后拔枪遮挡已消除，两版墙面地标移动接近，重建版移动手模的垂直摆幅仍明显较大，安娜持刀最明显。当前样本仅比较屏幕投影，不把这一差异归因于某个单独相机参数。","",
"[GSG9 连续步态逐帧并排](reference-gait/compare-cycle-gsg9.jpg) · [安娜连续步态逐帧并排](reference-gait/compare-cycle-yuri2.jpg) · [Godot 配对地标](reference-gait/godot-landmarks.csv) · [Godot 站位与速度](reference-gait/godot-gait-frames.csv)"]
(folder/"动态测量对照.md").write_text("\n".join(lines)+"\n")
