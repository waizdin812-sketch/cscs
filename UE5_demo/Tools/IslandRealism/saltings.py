"""Rong River fisheries. Four inland ponds are excavated in the signed
height field. Their edges, service strips and feed lines all use the
same reference frame. Drying racks face the morning sun on a separate pad.
"""
from workshed import *
import marine,steam,fishing
import tillages,machinery

SLUSH=(.613,.722,.728)
COLD=(.032,.201,.249)
FIR=(.236,.157,.079)
GREY=(.372,.426,.393)
BAIT=(.167,.183,.104)
CORALRED=(.828,.264,.046)
MESH=(.263,.249,.194)
BAMBOO=(.477,.354,.217)
LAKE=(.061,.17,.136)
ROYAL=(.057,.118,.191)

@lru_cache(maxsize=4)
def aerator(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        x=1.463*side
        # Two buoyant skids, a dry motor cowling and separate paddle frames.
        for y in (-.653,.685):
            tube(g,69,COLD,(x,y-.656,.014),(x,y+.656,.014),.191,10)
        for a in (-1,1):
            tube(b,69,COLD,(x,a*1.292,.014),(x,a*1.497,.027),.192,10,.071)
        box(g,68,BRUSH,.0,side*.57,.261,3.146,.111,.143)
        tube(g,68,BRUSH,(x,.0,.493),(.0,.0,.493),.074,8)
        box(b,68,SLATE,x,.0,.313,.187,.213,.472)
    box(g,69,RIVET,.0,.0,.544,.872,1.066,.633)
    box(g,69,COLD,.0,.0,.921,.976,1.176,.234)
    box(b,69,CIDER,.0,.0,1.056,.407,.476,.078)
    for a in (-1,1):
        for j in range(5):box(b,68,FELT,.0,a*.546,.397+j*.082,.689,.045,.041)
    return g,b,d

def paddles():
    g=Mesh()
    for side in (-1,1):
        for a in range(8):
            angle=pi*.25*a
            u,v=sin(angle),cos(angle)
            for x in (.526,1.247):
                tube(g,69,CORALRED,(x*side,.0,.0),(x*side,u*.643,v*.643),.032,6)
            p=np.array([.891*side,u*.532,v*.532])
            dz=np.array([0,u*.101,v*.101])
            g.beam(69,CORALRED,p-dz,p+dz,.776,.084,(1,0,0))
            for j in (-1,1):
                tube(g,68,BRUSH,p+(.319*j,-.049*v,.049*u),p+(.319*j,.049*v,-.049*u),.034,6)
    return g

def pond(t,k):
    h,world,u,v=window(t,(-9.,9.,-14.5,14.5),5.)
    inside=pad(u,v,-8.241,8.241,-13.387,13.387,1.301)
    # Excavate the original terrain even beneath the retaining walls.
    # Aprons overhang the cut, including at the asymmetric corner cells.
    h-=1.491*(1.-smooth((inside+.24)/2.279))
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,36,BAIT,.0,.0,-1.436,16.649,26.927,.323)
    box(b,73,LAKE,.0,.0,-.39,16.552,26.772,.134)
    for i in (-1,1):
        for a in (0,1):
            w=16.992 if a else 27.246
            offset=13.268 if a else 8.153
            v=t.sub(.0,.0,.0,.5*pi*a).sub(i*offset,.0)
            m,n=Mesh(),Mesh()
            box(m,0,COBBLE,.0,.0,-.828,.419,w,2.043)
            box(m,60,GRANITE,.733*i,.0,-.063,1.89,w+.717,.193)
            box(n,53,CEMENT,.0,.0,.206,.501,w,.096)
            box(n,36,BAIT,-.208*i,.0,-.36,.083,w,.241)
            jn=round(w/2.4)
            for j in range(jn):
                y=w*((j+.5)/jn-.5)
                box(n,8,SLATE,-.0,y,.257,.509,.047,.023)
                if j%3==1 or (k%2 and j==0):
                    cap(m,4,FIR,-.244*i,y,-.48,.111,.121,1.483)
                    for z in (.683,.931):
                        box(n,4,BAMBOO,-.254*i,y,z,.151,.116,.076)
                    if j>=3:
                        marine.rope(n,(-.244*i,y,.912),(-.244*i,y-w*3/jn,.912),.269,.022,9)
            place(v,(m,n),11)
        for j in range(4):
            x=i*(5.487+.317*sin(j*.883))
            y=-9.681+6.071*j
            tube(b,69,ROYAL,(x,y,-.336),(x,y,-.156),.127,9)
            tube(d,69,THERMAL,(x,y,-.277),(x,y,-.216),.133,9)
            if j:marine.rope(b,(x,y,-.237),(i*(5.487+.317*sin((j-1)*.883)),y-6.071,-.237),.053,.016,5)
    # An inlet near one corner and a smaller strainer at the opposite bank.
    tube(g,68,COLD,(5.391,12.471,-.421),(5.391,12.471,.661),.197,10)
    tube(b,68,COLD,(5.391,12.471,.654),(5.391,13.763,.654),.191,10)
    tube(g,68,RIVET,(5.391,13.76,-.148),(5.391,13.76,.657),.193,10)
    for a in range(6):
        tube(d,68,THERMAL,(5.391,12.471,-.144+.086*a),(5.391,12.471,-.101+.086*a),.223,10)
    tube(g,68,IRON,(-5.472,-12.772,-.889),(-5.472,-12.772,.17),.257,11)
    for j in range(8):
        z=.034*j-.113
        tube(d,68,RIVET,(-5.473,-12.772,z),(-5.473,-12.772,z+.016),.294,12)
    place(t,(g,b,d),11)
    for j in range(2):
        q=t.sub((-1 if j else 1)*1.567,-5.632+j*11.141,-.329,.181*cos(k*1.17+j))
        a,b,d=aerator((k+j)%4)
        q.put(a,11);q.put(b,1);q.put(d,3)
        machinery.spin(q.sub(0,0,.493),18,paddles,28.67-.87*(k+j),reach=366.,phase=(k+j)*7.79)
        for i in (-1,1):
            steam.froth(q.sub(i*.882,.346,-.059),1.754,3.386,(28.67-.87*(k+j))*8./(60.*6.04),.847,.673)
        sound(q,'Aerator',.0,.0,.341,31.,.328,4.,pitch=.84+.062*(k+j))
    footprint(t,.0,.0,16.99,27.276,0,0,1)
    named(t.sub(.0,-13.669,.818),('01   鲈鱼','02   鲫鱼','03   青鱼','04   鳊鱼')[k],
          1.681,.584,'#285043',style='plain',material=6)
    m=Mesh()
    for i in (-1,1):box(m,6,FIR,.563*i,-13.613,.369,.121,.128,1.319)
    t.put(m,10,True)
    t.scene.stats['fishponds']+=1

