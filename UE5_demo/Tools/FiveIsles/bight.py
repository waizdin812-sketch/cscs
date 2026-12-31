"""The western barrier isles and the volcanic arc on the east. Each
workshop follows a different process, from sun-drying to lighting a float.
Real shoreline walks originate on the public axis (see shoreside.py).
"""
from coral import *
from longshore import freight
from polders import watchface,reedbank

def croaker(v):
    a=Shape()
    c=(MIST,BEACH,AMBER,SKY,CORAL)[v%5]
    a.pole(-97,c,(-.181,.0,.0),(.014,.0,.0),.012,.067,n=10)
    a.pole(-97,c,(.014,.0,.0),(.127,.0,.0),.067,.028,n=10)
    for s in (-1.,1.):
        a.strut(-97,c,(-.164,.0,.0),(-.227,.064*s,.0),.041,.026)
        a.strut(-97,WHITE,(.062,.019*s,.0),(-.033,.061*s,.0),.047,.026)
    a.globe(-91,BLACK,(.094,.018,.039),.014,n=7,rows=4)
    return a

def fishframe(v):
    g=Shape()
    for s in (-1,1):
        g.block(86,CASK,.0,s*.72,.893,4.814,.082,.125)
        for x in (-2.18,.0,2.18):
            g.block(86,NUT,x,.726*s,.369,.098,.103,1.126)
    for x in np.linspace(-2.29,2.29,22):
        g.block(87,ASH,x,.0,.782,.157,1.573,.07)
    for i in range(15):g.block(-93,SOIL,.0,(i-7)*.097,.824,4.692,.015,.014)
    return g

def fishers(f):
    b=hall(f,48,'timber',22.484,18.516,1,'market','鸥沙 · 干鱼行',u=31.149,shop=True,inner=112,
        note='干鱼货行 海产 晒鱼 盐渍 晨市',hours=(4,17))
    p=b.front
    signal(p,b.code,'海鱼收购与分拣',-5.21,4.577,'trade',variant=2)
    p.model('steelyard',weights,6.631,3.71,k=13,dry=True)
    for sign in (-1,1):
        for i in range(3):
            x=sign*(3.784+2.79*i)
            rack(p,'fish',x,8.414,v=i)
            rack(p,'bread' if i==2 else 'fish',x,13.157,v=3+i)
            make(p,'crate',x,16.934,var=1)
            light(p,x,9.342,3.07,'tube')
        make(p,'supply',10.372*sign,4.236,pi*.5*sign,var=2)
    loop(b)
    p.shot('croaker',.0,4.58,.0,27,-9,hour=8.147)
    q=b.node.shift(39.216,14.611)
    path(q,.0,.0,44.751,37.642,c=BEACH,m=84)
    for i in range(5):
        x=(i-2)*8.744
        for j in range(6):
            y=-14.642+j*5.981
            v=(i+j)%3
            t=q.shift(x,y,.051,.022*(i-j))
            t.model('sun',lambda:fishframe(v),k=10)
            for m in range(8):
                for n in range(3):
                    skin=(m+n+i)%4
                    t.model(('dried',skin),lambda:croaker(skin),m*.551-1.934,n*.396-.43,.912,.07*n+(pi if j%2 else .0),13)
            if (i+2*j)%3==0:make(t,'basket',2.968,.0,var=v,k=10)
        q.checkpath('sundry'+str(i),[(x-3.47,-16.161,.05),(x-3.47,16.,.05)])
    q.shot('racks',-5.563,-14.666,.051,37,-15,hour=15.755)
    t=annex(b.node.shift(-.0,32.437),4811,'鸥沙腌鱼棚','rust',17.63,12.11,'works','盐渍 分拣').front
    walk(t.shift(z=-.097),8.378)
    for s in (-1,1):
        for j in range(4):
            for i in (0,1,2):t.model('cask',lambda:barrel(True),s*(3.39+i*1.784),2.129+j*2.081)
        make(t,'repair',s*5.38,10.777,var=4)

