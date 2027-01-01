"""Coconut quay, lagoon workshops, a long exposed headland and volcanic
shores. Each court is connected to the street through its own walkable
apron rather than a separate scene or a teleport point.
"""
from chandler import *
from lagoonware import lobster_pot,velvet_case,fishline,SHELL
from uplands import clinker,gantry,paddles
from nightwatch import signal_mast,wind_indicator,refractor,basin,ring
from lowfields import sail_frame,gate
from canalside import propeller,container,buoy,barrel_vault

VOLCANIC=srgb('51494a')
MANGO=srgb('ef9f28')
MARINE=srgb('1d5870')
PETAL=srgb('cc4f48')
SEAFOAM=srgb('88aaa2')
SILK=srgb('e8d6af')

def stretched_cloth(q,x,y,yaw,w,d,style):
    # Two high posts opposite each other. The double curvature between
    # them is continuous across the three seams with a scallop at the edge.
    def build():
        a=Shape()
        c=(SALT,RIVER,MANGO,COPPER,TEAL)[style]
        def surface(i,j):
            u=i/12;v=j/8
            f=2*u-1;g=2*v-1
            return (.5*w*f*(1.-.115*(1.-g*g)),.5*d*g*(1.-.129*(1.-f*f)),
                    4.278+1.161*g*f-.656*(2.-g*g-f*f)*.5)
        start=a.start(-96)
        for j in range(8):
            for i in range(12):
                col=tone(c,.887+.04*(i//3))
                pts=[surface(i,j),surface(i+1,j),surface(i+1,j+1),surface(i,j+1)]
                a.face(-96,col,pts);a.face(-96,col,pts[::-1])
                if j==0 or i%3==0:a.strut(-96,PAPER,pts[0],pts[3],.027)
                if j in (0,7):a.pole(-96,SILK,*([pts[0],pts[1]] if j==0 else [pts[2],pts[3]]),.032,n=6)
                if i in (0,11):a.pole(-96,SILK,*([pts[0],pts[3]] if not i else [pts[1],pts[2]]),.029,n=6)
        a.curve(-96,start,.49)
        for u in (0,12):
            for v in (0,8):
                xx,yy,h=surface(u,v)
                a.drum(81,STONE,xx,yy,-.081,.297,.376)
                a.drum(87,NUT,xx,yy,.193,.119,h+.023,10,top=.086)
                a.drum(91,BRONZE,xx,yy,h-.089,.122,.184,9)
                a.drum(-110,SALT,xx,yy,h-.318,.126,.189,9)
        return a
    solid(q,('wind_sail',w,d,style),build,x,y,.0,yaw,reuse=True)

def palm(q,n,x,y,count=1,seed=0):
    thicket(q,n,x,y,1.413,'Palm',8,seed=seed)
    if count>1:pin(q,n,x+.877,y-1.182,'Banana',.682,seed=seed)

def wet_auction(q,site,n,number):
    # Two rows of auction tables and a sorting side behind the dealers.
    floor_patch(q,.0,12.964,29.182,25.92,82,STONE)
    for j in range(2):
        y=7.279+10.764*j
        for s in (-1.,1.):
            x=s*7.341
            stretched_cloth(q,x,y,.0,10.862,8.848,(j+int(s>0)*2))
            a=-s*pi*.5
            market_table(q,s*5.152,y,a,(6,8) if j else (6,6,6,8),2,True)
            for i in range(3):
                lobster_pot(q,s*(8.857+i*.903),y-2.272,.03,colour=i)
                drainage(q,s*(7.973+.791*i),y+2.338,pi*.5)
            barrel(q,s*11.321,y+.182,4,z=.024)
            barrel(q,s*11.28,y+.921,3,z=.024)
        palm(q,n,-15.612,4.883+j*14.779,2)
        palm(q,n,15.612,4.883+j*14.779,2)
    for i in (-1,1):
        cart_base(q,6.78*i,23.72,1,pi*.5*i)
        outside_light(q,13.716*i,12.812,0)
    notice(q,number,'椰渡鱼市卸货坪','晨拍 · 冰鲜 · 周转筐',3.978,1.422,-.13,3)
    route(q,'fish',[(0.,.0),(.0,12.682),(-9.,12.691),(-9.357,9.323),(-12.891,9.333)])
    route(q,'auction',[(.0,11.884),(.0,19.114),(3.427,19.066),(3.487,21.118),
                      (7.194,21.313),(7.781,17.823)])
    yard_shots(q,site,'auction',(.0,3.093,40.,-2.),(-3.43,13.048,124.,-9.),7.792)

def grading_lamps(q,x,y,yaw=.0):
    t=q.shift(x,y,theta=yaw)
    table(t,.0,.0,style=2,dry=True)
    def light():
        a=Shape()
        for s in (-1.,1.):
            a.block(91,POST,s*1.322,.359,1.421,.043,.059,1.153)
            a.strut(91,ZINC,(s*1.327,.361,1.984),(s*1.327,-.157,1.817),.055,.074)
        a.block(91,SHINGLE,.0,-.141,1.821,2.939,.251,.125)
        a.block(-123,CREAM,.0,-.163,1.749,2.761,.173,.04)
        for i in range(3):
            xx=(i-1)*.926
            a.block(86,POST,xx,-.082,.906,.827,.711,.081)
            for j in range(4):
                for k in range(5):
                    a.globe(-89,(PAPER,SHELL,MIST)[i],(xx+(k-2)*.148,-.112+.127*(j-1.5),.989),
                             .038+i*.006,n=8,rows=4)
        return a
    close(t,'graduation',light,dry=True)

def pearls(q,site,n,number):
    floor_patch(q,.0,13.,28.344,26.,88,ASH)
    kingpost(q,-6.718,12.477,11.83,17.71,3.727,2.117,4,CEDAR,TEAL)
    for i in range(3):
        y=7.493+4.174*i
        grading_lamps(q,-10.016,y,pi*.5)
        if i<2:velvet_case(q,-3.624,y-.528)
    paddles(q,-6.911,19.438)
    for j in range(2):
        for i in range(2):
            basin(q,5.284+j*5.131,5.822+i*7.171,.47+(j+i)*.64,18,4.105,.879)
        for i in range(4):
            lobster_pot(q,5.724+i*.927,16.928+j*.968,.046,colour=(i+j)%3)
    clinker(q,8.933,21.735,.038,pi*.5,0,1.238)
    for s in (-1.,1.):
        palm(q,n,15.578*s,17.147,2)
        palm(q,n,15.468*s,6.175)
    notice(q,number,'南珠选珠院','育苗池 · 比色灯 · 分珠案',-4.43,1.933,.134,3)
    route(q,'grading',[(.0,.0),(.0,2.123),(-2.002,2.198),(-2.917,3.546),(-7.016,3.234),(-6.737,17.818),(-3.57,17.766),
                      (.813,17.664),(1.931,9.411),(12.744,9.376)])
    yard_shots(q,site,'nacre',(-6.824,6.046,149.,-8.),(1.117,15.896,-39.,-6.),12.21)

def lantern_chain(q,x,y,span,yaw,style=0,h=4.223):
    def make():
        a=Shape()
        for s in (-1.,1.):
            a.drum(81,SLATE,.5*span*s,.0,.0,.234,.397,8)
            a.drum(87,NUT,.5*span*s,.0,.337,.093,h-.224,9)
            a.drum(91,BRASS,.5*span*s,.0,h-.272,.127,.186,8)
        count=2*int(span/2.812)
        def point(j):return ((j/count-.5)*span,.0,h-.87*sin(pi*j/count))
        for j in range(count):
            a.pole(91,POST,point(j),point(j+1),.018,n=5)
            if not j:continue
            u,_,z=point(j)
            colour=(PETAL,OCHRE,CREAM,TEAL)[(j+style)%4]
            a.drum(-91,NUT,u,.0,z-.29,.014,.288,6)
            a.lathe(-110,colour,(u,.0,z-.831),[(.07,.0),(.176,.116),(.204,.264),(.187,.418),(.081,.558)],10)
            for v in (z-.822,z-.342):a.drum(-91,BRASS,u,.0,v,.114,.084,9)
            a.drum(-96,colour,u,.0,z-1.133,.037,.277,7)
        return a
    solid(q,('garland',span,style,h),make,x,y,.0,yaw,reuse=True)

def banyan(q,site,n,number):
    floor_patch(q,.0,12.982,27.913,25.964,82,PAVERS)
    # A broad banyan occupies the meeting circle, clear of the light lines.
    a=Shape()
    a.drum(81,SLATE,.0,.0,.0,4.573,.378,28)
    a.drum(86,LOAM,.0,.0,.375,4.335,.037,28)
    a.lathe(88,CEDAR,(.0,.0,.389),[(4.39,.0),(4.719,.0),(4.739,.091),(4.379,.091),(4.39,.0)],28)
    q.put(a,.0,13.962)
    pin(q,n,.0,13.962,'Banyan',1.426,.399)
    for i in range(26):
        t=i*pi/13
        pin(q,n,3.737*cos(t),13.962+3.713*sin(t),19+i%2,.71,.409,seed=i)
    for s in (-1.,1.):
        for j in range(3):sit(q,10.571*s,9.213+4.29*j,-s*pi*.5,3)
        outside_light(q,12.461*s,20.823)
        hedge(q,n,9.655*s,22.651,7.01,2.371,['Palm','Bay'],9)
        lantern_chain(q,s*9.821,13.445,17.037,pi*.5,int(s>0),4.471)
        palm(q,n,s*15.653,5.244,2)
    lantern_chain(q,.0,4.219,17.219,.0,1)
    notice(q,number,'榕港议事庭','老榕树 · 街坊休息处',-4.576,1.72,.19,3)
    route(q,'meeting',[(0.,0.),(.0,6.451),(-5.19,8.867),(-7.286,14.09),(-5.042,19.096),
            (.0,21.669),(5.527,19.327),(7.391,13.836),(4.931,8.381),(.0,6.456)])
    yard_shots(q,site,'tree',(-3.472,3.812,77.,11.),(10.863,6.618,131.,-2.),11.394)
    q.shot('evening43',.0,1.917,.027,89.,6.,hour=21.24)

def sailing(q,site,n,number):
    floor_patch(q,.0,12.806,22.417,25.612,86,SALT)
    for i in range(3):
        x=(i-1)*9.273
        sail_frame(q,x,20.942,8.126,6.127+(i%2)*2.14,.091*i,i)
        clinker(q,x,17.513,.0,pi*.518,2-i,.937)
    stretched_cloth(q,-7.947,7.737,.11,11.454,8.772,2)
    paddles(q,-11.217,8.143,pi*.5)
    sit(q,-7.034,10.536,.0,3,True)
    sit(q,-7.612,5.172,pi,3,True)
    wind_indicator(q,6.727,7.791,2,h=7.99)
    for i in range(3):
        buoy(q,4.419+3.627*i,12.673,2-i,.497)
        palm(q,n,14.888,4.178+i*7.463,2)
    notice(q,number,'月沙湾帆训坪','绳结 · 备帆 · 学员艇',-4.041,1.521,.177,3)
    route(q,'practice',[(.0,.0),(.0,7.816),(-9.887,7.67),(.0,8.492),(.0,14.577),
                    (6.145,15.151),(4.21,17.916),(3.71,19.139)])
    yard_shots(q,site,'sail',(.0,8.193,79.,11.),(1.988,2.291,135.,3.),14.21)


def keel_stand(q,site,n,number):
    floor_patch(q,.0,12.979,30.353,25.958,81,BLOCK)
    # A two-point boat hoist with cradle and separate machine bench.
    for j in range(2):
        gantry(q,-7.653,9.1+j*6.769,.0,6.717)
        a=Shape()
        for s in (-1.,1.):
            a.pole(-91,WIRE,(.756,.0,3.866),(1.887*s,.0,1.386),.031,n=6)
            a.strut(96,MANGO,(1.884*s,.0,1.406),(1.036*s,.0,.673),.166,.054)
            a.block(87,NUT,1.16*s,.0,.344,.277,1.44,.534)
        a.block(87,CEDAR,.0,.0,.668,3.197,.348,.183)
        q.put(a,-7.653,9.1+j*6.769)
    clinker(q,-7.653,12.486,.0,.0,3,2.04)
    barrel_vault(q,8.813,14.032,10.074,15.971,4.228,1.422,.0,1)
    propeller(q,8.052,18.527,.0,0,.867)
    for i in range(2):
        table(q,11.88,9.872+3.828*i,-pi*.5,2,True)
        for j in range(4):
            u=i*3.828+(j-1.5)*.664
            a=Shape()
            for k in range(3):
                a.drum(91,BRASS,.0,.0,.86+k*.073,.104+.029*(j%2),.055,10)
            a.drum(91,SHINGLE,.0,.0,.937,.069,.386,9)
            q.put(a,11.88,9.872+u,dry=True)
        for j in range(3):barrel(q,5.875,8.462+i*.836+j*1.699,3+(i+j)%3,z=.026,dry=True)
    for j in range(2):
        billet(q,-11.45+j*4.682,22.156,4,pi*.5)
        outside_light(q,-3.122,6.11+j*13.754)
    notice(q,number,'白帆修艇坪','船底检修 · 吊架 · 轴承台',4.479,1.661,-.17,3)
    route(q,'keel',[(.0,.0),(.0,5.01),(-8.066,5.119),(-12.967,4.72),(-13.369,20.511),(-2.041,20.839)])
    route(q,'turn',[(0.,12.581),(.0,4.715),(8.148,4.959),(8.999,14.183),(2.774,13.733)])
    yard_shots(q,site,'keel',(-2.429,5.544,124.,8.),(4.113,7.952,21.,-2.),11.78)

def bottle_bank(q,x,y,yaw=.0):
    def stand():
        a=Shape()
        a.block(91,ZINC,.0,.0,.098,2.992,.862,.164)
        for s in (-1.,1.):
            a.block(91,SHINGLE,s*1.397,.0,.772,.128,.813,1.511)
            for h in (.412,1.309):a.block(91,POST,.0,s*.363,h,2.775,.071,.103)
        for i in range(7):
            x=(i-3)*.373
            c=(OCHRE,WHITE,RIVER,POST)[i%4]
            a.lathe(92,c,(x,.0,.176),[(.101,.0),(.149,.061),(.148,.987),(.129,1.053),
                       (.081,1.096),(.037,1.109)],11)
            for h in (.364,1.063):a.drum(91,CHAR,x,.0,h,.154,.072,11)
            a.drum(91,BRASS,x,.0,1.274,.042,.142,9)
            a.pole(91,CHAR,(x-.107,.0,1.396),(x+.089,.0,1.396),.039,n=9)
            a.pole(-91,ZINC,(x-.113,.0,1.395),(x-.097,.0,1.396),.062,n=9)
            a.block(-91,PAPER,x,-.148,.771,.129,.013,.236)
        return a
    solid(q,'scuba_bank',stand,x,y,.0,yaw,dry=True)

def diving(q,site,n,number):
    floor_patch(q,.0,13.,29.451,26.,81,VOLCANIC)
    basin(q,7.673,10.618,pi*.5,36,10.827,.783)
    kingpost(q,-7.662,11.235,10.347,13.672,3.542,2.14,3,ASH,TEAL)
    for i in range(3):
        bottle_bank(q,-11.271,6.619+i*4.609,pi*.5)
        if i!=1:sit(q,-4.218,6.601+i*4.544,-pi*.5,3,True)
        drainage(q,1.437,7.297+i*4.586,pi*.5)
    # Rinse rails with hanging fins, separate drain under each station.
    for i in range(4):
        x=-8.97+i*5.889
        a=Shape()
        for s in (-1.,1.):
            a.drum(91,ZINC,1.727*s,.0,.0,.047,2.415,9)
            a.drum(81,STONE,1.727*s,.0,.0,.114,.368,10)
        a.pole(91,ZINC,(-1.727,.0,2.388),(1.727,.0,2.388),.038)
        for j in range(6):
            u=(j-2.5)*.48
            c=(OCHRE,TEAL,MARINE,PETAL)[(i+j//2)%4]
            a.block(86,CHAR,u,.0,1.986,.177,.142,.37)
            a.block(86,c,u,.0,1.472,.277,.056,.721)
            a.strut(-96,POST,(u,.0,2.127),(u,.0,2.408),.033)
            for s in (-1.,1.):a.block(-86,CHAR,u+s*.106,.0,1.467,.019,.077,.712)
        q.put(a,x,21.873)
        drainage(q,x,21.587,.0,2.784)
    for s in (-1.,1.):
        palm(q,n,15.373*s,7.191)
        outside_light(q,13.661*s,18.124,0)
    notice(q,number,'青礁潜水训练院','浅水池 · 冲洗架 · 装具区',-4.727,2.144,.193,3)
    route(q,'scuba',[(.0,.0),(.0,3.11),(-3.831,3.043),(-5.081,3.588),(-7.313,4.197),(-7.955,18.653),
                     (-6.911,20.336),(9.884,20.475),(1.286,16.749),(.854,8.758)])
    yard_shots(q,site,'gear',(-7.136,6.829,153.,-8.),(1.362,6.544,41.,-5.),11.07)

def breakers(q,site,n,number):
    # The parapet stays clear of the signal mast's four anchor lines.
    floor_patch(q,.0,12.878,23.89,25.752,81,VOLCANIC)
    signal_mast(q,.0,18.92,.0,height=11.82)
    for s in (-1.,1.):
        for i in range(3):
            refractor(q,8.311*s,6.541+5.616*i,-s*1.547+.212*i,1,.762)
            sit(q,4.623*s,6.448+3.876*i,s*pi*.5,2)
        gate(q,11.284*s,13.617,21.711,pi*.5,2)
        palm(q,n,s*14.336,9.681)
        palm(q,n,s*14.297,21.671,2)
        outside_light(q,9.482*s,22.685)
    notice(q,number,'望潮旗台','海况标志 · 高倍望远镜',-4.119,1.686,.168,3)
    route(q,'pass',[(.0,.0),(.0,3.722),(6.642,4.011),(6.682,21.258),
                    (5.285,24.068),(-5.538,24.119),(-6.394,20.284),(-6.385,4.298),(-1.995,3.291)])
    yard_shots(q,site,'tide',(1.115,7.17,98.,21.),(-5.734,10.357,127.,3.),11.457)

def curing(q,site,n,number):
    floor_patch(q,.0,12.947,27.867,25.894,88,ASH)
    wind_indicator(q,4.061,20.745,1,h=5.587)
    for j in range(3):
        for s in (-1.,1.):
            t=q.shift(7.271*s,6.316+5.997*j,theta=.174*(s+j))
            fishline(t)
            fishline(t.shift(.0,2.366,theta=.0))
        for i in range(2):
            lobster_pot(q,11.132+i*.898,5.436+j*5.977,colour=(i+j)%3)
        drainage(q,-2.264,5.067+j*6.211,pi*.5)
    cart_base(q,-7.741,23.348,0,1.435)
    for s in (-1.,1.):palm(q,n,15.431*s,13.413,2)
    notice(q,number,'鸥沙晾鱼埕','鱼干 · 贝笼 · 挂架',3.989,1.491,-.159,3)
    route(q,'cure',[(.0,.0),(.0,3.486),(-12.143,3.621),(-12.688,16.373),(-10.372,21.81),
                     (.0,22.115),(.0,9.752),(5.339,9.593),(8.631,10.209),(5.331,9.594),(1.941,9.746)])
    yard_shots(q,site,'hang',(-1.233,4.717,155.,-6.),(2.746,14.823,6.,-5.),9.226)


def delta(q,x,y,yaw,style):
    # The keel and transverse spar support a taut leading edge and
    # scalloped trailing edge. A kingpost and four wires brace the sail.
    def wing():
        a=Shape()
        main=(PETAL,TEAL,MANGO)[style]
        end=(MANGO,MARINE,SHED_RED)[style]
        nose=(.0,-2.688,2.551)
        tail=(.0,2.814,1.997)
        peak=(.0,.486,3.927)
        a.pole(91,ZINC,nose,tail,.055)
        a.pole(91,SHINGLE,(.0,.489,2.217),peak,.044)
        for pt in (nose,tail):a.strut(-91,WIRE,pt,peak,.019)
        for s in (-1.,1.):
            def foil(i,j):
                u=i/16;v=j/6
                return (s*5.437*u, -2.688+4.158*u+v*(4.92-4.107*u-.077*(i%2)),
                        2.551-.498*u+.361*v*(1.-v)*(2.-u)-(.501-.318*u)*v)
            start=a.start(-96)
            for i in range(16):
                for j in range(6):
                    c=(main if i<13 else end) if j not in (1,5) else PAPER
                    if (i//2+style)%6==0 and j==4:c=end
                    pts=[foil(i,j),foil(i+1,j),foil(i+1,j+1),foil(i,j+1)]
                    a.face(-96,c,pts);a.face(-96,c,pts[::-1])
                    if not i%2:a.strut(-96,NUT,pts[0],pts[3],.022)
                a.strut(-96,end,foil(i,6),foil(i+1,6),.036)
            a.curve(-96,start,.425)
            a.pole(91,POST,nose,foil(16,0),.053,n=8)
            a.pole(91,CHAR,(.0,.529,2.142),foil(12,0),.043,n=8)
            a.strut(-91,WIRE,peak,foil(12,0),.021)
            grip=(s*.96,-.129,.294)
            a.pole(91,ZINC,grip,(.0,.369,2.234),.037)
            for pt in (nose,tail,foil(12,0)):a.strut(-91,WIRE,grip,pt,.019)
            a.drum(86,DARK,s*.96,-.13,.0,.135,.236,12)
            for j in (-1.,1.):
                a.strut(91,SHINGLE,(s*3.4,1.111+.566*j,.0),(s*3.4,1.111,2.119),.055)
            a.block(86,CHAR,s*3.4,1.111,2.107,.598,.113,.121)
        a.pole(91,POST,(-1.018,-.129,.294),(1.018,-.129,.294),.049)
        a.block(86,CHAR,.0,-.129,.297,1.19,.099,.103)
        return a
    solid(q,('delta_foil',style),wing,x,y,.0,yaw,reuse=True)

def glider_camp(q,site,n,number):
    spur(q,24.789,3.739,82,SAND)
    for s in (-1.,1.):
        floor_patch(q,s*8.47,7.717,12.315,8.437,88,ASH,-.115*s)
        delta(q,s*8.47,7.717,-.115*s,int(s>0))
        wind_indicator(q,s*13.787,14.455,1 if s<0 else 0,7.376,s*.514)
        gate(q,s*15.336,8.427,13.771,pi*.5,3,.976)
        palm(q,n,s*14.143,21.365,2)
    floor_patch(q,-6.818,19.918,12.148,8.147,81,SAND,.084)
    delta(q,-6.818,19.918,.084,2)
    stretched_cloth(q,7.637,20.183,-.39,7.731,6.913,1)
    for i in range(3):sit(q,5.931,17.991+i*2.169,-pi*.5,i)
    table(q,8.855,20.041,pi*.5,0)
    notice(q,number,'风针滑翔营地','三角翼架 · 风向观测 · 地勤棚',-4.342,1.872,.112,3)
    route(q,'delta',[(.0,.0),(.0,2.52),(.0,13.852),(-10.971,13.995),(.0,14.329),
                     (.0,22.645),(3.664,23.084),(3.815,16.006),(8.82,13.752)])
    yard_shots(q,site,'flight',(-2.638,3.44,142.,5.),(1.687,13.792,137.,6.),14.87)

def coral(q,x,y,yaw,style):
    # Low, open tidal troughs with porous racks and different strains of
    # staghorn coral. The tips are visible from both sides of each rack.
    def make():
        a=Shape()
        a.block(81,SLATE,.0,.0,.287,5.148,2.949,.623)
        a.block(-108,SEAFOAM,.0,.0,.793,5.031,2.845,.249)
        for s in (-1.,1.):
            a.block(89,MIST,.0,1.416*s,.811,5.148,.158,.499)
            a.block(89,MIST,2.486*s,.0,.811,.176,2.793,.499)
            a.block(91,SHINGLE,.0,.776*s,.917,4.42,.071,.088)
            for i in range(5):
                xx=-1.794+i*.896;yy=s*.723
                a.drum(81,STONE,xx,yy,.889,.246,.114,9)
                species=(style+int(s>0)+i//2)%4
                hue=(SHELL,PETAL,OCHRE,IVY)[species]
                a.drum(-81,hue,xx,yy,.985,.093,.138,7,top=.058)
                for j in range(4):
                    theta=j*1.571+i*2.344+style*.658
                    dx=cos(theta);dy=sin(theta)
                    ht=.215+.114*cos((j+2*i)*1.457)
                    p=(xx+.202*dx,yy+.202*dy,1.117+ht*.389)
                    a.pole(-81,hue,(xx,yy,1.049),p,.041,n=5)
                    for t in (-1.,1.):
                        pt=(p[0]+dx*.087+t*dy*.085,p[1]+dy*.087-t*dx*.085,p[2]+ht)
                        a.pole(-81,hue,p,pt,.024,n=5)
                        a.drum(-81,PAPER,*pt,.031,.052,6,top=.016)
        return a
    solid(q,('coral_nursery',style),make,x,y,.0,yaw)

def reef_walk(q,site,n,number):
    floor_patch(q,.0,12.78,5.963,25.56,88,ASH)
    for j in range(3):
        y=5.838+j*7.416
        floor_patch(q,.0,y,26.875,5.989,88,ASH,h=.033)
        for s in (-1.,1.):
            x=s*6.859
            coral(q,x,y,.0,(j+int(s>0))%3)
            if j%2==int(s>0):
                stretched_cloth(q,x,y,.0,6.274,3.866,4 if s<0 else 1)
                outside_light(q,s*11.977,y+1.869)
            else:
                sit(q,s*11.754,y,s*pi*.5,3)
            palm(q,n,s*15.209,y,1,seed=j)
        for i in range(2):drainage(q,.0,y-2.644+i*5.33,.0,4.846)
    gate(q,.0,25.087,6.177,.0,0)
    notice(q,number,'环螺浅海观测廊','珊瑚育苗 · 潮池标本',3.616,1.518,-.161,3)
    route(q,'polyps',[(.0,.0),(.0,3.858),(10.568,3.833),(10.574,7.885),
                       (.0,7.911),(.0,15.278),(-10.918,15.352),(-10.651,11.158),
                       (-1.579,11.227),(.0,22.845),(9.726,22.665)])
    yard_shots(q,site,'reef',(4.457,3.979,42.,-13.),(-1.759,19.487,170.,-5.),11.731)


def wheel_house(q,x,y,yaw,style):
    def build():
        a=Shape()
        axis=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
        a.block(87,NUT,.0,.0,.108,2.598,1.799,.223)
        w=1.08
        c=(STRAW,ASH,SALT,MARINE)[style]
        a.pole(91,POST,(-1.274,.0,1.046),(1.321,.0,1.046),.082,n=12)
        for s in (-1.,1.):
            x=w*s
            for v in (-1.,1.):
                a.strut(87,NUT,(x,.724*v,.163),(x,.0,1.152),.149,.172)
            a.block(91,SHINGLE,x,.0,1.068,.214,.31,.235)
            a.drum(-91,BRONZE,x,.0,1.16,.084,.091,10)
            a.pole(87,ASH,(.799*s,.0,1.046),(.866*s,.0,1.046),.793,n=24)
            ring(a,91,BRONZE,(s*.861,.0,1.046),.754,.076,24,axis=axis)
            for i in range(7):
                ang=i*(2*pi/7)
                a.strut(-87,NUT,(s*.895,.0,1.046),(s*.895,.761*cos(ang),1.046+.761*sin(ang)),.082,.044)
        r=.58-style*.068
        a.pole(96,c,(-.816,.0,1.046),(.821,.0,1.046),r,n=22)
        for j in range(24):
            u=(j-11.5)*.0656
            ring(a,-96,tone(c,.82+.056*((j*5)%4)),(u,.0,1.046),r+.006,.052,18,axis=axis)
        a.pole(91,RUST,(1.312,.0,1.046),(1.312,-.37,1.36),.036)
        a.pole(87,ASH,(1.312,-.37,1.36),(1.614,-.37,1.36),.041)
        return a
    solid(q,('rope_reel',style),build,x,y,.0,yaw)

def ropewalk(q,site,n,number):
    floor_patch(q,.0,12.874,24.841,25.748,88,ASH)
    for i in range(4):
        y=5.722+i*5.498
        wheel_house(q,7.694,y,-.298,i)
        if i%2:
            cart_base(q,10.757,y+.373,1,pi*.5)
        else:
            for j in range(4):hamper(q,10.76,y+(j-1.5)*.737,.0,(i+j)%3)
    kingpost(q,-6.874,13.213,9.241,21.58,3.832,1.72,5,wood=ASH,metal=TEAL)
    def frames():
        a=Shape()
        a.block(87,ASH,.0,.0,.725,2.198,.213,.219)
        for s in (-1.,1.):
            a.block(87,NUT,s*.904,.0,.538,.173,.233,1.134)
            a.block(87,NUT,s*.904,.0,.103,.223,.89,.187)
        for j in range(5):
            x=(j-2)*.349
            a.drum(91,POST,x,.0,.805,.062,.303,8)
            a.drum(-91,BRASS,x,.0,1.111,.085,.058,8)
        return a
    for j in range(5):
        solid(q,'rope_gates',frames,-6.864,4.671+j*4.238)
    a=Shape()
    for i in range(4):
        for j in range(40):
            def point(step):
                return ((i-1.5)*.349,.4238*step,.982-.136*sin(pi*(step%10)/10))
            a.pole(96,(SALT,STRAW,CEDAR,STRAW)[i],point(j),point(j+1),.033+i*.008,n=6)
    q.put(a,-6.864,4.671)
    for s in (-1.,1.):
        for j in range(3):palm(q,n,s*14.882,5.196+j*7.244,2,seed=j)
    notice(q,number,'绳港椰索作坊','纤维束 · 搓股架 · 卷线轮',3.884,1.849,-.253,2)
    route(q,'lay',[(.0,.0),(.0,3.471),(-4.388,3.497),(-4.426,22.741),
                    (-9.076,22.862),(-9.136,3.723),(-3.316,3.764),(-.369,3.71),(.0,8.791),
                    (5.528,9.676),(4.883,23.58)])
    yard_shots(q,site,'twist',(-4.568,4.147,114.,-8.),(5.325,13.053,-26.,-11.),10.225)

def bow_anchor(q,x,y,yaw,s):
    def forge():
        a=Shape()
        a.block(81,STONE,.0,.0,.232,4.893,2.428,.482)
        for side in (-1.,1.):
            a.strut(91,POST,(.0,.0,.579),(side*1.472,.0,.935),.416,.407)
            a.strut(91,POST,(side*1.468,.0,.938),(side*1.768,.0,1.721),.431,.376)
            a.strut(91,POST,(side*1.861,.0,1.811),(side*1.26,.0,1.237),.753,.226)
            a.strut(91,CHAR,(side*.391,.715,.396),(.0,.0,2.437),.158,.161)
        a.strut(91,POST,(.0,.0,.522),(.0,.0,4.093),.361,.381)
        a.pole(91,POST,(-1.489,.0,3.69),(1.553,.0,3.69),.119,n=10)
        ring(a,91,RUST,(.0,.0,4.477),.437,.148,24,axis=((1.,.0,.0),(.0,.0,1.),(.0,-1.,.0)))
        for j in range(19):
            xc=(j-9)*.212
            axis=None if j%2 else ((1.,.0,.0),(.0,.0,1.),(.0,-1.,.0))
            ring(a,91,tone(SHINGLE,.81+.087*(j%4)),(xc,-.927,.641),.142,.052,12,axis=axis)
        return a
    solid(q,'bow_anchor',forge,x,y,.0,yaw,(s,s,s),reuse=True)

def dockhall(q,site,n,number):
    floor_patch(q,.0,12.975,32.415,25.95,81,SLATE)
    for s in (-1.,1.):
        gantry(q,s*8.141,9.536,.0,7.485 if s<0. else 5.881)
        if s>0:bow_anchor(q,8.141,9.533,.0,1.079)
        else:propeller(q,-8.123,9.537,.0,1,.732)
        for i in range(3):barrel(q,13.785*s,5.637+i*1.035,i)
        for j in range(3):
            u=(5.947+j*2.936)*s
            if j!=2 or s<0:
                container(q,u,21.034,.0,.0,(j+int(s>0)*3)%6)
                if j%2==1:container(q,u,21.034,2.562,.0,5)
            else:
                buoy(q,u+1.001,21.823,2,1.325)
        outside_light(q,14.743*s,23.707)
        for j in range(2):wheel_house(q,5.791*s,14.916+j*1.992,.0,j*2+int(s<0))
    for s in (-1.,1.):bollards(q,8.231*s-4.338,3.262,7,1.446,.0,2)
    notice(q,number,'岬门船坞器具场','艏锚检验 · 龙门吊 · 堆箱区',3.914,1.467,-.185,3)
    route(q,'hook',[(.0,.0),(.0,5.238),(-12.926,5.22),(-12.887,13.304),(-1.463,13.226),
                    (.0,16.806),(.0,21.937),(.0,13.284),(12.846,13.281),(12.938,5.237),(.0,5.113)])
    yard_shots(q,site,'iron',(3.238,5.086,37.,11.),(-2.826,13.606,-139.,7.),16.137)


def eyrie(q,x,y,yaw,height):
    # Open-fronted wooden ledges, holes, perches and a sloping zinc cap.
    def boxes():
        a=Shape()
        h=height
        a.drum(81,MORTAR,.0,.0,-.043,.367,.328,10)
        a.drum(87,NUT,.0,.0,.168,.127,h-.064,10)
        a.drum(91,ZINC,.0,.0,h-1.054,.319,.367,12,top=.133)
        for s in (-1.,1.):
            a.strut(87,ASH,(.0,.0,h-.74),(s*.856,.0,h),.116,.121)
        for j in range(2):
            z=h+j*.557
            a.block(87,CEDAR,.0,-.12,z,2.346,1.118,.077)
            a.block(87,NUT,.0,.337,z+.269,2.126,.084,.571)
            for i in range(5):a.block(87,ASH,(i-2)*.536,.0,z+.272,.056,.754,.534)
            for i in range(4):
                xx=(i-1.5)*.536
                a.block(87,ASH,xx,-.362,z+.117,.504,.07,.16)
                ring(a,-87,STRAW,(xx,-.072,z+.085),.169,.072,12)
                if i==(j*2+int(height))%4:
                    for di in (-1.,1.):a.drum(-89,PAPER,xx+.062*di,-.064,z+.044,.057,.1,7,top=.04)
            a.pole(87,ASH,(-1.07,-.721,z+.188),(1.077,-.721,z+.188),.033,n=8)
            for s in (-1.,1.):a.strut(87,NUT,(s*1.023,-.591,z),(s*1.023,-.72,z+.176),.051)
        for s in (-1.,1.):
            a.strut(91,TEAL,(.0,.584*s,h+1.095),(.0,.0,h+1.365),2.589,.082)
        return a
    solid(q,('boxes',height),boxes,x,y,.0,yaw,reuse=True)

def roost(q,site,n,number):
    spur(q,23.96,5.341,88,ASH)
    floor_patch(q,.0,14.186,25.68,5.6,88,ASH,h=.032)
    for s in (-1.,1.):
        floor_patch(q,7.534*s,6.151,8.422,4.316,88,ASH)
        kingpost(q,s*7.663,6.18,8.114,4.237,3.348,.932,2,wood=ASH,metal=TEAL)
        for i in range(3):
            x=(5.074+i*2.611)*s
            height=(3.336,2.018,4.18,2.878)[i+int(s>0)]
            eyrie(q,x,21.086+1.263*cos(i*1.873),.171*s,height)
            refractor(q,x,15.979,pi-.312*s+.159*i,0 if s>0 else 2,.817)
            sit(q,x,5.673,pi,i)
        gate(q,7.329*s,17.357,9.206,.0,0,.944)
        palm(q,n,14.868*s,5.737,2)
        palm(q,n,14.561*s,19.571,1)
    notice(q,number,'鲸脊海鸟观察站','育雏巢架 · 远眺廊 · 静默区',-3.879,1.666,.131,3)
    route(q,'nest',[(.0,.0),(.0,6.851),(-11.127,6.968),(.0,6.917),(.0,14.134),
                     (11.222,14.153),(-11.025,14.195),(.0,14.312),(.0,22.091)])
    yard_shots(q,site,'bird',(7.484,17.942,85.,24.),(-10.447,12.882,38.,0.),14.116)

def caldera(q,x,y,yaw,design):
    def make():
        a=Shape()
        # Sectors are fitted to the rim. Leaving the front gap as steps
        # keeps the access to the water visible between the dark rocks.
        r=(2.519,3.151,3.849)[design]
        a.drum(81,VOLCANIC,.0,.0,-.044,r+.17,.211,32)
        a.drum(-108,(SEAFOAM,TEAL,RIVER)[design],.0,.0,.16,r,.35,32)
        a.lathe(81,SLATE,(.0,.0,.0),[(r-.04,.118),(r-.04,.62),(r+.514,.62),(r+.514,.0)],32)
        for i in range(32):
            t=2*pi*i/32
            u=r+.242
            a.block(81,tone(STONE,1.174+.12*cos(i*3.06)),u*cos(t),u*sin(t),
                    .622,.68,.198*u,.173,t)
            if abs(i-24)<=3:continue
            v=.238*cos(i*2.69)
            u=r+.916+.137*cos(i*1.811)
            h=.813+.138*v+.643*(1.+sin(t))+.202*sin(i*1.953)
            a.drum(81,tone(VOLCANIC,1.+v),u*cos(t),u*sin(t),-.067,.422,h,6,top=.368+.137*v)
        for i in range(4):
            a.block(87,ASH,.0,-r-.571-1.448+i*.409,.095+.174*i,2.086,.431,.177)
            a.block(-87,NUT,.0,-r-.571-1.57+i*.409,.182+.174*i,2.084,.045,.017)
        for s in (-1.,1.):
            a.drum(91,POST,.954*s,-r-.654,.541,.051,1.261,10)
            a.drum(91,POST,.954*s,-r-2.085,.0,.051,1.106,10)
            a.pole(91,BRONZE,(.954*s,-r-.654,1.778),(.954*s,-r-2.085,1.089),.053)
        for i in range(3):
            a.block(81,MIST,.0,-r+.223+i*.447,.287-.064*i,1.815,.46,.551-.132*i)
        a.drum(91,RUST,.0,r+.177,.501,.134,1.918,12)
        a.pole(91,BRONZE,(.0,r+.177,2.391),(.0,r-.687,2.391),.135,n=12)
        a.drum(91,RUST,.0,r-.687,2.235,.158,.206)
        a.drum(-108,SEAFOAM,.0,r-.687,.505,.053,1.746,8,top=.095)
        for i in range(3):ring(a,-108,MIST,(.0,r-.687,.519+i*.005),.163+i*.158,.039,18)
        return a
    solid(q,('onsen',design),make,x,y,.0,yaw,reuse=True)

def mineral_bath(q,site,n,number):
    floor_patch(q,.0,12.968,30.717,25.936,81,VOLCANIC)
    caldera(q,-7.636,10.75,.269,2)
    caldera(q,8.065,8.444,-.32,0)
    caldera(q,7.178,20.015,-1.364,1)
    for i in range(2):
        y=17.383+i*5.986
        sit(q,-7.817,y,.0,2)
        drainage(q,-7.822,y+.417,.0,2.176)
    kingpost(q,-7.784,20.163,9.141,7.486,3.281,1.413,3,metal=SHINGLE)
    for s in (-1.,1.):
        outside_light(q,14.496*s,12.621)
        palm(q,n,s*15.187,4.889,1)
    notice(q,number,'曜石地热汤庭','玄武岩泉池 · 木廊 · 引泉管',3.982,1.57,-.264,3)
    route(q,'spa',[(.0,.0),(.0,3.172),(-6.075,3.078),(.0,2.517),(.0,14.071),
                    (9.076,13.732),(.0,14.086),(-1.262,20.012),(-10.621,20.003)])
    yard_shots(q,site,'hot',(-3.41,4.182,126.,-3.),(-.977,15.362,18.,-5.),17.23)


def shade_counter(q,x,y,yaw,design):
    stand=q.shift(x,y,theta=yaw)
    table(stand,.0,.0,style=1+design%3)
    def lamp():
        a=Shape()
        for i in range(4):
            u=(i-1.5)*.731
            c=(MANGO,TEAL,PETAL,SALT)[(i+design)%4]
            h=.429+.173*((i+design)%3)
            a.drum(87,NUT,u,.0,.0,.176,.078,9)
            if i%3==design%3:
                for j in range(8):
                    v=.7854*j
                    a.strut(-87,ASH,(u+.149*cos(v),.149*sin(v),.075),
                            (u+.212*cos(v),.212*sin(v),h*.555),.017)
                    a.strut(-87,ASH,(u+.212*cos(v),.212*sin(v),h*.555),
                            (u+.142*cos(v),.142*sin(v),h),.017)
                ring(a,87,ASH,(u,.0,h*.555),.212,.017,12)
            else:
                r=.196+.028*(i%3)
                a.lathe(-110,c,(u,.0,.0),[(.139,.063),(r,.225),(r*1.047,.516*h),(r*.873,h-.043),(.129,h)],10)
                for j in range(3):
                    ring(a,-91,NUT,(u,.0,(j*.113+.352)*h),1.033*r,.017,10)
            a.drum(87,ASH,u,.0,h-.041,.157,.073,10)
            ring(a,-87,STRAW,(u,.0,h+.117),.138,.021,12,axis=((1.,.0,.0),(.0,.0,1.),(.0,-1.,.0)),angle=pi)
        return a
    solid(stand,('wick',design),lamp,.0,.0,.865)

def twilight(q,site,n,number):
    floor_patch(q,.0,12.913,27.915,25.826,88,ASH)
    for i in range(5):
        y=3.74+i*4.746
        lantern_chain(q,.0,y,17.676,.0,i%4,4.447+.417*cos(i*1.532))
        for s in (-1.,1.):
            d=i+int(s>0)
            yaw=-pi*.5*s
            x=(5.837+.492*cos(i*1.327))*s
            striped_cover(q,x,y,yaw,d,2.822)
            if d%2:shade_counter(q,x,y,yaw,d//2)
            else:market_table(q,x,y,yaw,((d+1)%6,(d+3)%6,d%6),d//2,scale=True)
            if i%2==int(s>0):sit(q,11.102*s,y,pi*.5*s,3)
            else:palm(q,n,13.625*s,y,2,seed=i)
    notice(q,number,'流灯纸灯街','彩纸 · 竹篾 · 晚市果摊',-3.871,1.479,.179,3)
    route(q,'wick',[(.0,.0),(-2.858,3.187),(-2.948,22.891),(.0,24.35),(3.22,22.721),
                     (3.018,4.048),(.0,1.507)])
    yard_shots(q,site,'wick',(-.844,3.005,113.,-3.),(3.116,14.119,-33.,-8.),19.966)

REEF={41:wet_auction,42:pearls,43:banyan,44:sailing,45:keel_stand,
      46:diving,47:breakers,48:curing,49:glider_camp,50:reef_walk,
      51:ropewalk,52:dockhall,53:roost,54:mineral_bath,55:twilight}