@lru_cache(maxsize=5)
def drying(k):
    # Split bamboo laths flow lengthwise, net strips take the cross loads.
    # All fish are separately instanced on the mesh, with gaps for drying.
    g,b,d=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        for x in (-2.25,.0,2.25):
            cap(g,4,FIR,x,.593*a,.0,.088,.099,1.133)
            b.beam(4,BAMBOO,(x,.592*a,.237),(x,.0,.911),.063,.058,(1.,.0,.0))
        tube(g,4,FIR,(-2.679,a*.566,.92),(2.684,a*.566,.92),.063,7)
        box(g,6,FIR,a*2.518,.0,.932,.106,1.247,.119)
    for j in range(15):
        y=(j-7)*.072
        box(b,4,tint(BAMBOO,.791+.273*cos(j*5.71+k)),.0,y,.929,5.063,.052,.023)
    for j in range(48):
        x=(j-23.5)*.104
        box(d,68,MESH,x,.0,.951,.013,1.108,.013)
    for x in (-2.256,.0,2.258):
        for a in (-1,1):
            for i in range(3):tube(d,4,BAMBOO,(x-.093,.599*a,.963+.028*i),(x+.087,.599*a,.963+.028*i),.016,6)
    return g,b,d

def yard(s):
    t=s.sub(28.722,-28.638,.087)
    yards.jointed(t,.0,.0,38.21,23.217,60,CEMENT,-.023,3.86)
    rng=np.random.default_rng(160765)
    n=0
    for i in range(5):
        u=-14.346+7.192*i
        for j in range(5):
            k=(i*4+j*7)%4
            if (i,j) in ((2,2),(3,2),(3,1)):continue
            v=-8.43+4.291*j
            q=t.sub(u,v,.0,.013*cos(j))
            place(q,drying(k))
            footprint(q,.0,.0,5.136,1.392,0)
            for a in range(2):
                for b in range(10):
                    if rng.random()<(.153 if k else .489):continue
                    x=-2.222+.491*b+rng.uniform(-.033,.031)
                    y=-.237+.456*a+rng.uniform(-.053,.044)
                    angle=(.5 if a else -.5)*pi+rng.uniform(-.174,.184)
                    q.sub(x,y,.983,angle).put(fishing.catch(k),3)
                    n+=1
    place(t.sub(3.365,.041),valance(9.114,4.369,COLD),11)
    for a in (-1,1):
        for j in range(4):fishing.crate(t.sub(1.492+1.097*j,.951*a,.0,.024*j),j)
        footprint(t,3.114,.974*a,4.273,.89,0)
    spot(t,2.819,.013,93.,6,.0,OFFICE)
    walk(t,-8.432,-6.354,13.116,-6.364,.025,16,(6,19))
    walk(t,-12.746,6.693,5.431,6.682,.036,5,(6,17))
    yards.post(t.sub(-17.216,-11.317),'榕河晒鱼场','SALT CURED','#764329')
    landmark(t,'榕河晒鱼场',-18.07,-6.304)
    measured_path(t,'fish_drying_gate',[(-28.721,-6.304,-.024),(-18.07,-6.304,-.015),(-1.752,-6.304,-.015)],True)
    sound(t,'Rustle',.0,1.733,1.132,36.,.173,4.,(4,20))
    sound(t,'Trays',4.193,.0,1.471,24.,.207,4.,(7,16),(6.,27.))
    s.scene.stats['drying_racks']+=22
    s.scene.stats['drying_catch']+=n


