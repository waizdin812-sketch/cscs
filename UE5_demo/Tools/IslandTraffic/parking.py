"""Off-street stopping positions and the last leg between a car and a door.

Bay centres live on the shoulder, never at a node of the travel graph. The
same 2-D basis also drives the driveway, curb cut and markings in the mesh.
"""
from dataclasses import dataclass
from functools import lru_cache
from collections import Counter
import math,heapq
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter1d
from roadway import field,read,unit,perp,table
from sites import height
import cv2

@dataclass(eq=False)
class Bay:
    node:int
    group:int
    edge:np.ndarray
    face:np.ndarray
    point:np.ndarray
    span:float
    tangent:np.ndarray
    slope:np.ndarray
    sight:float
    kind:int
    id:int=-1
    def cabin(self):
        return self.point[:2]-perp(self.face)*1.54+self.face*.28
    def kerb(self):return self.edge+self.face*.59

def clearance(road,pts):
    pts=np.asarray(pts)
    return (read(road.open,pts)&~read(road.reserve,pts).astype(bool))&(read(road.sight,pts)>1.41)

def kerbs(net):
    """Find uninterrupted sections. Reject skew lay-bys on abrupt bends."""
    road=net.road
    ready=(net.degrees==2)&(net.cut>2.71)&(net.cut<9.1)
    ids=np.flatnonzero(ready)
    joints=net.joints.query(net.xy[ids])[0]
    ids=ids[joints>10.]
    points=[]
    for i in ids:
        ok=net.stretch(i,8)
        if ok is None:continue
        v,s=ok
        for sign in [-1.,1.]:points.append((i,*v,*perp(v)*sign))
    if not len(points):raise RuntimeError("no usable shoulders")
    rows=np.asarray(points)
    idx=rows[:,0].astype(int)
    t=rows[:,1:3]
    normal=rows[:,3:5]
    xy=net.xy[idx]
    # Do not infer verge width from lane colour or a nominal road class.
    # Sample the actual edge on three parallel transverse sections.
    at=[]
    for k in (-1.94,0.,1.94):
        v=np.arange(1.875,11.56,.25)
        p=xy[:,None,:]+t[:,None,:]*k+normal[:,None,:]*v[None,:,None]
        h=read(road.tarmac,p.reshape(-1,2)).reshape(len(xy),-1)
        at.append(np.where(h.all(1),20.,v[(~h).argmax(1)]-.125))
    spans=np.stack(at,axis=1)
    span=spans.mean(1)
    edges=xy+normal*span[:,None]
    centers=edges+3.44*normal
    raw=height(road.raw,centers)
    safe=(np.ptp(spans,axis=1)<1.28)&(span>=2.56)&(span<9.05)&(raw>1.48)
    # Keep level enough to open a side door and to see approaching traffic.
    safe&=(abs(net.alt[idx]-raw)<.564)&clearance(road,centers)
    safe&=(read(road.distance,centers)>2.2)&(read(road.sight,centers)>2.62)
    safe&=(read(road.struct,edges)!=1)&(read(road.front,edges)==0)&(read(road.struct,xy)<4)
    # Keep clear of the motor pool, gates and the legacy single-player car.
    # The shop roofs, floodplain and porches are in the metre grid.
    if len(road.furniture)>0:safe&=cKDTree(road.furniture).query(centers)[0]>3.59
    Z=height(road.raw,edges)
    safe&=(abs(Z-net.alt[idx])<.319)
    tangent=(height(road.raw,centers+t*1.75)-height(road.raw,centers-t*1.75))/3.5
    pitch=(height(road.raw,centers+normal*3)-height(road.raw,centers-normal*3))/6
    slope=pitch[:,None]*normal+tangent[:,None]*t
    safe&=(abs(tangent)<.056)&(abs(pitch)<.067)
    fit=np.zeros(len(safe))
    for s in (-1.755,0.,1.755):
        for d in (-3.1,-1.55,.0,1.55,3.1):
            offset=normal*d+t*s
            p=centers+offset
            h=height(road.raw,p)
            fit=np.maximum(fit,abs(h-raw-(slope*offset).sum(1)))
            safe&=clearance(road,p)
            if d>-.5:safe&=~read(road.tarmac,p)
    safe&=fit<.143
    # A single apron unit may be shared along a straight block. Keep
    # corners separate when the tangent or normal has changed.
    choices=[]
    for i in np.flatnonzero(safe):
        k=idx[i]
        choices.append(Bay(int(k),int(net.group[k]),edges[i],normal[i],
                np.r_[centers[i],raw[i]],float(span[i]),t[i],slope[i],float(fit[i]),int(read(road.struct,xy[i]))))
    print('curb sites',len(points),'suitable',len(choices))
    return choices