def wing(v):
    a=Shape();tint=(ORANGE,RED,BAY,AMBER,GRASS)[v%5]
    nose=np.array((0.,-2.533,.0))
    for s in (-1,1):
        def batten(j,t):
            k=j/8.
            span=5.793*k*s
            sweep=.0 if j==0 else k**1.62*.041
            lead=4.149*k-2.533
            tail=2.274-.392*k-sweep
            curve=sin(t*pi)*.646*(1.-k*.848)
            return np.array([span,lead*(1.-t)+tail*t,.42*k+curve-.191*t])
        a.strut(91,MIST,nose,batten(8,0.),.067)
        for j in range(8):
            for i in range(6):
                pts=[batten(j,i/6.),batten(j+1,i/6.),batten(j+1,(i+1)/6.),batten(j,(i+1)/6.)]
                c=CHALK if j in (2,3,6) and i>0 else tint
                a.face(96,c,pts);a.face(96,c,pts[::-1])
                a.strut(-91,MIST,pts[0],pts[3],.021)
        a.pole(91,BASE,(.0,-.071,-.046),(.896*s,-.034,-1.446),.035,n=8)
        a.strut(-91,BASE,(.896*s,-.034,-1.443),batten(6,0.),.011)
        a.strut(-91,BASE,(.896*s,-.034,-1.445),nose,.013)
        a.strut(-91,BASE,(.896*s,-.034,-1.445),batten(0,1.),.013)
    a.pole(91,GALV,(-.923,-.034,-1.447),(.923,-.034,-1.447),.042,n=9)
    a.strut(91,GALV,nose,batten(0,1.),.082)
    return a

def sailcloth(q,x,y,angle,v):
    q.model(('canopy',v),lambda:wing(v),x,y,1.718,angle,k=10)
    t=q.shift(x,y,theta=angle)
    g=Shape()
    for s in (-1,1):
        h=1.752
        g.block(91,BASE,3.484*s,.0,h*.5,.114,.114,h)
        g.block(97,CHALK,3.484*s,.0,h+.038,.844,.514,.119)
        g.block(81,GREY,3.484*s,.0,.137,.671,1.472,.251)
        g.strut(91,GALV,(s*3.484,-.677,.147),(s*3.484,.0,h*.626),.076)
    t.put(g)

def flight(f):
    b=hall(f,49,'lodge',26.844,21.593,2,'camp','风针 · 翼具工场',u=32.672,setback=22.813,
        note='滑翔营地 装备 高空飞行 海崖',inner=112)
    p=b.front
    helpdesk(b,'风针营地风况','weather',1)
    for s in (-1.,1.):
        x=s*7.339
        sailcloth(p,x,10.792,.0,2+int(s))
        make(p,'repair',x,15.914,var=2)
        for j in range(4):make(p,'locker',s*(4.616+1.934*j),19.976,var=j)
        light(p,x,14.861,3.063,'tube')
        route_map(p,12.819*s,5.275,3,13,s*pi*.5)
    loop(b)
    p.shot('rig',.0,7.278,.0,31,0,hour=15.1)
    r=b.floor(1)
    lecture(r,-7.291,.72,10.914,10.97,490)
    deskwork(r.shift(7.582,.771),10.324,9.131,43,'drawing')
    for s in (-1,1):
        for j in range(3):
            x=s*(4.302+j*3.732)
            make(r,'bunks',x,17.367,var=j+1)
            make(r,'locker',x,20.72,var=j)
        light(r,s*8.764,16.377,3.055,'tube')
    r.checkpath('debrief',[(.0,12.84,0.),(-7.29,12.84,0.),(-7.29,11.532,.0)])
    loop(b,1)
    q=b.node.shift(39.153,23.456)
    path(q,0.,.0,44.186,52.883,c=MEADOW,m=84)
    for j in range(2):
        for i in range(3):sailcloth(q,(i-1)*13.931,-18.735+9.982*j,-.074,i+2*j)
    mast(q,-18.842,17.493,12.342,2,3142)
    for i in range(9):
        q.put(plank(-96,CHALK,.318,1.582,.01),.0,i*2.568,.06)
    for s in (-1,1):q.put(plank(-96,CHALK,.188,23.342,.01),7.189*s,11.,.065)
    q.checkpath('launch',[(.0,-4.226,.057),(.0,24.,.057)])
    station(q,b.code,'查看放飞信号',-16.723,17.913,178.,'weather',1)
    q.shot('wings49',18.687,-2.332,2.161,-132,-6,hour=14.344)

