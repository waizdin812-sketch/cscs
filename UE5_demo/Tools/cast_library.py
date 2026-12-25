"""Reusable CAST takes. Donor coordinates are forward, left, up (cm), sampled at 30 Hz."""
import csv, os
from math import sin, cos, pi
from mathutils import Vector as V, Quaternion as Q
from cast_timeline import smooth
from cast_gait import motion

# Optional idle accents. Unlisted actors keep the shared standing repertoire.
IDLE_BREAKS={'Gign':1,'Gsg9':4,'HarperLane':3,'AnRen':6}

# Local frames. The held grenade is detached on release. A knife window marks
# the intended contact interval, not a damage calculation.
EVENTS = {
    'Grenade_Throw': [(10, 'release')],
    'Knife_Cut': [(6, 'active'), (9, 'recover')],
    'Knife_Return': [(6, 'active'), (10, 'recover')],
}
GAITS = ('Walk','Run','Crouch')
for weapon in ('Rifle','Pistol'):
    for gait in GAITS:
        shots = (7,12,17,31,36,41) if weapon=='Rifle' else (7,29)
        EVENTS[weapon+'_'+gait+'_Fire'] = [(f,'fire') for f in shots]


def mix(a,b,t):
    return {k:v.lerp(b[k],t) for k,v in a.items()}


def stretch(clip,n):
    result=[]
    for i in range(n):
        f=i*(len(clip)-1)/(n-1)
        a=int(f)
        result.append(mix(clip[a],clip[min(a+1,len(clip)-1)],f-a))
    return result


def firing(raw,clip,key):
    # Retain the complete lower body and its stride. Transport the upper body
    # relative to the moving pelvis. Keep a little trunk rotation and bob.
    rifle=key.startswith('Rifle')
    shots=[f for f,_ in EVENTS[key]]
    result=[]
    for i,legs in enumerate(clip):
        phase=min([i-f for f in shots if i>=f],default=19)
        aim=raw['Pistol_Shoot'][min(phase,19)]
        kick=smooth(phase/2)*smooth((7-phase)/5)
        if not rifle:
            kick=smooth(phase/2)*smooth((15-phase)/13)
        c=legs.copy()
        base=legs['pelvis']
        for k,v in aim.items():
            if k.startswith(('foot','ball','thigh','calf','pelvis')):continue
            delta=v-aim['pelvis']
            offset=V((delta.y,-delta.x,delta.z))*1.025
            if k.startswith(('head','neck','upperarm')):
                offset=offset.lerp(legs[k]-base,.14)
            if rifle and k=='hand_r':
                offset=V((-16,-34+3*kick,48+kick))*1.025
            c[k]=base+offset
        c['kick']=kick
        result.append(c)
    return result


