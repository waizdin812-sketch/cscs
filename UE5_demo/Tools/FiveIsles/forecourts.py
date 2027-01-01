"""Small pieces shared by the outdoor trades and municipal facilities.

The layout is in metres from the mouth of a measured alley. Tree records
go through the same stream as the street canopy so their collision,
weather and draw distance follow the tree species.
"""
from parks import *

SHED_RED=srgb('92412e')
OCHRE=srgb('db922b')
SAFETY=srgb('db491e')
ENAMEL=srgb('3b756d')
SHINGLE=srgb('4c504b')
SAND=srgb('c4b488')
LOAM=srgb('57483b')

def floor_patch(q,x,y,w,d,m=81,c=STONE,angle=.0,h=.026):
    # On unpaved ground. Key by profile so separate paths use one mesh.
    def part():
        a=Shape()
        a.block(m,c,.0,.0,h-.131,w,d,.262)
        return a
    solid(q,('stitch',w,d,m,c,h),part,x,y,.0,angle)
    q.shift(x,y,theta=angle).parcel(.0,.0,w,d,2)

def spur(q,length,w=3.16,m=81,c=STONE):
    floor_patch(q,.0,length*.5,w,length,m,c)
    a=Shape()
    for i in (-1,1):
        a.block(-81,tone(c,.63),i*(w*.5-.114),length*.5,.029,.184,length,.014)
    n=round(length/1.61)
    for i in range(1,n):
        a.block(-81,tone(c,.67),.0,length*i/n,.028,w-.438,.022,.009)
    q.put(a)

def pin(q,nursery,x,y,species,size=1.,z=.0,aspect=1.,seed=0):
    phi=q.key*.426+1.541*x-.307*y+seed*.326
    nursery.pins(q,x,y,species,size,z,size*aspect,yaw=phi%(2*pi))

def thicket(q,n,x,y,r,kind=None,number=8,z=.0,seed=0):
    rng=np.random.default_rng(701+int(101*x+137*y)**2+q.key*127+seed)
    local={'N':[16,21,23],'W':[20,22,23],'S':[19,20,23],'E':[20,22,23]}
    herbs=local[DIST[q.key].coast]
    if kind is not None:pin(q,n,x,y,kind,rng.uniform(.69,1.08),z,seed=seed)
    for i in range(number):
        t=rng.uniform(.0,pi*2)
        u=r*rng.uniform(.29,.98)
        pin(q,n,x+cos(t)*u,y+sin(t)*u,int(rng.choice(herbs)),rng.uniform(.42,.92),z,rng.uniform(.6,1.06),i)

def hedge(q,n,x,y,w,d,kinds,nrow=6):
    # Low dry-laid parapet in front of a raised bed. Leaves the rear
    # lower than the front so there is no hidden drop at either side.
    def wall():
        a=Shape()
        a.block(81,SLATE,.0,.0,.099,w,d,.255)
        a.block(86,LOAM,.0,.0,.27,w-.17,d-.17,.127)
        for s in (-1.,1.):
            a.block(81,STONE,(w*.5-.118)*s,.0,.248,.236,d,.34)
            a.block(81,BLOCK,.0,(d*.5-.118)*s,.243,w-.472,.236,.351)
            a.block(81,MIST,(w*.5-.112)*s,.0,.441,.272,d+.048,.066)
            a.block(81,PAVERS,.0,(d*.5-.112)*s,.441,w-.482,.272,.066)
        return a
    solid(q,('hedge',w,d),wall,x,y)
    for j,t in enumerate(kinds):
        u=(j+.5)/len(kinds)-.5
        pin(q,n,x+u*(w-.26),y,t,.725,.315,1.16,j)
    for i in range(nrow):
        t=2*pi*i/nrow
        v=(i+.5)/nrow-.5
        for s in (-.27,.27):
            pin(q,n,x+v*(w-.45),y+s*(d-.36),16+(q.key+i*3)%8,.64+.16*sin(t),.313,.85,i)

def bollards(q,x,y,count,spacing,angle=.0,style=0):
    def make():
        a=Shape()
        base=(DARK,RUST,POST,NUT)[style]
        m=87 if style==3 else 91
        a.drum(81,SLATE,.0,.0,-.078,.169,.137,10)
        a.lathe(m,base,(0.,0.,0.),[(.126,.053),(.124,.15),(.091,.22),(.088,.677),
                             (.104,.698),(.105,.736),(.081,.777),(.002,.804)],10)
        a.drum(-91,(BRASS,STRAW,WHITE,BRASS)[style],.0,.0,.576,.092,.067,10)
        return a
    t=q.shift(x,y,theta=angle)
    for j in range(count):solid(t,('post',style),make,j*spacing,.0)

