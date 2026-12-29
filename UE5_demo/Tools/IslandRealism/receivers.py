"""Place televisions relative to the furniture used to bind each household.

The two mirrored flats off a shared landing must never share a television.
Solve the local axes from the first two surveyed displacements instead of
relying on a block index. Re-check against the actual fitted table positions.
"""
import struct
from collections import Counter
from pathlib import Path
from functools import lru_cache
from math import degrees
from citywork import *
from region import crc,inventory
from households import entrances,revise

@lru_cache(maxsize=None)
def chassis(w,base,style):
    g,b=Mesh(),Mesh()
    case=(BLACK,(.19,.166,.131),(.073,.086,.097),(.11,.124,.128))[style]
    h=w*9./16
    box(g,69,case,0,.036,0,w+.038,.065,h+.048)
    box(g,69,(.008,.011,.014),0,.003,0,w+.007,.006,h+.008)
    # Feet sit on the tabletop, with enough space to put a book in front.
    for a in (-1,1):
        x=a*.336*w
        for sign in (-1,1):
            g.beam(68,case,(x,.042,-h*.461),(x+a*.049,.037+sign*.074,-base+.006),.014,.016,(1.,0.,0.))
        box(g,68,case,x+.049*a,.037,-base+.006,.029,.163,.012)
        box(b,68,case,x,-.002,-h*.5-.013,w*.21,.011,.019)
        for j in range(9):
            box(b,68,BLACK,x+(j-4)*.013,-.009,-h*.5-.012,.006,.006,.011)
    box(b,68,ALLOY,0,-.002,-h*.5-.013,w*.074,.009,.009)
    box(b,59,(.45,.018,.009),-.419*w,-.004,-h*.5-.013,.008,.011,.006)
    box(b,69,case,0,.076,.002,w*.713,.037,h*.618)
    for i in range(9):
        box(b,68,BLACK,0,.096,.011+(i-4)*.012,w*.44,.008,.005)
    return g,b

def read(data):
    f=inventory.Reader(data)
    code,n=f.ints(2)
    assert code==13812
    for j in range(n):
        address,flat,kind,mirror,m=f.ints(5)
        yaw,w=f.array(1,2)[0]
        points=f.array(1+m,3).astype(float)*.01
        yield j,address,flat,kind,mirror,yaw,points
    assert f.cursor==len(data)

def frame(local,world):
    local=np.array(local,float)
    m=np.linalg.lstsq(np.c_[local,np.ones(len(local))],world,rcond=None)[0]
    assert np.max(abs(np.eye(2)-m[:2]@m[:2].T))<.006,(local,world,m)
    assert np.max(abs(np.c_[local,np.ones(len(local))]@m-world))<.005
    return lambda x,y,z=0.:m[2]+x*m[0]+y*m[1]+[0.,0.,z]

def receivers(p,citizens=None):
    raw=((citizens or p.data/'Citizens')/'RestSites.bin').read_bytes()
    for mask in (1,2):
        sites=entrances(*p.rural_plans[mask])
        bind(p,revise(p,raw,sites) if mask==1 else raw,mask,sites)

def bind(p,raw,mask,sites):
    rows=[];counts=Counter()
    places=set()
    for num,key,flat,kind,mirror,yaw,q in read(raw):
        if kind==1:continue    # A shared sitting room, even in a two-bed flat
        if kind==0:
            at=frame([(2.172,-3.57),(3.966,-1.953),(4.131,-.058),(4.182,1.672)],q[:4])
            # An open kitchen is opposite the sofa. Use the far side of the
            # coffee table for a compact freestanding 42-inch television.
            tv=at(4.665,-.613,.836)
            # Seated tracks are based at the ankles. Leave the hips over
            # the front half of the cushion, not inside the back rest.
            seat=at(5.533,-.929,.052)
            forward=at(4.533,-.929,.052)-seat
            width,base=.926,.395
        elif kind==4:
            at=frame([(.13,-.9),(-1.39,-.51),(-1.4,.63)],q[1:4])
            half=2.42-np.dot(q[4]-at(0.,0.),at(1.,0.)-at(0.,0.))
            assert min(abs(half-4.15),abs(half-4.85))<.01
            tv=at(half-2.078,-1.47,.883)
            seat=at(half-1.295,-1.746,.053)
            forward=at(half-2.295,-1.746,.053)-seat
            width,base=.946,.409
        elif kind==2:
            wide=np.linalg.norm(q[2]-q[1])>1.53
            at=frame([(.89,-4.),(.34,.17),(-1.5,.41)if wide else (-.89,.58)],q[:3])
            # Work out the plan from the actual geometry. Include the door
            # hand in the match, so the dining bench is always on its wall.
            assert sites[key][0]=='home' and np.linalg.norm(at(0.,0.)-sites[key][5:8])<.02
            plan=sites[key][3]
            x=2.22+.105*(plan%4)
            round_table=plan in (2,4,5)
            # Back wall of the porch, clear of the stove return.
            tv=at(2.351,-3.451,1.292)
            seat=at(x,.55+.948 if round_table else 1.476,.007)
            forward=at(x,.0,.007)-seat
            width,base=1.10,.422
        elif kind==3:
            at=frame([(1.93,-.94),(-1.56,-.85),(-3.31,.217)],q[1:4])
            assert sites[key][0]=='shop' and np.linalg.norm(at(0.,0.,-3.495)-sites[key][5:8])<.02
            tv=at(-.521,-2.019,1.228)
            seat=at(-.32,2.576,.008)
            forward=at(-.32,1.576,.008)-seat
            width,base=1.079,.416
        else:continue
        angle=atan2(forward[1],forward[0])
        setpos=Local(p,tv,angle-pi*.5)
        g,b=chassis(width,base,(key+max(flat,0)*3)%4)
        # Flats share one surveyed placement in the two furnished layouts.
        # Cottages and shop mezzanines retain their own site-specific poses.
        if kind in (2,3) or mask==1:
            layer=mask if kind in (2,3)else 3
            setpos.put(g,15,False,detail=layer);setpos.put(b,15,False,detail=layer)
        if kind in (2,3):
            stand=Mesh()
            cap(stand,4,TEAK,0,.073,-tv[2]+seat[2]-.011,1.228,.422,tv[2]-seat[2]-base+.011)
            for a in (-1,1):
                box(stand,6,WOOD,a*.302,-.153,-base-.268,.582,.037,.386)
                box(stand,20,GOLD,a*.069,-.183,-base-.262,.068,.035,.028)
            setpos.put(stand,10,True,detail=mask)
        assert tuple(np.round(tv*10))not in places,(num,key,flat)
        places.add(tuple(np.round(tv*10)))
        rows.append((key,flat,kind,*q[0]*100.,*tv*100.,*seat*100.,degrees(angle),width*100.))
        counts[kind]+=1
    print('receivers',counts)
    assert counts[0]>900 and counts[4]>8
    prefix=''if mask==1 else 'Survey'
    for kind,n in counts.items():p.stats[prefix+'tv_type_'+str(kind)]=n
    with (p.out.parent/(prefix+'TV.tsv')).open('w')as f:
        for r in rows:print(*np.round(r,4),sep='\t',file=f)
    packed=b''.join(struct.pack('<3i11f',*r)for r in rows)
    (p.out/(prefix+'Receivers.rdg')).write_bytes(struct.pack('<iIIi',16001,crc(raw),crc(packed),len(rows))+packed)
