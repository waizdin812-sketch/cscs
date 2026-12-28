"""Separate leisure wear from the field uniforms without touching the shared
citizen assets. The index of each bone is shared, but the bind poses differ.
Use the original finger weights, transferring positions by joint offsets. The
cap and tiara are part of their respective original mesh, not hair cards.
"""
from pathlib import Path
import sys,struct
import numpy as np
from skeleton import read_skin,pivots,visible

def ungloved(data,level,bones):
    v,j,w,f=read_skin(data,2,level)
    # The ungloved civilian's finger and wrist islands. Drop the metal cuffs.
    keep=(v[:,6]>.939-0.051)&(v[:,6]<.983)&(v[:,7]>.119)&(v[:,7]<.19)&(np.abs(v[:,0])>38.)
    faces=f[keep[f].all(1)]
    ids,inv=np.unique(faces.ravel(),return_inverse=True)
    t=inv.reshape(-1,3).astype('<i4')
    u=v[ids].copy();js=j[ids];wt=w[ids]
    # Some vertices of the original hand reference the forearm, others
    # include four finger joints. Retain all of those influences.
    delta=bones[1]-bones[2]
    adj=np.sum(delta[js]*wt[...,None],axis=1)
    for sign,b in [(-1,8),(1,14)]:
        which=sign*u[:,0]>0
        print('hand',level,sign,which.sum(),'displacement cm',np.round(np.percentile(
            np.linalg.norm(adj[which]-delta[b],axis=1),[0,50,99,100]),3))
        assert which.sum()>36
        # Blend the local forearm change out near the cuff.
        variation=adj[which]-delta[b]
        variation/=np.maximum(1.,np.linalg.norm(variation,axis=1,keepdims=True)/1.25)
        u[which,:3]+=delta[b]+.58*variation
    assert np.isfinite(u).all() and np.allclose(wt.sum(axis=1),1.,atol=1e-3)
    shade=np.clip(.94+.055*u[:,4]+.062*u[:,5],.78,1.)
    col=np.array([.821,.553,.436])
    bgra=np.c_[np.uint8((shade[:,None]*col[::-1])*255),np.full(len(ids),255,'u1')]
    # This section uses the same fabric atlas coordinates as the skin-facing
    # cuffs. Preserve normal/tangent space and triangle order of the donor rig.
    u[:,6:8]=u[:,[0,2]]*.01
    return u,js,wt,bgra,t

def read_suit(data,at):
    n,faces=struct.unpack_from('<2i',data,at);at+=8
    groups=[]
    for dtype,count,stride in (('<f4',n,12),('u1',n,4),('<f4',n,4),('u1',n,4),('<i4',faces//3,3)):
        item=np.frombuffer(data,dtype,count*stride,offset=at).reshape(count,stride)
        groups.append(item)
        at+=item.nbytes
    assert groups[4].max()<n
    return groups,at

def write_shell(source,dirname,model,level,data,extra):
    raw=source.read_bytes()
    magic,N,M,L=struct.unpack_from('<4i',raw)
    assert M==model and L==level and magic in (13802,13244)
    ishome=magic==13802
    mask=np.frombuffer(raw,'u1',N,16).copy()
    v=read_skin(data,model,level)[0]
    assert len(v)==N
    size=[3,4,3][model]
    tile=(v[:,6:8]*size).astype(int)@[1,size]
    if model==0 and ishome:mask[(tile==4)&(v[:,2]>169.)]=0
    if model==2 and ishome:mask[tile==5]=0
    if model==1:
        mask[np.abs(v[:,0])>32]=0
        if ishome:mask[(tile==1)&(v[:,2]>149.)]=0
    at=16+N+(12*N if ishome else 0)
    dest=bytearray(raw[:16]+mask.tobytes()+raw[16+N:at])
    for i in range(1 if ishome else 3):
        old,at=read_suit(raw,at)
        if model==1:
            hand=extra[:-1]+(extra[4]+len(old[0]),)
            old=[np.vstack([a,b]).astype(a.dtype) for a,b in zip(old,hand)]
        dest+=struct.pack('<2i',len(old[0]),old[-1].size)
        for part in old:
            dest+=np.ascontiguousarray(part).tobytes()
    assert at==len(raw)
    name=source.name if ishome else f'Indoor1_{level}.bin'
    (dirname/name).write_bytes(dest)
    print(name,'verts',mask.sum(),len(old[0]),len(dest))

def bake(data,raw,out):
    out.mkdir(exist_ok=True,parents=True)
    p=pivots(data)
    for level in (0,1):
        h=ungloved(data,level,p)
        for m in range(3):write_shell(raw/f'Home{m}_{level}.bin',out,m,level,data,h)
        write_shell(raw/f'Wardrobe1_{level}.bin',out,1,level,data,h)
if __name__=='__main__':bake(*map(Path,sys.argv[1:]))
