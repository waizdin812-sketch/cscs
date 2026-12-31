"""Jifeng and north skerries. Mills use driven equipment, and towers
and observatories use the actual stair from the lobby to the roof walk."""
from civic import *

def trading(p,x,y,k,facing=0.):
    node=p.shift(x,y,theta=facing)
    c=(SAFFRON,RED,FOREST,TEAL,AMBER,SKY)[k%6]
    def counter():
        a=Shape()
        a.block(86,NUT,0.,0.,.417,3.437,1.357,.873)
        for j in range(13):
            a.block(88,tone(CEDAR,.8+.15*cos(j)),j*.258-1.547,-.692,.447,.24,.051,.742)
        for s in (-1.,1.):
            a.block(86,ASH,1.572*s,.382,1.358,.101,.107,2.652)
            a.block(86,ASH,1.572*s,-.21,2.579,.108,1.873,.113)
        a.block(87,ASH,.0,.0,.859,3.583,1.414,.102)
        for j in range(11):
            tint=WHITE if j%2 else c
            a.strut(96,tint,((j-5)*.317,.736,2.821),((j-5)*.317,-1.136,2.518),.321,.067)
            a.block(96,tint,(j-5)*.317,-1.135,2.412,.319,.064,.236)
            a.pole(-96,tint,((j-5)*.317,-1.168,2.34),((j-5)*.317,-1.111,2.34),.153,n=12)
        return a
    node.model(('stall',k%6),counter,k=10)
    def crop():
        a=Shape()
        for i in range(3):produce_box(a,(i-1)*1.064,-.03,.931,k+i,3)
        return a
    node.model(('pears',k%7),crop,k=13,dry=True)

def market(f):
    b=hall(f,15,'alpine',29.71,21.956,1,'market','山货 · 早市',shop=True,hours=(4,15),note='木耳 蘑菇 山果 早饭')
    p=b.front
    signal(p,b.code,'称重与托运',-7.9,3.26,'food',variant=3)
    for side in (-1,1):
        for j in range(3):
            for i in range(2):
                v=j*3+i+side
                trading(p,side*(4.78+6.51*i),7.944+j*5.173,v)
                light(p,side*(4.47+6.51*i),6.475+j*5.173,3.08,'pendant')
                make(p,'crate',side*(3.132+6.46*i),8.796+5.173*j,var=v%4)
    for j in range(3):
        y=5.81+j*5.187
        p.checkpath('fair'+str(j),[(-12.618,y,0),(12.618,y,0)])
    route_map(p,10.681,2.632,0,13,pi)
    for i in range(3):make(p,'basket',6.+i*.84,2.438,var=i)
    loop(b)
    p.shot('awning',-1.711,12.66,0.,14,-6,hour=7.425)
    q=b.node.shift(38.341,.0)
    c=annex(q,1511,'雾津客运站','brick',17.143,12.446,'station','客运 换乘 雾津 长途车站 候车室')
    walk(q,13.714)
    r=c.front
    signal(r,c.code,'山地班车售票处',-4.652,4.364,'ticket')
    pieces(r,[('locker',-7.619,8.527,-1),('archive',-3.716,11.682),('desk',-4.318,8.77)])
    divide(r,-1.849,.0,-1.849,12.446,[(3.897,1.926)],FOREST,BRASS,glass=True)
    for j in range(3):
        for i in range(2):make(r,'bench',2.376+2.689*i,4.093+j*2.411,var=j)
    dispenser(r,7.75,9.884,pi*.5,2)
    for x in (-4.,0.,4.):light(r,x,7.611,3.05,'tube')
    loop(c)
    path(q,11.417,22.681,49.,15.719)
    for j in range(4):
        x=-6.1+9.825*j
        route_map(q,x,16.79,j,theta=pi)
        q.model('bus paver',lambda:plank(-120,WHITE,8.3,.178,.016),x,25.51,.057,pi*.5,10)
    q.shot('bays',15.82,20.791,0,199,-4,hour=6.57)

def basket(v):
    a=Shape()
    a.block(91,SLATE,.0,.0,.396,2.246,.766,.107)
    for sign in (-1.,1.):
        for x in (-.847,.847):
            a.drum(91,DARK,x,.273*sign,.04,.036,.376)
            a.pole(114,BLACK,(x,.274*sign,.098),(x,.397*sign,.098),.092,n=9)
        a.block(91,AMBER,0,.378*sign,.69,2.26,.039,.077)
        for j in range(11):a.drum(-91,AMBER,(j-5)*.21,.377*sign,.391,.016,.297,6)
        a.block(-97,RED if not v else FOREST,sign*.48,0,.64,.095,.708,.063)
    a.block(-97,SAFFRON,.0,0,.521,2.038,.693,.143)
    a.block(-97,WHITE,.781,0,.622,.367,.533,.114)
    return a

