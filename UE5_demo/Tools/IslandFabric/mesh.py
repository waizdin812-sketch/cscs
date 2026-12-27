"""Reusable local metre-space modules. X right, Y inward, Z up."""
from collections import defaultdict
from math import cos,sin,pi
import numpy as np

class Mesh:
    def __init__(self):
        self.parts=defaultdict(lambda:([],[]))

    def face(self,material,color,points,uv=None,normal=None):
        p=np.asarray(points,dtype=float)
        n=np.cross(p[1]-p[0],p[2]-p[0])
        length=np.linalg.norm(n)
        if length<1e-8:raise ValueError(('collapsed',points))
        n/=length
        if uv is None:
            axes=[[1,2],[0,2],[0,1]][np.argmax(abs(n))]
            if material in (4,6) and np.ptp(p[:,axes[1]])>np.ptp(p[:,axes[0]]):
                axes=axes[::-1]
            uv=p[:,axes]
        if normal is not None and np.dot(n,normal)<0:
            p=p[::-1];uv=uv[::-1];n=-n
        v,f=self.parts[material]
        base=len(v)
        rgb=np.broadcast_to(color,(3,))
        v.extend((x,z,y,n[0],n[2],n[1],*rgb,u,w) for (x,y,z),(u,w) in zip(p,uv))
        # UE winding after conversion back to the right/up axes.
        for j in range(1,len(p)-1):
            f.append((base,base+j+1,base+j))

    def box(self,m,c,center,size,axes=None,omit=()):
        # Each plank has a single longitudinal grain axis. End grain on its caps.
        xyz=np.eye(3) if axes is None else np.asarray(axes)
        xyz=xyz*np.asarray(size)[:,None]*.5
        for i in range(3):
            a,b=(i+1)%3,(i+2)%3
            if size[a]<size[b]:a,b=b,a
            for side in (-1,1):
                if side*(i+1) in omit:continue
                o=center+side*xyz[i]
                ring=[(-1,-1),(1,-1),(1,1),(-1,1)]
                self.face(m,c,[o+s*xyz[a]+t*xyz[b] for s,t in ring],
                          [(s*size[a]/2+center[a],t*size[b]/2+center[b]) for s,t in ring]
                          if m in (4,6) else None,side*xyz[i])

    def beam(self,m,c,p,q,w,d,side=(0,1,0)):
        p=np.asarray(p);q=np.asarray(q)
        axis=q-p
        length=np.linalg.norm(axis);axis=axis/length
        b=np.cross(axis,side);b/=np.linalg.norm(b)
        self.box(m,c,(p+q)/2,(length,w,d),[axis,np.cross(b,axis),b])

    def rail(self,m,c,path,section,up=(0,0,1)):
        # Sweep a folded section along a curve. Cross section uses right, then up.
        path=np.array(path)
        t=np.gradient(path,axis=0)
        right=np.cross(t,up);right/=np.linalg.norm(right,axis=1)[:,None]
        rows=path[:,None,:]+right[:,None,:]*np.asarray(section)[None,:,0,None]+np.array(up)*np.asarray(section)[None,:,1,None]
        for a,b in zip(rows,rows[1:]):
            for j in range(len(section)-1):self.face(m,c,[a[j],b[j],b[j+1],a[j+1]])

    def arrays(self):
        for material,(verts,indices) in self.parts.items():
            v=np.array(verts,'<f4');f=np.array(indices,'<i4')
            assert np.isfinite(v).all() and f.max()<len(v)
            yield material,v,f

def transform(pos,angle=0,scale=(1,1,1)):
    x,y,z=pos
    a,b,c=scale
    u=cos(angle);v=sin(angle)
    return np.array([u*a,0,-v*b,x,0,c,0,z,v*a,0,u*b,y,1,1,1,1],'<f4')

def axes(r):
    return r[6:18].reshape(3,4)[[0,2,1]][:,[0,2,1,3]]

def place(r,local):
    a=axes(r)
    return np.asarray(local)@a[:,:3].T+a[:,3]
