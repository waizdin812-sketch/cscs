"""Bake cartographic isolines from the shipped Union heightfield and street cells."""
import struct, zlib, sys
from pathlib import Path
import numpy as np
import cv2
from PIL import Image
cv2.setNumThreads(2)
root,out=map(Path,sys.argv[1:])
data=bytearray()
for p in sorted((root/'Union').glob('Map??.rdg')):
    data.extend(zlib.decompress(p.read_bytes()[8:]))
    if len(data)>=16+2049**2*4:break
assert struct.unpack_from('<i',data)[0]==6505
h=np.frombuffer(data,'<f4',2049**2,16).reshape(2049,2049)
assert np.isfinite(h).all()
print('elevation',np.percentile(h,[0,5,50,75,95,99,100]))
chart=np.asarray(Image.open(root/'Lanwan/Chart.png').convert('RGB'))
route=np.fromfile(root/'Lanwan/Route.bin','u1').reshape(4096,4096)
red,green,blue=chart.transpose(2,0,1)
water=(red==22)&(green==44)&(blue==52)
roads=((red>140)&(green>130)&(red>green)&(blue<172))|(route==1)
print('roads',roads.sum())
lines=[]
def trace(mask,kind,step,minlen,tolerance):
    contours,_=cv2.findContours(mask.astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        if cv2.arcLength(c,True)*step<minlen:continue
        pts=cv2.approxPolyDP(c,tolerance/step,True).reshape(-1,2)
        if len(pts)<3:continue
        pts=np.clip(pts*step*4,0,16384).astype('<u2')
        lines.append((kind,np.vstack([pts,pts[:1]])))
# Keep the coast distinct from the navigable street network.
dry=(~water).astype('uint8')
dry=cv2.morphologyEx(dry,cv2.MORPH_CLOSE,np.ones((5,5),'uint8'))
trace(dry,0,1,80,2)
dist=cv2.distanceTransform(1-dry,cv2.DIST_L2,5)
for depth in (13,29):trace(dist<depth,1,1,90,2.2)
trace(cv2.morphologyEx(roads.astype('uint8'),cv2.MORPH_CLOSE,np.ones((3,3),'uint8')),2,1,38,1.15)
elev=cv2.GaussianBlur(h,(0,0),2)
for height in range(10,min(450,int(h.max()))+1,10):
    trace(elev>=height,3 if height%50 else 4,2,85,2.6)
if not lines:raise ValueError('empty map')
print('polylines',len(lines),'points',sum(len(a) for _,a in lines))
with out.open('wb') as f:
    f.write(struct.pack('<ii',13301,len(lines)))
    for kind,pts in lines:
        f.write(struct.pack('<ii',kind,len(pts)))
        f.write(pts.tobytes())
assert out.stat().st_size<50000000
