"""Blackwater cypress basin and the boardwalk into the abandoned village.
The pool is perched above the eastern shore. Regrade the actual two-metre
island heightfield, including dry banks on the downhill side.
"""
from gardencourt import *
from region import smooth,sat
from causeways import coast_noise
from acoustics import post as sound
from stagwood import plant,radial,BARK,LICHEN,DEAD,CHAR
from porttown import trace
from math import ceil
import stagwood

OXBOW=(700.,838.,10.35)
PEAT=(.059,.053,.038)
MIRE=(.109,.101,.067)
SLICK=(.027,.041,.034)
LICHEN_BROWN=(.171,.151,.079)
ROTTEN=(.124,.091,.054)
ROPE=(.217,.177,.084)
IRON_OXIDE=(.212,.082,.039)
WASH=(.205,.211,.177)
CHARCOAL=(.029,.033,.031)
DOCK=.297
PLATFORM=.676
# Walking in from the south. First sample follows the island road.
LEAD=[(-8.,125.,2.51),(-8.,108.,1.718),(-11.721,92.61,.861),
      (-11.721,81.47,.601),(-5.127,74.938,.483),(-4.731,60.173,.36),
      (-16.168,48.216,DOCK),(-16.168,37.341,DOCK),(-9.57,28.492,DOCK),
      (-9.57,18.,DOCK),(-3.317,12.346,.601),(-3.317,4.,PLATFORM)]
CROSS=[(-25.,.0,PLATFORM),(-16.,.0,PLATFORM),(.0,.0,PLATFORM),
       (12.,.0,PLATFORM),(20.786,.0,PLATFORM)]
PIER=[(20.786,0.,PLATFORM),(26.841,1.39,DOCK),(31.812,2.519,DOCK),
      (42.54,4.953,.247),(49.21,6.541,.151)]
RETURN=[(-24.72,.0,PLATFORM),(-34.58,-2.836,.409),(-43.11,-11.537,.376),
        (-43.11,-35.837,.322),(-25.634,-44.931,.288),(-13.831,-43.238,.396),
        (-8.62,-35.633,.534),(-8.62,-26.,PLATFORM)]
BACK=[(-8.62,-26.,PLATFORM),(5.97,-26.,PLATFORM),(15.836,-18.17,PLATFORM),
      (20.786,-8.26,PLATFORM),(20.786,.0,PLATFORM)]
BRANCH=[(-3.317,4.,PLATFORM),(-3.317,.0,PLATFORM),(-3.317,-14.,PLATFORM),
        (-8.62,-19.737,PLATFORM),(-8.62,-26.,PLATFORM)]
VILLAGE=[(-14.637,-9.15,11.27,13.024), (8.928,-9.562,11.307,13.213),
          (7.711,9.014,10.471,11.481),(-21.7,8.117,8.981,9.34),
          (-20.1,-24.74,13.112,10.257)]
TRAILS=(LEAD,CROSS,PIER,RETURN,BACK,BRANCH)
def boundary(x,y):
    # Irregular landward side, with a separate dark inlet behind the wharf.
    u=(x+7.84)/79.741
    v=(y+2.74)/97.711
    return ((np.hypot(u,v)-1.)*79.+3.7*np.sin(.113*x-.029*y)+4.6*np.cos(.077*y+.017*x)
           +1.39*np.cos(.261*x+.136*y)+.71*np.cos(.049*y-.473*x))
def aisle(x,y):
    out=np.full_like(x,1.e5,dtype=float)
    for line in TRAILS:
        for (a,b,h),(u,v,k) in zip(line,line[1:]):
            t=sat(((x-a)*(u-a)+(y-b)*(v-b))/((u-a)**2+(v-b)**2))
            out=np.minimum(out,np.hypot(x-a-(u-a)*t,y-b-(v-b)*t))
    for a,b,w,d in VILLAGE:out=np.minimum(out,pad(x,y,a-w*.5,a+w*.5,b-d*.5,b+d*.5))
    return out

def datum(s):
    points=list(LEAD)
    x,y,z=points[0]
    points[0]=x,y,height(s.scene.h,np.array([s.xy(x,y)]))[0]-s.origin[2]+.068
    return points

def bank(p):
    s=Local(p,OXBOW,.0)
    z=OXBOW[2]
    h,xy,x,y=window(s,(-132,122,-135,132))
    # A silt bottom with patches of dry, slightly raised humus.
    rim=boundary(x,y)
    n,w=coast_noise(x.shape,52935,(36.,15.,6.,3.41))
    track=aisle(x,y)
    bed=-.443+.611*n+.284*w+.11*np.sin(x*.194+y*.237)
    bed+=.427*smooth((x*-1.-21.)/32.)+.171*np.cos(y*.31+x*.5)
    bed=np.clip(bed,-1.034,.755)
    bed=bed*smooth((track-1.8)/1.731)-.466*(1.-smooth((track-1.8)/1.731))
    lip=.84+.139*np.sin(x*.117)+n*.294+.106*w
    basin=bed*(1.-smooth((rim+7.5)/10.1))+lip*smooth((rim+7.5)/10.1)
    # The raised bank buries the water mesh before the slope falls away to sea.
    weight=1.-smooth((rim-6.021)/24.737)
    weight[(sample(p.road,xy)>39)|(sample(p.roof,xy)>0)]=0.
    h+=weight*(z+basin-h)
    start=datum(s)
    for (x0,y0,z0),(x1,y1,z1) in zip(start[:5],start[1:6]):
        f=sat(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2))
        r=np.hypot(x-x0-f*(x1-x0),y-y0-f*(y1-y0))
        limit=z+z0+f*(z1-z0)-.216
        h-=np.maximum(.0,h-limit)*(1.-smooth((r-2.473)/3.661))*smooth((125.-y)/3.741)
    # Remove trees in the new basin only, without erasing the old forest or
    # paving on the approach. Track geometry is inserted after this step.
    iy,ix=np.mgrid[-129:129,-119:119]
    pts=np.stack((ix,iy),axis=-1)+s.origin[:2]+.5
    j,i=np.moveaxis(np.asarray(pts[...,::-1]+1024,int),-1,0)
    d=boundary(ix+.5,iy+.5)
    sel=(d<16.)&(p.road[j,i]<38)&(p.roof[j,i]==0)
    p.clear[j[sel],i[sel]]=1
    p.roofs[j[sel],i[sel]]=0
    levels=height(p.h,pts)
    wet=sel&(levels<z+.029)
    dry=sel&~wet
    p.nav[j[wet],i[wet]]=0
    p.nav[j[dry],i[dry]]=4
    p.stats['marsh_water_m2']=int(wet.sum())
    mud(s,h,xy,x,y,rim,n)
    print('blackwater survey dry',int(dry.sum()),'wet',int(wet.sum()),'road',start[0])

