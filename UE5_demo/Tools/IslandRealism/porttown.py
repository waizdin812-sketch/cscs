"""Landside blocks beside the airport, station and passenger ports."""
from interchange import *
import yards,inns,infill

def north_inn(p):
    s=p.sites[2][1]
    yards.jointed(s,-34.51,-74.151,29.345,26.978,52,yards.PAVEMENT,.132,2.124)
    inns.hotel(s.sub(-34.51,-65.5,.146,pi),0,6)

import harbour
from coach import parked
from waybill import print_at
from visitors import shop as customers
from math import degrees

def trace(s,name,coords):
    p=s.scene
    if not hasattr(p,'harbour_paths'):p.harbour_paths={}
    assert name not in p.harbour_paths,name
    pts=[q for xyz in coords for q in s.sub(*xyz).origin]
    p.harbour_paths[name]=np.array(pts)

def writewalks(p):
    out=p.out.parent/'TerminalRoutes.tsv'
    with out.open('w')as f:
        for key,pts in p.harbour_paths.items():print(key,*np.round(pts,4),sep='\t',file=f)
    p.stats['district_walks']=len(p.harbour_paths)

def low(s,items,block):
    """Nearby shop row. Front steps lead to real fitted ground floors."""
    for i,(x,y,k,style) in enumerate(items):
        t=s.sub(x,y)
        name,_,use=infill.USES[k]
        key=721*block+17*i
        infill.access(t,style,use,use=='guest',key)
        infill.frontage(t,k,style,key)
        footprint(t,0.,1.722,1.571,4.865,2,1,1)
        if i%2:binbox(t.sub(-3.452,10.064,.0,pi))
        trace(t,'frontage%d_%d'%(block,i),[(0.,-2.38),(0.,-.342),(0.,.38),(0.,2.01)])
        s.scene.stats['terminal_shops']+=1
        s.scene.stats['terminal_dining']+=use=='diner'
        if use in ('diner','phone') and not any(v[0]==name for v in s.scene.destinations):
            s.scene.destination(name,t,0.,-.962,.05)

@indoor
def tall(s,items,block):
    # Mixed-use frontage with upper floor apartments and office space.
    for i,(x,y,w,style)in enumerate(items):
        name,kind,n,finish,colour=style
        t=s.sub(x,y)
        harbour.building(t,w,style,12+block*5+i)
        footprint(t,0.,1.436,1.68,4.321,2,1,1)
        trace(t,'arcade%d_%d'%(block,i),[(0.,-2.487),(0.,-.214),(0.,1.227),(0.,2.193)])
        s.scene.stats['terminal_shops']+=1
        s.scene.stats['terminal_dining']+=kind=='diner'
        if kind in ('diner','phone'):
            s.scene.destination(name,t,.384,-1.033,.062)
        if i%2:
            binbox(t.sub(-w*.221,16.095,.022,pi),True)
        if (i+block)%2==0:
            aerials=t.sub(2.471,7.112,n*H)
            import aerials as radio
            radio.equipment(Local(s.scene,aerials.origin,radio.bearing(aerials)),(i+block)%4,0)

def curbside(s,x,y,length,name,side=1,trace_cross=False):
    # A full size stationary coach with a waiting area, timetable, shade
    # bench, boarding pass and a wheelchair-width break in the rail.
    t=s.sub(x,y,.114,0 if side==1 else pi)
    yards.shelter(t,name,'始发   06:00    /    末班   22:00',TEAL)
    parked(t.sub(-1.23,-3.937,-.056),1 if side>0 else 2)
    b=Mesh()
    for a in (-1,1):
        strip(b,59,GOLD,a*length/2.,-2.247,a*length/2.,-5.713,.114,-.047)
        for j in range(5):
            x1=a*(length*.5+j*.5)
            strip(b,59,GOLD,x1,-2.213,x1+a*1.843,-5.62,.108,-.046)
    strip(b,59,GOLD,-length/2.,-5.639,length/2.,-5.639,.095,-.043)
    t.put(b,1)
    if trace_cross:spot(t,-6.809,-.35,-96.,4,.012,DAILY,TALK)

def lit_walk(s,xs,y,z,seed=0,plain=False):
    for j,x in enumerate(xs):
        if not (j+seed)%2:
            lamp(s.sub(x,y,z),1,int(plain)*.161+1.)
        else:
            pit(s.sub(x,y,z),j%5,6.2+1.61*sin(x+seed))
        if (j+seed)%4==3:grate(s.sub(x-1.323,y,z+.012),True)
        if (j+seed)%6==2:binbox(s.sub(x+1.681,y,z+.019))

