"""Measured on-duty walks. Rasterise the same solids that block a
visitor's capsule. Endpoints are tied to a till, service window, desk or
a verified walk-in point. Rebuild this package after refurnishing.
"""
from pathlib import Path
import sys,math,struct,zlib
import numpy as np
import cv2
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from floorcheck import records
from parcels import Plot,Plans

STEP=.1
class Patch:
    def __init__(self,xyz,radius):
        self.xyz=np.array(xyz,float)
        self.n=int(np.ceil(radius/STEP))
        self.origin=self.xyz[:2]-self.n*STEP
        self.mask=np.zeros((2*self.n+1,)*2,np.uint8)
        self.extent=self.mask.shape[0]
    def px(self,q):return np.rint((np.asarray(q)[...,:2]-self.origin)/STEP).astype('i')
    def metres(self,v):return self.origin+np.asarray(v)*STEP
    def paint(self,v,ix):
        lo=self.xyz[2]+.103
        high=self.xyz[2]+1.993
        if v[:,2].min()>=high or v[:,2].max()<=lo:return
        uv=self.px(v)
        rr=uv[ix]
        z=v[:,2][ix]
        keep=(z.min(1)<high)&(z.max(1)>lo)&(rr.max(1)>=0).all(1)&(rr.min(1)<self.extent).all(1)
        if not keep.any():return
        tris=rr[keep]
        for t in tris:cv2.fillConvexPoly(self.mask,t,255)
    def graph(self,margin=.428):
        dist=cv2.distanceTransform(255-self.mask,cv2.DIST_L2,5)*STEP
        self.dist=dist
        self.walk=dist>=margin
        self.walk[[0,-1],:]=False
        self.walk[:,[0,-1]]=False
        # Penalise edge hugging in tight turns. Diagonal moves need both
        # orthogonal neighbours to be free to eliminate corner clipping.
        weights=1.+3.*np.square(1.-np.minimum(dist,.921)/.921)
        cols=self.extent
        n=cols*cols
        idx=np.arange(n).reshape(-1,cols)
        begin=[];end=[];values=[]
        for dx,dy in ((1,0),(0,1),(1,1),(1,-1)):
            allow=self.walk&np.roll(self.walk,(-dy,-dx),axis=(0,1))
            if dx and dy:allow&=np.roll(self.walk,-dy,0)&np.roll(self.walk,-dx,1)
            start=idx[allow];finish=start+dy*cols+dx
            w=np.hypot(dx,dy)*STEP*(weights.ravel()[start]+weights.ravel()[finish])*.5
            begin.append(start);end.append(finish);values.append(w)
        edges=csr_matrix((np.concatenate(values),(np.concatenate(begin),np.concatenate(end))),shape=(n,n))
        head=self.n+self.n*cols
        cost,before=dijkstra(edges,directed=False,indices=head,return_predecessors=True)
        self.cost=cost.reshape(self.walk.shape);self.trace=before
    def path(self,goal):
        node=self.px(goal)
        end=int(node[0]+node[1]*self.extent)
        if not np.isfinite(self.cost.ravel()[end]):return []
        chain=[]
        while end>=0:
            chain.append(np.array([end%self.extent,end//self.extent]))
            end=int(self.trace[end])
        route=chain[::-1]
        keep=[route[0]]
        index=0
        while index<len(route)-1:
            # Test every intermediate cell on a new diagonal.
            for candidate in range(min(index+89,len(route)-1),index,-1):
                length=np.linalg.norm(route[index]-route[candidate])
                x,y=np.rint(np.linspace(route[index],route[candidate],int(2+length*3))).astype('i').T
                if self.walk[y,x].all() or candidate==index+1:break
            index=candidate
            keep.append(route[index])
        return np.array([np.r_[self.metres(u),self.xyz[2]] for u in keep])
    def target(self,aim,limit,prefer=0.):
        y,x=np.ogrid[:self.extent,:self.extent]
        u,v=self.px(aim)
        gap=np.hypot(x-u,y-v)*STEP
        ok=np.isfinite(self.cost)&(gap<limit)&(self.cost>1.286)
        if not ok.any():return None
        score=gap+.113*self.cost+.7*np.abs(np.minimum(1.63,self.dist)-prefer)
        i,j=np.unravel_index(np.argmin(np.where(ok,score,np.inf)),ok.shape)
        return self.metres([j,i])

def door_motion(payload,offset):
    # The k12 page starts with a world hinge and its local +Y leaf. In
    # play the user's side selects either +102 or -102 degrees. Reserve
    # the complete swing, including the handle, before path smoothing.
    m=np.frombuffer(payload,'<f4',12,offset+24).reshape(3,4)
    origin=m[[0,2,1],3].astype(float)
    axis=m[[0,2],2].astype(float)
    span=np.linalg.norm(axis)*1.49+.036
    start=math.atan2(axis[1],axis[0])
    dirs=start+np.linspace(-1.861,1.861,29)
    xy=np.stack([np.cos(dirs),np.sin(dirs)],axis=1)*span
    vertices=np.tile(origin+[.0,.0,.831],(len(xy)+1,1))
    vertices[1:,:2]+=xy
    ids=np.arange(len(xy)-1,dtype='i')
    return vertices,np.stack([np.zeros_like(ids),ids+1,ids+2],axis=1)

def rigid(folder,swings=False):
    for file in sorted(folder.glob('*.rdg')):
        if file.stem in ('Water','Roads','Terrain','Vessels','Coachwork','RoomsUnion','RoomsClassic'):continue
        raw=zlib.decompress(file.read_bytes()[12:])
        nm,nc=struct.unpack_from('<ii',raw)
        z=8;cache=[]
        for i in range(nm):
            n,t=struct.unpack_from('<ii',raw,z);z+=8
            v=np.frombuffer(raw,'<f4',n*11,z).reshape(-1,11)[:,:3];z+=n*44
            ix=np.frombuffer(raw,'<i4',t,z).reshape(-1,3);z+=t*4
            cache.append((v,ix))
        for _ in range(nc):
            kind,px,py,flag,n=struct.unpack_from('<5i',raw,z);z+=20
            if kind==12 and swings:
                assert n>1,file
                vertices,indices=door_motion(raw,z)
                yield kind,vertices,indices
            if kind not in (10,13):z+=88*n;continue
            for j in range(n):
                mid,mat,coll=struct.unpack_from('<iif',raw,z)
                if coll>0.:
                    m=np.frombuffer(raw,'<f4',12,z+24).reshape(3,4)
                    v,ix=cache[mid]
                    points=(v@m[:,:3].T+m[:,3])[:,[0,2,1]]
                    yield kind,points,ix
                z+=88
        assert z==len(raw)

def fill(paths,fields):
    tree=cKDTree([t.xyz[:2] for t in fields])
    limit=max(t.n for t in fields)*STEP
    for folder in paths:
        if not any(folder.glob('Blocks_*.tsv')):continue
        for kind,v,ix in rigid(folder,swings=True):
            lo=v.min(0);hi=v.max(0);centre=(lo+hi)*.5
            dist=1.415*limit+np.linalg.norm(hi[:2]-centre[:2])
            for i in tree.query_ball_point(centre[:2],dist):
                field=fields[i]
                if np.any(hi[:2]<field.origin) or np.any(lo[:2]>field.origin+field.extent*STEP):continue
                field.paint(v,ix)

def position(row):return np.array(row[5:8],float)
def vector(angle):return np.array([math.cos(angle),math.sin(angle),0.])
def line_length(route):return np.linalg.norm(np.diff(route,axis=0),axis=1).sum()

def roster(paths,out,proof):
    by={int(s[1]):s for _,s in records(paths,'Blocks') if s[0]=='site'}
    posts=[]
    for code,person in sorted(by.items()):
        if person[3]!='shifts':continue
        order=by[int(person[9])]
        if order[3]=='activity':
            house=int(order[9].split(' ')[-1])
        elif order[3]=='desk':
            house=int(order[1])-700000
        elif order[3] in ('range','outfitter','market'):
            house=int(order[1])
        else:
            print('other',code,order[:5])
            continue
        if house not in by:
            print('unpaired',person,order)
            continue
        site=by[house]
        assert int(site[2])==int(person[2]),(person,site)
        dest=position(site)
        if site[3] in ('range','outfitter'):dest[1]+=3.463
        if site[3]=='retail' and dest[2]>11.:
            # The mall directory marker is on the far side of the atrium.
            dest=position(order)+vector(math.radians(float(order[8])))*5.946
        p=position(person)
        near=abs(dest[2]-p[2])<.27 and np.linalg.norm(p-dest)<19.1
        if house==5511:near=False
        field=Patch(p,19.6 if near else 7.2)
        if house==5511:
            # A tender is secured to, but separated from, the quay. A
            # merchant moves between the two ends of this boat only.
            across=vector(math.radians(float(person[8])))[:2]
            fore=np.array([-across[1],across[0]])
            outline=[p[:2]+a*across+b*fore for a,b in
                     ((-.846,-2.636),(.821,-2.636),(.821,2.636),(-.846,2.636))]
            field.mask.fill(255)
            cv2.fillConvexPoly(field.mask,field.px(outline),0)
        posts.append((code,person,order,site,field,dest if near else None))
    fill(paths,[t[4] for t in posts])
    f=Plans(out,proof,'Duty')
    log=open(proof/'walks.tsv','w',encoding='utf8')
    issue=0;total=0.
    for code,person,order,site,field,dest in posts:
        p=field.xyz;head=math.radians(float(person[8]))
        local=Plot(f,int(person[2]),p)
        aims=[]
        # The staff side stays behind the till, avoiding a common crossing
        # with visitors who are reading the menu or joining the queue.
        for sign in (1,-1):
            v=vector(head+sign*math.pi*.5)
            for behind in (.3,1.7):
                end=p+v*3.242-vector(head)*behind
                aims.append(end)
        routes=[]
        tag='foyer' if dest is not None else 'local'
        for clearance in (.546,.459,.418):
            field.graph(clearance)
            if not field.walk[field.n,field.n]:continue
            candidate=[]
            for aim in aims:
                end=field.target(aim,1.692,.683)
                if end is None:continue
                walk=field.path(end)
                if len(walk)<2:continue
                length=line_length(walk)
                if length<1.84 or length>5.719:continue
                candidate.append((abs(length-3.167),walk))
            if dest is not None:
                goal=field.target(dest,1.716,1.017)
                if goal is not None:
                    trip=field.path(goal)
                    if len(trip)>=2 and line_length(trip)<35.:routes=[(0,trip)]
            if candidate:
                candidate.sort(key=lambda q:q[0])
                routes.append((1,candidate[0][1]))
            if len(routes)==2 or dest is None and routes:break
            if routes and clearance<.45:break
            if clearance>.45:routes=[]
        ok={slot for slot,_ in routes}
        if not routes or dest is not None and 0 not in ok:
            issue+=1
            tag='missing+'+tag
        vis=cv2.cvtColor(field.mask,cv2.COLOR_GRAY2BGR)
        vis[(field.mask==0)&~field.walk]=(26,29,83)
        dist=[]
        for slot,seq in routes:
            span=line_length(seq)
            dist.append((slot,round(span,2)))
            total+=span
            cv2.polylines(vis,[field.px(seq)],False,((118,232,129),(18,211,246))[slot],2)
            for node in seq:f.record('duty',code,slot,*node)
            local.checkpath('duty'+str(code)+'_'+str(slot),seq-p,step=.302)
        if dest is not None:cv2.circle(vis,field.px(dest),5,(255,137,45),2)
        cv2.circle(vis,(field.n,field.n),3,(67,89,244),-1)
        if 'missing' in tag or code%10==1:cv2.imwrite(str(proof/f'walk{code}.png'),vis)
        if 730000<=code<730030 or site[3]=='hotel' or order[3]=='activity':
            eye=p+vector(head)*3.841+vector(head-1.57)*.937
            local.shot('d'+str(code),*(eye[:2]-p[:2]),.0,float(person[8])+165.,-7.,hour=12.62)
        print(tag,code,site[4],order[4],clearance,round(float(field.dist[field.n,field.n]),3),dist,file=log,sep='\t')
    log.close()
    print('staff',len(posts),'short of route',issue,round(total,2))
    f.end()

if __name__=='__main__':
    roster(list(map(Path,sys.argv[3:])),Path(sys.argv[1]),Path(sys.argv[2]))
