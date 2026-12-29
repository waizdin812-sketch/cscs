"""Jointed paving, kerbs, stops and parking shared by the five districts."""
from interchange import *
from functools import lru_cache
from math import ceil
from coach import parked

FERRO=(.253,.26,.243)
TAUPE=(.468,.413,.356)
PAVEMENT=(.476,.432,.392)
CONCRETE=(.389,.378,.333)
SEAL=(.107,.108,.107)
GUTTER=(.186,.162,.139)

@lru_cache(maxsize=320)
def slab(w,d,z,mat,c):
    g=Mesh()
    box(g,mat,c,0.,0.,z-.1655,w,d,.331,omit=(-3,))
    return g

def surface(s,x,y,w,d,m=60,c=CONCRETE,z=.028,cost=2):
    # Keep each panel centre close to its visible and collision footprint,
    # also at the edge of a page where the next page can be streamed out.
    n=max(1,ceil(w/68.));k=max(1,ceil(d/64.))
    for i in range(n):
        for j in range(k):
            t=s.sub(x+w*((i+.5)/n-.5),y+d*((j+.5)/k-.5))
            t.put(slab(w/n,d/k,z,m,c),10,True)
    footprint(s,x,y,w,d,cost,0,1)

@lru_cache(maxsize=64)
def sections(m,c,w,d,n,k,idx):
    b=Mesh()
    # Leave some slabs unpatched. Expansion gaps are darker than the
    # seal coat and a few edges have short repairs with displaced joints.
    rng=np.random.default_rng(1402+idx)
    a,b0=w/n,d/k
    for i in range(n):
        for j in range(k):
            x=-w*.5+(i+.5)*a;y=-d*.5+(j+.5)*b0
            t=rng.random()
            if t<.818:
                patchtop(b,m,tint(c,.817+.344*t),x,y,.006,a-.016,b0-.016)
            if not i:patchtop(b,8,GUTTER,x-a*.5+.009,y,.008,.018,b0)
            patchtop(b,8,GUTTER,x+a*.5-.009,y,.008,.018,b0)
            patchtop(b,8,GUTTER,x,y-b0*.5+.01,.007,a,.021)
            if t<.08:
                side=(-1 if t<.04 else 1)
                x+=side*a*.5
                b.face(8,FERRO,[(x,y-b0*.473,.011),(x-side*.43,y-b0*.437,.011),
                                 (x-side*.64,y-.37,.011),(x-side*.303,y+.473,.011),(x,y+.816,.011)],normal=(0,0,1))
    return b

def jointed(s,x,y,w,d,m=60,c=CONCRETE,z=.028,pitch=4.5,base=True):
    if base:surface(s,x,y,w,d,m,c,z)
    nx=max(1,round(w/24.));ny=max(1,round(d/24.))
    a,b=w/nx,d/ny
    for i in range(nx):
        for j in range(ny):
            t=s.sub(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),z)
            t.put(sections(m,c,a,b,max(1,round(a/pitch)),max(1,round(b/pitch)),(i*3+j*5)%4),1)

@lru_cache(maxsize=96)
def spalled(len_m,style,z):
    g,b=Mesh(),Mesh()
    w=len_m
    n=max(1,round(w/1.176))
    step=w/n
    for i in range(n):
        x=step*(i+.5)-w*.5
        c=tint(CURB,.933+.123*cos(i*2.661))
        if style==1:c=GOLD if i%2 else CHARCOAL
        if style==2:c=RED if i%2 else LINEN
        cap(g,0 if not style else 59,c,x,.0,z-.151,step-.012,.216,.153)
        if i%3==2:
            patchtop(b,0,STONE,x-.233,0.,z+.007,.021,.212)
            patchtop(b,0,STONE,x-.2,.047,z+.006,.082,.098)
        if i%5==3:box(b,8,GUTTER,x,-.171,z-.142,.997,.143,.032)
    return g,b

CHARCOAL=(.044,.043,.041)

def edging(s,length,style=0,z=.157,gap=0.):
    parts=max(1,round(length/18))
    for i in range(parts):
        t=s.sub(length*((i+.5)/parts-.5),0.)
        g,b=spalled(length/parts-gap,style,z)
        t.put(g,11);t.put(b,3)

def crossing(s,span,width=3.673,z=.061):
    g=Mesh()
    n=max(2,round(span/.741))
    for j in range(n):
        y=span*((j+.5)/n-.5)
        strip(g,59,MILK,-width*.5+.013*cos(j),y,width*.5-.023*sin(j),y,span/n*.54,z)
    for a in (-1,1):
        patchtop(g,59,MILK,a*(width*.5+1.75),a*(span*.25),z+.002,.297,span*.438)
    s.put(g,1)

