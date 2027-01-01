"""Ground-floor households, trade shifts and trips to the main street.

Read the original walk table without rewriting any of its rows. The new
numbers are ward-local, with separate ranges for home visits (500),
market trips (600), and craft work (700). Save IDs follow the routes,
never the iteration order of a path search.
"""
import csv,math,re,sys,os
from pathlib import Path
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
from urbanlots import sections
from promenade import Ground,align,slab,pixels
from walklinks import transition,CROSS,top,AMBER,TAR
from districts import DIST
from atlas import frame,Batch
from forms import srgb,BRONZE

def rows(path):
    with path.open() as f:
        yield from csv.reader(f,delimiter='\t')

def unit(short):
    # Neighbourhood grids are in world metres. Preserve break vertices as
    # separate nodes when changing direction, height or the walking surface.
    road=[]
    for p in short:
        p=np.asarray(p)
        if not road:
            road.append(p);continue
        opening=np.linalg.norm(road[-1]-p)
        if opening<.04:continue
        if opening>18.1:
            road.extend(np.linspace(road[-1],p,math.ceil(opening/17.91)+1)[1:-1])
        road.append(p)
    return np.array(road)

class Stop:
    def __init__(self,code,street,c,info,door,offsets):
        self.job=info[-2];self.code=code
        self.road=int(info[1])
        self.c=c
        self.street=street
        self.step=np.asarray(info[9:12],float);self.step[2]+=.085
        self.tilt=math.radians(float(info[12]))
        self.door=door
        self.interior=offsets
        k=(code-610000)//100
        self.origin=np.asarray(DIST[k].point,float)
        assert np.linalg.norm(self.local(.0,.912)-door)<.018,(code,self.local(.0,.912),door)
        self.clearance=float(np.linalg.norm(self.step[:2]-self.at(.0,c.front)[:2]))-street.half
        assert 2.11<self.clearance<4.,(code,self.clearance)

    def at(self,u,v):
        lane=self.street
        z=.122 if lane.axis%2 else .116
        if v>0:z+=(.023-z)*min(1.,max(.0,(v-.137)/(lane.gap-.137)))
        return self.origin+np.array([*lane.base().local(u,v),z])

    def local(self,x,y,z=0.):
        return self.step+np.array([x,y,z])@frame(self.tilt)

    def exit(self,bias):
        t=self.clearance
        nodes=[self.local(.0,2.163),self.local(.0,.0),
               self.local(.0,-1.747),self.local(.0,-t,-.042),
               self.at(self.c.face*(self.street.half-.455),self.c.front),
               self.at(bias,self.c.front)]
        return unit(nodes)

    def head(self,bias):
        # The landing is on the existing curb, outside the guard posts.
        lane=self.street
        return unit([self.at(bias,lane.gap),self.at(.0,.137),self.at(.0,-.179)])

    def access(self,side):
        # Checkpoint paths come from the actual room furnishing pass. Both
        # sides of the partition have their own entry and counter position.
        entry=self.interior[self.code,side,'visit']
        tools=self.interior[self.code,side,'counter']
        options=[entry[0],entry[-1],tools[0],tools[-1]]
        # A legacy reader validates the last point against the public
        # entrance. For a deep studio, stop at its display case instead.
        if np.linalg.norm(tools[-1]-self.door)>11.829:
            display=self.interior[self.code,side,'display0']
            if display and np.linalg.norm(display[-1]-self.door)<11.84:
                options=[entry[0],entry[-1],display[0],display[-1]]
            elif np.linalg.norm(tools[0]-self.door)<11.84:
                v=tools[-1]-tools[0]
                while np.linalg.norm(v+tools[0]-self.door)>11.84:v*=.78
                options[-1]=tools[0]+v
            else:
                options=entry[:]
        return unit(options)

