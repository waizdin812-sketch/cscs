"""Longtide. Public bodies share a street grid, not a floor plan.
Exchange tower, hearing rooms, bridge terminal, university and hospital.
"""
from civic import *
from homelife import upright
from houses import spa,pool,shade
from summits import basket,trading
from routes import HAMLETS

OLIVE=srgb('60674c')
VIOLET=srgb('654b6b')
VARNISH=srgb('813f2e')
SPRING=srgb('398872')
DUSK=srgb('43546c')
COBALT=srgb('155584')
PLUM=srgb('933d45')

def crown(b,mode,colour):
    """Distinctive skyline profiles, with a penetrable perimeter at ground."""
    w=b.width;d=b.depth;h=b.levels*RISE
    for low in (False,True):
        a=Shape()
        for i in (-1.,1.):
            x=i*(w*.5+.636)
            a.block(91,colour,x,d*.5,h*.516,1.01,d+.623,h*1.034)
            for j in range(5):
                y=(j+.38)*d/5.
                a.block(91,colour,x+i*.36,y,h*.522,.699,.734,h*1.06)
                a.block(-123,MIST,x+i*.757,y,h*.528,.104,.092,h*.91)
            if mode==0:
                # Two inclined, staggered braces enclosing the gold ribs.
                for j in range(3):
                    z0=h*(.006+.336*j)
                    a.strut(91,colour,(x+i,1.,z0),(x+i,d-1.,z0+h*.332),1.124,.749)
                    a.strut(91,colour,(x+i,d-1.,z0),(x+i,1.,z0+h*.332),1.124,.749)
                a.block(91,colour,x,d*.34,h+4.177,.923,1.477,10.329)
                a.drum(-123,RED,x,d*.34,h+9.46,.322,.427)
            elif mode==2:
                a.strut(91,colour,(x,.0,h*.82),(x,-3.71,h+4.416),.381,.387)
                a.strut(91,colour,(x,-3.71,h+4.416),(x,d,h),.468,.372)
            if not low:
                for k in range(1,b.levels):
                    a.block(91,colour,0,d*.5+i*(d*.5+.219),k*RISE-.136,w+.74,.457,.331)
                    a.block(-90,BRASS,0,d*.5+i*(d*.5+.458),k*RISE-.197,w+.921,.071,.115)
                for j in range(3):
                    t=i*(w*.5-.261-2.146*j)
                    a.block(91,colour,t,-.284,h*.5,.274,.481,h+.529)
                    a.block(-90,BRASS,t,-.558,h*.5,.106,.082,h-.046)
            if low:
                for j in range(b.levels):
                    a.block(-91,colour,0,.0,j*RISE-.11,w,.257,.326)
        b.front.put(a,k=11 if low else 10,flag=int(low),hard=not low)

def station_clock(p,i,h=5.641):
    a=Shape()
    a.pole(91,SHUT,(0.,-.13,0.),(0.,.061,0.),1.886,n=36)
    a.pole(-96,MARBLE,(0.,-.166,0.),(0.,-.124,0.),1.766,n=36)
    for j in range(60):
        angle=j*pi/30.
        x,z=sin(angle),cos(angle)
        r0=1.347 if not j%5 else 1.524
        a.strut(-91,SEAL,(r0*x,-.181,r0*z),(1.67*x,-.181,1.67*z),.06 if j%5 else .119,.03)
    p.put(a,z=h)
    for j in (0,1):
        arm=Shape()
        length=1.083+j*.398
        arm.block(-91,VARNISH if not j else DARK,0.,0.,length*.404,.113-.026*j,.058,length*1.236)
        arm.pole(-91,BRASS,(0,-.068,0),(0,.068,0),.151,n=12)
        motion(p,3040+i*2+j,lambda:arm,0.,-.227-.095*j,h,1.,7+j,547.)

def benches(p,x,y,n,rows=2,v=0):
    for j in range(rows):
        q=p.shift(x,y+1.747*j)
        for i in range(n):make(q,'bent',(i-.5*(n-1))*.836,.0,0.,var=(v+j)%5)
        if not j:light(q,0,-.54,3.07,'tube')

