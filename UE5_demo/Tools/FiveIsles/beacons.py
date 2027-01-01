"""Workplaces on the two northern chains. The navigation lamp, settling
basins, sea fog collector and air strip belong to different settlements.
The high island is an optical field camp and has no military road.
"""
from bight import *
from summits import dome, vane

RUSTIC=srgb('864831')
MISTLE=srgb('556a67')
COIL=srgb('ad693c')
OBSIDIAN=srgb('272a27')
OTTER=srgb('674c3a')

def plotters(p,w,d,night=False):
    """Inclined chart table. Chart, dividers, compass and route string."""
    a=Shape()
    for s in (-1,1):
        for t in (-1,1):
            a.block(87,CEDAR,(w*.5-.122)*s,(d*.5-.089)*t,.437,.109,.109,.873+t*.074)
    a.block(87,NUT,0.,.0,.817,w,d,.099)
    a.block(-96,SEAL if night else BEACH,0.,0.,.873,w-.161,d-.12,.017)
    for i in range(-4,5):
        a.block(-91,BASE,w*.085*i,.0,.885,.009,d-.161,.004)
        a.block(-91,BASE,.0,d*.087*i,.885,w-.198,.011,.003)
    for i,(x,y,r) in enumerate([(-.271,-.158,.108),(-.223,.169,.154),(.064,.123,.036),(.224,-.171,.067),(.32,.046,.025)]):
        a.drum(-96,OLIVE if not night else SKY,w*x,d*y,.888,d*r,.007,9)
    points=[(-.43,-.25),(-.16,-.071),(.141,-.016),(.212,.139),(.349,.241)]
    for (x,y),(xx,yy) in zip(points,points[1:]):
        a.strut(-91,RED,(x*w,y*d,.901),(xx*w,yy*d,.901),.014)
        a.drum(-91,BRASS,x*w,y*d,.898,.028,.053,7)
    a.drum(91,BASE,w*.272,-d*.273,.9,.171,.068,21)
    a.drum(91,WHITE,w*.272,-d*.273,.967,.143,.014,19)
    a.strut(-91,RED,(w*.272-.063,-d*.273-.109,.991),(w*.272+.063,-d*.273+.109,.991),.016)
    for t in (-.133,.105):a.strut(91,BRASS,(-w*.429,.0,.921),(-w*.323,t,.921),.018)
    p.put(a,k=13,dry=True)

def pilots(f):
    b=hall(f,58,'slate',17.486,19.172,5,'tower','暮角 · 远海引航',u=45.16,setback=20.171,
        roof=True,hours=(0,24),note='引航台 航海图 船舶识别 引航瞭望 轮班')
    p=b.front
    helpdesk(b,'引航通报','weather')
    for s in (-1,1):
        supplies(p,s*7.934,10.386,4,3,s*pi*.5,('locker','case','shelf'))
        for j in range(2):
            make(p,'bench',s*4.817,10.44+j*2.378,pi,var=j+1)
        p.model('pilot-ring',life_ring,s*3.917,.291,1.735,pi,13)
    loop(b)
    for i in range(1,5):
        t=b.floor(i)
        if i==1:
            for s in (-1.,1.):
                divide(t,s*1.961,.132,s*1.961,18.996,[(6.237,1.7)],trim=NUT,leaf=s)
                for j in range(3):
                    x=s*5.18;y=2.71+6.129*j
                    make(t,'bunks',x,y,-s*pi*.5,var=j)
                    make(t,'locker',s*7.614,y+1.632,s*pi*.5,var=j)
                    make(t,'coat',s*2.622,y-1.013,-s*pi*.5,var=j)
                t.checkpath('pilotbunk',[(.0,6.368,.0),(s*4.87,6.368,.0)])
        elif i==2:
            supplies(t,-7.727,9.118,5,4,-pi*.5,('case','shelf'))
            for j in range(3):
                dining(t,4.689,3.423+j*5.198,var=j,seat='bent')
                make(t,'kitchen',-4.968,2.299+j*4.745,var=j)
            light(t,4.716,6.232,3.059,'pendant')
        elif i==3:
            for s in (-1,1):
                for j in range(3):
                    plotters(t.shift(s*5.169,3.382+j*5.441),3.551,1.547,j==1)
                    make(t,'stool',s*5.141,4.543+j*5.441,var=3)
                supplies(t,7.896*s,8.112,5,2,s*pi*.5,('archive','bookcase'))
            station(t,5810,'海图订正簿',-3.611,7.223,122.,'study',1)
            t.shot('skerry',-3.634,7.416,.0,130,-18,hour=12.36)
        else:
            for s in (-1,1):
                writing(t,4.571*s,3.269,2)
                for j in range(3):
                    telephoto(t,6.746*s,7.318+4.572*j,s*pi*.5)
                route_map(t,s*5.587,18.498,3,13)
            station(t,5810,'暮角海上能见度',-4.584,5.807,-90.,'weather',2)
        for s in (-1.,1.):light(t,s*5.611,8.146,3.069)
        loop(b,i)
    roof=b.floor(5)
    landfall(roof.shift(0.,6.184),1,1.329)
    for s in (-1.,1.):
        telephoto(roof,s*6.931,5.348,s*1.71)
        roof.checkpath('pilots',[(0.,10.932,.0),(s*5.345,10.932,.0),(s*5.345,2.21,.0)])
    roof.shot('pilotlamp',6.583,11.189,.0,-143.,4,hour=18.875)
    r=b.node.shift(35.844,1.614)
    h=annex(r,5811,'潮表与瞭望宿舍','timber',20.842,17.656,'home','引航宿舍 轮班休息')
    walk(r,17.614)
    apartment(h,0,581,('bath','bunks'),'rent')
    q=b.node.shift(-22.434,13.423)
    mast(q,0.,0.,23.128,rotor=3170)
    r.shot('westernchain',26.,-15.,7.,147,5,hour=16.629)