def notice(q,mark,name,tag,x,y,yaw=.0,style=0):
    m=87 if style in (0,1) else 91
    c=(NUT,CEDAR,POST,TEAL)[style]
    bg=('33473c','823f29','234258','1d5453')[style]
    t=q.shift(x,y,theta=yaw)
    def make():
        a=Shape()
        for s in (-1.,1.):
            xx=s*1.33
            a.block(81,STONE,xx,.0,.136,.322,.296,.364)
            a.block(m,c,xx,.0,.973,.164,.169,1.723)
            a.block(-91,BRONZE,xx,-.093,1.652,.091,.022,.081)
        a.block(m,c,.0,.0,1.308,2.744,.128,.524)
        if style in (0,1):
            for s in (-1.,1.):
                a.strut(92,SHINGLE,(0.,.0,1.963),(0.,.343*s,1.829),3.087,.082)
            a.block(87,NUT,.0,.0,1.781,2.971,.186,.203)
        else:
            a.block(91,c,.0,.0,1.794,3.,.254,.095)
            a.block(-110,WHITE,.0,-.11,1.736,2.338,.062,.032)
        return a
    solid(t,('nameplate',style),make)
    t.sign(mark,name,tag,.0,-.127,1.333,2.297,.363,.0,motif=(0,3,2,6)[style],bg=bg)

def route(q,key,points):
    q.checkpath(key+str(q.key),[(x,y,.024) for x,y in points],step=.384)

def yard_shots(q,site,tag,primary,second,hour=12.46):
    k=str(q.key)
    q.shot(tag+'Street'+k,-.86,-min(site.gap+1.38,10.),.136,83.,-4,hour=hour)
    for label,(x,y,yaw,dip) in (('Near',primary),('Side',second)):
        q.shot(tag+label+k,x,y,.035,yaw,dip,hour=hour)


def kingpost(q,x,y,span,length,eaves,pitch,bays,wood=CEDAR,metal=PINE,yaw=.0):
    """Open timber hall. The rafters sit on the longitudinal purlins.
    The underside, ridge cap, shoe bolts and butt ends are visible."""
    t=q.shift(x,y,theta=yaw)
    def framebody():
        a=Shape()
        for side in (-1.,1.):
            s=side*span*.5
            a.block(87,wood,s,.0,eaves-.06,.23,length+.743,.246)
            a.strut(92,metal,(.0,.0,eaves+pitch+.241),(s+.612*side,.0,
                eaves+.241-pitch*1.224/span),length+1.04,.134)
            a.block(91,DARK,s+.58*side,.0,eaves+.15-pitch*1.17/span,.134,length+1.15,.184)
            a.strut(91,BRONZE,(.0,.0,eaves+pitch+.365),(.16*side,.0,eaves+pitch+.304-pitch*.32/span),
                length+1.08,.066)
        for iy in range(bays+1):
            y=length*(iy/bays-.5)
            a.block(87,wood,.0,y,eaves-.29,span+.47,.212,.246)
            a.block(87,NUT,.0,y,eaves+pitch*.5-.12,.184,.19,pitch+.393)
            for s in (-1.,1.):
                x=s*span*.5
                a.block(81,STONE,x,y,.218,.565,.525,.531)
                a.block(81,SLATE,x,y,.516,.631,.585,.102)
                a.block(87,wood,x,y,(eaves+.356)*.5,.288,.288,eaves-.272)
                a.block(91,CHAR,x,y,.642,.322,.321,.191)
                a.strut(87,NUT,(x,y,eaves-1.361),(x-s*.948,y,eaves-.388),.177,.181)
                a.strut(87,wood,(.0,y,eaves+pitch+.071),(x+s*.604,y,eaves+.063-pitch*1.208/span),.179,.203)
                a.strut(87,NUT,(s*.023,y,eaves-.176),(x*.565,y,eaves+pitch*.435),.139,.161)
        return a
    def joinery():
        a=Shape()
        for side in (-1.,1.):
            for f in (.23,.56,.86):
                u=side*f*span*.5
                a.block(-87,wood,u,.0,eaves+(1.-f)*pitch-.034,.139,length+.842,.221)
            x=side*span*.5
            for iy in range(bays+1):
                y=length*(iy/bays-.5)
                for v in (.652,eaves-.621):
                    if v>1.:a.block(-91,CHAR,x,y,v,.311,.31,.123)
                    a.pole(-91,BRONZE,(x,y-.193,v),(x,y+.193,v),.036,n=6)
                for v in (-1.,1.):
                    if iy==0 and v<0 or iy==bays and v>0:continue
                    a.strut(-87,NUT,(x,y,eaves-1.046),(x,y+.892*v,eaves-.094),.142,.162)
        for j in range(bays):
            y=length*((j+.5)/bays-.5)
            a.strut(-91,BRASS,(.0,y,eaves+pitch),(.0,y,eaves-.471),.033)
            a.drum(-91,CHAR,.0,y,eaves-.641,.309,.229,12,top=.091)
            a.drum(-110,LAMP,.0,y,eaves-.686,.282,.056,12)
        return a
    key=(span,length,eaves,pitch,bays,wood,metal)
    solid(t,('kingpost',key),framebody,reuse=True)
    close(t,('bolts',key),joinery,dry=True)
    return t

