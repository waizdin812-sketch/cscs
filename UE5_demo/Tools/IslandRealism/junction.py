"""Jiankou waterfront terminus. The portals, ticket windows, shop units
and platform all align on the existing travel and destination coordinates.
"""
from functools import lru_cache
from interchange import *
from porttown import trace
from math import atan2
import shopfit,halls,yards,wirework,freight

BLUESTONE=(.289,.296,.267)
BURGUNDY=(.268,.065,.039)
MASONRY=(.412,.151,.079)
SAND=(.621,.543,.419)
OCHRE=(.419,.305,.183)
CANOPY=(.117,.252,.19)
PINE=(.039,.138,.1)
BRASS=(.549,.35,.101)
POST=(.102,.125,.113)
DARK=(.048,.058,.053)
SHELL=(.638,.621,.531)
ROOF=(.146,.196,.191)
ORANGE=(.811,.322,.063)
BOARD='#0d342d'
SUN='#f8d291'
BLUEBOARD='#0c3455'

def tickets(s,n,header,secondary,mode=0):
    # A walk-in office with two service aisles, low cashier partitions,
    # waist-high tray slot and an individual screen at each station.
    g,b=Mesh(),Mesh()
    c=(PINE,TEAL,NAVAL)[mode];material=(4,4,68)[mode]
    bg=(BOARD,'#15545b',BLUEBOARD)[mode]
    w=n*2.609
    box(g,51,SHELL,0.,3.36,2.186,w+.411,.239,4.372)
    box(g,68,c,.0,1.621,4.263,w+.611,4.071,.336)
    box(g,material,c,.0,.0,.528,w,.93,1.039)
    box(g,0,LINEN,.0,.0,1.078,w+.239,1.169,.114)
    box(g,68,POST,.0,.0,.163,w+.146,1.013,.169)
    box(g,material,c,0.,0.,3.542,w+.134,.439,1.421)
    for a in (-1,1):
        cap(g,0,BLUESTONE,a*(w*.5+.126),.0,0.,.397,.811,4.198)
        cap(g,51,SHELL,a*(w*.5+.126),2.511,.0,.251,1.633,4.297)
        for j in range(3):box(b,4,TEAK,a*(w*.5+.126),1.789,1.373+.352*j,.074,.089,.619)
        for u in (-.107,.0,.107):
            box(b,68,BRASS,a*(w*.5+.126+u),-.423,2.092,.042,.057,3.85)
    for i in range(n):
        x=(i-(n-1)*.5)*2.609
        for a in (-1,1):
            box(g,68,BRASS,x+a*1.283,.12,1.987,.076,.177,1.729)
            box(b,68,BRUSH,x+a*1.111,-.486,1.159,.068,.068,.183)
            tube(b,68,POST,(x+a*.882,-.322,1.129),(x+a*.882,-.322,1.39),.029,7)
        box(g,70,GLASS,x,.117,2.158,2.521,.022,1.403)
        box(b,68,BRASS,x,.116,1.418,2.482,.119,.056)
        box(b,68,BRUSH,x,-.178,1.149,.578,.454,.019)
        box(b,68,IRON,x+.636,-.451,1.309,.371,.094,.253)
        box(b,69,PINE,x+.633,-.504,1.31,.354,.014,.184)
        box(b,69,BEIGE_OFFICE,x+.644,2.912,.957,1.173,.518,.192)
        box(b,68,IRON,x+.626,2.883,.522,.973,.388,.922)
        box(b,69,PANEL,x+.621,3.178,1.946,1.014,.127,.738)
        box(b,69,TILE,x+.621,3.094,1.921,.946,.052,.617)
        till(b,x-.719,.286,1.138)
        lightwell(s.sub(x,1.763,3.814),1.492,.324)
        text=('综合服务','改签退票','售票','售票','行李托运','售票')[i%6]
        named(s.sub(x,-.257,2.954),'0%d    %s'%(n-i,text),2.489,.461,bg,style='plain',material=68)
        spot(s,x,1.238,-91.,3+i%2,.011,DAILY,TALK)
        if i==0 or i%3==2:continue
        spot(s,x+.119,-1.041,85.,z=.026,hours=DAILY)
        if i%2:
            suitcase(s.sub(x+.707,-1.24,.019,.4),i)
            spot(s,x-.165,-2.339,96.,z=.026,hours=DAILY)
        else:
            spot(s,x+.412,-1.646,126.,4,.033,DAILY,TALK)
    for i in range(n+1):
        t=s.sub((i-n*.5)*2.609,-2.589,.0,pi*.5)
        barrier(t,3.31)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(.0,-.515,3.873),header,min(8.94,w*.864),.962,bg,SUN,second=secondary,material=68,style='plain')
    footprint(s,0.,1.473,w+.562,4.177,0,1,1)
    s.scene.stats['station_windows']+=n

