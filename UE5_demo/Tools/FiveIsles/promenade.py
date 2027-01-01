"""Street circulation on the five shores.

Sample the built street, garden and doorstep geometry. Prefer pavements
even where the verge is flat. Houses use the numbers in Directory.tsv.
The survey and the saved identity are deliberately independent of the
order in which a residential package was generated.
"""
import io,math,os,struct,sys,zlib
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict,Counter
from pathlib import Path
import cv2
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from districts import DIST
from wardplots import loadplan
from streetplan import Block,RADIUS,SIZE,SCALE
from workpaths import rigid
import walklinks

CELL=1./SCALE
UNDERPASS={20:2,30:3,37:4,41:5}
INVERTED={v:k for k,v in UNDERPASS.items()}

def pixels(p):
    return np.rint(SCALE*(np.asarray(p)+RADIUS)).astype('i')

def slab(img,points,v):
    cv2.fillConvexPoly(img,cv2.convexHull(pixels(points)),v)

def rotate(a):
    return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])

class Ground:
    def __init__(self,k,packs,layout):
        zone=Block.open(packs,k)
        self.k=k
        self.origin=zone.origin
        self.cell=CELL
        self.grid_radius=RADIUS
        self.level=zone.z.copy()
        self.solid=np.zeros((SIZE,SIZE),'u1')
        self.cost=np.full_like(self.level,7.2)
        self.notes={}
        self.tracks={}
        self.fronts={}
        self.kind={}
        self.lamps=[]
        self.masked=[]
        size=zone.radius
        self.street=size
        for i in (0,1):
            b=rotate(i*math.pi*.5)
            for side in (-1,1):
                # The dropped crossings and the straight sidewalk use the
                # same cross-sections as pad_lanes. Never walk on the kerb.
                a=(size+.18)*side
                c=(size+3.055)*side
                box=np.array([[-119.92,a],[119.92,a],[119.92,c],[-119.92,c]])@b
                slab(self.level,box,.116+i*.006)
                slab(self.cost,box,1.16)
                for sign in (-1,1):
                    t=(size+3.046)*sign
                    strip=np.array([[t-1.022,-size-.151],[t-1.022,size+.151],[t+1.022,size+.151],[t+1.022,-size-.151]])@b
                    slab(self.cost,strip,1.364)
            road=np.array([[-120.,-size],[120.,-size],[120.,size],[-120.,size]])@b
            slab(self.level,road,.021+.006*i)
            outline=np.zeros_like(self.solid)
            slab(outline,road,1)
            self.cost[(outline>0)&(self.cost>2.)]=22.
        for a in range(4):
            b=rotate(math.pi*.5*a)
            for step in (20,68,100):
                self.tree(np.array([step,size+2.21])@b,.423)
            self.tree(np.array([size+1.1,size+1.])@b,.337)
        self.deeds,self.streets=loadplan(layout,k)
        # Use only parcels assessed by the street survey, plus the actual
        # footprint of new plots. Mark ground verandas and the filled cuts.
        for lane in self.streets:
            w=lane.size*.5;d=lane.length
            pts=np.array([[-w,0.],[w,0.],[w,d],[-w,d]])@rotate(lane.axis*math.pi*.5)+[lane.x,lane.y]
            slab(self.level,pts,.084);slab(self.cost,pts,1.1)
        for spec in self.deeds:
            a=rotate(spec.axis*math.pi*.5)
            p=np.asarray([spec.x,spec.y])
            w=spec.width*.5
            def poly(span,first,last):return np.array([[-span,first],[span,first],[span,last],[-span,last]])@a+p
            if spec.raised:
                slab(self.level,poly(w+.346,-spec.reach,spec.depth+spec.garden-.241),.022)
            apron=poly(1.497,-spec.reach,-.21)
            slab(self.level,apron,.079);slab(self.cost,apron,1.1)
            if spec.raised and spec.lane:
                # Leave the porch square to the lane. The side of the
                # foundation can be a full stair above the gravel.
                for direction in (-1.,1.):
                    u=1.072*direction
                    rim=np.array([[u,-spec.reach+.117],[u*2.416,-spec.reach+.117],
                                  [u*2.416,-spec.reach+1.293],[u,-spec.reach+1.293]])@a+p
                    slab(self.solid,rim,255)
            slab(self.solid,poly(w+.113,-.128,spec.depth+.128),255)
            # Start outside the arc of the leaf, clear of the last tread.
            lift=spec.skin in ('stilt','pier') and spec.reach>=6.3 and spec.person>1
            setback=5.933 if lift else 3.514
            stop=p-np.array([.0,min(spec.reach-.28,setback)])@a
            self.fronts[spec.code]=stop
            self.kind[spec.code]=spec.plan if spec.person<2 else ('utility' if spec.plan=='yard' else 'home')
        # Blocked map footprint is still useful for larger original lots
        # which are outside the scope of the ward plot generator.
        walklinks.join(self)
        self.solid[(zone.land==1)|(zone.land==5)]=255
        self.solid[(self.level<-.077)|(self.level>.177)]=255
        j=UNDERPASS.get(k)
        if j:
            from cellars import CAVES
            _,_,xyz,w,*_=CAVES[j-1]
            self.exit=np.array(xyz[:2])-zone.origin[:2]-[w*.5+1.2,9.3]
            self.fronts[8000+j]=self.exit
            self.kind[8000+j]='cellar'
        self.root=np.array([size+1.43,size+1.875])
    def tree(self,q,r):
        cv2.circle(self.solid,pixels(q),max(1,int(math.ceil(r*SCALE))),255,-1)
    def obstacle(self,xyz,idx):
        local=xyz-self.origin
        z=local[:,2]
        if z.min()>2.18 or z.max()<=.171:return
        # Rasterise triangle footprints. A continuous convex hull would
        # seal an entire horseshoe-shaped arcade across its open side.
        tris=local[idx]
        use=((tris[:,:,2].min(1)<2.18)&(tris[:,:,2].max(1)>.171))
        if not use.any():return
        pts=pixels(tris[use,:,:2])
        for tri in pts:cv2.fillConvexPoly(self.solid,tri,255)
    def prepare(self):
        # Crop the graph to the public sidewalks and their verges. The
        # routing graph never takes a shortcut inside an unmarked house.
        dist=cv2.distanceTransform(255-self.solid,cv2.DIST_L2,5)*CELL
        allowed=(dist>=.641)&walklinks.corridors(self)
        allowed[:5,:]=False;allowed[-5:,:]=False;allowed[:,:5]=False;allowed[:,-5:]=False
        cost=self.cost+3.74*np.square(1.-np.minimum(dist,1.143)/1.143)
        # Keep long journeys near public space. Leave a small permeable
        # apron near each hidden entrance for the turn onto the street.
        access=cv2.distanceTransform((self.cost>7.).astype('u1'),cv2.DIST_L2,3)*CELL
        near=access<9.32
        if hasattr(self,'exit'):
            # The abandoned outbuilding sits well behind the inhabited
            # street. Allow a detour on level ground, retaining exactly the
            # same physical clearance and height cutoffs as the pavement.
            xy=pixels(self.exit)
            r=np.zeros_like(self.solid)
            cv2.circle(r,xy,round(78*SCALE),1,-1)
            near|=r>0
        allowed&=near
        self.allowed=allowed;self.dist=dist
        row,col=np.where(allowed)
        self.nodes=np.column_stack((col,row)).astype('i')
        ids=np.full(allowed.shape,-1,'i')
        ids[row,col]=np.arange(len(row))
        self.ids=ids
        begin=[];end=[];values=[]
        for dx,dy in ((0,1),(1,0),(1,1),(-1,1)):
            x2=col+dx;y2=row+dy
            accept=allowed[y2,x2]&allowed[row,x2]&allowed[y2,col]
            accept&=np.abs(self.level[row,col]-self.level[y2,x2])<=.153
            first=ids[row,col][accept];last=ids[y2,x2][accept]
            begin.append(first);end.append(last)
            weights=np.hypot(dx,dy)*(.5*CELL)*(cost[row,col]+cost[y2,x2])
            values.append(weights[accept])
        self.graph=csr_matrix((np.concatenate(values),(np.concatenate(begin),np.concatenate(end))),
             shape=(len(row),len(row)))
        self.tree_ix=cKDTree(self.nodes*CELL-RADIUS)
        self.from_node=None
    def trace(self,a,b):
        error,ids=self.tree_ix.query([a,b])
        if error.max()>1.328:return None
        if self.from_node!=ids[0]:
            self.scores,self.before=dijkstra(self.graph,directed=False,indices=int(ids[0]),return_predecessors=True)
            self.from_node=int(ids[0])
        tail=int(ids[1])
        if not np.isfinite(self.scores[tail]):return None
        chain=[]
        while tail>=0:
            chain.append(tail)
            tail=int(self.before[tail])
        path=self.nodes[chain[::-1]]
        if len(chain)<2:return None
        # Simplify only within a clear, low-cost corridor. Keep corners
        # smooth and cover any height change at the threshold independently.
        keep=[path[0]]
        j=0
        while j<len(path)-1:
            for last in range(min(j+46,len(path)-1),j,-1):
                if last==j+1:break
                span=path[last]-path[j]
                chord=path[j:last+1]-path[j]
                width=np.abs(span[0]*chord[:,1]-span[1]*chord[:,0])
                if width.max()>1.337*np.linalg.norm(span):continue
                p=np.rint(np.linspace(path[j],path[last],(last-j)*3+3)).astype('i')
                x,y=p.T
                if not self.allowed[y,x].all():continue
                v=self.level[y,x]
                if np.max(np.abs(v-np.linspace(v[0],v[-1],len(v))))>.042:continue
                if (self.cost[y,x]>12).mean()>.11 and np.max(self.cost[path[j:last+1,1],path[j:last+1,0]])<12:continue
                break
            keep.append(path[last]);j=last
        ij=np.array(keep)
        q=ij*CELL-RADIUS
        level=self.level[ij[:,1],ij[:,0]]
        return np.column_stack([q,level])+self.origin
    def append(self,code,a,b,path):
        self.tracks[code]=(a,b,path)
    def image(self):
        im=np.zeros((SIZE,SIZE,3),'u1')
        im[:]=(63,53,51);im[self.allowed]=(143,141,139)
        im[(self.cost<3)&self.allowed]=(179,197,192);im[self.solid>0]=(39,32,29)
        for tag,(start,end,path) in sorted(self.tracks.items(),reverse=True):
            pts=pixels(path[:,:2]-self.origin[:2])
            colour=(74,209,250) if start>8000 else (153,106,54)
            cv2.polylines(im,[pts],False,colour,3,cv2.LINE_AA)
            for pt in (pts[0],pts[-1]):cv2.circle(im,pt,6,colour,-1)
        for tag,p in self.fronts.items():
            pixel=tuple(pixels(p))
            for thick,c in [(3,(27,27,32)),(1,(248,248,249))]:
                cv2.putText(im,str(tag),pixel,cv2.FONT_HERSHEY_SIMPLEX,.5,c,thick,cv2.LINE_AA)
        return im


