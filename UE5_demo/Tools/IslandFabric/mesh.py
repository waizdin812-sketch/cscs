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

    def planks(self,color,x1,x2,y1,y2,z,front,back):
        # Position in the room determines the stagger. UV0 records distance from
        # the path between the two openings, even on mirrored floor plans.
        q=[(x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z)]
        self.face(33,color,q,[(x1-front,y1),(x2-front,y1),(x2-back,y2),(x1-back,y2)])

    def start(self,m):
        return len(self.parts[m][0])

    def curve(self,m,start,threshold=.28):
        """Share normals at smooth joints of one continuous formed part only.
        Preserve every crease, attachment and the UV splits of separate parts.
        """
        vertices=self.parts[m][0]
        if len(vertices)==start:return
        points=np.asarray(vertices[start:],dtype=np.float64)
        groups={}
        for i,xyz in enumerate(map(tuple,points[:,:3])):
            groups.setdefault(xyz,[]).append(i)
        # Hard caps keep their own normals. Curved surfaces and treads have
        # no need of extra segments where they already turn smoothly.
        normals=points[:,3:6]
        for members in groups.values():
            if len(members)<2:continue
            v=normals[members]
            total=((v@v.T)>threshold).astype(float)@v
            normals[members]=total/np.maximum(np.linalg.norm(total,axis=1)[:,None],1.e-8)
        vertices[start:]=map(tuple,points)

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
            if len(v)>96:
                # Reuse identical corners in formed sheet, upholstery, power
                # leads and shades. Keep every distinct UV or hard-edge normal.
                _,keep,inv=np.unique(v.view('V44').ravel(),return_index=True,return_inverse=True)
                if len(keep)<len(v):
                    order=np.argsort(keep)
                    rank=np.empty(len(keep),dtype='<i4')
                    rank[order]=np.arange(len(order))
                    v=v[keep[order]]
                    f=rank[inv[f]]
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
