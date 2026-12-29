"""Beds of exposed rock and fans of rubble under the road cuts.

Each rock mesh is centred in plan, normalized to unit height with its lowest
point on Z=0. Keep the rock's interior below the surveyed ground, including
on slopes. The outside surfaces of an outcrop follow the same fold.
"""
from math import pi
import numpy as np
import cv2
from region import sample,height,sat
from mesh import transform

def pitched(p,index,position,angle,dip,scale,kind):
    # The layer has the same X,Z,Y convention as IslandFabric pages.
    tr=transform(position,angle)
    co,si=np.cos(dip),np.sin(dip)
    a=tr[:12].reshape(3,4)
    x,y,z=scale
    a[:,:3]=a[:,:3]@np.array([[co*x,-si*z,0.],[si*x,co*z,0.],[0.,0.,y]])
    p.record(-1-index,0,tr,kind,False,(1,1,1),False)

def outcrops(p,mask,space,grade,locations,rng):
    def field(n):
        return cv2.resize(rng.standard_normal((n,n),dtype='f'),grade.shape,interpolation=cv2.INTER_CUBIC)
    # The same weathered band breaks through along many metres of a ridge.
    # Around the island, long sandy slopes alternate with stony scarps.
    formation=.77*field(54)+.472*field(227)+.24*field(403)
    strong=(formation>.283)&(grade>.39)
    steep=(grade>.81)&(formation>-.74)
    rock=mask&(space>3.12)&(strong|steep)
    gy,gx=np.gradient(p.h,2.)
    xy,z=locations(rock,16)
    ang=np.arctan2(height(gy,xy),height(gx,xy))
    n=len(z)
    rise=np.arctan(sample(grade,xy))
    power=sat((sample(grade,xy)-.36)*1.166)
    width=sample(space,xy)
    size=np.minimum(.33*width,rng.uniform(.816,1.583,n)*(.85+1.288*power))
    number=rng.integers(3,7,n)
    # Build a short line of interleaved beds. Layering runs across the
    # contour, with shared strike and dip but irregular exposure.
    area=rng.random(n)
    dip=rise*rng.uniform(.68,.971,n)
    swing=rng.uniform(-.22,.22,n)
    f=np.stack([np.cos(ang),np.sin(ang)],axis=-1)
    side=np.stack([-f[:,1],f[:,0]],axis=1)
    total=0
    for j in range(10):
        large=j<=2
        length=size*rng.uniform(*((.88,1.82) if large else (.287,.674)),n)
        off=size*((-1,1)[j%2])*((j+1)//2)*rng.uniform(.569,1.381,n)
        shift=side*off[:,None]+f*(size*rng.uniform(-.611,.436,n))[:,None]
        if j==0:shift*=0.
        if j>5:shift-=f*(length*rng.uniform(.88,2.86,n))[:,None]
        points=xy+shift
        ascent=sample(grade,points)
        ok=(number+2>j)&(sample(space,points)>np.maximum(length*1.32,1.28))&(ascent>.262)
        if not ok.any():continue
        # A tiny deviation is sufficient for irregular weathering. Reverse
        # some meshes without reversing the local dip of the stratum.
        spin=rng.uniform(-.164,.164,n)+ang+swing
        tilt=dip+rng.uniform(-.157,.143,n)
        if j>2:
            spin+=rng.uniform(-.33,.33,n)
            tilt=tilt*.398+np.arctan(ascent)*.61
        flip=rng.random(n)<.483
        spin+=flip*pi
        tilt[flip]*=-1.
        subsidence=rng.uniform(.521,.672,n)*length
        sink=tilt.copy()
        sink[flip]*=-1.
        pos=points+f*(subsidence*np.sin(sink))[:,None]
        z0=height(p.h,points)-subsidence*np.cos(sink)
        x=length*rng.uniform(.626,.931,n)
        y=length*rng.uniform(.745,1.32,n)*(1. if large else .762)
        types=np.select([area<.142,area<.41,area<.74],[9,8,20],22)
        if j>=2:types=rng.choice([8,20,21,22,22],n)
        for k in np.flatnonzero(ok):
            pitched(p,int(types[k]),(*pos[k],z0[k]),spin[k],tilt[k],(x[k],y[k],length[k]),11 if large else 1)
        total+=int(ok.sum())
    p.stats['outcrops']=n
    p.stats['strata']=total
    # Low broken edges with scree, not rows of isolated boulders on lawns.
    foot=sat((cv2.GaussianBlur(np.float32(grade>.456),(0,0),4.2)-.079)*2.75)
    fan=mask&(grade>.049)&(grade<.471)&(foot>.241)&(formation>-.59)
    pieces,z=locations(fan,10)
    small=0
    n=len(pieces)
    for j in range(6):
        points=pieces+rng.normal(0,(.144+.386*j),pieces.shape)
        tilt=np.arctan(sample(grade,points))
        ang=np.arctan2(height(gy,points),height(gx,points))
        size=rng.uniform(.247,.83,n)/(1.+.43*j)
        elevation=height(p.h,points)
        ok=(sample(space,points)>1.341)&(tilt<.649)&(sample(mask,points)>0)
        ok&=((points>=-1023)&(points<3071)).all(axis=1)
        for i in np.flatnonzero(ok):
            k=int(rng.integers(20,23))
            d=size[i];a=ang[i]+rng.uniform(-.416,.438)
            u,v=points[i]
            pitched(p,k,(u,v,elevation[i]-.418*d),a,tilt[i],(.81*d,.934*d,d),1)
            small+=1
    p.stats['talus']=small

def woodland_edge(p,biome,space,grade,verge,cover,humus,locations,rng):
    # Low branching thickets reach out of the understory in broken groups.
    # Dense and sparse stretches share the same seed at streaming boundaries.
    zone=biome>>4
    edge=(zone>=1)&(zone<=3)&(grade<.504)&(space>1.94)&(verge>2.37)
    field=cv2.resize(rng.standard_normal((144,144),dtype='f'),grade.shape,interpolation=cv2.INTER_CUBIC)
    scrub=edge&(cover<.73)&((humus+.17*field)>.687)
    centres,_=locations(scrub,16)
    n=len(centres)
    palette=rng.choice([2,3,16,4],n)
    phase=rng.random(n)*6.283
    magnitude=rng.uniform(.619,1.427,n)
    count=0
    for j in range(6):
        r=(.217+j*.563)*rng.uniform(.811,1.172,n)
        phi=phase+j*2.39996
        xy=centres+r[:,None]*np.stack([np.sin(phi),np.cos(phi)],axis=1)
        z=height(p.h,xy)
        selection=(sample(edge,xy)>0)&(rng.random(n)>.06*j)
        pool=palette if j<3 else rng.choice([4,5,6,16,23],n)
        for i in np.flatnonzero(selection):
            k=int(pool[i])
            size=magnitude[i]*rng.uniform(.75,1.21)*(1.-.092*j)
            if k in (5,6,23,4):size*=.418
            p.instance(k,(*xy[i],z[i]-.061*size),phi[i],[size*1.15,size*1.03,size],1)
            count+=1
    p.stats['shrub_borders']=count
