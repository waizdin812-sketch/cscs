"""Saturated wood, fallen crowns and cypress knees at the marsh edge."""
from blackwater import (Local,OXBOW,aisle,boundary,plant,radial,stagwood,
                        reeds,PEAT,ROTTEN,IRON_OXIDE,CHARCOAL,BARK,WASH)
from region import sample,height,Mesh
from math import pi,sin,cos
import numpy as np
from functools import lru_cache

@lru_cache(maxsize=15)
def blowdown(seed):
    rng=np.random.default_rng(3723+seed)
    u=rng.uniform
    g,d=Mesh(),Mesh()
    # The root plate is higher than its submerged branches.
    trunk=ROTTEN if seed%2 else BARK
    span=u(2.708,6.015)
    length=span*.2
    r=u(.106,.263)
    knots=[(j*length,.163*sin(j*1.628+seed)-.047*j,.57-j*.103+.094*cos(j+seed))for j in range(6)]
    stagwood.bough(g,trunk,knots,[r*1.384,r,r*.82,r*.768,r*.489,.015],9,seed,4)
    for j in range(11):
        a=j*2.3987
        v=radial(a,.0)
        v[1:]=cos(a),sin(a)
        start=knots[0]+v*r
        elbow=start+v*u(.138,.546)-[u(.07,.409),.0,.0]
        tip=elbow+v*u(.139,.541)+np.array([u(-.295,.373),.127*sin(j),u(-.295,.124)])
        stagwood.bough(d,trunk,[start,elbow,tip],[.071,.044,.009],5,11)
    for j in (1,2,3,4):
        a=1 if (j+seed)%2 else -1
        t=np.array(knots[j])
        mid=t+[.16,.341*a,.277]
        v=mid+[u(-.113,.476),.399*a,u(.238,.66)]
        stagwood.bough(g,BARK,[t,mid,v],[.091,.046,.018],6,j)
        for k in (-1,1):
            stagwood.bough(d,stagwood.DEAD,[mid,mid+[.133*k,.429*a,.07],mid+[.136*k,.599*a,.191]],
                          [.027,.019,.006],4,j)
        if j==1:stagwood.drape(d,v,mid,.207,.82,rng)
    return g,d

@lru_cache(maxsize=12)
def knees(seed):
    rng=np.random.default_rng(seed+26413)
    u=rng.uniform
    g=Mesh()
    # Exposed respiratory roots and a mat of partially submerged wood.
    for j in range(5+seed%4):
        a=j*2.3942+u(-.215,.18)
        foot=radial(a,u(.157,1.16),-.35)
        h=u(.693,1.274)
        r=u(.069,.18)
        mark=radial(a+.718,u(.089,.247),h)
        tip=foot+mark
        p=[foot,foot+.278*mark,foot+.682*mark+radial(a,r*.553),tip]
        stagwood.bough(g,stagwood.WET if j%3 else ROTTEN,p,[1.4*r,r,.611*r,.216*r],7,j,4,.73)
    return g

@lru_cache(maxsize=10)
def litter(seed):
    # Curl the tips above the water and darken the partially submerged end.
    rng=np.random.default_rng(seed+47058)
    g=Mesh()
    u=rng.uniform
    for j in range(8+seed%7):
        a=u(.0,pi*2)
        pos=radial(a,u(.0,.86),u(.002,.017))
        r=u(.067,.189)
        along=radial(a,r)
        side=radial(a+pi*.5,r*.279)
        c=[PEAT,(.164,.087,.029),(.108,.121,.047),(.154,.099,.061),(.207,.196,.083)][j%5]
        for d in (-1,1):
            v=side*d+np.array([.0,.0,u(.006,.026)])
            g.face(36,c,[pos-along,pos+v-along*.219,pos+v*.719+along*.56,pos+along+[.0,.0,.024],pos],normal=(0,0,1))
        stalk=pos-along*1.763
        g.beam(4,ROTTEN,stalk,pos,.006,.004,(.0,.0,1.))
    return g

def habitat(p):
    s=Local(p,OXBOW,.0)
    rng=np.random.default_rng(51472)
    candidates=rng.uniform([-103.,-115.],[91.,104.],(6530,2))
    x,y=candidates.T
    world=candidates+s.origin[:2]
    elevation=height(p.h,world)-OXBOW[2]
    d=boundary(x,y)
    margin=aisle(x,y)
    available=(sample(p.road,world)<37)&(sample(p.roof,world)==0)&(d<5.56)
    # A narrow belt of younger trees shields the village from the road.
    # Keep both boardwalks, every porch, and the dock rope clear.
    live=[]
    buried=(d<-9.)&(elevation<-.142)&(elevation>-.873)
    for j in np.flatnonzero(available&buried&(margin>6.823)):
        if live and np.min(np.linalg.norm(np.array(live)-candidates[j],axis=1))<6.659:continue
        a=rng.uniform(.0,pi*2.)
        g,b=blowdown(j%15)
        t=s.sub(x[j],y[j],-.146,a)
        t.put(g,11);t.put(b,3)
        live.append(candidates[j])
        if len(live)>=43:break
    p.stats['marsh_windfalls']=len(live)
    count=0
    for j in np.flatnonzero(available&(d<-.81)&(margin>2.613)&(elevation<.279)&(elevation>-.762)):
        t=s.sub(x[j],y[j],min(.0,elevation[j]+.079),j*2.674)
        t.put(knees(j%12),1)
        count+=1
        if count>=236:break
    p.stats['marsh_knees']=count
    count=0
    for j in np.flatnonzero(available&(elevation<-.113)&(margin>1.313)&(margin<12.71)):
        t=s.sub(x[j],y[j],.011,j*2.661)
        t.put(litter(j%10),3)
        count+=1
        if count>=317:break
    p.stats['marsh_litter']=count
    count=0
    for j in np.flatnonzero(available&(margin>2.03)&(elevation>-.338)&(elevation<.27)):
        delta=candidates[j]
        t=s.sub(*delta,elevation[j]-.071,j*2.469)
        t.put(reeds(j%6),3)
        if j%3:
            a=radial(.866*j,.413)
            right=delta+a[:2]
            z=float(height(p.h,[right+s.origin[:2]])[0]-OXBOW[2])
            if abs(z-elevation[j])<.218:
                s.sub(*right,z-.071,.79*j).put(reeds((j+2)%6),3)
        count+=1
        if count>=488:break
    p.stats['marsh_sedges']=count