def coral_head(c):
    a=Shape()
    for j in range(7):
        t=j*2.401;h=.448+.254*sin(t*1.63)
        x=.27*cos(t);y=.263*sin(t)
        mid=np.array([x,y,h*.59])
        a.pole(-113,c,(x*.411,y*.411,-.04),mid,.077,.041,8)
        for i in range(4):
            v=t+i*1.413
            end=mid+[.149*cos(v),.138*sin(v),.167+.086*sin(i*3.12+j)]
            a.pole(-113,c,mid,end,.038,.025,n=7)
            a.globe(-113,tone(c,1.16),end,.026,n=6,rows=3)
    return a

def lagoon(f):
    b=hall(f,50,'stilt',25.841,17.626,2,'wildlife','内海 · 珊瑚观测',u=45.489,elevation=1.073,
        label='环螺珊瑚观测所',note='环礁 海草 珊瑚 幼苗 水样 栈桥')
    p=b.front
    helpdesk(b,'领取环礁调查表','survey',1)
    for s in (-1,1):
        for j in range(3):
            x=s*(3.721+3.392*j)
            q=p.shift(x,8.731)
            g=Shape()
            g.block(81,BASE,0.,.0,.351,2.642,1.571,.702)
            for side in (-1,1):
                g.block(111,POOL,1.266*side,.0,1.359,.037,1.462,1.317)
                g.block(111,SKY,.0,.721*side,1.359,2.528,.041,1.317)
                for k in (-1.,1.):g.block(91,GALV,k*1.261,.724*side,1.359,.062,.062,1.317)
            g.block(-108,SKY,0.,0.,1.89,2.503,1.452,.038)
            g.block(-123,ICE,0.,0.,2.138,2.561,1.516,.069)
            g.block(91,INK,0.,0.,2.207,2.681,1.591,.121)
            q.model('tank',lambda:g,k=10,dry=True)
            for i in (-1,0,1):
                v=(i+2*j)%4
                q.model(('coral',v),lambda:coral_head((CORAL,COPPER,ORANGE,PINK)[v]),i*.74,.031,.791,2.618*j,k=13)
                q.model(('tang',v),lambda:croaker(v),i*.61,.04*i,1.643,.67+j*1.628,k=13)
            light(p,x,7.921,3.058,'tube')
            make(p,'store',x,14.539,var=3)
    loop(b)
    p.shot('coral',4.853,7.357,-.31,48,-5,hour=11.67)
    r=b.floor(1)
    for side in (-1.,1.):
        deskwork(r.shift(7.152*side,.475),9.87,8.114,33,'drawing')
        supplies(r,11.819*side,10.315,3,4,pi*.5*side,('repair','shelf','case'))
        make(r,'wash',6.681*side,16.843,var=4)
    loop(b,1)
    q=b.node.shift(33.89,16.452)
    for j in range(4):
        pond(q.shift(x=7.889*(j-1.5)),5.922,29.136)
        for i in range(8):
            v=(j+i)%4
            q.model(('coral',v),lambda:coral_head((CORAL,COPPER,ORANGE,PINK)[v]),7.889*(j-1.5)+1.141*cos(i),
                    i*3.328-11.763,.126,k=13)
    q.checkpath('nursery',[(0.,-16.,0.),(0.,15.,.0)])
    q.shot('kelp',.0,-11.,.0,58,-16,hour=10.44)

def drum_set():
    g=Shape()
    g.pole(91,BASE,(-1.137,0.,0.),(1.137,.0,.0),.166,n=16)
    g.pole(93,FIBRE,(-.813,.0,.0),(.813,.0,.0),.634,n=24)
    for j in range(23):
        x=-.775+j*.069
        g.pole(-93,ASH,(x,.0,.0),(x+.032,.0,.0),.641,n=19)
    for s in (-1.,1.):
        g.pole(87,CASK,(.794*s,.0,.0),(.878*s,.0,.0),.812,n=19)
        for i in range(8):
            u=pi*.25*i
            g.strut(-91,BASE,(.892*s,.0,.0),(.892*s,.796*cos(u),.796*sin(u)),.054,.061)
    return g

