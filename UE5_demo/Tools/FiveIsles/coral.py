"""Coconut Sound. The two land approaches, the pearl shallows and the
storm watch have separate trades, visitor paths and water-facing equipment.
The operating wharves at Coconut and Reef are built with their ferry roads.
"""
from polders import *
from houses import shade,sunbed,pool
from summits import mast


BAY=srgb('2c6976')
BEACH=srgb('dbceaf')
FIBRE=srgb('b18b51')
INK=srgb('263941')
PINK=srgb('c57278')
CORAL=srgb('d16a50')
MOSS=srgb('5c7255')

def life_ring(c=ORANGE):
    a=Shape()
    for j in range(28):
        t=j*pi/14;u=t+pi/14
        tint=CHALK if j%7<2 else c
        a.pole(97,tint,(.414*cos(t),0,.414*sin(t)),(.414*cos(u),0,.414*sin(u)),.096,n=9)
        a.strut(-96,BEACH,(.548*cos(t),.027,.548*sin(t)),(.548*cos(u),.027,.548*sin(u)),.014)
    for j in range(4):
        t=pi/28+j*pi*.5
        a.strut(-96,CHALK,(.289*cos(t),.0,.289*sin(t)),(.575*cos(t),.0,.575*sin(t)),.024)
    return a

def bollard():
    a=Shape()
    a.block(91,BASE,.0,.0,.063,.51,.489,.126)
    a.drum(91,ALLEY,.0,.0,.126,.167,.383,15)
    a.drum(91,CHALK,.0,.0,.478,.259,.122,16)
    for x in (-.175,.175):
        for y in (-.167,.167):a.drum(91,BASE,x,y,.126,.032,.036,6)
    return a

def rope(p,x,y,v,size=1.,z=0.):
    def coil():
        a=Shape()
        for j in range(65):
            def track(j):
                u=j*.628
                r=.226+.037*(j%10)*.047+.091*sin(j*.124)
                return (r*cos(u),r*sin(u),.033+j*.006)
            a.pole(93,ASH if v else FIBRE,track(j),track(j+1),.027,n=7)
        a.pole(93,CEDAR,track(0),(.626,-.383,.017),.025,n=7)
        return a
    p.model(('hemp',int(v)),coil,x,y,z,k=13,size=(size,)*3)

def arrive(f):
    b=hall(f,41,'pier',32.124,25.696,2,'terminal','客汽联运 · 渡运',u=39.584,shop=True,inner=112,
        note='早市 椰渡码头 售票 行李 联运 客运站',hours=(4,24))
    p=b.front
    signal(p,4110,'椰渡班期和候船',-9.341,6.743,'ferry',variant=5)
    p.model('lifering',life_ring,9.954,.327,1.581,pi,k=10)
    p.model('lifering',life_ring,-9.954,.327,1.581,pi,k=10)
    dispenser(p,15.372,4.264,pi*.5,4)
    for i in range(3):make(p,'locker',6.197+i*2.,3.728,pi,var=i)
    for s in (-1.,1.):
        for j in range(4):
            x=s*(4.831+2.938*j)
            make(p,'bench',x,10.346,pi,var=j)
            make(p,'bench',x,11.464,var=1)
            make(p,'bench',x,16.37,var=2)
            light(p,x,13.254,3.045,'tube')
        safety(p,s*15.591,20.44,s*pi*.5,3)
        for j in range(3):make(p,'supply',s*(3.521+2.23*j),24.773,var=j)
        route_map(p,s*11.251,25.367,2+int(s))
    loop(b)
    r=b.floor(1)
    for s in (-1,1):
        divide(r,2.313*s,10.818,15.91*s,10.818,[(5.761,1.65)],BAY,ASH,glass=True,leaf=s)
        for j in range(3):
            x=s*(4.574+j*4.213)
            dining(r,x,5.732,var=j,people=4,seat='bent')
            writing(r,x,13.653,j)
            pieces(r,[('archive',x,19.311),('bookcase',x,24.377)])
            light(r,x,6.321,3.061,'pendant')
        r.checkpath('dispatch'+str(s),[(.0,8.816,0.),(8.077*s,8.816,0.),(8.077*s,12.374,0.)])
    loop(b,1)
    q=b.node.shift(37.919,11.84)
    path(q,0.,.0,33.742,40.171,c=MEADOW,m=88)
    for i in range(2):
        y=-13.24+i*20.872
        for j in range(5):
            x=(j-2)*6.348
            trading(q,x,y,j+3*i)
            rack(q,'fish',x,y+4.651,pi,v=i+j,z=.049)
            make(q,'basket',x+2.143,y+3.268,var=j,k=10)
        station(q,4110,'椰渡清晨鱼市',.0,y-1.635,90.,'food',i+1,(0.,y+1.474))
        q.checkpath('dawn', [(-16.,y+2.471,.047),(16.,y+2.471,.047)])
    q.shot('fishmarket',12.664,-19.741,2.837,123,-11,hour=6.477)