def rescue(f):
    b=hall(f,16,'brick',23.263,17.414,2,'rescue','救援 · 消防',hours=(0,24),note='担架 索降 山险救援 消防站')
    p=b.front
    helpdesk(b,'山难救援登记','triage',-1)
    divide(p,2.24,.0,2.24,17.382,[(3.77,1.968),(11.284,1.729)],WHITE,RED,glass=True)
    for x in (5.149,8.518):
        p.model('stretcher',lambda:basket(0),x,6.621,k=13)
        p.model('stretcher',lambda:basket(0),x,9.817,k=13)
    for j in range(4):
        make(p,'locker',3.719+j*1.806,16.782,var=j)
        if j!=3:make(p,'repair',-7.967+1.92*j,15.76,var=j+1)
    for j in range(3):
        x=-9.71+j*2.121
        make(p,'case',x,11.298,var=j)
        p.put(panel(91,RED,1.6,.813,j),x,.296,2.32,pi,13)
    safety(p,-2.819,17.146)
    for s in (-1.,1.):
        for y in (5.5,12.43):light(p,6.453*s,y,3.059,'tube')
    loop(b)
    r=b.floor(1)
    divide(r,-1.969,0.,-1.969,10.71,[(4.1,1.763)],MIST,TEAL,leaf=-1)
    for i in range(3):
        make(r,'bunks',-9.603+i*2.532,2.06,pi,var=i)
        make(r,'coat',-10.693,5.311+1.695*i,-pi*.5,var=i)
    lounge(r.shift(6.32,.184),9.495,8.391,2)
    dining(r,-6.729,13.018,seat='bent',var=4)
    pieces(r,[('.ice',-10.833,13.936,-1),('.sink',-8.127,16.727),('.range',-6.43,16.745)])
    loop(b,1)
    q=b.node.shift(37.648,-.86)
    path(q,0.,9.106,27.,22.649)
    tower=annex(q,1611,'松关绳索训练塔','precast',9.573,13.842,'rescue','绳索训练 高塔',5,True)
    walk(q,12.398)
    for level in range(5):
        t=tower.floor(level)
        make(t,'supply',3.465,10.5,pi*.5,var=level)
        make(t,'bench',-3.583,7.956,-pi*.5,var=level)
        light(t,0,5.42,3.012,'tube')
        t.model(('rescue',level),lambda:panel(91,RED,1.526,.918,level),-4.54,2.823,1.51,pi*.5,13)
    u=Shape()
    for j in range(3):
        x=(-3.594,-2.156,2.824)[j];h=RISE*5
        u.block(91,RED,x,-.613,h+.287,.117,2.008,.189)
        u.drum(91,RED,x,-.247,h-.423,.067,.719)
        u.drum(97,AMBER,x,-1.365,.214,.022,h+.019,7)
        u.block(114,RUBBER,x,-1.365,.21,1.24,1.876,.281)
    q.put(u)
    q.shot('rescue',-9.,-14.3,0.,65,24,hour=9.14)
    tower.floor(5).shot('lookout',1.374,3.634,0.,-79,-12,hour=12.12)

def millwheel():
    a=Shape()
    a.pole(91,SLATE,(-1.31,0,0),(1.964,0,0),.185,n=18)
    for t in (-1.,1.):
        x=.872*t
        a.pole(86,ASH,(x-.15,.0,.0),(x+.15,0,0),.46,n=16)
        for j in range(24):
            def r(m,i,z=x):
                k=i*math.pi/12.
                return (z,m*cos(k),m*sin(k))
            a.strut(86,NUT,r(3.213,j),r(3.213,j+1),.164,.137)
            if not j%3:
                a.strut(86,CEDAR,r(.17,j),r(3.223,j),.128,.199)
                a.pole(-91,BRASS,r(.273,j,x-.173),r(.273,j,x+.173),.057,n=7)
            if t>0:
                s=j*pi/12.
                a.strut(88,CEDAR,r(2.961,j-.233,0.),r(3.413,j,0.),1.864,.085,(0,cos(s),sin(s)))
    return a

