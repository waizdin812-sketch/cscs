"""Build the first Civic layer separately from installed island content."""
import sys
import struct
import zlib
from pathlib import Path

import numpy as np
from estate import Estate, Block, ROOM, STREET, AIR, TRACK, WHARF, PAVERS, LAWN
from structures import (Mesh, box, bench, rings, chalk, slate, steel, cream,
                        timber, clay, cement, pitch, skyglass, porcelain, pi)
from sites import height
import shipping


def hall(b, title, w, d, h, colour, opening=4):
    """Open entrance, recessed glazing, projecting roof and sheltered approach."""
    b.cover('floor',0,0,0,w,d,2,cement,ROOM)
    b.box('roof',0,slate,0,0,h,w+1,d+1,.32)
    b.box('rear',0,colour,0,d/2,h/2,w,.28,h)
    for sign in (-1,1):
        b.box('return',0,colour,sign*w/2,0,h/2,.28,d,h)
        span=(w-opening)/2
        centre=sign*(opening+span)/2
        for z,t in ((.46,.92),(h-.54,1.08)):
            b.box('spandrel',0,colour,centre,-d/2,z,span,.32,t)
        b.box('window',20,skyglass,centre,.15-d/2,(h-.16)/2,span,.07,h-2)
        for u in np.linspace(opening/2,w/2,int(span/2)+2):
            b.box('mullion',20,steel,sign*u,-d/2,h/2,.14,.33,h)
        b.box('porch post',20,steel,sign*(opening/2+.8),-d/2-2.5,1.8,.18,.18,3.6)
    b.box('lintel',0,colour,0,-d/2,(h+3.6)/2,opening,.3,h-3.6)
    b.box('canopy',20,slate,0,-d/2-1.45,3.6,opening+3,3,.18)
    label=Mesh()
    b.print(label,title,'',(0,0,0),min(9,w*.75),1.04)
    b.put(('sign',title),label,0,-d/2-.26,4.38,kind=14)
    b.leg(title,(0,-d/2-3,.02),(0,0,.02))


def site(e,key,name,x,y,w,d,yaw=0,z=None):
    e.enter(name,key)
    if z is None:
        # Include the runway and station approaches when setting one datum.
        bounds={2382:(-600,600,-238,49),2383:(-75,75,-390,90)}
        l,r,t,bottom=bounds.get(key,(-w/2,w/2,-d/2,d/2))
        yy,xx=np.mgrid[y+t:y+bottom+1:2,x+l:x+r+1:2]
        ground=height(e.h,np.stack((xx,yy),axis=-1))
        z=max(4.8,float(ground.max())+1.2)
        print('datum',name,ground.min(),ground.max(),z)
    b=Block(e,(x,y,z),yaw)
    if key==2383:
        b.cover(name,-16.5,0,-.02,117,d,2,cement,PAVERS,depth=z+32)
    else:
        b.cover(name,0,0,-.02,w,d,2,cement,PAVERS,depth=z+32 if key<2384 else 1.2)
    return b


def entry(b,key,title,role,y):
    b.door(key,title,role,0,y)
    b.leg('入口',(0,y-5,.02),(0,y+3,.02))


def base(e):
    b=site(e,2380,'西北岬角军事基地',-680,-795,330,250,pi)
    b.cover('service',0,-65,0,11,120,2,pitch,STREET)
    for s in (-1,1):
        b.box('gate wall',0,dark,s*86,-124,1.4,157,.32,2.8)
        b.box('side wall',0,dark,s*164,0,1.4,.32,248,2.8)
        hall(b.inset(s*13,-114),'岗亭',9,7,5,dark)
    b.box('rear wall',0,dark,0,124,1.4,328,.32,2.8)
    hall(b,'值勤楼',38,24,7,dark)
    entry(b,2380,'西北基地值勤楼','office',-12)
    for i in range(3):
        hall(b.inset(-97,-60+58*i),'营房 '+str(i+1),62,19,5.5,dark)
    hall(b.inset(92,62),'机库',83,49,14,steel,23)
    hall(b.inset(95,-39),'维修库',51,25,8,steel,9)
    b.cover('apron',95,6,0,89,54,2,slate,AIR)
    for a in (-1,1):
        b.box('helipad',0,porcelain,95+a*4,6,.015,1.3,15,.03,solid=False)
    b.box('helipad',0,porcelain,95,6,.015,8,1.3,.03,solid=False)


