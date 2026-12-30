"""Pedestrian entrances, boundary metalwork and planting in metre coordinates."""
from interchange import *
from region import smooth
from porttown import trace
from causeways import window,pad
from functools import lru_cache
import yards

SANDSTONE=(.579,.499,.357)
GRANITE=(.214,.232,.241)
LINDEN=(.131,.219,.067)
LEAF=(.042,.148,.068)
RAIL=(.047,.074,.081)
COPPER=(.541,.296,.102)
HONEY=(.938,.675,.303)
FILL=(.139,.094,.052)
PETALS=[(.853,.631,.141),(.77,.157,.23),(.916,.887,.715),(.527,.258,.69),(.86,.317,.031)]

def ground(s,x1,x2,y1,y2,margin=13.):
    p=s.scene
    h,xy,u,v=window(s,(x1,x2,y1,y2),margin+3.)
    distance=pad(u,v,x1-1.5,x2+1.5,y1-1.5,y2+1.5,2.41)
    # Do not lift the pavements on the opposite side of the street.
    protect=(sample(p.road,xy)>45)|(sample(p.roof,xy)!=0)|(sample(p.clear,xy)>0)
    w=1.-smooth(distance/margin)
    w[protect&(distance>1.)]=0.
    h+=w*(s.origin[2]-.034-h)
    footprint(s,.5*(x1+x2),.5*(y1+y2),x2-x1,y2-y1,4,0,1)

