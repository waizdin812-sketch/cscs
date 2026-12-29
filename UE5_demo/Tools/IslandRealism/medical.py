"""West emergency wing, outdoor patient transfer and ambulance arrivals."""
from citywork import *
from civic import desk
from terminal import seats
from visitors import spot,walk,TALK,CHAT,SEATED,ALL
from fleet import response,FIRE
from shopfit import indoor

SEA=(.021,.238,.257)
COOL=(.759,.766,.721)
MINT=(.461,.647,.572)
SNOW=(.844,.844,.758)
SIGN='#066566'
ALERT='#ac2918'
W=7.84
L=27.
LANDING=21.476
DEPTS=('急诊分诊','留观病区','康复医学科','住院病房')
SERVICES=('抢救室','观察室','治疗室','护士站')

def cross(g,x,y,z,r,c,m=59):
    box(g,m,c,x,y,z,2*r,.167,.592*r)
    box(g,m,c,x,y-.004,z,.592*r,.165,2*r)

@lru_cache(maxsize=3)
def medical_bed(index):
    g,b=Mesh(),Mesh()
    cap(g,20,BRUSH,0,0,.391,.937,1.99,.122)
    cap(g,34,LINEN,0,0,.516,.967,1.981,.182)
    cap(b,34,SNOW,0,.661,.694,.796,.447,.115)
    cap(g,34,(MINT,COOL,(.376,.579,.652))[index],0,-.294,.701,.997,1.297,.102)
    for a in (-1,1):
        for side in (-1,1):
            x=a*.394;y=side*.853
            tube(b,20,ALLOY,(x,y,.186),(x,y,.429),.039,6)
            tube(b,59,BLACK,(x-.031,y,.101),(x+.031,y,.101),.104,8)
        box(b,20,ALLOY,0,1.021*a,.684,1.053,.066,.687)
        box(b,59,COOL,0,1.021*a,.783,1.067,.096,.401)
        box(b,59,SEA,0,1.024*a,.913,.658,.119,.063)
        for y in (-.9,.047,.871):cap(b,20,BRUSH,a*.506,y,.418,.041,.046,.515)
        box(b,20,BRUSH,a*.507,-.017,.945,.049,1.84,.058)
    # IV stand, pump and monitor.
    x,y=.657,.723
    tube(b,20,BRUSH,(x,y,.037),(x,y,2.154),.018,7)
    tube(b,20,BRUSH,(x-.19,y,2.15),(x+.19,y,2.15),.022,6)
    tube(b,20,BRUSH,(x,y,.013),(x,y,.081),.174,8)
    box(b,59,COOL,x-.168,y,1.974,.162,.063,.304)
    box(b,59,ALLOY,x-.168,y,1.777,.046,.037,.101)
    box(b,59,COOL,x,y,1.361,.289,.147,.244)
    box(b,59,IRON,x,y-.08,1.378,.247,.016,.132)
    box(b,12,(.01,.335,.151),x,y-.092,1.369,.178,.014,.014)
    return g,b

@indoor
def stretcher(s,kind=0):
    g,b=medical_bed(kind)
    s.put(g,10,True);s.put(b,3)
    footprint(s,0,0,1.16,2.1,0)
    s.scene.stats['observation_beds']+=1

def wallrun(s,n,step,entrance=False,aspect=0,key=0):
    g,b=Mesh(),Mesh()
    for j in range(n):
        x=(j-(n-1)*.5)*step
        left=x-step*.5;right=x+step*.5
        width=.27 if aspect==1 else .401
        if entrance and j==n//2:
            door(g,b,51,SNOW,x,0,0,step,SEA,top=2.826)
            continue
        wall(g,51,SNOW,left,left+width*.5,0)
        wall(g,51,SNOW,right-width*.5,right,0)
        window(g,b,51,SNOW,left+width*.5,right-width*.5,0,0,
               .396 if entrance else .946,2.95,-1,SEA,aspect==1,(.58 if (j+key)%4==2 else 0.))
        box(g,59,SEA if key==0 else MINT,x,-.135,.237,step,.146,.416)
        box(b,59,SEA,x,-.123,3.329,step,.077,.107)
        if j<n-1:
            cap(b,0,TILE,right,-.151,.45,.147,.209,2.845)
    s.put(g,10,True);s.put(b,1)

