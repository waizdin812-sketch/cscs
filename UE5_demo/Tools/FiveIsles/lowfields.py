"""The wet plain. A wind pump, harvest yard, cider press, market,
headhouse, school ground, reed hide and saltern have different routes.
Every farm plot includes a way in from its own measured roadside.
"""
from chandler import *
from uplands import cider_press,rail_run,rail_truck,clinker,paddles
from lagoonware import lobster_pot,SHALLOWS,BRAID,HULL
from nightwatch import basin,ring,wind_indicator

def gate(q,x,y,length,yaw=.0,style=0,height=1.261):
    def fence():
        a=Shape()
        m=87 if style!=2 else 91
        c=(CEDAR,WHITE,PINE,NUT)[style]
        count=max(1,round(length/2.242))
        for i in range(count+1):
            xx=length*(i/count-.5)
            a.block(m,c,xx,.0,height*.455,.172,.172,height*1.12)
            a.block(91,SHINGLE,xx,.0,height+.033,.184,.18,.047)
            if style==3 and i!=count:
                a.strut(87,ASH,(xx,-.167,.241),(xx+length/count,-.167,height-.166),.092,.112)
        for j in range(3):
            a.block(m,tone(c,.747+.138*j),.0,-.107,.324+j*(height-.47)*.5,length+.034,.091,.129)
        return a
    solid(q,('farm_rails',length,style,height),fence,x,y,.0,yaw)

def water_pump(q,x,y,yaw=.0):
    # Four separate feet on concrete bases, X bracing, sucker rod,
    # service landing, tail fan and a ring of individually pitched vanes.
    def pylon():
        a=Shape()
        def span(i):return 2.181-.373*i
        for j in range(4):
            th=.5*pi*j
            def leg(i,v=0.):
                r=span(i)
                return (r*cos(th)-r*v*sin(th),r*sin(th)+r*v*cos(th),.385+2.011*i)
            a.strut(91,SHINGLE,leg(.0,1.),leg(5.,1.),.138,.131)
            xx,yy,_=leg(.0,1.)
            a.block(81,SLATE,xx,yy,.217,.591,.583,.561)
            for h in range(5):
                a.strut(91,SHINGLE,leg(h,-1.),leg(h,1.),.096)
                for v in (-1.,1.):
                    a.strut(91,RUST,leg(h,-v),leg(h+1,v),.054)
        a.block(87,ASH,.0,.0,9.765,2.526,2.439,.194)
        a.drum(91,CHAR,.0,.0,9.537,.262,2.266,12)
        a.drum(91,ZINC,.0,.0,.489,.057,9.125)
        a.drum(91,PINE,.0,.0,.156,.254,1.332)
        a.drum(81,SLATE,.0,.0,-.081,.479,.443)
        a.pole(91,PINE,(.0,.0,.952),(3.619,.0,.952),.138,n=10)
        a.drum(91,SHINGLE,3.622,.0,.685,.14,.314)
        a.pole(91,RUST,(.0,-1.16,11.598),(.0,1.267,11.598),.407,.261,12)
        a.strut(91,SHINGLE,(.0,1.24,11.596),(.0,4.562,11.598),.117)
        a.strut(91,SHINGLE,(.0,1.014,11.706),(.0,4.693,12.449),.112)
        for sign in (-1.,1.):
            a.face(92,SHED_RED,[(.0,3.27,11.324),(.0,3.27,12.127),(.0,5.448,12.661),
                          (.0,5.657,10.835)],normal=(sign,.0,.0))
        return a
    def wheel():
        a=Shape()
        vertical=((1.,.0,.0),(.0,.0,1.),(.0,-1.,.0))
        for r in (1.363,3.244):
            ring(a,91,CHAR,(.0,.0,.0),r,.079,48,axis=vertical)
        for j in range(24):
            t=j*pi/12
            def tip(r,theta,y):
                return (r*cos(t+theta),y,r*sin(t+theta))
            a.pole(91,ZINC,tip(.28,.0,.011),tip(3.256,.0,.011),.019,n=6)
            panel=[tip(1.286,-.111,-.198),tip(3.449,-.122,-.277),
                   tip(3.497,.078,.184),tip(1.271,.093,.109)]
            c=ZINC if j%4 else SHED_RED
            a.face(92,c,panel);a.face(92,c,panel[::-1])
            a.strut(-91,WHITE,panel[0],panel[1],.059,.033)
        a.pole(91,RUST,(.0,-.569,.0),(.0,.436,.0),.091,.428,14)
        return a
    t=q.shift(x,y,theta=yaw)
    solid(t,'farm_pump',pylon,reuse=True)
    solid(t,'mill_fan',wheel,.0,-1.258,11.6,reuse=True)
    a=Shape()
    a.block(81,STONE,4.515,.0,.163,2.616,2.325,.367)
    a.block(-108,RIVER,4.511,.0,.643,2.288,2.055,.03)
    for s in (-1.,1.):
        a.block(81,BLOCK,4.515+s*1.233,.0,.496,.161,2.358,.616)
        a.block(81,BLOCK,4.515,1.087*s,.49,2.38,.159,.612)
    t.put(a)