class BuiltStreet(Ground):
    def obstacle(self,xyz,idx):
        # Crossings.rdg did not yet exist when the first footways were
        # measured. Its 178/184 mm tactile lips are now real solids.
        # Match only the exact kerb section at a surveyed crossing.
        # Ground.prepare already uses its deck as the walking surface.
        if 12<=len(xyz)<=96:
            lo=xyz.min(axis=0)-self.origin
            hi=xyz.max(axis=0)-self.origin
            lengths=hi-lo
            for axis in (0,1):
                profile=transition(.021+axis*.006)
                if (abs(lengths[axis]-1.667)<.003 and
                        abs(lengths[1-axis]-profile[-1][0]+profile[0][0])<.003 and
                        abs(hi[2]-profile[1][1])<.002 and
                        abs(abs((hi[axis]+lo[axis])*.5)-self.street-CROSS)<.003 and
                        abs(abs((hi[1-axis]+lo[1-axis])*.5)-self.street-.5*(profile[0][0]+profile[-1][0]))<.003):
                    return
        super().obstacle(xyz,idx)

def readings(proof,world):
    points=defaultdict(list)
    pattern=re.compile(r'p(61\d{4})\.trade0t(-?1)(visit|counter|display0)\.\d+$')
    for r in rows(proof/'tests.views'):
        match=pattern.fullmatch(r[0])
        if match:points[int(match[1]),int(match[2]),match[3]].append(np.asarray(r[1:],float))
    doors={int(r[1]):np.asarray(r[5:8],float) for r in rows(world/'Directory.tsv') if r[0]=='site'}
    fronts={int(r[3]):r for r in rows(proof/'fronts.tsv') if r[3].isdecimal()}
    entries=defaultdict(list)
    for key,lanes in sections(proof/'houses.tsv').items():
        number=610000+key*100
        for street in lanes:
            for b in street.addresses:
                entries[key].append(Stop(number,street,b,fronts[number],doors[number],points))
                number+=1
    assert sum(map(len,entries.values()))==len(fronts)
    return entries

FLARES=(23.126,69.233)
GRADE=[(6.847,.126),(7.514,.126),(8.61,.006)]
PANEL=1.5315
FAN=1.243

def wedge(t):
    # Each wing flares back to the uninterrupted pavement, with a flush
    # landing on the apron. The exposed lip on the centre section must
    # not extend across the north-south walk.
    return [(6.847,.126),(7.514-.196*t,.126),
            (8.61-.872*t,.006)]

def shoulder(g):
    for s in (-1,1):
        for j in range(8):
            u=j/8
            v=(j+1)/8
            x=s*(PANEL+FAN*u)
            xx=s*(PANEL+FAN*v)
            a=wedge(u)
            b=wedge(v)
            for n in (0,1):
                p=[(x,*a[n]),(xx,*b[n]),(xx,*b[n+1]),(x,*a[n+1])]
                g.face(82,srgb('928875' if j%2 else 'a2977f'),p[::s])

def flare(zone):
    # The last full-height paving block ends at x=-7.37 on the west.
    # The fan extends beyond the edge of the block before dropping to
    # grade. The walking graph samples this same section on both turns.
    axis=np.arange(len(zone.level))*zone.cell-zone.grid_radius
    length=-axis[None,:]
    for u in FLARES:
        along=np.abs(axis[:,None]-u)
        t=np.clip((along-PANEL)/FAN,0.,1.)
        start,end=7.514-.196*t,8.61-.872*t
        mask=(along<=PANEL+FAN)&(length>GRADE[0][0])&(length<end)
        height=.126-.12*np.clip((length-start)/(end-start),0.,1.)
        np.copyto(zone.level,height,where=mask,casting='unsafe')
        # Stay clear of both cut ends and the untreated side of the kerb.
        avoid=(along>1.017)&(along<3.33)&(length>7.054)&(length<7.656)
        zone.cost[avoid]=4.389

