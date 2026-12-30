"""Small public gardens and shelters for existing paved squares.

Local X follows the kerb. The origin is the centre of the planting bed
at the level of the surrounding pavement. All dimensions in metres.
"""
from wildpaths import *
import publicworks,yards
from functools import lru_cache

SHADE=(.082,.132,.122)
CHALK=(.492,.436,.355)
BOUGH=(.246,.124,.059)
WET=(.097,.063,.032)
CHIP=(.429,.421,.371)
BRASS=(.479,.39,.141)
MOSS=(.144,.228,.086)
SLATE=(.177,.198,.19)
MAST=(.105,.132,.127)
CANVAS=(.671,.642,.534)

@lru_cache(maxsize=128)
def curb(length,width,h,style):
    """Long planted island with stone nosing round both ends. Curves
    are individually jointed, with short drain slots low on the front."""
    a,b=(length-width)*.5,width*.5
    n=max(2,int(np.ceil(a*2./1.37)))
    pts=[]
    for sign in (-1,1):
        for j in range(n):
            pts.append((sign*a*(2.*j/n-1.),-sign*b))
        for k in range(12):
            theta=pi*(k/12.-.5)
            pts.append((sign*(a+b*cos(theta)),sign*b*sin(theta)))
    g,m,d=Mesh(),Mesh(),Mesh()
    mat=1 if style==1 else 0
    body=[CHIP,BOUGH,SLATE,CHALK][style]
    for j,(pt,end) in enumerate(zip(pts,pts[1:]+pts[:1])):
        x,y=pt;u,v=end
        dx,dy=u-x,v-y
        L=(dx*dx+dy*dy)**.5
        face=(dy/L,-dx/L,.0)
        g.face(mat,body,[(x,y,-.091),(u,v,-.091),(u,v,h),(x,y,h)],normal=face)
        g.face(36,WET,[(x,y,h-.062),(u,v,h-.062),(.0,.0,h-.062)],normal=(.0,.0,1.))
        m.beam(0,tint(CHALK if style!=2 else SLATE,.882+.14*abs(sin(j*11.537))),
               (x+.006*dx/L,y+.006*dy/L,h),(u-.006*dx/L,v-.006*dy/L,h),.239,.106,face)
        m.beam(0,tint(body,.78),(x,y,.054),(u,v,.054),.061,.158,face)
        if j%4==0 and L>.639:
            for dz in (.092,.168):
                start=((x+u)*.5+.037*face[0],(y+v)*.5+.037*face[1],dz)
                tube(d,68,MAST,start,(start[0]+.042*face[0],start[1]+.042*face[1],dz),.033,7)
    return g,m,d

