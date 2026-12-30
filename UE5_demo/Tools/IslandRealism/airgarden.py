"""Bus lay-by, shaded garden, picnic terrace and the original east
approach of the historic airfield, below the community centre."""
from heritage import *
import curbgarden as garden
import coach,gardenflats,wirework,gardencourt

GREEN=(.077,.155,.121)
GOLDEN=(.676,.401,.088)

def sleeve(s,azimuth):
    """Airfield wind cone, steel yoke, lamp, pivot and foundation."""
    g,b=Mesh(),Mesh()
    tube(g,0,SHELL,(.0,.0,-.131),(.0,.0,.382),.643,10,.587)
    tube(g,68,PEBBLE,(.0,.0,.303),(.0,.0,.451),.394,10)
    tube(g,68,ALLOY,(.0,.0,.411),(.0,.0,8.573),.129,10,.049)
    for j in range(8):
        a=j*pi*.25
        x=.281*cos(a);y=.281*sin(a)
        tube(b,68,CHAR,(x,y,.388),(x,y,.493),.038,6)
        if j<6:
            step=1.36*j
            tube(b,69,JACK if j%2 else SKIN,(.0,.0,.452+step),(.0,.0,1.798+step),
                 .139-.0128*j,10,.127-.0128*j)
    tube(b,66,JACK,(.0,.0,8.632),(.0,.0,8.897),.109,9)
    tube(g,68,COVER,(.0,.0,8.214),(1.211,.0,8.214),.053,8)
    def point(j,i):
        p=j*.1
        a=i*2*pi/16.
        r=.543-.362*p
        return (1.014+4.42*p,.136*p*p+r*cos(a),7.678-.799*p*p+r*sin(a)+.048*p*sin(a*3+p*14.9))
    for j in range(11):
        for k in range(16):
            if j==0:
                tube(b,68,COVER,point(0,k),point(0,k+1),.031,7)
                if k%4==0:tube(b,68,BRUSH,(.0,.0,7.879),point(0,k),.017,5)
            if j<10:
                col=JACK if (j//2)%2==0 else SKIN
                edge=[point(j,k),point(j,k+1),point(j+1,k+1),point(j+1,k)]
                b.face(78,col,edge);b.face(78,col,edge[::-1])
    s.sub(.0,.0,.0,azimuth).put(g,10,True)
    s.sub(.0,.0,.0,azimuth).put(b,11)
    footprint(s,.0,.0,1.578,1.578,0)

def junction(t):
    # The old tree, four clumps of groundcover, a parked sedan, the two
    # painted curbs and the lamp assemblies stand within the new road or
    # its bus bay. Leave the other trees and retained street lamps alone.
    p=t.scene
    def shared(page,j,kind,idx,mat):
        k,_,_,rows=p.pages[page]
        r=rows[j]
        assert k==kind and tuple(r[:2].view('<i4'))==(idx,mat),(page,j,idx,mat)
        assert np.linalg.norm(t.local(r[[9,17]]))<36.
        for v in (1,2,4):p.revisions[v].append((page,j,idx,mat))
    for j,mat in enumerate((4,6)):shared(9256,j,1,991+j,mat)
    for j,mat in enumerate((9,11,8,12,3)):shared(9256,j+4,1,1567+j,mat)
    for j in range(9):shared(9257+j,0,1,(73,23)[j%2],24)
    for j in range(4):shared(9266,j,7,-3,0)
    for j,mat in enumerate((8,0,22)):shared(9338,j,11,3889+j,mat)
    for j,mat in enumerate((20,9,12)):
        for page,start in ((9255,3),(9255,9),(9267,0)):
            shared(page,start+j,1,2756+j,mat)
        # Fine street lamps follow the layout-dependent cottage pages.
        # The loader checks both the source packet CRC and the individual
        # (page, slot, mesh, finish) before accepting the replacement.
        for v,page,model in ((1,25937,8639),(2,25928,8639),(4,24714,7784)):
            for start in (6,12,15):
                p.revisions[v].append((page,start+j,model+j,mat))

def motor(t):
    junction(t)
    # New lanes have a physical surface. Most of the painted lines on
    # the old slab were visual-only. Keep a 3 m walk along the shops.
    yards.lane(t.sub(43.882,-5.079,.0,pi*.5),162.86,7.486,.043,cutouts=((-77.,5.),(5.079,5.),(76.,5.)),signals=(-42.,42.))
    yards.lane(t.sub(33.457,-86.639),28.114,8.164,.048,cutouts=((-10.,5.),(10.,5.)))
    yards.lane(t.sub(33.457,76.219),28.114,8.476,.049,cutouts=((-10.,5.),(10.,5.)))
    yards.lane(t.sub(40.289,.0),35.774,8.046,.052,cutouts=((-16.,5.),(3.596,4.36)))
    yards.surface(t,22.989,.0,10.148,185.934,8,yards.ASPHALT,.051,1)
    for x in (17.924,28.047):
        for a,b in ((-80.17,-41.28),(-32.76,-5.25),(5.28,32.74),(41.27,70.98),(81.53,92.15)):
            if x>27. and a>5. and a<10.:a=27.729
            yards.edging(t.sub(x,(a+b)*.5,.0,pi*.5),b-a,0,.131)
    yards.crossing(t.sub(22.993,.0,.0,pi*.5),9.874,4.336,.079)
    # Two road markings and raised islands either side of the east entrance.
    paint=Mesh()
    for j in range(-16,17):
        v=5.421*j
        if abs(v)<5.5 or abs(abs(v)-37.)<3.9 or abs(v+86.)<4 or abs(v-76.)<4:continue
        box(paint,59,SKIN,22.968,v,.074,.152,3.191,.016)
        for k in (-1,1):
            box(paint,59,SKIN,22.97+4.78*k,v,.073,.083,5.407,.019)
    t.put(paint,1)
    for j in (-1,1):
        for y0 in (18.129,51.481):
            # Leave broad islands and crossings between the short banks.
            y=j*y0
            for side in (-1,1):
                x=43.882+side*6.853
                t0=t.sub(x,y,.0,-side*pi*.5)
                yards.parking(t0,8,5.828,2.669,107+int(y)+side,.573,.052)
            if j<0:
                garden.bed(t.sub(32.553,y-1.422,.02,pi*.5),15.929,2.033,541+int(y),.342,2,3)
                for k in (-1,1):
                    publicworks.bench(t.sub(30.834,y+4.012*k,.0,-pi*.5),1,int(k==1))
        for i in range(4):
            q=t.sub(55.763,j*(12.973+20.772*i),.0,pi*.5)
            garden.bed(q,14.768,2.909,471+i+14*j,.47,3,1)
            if i%2==0:citywork.lamp(q.sub(3.1,1.591),1,1.186)
        garden.bed(t.sub(36.981,34.924*j,.0),6.074,2.481,273+j,.343,1,2)
        garden.bed(t.sub(50.412,34.924*j,.0),5.817,2.669,71+j,.343,1,2)
        yards.post(t.sub(51.826,j*5.341,.0,pi*.5),'P1    南场航空公园','VISITOR  PARKING    /    64',TICKET)
        gardenflats.cycleport(t.sub(31.886,8.831*j,.0,-pi*.5),3+j)
        citywork.lamp(t.sub(29.68,5.331*j,.051,pi*.5),0,1.048)
        walk(t,32.108,1.793*j,55.492,1.787*j,.067,-1,(9,19))
        yards.edging(t.sub(44.914,j*4.188),24.324,0,.119)
    # The old road centreline has a bus bay. Visitors can walk from the
    # landing to the hangar row without crossing parked vehicles.
    yards.surface(t,29.821,18.776,3.779,15.862,8,yards.ASPHALT,.057,1)
    for y in (12.546,24.863):
        line=Mesh()
        box(line,59,SKIN,29.723,y,.069,3.379,.13,.018)
        t.put(line,1)
    coach.parked(t.sub(29.617,18.922,.064,-pi*.5),1)
    yards.shelter(t.sub(32.519,19.211,.025,-pi*.5),'南场航空公园     /    团体车乘降点','预约接送   08 – 18',ULTRA,TICKET)
    walk(t,33.443,27.041,32.21,35.947,.028,4,(7,17))
    t.scene.stats['historic_parking']=64
    sound(t,'Rubber',38.717,1.633,1.83,37.78,.247,4.25,hours=(6,20),gap=(9.,23.))
    sound(t,'Chiller',30.853,22.814,1.01,17.38,.28,4.657,hours=(7,18),pitch=.673)
    measured_path(t,'guild_apron_east',[(57.771,.0,.075),(45.,.0,.075),(13.33,.0,.068),(8.127,.0,.04)],True)

def tables(t):
    # Central jetside plaza with a shaded walk leading to the seawall.
    yards.jointed(t,.009,96.024,4.243,68.41,52,PEBBLE,.066,1.982)
    yards.jointed(t,-8.951,70.643,22.141,4.344,52,SHELL,.061,1.766)
    garden.shade(t.sub(.0,96.42,.066,pi*.5),7,2)
    yards.jointed(t,33.921,102.48,42.129,39.374,7,SKIN,.038,2.313)
    for side in (-1,1):
        for j in range(3):
            y=89.+10.662*j
            garden.bed(t.sub(5.236*side,y,.0,pi*.5),9.876,3.326,52*side+j,.374,1,1+j)
            publicworks.bench(t.sub(3.012*side,y,.056,-pi*.5*side),j,int(side==1))
        garden.bed(t.sub(28.777,103.+side*18.983,.051),29.771,2.394,447+side,.321,4,1)
    for k in range(3):
        y=90.738+k*10.448
        # Food and drink stands are placed back to the water side of the
        # garden. The three aprons and adjacent seating share no furniture.
        x=49.816
        menu=(('南 航 休 息 站','预约活动  /  观摩服务'),('海 风  /  焙 煎 室','BAY ROAST   ·   HAND DRIP'),('机 组  /  集 合 处','研学集合  /  讲解员'))[k]
        counters(t.sub(x,y,.038,-pi*.5),*menu,(0,1,2)[k])
        for i in range(3):
            x0=26.341+5.176*i
            yards.patio(t.sub(x0,y+.323*cos(k+i),.059,(-.23+.457*i)),i+2*k,(i+2*k)%4)
        for side in (-1,1):
            t0=t.sub(44.814,y+side*4.579,.043)
            if side==1:garden.bed(t0,6.123,1.957,161+k,.43,1,1)
        if k!=0:citywork.lamp(t.sub(19.081,y+2.318,.068),1,1.114)
    garden.drink(t.sub(28.261,119.261,.047))
    for i in range(4):
        garden.bed(t.sub(10.113+i*12.722,127.637),11.918,4.319,180+i,.432,2,2)
        if i<3:garden.bed(t.sub(15.024+i*9.882,-93.471),9.368,2.414,50+i,.493,1,1)
    sleeve(t.sub(-12.433,82.066,.0),-.524)
    sleeve(t.sub(-51.944,-107.753,.022),-.676)
    walk(t,.372,68.331,.51,120.81,.088,-1,(8,18))
    walk(t,22.817,87.317,22.617,117.474,.067,19,(9,18))
    spot(t,-11.143,86.776,-138.,4,.032,(9,13))
    spot(t,-10.369,86.177,-172.,-1,.042,(9,16),TALK)
    sound(t,'Courtyard',36.0,103.,1.4,35.,.351,6.38,hours=(8,18))
    sound(t,'Rustle',-8.,99.,4.41,31.,.247,6.11,pitch=.814)
    measured_path(t,'guild_apron_sea',[(.0,129.327,.093),(.0,61.438,.061),(12.177,61.526,.032)],True)
    measured_path(t,'guild_apron_tea',[(.0,117.211,.068),(14.143,117.438,.033),(38.281,117.832,.07),
        (39.112,113.773,.061),(39.111,90.076,.076)],True)

def fringe(t):
    # The upper undercroft is open on the northeast side. Keep a break
    # there, as well as at the east and south pavement ramps.
    for pts in ([(-57.716,-127.293),(-57.716,131.68),(-2.551,131.68)],
                [(2.411,131.68),(57.708,131.68),(57.708,7.008)],
                [(57.708,-7.008),(57.708,-122.81)]):
        wirework.run(t,pts,harbour=True)
    for j in range(7):
        y=-79.776+30.629*j
        publicworks.tree(t,-55.619,y,j*5+193,5.582,True,.033)
        if j not in (2,3,4):
            yards.planter(t.sub(-55.613,y+9.121,.036,pi*.5),13.847,2,.361)
    for j in range(8):
        x=-51.831+6.312*j
        publicworks.tree(t,x,127.838,773+j,4.231,True,.047)
    for j in range(2):
        garden.bed(t.sub(-39.642+j*15.456,-116.518),12.964,4.26,943+j,.389,2,1)
    for y in (-74.116,62.294):
        citywork.lamp(t.sub(17.127,y,.035,pi*.5),1,1.3)
    garden.bed(t.sub(5.486,-67.719,.0,pi*.5),10.419,1.914,41,.337,1,1)
    garden.bed(t.sub(-13.131,57.771),12.479,2.147,163,.416,0,2)
    t.scene.stats['airpark_wind_cones']=2

def grounds(p):
    s,t=frames(p)
    motor(t)
    tables(t)
    fringe(t)