def rotor_copper():
    # Axis X with a visible laminated armature between end plates.
    a=Shape()
    a.pole(91,BASE,(-2.971,.0,.0),(2.971,.0,.0),.143,n=17)
    a.pole(91,COIL,(-1.654,.0,.0),(1.654,.0,.0),.752,n=30)
    for j in range(19):
        y=.725*sin(j*pi*2/19.);z=.725*cos(j*pi*2/19.)
        a.pole(91,ORANGE,(-1.613,y,z),(1.613,y,z),.078,n=7)
    for x in (-1.554,-.994,.997,1.538):
        a.pole(91,ALLEY,(x-.065,.0,.0),(x+.065,.0,.0),.844,n=24)
    for s in (-1,1):
        x=s*1.734
        for j in range(8):
            a.strut(91,GALV,(x,0.,0.),(x,.648*sin(j*.785),.648*cos(j*.785)),.103)
    return a


def motor_mount():
    a=Shape()
    a.block(81,GREY,.0,.0,.119,6.525,2.687,.267)
    for s in (-1,1):
        x=s*2.417
        a.block(91,SEAL,x,.0,.598,.677,2.134,.903)
        a.pole(91,SEAL,(x-.34,0.,1.269),(x+.34,0.,1.269),.574,n=22)
        for t in (-1.,1.):
            a.block(91,ALLEY,x,t*.969,.481,1.085,.175,.61)
            a.drum(91,BRASS,x,t*.976,.769,.079,.126,6)
            a.drum(91,AMBER,x,t*.976,.902,.099,.075,12)
        a.drum(91,COIL,x,.0,1.776,.102,.222,13)
    a.block(91,SEAL,.0,-1.176,.978,1.74,.317,.843)
    for i in range(-2,3):
        a.drum(91,ORANGE if i==2 else ALLEY,i*.286,-1.174,1.396,.081,.039,11)
        a.drum(-123,AMBER if i==2 else MINT,i*.286,-1.174,1.434,.057,.014,11)
    return a

def stacks(q,count=2,height=38.2):
    for i in range(count):
        a=Shape();far=Shape()
        h=height-3.421*i
        bands=[(.0,2.44),(.107,2.416),(.132,2.091),(.931,1.493),(.944,1.584),(.988,1.589),(1.,1.677)]
        for obj,n in ((a,31),(far,13)):
            for j,((z,r),(z1,r1)) in enumerate(zip(bands,bands[1:])):
                obj.pole(80 if j<5 else 91,RUSTIC if j<4 else ALLEY,(.0,.0,z*h-.17),(.0,.0,z1*h),r,r1,n=n)
            obj.drum(91,OBSIDIAN,.0,.0,h,1.348,.035,n)
        for j in range(9):
            f=.186+j*.089
            a.drum(-91,BASE,.0,.0,f*h,2.09-(f-.132)*.74+.058,.131,28)
        for j in range(2):
            a.drum(91,GALV,0.,0.,(.746+.121*j)*h,1.676-.112*j,.891,29)
        for s in (-1,1):
            a.strut(-91,ALLEY,(s*.283,-2.696,.0),(s*.283,-1.916,h),.056)
            a.drum(-91,WHITE,s*1.58,0.,h,.044,.379,9)
            a.globe(-123,RED,(s*1.58,.0,h+.385),.097)
        for z in np.arange(.413,h,.439):
            a.block(-91,BASE,.0,-2.696+z*.78/h,z,.627,.05,.046)
        q.pair(a,far,i*9.431)
        q.parcel(i*9.431,.0,6.68,6.68)

