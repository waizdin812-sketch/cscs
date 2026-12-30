"""Short fixed bridges and graded roads beyond the original shoreline.

All centreline coordinates supplied by the district are local in metres.
Preserve the rolling crossfall of an existing road at a T-junction.
"""
from math import atan2,ceil
from scipy.spatial import cKDTree
from interchange import *
from region import smooth
import motorway,yards
from porttown import trace
from wirework import ZINC_GRAY

RIM=(.392,.414,.39)
GIRDER=(.198,.242,.24)
STONEWORK=(.402,.389,.341)
BEACON=(.84,.446,.063)
RAIL=(.068,.142,.159)

def foundation(s,r,top=-1.36):
    p=s.scene
    level=float(height(p.h,s.origin[None,:2])[0])
    bottom=min(-1.,level-s.origin[2])-.7
    if bottom>=top-2.138:return
    # A lower paired dolphin protects either column where ships can pass.
    g,b=Mesh(),Mesh()
    for sign in (-1,1):
        y=r*.51*sign
        tube(g,0,STONEWORK,(0.,y,bottom),(0.,y,top-1.171),.821,10,.709)
        if level<.02:
            lo=-s.origin[2]
            tube(g,0,RIM,(0.,y,lo-1.367),(0.,y,lo+.741),1.472,10,1.304)
            for i in range(4):
                z=lo+.042+i*.183
                tube(b,69,BLACK if i%2 else BEACON,(0.,y,z),(0.,y,z+.149),1.404,10)
        box(g,0,STONE,0.,y,top-.214,1.638,1.342,.448)
        box(b,68,IRON,0.,y,top+.019,1.461,1.161,.115)
        for j in (-1,1):
            g.beam(0,RIM,(0.,y,max(top-4.373,bottom)),(0.,y+j*r*.193,top-1.116),1.091,.654,(1,0,0))
    box(g,0,STONEWORK,0.,0.,top-.973,1.893,r*1.715,1.123)
    box(b,68,GIRDER,0.,0.,top-.714,1.927,r*1.691,.236)
    s.put(g,10,True);s.put(b,11)
    p.stats['coastal_piers']+=1

def carve(s,xy,z,span,margin=9.,join=False):
    from causeways import window
    p=s.scene
    local=s.local(xy)
    h,scene,_,_=window(s,(*[float(v)for grid in local.T for v in (grid.min(),grid.max())],),margin+span)
    t=cKDTree(xy)
    dist,idx=t.query(scene)
    influence=1.-smooth((dist-span-1.57)/(margin-1.57))
    if join:
        run=np.linalg.norm(scene-xy[-1],axis=2)
        influence*=smooth((run-2.74)/5.71)
    influence[(sample(p.roof,scene)>0)|(sample(p.road,scene)>73)]=0.
    cut=np.maximum(0.,h-z[idx]+.284)*influence
    h-=cut
    p.stats['approach_cut']+=int((cut>.036).sum())

