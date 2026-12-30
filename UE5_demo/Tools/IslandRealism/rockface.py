"""Western divide. Weather the two road cuts after the final tread survey.

Distances here are horizontal metres. Road grade, stair treads, porches,
bridges, the town street and the crowns of water drains are fixed points.
The face below the ridge is the collision terrain itself.
"""
from math import pi,atan2,cos,sin
import numpy as np
import cv2
from region import Local,Mesh,sample,height,smooth,sat
from mesh import transform
from functools import lru_cache

def blur(a,r):return cv2.GaussianBlur(a,(0,0),r)

def weather(p):
    x0,x1,y0,y1=-782,-68,152,442
    y,x=np.mgrid[y0:y1:2,x0:x1:2]
    xy=np.stack([x,y],axis=-1)
    h=p.h[(1024+y0)//2:(1024+y1)//2,(1024+x0)//2:(1024+x1)//2]
    old=h.copy()
    bounds=np.s_[y0+1024:y1+1024,x0+1024:x1+1024]
    # The asphalt of the dismantled ramp still occurs in the original
    # ground colour. The protected right of way is the surveyed staircase.
    retired=((x>-227)&(x<-95)&(y>292)&(y<366))|((abs(x+216)<8)&(y>260)&(y<333))
    n=p.nav[bounds]
    # Distances are computed at navigation resolution, then sampled at
    # the actual terrain vertices. Keep both sides of each landing clear.
    keep=(p.roof[bounds]!=0)|(p.roofs[bounds]==1)|((n!=255)&(n!=0))
    stretch=np.repeat(np.repeat(retired,2,0),2,1)
    keep|=(~stretch)&((p.road[bounds]>=47)|(p.cost[bounds]==1)|(p.cost[bounds]==3))
    clearance=cv2.distanceTransform(np.uint8(~keep),cv2.DIST_L2,5)[::2,::2]
    rim=np.minimum.reduce([x-x0,x1-x,y-y0,y1-y])
    fixed=smooth((clearance-2.97)/6.37)*smooth(rim/21.)
    # Width and position of the road cutting change with the two spurs.
    rng=np.random.default_rng(923477)
    def field(dx,dy=None):
        return cv2.resize(rng.standard_normal((int((y1-y0)/(dy or dx))+1,
                       int((x1-x0)/dx)+1),dtype='f'),(h.shape[1],h.shape[0]),interpolation=cv2.INTER_CUBIC)
    def lobe(a,b,s,t):
        return np.exp(-((x-a)/s)**2-((y-b)/t)**2)
    rise=np.hypot(*np.gradient(blur(h,1.4),2.))
    escarpment=smooth((rise-.18)/.79)
    cut=sat(1.64*lobe(-199,296,85.,69.)+1.17*lobe(-308,353,76.,38.))
    gully=field(15.,12.)
    folds=field(48.,29.)
    slide=field(12.,26.)
    rill=field(6.2,11.5)
    grit=field(4.7,4.4)
    mass=blur(old,2.182)
    # Widen the saddle above the stair, then draw its two brows back by
    # different amounts. A lopsided cap avoids a flat-topped extrusion.
    target=old+(mass-old)*(.37+.41*cut)
    target+=(blur(old,5.4)-target)*.36*cut
    target-=lobe(-182,314,22.,17.)*14.28+lobe(-169,252,34.,23.)*6.2
    target-=lobe(-163,285,16.,45.)*4.39
    # Sloping joint surfaces shed scree. Narrow gullies run down the
    # slope within a broad swale, interrupted by hard, inclined beds.
    bedding=(old*.237+.034*x-.041*y+.319*slide)
    relief=1.941*folds+.882*gully+.615*slide+.367*rill+.157*grit
    relief+=.477*np.sin(bedding*3.07)+.672*np.sin(bedding*1.63)
    relief-=np.exp(-((gully+.417*slide+.187*rill)/.431)**2)*2.012
    factor=(.283+.812*cut)*sat(.057+.943*escarpment+.814*lobe(-183,287,22.,34.))
    target+=relief*factor
    # Soften abrupt changes to individual survey samples while keeping
    # the height at the edge of the original path exact.
    step=(target-old)*fixed
    step=step*.626+blur(step,.832)*fixed*.374
    easy=(sample(p.cost,xy)>0)&(rise<.42)&~retired
    step[easy]=np.clip(step[easy],-.162,.162)
    step=np.where((fixed>0.)&(old>18.),step,.0)
    # Approach any immovable shelf with a continuously falling grade.
    # Clamp abrupt changes where a hard mask and a soft one meet.
    w=(clearance>2.97)&(rim>5)&(old>17.)
    for _ in range(7):
        trial=old+step
        tangent=blur(trial,1.16)-trial
        steep=smooth((np.hypot(*np.gradient(trial,2.))-1.11)/1.487)
        step+=np.where(w, (.49*steep+.251*cut)*tangent, .0)
        step[easy]=np.clip(step[easy],-.162,.162)
    h+=np.round(step,2)
    assert np.array_equal(h[clearance<=2.97],old[clearance<=2.97])
    p.stats['west_erosion_samples']=int((abs(h-old)>.182).sum())
    # Cull the root of displaced legacy trees without preventing the new
    # soil, grounded vegetation or distant canopy from following the cut.
    newh,oldh=map(lambda a:cv2.resize(a,(n.shape[1],n.shape[0]),interpolation=cv2.INTER_LINEAR),(h,old))
    growth=p.clear[bounds]
    gradient=np.hypot(*np.gradient(h,2.))
    rooted=[]
    for kind,c,r,rows in p.pages:
        if kind!=4 or c<x0-110 or c>x1+110 or r<y0-110 or r>y1+110:continue
        for record in rows:
            model=record[:1].view('<i4')[0]
            if model>=0:continue
            u,v=record[[9,17]]
            if not (x0<=u<x1 and y0<=v<y1):continue
            i=int(u-x0);j=int(v-y0)
            if growth[j,i] or abs(newh[j,i]-oldh[j,i])<.086:continue
            growth[j,i]=1
            if model in (-1,-2,-4) and gradient[j//2,i//2]<.793 and clearance[j//2,i//2]>4.513:
                rooted.append((float(u),float(v)))
    if rooted:
        z=height(p.h,np.array(rooted))
        for (u,v),top in zip(rooted,z):
            p.instance(int(rng.integers(10,13)),(u,v,top-.293),rng.uniform(0,pi*2.),rng.uniform(5.548,11.52),11)
    p.stats['west_replanted']=len(rooted)
    bedrock(p,rng,xy,h,gradient,clearance,rim,cut,folds,bedding)
    print('west erosion',p.stats['west_erosion_samples'],'displacement',np.round([step.min(),step.max()],2),
          'grade',np.round([np.max(rise),np.max(gradient)],2),'outcrops',p.stats['west_lenses'],'replanted',len(rooted))

@lru_cache(maxsize=30)
def profile(variant):
    # Split granite. Local +Y cuts into the hillside. The shared cross
    # section is bevelled at the nose and breaks away at either end.
    rng=np.random.default_rng(731+variant)
    g=Mesh()
    face=np.array([[-.96,-.211],[-.779,-.77],[-.323,-.93],[.03,-.82],
                   [.41,-.948],[.796,-.65],[.94,-.267],[.82,.48],[-.71,.587]])
    face+=rng.uniform(-.086,.086,face.shape)
    dip=rng.uniform(-.241,.171)
    joints=rng.uniform(-.112,.112,len(face))
    colour=np.multiply((.079,.084,.073),rng.uniform(.571,1.239))
    highlight=rng.uniform(.863,1.14,len(face))
    lower=None
    first=g.start(10)
    for k,(e,s,offset,f) in enumerate(((-.92,.66,.229,.41),(-.47,.936,.009,.82),
                      (.292,1.,-.011,1.),(.539,.955,.125,1.13),(.843,.659,.23,1.16))):
        row=[]
        for j,((u,v),fault) in enumerate(zip(face,joints)):
            a=u*s+rng.uniform(-.044,.044)
            d=v*s+offset+rng.uniform(-.071,.071)
            z=e+fault+dip*a+d*.163+rng.uniform(-.08,.08)
            row.append((a,d,z))
        if lower is None:g.face(10,colour*.35,row,normal=(0.,0.,-1.))
        else:
            for j in range(len(row)):
                tint=colour*highlight[j]*f
                g.face(10,tint,[lower[j-1],lower[j],row[j],row[j-1]])
        lower=row
    for j in range(len(row)):
        g.face(10,colour*1.094,[row[j-1],row[j],(.0,.11,.935)],normal=(.0,.0,1.))
    g.curve(10,first,.878)
    return g

def bedrock(p,rng,xy,h,grade,clearance,rim,cut,folds,bedding):
    shapes=[]
    for j in range(22):
        ((mat,v,f),)=tuple(profile(j).arrays())
        shapes.append(p.intern(v,f))
    density=smooth((grade-.531)/1.126)*(.092+.294*cut)
    density*=.106+1.24*smooth((folds+.186+.863*np.sin(1.287*bedding))/1.03)
    exposed=(clearance>3.68)&(rim>9)&(h>19.81)&(rng.random(h.shape)<density)
    gy,gx=np.gradient(blur(h,1.172),2.)
    taken=0
    for j,i in zip(*np.nonzero(exposed)):
        u,v=xy[j,i]
        a=atan2(gy[j,i],gx[j,i])-pi*.5+rng.uniform(-.239,.239)
        distance=clearance[j,i]
        scale=min((distance-1.852)/1.957,rng.uniform(1.361,3.656)*min(1.46,grade[j,i]))
        length=scale*rng.uniform(.847,1.433)
        width=scale*rng.uniform(.283,.657)
        thickness=scale*rng.uniform(.224,.654)
        depth=width*rng.uniform(.293,.686)
        t=transform((u-depth*sin(a),v+depth*cos(a),h[j,i]-.115*thickness),a,(length,width,thickness))
        shade=rng.uniform(.461,.984)*(.861+.24*sin(a+.81)+.1*cos(bedding[j,i]))
        # Keep the large ledges collidable. Chips immediately below them
        # belong to the same distant outline and share a common material.
        p.record(int(rng.choice(shapes)),10,t,10,True,(shade*1.061,shade,shade*.899),False)
        taken+=1
        if rng.random()<.248 and grade[j,i]<1.583 and distance>6.1:
            dy=.417*width
            z=h[j,i]+thickness*.528
            p.instance(int(rng.choice([2,3,16])),(u+dy*sin(a),v-dy*cos(a),z-.244),
                       rng.uniform(.0,2.*pi),rng.uniform(.49,1.027),1)
    p.stats['west_lenses']=taken
