"""Rebuild closed six-face boxes in the 0048 stream. Units are centimetres."""
import struct,sys,itertools
from pathlib import Path
import numpy as np
from collections import Counter
stats=Counter()
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(norm(x)[...,None],1e-9)
def bevel(v,f,mat):
    # Candidate faces may share vertex indices. Work from triangle order.
    tri=f.reshape(-1,3)
    if len(tri)<12:return v,f
    ids=np.flatnonzero((tri[:-1,0]==tri[1:,0])&(tri[:-1,1]==tri[1:,2]))
    starts=np.zeros(len(tri),bool);starts[ids]=True
    k=np.flatnonzero(np.logical_and.reduce([starts[j:j+len(tri)-11] for j in range(0,12,2)]))
    if not k.size:return v,f
    idx=k[:,None]+np.arange(0,12,2)
    n=unit(v[tri[idx,0],3:6])
    ok=(norm(n[:,::2]+n[:,1::2])<.002).all(1)&(abs(np.linalg.det(n[:,1::2]))>.999)
    idx=idx[ok]
    if not len(idx):return v,f
    q=np.stack([tri[idx,0],tri[idx,2],tri[idx,1],tri[idx+1,1]],2)
    p=v[q,:3]
    c=p.mean(2)
    o=c.mean(1)
    axes=(c[:,1::2]-c[:,::2])*.5
    h=norm(axes)
    rot=unit(axes)
    local=(p.reshape(-1,24,3)-o[:,None])@rot.transpose(0,2,1)
    # Reject sheared shapes, tiny hardware, coplanar wall partitions.
    good=(np.max(abs(abs(local)-h[:,None]),axis=(1,2))<.12)&(h.min(1)>1.9)&(h.max(1)>15)&(h.max(1)<1100)
    good&=(abs(np.linalg.det(rot))>.9999)&(np.ptp(v[q,6:9],axis=(1,2)).max(1)<.005)
    if not good.any():return v,f
    ids=idx[good,0]
    assert (np.diff(ids)>=12).all()
    o,h,rot,q=[a[good] for a in (o,h,rot,q)]
    col=v[q[:,0,0],6:9]
    radius=np.minimum(h.min(1)*.22,{53:1.9,54:.68,55:.94,56:1.55}[mat])
    stats['boxes']+=len(o)
    keep=np.ones(len(tri),bool)
    keep[ids[:,None]+np.arange(12)]=False
    remap,inv=np.unique(tri[keep],return_inverse=True)
    vv=[v[remap]];ff=[inv.ravel()]
    offset=len(remap)
    def emit(coords,normal,light):
        nonlocal offset
        n=np.array(normal,float)
        pts=np.stack([np.array(sign)*(h-radius[:,None]*np.array(inset)) for sign,inset in coords],axis=1)
        pts=pts@rot+o[:,None]
        d=unit(n@rot)
        count=len(coords)
        face=np.empty((len(o),count,11),'f')
        face[:,:,:3]=pts
        face[:,:,3:6]=d[:,None]
        # Lower edges pick up grime. Broken paint at exposed upper edges.
        wear=.5+.5*np.sin(.17*pts[:,:,0]+.11*pts[:,:,1]+.32*pts[:,:,2])
        face[:,:,6:9]=np.clip(col[:,None]*(.87+.13*(d[:,None,2:3]+1)/2)+light*wear[:,:,None]*(.35+.65*np.maximum(d[:,None,2:3],0)),0,1)
        # Grain follows the longer adjacent edge.
        e1=pts[:,1]-pts[:,0];e2=pts[:,-1]-pts[:,0]
        u=unit(np.where((norm(e1)>norm(e2))[:,None],e1,e2))
        w=np.cross(d,u)
        face[:,:,9:]=pts@np.stack([u,w],axis=2)*.01
        rev=(np.cross(e1,e2)*d).sum(1)>0
        ix=np.tile([0,1,2,0,2,3] if count==4 else [0,1,2],(len(o),1))
        ix[rev]=ix[rev,::-1]
        ff.append((ix+offset+count*np.arange(len(o))[:,None]).ravel())
        offset+=count*len(o)
        vv.append(face.reshape(-1,11))
    signs=(-1,1)
    for i in range(3):
        j,l=(i+1)%3,(i+2)%3
        for s in signs:
            coords=[]
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                t=np.zeros(3);t[i],t[j],t[l]=s,a,b
                coords.append((t,1-np.eye(3)[i]))
            emit(coords,np.eye(3)[i]*s,0)
        for a,b in itertools.product(signs,repeat=2):
            t=np.zeros(3);t[j],t[l]=a,b
            emit([(t+s*np.eye(3)[i],1-np.eye(3)[r]) for s,r in [(-1,j),(1,j),(1,l),(-1,l)]],t,.11)
    for t in itertools.product(signs,repeat=3):
        emit([(t,1-axis) for axis in np.eye(3)],t,.16)
    return np.vstack(vv),np.concatenate(ff)
def convert(src,dst):
    with src.open('rb') as reader,dst.open('wb') as stream:
        while header:=reader.read(12):
            tag,n,m=struct.unpack('<iii',header)
            group,slot=divmod(tag,100)
            v=np.fromfile(reader,'<f4',n*11).reshape(n,11)
            f=np.fromfile(reader,'<i4',m)
            stats['original']+=m//3
            mat={0:56,1:56,2:53,3:53,4:54,7:56,9:55,20:55,52:58 if n>10000 else 57}.get(slot)
            if mat:
                if mat<=56:
                    v,f=bevel(v,f,mat)
                    v[:,9:]/={53:2.4,54:1.8,55:1.25,56:2.4}[mat]
                if mat==58:v[:,9:]=v[:,:2]/310
                # Broad, world-locked variation across neighbouring pieces.
                x,y,z=v[:,:3].T*.01
                tint=.96+.057*np.sin(x*1.7+y*.53+z)*np.cos(y*1.3-x*.6)+.035*np.sin(4*x-2*y+z)
                v[:,6:9]=np.clip(v[:,6:9]*tint[:,None],0,1)
                tag=group*100+mat
                stats[str(mat)]+=len(f)//3
            assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v) and len(f)%3==0
            stream.write(struct.pack('<iii',tag,len(v),len(f)))
            v.astype('<f4').tofile(stream);f.astype('<i4').tofile(stream)
            stats['final']+=len(f)//3
    print(stats)
    assert stats['boxes']>100 and stats['final']==stats['original']+32*stats['boxes']
if __name__=='__main__':convert(*map(Path,sys.argv[1:]))
