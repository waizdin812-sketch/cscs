"""Civic and service yards in the canal wards.

Reading garden, play space, night stage, sail exhibition and industrial
exhibits each follow a different street section. The principal sight
lines are authored from eye level in the same coordinates as the walks.
"""
from chandler import *
from uplands import clinker,gantry,rail_run,rail_truck
from nightwatch import ring,alternator,basin,signal_mast
from lowfields import gate,paintcourt,sail_frame

GLASS_BLUE=srgb('92bbc6')
AZURE=srgb('1d5281')
ZEST=srgb('ff9922')
BRIGHT=srgb('c53b43')
MINT=srgb('457b70')
INLET=srgb('586176')
BURNT=srgb('873c26')

def barrel_vault(q,x,y,w,d,h,rise,yaw,style=0):
    # Open-ended walk-through. Individual glazing panels, clear mullions,
    # gutter shoes and overhead ties at each transverse truss.
    t=q.shift(x,y,theta=yaw)
    def gallery():
        a=Shape()
        m=(111,92,87)[style]
        c=(GLASS_BLUE,POST,NUT)[style]
        bays=round(d/3.093)
        def arch(i,v,dz=.0):
            u=(i-6.)/6.
            return ((w*.5+.262)*u,v,h+rise*(1.-u*u)+dz)
        for j in range(bays+1):
            y=d*(j/bays-.5)
            for s in (-1.,1.):
                x=s*w*.5
                a.block(81,STONE,x,y,.196,.477,.541,.45)
                a.block(91,POST,x,y,.5*h,.212,.179,h)
                a.strut(91,DARK,(x,y,h-1.156),(x*.743,y,h+.133),.114,.123)
            a.block(91,SHINGLE,.0,y,h-.087,w,.123,.091)
            for i in range(12):
                a.strut(91,POST,arch(i,y),arch(i+1,y),.106,.135)
                if j==0:continue
                b=y-d/bays
                if style==0:
                    pts=[arch(i,b,.053),arch(i+1,b,.053),arch(i+1,y,.053),arch(i,y,.053)]
                    a.face(111,c,pts);a.face(111,c,pts[::-1])
                else:
                    a.strut(m,tone(c,.887+.046*(i%4)),arch(i,(b+y)*.5,.065),arch(i+1,(b+y)*.5,.065),y-b,.075)
                if i%3==0 and i:
                    a.strut(91,POST,arch(i,y,-.068),(arch(i,y)[0],y,h-.094),.066)
        for i in range(13):
            a.strut(91,ZINC,arch(i,-d*.5,.092),arch(i,d*.5,.092),.082,.065)
        for s in (-1.,1.):
            a.block(91,POST,s*(w*.5+.278),.0,h-.045,.243,d+.115,.213)
            a.block(-110,CREAM,s*w*.414,.0,h-.178,.067,d-.144,.067)
        return a
    solid(t,('vault',w,d,h,rise,style),gallery,reuse=True)
    return t

def bookcart(q,x,y,yaw,v=0):
    def cupboard():
        a=Shape()
        c=(TEAL,NUT,POST)[v%3]
        a.block(87,c,.0,.219,.919,2.466,.107,1.637)
        for s in (-1.,1.):
            a.block(87,c,s*1.167,.0,.903,.14,.509,1.654)
            for side in (-1.,1.):
                a.pole(91,CHAR,(s*1.084-.033,side*.184,.106),(s*1.084+.033,side*.184,.106),.1,n=9)
        for j in range(5):
            a.block(88,ASH,.0,.0,.212+j*.371,2.352,.568,.072)
            a.block(-90,BRASS,.0,-.283,.211+j*.371,2.341,.022,.052)
        a.strut(92,c,(.0,-.419,1.733),(.0,.39,1.819),2.718,.096)
        return a
    def stock():
        a=Shape()
        rng=np.random.default_rng(264+v*24)
        colours=(DENIM,BURNT,BLOCK,PINE,BRICK,PLUM,POST,STRAW,ASH)
        for j in range(4):
            x=-1.026
            while x<.97:
                z=.254+j*.371
                if rng.random()<.127 and x<.633:
                    for i in range(4):
                        a.block(-96,colours[int(rng.integers(9))],x+.167,-.077,z+.031+i*.066,.293,.279,.063,.027*(i-1))
                        a.block(-96,PAPER,x+.17,-.081,z+.035+i*.066,.288,.281,.047,.027*(i-1))
                    x+=.359
                else:
                    w=float(rng.uniform(.046,.127));h=float(rng.uniform(.224,.32));d=float(rng.uniform(.181,.287))
                    a.block(-96,colours[int(rng.integers(9))],x+w*.5,-.066,z+.5*h,w-.006,d,h)
                    a.block(-96,SALT,x+w*.5,-.069-.5*d,z+.7*h,w*.771,.006,.022)
                    if rng.random()<.5:a.block(-96,BRASS,x+w*.5,-.069-.5*d,z+.23*h,w*.821,.009,.021)
                    x+=w
        return a
    solid(q,('bookcart',v%3),cupboard,x,y,.0,yaw,dry=True)
    close(q,('bookspines',v),stock,x,y,.0,yaw,dry=True)

