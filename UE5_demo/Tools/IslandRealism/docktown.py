"""Landside port streets. SW has an older village with a fish market.
The NE bus concourse and commercial buildings face the fast ferry office."""
from porttown import *
import sealink,wirework,freight
from marine import rope,ring,PILOT,FLAME,GRIP

ROAD=37.522
ENTRANCE=51.774
HOTEL=(-18.312,-39.572)
LEVELS=(4,6)

def causeway(s,east):
    tag='ne' if east else 'sw'
    # End roll uses the surveyed left and right edges of the old road.
    if east:
        sealink.bridge(s,'fastlink',[(-143.528,ROAD,.064),(-151.735,37.694,.071),
            (-164.256,39.713,.197),(-175.81,46.828,.341),(-185.316,57.959,.438),
            (-191.147,70.567,.415),(-192.331,79.315,.319)],span=11.593,join=True)
    else:
        sealink.bridge(s,'packetrd',[(-92.117,69.788,.061),(-92.111,79.351,.101),
            (-90.426,93.583,.735),(-84.857,118.619,2.621),(-81.166,139.361,4.134),
            (-80.752,148.39,4.279),(-80.628,157.423,4.37)],span=11.717,join=True)
        trace(s,'swhigh',[(-92.117,37.5,.077),(-92.117,78.223,.093)])
    # The main road crosses the gangway axis only beyond the hall.
    # Boarding passengers use a raised crossing and a bus pullout.
    yards.surface(s,.0,47.26,288.174,46.928,60,yards.CONCRETE,.023)
    # The northeastern expressway turns over the harbour. The pier at
    # (134.82,42.06) needs a kerb on its seaward side and a recessed
    # street junction to the west of the column.
    end=129.771 if east else 136.
    road=36.291 if east else ROAD
    width=9.231 if east else 11.593
    gap=[(-138.511,4.37),(-62.713,4.661),(.0,3.362),(84.216,4.922),(end,5.331)]
    if not east:gap.append((-92.117,6.318))
    yards.lane(s.sub(.0,road),287.243,width,.057,cutouts=gap)
    if east:
        yards.surface(s,.0,42.123,287.31,2.471,52,yards.PAVEMENT,.091)
        # Keep the end junction flush where the approach meets this kerb.
        yards.surface(s,-141.373,42.196,4.531,2.361,8,ASPHALT,.101)
    for x in (-57.186,0.,77.916):
        yards.crossing(s.sub(x,road,0.,pi*.5),width-.181,3.212,.065)
    # The continuation of the roofing ends short of the pedestrian kerb.
    yards.jointed(s,.0,27.236,286.94,8.936,52,(.423,.403,.376),.106,2.377)
    yards.surface(s,.0,55.521,287.414,24.473,52,yards.PAVEMENT,.093)
    yards.jointed(s,.0,47.342,285.66,7.693,52,(.51,.476,.442),.126,2.067)
    # Inside corners where local streets join the upper road are kept
    # clear and passable with no extraneous line paint across the junction.
    for x in ((-136.925,-62.713,84.216,end)if east else(-136.925,-62.713,84.216,end,-92.117)):
        yards.lane(s.sub(x,55.861 if east else 57.126,.0,pi*.5),30.214 if east else 27.684,11.709 if x==-92.117 else 7.722,.149,
            cutouts=[(10.418,4.117)],paint=None,arrows=False)
    yards.lane(s.sub(.0,69.672),279.632,6.318,.143,arrows=False,paint=None,cutouts=gap)
    for x in (-85.263 if not east else -128.173,-56.272,78.314,124.523 if east else 130.625):
        lamp(s.sub(x,63.832,.108),1)
        grate(s.sub(x+1.639,65.772,.107),True)
    trace(s,tag+'_drive',[(-140.1,road,.069),(140.03,road,.069)])
    trace(s,tag+'_return',[(end,road,.086),(end,69.382,.15),(-136.925,69.382,.15),(-136.925,road,.086)])
    trace(s,tag+'_arrival',[(.0,22.559,.101),(.0,34.524,.062),(.0,41.36,.075),(.0,46.483,.146)])

def stop(s,east):
    side=-1 if east else 1
    name='东北港     K8   /   环岛口' if east else '西南港    K7   /   老城'
    curbside(s,side*19.261,29.49,14.377,name,-1,True)
    for j,u in enumerate((9.173,16.114,23.096,30.483)):
        x=-side*u
        park(s,x,33.517,178.+j,4 if j==2 else 6,.094)
        spot(s,x-1.088,30.214,87.,4,.119,DAILY,TALK)
        suitcase(s.sub(x+.143,30.531,.128,.318*j),j)
        if not j%2:spot(s,x+.313,29.616,156.,3,.132,DAILY)
    for a in (-1,1):
        for x in (4.676,8.003,32.289,37.236,42.724):
            bollard(s.sub(a*x,31.184,.119),TEAL if east else GRIP)
        for x in (6.171,35.676,51.442):
            lamp(s.sub(a*x,30.721,.141,pi),0)
        for i,u in enumerate((11.839,29.936,46.937)):
            x=a*u
            if i!=0:pit(s.sub(x,25.462,.119),1+i,5.713)
            seats(s.sub(x+1.491*a,25.539,.117,pi),4,(i+east)%3,(11,1,3)[i])
            binbox(s.sub(x-2.221*a,25.826,.114,.163))
        walk(s,a*1.736,24.011,a*1.736,31.032,.122)
        walk(s,a*5.731,27.011,a*30.411,27.085,.12)
        rack(s.sub(a*6.814,24.751,.116),3)
    yards.post(s.sub(5.564*side,25.884,.122,pi),'候 船 大 厅    ↑','旅客入口    /    携带船票')
    yards.post(s.sub(-41.358*side,27.298,.131,pi),'M1   环岛地铁    ↑','METRO    /    ISLAND LOOP')
    yards.post(s.sub(40.826*side,27.237,.121,pi),'沿海步道    →','WATERFRONT')
    yards.post(s.sub(-105.119 if not east else -122.319,44.099,.161),'西南街    /   出港' if not east else '环岛路   /   出港','ISLAND HIGHWAY')
    trace(s,('ne' if east else 'sw')+'_coach',[(0.,27.818,.122),(side*19.706,27.818,.125)])
    # A short lateral connection to the existing M1 station.
    x,y=(-48.,2.) if not east else (47.,4.)
    trace(s,('ne' if east else 'sw')+'_metro',[(x+side*3.129,y,.058),(x+side*7.824,y,.062),
            (x+side*7.824,19.721,.049),(x+side*7.824,28.116,.114),(.0,28.116,.124)])

