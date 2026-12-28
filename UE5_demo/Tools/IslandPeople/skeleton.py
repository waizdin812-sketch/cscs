"""Fit the cloth cut and contact poses to each installed citizen skeleton.

Centimetres, +Y forward, Z up. The game reflects X exactly once after skinning.
A pivot is the point transformed identically by a joint and its parent.
"""
from pathlib import Path
import numpy as np
import struct,zlib
from math import sin,cos,pi,radians
from scipy.spatial.transform import Rotation
from numpy.linalg import norm

X,Y,Z=np.eye(3)
def unit(v):return v/max(norm(v),1e-10)
def axes(a,b):
    z=unit(a)
    x=unit(b-z*np.dot(z,b))
    return np.stack([x,np.cross(z,x),z],axis=1)
def turn(u,degrees):return Rotation.from_rotvec(unit(u)*radians(degrees)).as_matrix()
def aim(a,b):
    v=np.cross(unit(a),unit(b))
    if norm(v)<1e-6:return np.eye(3)
    return turn(v,np.degrees(np.arctan2(norm(v),np.dot(unit(a),unit(b)))))
def apply(q,p):return q[:,:3]@p+q[:,3]
def attach(q,j,m,p,d):
    q[j,:,:3]=m
    q[j,:,3]=d-m@p
def parents():
    edges={1:0,15:1,16:15,17:16,2:17}
    for i,h in enumerate((3,9)):
        edges.update({h:0,h+1:h,h+2:h+1,20+i:h+2,18+i:16,h+3:18+i,h+4:h+3,h+5:h+4})
        for j in range(22+15*i,37+15*i):edges[j]=h+5 if (j-22)%3==0 else j-1
    return edges

def pivots(folder):
    clips=[]
    with (folder/'ResidentDaily.bin').open('rb') as fp:
        magic,n,k=struct.unpack('<3i',fp.read(12))
        assert k==4 and 14<=n<64
        for i in range(n):
            count=struct.unpack('<i',fp.read(4))[0]
            assert 1<=count<=650
            clips.append(np.frombuffer(fp.read(count*k*64*12*4),'<f4').reshape(count,k,64,3,4))
    motions=np.concatenate(clips).astype(float)
    result=[]
    for v in range(3):
        p=np.zeros((64,3))
        data=motions[:,v]
        for j,parent in parents().items():
            m=(data[:,j]-data[:,parent]).reshape(-1,4)
            p[j],err,rank,s=np.linalg.lstsq(m[:,:3],-m[:,3],rcond=None)
            if j<20 and j not in (15,16):assert 5<norm(p[j])<200,(v,j,p[j])
        p[0]=(p[3]+p[9])*.5
        result.append(p)
    return result

def read_skin(folder,i,lod):
    with (folder/('Resident%d_%d.rig'%(i,lod))).open('rb') as f:
        magic,n,k,z=struct.unpack('<4i',f.read(16))
        assert magic==7201
        raw=zlib.decompress(f.read(z))
    v=np.frombuffer(raw,'<f4',n*12).reshape(n,12)
    js=np.frombuffer(raw,'u1',n*4,offset=n*48).reshape(n,4)
    wt=np.frombuffer(raw,'<f4',n*4,offset=n*52).reshape(n,4)
    faces=np.frombuffer(raw,'<i4',k,offset=n*68).reshape(-1,3)
    return v,js,wt,faces

def visible(skin,p,i):
    v,js,wt,faces=skin
    bone=js[np.arange(len(v)),wt.argmax(axis=1)]
    uv=(v[:,6:8]*[3,4,3][i]).astype(int)
    tile=uv[:,0]+uv[:,1]*[3,4,3][i]
    # Cut on resident atlas islands, then extend the neck and wrists underneath
    # the collars and cuffs. Exclude original torso and lower body even at LOD1.
    keep=np.isin(tile,[[1,4,6,7],[3,5,6],[1,3,4,5]][i])
    keep|=(v[:,2]>p[2,2]-7.8)&(np.abs(v[:,0])<6.9)&np.isin(bone,[17,2])
    for sign,arm in [(-1,6),(1,12)]:
        tohand=unit(p[arm+2]-p[arm+1])
        distal=(v[:,:3]-p[arm+2])@tohand
        keep|=(distal>-3.76)&(v[:,0]*sign>32)&(v[:,2]>p[arm+2,2]-22)
    use=keep[faces].all(axis=1)
    assert use.sum()>500 and np.isfinite(v[keep]).all()
    return keep

def skin_points(mesh,q):
    v,j,w=mesh[:3]
    m=np.einsum('ijkp,ij->ikp',q[j],w)
    return np.einsum('ijk,ik->ij',m,np.c_[v[:,:3],np.ones(len(v))])
