"""Addresses and street equipment at existing quay entrances.

All search results are at the public approach, including the stairs to
the roof landing deck. Use the same elevation as each building threshold.
"""
from waterworks import *
import medical

POST=(.038,.222,.139)
IVORY=(.842,.769,.631)
NIGHT=(.067,.101,.116)
REFLECTOR=(.916,.693,.207)

def parcel(g,x,y,z,k):
    width=(.354,.455,.289,.217)[k%4]
    high=(.128,.241,.193,.114)[k%4]
    dep=(.227,.274,.189,.135)[k%4]
    colour=(BEIGE,(.571,.421,.249),(.573,.378,.202),IVORY)[k%4]
    box(g,69,colour,x,y,z+high*.5,width,dep,high)
    box(g,69,SANDSTONE,x,y,z+high+.002,.036,dep+.005,.004)
    box(g,69,BEIGE,x,y-dep*.5,z+high*.5,.036,.005,high+.003)
    box(g,69,IVORY,x+width*.28,y,z+high+.003,.077,.094,.006)
    for j in range(9):
        box(g,69,NIGHT,x+width*.28-.022+j*.005,y-.019,z+high+.007,.0019 if j%3 else .004,.029,.001)
    return z+high+.008

def postal(s):
    g,b=Mesh(),Mesh()
    # Parcel pigeonholes behind the staffed counter and printed waybills.
    x=-2.515
    for k in range(4):
        box(g,68,POST,x-1.861+k*1.24,7.658,1.077,.045,.518,2.154)
    for k in range(5):
        height=.133+.49*k
        box(g,68,PEWTER,x,7.662,height,3.822,.498,.061)
        if k==4:continue
        for j in range(6):
            if (j+3*k)%7==1:continue
            px=x+(j-2.5)*.61
            level=parcel(b,px,7.597,height+.036,j*3+k)
            if j%3==k%2 and level<height+.29:parcel(b,px-.023,7.541,level,3)
    named(s.sub(x,7.361,2.329),'邮政服务   /   寄递',3.849,.453,'#18593d',second='POSTAL SERVICES',kind=1)
    for j in range(3):
        parcel(b,-2.411+j*.547,5.331,1.113,j+2)
    # Public locker bank. The dark terminal interrupts the two door rows.
    box(g,69,POST,3.179,7.581,1.171,4.141,.611,2.323)
    for j in range(9):
        u=3.179+(j-4)*.452
        for k in range(5):
            if j==4 and k in (2,3):continue
            z=.267+.448*k
            colour=(SEAWHITE,IVORY,SANDSTONE,SEAWHITE,SEAWHITE)[(j*4+k)%5]
            box(b,69,colour,u,7.259,z,.433,.029,.429)
            box(b,68,SLATE,u+.171,7.235,z,.029,.024,.068)
            box(b,69,POST,u-.123,7.231,z+.151,.118,.017,.059)
            box(b,69,IVORY,u-.128,7.221,z+.148,.08,.01,.016)
    box(g,69,NIGHT,3.179,7.224,1.402,.421,.165,.855)
    box(b,69,BLUEPIPE,3.179,7.136,1.537,.355,.012,.418)
    for col in range(3):
        for row in range(4):
            box(b,68,SEAWHITE,3.179+(col-1)*.074,7.12,1.056+row*.062,.051,.041,.041)
    named(s.sub(3.17,7.259,2.527),'自助取件   01 – 43',4.181,.37,'#18593d',kind=1)
    # Street post box. Leave both glass leaves and the through walk free.
    for i,x in enumerate((3.874,4.373)):
        box(g,68,PEWTER,x,-.516,.319,.307,.363,.623)
        box(g,69,POST,x,-.516,.938,.486,.537,.885)
        box(g,69,POST,x,-.533,1.39,.526,.594,.071)
        box(b,68,NIGHT,x,-.789,1.143,.383,.033,.089)
        box(b,68,BRUSH,x,-.819,1.225,.428,.104,.033)
        named(s.sub(x,-.797,.929),'外埠' if i else '本岛',.35,.14,'#195439',material=68,kind=3)
    s.put(g,10,True);s.put(b,1)
    spot(s,-1.86,4.302,97.,mesh=20,z=.021,hours=(9,18),clip=TALK)
    spot(s,3.241,6.426,87.,mesh=3,z=.018,hours=(10,20))
    sound(s,'Counting',-1.164,5.3,1.276,13.,.251,2.27,(8,19))
    landmark(s,'海滨邮政局',.211,-1.247,.017)
    measured_path(s,'port_mail',[(.0,-2.31,.023),(.0,2.837,.044),(-1.32,3.416,.035)],True)
    measured_path(s,'port_locker',[(.0,1.38,.019),(.0,4.317,.018),(2.533,5.879,.018)],True)
    s.scene.stats['mail_lockers']=43