def terminal(f):
    b=hall(f,31,'harbor',38.81,27.145,2,'station','潮门 · 接驳',u=53.,setback=21.37,roof=True,
        hours=(0,24),shop=True,lightwell=(0,10.271,14.828,7.21),note='大桥 渡轮 车票 旅客 公交 夜班 失物处')
    p=b.front
    crown(b,2,SEAL)
    station_clock(p.shift(0,-.741),0,5.111)
    helpdesk(b,'大桥换乘问询','ticket',1)
    for k,x in enumerate((-14.115,-9.174)):
        for j in range(3):make(p,'locker',x+1.657*(j-1),1.069,pi,var=k)
    for i in (-1.,1.):
        benches(p,11.634*i,10.741,12,4,1 if i>0 else 3)
        for j in range(5):
            make(p,'case',i*18.607,10.27+2.493*j,pi*.5*i,var=j)
        for j in (0,1):dispenser(p,i*(6.435+1.507*j),25.991,0.,v=j+1)
        p.model(('depart',i),lambda:panel(91,SHUT,7.582,1.542,4),i*11.614,6.329,2.218,pi,13)
    for j in range(-3,4):
        if not j:continue
        a=Shape()
        a.block(91,GREY,0.,0.,.543,.433,1.428,1.051)
        a.block(91,DENIM,0.,0.,1.063,.442,1.518,.172)
        a.block(-123,MINT,.0,-.441,1.161,.123,.251,.018)
        a.block(111,GLAZE,0.,-.119,1.368,.147,.772,.541)
        p.put(a,j*1.817,16.653,k=10)
    loop(b)
    p.shot('checkin',.944,16.017,.0,-82,1,hour=15.39)
    r=b.floor(1)
    for i in (-1.,1.):
        for j in range(3):
            dining(r,i*12.91,5.624+j*4.123,people=6,var=j)
            make(r,'planter',i*17.624,5.954+j*4.21,var=j)
            light(r,12.68*i,6.263+j*4.047,3.07,'pendant')
    for i in range(4):rack(r,('books','puzzle','radio','shoes')[i],-14.973+2.817*i,26.15,v=i)
    signal(r,3111,'失物招领台',10.941,20.483,'lost',variant=2)
    r.site(3111,'lost','潮门失物处',11.,18.2,0.,90,extra='失物 招领 调查 行李',floor=1)
    for j in range(5):make(r,'archive',6.+j*2.56,26.45,var=j)
    r.test('upper transit',0,18.82)
    r.shot('waiting balcony',-9.147,6.699,0.,36,-15,hour=10.8)
    t=b.floor(2)
    for i in range(7):
        q=t.shift((i-3)*4.37,8.6)
        make(q,'planter',.0,1.021,k=10,var=i)
        make(q,'bench',.0,-.604,k=10,var=i)
        for side in (-1.,1.):q.put(plank(91,SHUT,4.32,.204,.088),0,1.48*side,3.911)
        for j in range(7):q.put(plank(88,CEDAR,.31,3.797,.158),j*.618-1.886,0,3.979)
        q.put(plank(91,SHUT,.128,.128,3.941),2.054,1.48,1.924)
    route_map(b.node,17.476,-6.168,1)
    path(b.node,.0,-5.26,41.732,10.774,MARBLE)
    for j in range(3):
        x=28.8+7.496*j
        path(b.node,x,12.217,7.457,39.9,ALLEY,106)
        b.node.put(plank(-120,WHITE,.12,28.,.014),x+3.65,14.217,.05)
        b.node.put(plank(-120,AMBER,5.61,.131,.013),x,3.56,.056)
    h=annex(b.node.shift(33.114,40.),3112,'潮门夜班调度室','precast',16.434,12.64,'depot','公交 调度 夜班 休息')
    signal(h.front,h.code,'夜班车次',4.49,3.858,'night')
    deskwork(h.front.shift(-4.5,4.638),7.521,7.76,8)
    pieces(h.front,[('sofa',4.2,11.49),('.tea',4.32,10.42),('planter',6.591,11.521)])
    loop(h)