def mud(s,h,xy,x,y,rim,n):
    # Retain the same diagonal as the live landscape through each patch.
    # A separate thin organic skin gives the banks a different roughness.
    p=s.scene
    level=OXBOW[2]
    h2=p.orig[((xy[:,:,1]+1024)//2).astype(int),((xy[:,:,0]+1024)//2).astype(int)]
    terrain=h2+np.rint((h-h2)*100.)*.01
    water_faces=0
    step=12
    for k in range(0,len(x)-1,step):
        for j in range(0,x.shape[1]-1,step):
            t=s.sub(x[k,j]+12.,y[k,j]+12.)
            b=Mesh()
            for v in range(k,min(k+step,len(x)-1)):
                for u in range(j,min(j+step,x.shape[1]-1)):
                    if rim[v,u]>15.74:continue
                    keys=[(v,u),(v,u+1),(v+1,u+1),(v+1,u)]
                    xyz=np.array([[x[a,q]-x[k,j]-12.,y[a,q]-y[k,j]-12.,terrain[a,q]-level]for a,q in keys])
                    if rim[v,u]<6.821 and xyz[:,2].min()<.18:
                        b.face(72,SLICK,xyz*[1.,1.,.0],normal=(0,0,1))
                        water_faces+=1
                    if xyz[:,2].max()<-.19:continue
                    c=tint(MIRE if n[v,u]>.184 else PEAT,1.+.213*n[v,u])
                    xyz[:,2]+=.014
                    if rim[v,u]>8.:xyz[:,2]-=.027*(rim[v,u]-8.)
                    for tri in ([0,1,3],[3,1,2]):
                        b.face(36,c,xyz[tri],normal=(0.,0.,1.))
            t.put(b,11)
    p.stats['marsh_water_faces']=water_faces

@lru_cache(maxsize=6)
def reeds(k):
    g=Mesh()
    rng=np.random.default_rng(k+6725)
    for j in range(18):
        h=rng.uniform(.263,.914)
        a=j*2.412
        base=radial(a,rng.uniform(.0,.441),-.118)
        thick=radial(a-.621,.021)
        guide=base+radial(a,.071,h*.61)
        tip=base+radial(a,rng.uniform(.071,.394),h)
        c=tint(LICHEN_BROWN if j%2 else LICHEN,.68+.24*sin(k+j))
        g.face(59,c,[base,guide+thick,tip,guide-thick])
        if j in (0,7,13):
            p=tip+radial(a,.018,.172)
            tube(g,59,c,base,p,.008,4)
            tube(g,6,CHAR,p,p+radial(a,.042,.183),.026,5,.019)
    return g

def grove(p):
    s=Local(p,OXBOW,.0)
    rng=np.random.default_rng(283729)
    candidates=rng.uniform([-103.,-116.],[88.,110.],(3350,2))
    x,y=candidates.T
    world=candidates+s.origin[:2]
    bed=height(p.h,world)-OXBOW[2]
    delta=boundary(x,y)
    far=aisle(x,y)
    live=[]
    for j in np.flatnonzero((delta<10.)&(far>4.1)&(sample(p.road,world)<39)):
        q=candidates[j]
        space=4.31+1.44*sin(.074*x[j]-.031*y[j])
        if live and np.min(np.linalg.norm(np.array(live)-q,axis=1))<space:continue
        live.append(q)
        plant(s.sub(*q,bed[j]-.087,rng.uniform(.0,6.28)),int(rng.integers(0,12)),True)
        if len(live)>=421:break
    for j in np.flatnonzero((delta<6.)&(far>1.934)&(bed>-.241)&(bed<.52)):
        s.sub(x[j],y[j],bed[j]-.054,1.232*j).put(reeds(j%6),3)
    p.stats['marsh_trees']=len(live)
    for x,y in [(-18.,78.),(25.,42.),(-32.,33.),(12.,-7.),(-33.,-10.),(18.,-30.),(49.,-22.),(3.,-72.)]:
        sound(s,'Croak',x,y,.227,46.,.337,8.,gap=(13.,44.),pitch=.914+.118*sin(x))
        sound(s,'Pool',x+.983,y-4.179,.048,24.,.202,4.,gap=(7.,23.))
    sound(s,'Hawser',48.527,8.321,.746,23.,.214,2.,gap=(31.,74.),pitch=.783)
    sound(s,'Trestle',-28.,-.371,.741,33.,.272,6.,gap=(22.,57.))

def basin(p):
    bank(p)
    grove(p)
