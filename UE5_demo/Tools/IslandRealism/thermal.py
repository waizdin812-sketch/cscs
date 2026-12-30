"""Two old glass halls, at the airport and the thermal shore.
Retain both entrance hinges, all storeys and the original car approaches.
"""
from stonework import *
import cangquan,steam

LACQUER=(.193,.064,.039)
CEDAR=(.389,.209,.086)
JUTE=(.657,.484,.216)
BASALT=(.184,.167,.146)
PINE=(.036,.099,.068)
ENAMEL=(.022,.126,.124)
TEAL=(.059,.257,.246)

@lru_cache(maxsize=6)
def screen(length,style):
    g,b,d=Mesh(),Mesh(),Mesh()
    n=round(length/1.867)
    step=length/n
    h=(1.868,1.176,2.264)[style]
    c=(WOOD,PINE,LACQUER)[style]
    for i in range(n+1):
        x=i*step-length*.5
        box(g,0,STONE,x,.0,.151,.314,.307,.384)
        box(g,6,c,x,.0,h*.5+.198,.146,.151,h-.206)
        box(b,68,BRONZE,x,.0,h+.114,.188,.212,.063)
        if (i+1)%3==0 and style!=1:
            box(b,67,BULB,x,.0,h+.344,.244,.217,.384)
            box(b,68,INK,x,.0,h+.542,.329,.304,.064)
            for j in (-1,1):
                for k in (-1,1):box(d,68,SLATE,x+j*.116,k*.101,h+.357,.027,.026,.393)
        if i==n:break
        x+=step*.5
        for z in (.303,h-.143):
            box(g,6,c,x,.0,z,step,.109,.111)
        if style==1:
            for z in (.463,.659,.848):box(b,68,BRONZE,x,.0,z,step,.025,.026)
            continue
        # Split slats alternate, with small sight lines on the garden side.
        for j in range(13):
            u=x+step*((j+.5)/13-.5)
            tone=tint((CEDAR,JUTE,WOOD)[style],.961+.221*sin(17.312*u))
            box(b,4,tone,u,-.084+.171*(j%2),h*.5+.092,step/13-.013,.048,h-.168)
            if j%2==0:
                for z in (.303,h-.143):box(d,68,INK,u,-.112,z,.018,.013,.018)
        box(g,6,c,x,.0,h,step,.279,.088)
    # The screen is an obstacle even between slats. The lower two
    # rails give the player the same clearance as the navigation mask.
    return g,b,d

def wall(s,length,style):
    g,b,d=screen(length,style)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    footprint(s,.0,.0,length+.12,.414,0)

@lru_cache(maxsize=8)
def riverstone(i):
    """Dark, jointed, water-smoothed boulders. Each contour has a lean."""
    rng=np.random.default_rng(15410+i)
    g=Mesh()
    n=7+i%4
    a=[2*pi*(j+rng.uniform(-.27,.26))/n for j in range(n)]
    r=rng.uniform(.82,1.134,n)
    colour=tint(BASALT,.73+.447*rng.random())
    prev=None
    for h,rad,v in ((-.241,.794,.587),(.064,1.,.71),(.347,.913,.86),(.571,.68,1.107),(.654,.326,1.213)):
        row=[]
        for j in range(n):
            q=rad*r[j]*rng.uniform(.95,1.048)
            x,y=cos(a[j])*q,sin(a[j])*q
            row.append((x*.713+.159*h,y*.563-.087*h,h+.111*x+rng.uniform(-.038,.06)))
        if prev:
            for j in range(n):
                k=(j+1)%n
                c=tint(colour,v*rng.uniform(.902,1.067))
                g.face(0,c,[prev[j],prev[k],row[k],row[j]])
        prev=row
    g.face(0,tint(colour,1.211),prev,normal=(.0,.0,1.))
    return g

