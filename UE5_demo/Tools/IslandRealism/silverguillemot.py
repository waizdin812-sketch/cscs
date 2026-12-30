"""Silver Osmanthus Road. Everyday shopping, a public banking hall and
a shaded bus-side forecourt shared by the two businesses.
"""
from publicworks import *
from marine import ring

FOREST=(.043,.139,.091)
CHALK=(.789,.796,.707)
DAWN=(.711,.511,.263)
PINE=(.119,.297,.183)
SAFFRON=(.844,.342,.067)
RUBY=(.413,.041,.018)
VERDE=(.092,.202,.169)
BASALT=(.173,.171,.146)

@lru_cache(maxsize=4)
def atm(k):
    g,d=Mesh(),Mesh()
    cap(g,68,BASALT,.0,.0,.0,1.244,.813,.182)
    cap(g,69,STEELWORK,.0,.0,.18,1.233,.791,1.988)
    box(d,69,CHALK,.0,-.412,1.337,1.116,.061,.773)
    box(d,68,IRON,.0,-.453,1.389,.746,.043,.479)
    box(d,12,(.031,.181,.19),.0,-.482,1.389,.677,.024,.446)
    for i in range(2):
        x=.452*(2*i-1)
        for j in range(4):
            box(d,68,SLATE,x*1.057,-.473,1.228+j*.111,.104,.045,.051)
            box(d,69,(PINE,SAFFRON)[k],x*.52,-.495,1.236+j*.081,.179,.009,.057)
            box(d,59,CHALK,x*.519,-.504,1.236+j*.081,.103,.01,.012)
        box(g,68,BRUSH,.588*(2*i-1),-.524,1.312,.051,.351,.823)
    box(g,68,ALLOY,.0,-.521,.945,1.021,.517,.083)
    box(d,8,BLACK,.0,-.452,.739,.442,.183,.091)
    for i in range(3):
        for j in range(4):
            box(d,68,RAIL,-.137+.072*j,-.515-.064*i,.995,.049,.045,.021)
    return g,d