def align(folder,zones):
    tree=cKDTree([zone.origin[:2] for zone in zones])
    with (folder/'Gardens.bin').open('rb') as f:
        data=zlib.decompress(f.read()[12:])
        vs,n=struct.unpack_from('<ii',data)
        assert vs==1 and len(data)==8+28*n
        for i in range(n):
            kind,x,y,z,a,w,h=struct.unpack_from('<i6f',data,8+i*28)
            if kind>=16:continue
            e,which=tree.query([x,y])
            if e>210:continue
            zone=zones[which]
            zone.tree(np.array([x,y])-zone.origin[:2],min(1.617,.294*w+.139))
    count=0
    for kind,v,ix in rigid(folder,swings=True):
        lo=v.min(0);hi=v.max(0)
        if hi[2]-lo[2]<.008 and kind!=12:continue
        around=tree.query_ball_point((lo[:2]+hi[:2])*.5,210+.5*np.linalg.norm(hi[:2]-lo[:2]))
        for which in around:
            zone=zones[which]
            if hi[2]<zone.origin[2]+.171 or lo[2]>zone.origin[2]+2.18:continue
            if np.max(lo[:2]-zone.origin[:2])>RADIUS or np.max(zone.origin[:2]-hi[:2])>RADIUS:continue
            zone.obstacle(v,ix)
            count+=1
    print('collision',count,flush=True)