def generator(f):
    b=hall(f,59,'loft',34.754,31.79,2,'plant','汽笛 · 循环电机',u=42.697,inner=81,
        lightwell=(7.641,13.561,12.554,12.814),note='老电厂 工业遗产 蒸汽 电机修复 参观')
    p=b.front
    for i in range(3):
        x=7.582 if i<2 else 10.712
        y=10.341+i*5.549
        p.model('stator',motor_mount,x,y,k=13,dry=True)
        motion(p,3171,rotor_copper,x,y,1.269,v=16. if i!=2 else 3.5,mode=0,reach=77.)
    for j in range(3):
        z=1.034+j*.383
        pipe=Shape()
        pipe.pole(91,(RUSTIC,ALLEY,SKY)[j],(16.466,.482,z),(16.466,30.953,z),.138,n=12)
        for y in (3.,9.,15.,21.,27.):
            pipe.pole(91,BASE,(16.466,y,z),(16.466,y+.146,z),.177,n=10)
        p.put(pipe,k=13,dry=True)
    signal(p,5910,'发电工艺手册',-6.229,4.129,'study',variant=1)
    for i in range(4):
        for j in range(2):
            x=-6.91-j*6.28;y=10.261+i*5.878
            make(p,'repair',x,y,var=j)
            make(p,'stool',x+.531,y-.92,var=i)
            reel=Shape()
            for z in (.075,.372,.669):
                reel.drum(91,COIL,0.,0.,z,.571,.251,18,.22)
                reel.drum(91,ALLEY,0.,0.,z-.041,.622,.052,18,.218)
            p.model('copper',lambda:reel,x-2.076,y,k=13,dry=True)
            light(p,x,y,3.051,'tube')
    p.checkpath('motor',[(.0,7.714,.0),(7.516,7.714,.0),(14.934,7.714,.0),(14.934,24.213,.0)])
    station(p,5910,'石砧修复工位',-6.941,12.344,-90.,'repair',1)
    station(p,5910,'一号线圈通电',7.583,8.223,90.,'survey',2)
    p.shot('armature',3.554,7.178,.0,42,-9,hour=13.68)
    loop(b)
    t=b.floor(1)
    for j in range(5):
        y=4.113+j*5.88
        writing(t,-7.138,y,j)
        writing(t,-13.142,y,j+1)
        supplies(t,-16.126,y,2,2,-pi*.5,('shelf','archive'))
        route_map(t,16.688,y,j,13,pi*.5)
    t.checkpath('gantry',[(.0,5.944,.0),(15.263,5.944,.0),(15.263,21.111,.0),(.0,21.111,.0)])
    t.shot('turbinehall',15.459,8.417,.0,136,-22,hour=14.16)
    loop(b,1)
    stacks(b.node.shift(-14.376,39.568))
    q=b.node.shift(37.68,1.732)
    m=annex(q,5911,'石砧变配电值班室','rust',18.65,17.84,'utility','电气 轮班 维护')
    walk(q,14.733)
    for s in (-1,1):
        for i in range(3):
            make(m.front,'archive',s*7.628,3.469+i*5.196,s*pi*.5,var=i)
            writing(m.front,s*4.033,4.118+i*4.684,1)
    loop(m)
    b.node.shot('stacks',-44.923,-27.934,5.967,54,12,hour=16.9)

def otter(wet):
    a=Shape()
    def fur(c,x,y,z,w,h):
        # Short overlapping cross-sections shape the swimmer and raised head.
        n=12
        a.lathe(97,c,(x,y,z),[(w*max(0.,1.-t*t)**.5,t*h) for t in np.linspace(-.998,.998,n)],n)
    a.pole(97,OTTER,(0.,.136,.225),(0.,-.248,.277),.144,.123,n=15)
    a.pole(97,OTTER,(0.,.136,.225),(.104,.432,.181),.144,.057,n=13)
    a.pole(97,OTTER,(.104,.432,.181),(.26,.668,.146),.057,.014,n=11)
    z=.472 if wet else .633
    a.pole(97,OTTER,(.0,-.214,.278),(.0,-.391,z),.125,.098,n=15)
    fur(OTTER,0.,-.406,z,.135,.125)
    fur(BEACH,0.,-.499,z-.024,.081,.065)
    for s in (-1.,1.):
        a.globe(97,OTTER,(.113*s,-.368,z+.065),.044,n=8)
        a.globe(91,BLACK,(.062*s,-.51,z+.035),.021,n=8)
        for j in range(3):a.strut(-97,PAPER,(.043*s,-.554,z-.043),(.169*s,-.522,z-.07+.032*j),.004)
        for y in (-.126,.206):
            a.pole(97,OTTER,(.092*s,y,.235),(.163*s,y-.033,.068),.066,.046,n=9)
            a.pole(97,OBSIDIAN,(.161*s,y-.114,.061),(.162*s,y+.024,.067),.047,n=9)
    a.globe(91,OBSIDIAN,(.0,-.589,z-.01),.03,n=9)
    return a


