"""Railway square and the streets leading back to the mainland."""
from porttown import *
from junction import BOARD,PINE,BRASS,MASONRY,SAND
import freight,wirework,hangars

def court(s):
    yards.jointed(s,-.81,-9.731,79.427,18.459,52,(.487,.447,.371),1.12*.094,1.912)
    # Thresholds are above the original embankment and sewn into the
    # ticket hall at the centre. A distinct line links the two public modes.
    yards.surface(s,-.82,-27.831,79.444,18.891,52,yards.PAVEMENT,.052)
    yards.surface(s,-36.363,20.721,10.637,42.33,52,yards.PAVEMENT,.095)
    yards.surface(s,36.798,19.311,10.971,39.321,52,yards.PAVEMENT,.044)
    yards.surface(s,-41.,-4.871,2.097,68.141,0,yards.PAVEMENT,.115)
    # A covered taxi rank on one side and a charter bus stop on the other.
    yards.lane(s.sub(-14.266,-32.318),57.449,7.719,.076,paint=None,
               cutouts=[(-10.125,7.13),(14.236,2.601)])
    yards.lane(s.sub(10.293,-37.138),56.411,4.873,.079,paint=None,arrows=False)
    curbside(s,20.341,-27.076,14.411,'涧口站   K3    /    机场',1,True)
    for j,x in enumerate((-35.712,-28.366,8.241)):
        park(s,x,-30.449,2.+j,6,.084)
        for q in (-1,1):
            bollard(s.sub(x+q*2.117,-28.111,.069),PINE)
        spot(s,x+1.115,-27.244,-76.,4,.074,DAILY,TALK)
        suitcase(s.sub(x+.666,-27.573,.067),j)
    for x in (-36.44,-30.956,-8.151,6.874,15.917,26.377,33.871):
        t=s.sub(x,-15.827,.12)
        pit(t,1+int(x)%4,5.645+.612*sin(x))
        if abs(x)<10:continue
        lamp(t.sub(2.473,-.17),1)
        planter=t.sub(1.389,-1.891)
        yards.planter(planter,3.732,1+int(abs(x))%3)
        binbox(t.sub(-1.712,.33))
        seats(t.sub(-.813,1.693,0.,pi),4,3,(7,1,12)[int(abs(x))%3])
    for x in (-25.867,-13.367,13.417,25.687):
        lamp(s.sub(x,-6.411,.121),0,1.246)
    for a in (-1,1):
        for j in range(7):
            x=a*(4.361+j*4.533)
            bollard(s.sub(x,-9.865,.118),PINE)
        rack(s.sub(a*6.819,-5.67,.117),3)
        walk(s,1.653*a,-27.412,1.636*a,-1.721,.117,-1)
        walk(s,29.583*a,-8.144,4.688*a,-8.324,.134,4 if a<0 else 3)
        walk(s,3.939*a,-12.321,36.416*a,-12.491,.131,-1)
        for j in range(4):
            x=a*(4.516+4.231*j)
            y=-11.4+j*.041
            spot(s,x,y,96.*a,z=.112,hours=DAILY)
            spot(s,x+.351,y+a*.923,-132.*a,z=.119,hours=DAILY,clip=TALK)
            if not j%2:suitcase(s.sub(x-.42,y+.099,.136,a*.3),j)
    t=s.sub(0.,-9.953)
    g=Mesh()
    for a in (-1,1):
        patchtop(g,0,PINE,2.792*a,0.,.112,.16,17.481)
        patchtop(g,0,BRASS,3.031*a,0.,.113,.064,17.482)
    patchtop(g,0,PINE,.0,-.03,.116,72.451,.143)
    patchtop(g,0,PINE,.0,-3.555,.112,72.451,.143)
    s.sub(0,-9.95).put(g,1)
    # Leave a setback at the original M1 portal. Preserve its operating point.
    yards.post(s.sub(-12.786,-18.172,.112,pi),'M1   环岛地铁','ISLAND LOOP')
    yards.post(s.sub(4.739,-21.422,.079),'铁路旅馆    ↑','HOTEL     ·     DINING')
    trace(s,'jk_metro',[(-18.19,-18.963,.073),(-18.19,-13.473,.122),(.0,-13.45,.12),(.0,.912,.067)])
    trace(s,'jk_bus',[(20.282,-25.114,.121),(4.736,-25.11,.076),(.0,-22.11,.075),(.0,-12.032,.112)])