def mill(f):
    b=hall(f,17,'orchard',20.927,17.81,2,'mill','谷物 · 面粉',inner=112,well=4.737,hours=(5,18))
    p=b.front
    helpdesk(b,'收谷与研磨','mill',1)
    for j,y in enumerate((5.64,9.41,13.432)):
        x=-7.183 if j!=0 else -8.041
        a=Shape()
        a.drum(103,SLATE,.0,.0,.0,1.159,.541,23)
        a.drum(103,GREY,.0,.0,.563,1.149,.346,23)
        a.drum(91,BRASS,.0,.0,.912,.153,.583,9)
        for s in (-1.,1.):a.block(86,NUT,1.236*s,.0,1.461,.147,.327,2.928)
        a.lathe(87,ASH,(.0,.0,1.063),[(.147,0.),(.193,.592),(1.063,1.336),
            (1.043,1.484),(.924,1.484),(.14,.672)],8)
        a.block(86,CEDAR,0,0,2.676,2.628,.231,.118)
        a.drum(-91,BRASS,.0,.0,-.047,.147,3.141,8)
        p.put(a,x,y,k=13)
        light(p,x+2.414,y,3.017,'pendant')
    loop(b)
    q=b.node
    t=q.shift(-12.32,9.481)
    for x in (-1.634,1.61):
        wall(t,x,.0,.439,32.,.792,SLATE,103)
    a=Shape()
    a.block(81,BASE,0,0,.051,2.836,31.78,.122)
    a.block(-108,TEAL,0,0,.516,2.93,31.94,.057)
    for j in range(38):
        x=sin(j)*.886
        a.block(-108,ICE,x,-15.8+j*.834,.551,.729,.023,.012,j*.17)
    for j in (-1.,1.):
        for x in (-1.,1.):a.block(103,GREY,1.43*x,13.61*j,.59,.412,.396,1.34)
        a.block(86,CEDAR,.0,13.616*j,1.196,3.179,.28,.152)
        a.block(103,SLATE,0,15.916*j,.406,3.338,.384,.899)
    for s in (-1.,1.):a.strut(86,NUT,(-1.71,s*1.949,.641),(-1.71,0,3.451),.29,.25)
    a.block(91,BRASS,-1.71,0,3.522,.438,.667,.261)
    t.put(a)
    motion(t,3017,millwheel,0.,0.,3.622,3.,0,755.)
    route_map(q,-17.879,6.322,4)
    p.shot('stones',-3.247,5.675,0.,139,-17,hour=9.211)
    t.shot('sluice',-7.914,-4.713,.813,25,9,hour=14.25)
    r=b.floor(1)
    divide(r,-1.75,0.,-1.75,17.59,[(6.83,1.776)],CEDAR,NUT,leaf=1)
    for j in range(3):
        rack(r,'fruit',-7.8+j*2.221,1.,pi,j)
        make(r,'basket',-8.382+j*1.721,13.71,.0,var=j)
        make(r,'store',-8.6+j*2.47,16.75,.0,var=j+1)
    pieces(r,[('.sink',-9.55,8.417,-1),('.range',-9.55,6.707,-1),('.larder',-9.55,4.39,-1)])
    dining(r,-5.773,7.893,var=2)
    writing(r,5.11,2.878,1)
    light(r,-6.,9.331,3.06,'lamp')
    c=annex(q.shift(35.776,0.),1711,'溪轮果酱铺','ochre',13.15,12.624,'shop','山果 酱料 蜂蜜 居民商店')
    walk(c.node,13.991)
    signal(c.front,c.code,'试吃与售卖',2.522,5.155,'food')
    for j in range(3):rack(c.front,'fruit',-3.452,3.221+j*2.731,0,j+1)
    for j in range(3):make(c.front,'store',3.*(j-1),11.828,var=j)
    light(c.front,-2.,5.23,3.069,'pendant')
    loop(c)