def bath(s):
    """Limestone backing behind an irregular waterline. The dry entry
    descends into the water on submerged steps, clear of the boulders.
    """
    g,b,d=Mesh(),Mesh(),Mesh()
    n=48
    def edge(j,h,slack=.0):
        a=2.*pi*j/n
        r=1.+.113*sin(3*a+.373)+.062*cos(5*a+.414)
        return ((3.187*r+slack)*cos(a),(3.731*r+slack)*sin(a),h)
    for j in range(n):
        k=j+1
        a=edge(j,.051);u=edge(k,.051)
        g.face(22,TEAL,[(.0,.0,.051),a,u],normal=(.0,.0,1.))
        b.face(73,(.134,.379,.347),[(.0,.0,.379),edge(j,.379),edge(k,.379)],normal=(.0,.0,1.))
        for h,cap,r,w in ((.0,.443,.0,.0),(.443,.517,.0,.047),(.517,.478,.047,.583),(.478,-.097,.583,.591)):
            g.face(0,SLATE,[edge(j,h,r),edge(j,cap,w),edge(k,cap,w),edge(k,h,r)])
        x,y,_=edge(j,.471,.311)
        if y<.0 and abs(x)<1.773:continue
        t=s.sub(x,y,.303+.121*cos(3.223*j),2.*pi*j/n+pi*.5)
        t.put(riverstone(j%8),10,True)
        if (j+2)%5==0:
            s.plant((3,16,6)[j%3],x*1.134,y*1.164,.01,.793,j*1.91,1)
    # A level stepping-stone bridge crosses the curved coping.
    y=edge(36,.0)[1]
    for a in (-1,1):
        for i in range(4):
            yy=y-.296+a*(.584+.306*i)
            h=(4-i)*.128+.009
            box(g,38,STONE,.0,yy,h*.5,2.069,.324,h)
            box(d,68,BRONZE,.0,yy+a*.15,h-.012,2.04,.019,.034)
        x=a*.961
        for dy,h in ((-1.862,.987),(-.292,1.472),(1.221,.988)):
            tube(g,68,BRONZE,(x,y+dy,.028),(x,y+dy,h),.032,8)
        for dy,h in ((-1.862,.987),(1.221,.988)):
            tube(g,68,BRONZE,(x,y+dy,h),(x,y-.292,1.472),.034,8)
    box(g,38,STONE,.0,y-.296,.261,2.071,.91,.522)
    # Timber flume supported on two bronze straps.
    x,y,_=edge(12,.0)
    for a in (-1,1):
        box(g,6,WOOD,x+.374*a,y+.521,.896,.159,.183,1.844)
        box(b,4,CEDAR,x+.259*a,y-.158,1.566,.065,2.07,.327)
        for j in range(3):box(d,68,BRONZE,x+.264*a,y-.973+.631*j,1.566,.086,.053,.341)
    box(g,4,WOOD,x,y-.127,1.424,.491,2.026,.131)
    box(g,6,WOOD,x,y+.514,1.309,1.091,.133,.183)
    # Broad overfall. The arc narrows at first as it accelerates, then
    # splits at the two edges. The spray uses the moving foam material.
    def fall(u,v,offset=.0):
        spread=.223-.031*v+.091*v*v+.011*v*sin(u*13.42+v*5.)
        return (x+u*spread+.017*sin(6.*v+u*3.14)*v,
                y-1.191-v*(.387+.067*sin(u*6.37)+.03*sin(u*13.91+v*2.65))+offset,
                1.554-1.212*v*v+.008*cos(u*14.37+v*4.827))
    for i in range(11):
        for j in range(9):
            uv=[((i+a)/11.,(j+c)/9.)for a,c in ((0,0),(1,0),(1,1),(0,1))]
            pts=[fall(u*2.-1.,v)for u,v in uv]
            b.face(73,IVORY,pts,uv)
            b.face(74,(.697,.82,1.),[fall(u*2.-1.,v,-.012)for u,v in uv],uv)
    for i in range(8):
        u=(-1. if i%2 else 1.)*(1.021+.038*i)
        for j in range(8):
            if i>1 and (j*3+i*5)%7<2:continue
            a,b1=j/8.,(j+1)/8.
            tube(d,73,IVORY,fall(u,a),fall(u,b1),.016 if i<2 else .008,5,.01)
    steam.froth(s.sub(x,y-1.714,.394,pi),1.459,1.104,amount=.571,throw=.168)
    steam.jet(s.sub(x,y-1.611,.409),.444,1.023,.154,.032,-.129,.836,3)
    for j in range(5):
        a=2.41*j
        steam.jet(s.sub(1.841*cos(a),2.07*sin(a),.403,a),1.217+.376*sin(a),2.168,.191,.42,-.167,.373,3)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    footprint(s,.0,.0,8.411,9.71,0)
    footprint(s,.0,-2.392,1.067,6.842,2)
    sound(s,'Basin',.0,y-1.412,1.061,20.721,.409,5.71,pitch=.881)
    sound(s,'Steam',-1.421,-1.163,.561,12.667,.283,3.992,pitch=1.069)
    measured_path(s,'guild_shallow_bath',[(.0,-6.67,.0),(.0,edge(36,.0)[1]-1.919,.0),
              (.0,edge(36,.0)[1]-.293,.522),(.0,edge(36,.0)[1]+1.321,.051),(.0,-1.116,.051)],True)