def fodder(q,x,y,z=.0,yaw=.0,size=1.):
    def bale():
        a=Shape()
        side=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
        a.pole(86,STRAW,(-.916,.0,.829),(.916,.0,.829),.827,n=17)
        for side_sign in (-1.,1.):
            ring(a,87,BRAID,(.592*side_sign,.0,.829),.829,.051,18,axis=side)
            for j in range(5):
                ring(a,-86,tone(ASH,.63+.075*(j%3)),(.921*side_sign,.0,.829),.107+.149*j,.016,18,axis=side)
        return a
    solid(q,'fodder',bale,x,y,z,yaw,(size,)*3)

def pasture(q,site,n,number):
    spur(q,24.941,3.742,80,BLOCK)
    # Trunk line ends at an accessible livestock basin.
    water_pump(q,-10.214,14.321,.393)
    gate(q,-8.93,6.19,12.55,.0,1)
    gate(q,-15.19,14.101,15.754,pi*.5,1)
    gate(q,-8.93,21.979,12.55,.0,1)
    for x in (4.71,12.41):gate(q,x,3.243,5.319,.0,0)
    gate(q,15.055,14.119,21.721,pi*.5,0)
    gate(q,8.583,24.92,12.852,.0,0)
    kingpost(q,9.767,17.685,8.841,10.458,4.135,2.317,2,NUT,SHED_RED)
    for i in range(3):
        for j in range(2):
            fodder(q,9.141+2.146*j,14.721+i*1.714)
            if i<2:fodder(q,9.134+j*2.144,15.581+i*1.716,1.409)
    cart_base(q,9.96,8.176,0,.202,True)
    for j in range(2):thicket(q,n,-12.996+j*6.536,2.906,1.966,'Poplar')
    thicket(q,n,-11.724,23.973,1.81,'Pear')
    sit(q,-3.156,11.934,pi*.5)
    notice(q,number,'风车原提水牧场','风泵 · 饮水槽 · 草料垛',-4.588,2.849,.321,1)
    route(q,'ranch',[(0.,.0),(.0,15.17),(-3.757,15.291),(-4.081,18.918),(-9.44,19.575),
                 (-14.068,19.724),(-14.294,10.421),(-4.151,8.616),(-1.261,8.964)])
    route(q,'forage',[(0.,8.41),(6.712,8.461),(6.788,20.082),(13.131,21.856)])
    yard_shots(q,site,'pump',(-.611,1.871,127.,22.),(1.632,13.287,23.,3.),10.312)

def wheat(q,x,y,w,d):
    # Narrow groups of crossed, tapered culms and ripe ears. Use shared
    # plants, with imperfect row spacing and a gap for every service track.
    def tuft():
        a=Shape()
        for i in range(7):
            u=.179*cos(i*2.391);v=.177*sin(i*2.38)
            h=.873+.06*(i%5)
            c=tone(STRAW,.873+.06*(i%4))
            a.strut(-86,c,(u,v,.0),(u-.173,v+.046,h),.029,.018)
            a.pole(-86,SAND,(u-.173,v+.046,h-.17),(u-.217,v+.076,h+.071),.042,.018,5,soft=False)
            a.strut(-86,IVY,(u-.039,v,.171),(u+.091,v+.12,.64),.067,.018)
        return a
    floor_patch(q,x,y,w,d,86,LOAM)
    rng=np.random.default_rng(488+round(53*x)**2+round(y*29))
    for i in range(int(w/.483)):
        for j in range(int(d/.458)):
            px=x-w*.5+.33+.48*i
            py=y-d*.5+.28+.456*j
            v=float(rng.uniform(.827,1.128))
            q.model('grain_stems',tuft,px+rng.uniform(-.09,.09),py+rng.uniform(-.09,.09),.025,
                    rng.uniform(-.81,.67),k=10,hard=False,size=(v,v,v))

def harvest_machine(q,x,y,yaw=.0):
    # Belt drive, feeder comb, main roller, chaff exit and side pulley.
    def thresher():
        a=Shape()
        a.block(91,PINE,.0,.0,.978,2.102,3.672,1.249)
        a.pole(92,IVY,(-1.121,-1.24,1.467),(1.08,-1.24,1.46),.62,n=18)
        a.strut(91,OCHRE,(.0,-1.675,1.27),(.0,-3.417,.817),2.091,.114)
        for i in range(13):a.strut(91,ZINC,((i-6)*.156,-1.776,1.317),((i-6)*.156,-3.843,.771),.042,.06)
        for s in (-1.,1.):
            for j in (-1.,1.):
                a.pole(91,RUBBER,(s*1.118,j*1.244,.446),(s*1.369,j*1.244,.446),.436,n=16)
                a.pole(91,STRAW,(s*1.361,j*1.244,.446),(s*1.397,j*1.244,.446),.249,n=12)
            a.strut(91,PINE,(s*.908,1.368,1.232),(s*.908,2.782,2.883),.127,.16)
        a.strut(92,PINE,(.0,1.347,1.241),(.0,2.787,2.941),1.784,.464)
        a.block(91,POST,.0,2.828,2.944,1.913,.433,.58)
        a.block(91,DARK,.0,3.057,2.857,1.693,.05,.312)
        for i in range(2):
            y=-1.187+i*2.168
            a.pole(91,SHED_RED,(1.099,y,1.414),(1.354,y,1.414),.429,n=16)
            a.pole(91,CHAR,(1.317,y,1.414),(1.412,y,1.414),.089,n=8)
            a.block(91,RUBBER,1.259,-.114,1.414+(i-.5)*.864,.111,2.184,.026)
        return a
    solid(q,'threshing',thresher,x,y,.0,yaw,reuse=True)