def postoffice(s):
    # Freight parcels on the back road, including a service entry that
    # can actually be entered from the pavement between the sidings.
    yards.surface(s,-1.226,64.211,81.458,48.97,60,yards.CONCRETE,.044)
    yards.lane(s.sub(-4.831,52.682),74.561,10.426,.047,paint=None)
    t=s.sub(-14.332,62.12)
    hangars.depot(t,'涧口站   ·   包裹房',['行李','邮件','货运','仓库'],2,23.12,7.821,(3,-1,-1,-1),(3,))
    freight.forklift(t.sub(-1.914,3.643,.067,.085),0,2)
    for i in range(3):
        freight.pallet(t.sub(2.211+1.641*i,7.051,.057,i*.13),i)
    for i,x in enumerate((11.721,15.671,24.735)):
        t=s.sub(x,77.283,.054,.079*i)
        freight.container(t,1+i,i)
        if i!=2:freight.container(t.sub(0.,.0,2.594),4,i+3,False)
        freight.container(t.sub(0.,-7.417),i,i+1)
    freight.forklift(s.sub(22.376,62.113,.055,2.919),1,0)
    for j in range(4):
        spot(s,11.372+j*2.666,64.279+cos(j),54+j*47,5+j%2,.054,DAILY)
    walk(s,-15.31,59.187,-1.291,59.196,.065,6)
    for k in range(2):freight.truck(s.sub(-36.237,66.641+k*11.691,.068,.148*k),3)
    wirework.run(s,[(-40.443,87.684),(38.813,87.684),(38.813,56.11)],False,True)
    trace(s,'jk_mail',[(-20.641,52.481,.058),(-20.641,67.554,.062)])