def bank(t):
    gardenbuilding(t,'澜湾银行   银桂支行','LANWAN BANK     /     SILVER OSMANTHUS',18.471,14.57,2,VERDE,'#124837',False,True,53,5.428)
    # A second, fluted cornice, deep sandstone portico and bronze coin crest.
    g,d=Mesh(),Mesh()
    for x in (-8.514,-5.736,-3.27,3.27,5.736,8.514):
        tube(g,53,MAGNOLIA,(x,-1.514,.021),(x,-1.514,5.358),.291,13,.229)
        for z,r,l in ((.0,.487,.24),(.24,.384,.117),(.35,.344,.15),(4.961,.334,.107),(5.071,.392,.241)):
            tube(d,0,BEIGE,(x,-1.514,z),(x,-1.514,z+l),r,12)
        for j in range(6):
            a=j*pi/5
            tube(d,53,DAWN,(x+.281*cos(a),-1.514-.281*sin(a),.497),
                 (x+.248*cos(a),-1.514-.248*sin(a),4.97),.029,5)
        footprint(t,x,-1.514,.712,.791,0)
    for j in range(3):
        box(g,0,MAGNOLIA,.0,-1.11,5.321+j*.171,18.964+j*.184,2.971+.167*j,.166)
        box(d,68,COPPER,.0,-2.641-.083*j,5.257+j*.171,19.094,.076,.044)
    for x in (-1.1,1.1):
        cap(g,68,VERDE,x,-1.577,5.63,.124,.118,1.316)
    tube(g,68,COPPER,(.0,-1.316,6.496),(.0,-1.972,6.496),1.22,29)
    tube(d,68,FIRGREEN,(.0,-1.985,6.496),(.0,-2.104,6.496),1.083,29)
    for a in (-1,1):
        for i in (-1,1):
            d.beam(68,COPPER,(.0,-2.136,6.496+a*.757),(i*.737,-2.136,6.496),.168,.089)
    box(d,68,COPPER,.0,-2.136,6.496,.51,.073,.51)
    # Window dividers and a writing shelf on the public side of the glass.
    for j in range(4):
        x=-5.03+2.923*j
        cap(g,0,BEIGE,x,8.888,.0,2.928,.969,1.094)
        cap(g,0,CHALK,x,8.827,1.086,2.926,1.228,.111)
        cap(g,70,GLASS,x,8.922,1.384,2.926,.056,1.833)
        box(d,68,BRUSH,x,8.917,1.389,2.879,.169,.059)
        tube(d,68,BASALT,(x+.183,8.898,1.792),(x+.183,8.79,1.792),.122,12)
        for q in range(5):
            box(d,68,BRUSH,x+.181,8.723,1.739+.023*q,.184,.072,.01)
        box(g,68,VERDE,x,8.931,3.311,2.926,.871,.352)
        for a in (-1,1):
            cap(g,68,BRUSH,x+a*1.406,8.921,1.171,.113,.122,2.212)
            box(d,68,BASALT,x+1.304*a,8.512,1.398,.042,.641,.311)
        shopfit.till(d,x-.671,9.079,1.203)
        named(t.sub(x,8.349,3.303),'0%d   %s'%(j+1,('个人储蓄','现金业务','综合业务','对公业务')[j]),2.392,.387,'#154236',style='plain')
        spot(t,x-.238,10.163,-91.,3+j%2,.012,(8,18))
        if j%2:spot(t,x+.074,7.56,94.,18 if j==1 else 4,.023,(9,17),TALK)
        for i in range(3):box(d,34,LINEN,x+.428+i*.07,8.432,1.216+.013*i,.241,.241,.011)
    footprint(t,-.661,8.881,11.9,1.223,0)
    for k in range(2):
        u=t.sub(7.04,3.163+1.919*k,.0,-pi/2)
        v,b=atm(k)
        u.put(v,10,True);u.put(b,1)
        named(u.sub(.0,-.478,1.917),'ATM   0%d'%(k+1),1.018,.261,'#1c523f',style='plain')
        footprint(u,.0,.0,1.386,1.356,0)
    for i in range(2):
        for j in range(2):
            bench(t.sub(-5.864+i*2.736,2.652+j*1.984,.0,pi),2,2-j)
    # Safe deposit drawers on the back wall, including the key escutcheons.
    for j in range(15):
        x=-6.116+.719*j
        box(g,68,BASALT,x,13.872,1.416,.729,.713,2.734)
        for i in range(8):
            z=.249+i*.339
            box(d,68,ALLOY,x,13.469,z,.664,.092,.299)
            box(d,68,COAL,x+.204,13.421,z,.064,.013,.089)
            box(d,68,SLATE,x-.071,13.398,z,.237,.081,.047)
    for a in (-1,1):
        box(g,6,TEAK,2.841,4.334+.821*a,.517,.283,.389,.983)
    cap(g,22,MAGNOLIA,2.856,4.332,1.009,1.141,2.337,.073)
    box(d,59,LAMP,2.88,3.998,1.1,.315,.241,.032)
    spot(t,5.761,3.24,.0,18,.027,DAILY)
    spot(t,1.903,3.869,5.,4,.01,OFFICE)
    spot(t,-7.974,2.032,43.,10,.019,(8,20))
    walk(t,-6.581,6.036,4.683,6.142,.021,3,OFFICE)
    named(t.sub(1.768,14.312,3.781),'澜 湾 银 行',6.717,.991,'#194535',second='LANWAN   BANK',frame=COPPER)
    t.put(g,10,True);t.put(d,1)
    landmark(t,'澜湾银行银桂支行',.0,-2.719,-.034)
    sound(t,'Counting',-2.223,9.622,1.424,17.,.311,4.,(8,18))
    sound(t,'Chiller',5.146,7.163,3.576,18.,.101)
    measured_path(t,'branch_hall',[(.0,-4.832,-.033),(.0,.22,.036),(.0,6.447,.033),(.397,7.491,.027)],True)
    measured_path(t,'branch_atm',[(.0,1.31,.041),(4.756,1.314,.022),(4.869,4.924,.027),(5.619,5.094,.017)])
    t.scene.stats['banking_windows']=4
    t.scene.stats['atm_machines']=2

FIRGREEN=(.064,.168,.129)


@lru_cache(maxsize=2)
def trolley():
    g=Mesh()
    for a in (-1,1):
        x=.267*a
        for b in (-1,1):
            y=.34*b
            tube(g,68,BRUSH,(x,y,.073),(x,y,.234),.026,6)
            tube(g,8,COAL,(x-.024,y,.081),(x+.024,y,.081),.073,9)
            tube(g,68,SLATE,(x,y,.186),(x,y*1.16,.898),.024,6)
        tube(g,68,ALLOY,(x,-.473,1.003),(x,.217,.221),.018,7)
        for i in range(11):
            y=i*.0773-.389
            box(g,68,BRUSH,x,y,.69,.009,.012,.369)
        for h in (.224,.511,.621,.743,.858,.896):
            box(g,68,ALLOY,x,.0,h,.02,.793,.021)
            box(g,68,ALLOY,.0,.389*a,h,.534,.016,.017)
        tube(g,69,FIRGREEN,(x,-.412,.883),(x,-.515,1.009),.024,6)
    tube(g,69,PINE,(-.316,-.512,1.012),(.316,-.512,1.012),.032,7)
    box(g,68,ALLOY,.0,.0,.5,.534,.79,.023)
    return g

