"""Northwest rescue and maintenance yard, sports green and duty compound."""
from interchange import *
from porttown import trace
from functools import lru_cache
from wirework import OLIVE,MOSS,ZINC_GRAY,SIGNAL
import yards,wirework,freight,hangars,muster,school
CLOTH=(.263,.292,.18)
GRAVEL=(.391,.343,.279)
RUBBER=(.238,.096,.053)
NET=(.273,.295,.292)
BANNER=(.62,.071,.046)
METAL=(.279,.297,.288)

def mast(s,levels=6):
    g,b,d=Mesh(),Mesh(),Mesh()
    def ft(a,b,i):
        edge=3.114-i*2.372/levels
        return np.array([a*edge,b*edge,i*5.835+.824])
    for a,bx in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        x,y,z=ft(a,bx,0)
        cap(g,0,STONE,x,y,-1.551,1.695,1.695,2.378)
        box(b,68,IRON,x,y,.905,1.041,1.041,.171)
        for i in range(levels):
            paint=(MILK if i%2 else BANNER)
            p,q=ft(a,bx,i),ft(a,bx,i+1)
            r,t=ft(-bx,a,i),ft(-bx,a,i+1)
            g.beam(68,paint,p,q,.261,.263)
            g.beam(68,paint,q,t,.191,.179,(0,0,1))
            for start,end in [(p,t),(r,q)]:
                b.beam(68,paint,start,end,.106,.119,(0,0,1))
            b.box(68,IRON,(p+t)*.5,(.241,.239,.21))
            if i in (levels-2,levels-1):
                v=(p+q)*.5
                b.box(69,WHITE,v*([1.14,1.14,1.]),(.578,.447,2.557))
                for h in (-.707,.707):
                    d.box(68,IRON,v+(0.,0.,h),(.665,.58,.073))
    h=ft(1,1,levels)[2]
    for y in np.arange(.824,h+.765,.352):
        box(b,68,ZINC_GRAY,.0,-.707,y,.809,.065,.071)
    for side in (-1,1):
        cap(g,68,BRUSH,.428*side,-.707,.0,.06,.061,h+1.213)
        # The parabolic dish is made from concentric, shallow tapered rings.
        for n in range(3):
            hub=np.array([side*(2.622+n*.596),-.396*side,h-3.728-n*7.39])
            tube(b,68,ZINC_GRAY,hub,hub-[side*2.,0.,0.],.161,8)
            for i in range(18):
                def point(j,r):
                    a=j*pi/9
                    return hub+[side*.227*r*r,r*cos(a),r*sin(a)]
                for r1,r2 in ((.013,.73),(.73,1.311)):
                    b.face(69,MIST,[point(i,r1),point(i,r2),point(i+1,r2),point(i+1,r1)],normal=(side,0.,0.))
                    b.face(68,BRUSH,[point(i+1,r1),point(i+1,r2),point(i,r2),point(i,r1)],normal=(-side,0.,0.))
                if i%6==1:
                    b.beam(68,IRON,point(i,1.28),hub+[side*.866,0.,0.],.042,.042,(0,0,1))
            tube(b,68,IRON,hub+[side*.813,0.,0.],hub+[side*1.073,0.,0.],.214,8)
    g.beam(68,BRUSH,(.0,.0,h),(.0,.0,h+4.554),.175,.184)
    tube(g,66,SIGNAL,(0,0,h+4.378),(0,0,h+4.787),.167,9)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    s.block(0,0,7.443,7.451,1.)