def alleys(s):
    p=s.scene
    # Hotel and shops follow the square, with a parallel coach street.
    yards.lane(s.sub(-42.414,-44.819),171.773,11.428,.048,cutouts=[(-5.586,6.636),(42.414,2.61),(-53.5,4.939),(75.841,4.107)],signals=(42.414,-15.612,10.891))
    yards.jointed(s,-.313,-67.106,82.134,33.322,52,(.534,.511,.463),.119,2.071)
    inns.hotel(s.sub(-19.716,-62.57,.143,pi),1,5)
    tall(s.sub(0.,-61.761,.139,pi),[
         (-19.644,.41,15.565,('长途旅行服务部','lobby',3,5,6)),
         (-2.297,.071,16.132,('铁路饭店','diner',3,3,2))],6)
    low(s.sub(0.,-61.317,.142,pi),[(-34.434,.162,23,2)],7)
    lit_walk(s,[-37.711,-26.12,-11.762,-4.12,7.447,18.111,25.487,34.429],-51.976,.12,4)
    for i,x in enumerate((3.571,-4.231,9.54)):yards.patio(s.sub(x,-58.224,.141,.331*i),i,3)
    talk=[(-37.177,-56.862),(-25.932,-55.382),(-16.417,-54.328),(12.781,-57.671),(27.381,-54.168)]
    for i,(x,y) in enumerate(talk):
        spot(s,x,y,18.,z=.137,hours=DAILY,clip=TALK)
        spot(s,x+.962,y+.217,-168.,-2 if i%2==0 else 4,.132,DAILY)
        suitcase(s.sub(x-.394,y-.251,.132,.327*i),i)
    walk(s,-35.472,-53.633,-8.231,-53.476,.137,-1)
    walk(s,2.976,-53.294,32.683,-53.174,.137,-1)
    yards.crossing(s.sub(0.,-44.946,0.,pi*.5),11.451,3.332,.069)
    yards.crossing(s.sub(0.,-35.128,0.,pi*.5),7.883,3.341,.097)
    yards.crossing(s.sub(-48.,-53.117),11.841,3.142,.067)
    yards.crossing(s.sub(-48.,18.191),11.837,3.072,.069)
    # West ward. A tree-lined block faces smaller inns across a lane.
    yards.surface(s,-90.831,-20.424,72.91,37.348,52,yards.PAVEMENT,.087)
    yards.surface(s,-91.539,-66.973,73.677,32.261,52,yards.PAVEMENT,.086)
    low(s.sub(-83.0,-30.514,.101),[(-34.338,.114,7,3),(-21.776,.0,10,1),
        (-8.465,.735,6,4),(5.774,-.121,13,7),(19.526,.618,19,0)],5)
    low(s.sub(-84.,-60.841,.112,pi),[(33.134,.0,1,5),(16.69,.093,8,2),
           (2.47,.831,20,4),(-10.24,.0,12,3),(-21.343,.463,5,0)],6)
    for i,x in enumerate((-118.516,-108.533,-86.76,-71.715,-60.32)):
        lamp(s.sub(x,-37.783,.101),1)
        pit(s.sub(x+.718,-52.196,.117),i,5.886)
        if i in (1,2):yards.patio(s.sub(x,-32.786,.11),i,2)
    yards.lane(s.sub(-91.367,-9.688),75.977,7.74,.098,arrows=False)
    yards.lane(s.sub(-121.419,-21.741,0,pi*.5),31.774,5.053,.099,paint=None)
    yards.parking(s.sub(-93.455,-75.493,.0,pi),19,key=616,rate=.66,z=.096)
    yards.lane(s.sub(-92.141,-81.244),76.985,6.218,.091,arrows=False)
    yards.parking(s.sub(-83.322,-16.423),15,key=424,rate=.751,z=.097)
    yards.surface(s,-79.01,26.926,49.941,58.071,60,yards.CONCRETE,.068)
    yards.parking(s.sub(-83.346,4.158),13,key=537,rate=.823,z=.087)
    yards.lane(s.sub(-79.141,13.828),50.99,7.218,.091,arrows=False)
    for j in range(4):
        parked(s.sub(-93.797+6.136*j,28.217,.083,.877),j%3)
    for j in range(3):
        seats(s.sub(-94.346+j*7.317,38.12,.076),6,j,7)
    yards.shelter(s.sub(-64.613,22.156,.077),'涧口长途    /    K3','机场接驳   06:20   ·   22:00',PINE,bg=BOARD)
    yards.post(s.sub(-58.257,18.869,.073),'铁路站    →','TRAINS')
    walk(s,-73.422,19.394,-58.613,19.295,.082,20,DAILY)
    for i in range(3):
        spot(s,-72.106+1.075*i,24.353,97.,z=.073,hours=DAILY)
    # End apron for the parking loop, and a short path to both approaches.
    yards.surface(s,-36.97,-68.993,9.394,31.774,60,yards.CONCRETE,.128)
    for i in range(3):park(s,-37.22,-65.351-i*6.371,87.,i,.151)
    for j,x in enumerate((-55.076,-40.741)):
        for y in (-77.276,-31.562,26.41,44.776,76.33):
            lamp(s.sub(x,y,.115,pi*.5 if j==0 else -pi*.5),1,1.3)
    trace(s,'jk_inn',[(0,-11.76,.111),(0,-54.67,.144),(-19.716,-54.699,.151),(-19.716,-64.177,.168)])
    trace(s,'jk_alley',[(-93.711,-35.142,.127),(-58.211,-35.158,.124)])
    p.destination('涧口客运接驳',s,-66.716,20.341,.092)

def rail(p):
    s=p.sites[3][1]
    court(s)
    alleys(s)
    postoffice(s)