BEIGE_OFFICE=(.579,.557,.431)

def snack(s,label,second,use='diner',w=9.,d=9.162,style=0):
    lead,ink,bg=[(PINE,SAND,BOARD),(PLUM,MILK,'#71261c'),(TEAL,FLAX,'#113e40'),(NAVAL,SHELL,BLUEBOARD)][style]
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        cap(g,51,SHELL,a*w*.5,d*.5,.0,.192,d,4.189)
        cap(g,0,ink,a*(w*.5-.097),.0,.0,.421,.342,4.176)
        l=w*.5-1.166
        glazing(s.sub(a*(1.177+l*.5),.016),l,3.056,.757,lead,1.68)
        box(g,4,lead,a*1.107,0.,1.704,.158,.244,3.351)
        box(b,68,BRASS,a*1.077,-.139,1.44,.043,.041,2.716)
    cap(g,51,SHELL,.0,d,.0,w,.213,4.114)
    cap(g,4,lead,0.,.0,3.039,w,.274,1.176)
    cap(g,51,SHELL,0.,d*.5-.156,4.017,w+.177,d+.576,.213)
    cap(g,52,ink,0.,d*.5,.0,w-.166,d-.16,.033)
    for x in (0.,-2.824,2.824):
        box(b,67,GLINT,x,-.263,4.192,1.312,.229,.114)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(.0,-.234,3.607),label,w*.761,.909,bg,second=second,material=68,style='plain')
    shopfit.fit(s.sub(.0,.0,.037),use,w-.441,d-.325,lead)
    if use=='diner':
        spot(s,-w*.5+1.147,3.632,0.,4,.051,DAILY)
        for j,y in enumerate((1.974,4.172,6.372)):
            for sign in (-1,1):
                if (j+sign+style)%5==0:continue
                spot(s,w*.5-1.876,y+sign*.776,-90.*sign,z=.081,clip=CHAT if j%2 else SEATED,hours=DAILY)
    else:
        spot(s,-w*.34,4.522,22.,z=.052,hours=DAILY)
        spot(s,w*.189,6.382,-95.,z=.058,hours=DAILY)
    footprint(s,0.,d*.5,w,d,0,1,1)
    footprint(s,.0,1.353,1.591,3.424,2,1,1)
    s.scene.stats['terminal_shops']+=1
    if use=='diner':s.scene.stats['terminal_dining']+=1

def timeboard(s,label,rows,bg=BOARD):
    # Wide schedule cabinet with individual high-contrast rows.
    n=len(rows)
    g=Mesh()
    w=6.28
    for x in (-2.395,2.395):
        cap(g,68,PINE,x,.0,.0,.179,.235,1.616)
        cap(g,0,BLUESTONE,x,.0,.0,.511,.73,.312)
        box(g,68,BRASS,x,.0,.472,.201,.271,.147)
    cap(g,68,POST,.0,.0,1.079,w+.172,.421,.976+n*.461)
    for i,txt in enumerate([label]+rows):
        z=1.426+.461*(n-i)+(.138 if not i else 0.)
        s.scene.atlas.label(g,txt,(.0,-.222,z),w,.681 if i==0 else .414,bg if i%2 else '#142422',
                            SUN if not i or i==2 else '#fffee3',style='plain')
    s.put(g,10,True)
    footprint(s,0.,0.,w,.622,0)
    spot(s,-1.743,-1.912,68.,z=.023,hours=DAILY)
    suitcase(s.sub(-2.274,-1.739,.026,.221),2)
    spot(s,1.021,-2.436,103.,-2,.02,DAILY,TALK)
    spot(s,1.922,-2.747,136.,18,.022,DAILY)
    s.scene.stats['timeboards']+=1