def rescue_bins():
    g=Shape()
    g.block(91,SKY,.0,.0,.446,1.241,.698,.822)
    g.block(91,WHITE,.0,-.344,.439,1.142,.051,.732)
    for j in range(-6,7):
        g.block(-91,ALLEY,j*.081,-.379,.441,.035,.042,.562)
    g.block(91,ALLEY,.0,-.408,.488,1.099,.029,.056)
    g.block(91,BASE,.0,.0,.954,.416,.087,.074)
    for s in (-1,1):g.block(91,BASE,s*.183,.0,.884,.057,.087,.142)
    return g

def refuge(f):
    b=hall(f,60,'pine',24.145,19.68,1,'clinic','海貂湾 · 水獭救护',u=42.18,note='急救 幼崽 兽医 海貂 保护站 观察池')
    p=b.front
    helpdesk(b,'海岸救援登记','medical',1)
    divide(p,-11.93,8.786,11.93,8.786,[(5.624,1.72),(11.93,1.615),(18.236,1.72)],
        colour=MINT,trim=SEAL,glass=True,leaf=1)
    for s in (-1,1):
        for i in range(3):
            x=s*(3.721+i*2.979)
            p.model('ironbox',rescue_bins,x,18.374,k=13,dry=True)
            make(p,'wash',x,15.284,var=i)
            light(p,x,14.793,3.074,'tube')
            if s<0:
                make(p,'bench',x,4.17,var=3)
                p.model(('seal',i),lambda:otter(False),x-.3,4.171,.468,.64,13,dry=True,hard=False)
        supplies(p,11.351*s,13.236,3,2,s*pi*.5,('locker','case','shelf'))
        p.checkpath('vet',[(.0,6.869,.0),(s*6.306,6.869,.0),(s*6.306,13.411,.0)])
        p.model(('rescue',s),lambda:life_ring(ORANGE if s<0 else SKY),s*4.119,.231,1.845,pi,13)
    loop(b)
    p.shot('clinic',2.932,10.636,.0,39,-3,hour=11.37)
    a=b.node.shift(41.241,15.)
    path(a,0.,.0,40.194,31.842,m=87,c=ASH)
    for s in (-1,1):
        q=a.shift(s*9.215)
        pond(q,13.416,22.128)
        for i in range(6):
            x=s*(1.162*cos(2*i)+.738)
            y=-8.477+i*3.173
            q.model(('reed',i%2),lambda:reedbank(i%2),s*5.747,y,.141,1.784+i*.314,10,hard=False)
            if i%3:
                q.model('pup',lambda:otter(True),x,y,-.132,1.73*i,10,hard=False)
            else:
                a1=Shape()
                a1.pole(86,NUT,(-1.824,0.,.307),(1.824,.0,.307),.286,n=12)
                q.model('log',lambda:a1,x,y,k=10)
                q.model('mother',lambda:otter(False),x-.462,y,.536,.72*i,10)
        wall(a,s*16.45,0.,.218,23.187,.867,ASH,87)
        for j in range(2):
            make(a,'bench',s*18.24,-3.241+j*7.114,s*pi*.5,k=10)
        for j in range(4):
            q.model('white',egret,s*4.447,-8.722+j*5.47,.064,pi*.413*j,10,hard=False)
    walk(a,13.491,start=15.614,lift=-.021)
    a.checkpath('pools',[(.0,-18.,.046),(.0,13.673,.046),(18.,13.673,.046)])
    a.site(6011,'reserve','恢复池步道',0.,-13.71,.043,90.,extra='栈道 海湾 保护站')
    station(a,6011,'水獭康复观察',-1.355,-8.374,164.,'survey')
    a.shot('otters',-2.04,-10.391,.061,154,-14,hour=10.231)