def study_circle(q,x,y,yaw,v):
    def desk():
        a=Shape()
        a.drum(91,POST,.0,.0,.023,.457,.063,14)
        a.drum(91,ZINC,.0,.0,.079,.103,.638,12)
        a.drum(88,ASH,.0,.0,.703,.829,.087,20)
        for j in range(4):
            t=j*pi*.5
            xx=1.21*cos(t);yy=1.21*sin(t)
            a.drum(81,SLATE,xx,yy,.0,.28,.425,10)
            a.drum(88,NUT,xx,yy,.417,.334,.077,12)
        for j in range(3):
            a.block(-96,(AZURE,PLUM,DENIM)[(j+v)%3],.31,.09,.813+j*.046,.237,.349,.045,.137*j)
            a.block(-96,PAPER,.308,.083,.817+j*.046,.239,.344,.031,.137*j)
        for s in (-1.,1.):
            a.strut(-96,PAPER,(-.314,-.176,.804),(-.317+s*.169,-.176,.84),.236,.021)
        return a
    solid(q,('reading',v),desk,x,y,.0,yaw)

def library(q,site,n,number):
    floor_patch(q,.0,12.956,27.482,25.918,82,PAVERS)
    barrel_vault(q,-7.662,14.856,8.928,16.482,3.311,1.418,.0)
    for i in range(5):
        bookcart(q,-10.864,8.418+i*3.157,pi*.5,i)
        if i%2==0:bookcart(q,-4.554,8.37+i*3.157,-pi*.5,5+i)
    for i in range(3):
        y=7.481+i*6.06
        study_circle(q,4.525,y,.073*i,i)
        study_circle(q,10.913,y,.42*i,2-i)
    for j in range(3):
        hedge(q,n,7.835,7.711+5.93*j,2.133,3.732,['Copper'],4)
    for j in range(2):hedge(q,n,(-6.133,8.687)[j],2.284,8.131,1.969,['Birch','Birch'],9)
    for s in (-1.,1.):
        outside_light(q,1.854*s,4.416)
        outside_light(q,1.847*s,21.996)
        thicket(q,n,15.583*s,12.851,1.517,'Plane')
        sit(q,3.213*s,24.036)
    notice(q,number,'书院换书廊','旧书流通 · 露天自习',2.991,1.101,-.05,2)
    route(q,'read',[(0.,0.),(.0,5.406),(-7.368,5.282),(-7.642,21.964),(-7.436,24.69),(-1.387,24.782),
                     (0.,21.016),(.0,12.526)])
    route(q,'books',[(0.,0.),(0.,10.623),(13.477,10.478),(13.542,14.692),(13.146,16.628),(3.944,16.775)])
    yard_shots(q,site,'book',(-7.852,5.913,111.,-4.),(2.394,4.004,38.,-9.),11.841)


def swing_set(q,x,y,yaw=.0):
    def make():
        a=Shape()
        for s in (-1.,1.):
            xx=3.077*s
            for v in (-1.,1.):
                yy=v*1.604
                a.drum(81,SLATE,xx,yy,.041,.204,.183,10)
                a.pole(92,AZURE,(xx,yy,.218),(xx,.0,3.451),.078,n=10)
            a.pole(92,AZURE,(xx,-.935,1.513),(xx,.935,1.513),.053,n=9)
            a.strut(91,ZINC,(xx,.0,3.15),(xx-.576*s,.0,3.454),.098)
        a.pole(92,ZEST,(-3.304,.0,3.458),(3.304,.0,3.458),.114,n=12)
        for j in range(3):
            xx=(j-1)*1.872
            for s in (-1.,1.):
                a.pole(91,POST,(xx+.414*s,.0,3.458),(xx+.319*s,.0,.611),.021,n=7)
                a.pole(91,CHAR,(xx+.403*s-.055,.0,3.458),(xx+.403*s+.055,.0,3.458),.144,n=10)
            a.block(86,(BRIGHT,AZURE,OCHRE)[j],xx,.0,.579,.713,.389,.076)
        return a
    solid(q,'swings',make,x,y,.0,yaw)