def walkin(s,name,front,road,width=9.3,drive=False,crest=None):
    """Sample the existing verge on both sides. Join the gate to it across
    the berm with a level landing that can be walked in both directions."""
    p=s.scene
    start=s.sub(.0,road)
    assert road<front
    u=np.linspace(-width*.5,width*.5,2*ceil(width/3.3)+1)
    v=np.linspace(road,front+.463,ceil((front-road)/1.279)+1)
    h,xy,x,y=window(s,(-.5*width,.5*width,road,front),8.)
    def z(u,v):
        world=s.origin[:2]+np.stack((u,u*0.+road),-1)@s.rot
        q=height(p.h,world)
        return q+smooth((v-road)/(front-road))*(s.origin[2]-.034-q)
    blend=1.-smooth((abs(x)-width*.5-1.45)/4.32)
    h+=(z(x,y)-h)*blend*smooth((y-road+2.241)/2.396)*smooth((front-y+3.13)/2.451)
    X,Y=np.meshgrid(u,v)
    scene=s.origin[:2]+np.stack((X,Y),-1)@s.rot
    zz=height(p.h,scene)-s.origin[2]+.075
    # Some streets have a raised crossing slab separate from the
    # height survey. Fair the access over the measured slab on both sides.
    if crest:
        begin,end,rise=crest
        zz+=rise*smooth((Y-road)/begin)*(1.-smooth((Y-road-end)/6.73))
    zz[-1]=.069
    g,b=Mesh(),Mesh()
    for j in range(len(v)-1):
        for i in range(len(u)-1):
            def at(k,l):return [u[k],v[l],zz[l,k]]
            q=np.array([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)])
            if drive:m,tone=8,ASPHALT
            else:m,tone=52,tint(SANDSTONE,.88+.077*cos(i+4*j))
            g.face(m,tone,q,normal=(0,0,1))
            if not drive:
                r=q[0]*(.993)+q[3]*.007
                q1=np.array([q[0],q[1],q[1]*.993+.007*q[2],r])
                b.face(8,ASH,q1+(.0,.0,.004),normal=(0,0,1))
        for i in (0,len(u)-1):
            a=np.array([u[i],v[j],zz[j,i]])
            q=np.array([u[i],v[j+1],zz[j+1,i]])
            if crest:g.beam(0,GRANITE,a-[.0,.0,.223],q-[.0,.0,.223],.159,.447,(1.,.0,.0))
            b.beam(0,GRANITE,a,q,.175,.133,(1.,.0,.0))
    s.put(g,10,True);s.put(b,1)
    footprint(s,.0,(road+front)*.5,width,front-road+1.3,1 if drive else 2,0,1)
    trace(s,name,[(.0,float(y),float(z1))for y,z1 in zip(v,zz[:,len(u)//2])])

@lru_cache(maxsize=10)
def petal(k):
    g=Mesh()
    rng=np.random.default_rng(6833+k)
    for i in range(10):
        a=i*2.4;r=.285*np.sqrt((i+.134)/10)
        x,y=r*cos(a),r*sin(a)
        h=rng.uniform(.246,.547)
        c=PETALS[(k+int(i%9==8))%len(PETALS)]
        g.beam(59,LEAF,(x*.761,y*.761,-.008),(x,y,h),.012,.011)
        for j in range(3):
            v=j*2.09+a
            q=np.array([x*.924,y*.923,.218*h+.124*h*j])
            f=np.array([.133*cos(v),.133*sin(v),h*.127])
            d=np.array([.047*sin(v),-.047*cos(v),.0])
            centre=q+f*.541+(0.,0.,.029)
            for side in (-1,1):
                g.face(59,tint(LEAF,.841+.157*j),[q,centre+d*side,q+f,centre],normal=(0.,0.,1.))
        for j in range(5):
            v=j*(pi*.4)+a
            q=np.array([x,y,h])
            f=np.array([.061*cos(v),.061*sin(v),.023])
            d=np.array([-.034*sin(v),.034*cos(v),.0])
            g.face(69,tint(c,.82+.21*rng.random()),[q,q+.65*f-d,q+f,q+.65*f+d],normal=(0,0,1))
        tube(g,59,HONEY,(x,y,h-.009),(x,y,h+.017),.019,5,.013)
    return g

@lru_cache(maxsize=4)
def shortlamp(k):
    g=Mesh()
    tube(g,68,RAIL,(0.,0.,0.),(0.,0.,.08),.136,8)
    tube(g,68,RAIL,(0.,0.,.06),(0.,0.,.584),.094,8,.076)
    tube(g,66,HONEY,(0.,0.,.582),(0.,0.,.817),.075,8)
    for j in range(3):tube(g,68,COPPER,(0.,0.,.58+.073*j),(0.,0.,.59+.073*j),.081,8)
    tube(g,68,RAIL,(0.,0.,.815),(0.,0.,.867),.134,10,.047)
    return g

@lru_cache(maxsize=6)
def boxwood(seed):
    """Two seasons of growth around a dark, clipped centre."""
    g=Mesh()
    rng=np.random.default_rng(55161+seed)
    u=rng.uniform
    c=[(.086,.192,.031),(.043,.132,.042),(.112,.205,.066)][seed%3]
    stem=(.118,.082,.033)
    tube(g,6,stem,(0.,0.,-.04),(.02,.013,.434),.032,6,.014)
    # Low, split-branch framework. Vary the live edge rather than drawing
    # a box behind the leaves, even from the gap between two bushes.
    for k in range(11):
        a=k*2.4;r=.352*np.sqrt(k/11)
        x,y,h=r*cos(a),.97*r*sin(a),.741-.203*r+u(-.114,.158)
        tube(g,6,stem,(.0,.0,.121),(x,y,h-.079),.017,4,.006)
        for j in range(16):
            q=a+j*2.4+u(-.19,.23)
            t=j/16.
            z=h-.376+.408*t
            p=np.array([x*.894,y*.931,z])
            d=np.array([cos(q),sin(q),.218+.728*t])
            e=np.array([-sin(q),cos(q),.0])
            size=u(.156,.309)*(1.-.26*t)
            mid=p+d*size*.57+np.array([.0,.0,.044])
            tip=p+d*size
            normal=np.array([d[0]*(1.-t),d[1]*(1.-t),.367+t])
            normal/=np.linalg.norm(normal)
            color=tint(c,u(.57,1.32)*(.59+.642*t))
            for side in (-1,1):
                g.face(59,tint(color,1.+side*.13),[p,mid+.092*e*side,tip,mid],normal=normal)
    return g

def hedge(s,length,k,z=.0):
    slots=max(1,round(length/.713))
    for j in range(slots):
        x=length*((j+.5)/slots-.5)
        t=s.sub(x,.062*sin(8.671*j),z-.014,.38+j*2.39)
        t.put(boxwood((k+j)%6),3)
        t.plant(16,.0,.0,.0,[1.328,1.309,1.+.12*cos(x)],.983,1)

def border(s,w,d,k,side=1,bushes=True,glow=True,block=True):
    # Planting lip angled away from the paving. A narrow secondary band of
    # flowers, exposed soil and occasional leaf gaps under the hedge.
    g=Mesh()
    cap(g,0,GRANITE,.0,.0,-.119,w,d,.35)
    cap(g,36,FILL,.0,.0,.225,w-.21,d-.21,.024)
    for v in (-1,1):
        box(g,0,SANDSTONE,.0,v*(d-.134)*.5,.248,w,.143,.063)
        box(g,0,SANDSTONE,v*.5*(w-.132),.0,.243,.139,d-.19,.064)
    s.put(g,10,True)
    slots=max(1,round((w-.5)/.836))
    if bushes:hedge(s.sub(.0,-.044*d*side),w-.74,k,.249)
    for j in range(slots):
        x=(w-.311)*((j+.5)/slots-.5)
        q=np.cos(k*2.18+j*1.677)
        if bushes:
            s.plant(2+(j+k)%3,x,d*.218*side,.187,1.562+q*.31,1.34*j,1)
            if d>2.6:s.plant(16,x+.06,.311*side*d,.192,1.764+.343*sin(x),1.311*x,1)
        if j%6!=4:s.sub(x+.102*q,(-d*.5+.398)*side,.238,.731*j).put(petal(k%5),3)
        if j%5!=3 and d>2.66:
            s.sub(x+.267,(-d*.5+.831)*side,.239,.94*j).put(petal((k+2)%5),3)
    if glow:
        for a in (-1,1):s.sub(a*(w*.5-.413),(.301-d*.5)*side,.25).put(shortlamp(0),1)
    if block:footprint(s,0.,0.,w,d,0,0,1)
    s.scene.stats['flower_beds']+=1

@lru_cache(maxsize=56)
def grille(length,k):
    g,b=Mesh(),Mesh()
    h=1.473 if k==0 else 1.821
    cap(g,0,GRANITE,0.,.0,-.38,length,.382,.728)
    cap(g,0,SANDSTONE,0.,.0,.342,length,.461,.079)
    n=max(5,round(length/.179))
    for j in range(n):
        x=length*((j+.5)/n-.5)
        cap(b,68,RAIL,x,.0,.372,.036,.037,h-.354)
        if j%3==1:
            tube(b,68,COPPER,(x,.0,h-.05),(x,.0,h+.071),.041,5,.009)
    for z in (.5,h-.21,h-.064):box(g,68,RAIL,.0,.0,z,length,.063,.064)
    cap(g,1,GRANITE,-length*.5,.0,.31,.412,.413,h-.197)
    cap(g,0,SANDSTONE,-length*.5,.0,h+.093,.53,.463,.117)
    if k==1:
        cap(g,66,HONEY,-length*.5,.0,h+.187,.264,.263,.268)
        cap(g,68,RAIL,-length*.5,.0,h+.451,.323,.323,.045)
    return g,b

def fence(s,points,k=0):
    for (a,b),(x,y) in zip(points,points[1:]):
        length=hypot(x-a,y-b)
        u=s.sub(a,b,.0,atan2(y-b,x-a))
        count=max(1,round(length/3.421))
        span=length/count
        g,d=grille(round(span,4),k)
        for j in range(count):
            t=u.sub(span*(j+.5),0.)
            t.put(g,10,True);t.put(d,1)
        footprint(u,length*.5,.0,length,.523,0,0,1)
        s.scene.stats['court_fence_m']+=round(length)

def carpet(s,w,d,pitch=2.411):
    yards.jointed(s,.0,.0,w,d,52,(.546,.489,.361),.067,pitch)

def promenade(s,x,y,w,d,level=.073):
    yards.surface(s,x,y,w,d,52,(.468,.421,.329),level)
    b=Mesh()
    for a in (-1,1):
        if w>d:patchtop(b,7,GRANITE,x,y+a*(.5*d-.173),level+.009,w,.179)
        else:patchtop(b,7,GRANITE,x+a*(.5*w-.173),y,level+.009,.179,d)
    s.put(b,1)