def rack(s,n=4):
    g,b=Mesh(),Mesh()
    for i in range(n):
        x=i*.264
        for a in (-1,1):
            for y in (-.224,.224):
                tube(b,8,BLACK,(x+.183*a,y-.027,.097),(x+.183*a,y+.027,.097),.083,8)
            box(b,68,BRUSH,x+.011,a*.233,.28,.536,.049,.118)
            b.beam(68,BRUSH,(x-.122,a*.223,.274),(x-.317,a*.223,1.021),.027,.036)
        box(b,68,NAVAL,x-.313,0.,1.033,.081,.509,.057)
        box(g,68,BRUSH,x+.016,0.,.253,.625,.492,.051)
        box(g,68,TEAL,x-.229,0.,.749,.064,.44,.193)
    for a in (-1,1):
        x=.114+a*.736
        box(g,68,TEAL,x,0,.495,.089,.079,.991)
        box(g,69,AMBER,x,.0,1.,.113,.106,.108)
    s.put(g,10,True);s.put(b,3)
    footprint(s,.13,0.,1.633,.581,0)

def airport_square(s):
    yards.jointed(s,0,-4.108,135.,8.078,52,(.462,.415,.367),.109,1.697)
    # Leading pickup lane is close enough to the entrance that umbrellas
    # and luggage do not cross moving traffic. Allow a central walk across.
    yards.lane(s.sub(0,-13.554),159.,10.872,.046,cutouts=[(0,3.28),(-38.,3.),(38.,3.),(-72.,6.),(72.,6.)],
               signals=(-38.,0.,38.))
    keep=[(-67.491,-41.273),(-34.612,-3.423),(3.431,34.611),(41.481,67.433)]
    for l,r in keep:
        yards.edging(s.sub((l+r)*.5,-8.111),(r-l),1,.133)
        for x in np.arange(l+.414,r-.636,2.103):bollard(s.sub(x,-7.538,.115),NAVAL)
    for i,x in enumerate((-60.5,-49.871,-27.519,-15.851,15.69,27.336,48.879,60.043)):
        t=s.sub(x,-.97,.113)
        yards.planter(t,5.391,i)
        if i%3==0:bench(t.sub(.26,-1.084))
        elif i%3==1:binbox(t.sub(.048,-1.371))
        else:rack(t.sub(0,-1.419))
        if i%2:grate(t.sub(-2.,-5.486),False)
        if i in (1,4,6):
            spot(t,-1.21,-2.427,4.,z=.013,hours=DAILY,clip=TALK)
            spot(t,.117,-2.338,-179.,z=.013,hours=DAILY)
            suitcase(t.sub(.734,-2.458,.019,.11),i)
    for k,x in enumerate((-61.,-46.364,-25.64,-13.47,18.,29.625,45.85,56.483)):
        park(s,x,-9.861,0,k+2,.056)
        t=s.sub(x,-6.819,.12)
        if k in (1,4,5,6):
            spot(t,1.103,.293,-108.,z=.017,hours=(6,23))
            suitcase(t.sub(1.579,.372,.008,.34),k+2)
        if k%2==0:spot(t,-.804,.19,-61.,4,.014,DAILY,TALK)
    for i in (-1,1):
        walk(s,i*3.12,-4.446,i*42.624,-4.318,.123,-1,(5,24))
        walk(s,i*34.728,-5.121,i*63.241,-5.208,.124,-1,DAILY)
        walk(s,i*.711,-.353,i*.412,-7.545,.124,-1,DAILY)
    for x,title,sub in [(-58.68,'团队接送','GROUP ARRIVALS'),(-18.141,'到达  ·  出租车','TAXI   /   PICK-UP'),
        (9.01,'M1   环岛地铁    ↓','ISLAND LOOP'),(32.15,'落客区','DROP-OFF'),(61.556,'短停  P1  →','PARKING')]:
        yards.post(s.sub(x,-6.758,.121),title,sub,'#234866')
    # Leave an unobstructed hole around the M1 pavilion (13,-24).
    for x,w in [(-29.455,72.921),(42.11,46.164)]:
        yards.jointed(s,x,-24.931,w,11.867,52,(.477,.417,.374),.104,1.743)
    for y,d in ((-19.433,.832),(-29.527,2.732)):
        yards.surface(s,13.,y,12.053,d,52,yards.PAVEMENT,.029)
    curbside(s,-23.6,-21.664,13.703,'机场快线   K1   /   涧口火车站',-1,True)
    curbside(s,51.32,-21.668,13.703,'酒店接驳   /   HOTEL SHUTTLE',-1)
    for j,x in enumerate([-57.,-43.39,-33.2,-12.461,4.213,21.739,33.917,62.391]):
        if j%2:lamp(s.sub(x,-20.319,.116,pi),1,1.134)
        else:pit(s.sub(x,-21.132,.114),j,6.817)
    for i,(u,v)in enumerate([(-61.,-41.83),(-33.,-4.143),(-2.2,6.),(20.,56.)]):
        walk(s,u,-25.017,v,-25.236,.121,hours=DAILY)
        if i in (1,3):walk(s,v,-26.182,u,-26.079,.122,hours=(7,22))
    for i,(x,w) in enumerate([(-52.7,16.23),(-25.131,18.76),(27.344,12.161),(50.678,15.443)]):
        yards.planter(s.sub(x,-29.679,.109),w,i)
        for u in (-1,1):
            z=s.sub(x+u*w*.277,-28.266,.116,pi)
            bench(z)
            if i!=2:spot(z,.274,-.021,-90.,z=.042,clip=SEATED,hours=DAILY)
            else:binbox(z.sub(-1.358,.071))
    # Narrow two-way parking loop between arrival and the hotel street.
    yards.lane(s.sub(0.,-34.201),132.,6.684,.049,edges=False,paint=None,cutouts=[(-38.,3.),(38.,3.),(0.,2.)])
    for x,n in ((-53.71,8),(-20.567,9),(20.334,10),(53.422,8)):
        yards.parking(s.sub(x,-39.746,.0,pi),n,4.33,2.701,int(abs(x)*17),.68,.052)
    for x in (-38.,0.,38.):
        yards.surface(s,x,-39.715,6.132,4.35,52,yards.PAVEMENT,.071)
        yards.crossing(s.sub(x,-34.2),6.543,4.003,.065)
    for x in (-62.72,-42.63,-3.248,6.133,43.419,62.729):
        lamp(s.sub(x,-30.125,.123),1,1.074)
    trace(s,'M1_AP',[(13.,-21.735,.064),(13.,-19.986,.061),(5.,-20.516,.112),(0,-20.56,.116),(0.,-8.032,.093),(0.,-.32,.108),(0,4.2,.036)])