def chute(q,x,y,yaw):
    # Stairs, landing and runout occupy one line. Each tread and riser
    # follows the same slope as the support and both outer rails.
    def slide():
        a=Shape()
        for i in range(9):
            y=-2.881+i*.299
            h=(i+1)*.165
            a.block(91,AZURE,.0,y,h*.5,1.126,.307,h)
            a.block(-91,ZINC,.0,y-.123,h+.011,1.079,.039,.023)
        a.block(91,POST,.0,.231,1.423,1.362,1.021,.125)
        for s in (-1.,1.):
            x=s*.617
            a.pole(92,OCHRE,(x,-2.907,.917),(x,-.22,2.387),.043,n=8)
            a.pole(92,OCHRE,(x,-.22,2.387),(x,.728,2.387),.043,n=8)
            for j in range(4):
                v=-2.908+j*.884
                a.pole(91,ZINC,(x,v,.0),(x,v,.914+j*.496),.041,n=8)
            a.pole(92,AZURE,(x,.741,.0),(x,.741,2.412),.057,n=9)
            a.pole(92,OCHRE,(x,.733,2.409),(x,.952,1.492),.038,n=8)
            a.pole(91,CHAR,(x,3.531,.0),(x,3.531,.352),.067,n=8)
            a.globe(92,BRIGHT,(x,.746,2.41),.096,n=9)
        curve=[(.68,1.451),(1.076,1.354),(2.739,.54),(3.272,.353),(3.85,.299),(4.216,.347)]
        for (y,z),(v,h) in zip(curve,curve[1:]):
            a.strut(92,ZEST,(.0,y,z),(.0,v,h),1.038,.119)
            for s in (-1,1):
                x=.536*s
                a.strut(92,BRIGHT,(x,y,z+.113),(x,v,h+.113),.14,.292)
        return a
    solid(q,'slide',slide,x,y,.0,yaw)

def recreation(q,site,n,number):
    floor_patch(q,.0,13.,29.086,26.,82,BLOCK)
    for i in range(2):
        xx=(-7.83,7.751)[i]
        a=Shape()
        a.drum(86,(MINT,BURNT)[i],xx,10.971,.024,5.919,.039,28)
        for r in (3.436,5.431):
            ring(a,-91,WHITE,(xx,10.971,.071),r,.037,40)
        q.put(a)
    swing_set(q,-7.822,10.936)
    chute(q,8.786,10.615,-1.632)
    for s in (-1.,1.):
        for j in range(2):sit(q,7.738*s,4.896+12.291*j,pi if not j else .0,2)
        hedge(q,n,s*10.138,2.419,6.332,1.861,['Plane','Copper'],6)
        hedge(q,n,s*11.191,22.833,4.691,3.145,['Plane'],5)
        outside_light(q,s*13.517,17.318)
    # Loop between the reading benches and the hospital garden.
    basin(q,.0,21.796,pi*.5,28,5.273,.524)
    for j in range(2):
        for s in (-1.,1.):sit(q,5.253*s,20.811+j*2.995,-pi*.5*s,2)
    refuse(q,12.939,4.222,2)
    notice(q,number,'小榕街游园','林下歇脚 · 秋千 · 滑梯',-3.882,2.044,.18,2)
    route(q,'park',[(0.,.0),(.0,16.745),(-3.992,18.059),(-3.946,24.45),(.0,25.209),
                      (3.843,24.322),(3.869,19.203),(.0,16.681)])
    route(q,'slide',[(0.,7.736),(3.71,6.765),(6.589,8.267),(10.713,8.323),(12.344,8.297),
                      (13.783,8.626),(13.943,14.287),(.0,14.278)])
    yard_shots(q,site,'play',(-1.391,5.863,33.,-6.),(-1.718,14.893,211.,-7.),15.462)