@lru_cache(maxsize=16)
def archbay(span,key):
    # Tall glazed Romanesque openings on a weathered stone plinth.
    # Spandrels fill up to the flat cornice. The paired wedges have
    # separately cut imposts and an oversized keystone at the crown.
    g,b=Mesh(),Mesh()
    outer=span*.5
    r=outer-.61
    z=4.713
    cap(g,0,BLUESTONE,0.,.0,.0,span,.62,1.172)
    cap(g,0,SAND,0.,.0,1.088,span,.739,.221)
    cap(g,70,GLASS,0.,0.,1.271,2*r,.059,z-1.259)
    for y in (-.207,.189):box(g,68,PINE,0.,y,z,span-.94,.147,.14)
    for a in (-1,1):
        x=a*(outer-.281)
        cap(g,1,MASONRY,x,.0,1.157,.672,.567,z-1.103)
        cap(g,0,SAND,x,.0,z-.19,.685,.797,.239)
        for i in range(2):
            box(b,0,OCHRE,x,-.317,1.838+i*1.749,.653,.155,.124)
    for i in range(5):
        x=(i-2)*r*.499
        box(g,68,POST,x,.0,(z+1.23)*.5,.089,.288,z-1.183)
    for v in (1.776,3.371):
        box(g,68,PINE,0.,0.,v,r*2.,.183,.089)
    for i in range(16):
        a=i*pi/16;b0=(i+1)*pi/16
        def q(t,rad=0.,y=0.):return (rad*cos(t),y,z+rad*sin(t))
        g.face(70,GLASS,[q(.0),q(a,r),q(b0,r)],normal=(0.,-1.,0.))
        if i%2==0:g.beam(68,PINE,q(.0,0.,-.075),q(a,r,-.075),.128,.083)
        g.beam(68,POST,q(a,r),q(b0,r),.562,.212)
        for side in (-1,1):
            u=q(a,r+.052,.273*side)
            v=q(b0,r+.052,.273*side)
            g.face(1,MASONRY,[u,v,(v[0],v[1],8.103),(u[0],u[1],8.103)],normal=(0,side,0))
        rad=r+(.397 if i in (7,8)else .233)
        tone=tint(SAND,.893+.081*cos(i*3.319+key))
        b.beam(0,tone,q(a,rad,-.331),q(b0,rad,-.331),.237,.511 if i in(7,8)else .349)
    for a in (-1,1):
        cap(g,1,MASONRY,a*(outer-.281),.0,z,.626,.516,8.17-z)
    for h,wide,mat,c in [(7.954,.69,0,SAND),(8.136,.773,1,MASONRY),(8.315,.879,0,OCHRE),(8.518,1.09,0,SAND),(8.697,1.148,68,ROOF)]:
        box(g,mat,c,0.,.0,h,span+.007,wide,.21)
    for x in (-.83,.0,.83):
        if abs(x)>.01:box(b,0,OCHRE,x,-.461,8.129,.22,.187,.162)
    return g,b

def flank(s,n,length,key=0):
    w=length/n
    for j in range(n):
        t=s.sub((j-(n-1)*.5)*w,.0)
        g,b=archbay(w,(j+key)%2)
        t.put(g,10,True);t.put(b,1)
    footprint(s,0.,.0,length,.654,0,1,1)

def lunette(s,front=True):
    g,b=Mesh(),Mesh()
    # Ribbed fanlight and the tall entry piers.
    def radial(a,r,y):return (-r*cos(a),y,7.712+r*.787*sin(a))
    for j in range(24):
        a=j*pi/24;u=(j+1)*pi/24
        g.face(70,GLASS,[radial(.0,.0,0.),radial(a,9.246,.0),radial(u,9.246,.0)],normal=(0,-1,0))
        if j%2==0:g.beam(68,PINE,radial(a,.0,-.142),radial(a,9.226,-.142),.331,.123)
        for r,d,h,m,c,y in ((1.761,.19,.129,68,BRASS,-.196),(5.421,.237,.111,68,POST,-.141),
                 (9.266,.656,.491,68,PINE,0.),(9.594,1.284,.38,0,SAND,0.),
                 (10.354,.894,1.342,1,MASONRY,0.),(11.162,1.338,.441,0,SAND,.0),
                 (11.447,1.458,.14,68,ROOF,.0)):
            g.beam(m,c,radial(a,r,y),radial(u,r,y),d,h)
        if j%2==0:
            b.beam(0,tint(SAND,1.+.06*sin(j)),radial(a,9.809,-.321),radial(a,11.123,-.321),.484,.386)
    for side in (-1,1):
        cap(g,1,MASONRY,10.334*side,.0,.0,2.148,1.427,7.813)
        cap(g,0,BLUESTONE,10.334*side,.0,0.,2.281,1.881,1.342)
        cap(g,0,SAND,10.334*side,.0,1.247,2.418,2.004,.216)
        for z in (2.139,4.521,6.498):
            box(g,0,SAND,10.334*side,-.071,z,2.209,1.616,.131)
        cap(g,0,SAND,side*10.334,.0,7.237,2.356,1.786,.574)
        cap(g,0,OCHRE,side*10.334,.0,7.189,2.451,1.898,.193)
        footprint(s,side*10.334,.0,2.327,1.788,0,1,1)
    for z in (6.018,6.986,7.541):
        box(g,0,SAND,0.,.0,z,18.667,1.377,.358)
    cap(g,1,MASONRY,0.,.0,6.167,18.719,.711,1.387)
    if front:
        portal(s,6.246,PINE)
        for a in (-1,1):
            glazing(s.sub(6.292*a,.0),5.812,5.886,.607,PINE,1.246)
            cap(g,0,SAND,3.221*a,.0,.0,.578,.864,5.93)
            cap(g,68,PINE,3.221*a,.0,.131,.604,.878,4.365)
            for i in range(4):
                x=a*(2.116+2.162*i)
                g.beam(68,POST,(x,-.471,5.973),(x,-4.436,4.595),.088,.139,(1,0,0))
                cap(b,67,GLINT,x,-3.55,4.246,.487,.271,.11)
        cap(g,70,GLASS,0.,0.,3.267,5.982,.064,2.744)
        cap(g,68,PINE,0.,-2.293,4.281,19.141,4.61,.284)
        cap(b,4,WOOD,.0,-2.217,4.221,18.849,4.382,.124)
        cap(g,68,BRASS,0.,-4.596,4.256,19.279,.156,.242)
        named(s.sub(0.,-.796,6.789),'涧   口   站',9.813,1.783,BOARD,SUN,second='J I A N   K O U    ·    S T A T I O N',material=68,kind=11)
        hanging(s.sub(.0,-4.613,3.997),'进  站    /    DEPARTURES',5.03,.67,bg=BOARD,back='出口    /    EXIT')
    else:
        glazing(s,18.641,5.918,.961,PINE,1.889)
        halls.dial(s.sub(0.,-.407,10.81),2.08)
    s.put(g,10,True);s.put(b,1)

