"""Longtide from the arts shore to the freight piers."""
from metros import *
from summits import locomotive,dinghy

EMERALD=srgb('315755')
RUBY=srgb('762a38')
TAUPE=srgb('c89c79')
RUST=srgb('874b36')
CABLE=srgb('20282c')

def seat():
    a=Shape()
    a.block(91,CABLE,0.,.0,.217,.283,.311,.421)
    for s in (-1,1):
        a.block(87,NUT,.359*s,.057,.521,.062,.631,.372)
        a.block(97,VARNISH,.357*s,.054,.732,.073,.623,.042)
    a.block(97,RUBY,0,.0,.494,.688,.566,.168)
    a.block(97,RUBY,0,.297,.873,.682,.167,.94)
    a.pole(-97,RUBY,(-.343,.301,1.329),(.343,.301,1.329),.091,n=8)
    a.block(-90,BRASS,.0,.383,1.197,.166,.026,.063)
    return a

def drape():
    a=Shape()
    for j in range(24):
        x=(j-11.5)*.228
        a.strut(97,tone(RUBY,.725+.366*sin(j*1.518)),(x,-.417,.06),(x*.967,.0,8.751),.271,.304)
        a.drum(97,tone(RUBY,.825+.277*cos(j*1.518)),x,-.436,.178,.139,8.54,8)
        a.drum(-90,BRASS,x,-.436,.576,.145,.088,8)
    return a

