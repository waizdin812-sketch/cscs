"""Fit public entrances to the existing road grades without editing transit."""
import numpy as np
from math import pi,ceil
from scipy.ndimage import gaussian_filter1d
from region import smooth,sample,height
from civic_parts import Mesh,box,tube,IRON,ZINC,STONE,TILE,WOOD
from school import SITES,patch
from civic import BRIGADES

def driveway(plan,i,site):
    if i==28:
        from qiaoxi import apron
        apron(site)
        return
    campus=i in SITES or i==1
    court=i in BRIGADES
    main=i==1
    front=-102. if main else SITES[i][2] if campus else -8.1
    w=4.93 if main else 7.934 if court else 3.047 if campus else 2.219
    reach=110 if main else 57
    yy,xx=np.mgrid[0:reach+1, -2:3]
    probe=np.stack([xx*w*.46,front-yy],axis=2)@site.rot+site.origin[:2]
    road=sample(plan.road,probe)>58
    foot=sample(plan.roof,probe)>0
    links=np.flatnonzero((road|foot).any(1))
    run=max(2.05,float(links[0])-.63 if len(links) else 16.)
    # The shore has a diagonal access strip. End at a tangent to its lip.
    sections=ceil(run)
    y=np.linspace(front,front-run,sections+1)
    x=np.linspace(-w,w,7)
    xx,yy=np.meshgrid(x,y)
    xy=np.stack([xx,yy],axis=2)@site.rot+site.origin[:2]
    old=height(plan.h,xy)-site.origin[2]
    delta=old[-1,3]
    t=np.linspace(0.,1.,len(y))
    # A short ramp is a straight cut, long drives retain a little camber.
    line=delta*t
    if run>=26.:
        line+=np.clip(gaussian_filter1d(old[:,3],3)-line,-1.67,1.67)*np.sin(t*pi)**2
    steep=abs(delta)/run
    assert steep<.38,(i,delta,run)
    radius=ceil(max(w+7,run-front+10)*.5)
    cx,cy=np.int32((site.origin[:2]+1024)*.5)
    cut=np.s_[max(cy-radius,0):cy+radius+1,max(cx-radius,0):cx+radius+1]
    gy,gx=np.mgrid[cut[0],cut[1]]
    points=np.stack([gx*2-1024,gy*2-1024],axis=2)
    u,v=np.moveaxis(site.local(points),-1,0)
    at=front-v
    margin=np.maximum(0.,abs(u)-w)
    weight=1.-smooth((margin-1.73)/4.31)
    weight*=smooth((at+2.1)/2.1)*(1.-smooth((at-run+1.2)/3.42))
    weight[(sample(plan.road,points)>58)|(sample(plan.roof,points)>0)]=0
    h=plan.h[cut]
    grade=np.interp(at,t*run,line)+site.origin[2]-.119
    h+=weight*(grade-h)
    # Paving, bullnose edges, transverse expansion joints, handrails.
    g,b=Mesh(),Mesh()
    dark=court or main
    finish=8 if dark else 7 if campus else 52
    for j in range(sections):
        z1=line[j]+.019;z2=line[j+1]+.019
        a=y[j];e=y[j+1]
        g.face(finish,STONE if dark else TILE,[(-w,a,z1),(-w,e,z2),(w,e,z2),(w,a,z1)])
        for sign in (-1,1):
            x=w*sign
            g.face(0,STONE,[(x,a,z1),(x,e,z2),(x,e,z2-.52),(x,a,z1-.52)],normal=(sign,0,0))
            g.beam(0,TILE,(x,a,z1+.01),(x,e,z2+.01),.231,.123,(1,0,0))
            if steep>.111 and campus:
                x=sign*(w-.141)
                b.beam(9,IRON,(x,a,z1+.936),(x,e,z2+.936),.073,.063,(1,0,0))
                b.beam(9,IRON,(x,a,z1+.491),(x,e,z2+.491),.044,.045,(1,0,0))
                box(b,9,IRON,x,a,z1+.481,.044,.044,.932)
            elif dark:
                x=sign*(w-.37)
                b.beam(59,(.635,.564,.369),(x,a,z1+.009),(x,e,z2+.009),.089,.012,(1,0,0))
        if not dark and j%4==0:
            box(b,9,IRON,0,a,z1-.006,2*w,.035,.024)
    site.put(g,solid=True)
    site.put(b,kind=1)
    site.nav(0,front-run*.5,2*w+4.6,run+.6,None,0,1)
    site.nav(0,front-run*.5,2*w-.626,run,3)
    # Remove crowns intruding into the pedestrian sightline, not just trunks.
    site.nav(0,front-run*.5,(2*w+8.1) if campus else 2*w+5.9,run+1.8,None,None,1)
    plan.stats['access_roads']+=1
    plan.stats['access_metres']+=int(round(run))
    print('road',plan.sites[i][0],round(run,1),round(steep,2))

def connect(plan):
    for i,(title,s) in enumerate(plan.sites):
        if i==1 or i>=6:driveway(plan,i,s)