def tower(s):
    g,b=Mesh(),Mesh()
    cap(g,1,MASONRY,.0,.0,8.421,6.348,6.323,11.991)
    for a in (-1,1):
        for j in (-1,1):
            cap(g,0,OCHRE,a*3.037,j*3.037,8.381,.532,.532,12.338)
            for k in range(14):
                cap(b,0,SAND,a*3.062,j*3.062,8.811+k*.781,.541,.541,.193)
    for z,r,h in [(8.517,6.97,.259),(9.121,6.784,.169),(13.247,6.788,.292),(13.476,7.069,.19),(14.096,6.879,.233),(19.216,6.917,.19),(19.663,7.213,.254),(20.047,7.386,.316)]:
        box(g,0,SAND,0.,0.,z,r,r,h)
    for j in range(4):
        q=s.sub(0.,.0,0.,j*pi*.5)
        halls.dial(q.sub(.0,-3.248,16.642),2.223)
        t=Mesh()
        for x in (-1.556,0.,1.556):
            cap(t,68,POST,x,-3.192,9.891,.928,.19,2.841)
            for k in range(9):
                box(t,68,BRUSH,x,-3.369,10.048+.306*k,1.012,.264,.053)
            for a in (-1,1):box(t,0,SAND,x+.554*a,-3.31,11.343,.151,.331,2.875)
        box(t,0,SAND,0.,-3.342,9.837,4.7,.617,.219)
        for k in (-1,1):box(t,67,GLINT,k*1.691,-3.566,14.247,.481,.173,.142)
        for i in range(9):
            x0=-3.774+i*.839
            t.face(68,tint(CANOPY,1.+.09*sin(i*5)),[(x0,-3.774,20.183),(x0+.839,-3.774,20.183),
                  ((x0+.839)*.243,-.918,24.25),(x0*.243,-.918,24.25)],normal=(0,-1,.7))
            t.beam(68,BRUSH,(x0,-3.779,20.183),(x0*.243,-.924,24.25),.054,.058,(1.,0.,0.))
        q.put(t,11)
    cap(g,0,SAND,.0,.0,24.196,2.088,2.089,.316)
    cap(g,68,PINE,.0,.0,24.396,1.433,1.433,1.194)
    tube(g,68,CANOPY,(0,0,25.527),(0,0,27.393),1.291,8,.134)
    tube(g,68,BRASS,(0,0,26.712),(0,0,28.811),.091,7,.034)
    s.put(g,10,True);s.put(b,1)

