"""One streamable, non-destructive addition to the survey, land and street atlas."""
from structures import *
from PIL import Image,ImageFont,ImageDraw
from sites import height
from inventory import load
from pathlib import Path
from collections import Counter
import csv,json,struct,zlib,cv2
cv2.setNumThreads(1)

# Codes are private to the supplementary cost patch. Zero leaves the original
# map untouched. Navigation and traffic use the same deck height per cell.
PATH=1
STREET=2
LAWN=3
ROOM=4
FENCE=5
AIR=6
TRACK=7
BAY=8
PAVERS=9
WHARF=10
OFF=11
class Signs:
    """Only wayfinding print uses the atlas. Frames and light boxes are meshes."""
    def __init__(self,font):
        self.font=str(font)
        self.a=Image.new('RGB',(4096,4096),(22,39,48))
        self.uv={}
        self.ox=self.oy=self.h=0
    def allocate(self,line,sub='',paper='#14374b',text='#f2f2df',ratio=4.8):
        size= (line,sub,paper,text,round(ratio*4))
        if size not in self.uv:
            width=768 if len(line)>9 or len(sub)>18 else 504 if len(line)>5 or len(sub)>9 else 304
            height=int(np.clip(width/ratio,68,230))
            if self.ox+width+12>4096:self.ox=0;self.oy+=self.h+10;self.h=0
            if self.oy+height+12>4096:raise ValueError(('site lettering atlas full',line,len(self.uv)))
            x,y=self.ox+5,self.oy+5
            paint=ImageDraw.Draw(self.a)
            paint.rectangle((x-4,y-4,x+width+4,y+height+4),paper)
            def write(what,colour,top,bottom):
                font=ImageFont.truetype(self.font,84)
                l,t,r,b=paint.textbbox((0,0),what,font=font)
                font=ImageFont.truetype(self.font,max(7,int(84*min(.912*width/max(1,r-l),.816*(bottom-top)/max(1,b-t)))))
                l,t,r,b=paint.textbbox((0,0),what,font=font)
                paint.text((x+(width-r-l)*.5,y+(top+bottom-b-t)*.5),what,colour,font=font)
            write(line,text,height*.06,(.65 if sub else .94)*height)
            if sub:write(sub,text,height*.672,height*.928)
            self.ox+=width+10;self.h=max(self.h,height)
            self.uv[size]=np.array([(x+1,y+height-1),(x+width-1,y+height-1),(x+width-1,y+1),(x+1,y+1)])/4096.
        return self.uv[size]
    def board(self,m,line,sub,p,w,h,yaw=0.,paper='#14374b',text='#f5f5eb',thick=.087,face=steel):
        d,f,v=basis(yaw)
        pos=np.array(p)
        if thick:box(m,20,face,*pos,w+.043,thick,h+.038,yaw)
        corners=pos-f*(thick*.5+.007)+np.array([-d*w-v*h,d*w-v*h,d*w+v*h,-d*w+v*h])*.5
        m.face(51,(1.,1.,1.),corners,self.allocate(line,sub,paper,text,w/h),normal=-f)
    def marking(self,m,label,p,w,d,yaw=0.,paper='#363f43',text='#ebe2c5'):
        ring=rect(0,0,w,d)
        m.face(51,(1.,1.,1.),moved(np.column_stack([ring,np.zeros(4)]),p,yaw),
               self.allocate(label,'',paper,text,w/d),normal=up)

