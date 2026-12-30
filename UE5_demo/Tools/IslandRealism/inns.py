"""Walk-in lodging buildings at the four interchanges, in metres.

The main threshold is (0,0). A shared centre stair opens into each gallery.
Identical rooms share static geometry, but furnishing, curtains and the
appearance of exterior balconies depend on the individual bay.
"""
from interchange import *
from harbour import airbox
import infill,shopfit,aerials,receivers
from functools import lru_cache

# material, wall, surrounds, window frames, canopy, sign, name and second line
HOUSES=[
 (51,(.674,.623,.538),MILK,NAVAL,JADE,'#134145','北湾空港酒店','NORTH BAY   /   AIRPORT HOTEL'),
 (1,(.519,.237,.147),LINEN,IRON,PLUM,'#702820','涧口铁路旅馆','JIAN KOU    /    GRAND HOTEL'),
 (3,(.749,.656,.491),TEAK,TEAL,TEAL,'#114548','南岸海景旅店','SOUTHWATER   /   SEASIDE INN'),
 (1,(.345,.297,.243),CREAM,IRON,BLUE,'#164366','潮汐假日酒店','HIGH TIDE   /   HARBOUR SUITES'),
 (51,(.686,.615,.474),MILK,NAVAL,TEAL,'#0b444c','西汀候机旅舍','WESTMERE   /   AIR LODGE')]
W=25.32
D=14.81
L=4.22
COLS=[(i-2.5)*L for i in range(6)]
DARKTEAK=(.166,.086,.041)
SAND=(.714,.662,.574)
GINGER=(.578,.224,.069)
LEAF=(.065,.208,.168)

@lru_cache(maxsize=8)
def madebed(style):
    g,b=Mesh(),Mesh()
    spread=[(.621,.671,.667),(.846,.774,.602),(.697,.578,.361),(.691,.684,.598)][style%4]
    accent=[TEAL,PLUM,JADE,BLUE][style%4]
    # Upholstered double, perpendicular to the view. An open aisle runs
    # along the +X side to the window. A reading niche occupies the foot.
    def edge(x1,x2,y1,y2,z,h,c):
        steps=.074
        ring=[(x1+steps,y1),(x2-steps,y1),(x2,y1+steps),(x2,y2-steps),(x2-steps,y2),(x1+steps,y2),(x1,y2-steps),(x1,y1+steps)]
        layers=[(z,.019),(z+.044,0.),(z+h-.039,0.),(z+h,.026)]
        first=g.start(51)
        xy0=((x1+x2)*.5,(y1+y2)*.5)
        last=None
        for high,inset in layers:
            r=[(x+inset*np.sign(xy0[0]-x),y+inset*np.sign(xy0[1]-y),high)for x,y in ring]
            if last is not None:
                for j in range(len(r)):
                    k=(j+1)%len(r)
                    g.face(51,c,[last[j],last[k],r[k],r[j]])
            last=r
        g.face(51,c,last,normal=(0.,0.,1.))
        g.curve(51,first,.39)
    box(g,4,TEAK,-.695,3.247,.21,2.219,1.799,.369)
    box(g,6,WOOD,-1.847,3.228,.691,.144,2.761,1.232)
    edge(-1.792,.427,2.342,4.154,.39,.216,WHITE)
    edge(-1.332,.483,2.284,4.201,.565,.194,spread)
    edge(-1.772,-1.201,2.474,3.211,.596,.177,MILK)
    edge(-1.764,-1.217,3.273,4.051,.592,.169,MILK)
    box(b,51,accent,.028,3.241,.781,.497,1.952,.049)
    for x in (-.175,.242):box(b,51,SAND,x,3.241,.811,.016,1.947,.024)
    for a in (-1,1):
        y=3.246+a*1.257
        box(g,4,WOOD,-1.53,y,.322,.507,.567,.557)
        for z in (.211,.452):
            box(b,4,TEAK,-1.261,y,z,.059,.485,.183)
            box(b,68,BRUSH,-1.223,y,z,.032,.184,.042)
        tube(b,68,BRUSH,(-1.469,y,.599),(-1.469,y,.947),.028,7)
        tube(b,51,CREAM,(-1.469,y,.872),(-1.469,y,1.142),.18,10,.119)
        tube(b,67,GLINT,(-1.469,y,.865),(-1.469,y,.88),.142,9)
    # Keep the full door axis clear of the chair-height worktop.
    box(g,4,WOOD,1.834,3.25,.718,.436,1.753,.087)
    for y in (2.52,3.94):box(g,4,TEAK,1.835,y,.366,.412,.076,.729)
    box(b,69,PANEL,1.824,3.851,.793,.348,.234,.059)
    tube(b,22,MILK,(1.745,2.639,.754),(1.745,2.639,.882),.061,10)
    box(b,69,NAVAL,1.761,2.963,.78,.141,.172,.023)
    return g,b

