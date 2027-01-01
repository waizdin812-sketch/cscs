"""Canopy and ground cover between measured street plots.

Use the real forest cards across the open land, and a separate list of
surveyed trunks inside each person's walking distance of the street.
The tree mesh and collision trunk always share the same root and stature.
"""
from pathlib import Path
import math,zlib
import cv2
import numpy as np
from atlas import store
from land import ORIGIN,EDGE,PITCH
from gardens import Nursery,SPECIES
from districts import DIST
from neighbourhoods import QUARTERS
from streetplan import RADIUS,SCALE,SIZE,XY

# Trees on a kerb, followed by the mix for the boundary of an open space.
PLANTING={
  15:('Birch','Spruce Spruce Larch Birch Pine'),
  16:('Pine','Larch Spruce Spruce Pine Heath'),
  17:('Pear','Willow Birch Pear Copper Larch'),
  18:('Larch','Pine Spruce Birch Pine'),
  19:('Birch','Willow Larch Birch Pine Copper'),
  20:('Pine','Birch Pine Heath Larch'),
  21:('Larch','Heath Pine Larch Heath'),
  22:('Heath','Heath Heath Heath'),
  23:('Poplar','Holm Poplar Birch Pear'),
  24:('Poplar','Poplar Holm Poplar Pear'),
  25:('Pear','Copper Pear Pear Holm Birch'),
  26:('Willow','Willow Poplar Copper Bay'),
  27:('Poplar','Poplar Birch Holm'),
  28:('Birch','Willow Birch Poplar Copper'),
  29:('Willow','Willow Bay Bay Mangrove'),
  30:('Bay','Bay Pine Heath Bay'),
  31:('Plane','Plane Poplar Bay Holm'),
  32:('Plane','Plane Copper Bay Holm'),
  33:('Copper','Birch Plane Copper Copper'),
  34:('Holm','Plane Holm Copper Bay'),
  35:('Plane','Poplar Copper Plane'),
  36:('Bay','Bay Palm Copper Holm'),
  37:('Plane','Plane Birch Willow'),
  38:('Poplar','Poplar Bay Pine'),
  39:('Bay','Bay Pine Copper'),
  40:('Copper','Willow Birch Bay Plane'),
  41:('Palm','Palm Banyan Bay Banana'),
  42:('Bay','Bay Mangrove Palm Banana'),
  43:('Banyan','Banyan Banana Copper Palm'),
  44:('Palm','Palm Bay Palm Banana'),
  45:('Bay','Pine Bay Copper Banana'),
  46:('Palm','Palm Mangrove Banana'),
  47:('Pine','Bay Pine Copper Heath'),
  48:('Bay','Mangrove Bay Banana Palm'),
  49:('Pine','Pine Heath Bay Palm'),
  50:('Palm','Mangrove Palm Bay Palm'),
  51:('Banana','Palm Banana Banyan Willow'),
  52:('Pine','Banyan Pine Copper Banana'),
  53:('Palm','Palm Pine Bay Palm'),
  54:('Pine','Pine Heath Larch Copper'),
  55:('Bay','Bay Banyan Banana Palm'),
  56:('Birch','Birch Larch Copper Spruce'),
  57:('Pine','Pine Larch Pine Heath'),
  58:('Heath','Heath Pine Heath Birch'),
  59:('Pine','Spruce Pine Birch Larch'),
  60:('Larch','Pine Larch Birch'),
  61:('Copper','Pine Copper Birch Bay'),
  62:('Birch','Birch Pine Pine Heath'),
  63:('Pine','Pine Larch Heath'),
  64:('Spruce','Spruce Larch Heath Pine')
}
assert set(PLANTING)==set(QUARTERS)
for _street,_grove in PLANTING.values():assert all(c in SPECIES for c in [_street,*_grove.split()])

def noises(rng):
    def field(n):return cv2.resize(rng.normal(0,1,(n,n)).astype('f'),(SIZE,SIZE),interpolation=cv2.INTER_CUBIC)
    return field(10)+.532*field(22)+.292*field(48),field(6)+.473*field(11)

def load_floor(world):
    old=(world/'Forest.bin').read_bytes()
    return np.frombuffer(zlib.decompress(old[12:]),'<u2').reshape(EDGE-1,EDGE-1).copy()

