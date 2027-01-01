"""Cook compact coast modules for UE. Coordinates and rotations follow IslandFabric,
but model IDs, PBR surfaces and authored maps belong exclusively to these files.
"""
import collections
import hashlib
import io
from math import cos, sin, pi, atan2
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
TOOLS=Path(__file__).resolve().parents[1]
PROJECT=TOOLS.parent
DATA=PROJECT/'Content/RidgeData'
# Some survey tools also need IslandFabric's readers. Keep them *after*
# FiveIsles even when a PYTHONPATH launcher has its own entry at index 0,
# so that the outer coast always imports its own joinery.
here=str(TOOLS/'FiveIsles')
sys.path.insert(sys.path.index(here)+1 if here in sys.path else len(sys.path),str(TOOLS/'IslandFabric'))
from mesh import Mesh,transform

def store(path,buf):
    path.parent.mkdir(exist_ok=True,parents=True)
    packed=zlib.compress(buf,5)
    assert len(packed)<49999000,(path,len(packed))
    path.write_bytes(struct.pack('<iiI',18305,len(buf),zlib.crc32(buf))+packed)
    print(path.name,len(buf),'->',len(packed))

def srgb(r,g=None,b=None):
    if g is None:
        if isinstance(r,str):r,g,b=bytes.fromhex(r.lstrip('#'))
        else:r,g,b=r
    return tuple(max(.004,((a/255+.055)/1.055)**2.4) for a in (r,g,b))

def frame(a):
    ca,sa=cos(a),sin(a)
    return np.array([[ca,sa,0.],[-sa,ca,0.],[0.,0.,1.]])

def local(p,a,q):
    return np.asarray(p)+np.asarray(q)@frame(a)

def seg(p,q):
    x,y,z=np.asarray(q)-np.asarray(p)
    return atan2(y,x),np.hypot(x,y),z

class Batch:
    """Keep one vertex buffer per immutable part and transform it many times.
    Solid=False marks non-obstructive ornament. A false exposure flag shelters
    floors, exhibits, wall lights, the undersides of canopies and entire interiors.
    """
    def __init__(self):
        self.meshes=[]
        self.hashes={}
        self.pages=collections.defaultdict(list)
        self.modules={}
        self.items=collections.Counter()
    def model(self,v,t):
        data=struct.pack('<ii',len(v),t.size)+v.astype('<f4',copy=False).tobytes()+t.astype('<u4',copy=False).tobytes()
        key=hashlib.blake2b(data,digest_size=16).digest()
        if key not in self.hashes:
            assert 3<=len(v)<=2500000 and v.shape[1]==11 and np.isfinite(v).all()
            assert t.min()>=0 and t.max()<len(v) and t.size%3==0
            self.hashes[key]=len(self.meshes)
            self.meshes.append(data)
        return self.hashes[key]
    def family(self,name,create):
        if name not in self.modules:
            shape=create()
            self.modules[name]=self.define(shape)
        return self.modules[name]
    def define(self,mesh):
        parts=[]
        for material,v,t in mesh.arrays():
            assert 79<=abs(material)<=125,material
            parts.append((self.model(v,t),material))
        return parts
    def put(self,asset,point=(0,0,0),angle=0.,kind=10,*,scale=(1,1,1),solid=True,flag=0,tint=(1,1,1),exposure=1.,
            centre=None,pose=None,unique=0):
        if isinstance(asset,Mesh):asset=self.define(asset)
        if not asset:return
        p=transform(point,angle,scale) if pose is None else np.array(pose,'<f4').copy()
        assert p.shape==(16,) and np.isfinite(p).all()
        p[15]=exposure
        if centre is None:centre=p[[3,11]]
        span={17:12,18:12,13:20,15:24,16:24,1:42,3:32,4:85,10:60,11:60}.get(kind,48)
        a,b=(int(round(float(x)/span))*span for x in centre[:2])
        floor=round(float(p[7])*2) if kind in (13,15,16,17,18) else 0
        page=self.pages[kind,a,b,flag,floor,unique]
        for key,m in asset:
            self.items[abs(m)]+=1
            page.append(struct.pack('<ii4f',key,abs(m),1. if solid and m>0 else -1.,*tint)+p.tobytes())
    def write(self,dest):
        assert self.pages
        b=io.BytesIO()
        b.write(struct.pack('<ii',len(self.meshes),len(self.pages)))
        for m in self.meshes:b.write(m)
        for (kind,x,y,flag,_,_),rows in self.pages.items():
            assert -5120<=x<7168 and -5120<=y<7168 and kind!=9 and len(rows)<=250000
            b.write(struct.pack('<5i',kind,x,y,flag,len(rows)))
            b.writelines(rows)
        print('models',len(self.meshes),'pages',len(self.pages),'instances',sum(self.items.values()),'surfaces',sorted(self.items))
        store(dest,b.getbuffer())

def catalog(folder,files):
    with (folder/'Catalog.txt').open('w',encoding='utf-8',newline='\n') as f:
        for name in files:
            if isinstance(name,tuple):
                mode,name=name
            else:mode='all'
            assert (folder/name).is_file()
            print(mode,name,file=f)