def threshing(q,site,n,number):
    floor_patch(q,-6.606,12.716,17.734,25.429,80,BLOCK)
    wheat(q,7.23,8.735,6.433,13.867)
    wheat(q,13.872,8.735,4.989,13.867)
    wind_indicator(q,6.529,19.872,2,h=5.973)
    harvest_machine(q,-4.851,12.447,-.223)
    for i in range(3):
        fodder(q,-12.883,7.661+i*1.728)
        if i!=2:fodder(q,-12.878,8.518+i*1.729,1.413)
    kingpost(q,-9.059,20.448,9.514,6.973,3.719,1.511,2,CEDAR,STRAW,yaw=pi)
    cart_base(q,-10.241,20.315,0,.175,True)
    for i in range(4):barrel(q,-6.427,18.707+.867*i,i%3,.116*i,.021,dry=True)
    for i in range(2):thicket(q,n,10.129+i*4.657,21.079,2.12,'Poplar')
    notice(q,number,'麦陇晒谷坪','田间留样 · 旧式脱粒机',-4.113,1.926,.212,1)
    route(q,'wheat',[(0.,.0),(.0,1.028),(10.912,1.051),(10.931,16.856),(2.757,17.924),(.0,17.619)])
    route(q,'chaff',[(0.,4.81),(-8.233,4.936),(-8.52,15.47),(-9.622,16.1),(-8.07,18.707),(-7.791,21.47)])
    yard_shots(q,site,'grain',(-1.318,5.649,124.,-4.),(5.238,1.287,49.,-9.),9.062)


def fermenter(q,x,y,scale=1.):
    def make():
        a=Shape()
        a.drum(81,SLATE,.0,.0,.0,1.746,.216,18)
        a.drum(87,NUT,.0,.0,.217,1.428,2.739,20,top=1.267)
        for j in range(28):
            t=j*pi/14
            a.strut(88,tone(CEDAR,.781+.096*(j%5)),(1.427*cos(t),1.427*sin(t),.234),
                    (1.257*cos(t),1.257*sin(t),2.944),.306,.086)
        for h in (.398,.733,1.628,2.342,2.756):
            ring(a,91,SHINGLE,(.0,.0,h),1.523-.061*h,.091,28)
        a.drum(87,ASH,.0,.0,2.93,1.258,.086,22)
        a.drum(91,BRONZE,.0,-.464,3.017,.438,.079,16)
        a.pole(90,BRONZE,(.0,-1.337,.997),(.0,-1.834,.997),.109)
        a.drum(90,BRASS,.0,-1.839,.859,.093,.337)
        a.pole(87,NUT,(-.169,-1.844,1.203),(.169,-1.844,1.203),.043)
        return a
    solid(q,'fermenting',make,x,y,.0,scale=(scale,)*3)

def fruitworks(q,site,n,number):
    floor_patch(q,-5.591,12.836,19.342,25.672,80,BLOCK)
    kingpost(q,-7.698,15.593,12.214,16.012,4.424,2.427,3,ASH,SHED_RED)
    for j in range(3):
        fermenter(q,-11.285+3.711*j,20.481)
        hamper(q,-11.334+3.716*j,18.486,.027,1+j)
        cider_press(q,-12.138+j*3.263,10.079)
    for j in range(4):barrel(q,-12.324+j*.836,14.503,j%3,.229*j,.028,dry=True)
    market_table(q,-4.194,15.275,-pi*.5,(0,0,0,1),0,True)
    for row in range(4):
        for col in range(3):
            x=6.125+4.161*col;y=4.236+5.779*row
            pin(q,n,x,y,'Pear',.737+.051*((row+col)%3),.0,1.096)
            thicket(q,n,x,y,1.186,number=5)
            if row==2:hamper(q,x-.994,y-1.012,.0,1)
    cart_base(q,1.544,18.542,3,-.194,True)
    sit(q,1.72,6.417,-pi*.5)
    outside_light(q,2.373,10.917,0)
    outside_light(q,-11.253,4.655,0)
    notice(q,number,'梨丘榨造院','青梨园 · 木桶熟成',-4.417,2.117,.164,1)
    route(q,'cider',[(0.,.0),(0.,5.717),(-7.275,6.024),(-7.185,12.545),(-6.852,16.293),
        (-7.471,17.382),(-2.942,17.283),(-.33,16.87)])
    route(q,'pears',[(0.,2.7),(4.027,1.357),(8.43,1.238),(8.25,23.126),(12.218,23.423),(12.361,6.883)])
    yard_shots(q,site,'pears',(-3.248,6.241,131.,-5.),(-8.111,16.793,96.,7.),9.716)

