"""Swim club forecourt. The eastern pedestrian gate remains the origin of
the accessible path across the old pavement; the south gate takes cars."""
from aquatics import *
import curbgarden as garden
import shopfit,yards,citywork,gardencourt,publicworks
from functools import lru_cache

LINER=(.431,.608,.653)
LEMON=(.847,.591,.172)
ASPHALT=(.166,.159,.136)
SOFT=(.694,.603,.401)
VERDE=(.054,.234,.211)

@lru_cache(maxsize=3)
def shower(st):
    g,d=Mesh(),Mesh()
    accent=(TILE,LAPIS,SKY)[st]
    # Mosaic wall and individual non-slip panels. A grated channel
    # drains to the rear. Shower heads point away from the partition.
    box(g,22,LINER,.0,.0,1.063,1.503,.188,2.227)
    box(g,22,PORCELAIN,.0,-.896,.036,1.5,1.812,.141)
    for k in range(5):
        for j in range(8):
            c=accent if j in (2,6) and k%3 else PORCELAIN
            box(d,38,tint(c,.879+.036*((k+3*j)%5)),(k-2)*.3,-.097,.23+j*.257,.291,.021,.249)
    for j in range(6):
        box(d,60,GAUZE,.0,-.389-.25*j,.111,1.462,.239,.026)
    box(d,68,PEWTER,.0,-.183,.122,1.464,.131,.033)
    for k in range(21):
        box(d,68,DARKSEA,-.66+.066*k,-.187,.141,.019,.096,.011)
    tube(d,68,BRUSH,(.0,-.179,.13),(.0,-.179,2.283),.026,8)
    tube(d,68,BRUSH,(.0,-.179,2.258),(.0,-.618,2.258),.029,8)
    tube(d,68,BRUSH,(.0,-.609,2.274),(.0,-.669,2.138),.044,11,.146)
    tube(d,68,PEWTER,(.0,-.643,2.186),(.0,-.671,2.126),.146,11)
    tube(d,68,BRUSH,(.0,-.102,1.122),(.0,-.237,1.122),.076,11)
    tube(d,69,SIGNAL if st!=1 else LAPIS,(.0,-.227,1.122),(.0,-.261,1.122),.051,9)
    for x in (-.56,.56):
        tube(d,68,BRUSH,(x,-.117,1.691),(x,-.226,1.748),.022,8)
    return g,d

