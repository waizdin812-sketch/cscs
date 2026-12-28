"""Add a sleeping corner to compatible, previously unfurnished rooms of 8132.
All geometry comes from the project's own fitted furniture library. Derive the
clearance of each site from the installed, transformed triangles, never a shell
name. Discard a room if a bed or a walking capsule would not fit.
"""
from pathlib import Path
import math,struct,sys,csv,zlib
from collections import Counter,defaultdict
import cv2
import numpy as np
from scipy.spatial import cKDTree
from room_clearance import Atlas
from mesh import transform
import fittings as kit
import ergonomics as office
from floorplans import floors
from pack import Pack

WIDTH=1.427
class Patch:
    def __init__(self):
        self.mesh=[]
        self.pages=defaultdict(list)
        self.models={}
    def model(self,name,room):
        self.models[name]=[]
        for layer,g in [(18,room.fixed),(17,room.close)]:
            for m,v,f in g.arrays():
                i=len(self.mesh)
                if m==39: # Native LCD takes over when the customer is playing.
                    m=26
                    v[:,6:9]=np.array([.039,.102,.147])
                elif m==42:m=4
                elif m>31:m=20
                self.mesh.append((v,f))
                self.models[name].append((i,layer,m))
    def put(self,name,at,a,tone=1.):
        v=transform(at,a)
        x,y,z=np.rint(at/[12,12,3.8]).astype(int)
        for i,k,m in self.models[name]:
            row=struct.pack('<ii20f',i,m,1 if k==18 else -1,tone,tone,tone,*v)
            self.pages[k,x*12,y*12,z].append(row)
    def save(self,file,data):
        blob=bytearray(struct.pack('<3iI',13809,len(self.mesh),len(self.pages),zlib.crc32((data/'Lanwan/Interior.bin').read_bytes())))
        for v,f in self.mesh:
            assert len(v)>2 and f.size%3==0 and f.max()<len(v)
            blob+=struct.pack('<2i',len(v),f.size)
            blob+=v.astype('<f4').tobytes()+f.astype('<i4').tobytes()
        for (k,x,y,z),batch in sorted(self.pages.items()):
            blob+=struct.pack('<4i',k,x,y,len(batch))+b''.join(batch)
        print('assets',len(self.mesh),'pages',len(self.pages),'bytes',len(blob))
        file.write_bytes(blob)

def design(i):
    r=kit.Room()
    kit.bed(r,WIDTH,[kit.Sea,kit.Teal,kit.Clay,kit.Felt][i])
    # A freestanding headboard keeps the bed out of the central line of sight.
    a=r.fixed
    a.box(4,kit.Oak,(0,1.167,.772),(WIDTH+.155,.078,1.544))
    for z in (.118,1.476):
        a.box(6,kit.Ash,(0,1.167,z),(WIDTH+.188,.10,.054))
    for x in [-.67,-.39,-.13,.13,.39,.67]:
        r.close.box(6,kit.Ash,(x,1.209,.793),(.022,.016,1.296))
    return r

def gaming():
    r=kit.Room()
    # UE resident X reflected. The right hand should rest on the mouse.
    user=r.at(flip=-1)
    office.computer(user,office.worktop(r),19)
    office.task_seat(user.at(-.012,-.663).post('mouse'),office.Denim,True)
    return r
def patch_metrics(atlas,idx,width):
    scale=12
    plane,block=atlas.scan(idx,width,scale)
    # Conservatively include the mesh silhouette, every rail, the desk and
    # the walking radius. A negative-scale mirror is handled by world().
    clear=plane*(1-block)
    clearance=cv2.distanceTransform(clear,cv2.DIST_L2,5)/scale
    height=clear.shape[0]
    integral=cv2.integral(1-clear)
    def pt(v):return np.rint((np.array(v)[...,0:2]+width)*scale).astype(int)
    def ok(x,y,hx,hy):
        x0,y0=pt([x-hx,y-hy])
        x1,y1=pt([x+hx,y+hy])+1
        if min(x0,y0)<1 or max(x1,y1)>=height:return False
        return not (integral[y1,x1]+integral[y0,x0]-integral[y0,x1]-integral[y1,x0])
    def canwalk(line):
        pixels=pt(line)
        for p,q in zip(pixels,pixels[1:]):
            pix=np.rint(np.linspace(p,q,num=int(np.linalg.norm(q-p))+3)).astype(int)
            if pix.min()<1 or pix.max()>=height or clearance[pix[:,1],pix[:,0]].min()<.37:return False
        return True
    return ok,canwalk
