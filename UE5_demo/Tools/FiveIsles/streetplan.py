"""Siting for the remaining street fronts.

A single square is only a drawing frame. Its reserved areas come from the
actual built geometry, traffic sweeps, filled ground and paths used in play.
Internal coordinates and all measured distances are in metres.
"""
import math,sys
from pathlib import Path
from collections import Counter,defaultdict
import cv2
import numpy as np
from scipy.spatial import cKDTree
from floorcheck import records,rooms
from workpaths import rigid
from land import sample_world
from districts import DIST

SCALE=4
RADIUS=148
SIZE=RADIUS*2*SCALE+1
XY=np.arange(SIZE,dtype='f4')/SCALE-RADIUS

class Block:
    def __init__(self,k,surface):
        self.key=k;self.ward=DIST[k]
        self.origin=np.array(self.ward.point,float)
        self.radius=7. if self.ward.coast=='E' else (4.4 if self.ward.coast=='N' else 4.3 if self.ward.coast=='S' else 4.25)
        self.z=sample_world(surface,self.ward.x+XY[None,:],self.ward.y+XY[:,None])-self.origin[2]
        self.z=self.z.astype('f4')
        self.land=np.zeros((SIZE,SIZE),np.uint8)
        self.nearby={}
        self.voids=[]
        self.edged=[]
    def active(self):
        return (np.abs(self.z)<.073)&(self.land==0)
    def pixels(self,world):
        return np.rint((np.asarray(world)[...,:2]-self.origin[:2]+RADIUS)*SCALE).astype('i')
    def draw(self,p,tag):
        q=np.asarray(p)[:,:2]
        uv=self.pixels(q)
        if uv[:,0].min()>SIZE or uv[:,0].max()<0 or uv[:,1].min()>SIZE or uv[:,1].max()<0:return
        cv2.fillConvexPoly(self.land,cv2.convexHull(uv),tag)
    def drive(self,path,r):
        cv2.polylines(self.land,[self.pixels(path)],False,7,int(round(r*2*SCALE)))
    def point(self,xy,tag,r):
        cv2.circle(self.land,self.pixels(xy),round(r*SCALE),tag,-1)
    def image(self):
        tile=np.full((SIZE,SIZE,3),(134,181,155),'u1')
        tile[self.z<-.08]=(96,120,90)
        tile[self.z>.08]=(108,141,154)
        tile[self.z< -self.origin[2]+.102]=(158,113,64)
        for tag,c in enumerate(((0,0,0),(85,102,114),(167,188,208),(169,181,177),(103,161,161),
                                (186,211,217),(108,96,81),(106,107,130),(129,169,217),(208,194,107),
                                (100,112,206),(30,136,237),(45,46,59),(32,185,249),(72,64,40))):
            if tag:tile[self.land==tag]=c
        for d in range(-120,130,20):
            x=(RADIUS+d)*SCALE
            cv2.line(tile,(x,0),(x,SIZE),(117,145,146),1)
            cv2.line(tile,(0,x),(SIZE,x),(117,145,146),1)
            for xx,yy in ((x-16,43),(11,x-3)):
                cv2.putText(tile,str(d),(xx,yy),cv2.FONT_HERSHEY_SIMPLEX,.51,(37,38,36),1,cv2.LINE_AA)
        cv2.putText(tile,f'#{self.key}',(18,37),cv2.FONT_HERSHEY_SIMPLEX,.72,(13,17,34),2,cv2.LINE_AA)
        for addr,p in self.nearby.items():
            x,y=self.pixels(p)
            cv2.circle(tile,(x,y),4,(45,55,238),-1)
            for t,c in ((3,(30,28,20)),(1,(246,244,236))):
                cv2.putText(tile,str(addr),(x-17,y-7),cv2.FONT_HERSHEY_SIMPLEX,.51,c,t,cv2.LINE_AA)
        return tile
    def store(self,location):
        np.savez_compressed(location/(str(self.key)+'.npz'),z=self.z,land=self.land)
    @classmethod
    def open(cls,location,k):
        item=cls.__new__(cls)
        item.key=k;item.ward=DIST[k];item.origin=np.array(item.ward.point,float)
        item.radius={'N':4.4,'E':7.,'S':4.3,'W':4.25}[item.ward.coast]
        with np.load(Path(location)/(str(k)+'.npz')) as data:item.land=data['land'];item.z=data['z']
        item.nearby={};item.voids=[];item.edged=[]
        return item

