"""Bake entry, belting into the seat and steering for four citizen rigs.
Coordinates are centimetres, +Y forward. Reversing the phase exits the seat.
Inputs are the four bind tables exported by the resident rig pipeline.
"""
from pathlib import Path
import sys, struct
import numpy as np
from scipy.spatial.transform import Rotation as Rot

def ease(t,a,b):
    x=np.clip((t-a)/(b-a),0.,1.)
    return x*x*(3.-2.*x)

def unit(v):
    return v/max(np.linalg.norm(v),1.e-8)

def aim(a,b):
    a,b=unit(a),unit(b)
    axis=np.cross(a,b)
    return Rot.from_rotvec(unit(axis)*np.arctan2(np.linalg.norm(axis),a@b)).as_matrix()

def pose(b,t,side):
    m=np.zeros((64,3,4))
    r=m[:,:,:3]
    r[:]=np.eye(3)
    def place(i,x,R):
        r[i]=R
        m[i,:,3]=x-R@b[i]
    def point(i,j):
        return r[i]@b[j]+m[i,:,3]
    def chain(i,j,R):
        place(i,point(j,i),R)
    def limb(i,parent,target,pole):
        root=point(parent,i)
        u,v=b[i+1]-b[i],b[i+2]-b[i+1]
        l,h=np.linalg.norm(u),np.linalg.norm(v)
        ray=unit(target-root)
        d=np.clip(np.linalg.norm(target-root),abs(l-h)+.3,l+h-.35)
        x=(d*d+l*l-h*h)/(2*d)
        axis=unit(pole-ray*(pole@ray))
        joint=ray*x+axis*np.sqrt(max(0,l*l-x*x))
        chain(i,parent,aim(u,joint))
        chain(i+1,i,aim(v,d*ray-joint))
    sit=ease(t,.29,.72)
    duck=ease(t,.13,.45)*(1-ease(t,.59,.87))
    handle=ease(t,0,.12)*(1-ease(t,.27,.44))
    pull=ease(t,.63,.79)*(1-ease(t,.91,1))
    lean=Rot.from_euler('x',-34*duck-9*handle+5*sit,degrees=True).as_matrix()
    pelvis=np.array([side*3*duck,0,b[0,2]*(1-sit)+55*sit-7*duck])
    place(0,pelvis,np.eye(3))
    for i,p in [(1,0),(15,1),(16,15),(17,16),(2,17)]:
        chain(i,p,lean if i!=2 else Rot.from_euler('x',-14*duck,degrees=True).as_matrix())
    for k,i in enumerate((3,9)):
        sign=2*k-1
        outer=sign==side
        leg=ease(t,.54,.89) if outer else ease(t,.24,.61)
        step=np.sin(np.pi*leg)
        heel=np.array([sign*11+side*13*step,5+45*leg+9*step,b[i+2,2]+15*leg+22*step])
        limb(i,0,heel,np.array([sign*.27,1.,.35]))
        chain(i+2,i+1,Rot.from_euler('x',10*leg+9*step,degrees=True).as_matrix())
        chain(20+k,i+2,r[i+2])
        chain(18+k,16,lean)
        start=np.array([sign*24,7,b[0,2]-10])
        wheel=np.array([sign*15,47,91])
        reach=ease(t,.25,.7)
        hand=(1-reach)*start+reach*wheel
        if outer:
            hand+=handle*(np.array([sign*27,47,92])-hand)
            hand+=pull*(np.array([sign*64,17,84])-hand)
        else:
            hand[1]+=duck*12
        limb(i+3,18+k,hand,np.array([sign*.72,-.36,-1.]))
        chain(i+5,i+4,r[i+4])
        for j in range(22+15*k,37+15*k):
            chain(j,j-1 if (j-22)%3 else i+5,r[i+5])
    m[63,0,3]=86
    return m

def bake(binds,output):
    data=np.array([pose(b,f/72,side) for side in [-1,1] for f in range(73) for b in binds],'<f4').reshape(2,73,4,64,3,4)
    assert np.isfinite(data).all()
    for j,b in enumerate(binds):
        q=data[:,:,j,:52,:,:3]
        angles=Rot.from_matrix((q[:,1:]@q[:,:-1].swapaxes(-1,-2)).reshape(-1,3,3)).magnitude()
        print(j,'rotation max degrees',np.rad2deg(angles.max()))
        for i in [5,11,8,14]:
            path=data[:,:,j,i]@np.r_[b[i],1.]
            print(i,'max delta',np.max(np.linalg.norm(np.diff(path,axis=1),axis=2)),'seat',path[0,-1].round(1))
    output.write_bytes(struct.pack('<3i',14001,73,4)+data.tobytes())

if __name__=='__main__':
    bake(np.load(sys.argv[1]),Path(sys.argv[2]))

