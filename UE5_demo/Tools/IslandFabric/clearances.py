"""Metric placement mask for irregular halls. Only the build process needs a grid.
The rendered meshes and collisions use the retained support geometry directly.
"""
import cv2
import numpy as np
from inventory import entries
from mesh import axes
from integral import arcade
from scipy.spatial import cKDTree
from collections import defaultdict

cv2.setNumThreads(1)
def owner_records(p,units,omit):
    nav=cKDTree([f.world((0,0,0)) for f in units])
    nearby=defaultdict(list)
    centres=np.array([f.world((0,0,0)) for f in units])
    decks=np.array([f.pose[13] for f in units])
    for page,slot,k,i,m,r in entries(p.pages):
        if k not in (3,10,11,13,16) or (page,slot) in omit:continue
        if i in arcade and i in p.changed:continue
        v=p.models[i][0]
        if not len(v):continue
        xyz=r[[9,17,13]]
        # Structural panels can span several floors even when their origin is on ground.
        if i not in p.extents:
            p.extents[i]=float(v[:,1].min()),float(v[:,1].max())
        lo,hi=p.extents[i]
        z=xyz[2]
        # Ground-floor towers are built on a much larger shared podium. Its origin
        # can be in the next block. Transform the actual top, including its
        # cutouts, into every intersecting foyer, regardless of the origin.
        if k==10 and -.09<hi<.54 and lo<-.125:
            corners=axes(r)
            bounds=v[:,[0,2,1]]@corners[:,:3].T+corners[:,3]
            a,b=bounds.min(0),bounds.max(0)
            for j in np.flatnonzero((abs(decks-z)<.088)&
                    ((centres[:,:2]>=a[:2]-4)&(centres[:,:2]<=b[:2]+4)).all(axis=1)):
                if units[j].block=='tower' and units[j].level==1:
                    nearby[j].append((k,i,r))
            continue
        ids=np.array(nav.query_ball_point(xyz,38.),int)
        for j in ids[(decks[ids]+3.22>z+lo*r[11]-.03)&(decks[ids]<z+hi*r[11]+.10)]:
            f=units[j]
            if f.block=='core':continue
            if abs(z-decks[j])>12.:continue
            if np.max(np.abs(xyz[:2]-centres[j,:2]))<.15:
                nearby[j].append((k,i,r))
                continue
            local=f.local(xyz)
            if abs(local[0])<f.w+1.4 and abs(local[1])<f.d+1.4:
                nearby[j].append((k,i,r))
    return nearby

class FloorGrid:
    cell=.08
    def __init__(self,p,f,records):
        self.w=int(f.w/self.cell)
        self.h=int(f.d/self.cell)
        self.origin=np.array([self.w,self.h])
        self.slab=np.zeros((self.h*2+1,self.w*2+1),'u1')
        self.busy=np.zeros_like(self.slab)
        mat=axes(f.pose)
        inv=np.linalg.inv(mat[:,:3])
        for k,i,r in records:
            v,indices=p.models[i]
            basis=axes(r)
            M=inv@basis[:,:3]
            # Cull the handful of outer modular walls whose records share ground origins.
            xyz=v[:,[0,2,1]]@M.T+inv@(basis[:,3]-mat[:,3])
            a=np.min(xyz,0);b=np.max(xyz,0)
            if a[2]>3.06 or b[2]<-.083:continue
            if a[0]>f.w or b[0]<-f.w or a[1]>f.d or b[1]<-f.d:continue
            z=xyz[:,2][indices]
            lo=z.min(1);hi=z.max(1)
            floor=(lo>-.096)&(hi<.086)&(hi-lo<.046)
            block=(lo<2.665)&(hi>.16)
            if not floor.any() and not block.any():continue
            xy=np.rint(xyz[:,:2]/self.cell+self.origin).astype('i4')
            for m,mask in ((self.slab,floor),(self.busy,block)):
                if not mask.any():continue
                # Fill the union triangle by triangle. fillPoly uses an even-odd fill for
                # overlapping triangles which would re-open occupied fabric.
                for tri in xy[indices[mask]]:
                    cv2.fillConvexPoly(m,tri,1)
        # Covers absent decks on split-floor atria and balconies, not just walls.
        self.slab=cv2.morphologyEx(self.slab,cv2.MORPH_CLOSE,np.ones((3,3),'u1'))
        self.busy[self.slab==0]=1
        self.busy[[0,-1],:]=1
        self.busy[:,[0,-1]]=1
        self.fixed=self.busy.copy()
        self.reserved=np.zeros_like(self.busy)
        # Through access to hinges, stair landings and centre-line exits is sacrosanct.
        self.reserve(0,0,1.85,f.d)
        if f.block in ('hall','tower','civic'):
            self.reserve(0,.88,3.,4.531)
            self.reserve(0,-3.92,f.w,1.015)
            self.reserve(0,4.733,f.w,.699)
        self.update()
    def rect(self,x,y,dx,dy):
        a,b=np.floor(self.origin+np.array([x-dx,y-dy])/self.cell).astype(int)
        c,d=np.ceil(self.origin+np.array([x+dx,y+dy])/self.cell).astype(int)
        return max(a,0),max(b,0),min(c+1,self.busy.shape[1]),min(d+1,self.busy.shape[0])
    def reserve(self,x,y,dx,dy):
        a,b,c,d=self.rect(x,y,dx,dy)
        self.reserved[b:d,a:c]=1
    def update(self):
        self.cost=cv2.integral(self.busy|self.reserved)
    def choose(self,x,y,dx,dy,sweep=2.56,aisle=.76,room=None):
        # Search the nearest clear centre on the same side of the floor, respecting
        # seating pull-back and keeping a usable path between adjoining rooms.
        size=int(round(sweep/self.cell))
        offsets=np.arange(-size,size+1,2)
        sx,sy=np.meshgrid(offsets,offsets)
        xx=np.rint(x/self.cell)+self.w+sx
        yy=np.rint(y/self.cell)+self.h+sy
        ix=int(np.ceil((dx+.06)/self.cell))
        iy=int(np.ceil((dy+.06)/self.cell))
        valid=(xx>ix)&(yy>iy)&(xx+ix<=self.w*2)&(yy+iy<=self.h*2)
        if x:valid&=(xx-self.w)*x>0
        if room:
            side,back,x0,y0,x1,y1=room
            u=side*(xx-self.w)*self.cell
            v=back*(yy-self.h)*self.cell
            valid&=(u-dx>=x0)&(u+dx<=x1)&(v-dy>=y0)&(v+dy<=y1)
        if not valid.any():return
        cx,cy=xx[valid].astype(int),yy[valid].astype(int)
        q=self.cost
        ok=(q[cy+iy+1,cx+ix+1]-q[cy-iy,cx+ix+1]-q[cy+iy+1,cx-ix]+q[cy-iy,cx-ix])==0
        if not ok.any():return
        X,Y=(cx[ok]-self.w)*self.cell,(cy[ok]-self.h)*self.cell
        j=np.argmin((X-x)**2+(Y-y)**2)
        self.reserve(X[j],Y[j],dx+aisle,dy+aisle)
        self.update()
        return X[j],Y[j]