def pearltray(v):
    a=Shape()
    a.block(87,CASK,.0,.0,.346,1.751,1.113,.692)
    a.block(97,(FELT,INK,PLUM)[v],.0,.0,.697,1.679,1.06,.027)
    for j in range(3):
        c=(CHALK,PINK,SKY)[(v+j)%3]
        r=.167+j*.065
        for i in range(32):
            t=i*pi/16.
            a.globe(-89,tone(c,.846+.148*sin(i*2.4)),(.07+.0+r*1.652*sin(t),r*cos(t),.749),.022+j*.005,n=8,rows=4)
        a.block(-90,BRASS,.07,r,.752,.086,.041,.02)
    for x in (-.844,.844):
        for y in (-.524,.524):a.block(90,BRASS,x,y,.928,.039,.041,.478)
    a.block(111,SKY,.0,.0,1.171,1.762,1.091,.024)
    a.block(111,SKY,.0,-.533,.928,1.705,.021,.433)
    a.block(-96,PAPER,-.632,-.282,.716,.219,.109,.009,-.184)
    return a

def pearls(f):
    b=hall(f,42,'tropic',24.483,19.46,2,'works','珍珠 · 细工',u=34.277,shop=True,
        note='贝珠 育珠 设计 修补 珍珠项链 珠宝')
    p=b.front
    helpdesk(b,'珍珠评估与寄卖','trade')
    for s in (-1,1):
        for j in range(3):
            x=(4.811+j*2.921)*s
            p.model(('jewel',j),lambda:pearltray(j),x,8.96,k=13,dry=True)
            light(p,x,8.938,3.096,'pendant')
            p.model(('jewel',(j+1)%3),lambda:pearltray((j+1)%3),x,13.78,k=13,dry=True)
            rack(p,'jewel',x,18.694,v=j)
    loop(b)
    p.shot('pearl',3.99,7.71,-.274,61,-16,hour=10.41)
    r=b.floor(1)
    for s in (-1,1):
        divide(r,s*2.346,.131,s*2.346,11.,[(4.166,1.73)],SAND,TEAL,glass=True,leaf=-s)
        for j in range(2):
            for t in range(3):
                x=s*(5.091+j*4.111)
                y=2.4+t*4.73
                pieces(r,[('drawing',x,y,0,j),('bent',x,y-1.142,2,t)])
                light(r,x,y,3.061,'tube')
            make(r,'case',x,17.74,var=j)
        r.checkpath('lapidary',[(0.,4.304,0.),(7.373*s,4.304,0.)])
    loop(b,1)
    t=b.node.shift(38.35,22.636)
    pond(t,40.812,50.919)
    path(t,.0,.0,3.63,52.273,c=ASH,m=87,h=.263)
    for side in (-1.,1.):
        for row in range(4):
            p0=t.shift(10.585*side,12.128*row-19.52)
            path(p0,.0,.0,18.169,2.627,c=CEDAR,m=88,h=.251)
            for x in range(-3,4):
                g=Shape()
                for y in (-1.,1.):
                    g.drum(86,NUT,.0,y*1.258,-.763,.136,1.563,10)
                    g.drum(93,SAND,.0,y*1.258,.607,.156,.111,11)
                for j in range(5):
                    y=1.847+j*1.297
                    g.drum(91,BASE,0.,y,.231,.331,.412,12)
                    g.drum(96,AMBER,0.,y,.583,.347,.094,15)
                    for h in range(4):
                        a=h*.086+.261
                        g.drum(-91,TEAL,0.,y,a,.339,.017,11)
                p0.model('pearl-drum',lambda:g,2.613*x,0.,k=10)
            p0.checkpath('pearldock',[(-7.,0.,.251),(7.,0.,.251)])
    t.checkpath('pier42',[(0.,-26.,.263),(0.,26.,.263)])
    t.shot('shells',.0,-22.915,.311,51,-11,hour=15.353)