def corners(bay):
    n=bay.face
    t=perp(n)
    return np.asarray([bay.point[:2]+n*x+t*y for x,y in [(-3.35,-1.725),(-3.35,1.725),(3.35,1.725),(3.35,-1.725)]])

class LotBook:
    def __init__(self,net):
        self.net=net;self.road=net.road
        options=kerbs(net)
        self.held=[]
        self.busy=set()
        self.bays=[]
        self.unused=set()
        self.taken=set()
        self.pedestrian={}
        self.rejections=Counter()
        # A 3.45 m opening leaves a usable zone between mirrors even with two vans.
        # Prefer the plane which fits the local crossfall, and pack adjacent
        # stalls at multiples of the local road tangent.
        pts=np.array([b.point[:2] for b in options])
        tree=cKDTree(pts)
        locked=set()
        for j in sorted(range(len(options)),key=lambda k:round(options[k].sight,2)):
            if j in locked:continue
            b=options[j]
            b.id=len(self.bays)
            self.bays.append(b)
            same=tree.query_ball_point(pts[j],7.76)
            offsets=pts[same]-pts[j]
            along=np.abs(offsets@b.face)
            across=np.abs(offsets@perp(b.face))
            locked.update(same[k] for k in np.flatnonzero((along<6.97)&(across<3.70)))
            for k in same:
                if k in locked:continue
                if abs(b.face@options[k].face)<.995 and cv2.intersectConvexConvex(
                    corners(b).astype('f'),corners(options[k]).astype('f'))[0]>.003:locked.add(k)
        self.xy=np.asarray([b.point[:2] for b in self.bays])
        self.tree=cKDTree(self.xy)
        self.groups=np.asarray([b.group for b in self.bays])
        self.obstacles=self.road.open.copy()
        # Routes may pass through a vacant stall or skirt an occupied one.
        # Reserve the vehicle body here even before an occupancy assignment.
        self.carved=self.obstacles.copy()
        for b in self.bays:
            n=b.face
            t=perp(n)
            v=np.array([b.point[:2]+n*x+t*y for x,y in [(-2.55,-1.04),(-2.55,1.04),(2.55,1.04),(2.55,-1.04)]])
            cv2.fillConvexPoly(self.carved.view('u1'),np.int32(v+1024.),0)
        print('separate bays',len(self.bays),'groups',Counter(self.groups).most_common(16))
    @lru_cache(None)
    def nearby(self,door):
        p=self.road.positions[door]
        rad=155 if door<=243 else 92 if door<=2379 else 74
        ids=np.asarray(self.tree.query_ball_point(p[:2],rad),int)
        if not len(ids):return ()
        z=np.asarray([self.bays[i].point[2] for i in ids])
        xy=self.xy[ids]-p[:2]
        dist=np.linalg.norm(xy,axis=1)
        mask=(abs(p[2]-z)<1.62+dist*.146)
        score=dist+abs(z-p[2])*5
        normal=np.asarray([b.face for b in (self.bays[i] for i in ids)])
        # Prefer a stall on the same side as the entrance; penalty is the
        # time to check two streams of moving traffic and cross the street.
        score[np.sum(xy*normal,axis=1)>0]+=12
        return tuple(int(i) for i in ids[mask][np.argsort(score[mask])])
    def walk(self,bay,door):
        key=(bay.id,door)
        if key not in self.pedestrian:
            route=footpath(self,bay,door)
            self.pedestrian[key]=route
            if route is None:self.rejections['pedestrian']+=1
        return self.pedestrian[key]
    def available(self,door,group=None):
        return [self.bays[i] for i in self.nearby(door) if i not in self.taken and
                (group is None or group==self.groups[i])]

def simplify(xy,z,tol):
    """Keep kerb cuts, changes of slope and real turns in a walking polyline."""
    pts=np.c_[xy,z*2.4]
    keep={0,len(xy)-1}
    stack=[(0,len(pts)-1)]
    while stack:
        i,j=stack.pop()
        if j<=i+1:continue
        vec=pts[j]-pts[i]
        off=pts[i+1:j]-pts[i]
        deviation=np.linalg.norm(off-np.clip(off@vec/(vec@vec+1e-8),0.,1.)[:,None]*vec,axis=1)
        k=deviation.argmax()
        if deviation[k]>tol:
            k+=i+1
            keep.add(k)
            stack.extend([(i,k),(k,j)])
    return sorted(keep)