def flat_bridge(q,x,y,w=3.07,d=4.93,yaw=.0):
    def build():
        # A continuous profile avoids a near-vertical end cap on the
        # timber ramps precisely at the abutments.
        a=top(88,CEDAR,w,[(-d*.5-1.621,.026),(-d*.5,.276),(d*.5,.276),(d*.5+1.621,.026)],False)
        # Short approach ramps at both ends meet the flagstones. Rails
        # run only along the channel so the landing is open to both sides.
        for s in (-1.,1.):
            xx=s*(w*.5-.103)
            a.baluster(87,NUT,(xx,-d*.5,.283),(xx,d*.5,.283),.889,1.455)
            for v in (-1.,1.):
                a.block(81,SLATE,xx,v*(d*.5-.061),.218,.276,.314,.552)
                a.block(87,ASH,xx,v*(d*.5-.061),.83,.17,.16,.983)
                a.block(-90,BRASS,xx,v*(d*.5-.061),1.364,.231,.246,.126)
        a.block(88,CEDAR,.0,.0,.161,w-.013,d-.016,.182)
        n=round(d/.19)
        for i in range(n):a.block(-87,NUT,.0,d*((i+.5)/n-.5),.275,w,.013,.008)
        return a
    solid(q,('sluice',w,d),build,x,y,.0,yaw)

def canal(q,site,n,number):
    # A raised irrigation run, independent of the navigable river.
    floor_patch(q,.0,5.192,29.736,10.372,80,MORTAR)
    floor_patch(q,.0,19.969,29.736,11.62,80,SCORIA)
    a=Shape()
    a.block(-108,SHALLOWS,.0,12.27,.079,30.09,3.793,.051)
    for s in (-1.,1.):
        y=12.27+1.819*s
        a.block(81,STONE,s*15.034,12.27,.109,.328,3.926,.298)
        pos=-15.161
        for mid in (-10.647,.0,10.647,16.81):
            right=mid-1.55
            a.block(81,SLATE,(pos+right)*.5,y,.107,right-pos,.277,.266)
            if right-pos>2.8:
                a.baluster(87,NUT,(pos+.179,y,.234),(right-.179,y,.234),.925,1.878)
            pos=mid+1.55
    q.put(a)
    for xx in (-10.647,.0,10.647):flat_bridge(q,xx,12.27)
    for group in range(2):
        y=6.861 if group==0 else 18.372
        for i in range(4):
            x=(i-1.5)*4.484
            palette=(i+group*2)%5
            striped_cover(q,x,y,pi if group else .0,palette)
            goods=((6,8),(0,1,4),(7,5,2),(4,3),(1,1,3),(0,4),(6,6),(7,5))[group*4+i]
            market_table(q,x,y,pi if group else .0,goods,(i+2)%4,i%3==0)
    for s in (-1.,1.):
        cart_base(q,s*13.217,4.184,2,s*.37,True)
        sit(q,s*12.422,22.639,pi)
        thicket(q,n,s*16.167,17.621,1.179,'Willow')
        outside_light(q,s*9.618,2.31,0)
        outside_light(q,s*9.618,23.47,0)
    notice(q,number,'芦浦三桥圩','早菜 · 渔获 · 南北干货',3.67,1.585,-.126,1)
    # Use the outer crossings as the main circulation loop. Inner gap
    # between the awning posts is reserved for the footpath.
    for s in (-1.,1.):
        span=[(8.19,.025),(9.805,.277),(14.735,.277),(16.36,.025)]
        x=s*10.647
        q.checkpath('ford26_'+str(int(s)),[(.0,.0,.024),(.0,3.31,.024),(x,3.68,.024),
            *((x,u,h) for u,h in span),(x,21.541,.024),(.0,21.676,.024),
            *((.0,u,h) for u,h in reversed(span)),(.0,3.36,.024)])
    yard_shots(q,site,'ford',(-10.673,10.746,33.,-8.),(.0,22.199,-40.,-7.),8.633)