def government(f):
    b=hall(f,43,'terra',35.773,28.239,4,'hall','镇公所 · 值班',u=43.334,shop=True,roof=True,inner=85,
        note='居民服务 议事厅 镇史 公共图书馆 社区街道',hours=(7,21))
    p=b.front
    helpdesk(b,'榕港民政窗口','report',1)
    for s in (-1,1):
        station(p,4310,'榕港公共告示',s*10.992,9.246,0 if s>0 else 180,'info',2+s)
        route_map(p,s*14.868,9.21,s+2,13,s*pi*.5)
        for i in range(3):
            x=(5.442+3.739*i)*s
            make(p,'bench',x,13.28,pi,var=2)
            make(p,'bench',x,16.199,pi,var=2)
            rack(p,'books',x,23.227,v=i)
            light(p,x,14.713,3.062,'lamp')
        safety(p,17.07*s,6.676,s*pi*.5)
        p.checkpath('council',[(0.,9.311,.0),(11.21*s,9.311,.0)])
    loop(b)
    r=b.floor(1)
    for s in (-1,1):
        for j in range(3):
            x=(4.522+j*4.575)*s
            writing(r,x,4.266,j+1)
            make(r,'chair',x,3.143,pi,var=j)
            writing(r,x,9.041,j)
            make(r,'chair',x,7.682,pi,var=j)
            make(r,'archive',x,14.052,var=j)
        divide(r,2.242*s,16.839,s*17.77,16.839,[(6.694,1.843)],CHALK,BAY,glass=True,leaf=s)
        lounge(r.shift(s*9.417,17.033),13.27,10.931,7+s,'screen' if s>0 else 'hearth')
    loop(b,1)
    r=b.floor(2)
    for s in (-1,1):
        for j in range(4):
            x=s*(4.143+j*3.827)
            for i in range(6):
                a=Shape()
                a.block(87,CASK,0,0,.412,3.146,.514,.824)
                a.block(87,ASH,0.,-.053,.877,3.241,.622,.093)
                for u in (-.734,.734):
                    a.pole(91,ALLEY,(u,.0,.919),(u,-.107,1.218),.019,n=6)
                    a.block(-91,SEAL,u,-.113,1.223,.081,.133,.054)
                    a.block(-96,PAPER,u,-.317,.766,.393,.03,.14)
                    make(r,'bent',x+u,5.149+i*2.316,0.,var=j)
                r.model('parliament',lambda:a,x,4.262+2.316*i,k=13,dry=True)
                if i%2==0:light(r,x,5.248+2.316*i,3.081,'tube')
            make(r,'supply',x,24.769,var=3)
    r.put(plank(87,NUT,21.661,2.053,.312),0.,1.496,.118,k=13)
    pieces(r.shift(z=.274),[('desk',2.623,1.708,2,4),('desk',.0,1.708,2,5),('desk',-2.623,1.708,2,6)])
    r.shot('council',.0,17.29,0.,-91,-7,hour=17.2)
    r.checkpath('house',[(0.,b.wy-4.,0.),(0.,3.431,0.)])
    r=b.floor(3)
    for s in (-1,1):
        for i in range(3):
            for j in range(5):make(r,'bookcase',s*(4.339+i*3.941),1.951+j*1.256,pi*.5,var=j)
        for j in range(3):
            for k in range(2):dining(r,s*(5.286+j*4.526),12.43+k*6.836,seat='school',var=k,people=4)
        for i in range(4):make(r,'club',(5.136+3.032*i)*s,25.192,var=i)
    loop(b,3)
    t=b.floor(4)
    for s in (-1,1):
        for i in range(5):
            x=(3.817+i*2.83)*s
            make(t,'planter',x,1.787,var=i,k=10)
            make(t,'bench',x,6.174,var=7,k=10)
    q=b.node.shift(38.254,11.981)
    t=annex(q,4311,'镇史馆','row',20.847,24.325,'museum','早期榕港').front
    walk(q,17.)
    for s in (-1,1):
        for i in range(3):
            t.model(('hull',i),lambda:dinghy((PINK,TEAL,CHALK)[i]),5.762*s,5.33+i*7.129,.637,.371*s,k=10)
            t.put(plank(81,BASE,5.887,3.041,.611),5.762*s,5.33+i*7.129,.303,.371*s)
            route_map(t,9.974*s,5.33+i*7.129,i,13,s*pi*.5)
    t.checkpath('history',[(0.,1.117,0.),(0.,21.,0.)])
    t.shot('history',.0,10.534,.0,26,-6,hour=16.312)
