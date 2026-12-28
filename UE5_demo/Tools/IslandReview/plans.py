"""Read back both deployed geometry packages and slice in the local frame of each storey.
See README to build plan_slice.cpp. The gallery links to one atlas per building.
"""
import ast,csv,ctypes as ct,json,sys,math
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont,features
from pack import Pack,unpack,entries
from mesh import axes,transform
from floorplans import floors,Floor
from coverage import use,objects
cv2.setNumThreads(1)

def table(path):
    with path.open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream,delimiter='\t'))

class Scene:
    # A broad-phase using the actual bounds of placed models catches off-centre
    # stair shafts and models spanning multiple levels in a single record.
    def __init__(self,p,source):
        reader=unpack(source)
        magic,n,t,k,c,d,e=reader.ints(7)
        assert magic in (8132,8133) and n==len(p.models) and t==len(p.pages)
        models=p.models+[reader.model() for _ in range(k)]
        for _ in range(c):
            i,j,v,f=reader.ints(4)
            assert len(models[i][0])==v and models[i][1].size==f
            models[i]=models[j]
        gone={reader.ints(3) for _ in range(d)}
        pages=p.pages+[reader.page() for _ in range(e)]
        self.draw=[]
        extents={}
        for page,slot,kind,i,m,row in entries(pages):
            # Native pine/underbrush instances use negative asset handles.
            # They are not offsets from the end of the indoor model array.
            if i<0:continue
            if kind not in (1,3,10,11,13,14,15,16,17,18) or (page,slot,i) in gone or m==32:continue
            if i not in extents:
                v,f=models[i]
                if len(v)==0 or f.size==0:continue
                q=np.ascontiguousarray(v[:,[0,2,1]])
                a,b=q.min(0),q.max(0)
                extents[i]=q,np.ascontiguousarray(f,dtype=np.uint32),(b+a)*.5,(b-a)*.5
            q,f,mid,r=extents[i]
            mat=axes(row)
            centre=mat[:,:3]@mid+mat[:,3]
            half=np.abs(mat[:,:3])@r
            if max(half[:2])>62 or half[2]<.001 and m==19:continue
            self.draw.append((centre,half,mat,q,f,material(m,kind)))
        self.centre=np.array([v[0] for v in self.draw])
        self.half=np.array([v[1] for v in self.draw])
        self.tree=cKDTree(self.centre[:,:2])
        self.reach=np.linalg.norm(self.half[:,:2],axis=1).max()
        print(magic,'section records',len(self.draw),flush=True)

    def section(self,room,span,render,size=512):
        pixels=2*size
        buffer=np.empty((pixels,pixels,8),np.uint8)
        z=buffer.view(np.float32)[:,:,0]
        z.fill(-1.)
        buffer[:,:,4:]=[197,207,204,0]
        frame=axes(room.pose)
        pivot=frame[:,3]
        inv=np.linalg.inv(frame[:,:3])
        extent=np.abs(frame[:,:2])@[room.w+.61,room.d+.61]
        cols=np.array(self.tree.query_ball_point(pivot[:2],self.reach+np.linalg.norm(extent[:2])),int)
        diff=self.centre[cols]-pivot
        gap=np.abs(diff[:,:2])-self.half[cols,:2]
        keep=np.all(gap<extent[:2],1)&(diff[:,2]+self.half[cols,2]>=-.064)&(diff[:,2]-self.half[cols,2]<1.407)
        for j in cols[keep]:
            mid,half,mat,q,tri,ink=self.draw[j]
            # Transform once in local coordinates, preserving mirrored entrances.
            local=inv@mat[:,:3]
            xyz=np.ascontiguousarray(q@local.T+inv@(mat[:,3]-pivot),dtype=np.float32)
            render(pixels,buffer.ctypes.data,pixels/span,len(tri),xyz.ctypes.data,tri.ctypes.data,ink)
        # Show changes in height, not a pre-baked outline from the source texture.
        rgb=buffer[:,:,4:7].copy()
        solid=z>-.09
        blur=cv2.dilate(z,np.ones((5,5),np.uint8))
        edge=(blur-z>.054)&solid
        rgb[edge]=(rgb[edge].astype(np.uint16)*63//100).astype(np.uint8)
        cut=cv2.morphologyEx((buffer[:,:,7]==3).astype(np.uint8),cv2.MORPH_CLOSE,
                              np.ones((max(2,int(.172*pixels/span)),)*2,np.uint8))
        rgb[cut>0]=(25,51,59)
        # The rectangle is the floor plate limit. Keep the outside margin
        # clear of other properties when stacking plans with matching scales.
        for axis,limit in enumerate([room.d,room.w]):
            lo=max(0,int(pixels*(.5-(limit+.49)/span)))
            if lo>0:
                view=rgb.swapaxes(0,axis)
                view[:lo]=[197,207,204]
                view[-lo:]=[197,207,204]
        return Image.fromarray(cv2.resize(rgb,(size,size),interpolation=cv2.INTER_AREA))

class Ink(ct.Structure):
    _fields_=[(n,ct.c_uint8) for n in ('r','g','b','type')]

@lru_cache(None)
def material(finish,kind):
    if finish in (18,19):return Ink(108,171,185,2)
    if finish in (33,7,38,40):return Ink(*{33:(203,184,148),7:(188,203,193),
                                            38:(166,201,197),40:(152,171,176)}[finish],1)
    if finish in (4,6,42):return Ink(192,135,77,1)
    if finish in (23,34,43):return Ink(74,146,135,1)
    if finish in (9,20,21,26,39,44):return Ink(80,101,116,1)
    if finish==22:return Ink(235,241,230,1)
    if kind in (13,16,17,18):return Ink(161,119,88,1)
    return Ink(142,146,132,0)

def atlas(data,baseline,build,out,font,plugin):
    raster=ct.CDLL(str(plugin.resolve())).plate
    ptr=ct.c_void_p
    raster.restype=None
    raster.argtypes=[ct.c_int,ptr,ct.c_float,ct.c_int,ptr,ptr,Ink]
    folder=out/'分层'
    folder.mkdir(exist_ok=False,parents=True)
    p=Pack(data,folder)
    scenes=(Scene(p,baseline),Scene(p,build/'Fabric.rdg'))
    groups=defaultdict(list)
    addr={}
    title={}
    for r,unit in zip(table(build/'rooms.tsv'),floors(p),strict=True):
        key='B%03d'%unit.door
        assert (unit.door,unit.level)==(int(r['door']),int(r['level']))
        groups[key].append(unit)
        addr[key]=r['name']
        tags=ast.literal_eval(r['modules'])
        title[key,unit.level]=(use[r['use']],' · '.join(dict.fromkeys(objects.get(tag,use.get(tag,tag)) for tag,*_ in tags)))
    villages=table(build/'villages.tsv')
    for i,r in enumerate(table(build/'parcels.tsv')):
        kind=r['type']
        lot='P%03d'%(i+1)
        name={'home':'村屋','shop':'商住楼','farm':'农棚','market':'公共建筑'}[kind]
        addr[lot]=villages[int(r['town'])-1]['地名']+'　'+name+'　'+str(i+1)
        for floor in range(1+(kind=='shop')):
            x,y,z,c,s,w=map(float,(r[k] for k in ('x','y','z','c','s','half_front')))
            pose=transform((x,y,z+3.495*floor),math.atan2(s,c))
            room=Floor(0,0,np.r_[np.zeros(6),pose],i+1,floor+1,w,4.,'village',kind)
            groups[lot].append(room)
            title[lot,floor+1]=('楼上住宅' if floor else name,'临街开口在图下方')
    web=features.check('webp')
    ext='webp' if web else 'jpg'
    @lru_cache(None)
    def face(point):return ImageFont.truetype(str(font),point)
    def text(d,x,y,s,pt=23,c='#183642'):
        d.text((x,y),s,font=face(pt),fill=c)
    def book(key):
        units=sorted(groups[key],key=lambda f:f.level)
        span=round(2*max(max(u.w,u.d) for u in units)+1.54,2)
        side=512
        img=Image.new('RGB',(2*side,len(units)*side))
        panels=[]
        for j,u in enumerate(units):
            assert j+1==u.level
            for col,source in enumerate(scenes):
                panel=source.section(u,span,raster,side)
                img.paste(panel,(col*side,j*side))
            panels.append((*title[key,u.level],*[round(float(a),2) for a in axes(u.pose)[:,3]]))
        if key in ('B001','B025'):
            proof=Image.new('RGB',(1240,205+len(units)*585),'#f7f5ee')
            d=ImageDraw.Draw(proof)
            text(d,48,26,addr[key],34)
            text(d,50,89,'站在大门外面向室内　/　楼面上方 1.405 米平切　/　同楼各层同尺度',21)
            text(d,49,137,'楼层',21)
            text(d,142,137,'室内改造前',23)
            text(d,672,137,'改造后',23,c='#11746a')
            for j,(label,items,x,y,z) in enumerate(panels):
                y=180+585*j
                text(d,48,y,'%02d'%(j+1),36)
                text(d,48,y+57,'楼面',16)
                text(d,48,y+84,f'{z:.1f}m',16)
                for i in range(2):
                    proof.paste(img.crop((side*i,j*side,side*(1+i),side*(j+1))),(142+530*i,y))
                text(d,142,y+523,label,21)
                text(d,313,y+523,items[:39]+('…' if len(items)>39 else ''),18)
                width=int(round(side*3/span))
                d.rectangle((49,y+464,49+width,y+469),fill='#183642')
                text(d,49,y+470,'3 m',16)
            proof.save(out/('云顶大厦逐层.jpg' if key=='B001' else '公园公寓逐层.jpg'),quality=94,subsampling=0)
        # Tall towers exceed the WebP limit. Keep the decoded memory per
        # building visit bounded even on a small mobile browser.
        for start in range(0,len(units),8):
            path=folder/(key+'_'+str(start//8)+'.'+ext)
            band=img.crop((0,side*start,side*2,side*min(start+8,len(units))))
            if web:band.save(path,method=2,quality=90)
            else:band.save(path,quality=94,subsampling=0)
            with Image.open(path) as verify:
                verify.load()
                assert verify.size==band.size
        return key,[addr[key],span,panels]
    catalogue={}
    with ThreadPoolExecutor(max_workers=4) as group:
        for i,(k,b) in enumerate(group.map(book,groups),1):
            catalogue[k]=b
            if i%100==0:print('prepared plans',i,flush=True)
    data=json.dumps(catalogue,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    html=Path(__file__).with_name('plans.html').read_text().replace('__FLOORS__',data).replace('.webp','.'+ext)
    (out/'逐层.html').write_text(html)
    print('plates',len(catalogue),'levels',sum(len(rows[2]) for rows in catalogue.values()))

if __name__=='__main__':atlas(*map(Path,sys.argv[1:]))