def bandstand(q,x,y,yaw=.0):
    from walklinks import top
    t=q.shift(x,y,theta=yaw)
    barrel_vault(t,.0,.0,12.443,6.45,4.742,1.442,.0,1)
    floor_patch(t,.0,.0,12.03,6.471,88,NUT,h=.493)
    # Carry the stage skirt to grade on three sides.
    a=Shape()
    a.block(87,NUT,.0,.0,.125,11.987,6.421,.257)
    a.block(87,PLUM,.0,3.13,2.483,11.964,.19,4.145)
    for j in range(31):
        xx=(j-15)*.371
        a.block(87,tone(CEDAR,.47+.311*(j%3)),xx,2.956,2.543,.189,.219,3.977)
    for v in (-1.,1.):
        xx=5.218*v
        a.block(91,CHAR,xx,-2.091,1.437,.94,.721,1.907)
        a.baluster(91,POST,(v*5.919,-3.193,.439),(v*5.919,3.159,.439),1.112)
        for h in (.936,1.528,2.059):
            a.pole(91,DARK,(xx,-2.429,h),(xx,-2.491,h),.236,n=16)
            a.pole(-91,SHINGLE,(xx,-2.496,h),(xx,-2.532,h),.127,n=14)
        a.block(91,CHAR,4.183*v,.573,.943,1.157,.72,.933)
        a.block(88,NUT,4.183*v,.576,1.466,1.227,.78,.131)
    for j in range(7):
        xx=(j-3)*1.296
        a.drum(91,SHINGLE,xx,-2.891,4.164,.17,.353,10,top=.108)
        a.drum(-123,(OCHRE,PAPER,TEAL,SHED_RED)[j%4],xx,-2.891,4.121,.164,.061,10)
        a.strut(91,CHAR,(xx,-2.891,4.491),(xx,-2.891,4.842),.035)
    t.put(a)
    t.put(top(88,CEDAR,3.172,[(-6.878,.028),(-3.235,.49),(-3.201,.493)],False))
    # Three distinct height settings. Leads turn toward the nearest wing.
    for i in range(3):
        xx=2.179*(i-1)
        a=Shape()
        h=1.991+.113*i
        a.drum(91,CHAR,.0,.0,.497,.264,.063)
        a.drum(91,BLACK,.0,.0,.557,.023,h-.597)
        a.pole(91,ZINC,(-.242,.0,h-.091),(.273,.0,h+.13),.019,n=7)
        a.pole(91,CHAR,(.163,.0,h+.084),(.387,.0,h+.175),.043,n=8)
        a.globe(-91,SHINGLE,(.381,.0,h+.176),.061,n=9)
        t.put(a,xx,-.775,.0,.242*i)

def night_stage(q,site,n,number):
    floor_patch(q,.0,12.921,30.071,25.831,81,SLATE)
    bandstand(q,.0,21.416)
    for s in (-1.,1.):
        for j in range(3):
            x=s*11.199;y=6.03+5.85*j
            a=-s*pi*.5
            striped_cover(q,x,y,a,(j+(s>0)*2)%5)
            market_table(q,x,y,a,((4,6),(7,1),(0,5,1))[j],2,True)
        for j in range(3):
            for i in range(2):sit(q,s*(2.847+3.008*i),7.38+j*2.963,pi,2)
        outside_light(q,7.586*s,2.78)
        outside_light(q,7.556*s,19.128)
        hedge(q,n,11.618*s,22.573,4.427,2.914,['Copper'],6)
    notice(q,number,'灯街露天小剧场','晚间舞台 · 夜市小食',-4.072,2.13,.217,2)
    q.checkpath('show35',[(0.,.0,.026),(.0,14.558,.026),(.0,18.212,.493),(.0,19.372,.493),
                     (2.837,19.363,.493),(2.932,22.308,.493),(-2.425,22.341,.493)])
    route(q,'evening',[(0.,3.878),(8.538,4.594),(8.456,15.967),(2.143,16.168)])
    yard_shots(q,site,'stage',(-1.547,11.411,81.,5.),(6.884,7.464,39.,-4.),19.671)
    q.shot('festival35',.03,4.737,.04,90.,2.,hour=22.1)

def yacht_show(q,site,n,number):
    floor_patch(q,.0,12.906,29.01,25.823,82,PAVERS)
    for i in range(3):
        x=-9.377+i*9.564
        sail_frame(q,x,19.636,7.289,7.689+2.444*(i%2),.0,i+1)
        clinker(q,x,16.261,.044,pi*.5+.122*i,1+i,1.417)
        for s in (-1.,1.):bollards(q,x-3.72,16.21+s*2.143,4,2.511,.0,2)
    for s in (-1.,1.):
        hedge(q,n,10.477*s,3.527,5.457,2.346,['Palm','Palm'],6)
        for i in range(2):
            sit(q,9.139*s,7.228+3.119*i,-pi*.5*s,2)
            outside_light(q,(12.714-8.227*i)*s,21.631)
    for i in range(2):basin(q,4.449*(i*2-1),6.627,.0,22,4.18,.512)
    notice(q,number,'帆港试航博览坪','木艇展 · 帆具展',-4.789,1.812,.146,2)
    route(q,'expo',[(0.,0.),(.0,11.926),(-12.636,12.692),(4.638,12.375),(4.666,17.623),
                     (4.697,20.462),(5.92,22.897),(-8.051,23.429)])
    yard_shots(q,site,'expo',(.52,5.932,88.,17.),(-12.369,10.168,47.,5.),14.38)