def sail(a,base,top,corner,c,reef=False):
    # Warped sail with a belly in the leeward direction and a stitched
    # seam at each reef. Both faces follow the curvature of the canvas.
    b,h,k=map(lambda x:np.array(x,float),(base,top,corner))
    extra=np.cross(h-b,k-b)
    extra/=np.linalg.norm(extra)
    def point(t,s):
        return (b*(1.-s)+k*s)*(1.-t)+t*h+extra*max(.0,1.-t)**.65*.47*sin(s*pi)
    for i in range(8):
        for j in range(6):
            lo=i/8;hi=(i+1)/8
            v=[point(lo,j/6),point(lo,(j+1)/6),point(hi,(j+1)/6)]
            if i<7:v.append(point(hi,j/6))
            tone0=RED if reef and i in (2,3) else tone(c,1.02-.082*(j%2))
            a.face(-96,tone0,v)
            a.face(-96,tone0,v[::-1])
            a.strut(-96,CHALK,v[0],v[1],.015)
        a.strut(-87,WHITE,point(lo,0.),point(hi,0.),.043)
        a.strut(-87,WHITE,point(lo,1.),point(hi,1.),.041)

def cutter(v=0):
    c=(WHITE,CORAL,TEAL,SEAL,SKY)[v%5]
    a=dinghy(c)
    a.drum(91,GREY,.931,.0,.28,.07,6.282,12)
    a.pole(91,GALV,(.92,0.,1.424),(-2.354,.0,1.323),.052,n=9)
    sail(a,(.849,.0,1.512),(.874,.0,6.503),(-2.186,.0,1.439),CHALK if v%2==0 else SKY,v%3==0)
    sail(a,(1.118,.0,1.737),(1.086,.0,5.772),(2.44,.0,1.02),c)
    for s in (-1.,1.):
        a.pole(-91,MIST,(.922,s*.005,5.886),(-.028,s*.68,.574),.017,n=6)
        a.block(96,ORANGE,-.49,s*.67,.395,.391,.161,.297)
    a.pole(-91,BASE,(2.514,.0,.803),(.936,0.,6.462),.015,n=6)
    return a

def canoe(v):
    a=dinghy((AMBER,BAY,RED)[v%3])
    a.block(87,FIBRE,0.,.0,.123,4.618,.503,.068)
    a.block(91,TEAL,-2.341,.0,.471,.071,.5,.73)
    return a

def sailing(f):
    b=hall(f,44,'pier',26.237,20.663,2,'school','月沙湾 · 帆校',u=36.42,inner=112,
        note='学帆船 装备 浮具 赛会 训练 航海课')
    p=b.front
    helpdesk(b,'申请帆校练习','boat')
    for s in (-1.,1.):
        for i in range(2):
            x=s*(4.763+i*5.144)
            p.model(('dinghy',i),lambda:canoe(i),x,10.835,.427,pi*.54,10,dry=True)
            for y in (9.863,11.837):p.put(plank(86,NUT,1.833,.235,.581),x,y,.231)
            light(p,x,10.643,3.068,'tube')
            rope(p,x,14.634,i,1.4)
        p.model('ring',life_ring,s*11.877,.327,1.611,pi,10)
        rack(p,'uniform',s*8.565,19.733,v=2)
    loop(b)
    r=b.floor(1)
    for s in (-1.,1.):
        divide(r,s*2.296,.206,s*2.296,20.471,[(9.142,1.94)],ICE,NUT,glass=True,leaf=-s)
        t=r.shift(s*7.662)
        if s>0:lecture(t,0.,.49,9.449,8.541,440)
        else:
            for i in range(3):writing(t,-2.857+i*2.922,3.919,i)
            make(t,'shelf',2.851,6.89,var=1)
        for i in range(2):dining(t,0.,12.146+i*4.893,seat='school',var=i)
        route_map(t,0.,20.322,3,13)
        r.checkpath('sails',[(0.,9.331,.0),(7.681*s,9.331,0.)])
    loop(b,1)
    q=b.node.shift(42.11,12.098)
    path(q,0.,0.,40.56,41.151,c=FIBRE,m=87)
    for i in range(4):
        x=i*9.654-14.63
        for j in (0,1):
            y=-9.322+j*19.216
            q.model(('cutter',i),lambda:cutter(i),x,y,.554,pi*.66,k=10)
            for h in (-1.,1.):
                q.put(plank(87,NUT,1.433,.537,.636),x-.482*h,y+.75*h,.291,.471)
            rope(q,x+1.876,y,i%2,1.41,.056)
        q.shot('yard44'+str(i),x+3.64,-13.272,.728,118,11,hour=17.431)
        q.checkpath('training',[(x+3.91,-16.,.044),(x+3.91,16.,.044)])
    station(q,4410,'训练船索具检查',-11.348,-9.342,168.,'boat',1)

