"""Distant forest, from Field meshes and the actual tree survey."""
from math import pi,cos,sin
import numpy as np
from region import height,sample,transform,Mesh

# Bounding-box centres of Spruce0, Spruce1 and Spruce2 (metres).
CENTRES=np.array([(.10392,-.21802,7.20455),(.05272,.100655,7.88688),(-.31626,.16803,6.943395)])

def crown(species):
    x,y,z=CENTRES[species]
    g=Mesh()
    for k in range(4):
        angle=k*pi/3.
        width=20.16 if k<3 else 11.52
        pts=[];uv=[]
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
            u,v=width*.5*a,width*.5*b
            if k==3:
                # The downward-facing camera sees +Y on its right and
                # +X at its upper edge. Tilted sections are unnecessary
                # at steep angles, where the upright plates still overlap.
                pts.append((x+v,y+u,z*1.085))
            else:pts.append((x-u*sin(angle),y+u*cos(angle),z+v))
            uv.append(((k+.5+a*.4998)*.25,(species+.5-b*.4998)*.25))
        g.face(76,(1.,1.,1.),pts,uv,normal=(-cos(angle),-sin(angle),0.)if k<3 else (0.,0.,1.))
    return next(g.arrays())[1:]

def groves(p):
    spruce=np.vstack([records[np.isin(records.view('<i4')[:,0],[-1,-2,-4])]
                      for kind,_,_,records in p.pages if kind==4])
    xy=spruce[:,[9,17]]
    species=np.searchsorted([1,2,4],-spruce.view('<i4')[:,0])
    z=height(p.h,xy)
    clear=((sample(p.felling,xy)>0)|(sample(p.clear,xy)>0)|(sample(p.road,xy)>93)|
        (sample(p.roof,xy)>0)|(sample(p.roofs,xy)==1)|(z<.43))
    ok=np.flatnonzero(~clear)
    # One mature canopy per 3.8 metres, keeping the actual stem position,
    # species, rotation and scale. Avoid a horizon full of identical tips.
    scale=np.clip(np.abs(spruce[:,11]),.17,1.68)
    ok=ok[np.argsort(-scale[ok]*CENTRES[species[ok],2],kind='stable')]
    grid=np.floor((xy[ok]+1024.)/3.8).astype(int)
    _,first=np.unique(grid[:,0]+grid[:,1]*2048,return_index=True)
    kept=ok[first]
    index=[p.intern(*crown(k)) for k in range(3)]
    angle=np.arctan2(spruce[:,14],spruce[:,6])
    rng=np.random.default_rng(160521)
    tints=np.array([(.811,.909,.777),(.87,.817,.643),(.66,.73,.624),
                     (.781,.856,.844),(.691,.828,.713),(.847,.922,.716)])
    shades=rng.integers(0,len(tints),len(kept))
    for i,j in enumerate(kept):
        t=transform((*xy[j],z[j]-.06),angle[j],(scale[j],)*3)
        p.record(index[species[j]],76,t,23,False,tints[shades[i]],False)
    p.stats['horizon_spruce']=len(kept)
    p.stats['horizon_trees_surveyed']=len(ok)
    print('groves',len(kept),'from',len(ok),'trees',len(kept)*8,'triangles')