def motorcourt(s):
    landmark(s,'北湾加油站',-3.701,-5.836,.059)
    sound(s,'Rubber',-3.9,-4.48,1.214,26.,.241,4.,(6,23),gap=(21.,67.),pitch=.936)
    g=Mesh();b=Mesh()
    for i,x in enumerate((-7.42,.0,7.42)):
        named(s.sub(x,-.334,3.747),'0%d'%(i+1),.86,.91,'#8e2416',kind=1)
        box(g,68,BRUSH,x,-.204,3.75,.91,.207,.958)
        for a in (-1,1):
            q=2.268*a
            named(s.sub(x,q+.523*a,1.886,pi if a>0 else 0.),'92   /   95' if i else '0#',.724,.153,'#134135',kind=3)
            for side in (-1,1):
                tube(b,69,AMBERPIPE,(x+.511*side,q-.308,1.257),(x+.511*side,q+.308,1.257),.013,6)
    x=-14.765;y=-7.832
    box(g,0,SLATE,x,y,.228,2.359,.777,.473)
    box(g,69,POST,x,y,2.452,2.129,.444,4.126)
    for name,z,bg in (('北 湾',4.041,'#952d1e'),('92    7.28',3.241,'#23332d'),
                      ('95    7.81',2.569,'#23332d'),('0#    6.77',1.924,'#23332d'),('24 h  服务',1.175,'#962a1e')):
        named(s.sub(x,y-.24,z),name,2.029,.661 if z>4. else .583,bg,kind=11)
    s.put(g,10,True);s.put(b,1)
    measured_path(s,'port_fuel',[(-3.701,-10.427,.055),(-3.701,-5.836,.056),(-3.701,-.347,.056)],True)
    footprint(s,-3.701,-4.681,3.216,12.63,1,0,1)

def wharves(s,east):
    d=1 if east else -1
    name='东北' if east else '西南'
    landmark(s,name+'港鱼市场',82.*d,3.217,.113)
    landmark(s,name+'渔港',d*58.983,-9.672,.047)
    landmark(s,name+'货运码头',-d*62.281,6.729,.077)
    # Side-mounted name on the lintel of the harbour inspection gate.
    g=Mesh();b=Mesh()
    for u in (1.627,8.807):
        box(g,0,SLATE,-65.717*d,u,.557,.571,.587,1.034)
        box(g,68,HARBOR,-65.717*d,u,3.513,.283,.349,5.911)
        for k in range(6):
            box(b,69,WARNING if k%2 else NIGHT,-65.717*d,u,1.12+.197*k,.291,.366,.191)
    box(g,68,HARBOR,-65.717*d,5.206,6.003,.418,7.721,1.328)
    box(b,68,BRUSH,-65.717*d,5.203,6.746,.636,7.788,.179)
    for k in range(3):
        box(b,67,IVORY,-65.717*d,3.254+1.949*k,5.321,.283,.873,.069)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(-65.488*d,5.211,6.008,pi*.5*d),name+'港   货运码头',7.301,1.207,'#15474f',second='CARGO TERMINAL  /  5.0 m',kind=11)
    sound(s,'Derrick',-67.721*d,4.,2.73,34.,.327,5.,(6,22),gap=(16.,52.))
    spot(s,-63.156*d,3.257,140. if east else 40.,mesh=9,z=.077,hours=(6,21))

def guide(p):
    postal(p.sites[5][1].sub(-14.785,51.521,.142))
    motorcourt(p.sites[2][1].sub(102.314,-69.328,.0,pi))
    for i in (4,5):wharves(p.sites[i][1],i==5)
    site=Local(p,(1880.,551.,25.299513),pi/2-.39).sub(-31.42,1.966)
    landmark(site,'中心医院直升机停机坪入口',.0,-1.124,.036)
    named(site.sub(2.247,-.416,2.147),'急救停机坪  ↑',1.981,.492,'#206656',second='H  /  ROOFTOP',kind=1)
    top=site.sub(.0,.0,medical.H*4)
    named(top.sub(2.741,24.814,1.254,pi),'下楼   急诊',1.853,.612,'#1c5661',kind=1)
    g=Mesh();b=Mesh()
    for x in (2.137,3.337):
        box(g,68,BRUSH,x,24.72,.763,.059,.094,1.496)
    # Low profile lights and a continuous perimeter safety net.
    for i in range(48):
        a=i*pi/24.
        if 9<=i<=14:continue
        q=np.array([8.472*cos(a),9.487+8.472*sin(a),1.319])
        r=q+np.array([1.377*cos(a),1.377*sin(a),-.214])
        tube(g,68,BRUSH,q,r,.032,6)
        for j in range(1,6):
            t=a+pi/24.
            u=8.472+j*.274
            v=1.319-j*.0428
            tube(b,68,SLATE,(u*cos(a),9.487+u*sin(a),v),(u*cos(t),9.487+u*sin(t),v),.012,4)
        if i%3==0:tube(g,66,JADEPIPE,q,q+(.0,.0,.124),.076,8)
    top.put(g,11);top.put(b,1)
    sound(top,'Pass',.0,9.,2.14,19.,.29,pitch=1.17)
