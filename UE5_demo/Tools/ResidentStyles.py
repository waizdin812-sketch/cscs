"""Bake CAST 048 civilian cycles and additive idle gestures for all four residents."""
from pathlib import Path
import struct
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
import daily
from bake import compact, model

baseline = daily.archive
sources = [('U1833',35),('U2283',41),('U2349',31),
           ('U0962',25),('U1590',22),('U2279',24)]
parents = {1:0,15:1,16:15,17:16,2:17}
for k,h in enumerate([3,9]):
    parents.update({h:0,h+1:h,h+2:h+1,20+k:h+2,18+k:16,h+3:18+k,h+4:h+3,h+5:h+4})
    for j in range(22+15*k,37+15*k):
        parents[j]=j-1 if (j-22)%3 else h+5

def build(rig):
    b,parts,_=model(rig)
    skin=compact(b,parts)
    for slot,(name,n) in enumerate([('Glance',75),('Listen',75)]+sources):
        idle=slot<2
        src=baseline if idle else np.load(name+'.npz')
        daily.names=src['names']
        daily.seq=src['seq'].copy()
        daily.archive={'R':src['R'].copy(),'rot':src['rot']}
        if idle:
            # Keep the relaxed arms. Layer head and neck motion from standing speech.
            sub=daily.archive['R']
            phase=np.arange(n)/n
            for key in ['Head','Neck']:
                j=list(src['rot']).index(key)
                turn=sub[998+((phase*88+slot*38).astype(int)%88),j]
                delta=Rotation.from_matrix(turn@turn[0].T).as_rotvec()
                delta*=np.sin(np.pi*phase[:,None])**2
                delta[:,2]+=(.26 if slot else -.34)*np.sin(np.pi*phase)**4
                sub[:n,j]=Rotation.from_rotvec(delta*(1 if key=='Head' else .45)).as_matrix()@sub[:n,j]
            start=0
        else:
            start=len(daily.seq)-n-1
            assert start>=0
        frames=np.stack([daily.daily(b,j,rig==3) for j in range(start,start+n)])
        for joint,parent in parents.items():
            rot=frames[:,joint,:,:3]
            q=Rotation.from_matrix(rot).as_quat()
            q[1:]*=np.where((q[:-1]*q[1:]).sum(1)<0,-1.,1.).cumprod()[:,None]
            assert q[0]@q[-1]>0
            rot[:]=Rotation.from_quat(gaussian_filter1d(q,.85,axis=0,mode='wrap')).as_matrix()
            frames[:,joint,:,3]=frames[:,parent,:,3]+(frames[:,parent,:,:3]-rot)@b[joint]
        for m in frames:
            m[:,2,3]-=(skin@m[:len(b),2,:].ravel()).min()
        frames[:,63,0,3]=0 if idle else 1 if slot<5 else 2
        assert np.isfinite(frames).all()
        print(rig,name,n,frames[:,0,0,3].ptp() if hasattr(frames,'ptp') else np.ptp(frames[:,0,0,3]))
        yield frames.astype('<f4')

styles=[list(build(i)) for i in range(4)]
with open('ResidentStyles.bin','wb') as out:
    out.write(struct.pack('<iii',13402,8,4))
    for tracks in zip(*styles):
        out.write(struct.pack('<i',len(tracks[0])))
        np.stack(tracks,axis=1).tofile(out)