def quotes(seed,big):
    a=Shape()
    R=9.81 if big else 4.983
    H=2.268 if big else 1.181
    a.block(91,BLACK,0.,0.,0.,R,.155,H)
    for i in range(7 if big else 4):
        n=22 if big else 16
        z=.5*H-.209-i*.274
        for j in range(n):
            x=(j+.5-n*.5)*R/(n+1.)
            value=j*54+i*89+seed*31
            c=(MINT,RED,WHITE,SAFFRON)[value%4]
            a.block(-123,c,x-.031,-.084,z,.049+.099*sin(value*13.88)**2,.011,.029)
            if big:a.block(-123,c,x+.047,-.086,z-.092,.239,.012,.025)
    return a

def ticker(p,x,y,h,k,theta=0.,large=True):
    p.model(('ticker',k%4,large),lambda:quotes(k%4,large),x,y,h,theta,k=13,dry=True)

def dealing(p,x,y,turn,v=0):
    def desks():
        a=Shape()
        for s in (-1.,1.):
            a.block(91,SLATE,s*1.66,.0,.376,.112,1.717,.717)
            a.block(91,AMBER,s*1.837,.0,.649,.08,1.776,.148)
        a.block(87,NUT,.0,.0,.731,3.706,1.893,.078)
        a.block(91,SEAL,0,0,.849,3.42,.157,.266)
        for j in range(2):
            t=j*pi
            for sign in (-1.,1.):
                x=sign*.787;y=(1-j*2)*.249
                a.drum(91,GREY,x,y,.776,.041,.244,7)
                a.block(-91,BLACK,x,y,1.202,1.306,.049,.612)
                a.block(-123,COBALT,x,y*1.127,1.214,1.226,.021,.551)
                a.block(-91,GALV,x,y*2.76,.783,.614,.214,.02)
                for ii in range(12):
                    height=.169+.121*sin(ii*.793+v+x)
                    a.block(-123,MINT if ii%3 else AMBER,x+(ii-5.5)*.091,y*1.19,1.021+height*.5,.051,.012,height)
        return a
    q=p.shift(x,y,theta=turn)
    q.model(('dealing',v%3),desks,k=13,dry=True)
    for s in (-1.,1.):
        for j in (-1.,1.):make(q,'bent',s*.891,1.329*j,0 if j>0 else pi,var=v%5)
    light(q,0,0,3.053,'tube')

def hearing(p,w,d,n):
    x=w*.31
    benches(p,-x,6.6,8,3,3)
    benches(p,x,6.6,8,3,3)
    for s in (-1.,1.):
        q=p.shift(s*x,2.747)
        for i in range(3):
            make(q,'desk',(i-1)*1.778,0,var=n%4)
            make(q,'club',(i-1)*1.778,-.813,pi,var=i)
        q.model(('chamber',n%5),lambda:panel(91,VARNISH,5.877,1.635,n),0.,-2.314,1.611,pi,13)
        light(q,0,0,3.053,'pendant')
        make(p,'planter',s*(w*.5-1.531),4.761,var=n%3)
    p.shot('hearing'+str(n),.0,d*.55,0.,-68.,1,hour=11.5)