@lru_cache(maxsize=2)
def archrib(strong):
    g,b=Mesh(),Mesh()
    def node(k,r):return (-r*cos(k*pi/24),.0,7.681+.79*r*sin(k*pi/24))
    for a in (-1,1):
        cap(g,0,BLUESTONE,10.137*a,.0,.0,.947,.957,1.132)
        cap(g,68,PINE,10.137*a,.0,1.059,.481,.583,6.751)
        cap(g,0,SAND,10.137*a,.0,1.067,1.059,1.076,.218)
        for z in (1.512,1.654,5.916,7.041,7.622):
            box(g,68,BRASS,10.137*a,.0,z,.551,.626,.078)
        for k in (-1,1):
            g.beam(68,PINE,(10.137*a,.0,5.442),(a*(10.137+2.178*k),.0,7.759),.246,.188)
            b.beam(68,BRASS,(10.137*a,.0,6.381),(a*(10.137+k),.0,7.629),.085,.087)
            cap(b,68,BRUSH,a*10.137,k*.292,1.616,.231,.06,5.611)
    for j in range(24):
        for r in (10.099,11.032):
            g.beam(68,PINE,node(j,r),node(j+1,r),.267,.154)
        g.beam(68,PINE,node(j,10.137),node(j,11.081),.163,.116)
        b.beam(68,BRASS,node(j,10.998),node(j+1,10.104),.084,.091)
        if strong:g.beam(68,POST,node(j,10.374),node(j+1,10.374),.144,.081)
    return g,b

def vault(s):
    g,b=Mesh(),Mesh()
    # Barrel-vault roof. Daylight strips remain true transparent surfaces
    # in both directions. Clerestory glazing crosses each longitudinal beam.
    def p(i,y,r=11.21):
        return (-r*cos(pi*i/24.),y,7.692+.791*r*sin(pi*i/24.))
    for j in range(24):
        for k in range(5):
            y=7.*k
            glass=j in (5,6,10,11,12,13,17,18)
            g.beam(70 if glass else 55,GLASS if glass else ROOF,p(j,y+3.5),p(j+1,y+3.5),7.014,.139)
            if glass:
                for yy in (1.75,3.5,5.25):b.beam(68,BRUSH,p(j,y+yy),p(j+1,y+yy),.057,.23)
        box(g,68,POST,*p(j,17.5,11.116),.133,35.311,.31)
    for side in (-1,1):
        x=21.213*side
        cap(g,0,SHELL,x,17.5,7.897,20.57,35.011,.258)
        cap(g,55,ROOF,x,17.5,8.154,20.57,35.011,.191)
        for j in range(3):
            u=(14.334+6.911*j)*side
            box(g,68,PINE,u,17.5,7.789,.195,35.043,.359)
        for j in range(6):
            y=j*7.
            box(g,68,PINE,x,y,7.719,21.994,.337,.331)
            if j>=5:continue
            for x0 in (13.491,19.872,28.757):
                lightwell(s.sub(side*x0,y+.207,6.782),3.811,.867)
        # Two smaller roof ventilators on each wing.
        for y in (12.963,27.983):
            box(g,68,BRUSH,side*24.386,y,9.064,3.414,3.363,1.531)
            cap(g,68,POST,side*24.386,y,9.879,3.664,3.667,.161)
            for i in range(7):
                box(b,68,DARK,side*26.126,y,8.662+i*.142,.063,3.111,.059)
    s.put(g,10,True);s.put(b,1)
    for j,y in enumerate(range(7,35,7)):
        t=s.sub(0.,y)
        g,b=archrib(j%2==0)
        t.put(g,10,True);t.put(b,1)
        for a in (-1,1):
            g=Mesh()
            tube(g,68,POST,(a*5.123,0.,6.691),(a*5.123,0.,14.609),.037,7)
            tube(g,68,PINE,(a*5.123,0.,6.471),(a*5.123,0.,6.971),.622,14,.17)
            tube(g,67,GLINT,(a*5.123,0.,6.327),(a*5.123,0.,6.464),.409,14,.594)
            t.put(g,11)

def exterior(s):
    floor(s,0.,17.5,63.178,35.248,0,(.57,.515,.429),2.126,PINE,.057)
    vault(s)
    lunette(s,True)
    lunette(s.sub(0.,35.),False)
    tower(s.sub(-21.392,3.218))
    for u in (-1,1):
        a=u*pi*.5
        for y in (0.,35.):
            flank(s.sub(u*21.376,y,.0,pi if y>0. else 0.),3,20.321)
        for y in (6.901,28.099):flank(s.sub(31.437*u,y,.0,a),2,13.807)
        t=s.sub(31.429*u,17.5,.0,a)
        portal(t,6.956,PINE)
        g=Mesh()
        cap(g,1,MASONRY,.0,.0,4.127,7.491,.484,4.636)
        cap(g,70,GLASS,.0,.0,3.28,6.921,.081,.846)
        for x in (-3.604,3.604):
            cap(g,0,SAND,x,.0,.0,.463,.759,8.741)
            cap(g,0,BLUESTONE,x,.0,.0,.713,1.132,1.12)
        for z in (4.216,7.938,8.388):box(g,0,SAND,0.,.0,z,7.39,.814,.341)
        t.put(g,10,True)
        sign=t.sub(0.,.481,5.147,pi)
        named(sign,'站  台    1   ↑'if u>0 else'接 驳 车    ↑',5.166,1.019,BOARD,SUN,
              second='PLATFORM    1'if u>0 else'BUSES',style='transit',material=68)
        for x in (11.52,18.093,24.861,30.982):
            t=s.sub(x*u,-.528)
            t.put(pilaster(),10,True)
    footprint(s,.0,1.68,4.021,9.616,2,1,1)