@lru_cache(maxsize=4)
def stand(k):
    g,d=Mesh(),Mesh()
    if k==0:
        shopfit.shelves(d,.0,.0,2,5)
        cap(g,68,SLATE,.0,.148,.0,3.04,.18,1.928)
        cap(g,68,SLATE,.0,.0,.0,3.067,.482,.247)
        for j in range(5):
            box(d,69,PINE,.0,-.217,.276+.397*j,3.079,.027,.083)
            for x in range(12):
                box(d,59,LAMP,(x-5.5)*.243,-.236,.268+.397*j,.123,.011,.048)
    else:
        cap(g,68,SLATE,.0,.0,.0,2.829,.911,.421)
        cap(g,69,FIRGREEN,.0,.346,.0,2.842,.3,2.476)
        for i in range(3):
            x=.926*(i-1)
            cap(d,70,GLASS,x,-.326,.431,.861,.024,1.659)
            cap(d,68,BRUSH,x+.452,-.331,.419,.039,.043,1.72)
            cap(d,68,ALLOY,x+.376,-.39,.926,.023,.046,.673)
            for j in range(4):
                z=.513+.389*j
                box(d,68,CEMENT,x,.0,z,.924,.582,.042)
                shopfit.stock(d,x,-.067,z+.023,.836,.138,j+i+3*k)
        for a in (-1,1):cap(g,68,SLATE,1.418*a,.0,.106,.076,.924,2.357)
        box(g,68,SLATE,.0,.0,2.287,2.957,.949,.361)
        box(d,67,LAMP,.0,-.213,2.097,2.839,.091,.028)
        for j in range(5):box(d,68,STEELWORK,.0,-.468,.135+j*.05,2.64,.033,.018)
    return g,d