def wash(s):
    g,b=Mesh(),Mesh()
    for j in range(-2,3):
        a,d=shower((j+2)%3)
        u=s.sub(j*1.5,.0)
        u.put(a,10,True);u.put(d,3)
        if j%2==0:
            box(b,78,(SKY,LEMON,VERDE)[j//2+1],1.5*j+.562,-.225,1.371,.291,.059,.732)
            box(b,78,PORCELAIN,1.5*j+.562,-.26,1.157,.296,.027,.043)
    for j in (-1,1):
        x=j*3.81
        box(g,22,TILE,x,-.802,1.104,.174,1.86,2.244)
        box(g,68,LAPIS,x,.0,1.431,.183,.213,2.953)
    box(g,68,LAPIS,.0,.0,2.734,7.771,.182,.491)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(.0,-.147,2.747),'池 畔  冲 洗 区     /     RINSE  BEFORE  SWIMMING',6.758,.407,'#204959',material=68)
    spot(s,-1.531,-.864,93.,14,.135,(10,15))
    spot(s,2.931,-1.207,88.,13,.129,(14,18))
    sound(s,'Spray',-1.496,-.776,1.56,13.71,.337,3.2,hours=(8,18),gap=(7.,21.),pitch=1.07)
    footprint(s,.0,.0,7.916,.677,0,0,1)
    for x in (-3.828,3.828):footprint(s,x,-.731,.525,2.317,0)

def kit(s):
    # Low hire pavilion with a fabric slat awning. Pool floats, swimming
    # boards, drying towels, a rack of goggles and a staffed ticket desk.
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,7,CEMENT,.0,.0,.0,8.519,4.818,.178)
    box(g,22,TILE,.0,2.136,1.531,8.36,.287,2.978)
    box(g,22,LINER,.0,-1.929,.536,6.167,.548,.978)
    box(g,22,PORCELAIN,.0,-1.934,1.038,6.274,.712,.091)
    for side in (-1,1):
        x=4.09*side
        box(g,38,SKY,x,.51,1.499,.231,3.461,3.017)
        box(g,68,LAPIS,x,-2.143,1.516,.207,.219,3.047)
        for z in (1.461,1.938):
            tube(b,68,BRUSH,(x,-2.19,z),(x,-2.34,z),.027,8)
        marine.ring(b,x,-2.35,1.34,.354,.076,SIGNAL,True)
    for j in range(16):
        x=-3.975+.53*j
        c=SKY if j%3!=1 else PORCELAIN
        b.beam(78,c,(x,-1.412,3.231),(x,-3.547,2.757),.537,.072,(1.,.0,.0))
        box(d,78,c,x,-3.526,2.666,.531,.06,.182)
    box(g,55,LAPIS,.0,.0,3.107,8.773,5.082,.214)
    box(g,68,PORCELAIN,.0,.0,3.231,8.908,5.21,.092)
    for j in range(4):
        box(g,68,BRUSH,-.213,1.706,.569+j*.482,7.216,.596,.077)
    for j in range(9):
        x=-3.661+.848*j
        for k in range(3):
            z=.677+.482*k
            colour=(SIGNAL,LEMON,PORCELAIN,SKY)[(j+k)%4]
            if j%4!=0:
                for layer in range(4):
                    box(d,78,tint(colour,.93-.034*layer),x,1.881,z+.097*layer,.727,.478,.091)
            else:
                tube(d,69,colour,(x-.271,1.701,z+.121),(x+.249,1.701,z+.128),.193,10)
                tube(d,68,PEWTER,(x-.281,1.701,z+.121),(x+.266,1.701,z+.128),.051,10)
    for j in range(3):
        box(b,67,PORCELAIN,2.526*(j-1),-.114,2.963,1.693,.156,.091)
    shopfit.till(b,1.69,-1.852,1.085)
    for j in range(4):
        box(b,69,(SKY,LEMON)[j%2],-2.071,-1.918,1.142+j*.117,.791,.439,.113)
    for j in range(3):
        x=-.812+.412*j
        for sign in (-1,1):
            a=x+.069*sign
            tube(d,68,BRUSH,(a,-2.038,1.132),(a,-2.116,1.132),.064,11)
            tube(d,70,LAPIS,(a,-2.116,1.132),(a,-2.127,1.132),.052,11)
        tube(d,59,LAPIS,(x-.06,-2.071,1.132),(x+.06,-2.071,1.132),.019,7)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    named(s.sub(.0,-2.147,.629),'票 务    /    泳 具 租 借  ·  归 还',5.582,.512,'#214960',material=68)
    named(s.sub(.0,-2.649,3.471),'松 原 水 上 运 动  /  服务台',7.534,.667,'#174759',material=68)
    footprint(s,.0,.0,8.473,4.611,0,1,1)
    spot(s,.516,-1.237,-98.,3,.096,(7,19),TALK)
    spot(s,-.143,-3.037,83.,20,.017,(8,18))
    spot(s,-.39,-3.934,91.,-1,.017,(9,12))
    sound(s,'Counting',.0,-1.834,1.38,11.1,.239,2.663,hours=(8,18),pitch=1.031)