def deck(s):
    g,b=Mesh(),Mesh()
    def slab(x1,x2,y1,y2):
        cap(g,22,COOL,(x1+x2)/2,(y1+y2)/2,-.224,x2-x1,y2-y1,.224)
    h=LANDING
    slab(-W,W,0,h)
    for a in (-1,1):
        x=a*(W+1.639)*.5
        cap(g,22,COOL,x,(h+L)*.5,-.224,W-1.639,L-h,.224)
        cap(g,20,SEA,a*1.649,h+2.518,0,.077,5.036,1.03)
        box(b,20,ALLOY,a*1.649,h+2.51,1.073,.103,5.031,.071)
    slab(-1.639,1.639,h+4.879,L)
    box(g,51,COOL,0,h+4.935,.508,3.292,.127,1.016)
    box(b,20,ALLOY,0,h+4.918,1.081,3.313,.155,.134)
    s.put(g,10,True);s.put(b,1)

def soffit(b,x,y,w,d,z=3.361):
    # Suspended ceiling on a modular carrier grid. Hatches and slotted
    # extract grilles sit below the slab but above the luminaires.
    cap(b,59,COOL,x,y,z,w,d,.055)
    for i in range(1,round(w/.607)):
        cap(b,59,TILE,x+(i/round(w/.607)-.5)*w,y,z-.013,.017,d,.018)
    for i in range(1,round(d/1.193)):
        cap(b,59,TILE,x,y+(i/round(d/1.193)-.5)*d,z-.012,w,.015,.018)
    for side in (-1,1):
        for v in np.arange(y-d*.5+1.141,y+d*.5,5.438):
            u=x+w*side*.184
            box(b,9,BRUSH,u,v,z-.022,.494,.672,.027)
            for i in range(10):
                box(b,9,IRON,u,v-.26+.0577*i,z-.038,.398,.022,.012)