@lru_cache(maxsize=3)
def cedar_gate(colour):
    g,b,d=Mesh(),Mesh(),Mesh()
    for sign in (-1,1):
        x=sign*1.961
        box(g,0,BASALT,x,.0,.192,.674,.718,.453)
        for u in (x-.202,x+.202):
            box(g,4,colour,u,.0,1.946,.223,.411,3.342)
            for z in (.471,.57,2.612,3.293):
                box(b,68,BRONZE,u,.0,z,.246,.443,.084)
        box(g,6,WOOD,x,.0,2.921,.883,1.862,.267)
        for i in (-1,1):
            b.beam(6,colour,(x,.0,2.147),(x,.811*i,2.876),.169,.191,(1.,0.,0.))
        x*=.721
        tube(b,68,INK,(x,.0,2.331),(x,.0,3.065),.029,5)
        tube(b,67,BULB,(x,.0,2.041),(x,.0,2.593),.216,12)
        for z in (2.018,2.168,2.442,2.581):
            tube(d,68,BRONZE,(x,.0,z),(x,.0,z+.031),.229,12)
    for j in range(3):
        box(g,6,colour,.0,(j-1)*.764,3.176,5.777,.171,.289)
    for j in range(21):
        x=(j-10)*.261
        box(b,4,WOOD,x,.0,3.422,.121,2.241,.193)
        box(d,68,BRONZE,x,-1.116,3.422,.133,.06,.218)
    box(g,68,BASALT,.0,.0,3.621,5.718,2.317,.218)
    box(b,68,BRONZE,.0,-1.166,3.634,5.819,.061,.118)
    return g,b,d

def gate(s,title,secondary,style):
    g,b,d=cedar_gate((WOOD,LACQUER,PINE)[style])
    s.put(g,10,True);s.put(b,11);s.put(d,3)
    named(s.sub(.0,-1.181,3.113),title,3.222,.877,('#603d21','#581e19','#113635')[style],
          second=secondary,style='plain',material=68,kind=11)
    for side in (-1,1):footprint(s,side*1.961,.0,.906,.723,0)