def marker(v):
    a=Shape()
    c=(RED,MOSS,ORANGE,SEAL,AMBER,WHITE)[v%6]
    a.lathe(91,c,(.0,.0,.0),[(.473,.0),(.817,.241),(.824,.431),(.576,.634),(.429,.714)],23)
    a.drum(91,WHITE,.0,.0,.224,.831,.096,25)
    a.drum(91,ALLEY,.0,.0,.012,.504,.147,17)
    for i in range(3):
        u=pi*2.*i/3
        a.strut(91,c,(.491*cos(u),.491*sin(u),.562),(.181*cos(u),.181*sin(u),1.879),.067)
        a.strut(91,c,(.181*cos(u),.181*sin(u),1.834),(.32*cos(u+2.094),.32*sin(u+2.094),1.373),.052)
    a.drum(91,c,0.,.0,1.781,.307,.091,14)
    a.drum(-123,AMBER if v%2 else MINT,0.,0.,1.872,.148,.23,15)
    a.drum(91,ALLEY,.0,.0,2.101,.214,.053,14)
    a.pole(91,BASE,(.0,.0,2.154),(.0,.0,2.478),.022,n=6)
    if v%2:a.pole(91,c,(.0,.0,2.36),(.0,.0,2.672),.22,.017,n=12)
    else:a.block(91,c,.0,.0,2.501,.321,.348,.33)
    return a

def buoys(f):
    b=hall(f,61,'harbor',25.37,22.176,1,'works','海铃 · 浮光航标',u=44.342,setback=17.921,
           note='航标 浮灯 维护 车间 船用灯')
    p=b.front
    signal(p,6110,'浮灯号谱',6.081,4.871,'study')
    for s in (-1,1):
        for j in range(3):
            x=s*(3.338+j*3.527)
            for i in range(3):
                v=(i*3+j+2*s)%6
                y=9.121+i*4.853
                if s<0:
                    make(p,'repair',x,y,var=v)
                    p.model(('beacon',v),lambda:marker(v),x+.235,y,.819,k=13,dry=True,hard=False,size=(.361,.361,.361))
                    make(p,'stool',x,y+.863,var=v)
                else:p.model(('beacon',v),lambda:marker(v),x,y,k=13,dry=True)
                if i!=1:light(p,x,y,3.072,'tube')
            rope(p,x,20.924,j%2,1.21)
    make(p,'desk',-6.048,3.543,var=2)
    p.model('brass',lambda:marker(4),-9.266,2.297,k=13,dry=True)
    p.model('ring',life_ring,-5.342,.36,1.533,pi,13)
    p.checkpath('fitting',[(-10.744,6.818,.0),(11.234,6.818,.0)])
    loop(b)
    p.shot('float',1.481,6.576,0.,43,-6,hour=18.498)
    q=b.node.shift(35.887,16.187)
    path(q,0.,0.,35.113,34.113,ASH,81)
    for i in range(5):
        for j in range(5):
            k=(2*i+j)%6
            q.model(('beacon',k),lambda:marker(k),i*3.829-14.261,-12.587+j*4.314,k=10)
    stacks(q.shift(12.176,11.37),1,18.336)
    motion(q,3152,lambda:lantern(2),12.176,11.37,20.689,3.17,2,821.)
    a=Shape()
    for i in range(6):
        u=i*pi/3.
        a.drum(91,MOSS,1.407*cos(u),1.407*sin(u),18.226,.084,3.932,10)
    a.pole(91,SEAL,(.0,.0,22.093),(.0,.0,23.179),1.724,.193,n=19)
    q.pair(a,a,12.176,11.37)
    # The landing crosses the street paving on a very shallow bevel.
    walk(q.shift(6.171),5.678,start=16.62,lift=-.031)
    from flights import ramp
    approach=Shape()
    # East sidewalk outer edge is local -24.033 here, 11.6 cm above
    # datum. Overlap it by 54 cm at the full height of the paving.
    ramp(approach,81,GREY,3.89,-24.573,.137,-22.231,.022,.157)
    q.put(approach,x=6.171)
    q.checkpath('floatyard',[(6.171,-24.,.052),(6.171,11.392,.052)])
    q.shot('lampyard',8.641,-12.863,.05,126,-4,hour=18.83)


def knapsack(v):
    a=Shape()
    c=(FOREST,SKY,AMBER,BASE,COIL)[v%5]
    a.block(97,c,.0,.0,.316,.449,.292,.589)
    a.block(97,tone(c,.77),.0,-.169,.228,.392,.121,.271)
    a.block(-97,SEAL,.0,-.231,.262,.398,.017,.027)
    a.pole(97,c,(-.198,0.,.557),(.198,.0,.557),.126,n=15)
    for s in (-1,1):
        a.pole(97,SLATE,(s*.131,.111,.083),(s*.131,.197,.326),.021,n=7)
        a.pole(97,SLATE,(s*.131,.197,.326),(s*.131,.119,.591),.021,n=7)
        a.block(-97,ALLEY,s*.126,-.145,.487,.041,.037,.237)
        a.block(-91,GALV,s*.126,-.169,.438,.052,.013,.048)
    a.block(-96,CHALK,.0,-.15,.497,.147,.013,.077)
    return a

