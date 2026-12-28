"""Read the island's three road representations, in metres.

There are elevated bridge decks and a separate height field in Pine Ridge.
The scalar routing cost alone does not identify these carriageways.
"""
from pathlib import Path
from collections import defaultdict
import csv,math,sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
import cv2
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'IslandFabric'))
from inventory import entries,load
from mesh import place
cv2.setNumThreads(1)

def table(root,name):
    with (root/(name+'.tsv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def read(grid,xy):
    points=np.asarray(xy)
    x,y=(points+1024.).astype('i4').clip(0,4095).T
    return grid[y,x]

def field(grid,xy):
    return map_coordinates(grid,(np.asarray(xy)+1023.5).T[::-1],order=1,mode='nearest')

def perp(v):
    v=np.asarray(v)
    return np.stack([-v[...,1],v[...,0]],axis=-1)

def unit(v):
    v=np.asarray(v)
    return v/np.maximum(1e-6,np.linalg.norm(v,axis=-1,keepdims=True))

def paved_surfaces(models,pages):
    for _,_,k,i,m,r in entries(pages):
        if k==5 and m==28:
            vertices=models[i][0]
            if i>=6400:
                sides=[vertices[::2],vertices[1::2]]
            elif len(vertices)%4==0:
                sides=[np.vstack([vertices[::4],vertices[-3]]),np.vstack([vertices[3::4],vertices[-2]])]
            else:continue
            a,b=[place(r,q[:,[0,2,1]]) for q in sides]
            width=np.linalg.norm(a[:,:2]-b[:,:2],axis=1)
            if width.min()<5 or width.max()>15:continue
            for u,v in zip(range(len(a)-1),range(1,len(a))):
                yield (1 if i>=6400 else 2),np.asarray([a[u],b[u],b[v],a[v]])
        elif k==10 and m==8 and i in (1009,1040,1227):
            for box in models[i][0][:96].reshape(-1,24,11):
                lo=box[:,[0,2,1]].min(0)
                hi=box[:,[0,2,1]].max(0)
                length,width=sorted(hi[:2]-lo[:2],reverse=True)
                if length<20 or width<7 or width>15:continue
                yield 3,place(r,np.array([(u,v,hi[2]) for u,v in [
                    (lo[0],lo[1]),(lo[0],hi[1]),(hi[0],hi[1]),(hi[0],lo[1])]]))

def decks(raw,models,pages):
    road=np.zeros((4096,4096),'u1')
    # Sample the actual 2 m grid at the centre of each road cell.
    at=(np.arange(4096,dtype='f')+.5)*.5
    floor=cv2.remap(raw,*np.meshgrid(at,at),interpolation=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    for kind,q in paved_surfaces(models,pages):
        if np.ptp(q[:,2])>7:continue
        xy=np.int32(q[:,:2]+1024)
        if np.any(xy<0) or np.any(xy>4095):continue
        x,y,w,d=cv2.boundingRect(xy)
        if min(w,d)<=0 or max(w,d)>600:continue
        quad=xy-np.array([x,y],'i4')
        polygon=np.zeros((d,w),'u1')
        cv2.fillConvexPoly(polygon,quad,1)
        yy,xx=np.nonzero(polygon)
        xx+=x;yy+=y
        # Use the surface normal of the carriageway, not the ground
        # underneath the bridge or the embankment beneath the pass.
        a,b,c=np.linalg.lstsq(np.c_[q[:,:2],np.ones(len(q))],q[:,2],rcond=None)[0]
        alt=a*(xx-1023.5)+b*(yy-1023.5)+c
        if abs(a)+abs(b)>.53:continue
        road[yy,xx]=kind
        floor[yy,xx]=alt
    return road,floor

def buildings(data,fit):
    for line in (data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines():
        i,name,u,v,w=line.split('\t')[:5]
        yield int(i),name,tuple(map(float,(u,v,w)))
    for r in table(fit,'boroughs'):
        yaw=math.radians(float(r['yaw']))
        x,y,z=(float(r[k]) for k in 'xyz')
        yield int(r['door']),r['name'],(x+5.5*math.cos(yaw),y+5.5*math.sin(yaw),z)
    names=table(fit,'villages')
    for i,row in enumerate(table(fit,'parcels')):
        x,y,z,c,s,u=(float(row[k]) for k in ('x','y','z','c','s','door'))
        local=names[int(row['town'])-1]['地名']
        label=dict(market='集市',shop='店铺',home='住宅',farm='农场')[row['type']]
        yield 10001+i,local+label,(x+u*c+5.29*s,y+u*s-5.29*c,z)

class Roadbed:
    def __init__(self,data,fit,mask,source=None):
        self.data=data
        self.fit=fit
        self.places={k:(name,np.array(p)) for k,name,p in buildings(data,fit)}
        self.grid=np.fromfile(fit/'Route.bin','u1').reshape((4096,4096))
        self.roof=np.fromfile(fit/'Roof.bin','u1').reshape(self.grid.shape)
        if source is None:raw,models,pages=load(data/'Union')
        else:raw,models,pages=source.h,source.models,source.pages
        self.raw=raw
        self.struct,self.z=decks(raw,models,pages)
        self.mask=np.asarray(Image.open(mask).convert('L'))
        self.tarmac=(self.mask>127)|(self.struct>0)|(self.grid==1)
        self.open=(self.grid!=0)&(self.roof==0)&(self.z>1.22)
        self.front=np.zeros(self.grid.shape,'u1')
        self.reserve=np.zeros(self.grid.shape,'u1')
        self.boroughs=table(fit,'boroughs')
        self.villages=table(fit,'parcels')
        def polygon(mask,xy,forward,limits,value=1):
            a,b,w=limits
            pts=[xy+forward*u+perp(forward)*v for u,v in ((a,w),(a,-w),(b,-w),(b,w))]
            cv2.fillConvexPoly(mask,np.int32(np.asarray(pts)+1024.),value)
        # Police streets live in a different package. Preserve their parking
        # bays and response yards, and keep the pavement clear opposite.
        # PoliceDispatch adds these cells to Roof at load time. They are
        # absent from Roof.bin, including the cinema on the south causeway.
        district_cells=np.zeros_like(self.open)
        u,v=np.mgrid[-4:5,-5:6]
        for site in self.boroughs:
            a=math.radians(float(site['yaw']))
            p=np.array([float(site[k]) for k in 'xy'])
            f=np.array([math.cos(a),math.sin(a)])
            polygon(self.front,p,f,(6.35,13.5,6.))
            polygon(self.reserve,p,f,(-5.,22. if int(site['door'])==2311 else 13.5,6.4))
            polygon(self.open.view('u1'),p,f,(-3.8,3.51,5.33),0)
            x,y=np.floor(p+u[...,None]*f+v[...,None]*perp(f)).astype(int).reshape(-1,2).T
            district_cells[y+1024,x+1024]=True
        self.original_roads=self.tarmac.copy()
        self.tarmac|=self.front>0
        self.z[self.front>0]+=.078
        # Reserve gardens, fences and steps, including the livestock yards.
        for site in self.villages:
            p=np.array([float(site[k]) for k in 'xy'])
            f=np.array([float(site[k]) for k in ('s','c')])*[1.,-1.]
            polygon(self.reserve,p,f,(-8.,6.,6.6))
        for door,(name,q) in self.places.items():
            if door<=243:cv2.circle(self.reserve,tuple(np.int32(q[:2]+1024.)),4,1,-1)
        self.foliage=[rows[rows.view('i4')[:,0]<0][:,[9,17]] for k,x,y,rows in pages if len(rows)]
        self.foliage=np.concatenate(self.foliage)
        self.furniture=np.asarray([r[[9,17]] for _,_,k,i,m,r in entries(pages)
              if k in (1,3,10,11,12,14) and m not in (13,24) and (r[9] or r[17])])
        from streetworks import build_crossings
        build_crossings(self)
        # Keep survey stations and bay IDs stable. Trim the runtime deck
        # overlay and reject any wheel path through the protected strip.
        self.deck_obstacles=district_cells & (self.extra!=0)
        self.extra[self.deck_obstacles]=0
        self.cinema_pinch=self.deck_obstacles[2111+1024:2114+1024,900+1024:909+1024].any()
        self.walk=self.open.astype('u1')
        self.sight=edt(self.open).astype('f')
        self.asphalt=edt(self.open&self.tarmac).astype('f')
        self.distance=edt(~self.tarmac).astype('f')
        self.positions={k:pt for k,(name,pt) in self.places.items()}