def silo(q,x,y,h):
    # Curved section grain bin with rib bands, a shallow conical cap,
    # a discharge boot and an external ladder cage.
    def shell():
        a=Shape()
        a.drum(81,SLATE,.0,.0,.0,2.687,.473,24)
        for i in range(8):
            t=i*pi/4
            xx=1.895*cos(t);yy=1.895*sin(t)
            a.block(91,SHINGLE,xx,yy,1.269,.219,.237,1.984,t)
        a.drum(92,ZINC,.0,.0,.718,.457,1.481,24,top=2.148)
        a.drum(92,MIST,.0,.0,2.199,2.139,h,28)
        a.drum(92,SHED_RED,.0,.0,h+2.182,2.36,1.259,28,top=.348)
        a.drum(91,CHAR,.0,.0,h+3.388,.372,.269,14)
        for z in np.arange(2.311,h+2.135,.519):ring(a,91,ZINC,(.0,.0,z),2.14,.044,28)
        for s in (-1.,1.):
            a.block(91,CHAR,.274*s,-2.402,1.611+.5*h,.068,.087,h+2.509)
            for j in range(5):a.block(91,SHINGLE,.278*s,-2.18,.71+(h+1.264)*j/4,.059,.538,.057)
        for z in np.arange(.704,h+2.494,.314):
            a.pole(91,POST,(-.289,-2.401,z),(.291,-2.401,z),.029,n=6)
        for z in np.arange(3.317,h+2.447,.87):
            ring(a,91,ZINC,(.0,-2.47,z),.453,.043,10,alpha=pi,angle=pi)
        return a
    solid(q,('silo',h),shell,x,y,reuse=True)

def granary(q,site,n,number):
    floor_patch(q,.0,12.941,30.973,25.873,81,MORTAR)
    for i in range(3):
        silo(q,-11.225+6.325*i,19.607,10.179)
        silo(q,-11.225+6.325*i,9.181,7.126)
    a=Shape()
    for y,z in ((9.181,12.014),(19.607,15.067)):
        a.block(91,SHINGLE,-4.9,y,z,14.692,1.346,.209)
        for v in (-1.,1.):a.baluster(91,ZINC,(-12.24,y+v*.619,z+.082),(2.43,y+v*.619,z+.082),1.09)
        for x in (-11.225,-4.90,1.425):a.drum(91,SLATE,x,y,z-.981,.274,1.167,10)
    a.strut(91,SHED_RED,(-4.941,9.18,12.31),(-4.941,19.707,15.321),.929,.666)
    q.pair(a,a)
    rail_run(q,10.052,12.975,25.858,gauge=1.435)
    for i in range(3):rail_truck(q,10.052,6.827+i*5.317,2,gauge=1.435)
    for i in range(2):
        cart_base(q,13.893,7.658+8.77*i,3,.071,True)
        outside_light(q,6.885,7.577+8.751*i)
    notice(q,number,'丰仓六筒库','收粮站 · 装卸支线',-4.155,1.816,.122,1)
    thicket(q,n,-15.931,3.685,1.307,'Poplar',6)
    route(q,'bin',[(0.,0.),(.0,3.23),(5.534,3.487),(5.769,13.573),
                       (-9.096,13.807),(-8.091,14.394),(5.786,14.752),(5.734,23.517),(-13.931,23.982)])
    yard_shots(q,site,'silo',(7.113,1.359,130.,22.),(6.241,13.753,-27.,1.),14.39)


def basket(q,x,y,yaw=.0,public=True):
    def fixture():
        a=Shape()
        a.block(81,SLATE,.0,.0,.209,.641,.786,.431)
        a.block(91,POST,.0,.0,1.748,.174,.211,3.312)
        a.strut(91,POST,(.0,.0,2.469),(.0,-1.111,3.251),.156,.149)
        a.block(91,POST,.0,-.592,3.298,.137,1.13,.172)
        a.block(89,PAPER,.0,-1.149,3.491,1.845,.092,1.104)
        for s in (-1,1):
            for u,v in ((.85,.487),(.295,.213)):
                z=3.491 if u>.6 else 3.331
                a.block(-91,HULL,.0,-1.206,z+v*s,2*u+.033,.023,.033)
                a.block(-91,HULL,u*s,-1.206,z,.033,.023,2*v)
        a.block(91,SAFETY,.0,-1.347,3.062,.174,.327,.088)
        ring(a,91,SAFETY,(.0,-1.633,3.064),.236,.038,20)
        for i in range(12):
            t=pi*i/6
            for s in (-1.,1.):
                a.pole(-96,PAPER,(.236*cos(t),-1.633+.236*sin(t),3.064),
                    (.137*cos(t+.91*s),-1.633+.137*sin(t+.91*s),2.683),.006,n=4,soft=False,cap=False)
        return a
    solid(q,'school_hoop',fixture,x,y,.0,yaw,reuse=public)

def paintcourt(q,x,y,yaw,colour=TEAL):
    t=q.shift(x,y,theta=yaw)
    floor_patch(t,.0,.0,16.673,29.791,86,colour)
    def lines():
        a=Shape()
        def stripe(x,y,w,d,h=.039):
            a.block(-91,PAPER,x,y,h,w,d,.013)
        for s in (-1.,1.):
            stripe(7.441*s,.0,.074,27.073)
            stripe(.0,13.49*s,14.93,.089)
            a.block(-86,DENIM,.0,10.726*s,.029,4.882,5.491,.008)
            for side in (-1.,1.):stripe(2.435*side,10.722*s,.076,5.573)
            stripe(.0,7.984*s,4.933,.068)
            for side in (-1.,1.):stripe(side*6.451,s*12.451,.076,2.014)
            for r,y in ((6.455,11.451),(1.82,7.984)):
                ring(a,-91,PAPER,(.0,s*y,.043),r,.041,44,alpha=pi if s>0 else .0,angle=pi)
        stripe(.0,.0,14.913,.079)
        ring(a,-91,PAPER,(.0,.0,.043),1.817,.049,40)
        return a
    solid(t,'hard_court',lines)
    for s in (-1.,1.):basket(t,.0,s*13.301,.0 if s>0 else pi)