@lru_cache(maxsize=16)
def room(style,reverse):
    g,b,n=Mesh(),Mesh(),Mesh()
    m,c,trim,frame,accent,*_=HOUSES[style]
    # Enter from the gallery. Wool carpet and a stone entrance mat meet
    # the tile floor of an enclosed washroom opposite the hanging rail.
    box(g,51,SAND,-2.049,3.006,1.805,.122,5.999,3.61)
    wall(g,51,SAND,-2.078,.566,0.,0,H,.147)
    wall(g,51,SAND,1.704,2.111,0.,0,H,.147)
    door(g,b,51,SAND,1.135,.0,0,1.138,frame,2.283)
    box(g,4,DARKTEAK,.537,.502,1.113,.085,.981,2.226)
    box(b,68,BRUSH,.61,.896,1.082,.093,.147,.043)
    # A large framed opening at the seaward end.
    wall(g,m,c,-2.112,-1.621,5.963,0,H,.24)
    wall(g,m,c,1.614,2.112,5.963,0,H,.24)
    window(g,b,m,c,-1.621,1.614,5.963,0.,.641,2.891,1,frame)
    for x in (-1.628,1.625):box(g,0,trim,x,6.117,1.833,.165,.242,2.879)
    box(g,0,trim,0,6.172,.615,3.47,.381,.138)
    box(g,6,TEAK,0.,5.612,3.012,3.852,.327,.201)
    for a in (-1,1):
        for k in range(6 if a<0 else 4+reverse):
            x=a*(1.837-.11*k)
            box(n,51,SAND if k%2 else CREAM,x,5.546+.043*sin(k*3.7),1.648,.116,.097,2.625)
    for x in (-1.271,-.418):
        cap(g,4,WOOD,x,.689,.062,.831,1.111,2.338)
        box(b,6,DARKTEAK,x,1.253,1.216,.766,.056,2.176)
        box(b,68,IRON,x+.151,1.304,1.196,.041,.051,.341)
    patchtop(b,51,(.353,.261,.163),.131,3.436,.008,2.667,3.294)
    box(g,22,TILE,1.796,1.288,.489,.468,.641,.96)
    box(b,22,MILK,1.768,1.341,.998,.503,.651,.154)
    box(b,68,BRUSH,1.931,1.366,1.778,.057,.642,.963)
    box(b,69,PANEL,.0,3.2,3.37,.813,.827,.128)
    box(b,67,GLINT,.0,3.2,3.297,.693,.729,.043)
    return g,b,n