@lru_cache(maxsize=4)
def genset(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    x=(MOSS,OLIVE,METAL)[k]
    cap(g,0,STONE,0,0,-.388,2.749,6.498,.561)
    cap(g,68,IRON,0,0,.173,2.352,5.783,.239)
    cap(g,69,x,0,0,.412,2.196,5.479,2.524)
    for a in (-1,1):
        for y in (-1.763,1.772):
            box(b,68,IRON,a*1.103,y,1.843,.029,1.524,1.781)
            for j in range(13):
                box(d,68,x,a*1.145,y,1.062+.129*j,.112,1.472,.047)
        box(b,69,x,a*1.103,0,1.754,.068,1.808,2.223)
        box(d,68,IRON,a*1.169,-.571,1.544,.121,.061,.391)
        box(b,69,AMBER,0,a*2.753,1.883,.931,.093,.393)
        tube(b,68,ZINC_GRAY,(a*.467,1.51,2.924),(a*.467,1.51,4.231),.112,9)
        tube(b,68,IRON,(a*.467,1.51,3.062),(a*.467,1.51,3.821),.206,9)
        tube(b,68,IRON,(a*.467,1.51,4.231),(a*.467,1.766,4.492),.116,9)
    return g,b,d

def generator(s,k):
    g,b,d=genset(k%3)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    s.block(0.,.0,2.569,6.462,2.983)
    s.scene.stats['generator_sets']+=1

def stores(s):
    # Emergency repair and mobile clinic. Open bays and a transverse foot aisle.
    yards.jointed(s,99.688,-59.244,114.788,65.889,60,yards.CONCRETE,.029,4.881)
    centre=s.sub(98.,-47.,.0,pi)
    hangars.depot(centre,'应 急   /   车 辆 保 障',tuple('R%02d'%i for i in range(1,9)),
                  1,27.,9.288,(1,4,-1,2,-1,1,0,2),(4,))
    trace(centre,'motor_a',[(4.644,-7.0,.114),(4.644,-2.,.113),(-4.644,-2.,.11),
                           (-13.932,-2.,.111),(-13.932,11.717,.072)])
    for j,k in enumerate((1,4,4,2,0)):
        t=s.sub(49.967+4.801*j,-36.921,.04,-.19)
        freight.truck(t,k)
        if j%2:
            spot(t,1.674,.618,-162.,12,.042,ALL)
            hangars.tools(t.sub(1.811,2.123,.011),MOSS)
    for j in range(3):
        spot(centre,-26.+j*11.648,-3.,73.,11+j%2,.082,DAILY)
        hangars.tools(centre.sub(-25.34+j*11.648,-4.31,.045),MOSS)
        for i in range(4):
            freight.pallet(centre.sub(41.03+j*1.411,4.51+i*2.517,.066),i)
    wirework.run(s,[(122.,71.),(118.,71.),(118.,126.7),(155.,126.7),(155.,71.),(130.,71.)])
    yards.surface(s,136.521,99.166,37.91,56.583,56,GRAVEL,.035)
    mast(s.sub(128.,91.201,.014))
    for i in range(4):
        t=s.sub(146.13-6.618*i,113.514,.046)
        generator(t,i)
    for i in range(3):
        t=s.sub(145.412,78.12+6.952*i,.046,pi*.5)
        generator(t,i)
    yards.post(s.sub(131.621,70.44,.072),'动 力 站    03','SERVICE','#434a33')
    walk(s,126.09,74.444,126.09,83.421,.079,12,ALL)
    trace(s,'service_yard',[(126.,63.61,.07),(126.,72.,.06),(126.,81.421,.07)])
    p=s.scene
    p.destination('驻地 · 车辆保障',centre,-13.932,-4.261,.108)
    yards.jointed(s,-131.3,101.456,109.477,63.178,60,yards.CONCRETE,.03,5.139)
    # Two different short stores face the freight apron, with an alley between.
    for i,(x,y,width,depth,title) in enumerate([(-158.52,94.33,9.353,27.82,'一 库    /    被 装'),
                    (-103.85,100.66,8.116,23.3,'二 库    /    给 养')]):
        t=s.sub(x,y)
        hangars.depot(t,title,tuple(str(i*5+j+1) for j in range(5)),3,depth,width,(),(0,3))
        for u in (-2,0,2):
            for v in range(2,5):
                if not u and v<4:continue
                freight.rack(t.sub(u*width,3.871*v,.063),2,v)
                freight.pallet(t.sub(u*width+(-3.66 if u>0 else 3.66),3.812*v,.067),(v+i)%4)
        walk(t,-2.41,4.31,-2.41,16.611,.073,12,ALL)
        trace(t,'supply_%d'%i,[(0.,-8.212,.086),(0.,1.323,.081),(0.,12.124,.067)])
        freight.truck(t.sub(11.513,-9.478,.06,.19),1+i)
        freight.forklift(t.sub(-7.157,-5.337,.06,.733),i,i+1)
        for j in range(2):
            spot(t,-9.717+j*1.137,-3.121,1.+173.*j,11+j,.076,DAILY,TALK)
            for m in range(4):freight.pallet(t.sub(-15.613+j*1.441,-5.714+m*1.312,.053),m%4)
    yards.jointed(s,-16.591,100.54,86.756,63.087,60,yards.CONCRETE,.03,3.682)
    for i,xx in enumerate((-39.374,-24.219,-8.11,10.77)):
        for j in range(5):
            t=s.sub(xx+2.512*(j-2),109.864,.032)
            freight.container(t,(j*3+i)%6,i*5+j)
            if (j-i)%3:
                freight.container(t.sub(0.,0.,2.574),(i+j+1)%6,39+i*6+j,False)
            if (j-i)%3!=1:freight.container(t.sub(.0,8.251),(i+j+3)%6,61+i*5+j)
            if j==2:freight.truck(t.sub(0.,-24.325,.0,.127*i),1+i%2)
        spot(s,xx-4.,102.,122.,11+i%2,.077,ALL)
        freight.forklift(s.sub(xx+2.514,102.468,.043,.246*(i-1)),i%2,2)
    for i in range(3):
        freight.truck(s.sub(-57.63,75.61+i*7.013,.061,pi*.5),4 if i==1 else 2)
    trace(s,'cargo_gang',[(-51.901,70.61,.088),(-51.901,96.527,.088),(21.495,96.527,.088)])
    walk(s,-41.331,96.521,-20.576,96.521,.083,12,ALL)
    walk(s,-10.131,95.736,14.271,95.736,.078,11,ALL)
    p.stats['logistics_sheds']+=3


def parallel(s):
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        x=.337*a
        for y in (-1.122,1.122):
            cap(g,0,STONE,x,y,-.283,.369,.391,.332)
            tube(g,68,MOSS,(x,y,.01),(x,y,1.541),.061,8)
            for z in (1.247,1.473):
                tube(b,69,MILK,(x,y,z),(x,y,z+.045),.077,8)
        tube(g,4,ASH,(x,-1.418,1.57),(x,1.418,1.57),.043,9)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0.,0.,.884,2.496,0)