def forecourt(p):
    s=Local(p,(60.,227.,17.55847),-.12)
    # Keep over three metres clear from the gate to both directions round
    # the basin. The old path outside the deck has its own stone landing.
    yards.jointed(s,26.437,.0,19.961,4.147,52,GAUZE,.048,1.011)
    for sign in (-1,1):
        garden.bed(s.sub(26.396,3.479*sign),14.934,1.933,871+sign,.366,2,3)
        garden.bed(s.sub(33.981,15.877*sign,.0,pi*.5),20.359,2.531,911+sign,.519,3,1)
        publicworks.bench(s.sub(31.119,8.108*sign,.006,-pi*.5),1,int(sign==1))
        for y in (4.403,23.48):
            citywork.lamp(s.sub(31.215,sign*y,.0,pi*.5),0,.964)
        # The four mature trees on each long edge are retained. Plant
        # round the existing trunks, leaving the west driveway clear.
        for i,x in enumerate([-17.,-6.,5.,16.]):
            garden.bed(s.sub(x,sign*28.),7.877,3.019,i+5*sign,.322,0,(i+sign)%4)
            if i in (1,3):
                publicworks.bench(s.sub(x,sign*25.782,.005,pi if sign<0 else .0),i%3,1 if i==1 else 0)
        for x in (-8.423,4.157) if sign>0 else (-8.817,8.824):
            yards.planter(s.sub(x,15.213 if sign>0 else -18.331),8.641,1 if sign==1 else 2)
    wash(s.sub(.0,-18.741,.008,pi))
    measured_path(s,'guild_pool_rinse',[(16.861,1.181,.067),(15.231,-.185,.021),
        (15.241,-15.668,.019),(.011,-15.578,.013),(.006,-18.027,.143)],True)
    kit(s.sub(22.817,-12.889,.008,pi))
    garden.drink(s.sub(29.516,-10.412,.008,pi*.5))
    garden.drink(s.sub(19.468,15.922,.008,pi*.5))
    walk(s,18.061,1.276,34.167,1.276,.071,19,(8,17))
    spot(s,29.23,1.694,-121.,4,.063,(10,17),TALK)
    spot(s,28.937,.921,51.,18,.062,(10,17))
    walk(s,18.337,-9.249,18.337,1.189,.014,14,(9,17))
    # Refreshment terrace, poolside timber shade and planted perimeter.
    from heritage import counters
    counters(s.sub(24.184,21.414,.0),'池 畔  /  轻 食 和 果 汁','REFRESHMENTS   ·   09:00  –  18:00',1)
    for k,(x,y) in enumerate(((21.28,9.347),(25.271,9.477),(21.38,13.62),(25.341,13.359))):
        yards.patio(s.sub(x,y,.018,.063*k),k,1+(k%3))
    yards.jointed(s,-.124,19.693,25.14,5.388,7,TILE,.032,2.839)
    garden.shade(s.sub(.0,19.521,.033),6)
    for j in (1,2,3,4):
        publicworks.bench(s.sub(-9.771+j*3.91,21.056,.045),j%3,j%2)
        if j!=2:publicworks.bench(s.sub(-9.771+j*3.91,18.107,.045,pi),1,j%2)
    walk(s,-11.571,19.463,11.517,19.463,.049,20,(8,17))
    measured_path(s,'guild_pool_shade',[(17.72,1.417,.063),(17.764,19.457,.017),
        (10.746,19.464,.057),(-11.112,19.516,.059)],True)
    measured_path(s,'guild_pool_desk',[(29.323,-1.222,.061),(18.049,-1.182,.071),
        (18.027,-7.422,.044),(22.532,-7.389,.028)],True)
    import gardenflats
    for k in range(2):
        gardenflats.cycleport(s.sub(21.769+6.6*k,-21.254,.0,pi),k+3)
    # Delivery and visitor parking, reached from the southern road.
    yards.lane(s.sub(-25.961,22.098,.0,pi*.5),26.119,6.34,.038,arrows=False)
    for y in (-21.017,21.213):
        yards.parking(s.sub(-32.073,y,.0,pi*.5),8,key=37+int(y),rate=.514,z=.044)
    yards.lane(s.sub(-32.114,.0,.0,pi*.5),19.982,6.86,.041,arrows=False)
    yards.lane(s.sub(-26.628,-20.872,.0,pi*.5),22.062,6.614,.038,arrows=False)
    yards.jointed(s,-28.038,-29.579,7.478,4.471,8,ASPHALT,.046)
    yards.surface(s,-28.437,10.337,6.057,3.451,8,ASPHALT,.045)
    for turn in (0.,pi):
        garden.bed(s.sub(-18.338,(-1. if not turn else 1.)*16.801,.0,turn+pi*.5),12.114,3.688,33+int(turn),.33,2,2)
    yards.post(s.sub(-29.729,32.127,.0,pi),'P  松原游泳场','16   /   VISITOR  PARKING','#294759')
    gardencourt.fence(s,[(36.712,2.362),(36.712,35.697),(-21.883,35.697)],0)
    gardencourt.fence(s,[(-29.921,35.697),(-36.74,35.697),(-36.74,-35.697),(36.712,-35.697),(36.712,-2.298)],0)
    for x in (-16.,-8.,6.,18.,29.):
        for sign in (-1,1):
            publicworks.tree(s,x-1.06*cos(.37*x),33.382*sign,int(x)+123,5.17,False,.046)
    for sign in (1,-1):
        for j in range(3):
            t=s.sub(27.174+(j-1)*2.89,29.28*sign,.0)
            garden.bed(t,2.327,1.816,j+44,.581,0,j+1)
    sound(s,'Courtyard',22.239,13.617,1.117,25.8,.261,6.165,hours=(8,18),pitch=1.054)
    sound(s,'Rubber',-26.077,29.877,1.162,23.771,.175,3.76,hours=(7,20),gap=(15.,34.))
    p.stats['pool_shower_heads']=5