def yacht(v,small=False):
    a=Shape()
    def width(t):return min(2.17,.08+2.142*(sin(pi*(.719*t+.281))**.752))
    # Short flat stern, spoon bow, continuous rubbing strake and deck.
    def step(t,s,z,shrink=1.):
        return ((t-.5)*14.63,s*width(t)*shrink,z+.512*t**4)
    d=17 if not small else 8
    for i in range(d):
        t=i/d;r=(i+1)/d
        for s in (-1.,1.):
            for lo,hi,a0,a1,col in ((-.51,.31,.583,.893,BAY),(.31,.57,.893,.946,RED if v else SEAL),
                                  (.57,1.387,.946,1.,MARBLE)):
                pt=[step(t,s,lo,a0),step(r,s,lo,a0),step(r,s,hi,a1),step(t,s,hi,a1)]
                a.face(121,col,pt);a.face(121,col,pt[::-1])
            a.strut(91,BRASS,step(t,s,1.387),step(r,s,1.387),.094)
            a.strut(91,GALV,step(t,s,2.246),step(r,s,2.246),.054)
            a.strut(91,GALV,step(t,s,1.378),step(t,s,2.246),.042)
        pts=[step(t,-1.,1.387),step(r,-1.,1.387),step(r,1.,1.387),step(t,1.,1.387)]
        a.face(87,ASH,pts);a.face(87,ASH,pts[::-1])
    a.block(91,CHALK,-7.252,.0,.812,.166,3.353,1.061)
    a.block(87,FIBRE,-7.699,.0,.788,1.034,3.62,.19)
    a.block(91,MARBLE,-1.111,0.,2.172,6.619,2.898,1.61)
    a.block(91,INK,-1.191,0.,3.042,6.291,2.965,.783)
    a.block(91,CHALK,-1.145,.0,3.514,6.798,3.271,.203)
    a.block(87,CHALK,-2.162,.0,3.979,3.613,2.715,.758)
    a.block(91,SEAL,-2.148,.0,4.638,3.47,2.47,.741)
    a.block(91,MARBLE,-2.125,.0,5.134,3.983,2.826,.246)
    a.drum(91,CHALK,-2.226,0.,5.146,.192,1.736,10)
    a.block(91,GALV,-2.226,.0,6.819,.199,1.889,.293)
    a.globe(91,WHITE,(-3.073,.0,5.863),.657,n=12,rows=8)
    if not small:
        for s in (-1.,1.):
            for i in range(5):
                x=i*1.244-3.829
                a.block(91,CHALK,x,1.478*s,3.049,.094,.164,.862)
                a.pole(-111,TEAL,(x,1.433*s,2.083),(x,1.473*s,2.083),.213,n=16)
            a.block(91,CHALK,-5.498,s*1.428,1.663,1.354,.679,.56)
            loft(a,97,MARBLE,3.281,s*.683,1.572,1.965,1.023,.21,.082)
            for h in (.0,.4,.8):a.block(91,WHITE,-6.429,s*1.731,1.368+h,.773,.178,.19)
    return a