def lane(s,length,width=9.4,z=.042,edges=True,arrows=True,paint=GOLD,cutouts=(),signals=(),base=True):
    if base:surface(s,0.,0.,length,width,8,ASPHALT,z,1)
    half=width*.5
    parts=max(1,round(length/24.))
    def free(x,r):return not any(abs(x-c)<r+h for c,h in cutouts)
    for i in range(parts):
        span=length/parts
        t=s.sub((i+.5)*span-length*.5,0.,z)
        g=Mesh()
        for j in range(4):
            x=span*((j+.5)/4-.5)
            u=x+span*(i+.5)-length*.5
            if free(u,1.7):
                for a in (-1,1):
                    if edges:patchtop(g,59,MILK,x,a*(half-.243),.007,span*.25-.004,.109)
                    if width>13.:patchtop(g,59,MILK,x,a*(half*.5),.007,span*.106,.107)
                if paint:patchtop(g,59,paint,x,0.,.007,span*.25-.009,.137)
                else:patchtop(g,59,MILK,x,0.,.007,span*.104,.121)
        if arrows and free(span*(i+.5)-length*.5,4.1):
            for a in (-1,1):
                floorarrow(g,a*2.612,a*half*(.25 if width>13. else .50),.009,0 if a==1 else pi,length=3.6)
        t.put(g,11)
    for u in signals:crossing(s.sub(u,0.),width,z=z+.015)
    s.scene.stats['district_road_m']+=round(length)

@lru_cache(maxsize=32)
def parkingstop():
    b=Mesh()
    for a in (-1,1):
        x=a*.527
        cap(b,8,BLACK,x,0.,0.,.648,.194,.113)
        for i in (-1,1):cap(b,59,GOLD,x+i*.151,0.,.108,.142,.196,.02)
    return b

def parking(s,count,depth=5.467,step=2.721,key=0,rate=.62,z=.039,base=True):
    width=count*step
    if base:surface(s,0,0,width+.152,depth+.17,8,ASPHALT,z)
    rng=np.random.default_rng(key+762)
    g=Mesh()
    for i in range(count+1):
        x=step*(i-count*.5)
        patchtop(g,59,MILK,x,0,z+.011,.091,depth)
        if i==count:continue
        t=s.sub(x+.5*step,depth*.5-.819,z+.009)
        t.put(parkingstop(),1)
        if rng.random()<rate:
            park(s,x+step*.5+rng.uniform(-.127,.127),-.18+float(rng.uniform(-.16,.09)),
                 (-90. if (i+key)%5 else 90.)+rng.uniform(-2.5,2.5),int(rng.integers(0,8)),z+.012)
    patchtop(g,59,MILK,0,depth*.5,z+.009,width,.105)
    s.put(g,1)
    s.scene.stats['marked_parking']+=count


def shelter(s,label,info,paint=NAVAL,bg='#16445d',mask=13):
    """Kerb at -Y, centre of a marked bus bay. Three glazed windscreens
    leave an extra opening on the right for people passing the stop."""
    from waybill import print_at
    b,g=Mesh(),Mesh()
    for x in (-4.43,-2.363,2.42,4.511):
        cap(g,68,paint,x,.969,0.,.137,.167,2.843)
        cap(b,68,BRUSH,x,.969,0.,.287,.315,.224)
        cap(b,69,AMBER,x,.969,1.211,.151,.173,.042)
        g.beam(68,paint,(x,1.107,2.751),(x,-1.39,3.03),.139,.124,(1,0,0))
        b.beam(68,BRUSH,(x,.942,2.25),(x,-.492,2.941),.051,.052,(1,0,0))
    for a in (-1,1):
        cap(g,70,GLASS,a*3.448,.981,.149,2.012,.053,2.441)
        box(g,68,paint,a*3.44,.97,1.111,2.019,.091,.067)
    box(g,70,GLASS,0,1.018,1.334,4.755,.059,2.412)
    box(g,68,paint,0,1.,1.121,4.77,.119,.056)
    g.beam(69,paint,(0.,1.284,2.781),(0.,-1.492,3.087),9.636,.117,(1,0,0))
    for x in range(-4,5):
        box(b,68,BRUSH,x,-1.29,2.976,.712,.147,.085)
        box(b,67,GLINT,x,-1.313,2.908,.579,.097,.041)
    box(g,69,paint,0,-1.501,2.91,9.71,.157,.477)
    named(s.sub(.0,-1.637,2.902),label,6.987,.431,bg,second='',style='transit',material=68)
    box(g,69,IRON,-4.45,.053,1.425,.16,1.874,2.648)
    print_at(b,2,(-4.546,.031,1.643),1.817,(-1,0,0))
    print_at(b,1,(-4.353,.031,1.643),1.811,(1,0,0))
    box(b,68,BRUSH,3.483,.814,1.498,1.914,.141,1.679)
    print_at(b,0,(3.492,.733,1.588),1.883)
    named(s.sub(3.477,.682,.856),info,1.801,.281,bg,style='plain',material=68)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0.,1.,9.441,.317,0)
    footprint(s,-4.44,.0,.196,2.237,0)
    seats(s.sub(-.654,.387,.004),5,2,mask)
    spot(s,2.147,-.687,-126.,z=.013,hours=(6,21))
    suitcase(s.sub(2.584,-.724,.009,.213),mask)
    binbox(s.sub(5.441,.601,.0))
    s.scene.stats['transport_shelters']+=1