def office(b,n):
    # Independent perimeter offices and changing team areas keep the
    # labelled stair centreline open. Dividers finish at the actual walls.
    p=b.floor(n);half=b.width*.5;d=b.depth
    v=(n*41+b.code*17)%247
    public=2.4+.4*sin(v*3.1)
    cut=2.427+.284*cos(v*7.23)
    for sign in (-1.,1.):
        r=int((v+(sign>0)*7)%5)
        gaps=[(4.18+1.126*sin(v),1.839),(d-11.92+.661*sin(v+sign),1.844)]
        if r in (0,3,4):
            divide(p,cut*sign,.15,cut*sign,d-.15,gaps,CREAM,DUSK,glass=r!=3,leaf=int(sign))
        back=d-8.713+1.155*sin(n*1.423+sign)
        x=sign*(half+cut)*.5
        w=half-cut
        q=p.shift(x,.0)
        divide(q,-w*.5,back,w*.5,back,[(.5*w+.531*sin(v),1.94)],MIST,DARK,glass=r%2==1,leaf=1)
        if r==0:
            for i in range(2):
                for j in range(2):writing(q,(j-.5)*w*.489,3.142+i*(back*.419),v+j+i)
            light(q,0,back-2.511,3.071,'lamp')
            for i in range(4):make(q,'archive',(i-1.5)*2.151,back-1.,0.,var=i)
        elif r==1:
            for i in range(2):
                dealing(q,1.13*sin(v+i),4.014+i*(back-8.27),pi*(v%4)*.5,v+i)
                make(q,'planter',.429*w,4.247+i*7.816,var=v%5)
        elif r==2:
            for i in range(3):
                make(q,'meal',.0,back*.5+(i-1)*1.21,pi*.5,var=v%4)
            for s in (-1.,1.):
                for i in range(6):make(q,'club',1.225*s,back*.5+(i-2.5)*1.164,-pi*.5*s,var=i%4)
                make(q,'bookcase',s*w*.391,2.136,pi*.5*s,var=n%5)
            q.model(('report',v%4),lambda:quotes(v,False),.0,.319,1.836,pi,13)
            light(q,0,back*.55,3.052,'pendant')
        elif r==3:
            for j in range(3):make(q,'bookcase',(j-1)*2.41,.843,pi,var=n%4)
            make(q,'drawing',2.811,4.122,-.1,var=n%3)
            make(q,'chair',2.812,4.926,.1,var=n%3)
            lounge(q.shift(.0,back*.41),w*.89,back*.561,v,'bookcase')
        else:
            for i in range(4):
                make(q,'store',w*.423,3.367+i*2.816,pi*.5,var=i%3)
                make(q,'case',-w*.406,4.75+i*2.837,-pi*.5,var=(v+i)%3)
            for s in (-1.,1.):
                make(q,'archive',0,back*.52+1.78*s,pi*.5,var=n%4)
                light(q,w*.24*s,back*.414,3.052,'tube')
        if v%3==1 and sign>0:
            dining(q,3.,back+3.92,var=v%4,seat='bent')
            make(q,'kitchen',-2.468,d-1.,var=n%4)
        else:deskwork(q.shift(0.,back),w,d-back,v,'desk' if v%2 else 'drawing')
    p.test('desk'+str(b.code)+'_'+str(n),0.,public)
    loop(b,n)