def refuel(s):
    """Small regional motor court. Canopy fascia is independent of the
    narrow columns so drivers have clear sight-lines between the pumps."""
    g,b=Mesh(),Mesh()
    yards.surface(s,0,1.513,44.,31.132,60,yards.CONCRETE,.046)
    for x in (-7.42,0.,7.42):
        cap(g,0,TILE,x,0.,.036,1.201,7.996,.187)
        cap(g,68,IRON,x,.0,.141,.451,.457,5.061)
        for side in (-1,1):
            u=side*2.266
            cap(g,69,PANEL,x,u,.223,.963,.936,1.642)
            cap(g,69,PLUM,x,u,.309,1.031,1.042,.486)
            cap(g,69,PLUM,x,u,1.789,1.021,1.024,.202)
            for a in (-1,1):
                cap(b,69,BLACK,x+.483*a,u,1.213,.026,.767,.304)
                for k in range(4):
                    box(b,69,TEAL if k%2 else GOLD,x+.505*a,u+(k-1.5)*.147,.907,.044,.127,.146)
                hose=[(x+.464*a,u-.413,1.662),(x+.822*a,u-.391,1.339),(x+.941*a,u-.309,.541),
                      (x+.919*a,u+.111,.281),(x+.802*a,u+.524,.434),(x+.558*a,u+.412,1.106)]
                for l,r in zip(hose,hose[1:]):tube(b,69,BLACK,l,r,.026,6)
                cap(b,69,JADE,x+.554*a,u+.419,1.027,.051,.116,.381)
            for a in (-1,1):bollard(s.sub(x+a*.519,side*3.587,.224),AMBER)
    cap(g,69,LINEN,0,0,5.146,24.719,12.311,.521)
    cap(g,68,PLUM,0,0,5.648,24.971,12.586,.274)
    cap(g,69,GOLD,0,0,5.887,25.103,12.691,.124)
    s.put(g,10,True);s.put(b,1)
    for x in (-9.1,-3.6,3.6,9.1):
        for y in (-2.186,2.186):lightwell(s.sub(x,y,5.018),1.572,.382)
    named(s.sub(.0,-6.395,5.553),'北湾加油站     /    FUEL',8.761,.747,'#8c2c20',material=68)
    for x,y,i in ((-10.126,2.5,6),(3.491,.663,3),(10.443,-2.982,5)):
        park(s,x,y,-92.,i,.052)
    spot(s,1.169,2.392,0.,4,.053,DAILY)
    spot(s,-8.774,1.373,-73.,6,.053,DAILY)
    for x in (-7.42,0.,7.42):footprint(s,x,0.,1.442,8.219,0)
    s.scene.stats['filling_stations']+=1

