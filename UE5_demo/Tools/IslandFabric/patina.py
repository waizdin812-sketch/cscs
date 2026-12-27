"""Restore bare earth around the graves and scorched earth around the two kilns."""
from pathlib import Path
import sys
from PIL import Image
import numpy as np
p=Path(sys.argv[1])/'LW_Courts.png'
cover=np.array(Image.open(p))
assert cover.shape==(4096,4096,3)
rng=np.random.default_rng(1786)
for cx,cy in ((-460,1322),(2834,692)):
    y,x=np.mgrid[-19:19,-19:19]+.5
    tile=cover[cy+1005:cy+1043,cx+1005:cx+1043]
    def paint(channel,d,opacity):
        weight=np.clip(1-d+rng.normal(0,.105,d.shape),0,1)*opacity
        tile[:,:,channel]=np.maximum(tile[:,:,channel],np.rint(weight*255))
    if cx<0:
        paint(0,((x-.42*np.sin(y*.4))/2.2)**2+((y+3)/15)**4,.78)
        paint(2,((abs(x)-6)/7)**4+((y-1.5)/11)**6,.57)
    else:
        paint(1,(x/9)**4+((y+2)/13)**6,.77)
        paint(2,((abs(x)-6)/5.6)**2+(y/8)**4,1.)
        paint(0,((x+1.5*np.sin(y*.43))/2.3)**2+((y+7)/10)**4,.86)
Image.fromarray(cover).save(p)

