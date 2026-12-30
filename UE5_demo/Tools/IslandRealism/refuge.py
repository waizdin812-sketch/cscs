"""Straits district emergency centre, linked to the bridge-end road.
Trucks turn left towards the docks. An independent footway on the right
runs past both public distribution points and the three transit tents.
"""
from workshed import *
import fieldcamp,valley

BOARD=(.022,.093,.128)
LEDS=(.491,.893,.806)
BLUEGRAY=(.244,.303,.306)
SAIL=(.721,.714,.664)
RESERVE=(.22,.217,.17)

def wallmap(t):
    """Dispatchers see a miniature of the actual coastline and the roads.
    Pixels here are compact vector contours, fixed with the building."""
    import cv2
    p=t.scene
    d=Mesh()
    box(d,68,FELT,.0,.0,.0,8.879,.223,3.442)
    box(d,69,BOARD,.0,-.129,.0,8.678,.041,3.316)
    for i in range(39):box(d,69,BLUEGRAY,(i-19)*.216,-.152,.0,.007,.006,3.181)
    for j in range(13):box(d,69,BLUEGRAY,.0,-.152,(j-6)*.246,8.337,.006,.006)
    def point(u,v):return (-2.134+.000934*(u+1024.),-.17,1.477-(v+1024.)*.000731)
    land=cv2.resize((p.h>.55).astype('uint8'),(256,256),interpolation=cv2.INTER_NEAREST)
    contours,_=cv2.findContours(land,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    for shape in contours:
        if cv2.contourArea(shape)<90.:continue
        row=cv2.approxPolyDP(shape,2.273,True).reshape(-1,2)*16.-1024.
        for first,last in zip(row,np.roll(row,-1,axis=0)):
            d.beam(69,LEDS,point(*first),point(*last),.014,.014)
    for k,(title,x,y,z) in enumerate(p.destinations):
        u,v,h=point(x,y)
        if abs(h)<1.48:box(d,69,(SAIL,CIDER,LEDS)[k%3],u,v-.027,h,.037,.015,.037)
    for a in (-1,1):
        for j in range(9):
            x=3.31*a
            z=1.14-j*.275
            box(d,69,(LEDS,RESCUE,YELLOW,LEDS)[(j+a)%4],x-.679,-.161,z,.132,.01,.138)
            for k in range(2):
                w=.756+.39*cos(k+j*.3)
                box(d,69,SAIL,x-.48+w*.5,-.167,z+.039-.082*k,w,.019,.029)
    t.put(d,3)
    named(t.sub(-3.287,-.19,1.413),'气 象     /    台 风 预 警',1.817,.223,'#0e3544',style='plain')
    named(t.sub(3.142,-.19,1.413),'联 动     /    救 援 资 源',1.817,.223,'#103241',style='plain')

def command(t):
    gardenbuilding(t,'海峡应急指挥中心','EMERGENCY OPERATIONS    /    24 H',23.14,13.938,2,MARINE,'#153948',False,True,53,5.237)
    wallmap(t.sub(.0,13.518,2.827))
    for a in (-1,1):
        for j in range(2):
            for i in range(3):
                x=a*(2.753+i*2.429)
                u=t.sub(x,5.751+j*3.916,.0,pi)
                billets.desk(u,(i+j)%3)
                if (i+j+a)%3:
                    spot(u,.0,.917,-90.,(3,4,9,10)[(i+j+a)%4],.0,ALL if not j else DAILY,SEATED)
                footprint(t,x,5.288+j*3.916,2.273,1.742,0)
        cabinets(t.sub(10.72*a,8.989,.0,-a*.5*pi),4,int(a)+1)
        lockers(t.sub(a*10.71,3.192,.0,-a*.5*pi),6,int(a)+2)
        seats(t.sub(a*6.138,2.684,.0,pi),5,1,2,DAILY)
        footprint(t,a*6.138,2.684,3.411,.771,0)
    walk(t,-7.872,11.856,5.469,11.923,.019,10,ALL)
    spot(t,-1.051,7.367,68.,3,.019,ALL,TALK)
    # The sirens and aerial array stand clear of the roof machinery.
    g,b=Mesh(),Mesh()
    for x in (-7.51,-2.023):
        tube(g,68,BRUSH,(x,.623,5.232),(x,.623,10.672),.099,8,.04)
        for j in range(4):
            a=j*pi*.5
            pt=(x+.736*cos(a),.623+.736*sin(a),8.402)
            tube(b,68,THERMAL,(x,.623,8.741),pt,.073,10,.286)
            tube(b,68,IRON,pt,(pt[0]+.012*cos(a),pt[1]+.012*sin(a),pt[2]-.009),.259,10)
        tube(b,66,RESCUE,(x,.623,10.578),(x,.623,10.894),.092,8)
    box(b,68,RESCUE,.0,-.362,4.881,23.64,.138,.349)
    t.put(g,10,True);t.put(b,11)
    landmark(t,'海峡应急指挥中心',.0,-2.147,-.049)
    sound(t,'Relay',.062,9.638,1.271,16.,.298,3.)
    sound(t,'Duct',8.723,6.167,3.732,17.,.124)
    measured_path(t,'straits_ops',[(.0,-4.49,-.037),(.0,2.83,.036),(.0,11.759,.029),(5.691,11.746,.021)],True)
    t.scene.stats['dispatch_desks']=12

def stockpile(t):
    shed(t,'海 峡 应 急 物 资 仓 库','MEDICAL  /  SHELTER  /  FOOD   •   02',26.14,18.667,6.831,RESCUE,'#803118',6.837)
    for i in (-1,1):
        for j in range(3):
            x=7.911*i
            u=t.sub(x,5.169+4.983*j)
            freight.rack(u,3,(i+j*3)%4)
            named(u.sub(.0,-.713,4.659),('卫 生 用 品','安 置 物 资','备 用 食 品')[j],2.63,.481,'#1a4963',style='plain')
        freight.pallet(t.sub(i*8.517,2.311),3)
    freight.forklift(t.sub(-5.188,2.558,.0,.19),2,2)
    for i in range(5):freight.pallet(t.sub(2.416+i*1.332,17.241),2+(i&1))
    spot(t,-4.021,2.997,177.,6,.017,ALL)
    walk(t,-10.141,7.641,8.924,7.655,.017,5)
    walk(t,1.392,2.644,1.473,14.516,.018,15)
    landmark(t,'海峡应急物资仓库',.0,-2.894,-.046)
    sound(t,'Derrick',-3.162,4.12,1.272,26.,.151,4.,(6,21),pitch=1.142)
    sound(t,'Chiller',3.327,13.724,4.123,19.,.144)
    measured_path(t,'straits_store',[(.0,-5.119,-.036),(.0,16.037,.036),(.0,7.609,.019),(-9.813,7.611,.023)])

@lru_cache(maxsize=4)
def drums(k):
    g,b=Mesh(),Mesh()
    c=(BOTTLEBLUE,SAIL,HARBOR,THERMAL)[k]
    tube(g,69,c,(.0,.0,.0),(.0,.0,1.311),.589,18)
    for z in (.085,.327,.944,1.289):
        tube(b,69,c,(.0,.0,z-.03),(.0,.0,z+.03),.626,18)
    tube(g,69,c,(.0,.0,1.302),(.0,.0,1.531),.589,18,.271)
    tube(g,69,BOARD,(.0,.0,1.526),(.0,.0,1.619),.298,12)
    tube(b,68,BRUSH,(.0,-.583,.453),(.0,-.781,.453),.046,8)
    tube(b,68,ALLOY,(.0,-.763,.46),(.0,-.763,.331),.034,8)
    box(b,69,RESCUE,.0,-.726,.517,.167,.029,.031)
    for i in (-1,1):box(b,69,THERMAL,.544*i,-.609,.768,.031,.263,.622)
    box(b,69,SAIL,.0,-.601,.766,.471,.045,.291)
    box(b,69,BLUE,.0,-.63,.786,.313,.024,.08)
    return g,b

def distribution(t,k):
    c=RESCUE if k else MARINE
    place(t,valance(10.62,5.89,c),11)
    label='海峡食品配给站' if k else '海峡饮水供应点'
    named(t.sub(.0,-3.021,2.798),label,5.03,.716,'#a53512' if k else '#185577',second='FOOD RATIONS' if k else 'DRINKING WATER',style='plain',frame=c,kind=11)
    g,b=Mesh(),Mesh()
    for j in range(4):
        x=2.119*(j-1.5)
        cap(g,68,RIVET,x,-1.379,.0,2.027,1.211,.429 if not k else .873)
        box(g,68,ALLOY,x,-1.382,.453 if not k else .909,2.077,1.314,.07)
        if not k:
            place(t.sub(x,-1.52,.49),drums(j))
            for a in (-1,1):
                tube(b,69,SAIL,(x+a*.811,-1.771,.491),(x+a*.811,-1.771,.651),.062,7,.083)
            place(t.sub(x,1.912),drums((j+2)%4))
        else:
            freight.pallet(t.sub(x,1.997),3)
            for r in range(2+j%2):
                for i in range(4):
                    xx=x+(i-1.5)*.422
                    cap(b,51,BEIGE if (r+i)%3 else SAIL,xx,-1.738,.947+.154*r,.393,.487,.149)
                    box(b,68,OAK,xx,-1.743,1.022+.154*r,.069,.489,.162)
                    box(b,59,SAIL,xx-.102,-1.986,1.035+.154*r,.093,.008,.046)
        if j%2:spot(t,x,-.184,-92.,5 if k else 6,.018,ALL,TALK)
        if j!=2:spot(t,x,-2.87,92.,(18,4,3,20)[j],.017,DAILY)
    footprint(t,.0,-1.43,8.414,1.342,0)
    footprint(t,.0,1.912,8.416,1.113,0)
    t.put(g,10,True);t.put(b,3)
    landmark(t,label,.0,-4.366,.027)
    sound(t,'Market' if k else 'Basin',.0,-1.474,1.061,14.,.264,2.5,(5,23),pitch=.91 if k else 1.126)
    measured_path(t,'straits_dist%d'%k,[(.0,-6.231,.029),(.0,-2.884,.029),(4.64,-2.914,.027),(4.724,.431,.024),(-4.733,.441,.026)])

def lodge(t):
    gardenbuilding(t,'海 峡 避 难 所','COMMUNITY REFUGE    /    01',26.439,17.211,0,MOSS,'#1d573b',False,False,60,4.273)
    for a in (-1,1):
        for j in range(4):
            x=a*(3.97+2.353*j)
            for i in range(3):
                u=t.sub(x,6.238+4.536*i)
                valley.bed(u,j+i)
                footprint(u,.0,.0,1.521,2.124,0)
                for side in (-1,1):
                    g=Mesh()
                    cap(g,68,ALLOY,side*.966,.991,.0,.047,.062,2.317)
                    box(g,34,SAIL,side*.512,.988,1.27,.914,.046,1.889)
                    box(g,68,RIVET,side*.493,.99,2.271,.988,.063,.071)
                    u.put(g,10,True)
        lockers(t.sub(a*9.242,.973),9,3)
        seats(t.sub(a*4.236,2.068,.0,pi),4,2,1)
        for row in range(2):
            spot(t,a*(5.28+3.816*row),8.557+4.513*row,156.+a*31.,-1,.025,DAILY,TALK)
    named(t.sub(.0,17.005,2.466),'登记后按床号安置',4.92,.732,'#194c37')
    walk(t,.731,14.639,.718,2.74,.036,1,ALL)
    spot(t,1.741,3.644,-146.,7,.033,ALL)
    landmark(t,'海峡避难所',.0,-2.515,-.041)
    measured_path(t,'straits_refuge',[(.0,-4.96,-.043),(.0,14.275,.032),(.0,8.464,.024),(-10.446,8.461,.024)],True)
    sound(t,'Village',-4.128,8.094,1.161,17.,.193)
    sound(t,'Duct',6.815,12.648,3.021,16.,.164)
    t.scene.stats['refuge_beds']+=24

def tent(t,j):
    # Use the proven bow-shaped frame and liner, with a blue civil cover.
    # No service personnel, military logos or garrison kit are inherited.
    place(t,fieldcamp.canvas(0,BOTTLEBLUE if j!=1 else MARINE),11)
    outline(t,.0,4.854,5.601,9.82,3.822)
    footprint(t,.0,3.784,1.797,10.892,2,1,1)
    for a in (-1,1):
        for n in range(3):valley.bed(t.sub(1.731*a,1.766+2.933*n,.023),n+j)
    named(t.sub(.0,-.209,2.341),'安 置   %02d'%(j+1),1.947,.512,'#124461',style='plain',back=True)
    measured_path(t,'straits_tent%d'%j,[(.0,-3.078,.028),(.0,8.921,.047)],True)
    if j==1:landmark(t,'海峡临时安置点',.0,-2.757,.042)
    spot(t,.073,4.421,79.+j*44.,18+j,.04,DAILY)
    sound(t,'Rustle',-.774,7.188,2.228,11.,.159,pitch=.978+.076*j)
    t.scene.stats['relief_tent_beds']+=6

def centre(p):
    s=parcel(p,'relief',True,13.461)
    yards.lane(s.sub(-1.826,-4.996,.0,.5*pi),59.834,9.443,.069,True,True,GOLD,((-14.9,5.),(11.335,5.248)))
    promenade(s,5.443,-1.812,4.915,65.389,.098)
    for y in np.arange(-33.,24.,3.676):
        if -24.<y<-16. or 2.<y<10.:continue
        bollard(s.sub(3.423,y,.096),CIDER)
    for x,y,w,d in ((-21.412,-19.192,30.011,10.872),(-20.998,4.335,29.942,15.473),
                    (21.871,-22.644,29.681,18.461),(21.851,-10.766,29.667,6.233),(21.941,8.042,29.623,10.337)):
        yards.jointed(s,x,y,w,d,60,CEMENT,.078,3.637)
    for y in (-19.341,6.169):
        yards.crossing(s.sub(-1.814,y,.0,pi/2),10.289,3.291,.081)
    yards.parking(s.sub(-22.464,-27.213,.0,pi),9,5.813,3.046,47,.59,.073)
    command(s.sub(-21.233,-14.273,.143))
    stockpile(s.sub(-21.587,11.663,.14))
    lodge(s.sub(21.757,12.491,.147))
    for j in range(3):
        x=12.499+j*9.237
        yards.surface(s,x,-2.412,8.417,10.991,56,BEIGE,.051)
        tent(s.sub(x,-7.594,.096),j)
    distribution(s.sub(15.267,-22.579,.087),0)
    distribution(s.sub(29.041,-22.579,.087),1)
    freight.truck(s.sub(-31.017,5.212,.104,1.411),2)
    for j in range(4):freight.pallet(s.sub(-34.723+j*1.333,8.391,.097),j%4)
    logistics.generator(s.sub(-12.212,2.621,.081),0)
    for i in range(4):
        y=-28.671+17.486*i
        lamp(s.sub(7.649,y,.091))
        lamp(s.sub(-6.976,y,.068))
        for a in (-1,1):tree(s,37.062*a,y,3*i+int(a),6.721,False,.029)
    for a in (-1,1):
        avenues(s,23.461*a,32.201,23.819,int(a)+2)
        bench(s.sub(25.477+a*4.37,-14.831,.093),2,1)
    binbox(s.sub(9.813,-26.849,.081))
    yards.post(s.sub(7.754,-31.117,.078),'安置区   ↑','PUBLIC   /  01','#0e5244')
    yards.post(s.sub(-9.998,-31.313,.073),'应急车道','TRUCKS  ←','#8f371e')
    for y in (-29.157,-11.623,4.916):walk(s,9.391,y,33.73,y,.103,5 if y<0 else 1)
    walk(s,5.517,-29.871,5.518,20.123,.109,19)
    walk(s,-7.168,-19.317,-30.847,-19.379,.095,15)
    sound(s,'Generator',-12.221,2.649,1.094,22.,.272)
    sound(s,'Village',16.02,-9.561,1.616,31.,.232,5.,(5,22))
    measured_path(s,'straits_arrival',[(.0,-34.951,.1),(.0,-19.477,.09),(-21.227,-19.477,.096),(-21.233,-13.412,.173)])
    measured_path(s,'straits_goods',[(.0,-19.477,.09),(.0,6.787,.091),(-21.592,6.787,.103),(-21.588,11.879,.164)])
    measured_path(s,'straits_sidewalk',[(5.457,-34.862,.098),(5.467,8.071,.123),(21.758,8.071,.097),(21.758,12.924,.165)])
    measured_path(s,'straits_relief',[(5.435,-28.821,.096),(29.03,-28.828,.102),(29.032,-25.483,.111)])
    measured_path(s,'straits_transit',[(5.434,-11.417,.115),(21.746,-11.418,.091),(21.737,-6.114,.126)])