def kiln(q,x,y,yaw=.0,size=1.):
    def make():
        a=Shape()
        a.drum(81,SLATE,.0,.0,.0,2.941,.274,22)
        a.lathe(80,BURNT,(.0,.0,.0),[(2.683,.257),(2.631,2.347),(2.419,3.006),(1.892,3.718),
                  (1.226,4.238),(.887,4.856),(.571,7.617),(.371,7.617),(.411,4.738)],26,smooth=False)
        for z,r in ((.637,2.689),(2.254,2.658),(3.212,2.316),(4.264,1.248),(7.61,.622)):
            ring(a,91,SHINGLE,(.0,.0,z),r,.114,28)
        # Bricked-up stoke opening in a projecting arch. An intact steel
        # hatch is bolted onto the face. This small kiln is never a house.
        a.block(80,BRICK,.0,-2.508,.997,2.12,.787,1.44)
        a.block(91,SHINGLE,.0,-2.966,1.037,1.511,.128,1.331)
        for i in range(11):
            t=i*pi/11.
            a.strut(80,tone(BRICK,.894+.088*(i%3)),
                (.852*cos(t),-2.647,1.698+.852*sin(t)),(.852*cos(t+pi/11),-2.647,1.698+.852*sin(t+pi/11)),.682,.411)
        a.pole(80,BURNT,(.0,-2.902,1.581),(.0,-2.327,1.581),.811,n=22)
        for s in (-1.,1.):
            for z in (.591,1.419):
                a.block(91,CHAR,.0,-3.048,z,1.233,.066,.082)
                a.drum(-91,ZINC,.58*s,-3.069,z-.138,.027,.268,8)
            a.block(91,RUST,.581*s,-3.079,.987,.069,.049,1.176)
        return a
    solid(q,'hive_kiln',make,x,y,.0,yaw,(size,)*3,reuse=True)

def ceramics(q,x,y,v):
    def throw():
        a=Shape()
        profiles=(
            [(.137,.0),(.18,.06),(.224,.266),(.147,.411),(.064,.456),(.06,.552),(.11,.599)],
            [(.109,.0),(.118,.06),(.198,.116),(.246,.26),(.229,.411),(.171,.579),(.137,.661)],
            [(.181,.0),(.227,.098),(.241,.179),(.173,.331),(.107,.382),(.134,.458)],
            [(.07,.0),(.096,.11),(.181,.281),(.193,.373),(.178,.481),(.206,.522),(.201,.593)])
        profile=profiles[v%4]
        r,h=profile[-1]
        color=(ENAMEL,CREAM,BRICK,AZURE)[v%4]
        a.lathe(89,color,(.0,.0,.0),profile+[(r-.022,h),(r-.033,h-.156),(.001,h-.162)],14)
        ring(a,-90,BRASS,(.0,.0,h-.009),r,.022,14)
        a.lathe(-89,CREAM if v%4!=1 else ENAMEL,(.0,.0,.0),
                  [(u+.003,z) for u,z in profile[2:4]],14)
        return a
    solid(q,('kiln_goods',v%4),throw,x,y,.86,dry=True)

def pottery(q,site,n,number):
    floor_patch(q,.0,13.,29.433,25.964,80,SCORIA)
    kiln(q,-8.339,15.037,.327,1.119)
    kiln(q,-5.634,21.879,.678,.719)
    shaft=Shape()
    shaft.drum(80,BURNT,.0,.0,.0,1.882,1.583,20,top=1.761)
    shaft.drum(80,BRICK,.0,.0,1.541,1.333,18.047,20,top=.639)
    for j in range(8):ring(shaft,91,CHAR,(.0,.0,1.751+2.455*j),1.333-.095*j,.081,20)
    shaft.drum(80,BURNT,.0,.0,19.331,.811,.442,20)
    q.pair(shaft,shaft,-12.018,22.333)
    barrel_vault(q,8.631,13.889,9.696,15.267,3.684,1.612,.0,2)
    for s in (-1.,1.):
        for j in range(3):
            x=8.67+3.233*s;y=9.106+4.799*j
            table(q,x,y,pi*.5,1,True)
            for i in range(5):ceramics(q,x,y+(i-2)*.562,j+i+(s>0))
    for j in range(2):
        cart_base(q,-12.246+j*3.441,6.317,2,.112+j*.113,False)
        sit(q,-3.713,11.08+4.014*j,pi*.5,2)
    hedge(q,n,9.227,2.416,9.427,2.517,['Willow','Pear'],7)
    outside_light(q,2.73,16.754)
    notice(q,number,'青砖窑院','老砖窑 · 釉样长廊',-4.427,1.77,.167,2)
    route(q,'kiln',[(0.,0.),(0.,8.755),(-6.257,9.107),(-5.237,9.489),(-1.958,9.125),
                     (.0,15.416),(.0,22.956),(8.658,22.881),(8.653,5.229),(.0,4.946)])
    yard_shots(q,site,'fire',(-1.373,7.175,129.,14.),(8.021,8.013,131.,-11.),10.768)