def connection(q,proof):
    # Store a physical trip for each dwelling. A resident goes shopping,
    # walks a dog or visits a neighbour using two connected fronts. Each
    # endpoint belongs to an actual address. The two shops double as the
    # most stable common destinations after a save has been migrated.
    q.prepare()
    n=q.k;entries=list(q.fronts)
    front,other=entries[:2]
    candidates=[front,other]+[key for key in entries[2:] if key<8000]
    pairs=defaultdict(list)
    for j,key in enumerate(candidates[2:],1):
        options=[front,other]
        if (key+n)%3==0:options.reverse()
        for r,source in enumerate(options):
            pairs[source].append((n*1000+j,key,r))
    pairs[front].append((n*1000,other,0))
    if n in UNDERPASS:
        key=8000+UNDERPASS[n]
        for j,stop in enumerate(candidates):
            pairs[key].append((n*1000+200+j,stop,0))
    trials={}
    for start in pairs:
        for trip,end,rank in pairs[start]:
            path=q.trace(q.fronts[start],q.fronts[end])
            if path is None:continue
            metres=np.linalg.norm(np.diff(path,axis=0),axis=1).sum()
            if not 3.<metres<700:continue
            score=metres+rank*86
            if trip not in trials or score<trials[trip][0]:
                trials[trip]=(score,start,end,path)
    for trip,(score,start,end,path) in trials.items():
        if start<8000 and trip%1000!=0:
            path=path[::-1]
            start,end=end,start
        q.append(trip,start,end,path)
    for j,key in enumerate(candidates[2:],1):
        if n*1000+j not in q.tracks:
            for stop in candidates[2:]:
                if stop==key:continue
                path=q.trace(q.fronts[key],q.fronts[stop])
                if path is None:continue
                q.append(n*1000+j,key,stop,path)
                break
    routes={a for a,b,_ in q.tracks.values()}|{b for a,b,_ in q.tracks.values()}
    stream=io.StringIO()
    for key in entries:
        e,j=q.tree_ix.query(q.fronts[key])
        print(n,key,q.kind[key],int(key in routes),round(e,3),*q.fronts[key],sep='\t',file=stream)
    if n in UNDERPASS or len(routes)<len(entries) or n%5==0:
        cv2.imwrite(str(proof/f'{n}.png'),q.image())
    print('ward',n,len(routes),'of',len(entries),'trips',len(q.tracks),
          'missing',set(entries)-routes,flush=True)
    result=q.tracks,stream.getvalue()
    # The sparse search data is owned by one ward for one worker pass.
    for k in ('nodes','tree_ix','graph','before','scores','ids','dist','allowed'):
        if hasattr(q,k):delattr(q,k)
    return result