@lru_cache(maxsize=3)
def table(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    for i in (-1,1):
        for j in (-1,1):
            x=1.866*i;y=.524*j
            cap(g,68,STEELWORK,x,y,.021,.097,.106,.944)
            box(b,69,RAIL,x,y,.043,.147,.166,.091)
        box(b,68,BRUSH,1.876*i,.0,.319,.124,1.231,.09)
        box(b,68,BRUSH,.0,.532*i,.312,3.81,.079,.088)
        box(g,68,GREY,.0,.653*i,.972,4.064,.051,.292)
    box(g,68,BRUSH,.0,.0,.828,4.112,1.373,.172)
    if k==0:
        # Graded trays drain into a screen. A looped spray bar hangs
        # above the wash deck, with the return pipe on its left.
        for i in range(30):
            x=(i-14.5)*.131
            tube(b,68,THERMAL,(x,-.621,.956),(x,.621,.956),.059,8)
        for i in (-1,1):
            for a in (-1,1):
                tube(g,68,GREY,(a*1.823,.631*i,.958),(a*1.823,.631*i,1.812),.047,7)
            tube(b,68,COLD,(-1.876,.634*i,1.804),(1.876,.634*i,1.804),.071,8)
            for j in range(9):
                u=-1.654+.411*j
                tube(d,68,GREY,(u,.632*i,1.803),(u,.419*i,1.689),.037,5,.049)
            tube(b,68,BRUSH,(i*1.83,-.61,1.803),(i*1.83,.613,1.803),.044,8)
    elif k==1:
        for i in (-1,1):
            x=i*1.128
            box(b,69,SLUSH,x,-.09,.974,1.141,.723,.061)
            box(d,4,FIR,x+.281,-.189,1.037,.253,.071,.064)
            box(d,68,BRUSH,x+.039,-.197,1.031,.293,.142,.037)
            for j in range(3):
                u=x-.246+.24*j
                box(d,69,fishing.FILLET,u,.127,1.019,.183,.268,.017)
                for r in range(4):box(d,22,THERMAL,u,.047+.047*r,1.028,.161,.011,.01)
        cap(g,68,BRUSH,.0,.481,.948,.136,.141,.581)
        box(b,68,COLD,.0,.482,1.62,.752,.297,.423)
        box(d,69,FELT,.0,.312,1.621,.636,.061,.308)
        for j in range(7):box(d,69,SLUSH,-.198+.067*j,.274,1.611,.046,.031,.147)
    else:
        box(g,69,SLUSH,.0,.0,1.483,2.082,1.433,1.069)
        for a in (-1,1):
            box(b,68,COLD,a*.99,.0,1.489,.21,1.435,1.18)
            for j in range(11):box(d,68,SLATE,a*1.114,.0,1.258+.061*j,.041,.894,.027)
        box(b,68,COLD,.0,-.734,1.544,1.461,.12,.697)
        box(b,69,FELT,.0,-.812,1.549,1.381,.09,.587)
        for j in range(8):box(d,68,BRUSH,-.554+.161*j,-.866,1.551,.123,.041,.53)
        tube(b,68,RIVET,(.0,.0,2.017),(.0,.0,2.241),.431,11,.857)
        tube(b,68,CIDER,(.771,-.498,1.912),(.771,-.498,2.394),.084,7)
    return g,b,d

def line(t):
    # Parallel raw and packed runs keep the middle service aisle free.
    for j in range(2):
        a=2*j-1
        x=5.163*a
        for i in range(6):
            k=i//2
            y=3.884+4.481*i
            v=t.sub(x,y,.0,-a*pi*.5)
            place(v,table(k))
            footprint(v,.0,.0,4.226,1.64,0)
            if k==0:
                for r in range(12):
                    m=.022*sin(j+r)
                    u=v.sub(-1.677+.299*r,.182*sin(2.117*r+1.741*j),1.046+m,1.23*cos(r*4.671))
                    u.put(fishing.catch((i+j+r)%4),3)
            if k==1:
                for c in (-1,1):fishing.crate(t.sub(7.316*a,y+.481*c,.054,.073*i),i%4)
                footprint(t,7.316*a,y,1.417,1.847,0)
            if k==2:
                for u in (-1.47,1.47):fishing.crate(v.sub(u,.0,.919),4+j)
            if i in (0,2,4):spot(t,x-1.399*a,y,2. if j else 183.,6-j,.027,OFFICE)
            spot(t,6.614*a,y+1.316,176. if j else .0,6,.012,(6,17))
        lockers(t.sub(10.112*a,6.416,.0,-a*pi*.5),15,1)
        cabinets(t.sub(10.181*a,25.634,.0,-a*pi*.5),5)
        freight.rack(t.sub(a*5.547,31.592,.0,pi),3,1)
        for k in range(2):
            g=Mesh()
            u=a*(3.018+k*5.581)
            tube(g,68,RIVET,(u,1.127,4.673),(u,31.529,4.673),.173,9)
            for y in (1.168,31.89):
                tube(g,68,RIVET,(u,y,4.676),(u,y,7.199),.171,8)
            for y in np.arange(1.791,31.1,2.161):
                box(g,68,BRUSH,u,y,4.669,.394,.077,.384)
                box(g,68,STEELWORK,u,y,5.859,.074,.051,2.541)
            t.put(g,11)
    for y,stage in ((3.919,'清 洗'),(12.821,'称 重'),(22.116,'分 装')):
        named(t.sub(.0,y,3.697),stage,2.759,.618,'#25636b',style='plain')
        g=Mesh()
        for a in (-1,1):cap(g,68,BRUSH,1.034*a,y,3.951,.027,.024,2.948)
        t.put(g,1)
    sound(t,'Spray',5.21,6.413,1.094,22.,.263,3.,(6,18),pitch=.861)
    sound(t,'Mill',-5.186,22.618,1.871,31.,.247,3.,(6,18),pitch=1.184)
    sound(t,'Trays',5.227,13.917,1.026,18.,.216,4.,(7,17),(2.,17.))
    walk(t,-.637,26.438,-.618,2.819,.014,6,(6,18))
    measured_path(t,'processing_floor',[(.0,-3.662,-.041),(.0,.803,.03),(.0,31.476,.023)],True)
    landmark(t,'榕河食品加工厂',.0,-3.171,.043)

@lru_cache(maxsize=2)
def evaporator(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,69,SLUSH,.0,.0,.0,4.931,1.411,1.551)
    box(g,68,BRUSH,.0,.0,.879,5.16,1.537,.247)
    for i in (-1,1):
        tube(b,68,RIVET,(-2.173,.841,.42*i),(2.183,.841,.42*i),.106,7)
    for i in range(3):
        x=(i-1)*1.554
        tube(b,68,SLATE,(x,-.662,.0),(x,-.761,.0),.701,16)
        for j in range(6):
            a=pi*j/3+.21*k
            d.beam(68,BRUSH,(x,-.801,.0),(x+.613*cos(a),-.803,.612*sin(a)),.191,.049)
        tube(d,68,BRUSH,(x,-.764,.0),(x,-.856,.0),.149,10)
        for j in range(5):marine.ring(d,x,-.832,.0,.151+j*.136,.012,RIVET)
        for a in (-1,1):box(b,68,BRUSH,x+.689*a,.539,1.818,.078,.103,1.782)
    return g,b,d

def cold(t):
    for a in (-1,1):
        for j in range(2):
            x=a*(4.441+4.132*j)
            for i in range(2):freight.rack(t.sub(x,10.016+14.863*i,.0,-a*pi*.5),4,4+j)
            for i in range(3):
                v=t.sub(x,2.991+1.184*i,.022,.047*(i+j))
                for z in range(2+i%2):fishing.crate(v.sub(.0,.0,.267*z),4+j)
                footprint(v,.0,.0,1.049,.862,0)
        for j in range(3):
            v=t.sub(a*4.78,2.326+13.14*j,5.971,pi if j%2 else .0)
            place(v,evaporator(j%2))
        cabinets(t.sub(a*5.342,32.024,.0,pi),4)
        u=t.sub(a*4.777,-1.517)
        g=Mesh()
        for x in (-.4,.4):tube(g,68,COLD,(x,.0,.0),(x,.0,2.948),.076,7)
        u.put(g,10,True)
        named(u.sub(.0,-.081,2.262),'-18 °C',1.716,.593,'#124560',style='plain')
    freight.forklift(t.sub(-1.964,16.673,.022,-.231),1,2)
    walk(t,1.348,5.136,1.184,29.753,.02,6,(6,19))
    sound(t,'Chiller',-.38,13.716,4.191,32.,.467,6.)
    sound(t,'Duct',5.431,28.131,4.761,14.,.189,2.,pitch=.839)
    measured_path(t,'fish_chiller',[(.0,-3.871,-.037),(.0,.342,.014),(.0,31.411,.059)],True)
    landmark(t,'榕河北区冷库',.0,-3.212,.024)


def farm(p):
    s=parcel(p,'fishpond',True,10.301)
    yards.lane(s.sub(.0,-.256,.0,pi*.5),90.022,9.824,.063,cutouts=((-7.,4.471),(28.,5.391),(.0,3.776)))
    yards.surface(s,-25.911,-41.119,43.217,4.584,56,CEMENT,.052,4)
    yards.surface(s,-25.917,28.006,43.417,4.721,56,CEMENT,.049,4)
    yards.jointed(s,26.484,14.175,44.33,55.236,60,COBBLE,.047)
    yards.jointed(s,7.002,-28.021,5.011,29.516,60,COBBLE,.056)
    yard(s)
    for i in range(2):
        for j in range(2):
            t=s.sub(-37.481+20.673*i,-23.883+33.692*j)
            pond(t,i+2*j)
    # Align service slabs over the edges of the two-metre terrain cut.
    yards.surface(s,-27.148,-7.052,4.038,66.336,60,COBBLE,.064)
    yards.surface(s,-26.813,-7.052,44.723,5.891,60,CEMENT,.067)
    for u in (-47.882,-6.354):
        yards.surface(s,u,-6.632,3.696,65.777,60,CEMENT,.05)
    for y in (-38.751,24.942):yards.surface(s,-26.617,y,44.402,3.239,60,COBBLE,.063)
    landmark(s,'榕河水产养殖场',-11.618,-7.106)
    walk(s,-26.912,-34.671,-26.831,23.476,.079,16,(5,17))
    walk(s,-43.413,-7.086,-8.41,-7.058,.081,6,(5,21))
    spot(s,-35.176,24.486,-74.,6,.089,(6,18))
    measured_path(s,'fish_levee',[(.0,-7.061,.046),(-47.711,-7.061,.067),(-47.711,24.936,.066),
                  (-27.116,24.936,.065),(-27.116,-38.732,.069),(-6.354,-38.732,.056),(-6.354,-7.048,.056)],True)
    t=s.sub(10.313,.552,.093,-pi*.5)
    shed(t,'榕河食品加工厂','RONG RIVER    /    FISH PACKING',22.841,35.359,6.776,COLD,'#164459',6.247,False,55)
    line(t)
    t=s.sub(10.307,28.383,.111,-pi*.5)
    shed(t,'榕河冷库','FROZEN    /    COLD STORE  ·  02',22.422,34.319,7.992,ROYAL,'#15335e',7.178,False,53,THERMAL)
    cold(t)
    yards.jointed(s,-23.933,36.913,38.347,13.193,60,COBBLE,.081)
    for j in range(2):
        freight.truck(s.sub(-12.541-j*4.416,37.243,.091,pi),3,'榕河   /   鲜品冷链')
    freight.forklift(s.sub(-21.182,36.318,.116,1.031),2,2)
    for i in range(5):
        freight.pallet(s.sub(-33.118+i*1.789,32.218,.082,.11*cos(i)),i%3)
    footprint(s,-29.713,32.204,9.318,2.091,0)
    cabinets(s.sub(-40.116,38.27,.086,.5*pi),6,2)
    for i in range(5):lamp(s.sub(5.466,-42.31+20.716*i,.044,.5*pi))
    for i in range(4):lamp(s.sub(-47.773,-42.436+27.614*i,.036,-pi*.5))
    for i in range(7):tree(s,13.251+i*5.281,-42.419,i,6.258,False)
    sound(s,'Rubber',-6.138,33.134,.948,29.,.221,5.,(5,21),(7.,25.))
    sound(s,'Liftpump',-37.611,38.162,1.112,26.,.318,3.)
    measured_path(s,'fish_entrance',[(.0,-45.314,.061),(.0,28.387,.067),(10.517,28.387,.111)],True)
    measured_path(s,'fish_sunning',[(.0,-35.026,.049),(26.821,-34.981,.073)],True)
