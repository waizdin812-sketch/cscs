"""Mixamo trunk and arm cycles with CAST-specific support and swing in cm.
Phase zero is mid-stance on the left. Never derive yaw from projected toes.
"""
import json
import math
import os
from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi, radians, sqrt

import numpy as np
from mathutils import Vector as V, Matrix as M
from cast_timeline import smooth

# Profiles are explicit and may be reassigned independently of rig or mesh.
PROFILES = {'Gign':'male','Gsg9':'male','HarperLane':'female','AnRen':'female'}
PERIOD = {'Walk':34, 'Run':24, 'Sprint':18, 'Crouch':42}
# length per full cycle, half track width, toe-out degrees, mean pelvis z,
# leading contact, trailing contact, toe roll degrees, heel strike degrees.
STEPS = {
    'male': {
        'Walk': (134,8.7,9,92.9,.242,.353,39,14),
        'Run': (215,7.4,6,88,.107,.213,41,6),
        'Sprint': (278,6.8,5,86,.079,.173,45,2),
        'Crouch': (104,14,13,64,.280,.377,30,5)},
    'female': {
        'Walk': (125,5.9,5,93.4,.242,.350,38,12),
        'Run': (200,5.7,4,89,.108,.195,38,4),
        'Sprint': (254,5.9,4,87,.079,.170,43,1),
        'Crouch': (98,12,10,65,.280,.380,29,4)}
}


@lru_cache(None)
def data():
    path = os.environ.get('CAST_MOTION_FILE')
    if not path:
        path = Path(__file__).resolve().parents[1]/'Animations/CAST/locomotion.json'
    return json.loads(Path(path).read_text())


def profile():
    actor = os.environ.get('CAST_ACTOR','Gign')
    name = os.environ.get('CAST_GAIT',PROFILES.get(actor,'male'))
    if name not in STEPS:
        raise ValueError(f'{actor}: invalid CAST_GAIT {name}')
    return name


def body_cycle(source,u):
    # Cyclic cubic interpolation keeps velocities continuous at the cut.
    frames = source['frames']
    x = source['mid']+u*len(frames)
    n = math.floor(x)
    t = x-n
    group = [frames[(n+k)%len(frames)] for k in (-1,0,1,2)]
    result = {}
    for key in group[0]:
        a,b,c,d = (V(f[key]) for f in group)
        result[key] = b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    return result


def motion(kind):
    style = profile()
    stride = STEPS[style][kind][0]
    period = PERIOD[kind]
    count = {'Walk':3,'Run':4,'Sprint':5,'Crouch':2}[kind]*period
    source = data()[style][kind]
    frames = []
    for i in range(count+1):
        u = (i%period)/period
        c = body_cycle(source,u)
        c['neck_01'] = c.pop('neck')
        shift = c.pop('hip')
        # Preserve donor weight transfer while stabilizing vertical impact.
        running = kind in ('Run','Sprint')
        depth = STEPS[style][kind][3]
        sway = (1.7 if style=='female' else 1.25) if running else (3 if kind=='Crouch' else 2.55)
        bounce = (-3.25*cos(4*pi*u) if running else (1.68 if kind=='Walk' else 1.25)*cos(4*pi*u))
        hip = V((.47*shift.x+.72*sway*cos(2*pi*u),.48*shift.y+(10 if kind=='Crouch' else 0),
                 depth+.66*bounce+.34*max(-4,min(4,shift.z))))
        # Retain the different arm arcs but add flexion through the bottom
        # of the forward swing, where a long donor forearm can straighten.
        if running:
            for side,sign in [('l',1),('r',-1)]:
                hand=c['hand_'+side]
                elbow=c['lowerarm_'+side]
                flex=smooth((12-hand.z)/20)
                delta=V((0,-6*flex,10*flex))
                hand+=delta
                c['middle_01_'+side]+=delta
                elbow+=V((0,5*flex,0))
        if kind=='Walk':
            for k in ('head','neck_01','upperarm_l','upperarm_r'):
                c[k].y-=2.4
        # Ninja source gestures include weapons. Replace those arm targets
        # with a balanced low unarmed guard, retaining trunk and pelvis.
        if kind=='Crouch':
            c['head'] = V((.25*c['head'].x,-29+.15*shift.y,51))
            c['neck_01'] = V((0,-25,45))
            for side,sign in [('l',1),('r',-1)]:
                phase = sign*cos(2*pi*(u-.26))
                c['upperarm_'+side] = V((sign*18,-18+phase*3,40))
                c['lowerarm_'+side] = V((sign*29,-12+phase*11,19))
                wrist = V((sign*25,-33+phase*15,13-phase*5))
                c['hand_'+side] = wrist
                c['middle_01_'+side] = wrist+V((-sign*1.8,-7,-6))
        for side,sign in [('l',1),('r',-1)]:
            # Leave room for the chest and the carried equipment at arm pass.
            hand = c['hand_'+side]
            offset = sign*max(0,(21 if style=='male' else 18)-sign*hand.x)*smooth((22+hand.y)/17)
            hand.x += offset
            c['middle_01_'+side].x += offset
            c['lowerarm_'+side].x += offset*.65
        c = {k:v+hip for k,v in c.items()}
        c['pelvis'] = hip
        c['step'] = (kind,style,u)
        frames.append(c)
    return frames,[stride*i/period for i in range(count+1)]


def hermite(a,b,va,vb,t):
    return a+(b-a)*smooth(t)+t*(1-t)*((1-t)*va-t*vb)