def bed(s,length,width,key,h=.38,trees=None,style=0,bloom=True):
    """The caller may supply a list of pre-existing trees on the spine.
    Pass zero to keep a sight line free of canopies."""
    assert length>width+.19 and width>1.17 and h>.249
    g,m,d=curb(length,width,h,style%4)
    s.put(g,10,True);s.put(m,11);s.put(d,3)
    rng=np.random.default_rng(10181+key%65521)
    n=round(length/6.31) if trees is None else trees
    for j in range(n):
        x=length*((j+.5)/n-.5)+rng.uniform(-.49,.49)
        v=rng.uniform(-.137,.137)*width
        s.plant((10,11,12,11)[(j+key)%4],x,v,h-.132,rng.uniform(4.715,7.449),rng.random()*6.28,11)
    a,rad=(length-width)*.5,width*.5-.291
    for j in range(round(length*1.612)):
        x=(length-.634)*((j+.5)/(round(length*1.612))-.5)
        r=(max(.041,rad*rad-max(.0,abs(x)-a)**2))**.5
        y=r*rng.uniform(-.539,.611)
        k=(4,3,16,5,4,2,6,16)[(key+j*3)%8]
        s.plant(k,x,y,h-.114,rng.uniform(.438,.869)*min(1.,width*.526),rng.random()*6.28,1)
        if width>2.41:
            s.plant([16,3,5,6,2][(key+j)%5],x+.073,.729*r*(1 if j%2 else -1),
                h-.081,rng.uniform(.341,.61),rng.random()*6.28,1)
        if bloom and (j%2 or width<2.5):
            s.sub(x,-r*.796,h-.08,rng.random()*6.28).put(publicworks.petal((key+j//5)%5),3)
    footprint(s,.0,.0,length+.22,width+.33,0,0,1)
    s.scene.stats['planted_kerbs']+=1

def shade(s,n,style=0,vines=True):
    """Timber lattice on steel feet, pitched cross bars and side cables.
    Open at both ends. A 2.56 m path passes down the centre."""
    c=(BOUGH,SLATE,SHADE,CHIP)[style%4]
    g,b,d=Mesh(),Mesh(),Mesh()
    step=3.91
    span=n*step
    for j in range(n+1):
        x=j*step-span*.5
        for side in (-1,1):
            y=side*1.871
            box(g,0,CHIP,x,y,.164,.504,.511,.366)
            box(g,68,MAST,x,y,.423,.282,.317,.319)
            box(g,4,c,x,y,1.941,.209,.261,2.993)
            for dz in (.371,.513):
                tube(d,68,BRASS,(x,y-.182,dz),(x,y+.182,dz),.025,7)
            h=3.388
            b.beam(4,c,(x,y,2.457),(x,y-side*.871,3.312),.161,.164,(1.,.0,.0))
            if j<n:
                b.beam(4,c,(x,y,2.542),(x+.864,y,3.197),.163,.129)
                b.beam(4,c,(x+step,y,2.542),(x+step-.864,y,3.197),.163,.129)
                for z in (3.072,3.517):
                    box(b,4,c,x+step*.5,y,z,step+.042,.157,.17)
                if vines:
                    for k in range(5):
                        t=x+.221+.807*k
                        s.plant(16 if k%2 else 4,t,y-.049,3.487,.517+.181*sin(t),t*2.,1)
            if j%2==1:
                box(b,68,MAST,x,y-side*.16,2.391,.171,.213,.487)
                box(b,67,CANVAS,x,y-side*.22,2.379,.179,.121,.37)
            footprint(s,x,y,.781,.777,0)
        box(g,4,c,x,.0,3.302,.181,4.594,.245)
        if j==n:continue
        for k in range(8):
            u=x+step*(k+.5)/8.
            box(b,6,tint(c,1.184+.115*sin(k*3.27)),u,.0,3.641,.129,4.339,.172)
        if (j+style)%2==0:
            for dy in (-1.333,.0,1.333):
                box(d,68,MAST,x+step*.5,dy,3.559,step,.044,.058)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    s.scene.stats['garden_shelters']+=1

@lru_cache(maxsize=6)
def fountain(model):
    g,d=Mesh(),Mesh()
    tube(g,68,SLATE,(.0,.0,.0),(.0,.0,.111),.344,12)
    tube(g,68,SHADE,(.0,.0,.056),(.0,.0,1.486),.172,11)
    tube(d,68,CHIP,(.0,.0,1.442),(.0,.0,1.571),.196,11,.112)
    for j in range(7):
        box(d,68,SLATE,.0,-.175,1.013+.041*j,.119,.053,.017)
    for sign,z in ((1,.93),(-1,.638)):
        x=sign*.448
        tube(g,68,SLATE,(.0,.0,z-.163),(x,.0,z-.154),.073,8)
        tube(g,68,BRUSH,(x,.0,z-.193),(x,.0,z),.133,12,.274)
        tube(d,22,CHALK,(x,.0,z),(x,.0,z+.021),.268,14)
        tube(d,68,MAST,(x,.0,z+.014),(x,.0,z+.033),.039,8)
        tube(d,68,BRUSH,(.223*sign,.0,z-.016),(.223*sign,.0,z+.166),.039,8)
        tube(d,68,BRUSH,(.223*sign,.0,z+.149),(.342*sign,.0,z+.149),.034,8)
        tube(d,69,(.046,.225,.317),(.187*sign,-.116,z+.101),(.193*sign,-.072,z+.101),.041,8)
    return g,d

def drink(s):
    g,b=fountain(0)
    s.put(g,10,True);s.put(b,3)
    footprint(s,.0,.0,1.412,.615,0)
    sound(s,'Spray',.0,.0,.779,4.37,.14,1.711,gap=(9.,24.),pitch=1.153)