@indoor
def ward(s,k):
    g,b=Mesh(),Mesh()
    if k:deck(s)
    else:cap(g,22,COOL,0,L*.5,-.411,W*2+.332,L+.36,.411)
    wallrun(s,5,2*W/5,k==0,1,k)
    wallrun(s.sub(0,L,0,pi),5,2*W/5,False,0,k)
    for side in (-1,1):
        wallrun(s.sub(side*W,L*.5,0,side*pi/2),8,L/8,False,1 if side<0 else 0,k)
    stair(g,b,0,LANDING,0.,guard=SEA)
    soffit(b,0,10.576,15.559,20.911)
    for side in (-1,1):soffit(b,side*4.815,23.981,5.961,5.711)
    for side in (-1,1):
        # Side bays with 1.85m openings off the central spine.
        sign=side
        x=side*2.131
        for u,v in ((8.266,9.342),(11.371,14.132),(16.079,17.996),(20.181,23.015)):
            cap(g,51,COOL,x,(u+v)*.5,0,.181,v-u,H-.204)
            box(b,59,SEA,x-sign*.112,(u+v)*.5,.924,.062,v-u,.111)
        for y in (8.339,12.745,17.173,22.024):
            cap(g,51,SNOW,side*4.942,y,0,5.64,.17,H-.202)
            cap(b,59,MINT,side*4.942,y+.087,.172,5.413,.048,.998)
        box(b,59,SEA,side*1.374,10.951,.007,.156,16.471,.009)
        for j,y in enumerate((10.518,14.914,19.443)):
            u=side*6.357
            stretcher(s.sub(u,y+.72,.005,side*-pi/2),(k+j)%3)
            if k>0 or j!=2:stretcher(s.sub(u,y-.897,.005,side*-pi/2),(k+j+1)%3)
            cap(g,59,MINT,side*3.084,y+1.352,.047,1.451,.631,.86)
            cap(b,22,WHITE,side*3.084,y+1.351,.911,1.505,.721,.056)
            for i in range(3):
                box(b,9,BRUSH,side*3.084,y+1.026,.233+i*.237,.227,.077,.054)
            tube(b,20,ALLOY,(side*4.786,y-.016,2.871),(side*7.672,y-.016,2.871),.033,8)
            for j2 in range(7):
                box(b,41,MINT,side*(7.514-j2*.078),y+.054*(-1)**j2,1.779,.104,.143,2.018)
            if k==0 or side>0:
                named(s.sub(side*2.015,y+.093,2.631,-side*pi/2),('%d%02d   '%(k+1,j+1+(3 if side>0 else 0)))+SERVICES[k],1.666,.357,SIGN,style='plain',kind=3)
            cap(g,51,SNOW,x,y,2.438,.182,2.294,H-2.62)
        if k:
            for j,y in enumerate((2.12,4.058,6.037)):
                if side==-1 and j==1:continue
                stretcher(s.sub(6.236*side,y,.003,-side*pi/2),(k+j)%3)
            cap(g,51,SNOW,x,2.066,0,.183,3.892,H-.191)
            cap(g,51,SNOW,x,7.224,0,.183,2.091,H-.191)
        else:
            s.scene.stats['intake_desks']+=int(side==1)
        for y in (1.958,5.593,10.011,14.576,19.28,24.849):
            box(b,20,IRON,side*4.627,y,H-.333,1.223,.55,.129)
            box(b,67,WHITE,side*4.627,y,H-.413,1.176,.484,.044)
    for y in (3.064,8.312,12.8,17.309):
        box(b,67,WHITE,0,y,H-.32,1.512,.382,.094)
    named(s.sub(0,8.214,2.668),'0%d   /   %s'%(k+1,DEPTS[k]),3.37,.643,SIGN,style='transit',back=True)
    for i in (-1,1):
        box(b,20,BRUSH,i*1.331,8.206,2.994,.046,.044,.951)
    if not k:
        desk(g,b,4.663,5.992,4.248,SEA)
        named(s.sub(4.767,8.148,2.198),'急诊分诊   /   TRIAGE',4.413,.802,SIGN)
        for x in (3.541,5.833):
            spot(s,x,6.763,-90.,5 if x<4 else 6,z=.036,hours=ALL)
        spot(s,5.033,4.711,90.,z=.023,clip=TALK)
        for j in range(3):
            seats(s.sub(-4.778,1.62+j*1.872,.016,pi),6,j,2 if j==1 else 5)
        stretcher(s.sub(-4.973,7.184,.005,pi/2))
        for i in range(3):
            box(b,59,SEA,0,.651+.873*i,.013,2.139,.159,.019)
    walk(s,-.788,4.219,-.824,17.104,.024,5+k%2,ALL)
    spot(s,3.626,15.188,11.,6 if k%2 else 5,z=.027,hours=ALL)
    s.put(g,10,True);s.put(b,3)

def pad(s):
    g,b=Mesh(),Mesh()
    deck(s)
    parapet(g,COOL,0,L*.5,0,2*W+.22,L+.28,1.018)
    for a in (-1,1):
        box(g,20,ZINC,4.057*a,24.059,.639,1.496,2.264,1.278)
        for y in (23.678,24.639):
            tube(b,9,IRON,(a*4.057,y,1.276),(a*4.057,y,1.361),.419,12)
        for y in (2.758,11.,19.138):
            cap(g,20,BRUSH,a*5.18,y,.012,.299,.249,1.105)
            b.beam(20,IRON,(a*5.18,y,.037),(a*7.741,y,1.11),.141,.137,(0,1,0))
    # Roof landing deck raised above the drainage pan. Human access uses
    # the same four turnback stairs as the wards below.
    centre=9.487
    tube(g,59,GREEN,(0,centre,1.063),(0,centre,1.318),8.683,40)
    for i in range(8):cap(g,0,TILE,0,19.947-i*.281,-.13+i*.16475,2.049,.287,.29475)
    for i in range(48):
        a=i*pi/24;b1=a+pi/24
        for r,w,c in ((6.952,.209,YELLOW),(8.261,.13,WHITE)):
            b.beam(59,c,(r*cos(a),centre+r*sin(a),1.341),(r*cos(b1),centre+r*sin(b1),1.341),.031,w,(0,0,1))
        if not i%3:
            x,y=8.403*cos(a),centre+8.403*sin(a)
            tube(b,12,(.064,.434,.192),(x,y,1.319),(x,y,1.412),.087,8)
    for a in (-1,1):box(b,59,WHITE,1.6*a,centre,1.349,1.104,5.825,.053)
    box(b,59,WHITE,0,centre,1.349,3.093,.942,.053)
    s.put(g,10,True);s.put(b,1)