def pass_shed(f):
    b=hall(f,62,'station',25.72,18.173,1,'terminal','砾港 · 北段渡运',u=43.917,setback=21.648,shop=True,
        note='海员登记 船员轮休 渡运 航海物资 候船 补给')
    p=b.front
    signal(p,6210,'渡运咨询',-6.416,5.314,'info',variant=4)
    # A staffed return counter backs onto a secure dispatch room.
    # Return through the west end of the screen, away from the clerk.
    # Both directions of the 102-degree swing leave the service lane free.
    divide(p,-12.626,7.785,-1.884,7.785,[(3.247,1.656)],SEAL,MINT,glass=True,leaf=1)
    p.checkpath('dispatch', [(-9.379,6.342,0.),(-9.379,9.044,0.)])
    divide(p,-1.884,7.786,-1.884,18.024,[(4.516,1.684)],CHALK,SHUT,leaf=-1)
    for x in (-10.748,-6.945,-3.451):
        rack(p,'flask',x,16.348,v=2)
        writing(p,x,10.414,2)
    p.checkpath('consign',[(0.,12.302,.0),(-8.384,12.302,.0)])
    for j in range(3):
        x=3.581+j*3.241
        for i in range(3):
            y=7.461+3.246*i
            make(p,'bench',x,y,var=j+1)
            if (i+2*j)%3==0:p.model(('pack',i+j),lambda:knapsack(i+j),x+.54,y,.458,.362,13,dry=True)
        light(p,x,8.513,3.066,'tube')
        route_map(p,x,1.161,j,13,pi)
    dispenser(p,11.928,4.629,pi*.5,v=0)
    rack(p,'bread',4.464,16.667,v=2)
    rack(p,'milk',8.477,16.667,v=2)
    station(p,6210,'行李自取柜',6.563,15.945,90.,'supplies',1)
    p.checkpath('ferry',[(.0,5.101,.0),(10.343,5.101,.0)])
    p.shot('departure',.0,14.547,.0,-58,-6,hour=14.4)
    loop(b)
    q=b.node.shift(36.972,2.738)
    r=annex(q,6211,'通宵航材补给','brick',22.951,18.122,'store','船灯 绳具 冷藏食品 海员物资')
    walk(q,17.601)
    m=r.front
    signal(m,6211,'补给仓取件',6.377,3.985,'supplies',variant=2)
    checkout(m,-6.201,3.84,v=3,staff=False)
    station(m,6211,'海员点心',-6.201,2.60,90.,'food',1,(-6.201,4.915))
    for s in (-1,1):
        for j in range(3):
            y=8.088+j*3.781
            for i in range(3):
                x=s*(3.861+i*2.723)
                goods_name=(('fruit','bread','milk','flask') if s<0 else ('optic','radio','shoes','uniform'))[(j+i)%4]
                rack(m,goods_name,x,y,v=i+j)
            light(m,5.927*s,y,3.084,'tube')
            m.checkpath('cargo',[(.0,y-1.737,.0),(s*9.047,y-1.737,.0)])
    loop(r)
    t=q.shift(-8.671,34.)
    path(t,0.,0.,48.,24.548,SLATE,82)
    for s in (-1,1):
        for j in range(3):
            t.model(('box',j+s),lambda:freight(j+s),s*11.763,-8.431+j*7.371,.059,k=10)
            for i in range(j+1):
                t.model(('drum',i),lambda:barrel(True),s*(8.614+i*1.414),-5.736+j*7.371,.043,k=10)
    t.checkpath('lorry',[(.0,-13.,.049),(.0,13.,.049)])
    t.shot('freight',1.644,-14.841,.045,61,-5,hour=16.48)

def hygrometer(v):
    a=Shape()
    a.drum(91,GALV,.0,.0,.0,.152,.081,13)
    a.drum(91,SEAL,.0,.0,.069,.041,.264,9)
    a.pole(91,BASE,(.0,-.059,.375),(.0,.059,.375),.215,n=32)
    a.pole(-91,WHITE,(.0,-.063,.375),(.0,-.06,.375),.201,n=30)
    for j in range(17):
        t=-pi*.667+j*pi*.08333
        a.strut(-91,SEAL,(.159*sin(t),-.069,.375+.159*cos(t)),(.192*sin(t),-.069,.375+.192*cos(t)),.006)
    a.strut(-91,RED,(.0,-.079,.375),(.159*sin(v),-.079,.375+.159*cos(v)),.009)
    for i in range(3):
        x=.342+.119*i
        a.drum(111,GLAZE,x,0.,.013,.055,.337,10)
        a.drum(-108,(SKY,MINT,TEAL)[i],x,.0,.021,.047,.164+.083*sin(i+v),10)
    return a