def locomotive(lite):
    a=Shape()
    for i in (-1.,0.,1.):
        x=i*1.437
        a.pole(91,BASE,(x,-.68,.517),(x,.68,.517),.071)
        for j in (-1.,1.):
            y=.62*j
            a.pole(91,SLATE,(x,y-.078,.517),(x,y+.078,.517),.441,n=16)
            a.pole(91,RED,(x,y-.126,.517),(x,y+.126,.517),.35,n=16)
            if not lite:
                for k in range(12):
                    h=k*math.pi/6.
                    a.pole(-91,SLATE,(x,y+j*.131,.517),(x+.326*cos(h),y+j*.131,.517+.326*sin(h)),.029,n=5)
                a.pole(91,NUT,(x,y+j*.141,.594),(x,y+j*.252,.594),.086,n=10)
    for j in (-1.,1.):a.block(91,BRASS,.0,j*.832,.594,3.31,.128,.14)
    a.block(91,BLACK,.0,.0,1.038,6.13,1.856,.296)
    a.block(91,FOREST,-1.998,.0,1.699,1.948,1.958,.997)
    a.block(91,FOREST,-1.998,.0,3.098,2.217,2.15,.167)
    a.pole(91,SEAL,(-1.,.0,1.764),(2.689,.0,1.764),.729,n=22)
    for x in (-.76,.34,1.476,2.56):
        a.pole(91,BRASS,(x-.053,.0,1.764),(x+.053,.0,1.764),.762,n=19)
    for x in (-2.913,-1.033):
        for y in (-.913,.913):a.block(91,FOREST,x,y,2.159,.127,.111,1.919)
    for y in (-.933,.933):
        a.block(111,GLAZE,-1.968,y,2.576,1.86,.066,.792)
        a.block(91,BRASS,-1.932,y,2.61,.05,.098,.951)
    a.lathe(91,DARK,(2.178,0,2.419),[(.254,0),(.174,.653),(.346,.91),(.329,1.083),(.25,1.087),(.143,.684)],16)
    a.drum(91,FOREST,.228,0.,2.411,.36,.424,16)
    a.globe(91,FOREST,(.228,0.,2.834),.354,12,.639)
    a.pole(91,DARK,(2.343,.0,2.476),(2.829,.0,2.476),.24,n=13)
    a.pole(-123,LAMP,(2.83,.0,2.476),(2.866,.0,2.476),.187,n=12)
    for s in (-1.,1.):
        a.block(91,RED,s*3.,0.,.953,.19,2.24,.485)
        for j in (-.781,.781):a.pole(91,SEAL,(s*3.,j,.936),(s*3.349,j,.936),.151)
        if not lite:
            a.pole(-91,BRASS,(-1.,.847*s,1.945),(2.687,.847*s,1.945),.027)
            for k in range(7):
                x=k*.558-.912
                a.pole(-91,BRASS,(x,.701*s,1.944),(x,.851*s,1.944),.018,n=6)
    return a

def narrow(f):
    b=hall(f,18,'timber',19.781,14.647,1,'station','木材 · 窄轨',note='林场小火车 站台 检尺',inner=112)
    p=b.front;q=b.node
    helpdesk(b,'林场小火车班次','ticket')
    for s in (-1.,1.):
        x=6.839*s
        for i in range(3):make(p,'bench',x,8.467+i*2.116,var=i)
        light(p,x,11.461,3.071,'lamp')
    route_map(p,7.692,6.472,3,13)
    loop(b)
    t=q.shift(6.826,31.866)
    path(t,0.,0.,82.,4.983,BASE,103)
    for x in range(-39,40):
        t.model('ties',lambda:plank(86,NUT,.188,2.3,.118),x,0,.095,k=10)
    a=Shape()
    for y in (-.62,.62):
        a.block(91,SLATE,0,y,.212,77.137,.067,.137)
        a.block(91,GALV,0,y,.278,77.2,.123,.043)
    for j in (-1.,1.):a.block(86,CEDAR,38.873*j,.0,.457,.292,1.862,.628)
    t.put(a)
    t.pair(locomotive(False),locomotive(True),12.,.0,.226)
    for j in range(6):
        y=-.031;x=5.671-j*5.8
        def wagon():
            v=Shape()
            v.block(86,ASH,0,0,.943,5.412,2.196,.251)
            for s in (-1,1):
                v.block(91,RED,2.177*s,0,1.57,.084,2.144,1.173)
                for x0 in (-1.46,1.46):
                    v.pole(91,SLATE,(x0,.48*s,.513),(x0,.72*s,.513),.424,n=12)
                    v.drum(91,SLATE,x0,s*.968,.811,.054,1.526,8)
            for level in range(3):
                for k in range(4-level):
                    u=(k-.5*(3-level))*.453
                    v.pole(86,NUT,(-2.087,u,1.287+.392*level),(2.09,u,1.287+.392*level),.226,n=12)
                    for end in (-1.,1.):v.pole(-87,ASH,(end*2.091,u,1.287+.392*level),
                        (end*2.1,u,1.287+.392*level),.193,n=10)
            return v
        t.model('lumber wagon',wagon,x,y,.226,k=10)
    path(t,0,-5.386,63.,5.81,GREY,81,.207)
    for j in range(7):
        x=j*9.684-29.473
        t.model('post',lambda:plank(86,NUT,.173,.163,3.516),x,-6.749,1.812,k=10)
        make(t,'bench',x,-5.316,pi,k=10,var=j%4)
    t.put(plank(92,FOREST,61.19,4.31,.145),0,-5.354,3.595)
    t.parcel(-6.5,0,44.,2.83)
    t.checkpath('platform',[(-28.,-3.803,.207),(26.,-3.803,.207)])
    t.shot('logging',19.743,-3.014,.234,157,1,hour=16.453)
    t.shot('freight',-19.315,18.445,7.33,-37,-15,hour=9.723)
    crane(q,28.,13.523,8.52,1)