def course(s):
    # The exercise park has three distinct ground surfaces and a jogging lane.
    yards.jointed(s,-132.67,19.153,105.465,68.113,52,yards.PAVEMENT,.032,2.877)
    for i in range(2):
        t=s.sub(-172.113+i*20.317,12.961,.049)
        school.court(t,17.986,32.161)
        # A hoop post stands on each short axis. The side gate opens onto
        # a clear aisle that runs in front of the bench and past the post.
        wirework.run(t,[(1.21,17.),(-9.54,17.),(-9.54,-17.),(9.54,-17.),(9.54,17.),(4.274,17.)])
        for j in range(3):
            spot(t,-3.692+j*3.017,6.178+j*2.216,58.+j*102.,11+(j+i)%2,.027,DAILY)
        for sign in (-1,1):
            seats(t.sub(6.614*sign,19.225,.024),5,0,1+i)
        walk(t,2.71,21.871,-7.621,21.871,.029,12,DAILY)
        trace(t,'court_ball_%d'%i,[(2.71,21.,.05),(2.71,15.,.06),(2.71,12.,.06),(0.,12.,.06),(0.,-12.,.06)])
    yards.surface(s,-110.88,18.731,56.55,61.721,64,RUBBER,.072)
    yards.surface(s,-110.88,18.731,46.56,51.71,56,GRAVEL,.092)
    g=Mesh()
    for k in range(5):
        for sign in (-1,1):
            patch(g,69,MILK,-110.88+sign*(23.6+k*1.053),18.731,.094,52.042+2.094*k,.08)
            patch(g,69,MILK,-110.88,18.731+sign*(26.021+k*1.047),47.2+2.106*k,.094,.08)
    s.put(g,1)
    for j in range(4):
        x=-128.385+6.515*j
        t=s.sub(x,-2.791,.099)
        parallel(t)
        n=Mesh()
        for sign in (-1,1):
            tube(n,68,OLIVE,(sign*1.433,6.166,.0),(sign*1.433,6.166,2.63),.073,10)
        tube(n,68,IRON,(-1.433,6.166,2.54),(1.433,6.166,2.54),.043,8)
        t.put(n,10,True)
        spot(t,-1.561,3.396,84.,11+(j+1)%2,.009,DAILY)
        spot(t,.129,-2.733,94.,11+j%2,.009,DAILY)
    # Obstacle lanes. Keep a bypass on either side and between every pair.
    for i in range(3):
        t=s.sub(-124.717+12.271*i,17.324,.097)
        g,d=Mesh(),Mesh()
        for j in range(7):
            x=-1.521+3.042*(j%2)
            y=-5.733+j*1.433
            tube(g,4,TEAK,(x,y,-.04),(x,y,.558+j*.06),.382,9,.337)
            tube(d,4,WOOD,(x,y,.558+j*.06),(x,y,.565+j*.06),.326,9)
        for sign in (-1,1):
            cap(g,68,MOSS,sign*2.,9.,.0,.182,.182,4.12)
            cap(g,4,TEAK,sign*1.776,16.96,-.18,.214,.233,2.192)
        for j in range(13):
            tube(g,68,OLIVE,(-1.957,9.,.302+j*.304),(1.957,9.,.302+j*.304),.048,9)
        for j in range(11):
            box(g,4,WOOD,-.0,17.,.135+j*.176,3.711,.156,.163)
        for j in range(7):
            x=(j-3)*.505
            d.beam(68,NET,(x,8.961,4.01),(x,11.995,.082),.036,.04,(1,0,0))
        for j in range(9):
            y=8.961+j*.337
            d.beam(68,NET,(-1.712,y,4.004-j*.437),(1.712,y,4.004-j*.437),.037,.039)
        t.put(g,10,True);t.put(d,1)
        for y,h in ((-.671,11.),(10.5,3.22),(17.,.631)):footprint(t,.0,y,4.226,h,0)
        spot(t,3.623,7.272,152.,12,.003,DAILY)
        walk(t,4.812,-5.891,4.812,17.849,.003,11+i%2,DAILY)
    walk(s,-86.335,-4.337,-86.335,44.74,.072,12,DAILY)
    trace(s,'field_road',[(-85.722,-21.,.08),(-85.722,61.998,.08)])
    for i in range(9):
        x=-181.54+i*10.497
        if i<5:
            pit(s.sub(x,42.073,.042),i%3,6.738+i*.49)
            pit(s.sub(x,-10.452,.042),1+i%2,6.287+i*.418)
    yards.post(s.sub(-144.88,-11.24,.041),'体 能 训 练 场','TRAINING   /   05','#424b36')
    s.scene.stats['obstacle_lanes']+=3

