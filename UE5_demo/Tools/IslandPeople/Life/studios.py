"""Furnish safe corners of the installed 8132 offices and studios.

The serialized kit already owns a desk, keyboard and task chair. Reuse its
geometry and work from structural floor plates, irrespective of names and
who happens to be in the current world. All distances below are metres.
"""
import math, struct, zlib
from collections import defaultdict, Counter
import numpy as np
from scipy.spatial import cKDTree
from floorplans import floors
from fittings import Room


def drawing(mode):
    """A small static illustration on the existing physical LCD.

    Keep it in the close geometry batch, so an occupied desk never needs a
    separate widget, texture update, or draw call per monitor.
    """
    r=Room()
    g=r.close
    ink=(.077,.119,.18)
    paper=(.90,.84,.68)
    sky=(.26,.456,.552)
    gold=(.972,.67,.230)
    warm=(.751,.296,.158)
    def poly(points,tone,plane=0):
        pts=[(-.023+x,.130-plane*.00077,1.12+y) for x,y in points]
        g.face(26,tone,pts,normal=(0,-1,0))
    def rect(x,y,w,h,c,plane=0):
        poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,plane)
    rect(-.280,.134,.56,.018,sky)
    rect(-.27,.138,.064,.008,paper,1)
    rect(-.274,-.143,.034,.262,ink)
    for k in range(7):rect(-.266,.096-k*.034,.017,.015,gold if k==3 else sky,1)
    for k,c in enumerate((warm,gold,paper,sky)):
        rect(.183,.09-k*.032,.023,.019,c,1)
        rect(.213,.098-k*.032,.054,.005,sky,1)
    for k in range(5):
        rect(.184,-.05-k*.016,.078-.009*(k%3),.004,sky,1)
    if mode==0:
        rect(-.22,-.114,.38,.216,paper)
        rect(-.212,-.105,.364,.198,sky,1)
        pts=[(.058+.038*math.cos(i*math.pi/8),.041+.038*math.sin(i*math.pi/8)) for i in range(16)]
        for i in range(16):poly([(.058,.041),pts[i],pts[(i+1)%16]],gold,2)
        for x,y,s,c,h in [(-.11,.072,.099,warm,3),(.044,.012,.101,ink,4),(-.031,.041,.144,ink,4)]:
            poly([(x-s,-.105),(x+s,-.105),(x,y)],c,h)
        rect(-.212,-.105,.364,.04,ink,5)
        for k in range(3):rect(.037+.008*k,-.081-.009*k,.062-.012*k,.003,gold,6)
    else:
        rect(-.211,-.117,.352,.219,paper)
        rect(-.193,.061,.163,.017,ink,1)
        for k in range(8):rect(-.193,.041-k*.016,.165-.015*(k%4),.006,ink,1)
        for k,h in enumerate((.055,.088,.065,.113,.145)):rect(.003+k*.023,-.084,.017,h,warm if k==4 else sky,1)
    return r


def furnish(p,rooms,atlas,occupied,metrics,roof):
    # A previous layout can include an apartment above or inside a work
    # building. Preserve the complete swept path of every walking actor.
    anchors=atlas.rooms[:,:6].reshape(-1,2,3).astype(float)/100
    lines=[]
    for a,b in anchors:
        n=max(2,min(100,math.ceil(np.linalg.norm(b-a)*2.8)+1))
        lines.append(np.linspace(a,b,n))
    for site,_,path in occupied:
        lines.append(path)
    traffic=cKDTree(np.vstack(lines))
    beds=cKDTree(np.asarray([x[0] for x in occupied]).reshape(-1,3))
    for k in (0,1):p.model(('work',k),drawing(k))
    tables=[]
    count=Counter()
    placed=defaultdict(list)
    for f in sorted(floors(rooms),key=lambda q:(q.door,q.level,q.page)):
        if f.level<2 or f.programme not in ('office','studio','workshop'):continue
        if count[f.door]>=18:continue
        m=f.affine(0,0)[:12].reshape(3,4)[[0,2,1]][:,[0,2,1,3]]
        basis,tile=m[:,:3].astype(float),m[:,3].astype(float)
        if not np.allclose(basis.T@basis,np.eye(3),atol=.01):continue
        good,walk=metrics(atlas,(tile,basis),int(max(f.d,f.w))+1)
        posts=0
        for y in (0.,-2.56,2.56,-5.12,5.12,-7.68,7.68):
            if posts>=6 or count[f.door]>=18:break
            if abs(y)+1.34>f.d:continue
            for sign in (-1,1):
                if posts>=6 or count[f.door]>=18:break
                for inset in (1.38,2.07,2.66,3.35):
                    x=sign*(f.w-inset)
                    if x*sign<3.32:continue
                    if not good(x-sign*.56,y,1.286,.925):continue
                    off=x-sign*1.76
                    if not any(walk([[off,y],[off,y+k*1.09]]) for k in (1,-1)):continue
                    pos=tile+basis@np.array([x,y,.01])
                    if beds.query_ball_point(pos,3.25):continue
                    if any(np.linalg.norm(pos-b)<2.28 for b in placed[f.door]):continue
                    around=traffic.query_ball_point(pos,3.21)
                    line=(traffic.data[around]-pos)@basis
                    if np.any((np.abs(line+[.34*sign,0,0])<[1.54,1.29,2.23]).all(axis=1)):continue
                    if not roof(atlas,pos,basis):continue
                    forward=basis[:,0]*sign
                    right=np.cross([0.,0.,1.],forward)
                    angle=math.atan2(-forward[0],forward[1])
                    chair=pos-.663*forward-.012*right
                    style=int(f.programme=='office')
                    p.put('cafe',pos,angle,1.-(count[f.door]%3)*.034)
                    p.put(('work',style),pos,angle)
                    tables.append(struct.pack('<3i7f',f.door,f.level,style,
                        *(rooms.doors[f.door-1]*100),*(chair*100),math.degrees(angle)+90.))
                    placed[f.door].append(pos)
                    count[f.door]+=1
                    posts+=1
                    break
    assert len(tables)>0
    print('workplaces',len(tables),'buildings',len(count),'seat counts',dict(count))
    return tables

def write_studios(stage,tables):
    crc=zlib.crc32((stage/'ClassicFurniture.bin').read_bytes())
    (stage/'ClassicWork.bin').write_bytes(struct.pack('<iiI',13819,len(tables),crc)+b''.join(tables))