@lru_cache(maxsize=1)
def pilaster():
    g=Mesh()
    cap(g,1,MASONRY,0.,.0,0.,.789,.832,8.772)
    cap(g,0,BLUESTONE,0.,.0,.0,.883,.974,1.46)
    for z in (1.46,3.418,4.683,7.449,8.191):
        box(g,0,SAND,0.,.0,z,.899,.946,.197)
    cap(g,0,SAND,.0,.0,8.644,.973,1.049,.344)
    return g

def inside(s):
    q=s.sub(.0,.0,.058)
    tickets(q.sub(-20.476,12.432),6,'售 票 处    /    TICKETS','站 内 服 务    •    退 票    •    改 签')
    timeboard(q.sub(15.476,11.762),'列车时刻    /    DEPARTURES',[
        'K 182   北湾   08:30     1   站台','K 237   海岬   11:45     1   站台',
        'D 060   云港   13:10     1   站台','D 236   湾区   15:30     1   站台',
        'K 511   东崖   18:56     1   站台'])
    for j in range(4):
        t=q.sub(21.752+j*2.312,3.252,.0,pi)
        g,b=Mesh(),Mesh()
        cap(g,69,PINE,.0,.0,.0,1.487,.889,2.579)
        cap(g,69,LINEN,.0,-.419,.231,1.182,.231,1.893)
        cap(g,68,POST,.0,-.576,1.177,.94,.142,.681)
        cap(b,69,TEAL,.0,-.656,1.237,.848,.033,.531)
        cap(g,68,BRUSH,.0,-.641,.962,1.093,.377,.145)
        for x in (-.29,.28):box(b,69,DARK,x,-.698,.791,.342,.061,.151)
        t.put(g,10,True);t.put(b,1)
        named(t.sub(.0,-.496,2.344),'自助售票',1.211,.321,BOARD,style='plain',material=68)
        if j!=1:spot(t,.0,-1.247,91.,z=.03,hours=DAILY)
        footprint(t,0,0,1.57,1.31,0)
    for x,label,second,use,k in [(-25.841,'涧口站餐厅','DINING','diner',1),
            (-15.446,'候车便利店','MART','mart',0),(15.397,'旅人书报亭','BOOKS   AND   NEWS','book',3),
            (25.776,'钟楼咖啡','CLOCK   TOWER   CAFE','diner',2)]:
        t=q.sub(x,24.779)
        snack(t,label,second,use,9.583,9.573,k)
        trace(t,'jk_food%d'%int(x),[(0,-2.286),(0,.0),(.0,1.619)])
    # Keep the centre, the cross-platform aisle and the ticket queue clear.
    for i,x in enumerate((-6.13,6.13,23.287,28.182)):
        for j,y in enumerate((6.211,8.611,11.168,13.741)):
            g=q.sub(x,y,.0,pi if j%2==0 else 0.)
            seats(g,6,(i+j)%4,(9,27,38,34,11,37,12)[(j+i*3)%7])
    for i,x in enumerate((-5.652,.0,5.652)):
        for j,y in enumerate((21.451,24.131,26.312,29.157,31.256)):
            seats(q.sub(x,y,.0,pi if j%2==0 else 0.),7,i+j,(69,3,26,86)[(j+i)%4])
    for x in (-13.622,13.622):
        for a in (0,pi):
            t=q.sub(x,17.497,0.,pi*.5+a)
            if a==0:
                # The bridge deck remains usable without walking through
                # a baggage checkpoint or a closed ticket barrier.
                for side in (-1,1):
                    g,b=Mesh(),Mesh()
                    box(g,68,BRUSH,1.473*side,.0,.527,.44,2.346,1.054)
                    box(g,69,PINE,1.473*side,.0,1.081,.46,2.414,.139)
                    for j in (-1,1):
                        box(b,69,BLACK,1.473*side,.942*j,1.167,.318,.413,.081)
                        box(b,66,(.118,.892,.278),1.473*side,1.216*j,.727,.28,.031,.111)
                    t.put(g,10,True);t.put(b,1)
                    footprint(t,1.473*side,.0,.621,2.416,0)
            hanging(t.sub(0.,-.417,3.235),'出 口    ↑' if a==0 else'检 票   /   1   站台    ↑',
                4.744,4.487,bg=BOARD,back='')
        spot(q,x-2.29,18.512,206.,9 if x<0 else 10,.026,ALL)
    for a in (-1,1):
        for x in (8.93,29.796):
            t=q.sub(a*x,21.211)
            binbox(t)
        for x in (8.04,23.718):
            g=Mesh()
            patchtop(g,0,BLUESTONE,a*x,17.5,.016,13.6,.281)
            for v in (-1,1):patchtop(g,68,BRASS,a*x,17.5+v*.206,.016,13.6,.047)
            q.put(g,1)
        walk(q,1.133*a,2.294,1.157*a,18.756,.023,4 if a>0 else -2)
        walk(q,a*2.234,16.776,a*27.009,16.928,.028,3 if a>0 else 20)
        walk(q,28.171*a,20.783,14.257*a,20.943,.027,-1)
        for j in range(4):
            x=(3.166+j*1.692)*a
            spot(q,x,2.561+sin(j)*.362,-45*a-87,z=.036,hours=DAILY,clip=TALK if j%2 else 0)
            if not j%2:suitcase(q.sub(x+.596,2.791,.021,j*.874),j)
        for j in range(2):
            t=q.sub(a*(21.932+3.112*j),14.357,.019)
            spot(t,-.347,.0,17.,3 if j==1 else 20,clip=TALK)
            spot(t,.673,.225,-159.,-2 if a<0 else 4)
    hanging(q.sub(.0,13.773,4.791),'←   售票处      /      站台   1   →',9.742,10.927,bg=BOARD,
            back='正门出口    ↑     M1   环岛线')
    for x in (-29.,29.):
        g=Mesh()
        floorarrow(g,x,17.5,.027,.0,PINE,1.741)
        q.put(g,1)
    trace(s,'jk_hall',[(0.,-4.215,.067),(.0,17.5,.067),(52.,17.5,.073)])
    trace(s,'jk_cross',[(-41.227,17.52,.066),(0.,17.521,.079)])
    trace(s,'jk_office',[(0.,5.047,.072),(-19.204,5.047,.067),(-19.204,11.33,.074)])

