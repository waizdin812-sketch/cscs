"""Walkable paths and work positions are laid out with the shops in local metres.
The same points drive nearby people and parked vehicle components in game.
"""
from math import cos,sin,pi,degrees
import struct
import numpy as np
from region import crc,writeint

# 0 uses the three original resident bodies. Each new mesh keeps its own
# clothes. Draw from both sets, even when several posts share a timetable.
CIVILIANS=(18,4,0,20,17,3,19,0,16,4,20,0,18,4,19,3,16,0,20)
DAILY=(5,23)
RETAIL=(8,22)
PRODUCE=(5,20)
OFFICE=(8,18)
ALL=(0,24)
IDLE,WALK,TALK,SEATED,CHAT,REST=0,1,3,12,13,18

def spot(s,x,y,turn=-90.,mesh=-1,z=0.,hours=DAILY,clip=IDLE,end=None):
    p=s.scene
    a=s.sub(x,y,z).origin
    b=a if end is None else (s.sub(*end).origin if len(end)==3 else s.sub(*end,z).origin)
    index=len(p.activity)
    # Keep assigned uniforms, original residents and parked vehicles fixed.
    if mesh<=0 and mesh!=-2 and clip<30:
        if not hasattr(p,'free_cast'):p.free_cast=[]
        p.free_cast.append(index)
    if mesh==-2:mesh=0
    elif mesh<=0:mesh=CIVILIANS[(index*7+index//5+13)%len(CIVILIANS)]
    assert 0<=mesh<=20 and 0<=hours[0]<hours[1]<=24
    assert clip in (IDLE,WALK,TALK,SEATED,CHAT,REST) or 30<=clip<38
    assert (clip==WALK)==(np.linalg.norm(a-b)>1.12)
    p.activity.append((*a,*b,(degrees(s.angle)+turn)%360.,clip,mesh,*hours))
    category='street_parked' if clip>=30 else 'shop_walkers' if clip==1 else 'shop_people'
    p.stats[category]+=1

def walk(s,x,y,tx,ty,z=0.,mesh=-1,hours=DAILY):
    spot(s,x,y,0,mesh,z,hours,WALK,(tx,ty))

def park(s,x,y,yaw,key,z=.015):
    spot(s,x,y,yaw,0,z,ALL,30+key%8)

def bake(p,check):
    import casting
    casting.arrange(p)
    payload=bytearray(struct.pack('<iII',16001,check,len(p.activity)))
    for item in p.activity:
        payload.extend(struct.pack('<7f4i',*item))
    (p.out/'MarketDay.rdg').write_bytes(struct.pack('<I',crc(payload))+payload)
    with (p.out.parent/'activity.tsv').open('w') as f:
        print('x','y','z','toX','toY','toZ','yaw','clip','skin','from','to',sep='\t',file=f)
        for item in p.activity:print(*(round(x,3) for x in item),sep='\t',file=f)

def port_street(s):
    for i in range(4):
        q=s.sub(0,0,0,i*pi*.5)
        for a in (-1,1):
            for j in range(5):
                if (j*2+i*3+int(a))%4==1 or j==2 and i%2==0:continue
                key=13*i+17*j+int(a)
                park(q,a*4.454,18.312+8.1*j+.433*sin(key*2.19),90 if a<0 else -90,key)
        for x in [-9.716,10.029]:
            # Clear the kiosk recess at the front of the block and leave
            # the service alley open for delivery vans.
            walk(q,x,11.559,x,25.921,.176,hours=(7,23))
            walk(q,x-.337,34.426,x-.419,49.341,.175,hours=(6+i,21))
        if i%2==1:
            walk(q,7.638,9.431,25.213,9.373,.176)
            walk(q,-33.128,9.399,-54.19,9.422,.176)
            walk(q,-57.15,29.63,-9.631,29.623,.021,hours=OFFICE)
            walk(q,53.576,29.838,15.196,29.43,.021,hours=OFFICE)
        if i%2==0:
            spot(q,-10.336,38.07,84,3,.173,(7,20),TALK)
            spot(q,-10.166,39.396,-95,0,.173,(7,20))
        walk(q,-7.266,8.614,7.694,8.472,.019,hours=(6,21))

def shop(s,kind,w,key):
    width=w-3.824
    if kind=='diner':
        spot(s,-width*.272-1.138,4.074,5.,0 if key%3 else 16,.018,(6,23),TALK)
        for j in range(2):
            x=width*.309-.227*j
            mask=1 if j%2 else -1
            spot(s,x,1.979+2.194*(key%3)+mask*.764,-90.*mask,-1,.077,(7,21),SEATED if j else CHAT)
    elif kind=='phone':
        spot(s,1.063,7.337,-90.,3,.017,RETAIL)
        spot(s,-1.247,6.012,88.,-1,.019,(10,19),TALK)
        spot(s,2.66,3.509,110.,-1,.018,(11,20))
    elif kind in ('mart','book'):
        spot(s,width*.271,3.113,-90.,-1,.019,RETAIL)
        spot(s,-width*.263,4.609,84.,-1,.017,(12,18))
    elif kind=='lobby':
        spot(s,-width*.19,6.226,-90.,4 if key%2 else 3,.018,(7,22),TALK)
        if key%2:spot(s,-width*.15,4.473,110.,18,.018,(8,18))

def arcade_street(s):
    for j,y in enumerate((-2.703,-2.08,-1.109,-.307,.69,1.45,2.172,2.928)):
        a=-42.91+3.41*(j%2)
        b=16.7-.91*(j%3)
        walk(s,a,y,b,y+.11*sin(j*1.532),.025,hours=(5+j%4,23-j%3))
        if j%2:walk(s,b,y-.312,a,y-.382,.027,hours=(8,20))
    for k in range(2):
        q=s.sub(-16.34,-8.373 if k==0 else 8.637)
        walk(q,-24.,0,30.,.041,.074,hours=(7,22))
        walk(q,-8.,-.242,21.,-.181,.073,hours=(8,22))
    for j,(x,y) in enumerate([(-34.813,3.174),(-22.576,-3.128),(-14.576,3.064),(-1.17,-3.411),(9.13,3.482)]):
        spot(s,x,y,10.,-1,.029,(8,21),TALK)
        spot(s,x+1.236,y+.204,194.,-1,.029,(8,21))
    walk(s,18.3,.386,42.35,.427,.031,hours=PRODUCE)
    walk(s,33.221,-6.141,34.927,-1.694,.033,hours=(5,22))

def shopkeepers(s,w,index):
    if index in (1,4,6,11,0):
        spot(s,w*.302+.942,3.461,178.,0,.019,(6,22),TALK)
        spot(s,w*.302-.941,3.373,1.,-1,.019,(7,20))
    elif index==7:
        spot(s,w*.172,3.692,-39.,16,.019,(7,21))
    else:spot(s,w*.228,2.988,-80.,-1,.019,(8,21))

def customers(s):
    for j,(y,turn) in enumerate(((3.621,0.),(8.378,pi),(15.041,0.),(19.797,pi))):
        for i,x in enumerate((-13.92,-8.712,8.712,13.92)):
            q=s.sub(x,y,.062,turn)
            key=j*4+i
            spot(q,.806*cos(2.21*key),1.029,-90.+9*sin(key),[16,0,19,20,18,17,0,4][key%8],.012,
                 PRODUCE,IDLE if i%2 else TALK)
            if (i+j*3)%4:
                spot(q,.85*cos(key*1.371),-1.087,90.,-1,.012,(6+key%4,19))
    for j,x in enumerate((-4.314,-1.561,.261,2.116,4.313)):
        walk(s,x,-.683,x+.331,22.317,.076,hours=PRODUCE)
    for j in (-1,1):
        walk(s,16.44*j,11.858,1.41*j,11.696,.078,hours=PRODUCE)

