"""30 Hz review edit. Source ranges are inclusive. Each shot has its own route."""
import json,csv,math
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
from math import sin,cos,radians
def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def road(x,y):
    a=x/100
    edge=700*sin(a*.039)-20*a+1300*sin(a*.012)**2
    return 150*sin(a*.045)+70*sin(a*.023)+7.4-.007*abs(y-edge)
def timeline(art, pistol_only=False):
    raw={} if pistol_only else json.load(open('samples.json'))
    raw.update(json.load(open('ual.json')))
    native={} if pistol_only else json.load(open('native.json'))
    shots=[];rows=[];timeline=[];index=[]
    def shot(label,mode,x,angle,cam,height=92,prop=0):
        nonlocal seq,source
        seq=[]
        source=mode
        shots.append((label,mode,x,angle,cam,height,prop,seq))
    def take(n,title,a,b,blend=5,turn=0):
        if pistol_only and not (source=='UAL' and n.startswith('Pistol_')):
            return
        key=source+'/'+n if source in ('Pistol','Rifle') else n
        clip=(native if source=='Gign' else raw)[key]
        b=len(clip)-1 if b<0 else b
        assert 0<=a<=b<len(clip),(n,a,b,len(clip))
        seq.append((key,title,a,b,blend,turn,clip))
    seq=source=None
    shot('01 现场交流','Gign',80,0,(354,-166,126),91,1)
    take('idle','待机',0,23)
    take('wave','挥手示意',0,-1)
    take('sit_down','坐下',0,-1)
    take('sit_idle','坐姿休息',0,37)
    take('stand_up','起身',0,-1)
    shot('02 步枪警戒','Rifle',40,0,(345,-208,118),88)
    take('Stand_Idle_Loop','步枪警戒',0,26)
    take('Stand_Turn_090_R','右转九十度',0,38)
    take('Stand_Turn_090_L','转回正面',0,36,6,-90)
    take('Transition_Stand_to_Crouch','下蹲',0,31)
    take('Crouch_Idle_Loop','低姿警戒',0,20)
    take('Transition_Crouch_to_Stand','站起',0,39)
    shot('03 低姿推进','Rifle',-565,0,(174,-345,100),71)
    take('Crouch_Start_F_Lfoot','蹲姿起步',0,35)
    take('Crouch_Loop_F','蹲行',6,37,6)
    take('Crouch_Stop_F_Lfoot','低姿刹停',36,86,6)
    shot('04 加速与急停','Rifle',-1870,0,(138,-418,112))
    take('Walk_Start_F_Lfoot','持枪起步',0,32)
    take('Transition_Walk_to_Run_Lfoot','步行转跑步',12,58,6)
    take('Transition_Run_to_Sprint_Lfoot','跑步转冲刺',7,47,5)
    take('Sprint_Loop_F','全速冲刺',3,21,4)
    take('Sprint_Stop_F_Lfoot','冲刺急停与恢复',6,64,5)
    shot('05 跨越路障','Rifle',-1150,0,(76,-481,114),114,2)
    take('Run_Start_F_Lfoot','持枪起跑',0,38)
    take('Traversal_Hurdle_1_0_run_F_Lfoot','跨越装备箱',0,44,5)
    take('Run_Stop_F_Rfoot','落地后减速',5,55,6)
    shot('06 手枪横移','Pistol',-530,90,(285,286,119))
    take('Stand_Idle_Loop','手枪待机',0,18)
    take('Walk_Start_LL_Lfoot','向左横移',0,35)
    take('Walk_Loop_LL','侧步跟枪',8,33)
    take('Walk_Stop_LL_Rfoot','侧移停步',15,55)
    take('Stand_Turn_180_L','一百八十度转身',0,39)
    shot('07 快速折返','Pistol',-820,0,(134,-403,130))
    take('Run_Start_F_Rfoot','手枪起跑',0,34)
    take('Run_Pivot_F_B_Rfoot','急停反向',4,46)
    take('Run_Loop_B','倒跑',2,22)
    take('Run_Stop_B_Rfoot','后退停稳',6,46)
    shot('08 跑跳','Pistol',-1100,0,(140,-494,140),132)
    take('Run_Loop_F','助跑',3,25)
    take('Jump_F_Start_Run_Lfoot','跑动起跳',0,30,4)
    take('Jump_F_Land_Run_Light_Rfoot','轻落地接跑',13,42,4)
    shot('09 手枪操作','UAL',-80,0,(282,-279,119),93)
    take('Pistol_Idle_Loop','握枪待机',0,22)
    take('Pistol_Aim_Down','下瞄',0,-1,6)
    take('Pistol_Aim_Neutral','平瞄',0,-1,6)
    take('Pistol_Shoot','射击后坐',0,-1,2)
    take('Pistol_Reload','换弹',0,-1,4)
    take('Pistol_Aim_Up','上瞄',0,-1,6)
    take('Pistol_Aim_Neutral','复瞄',0,-1,6)
    take('Pistol_Shoot','射击后坐',0,-1,2)
    shot('10 近战与投掷','UAL',40,0,(202,-375,110))
    take('Punch_Jab','前手刺拳',0,-1)
    take('Punch_Cross','后手直拳',0,-1,4)
    take('Melee_Hook','勾拳',0,-1,4)
    take('Melee_Hook_Rec','收势',0,-1,2)
    take('OverhandThrow','过肩投掷',0,-1,7)
    shot('11 命中反应','UAL',60,0,(218,-382,114),84)
    take('Idle_Loop','徒手待机',0,18)
    take('Hit_Chest','胸部受击',0,-1,2)
    take('Idle_Loop','站稳',0,12,6)
    take('Hit_Head','头部受击',0,-1,2)
    take('Idle_Loop','恢复',0,14,5)
    take('Death01','倒地',0,-1,5)

    for label,mode,x0,angle,cam,h,prop,seq in shots:
        if not seq:
            continue
        base=len(rows)
        xy=V((x0,-12,0))
        mat=Matrix.Rotation(radians(angle),3,'Z')
        box=xy+V((-47,0,0))
        previous=None
        for name,title,a,b,blend,turn,clip in seq:
            offset=len(rows)
            # Synchronise the incoming lead foot while preserving the edited length.
            if previous and mode in ('Rifle','Pistol') and any(k in name for k in ('_Loop_','_Stop_','_Pivot_','Transition_Walk','Transition_Run')):
                prior,last=previous
                def rel(c,k):
                    return V(c[k])-V(c['root'])
                def error(shift):
                    return .8*shift**2+sum((rel(prior[min(last+1+f,len(prior)-2)],k)-rel(clip[a+shift+f],k)).length_squared
                        for k in ['foot_l','foot_r','calf_l','calf_r'] for f in (0,2,4))
                shift=min(range(max(-a,-8),min(9,len(clip)-b-1)),key=error)
                print('match',name,shift,round(error(0)),round(error(shift)))
                a+=shift;b+=shift
            index.append([label,title,mode,name,a,b,offset,offset+b-a])
            rot=Matrix.Rotation(radians(turn),3,'Z')
            def delta(i):
                return V(clip[i]['root']) if mode!='Gign' else V((0,0,0))
            for i in range(a,b+1):
                frame=clip[i]
                if i>a or a:
                    v=delta(i)-delta(i-1)
                    xy+=mat@V((v.x,-v.y,0))*1.025
                if 'Hurdle' in name and i==23:box=xy.copy()
                local={}
                if mode!='Gign':
                    root=delta(i);root.z=0
                    for k,value in frame.items():
                        if k.startswith('rot_'):
                            local[k]=rot.to_quaternion()@Quaternion(value)
                        elif k not in ('quat','face','root','world_turn'):
                            v=rot@(V(value)-root)
                            local[k]=V((v.y,-v.x,v.z))*1.025
                    if previous and mode in ('Rifle','Pistol') and i-a<blend and label[:2] in ('03','04','05','06','07','08'):
                        prior,last=previous
                        if last+1+i-a<len(prior)-1:
                            old=prior[last+1+i-a]
                            for k in ('thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r','ball_l','ball_r'):
                                v=V(old[k])-V(old['root'])
                                local[k]=(V((v.y,-v.x,v.z))*1.025).lerp(local[k],smooth((i-a+1)/blend))
                            for k in ('rot_foot_l','rot_foot_r','rot_ball_l','rot_ball_r'):
                                if k in local:
                                    local[k]=Quaternion(old[k]).slerp(local[k],smooth((i-a+1)/blend))
                    if 'quat' in frame:
                        local['q']=Quaternion(frame['quat'])@Quaternion(raw['Pistol_Aim_Neutral'][0]['quat']).inverted()
                else:local=frame
                timeline.append((mode,name,i,local,offset,blend if offset!=base else 0))
                z=road(xy.x,xy.y)
                rows.append([xy.x,xy.y,z,angle])
            previous=(clip,b)
        for j in range(base,len(rows)):
            x,y,z,theta=rows[j]
            ids=range(max(base,j-4),min(len(rows),j+5))
            cx=sum(rows[k][0] for k in ids)/len(ids)
            cy=sum(rows[k][1] for k in ids)/len(ids)
            # Keep the full stance visible throughout a shot, including ground contact.
            focus=V((cx,cy,road(cx,cy)+h))
            eye=V((cx+cam[0],cy+cam[1],road(cx,cy)+cam[2]))
            rows[j]+=[*focus,*eye,prop,box.x,box.y,road(box.x,box.y),int(j==base)]
        print(label,base,len(rows)-1,round(xy.x),round(xy.y))
    with (art/'route.csv').open('w',newline='') as f:
        csv.writer(f).writerows([[round(i,4) for i in r] for r in rows])
    with (art/'takes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['章节','动作','来源','片段','源起帧','源末帧','起帧','末帧']);w.writerows(index)
    return timeline