@lru_cache(maxsize=1)
def parasol():
    # Asymmetric V canopy with a central gutter and stone plinth.
    g,b=Mesh(),Mesh()
    cap(g,0,BLUESTONE,.0,.0,.0,.831,1.161,.657)
    cap(g,68,PINE,.0,.0,.561,.429,.573,4.264)
    for v in (-1,1):
        g.beam(68,PINE,(.0,.0,2.873),(5.651*v,0.,5.109),.169,.194)
        g.beam(68,PINE,(.0,.0,4.416),(6.873*v,0.,5.274),.286,.251)
        b.beam(68,BRASS,(.0,.0,3.616),(2.143*v,0.,4.698),.107,.128)
        for j in range(5):
            x=v*(.728+j*1.32)
            box(g,68,PINE,x,.0,4.472+.12*abs(x),.143,7.323,.206)
        g.beam(55,ROOF,(0.,.0,4.691),(v*7.092,.0,5.552),7.326,.158)
        box(g,68,BRASS,v*7.063,.0,5.52,.18,7.327,.281)
        box(b,68,POST,v*4.431,.0,4.794,.33,7.316,.19)
        for y in (-1.854,1.854):
            box(b,67,GLINT,v*4.431,y,4.683,.201,2.87,.079)
        for z in (1.021,1.178):box(b,69,ORANGE,.0,.0,z,.441,.59,.076)
    return g,b

def staff_exit(s):
    # Keep the last fence panels between the platform and the main
    # line. The opening aligns with the independent transfer walk.
    wirework.fence(s,42.146,-67.209,50.078,-67.209,False,True)
    wirework.fence(s,54.637,-67.209,58.,-67.209,False,True)
    g,b=Mesh(),Mesh()
    for x in (50.078,54.637):
        cap(g,68,PINE,x,-67.209,.0,.218,.316,3.256)
        cap(g,0,STONE,x,-67.209,.049,.461,.49,.591)
        for z in (.771,.962,1.153):box(b,69,AMBER,x,-67.209,z,.236,.328,.091)
    box(g,68,PINE,52.358,-67.209,3.289,5.223,.542,.132)
    for x in (51.112,53.63):box(b,67,GLINT,x,-67.209,3.172,.613,.188,.067)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(52.358,-67.209,2.824,pi),'铁路货场   ↑   货运查验',4.187,.604,BOARD,
          back=False,style='plain',material=68)
    named(s.sub(52.358,-67.297,2.824),'↑   涧口站   /   1 站台',4.187,.604,BOARD,
          back=False,style='plain',material=68)
    footprint(s,52.358,-67.209,3.82,2.384,2,0,1)