def shelter(atlas,ctr,basis):
    # A number of old market and plaza waypoints were tagged residential.
    # Require a roof over the entire bed to avoid putting people on terraces.
    mask=np.zeros((53,53),np.uint8)
    for i,m,k,v,faces in atlas.visit((ctr+[0.,0.,3.25],basis),3.):
        v[:,2]+=3.25
        if v[:,2].max()<2.24 or v[:,2].min()>4.29:continue
        q=v[faces];z=q[:,:,2]
        flat=q[(z.min(1)>=2.24)&(z.max(1)<4.29)&(np.ptp(z,axis=1)<.28)]
        for tri in np.rint(flat[:,:,:2]*12+26).astype(np.int32):
            cv2.fillConvexPoly(mask,tri,1)
    return mask[17:36,13:41].mean()>=.98

def choose(atlas,j,other,traffic):
    c,r=atlas.world(j)
    if not np.isfinite(r).all():return
    space,walk=patch_metrics(atlas,j,8)
    adjacent=traffic.query_ball_point(c,9.)
    anchors=traffic.data[adjacent]
    nearby=[e for e in other if abs(e[0][2]-c[2])<2.24 and abs(e[0][0]-c[0])<14 and abs(e[0][1]-c[1])<14]
    loc=lambda p:c+r[:,:2]@p
    Y=np.linalg.norm(atlas.rooms[j,:2]-atlas.rooms[j,3:5])*.005
    if Y>5.25:return
    for x in [5.02,4.58,4.19,5.37,3.86]:
        for sx in ([1,-1] if j%2 else [-1,1]):
            for sy in ([1,-1] if j%4<2 else [-1,1]):
                for shift in [-.38,0.,.48,-.88,.9]:
                    px,py=sx*x,sy*shift
                    if not space(px+.071*sx,py,1.226,.86):continue
                    site=loc([px,py])
                    if any(np.linalg.norm(site-q)<3.08 for q,_,_ in nearby):continue
                    def busy(points):
                        return np.any((np.abs((points-site)@r)<[1.59,1.112,1.96]).all(axis=1))
                    if busy(anchors) or any(busy(h) for _,_,h in nearby):continue
                    tip=[px-.36*sx,py+sy*(WIDTH*.5+.325)]
                    for turn in [2.21,2.414,2.645,1.985,1.774]:
                        path=[[0,sy*Y],[.276*sx,sy*turn],[sx*(x-.71),sy*turn],tip]
                        if np.linalg.norm(np.subtract(path[-1],path[-2]))<.38:path.pop(-2)
                        # Verify the standing turn as well as the capsule route.
                        if not space(*tip,.315,.229) or not walk(path):continue
                        walkline=np.array([loc(p) for p in path])
                        points=np.concatenate([np.linspace(a,b,42) for a,b in zip(walkline,walkline[1:])])
                        if any(np.any((np.abs((points-q)@o)<[1.59,1.112,1.96]).all(axis=1)) for q,o,_ in nearby):continue
                        if not shelter(atlas,site,r):break
                        other.append((site,r,points))
                        return site,sx*r[:,0],sy*r[:,1],walkline