def dinghy(c):
    a=Shape()
    def mark(i,t):
        k=i/11.
        return ((k-.5)*4.964,(.047+.644*(sin(pi*k)**.768))*t,.063+.342*(1-4*k*(1-k)))
    for sign in (-1.,1.):
        for j in range(11):
            x,y,z=mark(j,sign);u,v,h=mark(j+1,sign)
            a.face(121,c,[(x,y,z+.463),(x,y*.39,z),(u,v*.39,h),(u,v,h+.463)])
            a.face(86,NUT,[(x,.0,.077),(x,y*.39,z),(u,v*.39,h),(u,.0,.077)])
            a.strut(87,ASH,(x,y,z+.474),(u,v,h+.474),.088,.069)
    for i in (3,5,7,8):
        x,y,z=mark(i,1.)
        a.block(86,CEDAR,x,.0,z+.39,.242,y*1.92,.076)
    a.pole(-87,ASH,(-.938,.246,.596),(1.448,-.132,.649),.024)
    a.block(-87,NUT,1.573,-.151,.66,.56,.173,.034,-.167)
    return a

def lakeside(f):
    # Separate from the overnight lodge, the boat school trains indoors.
    b=hall(f,19,'lodge',21.65,17.333,2,'boathouse','镜湖 · 划艇',label='镜湖划艇会',note='救生 船屋 借船 旅馆')
    p=b.front
    helpdesk(b,'湖岸艇具登记','oars',1)
    for s in (-1.,1.):
        x=6.163*s
        for j in range(2):
            y=9.327+3.842*j
            p.model(('row',s,j),lambda:dinghy([TEAL,RED,SKY,AMBER][j+(2 if s>0 else 0)]),x,y,.588,k=13)
            for a in (-1.,1.):p.put(plank(86,NUT,.143,1.147,.623),x+1.357*a,y,.31,k=13)
        rack(p,'uniform',x,16.374,v=int(s>0))
        light(p,x,10.127,3.017,'tube')
    loop(b)
    r=b.floor(1)
    lecture(r,-5.841,.0,8.714,8.765,19)
    divide(r,-1.882,.163,-1.882,8.921,[(3.194,1.815)],MIST,TEAL,leaf=1)
    pieces(r,[('locker',-9.689,11.612,-1),('locker',-9.689,13.616,-1),('.ice',9.92,16.48,1)])
    washroom(r.shift(-5.817,10.),5.768,7.)
    lounge(r.shift(6.18,.276),8.,8.424,2,'bookcase')
    dining(r,6.552,12.951,people=6,var=3)
    loop(b,1)
    x=b.node.shift(29.43)
    path(x,0.,11.,18.,22.416,ASH,86)
    for j in range(5):
        x.model(('outdoors',j%3),lambda:dinghy([TEAL,AMBER,NAVY][j%3]),0.,2.917+j*3.8,.045,k=10)
        for side in (-1.,1.):
            x.put(plank(86,NUT,.182,.202,4.613),6.*side,2.371+4.19*j,2.231)
    x.put(plank(92,FOREST,14.21,20.384,.118),0.,10.513,4.458)
    x.shot('canoes',4.712,-3.456,.041,112,-4,hour=13.98)