def granite(zone,dest):
    bank=Batch()
    floor=top(82,srgb('958873'),3.063,GRADE,False)
    shoulder(floor)
    for i in range(20):
        x=-1.34+i*.141
        floor.block(-82,AMBER,x,7.299,.131,.131,.254,.013)
        for s in (-1,1):floor.drum(-90,BRONZE,x,7.299+s*.064,.136,.026,.009,7)
    for s in (-1,1):
        for a,b in zip(GRADE,GRADE[1:]):
            floor.strut(-91,TAR,(s*1.443,a[0],a[1]+.003),(s*1.443,b[0],b[1]+.003),.081,.011)
    slab=bank.family('quay',lambda:floor)
    for u in FLARES:
        bank.put(slab,zone.origin+[.0,u,.0],math.pi*.5)
    bank.write(dest/'Quayside.rdg')

def joins(zone,sites,out):
    # The lane is built after the original street survey. Open only its
    # real paved approach, keeping all obstacle and gradient checks.
    for lane in {s.road:s.street for s in sites}.values():
        frame2=lane.base()
        box=[frame2.local(x,y) for x in (-.84,.84) for y in (-.98,.13)]
        slab(zone.cost,box,1.085)
        slab(zone.level,[frame2.local(x,y) for x in (-.84,.84) for y in (-.18,.13)],
             .122 if lane.axis%2 else .116)
    if zone.k==55:
        # The curved harbour approach pinches the west edge of the main
        # pavement. Take the flat apron beside the paper lantern stalls,
        # only between the two openings in the verge. This grants the
        # graph access to the ground, retaining obstacles and elevations.
        side=zone.street
        slab(zone.cost,[(-side-u,v) for u in (1.892,5.363) for v in (19.047,83.0)],1.137)
        flare(zone)
    zone.prepare()
    def market(s,bias):
        # Solve from the branch mouth over the actual historic sidewalk
        # graph. The graph includes all other door swings and tree crowns.
        path=s.head(bias)
        start=path[-1][:2]-zone.origin[:2]
        options=[(float(np.linalg.norm(start-q)),n,q) for n,q in zone.fronts.items() if n<8000]
        options.sort(key=lambda e:(e[0],e[1]))
        preferred=[opt for opt in options if opt[1]%100 in (30,50)]
        if preferred:
            if s.code%3==1:preferred.reverse()
            options=preferred+options
        for _,key,q in options:
            trace=zone.trace(start,q)
            if trace is None or len(trace)<2:continue
            if np.linalg.norm(trace[0]-path[-1])>1.467:continue
            return key,unit([*path,*trace])
        if not any(row[0]==s.road for row in unanswered):
            check=np.asarray([s.street.base().local(.0,v) for v in (-.18,-.53,-.85,-1.25,-1.68,-1.93)])
            u,v=pixels(check).T
            print('mouth',s.code,s.road,start,'curb',zone.street,'dist',np.round(zone.dist[v,u],2),
                  'graph',zone.allowed[v,u].astype(int),'delta',np.round(zone.tree_ix.query(check)[0],3),flush=True)
        return None
    trips={}
    unanswered=[]
    for stop in sites:
        origin=stop.code
        offset=origin%100
        route=zone.k*1000+offset
        candidates=[t for t in sites if t.road==stop.road and t.code!=origin]
        candidates.sort(key=lambda p:(abs(p.c.front-stop.c.front),p.code))
        bias=(-.467,.497,-.256,.269)[origin%4]
        if candidates:
            last=candidates[-1-int((origin%3==1) and len(candidates)>1)]
            road=unit([*stop.exit(bias),*last.exit(bias)[::-1]])
            trips[route+500]=(origin,last.code,road)
        else:
            start=stop.head(bias)
            neighbours=[t for t in sites if t.road!=stop.road]
            neighbours.sort(key=lambda t:np.linalg.norm(t.step-stop.step))
            for near in neighbours:
                arrival=near.head(bias)
                trace=zone.trace(start[-1,:2]-zone.origin[:2],arrival[-1,:2]-zone.origin[:2])
                if trace is None:continue
                road=unit([*stop.exit(bias),*start,*trace,*arrival[::-1],*near.exit(bias)[::-1]])
                trips[route+500]=(origin,near.code,road)
                break
        endpoint=market(stop,-bias)
        if endpoint:
            target,path=endpoint
            road=unit([*stop.exit(-bias),*path])
            trips[route+600]=(origin,target,road)
        else:
            unanswered.append((stop.road,origin,'market'))
        if stop.job=='home':continue
        for i,side in enumerate((-1,1)):
            turn=.673*side
            if candidates:
                start=candidates[(offset+i*2+1)%len(candidates)]
                key=start.code
                nodes=start.exit(turn)
            elif endpoint:
                key,nodes=endpoint
                nodes=nodes[::-1]
            else:
                unanswered.append((stop.road,origin,side));continue
            finish=stop.exit(turn)[::-1]
            road=unit([*nodes,*finish[:-1],*stop.access(side)])
            trips[zone.k*1000+700+offset*2+i]=(key,origin,road)
    if unanswered:
        cv2.imwrite(str(out/('mouth'+str(zone.k)+'.png')),zone.image())
    for k in ('nodes','tree_ix','graph','before','scores','ids','dist','allowed'):
        if hasattr(zone,k):delattr(zone,k)
    print(zone.k,len(sites),len(trips),'unresolved',unanswered,flush=True)
    return trips,unanswered