def billet(q,x,y,count=5,angle=0.,depth=3.6):
    def lumber():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,NUT,.0,s*depth*.327,.118,.47*count,.239,.25)
            a.block(91,RUST,s*(count*.209+.054),.0,.679,.113,.103,1.338)
        for j in range(count-1):
            for i in range(count-j):
                xx=.42*(i-(count-j-1)*.5)
                z=.45+.362*j
                y=.039*((i*3+j)%5)-.079
                a.pole(87,tone(NUT,1.11+.181*(i%3)),(xx,y-depth*.5,z),(xx,y+depth*.5,z),.202,n=10)
                for s in (-1.,1.):
                    yy=y+s*depth*.5
                    a.pole(-88,ASH,(xx,yy,z),(xx,yy+.013*s,z),.179,n=10)
                    a.pole(-87,CEDAR,(xx,yy,z),(xx,yy+.014*s,z),.072,n=8)
        return a
    solid(q,('logstack',count,depth),lumber,x,y,.0,angle)

def barrel(q,x,y,code=0,angle=.0,z=.0,scale=1.,dry=False):
    def coop():
        c=(CEDAR,NUT,ASH,TEAL,RUST,POST)[code]
        m=87 if code<3 else 92
        a=Shape()
        if m==87:
            a.lathe(m,c,(.0,.0,.0),[(.268,.0),(.294,.09),(.334,.446),(.299,.849),(.27,.95)],14)
            for h,r in ((.083,.295),(.26,.329),(.693,.326),(.861,.296)):
                a.drum(91,CHAR,.0,.0,h-.023,r+.009,.046,14)
            a.drum(88,ASH,.0,.0,.91,.269,.034,14)
            a.drum(-87,NUT,.128,.016,.938,.043,.021,8)
        else:
            a.drum(m,c,.0,.0,.019,.299,.905,14)
            for h in (.012,.277,.635,.918):
                a.drum(91,tone(c,.81),.0,.0,h,.324,.028,14)
            a.drum(-91,BRONZE,.153,.114,.934,.039,.042,8)
            a.block(-91,WHITE,.0,-.298,.466,.149,.009,.127)
        return a
    solid(q,('barrel',code),coop,x,y,z,angle,(scale,)*3,dry=dry)

def cart_base(q,x,y,style=0,yaw=.0,grain=False):
    # A hand cart, two shafts and a braked axle on wooden wheels.
    def body():
        a=Shape()
        c=(CEDAR,PINE,SLATE,SHED_RED)[style]
        a.pole(91,DARK,(-.947,.0,.426),(.947,.0,.426),.087)
        a.block(87,NUT,.0,.0,.625,1.348,1.934,.192)
        for i in range(6):a.block(87,ASH,(i-2.5)*.213,.0,.734,.207,1.914,.077)
        for s in (-1.,1.):
            x=.824*s
            basis=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
            a.lathe(87,NUT,(x,.0,.427),[(.378,-.038),(.422,-.038),(.422,.038),(.378,.038),(.378,-.038)],18,orient=basis)
            a.lathe(91,CHAR,(x,.0,.427),[(.426,-.041),(.426,.041)],18,orient=basis)
            for i in range(6):
                t=i*pi/6
                a.strut(88,CEDAR,(x,-.387*cos(t),.427-.387*sin(t)),(x,.387*cos(t),.427+.387*sin(t)),.041)
            a.pole(91,BRONZE,(x-.103,.0,.427),(x+.106,.0,.427),.122)
            a.strut(87,NUT,(s*.519,.713,.577),(s*.43,-2.646,.865),.083,.1)
            a.block(87,NUT,s*.43,-.819,.335,.098,.126,.669)
            for j in range(3):
                a.block(87,c,s*.642,.0,.846+.15*j,.067,1.932,.137)
                a.block(87,c,.0,s*.925,.846+.15*j,1.214,.073,.137)
            for v in (-1,1):a.block(87,NUT,.691*s,v*.88,.959,.065,.091,.573)
        if grain:
            for i in range(6):
                x=(-.284,.284)[i%2];y=(i//2-1)*.574
                a.lathe(86,tone(STRAW,.89+.071*(i%3)),(x,y,.765),[(.213,.0),(.269,.212),(.24,.48),
                    (.074,.666),(.047,.736),(.112,.793),(.002,.813)],9)
                a.drum(-87,NUT,x,y,1.439,.069,.052,8)
        return a
    solid(q,('cart',style,grain),body,x,y,.0,yaw)