def supermarket(t):
    gardenbuilding(t,'银 桂 生 活 超 市','FRESH FOOD    •    DAILY GOODS    /    06:00 – 23:00',26.3,19.01,3,
                   FIRGREEN,'#235039',True,True,1,4.584)
    g,d=Mesh(),Mesh()
    # Produce bins on a lower plinth near the entrance. A main cross-aisle
    # leads past three working checkouts to the freezer wall at the back.
    for i in range(2):
        x=-9.881+i*4.229
        for j in range(2):
            y=4.131+3.239*j
            cap(g,6,BEIGE,x,y,.0,2.387,1.239,.731)
            box(g,68,FIRGREEN,x,y,.741,2.479,1.301,.079)
            for r in range(3):
                k=i*6+j*3+r
                xx=x+.773*(r-1)
                for side in (-1,1):
                    q=t.sub(xx,y+.301*side,.794,(1+side)*pi/2)
                    q.put(produce.batch(k),3)
                produce.price(t.sub(xx,y-.602,.796),k)
            footprint(t,x,y,2.473,1.289,0)
    for j in range(3):
        x=3.447+j*3.073
        cap(g,69,PINE,x,3.833,.0,.998,3.051,.889)
        box(g,68,ALLOY,x,3.833,.891,1.119,3.167,.094)
        box(d,68,COAL,x,4.579,.945,.883,1.363,.042)
        for i in range(10):box(d,68,BRUSH,x,2.438+i*.092,.961,.897,.052,.027)
        shopfit.till(d,x,3.519,.949)
        tube(d,68,ALLOY,(x+.438,4.77,.943),(x+.438,4.77,2.611),.028,7)
        named(t.sub(x+.438,4.77,2.682),'收银   0%d'%(j+1),.914,.343,'#b34717',style='plain')
        spot(t,x+.983,3.311,-174.,3+(j&1),.011,(6,23))
        if j!=1:spot(t,x-.996,4.192,-11.,19 if not j else 4,.018,(7,22))
        footprint(t,x,3.831,1.122,3.153,0)
    for i,caption in enumerate(('粮油米面','调味烘焙','休闲零食','茶饮咖啡','个人护理','家居清洁')):
        x=-10.294+3.426*i+(3.418 if i>2 else .0)
        for y in (11.436,14.519):
            for a in (-1,1):
                u=t.sub(x+.219*a,y,.0,a*pi/2)
                v,b=stand(0)
                u.put(v,10,True);u.put(b,3)
        for a in (-1,1):
            tube(d,68,SLATE,(x+.697*a,9.911,2.78),(x+.697*a,9.911,4.541),.014,6)
        named(t.sub(x,9.911,2.641),caption,1.837,.489,'#296341' if i%2 else '#a64414',style='plain',back=True)
        footprint(t,x,12.939,.964,6.216,0)
    for j in range(8):
        x=(j-3.5)*3.031
        u=t.sub(x,18.238)
        v,b=stand(1+j%3)
        u.put(v,10,True);u.put(b,3)
        named(u.sub(.0,-.502,2.296),('海鲜水产','低温乳品','肉禽速冻','果汁饮料')[j//2],2.034,.294,'#103a47')
    footprint(t,.0,18.228,24.311,1.031,0)
    for j in range(7):t.sub(-11.162+j*.717,1.221,.0,-.12+.037*j).put(trolley(),10,True)
    footprint(t,-9.171,1.192,5.217,1.027,0)
    for j in range(6):produce.basket(t.sub(1.829,1.214,.082+.093*j),j,FIRGREEN)
    t.put(g,10,True);t.put(d,3)
    walk(t,.031,2.761,.071,17.261,.033,20,(7,22))
    walk(t,-11.921,8.941,10.811,8.927,.024,4,(6,22))
    walk(t,1.698,15.936,1.728,10.627,.017,3,(9,21))
    spot(t,-7.417,4.827,161.,18,.013,(7,19))
    spot(t,-4.932,11.981,14.,6,.013,(6,22))
    spot(t,6.972,16.978,88.,19,.013,(6,22))
    spot(t,-3.981,6.113,104.,18,.013,(8,21))
    landmark(t,'银桂生活超市',.0,-2.632,-.04)
    sound(t,'Grocer',6.277,3.391,.981,24.,.347,4.,(6,23))
    sound(t,'Market',-6.317,4.314,1.546,19.,.198,3.,(6,22))
    sound(t,'Chiller',-1.137,17.972,1.186,15.,.206)
    measured_path(t,'groceries',[(.0,-4.943,-.036),(.0,1.242,.031),(.0,17.087,.022),(9.347,17.016,.021)],True)
    measured_path(t,'checkout',[(.0,8.919,.03),(5.03,8.931,.031),(5.031,1.343,.017),(.0,1.23,.016)])
    measured_path(t,'produce',[(.0,5.739,.021),(-11.662,5.717,.026),(-11.718,8.919,.021),(.0,8.917,.027)])
    t.scene.stats['checkout_lanes']+=3
    t.scene.stats['supermarket_chillers']+=8

def street(p):
    s=parcel(p,'branch',True,8.928)
    yards.surface(s,.0,-15.681,50.811,13.147,8,ASPHALT,.064)
    yards.jointed(s,.0,-6.271,50.776,6.311,52,BEIGE,.074,2.131)
    yards.jointed(s,-10.593,-2.521,27.311,3.232,7,COBBLE,.08,1.738)
    yards.jointed(s,14.322,-1.563,19.611,5.421,52,SANDSTONE,.084,1.749)
    bank(s.sub(14.47,.98,.148))
    supermarket(s.sub(-10.431,-1.36,.148))
    b=Mesh()
    for a in (-1,1):
        avenues(s,a*15.58,-20.8,17.884,int(a)+2,.044)
        for i in range(6):
            x=(6.114+3.087*i)*a
            if i in (0,2,3,5):park(s,x,-12.319,-90.+i*.73,3*i+int(a),.082)
            patchtop(b,61,MAGNOLIA,x-1.531,-12.481,.082,.11,5.233)
            patchtop(b,61,MAGNOLIA,x,-9.838,.083,3.082,.113)
        for j in range(4):tree(s,25.59*a,-6.134+7.867*j,2*j+int(a))
        for j in range(2):tree(s,a*(4.293+16.946*j),19.897,j+3,6.4,False,.01)
        bench(s.sub(22.411*a,-7.171,.089),int(a)+1,1)
        lamp(s.sub(23.998*a,-9.187,.073))
        binbox(s.sub(3.731*a,-7.823,.097))
        bollard(s.sub(a*1.419,-8.971,.091))
    for j in range(7):patchtop(b,61,MAGNOLIA,.0,-16.412+1.086*j,.084,3.436,.459)
    s.put(b,11)
    walk(s,-21.301,-6.144,22.243,-6.212,.094,19)
    walk(s,-10.217,-7.719,-10.344,1.932,.12,4,(7,21))
    walk(s,14.395,-7.11,14.363,2.889,.121,3,OFFICE)
    sound(s,'Rubber',1.195,-16.326,.972,34.,.167)
    measured_path(s,'branch_access',[(.0,-22.411,.093),(.0,-6.077,.091),(14.47,-6.077,.093),(14.47,1.491,.169)])
    measured_path(s,'store_access',[(.0,-6.074,.096),(-10.431,-6.072,.092),(-10.431,-.476,.173)])