def survey(source,paths,out,proof):
    out.mkdir(exist_ok=True,parents=True);proof.mkdir(exist_ok=True,parents=True)
    with np.load(source/'fields.npz') as data:surface=data['top']
    blocks=[Block(k,surface) for k in range(15,65)]
    tree=cKDTree([x.origin[:2] for x in blocks])
    def at(centre,span=0.):
        return [blocks[j] for j in tree.query_ball_point(np.array(centre)[:2],210.+span)]
    paint=defaultdict(list)
    for book,row in records(paths,'Plots'):
        shape=np.array(row[1:],float).reshape(-1,2)
        c=shape.mean(0)
        for zone in at(c,np.linalg.norm(shape-c,axis=1).max()):
            paint[zone].append((int(row[0]),shape))
    for zone,items in paint.items():
        for tag,shape in sorted(items,key=lambda t:-t[0]):
            zone.draw(shape,{0:1,1:2,2:3,4:4,255:5}[tag])
    for folder in paths:
        if not any(folder.glob('Blocks_*.tsv')):continue
        for kind,vertices,ix in rigid(folder):
            if kind!=10:continue
            lo=vertices.min(0);hi=vertices.max(0)
            if np.linalg.norm(hi[:2]-lo[:2])>143 or hi[2]-lo[2]<.087:continue
            for zone in at((lo+hi)*.5,np.linalg.norm(hi[:2]-lo[:2])*.5):
                if hi[2]<zone.origin[2]+.104 or lo[2]>zone.origin[2]+4.6:continue
                zone.draw(vertices,6)
    routes=defaultdict(list)
    for book,row in records(paths,'Blocks'):
        if row[0]=='drive':routes[int(row[1])].append(list(map(float,row[2:4])))
        if row[0]!='site':continue
        code=int(row[1]);place=np.asarray(row[5:8],float)
        for zone in at(place):
            if np.max(abs(place[:2]-zone.origin[:2]))>RADIUS:continue
            if row[3] in ('guest','shifts','desk','clockwork','activity'):continue
            if row[3] in ('park','vehicle'):zone.point(place,8,3.4)
            elif row[3]=='cellar':zone.point(place,10,17.1)
            else:zone.point(place,9,2.)
            zone.nearby[code]=place
    for path in routes.values():
        for zone in blocks:zone.drive(path,2.021)
    for r in (source/'Isles/Roads.tsv').read_text().splitlines():
        name,x,y=r.split('\t')[:3]
        p=float(x),float(y)
        for zone in at(p):zone.point(p,7,zone.radius+3.2)
    for zone in blocks:
        for axis in (0,1):
            c=zone.origin[:2].copy()
            b=zone.radius+3.137
            zone.draw([c+np.asarray(([i,j] if axis==0 else [j,i])) for i in (-120.,120.) for j in (-b,b)],7)
        zone.store(out)
        tile=zone.image()
        cv2.imwrite(str(out/f'w{zone.key}.png'),tile)
        free=zone.active()
        dev=int(free.sum()/SCALE**2)
        print('block',zone.key,len(zone.nearby),'clear',dev)
    for i,start in enumerate(range(15,65,6)):
        board=np.full((804,1206,3),(51,45,34),np.uint8)
        for j in range(6):
            k=start+j
            if k>64:break
            small=cv2.resize(cv2.imread(str(out/f'w{k}.png')),(400,400),interpolation=cv2.INTER_AREA)
            x=(j%3)*402;y=(j//3)*402
            board[y:y+400,x:x+400]=small
        cv2.imwrite(str(proof/f'blocks{i}.png'),board)
if __name__=='__main__':
    survey(Path(sys.argv[1]),list(map(Path,sys.argv[4:])),Path(sys.argv[2]),Path(sys.argv[3]))