def curbmarket(s,key=0):
    for j in range(3):
        x=5.32*(j-1)
        t=s.sub(x,.0)
        yards.patio(t,(j+key)%4,[1,3,0][(j+key)%3])
        if j!=1:yards.planter(t.sub(-2.191,0.,0,pi*.5),3.2,j+1)

def air(p):
    s=p.sites[2][1]
    airport_square(s)
    # Airport road, back lane and the two one-way terminal connectors.
    # Connections and crossings have a distinct elevation from adjacent
    # pavements. The east approach goes on to the bridge to Jiankou.
    cuts=[(x,6.42) for x in (-122.,-72.,72.,137.)]+[(x,3.38)for x in (-38.,0.,38.)]
    yards.lane(s.sub(0.,-48.494),302.,13.096,.037,cutouts=cuts,signals=(-38.,0.,38.,91.,-90.))
    for a in (-1,1):
        x=72.*a
        yards.lane(s.sub(x,-58.15,.0,pi*.5),95.795,11.989,.039,cutouts=[(9.656,6.582),(-30.809,4.734),(32.339,6.35)])
        yards.crossing(s.sub(x,-57.891,.0,pi/2),11.84,3.818,.076)
        yards.crossing(s.sub(x,-38.627,.0,pi/2),11.84,3.818,.076)
        yards.surface(s,a*91.,-26.898,25.671,29.87,52,yards.PAVEMENT,.116)
        yards.parking(s.sub(a*90.,-36.621,.0,-a*pi*.5),3,5.152,2.741,int(40+20*a),.87,.133)
        for u in (83.721,96.747):pit(s.sub(a*u,-39.336,.116),1 if a<0 else 3,6.384)
        yards.post(s.sub(x+a*7.741,-35.86,.12,pi*.5),'航站楼   T1     ↑','北湾机场    /    DEPARTURES')
        yards.surface(s,x,-7.271,11.975,4.88,60,yards.CONCRETE,.032)
    yards.lane(s.sub(-12.05,-89.03),241.412,8.551,.043,paint=None,cutouts=[(-59.95,5.94),(84.05,5.94),(0,4.5)])
    # Main hotel street has a deeper paved arcade than the rear service
    # lane. The lowest concrete mat also seals joints between the plots.
    yards.surface(s,.0,-69.949,131.95,29.812,52,yards.PAVEMENT,.107)
    yards.jointed(s,0.,-58.011,131.884,5.822,52,(.561,.494,.428),.119,1.967)
    north_inn(p)
    tall(s.sub(0.,-64.493,.126,pi),[
        (54.87,.0,15.764,('南北斋食府','diner',3,2,1)),(10.226,.26,16.281,('北湾航空服务处','lobby',4,3,2)),
        (-7.246,.0,15.681,('湾区手机专营','phone',2,4,4)),(-26.435,1.46,15.014,('航站路茶餐厅','diner',3,1,3)),
        (-44.94,1.406,16.339,('环球旅行社','lobby',4,3,0))],2)
    low(s.sub(0,-64.272,.132,pi),[(-59.678,.17,1,3)],2)
    for x in (-53.143,-30.036,-11.549,25.017,41.249):
        if x==-30.036:continue
        t=s.sub(x,-60.85,.134,pi)
        for j in (-1,1):
            if x==-11.549 and j==1:continue
            yards.patio(t.sub(3.411*j,0.),(int(abs(x))+j)%4,3 if j>0 else 1)
    lit_walk(s,[-63.7,-44.6,-29.7,-18.49,-5.94,8.33,21.491,31.75,45.472,58.84],-55.966,.134,0,True)
    for x in (-33.814,2.965,55.692):hydrant(s.sub(x,-56.14,.133))
    for x in (-53.,-19.,9.,37.):
        walk(s,x-8.116,-57.757,x+18.,-57.984,.139,hours=(6,23))
        walk(s,x+2.381,-58.853,x-10.911,-58.821,.134,-1,(7,21))
    for x in (-60.,-22.,16.,52.):
        spot(s,x,-56.84,87.,z=.144,hours=RETAIL,clip=TALK)
        spot(s,x+.15,-55.941,-103.,z=.144,hours=RETAIL)
    # Rental offices, coach layby and service yard, surrounded by a
    # second row of smaller shops along the older road.
    yards.surface(s,-101.,-69.867,45.789,29.559,60,yards.CONCRETE,.076)
    low(s.sub(-101.142,-60.46,.099,pi),[(-15.626,.31,15,2),(-3.583,.17,20,5),(9.662,1.034,2,1)],3)
    yards.parking(s.sub(-99.943,-77.275,.0,pi),13,5.341,2.734,181,.78,.095)
    yards.post(s.sub(-82.557,-55.931,.114,pi),'租车服务     →','CAR RENTAL  /  P2')
    yards.surface(s,-116.98,-25.44,26.081,32.95,8,ASPHALT,.043)
    for i in range(4):parked(s.sub(-120.271,-12.711-7.281*i,.053,.273),i%3)
    for a in (-1,1):
        yards.lane(s.sub(132.*a,-23.043,.0,pi*.5),37.864,8.271,.035)
        yards.surface(s,a*132.,-3.745,34.262,1.367,8,ASPHALT,.027)
    yards.surface(s,.0,-108.416,131.909,30.178,60,yards.CONCRETE,.067)
    low(s.sub(-5.,-99.769,.079,pi),[(51.783,.4,6,2),(39.165,.416,8,0),(22.782,-1.,12,4),(10.582,.13,23,6),
        (-5.341,.091,21,3),(-16.964,.527,9,1),(-44.396,.931,18,2),(-56.261,.144,7,5)],4)
    lit_walk(s,[-62.,-49.,-33.,-18.,-3.,8.,18.,33.,48.,61.],-94.647,.089,1)
    yards.parking(s.sub(-23.,-117.658,.0,pi),23,5.12,2.726,79,.45,.093)
    yards.parking(s.sub(37.832,-117.666,.0,pi),18,5.109,2.734,47,.77,.094)
    for i,x in enumerate((-42.,-6.,25.)):
        walk(s,x-10.143,-96.295,x+18.137,-96.472,.098,hours=RETAIL)
    refuel(s.sub(102.314,-69.328,.0,pi))
    yards.surface(s,110.,-106.421,62.68,26.013,8,ASPHALT,.034)
    yards.parking(s.sub(104.831,-100.317,.0,0.),18,5.147,2.725,348,.78,.05)
    yards.parking(s.sub(104.831,-114.227,.0,pi),18,5.147,2.725,714,.52,.05)
    yards.post(s.sub(82.841,-94.729,.043),'P3   长停区','LONG STAY')
    for x in range(82,140,14):
        lamp(s.sub(x,-118.39,.063,pi),1,1.326)
        pit(s.sub(x,-95.235,.059),1+x%3,6.988)
    for i,x in enumerate([-147.,-161.,152.,169.]):
        for j in range(6):
            t=s.sub(x+1.71*sin(i+j),-25.-j*14.)
            h=float(height(p.h,t.xy(0,0)[None])[0])
            if h<s.origin[2]-.2:continue
            t.plant(10+(i+j)%3,0,0,h-s.origin[2]-.046,6.479+1.731*sin(x+j),i+x+j,10)
    trace(s,'sky_hotel',[(0.,-4.217,.117),(0.,-30.312,.062),(0.,-55.6,.106),(.0,-57.592,.141),(-34.51,-57.611,.133),(-34.51,-66.426,.162)])
    trace(s,'sky_parade',[(-58.421,-57.662,.141),(60.463,-57.662,.141)])
    p.destination('北湾机场 · 接驳站',s,-21.614,-25.454,.162)
    p.destination('空港后街',s,-14.121,-96.254,.112)