def collapse(raw,side):
    # Additional hand-keyed contacts after the hit. Each landmark specifies
    # the pelvis, spine axis and both hands. Preserve limb lengths via CAST IK.
    stand=raw['Idle_Loop'][0]
    hit=raw['Hit_Chest' if side else 'Hit_Head'][4]
    def pose(hip,up,left,feet,knees,hands,elbows):
        c=stand.copy()
        p=V(hip)
        axis=V(up).normalized()
        across=V(left).normalized()
        c.update(pelvis=p,head=p+65*axis,neck_01=p+53*axis)
        for j,s in enumerate('lr'):
            d=1-2*j
            c['thigh_'+s]=p+9*d*across
            c['upperarm_'+s]=p+49*axis+19*d*across
            c['calf_'+s]=V(knees[j])
            c['foot_'+s]=V(feet[j])
            c['ball_'+s]=V(feet[j])+V((-14,0,-4))
            c['lowerarm_'+s]=V(elbows[j])
            c['hand_'+s]=V(hands[j])
            c['middle_01_'+s]=V(hands[j])+(V(hands[j])-V(elbows[j])).normalized()*10
        return c
    if side:
        # Left knee gives way, outside of the hip touches first.
        lean=pose((-7,18,56),(.24,.55,.8),(0,.81,-.55),
                  [(13,20,10),(-27,-16,11)],[(28,36,33),(6,3,34)],
                  [(24,69,32),(28,12,66)],[(14,62,62),(-12,1,68)])
        land=pose((-7,39,16),(.15,.95,.31),(0,.31,-.95),
                  [(-35,-18,7),(-54,-9,16)],[(9,0,8),(-4,0,27)],
                  [(28,91,5),(48,69,22)],[(0,86,6),(22,66,37)])
        rest=pose((-7,40,13),(.16,1,-.02),(0,0,-1),
                  [(-36,-18,6),(-53,-12,13)],[(8,0,7),(-6,0,17)],
                  [(30,108,5),(42,71,5)],[(5,83,6),(18,76,16)])
        keys=[(0,stand),(5,hit),(16,lean),(23,land),(29,rest),(49,rest)]
    else:
        # Drop onto the knees, then break the forward fall on the forearms.
        kneel=pose((0,0,47),(.48,0,.88),(0,1,0),
                   [(-23,17,10),(-35,-17,10)],[(19,14,5),(5,-17,6)],
                   [(55,31,39),(52,-31,47)],[(27,33,57),(21,-33,63)])
        land=pose((45,0,23),(.93,0,-.22),(0,1,0),
                  [(-28,19,8),(-33,-16,8)],[(12,15,6),(5,-16,6)],
                  [(121,27,4),(107,-39,4)],[(91,48,5),(74,-47,6)])
        rest=pose((49,0,9),(1,0,.03),(0,1,0),
                  [(-29,22,6),(-31,-13,6)],[(9,18,5),(8,-12,5)],
                  [(125,19,4),(93,-31,4)],[(97,41,5),(66,-43,5)])
        keys=[(0,stand),(6,hit),(19,kneel),(26,land),(32,rest),(53,rest)]
    return [mix(a,b,smooth(i/(end-start))) for (start,a),(end,b) in zip(keys,keys[1:])
            for i in range(end-start)]+[keys[-1][1]]