def muster_yard(s):
    yards.jointed(s,-1.273,37.035,59.869,34.528,60,yards.CONCRETE,.048,2.475)
    yards.surface(s,-47.337,14.667,28.331,73.642,52,yards.PAVEMENT,.037)
    for a in (-1,1):
        yards.planter(s.sub(-47.317+a*11.536,4.4,.045,pi*.5),19.,a+1)
        for j in range(3):
            x=-47.317+a*(j*3.671+4.913)
            seats(s.sub(x,44.866,.061),4,1,2)
        for i in range(3):
            x=-47.317+7.218*a
            pit(s.sub(x,-10.577+15.571*i,.048),2-i,7.11+i*.261)
    for j in range(3):
        for k in range(6):
            spot(s,-49.806+j*2.548,21.37+k*1.224,-89.,11+(j+k)%2,.059,DAILY)
    spot(s,-47.307,17.49,90.,12,.053,DAILY,TALK)
    g,b=Mesh(),Mesh()
    for j,w in enumerate((5.07,4.48,3.81,3.229)):
        cap(g,0,STONE,-47.337,8.91,.028+j*.139,w,w,.149)
    tube(g,68,BRUSH,(-47.33,8.91,.536),(-47.33,8.91,16.734),.127,12,.064)
    tube(b,68,GOLD,(-47.33,8.91,16.697),(-47.33,8.91,16.946),.138,9)
    for j in range(17):
        def edge(i,h):
            return (-47.33+i*.192,8.91+.267*sin(.53*i+.24*h),16.432-h-.006*i**1.56)
        pts=[edge(j,0),edge(j,1.982),edge(j+1,1.982),edge(j+1,0)]
        for a in (-1,1):b.face(69,BANNER,pts[::a],normal=(0,a,0))
    s.put(g,10,True);s.put(b,11)
    footprint(s,-47.337,8.91,4.821,4.821,0)
    for j in range(2):
        yards.parking(s.sub(-2.361,24.823+j*24.656,.052,j*pi),13,5.292,2.814,432+j,.73,.03)
    for x in (-26.113,22.494):
        for j in range(3):pit(s.sub(x,24.933+j*12.112,.065),1-j%2,8.333-j*.442)
    # Reserve both inherited patrol spots and the footway through the parking.
    trace(s,'hq_back',[(-30.,35.376,.077),(19.,35.376,.077)])
    trace(s,'review_aisle',[(-43.583,-20.722,.094),(-43.583,42.179,.085)])
    walk(s,-19.491,40.673,14.615,40.673,.083,12,DAILY)

