"""Westhaven sort and transfer yard. The public scale, sorted skips and
the covered mixed waste line have separate pedestrian routes. Local views
of the conveyor share a roller model and a small set of crushed bales.
"""
from workshed import *
import marine,guild,keel
PAPER=(.487,.354,.186)
FILM=(.512,.521,.492)
MULCH=(.241,.154,.069)
SKIPS=((.078,.289,.207),(.051,.221,.346),(.763,.321,.026),(.406,.091,.035))
SHEEN=(.299,.442,.408)
WHITE=(.69,.663,.62)

@lru_cache(maxsize=12)
def bale(k):
    g,d=Mesh(),Mesh()
    rng=np.random.default_rng(k+162921)
    c=(PAPER,FILM,MULCH)[k%3]
    box(g,4 if k%3==0 else 53,c,.0,.0,.511,1.381,1.127,1.013)
    for side in (-1,1):
        for j in range(19):
            x,y,h,w=rng.random(4)
            x=x*.382-.191;y=y*.668-.334
            z=.033+j*.051
            tone=tint(c,.581+.642*w)
            if k%3==1 and w<.196:tone=SKIPS[j%4]
            box(d,4 if k%3==0 else 69,tone,x,.554*side,z,1.016+.312*h,.049+.083*h,.031+.018*w)
            box(d,51,tone,.698*side,y,z,.063+.041*w,.488+.277*h,.028)
    for x in (-.442,.401):
        for a in (-1,1):box(d,68,RAIL,x,.634*a,.515,.031,.018,1.034)
        box(g,68,RIVET,x,.0,1.022,.038,1.283,.019)
    return g,d

@lru_cache(maxsize=8)
def skip(k,filled):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=SKIPS[k]
    box(g,9,OXIDE,.0,.0,.131,2.118,3.636,.199)
    for a in (-1,1):
        for x in (-.76,.76):
            tube(g,9,RAIL,(x-.221,a*1.536,.16),(x+.221,a*1.536,.16),.156,9)
        q=[(a*1.057,-1.786,.143),(a*1.057,1.794,.143),(a*1.157,2.34,1.588),(a*1.157,-2.34,1.588)]
        g.face(59,c,q,normal=(a,.0,.0))
        g.face(9,OXIDE,[(x-a*.084,y,z)for x,y,z in q],normal=(-a,.0,.0))
        q=[(1.054,a*1.791,.131),(-1.054,a*1.791,.131),(-1.164,a*2.35,1.609),(1.161,a*2.35,1.609)]
        g.face(59,c,q,normal=(.0,a,.0))
        g.face(9,OXIDE,[(x,y-a*.079,z)for x,y,z in q],normal=(.0,-a,.0))
        box(g,9,c,1.129*a,.0,1.599,.161,4.868,.171)
        box(g,9,c,.0,2.346*a,1.599,2.429,.184,.168)
        for j in range(5):
            y=(j-2)*.779
            b.beam(68,tint(c,.778),(a*1.093,y,.151),(a*1.164,y*1.313,1.606),.156,.106)
        for j in range(6):
            d.beam(69,WHITE if j%2 else RESCUE,(-.887+j*.31,2.237*a,1.172),
                   (-.766+j*.31,2.343*a,1.447),.286,.061,(1.,.0,.0))
        tube(b,68,IRON,(.0,a*2.061,.894),(.0,a*2.311,.894),.123,8)
    if filled:
        rng=np.random.default_rng(160335+k)
        cap(g,36,MULCH,.0,.0,.267,1.985,3.628,1.122)
        for j in range(49):
            x=rng.uniform(-.889,.889);y=rng.uniform(-1.979,1.979);z=1.336+rng.uniform(-.034,.277)
            angle=rng.uniform(.0,pi)
            c=(OXIDE,STEELWORK,RAIL)if k==3 else (WHITE,BRUSH,SHEEN) if k==1 else (PAPER,MULCH,OAK,CREAM)
            shade=tint(c[j%len(c)],rng.uniform(.71,1.17))
            u=(x+.331*cos(angle),y+.434*sin(angle),z+rng.uniform(.01,.296))
            if k in (1,3):
                tube(b,68 if k==3 else 69,shade,(x,y,z),u,.119 if k==1 else .087,7,.073)
            else:b.beam(4,shade,(x,y,z),u,.143+rng.uniform(.0,.28),.076)
    return g,b,d