def shore(s):
    """Garden to seaward, single filtered entrance and dry promenade."""
    import heritage
    yards.jointed(s,-23.488,17.218,14.751,39.551,52,SLATE,.014,1.106)
    wall(s.sub(-30.682,17.916,.015,pi*.5),36.483,1)
    wall(s.sub(-26.377,36.289,.015),8.751,0)
    wall(s.sub(-27.342,-.289,.016),6.707,0)
    wall(s.sub(-17.143,-.289,.015),2.282,2)
    gate(s.sub(-21.136,-.291,.015),'明 湾   /   露 天 汤 庭','STONE SPRINGS    07 – 23',1)
    curbgarden.bed(s.sub(-27.893,1.861,.013),4.773,2.793,7736,.361,1,3)
    curbgarden.bed(s.sub(-17.727,3.517,.013,pi*.5),5.513,1.928,7791,.428,1,0)
    lamp(s.sub(-24.438,.852,.016),1,.861)
    g,b=cangquan.dressing(1)
    for j in range(2):
        t=s.sub(-29.884,6.813+j*4.797,.015,pi*.5)
        t.put(g,10,True);t.put(b,1)
        footprint(t,.0,.0,4.792,.951,0)
    named(s.sub(-29.289,9.276,2.253,pi*.5),'更 衣  /  寄 存',2.992,.627,'#613a27',material=68)
    spot(s,-28.437,7.381,-177.,-1,.037,(9,17))
    bath(s.sub(-23.716,12.552,.013))
    curbgarden.bed(s.sub(-25.442,18.458,.014),7.163,1.553,7792,.361,1,2)
    for j in range(3):
        g,d=cangquan.lounger(j)
        t=s.sub(-18.238,10.237+j*1.681,.015,-pi*.5+.154)
        t.put(g,10,True);t.put(d,1)
        footprint(t,.0,.0,1.015,2.146,0)
    curbgarden.bed(s.sub(-17.908,18.219,.014,pi*.5),3.228,1.71,7793,.472,0,2)
    lamp(s.sub(-21.273,18.656,.014),0,.848)
    curbgarden.shade(s.sub(-23.438,29.179,.017,pi*.5),3,0)
    for j in range(3):
        for side in (-1,1):
            x=-23.438+side*1.461
            publicworks.bench(s.sub(x,25.23+j*3.91,.021,-side*pi*.5),1+j,int((j==0 or side==-1)and j!=1))
    for j in range(3):
        x=-28.341+.437*sin(j*1.772)
        curbgarden.bed(s.sub(x,22.163+5.649*j,.013,pi*.5),4.871,2.794,7733+j,.384,j%2,j)
        if j!=1:lamp(s.sub(x+.847,24.911+5.649*j,.017),0,.876)
    curbgarden.bed(s.sub(-17.771,23.011,.014,pi*.5),5.872,1.751,7795,.531,1,1)
    yards.jointed(s,.0,31.397,32.193,9.904,52,STONE,.008,1.193)
    wall(s.sub(-.576,36.274,.009),39.963,1)
    for i,x in enumerate((-15.021,-3.117,8.791)):
        curbgarden.bed(s.sub(x,34.943,.011),9.215,1.696,7045+i,.354,i%2,1)
        lamp(s.sub(x+5.997,35.282,.011),0,.986)
    for i,x in enumerate((-15.033,-9.831,-4.713,.511,5.776,10.918)):
        yards.patio(s.sub(x,32.211,.012,.191*i),i,(3,0,1,2,1,3)[i])
    walk(s,-19.344,4.089,-19.331,8.321,.039,-1,(8,21))
    walk(s,-22.786,24.417,-22.771,34.27,.045,-1,(9,18))
    walk(s,-19.697,27.731,13.842,27.748,.024,-1,(8,22))
    walk(s,-9.441,29.22,16.863,29.29,.024,-1,(9,21))
    # East entrance to the tea terrace. Keep the old path between
    # passenger drop-off and the main door open on the other side.
    heritage.counters(s.sub(22.497,32.747,-.041,-pi*.5),'明 湾    茶 寮','MINGWAN   ·   TEA HOUSE',1)
    for j in range(3):
        curbgarden.bed(s.sub(28.261,10.161+j*10.241,-.037,pi*.5),8.913,3.983,7683+j,.424,2,j)
        publicworks.bench(s.sub(25.593,9.742+j*10.241,-.039,-pi*.5),j,j%2)
        lamp(s.sub(25.428,14.312+j*10.241,-.038),1,.874)
    for i in range(3):yards.patio(s.sub(21.783,12.763+i*5.391,-.041,.721*i),2,i%3)
    walk(s,18.021,8.677,18.127,28.845,-.029,-1,(8,21))
    sound(s,'Porcelain',18.721,32.641,1.266,17.853,.229,4.51,(8,20),(11.,27.),.892)
    sound(s,'Rustle',-28.13,26.163,1.872,18.742,.184,5.399,pitch=1.043)
    sound(s,'Quay',-39.19,15.77,-2.041,41.056,.192,8.862,pitch=.846)
    measured_path(s,'guild_bathhouse',[(-.104,-3.574,.0),(-19.162,-3.549,.0),(-21.157,-2.326,.0),
         (-21.179,4.919,.017),(-23.716,5.886,.017)],True)
    measured_path(s,'guild_tea_walk',[(-21.319,2.85,.017),(-19.611,5.361,.017),
         (-19.656,7.742,.017),(-18.961,8.753,.017),(-16.541,8.86,.017),(-16.523,15.126,.017),
         (-18.993,15.328,.017),
         (-19.767,16.453,.017),(-19.811,26.973,.017),(-17.812,28.914,.017),
         (17.932,28.973,.017),(18.514,31.818,.0)],True)
    measured_path(s,'guild_tea_bridge',[(-19.515,21.373,.024),(-23.441,21.727,.024),(-23.436,34.772,.027)],True)
    s.scene.stats['spring_gardens']+=1

