"""Dressed stone for the arcades on the two old squares.

The lower square has arcaded galleries. The uphill one has a bell
tower and a garden walk. All points are local metres. The keystones and
soffits are real geometry so low sunlight can pass under each arch.
"""
from shopjoinery import *
from visitors import spot,walk,TALK,CHAT,SEATED

TUFA=(.493,.402,.317)
LIME=(.669,.624,.512)
MOSS=(.219,.227,.151)
RUST=(.361,.166,.082)
CINDER=(.297,.279,.251)
SLATE=(.113,.125,.128)
PATINA=(.087,.205,.175)
ALABASTER=(.712,.638,.533)
SOOT=(.052,.046,.039)

def arch(g,d,x,y,z,a,h,b,depth,col,n=17,wrap=True):
    """Ellipse with radial joints, splayed keystone and drip moulding."""
    def pt(t,r,face):
        return (x+(a+r)*cos(t),y+face,z+(h+r)*sin(t))
    for i in range(n):
        key=i*2==n-1
        t=(i+.018)*pi/n;u=(i+.982)*pi/n
        stone=tint(col,.946+.077*cos(i*34.913+z+3.914*x)+.081*key)
        top=b*(1.32 if key else 1.)
        near=-depth*.5-(.048 if key else .0)
        r=-.069 if key else .0
        A,B,C,D=[pt(v,w,near) for v,w in ((t,r),(t,top),(u,top),(u,r))]
        E,F,G,H=[pt(v,w,depth*.5) for v,w in ((t,r),(t,top),(u,top),(u,r))]
        g.face(0,stone,[A,B,C,D],normal=(.0,-1.,.0))
        g.face(0,tint(stone,.856),[A,D,H,E],normal=(-cos(t),0.,-sin(t)))
        g.face(0,stone,[E,F,G,H],normal=(.0,1.,.0))
        if wrap:g.face(0,stone,[B,C,G,F],normal=(cos(t),.0,sin(t)))
        if key or i==0:
            d.face(0,stone,[A,B,F,E],normal=(sin(t),.0,-cos(t)))
        if key or i==n-1:
            d.face(0,stone,[C,D,H,G],normal=(-sin(u),.0,cos(u)))
        if key:continue
        d.beam(0,tint(col,1.122),pt(t,b*.91,near),pt(u,b*.91,near),.116,.062)
    # Darker unbroken backing visible between the stones.
    for i in range(n):
        t=i*pi/n;u=(i+1)*pi/n
        d.face(0,tint(col,.542),[pt(t,.013,-depth*.39),pt(t,b-.01,-depth*.39),
                   pt(u,b-.01,-depth*.39),pt(u,.013,-depth*.39)],normal=(.0,-1.,.0))

@lru_cache(maxsize=12)
def shaft(h,c,w,roundpost):
    g,b,d=Mesh(),Mesh(),Mesh()
    def ring(s,z0,z1,r,k=1.,r2=None):
        if not roundpost or z1<.228 or z0>h-.169:
            box(s,0,tint(c,k),.0,.0,(z0+z1)*.5,r*w,r*w,z1-z0,omit=(-3,))
            return
        r2=r if r2 is None else r2
        tube(s,0,tint(c,k),(.0,.0,z0),(.0,.0,z1),w*r*.5,10,w*r2*.5)
    ring(g,-.086,.194,1.517,.82)
    ring(g,.192,.341,1.381,.934,1.132)
    ring(d,.301,.374,1.219,1.077)
    ring(g,.369,h-.41,1.,.964,.901)
    ring(b,h-.438,h-.361,1.069)
    ring(b,h-.349,h-.241,.977,.79,1.232)
    ring(g,h-.268,h-.126,1.284,1.,1.413)
    ring(g,h-.138,h,1.528,1.122)
    for i in range(1,5):
        z=(h-.764)*i/5+.369
        ring(d,z,z+.017,1.031-.019*i if roundpost else 1.014,.74)
    return g,b,d

def pier(s,h,c,w,roundpost=False):
    g,b,d=shaft(h,c,w,roundpost)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    footprint(s,.0,.0,w*1.59,w*1.59,0)

@lru_cache(maxsize=4)
def span(stone):
    c=(TUFA,LIME,CINDER,STONE)[stone]
    g,d=Mesh(),Mesh()
    arch(g,d,0.,.0,2.544,1.99,.879,.238,.418,c,15,False)
    for j in range(2):
        # Recessed spandrel. Faces stop at the drip line.
        t=(j-.5)*2.
        for i in range(7):
            p,q=[a*pi/14 for a in (i,i+1)]
            x0=t*2.144*cos(p);x1=t*2.144*cos(q)
            a0=2.532+1.044*sin(p);a1=2.532+1.044*sin(q)
            g.face(0,tint(c,.871),[(x0,-.168,a0),(x1,-.168,a1),(x1,-.168,3.723),(x0,-.168,3.723)],normal=(.0,-1.,.0))
            d.face(0,c,[(x0,.168,a0),(x1,.168,a1),(x1,.168,3.723),(x0,.168,3.723)],normal=(.0,1.,.0))
        box(g,0,c,t*2.185,.0,3.091,.13,.306,1.162)
        box(g,4,WOOD,t*1.826,1.534,3.406,.129,3.11,.222)
    box(g,0,TUFA,.0,.023,3.718,4.496,.61,.167)
    box(g,0,tint(c,1.21),.0,.01,3.819,4.492,.729,.084)
    box(g,68,PATINA,.0,-.307,3.891,4.496,.174,.135)
    box(g,4,WOOD,.0,1.457,3.63,4.493,3.253,.136)
    for j in range(10):
        box(d,6,tint(OAK,.71+.221*cos(j*12.12)),(.223+j*.45)-2.25,1.612,3.551,.44,2.917,.029)
    # Hanging cast glass lamps in the soffit of each bay.
    tube(d,68,INK,(.0,1.582,3.246),(.0,1.582,3.562),.032,6)
    tube(d,68,INK,(.0,1.582,3.162),(.0,1.582,3.317),.221,8,.069)
    tube(g,67,BULB,(.0,1.582,2.883),(.0,1.582,3.169),.104,8,.166)
    tube(d,68,INK,(.0,1.582,2.846),(.0,1.582,2.907),.066,8,.15)
    return g,d

def loggia(s,key,hue,title,tag,tone):
    c=(TUFA,LIME,CINDER,STONE)[tone]
    for j in range(4):
        q=s.sub(j*4.5-6.75,-3.319,.029)
        pier(q,2.544,c,.402,tone%2==0)
        if j==3:continue
        a=q.sub(2.25,.0)
        g,d=span(tone)
        a.put(g,11);a.put(d,1)
    # A suspended enamelled panel, below the keystone. Leave the full
    # 2.4 m central passage clear. No sign over the neighbouring address.
    loc=s.sub(.0,-3.613,2.804)
    d=Mesh()
    for x in (-1.182,1.182):
        tube(d,68,BRONZE,(x,.0,.163),(x,.239,.642),.024,7)
        tube(d,68,BRONZE,(x,-.073,.202),(x,.082,.202),.048,7)
    loc.put(d,1)
    named(loc,title,3.133,.501,SHADES[hue][0],second=tag,style='frame',material=68,kind=11)
    q=s.sub(-5.811,.0,4.57)
    b,d=blade(hue)
    q.put(b,1);q.put(d,3)
    named(q.sub(.0,-1.244,-.01,pi*.5),title,1.613,.378,SHADES[hue][0],second=tag,
          style='frame',material=68,back=True)