def labelled(t,k):
    names=('木材  /  可回收','塑料  /  玻璃','纸板  /  书刊','废旧金属')
    place(t,skip(k,True),11)
    named(t.sub(.0,-2.307,.973),names[k],1.747,.381,'#19433a'if not k else '#142e3f',style='plain',material=68)
    footprint(t,.0,.0,2.627,4.861,0)

def conveyor(t):
    g,b,d=Mesh(),Mesh(),Mesh()
    # Twin stringers, take-up drums, idlers and the open hood above the press.
    start=.753;end=3.181;run=9.037
    for a in (-1,1):
        x=a*.831
        g.beam(9,MARINE,(x,.0,start),(x,run,end),.282,.443,(1.,0.,0.))
        for j in range(3):
            y=.53+3.951*j;z=start+(end-start)*y/run
            cap(g,68,RIVET,x,y,.0,.194,.194,z)
            cap(d,68,MANGANESE,x,y,.032,.437,.42,.087)
            if j<2:b.beam(68,BRUSH,(x,y,.127),(x,y+3.948,z+.491),.137,.11,(1.,.0,.0))
        for i in range(3):
            w=a*(2.111-.489*i)
            tube(g,9,OXIDE,(w,10.731,.0),(w,10.731,3.631),.129,8)
        r=[(a*1.079,9.147,3.057),(a*1.079,11.541,3.057),(a*1.994,12.216,4.271),(a*1.994,8.834,4.271)]
        b.face(9,CIDER,r,normal=(a,.0,.0))
        b.face(9,OXIDE,np.array(r)+[-a*.027,.0,.0],normal=(-a,.0,.0))
        cap(g,68,MANGANESE,a*1.37,10.013,.042,.396,3.421,3.107)
        tube(b,68,CADMIUM,(x,.0,start+.357),(x,run,end+.357),.073,8)
    for j in range(16):
        u=j/15.;y=u*run;z=start+u*(end-start)
        tube(b,68,MANGANESE,(-.893,y,z),(.893,y,z),.194,9)
        for a in (-1,1):tube(d,68,BRUSH,(a*.893,y,z),(a*1.053,y,z),.097,7)
    g.beam(8,FELT,(.0,.0,start+.207),(.0,run,end+.207),1.419,.067,(1.,.0,.0))
    for j in range(21):
        u=.06+.045*j;y=u*run;z=start+u*(end-start)+.353
        x=.431*sin(j*7.914)
        box(d,4 if j%2 else 53,(PAPER,WHITE,BRUSH,SHEEN,MULCH)[j%5],x,y,z,.327,.247,.211)
        tube(b,68,MANGANESE,(-.723,y,z-.089),(.723,y,z-.088),.037,6)
    box(g,68,MOSS,.0,10.432,1.509,2.349,3.156,2.939)
    box(g,69,FELT,.0,12.021,.674,1.824,.084,1.197)
    for j in range(5):
        box(b,68,RAIL,.0,12.16,1.426+j*.19,2.012,.115,.113)
    place(t,(g,b,d),11)
    footprint(t,.0,5.938,3.992,12.737,0)
    sound(t,'Mill',.0,8.248,1.773,44.,.403,4.,(6,21),pitch=.846)

CADMIUM=keel.CADMIUM
MANGANESE=keel.MANGANESE

