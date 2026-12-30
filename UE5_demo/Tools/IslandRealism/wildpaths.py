"""Narrow footpaths on steep, otherwise undeveloped headlands.

Distances and elevations are in metres. The edge of a trail is broken up
by irregular verge stones and a shallow drainage dip. The walking line is
kept clear even where the trail meets the first tread of a staircase.
"""
from footbridge import *
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
from region import Local,transform

SHALE=(.301,.296,.258)
AMBER=(.511,.427,.312)
BROWN=(.321,.251,.165)

def survey(p,x,y):
    return float(height(p.h,np.asarray([[x,y]]))[0])

def shape(points,step):
    pts=np.array(points,dtype='f8')
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1))]
    xy=CubicSpline(dist,pts[:,:2],axis=0,bc_type='natural')
    t=np.linspace(.0,dist[-1],max(4,1+int(np.ceil(dist[-1]/step))))
    c=xy(t)
    v=xy(t,1)
    v/=np.linalg.norm(v,axis=1)[:,None]
    n=np.stack((-v[:,1],v[:,0]),axis=-1)
    return c,n,PchipInterpolator(dist,pts[:,2])(t),t

def bounds(c,width,grid=1):
    a,b=np.int32(np.floor((c.min(axis=0)+1024-width)/grid))
    r,d=np.int32(np.ceil((c.max(axis=0)+1024+width)/grid))
    assert a>=0 and b>=0 and r<4096/grid and d<4096/grid
    y,x=np.mgrid[b:d,a:r]
    return np.s_[b:d,a:r],np.stack([x,y],axis=-1)*grid-1024+(.5 if grid==1 else .0)

def mark(p,c,half,cover=False,block=.0):
    win,xy=bounds(c,half+block+3.)
    d,pos=cKDTree(c).query(xy)
    if block>0:
        # Blank the two side slopes, never make a closed loop around a
        # landing or across a branch that has already been surveyed.
        to_end=np.minimum(np.linalg.norm(xy-c[0],axis=2),np.linalg.norm(xy-c[-1],axis=2))
        side=(d<half+block)&(pos>0)&(pos<len(c)-1)&(to_end>half+block+.481)
        side&=~np.isin(p.nav[win],[1,2,3])&(p.road[win]<54)
        p.nav[win][side]=0
    walk=(d<half)
    p.nav[win][walk]=2
    if not cover:p.roofs[win][walk]=0
    p.clear[win][d<half+1.4]=1

def pave(p,name,points,width=2.73,finish=56,seed=7,fit=True,old_edge=False,kerb=True):
    c,n,h,d=shape(points,.377)
    half=width*.5
    length=d[-1]
    assert np.max(np.abs(np.diff(h)/np.diff(d)))<.549,(name,np.max(np.abs(np.diff(h)/np.diff(d))))
    w,world=bounds(c,half+9.,2)
    dr,idx=cKDTree(c).query(world)
    target=h[idx]
    if fit:
        phi=1.-smooth((dr-half-2.14)/5.129)
        # When joining asphalt, leave the previously surveyed carriageway
        # untouched. A retained entrance also keeps its floor and roof.
        hard=(sample(p.road,world)>64)|(sample(p.roof,world)>0)
        if old_edge:hard|=(sample(p.cost,world)==1)
        phi[hard]=.0
        slope=np.abs(np.gradient(h,d))
        target-=.068+.273*smooth((slope[idx]-.045)/.324)
        target-=.127*np.exp(-((dr-half-.705)/.58)**2)
        p.h[w]+=phi*(target-p.h[w])
    mark(p,c,half-.176,block=1.419)
    rng=np.random.default_rng(seed+11431)
    prev=None
    walk=[]
    centre=c[len(c)//2]
    # Use a shallow crown and a chipped, intermittent border. Never
    # disturb the load-bearing edge of an accessible landing.
    o=np.r_[centre,h[len(h)//2]]
    s=Local(p,o,0.)
    g,b=Mesh(),Mesh()
    edge=np.sin(d*.74+seed)*.046+.022*np.cos(1.47*d)
    for j,(q,r,z,l) in enumerate(zip(c,n,h,d)):
        row=np.array([np.r_[q+t*r*(half+edge[j]),z-.034*abs(t)]-o for t in (-1,0,1)])
        if prev is not None:
            # Close the skirt on both sides. It is commonplace to expose
            # a strip of stone on the downhill face after grading.
            for k in (0,1):
                pts=[prev[k],row[k],row[k+1],prev[k+1]]
                g.face(finish,BROWN if finish==56 else SHALE,pts,normal=(.0,.0,1.))
            for k in (0,2):
                a0,a1=prev[k],row[k]
                g.face(0,SHALE,[a0,a1,a1-(.0,.0,.944),a0-(.0,.0,.944)])
                if kerb and rng.random()<.856:
                    t=(r[0],r[1],.0)
                    b.beam(0,tint(AMBER,rng.uniform(.635,1.116)),a0-(.0,.0,.042),a1-(.0,.0,.042),
                           rng.uniform(.147,.237),rng.uniform(.088,.149),t)
        if j%3==0 or j==len(c)-1:walk.append(tuple(row[1]+(0.,0.,.021)))
        prev=row
    s.put(g,10,True);s.put(b,1)
    measured_path(s,'guild_'+name,walk,True)
    p.stats['rural_trail_metres']+=round(length)
    return c

def posts(p,points,marker,side=1):
    import stonecut
    c,n,h,l=shape(points,.54)
    for k in range(0,len(c),24):
        q=c[k]+side*1.867*n[k]
        base=survey(p,*q)
        if abs(base-h[k])>.741:continue
        s=Local(p,(*q,base-.055),atan2(n[k,1],n[k,0]))
        stonecut.post(s,k)
        if not k and marker:named(s.sub(.0,.0,1.974,pi*.5),marker,1.587,.313,'#25423d',material=6,back=True)

def keepoff(p,x,y,r=.788):
    i,j=np.floor(np.array([x,y])+1024).astype(int)
    yy,xx=np.mgrid[-2:3,-2:3]
    keep=(i+xx-1023.5-x)**2+(j+yy-1023.5-y)**2<r*r
    p.nav[j+yy[keep],i+xx[keep]]=0

def retired_paths(p,parts):
    """Retire only surveyed stock walk slabs. Model, material, page and
    pivot must match before the revision is allowed onto any layout."""
    for page,j,model,x,y in parts:
        kind,_,_,items=p.pages[page]
        r=items[j]
        idx,m=r[:2].view('<i4')
        assert idx==model and 0<=idx<p.base and kind==10 and m==7 and np.linalg.norm(r[[9,17]]-(x,y))<.016,(page,j,idx,m)
        for t in (1,2,4):p.revisions[t].append((page,j,idx,m))