def measure(points):
    # Local ankle origin is not the center of the boot. Find the actual rear
    # heel and forefoot regions, even on the two high-heeled skins.
    heel = points[points[:,1]>2]
    toe = points[points[:,1]<-6]
    def patch(p):
        q = p[p[:,2]<p[:,2].min()+.75]
        return V((q[:,0].mean(),q[:,1].mean(),p[:,2].min()))
    rear,front = patch(heel),patch(toe)
    pitch = math.atan2(front.z-rear.z,rear.y-front.y)
    yaw = math.atan2(front.x-rear.x,rear.y-front.y)
    return points,pitch,yaw


def contact(shoe,style,kind,u,sign):
    points,base,heading = shoe
    length,width,yaw,_,lead,trail,roll,heel = STEPS[style][kind]
    running = kind in ('Run','Sprint')
    yaw = radians(sign*yaw)-heading
    def step(angle):
        turn = M.Rotation(yaw,3,'Z')@M.Rotation(base+radians(angle),3,'X')
        low = -(points@np.array(turn[2])).min()
        return turn.to_4x4(),float(low)

    def roll_offset(angle):
        # Rotate about an actual support point. At flat contact this
        # offset is zero, and the ankle counter-translates the entire stride.
        rot,z = step(angle)
        neutral,_ = step(0)
        pivot = V(points[np.argmin(points@np.array(rot[2][:3]))])
        move = neutral@pivot-rot@pivot
        return V((move.x,move.y,z)),rot

    d = u if u<.5 else u-1
    if -lead<=d<=trail:
        pressure = smooth((d-.46*trail)/(.54*trail))
        angle = roll*pressure-heel*smooth((-d-.057)/(lead-.057))
        move,rot = roll_offset(angle)
        move.z += .18*smooth(abs(angle)/15)
        return V((sign*width,d*length,0))+move,rot

    # Unloaded leg: heel rises behind the body, knee passes, then the
    # leading heel slows into contact. Match velocity at both endpoints.
    duration = 1-lead-trail
    s = (u-trail)/duration
    begin,_ = roll_offset(roll)
    end,_ = roll_offset(-heel)
    out = .21 if running else .12
    catch = .81 if running else .9
    rear = length*trail+begin.y
    front = -length*lead+end.y
    peak = rear+length*duration*out*.53
    ahead = front-length*duration*(1-catch)*.55
    if s<out:
        y = hermite(rear,peak,length*duration*out,0,s/out)
    elif s<catch:
        y = hermite(peak,ahead,0,0,(s-out)/(catch-out))
    else:
        y = hermite(ahead,front,0,length*duration*(1-catch),(s-catch)/(1-catch))
    max_pitch = {'Walk':55,'Crouch':43,'Run':63,'Sprint':66}[kind]
    angle = roll+(max_pitch-roll)*smooth(s/.23)-(max_pitch+heel)*smooth((s-.23)/.62)
    rot,z = step(angle)
    lift = {'Walk':6.5,'Crouch':6,'Run':25,'Sprint':39}[kind]
    # Most clearance comes just after toe-off, before the shin extends.
    clearance = lift*sin(pi*s)**2*(1+.5*cos(pi*s))
    x = sign*(width+(3 if running else 1.5)*sin(pi*s)**2)+begin.x+(end.x-begin.x)*smooth(s)
    return V((x,y,z+clearance+.18*smooth(abs(angle)/15))),rot


def legs(c,shoes,hips,hip_rotation,joints):
    kind,style,u = c['step']
    contacts = {}
    for side,sign in [('L',1),('R',-1)]:
        phase = (u+(0 if side=='L' else .5))%1
        ankle,turn = contact(shoes[side],style,kind,phase,sign)
        a,b,h = [joints[k+side] for k in ('Thigh','Knee','Ankle')]
        hip = hips+hip_rotation@(a-joints['Pelvis'])
        reach = (a-b).length+(h-b).length-.35
        height = sqrt(max(0,reach**2-(hip.xy-ankle.xy).length_squared))
        gap=hip.z-ankle.z-height
        hips.z -= .5*(gap+sqrt(gap*gap+1.2))
        contacts[side] = ankle,turn
    return contacts


def stance(key,i,c,shoes,hips,rotation,joints):
    # Shared footprints from the relaxed stance through the crouch and back.
    # No ankle interpolation across a change of support.
    style=profile()
    amount={'Relaxed':0,'Squat_Down':smooth(i/27),'Squat_Hold':1,'Squat_Up':smooth(1-i/27)}[key]
    width=15 if style=='male' else 13
    hips.x *= .55
    hips.y = 2.5+amount*16
    hips.z += amount*7
    contacts={}
    for side,sign in [('L',1),('R',-1)]:
        points,base,heading=shoes[side]
        angle=sign*radians(11 if style=='male' else 8)-heading
        turn=M.Rotation(angle,3,'Z')@M.Rotation(base,3,'X')
        z=-float((points@np.array(turn[2])).min())
        foot=V((sign*width,-sign*6,z))
        a,b,h=[joints[k+side] for k in ('Thigh','Knee','Ankle')]
        hip=hips+rotation@(a-joints['Pelvis'])
        reach=(a-b).length+(h-b).length-.35
        hips.z-=max(0,hip.z-z-sqrt(max(0,reach**2-(hip.xy-foot.xy).length_squared)))
        contacts[side]=foot,turn.to_4x4()
        suffix='_'+side.lower()
        c['calf'+suffix]=(c['thigh'+suffix]+c['foot'+suffix])*.5+V((sign*8,-28,0))
        for joint in ('hand','middle_01'):
            c[joint+suffix]+=amount*V((-sign*6,-16,10))
    return contacts