def lessons(q,site,n,number):
    paintcourt(q,.0,13.23,pi*.5)
    for j in range(3):
        for s in (-1,1):
            sit(q,(3.602+j*2.676)*s,23.071,0.,1)
            sit(q,(5.932+j*2.628)*s,3.23,pi,1)
    for i in range(2):
        s=(-1,1)[i]
        pin(q,n,s*13.339,2.49,'Willow',.682)
        thicket(q,n,s*13.723,23.782,1.79,'Birch')
        outside_light(q,s*10.878,22.816)
    notice(q,number,'柳岸乡校球场','社区开放场地',-3.278,1.24,.072,1)
    route(q,'school',[(0.,0.),(.0,12.713),(-10.134,12.932),(9.472,13.142),
                     (11.544,18.67),(3.327,19.033),(.0,22.486)])
    yard_shots(q,site,'school',(-6.173,8.324,35.,-3.),(9.724,10.49,48.,11.),16.381)

def bird_shelter(q,x,y,z=.0,yaw=.0):
    t=q.shift(x,y,z,yaw)
    def hut():
        a=Shape()
        for s in (-1.,1.):
            for j in (-1.,1.):
                a.block(87,NUT,3.893*s,2.131*j,1.433,.247,.23,2.921)
                a.strut(87,CEDAR,(3.9*s,2.151*j,2.073),(3.189*s,2.166*j,2.712),.146)
            a.block(87,ASH,.0,2.144*s,2.722,8.377,.19,.241)
            a.block(87,NUT,3.873*s,.0,2.702,.199,4.863,.181)
            for i in range(16):
                h=.093+.164*i
                if i in (7,8,9,10):continue
                c=tone(ASH,.632+.072*(i%4))
                a.block(87,c,3.839*s,.0,h,.147,4.332,.156)
                a.block(87,c,2.531*s,-2.227,h,2.687,.149,.154)
            a.strut(86,BRAID,(.0,.0,4.157),(.0,s*3.146,2.735),9.11,.224)
            for j in range(8):
                v=3.112*(j+.61)/8
                a.block(-87,NUT,.0,v*s,4.018-v*.45,8.679,.068,.084)
        for j in range(16):
            if j in (7,8,9,10):continue
            a.block(88,tone(CEDAR,.76+.061*(j%4)),.0,2.121,.093+.164*j,7.822,.161,.157)
        for j in range(5):
            a.block(87,NUT,1.47*(j-2),2.062,1.454,.118,.227,1.168)
        a.block(88,CEDAR,.0,1.919,1.126,7.74,.427,.161)
        for s in (-1.,1.):
            a.block(88,NUT,3.634*s,.0,1.126,.397,3.859,.148)
        return a
    solid(t,'bird_hut',hut,reuse=True)
    for s in (-1.,1.):sit(t,1.628*s,.784,pi,0,True)

def wetlands(q,site,n,number):
    # No collision on the water sheet. The deck is above a separate bed
    # of reeds. Walking off the deck leaves a shallow walkable edge.
    from walklinks import top
    a=Shape()
    a.block(-108,RIVER,.0,14.087,.038,29.086,18.14,.04)
    for s in (-1.,1.):
        a.block(81,SCORIA,s*14.782,14.074,.087,.547,18.817,.22)
        a.block(81,SCORIA,.0,14.074+s*9.134,.089,29.17,.294,.242)
    q.put(a)
    t=top(88,CEDAR,3.186,[(-.052,.002),(.318,.011),(5.84,.787),(14.25,.787)],False)
    q.put(t)
    q.parcel(.0,7.14,3.2,14.394,1)
    floor_patch(q,.0,17.44,10.119,6.381,88,CEDAR,h=.787)
    a=Shape()
    for s in (-1.,1.):
        x=1.531*s
        a.baluster(87,NUT,(x,.062,.031),(x,5.847,.789),.917)
        a.baluster(87,NUT,(x,5.847,.789),(x,14.32,.789),.917)
        for y in np.arange(2.,14.55,2.297):
            a.drum(87,NUT,x,y,-.259,.127,.316+min(.786,.042+.13*y),8)
        for y in (14.599,17.584,20.364):
            a.drum(87,NUT,s*4.724,y,-.221,.174,.869,9)
        a.baluster(87,NUT,(1.543*s,14.351,.779),(4.986*s,14.352,.778),.907)
        a.baluster(87,NUT,(4.986*s,14.353,.78),(4.984*s,20.571,.78),.907)
    a.baluster(87,NUT,(-4.993,20.593,.779),(4.975,20.593,.779),.88)
    q.put(a)
    bird_shelter(q,.0,17.566,.787)
    for j in range(7):
        for s in (-1.,1.):
            thicket(q,n,s*(9.684+2.728*sin(j*3.223)),7.116+2.194*j,2.174,number=13,z=.0,seed=j)
            if j%3==0:pin(q,n,15.974*s,5.073+3.077*j,'Willow',.717)
    notice(q,number,'白苇泽观测栈道','苇塘 · 隐蔽观鸟窗',3.832,2.214,-.077,1)
    q.checkpath('hide29',[(0.,.0,.035),(.0,5.87,.79),(.0,15.631,.79),
                      (.0,18.681,.79),(.0,17.226,.79),(2.781,17.179,.79)])
    yard_shots(q,site,'reeds',(-5.643,2.523,73.,3.),(-6.844,3.857,65.,3.),8.61)
    q.shot('boardwalk29',.0,6.486,.787,89.,1.,hour=8.72)
    q.shot('hide29',-.063,17.77,.735,89.,-4.,hour=7.4)