def propeller(q,x,y,yaw,kind=0,size=1.):
    # Bronze screw element from spanwise sections. Twist, chord and
    # sweep change along each blade. A small return gives the edge depth.
    def cast():
        a=Shape()
        a.block(81,SLATE,.0,.0,.319,5.949,3.035,.631)
        a.block(81,STONE,.0,.0,.742,5.518,2.726,.231)
        axis=4.137
        for s in (-1.,1.):
            a.strut(91,SHINGLE,(1.943*s,.727,.771),(.0,.727,axis),.457,.349)
            a.strut(91,POST,(1.973*s,.727,1.293),(1.109*s,.731,axis-.451),.201,.278)
        a.pole(91,SHINGLE,(.0,-.421,axis),(.0,1.233,axis),.486,n=18)
        a.pole(90,BRONZE,(.0,-1.291,axis),(.0,.134,axis),.472,.694,n=22)
        a.pole(90,BRASS,(.0,-1.347,axis),(.0,-1.276,axis),.182,.339,n=18)
        count=(4,5,3)[kind]
        for j in range(count):
            t=.41+2*pi*j/count
            def blade(i,k,sign):
                f=i/11
                r=.524+2.819*f
                theta=t+.295*f**1.63
                h=k/6-.5
                chord=.482+1.224*sin((.141+.828*f)*pi)**.655
                x=chord*h
                y=-.565+x*(.721-.507*f)+.183*f+.161*(1.-4*h*h)+.068*sign
                return (r*cos(theta)-x*sin(theta),y,axis+r*sin(theta)+x*cos(theta))
            start=a.start(90)
            c=(BRONZE,BRASS,COPPER)[kind]
            for i in range(11):
                for k in range(6):
                    for s in (-1.,1.):
                        pts=[blade(i,k,s),blade(i+1,k,s),blade(i+1,k+1,s),blade(i,k+1,s)]
                        a.face(90,c,pts[::-1] if s>0 else pts)
                for k in (0,6):
                    pts=[blade(i,k,-1),blade(i+1,k,-1),blade(i+1,k,1),blade(i,k,1)]
                    a.face(90,c,pts[::-1] if k==6 else pts)
            for k in range(6):
                a.face(90,c,[blade(11,k,-1),blade(11,k+1,-1),blade(11,k+1,1),blade(11,k,1)])
            a.curve(90,start,.67)
        return a
    solid(q,('screw',kind),cast,x,y,.0,yaw,(size,)*3,reuse=True)

def wharf(q,site,n,number):
    floor_patch(q,.0,12.994,30.814,25.988,81,STONE)
    propeller(q,-6.824,17.081,.47,1,1.442)
    propeller(q,9.832,7.671,-1.26,0,.98)
    propeller(q,10.738,16.741,-1.097,2,.84)
    for i in range(3):
        gate(q,8.755-6.645*i,23.679,6.413,.0,2)
        sit(q,-5.313-3.316*i,6.972,pi,2)
    for s in (-1.,1.):
        outside_light(q,3.963*s,20.679)
        hedge(q,n,s*10.777,2.427,6.175,1.972,['Bay','Bay'],6)
        thicket(q,n,s*16.251,18.036,.751,'Plane',6)
    for j in range(4):drainage(q,.0,3.711+j*4.234)
    notice(q,number,'东坞船机广场','四叶桨 · 五叶桨 · 青铜铸件',-4.033,2.018,.21,2)
    route(q,'screws',[(0.,0.),(.0,10.22),(-10.68,11.109),(-13.434,15.058),(-13.037,20.01),
                    (-6.464,21.757),(-1.248,21.937),(5.069,18.197),(5.734,9.463),(4.953,4.115),(.0,3.972)])
    yard_shots(q,site,'cast',(-2.215,9.178,124.,21.),(3.349,11.748,-28.,7.),14.571)

