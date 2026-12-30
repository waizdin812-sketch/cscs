"""Westmere airfield, on the existing islet east of the M1 ferry district.

Runway numbers, pavement, aircraft, markings, crowd and pin locations all
use flightpath's two runway frames. Keep the mountain road isolated.
"""
from publicworks import *
import runway,hangars,wirework,flightpath,causeways
from flightpath import GATE,TAXI,STAND,WAIT,bases
from region import height,sample
from math import ceil

THRESHOLD=(.821,.843,.765)
OIL=(.088,.085,.078)
PACIFIC=(.026,.163,.211)
ORANGE=(.775,.221,.024)
BAKELITE=(.049,.072,.074)
GLOW=(.937,.735,.415)
TURQUOISE=(.073,.342,.327)
SILT=(.431,.377,.307)
RUST=(.44,.189,.077)
PRIMER=(.71,.677,.552)

def earthworks(p):
    a,s=bases(p)
    h,xy,u,v=window(s,(-421.,421.,-310.,68.),100.)
    forms=[(-402.,405.,-42.,43.,17.),(-292.,46.,-281.,-61.,22.),
           (-259.,13.,-126.,-31.,18.),(-45.,34.,-305.,-224.,14.)]
    dist=np.minimum.reduce([pad(u,v,*r)for r in forms])
    spur,grit=causeways.coast_noise(dist.shape,165147,(83.,33.,14.,6.))
    base=s.origin[2]
    diff=smooth((dist-2.)/8.)
    width=(52.+25.*spur+4.5*grit)
    shelf=1.-smooth((dist-2.42)/width)
    # Vary both curvature and toe depth. Retain the old coastline on
    # either side of the inlet. The crest is a cut, the ends are fill.
    protect=(sample(p.road,xy)>49)|(sample(p.roof,xy)>0)|(sample(p.clear,xy)!=0)
    shelf*=1.-smooth(cv2.GaussianBlur(protect.astype('f'),(0,0),1.46)*1.92)*diff
    shelf[protect&(dist>2.)]=0.
    z=base-.082+.013*np.sin(.181*u+.03*v)+.024*np.cos(.121*v-.311*u)
    z+=diff*(.967*grit+.303*np.sin(v*.059+u*.058))
    prev=h.copy()
    h+=shelf*(z-h)
    p.stats['west_new_land_m2']=4*int(np.count_nonzero((prev<.18)&(h>.18)))
    p.stats['west_cuts_m2']=4*int(np.count_nonzero(h<prev-1.))
    p.stats['airstrips']=2
    p.stats['west_runway_m']=748
    for x1,x2,y1,y2,r in forms:
        footprint(s,(x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1,4,0,1)
    # Public bus/coach drop-off joins the island carriageway with one
    # narrow embankment across the shallow channel.
    entry=s.sub(-8.,0.)
    x0=entry.xy(.0,-405.)
    z0=float(height(p.h,x0[None,:])[0])
    assert 5.6<z0<8.9,(x0,z0)
    path=np.stack([np.r_[entry.xy(0.,-303.-t*102.),base-.05+(z0-base)*smooth(t)]for t in np.linspace(.0,1.,75)])
    causeways.embankment(entry,'packetrd',path,8.47,True)
    walkin(entry,'west_airway',-302.,-405.,15.28,True)
    p.stats['west_road_link_m']=103

def numerals(s,text):
    g=Mesh()
    segs=['012456','25','02346','02356','1235','01356','013456','025','0123456','012356']
    for n,c in enumerate(text):
        for j,(x,y,w,h)in enumerate(((0.,7.,4.817,1.243),(-1.883,3.461,1.161,6.879),
            (1.883,3.461,1.161,6.879),(.0,.0,4.817,1.237),(-1.883,-3.471,1.161,6.88),
            (1.883,-3.471,1.161,6.88),(.0,-6.951,4.817,1.243))):
            if str(j) in segs[int(c)]:
                patchtop(g,59,THRESHOLD,x+(n-.5)*6.712,y,.007,w,h)
    s.put(g,11)

def stripway(p):
    a,s=bases(p)
    yards.surface(s,.0,.0,748.,37.6,8,ASPHALT,.021,2)
    # Edge follow lights and painted shoulders. Do not let the natural
    # ground poke through either the asphalt or the shoulder markings.
    for k in range(22):
        x=(k-10.5)*34.
        t=s.sub(x,.0,.021)
        g,b=Mesh(),Mesh()
        if 2<=k<20:patchtop(g,59,THRESHOLD,.0,.0,.009,17.41,.411)
        for sign in (-1,1):
            if k in (0,21):
                for j in range(5):
                    patchtop(g,59,THRESHOLD,.0,sign*(2.28+3.222*j),.01,25.71,1.952)
            if k in (4,17):patchtop(g,59,THRESHOLD,.0,sign*9.45,.008,25.44,4.211)
            if k in (5,7,14,16):
                for j in range(2):patchtop(g,59,THRESHOLD,.0,sign*(8.811+j*2.496),.009,11.799,1.236)
            patchtop(g,59,THRESHOLD,.0,18.21*sign,.007,33.999,.206)
            for j in (-1,1):
                u=x+j*8.5
                if sign==-1 and abs(u-TAXI[1])<16.:continue
                y=sign*19.627
                tube(b,68,IRON,(8.5*j,y,-.216),(8.5*j,y,.143),.076,7)
                tube(b,66,GLINT if k>2 and k<19 else ORANGE,(8.5*j,y,.142),(8.5*j,y,.252),.121,7,.098)
            if k in (0,21):
                for j in range(6):
                    y=sign*(1.74+j*2.966)
                    cap(b,66,LINDEN,16.451*(-1 if k==0 else 1),y,.0,.171,.311,.177)
            for j in range(3):
                y=sign*(1.471+j*.446)
                patchtop(b,8,OIL,(j-1)*1.163,y,.004,14.+6.*sin(j+x),.14+.07*j)
        t.put(g,11);t.put(b,1)
    for side in (-1,1):
        turn=.5*pi*side
        numerals(s.sub(side*320.,0.,.031,turn),'36' if side<0 else '18')
        numerals(a.sub(side*530.,0.,.036,turn),'27' if side<0 else '09')
        wirework.run(s,[(side*389.,-30.),(side*396.,-22.),(side*396.,27.),(side*384.,36.)])
    wirework.fence(s,-384.,36.,384.,36.)
    for chain in [[(-389.,-30.),(-252.,-30.),(-252.,-52.),(-281.,-115.),(-281.,-192.),(-265.,-192.)],
                  [(389.,-30.),(12.,-30.),(12.,-64.),(31.,-94.),(31.,-196.),(1.,-196.)]]:
        wirework.run(s,chain)
    p.stats['runway_edge_lights']+=88
    for i in (-1,1):
        g=Mesh()
        for j in range(4):
            y=-23.51-i*.5
            cap(g,68,IRON,j*3.,y,-.33,.354,.381,.912)
            box(g,69,PRIMER,j*3.,y,.713,.816,.851,.517)
            box(g,66,RED if (j<2) else GLINT,j*3.+.413*i,y,.731,.084,.632,.239)
        s.sub(i*266.,.0).put(g,11)
    yards.jointed(s,-122.5,-149.75,306.,96.5,60,runway.CONCRETE,.041,5.6)
    yards.surface(s,TAXI[1],-60.0,24.311,83.14,8,ASPHALT,.024)
    for i in (-1,1):
        g=Mesh()
        g.face(8,ASPHALT,[(0.,-24.,.018),(i*33.,-24.,.018),(0.,-46.,.018)],normal=(0,0,1))
        s.sub(TAXI[1],4.,.0).put(g,10,True)
    yards.surface(a,-163.,-134.,7.41,88.28,60,runway.CONCRETE,.034)
    for j in range(2):guides(bases(p)[j],j)

def guides(s,j):
    centre=TAXI[j]
    for rev in (True,False):
        pts=flightpath.taxi(j,rev)
        pts=np.r_[pts[::5],pts[-1:]]
        for i in range(0,len(pts)-1,24):
            xy=pts[i:i+25]
            x,y=xy.mean(0)
            g=Mesh()
            for a,b in zip(xy,xy[1:]):
                if np.linalg.norm(a-b)<.001 or (rev and min(a[1],b[1])>-84.):continue
                if j==0 and min(a[1],b[1])>-75 and max(a[1],b[1])<-28:continue
                strip(g,59,runway.PAINT,*(a-(x,y)),*(b-(x,y)),.218,.069 if a[1]<-80. else .041)
            s.sub(x,y).put(g,11)
    g=Mesh()
    for i in (-1,1):
        for k in range(5):
            patchtop(g,59,THRESHOLD,i*(6.02+k*.482),.0,.069,.209,2.704)
        for y in (5.,-4.71,-8.071):
            patchtop(g,59,runway.PAINT,i*1.49,y,.067,2.0,.207)
        for y in (-12.,6.,11.):
            if i>0:continue
            s.sub(GATE[j]+i*11.958,STAND+y,.05).put(runway.cone(),1)
    s.sub(GATE[j],STAND).put(g,11)
    if j:
        g=Mesh()
        for i in range(-6,7):
            for k in range(4):
                if i%2 and k>1:continue
                patchtop(g,59,runway.PAINT,i*1.763,-53.+k*.814,.042,1.758,.275)
        s.sub(centre,0.).put(g,11)
        for x in (-267.,-182.,-102.,-16.,21.):
            runway.mast(s.sub(x,-178.481,.05,.115))

def boarding(p):
    a,s=bases(p)
    for j,q in enumerate((a,s)):
        t=flightpath.doors(p)[j]
        code='A5'if not j else 'W1'
        to='西汀'if not j else '北湾'
        departure='北湾' if not j else '西汀'
        caption=code+'    /    '+to+'     登机口'
        # Landing datum stays in the middle of the lane, clear of
        # passengers, desk, posts and the U-turn beside the aircraft.
        landmark(q,departure+'机场 · '+code+' 登机口 → '+to,GATE[j]+9.,WAIT,.064)
        g,b=Mesh(),Mesh()
        for side in (-1,1):
            x=5.39*side
            for y in (-3.12,2.481):
                cap(g,68,PACIFIC,x,y,-.031,.196,.187,3.818)
                cap(g,0,CEMENT,x,y,-.063,.442,.444,.517)
                g.beam(68,PACIFIC,(x,y,2.527),(x-side*.956,y,3.468),.094,.131)
                footprint(t,x,y,.622,.622,0)
            box(g,70,GLASS,x,-.324,1.386,.07,5.42,2.628)
            for h in (.337,1.44,2.693):
                box(b,68,PRIMER,x,-.324,h,.142,5.622,.071)
            for k in range(3):
                u=side*(1.776+k*1.236)
                for y in (-4.089,-2.852,2.524):
                    bollard(t.sub(u,y,.0),ORANGE)
        for i in range(12):
            x=i*1.024-5.632
            h=3.873-.0143*x*x
            box(g,55,PACIFIC,x,-.236,h,1.024,7.118,.131)
            box(g,68,PRIMER,x,-.236,h-.126,1.03,6.953,.119)
            for y in (-3.496,2.912):
                box(b,68,SLATE,x,y,h+.068,1.049,.061,.074)
        for x in (-3.59,.0,3.59):lightwell(t.sub(x,-.113,3.21),2.011,.377)
        for y in (-3.461,2.716):
            box(g,68,BAKELITE,.0,y,3.053,10.844,.164,.714)
        for x in (-3.654,3.654):
            seats(t.sub(x,.569,.0,.5*pi if x<0 else -.5*pi),4,j+1,10 if x>0 else 4)
        t.put(g,10,True);t.put(b,3)
        named(t.sub(.0,-3.648,3.074),caption,5.734,.754,'#123a44','#fbe87b',second='ISLAND AIR    /    DEPARTURES',material=68,style='transit')
        named(t.sub(.0,2.922,3.069,pi),departure+'   到达出口   ↑',4.915,.717,'#204043',second='ARRIVALS    /    EXIT',material=68,style='transit')
        for h in (-1,1):barrier(t.sub(h*1.563,.0,.0,pi*.5),3.997,True)
        spot(t,-1.128,2.116,-87.,3,.0,ALL,TALK)
        spot(t,2.281,-1.061,113.,18,.0,DAILY)
        suitcase(t.sub(2.848,-1.336,.014,-.231),j+3)
        spot(t,3.719,3.651,122.,6,.0,ALL)
        # This short lead-in is painted on the stand, well behind both
        # engine discs. The return edge points at the terminal.
        g=Mesh()
        for side in (-1,1):
            strip(g,59,THRESHOLD,side*1.431,2.98,side*1.431,26.034,.121,.009)
        for i in range(4):floorarrow(g,.0,4.357+5.417*i,.015,pi*.5,AMBER,2.037)
        t.put(g,11)
        sound(t,'Platform',.0,-1.,2.256,23.,.132,2.,(5,23))
        stem=[(-46.,-196.91),(-46.,-176.096),(-128.568,-176.096),(-134.27,-183.477),(-145.,-183.477)] if not j else [(-221.,-197.48),(-221.,-188.312)]
        stem.append((GATE[j]+9.,WAIT))
        g=Mesh()
        for first,second in zip(stem,stem[1:]):
            x,y=first;u,v=second
            d=hypot(u-x,v-y)
            alpha=atan2(v-y,u-x)
            for sign in (-1,1):
                dx,dy=-1.424*sign*sin(alpha),1.424*sign*cos(alpha)
                strip(g,59,THRESHOLD,x+dx,y+dy,u+dx,v+dy,.136,.086)
            for i in range(ceil(d/7.197)):
                walkd=(i+.5)*d/ceil(d/7.197)
                floorarrow(g,x+walkd*cos(alpha),y+walkd*sin(alpha),.087,alpha,AMBER,1.921)
        q.put(g,11)
        measured_path(q,'flight_gate'+str(j),[(x,y,.073)for x,y in stem],True)
    hanging(a.sub(-21.965,-205.516,3.794),'A5   西汀航班     →',5.643,5.014,'WESTMERE   /   ISLAND AIR',bg='#135553')
    yards.post(a.sub(-48.14,-178.58,.058),'A5   西汀    →','WESTMERE','#133d48')
    yards.post(a.sub(-114.465,-178.79,.061),'A5    →','ISLAND AIR','#133d48')
    walk(a,-53.416,-175.674,-108.773,-175.561,.059,20)
    walk(a,-134.816,-176.247,-85.353,-176.354,.056,4)
    walk(s,-221.671,-196.216,-221.565,-178.596,.057,19)
    p.stats['airport_gates']+=2

def roof(s):
    # Exposed laminated arch ribs and purlins spanning the short hall.
    # Daylight strip above the waiting area and a deep landing canopy.
    def h(y):return 6.389+.087*y+1.734*cos((y-9.1)*.167)
    for i in range(11):
        x=(i-5)*6.42
        t=s.sub(x,.0)
        g,b=Mesh(),Mesh()
        for y in (1.677,22.621):
            if i==5:
                # Transfer the central arch across the public vestibule.
                box(g,68,PACIFIC,.0,y,h(y)-.679,12.966,.429,.842)
                continue
            cap(g,0,CEMENT,.0,y,.0,.648,.631,.721)
            cap(g,68,PACIFIC,.0,y,.61,.296,.323,h(y)-.61)
            footprint(t,.0,y,.763,.752,0)
            for a in (-1,1):
                g.beam(68,PACIFIC,(0,y,3.904),(.0,y+2.981*a,h(y+2.981*a)-.5),.158,.173,(1.,0.,0.))
        for k in range(19):
            a,b0=-5.141+1.721*k,-5.141+1.721*(k+1)
            lhs=(.0,a,h(a));rhs=(.0,b0,h(b0))
            g.beam(6,BEIGE,lhs,rhs,.268,.557,(1.,0.,0.))
            box(g,68,BAKELITE,.0,a,h(a)+.213,6.411,.189,.246)
            if i<10:
                g.beam(70 if k in (6,12)else 55,GLASS if k in (6,12)else PRIMER,(3.21,a,h(a)+.383),(3.21,b0,h(b0)+.383),6.421,.162,(1.,0.,0.))
                g.beam(68,SLATE,(3.21,a,h(a)+.471),(3.21,b0,h(b0)+.471),.062,.064,(1.,0.,0.))
            if k in (0,18):
                y=a if k==0 else b0
                box(g,68,PACIFIC,0.,y,h(y),6.437,.217,1.02)
                box(b,67,GLOW,0.,y,h(y)-.291,6.411,.237,.044)
            if i in (0,10) and a>=-.1 and b0<25.31:
                g.face(55,PRIMER,[(0.,a,5.076),(0.,b0,5.076),rhs,lhs],normal=(-1 if i==0 else 1,0.,.0))
        t.put(g,10,True);t.put(b,1)
        if i<10:
            for v in (3.674,10.465,16.086,21.057):
                lightwell(t.sub(3.21,v,h(v)-1.185),4.522,1.263)

def station(p):
    import aerodrome
    s=bases(p)[1].sub(-221.,-221.5,.071)
    floor(s,.0,12.25,64.2,24.5,22,CERAMIC,1.617,PACIFIC,z=.006)
    roof(s)
    # Separate handling wings face the central boarding axis.
    for a in (-1,1):
        t=s.sub(a*32.1,12.25,.0,pi*.5*a)
        glazing(t,24.5,5.167,.606,PACIFIC,1.921)
        for y,h in ((.0,7.049),(24.5,7.338)):
            glazing(s.sub(17.535*a,y),29.132,h,.411,PACIFIC)
        if a>0:continue
        g=Mesh()
        cap(g,55,PACIFIC,.0,.0,3.224,5.982,.291,3.832)
        cap(g,55,PACIFIC,.0,24.5,3.224,5.982,.291,4.241)
        box(g,68,PRIMER,16.039*a,-.121,3.562,29.984,.156,.336)
        s.put(g,10,True)
        if a<0:
            portal(s.sub(.0,.0),5.937)
            portal(s.sub(.0,24.5),5.937)
    named(s.sub(.0,-5.375,6.511),'西 汀 机 场     /     WESTMERE',16.59,1.703,'#123c49',style='transit',material=68,kind=11)
    named(s.sub(.0,24.763,5.03,pi),'西  汀     W E S T M E R E',11.343,1.551,'#103637',style='transit',material=68,kind=11)
    for i,x in enumerate((-25.97,-18.41,17.756,25.438)):
        t=s.sub(x,8.401,.017)
        g,b=aerodrome.checkdesk(i%2)
        t.put(g,10,True);t.put(b,3)
        footprint(t,.0,.0,4.809,1.482,0)
        footprint(t,.0,1.233,1.359,4.137,0)
        for side in (-1,1):
            spot(t,1.422*side,.92,-88.,3+i%2,.013,ALL,TALK)
            spot(t,1.337*side,-1.714,88.,-1,.014,DAILY)
            suitcase(t.sub(1.961*side,-1.733,.031,-.49),2*i+side)
        hanging(t.sub(0.,-.041,3.372),'W'+str(i+1)+('  行李托运'if i==0 else '  值机柜台'),3.382,4.912,'CHECK-IN')
    aerodrome.baggage(s.sub(-9.09,7.59,.013))
    for a in (-1,1):
        for i in (0,1):
            x=(1.751+i*2.634)*a
            g=Mesh()
            for j in (-1,1):
                cap(g,69,PACIFIC,x+.817*j,12.141,.0,.162,.749,2.561)
                cap(g,67,GLINT,x+.717*j,12.138,.308,.043,.081,1.683)
                footprint(s,x+.817*j,12.141,.372,.889,0)
            box(g,69,PACIFIC,x,12.141,2.531,1.821,.761,.17)
            s.put(g,10,True)
            if i==1:
                spot(s,x,13.79,-99.,9 if a>0 else 10,.031,ALL)
        for i in range(3):
            for n in range(2):
                t=s.sub((10.112+7.726*i)*a,16.24+3.173*n,.018,pi if n else .0)
                seats(t,7,2+n,21 if i!=n else 32,DAILY)
        for x in (7.14,16.593,29.673):
            binbox(s.sub(x*a,21.742,.022))
        walk(s,2.223*a,14.371,26.593*a,14.441,.026,20 if a<0 else 18)
        walk(s,25.832*a,21.968,3.711*a,21.971,.031,4)
        barrier(s.sub(a*5.167,9.426,.017,pi*.5),4.413)
        for y in (8.49,20.047):
            t=s.sub(a*30.588,y,.013)
            plantbed(t,1.544,0,2,.416)
    hanging(s.sub(.0,3.612,3.539),'值机     /    安检 ↑     /    登机',6.325,4.06,'CHECK IN    /    SECURITY    /    GATES',back='到达    行李提取      /     出口')
    hanging(s.sub(.0,16.712,3.411),'W1   北湾航班    ↑',4.295,4.941,'NORTH BAY    /    BOARDING',bg='#164349')
    screen(s.sub(8.077,9.121,2.414),4.957,'LC  160   北湾    /   W1','NORTH BAY   /   ISLAND AIR',NAVY)
    g=Mesh()
    cap(g,68,BAKELITE,8.077,9.218,.0,.31,.16,2.507)
    cap(g,0,CEMENT,8.077,9.237,.0,1.475,.694,.262)
    s.put(g,10,True)
    sound(s,'Platform',.0,10.866,3.021,44.,.317,6.)
    sound(s,'Chiller',18.486,13.056,2.832,28.,.215)
    walk(s,-.13,1.96,-.143,23.211,.031,4)
    measured_path(s,'west_airhall',[(.0,-6.38,.036),(.0,.0,.048),(.0,22.075,.025),(.0,25.835,.034)],True)
    landmark(s,'西汀机场 · 出发厅',.0,4.54,.038)
    p.stats['airport_desks']+=4
    p.stats['departure_seats']+=84

def landside(p):
    import porttown,inns,freight,fleet,coach
    a,s=bases(p)
    # Two-way road along the arrivals kerb, with a marked end loop,
    # parking pockets, a taxi rank and the hotel square across the road.
    yards.lane(s.sub(-8.,-271.34,.0,.5*pi),61.47,12.91,.048,True,True,GOLD)
    yards.lane(s.sub(-135.92,-238.),270.18,13.877,.047,True,True,GOLD,
               [(-85.08,4.766),(36.25,3.77),(127.92,7.62)])
    yards.crossing(s.sub(-221.,-238.),13.89,4.412,.076)
    yards.crossing(s.sub(-99.667,-238.),13.89,3.911,.074)
    for y in (-226.36,-250.169):
        yards.jointed(s,-135.413,y,270.,10.49,52,SANDSTONE,.101,2.339)
    for y,x,spans in [(-230.,-121.,[19,27,21]),(-246.,-84.,[21,22,21])]:
        for i,w in enumerate(spans):
            avenues(s,x-43.7*i,y,float(w),i+5,.109)
    for sign in (-1,1):
        for i in range(11):
            x=-15.-24.613*i
            if abs(x+221.)<6.:continue
            y=-249.271 if sign<0 else -227.616
            if (sign>0 and 139.<-x<164.) or (sign<0 and x<-219.):continue
            lamp(s.sub(x,y,.13,pi if sign<0 else .0),1,1.114)
            if i%2!=0:bench(s.sub(x-2.272,y,.106,pi if sign<0 else .0),0,1)
    for i in range(6):
        x=-245.891+i*8.925
        if i==3:continue
        park(s,x,-232.617,0,i+3,.058)
        if i%2==0:
            spot(s,x,-230.377,-78.,18,.117,DAILY)
            suitcase(s.sub(x+1.031,-230.17,.121,-.24),i)
    for x in (-268.,-256.,-235.,-200.,-183.):
        binbox(s.sub(x,-227.13,.114))
    yards.post(s.sub(-224.,-229.71,.114),'出发   /   到达','WESTMERE','#104457')
    porttown.curbside(s,-149.571,-229.471,13.89,'旅舍接驳   /   HOTEL VAN',1)
    # The building's own 3.1 m entrance threshold and centre aisle run
    # through the floor at the same datum as the shopping promenade.
    inns.hotel(s.sub(-244.31,-257.248,.109,pi),4,4)
    front=s.sub(-211.,-255.213,.102,pi)
    porttown.low(front,[(0.,.0,6,1),(-10.871,.0,23,5),(-22.071,.0,20,4),(-33.823,.0,8,0)],16)
    for j in range(4):
        x=-208.+11.25*j
        lamp(s.sub(x,-251.94,.104,pi))
        spot(s,x+1.7,-253.141,147.,20 if j==3 else 4,.127,DAILY)
        walk(s,x-3.47,-251.833,x-11.387,-251.919,.117,19)
    for i in range(4):
        x=-146.152+33.224*i
        for side in (-1,1):
            yards.parking(s.sub(x,-263.4+6.47*side,.0,pi if side<0 else .0),9,5.431,2.868,643+i*29+side,.683,.065)
        yards.lane(s.sub(x,-263.448),33.229,7.46,.051,False,False,None)
        for y in (-257.373,-269.737):tree(s,x+14.477,y,2*i,5.131,False,.068)
        if i>0:yards.surface(s,x-16.523,-255.511,5.774,16.112,8,ASPHALT,.064,1)
    yards.lane(s.sub(-26.176,-257.371,.0,pi*.5),24.821,7.132,.051,False,False,None)
    for y in (-239.614,-263.24):
        yards.surface(s,-17.123,y,14.661,7.286,8,ASPHALT,.056,1)
    for i in range(3):walk(s,-214.+42.831*i,-224.337,-178.276+42.831*i,-224.248,.124,18+i)
    sound(s,'Rubber',-221.,-242.911,1.135,59.,.201)
    sound(s,'Bus',-149.117,-234.,1.655,29.,.128,4.,(6,22))
    sound(s,'Trays',-213.261,-257.22,2.338,21.,.269,5.,(5,22))
    sound(s,'Village',-242.,-256.,1.722,26.,.217,5.,(6,23))
    # Cargo and air rescue behind the apron perimeter, screened off
    # from the hotel and passenger traffic by a parallel boundary.
    yards.jointed(s,-93.,-208.447,176.,29.657,60,runway.BROOM,.053,5.281)
    wirework.fence(s,-265.,-192.,-253.,-196.99)
    wirework.fence(s,-188.87,-197.011,-182.394,-219.921)
    wirework.fence(s,-182.394,-219.921,-38.671,-219.921)
    wirework.fence(s,-24.78,-219.921,1.,-219.921)
    wirework.fence(s,1.,-219.921,1.,-196.241)
    yards.surface(s,-31.581,-219.182,13.861,24.483,8,ASPHALT,.059,1)
    wirework.booth(s.sub(-40.122,-218.341,.071,pi))
    wirework.reader(s.sub(-35.441,-219.13,.091),True,True)
    wirework.reader(s.sub(-26.261,-219.13,.091),False,False)
    spot(s,-33.211,-218.123,-89.,9,.083,ALL)
    rescue=s.sub(-65.671,-193.23,.022,pi)
    hangars.depot(rescue,'西汀机场    /    消防救援',('01  应急','02  救护','03  灭火'),0,19.,7.463,(-1,-1,0))
    fleet.response(rescue.sub(-6.21,4.445,.059),True)
    for j in range(3):spot(rescue,-4.236+6.821*j,-1.818,-92.,15,.057,ALL)
    freight.forklift(s.sub(-79.18,-177.371,.049,.171),0,2)
    runway.control(s.sub(-13.,-145.1,.047,pi))
    for x in (-14.,-5.):walk(s,x,-160.122,x,-173.648,.067,6)
    sound(s,'Generator',-11.,-153.117,2.733,41.,.217)
    cargo=s.sub(-123.227,-188.512,.028,pi)
    hangars.span(cargo,43.813,28.221,9.177,2.221,BAKELITE,PRIMER)
    named(cargo.sub(.0,-.381,9.884),'西汀空运     /   维修库',12.115,1.483,'#124040',style='transit',kind=11)
    for a in (-1,1):
        for i in range(6):
            c=cargo.sub(a*17.777,2.161+3.965*i,.051,pi*.5*a)
            if i<2:hangars.tools(c)
            else:freight.rack(c,2,i)
        for j in range(6):freight.pallet(cargo.sub(9.442*a,3.088+j*2.194,.058,.024*j),j%3)
        walk(cargo,14.21*a,-1.717,14.137*a,24.261,.06,5 if a>0 else 6)
    for j in range(3):
        freight.container(s.sub(-163.+j*3.437,-199.934,.061),j,j+4)
        freight.truck(s.sub(-163.+j*8.173,-182.964,.056,pi),2 if j==1 else 3)
        spot(s,-164.031+j*4.132,-171.13,113.,5 if j%2 else 6,.064,DAILY)
    freight.forklift(cargo.sub(-3.561,5.835,.049,1.247),0,1)
    freight.truck(cargo.sub(4.251,11.521,.053),1)
    runway.train(s.sub(-193.,-137.,.056,.917),3)
    runway.train(s.sub(-53.982,-156.582,.047,.0),2)
    for x in (-96.,-116.,-138.):
        walk(s,x,-174.15,x+.16,-136.31,.051,6)
    sound(cargo,'Welding',-15.332,11.672,1.986,38.,.193,5.,OFFICE,gap=(8.,25.))
    sound(cargo,'Turbine',.0,-24.281,5.131,112.,.172)
    # Keep the centre of the boarding road and its footway open.
    measured_path(s,'west_taxi', [(-8.,-302.,.069),(-8.,-238.,.055),(-221.,-238.,.054),
                                        (-221.,-230.03,.117),(-221.,-222.447,.122)],True)
    measured_path(s,'west_shop',[(-221.,-238.,.067),(-221.,-251.871,.126),
                                    (-244.31,-251.816,.127),(-244.31,-260.291,.124)])
    measured_path(s,'west_service',[(-31.59,-233.223,.077),(-31.57,-174.967,.069),
                                    (-44.171,-163.321,.06),(-123.19,-163.239,.054),(-123.17,-199.452,.093)])

def link(p):
    import islander
    earthworks(p)
    stripway(p)
    landside(p)
    station(p)
    boarding(p)
    islander.vehicle(p)
    flightpath.route(p)