def ambulance_bay(s):
    g,b=Mesh(),Mesh()
    cap(g,8,ASPHALT,0.,-7.742,-.326,16.311,15.697,.335)
    cap(g,52,CURB,0.,-1.113,-.201,16.484,2.398,.228)
    cap(g,20,COOL,0.,-3.636,3.429,16.249,7.834,.289)
    box(g,59,FIRE,0.,-7.557,3.651,16.331,.306,.549)
    cross(b,6.394,-7.746,3.841,.692,SNOW)
    for a in (-1,1):
        for y in (-7.165,-.385):
            x=a*7.67
            cap(g,0,TILE,x,y,.019,.382,.34,3.409)
            box(b,59,FIRE,x,y,.848,.418,.371,.208)
            b.beam(20,BRUSH,(x,y,2.216),(x-1.569*a,y,3.459),.083,.154,(0,1,0))
        for i in range(2):
            x=a*(2.01+4.141*i)
            for y in (-1.313,-5.617):
                box(b,66,WHITE,x,y,3.401,1.638,.341,.093)
        for x in (a*2.62,a*6.517):
            line(b,x,-12.122,x,-2.718,.132,.023,YELLOW)
        line(b,a*2.622,-2.691,a*6.529,-2.691,.15,.023,YELLOW)
        bollard(s.sub(a*2.734,-1.959,.032),FIRE)
    for i in range(16):
        line(b,-1.91,-3.-.51*i,1.91,-3.-.51*i,.213,.023,MILK)
    named(s.sub(0.,-7.768,3.718),'急  诊   /   EMERGENCY     24 h',9.734,.991,ALERT,style='plain')
    named(s.sub(0.,-.388,3.067),'抢救绿色通道',3.719,.578,SIGN)
    response(s.sub(4.376,-5.984,.019),True)
    response(s.sub(-4.465,-8.196,.017,pi),True)
    spot(s,-2.918,-4.178,24.,5,z=.023,hours=ALL,clip=TALK)
    spot(s,3.064,-2.823,68.,6,z=.024,hours=ALL)
    walk(s,-.89,-10.251,-.682,2.341,.037,6)
    s.put(g,10,True);s.put(b,1)

