"""Assign inset bays to surveyed doors via the existing footway network.

The street is closed to foot traffic except for an exit around the driver's
own parked car and the original pedestrian crossings. Local lamp posts,
delivery routes, doorstep swings and the full paths of earlier pedestrians
are considered before designating any part of a street for parking.
"""
import csv,math,os,sys
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
import cv2
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
from branchwalk import BuiltStreet,readings,align,rows,unit,flare,slab,pixels
from motorgraph import motorways,chain,cross,sample,BLOCK
from townslots import Pocket,INSET,LIP,RAMP,FLAT,TAPER,checks
from neighbourhoods import QUARTERS
from districts import DIST

@dataclass
class Visit:
    key:int
    job:str
    hours:tuple
    end:np.ndarray
    title:str
    def row(self,pocket,walk):
        return [pocket.number,pocket.ward,pocket.road,pocket.station,self.key,self.job,*self.hours,
                *np.round(walk,5).ravel()]

def ground_paths(site,proved):
    if site[0]!='site':return None
    code=int(site[1])
    if not (1500<=code<6500 and code//100==int(site[2])):return None
    kind=site[3]
    job={'hotel':'store','motel':'store','home':'home','station':'post',
         'cafe':'coffee','restaurant':'meal','warehouse':'cargo','market':'fresh',
         'clinic':'medical','rescue':'medical','shop':'store','store':'supplies',
         'garage':'repair','museum':'archive','library':'archive','radio':'radio',
         'marina':'boats','office':'office','ferry':'post','school':'office',
         'workshop':'repair','mall':'store','diner':'meal','bakery':'bake',
         'farm':'grain','factory':'packer','harbour':'nets','lodge':'store'}.get(kind)
    if code%100 in (30,50):
        q=QUARTERS[code//100]
        job=(q.main if code%100==30 else q.other).craft
    if not job:return None
    angle=math.radians(float(site[8]))
    forward=np.array([math.cos(angle),math.sin(angle),.0])
    sill=np.asarray(site[5:8],float)-.912*forward
    if proved.query(sill)[0]>.112:return None
    return code,job,forward,sill

def visits(zone,records,side,proved):
    for site in records:
        address=ground_paths(site,proved)
        if not address:continue
        code,job,forward,sill=address
        base=sill-zone.origin
        if abs(base[2])>.923:continue
        # Most doors have one low step. Keep an additional landing at
        # raised cottages, with the ascent entirely along the steps.
        stop=zone.fronts.get(code)
        if stop is None:
            reach=max(3.72,2.08+.384*math.ceil(max(.0,base[2]+.05)/.16))
            stop=base[:2]-reach*forward[:2]
        start=zone.origin+np.r_[stop,.084]
        if np.linalg.norm(start-sill)>7.71:continue
        end=unit([start,sill-2.04*forward,sill,sill+2.184*forward])
        yield Visit(code,job,tuple(map(int,site[10:12])),end,site[4])
    for h in side:
        path=unit([*h.exit(.271),*h.head(.271)])[::-1]
        site=next(r for r in records if int(r[1])==h.code)
        yield Visit(h.code,h.job,tuple(map(int,site[10:12])),path,site[4])

def traffic(world,sites):
    # Measure every segment, including between the knots of a long walk.
    paths=defaultdict(list)
    for r in rows(world/'Promenade.tsv'):
        paths[r[0]].append(np.asarray(r[4:7],float))
    deliveries=defaultdict(list)
    for r in sites:
        if r[0]=='drive':deliveries[r[1]].append(np.asarray(r[2:5],float))
    result=[]
    for table in (paths,deliveries):
        allpts=[]
        for points in table.values():
            p=np.array(points)
            s=chain(p)
            allpts.append(sample(p,s,np.arange(.0,s[-1]+.21,.224)))
        result.append(cKDTree(np.vstack(allpts)))
    return result

def positions(zone,lanes,side,crowd):
    occupied=set()
    near,pickups=crowd
    for label,lane in sorted(lanes.items()):
        k=zone.k
        if k not in (lane.a,lane.b):continue
        inbound=k==lane.b
        v=np.rint((lane.last if inbound else lane.first)[:2])
        direction=(int(np.arctan2(v[1],v[0])*2./np.pi)%4)
        branch=direction*8+int(inbound)*4
        # Two highland roads use the same western arm in the quarry
        # and two roads share the approach to the south market square.
        # Give the common pavement to a single measured approach.
        if branch in occupied:continue
        occupied.add(branch)
        first,across=v,cross(v)
        for index,where in enumerate((34.67,55.38,78.45,99.51)):
            n=1600+(k-15)*32+branch+index
            jitter=(((n*17+19)%37)-18)*.041
            for dx in (.0,.98,-.98,1.27,-1.27):
                distance=round(where+jitter+dx,3)
                if not inbound and min(abs(distance-s) for s in (20.,68.,100.))<5.41:continue
                s=-distance if inbound else distance
                pocket=Pocket(n,k,label,s)
                car=pocket.here(lane)
                here=car-zone.origin
                # Allow clearance for wide vans and the path around them.
                if pickups.query(car)[0]<5.5:continue
                who=near.query_ball_point(car,4.3)
                if who:
                    pts=near.data[who,:2]-car[:2]
                    if ((abs(pts@first)<3.26)&(abs(pts@across)<1.556)).any():continue
                box=here[:2]+np.array([i*v+j*across for i in (-2.89,2.89) for j in (-1.25,1.21)])
                x,y=pixels(box).T
                if np.any(zone.solid[y.min():y.max()+1,x.min():x.max()+1]):continue
                slab(zone.solid,box,255)
                # Keep original paths near the back edge of the pavement.
                for a,b,price in [(-5.6,.0,30.),(.0,1.71,6.3)]:
                    strip=here[:2]+np.array([i*v+j*across for i in (-FLAT,FLAT) for j in (a,b)])
                    slab(zone.cost,strip,price)
                yield pocket
                break

def walkout(pocket,lane,zone,way):
    # Drivers leave from the left door. Use the nose or the boot to
    # reach the sloping lip without stepping through the parked vehicle.
    u,v=pocket.basis(lane)
    park=pocket.here(lane)
    def p(x,y,lift):
        return park+np.r_[u*(x*way)+v*y,lift-.012]
    return np.asarray([p(0.,-1.629,.009),p(2.59,-1.637,.009),p(3.54,-1.16,.009),
                       p(3.85,.0,.009),p(3.85,LIP-INSET,.011),
                       p(3.85,RAMP-INSET,.095),p(3.85,2.043,.095)])

def join(zone,lanes,records,side,proved,crowd):
    for lane in {s.road:s.street for s in side}.values():
        fn=lane.base().local
        slab(zone.cost,[fn(x,y) for x in (-.84,.84) for y in (-.98,.13)],1.085)
        slab(zone.level,[fn(x,y) for x in (-.84,.84) for y in (-.18,.13)],.122 if lane.axis%2 else .116)
    if zone.k==55:
        slab(zone.cost,[(-zone.street-u,v) for u in (1.892,5.363) for v in (19.047,83.0)],1.137)
        flare(zone)
    stops=list(positions(zone,lanes,side,crowd))
    buildings=list(visits(zone,records,side,proved))
    zone.prepare()
    results=[]
    for pocket in stops:
        lane=lanes[pocket.road]
        costs={}
        for way in (1,-1):
            walk=walkout(pocket,lane,zone,way)
            start=walk[-1][:2]-zone.origin[:2]
            off,key=zone.tree_ix.query(start)
            if off>.668:continue
            p=pixels((walk[2:,:2]-zone.origin[:2]))
            if np.min(zone.dist[p[:,1],p[:,0]])<.487:continue
            early=[]
            for b in buildings:
                finish=b.end[0,:2]-zone.origin[:2]
                if np.linalg.norm(start-finish)>94.:continue
                gap,last=zone.tree_ix.query(finish)
                if gap>1.24:continue
                early.append((b,finish))
            for b,end in early:
                path=zone.trace(start,end)
                if path is None:continue
                points=unit([*walk,*path,*b.end])
                along=chain(points)
                if along[-1]>145. or min(np.diff(along))<.018:continue
                if len(points)>249:continue
                if np.min(np.linalg.norm(points[1:-1]-b.end[-2],axis=1))>.001:continue
                if b.key in costs and costs[b.key][0]<along[-1]:continue
                costs[b.key]=(along[-1],b,points)
        for length,b,path in sorted(costs.values(),key=lambda rec:(rec[0],rec[1].key)):
            results.append((pocket,length,b,path))
    print('kerb',zone.k,'possible',len(stops),'connected',len({r[0] for r in results}),
          'fronts',len(buildings),'options',len(results),flush=True)
    for key in ('nodes','tree_ix','graph','before','scores','ids','dist','allowed','cost','solid','level'):
        if hasattr(zone,key):delattr(zone,key)
    return results

def choose(candidates,excluded,out):
    # Favour the local shops and lodgings as well as homes. A home and
    # workplace never share a parking strip or an entrance number.
    numbers=sorted({p.number for p,_,b,_ in candidates})
    doors=sorted({b.key for p,_,b,_ in candidates})
    score=np.full((len(numbers),len(doors)),1.e6)
    records={}
    for p,cost,b,path in candidates:
        if (p.number,b.key) in excluded or (p.number,0) in excluded:continue
        rank=cost+(.0 if b.key%100 in (30,50) else 16. if b.job=='home' else 4.)
        i=numbers.index(p.number);j=doors.index(b.key)
        score[i,j]=rank
        records[i,j]=(p,cost,b,path)
    picked=[records[i,j] for i,j in zip(*linear_sum_assignment(score)) if score[i,j]<1.e5]
    return picked

def write(choices,out,lanes):
    with (out/'MarketAccess.tsv').open('w') as f,(out/'addresses.tsv').open('w') as notes:
        counts=Counter()
        for p,length,b,path in sorted(choices,key=lambda row:row[0].number):
            print(*b.row(p,path),sep='\t',file=f)
            print(p.ward,p.number,p.road,p.station,b.key,b.title,b.job,round(length,2),file=notes,sep='\t')
            counts[b.job=='home']+=1
    print('total bays',counts,'ward count',len({p.ward for p,_,_,_ in choices}),flush=True)
    checks(lanes,out/'MarketAccess.tsv',out)

def survey(world,grid,plots,proof,doors,out,subset):
    cv2.setNumThreads(1)
    keys=list(map(int,subset)) if subset else list(range(15,65))
    proved=cKDTree([np.asarray(r[2:5],float) for r in rows(doors) if r[7:]==['1']*4])
    side=readings(proof,world)
    zones=[BuiltStreet(k,grid,plots) for k in keys]
    sites=list(rows(world/'Directory.tsv'))
    crowd=traffic(world,sites)
    records=defaultdict(list)
    for row in sites:
        if row[0]=='site':records[int(row[2])].append(row)
    _,lanes=motorways(world)
    align(world,zones)
    options=[]
    def one(zone):return join(zone,lanes,records[zone.k],side[zone.k],proved,crowd)
    with ThreadPoolExecutor(max_workers=int(os.environ.get('ISLAND_PLANNERS','2'))) as pool:
        for results in pool.map(one,zones):
            options.extend(results)
    with (out/'options.tsv').open('w') as f:
        for p,length,b,path in options:
            print(round(length,3),b.title,*b.row(p,path),file=f,sep='\t')
    write(choose(options,set(),out),out,lanes)

if __name__=='__main__':survey(*map(Path,sys.argv[1:7]),sys.argv[7:])