@lru_cache(maxsize=8)
def gallery(k):
    m,c,trim,frame,accent,*_=HOUSES[k]
    g,b=Mesh(),Mesh()
    # Floor opening and the central service riser.
    cap(g,4,WOOD,0,4.349,-.171,W,8.698,.171)
    for a in (-1,1):
        wid=W*.5-1.642
        x=a*(1.642+wid*.5)
        cap(g,4,WOOD,x,11.727,-.171,wid,D-8.698,.171)
        cap(g,51,c,a*2.88,11.721,0.,2.411,5.986,H)
        cap(g,6,TEAK,a*2.924,8.677,.033,1.622,.16,2.315)
        box(b,68,BRUSH,a*2.411,8.562,1.073,.068,.11,.201)
        cap(g,68,frame,1.636*a,11.292,.0,.067,5.166,1.073)
        for y in (2.71,11.812):
            cap(g,m,c,a*W*.5,y,.0,.234,6.116,H)
        cap(g,m,c,a*W*.5,7.347,0,.261,3.134,H)
        for z in (0.,H-.239):
            box(g,0,trim,a*W*.5,7.437,z+.121,.457,15.199,.248)
        for y in (-.132,D-.01):
            cap(g,0,trim,a*W*.5,y,0.,.619,.469,H)
    cap(g,4,WOOD,0.,14.248,-.176,3.302,1.121,.176)
    box(g,68,frame,0.,13.887,.537,3.13,.117,1.079)
    wall(g,m,c,-4.309,-1.401,14.637,0.,H)
    wall(g,m,c,1.401,4.309,14.637,0.,H)
    window(g,b,m,c,-1.401,1.401,14.637,0.,1.05,2.714,1,frame)
    for y in (-.118,14.784):
        box(g,0,trim,0.,y,H-.137,W+.491,.442,.22)
        box(g,68,frame,0.,y,H-.303,W+.435,.376,.111)
    for x in (-10.64,-5.36,0.,5.36,10.64):
        box(g,68,frame,x,7.354,3.362,1.171,.293,.134)
        box(b,67,GLINT,x,7.354,3.277,1.081,.224,.061)
    patchtop(b,51,PLUM if k%2 else TEAL,0.,7.35,.015,W,1.411)
    for y in (6.782,7.91):patchtop(b,51,GOLD,0,y,.019,W,.028)
    return g,b


@lru_cache(maxsize=4)
def verandah(k):
    g,b=Mesh(),Mesh()
    m,c,trim,frame,accent,*_=HOUSES[k]
    box(g,0,trim,0,-.628,.033,4.087,1.369,.188)
    for a in (-1,1):
        box(g,68,frame,1.925*a,-1.238,.631,.064,.067,1.067)
        box(b,68,frame,1.919*a,-.646,1.144,.083,1.264,.069)
        box(g,70,GLASS,1.924*a,-.644,.614,.036,1.092,.832)
    box(g,68,frame,0,-1.236,1.144,3.988,.072,.067)
    box(g,68,frame,0,-1.238,.229,3.988,.052,.058)
    if not k%2:
        box(g,70,GLASS,0.,-1.228,.624,3.839,.048,.823)
        for a in (-1,0,1):cap(b,68,frame,a*.965,-1.246,.22,.043,.069,.914)
    else:
        for j in range(-11,12):box(b,68,frame,j*.157,-1.244,.649,.032,.034,.938)
    if k==1:
        for a in (-1,1):b.beam(68,frame,(1.857*a,-.128,-.611),(1.857*a,-1.172,-.027),.069,.096,(1,0,0))
    return g,b

@lru_cache(maxsize=4)
def stem(k):
    m,c,trim,frame,accent,*_=HOUSES[k]
    g,b=Mesh(),Mesh()
    stair(g,b,0,8.698,0.,22,frame)
    for a in (-1,1):cap(g,51,SAND,a*1.584,11.18,0,.113,5.041,H)
    cap(g,0,TILE,0,13.733,0,3.175,.115,H)
    return g,b

