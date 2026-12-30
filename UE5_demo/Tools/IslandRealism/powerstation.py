"""Bridge West onshore switchyard, battery store and solar field."""
from waterworks import *
import shearwater

PV=(.024,.061,.099)
WAFER=(.137,.199,.234)
ZINC=(.413,.461,.437)
INDIGO=(.073,.126,.157)
DELTA=(.028,.235,.247)
GUM=(.067,.116,.116)
BLUETIP=(.238,.419,.424)
CHINA=(.646,.626,.542)

@lru_cache(None)
def rack(key):
    # Eight modules long and two high. Cell gaps and bus lines are
    # short-range polygons so the distant rows do not shimmer.
    g,b,d=Mesh(),Mesh(),Mesh()
    a=.434
    axes=np.array([[1.,0,0],[0.,cos(a),sin(a)],[.0,-sin(a),cos(a)]])
    def panel(x,y,h=.0):
        return np.array([x,.0,1.873])+y*axes[1]+h*axes[2]
    for j in range(4):
        x=(j-1.5)*2.644
        box(g,0,GRANITE,x,.0,.146,.49,.635,.552)
        tube(g,68,BRUSH,(x,.0,.311),(x,.0,1.879),.099,8)
        for side in (-1,1):
            q=panel(x,side*1.491,-.117)
            g.beam(68,SLATE,(x,0.,.647),q,.078,.063,(1,0,0))
            box(d,68,PEWTER,x,.0,.472,.271,.26,.059)
        g.box(68,PEWTER,panel(x,.0,-.135),( .093,4.179,.157),axes)
    for y in (-1.637,-.529,.657,1.687):
        g.box(68,ZINC,panel(.0,y,-.05),(9.014,.092,.082),axes)
    for i in range(8):
        for j in (-1,1):
            y=j*1.098
            x=(i-3.5)*1.116
            c=tint(PV,.991+.124*sin(key+5*i+j))
            g.box(69,INDIGO,panel(x,y,.011),(1.102,2.169,.075),axes)
            # A glass-coated blue face with worn aluminium seam clips.
            ring=lambda X,Y,U,V,H:[panel(X+a*U*.5,Y+b*V*.5,H)for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            g.face(70,c,ring(x,y,1.078,2.145,.057),normal=axes[2])
            for side in (-1,1):
                b.box(68,ZINC,panel(x+side*.54,y,.042),(.024,2.171,.047),axes)
                b.box(68,ZINC,panel(x,y+1.074*side,.041),(1.071,.023,.046),axes)
            for l in range(-2,3):
                d.face(68,WAFER,ring(x+l*.178,y,.006,2.111,.061),normal=axes[2])
            for l in range(-5,6):
                d.face(68,WAFER,ring(x,y+l*.176,1.066,.005 if l else .021,.062),normal=axes[2])
            if j<0:
                b.box(68,GUM,panel(x,.12,-.116),(.256,.119,.213),axes)
                tube(d,68,COAL,panel(x,.13,-.192),panel(x+.141,.467,-.292),.021,5)
                tube(d,68,COAL,panel(x+.141,.467,-.292),panel(x+.277,.638,-.093),.021,5)
    return g,b,d

def solar(s):
    yards.surface(s,23.,19.371,33.812,30.271,56,(.318,.277,.193),.009)
    for i in range(4):
        for j in range(3):
            t=s.sub(11.469+10.579*j,8.189+7.266*i,.014)
            place(t,rack((i+j)%2),11)
            footprint(t,.0,.0,9.33,4.281,0,0,1)
            s.scene.stats['photovoltaic_modules']+=16
        v=s.sub(38.727,8.219+i*7.266,.029,-pi*.5)
        cabinets(v,2)
        sound(v,'Relay',.0,.0,1.32,12.,.116,2.5,pitch=.764)
    yards.post(s.sub(9.672,4.438,.043),'桥西光伏电站','PV   /   01 – 12')
    landmark(s,'桥西光伏电站',12.668,4.274,.044)
    measured_path(s,'sun_racks',[(.0,.0,.043),(17.31,.0,.043),(17.31,4.443,.041),
        (16.776,4.57,.031),(16.751,32.84,.028),(32.243,32.772,.011)],True)
    walk(s,8.113,19.021,35.31,19.142,.033,6,OFFICE)

@lru_cache(None)
def pack(k):
    # Twenty-foot battery enclosure. Separate fan grilles, hinged
    # service doors, deflagration panels and status lights.
    g,b,d=Mesh(),Mesh(),Mesh()
    rail=(BLUEPIPE,DELTA,INDIGO)[k]
    shade=(CHINA,SEAWHITE,MAGNOLIA)[k]
    for i in (-1,1):
        box(g,0,COBBLE,i*2.596,.0,.172,.486,2.673,.547)
        for j in (-1,1):
            x=i*2.934;y=1.198*j
            box(g,68,SLATE,x,y,1.817,.183,.163,2.862)
            for z in (.391,3.176):
                box(d,68,STEELWORK,x,y,z,.223,.208,.163)
                box(d,68,GUM,x,y*1.087,z,.137,.026,.068)
            for z in (.452,3.177):
                box(g,69,rail,.0,y,z,5.913,.173,.156)
                box(g,69,rail,2.951*i,.0,z,.138,2.428,.132)
    box(g,55,shade,.0,.0,1.824,5.906,2.336,2.697)
    for i in range(6):
        x=(i-2.5)*.924
        door=i<4
        box(b,68,PEWTER,x,-1.189,1.814,.919,.086,2.392)
        box(b,69,shade,x,-1.242,1.813,.879,.032,2.344)
        if door:
            for z in (1.043,2.473):box(d,68,SLATE,x-.423,-1.291,z,.075,.056,.141)
            box(b,68,FELT,x+.233,-1.279,1.548,.119,.079,.356)
            box(d,68,BRUSH,x+.233,-1.321,1.518,.047,.052,.241)
            box(d,69,AMBER,x,-1.282,2.231,.246,.024,.165)
            for j in range(6):box(d,68,SLATE,x,-1.279,.853+.054*j,.521,.052,.016)
        else:
            for z in (1.317,2.414):
                tube(b,68,SLATE,(x,-1.233,z),(x,-1.283,z),.398,16)
                for r in (.373,.262,.157,.067):marine.ring(d,x,-1.314,z,r,.013,BRUSH)
                for k in range(6):
                    a=k*pi/3.
                    tube(d,68,BRUSH,(x,-1.317,z),(x+.382*cos(a),-1.317,z+.382*sin(a)),.013,5)
        box(b,68,ZINC,x,.0,3.227,.787,1.471,.114)
    for i in (-1,1):
        box(b,69,rail,i*2.978,.0,2.914,.087,2.363,.23)
        box(b,69,rail,i*2.986,.0,.874,.081,2.361,.218)
    box(b,68,GUM,-2.77,-1.317,1.961,.291,.144,1.032)
    for k in range(3):
        tube(d,66 if k==1 else 69,(RESCUE,LEAF,AMBER)[k],(-2.764,-1.421,1.746+.178*k),
             (-2.764,-1.381,1.746+.178*k),.043,7)
    box(b,68,SLATE,3.198,-.44,1.916,.492,.941,1.688)
    for i in range(15):box(d,68,BRUSH,3.441,-.443,1.283+i*.086,.092,.797,.027)
    return g,b,d

def battery(s):
    yards.jointed(s,-22.964,-19.714,33.283,28.816,60,COBBLE,.072)
    for i in range(3):
        for j in range(3):
            t=s.sub(-33.536+10.286*j,-27.689+8.735*i,.079)
            place(t,pack((i+j//2)%3),11)
            footprint(t,.0,.0,7.232,2.619,0,0,1)
            named(t.sub(-2.254,-1.307,2.727),'ES  /  %02d'%(1+i*3+j),.716,.203,'#123e41',style='plain')
            for k in (-1,1):bollard(t.sub(k*3.241,-1.612),WARNING)
            sound(t,'Chiller',1.547,-1.23,2.079,19.,.182,pitch=.813+.061*j)
            s.scene.stats['battery_units']+=1
    yards.post(s.sub(-10.646,-31.65,.074),'桥西储能站','ESS   /   09','#1c5459')
    landmark(s,'桥西储能站',-8.031,-31.539,.076)
    for i in range(3):
        y=-30.811+i*8.662
        measured_path(s,'storehouse_%d'%i,[(0.,y,.046),(-7.172,y,.071),(-37.71,y,.076)],True)
    spot(s,-24.249,-21.632,82.,5,.091,OFFICE)
    walk(s,-7.616,-8.177,-7.625,-27.213,.076,6,OFFICE)
    sound(s,'Relay',-27.243,-20.713,1.527,22.,.18,5.,gap=(43.,77.))

def insulator(g,d,x,y,base,n,white=False):
    h=.152*n+.116
    tube(g,68,PEWTER,(x,y,base-.044),(x,y,base+h+.147),.071,7)
    c=CHINA if white else (.154,.079,.046)
    tube(g,38,c,(x,y,base+.039),(x,y,base+h),.113,8,.084)
    for i in range(n):
        z=base+.121+i*.152
        r=.207-.044*(i%2)
        tube(d,38,c,(x,y,z),(x,y,z+.079),r,9,r*.523)
    tube(g,68,BRUSH,(x,y,base+h),(x,y,base+h+.11),.156,8)
    return np.array([x,y,base+h+.109])

def cable(b,p,q,slack=.653,r=.027,c=PEWTER,n=9):
    p=np.array(p);q=np.array(q)
    last=p
    for j in range(n):
        u=(j+1.)/n
        point=p*(1.-u)+q*u-(0.,0.,4.*slack*u*(1.-u))
        tube(b,68,c,last,point,r,6)
        last=point

@lru_cache(None)
def transformer(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(BLUETIP,ZINC)[k]
    for i in (-1,1):
        box(g,0,LIMESTONE,1.432*i,0.,.163,.716,5.372,.486)
        box(g,68,SLATE,1.432*i,0.,.465,.364,5.132,.14)
        for j in (-1,1):
            x=1.432*i;y=1.582*j
            tube(b,68,FELT,(x-.137,y,.707),(x+.137,y,.707),.209,11)
            box(b,68,ZINC,x,y,.847,.319,.512,.197)
        for z in (.848,3.719):
            box(g,69,c,0.,0.,z,4.018,3.874,.256)
            for j in range(11):
                box(d,68,PEWTER,(j-5)*.342,i*1.871,z+.134,.052,.058,.093)
        for j in range(5):
            y=(j-2)*.681
            for z in (1.123,3.367):
                tube(b,68,c,(1.787*i,y,z),(2.627*i,y,z),.118,7)
            for u in range(7):
                box(b,68,c,i*2.513,y+(u-3)*.083,2.251,.783,.059,2.332)
        for j in range(7):box(b,68,c,(j-3)*.523,i*1.872,2.251,.086,.131,2.851)
    box(g,69,c,.0,.0,2.319,3.811,3.678,2.826)
    tube(g,68,c,(-2.316,1.469,4.658),(2.032,1.469,4.658),.541,16)
    for i in (-1,1):
        box(g,68,PEWTER,1.288*i,1.461,4.111,.161,.694,.911)
        tube(b,68,STEELWORK,(i*2.069,1.469,4.658),(i*2.18,1.469,4.658),.569,13)
        tube(b,68,PEWTER,(i*1.627,1.474,4.941),(i*1.627,1.474,5.342),.093,8)
    box(g,68,SEAWHITE,-.847,-2.166,2.213,1.183,.612,1.511)
    box(b,68,SLATE,-.863,-2.489,2.624,.682,.069,.232)
    for j in range(3):
        x=-1.193+.343*j
        tube(d,66 if j==0 else 69,(JADEPIPE,AMBER,RESCUE)[j],
            (x,-2.477,2.237),(x,-2.515,2.237),.067,8)
        insulator(g,d,1.361*(j-1),.224,3.834,10)
        insulator(g,d,1.353*(j-1),-1.296,3.834,5,True)
    gauge(d,1.063,-2.026,2.359)
    return g,b,d

@lru_cache(None)
def portalbus():
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        x=side*5.136
        box(g,0,LIMESTONE,x,.0,.316,1.413,1.546,.973)
        for a in (-1,1):
            for j in (-1,1):
                box(g,68,ZINC,x+a*.349,j*.351,4.566,.127,.131,7.961)
                for z in range(7):
                    h=1.047+z
                    tube(b,68,BRUSH,(x+.351*a,.351*j,h),(x+.351*a,-.351*j,h+1.),.047,6)
                    tube(b,68,BRUSH,(x+.351*a,.351*j,h),(x-.351*a,.351*j,h+1.),.046,6)
        tube(g,68,PEWTER,(x,.0,8.321),(x,.0,11.599),.072,8,.026)
    for j in (-1,1):
        for z in (7.623,8.371):
            box(g,68,ZINC,0.,.351*j,z,11.413,.127,.131)
        for i in range(14):
            x=-5.117+.731*i
            tube(b,68,BRUSH,(x,.351*j,7.623),(x+.731,.351*j,8.371),.048,6)
            tube(b,68,BRUSH,(x,.351*j,8.371),(x+.731,.351*j,7.623),.047,6)
    for i in range(-1,2):
        x=2.963*i
        box(b,68,SLATE,x,.0,7.607,.192,1.138,.15)
        insulator(g,d,x,.0,5.719,11,True)
        tube(b,68,SLATE,(x,.0,5.617),(x,.0,5.908),.094,7)
    return g,b,d

def switchyard(t):
    yards.surface(t,.0,15.437,32.447,30.611,56,LIMESTONE,.032)
    fence(t,[(-1.873,.0),(-15.893,.0),(-15.893,30.533),(15.896,30.533),(15.896,.0),(1.897,.0)])
    for i in (-1,1):
        q=t.sub(7.821*i,.0,.069)
        place(q.sub(0.,8.724),transformer(int(i>0)),11)
        sound(q,'Generator',.0,8.213,2.472,29.,.217,3.,pitch=.634)
        footprint(q,.0,8.724,6.481,5.377,0,0,1)
        g,b,d=Mesh(),Mesh(),Mesh()
        for y in (17.261,26.704):
            place(q.sub(.0,y),portalbus(),11)
            for a in (-1,1):footprint(q,5.136*a,y,1.432,1.576,0,0,1)
        for j in range(-1,2):
            x=2.963*j
            cable(b,(x,17.261,5.731),(x,26.704,5.731),.676,.042)
            cable(b,(x,17.261,5.731),(j*1.361,8.948,5.579),.593,.044)
            box(g,0,COBBLE,x,21.796,.151,1.262,2.492,.412)
            box(g,68,ZINC,x,21.796,1.329,.349,1.883,2.113)
            box(g,68,SLATE,x,21.796,2.349,.537,2.286,.192)
            e=insulator(b,d,x,21.11,2.387,9)
            f=insulator(b,d,x,22.456,2.387,9)
            tube(b,68,BRUSH,e,f,.072,8)
            cable(b,e,(x,21.798,5.047),.147,.023)
            cable(b,(x,26.704,5.731),(x,29.332,3.021),.227,.046)
            tube(g,68,ZINC,(x,29.329,.0),(x,29.329,3.028),.176,9)
            footprint(q,x,21.79,1.249,2.529,0,0,1)
            footprint(q,x,29.33,.862,.862,0,0,1)
            insulator(g,d,1.384*j,5.393,2.072,6,True)
            box(g,68,ZINC,1.384*j,5.393,1.091,.411,.412,2.177)
            cable(b,(1.353*j,7.428,4.819),(1.384*j,5.393,3.213),.213,.039)
            footprint(q,1.384*j,5.396,.659,.643,0,0,1)
        place(q,(g,b,d),11)
        yard=q.sub(.0,.0,1.74)
        named(yard.sub(.0,-.093),'高压危险   禁止跨越',2.243,.597,'#962524',style='plain')
        cabinets(q.sub(.0,2.167,.0,pi),5,1)
    yards.post(t.sub(3.041,-.513,.043),'桥西变电站','QIAOXI  /  35 kV')
    landmark(t,'桥西变电站',.0,-.614,.053)
    measured_path(t,'substation',[(0.,-4.742,.047),(0.,1.843,.045),(0.,12.88,.073),
                                 (0.,19.854,.041),(.0,28.313,.05)],True)
    walk(t,-.332,7.741,-.34,24.346,.068,5,OFFICE)
    for i in (-1,1):lamp(t.sub(14.648*i,14.466,.052,i*pi*.5),1)
    sound(t,'Relay',.0,3.169,1.472,27.,.247,gap=(29.,54.))
    t.scene.stats['substation_bays']+=2

def dispatch(t):
    gardenbuilding(t,'桥西风力发电场','QIAOXI   /   OFFSHORE',24.128,12.61,2,DELTA,
        '#164351',False,True,53,4.771)
    landmark(t,'桥西风力发电场',.0,-2.668,.015)
    for a in (-1,1):
        for j in range(3):
            x=a*(2.641+2.612*j)
            u=t.sub(x,6.354,.0,pi)
            billets.desk(u,(j+a)%3)
            footprint(t,x,5.901,2.013,1.992,0)
            if j%2==(1 if a>0 else 0):spot(u,.0,.941,-90.,3 if j else 4,.0,ALL,SEATED)
        cabinets(t.sub(11.321*a,7.918,.0,-a*pi*.5),5,int(a)+1)
        bench(t.sub(5.224*a,1.246,.0,pi),1,0)
    # Five separately protected feeds, connected to a common busbar.
    g=Mesh()
    box(g,68,COAL,.0,12.397,2.352,10.911,.119,3.116)
    box(g,69,PV,.0,12.301,2.35,10.667,.074,2.854)
    box(g,69,SEAWHITE,.0,12.228,1.567,9.824,.035,.041)
    for i in range(-2,3):
        x=i*2.083
        tube(g,68,SEAWHITE,(x,12.207,2.981),(x,12.207,1.571),.02,6)
        tube(g,68,CHINA,(x,12.202,3.246),(x,12.176,3.246),.279,12)
        for j in range(3):
            a=j*2*pi/3.
            tube(g,69,DELTA,(x,12.155,3.246),(x+.223*cos(a),12.155,3.246+.223*sin(a)),.031,6)
        box(g,69,CHINA,x,12.182,2.22,.317,.039,.316)
        box(g,66,LEAF,x,12.147,2.22,.168,.056,.211)
        named(t.sub(x,12.17,1.193),'QW   0'+str(i+3),1.072,.331,'#1b3146',style='plain')
    t.put(g,1)
    spot(t,-2.141,10.814,78.,5,.031,OFFICE)
    walk(t,1.134,9.376,9.148,9.462,.018,6,OFFICE)
    measured_path(t,'wind_dispatch',[(.0,-8.738,-.016),(.0,-1.746,.0),(.0,3.813,.026),(.0,10.416,.036)],True)
    sound(t,'Relay',-.781,8.043,2.277,15.,.217)
    sound(t,'Duct',6.734,7.461,4.393,16.,.162,pitch=.83)

def site(p):
    s=parcel(p,'wind',width=9.73)
    yards.lane(s.sub(.0,-.118,.0,pi*.5),72.893,9.684,.064,True,True,GOLD,
               [(-29.892,4.173),(.0,4.118)])
    yards.lane(s.sub(-.149,.0),80.345,7.912,.079,True,False,GOLD,[(.0,5.121),(-22.921,2.316)])
    yards.jointed(s,22.681,-18.746,34.212,29.483,60,LIMESTONE,.053)
    yards.parking(s.sub(30.071,-30.182,.067,pi),6,key=3,rate=.58,z=.018,base=False)
    yards.parking(s.sub(15.698,-30.182,.067,pi),3,key=5,rate=.81,z=.018,base=False)
    yards.crossing(s.sub(.0,-24.475,.0,pi*.5),9.374,3.691,.074)
    battery(s)
    solar(s)
    switchyard(s.sub(-22.921,4.518,.0))
    dispatch(s.sub(22.571,-18.712,.098))
    for k in (-1,1):
        for j in (-30.416,16.261,32.491):
            lamp(s.sub(k*5.361,j,.064,k*pi*.5),1)
        for j in range(4):
            tree(s,39.288*k,-30.913+j*5.643,j+2,5.34)
    for i in range(3):tree(s,7.384,-18.429+6.151*i,i,6.438)
    measured_path(s,'west_power',[(0.,-37.691,.048),(.0,-23.218,.063),(22.571,-23.218,.061)],True)
    measured_path(s,'west_channels',[(.0,-31.5,.072),(0.,29.229,.055)],True)
    walk(s,-1.576,-33.429,-1.468,-11.628,.087,10,ALL)
    sound(s,'Rustle',39.377,-23.918,2.49,24.,.182)
    shearwater.buoys(s)