def opera(f):
    b=hall(f,35,'hall',36.81,40.934,3,'stage','歌剧 · 演出',u=43.281,setback=23.443,
        inner=112,lightwell=(0,16.167,24.421,24.61),hours=(10,24),note='歌剧院 舞台 票房 后台 排练厅 剧院')
    p=b.front
    crown(b,2,VARNISH)
    signal(p,b.code,'演出票房',-12.173,3.52,'ticket',variant=2)
    divide(p,-17.832,6.612,17.832,6.612,[(4.752,2.581),(30.91,2.58)],
        RUBY,BRASS,glass=False,mat=87)
    # Removable seats are individual meshes. The raked floor returns to a
    # flat lateral corridor on both sides, with a common run to the exits.
    for j in range(11):
        y=7.61+1.468*j;h=(11-j)*.136
        for s in (-1.,1.):
            p.put(plank(87,TAUPE,10.031,1.471,h),5.989*s,y,h*.5,k=10)
        for s in (-1.,1.):
            for k in range(11):p.model('opera chair',seat,s*(1.729+.837*k),y,h,pi,13,dry=True)
    # The centre staircase reaches the highest row from two public aisles
    # at stage level. Avoid a step straight out of the entrance.
    from flights import ramp
    p.put(plank(87,TAUPE,22.02,.342,1.5),0,6.757,.75)
    centre=Shape()
    ramp(centre,87,VARNISH,1.987,6.916,1.56,23.516,.0,.284)
    p.put(centre)
    for side in (-1.,1.):
        x=12.261*side
        for j in range(12):
            y=7.491+j*1.468
            p.put(plank(-123,AMBER,.177,.62,.031),x,y,.018)
        p.checkpath('stage'+str(side),[(13.081*side,5.093,0),(13.081*side,9.091,0),(13.081*side,21.462,0)])
    p.checkpath('tiers.35',[(0,7.61,1.496),(0,22.28,.136),(0,23.42,0)])
    t=p.shift(y=26.842)
    a=Shape()
    a.block(87,NUT,.0,-.149,.391,22.241,5.11,.782)
    a.block(97,DARK,.0,1.68,4.634,22.458,.328,7.816)
    a.block(96,SKY,.0,1.393,4.323,12.214,.094,5.871)
    a.pole(-123,AMBER,(2.275,1.312,5.222),(2.275,1.412,5.222),1.237,n=24)
    for k in range(8):
        a.strut(-96,SEAL,(k*1.712-6.,1.236,1.469),(k*1.712-5.217,1.236,3.218+.791*sin(k)),1.517,.051,(0,1,0))
    for i in range(8):
        y=.56*i-2.936
        a.pole(91,GALV,(-11.938,y,9.14),(11.938,y,9.14),.052,n=8)
        if i%2==0:
            for j in range(6):a.pole(-91,BLACK,((j-2.5)*3.154,y,9.13),((j-2.5)*3.154,y+.271,8.361),.219,.341,n=10)
    t.put(a)
    for side in (-1,1):
        t.model('stage velvet',drape,side*8.573,-2.197,.711,k=10,dry=True)
        for j in range(5):
            u=(j+1)*.156
            t.put(plank(-86,NUT,.522,1.83,u),side*(13.46-j*.521),-.127,u*.5)
        wing=Shape()
        ramp(wing,86,NUT,1.842,-13.886,.0,-11.115,.782,.282)
        t.put(wing,0.,-.127,0.,side*pi*.5)
        t.checkpath('wings'+str(side),[(side*13.461,-.314,.156),(side*11.364,-.314,.78),(side*8.79,-.314,.78)])
    for n in (1,2):
        q=b.floor(n)
        for side in (-1,1):
            for j in range(5):
                for k in range(3):q.model('opera chair',seat,side*13.716,7.662+4.21*j+k*.869,0.,-side*pi*.5,13,dry=True)
                q.put(plank(87,VARNISH,5.92,.171,1.117),side*15.263,6.919+4.21*j,.558)
            for j in range(4):light(q,side*15.369,9.+j*5.36,3.04,'pendant')
            q.checkpath('box'+str(n)+'_'+str(side),[(side*16.375,28.551,0),(side*16.375,31.2,0)])
        q.shot('wings'+str(n),12.981,18.762,0.,158,-16,hour=18.2)
        lounge(q.shift(-9.,30.484),11.,9.273,n,'bookcase')
        if n==1:
            q.put(upright(1),7.301,35.377,k=13)
            make(q,'stool',7.31,33.927,var=1)
        else:
            writing(q,11.,33.667,n)
            make(q,'bookcase',16.42,33.711,pi*.5,var=1)
    p.shot('concert',0.,9.216,1.412,91.,8.,hour=18.42)
    t.shot('orchestra',-2.16,-1.481,.792,-78.,6,hour=17.26)
    loop_p=b.node.shift(40.233,2.87)
    r=annex(loop_p,3511,'灯街排练场','loft',18.421,19.71,'studio','歌剧 乐器 排练 录音',2,False,inner=112)
    walk(loop_p,16.379)
    v=r.front
    for s in (-1,1):
        v.put(upright(3),s*6.,18.932,k=13)
        make(v,'stool',s*6.,17.753,0.,var=1)
        for j in range(3):make(v,'chair',s*4.614,7.+2.941*j,-s*pi*.5,var=j)
        light(v,s*5.281,8.735,3.061,'pendant')
    for s in (-1,1):
        divide(v,s*2.451,10.559,s*9.,10.559,[(3.734,1.731)],ICE,DARK,glass=True,leaf=s)
    for s in (-1.,1.):
        r1=r.floor(1)
        divide(r1,2.34*s,.238,2.34*s,19.522,[(3.57,1.736),(8.17+.71*s,1.791)],GREY,ALLEY,glass=True,leaf=int(s))
        writing(r1,5.673*s,4.67,3)
        r1.put(plank(114,SLATE,.482,9.51,2.271),8.692*s,10.,1.136,k=13)
        lounge(r1.shift(6.273*s,12.137),5.788,7.113,16+int(s))
    loop(r);loop(r,1)