def rigging(q,x,y,v):
    g=Shape()
    g.block(91,BASE,0.,0.,.094,2.896,1.992,.172)
    for s in (-1,1):
        g.block(91,RED,s*1.017,.0,.537,.171,.323,1.073)
        g.pole(91,GALV,(s*.92,.0,1.187),(s*1.167,.0,1.187),.244,n=12)
    g.block(91,INK,-1.253,.0,1.193,.297,.649,.434)
    q.model('drum',lambda:g,x,y,k=10)
    motion(q,3141,drum_set,x,y,1.187,(-1.)**v*(12.+v*1.411),0,96.)

def cable(f):
    b=hall(f,51,'timber',28.111,29.641,1,'works','绳港 · 椰纤维',u=38.212,
        note='缆绳 纺织 制绳 工坊 渔网')
    p=b.front
    helpdesk(b,'绳索加工与寄售','trade')
    for s in (-1.,1.):
        for i in range(3):
            x=s*(4.162+i*3.934)
            rigging(p,x,8.855,i+1)
            rigging(p,x,23.841,i+2)
            g=Shape()
            for j in range(3):
                g.pole(-93,tone(FIBRE,.848+.116*j),(x+j*.115,.0,1.549),(x+.231-j*.115,14.,1.568),.021,n=6)
            p.put(g,y=9.268,k=13,dry=True)
            light(p,x,12.193,3.091,'tube')
            light(p,x,20.442,3.091,'tube')
            rope(p,x,26.426,i%2,1.37)
        safety(p,13.476*s,5.377,pi*.5*s)
    p.checkpath('spool',[(0.,3.71,0.),(.0,27.94,.0),(8.151,27.94,.0)])
    p.shot('cordage',.0,13.411,.0,62,-5,hour=17.65)
    loop(b)
    q=b.node.shift(38.18,12.114)
    r=annex(q,5111,'打结技艺馆','stilt',18.42,16.852,'museum','索结 浮具 救生').front
    walk(q,14.124)
    for s in (-1.,1.):
        for i in range(3):
            x=s*(2.911+i*2.443)
            make(r,'dine',x,5.317,var=1)
            rope(r,x,5.389,i%2,.847,.77)
            r.model('lifering',life_ring,x,.212,1.64,pi,10)
            make(r,'case',x,14.216,var=1)
        rack(r,'books',s*7.815,10.6,s*pi*.5,v=2)
    r.checkpath('rigging',[(.0,1.36,.0),(.0,11.168,.0)])
    r.shot('knots',.0,3.276,.0,41,-14,hour=13.777)
def crane_port(f):
    b=hall(f,52,'station',23.536,19.852,4,'terminal','岬门 · 深水港调度',u=31.721,roof=True,inner=81,
        hours=(0,24),note='岬门 货运 岸桥 集装箱 转运 船舶')
    p=b.front
    signal(p,b.code,'申请码头调运',5.826,5.234,'freight',variant=2)
    for s in (-1,1):
        for j in range(3):
            x=s*(3.414+j*3.011)
            make(p,'locker',x,10.2,var=j)
            make(p,'supply',x,18.983,var=j+1)
            light(p,x,12.143,3.034,'tube')
        make(p,'bench',-6.,2.162,pi,var=3) if s<0 else safety(p,9.825,.284,pi)
    loop(b)
    r=b.floor(1)
    divide(r,-11.613,9.84,11.613,9.84,[(11.613,2.253)],CHALK,RED,glass=True)
    for s in (-1,1):
        for j in range(2):
            x=s*(4.145+4.612*j)
            writing(r,x,3.924,j)
            make(r,'archive',x,8.722,var=1)
            make(r,'shelf',x,11.989,pi,var=j)
            make(r,'drawing',x,15.63,var=j)
        route_map(r,6.*s,.338,s+2,13,pi)
    loop(b,1)
    r=b.floor(2)
    for s in (-1,1):
        x=6.434*s
        if s<0:lounge(r.shift(x,.643),8.47,9.419,6,'screen')
        else:
            dining(r,x,4.243,seat='bent',var=5)
            pieces(r,[('.range',5.424,9.379),('.sink',6.829,9.379),('.ice',8.476,9.379)])
        for j in range(3):
            make(r,'bunks',x-2.418+j*2.471,15.713,var=j)
        light(r,x,12.433,3.085,'lamp')
    loop(b,2)
    r=b.floor(3)
    for s in (-1,1):
        x=s*6.691
        for j in range(3):
            make(r,'desk',x+(j-1)*2.192,2.111,pi,var=j)
            make(r,'chair',x+(j-1)*2.192,3.298,pi,var=4)
        route_map(r,x,19.527,2,13)
        writing(r,x,9.557,1)
    station(r,b.code,'查验离港单',.0,4.574,0.,'report',1)
    loop(b,3)
    mast(b.floor(4),6.71,6.414,9.314,2,3143)
    q=b.node.shift(40.674,18.644)
    path(q,.0,.0,45.424,54.131,c=BASE,m=106)
    for j in range(4):
        for i in range(5):
            if not i and j<2:continue
            x=(j-1.5)*9.717
            y=(i-2)*10.473
            v=(i*2+j*5)%6
            q.model(('crate52',v),lambda:freight(v),x,y,.051,pi*.5,10,size=(.723,1.,1.))
            if v%2==0:q.model(('crate52',(v+3)%6),lambda:freight((v+3)%6),x,y,2.683,pi*.5,10,size=(.723,1.,1.))
        q.checkpath('boxyard',[(x+3.831,-23.,.062),(x+3.831,24.,.062)])
        q.put(plank(-120,CHALK,.067,48.623,.018),x+1.975,.0,.056)
    crane(q,-14.578,-20.258,21.,2)
    q.shot('transit',-19.337,-25.63,2.511,51,8,hour=10.16)