def bridge(s,name,points,span=12.,join=False,bridge=False,cut=9.,pedestrians=True,formed=False):
    p=s.scene
    controls=np.array([s.sub(*q).origin for q in points])
    path,tangent,along=motorway.road_samples(controls,2.561)
    ends=np.minimum(along,along[-1]-along)
    r=span*.5
    lane=r-1.847
    left=motorway.left(tangent)
    roll=np.zeros(len(path))
    if join:
        pos=path[-1,:2]
        a,m,b=height(p.h,[pos-r*left[-1],pos,pos+r*left[-1]])
        roll=np.clip((b-a)/span,-.042,.042)*smooth((16.-ends)/14.)*smooth(along/10.)
        approach=max(m,a+roll[-1]*r,b-roll[-1]*r)+.052
        path[:,2]+=(approach-path[-1,2])*smooth((23.-along[-1]+along)/23.)
    grade=np.max(np.abs(np.diff(path[:,2])/np.diff(along)))
    print('causeway',name,'length',round(along[-1],1),'grade',round(float(grade),3))
    assert grade<.135,(name,grade)
    if not (bridge or formed):
        from causeways import embankment
        embankment(s,name,path,r,join)
    if cut:carve(s,path[:,:2],path[:,2],r,cut,join)
    def loc(j,x=.0,z=.0):
        b=path[j]+np.r_[left[j]*x,z+roll[j]*x]
        return Local(p,b,atan2(tangent[j,1],tangent[j,0]))
    # The route cost belongs to the traffic surface overhead. Columns do
    # not cut holes in that surface in the 2-D navigation survey.
    n=len(path)-1
    if bridge:
        for i in range(6,n-2,9):foundation(loc(i),r)
    for start in range(0,n,10):
        stop=min(n,start+10)
        tile=Local(p,path[(start+stop)//2],0.)
        deck,parapet,b,d=Mesh(),Mesh(),Mesh(),Mesh()
        def at(i,x,h=.0):
            return path[i]-tile.origin+np.r_[left[i]*x,h+roll[i]*x]
        for j in range(start,stop):
            step=along[j+1]-along[j]
            t=loc(j)
            footprint(t,step*.5,0.,step+.531,span,1,0,1)
            # t.X follows traffic. Mark the outer strips for walkers.
            for a in (-1,1):footprint(t,step*.5,a*(r-.936),step+.468,1.797,2)
            def ribbon(g,m,c,x1,z1,x2,z2,normal=(0.,0.,1.)):
                g.face(m,c,[at(j,x1,z1),at(j+1,x1,z1),at(j+1,x2,z2),at(j,x2,z2)],normal=normal)
            def patch(g,m,c,x,width,z):
                ribbon(g,m,c,x-width*.5,z,x+width*.5,z)
            depth=.473 if bridge else .486
            patch(deck,8,ASPHALT,.0,span,.0)
            # A recessed half-width tongue under every mesh page seam.
            if j==start or j==stop-1:
                for i in ([j]if j==start else [])+([j+1]if j==stop-1 else []):
                    edge=np.r_[tangent[i]*.167,0.]
                    l,q=at(i,-r,-.023),at(i,r,-.023)
                    deck.face(68,IRON,[l-edge,q-edge,q+edge,l+edge],normal=(0.,0.,1.))
            if bridge:ribbon(b,0,STONEWORK,-r,-depth,r,-depth,(0.,0.,-1.))
            curb=.119*smooth(min(ends[j],ends[j+1])/6.5)
            for a in (-1,1):
                outer=(*left[j]*a,0.)
                ribbon(b,0,STONEWORK,r*a,-depth,r*a,.015,outer)
                if curb>.001:
                    patch(deck,52,yards.PAVEMENT,(lane+.9235)*a,1.847,curb)
                    ribbon(deck,0,RIM,a*lane,.0,a*lane,curb,(*(-a*left[j]),0.))
                    patch(d,0,STONEWORK,(lane+.105)*a,.206,curb+.005)
                    b.beam(68,TRIM_STEEL,at(j,(lane+.967)*a,curb+.002),
                           at(j,(r-.045)*a,curb+.002),.019,.012,(0,0,1))
                if bridge:
                    for v in (-1,1):
                        x=a*.51*r+.717*v
                        ribbon(b,0,STONEWORK,x,-1.317,x,-depth,(*left[j]*v,0.))
                    ribbon(b,0,STONEWORK,r*.51*a-.717,-1.317,r*.51*a+.717,-1.317,(0.,0.,-1.))
                if min(ends[j:j+2])>7.93:
                    if bridge:
                        u=a*(r-.137)
                        for high in (.457,1.244):
                            parapet.beam(68,RAIL,at(j,u,high),at(j+1,u,high),.108,.079,(0.,0.,1.))
                        b.beam(68,ZINC_GRAY,at(j,u,.821),at(j+1,u,.821),.037,.057,(0.,0.,1.))
                        for k in range(10):
                            pos=at(j,u,.136)*(1-k*.1)+at(j+1,u,.136)*k*.1
                            if k==0:
                                b.box(68,RAIL,pos+(0,0,.574),(.123,.137,1.142))
                                b.box(68,BRUSH,pos+(0,0,.063),(.213,.223,.153))
                            elif k:
                                d.box(68,ZINC_GRAY,pos+(0,0,.691),(.019,.019,.889))
                    elif j%5==0 and min(ends[j:j+2])>13.:
                        # Low reflective edge marker at the end of the footpath.
                        pos=at(j,a*(r-.213),curb)
                        b.box(69,MILK,pos+(0,0,.371),(.095,.129,.742))
                        b.box(69,IRON,pos+(0,0,.593),(.099,.137,.192))
                        d.box(69,BEACON,pos+(0,0,.622),(.101,.138,.065))
                    patch(d,59,MILK,a*(lane-.253),.123,.019)
                    patch(d,59,BEACON,a*.112,.11,.018)
                if j%11==6 and ends[j]>8.:
                    # Shade alternate sides of the street; poles are kept
                    # against the rail, outside the clear pavement width.
                    pos=loc(j,a*(r-.547),.125)
                    if a==1:lamp(pos,1,1.351)
                    else:lamp(pos.sub(0,0,0,pi),1,1.351)
            if bridge and j%9==2 and ends[j]>8.:
                b.beam(68,IRON,at(j,-lane,.006),at(j,lane,.006),.014,.128,(0,0,1))
        tile.put(deck,10,True)
        if bridge:tile.put(parapet,10,True)
        tile.put(b,11);tile.put(d,1)
    def line(x,h):return [(*s.local(path[i,:2]+x*left[i]),path[i,2]+h+x*roll[i]-s.origin[2])for i in range(n+1)]
    trace(s,name,line(.0,.03))
    if pedestrians:trace(s,name+'_walk',line(lane+.781,.118))
    p.stats['coastal_road_m']+=round(along[-1])
    return path

TRIM_STEEL=(.153,.173,.179)
def connections(p):
    s=p.sites[3][1]
    h=p.sites[2][1].origin[2]-s.origin[2]+.04
    # Jiankou and the airport share an exact 12m approach. Keep the
    # easing at each end off the cross streets at the two terminals.
    bridge(s,'airport_bridge',[(-48.,87.713,.039),(-48.,99.,.055),(-48.,126.,1.436),
       (-48.,171.,5.278),(-48.,309.,17.122),(-48.,343.,20.057),(-48.,370.,h-.211),(-48.,382.31,h)])
    bridge(s,'rail_bridge',[(-48.,-88.71,.038),(-48.,-103.,.026),(-40.421,-134.,-.123),
            (-25.381,-164.166,-.224),(-3.12,-189.117,-.706),(10.38,-202.419,-1.157)],join=True)
    yards.lane(s.sub(-48.,-.53,0.,pi*.5),177.31,11.992,.039,
               cutouts=[(-44.31,5.671),(-75.59,3.61),(53.22,5.197),(14.384,4.312)])
    trace(s,'station_parkway',[(-48.,-91.73,.061),(-48.,91.61,.061)])
    yards.post(s.sub(-41.268,69.84,.091,-pi*.5),'北湾机场    ↑','NORTH BAY   /   0.4 km')
    yards.post(s.sub(-54.741,-69.84,.096,pi*.5),'环岛公路    ↑','ISLAND ROAD    /    0.2 km')
