"""Read (never overwrite) the active police block, roads and staffing table."""
import sys,struct,zlib
from pathlib import Path
from dataclasses import dataclass
from math import radians
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'IslandFabric'))
from mesh import transform
from scipy.spatial import cKDTree

@dataclass
class Plot:
    door:int
    district:int
    name:str
    kind:str
    role:int
    p:np.ndarray
    yaw:int
    height:float
    urban:bool=False

    def __post_init__(self):
        self.angle=radians(self.yaw+90)
        self.pose=transform(self.p,self.angle)
        self.rot=self.pose[:12].reshape(3,4)[[0,2,1]][:,[0,2,1]].astype(float)
    def at(self,x=0.,y=0.,z=0.):return self.p+self.rot@[x,y,z]
    def local(self,q):return (q-self.p)@self.rot

types={'分局':'station','警务所':'post','里':'flat','便利店':'shop','家常菜':'kitchen',
       '电影院':'cinema','游戏厅':'arcade','网吧':'net','酒吧':'bar','机修厂':'garage'}
class Blocks:
    def __init__(self,path):
        raw=path.read_bytes()
        self.crc=zlib.crc32(raw)
        ptr=0
        def read(code='i'):
            nonlocal ptr
            data=struct.unpack_from('<'+code,raw,ptr)
            ptr+=struct.calcsize('<'+code)
            return data if len(data)>1 else data[0]
        def word():
            nonlocal ptr
            n=read()
            if n>=0 or n < -256:raise ValueError('unrecognised string')
            text=raw[ptr:ptr-2*n-2].decode('utf-16le')
            ptr-=2*n
            return text
        magic,count,jurisdictions=read('3i')
        if magic!=13502:raise ValueError(f'police file version {magic}')
        self.districts=[]
        for _ in range(jurisdictions):
            door,x,y,z,yaw=read('i3fi')
            self.districts.append((door,word(),np.array([x,y,z])/100,yaw))
        self.routes=[]
        for i in range(count):
            door,n=read('ii')
            path=np.frombuffer(raw,'<f4',3*n,ptr).reshape(n,3).astype(float)/100
            self.routes.append((door,path))
            ptr+=n*12
        self.plots=[]
        new=max(r[0] for r in self.districts)+1
        for slot in range(read()):
            borough,role,yaw,x,y,z=read('iii3f')
            name=word()
            service=self.districts[borough]
            lo=hi=0.
            sections=read()
            for j in range(sections):
                m,n,k=read('iii')
                v=np.frombuffer(raw,'<f4',n*11,ptr).reshape(n,11)
                lo=min(lo,float(v[:,2].min()))
                hi=max(hi,float(v[:,2].max()))
                ptr+=44*n+4*k
            door=service[0] if role==4 else new
            if role!=4:new+=1
            self.plots.append(Plot(door,borough,name,types[name[len(service[1]):]],role,np.array([x,y,z])/100,yaw,hi-lo))
        n=read()
        assert n>0 and ptr+n==len(raw)
        for site in self.plots:site.urban=sum(a.district==site.district for a in self.plots)>=5
        roads=[]
        for _,path in self.routes:
            for a,b in zip(path,path[1:]):
                n=max(1,int(np.ceil(np.linalg.norm(a-b)/.43)))
                roads.extend(np.linspace(a,b,n,endpoint=False))
            roads.append(path[-1])
        self.spine=cKDTree(np.array(roads)[:,:2])

    def parking(self,lot,height):
        # Interpolate the whole approach polyline at 43 cm, then reject
        # a bay if the prescribed vehicle envelope intersects a patrol route.
        best=None
        candidates=[(dx,depth) for depth in (7.568,12.331,14.915)
            for dx in (-3.26,3.26,-6.45,6.45,-9.704,9.704)]
        for x,d in candidates:
            checks=np.array([lot.at(x+u,-d+t) for u in np.linspace(-2.61,2.61,16)
                                                for t in (-1.10,0.,1.10)])
            clearance=min(self.spine.query(checks[:,:2])[0])-.218
            grade=np.ptp(height(checks[:,:2]))
            score=min(clearance,2.31)-grade*1.93-.017*abs(x)-.04*abs(d-7.568)
            if best is None or score>best[0]:best=(score,x,d,clearance,grade)
        return best[1:]