def nest(v):
    a=Shape()
    for j in range(29):
        t=2.4*j+.14*v;r=.173+.022*sin(j)
        x=r*cos(t);y=r*sin(t);h=.074+.052*sin(2.37*j)
        a.strut(86,REED,(x-.156*sin(t),y+.176*cos(t),h),(x+.148*sin(t),y-.142*cos(t),h+.034),.017,.021)
    for i in range(v%4):
        a.globe(89,CHALK,(.071*cos(2.4*i),.079*sin(2.4*i),.087),.052,n=8,high=1.26,rows=5)
    return a

def seabirds(f):
    # The ridge is slender away from the knuckle: put the lab here and
    # leave both long arms to footpaths. The hide faces the eastern ocean.
    b=hall(f,53,'shell',15.239,14.633,2,'wildlife','鲸脊 · 海鸟站',u=28.543,elevation=.951,inner=112,
        note='护鸟 观鸟 追踪标记 拍照 崖边步道')
    p=b.front
    signal(p,b.code,'记录海鸟种群',-3.688,4.122,'survey',variant=1)
    rack(p,'optic',5.827,3.197,pi*.5,3)
    p.model('mount',lambda:egret(False),.0,6.415,1.497,dry=True)
    p.put(plank(-91,BLACK,.009,.009,1.101),.0,6.415,2.593,k=13,dry=True)
    for s in (-1,1):
        x=s*4.623
        make(p,'repair',x,9.72,var=3+s)
        make(p,'locker',x,13.647,var=s+2)
        p.model(('nest',s),lambda:nest(s+2),x,9.712,1.036,k=13,dry=True)
    loop(b)
    r=b.floor(1)
    for s in (-1,1):
        x=s*4.812
        writing(r,x,3.343,s+2)
        route_map(r,x,14.32,s+3,13)
        make(r,'bunks',x,9.982,var=1+s)
    loop(b,1)
    q=b.node.shift(24.651,1.917)
    aviary=annex(q,5311,'鲸脊海鸟救护所','pier',20.245,18.461,'clinic','栖木 兽医').front
    walk(q,13.2)
    signal(aviary,5311,'受伤海鸟接收',6.16,4.312,'rescue')
    safety(aviary,-3.928,.327,pi)
    for sign in (-1,1):
        x=6.198*sign
        make(aviary,'wash',x,8.362,var=1)
        divide(aviary,1.618*sign,10.751,9.961*sign,10.751,[(4.58,1.83)],FELT,BRASS,glass=True,leaf=sign)
        make(aviary,'repair',x,15.439,var=3)
        aviary.model('bird',egret,x,15.439,1.046)
        aviary.model('nest',lambda:nest(3),x+.537,15.439,1.056)
        aviary.checkpath('veterinary',[(0.,9.618,0.),(x,9.618,0.),(x,13.46,0.)])
    aviary.shot('birdcare',5.69,13.126,.0,76,-14,hour=14.872)
    # Small windbreak with shade slots and no enclosure across the path.
    q=b.node.shift(19.261,36.177)
    path(q,.0,.0,18.536,9.929,c=ASH,m=87)
    for s in (-1,1):
        for i in range(3):
            x=s*(2.33+2.583*i)
            telephoto(q,x,.0,.21*s)
            q.put(plank(86,NUT,.159,.184,3.136),x-1.072,-1.512,1.241)
            q.put(plank(86,NUT,.159,.184,3.136),x+1.072,2.841,1.241)
        make(q,'bench',5.767*s,2.476,k=10,var=1)
    q.put(plank(88,CEDAR,18.821,6.312,.191),.0,.632,2.917)
    q.shot('hide',.0,3.449,.054,-41,-6,hour=15.664)