def doubles(s):
    # The white lines follow the outside dimensions of a 13.4 m doubles
    # badminton court. The net drops by 26 mm at the centre.
    green=(.078,.256,.177)
    blue=(.064,.162,.223)
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,60,blue,.0,.0,-.089,9.724,17.433,.178,omit=(-3,))
    box(b,60,green,.0,.0,.003,6.113,13.408,.008)
    def line(x,y,w,t):box(b,22,PAPER,x,y,.011,w,t,.009,omit=(-3,))
    for side in (-1,1):
        for x in (3.031,2.571):line(side*x,.0,.041,13.402)
        for y in (1.999,5.923,6.682):line(.0,y*side,6.102,.042)
        line(.0,4.345*side,.042,4.704)
        x=3.154*side
        tube(g,68,INK,(x,.0,.013),(x,.0,1.601),.039,9)
        tube(b,68,PAPER,(x,.0,1.017),(x,.0,1.567),.048,9)
        box(g,68,TEAL,x+.176*side,.0,.147,.467,.267,.281)
        for y in (-.181,.181):tube(d,68,INK,(x+.326*side,y-.026,.112),(x+.326*side,y+.026,.112),.105,8)
        for i in range(3):
            t=s.sub(x,side*(4.62+.914*i),.013,.731*i)
            u=Mesh()
            tube(u,4,IVORY,(.0,.0,.009),(.0,.0,.043),.042,9,.059)
            tube(u,22,PAPER,(.0,.0,.045),(.0,.0,.162),.036,9,.067)
            tube(u,68,GOLD,(.0,.0,.049),(.0,.0,.061),.043,8)
            t.put(u,3)
    def at(x):return 1.524+.026*(x/3.15)**2
    for i in range(6):
        x=i*1.05-3.15
        b.beam(22,WHITE,(x,.0,at(x)),(x+1.05,.0,at(x+1.05)),.035,.069)
        for j in range(12):
            z=.087+j*.062
            d.beam(68,INK,(x,.0,at(x)-z),(x+1.05,.0,at(x+1.05)-z),.011,.014)
    for i in range(105):
        x=i*.06-3.12
        box(d,68,SLATE,x,.0,at(x)-.395,.011,.014,.764)
    box(g,68,INK,.0,.0,.766,6.33,.046,.032)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    footprint(s,.0,.0,9.662,17.496,2)
    footprint(s,.0,.0,7.184,.64,0)
    # Spectators and participants taking turns at the side.
    spot(s,1.843,-5.632,143.,-1,.019,(15,20),TALK)
    spot(s,.921,-4.902,-39.,-1,.019,(16,21))
    sound(s,'Practice',1.182,.313,1.076,22.451,.263,4.641,(8,20),(21.,42.),1.223)