def container(q,x,y,z=.0,yaw=.0,style=0):
    # Corrugated freight box with separately locked double leaves.
    def box():
        a=Shape()
        c=(BRICK,TEAL,DENIM,ASH,IVY,SHINGLE)[style]
        a.block(92,c,.0,.0,1.284,2.393,5.947,2.496)
        for s in (-1.,1.):
            x=s*1.196
            for j in range(22):
                a.block(92,tone(c,.911),x,(j-10.5)*.255,1.272,.073,.119,2.367)
            for h in (.087,2.486):
                a.block(91,CHAR,x,.0,h,.109,6.04,.121)
            for v in (-1.,1.):
                a.block(91,SHINGLE,x,v*2.965,1.271,.123,.119,2.539)
                a.block(92,tone(c,.876),s*.561,v*2.989,1.251,1.086,.061,2.291)
                for u in (.262,.88):
                    a.drum(91,ZINC,s*u,v*3.055,.194,.031,2.189,7)
                    for h in (.24,1.182,2.267):
                        a.block(91,POST,s*u,v*3.054,h,.129,.099,.059)
                a.block(-91,PAPER,.663*s,v*3.029,1.896,.267,.025,.142)
        return a
    solid(q,('cargo',style),box,x,y,z,yaw,reuse=True)

def freight(q,site,n,number):
    floor_patch(q,.0,12.969,32.041,25.938,106,SLATE)
    rail_run(q,-9.055,12.982,25.831,gauge=1.435)
    for i in range(3):rail_truck(q,-9.055,6.028+5.303*i,2,gauge=1.435)
    for j in range(3):
        for i in range(3):
            x=6.664+3.422*j;y=5.588+7.012*i
            if i==2 and not j:continue
            container(q,x,y,.027,style=(i+j*2)%6)
            if (i+j)%2==0:container(q,x,y,2.573,style=(i+j+1)%6)
    gantry(q,-1.932,16.268,.0,7.88)
    for i in range(3):
        barrel(q,-4.029,7.452+i*.815,3+i,z=.023)
        bollards(q,-12.338,5.171+6.465*i,3,1.893,pi*.5,2)
    for y in (3.839,22.735):outside_light(q,3.863,y)
    notice(q,number,'铁港换装线','料斗车 · 箱区 · 门架',-4.497,1.584,.164,2)
    route(q,'cargo',[(0.,0.),(0.,4.822),(-1.162,12.937),(-1.193,21.049),(3.747,20.127),
                      (3.639,11.668),(2.979,4.171)])
    route(q,'wagons',[(0.,4.219),(-6.783,4.877),(-6.927,21.869),(13.641,24.532)])
    yard_shots(q,site,'freight',(1.984,3.236,48.,5.),(-6.572,7.203,67.,9.),13.842)


def courtyard(q,site,n,number):
    # Public ball court adjoining the drive-in. The benches, taps and
    # public lane stay disconnected from the motor club's private bays.
    paintcourt(q,.0,11.887,pi*.5,BURNT)
    barrel_vault(q,.0,22.876,4.549,19.723,3.3,1.254,pi*.5,1)
    for s in (-1.,1.):
        for j in range(3):sit(q,s*(3.064+2.445*j),23.419,.0,1,True)
        gate(q,s*8.363,2.813,11.749,.0,2)
        outside_light(q,15.645*s,17.649)
        hedge(q,n,s*12.761,22.706,3.821,3.222,['Plane'],6)
        refuse(q,s*9.958,22.594,2)
    notice(q,number,'炉湾街头篮球场','夜场 · 遮雨看台',-4.161,1.092,.13,2)
    route(q,'game',[(.0,.0),(.0,10.121),(-9.641,11.92),(.0,12.099),(9.716,12.342),
                     (.0,13.631),(1.336,19.624),(1.547,22.253),(7.724,22.129)])
    yard_shots(q,site,'ball',(-8.167,6.694,24.,-4.),(-1.657,22.751,-51.,-5.),17.623)