def volcanic(f):
    b=hall(f,54,'slate',28.338,24.512,2,'spa','火山浴场 · 露天汤',u=34.569,
        inner=85,note='地热 汤池 温泉山庄 桑拿 更衣')
    p=b.front
    helpdesk(b,'领取温泉浴巾','bath',1)
    for s in (-1,1):
        divide(p,2.346*s,7.847,s*14.,7.847,[(3.831,1.669)],GREY,NUT,mat=103,leaf=s)
        x=s*8.217
        for i in range(2):
            for j in range(5):
                make(p,'locker',s*(3.714+i*9.146),10.281+j*2.241,s*(i*2-1)*pi*.5,var=(j+i)%4)
            make(p,'bench',x,12.117+i*4.476,s*pi*.5,var=i)
        for j in range(4):detail(p,'shower',x+(j-1.5)*1.782,23.194)
        safety(p,3.475*s,20.836,pi)
        p.checkpath('thermae',[(.0,6.287,0.),(s*6.15,6.287,0.),(s*6.15,21.46,0.)])
    loop(b)
    r=b.floor(1)
    for s in (-1.,1.):
        x=7.795*s
        pool(r.shift(x,6.395),7.371,7.52,True)
        for dx in (-1.864,.0,1.864):r.model('relax',lambda:sunbed(2),x+dx,15.246,0.,pi,k=10)
        make(r,'palm',s*12.76,21.126,k=10,var=2)
        make(r,'bench',x,20.776,var=2)
    loop(b,1)
    t=b.node.shift(42.432,15.629)
    path(t,.0,.0,47.321,45.87,c=GREY,m=103)
    for s in (-1,1):
        for j in range(2):
            x=11.493*s;y=j*20.526-10.377
            pool(t.shift(x,y,.059),13.635,12.993,True)
            for i in range(4):
                w=x+(i-1.5)*3.677
                g=Shape()
                g.lathe(103,BASE,(.0,.0,-.013),[(1.14,0.),(1.041,.61),(.564,1.32),(.28,1.496)],8)
                g.lathe(103,SOIL,(.743,.432,-.025),[(.687,.0),(.911,.37),(.56,.694),(.12,.739)],9)
                t.model('lava',lambda:g,w,y-7.835,.042,i*2.077,k=10)
            t.put(plank(87,ASH,15.677,1.969,.088),x,y+9.01,.051)
        make(t,'bench',2.571*s,-13.442,pi*.5*s,k=10)
        make(t,'palm',2.875*s,-16.082,k=10,var=3)
    t.checkpath('lava',[(.0,-22.4,.047),(.0,21.2,.047)])
    t.shot('hot',.0,17.044,.2,-52,-4,hour=17.19)
    station(t,b.code,'地热温泉水温',2.241,9.79,-17.,'weather',1)
    q=b.node.shift(3.,43.48)
    r=annex(q,5411,'硫磺泉泵房','rust',19.677,12.619,'utility','供热 循环水').front
    for s in (-1,1):
        for i in range(3):
            x=s*(2.977+i*2.413)
            g=Shape()
            g.drum(91,BAY,.0,.0,.0,.713,2.166,16)
            for z in (.611,1.841):g.drum(91,GALV,.0,.0,z,.743,.153,20)
            g.pole(91,RED,(.0,.0,2.162),(.0,.0,2.624),.116,n=10)
            g.pole(91,GALV,(.0,.0,2.524),(.0,5.211,2.524),.112,n=9)
            r.model('geothermal',lambda:g,x,5.39,k=10)
        make(r,'repair',4.11*s,9.226,var=1)
    r.checkpath('pump',[(.0,1.417,0.),(.0,11.17,0.)])