def main(bundle,survey,deeds,out,proof,*wards):
    out=Path(out);proof=Path(proof)
    out.mkdir(exist_ok=True,parents=True);proof.mkdir(exist_ok=True,parents=True)
    wards=sorted(set(map(int,wards))) if wards else range(15,65)
    zones=[Ground(n,Path(survey),Path(deeds)) for n in wards]
    align(Path(bundle),zones)
    walklinks.build(zones,out)
    from backrooms import local_trips
    roads=local_trips(wards)
    # Keep the export deterministic. Dijkstra and the distance transform
    # release the GIL. Never run competing native OpenCV thread pools.
    cv2.setNumThreads(1)
    workers=max(1,min(6,int(os.environ.get('ISLAND_PLANNERS','1'))))
    with (proof/'access.tsv').open('w') as output,ThreadPoolExecutor(max_workers=workers) as pool:
        for tracks,report in pool.map(lambda zone:connection(zone,proof),zones):
            roads.update(tracks)
            output.write(report)
    counts=Counter()
    with (out/'Promenade.tsv').open('w') as page,(proof/'routes.tsv').open('w') as log,(proof/'tests.views').open('w') as checks:
        print('qa183\tlots\t0\t0\t0\t0\t12\t0',file=checks)
        for code,(origin,end,route) in sorted(roads.items()):
            kind='indoor' if origin==end else 'cellar' if origin>8000 else 'local'
            length=np.linalg.norm(np.diff(route,axis=0),axis=1).sum()
            print(code,origin,end,kind,len(route),round(length,3),sep='\t',file=log)
            counts[kind]+=1
            for i,(x,y,z) in enumerate(route):
                print(code,origin,end,i,round(x,4),round(y,4),round(z,4),sep='\t',file=page)
                if i+1==len(route):pts=[route[i]]
                else:
                    delta=route[i+1]-route[i]
                    pts=np.linspace(route[i],route[i+1],max(1,math.ceil(np.linalg.norm(delta)/.712)),endpoint=False)
                for j,p in enumerate(pts):
                    counts['checks']+=1
                    print(f'walk{code}.{i}.{j}',*np.round(p,4),sep='\t',file=checks)
    print(counts,flush=True)
if __name__=='__main__':main(*sys.argv[1:])
