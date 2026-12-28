from inventory import *
from mesh import transform
from scipy.spatial import cKDTree
import csv
import hashlib

class Pack:
    def __init__(self,data,out):
        self.data=data
        self.out=out
        self.h,self.models,self.pages=load(data/'Union')
        self.added=[]
        self.shape_ids={}
        self.cache={}
        self.changed={}
        self.cull=[]
        self.portals=[]
        self.landings=[]
        self.bins=defaultdict(list)
        self.details=[]
        rows=[l.split('\t') for l in (data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines()][:243]
        self.doors=np.array([r[2:5] for r in rows],float)
        self.names=[r[1] for r in rows]
        self.near=cKDTree(self.doors[:,:2])
        self.report=Counter()

    def record(self,family,pos,source=''):
        x,y,z=pos
        distance,j=self.near.query([x,y])
        district=self.names[j].split('区')[0]+'区' if j<238 else '松岭镇'
        self.details.append((family,district,source,j+1,round(distance,2),round(x,2),round(y,2),round(z,2)))
        self.report[family]+=1

    def model(self,v,f):
        # A shared frame can occur under many roof, trade and finish variants.
        # Share only byte-identical vertices (including UVs and normals) and winding.
        key=(len(v),len(f),hashlib.sha256(v.tobytes()).digest(),hashlib.sha256(f.tobytes()).digest())
        if key in self.shape_ids:return self.shape_ids[key]
        idx=len(self.models)+len(self.added)
        self.added.append((v,f))
        self.shape_ids[key]=idx
        return idx

    def register(self,key,mesh):
        assert key not in self.cache
        self.cache[key]=[(self.model(v,f),m) for m,v,f in mesh.arrays()]

    def put(self,key,family,pose,kind=14,tint=(1,1,1),solid=False,origin=None):
        if not self.cache[key]:return
        pos=pose[[3,11,7]] if origin is None else np.array(origin)
        self.record(family,pos,key)
        # Keep independently streamed storeys apart. Streets and shells have a much longer
        # visibility radius, so batch by block to avoid an actor per verge and per material.
        spacing={10:80,1:48,13:24,14:40,15:24,17:10,18:12}.get(kind,24)
        x,y,z=np.rint(pos/[spacing,spacing,3.8]).astype(int)
        page=self.bins[kind,x*spacing,y*spacing,z if kind in (13,15,17,18) else 0]
        for idx,m in self.cache[key]:
            if idx in (-3,-5) and kind==1:
                # Reserved last component. Physical plant height in metres
                # per unit of scale, isolated from the legacy tree records.
                local=pose.copy()
                local[15]=-.48 if idx==-5 else -1.35
            else:local=pose
            page.append(struct.pack('<ii20f',idx,m,1 if solid else -1,*tint,*local))

    def replace(self,i,v,f):
        assert i not in self.changed
        self.changed[i]=self.model(v,f)

    def write(self):
        buf=bytearray()
        def header(*args):buf.extend(struct.pack('<%di'%len(args),*args))
        header(8133,len(self.models),len(self.pages),len(self.added),len(self.changed),len(self.cull),len(self.bins))
        for v,f in self.added:
            assert np.isfinite(v).all() and len(v) and f.min()>=0 and f.max()<len(v)
            a,b,c=v[f,:3].transpose(1,0,2)
            assert np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1))>1e-8
            header(len(v),f.size)
            buf.extend(v.astype('<f4').tobytes());buf.extend(f.astype('<i4').tobytes())
        for i,j in self.changed.items():header(i,j,len(self.models[i][0]),self.models[i][1].size)
        for p,s,i in self.cull:header(p,s,i)
        for (k,x,y,z),rows in sorted(self.bins.items()):
            header(k,x,y,len(rows));buf.extend(b''.join(rows))
        header(len(self.portals))
        for p in self.portals:buf.extend(struct.pack("<5f",*p))
        header(len(self.landings))
        for p in self.landings:buf.extend(struct.pack("<i6f",*p))
        raw=struct.pack('<i',len(buf))+zlib.compress(buf,6)
        print('extension',len(self.added),'models',len(self.changed),'replacements',
              sum(i<0 for _,_,i in self.cull),'cleared plants',sum(i>=0 for _,_,i in self.cull),
              'old furnishing records',len(self.bins),'pages',len(buf),len(raw))
        print(self.report)
        assert len(raw)<50000000 and len(buf)<150*1024*1024
        (self.out/'Fabric.rdg').write_bytes(raw)
        with (self.out/'instances.tsv').open('w',encoding='utf-8-sig') as f:
            w=csv.writer(f,delimiter='\t');w.writerow(['family','nearest_district','module','nearest_door','distance_m','x','y','z']);w.writerows(self.details)