def build(data,stage,log):
    p=Patch()
    for i in range(4):p.model(i,design(i))
    target=Atlas(data)
    homes=np.flatnonzero(target.rooms[:,7]==0)
    done=[]
    hit=[]
    traffic=cKDTree(target.rooms[:,:6].reshape(-1,3)/100.)
    log.mkdir(exist_ok=False,parents=True)
    stage.mkdir(parents=True,exist_ok=True)
    rooms=Pack(data,stage)
    missing=[]
    with (log/'homes.tsv').open('w') as register:
        for i,j in enumerate(homes):
            row=target.rooms[j]
            door=int(row[6])
            name=rooms.names[door-1]
            public=any(k in name for k in ('商场','中庭','商廊','升降站','设计中心','空置旧宅'))
            live=any(k in name for k in ('公寓','公馆','旅舍','小筑','酒店','山庄','排屋','望海阁','旧楼'))
            if not live and row[2]*.01-rooms.doors[door-1][2]<2.35:public=True
            selected=choose(target,j,hit,traffic) if not public else None
            if selected is None:
                missing.append(j)
                continue
            centre,along,front,path=selected
            p.put(j%4,centre,math.atan2(-along[0],along[1]),1.-j%3*.032)
            side=int(np.cross(front,along)[2]<0)
            yaw=math.degrees(math.atan2(front[1],front[0]))
            poses=[row[:3],*[q*100.+np.array([0,0,.65]) for q in path]]
            done.append(struct.pack('<5if',door,j,0,side,len(path),yaw)+np.asarray(poses,'<f4').tobytes())
            print(j,door,side,*centre.round(4),file=register,sep='\t')
            if i%200==0:print('survey',i,len(done),len(missing))
    (log/'unplaced.txt').write_text(' '.join(map(str,missing)))
    print('beds',len(done),'of',len(homes),'missed',len(missing),missing[:12])
    (stage/'ClassicBeds.bin').write_bytes(struct.pack('<ii',13803,len(done))+b''.join(done))
    # Locate clear stretches of actual shop floor. A former lobby, a counter
    # and the far side of a closed facade must never be confused by a door id.
    businesses=[]
    counter=Counter()
    unit=gaming()
    p.model('cafe',unit)
    for f in floors(rooms):
        if f.level!=1:continue
        entry=f.door
        name=rooms.names[entry-1]
        cafe='网吧' in name
        meal=f.programme=='food' and f.block=='core'
        if not (cafe or meal):continue
        w=int(max(f.d,f.w))+1
        t=f.affine(0,0)[:12].reshape(3,4)[[0,2,1]][:,[0,2,1,3]]
        basis,tile=t[:,:3].astype(float),t[:,3].astype(float)
        ok,walk=patch_metrics(target,(tile,basis),w)
        world=lambda a:tile+basis@np.array(a)
        def add(point,face,panel):
            rot=math.degrees(math.atan2(face[1],face[0]))
            businesses.append(struct.pack('<ii13f',entry,int(cafe),*(rooms.doors[entry-1]*100.),*(point*100.),rot,*panel))
            counter[entry]+=1
        if cafe:
            for sign in (-1,1):
                for s in [-7.16,-4.97,-2.78,-.59,1.6,3.79,5.98,8.17]:
                    x=sign*(f.w-1.403)
                    if not ok(x-.32*sign,s,1.162,.848):continue
                    loc=world([x,s,.01])
                    forward=sign*basis[:,0]
                    angle=math.atan2(-forward[0],forward[1])
                    p.put('cafe',loc,angle)
                    right=np.cross([0,0,1.],forward)
                    # Mirror of the original booth's +X in the chair's local frame.
                    chair=loc-.663*forward-.012*right
                    lcd=loc+.134*forward-.023*right+np.array([0.,0.,1.12])
                    add(chair,forward,[*(lcd*100),math.degrees(angle)+90.,58.1,32.7])
            print(name,counter[entry],'computers')
        else:
            for x,y in [(-4.74,-2.49),(4.74,-2.49),(-4.72,-3.57),(4.72,-3.57),(-4.12,-1.96),(4.12,-1.96)]:
                if ok(x,y,.706,.555) and walk([[x,-5.17],[x,y]]):
                    add(world([x,y,.015]),basis[:,1],[0.]*6);break
    (stage/'ClassicShops.bin').write_bytes(struct.pack('<ii',13808,len(businesses))+b''.join(businesses))
    print('businesses',len(businesses),counter)
    from studios import furnish,write_studios
    tables=furnish(p,rooms,target,hit,patch_metrics,shelter)
    p.save(stage/'ClassicFurniture.bin',data)
    write_studios(stage,tables)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