dark=(.29,.33,.29)


def school(e):
    b=site(e,2381,'南埠学校',876,1688,174,229,pi)
    hall(b,'南埠学校',76,24,6,clay)
    entry(b,2381,'南埠学校','school',-12)
    for s in (-1,1):
        for i in range(3):
            x=s*(7+12*i)
            b.box('board',20,dark,x,11.7,1.7,6,.12,1.5)
            b.box('partition',0,cream,x+s*5.9,3,2.6,.16,17,5.2)
            for j in range(4):
                for k in (-1,1):
                    b.box('desk',4,timber,x+k*2,j*2.8-4,.74,2,.75,.08)
                    for t in (-1,1):
                        b.box('legs',20,steel,x+k*2+t*.84,j*2.8-4,.35,.07,.55,.7)
                    b.put('bench',bench,x+k*2,j*2.8-5,yaw=pi,kind=18)
    hall(b.inset(-58,-48),'图书馆',35,28,7,cream)
    hall(b.inset(58,-48),'食堂',36,26,6,cream)
    hall(b.inset(56,61),'体育馆',44,62,11,clay)
    b.cover('pitch',-31,61,0,89,70,2,(.13,.33,.16),LAWN)
    for x in (-41,0,41):
        b.box('field line',0,chalk,x-31,61,.01,.14,61,.02,solid=False)
    for y in (-30.5,30.5):
        b.box('sideline',0,chalk,-31,61+y,.01,82,.14,.02,solid=False)
    b.cover('pickup',0,-98,0,170,9,2,pitch,STREET)


def transport(e):
    b=site(e,2382,'北湾区域机场',1430,-670,214,98,pi)
    hall(b,'北湾机场',132,36,9,cream,8)
    entry(b,2382,'北湾区域机场','terminal',-18)
    for x in range(-52,53,8):
        if abs(x)>8:
            b.put('bench',bench,x,6,kind=18)
            b.box('check in',4,timber,x,-4,.56,5,1.4,1.12)
    b.box('tower',0,cement,89,5,14,9,9,28)
    b.box('control',20,skyglass,89,5,29,15,15,4)
    b.box('crown',0,slate,89,5,31.3,17,17,.6)
    depth=b.origin[2]+32
    b.cover('apron',0,94,0,320,92,2,cement,AIR,depth=depth)
    b.cover('taxiway',0,166,0,24,52,2,pitch,AIR,depth=depth)
    plane=Mesh()
    rings(plane,0,porcelain,[(x,0,3) for x in (-17,-9,10,14,17)],
          [.45,1.85,1.85,1.48,.26],20)
    for s in (-1,1):
        box(plane,20,chalk,-2,s*8,2.4,4.5,16,.38,s*.32)
        box(plane,20,slate,-13,s*3,3.3,2.6,6,.25,s*.27)
        rings(plane,20,steel,[(-1,s*6,1.32),(3,s*6,1.32)],1.05)
        for x in range(-9,12):
            box(plane,20,slate,x,s*1.81,3.3,.52,.1,.46)
        for x in (-4,10):
            box(plane,20,slate,x,s*.75,.7,.7,.4,1.4)
    box(plane,20,clay,-14,0,6,3,.38,6)
    for x in (-80,-30,30,80):
        b.put('regional jet',plane,x,90,yaw=-pi/2)
    for i in range(24):
        x=-575+50*i
        b.cover('runway',x,215,0,50,46,2,pitch,AIR,depth=depth)
        b.box('stripe',0,chalk,x,215,.012,25,.75,.024,solid=False)
    b=site(e,2383,'涧口火车站',1310,-182,150,108,pi)
    hall(b,'涧口站',63,35,9,clay,7)
    entry(b,2383,'涧口火车站','terminal',-17.5)
    depth=b.origin[2]+32
    b.cover('platform',48,0,0,12,170,2,cement,PAVERS,depth=depth)
    b.cover('concourse',38,0,0,10,16,2,cement,PAVERS,depth=depth)
    b.cover('platform edge',56,0,0,4,170,2,chalk,PAVERS,depth=depth)
    b.box('platform roof',20,slate,48,0,5,13,140,.26)
    for y in range(-64,65,8):
        b.box('post',20,steel,48,y,2.5,.23,.23,5)
    for y in range(-75,376,30):
        b.cover('ballast',60,y,-.88,4,30,2,slate,TRACK,depth=depth)
        for x in (59.28,60.72):
            b.box('rail',20,steel,x,y,-.78,.09,30,.2)
        for k in range(-14,15):
            b.box('tie',4,timber,60,y+k,-.84,2.6,.24,.08)
    for y in range(-44,45,22):
        b.box('car floor',20,steel,60,y,-.13,3.2,21,.26)
        b.box('car roof',20,slate,60,y,3.1,3.3,21,.25)
        for s in (-1,1):
            b.box('car end',20,cream,60,y+s*10.45,1.5,3.2,.1,3)
            for side in (-1,1):
                x=60+side*1.55
                for h,t,c in ((.55,1.1,porcelain),(1.7,1.2,skyglass),(2.65,.7,clay)):
                    b.box('car side',20,c,x,y+s*5.75,h,.12,9.5,t)
                b.box('bogie',20,slate,60+side*.72,y+s*7,-.47,.4,3,.42)
        b.box('boarding step',20,steel,58.2,y,-.06,.4,2,.12)
        b.leg('站台上车',(54,y,.02),(60,y,.02))