def white(f):
    b=hall(f,45,'villa',31.841,23.814,3,'club','白帆 · 会员厅',u=43.281,inner=85,roof=True,
        note='白帆 游艇 码头 船主 装备 会员 船务')
    p=b.front
    helpdesk(b,'白帆会籍与系泊','boat',1)
    q=b.node.shift(44.896,12.291)
    path(q,0.,.0,38.773,42.783,c=BEACH,m=85)
    for j in (0,1):
        x=-8.97+j*18.265
        q.pair(yacht(j),yacht(j,True),x,.0,2.219,pi*.58)
        for i in range(4):
            q.put(plank(81,BASE,3.664,1.131,2.151),x+(1.5-i)*.832,(i-1.5)*3.312,1.048,.251)
        rope(q,x,9.134,j,1.57,.048)
        q.checkpath('slip',[(x+4.87,-14.,.044),(x+4.87,9.,.044)])
    q.shot('cradle',14.19,-14.461,.0,127,8,hour=14.83)
    for s in (-1,1):
        x=s*8.823
        showtable(p,'lounge',x,10.754,.0 if s>0 else pi,3)
        showtable(p,'green',x+2.196*s,17.373,.0,1)
        make(p,'palm',14.586*s,22.39,var=3)
        rack(p,'uniform',13.675*s,6.496,pi*.5*s,v=3)
        route_map(p,6.183*s,23.51,s+2,13)
    loop(b)
    for i in (1,2):
        r=b.floor(i)
        for s in (-1,1):
            x=8.923*s
            if i==1:
                for j in range(3):
                    make(r,'meal',x,7.281+j*1.558,0.,var=3)
                    make(r,'club',x-1.638,7.381+j*1.516,pi*.5,var=j)
                    make(r,'club',x+1.638,7.381+j*1.516,-pi*.5,var=j)
                route_map(r,x,.29,3,13,pi)
                make(r,'bench',x,2.151,pi,var=3)
                divider=s*2.751
                divide(r,divider,1.,divider,14.271,[(4.683,1.639)],CHALK,BRASS,glass=True,leaf=-s)
                for j in range(4):make(r,'bookcase',s*(4.299+j*2.941),19.631,var=j)
            else:
                for j in range(3):dining(r,x,4.74+j*6.382,var=2+j,seat='bent',people=4)
                for j in range(3):rack(r,'spirits',s*(4.664+j*3.663),22.763,v=j)
                make(r,'palm',13.098*s,11.317,var=1)
        loop(b,i)
    roof=b.floor(3)
    pool(roof.shift(-6.926,8.761),9.617,12.355)
    for dx in (5.,9.,12.996):
        for y in (3.16,8.39,13.928):
            roof.model(('deck',int(dx)),lambda:sunbed(int(dx)),dx,y,k=10)
            if dx==9.:roof.model('shade',lambda:shade(3),dx-1.491,y+.844,k=10)
    roof.shot('yachtpool',.0,15.731,.15,-133,-6,hour=17.606)
    station(roof,b.code,'游艇会池畔吧',2.214,12.774,19.,'food',1)
def cylinder(v=0):
    a=Shape()
    tint=(AMBER,GALV,TEAL,RED)[v%4]
    a.lathe(91,tint,(0.,0.,.018),[(.111,.0),(.161,.071),(.161,.846),(.123,.917),(.044,.951)],17)
    a.drum(91,BASE,0.,0.,.938,.038,.118,9)
    a.drum(-91,BLACK,.0,.0,.211,.174,.113,16)
    a.drum(-91,BLACK,.0,.0,.639,.174,.119,16)
    a.pole(91,BRASS,(-.081,0.,1.054),(.102,.0,1.054),.04,n=8)
    a.pole(91,BLACK,(.087,.0,1.054),(.146,0.,1.054),.062,n=10)
    for j in range(11):
        def lead(k):
            t=k*.146*pi
            return (-.184+.137*cos(t),.0,.688+.383*sin(t))
        a.pole(-91,BLACK,lead(j),lead(j+1),.016,n=6)
    return a