def depot(p):
    s=parcel(p,'reuse',True,11.718,crest=(5.737,8.612,.341))
    yards.surface(s,.0,.0,55.373,50.773,8,ASPHALT,.033,1)
    yards.lane(s.sub(.0,-.55,.0,.5*pi),52.051,9.732,.071,True,True,GOLD,((-13.,5.),(3.14,4.87),(17.141,6.41)))
    yards.jointed(s,-15.983,-7.066,21.813,32.847,60,COBBLE,.077)
    yards.jointed(s,16.215,-13.274,21.971,15.436,60,COBBLE,.086)
    # Weighbridge cut into road. Its scale readout is at the driver's window.
    g,d=Mesh(),Mesh()
    for a in (-1,1):
        box(g,68,BRUSH,1.612*a,-14.217,.063,.294,12.764,.084)
        for j in range(13):
            box(d,69,CADMIUM if j%2 else RAIL,1.612*a,-20.113+j*.973,.119,.296,.951,.021)
        box(g,9,RIVET,.663*a,-14.21,.071,1.139,12.677,.041)
    box(g,68,GUNMETAL,-4.331,-12.181,1.164,.161,.149,2.298)
    box(g,68,RAIL,-4.332,-12.185,2.182,2.146,.214,.672)
    s.put(g,10,True);s.put(d,1)
    named(s.sub(-4.331,-12.324,2.181),'0000  kg',1.987,.529,'#1a241a',fg='#ed8539',style='plain')
    landmark(s,'西汀废品回收站',-16.759,-6.027)
    landmark(s,'西汀垃圾处理站',16.386,-7.182)
    for j in range(4):labelled(s.sub(-22.819+4.067*j,-11.841,.105),j)
    for j in range(2):
        u=s.sub(-20.11+j*8.474,-20.611,.099)
        for k in range(2):keel.stack(u.sub(.0,.0,k*1.261),1-j)
    # Recovered material is kept under cover, with banded and palletised bales.
    v=s.sub(-16.774,.143,.116)
    shed(v,'废品回收站','RECOVERY   /   01',20.167,21.341,6.376,MOSS,'#145034',9.531,outer=1)
    for a in (-1,1):
        for i in range(4):
            for j in range(3):
                for k in range(1+(i*2-j+int(a))%3):
                    u=v.sub(a*(4.699+j*1.678),3.383+3.313*i,1.04*k+.026,.051*sin(i+k))
                    place(u,bale((i+2*j+(a+1)*2)%9))
                    footprint(u,.0,.0,1.547,1.323,0)
        cabinets(v.sub(6.881*a,20.527),3,2)
    freight.forklift(v.sub(-2.151,10.648,.029,.104),1,1)
    spot(v,2.72,10.574,7.,5,.063,OFFICE)
    walk(v,-7.827,15.733,7.813,15.733,.061,6)
    t=s.sub(16.381,-3.531,.141)
    shed(t,'生活垃圾处理站','TRANSFER   /   02',20.423,25.735,7.548,OXIDE,'#713523',10.163)
    for a in (-1,1):
        u=t.sub(a*4.172,4.983,.03)
        conveyor(u)
        cabinets(t.sub(a*9.442,8.3,.0,-a*pi*.5),6,1+a)
        for j in range(3):place(u.sub(.0,12.797+1.219*j,.018),bale(j*3+2))
        spot(t,a*6.468,6.341,91.,6,.051,DAILY)
        box0=Mesh()
        for j in range(4):
            y=2.571+j*5.141
            tube(box0,68,PLATE,(a*8.317,y,6.742),(a*4.134,y,6.742),.292,12)
        tube(box0,68,PLATE,(a*8.317,1.04,6.746),(a*8.317,23.347,6.746),.401,10)
        tube(box0,68,PLATE,(a*8.317,23.341,.0),(a*8.317,23.341,12.463),.409,10)
        for z in (9.629,11.283,12.391):
            tube(box0,69,CHALK,(a*8.317,23.341,z),(a*8.317,23.341,z+.479),.431,10)
        t.put(box0,11)
    freight.truck(s.sub(23.512,-13.793,.117,.073),2)
    yards.parking(s.sub(16.213,-23.481,.0,pi),6,5.789,3.166,79,.47,.078)
    for a in (-1,1):
        for j in range(3):lamp(s.sub(5.856*a,-20.+j*15.33,.081))
        avenues(s,a*14.91,24.342,20.837,int(a)+2)
    walk(s,-14.062,-3.166,-23.716,-3.166,.116,6)
    walk(s,2.897,-20.713,2.898,17.443,.101,5)
    sound(s,'Grinder',-11.424,-11.669,1.584,33.,.387,4.,(7,18),(19.,53.))
    sound(t,'Chiller',-7.831,19.413,5.338,37.,.353,5.,pitch=.831)
    measured_path(s,'yard_scale',[(.0,-26.551,.092),(.0,17.457,.096)])
    measured_path(s,'yard_recycle',[(.0,-5.171,.081),(-16.776,-5.171,.092),(-16.776,16.824,.15)],True)
    measured_path(s,'yard_waste',[(.0,-7.591,.083),(16.381,-7.591,.107),(16.381,17.954,.19)],True)
GUNMETAL=keel.GUNMETAL
PLATE=keel.PLATE
CHALK=keel.CHALK