def gallery(s,clinic):
    g,b=Mesh(),Mesh()
    x1=-23.379 if clinic else -18.769
    x2=20.89
    depth=3.926 if clinic else 2.713
    ink=SEA if clinic else BLUE
    ramp=(x2+x1)/2
    cap(g,52,CURB,ramp,-.916,-.299,x2-x1,5.024,.323)
    cap(g,59,COOL,ramp,1.46-depth*.5,3.169,x2-x1,depth+.716,.208)
    box(g,59,ink,ramp,1.119-depth,3.306,x2-x1+.19,.189,.498)
    for dx in (-17.782,-10.137,-5.501,5.462,10.516,18.047):
        y=1.573-depth if clinic else .386
        cap(g,0,TILE,dx,y,-.057,.351,.426,3.271)
        cap(b,59,ink,dx,y,.017,.377,.457,.618)
        for a in (-1,1):
            b.beam(20,BRUSH,(dx,y,2.104),(dx+a*1.187,y,3.233),.083,.096,(0,1,0))
        footprint(s,dx,y,.56,.56,0)
    for dx in range(-16,20,5):
        box(b,66,LAMP,dx,.31-depth*.32,3.127,1.531,.278,.063)
        for j in range(5):
            box(b,20,BRUSH,dx-.579*j,1.341-depth*.5,3.123,.057,depth-.117,.099)
    words=('门 诊  大 厅   /   OUTPATIENTS','住院部   /   INPATIENTS','药房  ·  检验科') if clinic else ('综合服务大厅','接警中心   /   24 h','交通事务')
    for x,title in zip((0,14.32,-14.32),words):
        named(s.sub(x,.98-depth,3.262),title,8.516 if not x else 5.231,.675,SIGN if clinic else '#142e5d',style='plain')
    if clinic:
        for a in (-1,1):
            bench(s.sub(a*7.805,-2.634,.021),2.278)
            plantbed(s.sub(a*7.844,-4.199,-.049),5.247,0,3)
            binbox(s.sub(a*9.36,-2.618,.021),False,ink)
    for i in (-1,1):
        x=i*4.957
        line(b,x,-17.5,x,-5.799,.097,-.043,YELLOW)
    s.put(g,10,True);s.put(b,1)
    walk(s,-15.753,-1.093,17.134,-1.249,.054,5 if clinic else 2)
    walk(s,1.443,-16.128,1.412,-4.276,-.023)
    walk(s,-.726,-3.418,-.392,-16.197,-.023)
    spot(s,2.894,-1.977,166.,5 if clinic else 1,z=.047,hours=ALL)
    spot(s,2.129,-2.087,4.,z=.053,clip=TALK)

def hospital(p):
    s=Local(p,(1880.,551.,25.299513),pi/2-.39)
    gallery(s,True)
    new=s.sub(-31.42,1.966)
    footprint(new,0,13.5,16.283,27.28,3,1,1)
    footprint(new,0,-6.,16.509,12.89,4,0,1)
    for k in range(4):ward(new.sub(0,0,k*H),k)
    pad(new.sub(0,0,4*H))
    ambulance_bay(new)
    g,b=Mesh(),Mesh()
    # Sandstone core with inset wayfinding, sun fins and a raised return.
    for a in (-1,1):
        x=a*(W-.11)
        cap(g,59,SEA,x,-.331,0,.663,.644,4*H+.92)
        for k in range(4):
            cap(g,0,TILE,x,-.42,H*(k+1)-.177,.789,.739,.234)
        drain(b,x,-.738,0,4*H,-1)
        for y in (.23,11.837,23.791,26.754):
            cap(g,0,COOL,(W+.106)*a,y,0,.783,.517,4*H+.41)
    cap(g,59,SEA,4.201,-.734,4.13,2.082,.459,10.381)
    cap(b,20,BRUSH,4.201,-.782,14.507,2.193,.591,.206)
    named(new.sub(4.201,-1.018,9.115),'中 心 医 院    急 诊 楼',1.881,9.637,SIGN,style='plain')
    for x in (-5.23,0.):
        box(b,20,IRON,x,-.343,14.971,.088,.096,1.549)
    named(new.sub(-2.615,-.487,15.636),'急诊医疗中心   120',8.439,1.437,ALERT,style='plain',kind=11)
    new.put(g,11);new.put(b,1)
    for a in (-1,1):
        hydrant(s.sub(a*3.659,-18.362,-.045))
        bollard(s.sub(a*3.81,-7.216,-.049),SEA)
        for j in range(6):
            x=a*(7.642+3.122*j)
            u=x+a*1.513
            g=Mesh()
            line(g,u,-15.812,u+.996,-10.47,.115,-.044)
            s.put(g,1)
    named(s.sub(-21.31,-1.349,2.541,pi/2),'急诊   ←     /     住院部   →',3.21,.556,SIGN,back=True)
    p.destination('澜湾中心医院急诊分诊',new,0.,3.823,.079)
    p.stats['emergency_wings']+=1