def exchange(f):
    b=hall(f,32,'tower',29.62,27.423,16,'finance','证券 · 交易',hours=(7,23),
        note='证券大厅 观景塔 金汇公司 银湾 听证 金融 证券交易所',inner=85,u=46.362,
        setback=24.61,shop=True,roof=True)
    crown(b,0,SHUT)
    p=b.front
    helpdesk(b,'证券大厅开户咨询','trade',1)
    for sign in (-1.,1.):
        x=8.597*sign
        ticker(p,x,.456,2.058,int(sign),pi)
        ticker(p,x,26.934,2.096,2+int(sign))
        for i in range(3):
            for j in range(2):dealing(p,x+5.916*(j-.5),9.138+i*6.461,.0,i+j)
        pieces(p,[('planter',sign*3.4,24.3),('planter',sign*13.432,24.29)])
    loop(b)
    p.shot('exchange',-.913,5.138,.0,55,-5,hour=14.52)
    for i in range(1,14):
        if i==3:
            r=b.floor(i);hearing(r,b.width,b.depth,i)
            r.site(3211,'court','金汇公众听证室',.0,12.6,.0,-90.,floor=i,extra='银湾 台账 产权 证人')
            station(r,3211,'提交证词',.0,12.6,-90.,'court')
            for j in range(2):
                for s in (-1.,1.):
                    writing(r,s*8.219,15.456+6.543*j,7+j)
                    make(r,'bookcase',11.*s,26.62,var=j)
            loop(b,3)
        else:office(b,i)
    t=b.floor(14)
    t.site(3212,'restaurant','云环旋景餐厅',0.,12.263,0.,-90,floor=14,extra='商务 西餐 旋景')
    for j in range(8):
        a=(j+.5)*pi*.25
        x=10.62*cos(a);y=10.821+7.818*sin(a)
        dining(t,x,y,a,'dine',var=j%4)
        light(t,x,y,3.046,'pendant')
    signal(t,3212,'云环午餐',-7.612,22.845,'meal',variant=1)
    make(t,'kitchen',9.571,26.399,var=1)
    loop(b,14)
    t=b.floor(15)
    t.site(3213,'club','金汇顶层俱乐部',0.,13.,0.,90,floor=15,extra='银湾家族 会所 钢琴酒廊')
    t.put(upright(3),-7.669,2.216,.0,pi,k=13,dry=True)
    for j in (-1,1):
        for n in range(2):lounge(t.shift(j*8.477,5.32+10.349*n),10.381,8.832,7+n+int(j),'bookcase' if j<0 else 'screen')
        for i in range(3):rack(t,'spirits',j*(5.226+i*2.461),26.382,v=i)
    loop(b,15);spa(b)
    r=b.floor(16)
    r.site(3214,'terrace','金汇远眺台',0.,12.93,.0,90,floor=16,extra='楼顶 泳池 瞭望')
    station(r,3214,'眺望长汐',.0,12.93,90.,'panorama')
    r.shot('financial',6.554,4.184,.0,-81.,-28.,hour=16.87)
    b.front.shot('tall',38.211,-47.392,10.14,128,12,hour=16.82)
    f.pack('Stock')