def fogtrap(v):
    g=Shape();w=2.512
    for s in (-1,1):
        g.drum(91,BASE,s*w,0.,-.14,.078,5.426,11)
        g.drum(81,ASH,s*w,.0,-.21,.28,.612,13)
        g.strut(91,SLATE,(s*w,0.,4.977),(s*(w+.731),1.659,.064),.037)
        g.strut(91,GALV,(-w,.0,3.312+s*1.643),(w,.0,3.312+s*1.643),.068)
    for j in range(29):
        x=-w+j*w/14.
        g.strut(-91,FELT,(x,.0,1.702),(x,.0,4.946),.011)
    for j in range(20):g.block(-91,FELT,0.,.0,1.729+j*.167,w*2.,.015,.009)
    g.block(111,SKY,.0,.0,3.311,2*w,.015,3.196)
    g.strut(91,GALV,(-w,0.,1.561),(w,.0,1.375),.171)
    g.pole(91,ALLEY,(w,.0,1.388),(w,.0,.902),.061,n=9)
    g.drum(91,(SKY,MINT,SEAL)[v],w,.0,.0,.476,1.061,19)
    for h in (.176,.585,.991):g.drum(-91,BASE,w,.0,h,.493,.063,19)
    return g

def foghouse(f):
    b=hall(f,63,'weather',22.788,18.224,2,'lab','凫湾 · 海雾实验',u=35.289,
        roof=True,note='海雾 水雾收集 海鸟 能见度 气象 实验室 观测架')
    p=b.front
    helpdesk(b,'能见度预报','weather')
    for j in range(3):
        y=7.937+3.49*j
        for x in (-8.476,-4.311,4.311,8.476):
            k=j+int(x>0)
            make(p,'desk',x,y,var=k)
            p.model(('hygrometer',k),lambda:hygrometer(.947*k-1.753),x-.196,y-.124,.782,k=13,dry=True)
            light(p,x,y,3.073,'tube')
    p.checkpath('fogtests',[(.0,9.673,.0),(9.,9.673,.0)])
    station(p,6310,'盐雾样本',8.424,12.997,90.,'study',1)
    p.shot('samples',4.337,9.472,.0,92,-25,hour=9.38)
    loop(b)
    r=b.floor(1)
    for s in (-1,1):
        for j in range(3):
            y=3.411+5.111*j
            writing(r,s*5.577,y,j)
            supplies(r,s*10.481,y-1.522,3,1,s*pi*.5,('case','archive','shelf'))
        route_map(r,s*3.881,17.744,2,13)
    loop(b,1)
    roof=b.floor(2)
    for s in (-1,1):
        for j in range(3):
            telephoto(roof,s*8.237,2.628+4.521*j,s*1.68+j*.247)
        roof.checkpath('cloud',[(.0,9.517,.0),(s*5.731,9.517,.0),(s*5.731,1.747,.0)])
    q=b.node.shift(35.244,17.611)
    path(q,.0,.0,34.512,32.316,SLATE,82)
    mast(q,9.631,7.184,24.721,rotor=3172)
    for i in range(3):
        for j in range(3 if i==0 else 2):
            q.model(('fogtrap',i),lambda:fogtrap(i),-11.434+9.751*j,-11.271+9.243*i,k=10)
    q.checkpath('watergrid',[(-6.586,-15.374,.041),(-6.586,12.924,.041)])
    station(q,6310,'雾水收集站',-7.471,-10.282,190.,'survey',2)
    q.shot('fogfield',-5.929,-14.557,.076,55,14,hour=7.597)


def camera_rig(body,tilt):
    a=Shape()
    for i in range(3):
        t=i*pi*2/3
        a.pole(91,OBSIDIAN,(.611*cos(t),.611*sin(t),.0),(0.,0.,1.323),.017,.033,n=8)
        a.drum(91,RUBBER,.611*cos(t),.611*sin(t),0,.053,.057,9)
    a.drum(91,GALV,.0,.0,1.25,.113,.164,13)
    a.block(91,body,.0,.0,1.528,.327,.159,.247)
    a.block(91,BASE,.0,.0,1.676,.146,.132,.068)
    a.block(-118,SKY,.0,-.082,1.509,.165,.021,.116)
    def pt(t):return (0.,t*cos(tilt),1.543+t*sin(tilt))
    a.pole(91,ALLEY,pt(.075),pt(.278),.092,.114,n=15)
    a.pole(91,CHALK,pt(.146),pt(.193),.108,n=15)
    a.pole(111,SKY,pt(.278),pt(.286),.095,n=15)
    return a