@lru_cache(maxsize=2)
def pingpong():
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        y=side*.691
        box(g,68,ENAMEL,.0,y,.722,1.525,1.36,.076)
        box(b,22,IVORY,.0,.681*side,.763,.007,1.348,.011)
        box(b,22,IVORY,.0,1.358*side,.763,1.523,.023,.011)
        x=.763*side
        box(b,22,IVORY,x,.0,.764,.021,2.738,.011)
        box(g,68,INK,x,.0,.827,.071,.078,.232)
        for sx in (-1,1):
            x=sx*.578
            box(g,68,SLATE,x,y,.348,.087,.115,.722)
            box(b,68,TIN,x,y,.039,.143,.167,.052)
            b.beam(68,SLATE,(x,y,.127),(x,y*1.742,.687),.069,.061,(1.,.0,.0))
    box(b,68,INK,.0,.0,.842,1.539,.015,.151)
    box(b,22,PAPER,.0,.0,.917,1.583,.021,.016)
    for i in range(2):
        x,y=((.31,.966),(.52,1.128))[i]
        tube(d,69,CARMINE if i else INK,(x,y,.765),(x,y,.794),.087,11)
        box(d,6,OAK,x-.118,y,.786,.155,.046,.035)
    return g,b,d

def bookstand(t):
    g,b,d=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        x=a*1.348
        box(g,6,WOOD,x,.311,1.074,.149,.723,2.21)
        tube(b,68,BRONZE,(x,.0,1.698),(x,-.468,2.083),.026,7)
    box(g,4,WOOD,.0,.606,1.071,2.661,.163,2.214)
    box(g,68,PINE,.0,.079,2.131,3.078,1.453,.157)
    box(d,67,BULB,.0,-.366,2.052,2.749,.037,.034)
    t.put(g,10,True);t.put(b,1);t.put(d,3)
    shopwares.show(t,'book',12)
    named(t.sub(.0,-.658,2.148),'社 区 漂 流 图 书',2.481,.376,'#194233',material=68,style='plain')