def exhibition(f):
    b=hall(f,36,'reef',41.26,34.72,3,'expo','会展 · 帆港',u=51.53,setback=22.613,
        inner=85,lightwell=(0.,11.7,21.833,12.56),note='会展中心 模型 展馆 观众服务',shop=True)
    crown(b,2,TEAL)
    p=b.front
    helpdesk(b,'帆港会展中心票务','ticket')
    for s in (-1.,1.):
        t=p.shift(s*6.611,11.731)
        a=Shape()
        a.drum(85,DARK,0.,0.,.0,3.211,.323,22)
        a.drum(91,BRASS,0.,0.,.323,3.166,.153,22)
        a.drum(85,MIST,0.,0.,.476,3.131,.131,22)
        a.extend(dinghy(TEAL if s>0 else RED),(.0,.0,.642),s*.411)
        a.drum(86,ASH,0.,.0,.81,.077,5.999,10)
        for sign in (-1.,1.):
            a.face(-96,WHITE if s>0 else AMBER,[(sign*.049,.0,1.516),(sign*2.53,.0,1.334),(sign*.052,0,6.473)])
            a.face(-96,WHITE if s>0 else AMBER,[(sign*.052,0,6.473),(sign*2.53,.0,1.334),(sign*.049,.0,1.516)])
        t.put(a)
        for k in range(5):
            y=7.557+4.681*k
            x=s*15.432
            p.put(plank(91,TEAL,5.82,.271,2.613),x,y+1.124,1.321,k=13)
            p.model(('stand',k),lambda:panel(91,SEAL,4.721,1.537,k),x,y+.932,1.551,k=13)
            make(p,'bench',x,y-.703,var=k)
            light(p,x,y,3.081,'tube')
        benches(p,s*7.863,21.062,7,2,2)
    loop(b)
    p.shot('boats',-.742,16.742,0.,-42,15,hour=9.76)
    for j in (1,2):
        t=b.floor(j)
        for sign in (-1.,1.):
            x=sign*15.791
            if j==1:
                for i in range(3):dealing(t,x,5.496+6.79*i,0.,i+3)
            else:
                lecture(t,x,.0,8.469,16.992,360+j+int(sign))
            for n in range(2):
                y=22.09+n*7.163
                dining(t,sign*12.996,y,seat='club',var=n,people=6)
                dining(t,sign*6.496,y,seat='bent',var=n,people=6)
        t.checkpath('exhibit'+str(j),[(0.,26.668,0.),(0.,20.391,0.),(11.59,20.391,0.)])
        t.shot('regatta'+str(j),-11.818,15.54,.0,-8,-13,hour=10.881)
    route_map(b.node,-14.114,-7.,3)
    q=b.node.shift(43.778)
    c=annex(q,3611,'帆港货样寄存处','harbor',15.41,12.67,'depot','会展 临时仓 储物箱')
    walk(q,14.711)
    for j in range(4):
        make(c.front,'locker',-5.183,2.04+2.843*j,-pi*.5,var=j)
        make(c.front,'crate',5.183,2.125+2.81*j,var=j)
    station(c.front,c.code,'展品交接',-2.928,4.926,180.,'parcel')
    loop(c)
    f.pack('Stage')

def loom(v):
    a=Shape()
    for i in (-1.,1.):
        x=i*1.532
        for j in (-1.,1.):
            a.strut(91,TEAL,(x,.893*j,0.),(x,.619*j,1.472),.135,.117)
            a.block(91,SLATE,x,.813*j,.084,.342,.398,.124)
        a.block(91,TEAL,x,.0,1.352,.132,1.671,.164)
    for j in range(4):
        y=(j-1.5)*.396
        a.pole(91,GALV,(-1.681,y,1.479),(1.673,y,1.479),.132,n=12)
        for i in range(12):
            x=i*.236-1.317
            a.pole(97,(MIST,TEAL,RED,NUT)[(i+v+j)%4],(x-.09,y,1.479),(x+.087,y,1.479),.199,n=10)
    for i in range(29):
        x=(i-14)*.084
        a.strut(-97,WHITE,(x,.626,1.666),(x,.974,.437),.008,.013)
    a.block(97,(RED,TEAL)[v%2],0,.838,.911,2.674,.017,1.07)
    return a