def lobby(s,k):
    g,b=Mesh(),Mesh()
    m,c,trim,frame,accent,bg,name,sub=HOUSES[k]
    cap(g,0,STONE,0,D*.5,-.803,W+.122,D+.092,.638)
    cap(g,22,MILK,0,D*.5,-.166,W,D,.166)
    for a in (-1,1):
        for j in range(4):
            y=.213+4.778*j
            cap(g,0,trim,a*12.416,y,0,.621,.684,H)
        cap(g,m,c,a*12.532,7.37,0.,.252,14.75,H)
        for x in (2.331,7.412):
            cap(g,0,trim,a*x,0.,0.,.571,.759,H)
    wall(g,51,c,-W*.5,W*.5,D-.104,0,H,.276)
    portal(s,4.207,frame)
    for a in (-1,1):
        for x in (4.88,9.94):glazing(s.sub(a*x,.104),4.759,3.572,.206,frame,1.491)
        for y in (4.281,11.372):cap(g,0,TILE,a*2.231,y,0.,.489,.497,H)
        cap(g,51,SAND,a*3.047,11.814,0.,2.713,5.812,H)
        cap(g,4,TEAK,a*3.201,8.87,0.,1.039,.056,2.493)
        cap(b,68,BRUSH,a*3.498,8.849,.971,.043,.093,.191)
    for x in (-1.15,1.15):patchtop(b,0,LIMESTONE,x,4.323,.012,.109,7.653)
    # A covered portico, brass entrance lamps and protective stone bollards.
    box(g,68,frame,0.,-1.986,3.245,9.719,4.471,.252)
    box(g,51,trim,0,-1.948,3.433,9.913,4.721,.158)
    box(b,6,WOOD,0,-1.97,3.063,9.558,4.273,.143)
    for a in (-1,1):
        cap(g,0,TILE,4.332*a,-3.772,0.,.397,.397,3.074)
        box(g,68,frame,a*4.332,-3.772,1.634,.425,.425,1.942)
        for y in (-3.534,-1.523):
            for x in (1.194,3.328):box(b,67,GLINT,x*a,y,2.969,.348,.271,.092)
        for y in (-3.619,-.731):
            bollard(s.sub(3.217*a,y),frame)
    # Reception, wall of individual key cubbies, writing and bag counter.
    x0=7.821
    box(g,6,DARKTEAK,x0,5.387,.551,5.496,1.,1.102)
    box(g,0,trim,x0,5.337,1.151,5.673,1.212,.112)
    box(g,51,c,x0,7.897,1.782,8.598,.246,3.534)
    for i in range(19):
        box(b,4,WOOD,x0+(.283*i-2.543),4.868,.612,.161,.062,.887)
    box(b,6,DARKTEAK,x0,7.659,2.029,4.227,.291,1.499)
    for i in range(13):
        box(b,4,WOOD,x0+(i-6)*.342,7.487,2.083,.034,.119,1.386)
    for i in range(5):
        box(b,4,WOOD,x0,7.492,1.392+i*.343,4.232,.166,.038)
    for i in range(37):
        x=x0+(i%12-5.5)*.342;z=1.581+(i*7%4)*.345
        box(b,68,GOLD,x,7.466,z,.071,.031,.11)
    for a in (-1,1):
        till(b,x0+a*1.633,5.251,1.211)
        if a<0 or k%2:spot(s,x0+a*1.25,6.78,-87.,3 if a<0 else 4,.013,ALL,TALK)
        if a<0 or k==1:
            spot(s,x0+a*1.488,4.114,93.,-2 if k%2 else 20,.013,DAILY)
            suitcase(s.sub(x0+a*1.993,4.224,.006,.124),k)
        else:walk(s,3.528,2.764,9.237,2.528,.019,-1,DAILY)
        for z0 in (1.557,2.278):box(b,68,frame,x0+a*3.211,7.597,z0,.377,.29,.47)
    # Breakfast room with a real aisle to the street.
    t=s.sub(-7.856,.772)
    shopfit.fit(t,'diner',8.684,8.842,accent)
    spot(t,-3.632,3.418,0.,4,.026,(5,19))
    for j,y in enumerate((1.977,4.173,6.372)):
        for a in (-1,1):
            if j==1 and a>0:continue
            spot(t,2.681,y+a*.773,-90*a,z=.061,clip=SEATED if j==2 else CHAT,hours=(6,20))
    for x in (-8.63,8.44):
        cap(g,51,TILE,x,11.977,0,8.277,5.604,H)
        for dx in (-1.837,1.837):
            cap(g,4,TEAK,x+dx,9.119,0.,1.42,.181,2.34)
            box(b,68,IRON,x+dx+.42,9.018,1.04,.063,.041,.231)
    for a in (-1,1):lightwell(s.sub(0.,4.491+2.177*a,3.03),2.793,.412)
    for x in (4.688,7.706,10.467):lightwell(s.sub(x,4.459,2.923,pi*.5),4.081,.521)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(0.,-4.427,3.633),name,8.97,1.019,bg,second=sub,style='plain',material=68)
    named(s.sub(x0,7.677,3.123),'前台  ·  RECEPTION',4.236,.512,bg,style='plain',material=68)
    hanging(s.sub(.0,8.322,2.813),'客房   ↑    /   ROOMS',2.927,.711,bg=bg)
    for x in (-11.553,11.438):
        t=s.sub(x,1.386,.0)
        g=Mesh()
        tube(g,0,TILE,(.0,0.,.0),(.0,0.,.62),.359,10,.481)
        tube(g,36,TEAK,(.0,0.,.612),(.0,0.,.641),.428,10)
        t.put(g,1)
        t.plant(16,0,0,.616,1.659,k*1.15,1)