def footpath(book,bay,door):
    road=book.road
    src=bay.cabin()
    dest=road.positions[door]
    start=np.int32(src+1024)
    end=np.int32(dest[:2]+1024)
    ll=np.maximum(np.minimum(start,end)-19,0)
    ur=np.minimum(np.maximum(start,end)+20,4096)
    box=np.s_[ll[1]:ur[1],ll[0]:ur[0]]
    heights=road.z[box]
    clear=book.carved[box].copy()
    # One pixel cannot encode both the door and the car in the same cell.
    # Leave by the driver's side and enter the grid beyond the rear corner.
    x,y=start-ll
    f=bay.face
    u=perp(f)
    yy,xx=np.mgrid[-4:5,-4:5]
    xs=x+xx;ys=y+yy
    d=np.stack([xs+ll[0]-1023.5,ys+ll[1]-1023.5],axis=-1)-bay.point[:2]
    lane=((d@u)<-1.36)&(d@u>-2.32)
    clear[ys[lane],xs[lane]]=book.obstacles[box][ys[lane],xs[lane]]
    if not clear[y,x]:
        good=lane&clear[ys,xs]
        if not good.any():return
        j=np.argmin(np.where(good,np.linalg.norm(d-(src-bay.point[:2]),axis=-1),1e3))
        x=int(xs.flat[j]);y=int(ys.flat[j])
        if np.linalg.norm(d.reshape(-1,2)[j]-(src-bay.point[:2]))>1.56:return
    gx,gy=end-ll
    # Sills of real buildings are allowed to occupy a non-navigable pixel.
    # End the walk at the nearest exterior cell, without punching a wall.
    eq=(np.stack([gx+xx,gy+yy],axis=-1)+ll-1023.5)
    gap=np.linalg.norm(eq-dest[:2],axis=-1)
    dz=abs(heights[gy+yy,gx+xx]-dest[2])
    ok=clear[gy+yy,gx+xx]&(gap<3.22)&(dz<1.041)
    if not ok.any():return
    k=np.argmin(np.where(ok,gap+1.73*dz+.066*np.linalg.norm(eq-src,axis=-1),1e3))
    gx=int(gx+xx.flat[k]);gy=int(gy+yy.flat[k])
    # Use sparse Dijkstra only when the direct approach would clip a
    # building or leave the player's walkable terrain.
    direct=np.linspace([x,y],[gx,gy],int(math.hypot(gx-x,gy-y)*2.1)+3)
    ax,ay=np.rint(direct).astype(int).T
    if clear[ay,ax].all() and np.max(abs(np.diff(heights[ay,ax])))<.27 and road.tarmac[box][ay,ax].mean()<.29:
        xy=direct+ll-1023.5
    else:
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import dijkstra
        width=clear.shape[1]
        index=np.arange(clear.size).reshape(clear.shape)
        def pair(a,b,diagonal=False):
            dz=abs(heights[a]-heights[b])
            good=clear[a]&clear[b]&(dz<(.405 if diagonal else .29))
            if diagonal:
                good&=clear[a[0],b[1]]&clear[b[0],a[1]]
            w=(1.41421356 if diagonal else 1.)*(cost[a][good]+cost[b][good]+dz[good]*2.1)
            return index[a][good],index[b][good],w
        cost=.5+road.tarmac[box]*.639+.218*(road.sight[box]<1.24)
        cut=np.s_[:-1,:-1];opp=np.s_[1:,1:]
        groups=[pair(np.s_[:,:-1],np.s_[:,1:]),pair(np.s_[:-1,:],np.s_[1:,:]),
                pair(cut,opp,True),pair(np.s_[:-1,1:],np.s_[1:,:-1],True)]
        a,b,weights=map(np.concatenate,zip(*groups))
        graph=csr_matrix((weights,(a,b)),shape=(clear.size,clear.size))
        _,prev=dijkstra(graph,indices=int(x+y*width),directed=False,return_predecessors=True)
        j=gx+gy*width
        seq=[]
        while j>=0:
            seq.append([j%width,j//width])
            j=prev[j]
        if seq[-1]!=[x,y]:return
        xy=np.asarray(seq[::-1])+ll-1023.5
    xy=np.vstack([src,xy])
    xy=xy[np.r_[True,np.linalg.norm(np.diff(xy,axis=0),axis=1)>.064]]
    if len(xy)<2:return
    z=field(road.z,xy)
    if abs(z[-1]-dest[2])>.974 or abs(z[0]-bay.point[2])>.196:return
    if np.max(abs(np.diff(z)))>.55:return
    keep=simplify(xy,z,.237)
    path=np.c_[xy,z][keep]
    if np.linalg.norm(np.diff(path[:,:2],axis=0),axis=1).sum()>188:return
    return path