def shops(s,east):
    j=int(east);tag='ne' if east else 'sw'
    x=HOTEL[j]
    yards.jointed(s,x,58.739,26.487,16.513,52,yards.PAVEMENT,.161,2.068)
    inns.hotel(s.sub(x,ENTRANCE,.174),2+j,LEVELS[j])
    trace(s,tag+'_hotel',[(.0,46.483,.142),(x,46.483,.14),(x,51.721,.185),(x,55.682,.191)])
    if east:
        tal=[(-14.785,.13,15.5,('海滨邮政局','lobby',3,3,0)),(31.324,.432,15.942,('蓝潮海产馆','diner',3,0,4)),
             (60.144,.183,16.731,('鸣笛通讯','phone',3,2,1))]
        lowrow=[(2.648,.527,23,5),(-74.137,.587,15,4),(-86.557,.259,6,3),(-98.947,1.431,18,6),(-111.733,.331,17,1),
            (-124.377,.081,14,7),(95.266,.323,10,6),(107.019,.097,1,5),(119.887,.13,12,3)]
    else:
        tal=[(-45.418,.113,16.481,('店口海味行','mart',3,2,3)),(8.544,.093,17.226,('岚湾鱼市酒家','diner',4,0,0)),
            (26.196,.921,15.846,('候潮钟表行','lobby',3,4,2))]
        lowrow=[(43.116,.177,5,1),(55.627,.461,6,4),(69.426,.27,19,3),
            (-76.335,.113,13,2),(-106.738,.053,15,0),(-119.511,.093,1,7),(97.425,.211,8,1),
            (109.677,.082,20,5),(122.661,.84,21,0)]
    block=13+j
    tall(s.sub(.0,51.391,.142),tal,block)
    low(s.sub(.0,51.287,.141),lowrow,block)
    lit_walk(s,[-130.392,-116.824,-102.6,-82.669,-70.062,-52.772,-37.619,-29.081,-14.739,
         -6.231,8.449,18.923,31.692,42.693,54.747,69.877,91.612,100.318,115.715,121.043],44.193,.153,j+1)
    # Café patios set back from the landing; no through-pedestrian route
    # crosses a chair or any hotel door swing.
    for i,u in enumerate(([26.272,34.671,-82.313]if east else [3.218,52.184,100.615])):
        yards.patio(s.sub(u,49.218,.138),i+j,3 if i!=1 else 2)
    for a in (-1,1):
        walk(s,a*2.184,46.08,a*53.412,46.122,.149)
        walk(s,a*4.179,47.183,a*41.433,47.239,.161,19)
        y=47.531 if east and a>0 else 45.746
        walk(s,a*91.117 if a>0 else -127.198,y,125.738 if a>0 else -102.238,y,.132,3)
        for i in range(2):
            spot(s,a*(14.671+i*8.139),44.512,77.,-1,.131,DAILY,TALK)
            spot(s,a*(15.021+i*8.139),45.418,-92.,3+i,.134,DAILY)
        yards.parking(s.sub(a*107.631,63.477,.0,pi),5,4.621,2.513,71+j+2*a,.73,.127)
    trace(s,tag+'_fronts',[(-54.147,46.174,.156),(74.327,46.174,.154)])
    if east:underbridge(s)
    s.scene.stats['port_hotels']+=1

def underbridge(s):
    # Pile guards, seating and a bicycle stand fit the irregular spans.
    for i,(x,y)in enumerate([(16.70,60.11),(45.89,53.72),(75.46,49.25),(105.05,44.89),(134.82,42.06)]):
        t=s.sub(x,y,.119)
        footprint(s,x,y,3.433,3.443,0,None,1)
        b=Mesh()
        for z in (.391,.782,1.173):
            tube(b,69,PILOT if z!=.782 else IRON,(0.,.0,z),(0.,.0,z+.191),1.392,12)
        t.put(b,1)
        if i<3:
            for a in (-1,1):
                bollard(t.sub(a*2.021,.0,.0),PILOT)
    for i,x in enumerate((12.177,20.603,42.524,49.196,72.813)):
        seats(s.sub(x,54.391 if i<2 else 57.961,.108),4,2,i%3)
    for i,x in enumerate((11.928,21.934,45.571,73.173)):
        rack(s.sub(x,62.376,.113),4)
    yards.planter(s.sub(14.947,53.174,.112),6.041,2)
    yards.planter(s.sub(45.723,50.767,.115),5.118,3)
    yards.planter(s.sub(76.343,53.867,.124),4.738,1)
    walk(s,10.324,51.284,21.941,51.284,.117,4)
    walk(s,43.681,59.869,50.24,59.853,.116,-1)

def quarters(p):
    for j in (4,5):
        s=p.sites[j][1]
        causeway(s,j==5)
        stop(s,j==5)
        shops(s,j==5)