def harbour(e,key,title,x,y,yaw):
    b=site(e,key,title,x,y,210,46,yaw,3.6)
    hall(b.inset(0,7),title,65,22,7,cream,6)
    entry(b,key,title,'terminal',-4)
    for i in range(-96,97,12):
        for j in (-20,19):
            b.box('pier pile',0,cement,i,j,-18,1.2,1.2,36)
        b.box('bollard',20,steel,i,-21,.38,.55,.55,.76)
    for i in range(-26,27,4):
        if abs(i)>4:b.put('bench',bench,i,10,kind=18)
    b.leg('候船厅至岸边',(0,7,.02),(0,-22,.02))


def ship(e):
    hull=Mesh()
    def rib(x,w):
        return np.array([(x,-w,3.6),(x,-w,-1),(x,-.72*w,-6.85),
                         (x,.72*w,-6.85),(x,w,-1),(x,w,3.6)])
    sections=[rib(*p) for p in shipping.RIBS]
    for a,b in zip(sections,sections[1:]):
        for i in range(6):
            j=(i+1)%6
            hull.face(20,slate if i!=5 else cement,np.array([a[i],a[j],b[j],b[i]]))
    for a in (sections[0],sections[-1]):
        for i in (0,1):
            q=a[[i,i+1,4-i,5-i]]
            hull.face(20,slate,q[::-1] if a is sections[0] else q)
    e.mobilepart(0,'hull',hull,solid=True)
    for level in range(5):
        m=Mesh()
        w=170-level*13
        box(m,0,porcelain,0,0,1.9,w,23,3.8)
        box(m,0,chalk,0,0,3.8,w+4,27,.24)
        for s in (-1,1):
            for x in range(-int(w/2)+2,int(w/2),4):
                box(m,20,skyglass,x,s*11.54,2,2.9,.12,1.45)
        e.mobilepart(0,('deck',level),m,(0,0,3.6+level*3.8),solid=True)
    m=Mesh()
    for x in (-28,-6):
        box(m,20,clay,x,0,26,9,8,8)
        box(m,20,slate,x,0,30,9.4,8.4,1)
    box(m,20,skyglass,54,0,24,13,28,3)
    e.mobilepart(0,'bridge',m,solid=True)


def build(data,fit,out,font):
    e=Estate(data,fit,out,font)
    base(e)
    school(e)
    transport(e)
    harbour(e,2384,'西南客运港',-668,2901,pi)
    harbour(e,2385,'东北客运港',2638,86,pi/2)
    ship(e)
    e.write(shipping.write(e.h,out))
    blob=(out/'Civic.rdg').read_bytes()
    raw=zlib.decompress(blob[4:])
    assert len(raw)==struct.unpack_from('<i',blob)[0]
    assert struct.unpack_from('<9i',raw)[0]==13291
    assert len(e.named)==6 and e.mobile and np.isfinite(e.z).all()
    assert e.z[e.plan!=0].min()>0 and not np.any(e.roof[e.plan!=0])
    print('CIVIC_OK',len(raw))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