def fringe(s):
    # Shelter belts on the windward edge break the view across the hardstand.
    rng=np.random.default_rng(576034)
    for j,x in enumerate([-177.142,-146.77,-114.118,-79.624,-46.412,55.413,87.123,119.073,150.693,181.45]):
        yards.parking(s.sub(x,-113.612,.023,pi),7,5.252,2.623,824+j,.31 if j%2 else .68,.032)
        for i in range(4):
            u=x+(i-1.51)*6.152
            pit(s.sub(u,-122.346,.031),(i+j)%3,float(rng.uniform(6.214,11.23)))
        yards.planter(s.sub(x,-126.613,.026),17.181,j%3)
        if j%2:
            seats(s.sub(x,-120.111,.042,pi),4,0,1)
            spot(s,x+3.903,-120.148,84.,11+j%2,.034,DAILY)
    for x in (-179.,-113.,-48.,18.,84.,150.):
        yards.surface(s,x,155.831,63.871,14.477,56,GRAVEL,.022)
        for i in range(10):
            u=x+i*6.236-28.761
            pit(s.sub(u,155.273+rng.uniform(-3.41,4.54),.031),int(rng.integers(0,3)),float(rng.uniform(6.7,11.6)))
            for j in range(4):
                s.plant(2+(i+j)%3,u+rng.uniform(-2.7,2.1),155.43+rng.uniform(-5.8,6.28),.033,rng.uniform(.465,.817),j*1.531)
    for j in range(3):
        t=s.sub(180.836,-62.+j*65.423,.041,pi*.5)
        yards.planter(t,27.561,j%3)
        for i in range(6):pit(t.sub(-15.+i*5.948,4.241),i%3,7.713+.418*i)
    for u in (-205.354,182.723):
        for j in range(3):
            t=s.sub(u,-46.72+67.73*j,.051)
            freight.truck(t,1+j%2)
            spot(t,2.141,-1.429,-154.,11+j%2,.038,DAILY)

def base(p):
    s=p.sites[0][1]
    stores(s)
    course(s)
    muster_yard(s)
    fringe(s)