def salt_silo(q,x,y,yaw,grade=0):
    # Irregular ring mesh for the crust; the shoulders use flatter normals.
    def pile():
        a=Shape()
        rng=np.random.default_rng(52+grade)
        rows=[]
        for r,h in ((2.42,-.047),(1.88,.391),(1.034,1.134),(.436,1.551),(.079,1.662)):
            row=[]
            for j in range(15):
                u=2*pi*j/15
                v=r*rng.uniform(.885,1.061)
                row.append((v*cos(u),.779*v*sin(u),h+rng.uniform(-.056,.047)))
            rows.append(row)
        for u,v in zip(rows,rows[1:]):
            for j in range(15):
                i=(j+1)%15
                a.face(86,tone(CREAM,rng.uniform(.839,1.106)),[u[j],u[i],v[i],v[j]])
        a.face(86,WHITE,rows[-1])
        return a
    solid(q,('salt_heap',grade),pile,x,y,.0,yaw)

def saltern(q,site,n,number):
    spur(q,24.842,3.372,80,STONE)
    for i in range(3):
        for s in (-1.,1.):
            x=8.799*s;y=5.628+i*7.021
            if s<0. and i>0:
                floor_patch(q,x,y,12.248,7.021,80,SCORIA)
                continue
            a=Shape()
            a.block(-108,GLAZE if i==0 else MIST,.0,.0,.172,11.52,5.537,.023)
            for v in (-1.,1.):
                a.block(81,STONE,5.82*v,.0,.148,.246,5.78,.381)
                a.block(81,BLOCK,.0,2.817*v,.143,11.438,.218,.373)
                a.block(-87,NUT,5.627*v,.0,.373,.683,.158,.169)
            for j in range(4):a.block(81,PAVERS,.0,(j-1.5)*1.097,.105,11.467,.114,.291)
            q.put(a,x,y)
    kingpost(q,-9.741,16.378,8.521,11.074,3.215,1.712,3,NUT,SHINGLE)
    for i in range(2):salt_silo(q,-10.93,13.882+i*4.131,.17*i,i)
    cart_base(q,-4.142,17.753,2,-.13,True)
    a=Shape()
    for i in range(5):
        x=-13.374+i*.821
        a.pole(87,NUT,(x,.0,.184),(x,.544,2.5),.038,n=8)
        a.block(88,ASH,x,.0,.137,.724,.144,.211)
    a.block(87,NUT,-11.689,.431,1.829,4.756,.143,.186)
    for s in (-1.,1.):a.block(87,NUT,-11.689+2.075*s,.439,1.015,.156,.172,2.096)
    q.put(a,.0,22.268)
    for s in (-1,1):thicket(q,n,15.384*s,22.275,1.431,'Bay')
    notice(q,number,'潮田收盐坪','蒸发池 · 盐耙架 · 收仓',-4.488,1.465,.062,1)
    route(q,'brine',[(0.,0.),(.0,9.218),(-7.256,9.421),(-7.337,11.323),(-7.374,18.994),
                     (-7.276,20.36),(-3.856,21.218),(.0,20.823),(.0,16.069),(14.971,16.156)])
    yard_shots(q,site,'salt',(-4.817,10.437,136.,-5.),(1.439,4.05,44.,-11.),15.052)