def skycamp(f):
    b=hall(f,64,'pine',18.348,17.624,2,'camp','松岭 · 极光营地',u=37.536,setback=21.654,
        note='星空 摄影 高岭 横风 防风 观景 露营',hours=(0,24),inner=112)
    p=b.front
    signal(p,6410,'营地气象简报',-5.619,4.769,'weather',variant=5)
    detail(p,'hearth',5.928,.774,pi,4)
    for s in (-1,1):
        area=p.shift(5.678*s,11.46)
        if s>0:
            dining(area,.0,-3.667,seat='chair')
            dining(area,0.,.0,seat='chair')
            make(area,'bench',.0,-6.279,var=1)
        else:
            for i in range(3):
                cat=('optic','camera','uniform')[i]
                rack(area,cat,.0,-3.859+i*2.547,v=i)
        make(area,'bookcase',.0,5.273,var=3)
        light(area,.0,1.881,3.045,'pendant')
    loop(b)
    t=b.floor(1)
    for s in (-1,1):
        divide(t,s*1.868,.138,s*1.868,17.464,[(5.77,1.655),(11.366,1.738)],CREAM,ASH,leaf=-s)
        divide(t,s*1.868,8.712,s*8.999,8.712,colour=CREAM,trim=ASH)
        for i in range(2):
            x=5.52*s;y=2.054+8.76*i
            if i==0:
                plotters(t.shift(x,y+.713),3.231,1.692,True)
                for j in (-1.,1.):make(t,'chair',x+.74*j,y+1.881,pi,var=2)
                supplies(t,s*8.258,4.133,3,3,s*pi*.5,('case','bookcase','archive'))
            else:
                make(t,'drawing',x,y,-s*pi*.5,var=3)
                make(t,'stool',x-s*.789,y,var=3)
                make(t,'locker',x+s*2.549,y+4.244,s*pi*.5,var=1)
                make(t,'wash',x-.2*s,y+5.844,var=2)
            light(t,x,y+1.427,3.051)
        for y in (5.908,11.504):
            t.checkpath('darkroom',[(0.,y,.0),(3.512*s,y,.0)])
    loop(b,1)
    q=b.node.shift(41.369,15.734)
    path(q,0.,0.,40.541,30.574,m=88,c=ASH)
    # Open sight lines to the north, split baffle on the windward side.
    for s in (-1,1):
        wall(q,s*11.149,-13.734,17.621,.303,2.467,NUT,87)
        wall(q,s*19.819,-9.352,.303,8.658,2.467,NUT,87)
        for j in range(3):
            x=s*(4.877+5.695*j)
            q.model(('lens',j),lambda:camera_rig((ALLEY,MOSS,CEDAR)[j],.357+.176*j),x,-1.442,.061,s*.246,10)
            q.model(('gear',j),lambda:knapsack(j),x-1.021,-2.171,.05,s*.74,10)
            make(q,'bench',x,-6.182,k=10,var=j)
            if j==0:telephoto(q,x,9.352,s*.816+pi)
            else:telescope(q,x,9.352,j)
    walk(q,17.231,start=14.917,lift=-.032)
    q.checkpath('aurora',[(.0,-21.612,.0),(.0,13.234,.042),(17.718,13.234,.042)])
    q.site(6411,'terrace','寒松极光摄影台',.0,4.389,.042,90.,extra='夜空 星野 观星')
    station(q,6411,'星野曝光记录',4.63,-3.121,90.,'survey')
    q.shot('nightsky',-.647,-8.686,.076,33,8,hour=19.947)
    # The road bends north at Cold Pine. Keep the cabin and its porch
    # behind the station, outside the bend and its light standards.
    r=b.node.shift(-2.826,32.947)
    x=annex(r,6412,'落星小木屋','lodge',17.721,16.125,'home','营地维护员 暖炉 备件',inner=112)
    apartment(x,0,64,('bunks','bath'),'salon')
    walk(r,9.941)
    path(b.node,-8.852,22.491,15.811,3.754,ASH,87,h=.044)
    path(b.node,-14.234,5.631,3.937,35.474,ASH,87,h=.036)
    b.node.checkpath('firewood',[(-14.234,-9.14,.034),(-14.234,22.485,.044),
                                  (-2.826,22.485,.044),(-2.826,31.724,.049)])
    r.shot('coals',-3.764,-12.719,.886,77,3,hour=16.746)

def main(f):
    pilots(f);generator(f);refuge(f)
    f.pack('West')
    buoys(f);pass_shed(f);foghouse(f);skycamp(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Beacons'))