def gallery(f):
    b=hall(f,37,'loft',29.91,24.915,2,'gallery','厂史 · 画廊',setback=19.74,
        note='老厂房 青砖 旧纺织厂 展览 工作室 历史 织机')
    p=b.front
    helpdesk(b,'旧厂房参观','weave',1)
    for side in (-1,1):
        for j in range(3):
            x=side*8.929;y=9.41+j*5.228
            p.model(('loom',j),lambda:loom(j),x,y,k=13,dry=True)
            light(p,x,y,3.055,'tube')
            p.model(('textile map',j),lambda:panel(91,ALLEY,2.414,1.591,j),x+side*5.609,y,1.508,-pi*.5*side,13)
    p.shot('loom',3.62,5.691,0,41,-5,hour=13.46)
    loop(b)
    r=b.floor(1)
    for j in range(8):
        sign=1 if j%2==1 else -1
        x=sign*(6.81+1.54*sin(j))
        y=4.47+4.681*(j//2)
        q=r.shift(x,y,theta=.274*sin(j))
        a=Shape()
        a.block(87,WHITE,0,0,1.457,5.613,.167,2.81)
        for s in (-1.,1.):
            a.block(86,NUT,s*2.342,.0,.122,.18,1.341,.167)
        a.block(-96,(VIOLET,AMBER,MINT,SEAL)[j%4],0,-.088,1.61,3.26,.023,1.978)
        for i in range(11):
            x0=1.135*cos(j*5+i*.783);z0=1.66+.621*sin(i*.474)
            a.pole(-96,(RED,VIOLET,BRASS,SEAL)[(i+j)%4],(x0,-.123-i*.003,z0),(x0,-.11-i*.003,z0),.11+.194*(i%3))
        q.put(a,k=13,dry=True)
        light(q,0,-1.117,3.07,'pendant')
    loop(b,1)
    r.shot('exhibit',2.129,10.327,0.,26,-7,hour=15.24)
    c=annex(b.node.shift(35.63,.0),3711,'青砖版画作坊','brick',21.862,14.513,'workshop','手工 画室 艺术 修复')
    walk(c.node,12.746)
    for j in range(6):
        x=(-6.122 if j%2 else 6.432)
        writing(c.front,x,3.477+3.743*(j//2),j)
    loop(c)
    # Sawtooth skylights along the brick wing. Four northern panes.
    a=Shape()
    for j in range(5):
        x=(j-2)*4.291
        a.strut(92,SLATE,(x-2.123,0,.43),(x+1.943,0.,2.763),14.897,.118)
        a.block(111,SKY,x+2.021,.0,1.531,.087,14.511,2.519)
        for s in (-7.243,7.243):
            a.face(80,VARNISH,[(x-2.123,s,.287),(x+2.025,s,.287),(x+2.025,s,2.727)])
    c.floor(1).pair(a,a,0,7.213)


def ribboat():
    # Cutaway launch on keel stands with a planked bow and a bare quarter.
    a=Shape()
    for t in range(18):
        def band(t,n):
            y=t*1.819-15.461
            w=(.12+3.45*min(1.,t/4.))*(.58+.42*sin(t*pi/17.))
            return n*w,y,.857+.53*abs(t-8.5)/8.5
        for side in (-1.,1.):
            x,y,z=band(t,side)
            a.strut(91,BASE,(.0,y,.612),(x*.67,y,1.251),.18,.19)
            a.strut(91,RUST,(x*.67,y,1.251),(x,y,z+2.517),.18,.19)
            if t==17:continue
            u,v,h=band(t+1,side)
            a.strut(91,SHUT,(x,y,z+2.517),(u,v,h+2.517),.112,.121)
            if side<0 or t<8:
                bed=[(x*.66,y,1.21),(x,y,z+2.71),(u,v,h+2.71),(u*.66,v,1.21)]
                a.face(91,TEAL if t>4 else SHUT,bed)
                a.face(91,RUST,bed[::-1])
            if t%2==0 and t>3:
                a.strut(91,AMBER,(x*1.531,y,.12),(x*.734,y,1.546),.211)
                a.block(91,BASE,x*1.531,y,.098,.667,.585,.177)
        a.block(103,GREY,0.,y,.244,1.125,.516,.477)
    a.block(91,SLATE,0.,0.,.483,.49,31.61,.417)
    return a

def dock(f):
    b=hall(f,38,'harbor',22.464,20.331,2,'shipyard','干船坞 · 检修',u=28.654,shop=True,
        note='维修 船舶 车间 压载 泵房 参观廊')
    p=b.front
    helpdesk(b,'船坞检修登记','repair',1)
    for side in (-1.,1.):
        supplies(p,side*9.94,7.426,5,int(side),side*pi*.5)
        make(p,'repair',5.877*side,9.75,var=1)
        make(p,'locker',5.65*side,19.77,var=3)
        light(p,5.673*side,12.676,3.021,'tube')
    loop(b)
    r=b.floor(1)
    for i in (-1.,1.):
        deskwork(r.shift(6.455*i,.412),7.043,9.39,38+int(i),'drawing')
        supplies(r,9.896*i,11.94,3,int(i),pi*.5*i,('bookcase','supply'))
        make(r,'meal',5.931*i,15.944,pi*.5,var=1)
    loop(b,1)
    q=b.node.shift(41.431,31.427,.072)
    f.record('basement',38,*q.p[:2],11.28,24.42,q.p[2]-3.864)
    q.site(3811,'shipyard','东坞坞底参观线',7.39,3.416,-RISE,82.,extra='船底 龙骨 船坞',floor=-1)
    q.test('dockstep',7.39,3.416,-RISE)
    q.parcel(.0,.0,23.687,50.)
    a=Shape()
    a.block(81,BASE,.0,.0,-RISE-.104,22.69,48.877,.208)
    for s in (-1.,1.):
        a.block(81,GREY,11.223*s,.0,-RISE*.5,.686,49.531,RISE+.046)
        a.block(81,BASE,.0,24.21*s,-RISE*.5,22.83,.587,RISE+.041)
        for j in range(6):
            z=-2.782+j*.482
            a.block(81,BASE,s*(9.477+j*.231),.0,z-.223,.359,46.,.545)
        a.baluster(91,AMBER,(11.227*s,-24.26,.041),(11.227*s,24.26,.041),1.044)
        if s>0:a.baluster(91,AMBER,(-11.23,24.22,.06),(11.23,24.22,.06))
    q.put(a)
    q.pair(ribboat(),ribboat(),z=-RISE)
    q.put(plank(81,GREY,22.72,11.017,.147),y=-19.099,z=-.073)
    # The sloping edge on the east is the public ramp, not the slab
    # across the end of the dock. End it at the floor well before the hull.
    q0=q.shift(7.387,-13.72,0.,pi)
    m=Shape()
    from flights import ramp
    ramp(m,81,GREY,2.814,0.,0.,-15.899,-RISE)
    for x in (-1.284,1.284):m.baluster(91,AMBER,(x,0,0),(x,-15.899,-RISE),.96)
    q0.put(m)
    for i in range(18):q0.test('dock'+str(i),.0,-15.899*i/17.,-RISE*i/17.)
    q.checkpath('drydock',[(7.39,3.416,-RISE),(7.39,19.,-RISE),(-6.9,19.,-RISE),(-6.9,-10.,-RISE)])
    q.shot('drydock',-6.75,12.315,-RISE,-55,9,hour=14.9)
    q.shot('keel',-16.836,-22.711,12.516,54,-31,hour=16.45)
    crane(q,-16.019,3.782,19.37,2)
    crane(q,16.893,-6.228,12.337,1)
    route_map(q,7.881,-23.658,6)
    b.node.shot('shipyard',6.681,-13.436,4.117,33,7,hour=16.56)

def freight(v):
    a=Shape()
    c=(RED,FOREST,TEAL,DUSK,AMBER,SHUT)[v%6]
    a.block(92,c,0.,0.,1.316,12.037,2.437,2.622)
    for s in (-1,1):
        for i in range(44):
            a.block(92,tone(c,1.16),-5.833+i*.271,1.218*s,1.271,.097,.064,2.427)
        for t in (-1,1):
            a.block(91,CABLE,6.024*s,1.191*t,1.306,.167,.187,2.623)
            a.block(91,GALV,6.047*s,.452*t,1.33,.058,.049,2.289)
            a.block(91,BASE,.0,1.229*t,1.298+s*1.242,12.132,.113,.109)
        a.block(-96,WHITE,3.619,1.268*s,1.645,2.011,.031,.639)
        for i in range(7):a.block(-96,c,2.814+i*.271,1.291*s,1.648,.143,.021,.38*(1-.163*sin(i)))
    return a

def yard(f):
    b=hall(f,39,'rust',17.318,13.431,3,'depot','铁港 · 调度',u=26.91,note='物流 编组场 冷链 出库 货运',hours=(0,24))
    p=b.front
    signal(p,b.code,'货运保管',4.721,4.191,'parcel')
    for j in range(3):
        make(p,'locker',-6.351,3.079+j*3.213,-pi*.5,var=j)
        make(p,'crate',6.211,8.77+j*1.411,var=j)
    loop(b)
    for i in (1,2):
        t=b.floor(i)
        for s in (-1.,1.):
            if i==1:
                deskwork(t.shift(5.191*s,.0),6.28,7.186,39+int(s))
                supplies(t,7.945*s,8.541,2,2,pi*.5*s)
            else:
                writing(t,5.137*s,3.598,7+int(s))
                ticker(t,s*4.287,.386,1.732,int(s),pi,False)
                lounge(t.shift(s*5.428,6.412),5.88,6.347,2+int(s))
        loop(b,i)
    q=b.node.shift(32.23,38.174)
    path(q,0,0,98.,39.251,SHUT,106)
    a=Shape()
    for j in range(4):
        y=7.74*j-8.61
        for side in (-.62,.62):
            a.block(91,GREY,.0,y+side,.164,92.,.094,.158)
        for k in range(82):a.block(87,NUT,k*1.105-45.,y,.085,.213,2.241,.104)
    q.put(a)
    q.pair(locomotive(False),locomotive(True),-19.251,-8.61,.194,pi)
    for j in range(4):
        for k in range(6):
            if (k==1 and not j) or (k+3*j)%5==0:continue
            x=(k-2.5)*14.207;y=7.74*j-8.61
            c=Shape()
            c.block(91,SLATE,.0,.0,.949,13.163,2.822,.371)
            for s in (-1.,1.):
                for t in (-1.,1.):
                    for dx in (-.493,.493):
                        c.pole(91,CABLE,(4.832*s+dx,.473*t,.578),(4.832*s+dx,.753*t,.578),.371,n=10)
            q.model('freight wagon',lambda:c,x,y,k=10)
            q.model(('container',(j+k)%6),lambda:freight(k+j),x,y,1.138,k=10)
            q.parcel(x,y,13.5,3.889)
    crane(q,17.837,-14.622,13.247,1)
    q.checkpath('freight',[(-41.,-4.568,.041),(41.,-4.568,.041)])
    q.shot('containers',14.738,-4.151,.0,185,-1,hour=17.47)
    q.shot('yard',-29.,-24.633,16.981,29,-22,hour=13.243)
    route_map(b.node,3.181,-4.88,4)

def cuisine(f):
    b=hall(f,40,'brick',30.774,22.513,2,'meal','工人 · 食堂',u=46.,quad=2,slot=20,inner=85,label='炉湾工人食堂',
        note='简餐 厨房 夜宵 工友 休息室',hours=(17,8))
    p=b.front
    signal(p,b.code,'打饭窗口',-7.131,4.188,'meal')
    for j in range(3):
        make(p,'kitchen',-13.334+j*3.27,21.704,var=j)
        rack(p,('bread','fruit','milk')[j],9.066+j*2.214,4.121,v=j)
        for k in range(3):dining(p,5.321+3.235*j,8.811+k*5.05,var=k,people=4)
    divide(p,-2.592,8.625,-2.592,22.3,[(3.929,1.846)],MIST,TEAL,glass=True)
    for j in range(2):
        make(p,'meal',-7.116-j*3.651,12.471,pi*.5,var=j)
        make(p,'wash',-7.116-j*3.651,16.376,var=j)
        pieces(p,[('.ice',-14.22,10.157+3.844*j,-1),('crate',-5.417,10.282+5.419*j)])
    for y in (7.881,12.512,17.511):
        for s in (-1,1):light(p,s*8.697,y,3.072,'tube')
    loop(b)
    r=b.floor(1)
    for s in (-1.,1.):
        lounge(r.shift(8.312*s,1.246),11.236,11.721,7+int(s))
        for j in range(4):make(r,'locker',s*(5.941+j*2.376),21.514,var=j)
    loop(b,1)
    for j in range(7):
        trading(b.node,-25.32+j*8.63,37.627,j)
        dining(b.node,-25.32+j*8.63,32.727,var=j,seat='stool')
    path(b.node,-.335,35.473,68.113,12.94,SHUT,106)
    b.node.shot('canteen',-15.69,28.751,.041,51,-3,hour=18.141)
    f.end()

def main(f):
    opera(f);exhibition(f)
    gallery(f);dock(f);yard(f)
    cuisine(f)

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Foreshore'))