def forest_floor(reg,field,distance,fine,broad):
    # Each cell spawns a set of herb clumps anywhere in a four-metre
    # square. Test the entire square with a margin, including its corners.
    ward=DIST[reg.k];side=ward.coast
    i0,j0=np.floor((reg.origin-ORIGIN)/PITCH).astype('i')
    jj,ii=np.mgrid[j0-30:j0+30,i0-30:i0+30]
    x,y=(ii+.5)*PITCH+ORIGIN-ward.x,(jj+.5)*PITCH+ORIGIN-ward.y
    px,py=reg.index([x,y])
    eligible=(distance[py,px]>3.414)&(np.abs(reg.zone[py,px])<.225)&(field[jj,ii]==0)
    a=fine[py,px];b=broad[py,px]
    if side=='N':
        flavour=np.where(b>.31,5,0)
        if reg.k in (21,22,58):eligible&=a>(.221 if reg.k!=22 else .944)
        if reg.k==22:flavour=np.full_like(a,5)
    elif side=='S':
        flavour=np.where(a>.744,7,np.where(b<-.23,3,4))
    elif side=='W':
        flavour=np.where((b>.552)&(reg.k in (26,28,29)),2,4)
        if reg.k in (23,24,27):flavour=np.where((a>-.721)&(b>.114),1,flavour)
    else:
        # A cropped verge in the city. Hold the taller grasses back
        # from the leading edge of the stops and pedestrian crossings.
        flavour=np.where(b<-.54,7,6)
        eligible&=distance[py,px]>4.83
    if reg.k not in (21,22,58):
        eligible&=a+.38*b>(-.74 if side!='E' else -.117)
    density=np.rint(np.clip(7.34+a*2.6+b,1,14))
    density=np.where(flavour==1,14,density).astype('u2')
    code=(((flavour+1).astype('u2')<<8)|(density<<12))
    field[jj[eligible],ii[eligible]]=code[eligible]
    return int(eligible.sum())

def tend(center,reg,nursery,forest):
    key=reg.k
    side=DIST[key].coast
    random=np.random.default_rng(204439+key*479)
    a,b=noises(random)
    dist=cv2.distanceTransform((reg.mask==0).astype('u1'),cv2.DIST_L2,5)/SCALE
    visible=forest_floor(reg,forest,dist,a,b)
    take=np.zeros_like(reg.mask)
    row,species=PLANTING[key]
    species=species.split()
    count=0
    def put(x,y,s,size,r):
        nonlocal count
        px,py=reg.index((x,y))
        if dist[py,px]<r or take[py,px]:return
        ht=float(reg.zone[py,px])
        if abs(ht)>.56:return
        spread=size*random.uniform(.822,1.101)
        rise=size*random.uniform(.867,1.136)
        if s=='Heath':
            spread*=1.47;rise*=1.27
        nursery.pins(center,x,y,s,spread,ht,rise)
        cv2.circle(take,(px,py),round((2.788+size*2.15 if s!='Heath' else 1.851)*SCALE),1,-1)
        count+=1
    # Each walk has a cadence. Leave business fronts and both edges of
    # every pedestrian route out of the row. The mountain ridges do not
    # carry a continuous city avenue.
    if key not in (21,22,54,58):
        interval={'N':12.3,'E':10.15,'S':11.35,'W':12.45}[side]
        for direction in (-1.,1.):
            for axis in (0,1):
                start=float(random.uniform(16.8,26.))
                for s in (-1.,1.):
                    for step in np.arange(start,116.2,interval):
                        u=float(step*s)
                        v=(reg.edge+(2.563 if side=='E' else 3.482))*direction
                        x,y=(u,v) if axis==0 else (v,u)
                        if side=='N' and random.random()<.382:continue
                        put(x,y,row,float(random.uniform(.675,.962)),1.932)
    # Use broad areas of shade and small gaps where lawns and lower
    # vegetation reach the street. Keep the centre of every opening clear.
    target={15:284,16:290,17:204,18:283,19:218,20:232,21:94,22:75,
            24:115,25:128,27:93,30:132,32:88,35:111,38:85,45:135,49:283,
            52:285,54:138,57:241,58:102,59:251,62:168,63:152,64:193}.get(
            key,{'N':213,'E':111,'W':167,'S':212}[side])
    candidates=random.uniform(-119.,119.,(4800,2))
    u,v=reg.index(candidates).T
    distances=dist[v,u]
    score=a[v,u]+.462*b[v,u]+random.normal(0,.47,len(u))
    score+=.007*(np.maximum(abs(candidates[:,0]),abs(candidates[:,1]))-60.)
    for i in np.argsort(-score):
        if count>=target or score[i]<-.938:break
        if distances[i]<2.75 or take[v[i],u[i]]:continue
        x,y=candidates[i]
        n=species[int(random.integers(len(species)))]
        if n in ('Pine','Spruce','Holm','Plane','Banyan','Willow') and distances[i]<4.3:continue
        size=random.uniform(.517,.852) if score[i]<.323 else random.uniform(.716,1.233)
        if side=='E':size*=.91
        put(x,y,n,float(size),2.61)
    # Seed narrow swales and the spaces below clusters. These are the
    # same close meshes as the forest floor with exact root locations.
    sps={'N':(0,5,0,5,7),'E':(6,7,6,4),'W':(4,6,4,0),'S':(3,4,7,3)}[side]
    small=0
    for _ in range(340):
        x,y=random.uniform(-118.5,118.5,2)
        px,py=reg.index((x,y))
        if (dist[py,px]<1.76 or abs(reg.zone[py,px])>.31 or
            (not take[py,px] and (a[py,px]<.57 or key==22))):continue
        s=int(random.choice(sps))
        for n in range(int(random.integers(3,7))):
            u,v=random.uniform(-.946,.946,2)
            ht=reg.ground((x+u,y+v))
            size=float(random.uniform(.471,.983))
            nursery.pins(center,x+u,y+v,16+s,size,ht,size*random.uniform(.82,1.25))
            small+=1
        if small>=239:break
    reg.patch=np.maximum(take,reg.mask)
    return count,small,visible