def buoy(q,x,y,style,size=1.):
    def body():
        a=Shape()
        c=(BRIGHT,MINT,OCHRE,TEAL)[style]
        a.drum(81,STONE,.0,.0,.0,1.267,.227,14)
        a.drum(91,CHAR,.0,.0,.218,.454,.401,12)
        a.lathe(92,c,(.0,.0,.57),[(.321,.0),(.761,.148),(1.293,.817),(1.298,1.517),(1.043,1.651),(.001,1.651)],18)
        ring(a,91,WHITE,(.0,.0,1.719),1.303,.122,18)
        for i in range(3):
            t=i*2*pi/3
            def pos(a,b,r):
                return (r*cos(t+a),r*sin(t+a),b)
            a.pole(92,c,pos(.0,2.071,.794),pos(.0,4.828,.371),.07,n=8)
            for j in range(2):
                a.pole(92,c,pos(.0,2.201+1.276*j,.784-j*.212),
                        pos(2*pi/3,3.477+1.276*j,.571-j*.212),.045,n=7)
        for h,r in ((2.282,.796),(3.477,.614),(4.678,.422)):ring(a,91,c,(.0,.0,h),r,.068,14)
        a.drum(92,c,.0,.0,4.73,.579,.144,14)
        a.drum(111,GLAZE,.0,.0,4.881,.339,.604,14)
        a.drum(-110,c,.0,.0,4.895,.231,.571,12)
        a.drum(91,SHINGLE,.0,.0,5.486,.393,.211,12,top=.088)
        a.drum(91,SHINGLE,.0,.0,5.677,.036,.437,8)
        if style%2:
            a.drum(92,c,.0,.0,6.097,.36,.577,12,top=.029)
        else:a.drum(92,c,.0,.0,6.107,.211,.459,12)
        return a
    solid(q,('buoy',style),body,x,y,.0,.0,(size,)*3,reuse=True)

def float_lights(q,site,n,number):
    floor_patch(q,.0,12.92,26.336,25.84,81,STONE)
    for s in (-1.,1.):
        for j in range(3):
            buoy(q,s*(5.01+1.73*j),5.471+j*4.231,j+(s>0),.89+.18*j)
        thicket(q,n,15.64*s,6.72,1.389,'Bay')
        thicket(q,n,15.178*s,20.291,1.614,'Pine')
    gantry(q,-7.871,20.264)
    buoy(q,-7.15,20.266,2,.442)
    barrel_vault(q,6.938,20.141,9.823,7.776,4.417,1.454,.0,0)
    for j in range(3):
        barrel(q,4.681+.812*j,22.973,j+3,z=.021,dry=True)
        buoy(q,9.337,17.99+j*2.13,j,.472)
        drainage(q,-2.673+j*2.733,11.471)
    outside_light(q,-12.183,15.634)
    notice(q,number,'海铃航标试灯坪','海上浮标 · 灯架 · 吊检',-3.814,1.713,.223,2)
    route(q,'lamps',[(0.,.0),(.0,14.697),(-2.907,16.915),(-2.944,22.076),(.0,22.426),(7.711,21.583),
                        (7.587,17.566),(4.732,15.424),(3.048,9.406),(1.749,7.721)])
    yard_shots(q,site,'lights',(-.142,3.443,47.,14.),(-1.23,12.64,131.,7.),18.917)

def stores(q,site,n,number):
    floor_patch(q,.0,12.994,31.733,25.988,81,STONE)
    for j in range(2):
        for i in range(2):
            container(q,-12.987+3.064*i,8.14+j*7.33,.027,style=(j*3+i+1)%6)
    for i in range(3):
        container(q,7.251+i*3.177,20.411,.027,style=i+2)
        barrel(q,8.016+.883*i,15.936,5-i,z=.024)
    gantry(q,7.491,7.167,.0,7.82)
    clinker(q,7.522,7.859,.034,.0,2)
    signal_mast(q,-5.741,21.131,.017,height=8.017)
    for i in range(4):bollards(q,-6.662,4.581+i*2.741,3,1.353,style=2)
    outside_light(q,3.447,18.273)
    outside_light(q,-6.411,15.391)
    notice(q,number,'砾港补给后场','小艇装卸 · 航材周转',-3.687,1.781,.076,2)
    route(q,'stores',[(0.,.0),(.0,13.816),(13.769,13.865),(12.797,3.112),
                (7.619,2.386),(-2.489,2.812),(-1.573,12.154),(-4.206,14.173),(-4.428,18.738),
                (-3.067,19.952),(.189,19.886),(.286,25.034),(-8.028,25.111),(-7.468,23.317)])
    yard_shots(q,site,'chandler',(-.917,3.471,32.,9.),(-2.281,13.413,198.,-3.),9.519)

CITY={33:library,34:recreation,35:night_stage,36:yacht_show,37:pottery,
      38:wharf,39:freight,40:courtyard,61:float_lights,62:stores}