def climbing(f):
    b=hall(f,20,'slate',18.621,14.98,1,'sport','攀岩 · 索具',note='采石场 攀岩公园 绳索 安全 历史矿镇')
    p=b.front
    helpdesk(b,'岩壁训练','crag')
    for s in (-1,1):
        for j in range(3):
            rack(p,('shoes','uniform','flask')[j],s*7.93,7.481+j*2.72,theta=s*pi*.5,v=j)
        light(p,4.119*s,9.813,3.078,'tube')
    loop(b)
    t=b.node.shift(31.126,7.551)
    path(t,.0,1.191,23.441,22.5,SLATE,114)
    a=Shape()
    for i in range(6):
        x=(i-2.5)*3.029;h=8.764+2.51*sin(i*4.135)
        grey=(GALV,BASE,GREY)[i%3]
        a.strut(103,grey,(x,4.667,.0),(x,3.921,h),3.014,.61,(0,1,0))
        a.block(91,RED,x,3.968,h,3.117,.714,.259)
        a.strut(91,SLATE,(x,4.319,h-.188),(x,10.,0.),.242,.25)
        a.strut(91,SLATE,(x,4.129,h*.456),(x,8.,2.113),.161,.161)
        a.block(114,tone(TEAL,.77+.184*sin(i)),x,1.486,.159,2.977,3.628,.244)
        for j in range(29):
            z=.67+(h-1.7)*j/29
            pos=x+.919*sin(j*8.479+i*4.3)
            a.globe(114,(SAFFRON,RED,SKY,WHITE,GLACIER)[(i+j//4)%5],
                (pos,4.291-.746*z/h,z),.123+.047*cos(j*8),7,.62,3)
        a.strut(97,BRASS,(x,3.465,.0),(x,3.479,h+.019),.023)
    t.put(a)
    t.parcel(.0,6.427,18.2,7.229)
    t.shot('crag',8.115,-9.073,.0,123,21,hour=11.226)
    route_map(t,-8.161,-4.118,3)
    t.checkpath('boulder',[(-7.83,-2.179,.042),(7.83,-2.179,.042)])


def telescope(p,x,y,v):
    # Open polar fork and two counterweights. The angled tube has its own
    # mirror, dewshield, focusing wheel, and small off-axis guide scope.
    a=Shape()
    for j in range(3):
        t=j*math.pi*2./3.
        a.strut(91,SEAL,(0,0,1.697),(1.237*cos(t),1.237*sin(t),.114),.16,.154)
        a.drum(91,AMBER,1.237*cos(t),1.237*sin(t),0,.183,.137,9)
    a.drum(91,SEAL,0,.0,1.437,.473,.319,16)
    for s in (-1.,1.):
        a.block(91,SHUT,s*.824,0,2.276,.175,.531,1.763)
        a.pole(91,BRASS,(s*.483,0,3.14),(s*.994,0,3.14),.369,n=18)
        a.pole(91,BLACK,(s*.996,0,3.14),(s*1.049,0,3.14),.247,n=18)
    def pt(t,offset=.0):return (offset,t*.82,3.14+t*.572)
    a.pole(91,MARBLE,pt(-1.937),pt(2.612),.541,.628,n=25,cap=False)
    a.pole(91,DARK,pt(2.549),pt(3.146),.662,n=24,cap=False)
    a.pole(111,SKY,pt(2.363),pt(2.397),.61,n=24)
    a.pole(91,SEAL,pt(-2.042),pt(-1.901),.558,n=22)
    for t in (-.85,-.31,1.22,1.94,3.05):a.pole(91,SEAL,pt(t),pt(t+.088),.676,n=24,cap=False)
    a.pole(91,BRASS,pt(-2.31),pt(-2.),.138,n=13)
    a.pole(91,BLACK,pt(-2.414),pt(-2.242),.084,n=13)
    a.pole(91,MIST,pt(-1.8,.716),pt(-.6,.716),.098,n=12)
    a.pole(111,SKY,pt(-.59,.716),pt(-.557,.716),.089,n=12)
    for t in (-.82,-1.641):a.pole(91,DARK,pt(t,.411),pt(t,.724),.033)
    p.put(a,x,y,0,v)
    p.parcel(x,y,2.711,4.598)
    return a

def dome(p,r=6.13):
    for low in (True,False):
        a=Shape()
        # Meridional observing slit visible on the skyline. The entrance
        # to the observing chamber is aligned with the roof landing.
        n=26 if low else 52
        for j in range(n):
            t0=2*pi*j/n;t1=2*pi*(j+1)/n;t=.5*(t0+t1)
            front=abs(cos(t))<.203 and sin(t)>0
            width=2*r*sin(pi/n)*1.013
            c=WHITE if j%3 else MIST
            if not front:
                a.block(91,SHUT,r*cos(t),r*sin(t),1.379,width,.199,2.753,t-pi*.5)
            a.block(91,MIST,r*cos(t),r*sin(t),2.792,width,.353,.217,t-pi*.5)
            if front:continue
            profile=[]
            for i in range(10):
                a0=i*pi/20.
                profile.append((r*cos(a0),2.91+r*sin(a0)))
            edge=.16 if abs(cos(t))<.206 else .047
            a.lathe(91,c,(0.,0.,0.),profile,1,t1-t0,t0,smooth=False)
            if not low:
                inner=[(min(u,r-.134)*.981,z-.042) for u,z in profile]
                a.lathe(91,SEAL,(0.,0.,0.),inner[::-1],1,t1-t0,t0,smooth=False)
                if j%4==0:
                    for (u,z),(s,h) in zip(profile,profile[1:]):
                        a.strut(-91,GALV,(u*cos(t0),u*sin(t0),z),(s*cos(t0),s*sin(t0),h),edge)
        p.put(a,k=11 if low else 10,hard=not low,flag=int(low))
    p.test('observatory',0,4.636)

def observatory(f):
    b=hall(f,21,'hall',25.894,27.46,3,'study','天文 · 观测',roof=True,hours=(12,3),
        note='星图 望远镜 公众观测 夜间讲堂')
    p=b.front
    helpdesk(b,'预约夜间观星','stars')
    # Sun and the rocky planets on brass orrery arms.
    t=p.shift(-7.219,15.512)
    t.put(plank(85,MIST,8.873,8.346,.149),z=.074,k=13)
    a=Shape()
    a.drum(91,SEAL,0,0,.122,.187,1.237,14)
    a.globe(-123,LAMP,(.0,.0,1.619),.673,18)
    for j in range(4):
        r=1.05+j*.823
        for i in range(29):
            u=i*2*pi/29.
            a.strut(-91,BRASS,(r*cos(u),r*sin(u),.173),(r*cos(u+.217),r*sin(u+.217),.173),.025)
    t.put(a,k=13,dry=True)
    for j in range(4):
        def planet():
            a=Shape()
            r=1.05+j*.823
            a.block(-91,BRASS,r*.5,0,.721+j*.168,r,.046,.05)
            a.drum(-91,BRASS,r,0,.699+j*.168,.027,.75,7)
            a.globe(-91,(GREY,AMBER,SKY,RED)[j],(r,.0,1.461+j*.173),(.14,.294,.356,.219)[j],12)
            return a
        motion(t,3021+j,planet,0,0,.0,4.51/(1+j),2,57.)
    t.shot('model',4.187,-4.042,.237,134,-7,hour=17.9)
    for j in range(3):
        rack(p,('books','camera','optic')[j],7.339,10.443+2.416*j,v=j)
        writing(p,7.132,18.211+2.573*j,j)
    for side in (-1.,1.):
        light(p,7.*side,15.,3.032,'lamp')
        pieces(p,[('bench',3.689*side,22.374,-side),('planter',10.612*side,8.333)])
    loop(b)
    for i in (1,2):
        r=b.floor(i);n=21*10+i
        if i==1:
            divide(r,2.061,.0,2.061,17.7,[(4.787,1.798),(14.267,1.72)],FOREST,ASH,glass=True,leaf=-1)
            lecture(r,7.487,.2,9.929,15.72,n)
            for j in range(4):make(r,'bookcase',-11.93,3.864+j*2.566,-pi*.5,var=j)
            for j in range(4):make(r,'archive',-4.967,3.864+j*2.566,pi*.5,var=j)
        else:
            for s in (-1,1):
                for j in range(4):
                    x=s*(4.371+4.891*(j%2));y=4.+8.*(j//2)
                    writing(r,x,y,n+j)
                    make(r,'drawing',x,y+3.,var=j)
                r.model(('spectra',s),lambda:panel(91,BLACK,4.71,1.64,n),s*6.338,.226,1.737,pi,13)
        for j in (-1.,1.):
            lounge(r.shift(7.669*j,18.287),8.323,8.877,n+int(j),'bookcase' if i==1 else 'screen')
            light(r,4.319*j,12.38,3.069,'tube')
        loop(b,i)
    roof=b.floor(3)
    dome(roof.shift(y=8.47))
    telescope(roof,0,8.47,.0)
    for s in (-1,1):
        make(roof,'bench',8.015*s,16.37,k=10,var=2)
        make(roof,'bench',8.015*s,22.786,k=10,var=3)
    roof.shot('dome',.626,13.641,.0,-94.,17.,hour=17.6)
    roof.shot('orbits',-3.,12.943,.0,-54.,17.,hour=20.44)
    roof.checkpath('dome.alley',[(0.,17.628,0.),(0.,12.611,0.),(2.741,11.917,0.),(2.741,7.74,0.)])
    roof.shift(-7.527,15.395).shot('ridge',-.481,1.314,0.,145,-5,hour=7.29)
    station(roof,b.code,'白穹赤道仪',.0,5.667,90.,'scope',1)
    p.shot('scope',-22.885,-14.112,11.3,55,6,hour=16.19)

def vane():
    a=Shape()
    a.drum(91,SEAL,.0,.0,-.129,.137,.228)
    for j in range(3):
        t=2*pi*j/3.
        pos=(.84*cos(t),.84*sin(t),.0)
        a.strut(-91,BRASS,(.0,.0,.0),pos,.046)
        a.pole(-91,SEAL,pos,(pos[0]-.28*sin(t),pos[1]+.28*cos(t),.0),.241,.067,12,False)
    return a

def mast(p,x,y,h,v=0,rotor=3031):
    a=Shape()
    a.block(81,SLATE,0,0,.057,2.662,2.662,.352)
    for i in range(3):
        u=2*i*pi/3
        def leg(i,z):
            t=i*pi*2/3.
            r=.963-.65*z/h
            return (r*cos(t),r*sin(t),z)
        a.strut(91,WHITE,leg(i,0),leg(i,h),.151)
        for j in range(14):
            z=h*j/14
            top=h*(j+1)/14
            c=RED if j%5<=2 else MIST
            a.strut(91,c,leg(i,z),leg(i+1,z),.082)
            a.strut(91,c,leg(i,z),leg(i+1,top),.067)
        a.strut(91,SLATE,leg(i,h*.684),(5.18*cos(u),5.18*sin(u),0.),.024)
        a.drum(81,GREY,5.18*cos(u),5.18*sin(u),0,.29,.278,8)
    a.drum(91,RED,0,0,h-.13,.275,.92)
    for z in (.66,.76,.88):
        a.block(91,WHITE,.0,0.,h*z,3.812,.117,.14)
        for s in (-1,1):a.drum(91,SEAL,1.812*s,.0,h*z,.041,.719)
    a.globe(-123,RED,(.0,.0,h+.926),.147)
    p.pair(a,a,x,y)
    p.parcel(x,y,3.655,3.655)
    motion(p,rotor,vane,x,y,h+1.061,42.,4,517.)

def weather(f):
    b=hall(f,22,'precast',19.545,18.721,2,'science','风雪 · 测候',roof=True,note='雪况 雪原 体感 温度 气候')
    p=b.front;helpdesk(b,'雪况与风向','weather',1)
    q=b.node
    mast(q,21.,15.,24.32)
    c=annex(q.shift(42.,5.144),2211,'风口避难屋','pine',15.124,13.741,'refuge','登山 应急 雪原')
    walk(c.node,18.721)
    t=c.front
    for j in range(3):make(t,'bunks',3.44+j*1.59,10.524,var=j)
    pieces(t,[('.hearth',-6.958,6.348,-1),('supply',5.,2.133),('locker',-6.481,1.513,-1),
        ('.range',-3.139,12.93),('.larder',-4.99,12.781),('.sink',-6.542,12.918)])
    dining(t,-3.437,4.313,var=1,people=6)
    station(t,c.code,'风口炉火',-5.621,6.371,180.,'warm')
    light(t,.613,6.232,3.06,'pendant')
    safety(t,7.188,4.916,pi*.5)
    loop(c)
    r=b.floor(1)
    for s in (-1.,1.):
        supplies(p,7.674*s,8.166,4,int(s),s*pi*.5)
        for i in range(3):
            writing(r,5.484*s,3.767+i*3.256,22+i+i*int(s))
            r.model(('weather plot',i),lambda:panel(91,SEAL,2.458,1.449,i+1),s*9.52,4.+i*3.15,1.562,-s*pi*.5,13)
        light(p,s*5.23,12.46,3.063,'tube')
        make(r,'locker',5.427*s,17.823,var=3)
    loop(b);loop(b,1)
    t=b.floor(2)
    a=Shape()
    a.drum(91,GREY,0.,.0,.0,3.541,1.928,24)
    a.globe(121,WHITE,(.0,.0,2.041),3.453,22,1.033,11)
    for i in range(18):
        u=i*pi/9.
        a.drum(-91,RED,3.56*cos(u),3.56*sin(u),.2,.053,1.551,5)
    t.pair(a,a,-4.226,6.723)
    for j in range(3):
        x=3+j*2.114
        t.put(plank(91,RED,.16,.19,1.722),x,4.265,.861)
        t.put(plank(91,WHITE,.884,.652,.819),x,4.265,1.816)
        for k in range(6):t.put(plank(-91,SLATE,.921,.715,.042),x,4.265,1.61+.088*k)
    t.shot('weather',.0,9.3,.0,-54,-1,hour=14.729)
    station(t,b.code,'百叶箱测温',4.927,5.476,-90.,'weather',1)
    q.shot('mast',32.4,-9.21,5.628,128,16,hour=14.55)

def main(f):
    market(f);rescue(f);mill(f)
    f.pack('Low')
    narrow(f);lakeside(f);climbing(f)
    f.pack('Rail')
    observatory(f);weather(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Summit'))

