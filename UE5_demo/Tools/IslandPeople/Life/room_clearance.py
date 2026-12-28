"""Inspect legacy rooms in the installed collision models, in actual metres."""
from estate import interior, plates
import numpy as np
from scipy.spatial import cKDTree
import cv2
cv2.setNumThreads(1)
class Atlas:
    def __init__(self,data):
        self.scene=list(plates(data/'Union'))
        self.centres=np.array([S[5] for S in self.scene])
        self.halves=np.array([S[6] for S in self.scene])
        self.tree=cKDTree(self.centres[:,:2])
        self.reach=np.hypot(self.halves[:,0],self.halves[:,1]).max()
        self.rooms=interior(data)
    def world(self,j):
        r=self.rooms[j]
        a,b=r[:3].astype(float)/100,r[3:6].astype(float)/100
        a[2]=b[2]=r[2]/100.
        y=b-a
        y/=np.linalg.norm(y)
        x=np.array([y[1],-y[0],0.])
        return (a+b)/2,np.stack([x,y,np.cross(x,y)]).T
    def visit(self,j,w):
        center,basis=self.world(j) if type(j)!=tuple else j
        near=np.array(self.tree.query_ball_point(center[:2],self.reach+2*w))
        dist=np.abs(self.centres[near]-center)-self.halves[near]
        for k in near[(dist[:,0]<=1.44*w)&(dist[:,1]<=1.44*w)&(dist[:,2]<2.75)]:
            i,m,kind,q,f,c,h,a=self.scene[k]
            v=(q@a[:,:3].T+a[:,3]-center)@basis
            yield i,m,kind,v,f
    def scan(self,j,w=8,scale=16,detail=False):
        side=2*scale*w+1
        plane=np.zeros((side,side),np.uint8)
        fill=np.zeros_like(plane)
        palette=np.zeros((side,side,3),np.uint8)
        t=0
        ids=[]
        def pixel(p):return np.round((np.array(p)[...,:2]+w)*scale).astype(np.int32)
        for i,m,kind,v,f in self.visit(j,w):
            lo=v.min(0);hi=v.max(0)
            if hi[2]<-.12 or lo[2]>2.24 or max(lo[:2])>w or min(hi[:2])<-w:continue
            q=v[f]
            # Most triangles on a page belong to another flat or floor.
            if not detail and len(q)>80:
                keep=((q[:,:,2]>=-.118).any(axis=1)&(q[:,:,2]<=2.13).any(axis=1))
                for axis in [0,1]:
                    keep&=(q[:,:,axis]>=-w).any(axis=1)&(q[:,:,axis]<=w).any(axis=1)
                q=q[keep]
                if not len(q):continue
            t+=len(q)
            low=q[:,:,2].min(1);high=q[:,:,2].max(1)
            floors=(low>=-.115)&(high<=.095)
            if detail:ids.append([i,m,kind,*lo.round(2),*hi.round(2),np.sum(floors)])
            for tri in pixel(q[floors]):cv2.fillConvexPoly(plane,tri,255)
            walls=(low<2.13)&(high>.104)
            for tri in pixel(q[walls]):cv2.fillConvexPoly(fill,tri,255)
            if detail:
                color=((86+i*71%130),(90+i*47%134),(90+i*3%144))
                for tri in pixel(q[walls]):cv2.fillConvexPoly(palette,tri,color)
        if detail:
            palette[(plane>0)&(fill==0)]=(75,65,53)
            for y in range(0,side,scale):
                for x in range(0,side,scale):palette[y,x]=(217,215,175)
            r=self.rooms[j]
            for a in (r[:3],r[3:6]):
                xy=pixel((a*.01-self.world(j)[0])@self.world(j)[1])
                cv2.circle(palette,tuple(xy),4,(23,52,255),-1)
            return palette,ids,t
        return (plane>0).astype(np.uint8),(fill>0).astype(np.uint8)