@indoor
def hotel(s,k,levels):
    m,c,trim,frame,accent,bg,name,sub=HOUSES[k]
    p=s.scene
    s.block(0.,D*.5,W,D,levels*H+.81)
    footprint(s,0.,D*.5,W,D,0,1,1)
    footprint(s,0.,3.127,3.615,8.82,2,1,1)
    footprint(s,5.131,2.364,10.,2.511,2,1,1)
    footprint(s,-4.491,2.112,9.,1.639,2,1,1)
    lobby(s,k)
    for level in range(levels):
        u=s.sub(0,0,H*level)
        if level+1<levels:
            g,b=stem(k)
            u.put(g,10,True);u.put(b,3)
        if level==0:continue
        g,b=gallery(k)
        u.put(g,10,True);u.put(b,1)
        for back in (0,1):
            for j,x in enumerate(COLS):
                if back and j in (2,3):continue
                t=u.sub(x,8.681 if back else 6.058,0.,0. if back else pi)
                g,b,n=room(k,back)
                t.put(g,10,True);t.put(b,1);t.put(n,3)
                style=(j+level+back)%4
                g,b=madebed(style)
                t.put(g,10,True);t.put(b,3)
                tv,n=receivers.chassis(.943,.347,style)
                t.sub(1.718,3.292,1.121,pi*1.5).put(tv,1)
                t.sub(1.718,3.292,1.121,pi*1.5).put(n,3)
                p.stats['hotel_rooms']+=1
                if not back and (k==2 or k==3 and j%3 or k==0 and j in (0,5)or k==1 and level>=2 and j in (1,4)):
                    v=u.sub(x,0.)
                    g,b=verandah(k)
                    v.put(g,11);v.put(b,1)
                    if (level*5+j)%3==0:
                        plantbed(v.sub(1.151,-.594,.136),1.181,0,j,.294)
                if back and (level+j)%2:airbox(u.sub(x-1.512,15.107,1.073,pi),.91)
                if (level*3+j*5+back)%12==2:spot(t,1.007,4.954,91.,z=.012,hours=(15,23))
        if level%2:walk(u,-10.23,7.351,9.977,7.418,.031,-1,DAILY)
        for x in (-3.381,3.381):
            named(u.sub(x,8.591,2.629),'←   '+str(level+1)+' F   →',1.386,.462,bg,style='plain',material=68)
    z=levels*H
    b=Mesh()
    cap(b,0,TILE,0.,D*.5,z-.141,W+.54,D+.222,.263)
    parapet(b,trim,0.,D*.5,z+.077,W+.336,D+.078,.627)
    for side in (-1,1):
        for x in (4.903,11.343):cap(b,68,BRUSH,x*side,3.841,z+.083,1.692,1.336,1.143)
        cap(b,68,frame,side*11.783,-.512,.171,.121,.151,z)
        for level in range(1,levels):
            box(b,0,trim,side*11.768,-.348,H*level+.156,.194,.416,.143)
    if k in (1,2):
        pitched(b,b,0.,D*.5,z+.69,W+.632,D+.746,2.226,frame,5,ROSE if k==2 else ASH,.11)
    else:
        cap(b,51,c,0.,11.291,z+.11,5.966,5.614,2.253)
        cap(b,68,frame,0.,11.291,z+2.349,6.183,5.791,.199)
        for x in (-6.316,0.,6.316):cap(b,68,frame,x,.063,z+.1,.163,.273,2.477)
        named(s.sub(0.,-.224,z+1.749),name,15.918,1.971,bg,second=sub,style='transit',kind=11)
    s.put(b,10,True)
    a=s.sub(3.475,6.812,z+(.168 if k not in(1,2)else 2.692))
    aerials.equipment(Local(p,a.origin,aerials.bearing(a)),k,0)
    p.destination(name,s,0,1.516,.072)
    p.stats['hotels']+=1
    p.stats['hotel_floors']+=levels