def chamber():
    a=Shape()
    for s in (-1,1):a.block(91,BASE,1.817*s,0.,.247,.618,2.44,.494)
    a.pole(91,GALV,(-2.882,0.,1.617),(2.882,.0,1.617),1.226,n=32)
    for sign in (-1.,1.):
        a.pole(91,CHALK,(2.861*sign,.0,1.617),(3.337*sign,.0,1.617),1.26,.857,n=24)
        a.pole(91,BAY,(3.306*sign,.0,1.617),(3.489*sign,.0,1.617),.92,.883,n=20)
        a.pole(91,BLACK,(3.466*sign,.0,1.617),(3.493*sign,.0,1.617),.614,.523,n=23)
    for i in range(4):
        x=(i-1.5)*1.369
        a.pole(91,BRASS,(x,-1.159,1.642),(x,-1.312,1.642),.261,n=18)
        a.pole(111,SEAL,(x,-1.291,1.642),(x,-1.347,1.642),.203,n=22)
        a.pole(91,BASE,(x-.72,.0,1.617),(x-.57,.0,1.617),1.26,n=32)
        for j in range(8):
            t=j*pi*.25
            a.pole(-91,CHALK,(x+.232*cos(t),-1.282,1.642+.232*sin(t)),(x+.232*cos(t),-1.322,1.642+.232*sin(t)),.018,n=6)
    return a

def reef(f):
    b=hall(f,46,'shell',29.491,19.432,1,'school','青礁 · 潜水与急救',u=37.125,setback=19.983,
        note='潜水 装具 水肺 减压 医务室 教练 训练池')
    p=b.front
    helpdesk(b,'潜水训练申请','dive',1)
    for s in (-1,1):
        x=s*7.843
        divide(p,s*1.782,7.733,s*14.537,7.733,[(4.,1.639)],BAY,BRASS,glass=True,leaf=s)
        p.checkpath('reef'+str(s),[(0.,6.329,0.),(5.786*s,6.329,0.),(5.786*s,11.51,0.)])
        make(p,'locker',s*13.826,3.329,pi*.5*s,var=2)
        light(p,x,11.336,3.066,'tube')
        p.model('ring',life_ring,2.361*s,.336,1.588,pi,10)
        if s<0:
            for j in range(4):
                for i in range(6):p.model(('tank',j),lambda:cylinder(j),-3.154-j*2.551-i*.419,16.68,k=13,dry=True)
                p.put(plank(91,BASE,2.411,.211,.987),-4.203-j*2.551,16.999,.422,k=13)
                make(p,'locker',-4.618-j*2.381,18.763,var=j)
            make(p,'repair',-11.279,11.334,var=3)
            station(p,b.code,'气瓶检查与充气',-8.466,15.299,90.,'dive',1)
            p.shot('air',-6.227,14.186,-.352,133,-15,hour=12.24)
        else:
            p.model('chamber',chamber,8.198,15.848,k=10)
            make(p,'desk',12.656,12.275,-pi*.5,var=2)
            safety(p,4.237,18.81,.0,2)
            station(p,b.code,'减压舱接诊',8.973,13.696,90.,'health',2)
            p.shot('pressure',4.14,11.473,.0,43,-6,hour=15.724)
    loop(b)
    t=b.node.shift(40.48,22.62)
    path(t,.0,.0,36.181,42.422,c=MIST,m=85)
    pool(t.shift(0.,0.,.046),20.42,26.334)
    for i in (-1,1):
        for j in range(6):
            y=(j-2.5)*6.23
            t.model(('seat',j%3),lambda:sunbed(j%3),14.675*i,y,.053,i*pi*.5,10)
            t.model(('shade',j%3),lambda:shade(j%3),14.675*i,y+1.516,.059,i*pi*.5,10)
    t.shot('freedive',6.113,-15.669,.171,101,-8,hour=14.3)

def lantern(v):
    a=Shape()
    a.drum(91,BRASS,0.,0.,-.974,.217,1.994,19)
    for i in range(16):
        z=-.773+i*.104
        r=.708+.139*cos(z*1.93)
        a.drum(111,ICE,.0,.0,z,r,.082,22,r-.035)
    a.drum(-123,(LAMP,WHITE,SKY)[v],.0,.0,-.659,.621,1.348,22)
    a.pole(91,BRASS,(.029,.0,.0),(.911,.0,.0),.581,.731,n=25)
    a.pole(-123,(LAMP,WHITE,SKY)[v],(.913,0.,0.),(.963,.0,.0),.66,n=26)
    for z in (-.9,.936):a.drum(91,ALLEY,.0,.0,z,.979,.087,22)
    return a

