"""Fill newly exposed survey tiles that were entirely submerged at export.

A bathymetric height in the sampled map is not a surface. The base export
omits all-ocean pages, even though the height array covers those coordinates.
Recreate only newly exposed missing tiles on its own 128 m grid. Use exactly
the same rounded centimetre delta and diagonal as the on-disk terrain.
"""
import numpy as np
from mesh import transform

def fill(p):
    present={5:set(),6:set()}
    for layer,x,y,rows in p.pages:
        if layer not in present:continue
        idx,slot=rows[:,:2].view('<i4').T
        if ((slot==16)&(idx>=0)).any():present[layer].add((x,y))
    assert present[5]==present[6] and all(x%128==64 and y%128==64 for x,y in present[5])
    measured=p.orig+np.rint((p.h-p.orig)*100.)*.01
    dy,dx=np.gradient(measured,2.)
    yy,xx=np.mgrid[0:65,0:65]
    ids=np.arange(65*65,dtype='<i4').reshape(65,65)
    faces=(ids[:-1,:-1,None]+np.array([0,65,1,1,65,66],'<i4')).reshape(-1,3)
    new=set()
    for j in range(32):
        for i in range(32):
            x,y=i*128-960,j*128-960
            if (x,y) in present[5]:continue
            tile=np.s_[j*64:j*64+65,i*64:i*64+65]
            h=measured[tile]
            if np.max(h)<-.57 or np.max(h-p.orig[tile])<.01:continue
            new.add((x,y))
            v=np.zeros((65,65,11),'<f4')
            v[:,:,0]=xx*2.-64.
            v[:,:,2]=yy*2.-64.
            v[:,:,1]=h
            n=v[:,:,3:6]
            n[:,:,0]=-dx[tile]
            n[:,:,1]=1.
            n[:,:,2]=-dy[tile]
            n/=np.linalg.norm(n,axis=2,keepdims=True)
            # Neutral RGB tint at the base survey mean, darker at cut banks.
            v[:,:,6:9]=(.809+.066*n[:,:,1]+.029*np.sin((xx*2+x)*.153+(yy*2+y)*.086))[:,:,None]
            # Reuse one model for both ranges. These are edge tiles with deep
            # vertical relief where decimation would expose a seam to the sea.
            for kind in (5,6):
                p.add(v.reshape(-1,11),faces,16,transform((x,y,0.)),kind,kind==5)
    p.stats['exposed_seabed_tiles']=len(new)
    # Fail generation rather than leave a gap at the limits of any new pad.
    for title,s in [p.sites[j] for j in (0,2,3,4,5) if p.stats.get('shore.'+p.sites[j][0],0)]:
        x,y=s.origin[:2]
        coord=(int(x//128)*128+64,int(y//128)*128+64)
        assert coord in new|present[5],(title,coord)

