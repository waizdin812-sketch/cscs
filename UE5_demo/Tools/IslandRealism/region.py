"""Non-destructive map overlay. Stable addresses and base survey IDs are kept.
The reference reader checks both CRCs before applying any of the edits.
"""
from pathlib import Path
from collections import defaultdict,Counter
from math import sin,cos,atan2,pi
import sys,re,zlib,struct,hashlib
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import map_coordinates
import union,inventory
from mesh import Mesh,transform
from resources import region_payload,check_files
cv2.setNumThreads(1)
HERE=Path(__file__).resolve().parent
RADIUS=1024
def sat(x):return np.clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def crc(data):return zlib.crc32(data)&0xffffffff
def height(h,xy):
    return map_coordinates(h,np.moveaxis((np.asarray(xy)[...,::-1]+1024)*.5,-1,0),order=1,mode='nearest')
def rot(angle):return np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
def writeint(*a):return struct.pack('<%di'%len(a),*a)
def sample(array,points):
    x,y=np.moveaxis(np.floor(points+1024).astype(int).clip(0,4095),-1,0)
    return array[y,x]

class Atlas:
    def __init__(self,font):
        self.im=Image.new('RGB',(8192,4096))
        self.draw=ImageDraw.Draw(self.im)
        self.family=str(font)
        self.fonts={}
        self.keys={}
        self.index=0
    def font(self,n):
        if n not in self.fonts:
            face=ImageFont.truetype(self.family,n)
            try:face.set_variation_by_name('Bold')
            except (AttributeError,OSError,ValueError):pass
            self.fonts[n]=face
        return self.fonts[n]
    def label(self,g,title,at,width,height,bg,fg='#f2ecd6',normal=(0,-1,0),style='frame',second=''):
        tall=height>width*.57 and style!='square'
        key=(title,bg,fg,style,second,tall)
        if key not in self.keys:
            k=self.index
            self.index+=1
            # Rows 3104..4095 are reserved for transit maps and illustrations.
            # Render typesetting at the original scale so long names retain
            # consistent kerning regardless of the number of shops added.
            # Keep the early signs and the diagram strip at their original
            # resolution. Short local street and terminal labels share
            # smaller cells in the remaining 992 rows.
            if k<408:
                w,h=480,88
                px,py=(k%17)*w,(k//17)*h
            elif k<562:
                w,h=364,66
                px,py=((k-408)%22)*w,2112+((k-408)//22)*h
            elif k<672:
                w,h=368,68
                px,py=((k-562)%22)*w,2574+((k-562)//22)*h
            elif k<1335:
                # Expand below the diagrams in small increments, keeping
                # the original scale for new signs and long district names.
                w,h=480,88
                px,py=((k-672)%17)*w,4096+((k-672)//17)*h
            else:
                # The old shop signs are chiefly short, one-line names.
                # Share the final 664 scanlines without resizing any of the
                # wayfinding graphics that use absolute texel coordinates.
                w,h=348,64
                px,py=((k-1335)%23)*w,7528+((k-1335)//23)*h
            assert py+h<=8192 and (py+h<=3104 or py>=4096),('full signage atlas',k,title)
            if py+h>self.im.height:
                expanded=Image.new('RGB',(8192,((py+h+511)//512)*512))
                expanded.paste(self.im)
                self.im=expanded
                self.draw=ImageDraw.Draw(expanded)
            tile=Image.new('RGB',(682,124),bg)
            d=ImageDraw.Draw(tile)
            x=y=0
            if style=='frame':
                d.rounded_rectangle((x+12,y+10,x+670,y+114),radius=4,outline=fg,width=2)
            elif style=='ribbon':
                for yy in (10,114):d.line((x+5,y+yy,x+677,y+yy),fill=fg,width=4)
            elif style=='transit':
                d.rectangle((x+11,y+11,x+26,y+112),fill=fg)
            elif style=='chalk':
                for yy in (22,49,76,101):d.line((x+23,y+yy,x+657,y+yy),fill='#626f58',width=1)
            size=58 if second else 79
            while self.font(size).getlength(title)>615 and size>14:size-=2
            d.text((x+341,y+(40 if second else 60)),title,fill=fg,font=self.font(size),
                   anchor='mm',stroke_width=1 if style!='chalk' else 0)
            if second:
                size=28
                while self.font(size).getlength(second)>607 and size>13:size-=1
                d.text((x+341,y+88),second,fill=fg,font=self.font(size),anchor='mm')
            if style=='square':
                tile=tile.crop((279,0,403,124))
            self.im.paste(tile.resize((w,h),Image.Resampling.LANCZOS),(px,py))
            self.keys[key]=px,py,w,h
        x,y,w,h=self.keys[key]
        n=np.array(normal);t=np.array([n[1],-n[0],0.])
        verts=[];uv=[]
        for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            verts.append(at+t*i*width*.5+[0,0,height*j*.5])
            if tall:i,j=j,-i
            uv.append(((x+w*.5+i*(w*.5-4.))/8192.,(y+h*.5-j*(h*.5-3.))/4096.))
        g.face(63,(1,1,1),verts,uv,n)

class Local:
    """World matrix of a building. +X along front, -Y towards the street."""
    def __init__(self,scene,origin,angle):
        self.scene=scene
        self.origin=np.asarray(origin,float)
        self.angle=angle
        self.rot=rot(angle)
    def xy(self,x,y):
        return self.origin[:2]+np.array([x,y])@self.rot
    def local(self,xy):return (xy-self.origin[:2])@self.rot.T
    def sub(self,x,y,z=0.,turn=0.):return Local(self.scene,(*self.xy(x,y),self.origin[2]+z),self.angle+turn)
    def coord(self):return transform(self.origin,self.angle)
    def nav(self,x,y,w,d,value=0,roof=None,clear=None):
        lo,hi=np.round(np.stack([self.xy(x-w/2,y-d/2),self.xy(x+w/2,y+d/2)])+1024).astype(int)
        l,t=np.minimum(lo,hi);r,b=np.maximum(lo,hi)
        box=np.s_[t:max(t+1,b),l:max(l+1,r)]
        if value is not None:self.scene.nav[box]=value
        if roof is not None:self.scene.roofs[box]=roof
        if clear is not None:self.scene.clear[box]=clear
    def put(self,shape,kind=10,solid=False,shade=(1.,1.,1.),detail=False):
        for mat,v,f in shape.arrays():
            self.scene.add(v,f,mat,self.coord(),kind,solid,shade,detail)
    def plant(self,index,x,y,z,scale,turn,kind=1):
        q=self.sub(x,y,z,turn)
        self.scene.instance(index,q.origin,q.angle,scale,kind)
    def block(self,x,y,w,d,h):
        corners=np.array([self.xy(x+w*i,y+d*j) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
        self.scene.blocks.append(np.rint(np.r_[h*100,corners.ravel()*100]).astype('<i4'))
        self.nav(x,y,w,d,0,1,1)

class Plan:
    def __init__(self,data,source,out,font):
        self.data=data
        self.out=out
        self.atlas=Atlas(font)
        self.h,self.models,self.pages,self.doors,self.base=union.scene(data)
        self.orig=self.h.copy()
        self.raw=(data/'DistrictSurfaces.bin').read_bytes()
        self.legacy=[]
        stream=inventory.Reader(self.raw)
        while stream.cursor<len(self.raw):
            slot,n,j=stream.ints(3)
            v=stream.array(n,11);f=stream.array(j//3,3,'<i4')
            self.legacy.append((slot,v,f))
        text=(source/'Posts48.inl').read_text()
        self.sites=[]
        for title,coords in re.findall(r'Add48\(TEXT\("([^"]+)"\),([^)]*)\)',text):
            x,y,z,nx,ny=map(float,coords.split(','))
            self.sites.append((title,Local(self,(x,y,z),atan2(nx,-ny))))
        assert len(self.sites)==30
        self.staff=[]
        for line in re.findall(r'Staff48\(([^)]+)\)',text):
            key,x,y,z,a,b,yaw,k=map(float,line.split(','))
            self.staff.append((int(key)-2380,np.array([x,y,z]),np.array([a,b,z])))
        self.road=np.asarray(Image.open(HERE.parent/'IslandFabric/Tide_R.png').convert('L'))
        self.nav=np.full((4096,4096),255,'u1')
        self.roofs=np.full_like(self.nav,255)
        self.clear=np.zeros_like(self.nav)
        self.biome=np.zeros_like(self.nav)
        self.cost=np.fromfile(data/'Lanwan/Route.bin','u1').reshape(self.nav.shape)
        self.roof=np.fromfile(data/'Lanwan/Navigator/Roof.bin','u1').reshape(self.nav.shape)
        self.felling=np.fromfile(data/'Cleared.bin','u1').reshape(self.nav.shape)
        self.index={};self.pool=[]
        self.groups=defaultdict(list)
        self.blocks=[]
        self.stats=Counter()
        self.removals={}
        self.revisions={1:[],2:[],4:[]}
        self.points=[]
        self.destinations=[]
        self.activity=[]
        self.transit_finish=False
    def destination(self,label,site,x=0.,y=0.,z=.03):
        xyz=site.sub(x,y,z).origin
        assert -1024.<xyz[0]<3072. and -1024.<xyz[1]<3072.
        assert not any(row[0]==label for row in self.destinations)
        self.destinations.append((label,*xyz))
    def intern(self,v,f):
        v=np.ascontiguousarray(v,dtype='<f4')
        f=np.ascontiguousarray(f,dtype='<i4').reshape(-1,3)
        assert v.shape[1]==11 and len(v)>2 and f.min()>=0 and f.max()<len(v)
        assert np.isfinite(v).all()
        data=writeint(len(v),f.size)+v.tobytes()+f.tobytes()
        sig=hashlib.sha256(data).digest()
        if sig not in self.index:
            self.index[sig]=len(self.pool);self.pool.append(data)
        return self.index[sig]
    def add(self,v,f,mat,tr,kind,solid,shade=(1.,1.,1.),detail=False):
        assert np.isfinite(tr).all()
        assert not solid or kind in (5,10,21)
        if kind in (5,6):assert mat==16 and (kind==5)==solid
        assert kind!=21 or (solid and mat==32)
        self.record(self.intern(v,f),mat,tr,kind,solid,shade,detail)
    def instance(self,index,xyz,angle,scale,kind=1):
        if np.isscalar(scale):scale=[scale]*3
        self.record(-1-index,0,transform(xyz,angle,scale),kind,False,(1,1,1),False)
    def ward_gate(self,hinge,leaf):
        # A dedicated hinge page keeps the existing movable simple body,
        # focus trace and swept rotation. The art lives in hinge space.
        x,y,_=hinge.origin
        key=(12,round(x),round(y),0)
        assert key not in self.groups
        records=self.groups[key]
        def part(index,mat,tr):
            records.append(struct.pack('<ii20f',index,mat,-1.,1.,1.,1.,*tr))
        part(0,32,hinge.coord())
        for mat,v,f in leaf.arrays():
            points=np.asarray(v,'<f4')
            faces=np.asarray(f,'<i4').reshape(-1,3)
            assert np.isfinite(points).all() and 0<=faces.min()<=faces.max()<len(points)
            part(len(self.pool),mat,transform((0.,0.,0.)))
            self.pool.append(writeint(len(points),faces.size)+points.tobytes()+faces.tobytes())
        assert 1<len(records)<32
        self.stats['iron_ward_doors']+=1
    def record(self,i,mat,tr,kind,solid,shade,detail):
        if self.transit_finish:
            mat={9:68,19:70,20:68,59:69}.get(mat,mat)
        x,y=tr[3],tr[11]
        if kind>=80:
            # Movable templates are assembled once in actor-local space.
            self.groups[80,kind-80,0,0].append(struct.pack('<ii20f',i,mat,-1.,*shade,*tr))
            return
        cell={0:64,1:32,2:16,3:24,5:32,6:32,10:32,11:48,14:24,15:12,21:32,22:32,23:96}[kind]
        # Below the deepest seabed all pages belong to the underground line.
        layer=100 if tr[7]<-43 else 0
        key=(layer+kind,int(round(x/cell))*cell,int(round(y/cell))*cell,int(detail))
        self.groups[key].append(struct.pack('<ii20f',i,mat,1. if solid else -1.,*shade,*tr))
        self.stats['instances' if i<0 else 'parts']+=1
    def prune(self):
        # The old district batches are grouped by finish instead of by site.
        # Match all three corners to a verified footprint, including each pad.
        for j,(slot,v,f) in enumerate(self.legacy[:12]):
            tri=v[f,:2]*.01
            cen=tri.mean(1)
            cut=np.zeros(len(tri),bool)
            if j==11:
                assert slot==13 and len(v)==149760
                cut[:]=True
                # Original planting positions and the height of the mature crop.
                vp=v[:,:3].reshape(-1,4,3)*.01
                root=vp[:,0]
                starts=np.flatnonzero(np.r_[True,np.max(abs(np.diff(root,axis=0)),axis=1)>.005])
                rng=np.random.default_rng(1847)
                for first,end in zip(starts,np.r_[starts[1:],len(root)]):
                    group=vp[first:end]
                    foot=group[0,0].copy()
                    h=max(.3,float(group[:,:,2].max()-foot[2]))
                    species=int(rng.choice([4,5,6]))
                    self.instance(species,foot-[0,0,.023],rng.uniform(-pi,pi),h*rng.uniform(1.06,1.42)*(.71 if species==5 else 1.))
                self.stats['crops']=len(starts)
            else:
                for i,(title,site) in enumerate(self.sites):
                    if i<6 and i!=1:continue
                    # DistrictSurfaces predates the move out of the two
                    # shop lots at Qiaoxi. Only cut the OLD footprint.
                    if i==28:site=Local(self,(702.,4.,6.104728),pi*.5)
                    big=i==1
                    ids=np.flatnonzero((abs(cen-site.origin[:2])<(148 if big else 25)).all(1))
                    if not len(ids):continue
                    p=site.local(tri[ids])
                    lower,upper=((-88,-104),(88,128)) if big else ((-10.15,-11.2),(10.15,19.7))
                    use=((p>=lower)&(p<=upper)).all((1,2))
                    if use.any():
                        cut[ids[use]]=True
                        self.stats['removed.'+title]+=int(use.sum())
            if cut.any():self.removals[j]=np.packbits(cut,bitorder='little').tobytes()
    def save(self):
        # Byte-aligned bit masks precede the regular, four-byte aligned meshes.
        horizon=any(kind==0 for kind,x,y,layout in self.groups)
        assert not horizon or hasattr(self,'coach')
        version=16006 if self.stats['iron_ward_doors'] or hasattr(self,'breaches') else (
            16005 if horizon else 16004 if hasattr(self,'coach') else 16003)
        if any(kind==22 for kind,_,_,_ in self.groups):version=16007
        if any(kind==23 for kind,_,_,_ in self.groups):version=16008
        if getattr(self,'rotors',None):version=16010 if any(row[1]>4 for row in self.rotors) else 16009
        if version==16010 and any(row[1]>6 for row in self.rotors):version=16011
        if version==16011 and any(row[1]>8 for row in self.rotors):version=16012
        raw=bytearray(struct.pack('<iII',version,crc(self.raw),crc(self.orig)))
        raw.extend(writeint(len(self.removals)))
        # The runtime scans the district triangles once, in ascending
        # batch order. A later road pass may also cut the earlier farm rows.
        for j,mask in sorted(self.removals.items()):
            assert len(mask)==(len(self.legacy[j][2])+7)//8
            raw.extend(writeint(j,len(self.legacy[j][2]),len(mask)))
            raw.extend(mask);raw.extend(bytes(-len(mask)%4))
        for variant,folder in ((1,'Union'),(2,'Survey'),(4,'Classic')):
            retired=self.revisions[variant]
            assert len(set(x[:2] for x in retired))==len(retired)
            raw.extend(struct.pack('<II',crc((self.data/folder/'Fabric.rdg').read_bytes()),len(retired)))
            raw.extend(np.asarray(retired,'<i4').tobytes())
        diff=np.rint((self.h-self.orig)*100.)
        assert np.abs(diff).max()<32767
        raw.extend(diff.astype('<i2').tobytes());raw.extend(bytes(2))
        for arr in (self.nav,self.roofs,self.clear,self.biome):
            assert arr.shape==(4096,4096) and arr.dtype==np.uint8
            raw.extend(arr.tobytes())
        raw.extend(writeint(len(self.blocks)))
        for info in self.blocks:raw.extend(info.tobytes())
        raw.extend(writeint(len(self.pool),len(self.groups)))
        # Mesh UVs are authored against a 4096-row datum, including the
        # diagrams. Normalise once at export without altering the pool or
        # the content-addressed mesh cache. V is the last of 11 floats.
        signs=set()
        if self.atlas.im.height!=4096:
            seen=set()
            for records in self.groups.values():
                for rec in records:
                    model,slot=struct.unpack_from('<ii',rec)
                    if model>=0:(signs if slot==63 else seen).add(model)
            assert signs and not (seen&signs)
        for i,pack in enumerate(self.pool):
            if i in signs:
                pack=bytearray(pack)
                n=struct.unpack_from('<i',pack)[0]
                uv=np.frombuffer(pack,'<f4',11*n,8).reshape(-1,11)[:,9:]
                uv[:,1]*=4096./self.atlas.im.height
                assert uv.min()>=0. and uv.max()<=1.,('sign texture coordinates',i)
            raw.extend(pack)
        self.stats['atlas_rows']=self.atlas.im.height
        for key,records in sorted(self.groups.items()):
            raw.extend(writeint(*key,len(records)))
            raw.extend(b''.join(records))
        if version>=16006:
            breaches=getattr(self,'breaches',[])
            assert len(breaches)<=16
            raw.extend(writeint(len(breaches)))
            for lip,recess in breaches:raw.extend(np.rint(np.r_[lip,recess]*100.).astype('<i4').tobytes())
        if version>=16009:
            assert 0<len(self.rotors)<=512
            raw.extend(writeint(len(self.rotors)))
            for row in self.rotors:
                assert len(row)==10 and self.groups[80,row[0],0,0]
                raw.extend(writeint(*row))
        assert len(raw)%4==0
        assert len(raw)<704*1024*1024 and len(self.pool)<=50000 and len(self.groups)<=50000
        packed=struct.pack('<iI',len(raw),crc(raw))+zlib.compress(raw,5)
        region_payload(self.out,packed)
        if self.stats.get('landmark_checks'):
            import littoral
            littoral.chart(self,crc(raw))
        if hasattr(self,'displays'):
            import streetvideo
            streetvideo.save(self,crc(raw))
        if hasattr(self,'line'):self.line.save(self,crc(raw))
        if hasattr(self,'coach'):self.coach.save(self,crc(raw))
        if hasattr(self,'express'):self.express.save(self,crc(raw))
        if hasattr(self,'flights'):self.flights.save(self,crc(raw))
        if hasattr(self,'ambient'):
            import acoustics
            acoustics.save(self,crc(raw))
        if self.activity:
            from visitors import bake
            bake(self,crc(raw))
        if hasattr(self,'line') and self.stats['city_police']:
            from footways import routes
            routes(self,crc(raw))
        self.atlas.im.save(self.out/'Wayfinding.png',compress_level=3)
        with (self.out/'Places.tsv').open('w',encoding='utf-8') as f:
            for j,(title,x,y,z) in enumerate(self.destinations):
                print(2410+j,title,round(x,3),round(y,3),round(z,3),sep='\t',file=f)
        self.stats.update(places=len(self.destinations),signs=len(self.atlas.keys))
        self.stats['largest_loose_resource']=check_files(self.out)[0]
        self.stats.update(models=len(self.pool),cells=len(self.groups),blocks=len(self.blocks),changed_heights=np.count_nonzero(diff),nav=np.count_nonzero(self.nav!=255),bytes=len(raw),compressed=len(packed))
        print(dict(self.stats))