def paperball(v):
    a=Shape()
    c=(CORAL,SKY,AMBER,MINT,PINK)[v%5]
    a.lathe(123,tone(c,1.316),(0.,0.,-.366),[(.132,.0),(.26,.084),(.318,.249),(.318,.454),(.266,.626),(.131,.732)],16)
    for i in range(8):
        t=i*pi*.25
        a.strut(-93,REED,(.144*cos(t),.144*sin(t),-.361),(.33*cos(t),.33*sin(t),-.132),.019)
        a.strut(-93,REED,(.33*cos(t),.33*sin(t),-.132),(.33*cos(t),.33*sin(t),.12),.019)
        a.strut(-93,REED,(.33*cos(t),.33*sin(t),.12),(.144*cos(t),.144*sin(t),.366),.019)
    for z in (-.43,.364):a.drum(87,NUT,.0,.0,z,.136,.067,10)
    a.drum(-96,RED,.0,.0,-.651,.019,.247,6)
    return a

def festoon(q,x,y,width,level,style=0):
    a=Shape()
    for s in (-1,1):a.drum(87,CASK,x+width*.5*s,y,-.229,.089,level+.462,8)
    def xy(t):return (x+width*t,y,level+2.814*t*t-.714)
    for i in range(13):
        t=(i-6.5)/13
        a.strut(91,BLACK,xy(t),xy(t+1/13),.021)
        u,v,z=xy(t+.5/13)
        a.strut(91,BLACK,(u,v,z-.028),(u,v,z+.037),.012)
        tint=(i+style)%5
        q.model(('paper',tint),lambda:paperball(tint),u,v,z-.451,.181*i,k=10,hard=False)
    q.put(a)

def lights(f):
    b=hall(f,55,'tropic',27.47,21.903,1,'market','流灯 · 灯船坊',u=39.63,shop=True,
        note='灯匠 手工灯饰 小吃 夜市',hours=(14,24))
    p=b.front
    helpdesk(b,'灯船预订','trade')
    for s in (-1,1):
        for i in range(3):
            x=(4.34+i*3.525)*s
            for j in range(3):
                y=9.544+4.327*j
                make(p,'drawing' if j==2 else 'dine',x,y,var=i)
                for k in range(2):
                    tint=(i+j+k)%5
                    p.model(('paper',tint),lambda:paperball(tint),x-.412+k*.842,y,1.196,k=13,dry=True,hard=False)
                p.model(('paper',tint),lambda:paperball(tint),x,y,2.686,k=13,dry=True,hard=False)
        safety(p,s*12.67,4.631,s*pi*.5)
    loop(b)
    p.shot('colour',.0,6.347,.0,41,-5,hour=18.544)
    q=b.node.shift(43.879,19.71)
    path(q,.0,.0,42.418,49.726,c=ASH,m=88)
    for s in (-1,1):
        for j in range(7):
            x=15.467*s;y=-18.339+j*6.281
            trading(q,x,y,j+2*s,-pi*.5*s)
            for h in range(2):dining(q,s*(5.943+h*4.381),y,seat='bent',var=j%4,people=2)
            if j==4:station(q,5510,'灯船街烤海鲜',x-2.248*s,y,0. if s>0 else 180.,'food',2+s,(x+1.616*s,y))
    for j in range(6):festoon(q,.0,-22.+j*8.653,25.367,4.715,j)
    q.checkpath('fiesta',[(.0,-23.,.053),(.0,24.,.053)])
    q.shot('lanterns',.0,-16.498,.073,68,3,hour=18.73)

def main(f):
    fishers(f);flight(f);lagoon(f);cable(f)
    f.pack('Ring')
    crane_port(f);seabirds(f);volcanic(f);lights(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Bight'))
