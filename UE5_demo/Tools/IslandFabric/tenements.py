"""Join the live resident key, landing, entry leaf and household path.
The tenant's movement is independent of both the door pivot and the camera.
All measurements are in metres until the game record is written.
"""
import struct,csv,ast
from math import atan2,degrees
from pathlib import Path
from collections import Counter
import numpy as np
from mesh import Mesh,axes
from fittings import Steel,Ink
from ergonomics import tube,Alloy,Graphite

WIDTH=1.154
HEIGHT=2.328
def leaf(kind):
    """Local +X faces the stair. Stop, hinge and latch share one datum."""
    g=Mesh()
    width=WIDTH
    high=HEIGHT
    wood=[(.408,.222,.131),(.528,.377,.238),(.264,.313,.322)][kind]
    m=6 if kind!=2 else 20
    # Separate stiles mortised into rails. A rated metal leaf has folded
    # edges and a full-width bottom plate in place of fielded timber panels.
    if kind==2:
        g.box(m,wood,(0,width/2,high/2),(.053,width,high))
        g.box(20,Graphite,(0,width-.005,high/2),(.058,.011,high))
        for hand in (-1,1):
            g.box(9,Alloy,(hand*.029,width*.5,.134),(.005,width-.055,.224))
            g.box(20,Graphite,(hand*.029,width-.113,1.021),(.007,.093,.309))
    else:
        rail=.116 if kind==0 else .094
        border=.119 if kind==0 else .088
        for edge in (rail/2,width-rail/2):g.box(6,wood,(0,edge,high*.5),(.053,rail,high))
        breaks=[(.0,.204),(.889,1.019),(2.198,high)] if kind==0 else [(.0,.158),(.643,.736),(1.273,1.366),(1.897,1.99),(2.224,high)]
        for low,top in breaks:
            g.box(6,wood,(0,width/2,(low+top)*.5),(.053,width-2*rail,top-low),omit=(-2,2))
        for (_,a),(b,_) in zip(breaks,breaks[1:]):
            g.box(6,np.array(wood)*.82,(0,width/2,(a+b)/2),(.024,width-2*rail,b-a),omit=(-2,2,-3,3))
            for side in (-1,1):
                panel=[(.012*side,rail,a),(.012*side,width-rail,a),
                       (.012*side,width-rail,b),(.012*side,rail,b)]
                reveal=border*.34
                lip=[(.022*side,rail+reveal,a+reveal),(.022*side,width-rail-reveal,a+reveal),
                     (.022*side,width-rail-reveal,b-reveal),(.022*side,rail+reveal,b-reveal)]
                g.face(6,wood,lip,[(z,y) for _,y,z in lip],(side,0,0))
                for i in range(4):
                    q=[panel[i-1],panel[i],lip[i],lip[i-1]]
                    g.face(6,np.array(wood)*.864,q,[(z,y) for _,y,z in q],(side,0,0))
    # One spindle through both escutcheons, a returned lever, a real key
    # barrel and the angled hood on the viewer. Satin wear follows contact.
    latch=width-.105
    for s in (-1,1):
        for z,r in [(1.021,.039),(.919,.027),(1.53,.019)]:
            y=width/2 if z>1.4 else latch
            tube(g,9,Alloy,(s*.024,y,z),(s*.039,y,z),r,12)
            tube(g,20,Ink,(s*.039,y,z),(s*.041,y,z),r*.72,12)
        tube(g,9,Steel,(s*.035,latch,1.021),(s*.087,latch,1.021),.014)
        tube(g,9,Steel,(s*.087,latch+.009,1.021),(s*.087,latch-.129,1.021),.012)
        tube(g,9,Steel,(s*.087,latch-.123,1.021),(s*.067,latch-.123,1.021),.012)
        g.box(9,Alloy,(s*.042,latch,.918),(.003,.004,.019))
    for z in (.259,1.127,2.023):
        tube(g,9,Alloy,(-.026,0.,z-.061),(-.026,0.,z+.061),.012)
    return list(g.arrays())

def plate(f,plan,sign):
    field=axes(f.pose)
    return (f.door,f.level,plan,sign,*field.ravel())

def snapshot(p,units):
    rows=list(csv.DictReader((p.out/'rooms.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    compiled=[]
    for f,row in zip(units,rows,strict=True):
        if f.programme!='flat':continue
        members=[(int(k[4:]),s) for k,x,y,s in ast.literal_eval(row['modules']) if k.startswith('unit')]
        assert sorted(s for _,s in members)==[-1,1]
        for plan,sign in members:compiled.append(plate(f,plan,sign))
    with (p.out/'households.tsv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp,delimiter='\t')
        w.writerow(['door','level','plan','side']+['m'+str(i) for i in range(12)])
        w.writerows(compiled)
def assign(data,out):
    rooms=np.fromfile(data/'Lanwan/Interior.bin','<f4').reshape(-1,8)
    mask=np.flatnonzero(rooms[:,7]==0)
    a,b=rooms[mask,:3]*.01,rooms[mask,3:6]*.01
    from scipy.spatial import cKDTree
    tree=cKDTree((a+b)*.5)
    slots=list(csv.DictReader((out/'households.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    keys=set()
    payload=bytearray()
    counts=Counter()
    with (out/'tenants.tsv').open('w',encoding='utf-8-sig',newline='') as outfp:
        w=csv.writer(outfp,delimiter='\t')
        w.writerow('door level side plan finish resident x y z heading'.split())
        for row in slots:
            door,level,plan,sign=[int(row[k]) for k in ('door','level','plan','side')]
            basis=np.array([float(row['m'+str(i)]) for i in range(12)]).reshape(3,4)
            at=lambda x,y:basis@np.array([x*sign,y,0.,1.])
            old=at(4.51,.51)
            candidates=tree.query_ball_point(old,.453)
            assert len(candidates)<=1, (door,level,sign,candidates)
            key=-1 if not candidates else int(mask[candidates[0]])
            if key>=0:
                assert key not in keys
                assert abs(float(rooms[key,2])*.01-old[2])<.39
                keys.add(key)
            pivot=at(2.172,-3.57)
            # Keep a standing guest clear of the 1.154 m sweep and leave
            # the main walking line free (unit-local points for all plans).
            resident=at(3.966,-1.953)
            answer=at(3.868,-3.456)
            normal=-sign*basis[:,0]
            yaw=degrees(atan2(normal[1],normal[0]))
            style=2 if plan==5 else 1 if plan in (1,3) else 0
            counts[style]+=1
            payload.extend(struct.pack('<iii10f',key,door,style,*np.r_[pivot,resident,answer]*100,yaw))
            w.writerow((door,level,sign,plan,style,key,*np.round(pivot,5),round(yaw,4)))
    assert len(keys)>=len(slots)*.96,(len(keys),len(slots))
    with (out/'Homes.bin').open('wb') as fp:
        fp.write(struct.pack('<3i2f',13244,len(slots),len(rooms),WIDTH*100,HEIGHT*100))
        for i in range(3):
            sections=leaf(i)
            fp.write(struct.pack('<i',len(sections)))
            for m,v,f in sections:
                assert ((np.linalg.norm(v[:,3:6],axis=1)-1.)**2<1.e-6).all()
                fp.write(struct.pack('<3i',m,len(v),f.size))
                fp.write(v.tobytes())
                fp.write(f.tobytes())
        fp.write(payload)
    print('apartments',len(slots),'resident matches',len(keys),'added',len(slots)-len(keys),counts)
if __name__=='__main__':
    import sys
    assign(*map(Path,sys.argv[1:3]))
