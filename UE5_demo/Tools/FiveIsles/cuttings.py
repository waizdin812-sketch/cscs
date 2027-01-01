"""Finish the road cuts where a raised junction joins two different slopes.

The road survey includes the level turn through a T and the grade-limited
exit from that turn. The original hillside predates these last adjustments.
Fit earth to the actual wheel tracks without touching the deck, direction
of traffic, road stations, water, old map or navigation flags.
"""
from math import ceil
import numpy as np
from scipy.spatial import cKDTree
from land import ORIGIN,PITCH,pixel,sample_world

FORKS={
    '36_37':(5440,-199),'silver':(5440,-199),'46_47':(1884,5638),
    'leaf':(1884,5638),'18_22':(-343,-3356),'logyard':(-343,-3356)
}

def buttress(terrain,info,free):
    # At a common crown, blend the fill from both approaches until it
    # meets the side of the road 0.3–0.5 m below the wearing course.
    origins=set(FORKS.values())
    for hub in sorted(origins):
        i,j=pixel(hub)
        v,u=np.mgrid[j-21:j+22,i-21:i+22]
        xy=np.stack([u,v],axis=-1)*PITCH+ORIGIN
        r=np.linalg.norm(xy-hub,axis=-1)
        z=terrain[v,u]
        fill=z.copy()
        for link,point in FORKS.items():
            if point!=hub:continue
            arm=info.links[link]
            span=np.linspace(0.,arm.run,1+ceil(arm.run*5.))
            curve=arm.at(span)
            gap,ix=cKDTree(curve[:,:2]).query(xy)
            lip=curve[ix,2]-.396
            # Keep the fill taper small at existing cut slopes and stop
            # outside the flat section before the first side entrance.
            t=np.clip((gap-arm.edge-2.732)/9.42,.0,1.)
            f=np.clip((r-50.)/18.,.0,1.)
            blend=(1.-t*t*(3.-2.*t))*(1.-f*f*(3.-2.*f))
            fill=np.maximum(fill,z+blend*(lip-z))
        mask=free[v,u]&(r<68.)
        terrain[v[mask],u[mask]]=fill[mask]

def interpolate(arm,step):
    s=np.linspace(.0,arm.run,1+ceil(arm.run/step))
    j=np.clip(np.searchsorted(arm.s,s,side='right')-1,0,len(arm.s)-2)
    t=(s-arm.s[j])/(arm.s[j+1]-arm.s[j])
    v=arm.coords[:,:2]
    right=arm.axes[:,:2]
    # Sample the two flat triangles from roads.band separately. On a
    # tightly bending cambered road a chord across both can miss a lip.
    def band(a,b):
        along=np.linspace(.0,1.,1+ceil(abs(b-a)/step))
        p=v+right*a
        q=v+right*b
        first=np.maximum(1.-along[None,:]-t[:,None],.0)
        last=np.maximum(along[None,:]+t[:,None]-1.,.0)
        x=(p[j,None,:]*first[...,None]+q[j+1,None,:]*last[...,None]
           +q[j,None,:]*(along[None,:,None]-last[...,None])
           +p[j+1,None,:]*(t[:,None,None]-last[...,None]))
        return x
    pts=np.concatenate([band(-arm.edge,-arm.half)[:,:-1],band(-arm.half,arm.half),
                        band(arm.half,arm.edge)[:,1:]],axis=1)
    z=arm.at(s)[:,2]
    return s,pts,z

def excess(terrain,arm,step):
    s,pts,z=interpolate(arm,step)
    x,y=pts.transpose(2,0,1)
    diff=sample_world(terrain,x,y)-z[:,None]
    valid=(x< -1029.)|(y< -1029.)|(x>3077.)|(y>3077.)
    diff[~valid]=-10.
    return s,pts,diff

def trim(terrain,arm,free):
    # Rasterize the actual contact triangle, lower its unlocked vertices
    # by a common amount and recompute after quantization to 20 mm.
    s,pts,diff=excess(terrain,arm,.448)
    peak=diff.max()
    for attempt in range(4):
        mask=diff>-.065
        if not mask.any():break
        uv=(pts[mask]-ORIGIN)/PITCH
        ij=np.floor(uv).astype('i')
        a,b=(uv-ij).T
        beyond=a+b>1.
        tri=np.stack([ij+beyond[:,None],ij+[1,0],ij+[0,1]],axis=1)
        wt=np.stack([abs(1.-a-b),np.where(beyond,1.-b,a),np.where(beyond,1.-a,b)],axis=1)
        u,v=tri.transpose(2,0,1)
        safe=free[v,u]&(wt>.0001)
        mass=(safe*wt).sum(axis=1)
        active=mass>.135
        if not active.any():break
        dz=np.clip(np.divide(diff[mask]+.136,np.maximum(.135,mass)),0.,.86)
        adjustment=np.broadcast_to(dz[:,None],u.shape)
        pick=active[:,None]&safe
        np.minimum.at(terrain,(v[pick],u[pick]),terrain[v[pick],u[pick]]-adjustment[pick])
        diff=sample_world(terrain,pts[:,:,0],pts[:,:,1])-arm.at(s)[:,None,2]
        x,y=pts.transpose(2,0,1)
        diff[(x>=-1029.)&(y>=-1029.)&(x<=3077.)&(y<=3077.)]=-10.
    return peak,float(np.max(diff)),float(s[diff.max(axis=1).argmax()])

def match(info,protected,base,out):
    terrain=base.astype('f')*.02
    free=(protected==0)&info.active&(info.wet==0)&(info.lots==255)
    buttress(terrain,info,free)
    with (out/'conflicts.tsv').open('w') as log:
        for name,r in info.links.items():
            if r.kind=='tube' or name in ('s8','falcon'):continue
            old,new,p=trim(terrain,r,free)
            print(name,*np.round([old,new,p],4),file=log,sep='\t')
            if old>-.066:print('wheel clearance',name,round(old,3),'->',round(new,3),round(p,1))
    work=np.rint(terrain*50.).astype('<i2')
    y,x=np.where(work!=base)
    assert free[y,x].all() and work[y,x].min()>0.
    diff=(work[y,x]-base[y,x])*.02
    print('shoulder vertices',len(x),'cut fill',diff.min(),diff.max())
    with (out/'cutfill.tsv').open('w') as f:
        for j,i,d in zip(y,x,diff):print(i*PITCH+ORIGIN,j*PITCH+ORIGIN,round(d,2),sep='\t',file=f)
    return work