def tour(world,survey,plan,proof,base,dest,out,subset):
    cv2.setNumThreads(1)
    sites=readings(proof,world)
    keys=sorted(sites) if not subset else list(map(int,subset))
    grounds=[BuiltStreet(k,survey,plan) for k in keys]
    align(world,grounds)
    original=base/'Promenade.tsv'
    old=original.read_bytes()
    assert old and old[-1]==10
    kept={int(r[0]) for r in rows(original)}
    paths={}
    failures=[]
    out.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=int(os.environ.get('ISLAND_PLANNERS','1'))) as pool:
        for new,failed in pool.map(lambda q:joins(q,sites[q.k],out),grounds):
            assert set(new).isdisjoint(paths) and set(new).isdisjoint(kept)
            paths.update(new)
            failures.extend(failed)
    dest.mkdir(parents=True,exist_ok=True)
    for zone in grounds:
        if zone.k==55:granite(zone,dest)
    out.mkdir(parents=True,exist_ok=True)
    counts=Counter();total=0
    with (dest/'Promenade.tsv').open('wb') as bar,(out/'links.tsv').open('w') as notes,(out/'tests.views').open('w') as qa:
        bar.write(old)
        print('qa183\tlots\t0\t0\t0\t0\t12\t0',file=qa)
        for number,(a,b,p) in sorted(paths.items()):
            vel=np.diff(p,axis=0)
            dist=np.linalg.norm(vel,axis=1)
            family=('visit','errand','shift')[(number//100)%10-5]
            assert len(p)<500 and len(p)>1 and 2.<sum(dist)<1100 and dist.min()>.025 and dist.max()<20.99,(number,p)
            assert (np.abs(vel[:,2])<=dist*.54+.181).all(),(number,p)
            print(number,a,b,family,len(p),round(sum(dist),3),sep='\t',file=notes)
            counts[family]+=1
            for i,(x,y,z) in enumerate(p):
                bar.write((f'{number}\t{a}\t{b}\t{i}\t{x:.4f}\t{y:.4f}\t{z:.4f}\n').encode('ascii'))
                if i+1==len(p):steps=[p[i]]
                else:steps=np.linspace(p[i],p[i+1],math.ceil(dist[i]/.55),endpoint=False)
                for j,pnt in enumerate(steps):
                    print(f'branch{number}.{i}.{j}',*np.round(pnt,4),sep='\t',file=qa)
                    total+=1
    assert (dest/'Promenade.tsv').read_bytes().startswith(old)
    assert len(paths)+len(kept)<=1600 and sum(1 for _ in rows(dest/'Promenade.tsv'))<=240000
    print('unchanged',len(kept),'added',len(paths),'tests',total,counts,'missing',len(failures))
    with (out/'unreached.tsv').open('w') as f:
        for r in failures:print(*r,sep='\t',file=f)

if __name__=='__main__':tour(*map(Path,sys.argv[1:8]),sys.argv[8:])