def amphitheatre(q,v):
    s=Shape();w=18.222
    s.block(112,VARNISH,0,2.276,.087,w,3.72,.154)
    s.block(91,BLACK,0,.22,2.861,10.647,.203,4.881)
    s.block(-96,MARBLE,0,.338,2.841,10.129,.045,4.417)
    for i in range(10):
        x=(i-4.5)*1.061
        y=3.981+.517*sin(i*1.471)
        s.drum(-91,COBALT,x,.41,1.421,.048,y-1.421)
        s.block(-96,TEAL,x,.437,y,.777,.057,.172)
    s.block(87,NUT,2.435,2.413,.774,1.349,.715,1.327)
    s.pole(-91,SHUT,(2.153,2.234,1.45),(2.35,2.548,1.729),.018)
    for j in range(10):
        z=(j+1)*.143;y=4.91+1.258*j
        s.block(81,BASE,.0,y,z*.5,w,1.259,z)
        for sign in (-1.,1.):
            s.block(87,ASH,sign*4.643,y-.435,z+.729,7.211,.384,.054)
            for k in (-1.,0.,1.):s.block(91,DARK,sign*4.643+3.093*k,y-.45,z+.367,.061,.274,.719)
            for i in range(8):make(q,'bent',sign*(1.64+i*.857),y+.153,0.,z,var=(j//3)%3)
        q.test('row'+str(v)+'_'+str(j),.0,y,z)
    q.put(s,k=13,dry=True)
    for x in (-6.,0.,6.):
        for y in (4.,10.,16.):light(q,x,y,6.253,'tube')
    q.shot('tiers'+str(v),.0,16.425,1.43,-86.,-5,hour=15.695)
    q.shot('student'+str(v),-6.88,2.154,.177,61,2,hour=10.787)

def campus(f):
    b=hall(f,33,'school',33.813,30.813,4,'school','讲堂 · 书院',u=42.81,inner=112,lightwell=(0.,10.981,19.1,18.711),
        hours=(6,23),note='书店 讲座 大学 自习室 书院 图书馆')
    p=b.front
    # Keep a second path from the entrance to the stairs around the raked
    # seating. Sign in from the side entrance of the auditorium.
    amphitheatre(p.shift(y=20.096,theta=pi),33)
    signal(p,b.code,'教务办公室',12.61,4.279,'study')
    for s in (-1.,1.):
        for j in range(7):make(p,'locker',s*16.073,7.182+j*2.513,s*pi*.5,var=j%4)
        for j in (1,2):make(p,'bench',s*10.229,4.829+6.112*j,s*pi*.5,var=j)
        p.checkpath('university'+str(s),[(0.,1.563,.0),(11.881*s,1.563,.0),(11.881*s,2.21,.0),
                                          (9.937*s,2.21,.0),(9.937*s,7.568,.0),(11.881*s,7.568,0.),
                                          (11.881*s,21.781,0.),(0.,21.781,0.)])
    for t in range(1,4):
        q=b.floor(t)
        for s in (-1,1):
            x=13.167*s
            if t==1:
                for j in range(3):
                    writing(q,x,5.093+j*5.825,7+j)
                    make(q,'planter',15.679*s,5.281+j*5.616,var=j)
            elif t==2:
                for j in range(5):
                    make(q,'bookcase',s*16.076,3.87+j*3.,pi*.5*s,var=j%3)
                    make(q,'desk',s*11.287,3.87+j*3.,pi*.5*s,var=j%3)
                    make(q,'bent',s*12.144,3.87+j*3.,-pi*.5*s,var=2)
            else:
                for j in range(3):
                    dining(q,x,4.339+j*5.,var=j,people=4)
                    make(q,'supply',16.16*s,4.779+5.*j,s*pi*.5,var=j+2)
            for j in (5.,10.5,16.):light(q,x,j,3.061,'lamp')
            if t<=2:
                deskwork(q.shift(9.*s,22.2),11.256,8.188,33+t*3)
            else:
                lounge(q.shift(9.*s,21.736),11.71,8.769,4+int(s))
            q.checkpath('deck'+str(t)+str(s),[(0.,21.,0.),(14.57*s,21.,0.),(14.57*s,3.122,0.)])
        q.shot('balcony'+str(t),-10.692,5.862,0.,37.,-19.,hour=14.15)
    r=b.node.shift(40.,0.)
    a=annex(r,3311,'长汐图书馆','modern',24.6,24.348,'library','阅读 自习 阅览 儿童借阅',4,False,inner=112)
    walk(r,11.41)
    for i in range(4):
        z=a.floor(i)
        if not i:helpdesk(a,'借阅台','books',-1)
        for j in range(4):
            x=4.117+j*2.13
            for n in range(3 if i==0 else 5):
                y=14.742-n*2.48
                make(z,'bookcase',x,y,pi*.5,var=(i+j)%3)
        for j in range(3):
            y=8.941+j*5.384
            if i==3:
                lounge(z.shift(-7.1,y-2.286),8.976,5.34,33+i+j)
            elif i==2:
                make(z,'drawing',-7.374,y,pi*.5,var=j)
                make(z,'bent',-8.143,y,-pi*.5,var=j)
                make(z,'case',-4.473,y,pi*.5,var=i)
            else:dining(z,-7.518+1.172*cos(i+j),y,var=3)
            light(z,7.646,y-1.763,3.06,'tube')
            light(z,-7.613,y,3.044,'lamp')
        if i:
            pieces(z,[('sofa',-6.736,2.463,2),('planter',-3.351,1.892),('flowers',-9.531,2.078)])
        make(z,'desk',6.876,23.451,var=i)
        make(z,'chair',6.676,22.617,pi,var=i)
        loop(a,i)
    block=b.node.shift(30.,43.665)
    s=annex(block,3312,'书院研讨楼','ochre',27.13,15.48,'school','教室 讲师室 教务',2,False,inner=112)
    for j in range(2):
        z=s.floor(j)
        for side in (-1.,1.):
            x=side*2.572
            divide(z,x,.0,x,15.38,[(4.729,1.684)],CREAM,SEAL,glass=True,leaf=int(-side))
            lecture(z,side*8.042,.0,10.17,14.93,33120+2*j+int(side>0))
        loop(s,j)
    path(b.node,2.,38.,91.,4.18,CREAM,99)
    b.node.shot('library',19.348,-12.411,4.23,47,6,hour=15.427)

def scanner():
    a=Shape()
    a.block(81,TEAL,0,.36,.316,2.297,1.737,.62)
    # The ring is open from both sides, with a patient tray along its axis.
    n=34
    for i in range(n):
        u=2*pi*i/n
        c=TEAL if i in (8,9,17,25,26,33) else MIST
        a.strut(91,c,(1.192*cos(u),0,1.37+1.192*sin(u)),
            (1.192*cos(u+.185),0,1.37+1.192*sin(u+.185)),1.313,.557,(cos(u),.0,sin(u)))
        a.pole(-123,SKY,(.941*cos(u),-.686,1.37+.941*sin(u)),(.941*cos(u+.185),-.686,1.37+.941*sin(u+.185)),.014,n=5)
    a.block(91,GALV,0,-1.863,.401,.633,1.236,.783)
    a.block(91,MIST,.0,-1.283,.849,.891,3.591,.155)
    a.block(-97,WHITE,.0,-1.34,.987,.772,3.156,.119)
    a.block(-97,ICE,.0,-.332,1.096,.619,.474,.194)
    a.block(91,WHITE,1.196,-.941,1.87,.961,.329,.656)
    a.block(-123,TEAL,1.196,-1.124,1.866,.766,.038,.426)
    return a

def hospital_bed(n):
    a=Shape()
    a.block(91,WHITE,0.,.0,.476,1.141,2.27,.138)
    a.block(97,ICE,0,.0,.634,1.111,2.242,.181)
    a.block(-97,(WHITE,ICE,GLACIER,MINT)[n%4],.0,-.273,.778,1.129,1.527,.125)
    a.block(-97,PAPER,.0,.789,.777,.942,.536,.133)
    for t in (-1.,1.):
        a.block(91,MIST,0.,1.11*t,.765,1.134,.115,.733)
        for s in (-1.,1.):
            a.drum(91,GALV,.49*s,.98*t,.108,.053,.429,8)
            a.pole(114,BLACK,(.425*s,.98*t,.098),(.549*s,.98*t,.098),.098,n=10)
        for j in range(5):a.drum(91,GALV,.588*t,.327*j-.602,.47,.019,.511)
        a.block(91,GREY,.588*t,0,.988,.045,1.562,.069)
    a.drum(91,GALV,.822,.815,.0,.028,2.381,8)
    a.block(91,GALV,.822,.815,2.361,.496,.048,.031)
    a.block(-111,ICE,1.,.814,2.087,.145,.101,.357)
    a.pole(-91,MIST,(1.,.814,1.901),(.493,.519,.946),.008)
    a.block(-91,SEAL,-.973,.913,1.496,.61,.256,.572)
    a.block(-123,TEAL,-.973,.77,1.531,.52,.024,.383)
    for j in range(10):
        z=1.529+.119*sin(j*3.912)
        a.block(-123,MINT,-1.173+j*.043,.749,z,.021,.012,.083)
    return a

def beds(p,side,x,y,count,n):
    for j in range(count):
        z=y+j*4.27
        v=(j+n)%4
        p.model(('ward',v),lambda:hospital_bed(v),x,z,0,-pi*.5*side,13,dry=True)
        make(p,'bent',x-1.763*side,z+1.261,pi*.5*side,var=v)
        if j:make(p,'curtain',x,z-2.21,var=v)
        light(p,x,z,3.048,'tube')
        p.test('cot'+str(n)+'_'+str(j),x-2.136*side,z)
    p.shot('inpatient'+str(n),x-side*3.6,y-1.855,.0,90-36*side,-9,hour=12.76)

def medicine(f):
    b=hall(f,34,'modern',33.931,27.151,4,'hospital','急诊 · 门诊',u=48.,setback=26.11,shop=True,
        note='分诊 住院 体检 药房 社区医院',hours=(0,24),inner=85)
    p=b.front
    helpdesk(b,'社区医院分诊','triage',1)
    safety(p,2.184,.268,pi)
    for i in range(3):rack(p,'flask',7.611+i*3.39,9.41,v=i)
    signal(p,3411,'处方与药材',9.357,19.631,'pharmacy',variant=4)
    p.site(3411,'pharmacy','榕庭门诊药房',9.355,18.323,.0,90,extra='购药 处方 药品')
    for j in range(3):make(p,'store',7.64+j*3.191,26.414,var=j)
    benches(p,-8.267,6.712,8,3,1)
    for j in range(3):
        p.model('gurney',lambda:basket(1),-12.934,15.784+3.01*j,k=13)
        make(p,'locker',-5.811+j*1.633,26.417,var=j)
    loop(b)
    for i in range(1,4):
        q=b.floor(i)
        for sign in (-1.,1.):
            x=sign*3.731
            divide(q,x,.162,x,26.91,[(5.411,2.016),(15.443,2.141),(21.573,1.872)],WHITE,TEAL,glass=True,leaf=int(-sign))
            if i==1:
                q.model('imaging',scanner,sign*10.326,8.13,k=13,dry=True)
                deskwork(q.shift(sign*9.871,12.167),10.891,6.871,35+int(sign))
                divide(q,min(x,sign*16.922),11.381,max(x,sign*16.922),11.381,[(5.713,2.075)],ICE,GALV,leaf=1)
                make(q,'supply',sign*15.541,5.718,sign*pi*.5,var=1)
                light(q,sign*11.,6.827,3.057,'tube')
                q.shot('ct'+str(int(sign)),sign*5.26,4.659,.0,38. if sign>0 else 142.,-8,hour=13.)
            else:
                beds(q,sign,sign*14.571,3.582+.341*(i%2),4 if i==2 else 3,34*100+int(sign)+i*10)
                if i==3:
                    for j in range(3):make(q,'club',sign*(11.216+j*1.367),16.786,var=j)
                    make(q,'meal',sign*12.71,15.68,var=1)
                    detail(q,'screen',sign*11.82,19.227,pi)
                pieces(q,[('bench',sign*7.619,8.356,sign,i),('flowers',sign*7.621,12.03,sign,i)])
            if (i+sign)%2:
                washroom(q.shift(sign*10.183,19.811),11.746,6.983)
            else:
                writing(q,sign*9.526,23.65,i)
                pieces(q,[('.sink',sign*15.179,26.427),('locker',sign*12.429,26.452)])
            safety(q,sign*3.449,10.422,sign*pi*.5)
        light(q,0,6.833,3.041,'tube')
        light(q,0,14.726,3.041,'tube')
        loop(b,i)
    a=Shape()
    a.block(91,TEAL,.0,0.,3.149,19.711,9.81,.262)
    a.block(91,WHITE,.0,-4.817,3.821,19.94,.524,1.183)
    for side in (-1.,1.):
        for j in (-2.335,1.76):a.drum(91,TEAL,8.579*side,j,-.125,.232,3.26)
        a.block(-123,RED,8.555*side,-5.1,3.795,.901,.064,.254)
        a.block(-123,RED,8.555*side,-5.1,3.795,.267,.064,.855)
    a.block(-123,MINT,0,-5.1,3.806,9.419,.067,.216)
    b.node.put(a,y=-5.108)
    path(b.node,0,-7.,32.,14.064,MIST)
    path(b.node,34.,14.431,25.114,54.,ALLEY,106)
    b.node.shot('ambulance',15.,-17.541,0.,139,12,hour=17.63)
    r=annex(b.node.shift(37.,49.),3412,'榕庭康复中心','hall',24.61,17.761,'clinic','康复 水疗 训练')
    signal(r.front,r.code,'水疗登记',7.843,4.662,'warm',variant=3)
    pool(r.front.shift(-6.45,6.771),7.813,9.783,True)
    for j in range(3):
        make(r.front,'bench',8.325,9.413+j*2.913,var=j)
        light(r.front,7.129,9.166+j*2.917,3.018,'lamp')
    safety(r.front,2.644,17.461)
    loop(r)
    f.pack('Campus')

def main(f):
    terminal(f)
    exchange(f)
    campus(f)
    medicine(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Civic'))

