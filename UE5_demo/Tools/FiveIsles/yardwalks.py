"""Short daytime shopping trips using existing homes and real shop doors.

No parcel is served by crossing a highway. A resident walks on the same
approach that connects the front steps, follows the actual customer aisle
and returns via the same thresholds. Each plot has one permanent route
slot, including places with no resident or shop in the current layout.
"""
from pathlib import Path
from collections import Counter
import math,sys
import numpy as np
from postmarks import HOME,assign
from caravan import lots
from roadbook import read_rows

def doorway(court,h):
    """From behind the door, via the sill and step, to the public walk."""
    elevated=court.lot.elevated
    rise=.083 if elevated else .097
    points=[]
    def add(y,z):points.append((*h.at(h.entry,y),z))
    add(1.53,rise)
    add(.0,rise)
    if elevated:
        add(-.745,.0)
    else:
        add(-2.051,rise)
        add(-2.435,.0)
    add(-2.821,.0)
    # From a wing use the inner drive. Other doors meet the back path.
    x,y=h.porch
    if h.side:points.append((.0,y,.0))
    else:points.append((x,court.lane,.0))
    return points

def route(court,start,end,counter):
    a=doorway(court,start)
    b=doorway(court,end)
    points=list(a)
    if bool(start.side)!=bool(end.side):points.append((.0,court.lane,.0))
    points.extend(b[::-1])
    # The bend inside the shop is the perpendicular projection from the
    # service window to the open aisle running through the door.
    origin=np.array([*court.lot.xy(.0,court.lot.start),court.lot.doorbase])
    axis=court.lot.axes
    window=(counter[:2]-origin[:2])@axis.T
    y=((window-[end.x,end.y])@end.axis.T)[1]
    corner=end.at(end.entry,y)
    points.append((*corner,b[0][2]))
    # Stand a step short, leaving the player a free service point.
    span=np.linalg.norm(window-corner)
    if span>.247:
        gap=window-corner
        points.append((*(corner+gap*max(.42,1.-.682/span)),b[0][2]))
    walk=[]
    for p in points:
        offset=np.array([*(np.asarray(p[:2])@axis),p[2]])
        v=offset+origin
        if walk:
            length=np.linalg.norm(v-walk[-1])
            if length<.041:continue
            walk.extend(np.linspace(walk[-1],v,int(math.ceil(length/14.)),endpoint=False)[1:])
        walk.append(v)
    return np.array(walk)

def generate(selection,review,prior,world,target,output):
    source=prior/'Promenade.tsv'
    old=source.read_bytes()
    assert old.endswith(b'\n')
    existing={int(r[0]) for r in read_rows(source)}
    addresses={int(r[1]):np.asarray(r[5:8],float) for r in read_rows(world/'Directory.tsv') if r[0]=='site'}
    types={int(r[0]):r[5] for r in read_rows(review/'units.tsv')}
    occupied=Counter()
    target.mkdir(exist_ok=True,parents=True)
    # Old clients keep using Promenade.tsv unchanged. This optional extension
    # is also checked for overlapping identifiers against that exact file.
    active=set()
    total=len(old.splitlines())
    with (target/'Errands.tsv').open('wb') as out,(output/'routes.tsv').open('w') as log,(output/'tests.views').open('w') as tests:
        print('qa183\tlots\t0\t0\t0\t0\t12\t0',file=tests)
        for court in assign(lots(selection)):
            code=court.ward*1000+800+occupied[court.ward]
            occupied[court.ward]+=1
            assert occupied[court.ward]<=200 and code not in existing and code not in active
            residents=[h for h in court.doors if h.job in HOME]
            shops=[h for h in court.doors if h.sign]
            assert all(h.job==types[h.key] for h in court.doors)
            if not residents or not shops:continue
            start=residents[(court.seed//21)%len(residents)]
            end=shops[court.seed%len(shops)]
            counter=addresses[2000000+end.key*10]
            active.add(code)
            nodes=route(court,start,end,counter)
            for h,endpoint in ((start,nodes[0]),(end,counter)):
                expected=addresses[h.key]
                assert np.linalg.norm(endpoint-expected)<11.9
                normal=h.axis[1]@court.lot.axes
                sill=expected-np.array([*normal,.0])*.912
                assert np.linalg.norm(nodes-sill,axis=1).min()<.002
            delta=np.diff(nodes,axis=0)
            lengths=np.linalg.norm(delta,axis=1)
            assert lengths.min()>.025 and lengths.max()<21. and 2.<lengths.sum()<1100.
            assert (abs(delta[:,2])<lengths*.54+.18).all()
            print(code,court.label,start.key,end.key,len(nodes),round(lengths.sum(),3),sep='\t',file=log)
            for j,node in enumerate(nodes):
                line='\t'.join(map(str,(code,start.key,end.key,j,*np.round(node,4))))
                out.write((line+'\n').encode('ascii'))
                total+=1
                pts=[node] if j+1==len(nodes) else np.linspace(node,nodes[j+1],math.ceil(lengths[j]/.395),endpoint=False)
                for i,p in enumerate(pts):print(f'errand{code}.{j}.{i}',*np.round(p,4),sep='\t',file=tests)
    print('old routes',len(existing),'visits',len(active),'combined',len(existing|active),'lines',total)
    assert len(existing)<=1600 and 0<len(active)<=448 and total<=240000

if __name__=='__main__':generate(*map(Path,sys.argv[1:]))