def append_library(art,source,rows,timeline,index,road):
    raw={k:[{joint:V(value) for joint,value in sample.items() if joint not in ('root','quat')}
            for sample in clip] for k,clip in source.items() if '/' not in k}
    events=[['clip','frame','event','timeline_frame']]
    def add(key,title,clip,travel=None,seat=False,cam=(215,-317,118),focus=(0,0,90)):
        if os.getenv('CAST_CLIP') and key!=os.environ['CAST_CLIP']:
            return
        start=len(rows)
        index.append([section,title,'Library',key,0,len(clip)-1,start,start+len(clip)-1])
        for i,sample in enumerate(clip):
            c=sample.copy() if 'step' in sample else {
                k:V((v.y,-v.x,v.z))*1.025 for k,v in sample.items() if isinstance(v,V)}
            if 'kick' in sample:
                c['q']=Q((1,0,0),-(.09 if key.startswith('Rifle') else .21)*sample['kick'])
            timeline.append(('Library',key,i,c,start,0))
            x=-160+(travel[i] if travel is not None else 0)
            z=road(x,-12)
            root=V((x,-12,z))
            rows.append([*root,0,*(root+V(focus)),*(root+V(cam)),int(seat),x-45,-12,z,int(i==0)])
        for local,event in EVENTS.get(key,[]):
            assert local<len(clip)
            events.append([key,local,event,start+local])
    section='12 空手与日常'
    stand=[]
    for sample in raw['Idle_Loop']:
        c=sample.copy()
        # Rest hands next to the hips, keep breathing and finger direction.
        for side,sign in [('l',1),('r',-1)]:
            delta=V((12,-sign*4,-3))
            for k in ('hand_','middle_01_','lowerarm_'):
                c[k+side]=c[k+side]+delta*(.65 if k=='lowerarm_' else 1)
        stand.append(c)
    crouch=raw['Crouch_Idle_Loop']
    add('Relaxed','空手自然站立',stand,cam=(342,-165,108))
    for kind,name,title in [('Walk','Walk_Loop','空手行走'),('Run','Jog_Fwd_Loop','空手跑步'),
                            ('Sprint','Sprint_Loop','空手冲刺')]:
        clip,travel=motion(kind)
        add(name,title,clip,travel,cam=(167,-342,107))
    down=[mix(stand[0],crouch[0],smooth(i/27)) for i in range(28)]
    add('Squat_Down','下蹲',down)
    add('Squat_Hold','保持蹲姿',crouch,focus=(0,0,60),cam=(175,-246,94))
    walk,travel=motion('Crouch')
    add('Squat_Walk','空手蹲行',walk,travel,focus=(0,0,67),cam=(155,-290,95))
    add('Squat_Up','蹲姿站起',down[::-1])
    for name,title in [('Sitting_Enter','坐下'),('Sitting_Idle_Loop','坐姿休息'),
                       ('Sitting_Talking_Loop','坐着交谈'),('Sitting_Exit','离座站起')]:
        add(name,title,raw[name],seat=True,cam=(160,-340,114),focus=(-12,0,84))
    lay=raw['LayToIdle']
    add('Lie_Down','屈膝撑地躺下',stretch(lay[::-1],66),cam=(98,-373,140),focus=(-12,0,82))
    rest=[]
    for i in range(76):
        c=lay[0].copy()
        for k in ('upperarm_l','upperarm_r','neck_01','head'):
            c[k]=c[k]+V((0,0,.6*(1-cos(i*2*pi/75))))
        rest.append(c)
    add('Lie_Rest','仰卧呼吸',rest,cam=(58,-271,180),focus=(-15,0,26))
    add('LayToIdle','从地面起身',lay,cam=(98,-373,140),focus=(-12,0,82))
    for name,title in [('Idle_Talking_Loop','站立交谈'),('Interact','伸手交互'),
                       ('PickUp_Table','从桌面高度取物'),('Fixing_Kneeling','跪地检修')]:
        add(name,title,raw[name])

    section='13 移动开火与装备'
    for weapon,label in [('Rifle','步枪'),('Pistol','手枪')]:
        for gait,desc in [('Walk','步行'),('Run','跑动'),('Crouch','蹲行')]:
            key=weapon+'_'+gait+'_Fire'
            legs,travel=motion(gait)
            add(key,label+desc+'开火',firing(raw,legs,key),travel,
                cam=(145,-353,119),focus=(18,0,67 if gait=='Crouch' else 87))
    add('Grenade_Throw','跨步投掷手雷',raw['OverhandThrow'],cam=(88,-411,120),focus=(41,0,100))
    for suffix,key,title in [('A','Knife_Cut','持刀斜斩'),('B','Knife_Return','持刀反向回斩')]:
        name='Sword_Regular_'+suffix
        add(key,title,raw[name]+raw[name+'_Rec'][1:],cam=(267,-321,125),focus=(0,0,88))

    section='14 死亡变体'
    knock=raw['Hit_Knockback']
    impact=[mix(stand[0],knock[0],smooth(i/6)) for i in range(6)]
    impact+=stretch(knock,38)+[knock[-1]]*15
    # Let the neck relax after the rebound, especially over bulky armour.
    for i,c in enumerate(impact):
        d=c.copy()
        h=c['head'].copy()
        h.z+=(c['pelvis'].z+2-h.z)*smooth((i-32)/11)
        d['head']=h
        impact[i]=d
    add('Death_Blast','受冲击向后摔落',impact,[-97*smooth((i-6)/22) for i in range(len(impact))],
        cam=(133,-383,141),focus=(-14,0,84))
    add('Death_Front','双膝跪地后前扑',collapse(raw,False),cam=(181,-345,158),focus=(33,0,80))
    add('Death_Side','失衡侧倒',collapse(raw,True),cam=(378,-106,175),focus=(0,-46,73))
    actor=os.environ.get('CAST_ACTOR','Gign')
    choice=int(os.environ.get('CAST_IDLE_BREAK',IDLE_BREAKS.get(actor,0)))
    if choice:
        name=f'Stand_Idle_Break_v{choice:02d}'
        key='Pistol/'+name
        if key in source:
            section='15 角色专属'
            clip=[]
            for sample in source[key]:
                c={k:V(v)-V(sample['root']) for k,v in sample.items()
                   if k in raw['Idle_Loop'][0]}
                if clip:
                    for k in ('foot_l','foot_r','ball_l','ball_r'):
                        c[k]=clip[0][k]
                clip.append(c)
            add(name,actor+' 手枪警戒',clip,cam=(311,-215,114))
        elif os.getenv('CAST_IDLE_BREAK'):
            raise ValueError(f'Missing {key} in samples.json')
        else:
            print('No',key,'sample, using common pistol idle only')
    if not any(row[2]=='Library' for row in index):
        raise ValueError('Unknown CAST_CLIP '+str(os.getenv('CAST_CLIP')))
    with (art/'events.csv').open('w',newline='') as stream:
        csv.writer(stream).writerows(events)