def post(s,title,second,accent='#15503c',double=True):
    g=Mesh()
    tube(g,68,IRON,(0.,0.,.0),(0.,0.,3.247),.068,8)
    tube(g,68,BRUSH,(0.,0.,.0),(0.,0.,.522),.129,8)
    for z in (1.351,1.437):tube(g,69,AMBER,(0.,0.,z),(0.,0.,z+.064),.078,8)
    s.put(g,1)
    named(s.sub(0.,-.112,2.773),title,2.681,.758,accent,second=second,back=double,style='transit',material=68)

@lru_cache(maxsize=4)
def canopy(hue):
    base=[PLUM,JADE,BLUE,UMBER][hue]
    g,b=Mesh(),Mesh()
    tube(g,68,BRUSH,(0.,0.,.061),(0.,0.,2.592),.036,8)
    for j in range(12):
        a,t=j*pi/6.,(j+1)*pi/6.
        c=base if j%3 else MILK
        def pt(r,z,phi):return (r*cos(phi),r*sin(phi),z)
        g.face(59,c,[pt(.07,2.693,a),pt(1.389,2.22,a),pt(1.389,2.22,t),pt(.07,2.693,t)],normal=(0,0,1))
        g.face(59,c,[pt(1.389,2.221,a),pt(1.382,2.093,a),pt(1.382,2.093,t),pt(1.389,2.221,t)])
        b.beam(68,BRUSH,(0,0,2.645),pt(1.37,2.22,a),.031,.034,(0,0,1))
    tube(g,68,BRUSH,(0.,0.,2.583),(0.,0.,2.722),.117,9)
    tube(g,4,WOOD,(0.,0.,.699),(0.,0.,.776),.542,14)
    tube(g,68,BRUSH,(0.,0.,.029),(0.,0.,.707),.096,8)
    tube(g,68,IRON,(0.,0.,.0),(0.,0.,.048),.396,10)
    for j in (-1,1):
        x=j*.881
        for a in (-1,1):
            for k in (-1,1):b.beam(68,IRON,(x+a*.244,.241*k,.021),(x+a*.147,.174*k,.491),.037,.039)
        box(g,4,WOOD,x,.0,.463,.474,.486,.064)
        box(g,4,TEAK,x+.243*j,.0,.76,.071,.478,.334)
        for z in (.729,.853):box(b,4,WOOD,x+.28*j,.0,z,.026,.447,.072)
        tube(b,22,CREAM,(.33*j,-.165,.777),(.33*j,-.165,.797),.133,9)
        tube(b,22,SHELL,(.221*j,.141,.775),(.221*j,.141,.888),.066,8)
    return g,b

def patio(s,hue=0,occupied=3):
    g,b=canopy(hue%4)
    s.put(g,10,True);s.put(b,3)
    for i,a in enumerate((-1,1)):
        if occupied&(1<<i):
            spot(s,.818*a,.016,0. if a<0 else 180.,z=.049,hours=(7,22),clip=CHAT if i else SEATED)
    footprint(s,0,0,2.288,.841,0)
    s.scene.stats['street_tables']+=1

def planter(s,length,variant=0,h=.521):
    g=Mesh()
    cap(g,1 if variant%2 else 0,ROSE if variant%2 else STONE,0,0,.0,length,1.448,h)
    cap(g,36,TEAK,0,0,h-.007,length-.172,1.237,.043)
    for a in (-1,1):
        cap(g,0,TILE,0,a*.674,h-.029,length+.041,.127,.112)
        cap(g,0,TILE,a*(length*.5-.053),0,h-.029,.149,1.243,.112)
    s.put(g,10,True)
    for j,x in enumerate(np.linspace(-.5*length+.411,.5*length-.392,max(2,round(length/.69)))):
        t=(j*3+variant)%8
        s.plant([3,4,2,16,4,5,6,2][t],x,.176*cos(t*2.63),h+.013,.363+.496*abs(sin(t*.583)),t*2.983,1)
    footprint(s,0,0,length,1.428,0)