def platform(s):
    # Keep 52m along the walking line clear, plus the whole edge strip.
    # The former 4m apron belonged to the demolished platform.
    yards.jointed(s,50.,17.501,16.163,170.036,0,(.481,.46,.409),.056,2.216)
    yards.jointed(s,36.978,17.5,11.543,15.982,52,SHELL,.061,1.941)
    footprint(s,0.,17.5,63.471,2.141,2,1,1)
    footprint(s,50.,17.5,16.2,169.914,2,1,1)
    for i in range(17):
        t=s.sub(50.,-62.5+10*i)
        b,d=Mesh(),Mesh()
        patchtop(b,59,LINEN,7.767,0.,.069,.196,9.999)
        patchtop(b,59,AMBER,5.851,.0,.066,.491,10.)
        patchtop(b,59,PINE,5.411,.0,.069,.094,10.)
        for k in range(4):
            for j in range(25):
                y=-4.93+.408*j
                patchtop(d,69,ORANGE,5.665+k*.119,y,.075,.049,.31)
        t.put(b,11);t.put(d,3)
    for j in range(21):
        y=17.5+(j-10)*7.32
        # Leave a real subway-to-platform axis, also at the centre car.
        t=s.sub(48.141,y,.057)
        g,b=parasol()
        if j==10:
            # A suspended centre panel, carried off both adjacent trusses.
            g,b=Mesh(),Mesh()
            for a in (-1,1):
                g.beam(55,ROOF,(0.,.0,4.691),(a*7.092,.0,5.552),7.326,.158)
                box(g,68,BRASS,a*7.063,.0,5.52,.18,7.327,.281)
                box(g,68,PINE,a*5.267,.0,5.073,.273,15.037,.383)
        t.put(g,10,True);t.put(b,1)
        if j==10:continue
        footprint(t,.0,.0,.949,1.316,0)
        if j%4==2:
            named(t.sub(.383,.0,2.239,pi*.5),' 1 ',.773,.834,BOARD,style='plain',material=68)
        if j%2==0 and abs(j-10)>1:
            for sign in (-1,1):
                seats(t.sub(sign*.816,2.938,.012,sign*pi*.5),5,j,(3,19,21,2)[(j+sign)%4])
        if j%5==1:
            hanging(t.sub(4.262,.0,3.168),'1     涧 口 站',3.957,1.824,bg=BOARD)
            binbox(t.sub(-.886,-.871))
        if j%3==1:
            spot(t,4.912,2.601,8.,z=.018,hours=DAILY)
            suitcase(t.sub(4.832,3.231,.0,.45),j)
    for j in range(5):
        y=17.5+(j-2)*22.
        for sign in (-1,1):
            t=s.sub(55.014,y+2.369*sign,.073)
            spot(t,.071,.029,31.*-sign,3 if j==3 else -1,.021,DAILY)
            spot(t,-1.088,.162*sign,sign*62.,4 if j%2==1 else 20,.022,DAILY,TALK)
        spot(s,56.367,y-1.996,117.,9 if j%2==1 else 4,.074,DAILY,TALK)
        walk(s,50.54,y-6.719,50.663,y+7.941,.069,4 if j%2 else -2)
        g=Mesh()
        for a in (-1,1):
            floorarrow(g,.0,1.118*a,.011,0.,PINE,1.079)
        s.sub(54.372,y,.058).put(g,1)
    # Columns and rain gutters over the transfer passage.
    g=Mesh()
    for a in (-1,1):
        y=a*3.276
        for x in (-4.431,-.471,3.742):
            cap(g,68,PINE,x,y,.0,.188,.188,4.427)
            box(g,68,PINE,x,.0,4.412,.238,7.125,.183)
        box(g,68,PINE,.0,y,4.296,12.296,.181,.276)
    box(g,70,GLASS,.061,.0,4.543,12.127,7.103,.081)
    s.sub(37.169,17.5,.051).put(g,10,True)
    hanging(s.sub(43.125,17.483,3.313,pi*.5),'出 站 口    ↑',4.23,1.107,bg=BOARD,back='1    站 台    ↑')
    staff_exit(s)
    wirework.fence(s,42.146,102.141,58.,102.141,False,True)
    trace(s,'jk_platform',[(52.,-63.24,.076),(52.,99.251,.08)])
    s.scene.stats['station_canopy_m']+=154

@indoor
def fit(s):
    exterior(s)
    inside(s)
    platform(s)

def station(p):
    fit(p.sites[3][1])