def sail_frame(q,x,y,width,height,angle,design):
    # Slightly bellied fabric panels are sleeved onto steel crossbars.
    # Actual edge curves, different seam and rope positions, small reef tabs.
    def make():
        a=Shape()
        colours=(RIVER,SHED_RED,OCHRE,DENIM)
        for s in (-1.,1.):
            xx=width*.5*s
            a.block(81,MORTAR,xx,.0,.208,.576,.571,.512)
            a.drum(91,POST,xx,.0,.349,.087,height+.35,9,top=.056)
            a.strut(91,SHINGLE,(xx,.0,height*.544),(xx,1.139,.0),.105,.11)
            a.drum(91,BRONZE,xx,.0,height+.398,.114,.138,9)
        a.pole(91,POST,(-width*.5,.0,height+.378),(width*.5,.0,height+.378),.051,n=9)
        def point(i,j):
            v=j/7.;f=i/10.
            u=(-.5+f)*(.407+.591*v) if design%2 else f*(1.-.864*v)-.5
            x=(width-.413)*u
            return (x,.41*sin(f*pi)*sin(v*pi)+.12*sin(f*2*pi+.239*v),
                    .388+(height-.137)*v-.188*sin(f*pi))
        start=a.start(-96)
        for j in range(7):
            for i in range(10):
                pts=(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1))
                c=colours[design%4] if i in (0,9) or (j==5 and design%2) else tone(SALT,.888+.061*(i%3))
                a.face(-96,c,pts);a.face(-96,c,pts[::-1])
        a.curve(-96,start,.81)
        for i in (0,10):
            for j in range(7):
                a.pole(-87,NUT,point(i,j),point(i,j+1),.021,n=6,cap=False)
            a.strut(-87,BRAID,point(i,0),((i/10.-.5)*width,.0,.521),.025)
        for i in range(0,11,2):
            p=point(i,7)
            a.strut(-87,BRAID,p,(p[0],.0,height+.399),.026)
        return a
    solid(q,('sailcloth',width,height,design),make,x,y,.0,angle,reuse=True)

def yardage(q,site,n,number):
    floor_patch(q,-5.837,12.823,16.117,25.646,81,STONE)
    floor_patch(q,9.327,9.99,14.211,4.662,88,CEDAR)
    for i in range(3):sail_frame(q,-8.751,5.912+i*8.349,8.881,5.157+.774*i,.091*i,i)
    for i in range(2):sail_frame(q,9.969,15.07+i*6.996,9.882,4.913,-.119,3-i)
    kingpost(q,10.741,10.171,9.137,4.214,3.1,1.057,1,NUT,TEAL)
    table(q,9.366,10.741,style=1,dry=True)
    table(q,12.493,10.741,style=1,dry=True)
    a=Shape()
    for j in range(5):
        x=9.65+.729*j
        a.pole(96,(CREAM,SAFETY,TEAL,POST,SALT)[j],(x,10.231,1.061),(x,11.241,1.061),.194,n=12)
        a.pole(-87,NUT,(x,10.16,1.061),(x,11.336,1.061),.049,n=8)
    q.put(a,dry=True)
    cart_base(q,4.094,15.712,3,-.213)
    thicket(q,n,-14.696,15.163,1.333,'Willow')
    thicket(q,n,13.884,3.754,2.179,'Birch')
    notice(q,number,'雁翎试帆架','篷帆 · 索具 · 整布台',-4.574,1.759,.218,1)
    route(q,'sails',[(0.,0.),(.0,9.969),(-11.822,9.827),(-1.826,10.349),(-1.95,17.465),(-10.213,18.863)])
    route(q,'canvas',[(0.,9.639),(13.461,9.372),(14.635,8.977)])
    yard_shots(q,site,'cloth',(-.166,5.416,117.,12.),(7.138,8.638,35.,-7.),16.421)

def shell_beds(q,site,n,number):
    floor_patch(q,.0,12.931,29.416,25.862,88,CEDAR)
    kingpost(q,8.738,17.27,9.619,12.949,3.451,1.426,3,NUT,SHED_RED)
    for j in range(4):
        y=4.391+j*5.371
        if j<3:basin(q,-9.997,y,.0,18,4.517,.91)
        for i in range(3):
            xx=-5.972+i*1.164
            lobster_pot(q,xx,y,.036,.042*i,(i+j)%3)
            if i<2:lobster_pot(q,xx,y+.827,.036,.047*j,j%3)
    market_table(q,6.414,17.081,pi*.5,(8,6),2,True)
    for i in range(2):
        xx=10.207
        y=13.417+i*4.484
        table(q,xx,y,pi*.5,style=0,dry=True)
        for j in range(4):fruit_tray(q,xx,y+(j-1.5)*.796,.864,8,pi*.5,dry=True)
    paddles(q,6.721,22.491)
    clinker(q,8.771,5.93,.031,pi*.5,3)
    for s in (-1.,1.):
        sit(q,s*1.99,9.72,-s*pi*.5,1)
        outside_light(q,s*2.044,19.812,0)
        thicket(q,n,s*15.997,16.866,.922,'Pine')
    notice(q,number,'筛贝养蚝院','分选长案 · 贝笼 · 暂养池',3.93,2.089,-.237,1)
    route(q,'oysters',[(0.,.0),(.0,7.271),(-6.17,7.335),(-7.024,8.91),(-6.979,16.992),(-3.418,18.129)])
    route(q,'shell',[(.0,9.26),(.0,13.883),(8.283,13.822),(8.216,20.676),(2.899,21.012)])
    yard_shots(q,site,'oyster',(-1.482,4.711,136.,-7.),(3.619,12.828,44.,-8.),10.356)

PLAIN={23:pasture,24:threshing,25:fruitworks,26:canal,27:granary,
       28:lessons,29:wetlands,30:saltern,56:yardage,57:shell_beds}