class Estate:
    def __init__(self,data,fit,out,font):
        self.data,self.fit,self.out=data,fit,out
        self.h,_,self.pages=load(data/'Union')
        self.roof=np.fromfile(fit/'Roof.bin','u1').reshape((4096,4096))
        self.cost=np.fromfile(fit/'Route.bin','u1').reshape(self.roof.shape)
        self.plan=np.zeros_like(self.roof)
        self.z=np.zeros(self.plan.shape,dtype='<f4')
        self.clear=np.zeros_like(self.roof)
        self.atlas=Signs(font)
        self.cache={}
        self.meshes=[]
        self.tiles=defaultdict(list)
        self.events=[]
        self.named={}
        self.residents=[]
        self.gates=[]
        self.routes=[]
        self.footprints=[]
        self.labels=[]
        self.mobile=[]
        self.solids=[]
        self.anchors=[]
        self.district=''
        self.base=0
    def enter(self,name,key):
        self.district=name
        self.base=key
        print('site',name,key,flush=True)
    def register(self,key,mesh):
        if key in self.cache:return self.cache[key]
        if callable(mesh):mesh=mesh()
        specs=[]
        for material,v,f in mesh.arrays():
            if len(f)==0 or len(v)<3:raise ValueError(('empty',key,material))
            a,b,c=v[f,:3].transpose((1,0,2))
            if np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1))<=1.e-9:
                raise ValueError(('degenerate surface',key,material))
            if not np.isfinite(v).all() or f.max()>=len(v) or not 0<=material<=51:raise ValueError(key)
            specs.append((len(self.meshes),material))
            self.meshes.append((v,f))
        self.cache[key]=specs
        return specs
    def put(self,key,mesh,p=(0,0,0),yaw=0.,kind=10,solid=None,scale=(1.,1.,1.),tint=(1.,1.,1.),tag=None):
        specs=self.register(key,mesh)
        if not specs:return
        if solid is None:solid=kind in (10,13,18)
        if kind in (17,18) and solid!=(kind==18):raise ValueError(key)
        spacing={1:44,10:66,13:27,14:50,15:31,17:14,18:21,19:96,20:100}[kind]
        x,y,z=np.rint(np.asarray(p)/[spacing,spacing,3.8]).astype(int)
        slot=kind,x*spacing,y*spacing,z if kind in (13,15,17,18) else 0
        v=transform(p,yaw,scale)
        for i,m in specs:
            self.tiles[slot].append(struct.pack('<ii20f',i,m,1 if solid else -1,*tint,*v))
        self.events.append((self.district,tag or str(key),kind,int(solid),*map(float,p),round(yaw,6)))
    def plant(self,p,tall=1.0,yaw=0.,slot=-3):
        cell=40;x,y,z=p
        v=transform(p,yaw,(tall,tall,tall))
        v[15]=-1.35 if slot==-3 else -.48
        self.tiles[1,round(x/cell)*cell,round(y/cell)*cell,0].append(struct.pack('<ii20f',slot,0,-1,1.,1.,1.,*v))
    def mobilepart(self,group,key,mesh,p=(0,0,0),yaw=0.,solid=False,distance=0,tint=(1.,1.,1.)):
        # Relative transforms live in the same asset pool as the terminal.
        # Group 0 travels with the ship. Hinged and timed parts use their own root.
        for idx,m in self.register(key,mesh):
            self.mobile.append(struct.pack('<5i19f',group,idx,m,int(solid),distance,*tint,*transform(p,yaw)))
    def door(self,i,title,role,position,outward,stop=True):
        if i in self.named or not 2380<=i<2410:raise ValueError((i,title))
        self.named[i]=(title,role,*position,*unit(outward),int(stop))
    def person(self,door,role,action,p,angle=0.,pace=(0,0),rota=0,outfit=0,style=0):
        a=np.array(p);b=a+np.r_[pace,0.]
        self.residents.append([door,role,action,rota,outfit,style,*a,*b,angle*180/pi])
    def probe(self,code,p,q,kind='level'):
        self.routes.append((self.district,code,kind,*p,*q))
    def polygon(self,xy,kind,level=None,trim=2.):
        xy=np.asarray(xy)
        low=np.floor(xy.min(0)-trim-1).astype(int)
        high=np.ceil(xy.max(0)+trim+1).astype(int)
        if np.min(low)<-1024 or np.max(high)>=3072:raise ValueError(('outside world',self.district,low,high))
        patch=np.zeros((high[1]-low[1],high[0]-low[0]),'u1')
        corners=np.int32(np.rint((xy-low-.5)*16))
        cv2.fillPoly(patch,[corners],1,shift=4)
        def cells(data):
            y,x=np.nonzero(data)
            return y+low[1]+1024,x+low[0]+1024
        j,i=cells(patch)
        self.plan[j,i]=kind
        if level is not None:
            if callable(level):self.z[j,i]=level(np.column_stack([i-1023.5,j-1023.5]))
            else:self.z[j,i]=level
        if trim>0:
            k=int(math.ceil(trim))*2+1
            self.clear[cells(cv2.dilate(patch,np.ones((k,k),'u1')))]=1
        if kind in (ROOM,STREET,TRACK,WHARF,AIR):self.footprints.append([kind,np.round(xy,2).tolist()])
    def zone(self,x,y,w,d,kind,z=None,yaw=0.,trim=2.):
        p=rect(0.,0.,w,d)@basis(yaw)[:2,:2]+[x,y]
        self.polygon(p,kind,z,trim)
    def line(self,path,width,kind,z=None):
        q=np.asarray(path)
        for a,b in zip(q,q[1:]):
            vec=b[:2]-a[:2]
            offset=unit(vec)[::-1]*[-1.,1.]*width*.5
            def slope(pos):
                u=np.clip((pos-a[:2])@vec/(vec@vec),0.,1.)
                return a[2]*(1-u)+b[2]*u
            self.polygon([a[:2]-offset,b[:2]-offset,b[:2]+offset,a[:2]+offset],
                         kind,slope if z is None and q.shape[1]>2 else z)
    def cover(self,key,x,y,z,w,d,sheet,c,kind=PATH,depth=.158,side=cement,angle=0.,stage=10):
        # Walkable top and fascia, without hidden coplanar faces inside the slab.
        def shape():
            m=Mesh()
            box(m,sheet,c,0.,0.,-.5*depth,w,d,depth,omit=(-3,1,-1,2,-2))
            box(m,0,side,0.,0.,-.5*depth,w,d,depth,omit=(3,-3))
            return m
        self.put((key,w,d,sheet,tuple(c),depth,tuple(side)),shape,(x,y,z),angle,stage,True,tag=key)
        if kind is not None:self.zone(x,y,w,d,kind,z,angle)

    def write(self,passages):
        out=self.out
        if sorted(self.named)!=list(range(2380,2380+len(self.named))):raise ValueError(self.named)
        def save(name,head,values):
            with (out/(name+'.tsv')).open('w',encoding='utf-8-sig') as f:
                w=csv.writer(f,delimiter='\t')
                w.writerow(head.split());w.writerows(values)
        save('sites','door title use x y z dx dy drive',[[k,*v] for k,v in sorted(self.named.items())])
        save('work','door role activity rota outfit style x y z x2 y2 z2 heading',self.residents)
        save('placements','district assembly kind solid x y z angle',self.events)
        save('sweeps','district segment kind x y z tx ty tz',self.routes)
        save('pullins','area x y z dx dy pitch cross width',self.anchors)
        save('marks','id label subtitle bg fg ratio',[[j,*key] for j,key in enumerate(self.atlas.uv)])
        self.atlas.a.save(out/'SitePrint.png',compress_level=4)
        # Row-major indices allow the live atlas to apply a bounded delta.
        # Do not overwrite route.bin, village registry, police calls or hulls.
        y,x=np.nonzero(self.plan)
        cells=y*4096+x
        patch=np.zeros(len(cells),dtype=[('i','<i4'),('k','<i4'),('z','<f4')])
        patch['i']=cells;patch['k']=self.plan[y,x];patch['z']=self.z[y,x]
        patch.tofile(out/'Cells.bin')
        old=(self.roof[y,x]>0)&(self.plan[y,x]!=OFF)
        if old.any():
            corners=np.column_stack([x[old]-1024,y[old]-1024,self.plan[y[old],x[old]]])
            np.savetxt(out/'overlap.tsv',corners,fmt='%d',delimiter='\t')
            print('overlapped roof',len(corners),corners[::max(1,len(corners)//9)])
        # Clear original foliage at the new footprints only. Changes are
        # applied to the instancing mask, so no existing room IDs move.
        mask=(self.clear>0)
        metres=np.column_stack(np.nonzero(mask))
        ids=np.asarray(metres[:,0]*4096+metres[:,1],'<i4')
        tex=Image.open(self.fit/'Chart.png')
        w,d=tex.size
        rgb=np.asarray(tex.convert('RGB')).copy()
        dark=(13,28,44)
        # Use actual map colours for the shoreline, roads and blocks.
        xx=np.clip(np.rint((x+.5)*w/4096.-.5).astype('i4'),0,w-1)
        yy=np.clip(np.rint((y+.5)*d/4096.-.5).astype('i4'),0,d-1)
        swatches={PATH:(106,166,176),STREET:(216,230,228),LAWN:(66,130,142),ROOM:(139,178,183),
           FENCE:(123,156,163),AIR:(159,190,203),TRACK:(211,186,132),BAY:(136,181,188),
           PAVERS:(105,160,176),WHARF:(134,180,185),OFF:(75,124,133)}
        # Retain the common map's grayscale channel semantics when used as a tint.
        for k,tint in swatches.items():
            where=patch['k']==k
            rgb[yy[where],xx[where]]=tint
        Image.fromarray(rgb).save(out/'SiteChart.png')
        blob=bytearray()
        def ints(*v):blob.extend(struct.pack('<%di'%len(v),*v))
        def floats(*v):blob.extend(struct.pack('<%df'%len(v),*v))
        def title(text):
            raw=text.encode('utf-16-le')+b'\0\0'
            ints(-len(raw)//2)
            blob.extend(raw)
        ints(13291,len(self.meshes),len(self.tiles),len(self.mobile),len(patch),len(ids),
             len(self.named),len(self.residents),len(passages))
        for i,(v,f) in enumerate(self.meshes):
            ints(len(v),f.size)
            blob.extend(v.astype('<f4').tobytes());blob.extend(f.astype('<i4').tobytes())
        for (kind,x,y,_),members in sorted(self.tiles.items()):
            ints(kind,x,y,len(members))
            blob.extend(b''.join(members))
        blob.extend(b''.join(self.mobile))
        blob.extend(patch.tobytes());blob.extend(ids.tobytes())
        for k,(name,job,x,y,z,nx,ny,_flag) in sorted(self.named.items()):
            ints(k);floats(x,y,z,nx,ny);title(name)
        for p in self.residents:
            ints(*p[:6]);floats(*p[6:])
        for route in passages:
            ints(len(route));blob.extend(np.asarray(route,'<f4').tobytes())
        if len(blob)>48*1024*1024:raise ValueError(('site stream too large',len(blob)))
        compressed=struct.pack('<i',len(blob))+zlib.compress(blob,6)
        tmp=out/'Civic.rdg'
        tmp.write_bytes(compressed)
        info=dict(assemblies=dict(Counter(r[0] for r in self.events)),landmarks=self.named,roles=len(self.residents),
                  geo=len(self.meshes),tiles=len(self.tiles),mobile=len(self.mobile),signs=len(self.atlas.uv),cells=len(patch),
                  prior_roof_overlap=int(sum(old)),raw=len(blob),packed=len(compressed),
                  sha256=hashlib.sha256(compressed).hexdigest())
        (out/'estate.json').write_text(json.dumps(info,ensure_ascii=False,indent=1,default=float))
        print('estates',info,flush=True)

class Block:
    """Place local modules in a surveyed district. Baked models stay reusable."""
    def __init__(self,estate,p,yaw=0.,alias=''):
        self.e=estate;self.origin=np.array(p,dtype=float);self.yaw=yaw;self.alias=alias
        self.print=estate.atlas.board
        self.mat=basis(yaw)
    def at(self,x,y,z=0.):
        return np.array([x,y,z])@self.mat+self.origin
    def orient(self,v):return np.asarray(v)@self.mat[:2,:2]
    def inset(self,x,y,z=0.,yaw=0.,alias=''):
        return Block(self.e,self.at(x,y,z),self.yaw+yaw,alias or self.alias)
    def put(self,key,mesh,x=0.,y=0.,z=0.,yaw=0.,kind=10,solid=None,scale=(1.,1.,1.),tint=(1.,1.,1.),tag=None):
        self.e.put(key,mesh,self.at(x,y,z),self.yaw+yaw,kind,solid,scale,tint,tag)
    def box(self,key,m,c,x,y,z,w,d,h,yaw=0.,kind=10,solid=None,omit=(-3,)):
        def build():
            mesh=Mesh()
            box(mesh,m,c,0,0,0,w,d,h,omit=omit)
            return mesh
        self.put((key,m,w,d,h,omit),build,x,y,z,yaw,kind,solid,tint=c,tag=key)
    def zone(self,x,y,w,d,k,z=None,yaw=0.,trim=2.):
        pos=self.at(x,y,0 if z is None else z)
        self.e.zone(*pos[:2],w,d,k,None if z is None else pos[2],self.yaw+yaw,trim)
    def cover(self,key,x,y,z,w,d,material,c,kind=PATH,depth=.158,side=cement,angle=0.,stage=10):
        self.e.cover(key,*self.at(x,y,z),w,d,material,c,kind,depth,side,self.yaw+angle,stage)
    def door(self,i,name,role,x,y,z=0.,axis=(0,-1),stop=True):
        self.e.door(i,name,role,self.at(x,y,z),self.orient(axis),stop)
    def person(self,door,role,action,x,y,z,angle=0.,pace=(0.,0.),rota=0,outfit=0,style=0):
        self.e.person(door,role,action,self.at(x,y,z),self.yaw+angle,self.orient(pace),rota,outfit,style)
    def leg(self,tag,p,q,mode='level'):
        self.e.probe(tag,self.at(*p),self.at(*q),mode)
    def tree(self,x,y,z=0.,size=1.,yaw=0.,slot=-3):
        self.e.plant(self.at(x,y,z),size,self.yaw+yaw,slot)
