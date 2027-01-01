"""Working spaces on the uphill side of the northern settlements.
Keep the market arcade, rescue harnesses and coppice yard open on foot.
The telescope, winch and timber rail use the bearing systems of their trades.
"""
from chandler import *

def harvest(q,site,n,number):
    # A deep stone cross aisle joins the butter hall to the produce stalls.
    floor_patch(q,.0,12.7,18.78,25.4,81,STONE)
    floor_patch(q,-12.788,11.4,6.796,10.94,80,SCORIA)
    floor_patch(q,12.998,15.91,7.216,12.27,86,BLOCK)
    hall=kingpost(q,-1.,14.,10.,17.,3.466,2.713,4,CEDAR,SHED_RED)
    for j in range(4):
        y=(j-1.5)*4.25
        for s in (-1.,1.):
            goods=((0,1,3),(2,4),(5,7),(7,3,1),(4,5),(7,0),(6,8),(1,0,4))[2*j+(s>0)]
            market_table(hall,s*3.17,y,-s*pi*.5,goods,(j+(s>0))%3,j in (1,3))
            if s<0. and j%2==0:hamper(hall,-2.268,y-1.019,.028,1+j)
            if s>0. and j!=1:
                fruit_tray(hall,2.866,y+1.862,.028,goods[0],.09,dry=True)
    # Produce not yet put out for sale, shelter for the porters.
    for j in range(2):
        yaw=pi*.5
        y=8.616+j*5.328
        striped_cover(q,-12.911,y,yaw,j+1)
        market_table(q,-12.911,y,yaw,(4,2,3) if j else (5,7),1,True)
        for v in range(2):barrel(q,-15.2,y+.766*v,v,.13,.028)
    cart_base(q,7.1,17.,0,.282,True)
    cart_base(q,13.31,12.97,1,-.33)
    for j in range(6):
        x=10.02+(j%3)*.856;y=19.34+(j//3)*.842
        hamper(q,x,y,.028,1+j%4)
    for i in (-1,1):
        sit(q,7.841,5.538+i*2.08,-pi*.5)
        sit(q,-8.427,20.688+i*1.62,pi*.5)
    for i,(x,y) in enumerate(((-12.4,3.2),(-13.51,21.6),(12.4,5.3),(14.1,19.54))):
        if i<3:thicket(q,n,x,y,2.4,('Larch','Birch','Spruce')[i],11)
    for j in range(2):bollards(q,(-6.71,2.79)[j],.764,4,1.165,style=3)
    outside_light(q,-7.98,2.416,0)
    outside_light(q,8.345,21.717,0)
    refuse(q,6.734,2.19,0)
    drainage(q,.0,2.438)
    notice(q,number,'雾津山货早市','谷地鲜果 · 干粮 · 奶酪',-3.735,2.863,.061)
    route(q,'market',[(0,.1),(0,3.6),(-1,6),(-1,23.95),(-7.49,23.95),(-7.51,15.22),
                (-9.66,14.968),(-10.69,8.2),(-8.909,7.12),(-7.66,5.118),(-7.66,3.948),(-1.,3.948)])
    route(q,'porters',[(0,1),(1.06,3.37),(5.9,3.849),(5.615,12.266),(10.192,12.358),(10.27,17.78)])
    yard_shots(q,site,'fruit',(.3,4.9,111.,-7),(-9.65,16.2,-131.,-12),9.085)

def stretcher(q,x,y,yaw,v):
    # Moulded evacuation sled with laced edging and three sling belts.
    def build():
        a=Shape()
        c=(SAFETY,OCHRE,PINE)[v]
        p=((-1.314,.637,.212),(-1.116,.357,.355),(-.818,.302,.379),
           (.93,.302,.379),(1.215,.448,.34),(1.333,.733,.224))
        for j,((x,z,w),(u,vv,d)) in enumerate(zip(p,p[1:])):
            a.strut(92,c,(x,.0,z),(u,.0,vv),w+d,.09)
            for s in (-1.,1.):
                a.strut(92,c,(x,s*w,z+.079),(u,s*d,vv+.079),.042,.183)
                a.pole(91,ZINC,(x,s*w,z+.187),(u,s*d,vv+.187),.031,n=6)
        a.block(86,POST,.0,.0,.375,1.838,.618,.081)
        a.block(86,DARK,-.744,.0,.461,.307,.477,.122)
        for x in (-.575,.077,.663):
            a.block(-86,STRAW,x,.0,.507,.078,.747,.043)
            a.block(-91,BRONZE,x,.066,.543,.086,.131,.044)
            for s in (-1.,1.):
                a.block(-87,DARK,x,.383*s,.511,.071,.059,.161)
        for s in (-1.,1.):
            for v0 in (-.327,.327):
                a.block(91,DARK,.0,v0,.067,1.962,.067,.078)
                a.strut(91,ZINC,(.817*s,v0,.066),(.724*s,v0,.309),.053,.06)
                a.strut(91,DARK,(.975*s,v0,.069),(1.228*s,v0,.383),.074,.08)
            a.pole(91,DARK,(.923,s*.349,.472),(1.536,s*.237,.837),.036)
        return a
    solid(q,('sledge',v),build,x,y,.0,yaw)

def ski_pair(q,x,y,yaw,v,z=.0,dry=False):
    def skis():
        a=Shape()
        c=(SHED_RED,TEAL,STRAW,PLUM)[v]
        for s in (-1.,1.):
            xx=.109*s
            line=((.0,.051),(.137,.022),(.997,-.036),(1.59,-.071),(1.739,-.132),(1.815,-.22))
            for (z,y),(zz,vv) in zip(line,line[1:]):
                a.strut(88,c,(xx,y,z),(xx,vv,zz),.134,.033,(0.,1.,0.))
            a.strut(-88,WHITE,(xx,.002,.137),(xx,-.092,1.573),.027,.012,(0.,1.,0.))
            a.strut(-88,SALT,(xx-.054,-.105,1.481),(xx+.054,-.073,1.366),.022,.014)
            for z in (.603,.941):
                a.block(91,CHAR,xx,-.069,z,.105,.116,.127)
                a.block(-91,ZINC,xx,-.143,z,.103,.07,.072)
        return a
    solid(q,('pair',v),skis,x,y,z,yaw,dry=dry)

def skistand(q,x,y,yaw=.0,number=6,dry=False):
    t=q.shift(x,y,theta=yaw)
    w=.488*number+.463
    def frame():
        a=Shape()
        for s in (-1.,1.):
            x=(w*.5-.117)*s
            a.block(87,CEDAR,x,.0,.101,.15,.852,.184)
            a.block(87,NUT,x,.132,.714,.12,.126,1.357)
            a.strut(87,NUT,(x,-.318,.12),(x,.121,.867),.086,.091)
        for z in (.309,1.344):
            a.block(87,ASH,.0,.137,z,w,.166,.119)
        for i in range(number+1):
            a.block(87,BRONZE,(i-number*.5)*.488,-.057,1.33,.067,.309,.074)
        a.block(87,CEDAR,.0,-.074,.086,w-.118,.265,.164)
        return a
    solid(t,('ski_frame',number),frame,dry=dry)
    for j in range(number):ski_pair(t,(j-(number-1)*.5)*.488,-.02,.0,(j+q.key)%4,.168,dry)

def gantry(q,x,y,yaw=.0,high=6.44):
    def build():
        a=Shape()
        for s in (-1.,1.):
            x=3.36*s
            for v in (-1.,1.):
                y=2.435*v
                a.block(81,SLATE,x,y,.266,.775,.727,.599)
                a.strut(91,SAFETY,(x,y,.476),(x,.112*v,high),.236,.243)
            a.block(91,CHAR,x,.0,high*.526,.274,2.83,.189)
            a.strut(91,RUST,(x,.0,high-.027),(x*.576,.0,high+.006),.195,.19)
        for h in (high-.1,high+.392):a.block(91,CHAR,.0,.0,h,7.864,.491,.104)
        a.block(92,OCHRE,.0,.0,high+.149,7.83,.162,.43)
        a.block(91,CHAR,.746,.0,high-.266,.942,.619,.399)
        a.pole(91,SAFETY,(.746,-.481,high-.434),(.746,.488,high-.434),.253,n=12)
        for s in (-1,1):a.pole(-91,CHAR,(.746+.168*s,.0,high-.474),(.746+.096*s,.0,high-2.416),.028,n=6)
        a.pole(91,OCHRE,(.746,-.135,high-2.416),(.746,.132,high-2.416),.188)
        a.lathe(91,CHAR,(.746,.0,high-2.76),[(.099,-.053),(.184,-.053),(.184,.053),(.099,.053),(.099,-.053)],
                14,pi*1.568,pi*.39,orient=((1.,0.,.0),(.0,.0,1.),(.0,-1.,.0)))
        return a
    solid(q,('hoist',high),build,x,y,.0,yaw,reuse=True)

def mountain_rescue(q,site,n,number):
    floor_patch(q,1.4,12.98,12.47,25.96,81,STONE)
    floor_patch(q,-10.538,14.4,11.406,18.544,80,BLOCK)
    floor_patch(q,12.037,13.37,8.806,19.84,86,MORTAR)
    hall=kingpost(q,-10.4,15.67,8.226,12.371,3.27,2.443,3,NUT,PINE)
    for j in range(3):
        stretcher(hall,-.65,4.031*(j-1),.184*j,j)
        skistand(hall,-3.577,4.031*(j-1),pi*.5,6,True)
    skistand(q,3.978,22.616,pi*.03,8)
    sit(q,4.169,20.02)
    sit(q,.118,20.02)
    gantry(q,2.415,11.72,.0,8.426)
    # Delineated winch landing and a windward route through pairs of flags.
    a=Shape()
    a.lathe(-91,OCHRE,(2.411,11.72,.034),[(2.498,.0),(2.33,.0)],32)
    for j in range(3):
        a.block(-91,WHITE,2.411+(j-1)*.808,11.72,.035,1.66 if j==1 else .138,.142 if j==1 else 2.33,.012)
    for i in range(5):
        for s in (-1,1):
            x=11.43+s*1.397+sin(i*1.42)*1.586
            y=i*3.736+5.65
            a.drum(91,POST,x,y,.019,.033,1.75,8)
            c=SAFETY if s>0 else DENIM
            a.block(-86,c,x+s*.288,y,1.492,.567,.039,.432)
            a.block(-86,PAPER,x+s*.22,y,1.496,.122,.052,.413)
    q.put(a)
    for x,y in ((-4.,2.12),(-4.,18.56),(6.891,4.6),(6.91,18.56)):outside_light(q,x,y,0)
    for i,(x,y) in enumerate(((-13.9,2.86),(10.1,2.66),(-9.16,2.3),(14.3,24.2))):
        thicket(q,n,x,y,1.608,'Spruce' if i%2 else 'Larch')
    notice(q,number,'松关雪地救援场','吊运训练 · 雪橇检修',3.94,1.396,-.113)
    route(q,'sleds',[(0,0),(0,6),(-4.8,6.23),(-7.74,8.371),(-7.81,20.9),(-7.793,23.771),(-3.838,23.111),(1.03,22.011)])
    route(q,'gates',[(0,2.9),(7.61,2.67),(11.43,5.65)]+[(11.43+sin(i*1.42)*1.586,5.65+i*3.736) for i in range(1,5)])
    yard_shots(q,site,'rescue',(-6.5,10.42,131.,-11),(5.047,1.19,94.,14.),10.051)


def millwheel(radius=2.804):
    # Overshot wheel turns about local X. Recessed buckets sit between
    # the two shrouds. The chain of wedges is visible from the millwalk.
    a=Shape()
    r=radius
    axis=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
    a.pole(91,RUST,(-1.938,.0,.0),(1.938,.0,.0),.176,n=12)
    for s in (-1.,1.):
        x=.758*s
        a.pole(87,SHINGLE,(x-.214,.0,.0),(x+.214,.0,.0),.364,n=12)
        a.pole(91,BRONZE,(x-.241,.0,.0),(x+.241,.0,.0),.222,n=12)
        for u in (r-.44,r-.111):
            a.lathe(87,NUT,(x,.0,.0),[(u-.114,-.087),(u+.079,-.087),(u+.079,.087),
                    (u-.114,.087),(u-.114,-.087)],32,orient=axis,smooth=False)
        for i in range(12):
            t=i*pi/6
            a.strut(88,CEDAR,(x,.0,.0),(x,r*cos(t),r*sin(t)),.137,.141)
            y=(r-.43)*cos(t);z=(r-.43)*sin(t)
            a.pole(-91,BRASS,(x,y,z),(x+s*.13,y,z),.061,n=7)
        for i in range(8):
            t=i*pi*.25
            a.pole(-91,CHAR,(x,.263*cos(t),.263*sin(t)),(x+s*.241,.263*cos(t),.263*sin(t)),.037,n=6)
    for i in range(24):
        t=i*pi/12
        r1=r-.53
        a.strut(87,tone(ASH,.62+.094*(i%3)),(-.719,r1*cos(t),r1*sin(t)),(.719,r1*cos(t),r1*sin(t)),
                r*.208,.072,up=(0.,cos(t),sin(t)))
        a.strut(87,tone(CEDAR,.87+.099*(i%3)),(-.721,(r-.281)*cos(t),(r-.281)*sin(t)),
            (.721,(r-.281)*cos(t),(r-.281)*sin(t)),.461,.087,up=(.0,-sin(t+.216),cos(t+.216)))
    return a

def wheel_race(q,x,y,angle=.0):
    t=q.shift(x,y,theta=angle)
    # A narrow stone millrace with a settling basin, parallel timber
    # sluice, barred intake and a shut feed. No water leaks past the stop.
    a=Shape()
    a.block(81,STONE,.0,.0,.137,3.096,14.6,.296)
    a.block(-108,RIVER,.0,.0,.522,2.462,14.16,.043)
    for s in (-1.,1.):
        xx=s*1.406
        a.block(81,BLOCK,xx,.0,.38,.341,14.732,.829)
        a.block(81,SLATE,xx,.0,.835,.443,14.821,.101)
        a.block(81,BLOCK,.0,7.255*s,.38,2.647,.366,.828)
        a.block(81,SLATE,.0,7.255*s,.842,2.429,.415,.107)
        a.block(81,STONE,xx,.0,1.613,.626,2.221,1.708)
        a.block(81,SLATE,xx,.0,2.527,.738,2.346,.171)
        for v in (-1.,1.):
            a.strut(87,NUT,(xx,v*.879,2.605),(xx,.0,3.333),.19,.192)
            a.block(87,CEDAR,xx,v*.824,2.912,.231,.211,.692)
        a.block(87,CEDAR,xx,.0,3.31,.374,2.151,.24)
        a.block(91,CHAR,xx,.0,3.568,.611,.61,.317)
        for j in range(3):
            yy=3.577+j*1.537
            a.block(87,NUT,.916*s,yy,3.038,.226,.188,5.163)
            a.block(87,CEDAR,.0,yy,5.614,2.129,.185,.191)
        a.block(87,CEDAR,s*.706,4.917,6.201,.16,4.649,.854)
    a.block(87,NUT,.0,4.941,5.752,1.627,4.669,.127)
    a.block(87,CEDAR,.0,2.763,6.155,1.296,.207,.995)
    for i in range(13):
        a.strut(91,CHAR,(-1.113+.185*i,-6.16,.386),(-1.113+.185*i,-6.732,1.316),.049)
    a.strut(91,ZINC,(-1.316,-6.732,1.316),(1.316,-6.732,1.316),.094)
    t.pair(a,a)
    solid(t,'race_wheel',millwheel,.0,.0,3.606,reuse=True)

def cider_press(q,x,y,yaw=.0):
    def press():
        a=Shape()
        a.drum(81,STONE,.0,.0,-.033,.877,.244,16)
        a.drum(91,CHAR,.0,.0,.19,.763,.179,16)
        for s in (-1.,1.):
            a.block(87,CEDAR,s*.801,.0,1.141,.2,.243,2.246)
            for v in (-1.,1.):
                a.strut(91,RUST,(s*.811,.573*v,.127),(s*.811,.0,1.221),.07)
        a.block(87,NUT,.0,.0,2.123,2.021,.285,.261)
        a.drum(91,BRONZE,.0,.0,1.285,.10,1.452,12)
        for i in range(11):a.drum(-91,DARK,.0,.0,1.411+i*.115,.124,.051,10)
        for j in range(19):
            u=j*2*pi/19
            a.block(88,tone(ASH,.67+.049*(j%6)),.601*cos(u),.601*sin(u),.817,.06,.181,.909,u)
        a.drum(87,CEDAR,.0,.0,1.123,.563,.18,16)
        for z in (.543,1.06):
            a.lathe(91,CHAR,(.0,.0,z),[(.631,.0),(.645,.0),(.644,.098),(.625,.098)],20)
        a.pole(87,NUT,(-.91,-.24,2.673),(.91,.24,2.673),.042)
        a.pole(91,BRONZE,(.0,-.613,.317),(.0,-.946,.266),.067)
        return a
    solid(q,'fruit_press',press,x,y,.0,yaw)

def orchard(q,site,n,number):
    spur(q,23.82,3.75,80,SCORIA)
    floor_patch(q,6.466,13.2,9.181,20.367,81,STONE)
    floor_patch(q,-5.732,10.48,7.713,3.12,80,BLOCK)
    wheel_race(q,6.45,12.754,.0)
    kingpost(q,-10.931,10.282,7.126,7.629,3.039,1.972,2,CEDAR,SLATE)
    floor_patch(q,-11.02,10.478,7.3,7.832,88,CEDAR,h=.023)
    cider_press(q,-12.392,11.321,.414)
    table(q,-10.366,7.465,dry=True)
    for i in range(3):
        fruit_tray(q,-11.25+.844*i,7.252,.862,0,.042*i,True)
        barrel(q,-8.37-.846*i,13.273,i,.0,.027,dry=True)
    for j in range(2):
        for i in range(4):
            x=-14.14+3.77*i
            pin(q,n,x,17.316+j*5.567,'Pear',.744+.081*((i+j)%3),.0,1.07)
            thicket(q,n,x,17.316+j*5.567,.968,number=6)
        thicket(q,n,13.537,18.397-9.1*j,2.49,'Birch')
        sit(q,2.938,14.456-4.118*j,pi*.5)
    for i in range(4):hamper(q,-7.-.778*i,17.31-1.151,.019,(i+1)%3)
    cart_base(q,-7.012,3.732,1,-1.13,True)
    outside_light(q,2.611,21.271,0)
    notice(q,number,'溪谷旧磨坊','水轮前池 · 榨果棚',-3.68,1.862,.208)
    route(q,'press',[(0.,0.),(0.,10.42),(-5.817,10.54),(-5.937,8.796),(-10.559,8.932),(-11.118,12.4),(-11.182,14.61),
        (-9.438,14.939),(-6.01,15.17),(-4.192,15.342),(-4.215,21.488),(-1.661,21.471),(0.,20.833)])
    route(q,'race',[(0.,3.),(2.119,5.138),(2.,18.687),(3.967,19.517),(4.157,22.54),(5.527,21.772),(9.212,21.376),
                           (9.039,6.641),(8.978,4.516),(4.381,4.473)])
    yard_shots(q,site,'mill',(-1.124,9.643,26.,15.),(-7.862,8.476,142.,-9.),16.34)


def rail_run(q,x,y,length,yaw=.0,gauge=1.02):
    # Gauge is measured between the inner running faces. Lay the rails
    # in two parallel ballast lines. The centre stays open to the driver.
    def track():
        a=Shape()
        for s in (-1.,1.):
            xx=s*(gauge*.5+.031)
            for w,h,z,col in ((.184,.033,.104,CHAR),(.042,.109,.166,RUST),(.062,.043,.233,WIRE)):
                a.block(91,col,xx,.0,z,w,length,h)
        n=round(length/.664)
        for j in range(n):
            yy=length*((j+.5)/n-.5)
            a.block(87,tone(NUT,.65+.061*((j*7)%9)),.0,yy,.054,gauge+.674,.211,.091)
            for s in (-1.,1.):
                for v in (-1.,1.):
                    a.block(-91,RUST,(gauge*.5+.036+.098*v)*s,yy,.128,.053,.112,.062)
        return a
    solid(q,('rail_siding',length,gauge),track,x,y,.0,yaw)

def rail_truck(q,x,y,kind=0,yaw=.0,gauge=1.02):
    t=q.shift(x,y,theta=yaw)
    def chassis():
        a=Shape()
        a.block(91,CHAR,.0,.0,1.019,gauge+.716,4.446,.367)
        axle=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
        for s in (-1.,1.):
            xx=s*(gauge*.5+.031)
            a.block(91,RUST,xx,.0,.821,.186,4.209,.224)
            a.block(91,NUT,.0,2.231*s,.933,1.742,.199,.357)
            a.pole(91,CHAR,(.0,2.264*s,.931),(.0,2.53*s,.931),.153)
            a.pole(91,DARK,(.0,2.509*s,.931),(.0,2.618*s,.931),.211,n=12)
            yy=1.291*s
            z=.581
            a.pole(91,RUST,(-gauge*.5-.398,yy,z),(gauge*.5+.398,yy,z),.117,n=10)
            for side in (-1.,1.):
                xa=side*(gauge*.5+.031)
                a.pole(91,SHINGLE,(xa-.071,yy,z),(xa+.071,yy,z),.298,n=14)
                a.lathe(91,ZINC,(xa,yy,z),[(.24,-.077),(.324,-.077),(.324,.077),(.24,.077)],16,orient=axle)
                a.pole(91,CHAR,(xa,yy,z),(xa+.234*side,yy,z),.152,n=10)
                a.block(91,CHAR,xa+.214*side,yy,z+.116,.227,.377,.432)
                a.pole(-91,BRASS,(xa+.306*side,yy,z),(xa+.351*side,yy,z),.094,n=8)
                for i in range(4):a.block(-91,BRONZE,xa+.346*side,yy,z+.147+.043*i,.046,.517-.053*i,.028)
        if kind==0:
            for s in (-1.,1.):
                a.block(87,CEDAR,.0,1.429*s,1.287,1.83,.175,.187)
                for v in (-1.,1.):a.block(91,RUST,.768*v,1.451*s,2.056,.122,.162,1.856)
            for j in range(3):
                for i in range(4-j):
                    xx=.379*(i-(3-j)*.5)
                    zz=1.531+.331*j
                    v=.072*((i+j)%3)-.057
                    a.pole(87,tone(NUT,1.043+.139*((i+j)%3)),(xx,-2.087+v,zz),(xx,2.19+v,zz),.186,n=11)
                    for s in (-1.,1.):
                        y=(2.19 if s==1. else -2.087)+v
                        a.pole(-88,ASH,(xx,y,zz),(xx,y+.015*s,zz),.162,n=10)
        elif kind==1:
            a.block(92,PINE,.0,-.95,1.792,1.379,2.224,1.255)
            a.block(91,CHAR,.0,-2.114,1.841,1.262,.096,.933)
            for i in range(8):a.block(-91,ZINC,.0,-2.184,1.462+.104*i,1.143,.037,.042)
            for side in (-1.,1.):
                for i in range(9):a.block(-91,CHAR,.699*side,-1.498+.123*i,1.831,.067,.063,.653,.026)
                a.pole(91,CHAR,(side*.542,-2.11,2.27),(side*.542,-2.346,2.27),.157,n=10)
                a.pole(-110,PAPER,(side*.542,-2.347,2.27),(side*.542,-2.367,2.27),.127,n=10)
                a.block(92,PINE,.86*side,1.204,1.536,.113,1.956,.757)
                a.block(111,GLAZE,.864*side,1.214,2.639,.023,1.918,1.382)
                for u in (.241,2.168):a.block(92,PINE,.843*side,u,2.41,.097,.131,2.159)
                for z in (.411,.677,.94):a.block(91,CHAR,1.032*side,.724,z,.432,.766,.079)
            a.block(92,PINE,.0,2.15,1.963,1.821,.096,1.591)
            a.block(111,GLAZE,.0,.232,2.878,1.661,.071,.957)
            a.block(111,GLAZE,.0,2.117,3.032,1.671,.071,.561)
            a.block(92,PINE,.0,.262,1.881,1.811,.163,1.457)
            a.block(91,CHAR,.0,1.143,3.463,2.199,2.614,.19)
            a.block(86,NUT,.0,1.628,1.837,1.456,.47,.661)
            a.drum(91,CHAR,.343,-.414,2.196,.096,1.062)
            a.drum(91,ZINC,.343,-.414,3.125,.14,.154)
        else:
            for side in (-1.,1.):
                a.strut(92,SHED_RED,(.676*side,.0,1.251),(1.243*side,.0,2.909),4.049,.111)
                a.block(91,CHAR,side*1.244,.0,2.966,.126,4.237,.148)
                a.face(92,RUST,[(-.684,2.044*side,1.167),(.684,2.044*side,1.167),
                    (1.255,2.044*side,2.979),(-1.255,2.044*side,2.979)],normal=(0,side,0))
                for u in (-1.56,-.52,.52,1.56):
                    a.strut(91,RUST,(.785*side,u,1.284),(1.322*side,u,2.934),.096,.114)
            a.block(81,SLATE,.0,.0,2.393,1.873,3.989,.603)
            for i in range(12):
                a.globe(81,tone(MORTAR,.724+.137*(i%4)),((i%3-1)*.691,(i//3-1.5)*.904,2.654),.467,8,.746,4)
        return a
    solid(t,('tram',kind,gauge),chassis,reuse=True)

def timber_yard(q,site,n,number):
    floor_patch(q,8.647,12.96,15.283,25.92,86,SCORIA)
    floor_patch(q,-6.839,12.96,15.683,25.92,81,STONE)
    for x in (5.727,12.482):rail_run(q,x,12.92,25.748)
    for j in range(3):rail_truck(q,5.727,6.373+j*5.264,int(j==0))
    rail_truck(q,12.482,16.3,0)
    # A clear span across both tracks, elevated chain block and slung trunk.
    a=Shape()
    for s in (-1.,1.):
        x=9.095+5.832*s
        for j in (-1.,1.):
            y=19.587+2.15*j
            a.block(81,STONE,x,y,.359,.859,.858,.792)
            a.strut(91,RUST,(x,y,.639),(x,19.587+j*.108,7.498),.26,.27)
        a.strut(91,RUST,(x,19.587,5.438),(x-2.553*s,19.587,7.391),.216,.211)
    for h in (7.423,8.184):a.block(91,CHAR,9.095,19.587,h,13.56,.522,.151)
    for j in range(18):
        a.strut(91,SHED_RED,(2.51+.722*j,19.587,7.485+.623*(j%2)),
                (2.51+.722*(j+1),19.587,7.485+.623*((j+1)%2)),.184,.114)
    a.block(91,OCHRE,9.283,19.587,7.246,1.072,.77,.552)
    for s in (-1.,1.):a.pole(91,CHAR,(9.283+.236*s,19.58,7.063),(9.283,19.58+s*1.158,4.521),.031)
    a.pole(87,CEDAR,(9.283,17.565,4.365),(9.283,21.593,4.365),.224,n=11)
    for s in (-1.,1.):
        y=19.58+s*1.158
        a.pole(91,DARK,(9.283,y-.065,4.365),(9.283,y+.065,4.365),.25,n=11)
    q.pair(a,a)
    kingpost(q,-8.87,18.16,8.931,12.108,3.88,2.465,3,NUT,SLATE)
    for j in range(3):
        billet(q,-11.041,14.05+4.073*j,6-j)
    for i in range(2):billet(q,-8.42,3.81+i*3.016,4+i,pi*.5,6.37)
    for j in range(3):thicket(q,n,-15.66,3.641+j*8.97,1.564,'Spruce')
    cart_base(q,-3.342,7.123,0,.29)
    sit(q,-2.119,18.46,pi*.5)
    outside_light(q,2.307,4.57,0)
    outside_light(q,2.146,22.23,0)
    notice(q,number,'北枝林场窄轨','原木车 · 调车机库',-3.233,1.683,.16)
    for j in (-1,1):bollards(q,-1.653 if j<0 else 1.654,3.07,3,2.1,pi*.5,3)
    route(q,'lumber',[(0,0),(0.,11.47),(-6.657,11.26),(-7.116,21.792),(-5.622,22.084),(-3.167,22.22),(.0,19.05),(.0,7.8)])
    route(q,'train',[(0.,1.26),(3.668,1.442),(3.416,12.33),(3.368,16.157)])
    yard_shots(q,site,'tram',(1.017,2.421,58.,3.),(-5.791,12.698,125.,-8.),15.72)


def clinker(q,x,y,z=.022,yaw=.0,colour=0,scale=1.):
    """Wooden rowing hull on transverse trestles, curve to curve
    planking, gunwale, thwarts, knees, thole pins and underside keel."""
    def mould():
        a=Shape()
        c=(ENAMEL,SHED_RED,POST,NUT)[colour]
        def sample(i,r):
            t=i/8
            beam=.096+.714*(1.-abs(t)**1.84)
            return (beam*r,2.391*t+.149*t*abs(r),.426+.339*t*t+.584*abs(r)**2)
        for s in (-1.,1.):
            for i in range(-8,8):
                for j in range(4):
                    l=j*.25*s;r=(j+1)*.25*s
                    pts=[sample(i,l),sample(i,r),sample(i+1,r),sample(i+1,l)]
                    a.face(87,tone(ASH,.864+.061*(j%3)),pts,normal=(0.,.0,1.))
                    a.face(92,c,pts,normal=(0.,.0,-1.))
                a.strut(87,CEDAR,sample(i,s),sample(i+1,s),.074,.085)
                a.strut(-87,SALT,sample(i,.87*s),sample(i+1,.87*s),.044,.054)
                a.strut(87,NUT,sample(i,.0),sample(i+1,.0),.102,.12)
            for j in range(4):
                for v in (-1.,1.):
                    a.strut(87,NUT,sample(8*s,j*v*.25),sample(8*s,(j+1)*v*.25),.201,.072)
            a.strut(87,CEDAR,(.0,2.36*s,.756),(.0,2.58*s,1.469),.106,.122)
            a.drum(91,BRASS,.758*s,.437,1.021,.031,.138,n=7)
            a.block(87,NUT,.0,1.161*s,.269,1.711,.181,.186)
            for v in (-1.,1.):
                a.block(87,NUT,v*.67,1.161*s,.244,.158,.186,.478)
                a.strut(87,NUT,(v*.641,1.161*s,.377),(v*.294,1.161*s,.661),.161,.096)
        for i in range(-6,7,2):
            for j in range(-4,4):
                a.strut(88,CEDAR,sample(i,j*.25),sample(i,(j+1)*.25),.081,.075)
        for i in (-4,0,4):
            x,yy,h=sample(i,.874)
            a.block(88,NUT,.0,yy,h-.043,2*x,.313,.087)
        return a
    solid(q,('dory',colour),mould,x,y,z,yaw,(scale,)*3)

def paddles(q,x,y,yaw=.0):
    def stand():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,NUT,1.626*s,.0,.103,.148,.997,.189)
            a.block(87,CEDAR,1.626*s,.0,1.027,.131,.156,2.033)
            a.block(87,NUT,.0,.0,.901*s+1.071,3.484,.122,.149)
            a.strut(87,CEDAR,(1.626*s,-.391,.112),(1.626*s,.0,.76),.08,.08)
        for i in range(9):
            x=.366*(i-4)
            c=(TEAL,ASH,RUST,NUT)[i%4]
            a.pole(87,ASH,(x,-.223,.218),(x,-.105,2.627),.036,n=8)
            a.pole(87,NUT,(x-.089,-.105,2.638),(x+.089,-.105,2.638),.032,n=7)
            a.strut(88,c,(x,-.227,.209),(x,-.208,.652),.219,.04,up=(.0,1.,.0))
            a.block(-87,WHITE,x,-.233,.534,.221,.038,.049)
        return a
    solid(q,'oars_depot',stand,x,y,.0,yaw)

def punt_school(q,site,n,number):
    # A clinker hull repair cradle, oar selection and a loading apron.
    spur(q,25.12,4.082,88,CEDAR)
    floor_patch(q,-8.987,13.,13.892,19.92,88,ASH)
    floor_patch(q,8.877,16.172,13.672,14.318,86,BLOCK)
    kingpost(q,9.46,16.76,10.671,11.711,3.936,2.042,3,CEDAR,DENIM,yaw=pi*.5)
    for i in range(3):
        clinker(q,-10.316,6.689+i*5.752,.031,pi*.47-.052*i,i,1.139)
        clinker(q,5.79+3.691*i,16.701,.029,.0,3-i,.946)
        if i<2:paddles(q,-3.298,9.273+i*6.68,-pi*.5)
    for i in range(2):sit(q,5.273+i*3.129,6.447)
    for i in range(3):thicket(q,n,6.132+i*4.372,3.357,1.772,'Larch' if i!=1 else 'Birch')
    for s in (-1,1):
        barrel(q,4.862+s*.448,19.669,1,.0,.03)
        barrel(q,-14.682,16.11+s*.423,0,.24,.03)
    table(q,9.061,20.962,style=0,dry=True)
    repair=Shape()
    for j in range(6):
        x=(j-2.5)*.435
        repair.drum(91,(WIRE,SAFETY,PINE)[j%3],x,.0,.86,.158,.365,12)
        repair.drum(-91,MIST,x,.0,1.229,.171,.028,12)
    q.put(repair,9.061,20.962,dry=True)
    outside_light(q,-2.713,21.879,0)
    outside_light(q,2.587,5.732,0)
    notice(q,number,'镜湖木艇社','选桨 · 艇架 · 养护',-4.566,2.037,.157)
    route(q,'dories',[(0.,0.),(0.,12.238),(3.719,12.491),(7.706,12.516),(7.684,19.816),
                         (11.564,19.824),(11.485,12.747)])
    route(q,'row',[(0.,5.7),(-5.367,5.7),(-5.613,9.661),(-14.621,9.655),(-14.05,14.603),
        (-5.528,14.974),(-5.254,20.821),(.0,21.084)])
    yard_shots(q,site,'boats',(-4.842,4.3,146.,-8.),(2.011,11.278,34.,-8.),10.231)

def climbing_wall(q,x,y,yaw,width,style):
    # Climbing holds sit in the local plane of each negative, vertical
    # or slab panel. Routes thread independent bolt holes up the margins.
    rise=(5.48,7.78,4.71)[style]
    panels=width
    def make():
        a=Shape()
        W=panels*1.6
        for i in range(panels):
            xx=1.6*(i-(panels-1)*.5)
            v=(i*2+style)%5
            h=rise+.406*(v%3)
            pattern=[(.0,.0),(.31,.337),(-.474,.094),(-.642,-.026),(.184,-.414)][v]
            y=(.0,pattern[0],sum(pattern));z=(.0,h*.554,h)
            a.block(91,CHAR,xx,1.529,h*.49,.197,.196,h*.99)
            a.strut(91,CHAR,(xx,2.764,.0),(xx,1.517,h*.722),.093,.095)
            for j in range(2):
                p0=np.array([xx,y[j],z[j]])
                p1=np.array([xx,y[j+1],z[j+1]])
                u=(p1-p0)/np.linalg.norm(p1-p0)
                normal=np.cross([1.,.0,.0],u)
                c=(STONE,ASH,SHINGLE,BLOCK,RUST)[(v+2*j)%5]
                a.strut(81,c,p0,p1,1.591,.161,up=normal)
                a.strut(91,ZINC,(xx,1.524,z[j+1]-.177),p1-.163*normal,.119,.119)
                for k in range(6):
                    z0=(k+.5)/6.
                    side=1 if k%2==0 else -1
                    x0=.336*side+.171*sin(6*i+3*j+k)
                    origin=p0+(p1-p0)*z0+normal*.073+(x0,0.,0.)
                    # Distinct lines of holds with a second set of footholds.
                    col=(SAFETY,ENAMEL,OCHRE,PLUM)[(i+style)%4]
                    a.pole(-86,col,origin,origin+.11*normal,.136,.077,n=7)
                    a.pole(-91,CHAR,origin,origin+.117*normal,.017,n=5)
                    a.pole(-86,WHITE,origin-(2.15*x0,.0,.2),origin+.08*normal-(2.15*x0,.0,.2),.083,.057,n=6)
                for sign in (-1.,1.):
                    offset=normal*.079+(sign*.759,0.,0.)
                    a.strut(-91,CHAR,p0+offset,p1+offset,.036)
            a.block(91,DARK,xx,y[-1],h+.042,1.604,.389,.117)
            a.pole(-91,ZINC,(xx,y[-1]-.117,h),(xx,y[-1]-.332,h+.239),.045)
            a.pole(-96,STRAW,(xx,y[-1]-.332,h+.239),(xx+.218,-1.636,.363),.016,n=5)
        for j in range(panels):
            xx=1.6*(j-(panels-1)*.5)
            a.block(86,DENIM,xx,-1.871,.119,1.595,3.558,.259)
            a.block(-91,WHITE,xx,-3.644,.201,1.474,.042,.053)
        return a
    solid(q,('rappel',width,style),make,x,y,.0,yaw,reuse=True)

def rock_training(q,site,n,number):
    floor_patch(q,.0,12.938,23.944,25.88,81,STONE)
    climbing_wall(q,.0,22.191,.0,10,1)
    climbing_wall(q,-12.124,11.721,pi*.5,7,0)
    climbing_wall(q,12.294,10.492,-pi*.5,5,2)
    for j in range(2):
        for s in (-1.,1.):
            sit(q,(4.723+3.012*j)*s,3.4,pi)
        thicket(q,n,(j*2-1)*13.517,21.826,2.771,'Pine')
    for j in range(3):
        x=-2.826+2.924*j
        # Satin aluminium descent rings and belay practice posts.
        a=Shape()
        a.drum(81,SLATE,.0,.0,.0,.381,.223)
        a.drum(91,POST,.0,.0,.218,.095,1.234)
        for h in (.527,.849,1.337):
            a.lathe(-91,BRONZE,(.0,-.151,h),[(.091,-.024),(.119,-.024),(.119,.024),(.091,.024),(.091,-.024)],
                10,orient=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0)))
        q.put(a,x,14.57)
    outside_light(q,-7.599,17.321)
    outside_light(q,8.985,17.297)
    refuse(q,9.611,2.1,0)
    notice(q,number,'岩庭抱石园','岩板 · 绳结练习',-3.71,1.466,.142)
    route(q,'crag',[(0.,0.),(.0,8.382),(-6.853,8.337),(-6.658,16.39),(6.218,16.396),(7.7,10.362),(6.517,7.4),(.0,7.294)])
    yard_shots(q,site,'cliff',(-2.843,10.465,76.,12.),(3.436,7.577,26.,9.),11.516)