def commons(s):
    import heritage,gardenflats
    yards.jointed(s,-23.675,17.557,14.62,38.581,52,CINDER,-.006,1.208)
    doubles(s.sub(-24.266,13.522,.031))
    for i in range(3):
        curbgarden.bed(s.sub(-30.101,6.384+i*6.717,-.003,pi*.5),6.192,1.534,5361+i,.461,int(i!=1),1)
        publicworks.bench(s.sub(-17.143,6.491+i*7.141,.002,-pi*.5),i,1+(i==1))
        lamp(s.sub(-17.271,9.143+i*7.151,.001),0,.953)
    curbgarden.bed(s.sub(-25.361,1.842,-.004),8.343,2.726,5758,.462,1,1)
    plaque=Mesh()
    for sign in (-1,1):
        box(plaque,68,TEAL,-25.362+1.514*sign,.362,.696,.131,.096,1.39)
    s.put(plaque,10,True)
    named(s.sub(-25.362,.266,1.104),'球 场    /    07 – 21',3.914,.731,'#123735',material=68)
    for i in range(2):
        t=s.sub(-25.767+4.153*i,28.451,.016)
        g,b,d=pingpong()
        t.put(g,10,True);t.put(b,1);t.put(d,3)
        footprint(t,.0,.0,1.719,2.868,0)
        if i==0:
            for a in (-1,1):spot(t,.231*a,-2.144*a,90.*a,-1,.014,(9,17))
    curbgarden.bed(s.sub(-29.712,29.744,-.009,pi*.5),10.861,2.138,5363,.537,2,0)
    gardenflats.cycleport(s.sub(-22.813,34.779,-.006),1)
    walk(s,-18.603,-1.376,-18.635,27.452,.017,-1,(8,20))
    walk(s,-23.962,24.591,-18.486,24.594,.019,-1,(10,18))
    measured_path(s,'guild_commons_court',[(.0,-3.667,.0),(-17.771,-3.688,.0),(-18.647,.061,.012),
         (-18.65,8.433,.019),(-24.71,8.49,.043)],True)
    measured_path(s,'guild_commons_tables',[(-18.643,7.413,.0),(-18.642,24.651,.0),(-23.544,24.624,.0),
         (-23.667,31.62,.0)],True)
    # Open kitchen, book exchange, walk with vine shade and a back garden.
    curbgarden.shade(s.sub(21.141,15.458,.015,pi*.5),5,3)
    yards.jointed(s,21.329,15.511,5.812,20.132,4,OAK,.013,1.947)
    for j in range(4):
        t=s.sub(28.811,4.611+j*8.47,-.045,pi*.5)
        curbgarden.bed(t,7.643,3.29,5512+j,.541,1+j%2,j%3)
        if j in (1,3):
            bookstand(t.sub(.193,2.756,.007,pi))
            spot(t,.161,3.706,-89.,-1,.021,(8,17))
        else:publicworks.bench(t.sub(.8,2.561,.0,pi),2,j%3)
        lamp(t.sub(-2.995,2.511,.0,pi),1,.868)
    for i in range(5):
        y=7.631+i*3.91
        publicworks.bench(s.sub(19.763,y,.022,pi*.5),i,i%3)
        if i%2==0:publicworks.bench(s.sub(22.452,y,.022,-pi*.5),1,int(i!=0))
    walk(s,20.976,3.714,20.891,27.911,.047,-1,(7,21))
    walk(s,24.271,7.396,24.332,29.911,-.019,-1,(9,18))
    sound(s,'Rustle',27.313,15.772,3.792,19.711,.229,3.911)
    sound(s,'Courtyard',-18.627,4.722,1.067,22.631,.202,6.827,(9,20),(16.,37.))
    heritage.counters(s.sub(15.634,33.281,-.035,-pi*.5),'四 季   社 区 厨 房','FAMILY TABLE    ·   8 – 18',1)
    # Bridge the raised seam in the original patio on the way from
    # the kitchen to the bookshelves. The paving continues under the corner.
    # Carry the reading terrace over the old raised kerb at the turn.
    yards.jointed(s,16.427,28.634,7.503,3.486,52,SHELL,.061,1.154)
    yards.jointed(s,-.0,31.432,26.167,10.317,52,SHELL,.005,1.119)
    for j in range(5):
        x=-11.676+j*4.629
        if j!=3:yards.patio(s.sub(x,32.213,.011,.335*j),j,1+j%3)
        curbgarden.bed(s.sub(x,35.468,.011),4.361,1.921,5330+j,.422,j%2,0)
        if j in (0,4):lamp(s.sub(x+2.14,34.476,.009),0,.887)
    curbgarden.drink(s.sub(3.072,33.672,.008))
    walk(s,-15.878,28.277,19.83,28.312,.041,-1,(8,19))
    walk(s,8.759,29.651,-11.672,29.68,.049,-1,(9,14))
    sound(s,'Trays',11.767,31.899,1.132,18.711,.294,4.616,(8,19),pitch=.933)
    measured_path(s,'guild_books',[(.0,-3.674,-.037),(13.842,-3.746,-.03),(20.947,3.052,-.024),
         (21.124,27.279,.028),(19.376,28.577,-.026),(9.616,28.78,.023),
         (-14.149,28.782,.017),(-18.668,28.782,.027)],True)
    s.scene.stats['open_courts']+=1

def estuary(p):
    q=fronts(p)
    if not hasattr(p,'walk_districts'):p.walk_districts=[]
    for key,title in ((180,'空港邻里会所 · 活动中心'),(181,'明湾汤泉会馆')):
        q.call(key,title)
        s=q[key]
        headlands.landing(s.sub(.74,.0,.0,pi*.5),'lobby%d'%key,-3.571,2.217)
        spa=key==181
        p.walk_districts.append(('hotwater' if spa else 'commons',s.sub(.0,7.),(30.9,29.6)))
        bg='#632e21' if spa else '#154041'
        name='明 湾   汤 泉 会 馆' if spa else '空 港   邻 里 会 所'
        named(s.sub(.0,-1.779,3.411),name,6.312,.883,bg,material=68,kind=11)
        for side in (-1,1):
            for i in range(2):
                x=side*(7.697+i*4.037)
                spot(s,x,2.111+.591*i,167.+57.*i,-1,.016,(8+i*3,20),TALK if side<0 else 0)
            walk(s,side*2.579,2.281,side*2.764,9.411,.014,-1,(7,22))
        if spa:shore(s)
        else:commons(s)
    q.write()