def landfall(q,variant=0,rot=2.42):
    a=Shape();tint=(RED,BAY,SEAL)[variant]
    a.drum(91,CHALK,0.,.0,.0,2.332,1.13,24)
    a.drum(91,tint,.0,.0,1.11,2.463,.187,24)
    for j in range(12):
        t=j*pi/6
        a.drum(91,BASE,2.235*sin(t),2.235*cos(t),1.283,.076,2.734,7)
    a.drum(91,tint,.0,.0,3.848,2.47,.193,24)
    a.pole(91,tint,(.0,.0,4.016),(.0,.0,5.273),2.46,.467,n=24)
    a.drum(91,BRASS,.0,.0,5.162,.109,1.229,11)
    a.globe(91,GALV,(.0,.0,5.84),.195,n=11)
    q.pair(a,a)
    motion(q,3150+variant,lambda:lantern(variant),.0,.0,2.518,rot,2,1061.)

def lighthouse(f):
    b=hall(f,47,'weather',12.768,14.673,8,'tower','望潮灯塔 · 守望',u=68.728,setback=25.133,roof=True,
        note='海崖 灯塔 信标 海洋观测 守塔人 游览台',hours=(0,24))
    p=b.front
    signal(p,b.code,'查询海况',-3.856,3.997,'weather',variant=4)
    make(p,'bench',3.287,1.911,pi,var=3)
    p.model('ring',life_ring,3.426,.282,1.583,pi,10)
    safety(p,5.918,6.532,pi*.5)
    loop(b)
    for i in range(1,b.levels):
        r=b.floor(i)
        if i in (1,2,6):
            for s in (-1,1):
                x=4.144*s
                supplies(r,5.624*s,4.42,4,1,s*pi*.5,('locker','case') if i!=2 else ('shelf','supply'))
                make(r,'repair' if i!=2 else 'desk',x,2.919,var=i)
                light(r,x,4.442,3.026,'tube')
        elif i in (3,4):
            for s in (-1,1):
                x=4.031*s
                if s<0:
                    make(r,'cot',x,2.437,var=3)
                    make(r,'locker',x,5.839,var=i)
                    make(r,'case',x,10.381,var=i)
                else:
                    make(r,'kitchen',x,.757,pi,var=1)
                    dining(r,x,4.566,var=i,people=2)
                    make(r,'bench',x,10.626,var=3)
                light(r,x,4.74,3.047)
        elif i==5:
            for s in (-1,1):
                r.model('lantern',lambda:lantern(2),s*3.619,3.261,1.491,k=13,dry=True)
                r.put(plank(91,BASE,1.826,1.742,.657),s*3.619,3.261,.296,k=13)
                route_map(r,s*3.891,14.4,2,13)
        else:
            for s in (-1,1):
                writing(r,s*3.641,4.277,7+s)
                make(r,'bookcase',s*4.418,11.116,var=4)
                route_map(r,s*3.874,.329,3,13,pi)
            station(r,4710,'值班日志',-3.42,2.677,90.,'survey',1)
        loop(b,i)
    roof=b.floor(8)
    landfall(roof.shift(0.,3.269))
    for s in (-1,1):
        telephoto(roof,s*5.24,4.67,s*1.53)
        roof.checkpath('lamp',[(0.,7.014,0.),(s*3.953,7.014,0.),(s*3.953,2.781,0.)])
    roof.shot('lighthouse',-4.617,1.736,.0,36,7,hour=19.434)
    roof.shot('watch',5.716,7.53,.0,4,-16,hour=13.416)
    b.front.shot('signal',-42.666,-42.673,.0,46,19,hour=18.842)
    q=b.node.shift(-35.282,0.)
    r=annex(q,4711,'望潮海洋观测所','slate',19.438,16.33,'lab','海流 海温').front
    walk(q,17.2)
    lecture(r,-4.682,.481,8.751,10.143,470)
    route_map(r,5.316,16.,1,13)
    writing(r,4.912,4.384,3)
    for j in range(3):make(r,'repair',4.422,7.921+j*2.874,var=j)
    r.checkpath('ocean',[(.0,1.215,0.),(.0,14.574,0.)])

def main(f):
    arrive(f);pearls(f);government(f)
    f.pack('Town')
    sailing(f);white(f);reef(f);lighthouse(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Coral'))
