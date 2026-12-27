"""Rebuild only the death track with the resident rig and donor used for daily motion.

Run from the resident bake directory with 123's daily and bake modules on PYTHONPATH.
Pass the donor takes.csv, original ResidentDaily.bin and a separate output path.
"""
import csv, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from bake import model, compact
from daily import daily, seq

takes, source, output = map(Path,sys.argv[1:])
with takes.open(encoding='utf-8-sig') as f:
    take, = [row for row in csv.reader(f) if 'Death_Side' in row]
start,end=map(int,take[-2:])
assert end<len(seq) and 10<end-start<360
print('Death_Side',start,end)
parents={1:0,15:1,16:15,17:16,2:17}
for k,h in enumerate([3,9]):
    parents.update({h:0,h+1:h,h+2:h+1,20+k:h+2,18+k:16,h+3:18+k,h+4:h+3,h+5:h+4})
    for j in range(22+15*k,37+15*k):
        parents[j]=j-1 if (j-22)%3 else h+5
def track(i):
    bind,parts,_=model(i)
    verts=compact(bind,parts)
    frames=np.stack([daily(bind,j,i==3) for j in range(start,end+1)])
    for joint,parent in parents.items():
        q=Rotation.from_matrix(frames[:,joint,:,:3]).as_quat()
        q[1:]*=np.where((q[:-1]*q[1:]).sum(1)<0,-1.,1.).cumprod()[:,None]
        rot=Rotation.from_quat(gaussian_filter1d(q,1.05,axis=0,mode='nearest')).as_matrix()
        frames[:,joint,:,:3]=rot
        frames[:,joint,:,3]=frames[:,parent,:,3]+(frames[:,parent,:,:3]-rot)@bind[joint]
    # Use actual skinning, including the officer's helmet and footwear.
    for m in frames:
        m[:,2,3]-=(verts@m[:len(bind),2,:].ravel()).min()
    frames[:,63,0,3]=7
    heights=np.stack([verts@m[:len(bind),2,:].ravel() for m in frames])
    print('rig',i,'height',heights.max(1)[[0,-1]],'floor error',abs(heights.min(1)).max())
    assert np.isfinite(frames).all() and abs(heights.min(1)).max()<.05
    assert heights[0].max()>120 and heights[-1].max()<85
    return frames
motion=np.stack([track(i) for i in range(4)],axis=1).astype('<f4')
old=source.read_bytes()
assert struct.unpack_from('<3i',old)==(12304,19,4)
def bounds(buf):
    pos=12
    for slot in range(19):
        n,=struct.unpack_from('<i',buf,pos)
        assert 3<=n<=360
        tail=pos+4+n*4*64*12*4
        yield pos,tail
        pos=tail
    assert pos==len(buf)
a,b=list(bounds(old))[7]
data=old[:a]+struct.pack('<i',len(motion))+motion.tobytes()+old[b:]
assert len(data)<50000000
for slot,((x,y),(u,v)) in enumerate(zip(list(bounds(old)),list(bounds(data)))):
    if slot!=7:assert old[x:y]==data[u:v]
assert source.resolve()!=output.resolve()
output.write_bytes(data)
