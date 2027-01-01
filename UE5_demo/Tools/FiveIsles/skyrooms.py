"""The three-storey hanging garden across the Xia embankment arcade.

The facing stairs are offset by 10.5 metres. Build each gallery between
the two actual thresholds. A person can reach every deck independently
from either tower and return to street level from the other side.
"""
from masonry import RISE
from parcels import Shape,Plot,srgb,tone,BRONZE,BRASS,GLAZE,ASH,NUT,CEDAR,CREAM,DARK,MIST,pi,sin,cos,np
from joinery import make,light,book,WOOD,PAINT
from hearth import jar,pitcher,china,CELADON,IVORY,CLOVE,ALLOY,CELERY

FLIGHTS={613101:9,613102:12}
CROSSINGS=(5,6,7)
HOURS=((0,24),(9,21),(8,22))
BRONZED=srgb('67483d')
BROWN=srgb('563620')
NIGHT=srgb('223345')
GREEN=srgb('315d4a')
INDIGO=srgb('375666')
LIGHT=srgb('ffdb90')
FOAM=srgb('c7d1bd')
STONE=srgb('686868')
RED=srgb('a4513b')
TITLE=('霞堤空中竹庭','云帆阅览廊','霁光茶室')
SIGNS=(342,343,344,345)
PIER=7.524

def prepare(spec):
    if spec.code not in FLIGHTS:return
    if spec.key!=31 or spec.plan!='arcade':raise ValueError((spec.code,spec.plan))
    spec.floors=FLIGHTS[spec.code]

def framing(length,near):
    # The two Warren girders sit outside the glass wall. Every floor
    # bears on the chord at the slab edge. End shoes connect to the
    # reinforced spandrels above the ground-floor shop canopies.
    m=Shape()
    middle=length*.5
    width=PIER*2
    top=3*RISE
    for side in (-1.,1.):
        x=side*PIER
        for j in range(4):
            z=j*RISE
            m.block(91,NIGHT,x,middle,z-.153,.673,length+.336,.436)
            m.block(90,BRONZED,x+side*.349,middle,z-.222,.062,length+.172,.131)
            if near:
                m.block(-123,LIGHT,x+side*.362,middle,z-.116,.038,length-.147,.034)
                for dy in (.266,length-.266):
                    m.block(91,NIGHT,x,dy,z-.474,.822,.72,.39)
                    m.block(90,BRONZE,x+side*.419,dy,z-.494,.054,.686,.303)
                    for yy in (-.254,.254):
                        for zz in (-.089,.089):
                            m.pole(-91,MIST,(x+side*.414,dy+yy,z-.494+zz),
                                   (x+side*.469,dy+yy,z-.494+zz),.03,n=6)
        for k in range(5):
            y=length*k/4
            m.block(91,BRONZED,x,y,top*.5,.241,.223,top+.12)
            if k==4:continue
            a,b=(.07,top-.226) if k%2 else (top-.226,.07)
            s=x+side*.247
            m.strut(91,BRONZED,(s,y,a),(s,y+length/4,b),.232,.187,up=(1.,0.,0.))
            if near:
                m.strut(-90,BRASS,(s+.105*side,y,a),(s+.105*side,y+length/4,b),.045,.027,up=(1.,0.,0.))
        # One skin on the exterior, with the rails continuous between
        # posts. The interior side has no free drop below the sill.
        for h in range(3):
            v=h*RISE
            m.block(91,NIGHT,x-.137*side,middle,v+.169,.172,length,.354)
            m.block(111,GLAZE,x-.14*side,middle,v+1.633,.036,length,2.614)
            if near:
                for j in range(1,8):
                    m.block(91,NIGHT,x-.179*side,length*j/8,v+1.483,.119,.066,2.99)
                m.block(-90,BRASS,x-.324*side,middle,v+1.102,.086,length,.056)
                for j in range(5):
                    m.pole(-90,BRASS,(x-.194*side,length*j/4,v+1.109),
                           (x-.349*side,length*j/4,v+1.109),.021,n=7)
    # The trusses carry a warm slatted soffit over the old pedestrian
    # street. At long range keep the arch and the thin slab silhouettes.
    m.block(88,BROWN,0,middle,-.321,width-.363,length,.236)
    for j in range(3):
        m.block((81,112,88)[j],(FOAM,ASH,CEDAR)[j],0,middle,j*RISE-.128,width-.268,length,.256)
    if near:
        for j in range(43):
            x=(j-21)*.335
            m.block(-87,CEDAR if j%5 else ASH,x,middle,-.482,.166,length,.147)
        for j in range(5):
            y=j*length/4
            m.block(91,NIGHT,.0,y,-.565,width+.091,.228,.504)
            if j in (1,3):
                for s in (-1.,1.):
                    m.block(-123,LIGHT,s*4.376,y,-.818,4.728,.158,.017)
    # Daylight strips over the tea counters, solid shoulders for gutters.
    for s in (-1.,1.):
        m.block(91,NIGHT,4.743*s,middle,top-.079,5.492,length,.206)
        m.block(91,BRONZED,7.294*s,middle,top+.097,.127,length,.251)
        m.block(91,INDIGO,s*2.023,middle,top+.086,.152,length,.37)
    m.block(111,GLAZE,.0,middle,top+.169,3.938,length,.037)
    for j in range(9):
        y=j*length/8
        m.block(91,BRONZED,0,y,top+.117,4.093,.112,.226)
    return m

def corridor(p,width,offset,tag):
    # All appointments leave a diagonal route between these two doors.
    points=[(-offset,-5.762,.0),(-offset,2.217,.0),(-3.728,3.582,.0),
            (3.735,width-3.578,.0),(offset,width-2.051,.0),(offset,width+5.762,.0)]
    p.checkpath(tag+'pass',points,.278)
    p.checkpath(tag+'end1',[(-offset,1.831,.0),(-offset,3.707,.0),(-6.278,3.707,.0)],.297)
    p.checkpath(tag+'end2',[(offset,width-1.831,.0),(offset,width-3.422,.0),(6.141,width-3.422,.0)],.297)
    p.shot(tag+'walk',-offset,.793,0.,49.,-5.1,hour=13.31)
    p.shot(tag+'return',offset,width-.729,0.,229.,-4.,hour=17.43)
    p.shot(tag+'glazing',-6.587,3.338,0.,177.,-10.,hour=14.08)
    p.shot(tag+'dark',-4.87,2.344,0.,36.,-4.22,hour=20.81)
    p.shot(tag+'north',-offset,-2.273,.0,89.72,-4.4,hour=10.1)

def bamboo(kind):
    a=Shape()
    rng=np.random.default_rng(37491+kind)
    for i in range(7):
        x,y=rng.uniform(-.261,.261,2)
        h=rng.uniform(1.119,2.193)
        drift=rng.uniform(-.209,.209,2)
        stalk=(GREEN,srgb('6b773d'),CELERY)[i%3]
        def knot(v):return np.array((x+drift[0]*v,y+drift[1]*v,h*v))
        a.pole(-87,stalk,knot(.0),knot(1.),.022,.013,6)
        for j in range(1,8):
            frac=j/8
            a.pole(-87,tone(stalk,1.61),knot(frac),knot(frac+.01),.026-.007*frac,n=6)
        for j in (3,5,6,7):
            angle=rng.uniform(-pi,pi)
            ray=np.array([cos(angle),sin(angle),0.])
            start=knot(j/8)
            tip=start+ray*rng.uniform(.171,.398)+np.array([0.,0.,.193])
            a.pole(-104,stalk,start,tip,.009,.003,5)
            for k in range(3):
                org=tip+(start-tip)*(.397*k)
                flip=(-1)**k
                v=np.array([-ray[1],ray[0],-.23])
                head=org+ray*rng.uniform(.131,.306)+v*.113*flip-[.0,.0,rng.uniform(.054,.227)]
                belly=org*.48+head*.52+[.0,.0,.067]
                tint=tone(CELERY if j>=6 else GREEN,rng.uniform(.86,1.47))
                for face in ([org,belly+.032*v,head],[head,belly-.032*v,org]):
                    a.face(-104,tint,face)
                    a.face(-104,tint,face[::-1])
    return a

def garden(p,d):
    p.site(3194,'landmark',TITLE[0],-5.25,1.011,.0,90,
        extra='空中楼阁 霞堤商街12号或13号 六楼 竹林 石庭',floor=6)
    for i in range(2):
        q=p if not i else p.shift(.0,d,.0,pi)
        bed=Shape()
        # Low curved edging on a hexagonal planter. Leave a dry corner
        # with a grate at the sill and a broad sitting cap facing the walk.
        xy=[(-2.19,.486),(4.89,.486),(6.663,1.434),(6.663,3.907),
            (4.72,4.231),(-1.647,2.855)]
        tile=[(x,y,.389) for x,y in xy]
        bed.face(98,BROWN,tile)
        for start,end in zip(xy,xy[1:]+xy[:1]):
            u,v=start;x,y=end
            bed.strut(81,STONE,(u,v,.186),(x,y,.186),.201,.389)
            bed.strut(88,NUT,(u,v,.421),(x,y,.421),.341,.093)
        bed.strut(87,CEDAR,(4.72,4.331,.467),(-1.672,2.966,.467),.439,.09)
        for j in range(6):
            x=-.849+j*1.129
            y=1.142+.261*j+.394*(j%2)
            bed.globe(-100,STONE,(x,y+.562,.439),.341,8,.41+.16*(j%3),4)
            q.model(('stem',j%3),lambda:bamboo(j%3),x,y,.373,j*1.149,k=13,hard=False,dry=True)
        for j in range(11):
            x=5.641+.57*cos(j*2.4)
            y=2.643+.809*sin(j*2.4)
            bed.globe(-100,tone(STONE,.692+(j%4)*.174),(x,y,.351),.246+.045*(j%5),8,.456+.221*(j%4),4)
        for j in range(3):
            x=1.16+1.643*j;y=1.273+.147*j
            bed.drum(-91,NIGHT,x,y,.371,.083,.333,n=8)
            bed.drum(-123,LIGHT,x,y,.696,.085,.187,n=8)
            bed.drum(-90,BRONZED,x,y,.881,.114,.054,n=8)
        q.put(bed,k=13,dry=True)
        q.checkpath('bamboobench'+str(i),[(-2.581,4.032,.0),(-1.344,4.184,.0),(4.377,5.534,.0)])
        q.shot('bamboo'+str(i),4.531,5.429,.0,218.,-8.,hour=11.843)
        light(q,.239,3.897,3.031,'tube')
        light(q,-5.35,2.008,3.038,'lamp')

def till(kind):
    # Solid service surface, open shelves and work tools for the person
    # behind it. +X of the global hall is local +X of the counter.
    a=Shape()
    timber=WOOD[4] if kind else NUT
    tile=CELADON if kind else RED
    a.block(112,timber,.0,.0,.476,3.69,.853,.895)
    a.block(90,BRONZE,.0,.0,.049,3.704,.873,.082)
    a.block(85,IVORY,.0,.0,.946,3.894,1.021,.117)
    for j in range(13):
        x=(j-6)*.279
        a.block(-89,tone(tile,.757+.104*(j%4)),x,.438,.497,.261,.046,.716)
    a.block(-90,BRASS,.0,.48,.779,3.621,.052,.029)
    a.block(-91,NIGHT,-1.271,-.121,1.037,.418,.381,.068)
    a.block(-91,ALLOY,-1.271,.0,1.177,.081,.119,.262)
    a.block(-91,NIGHT,-1.271,-.002,1.335,.529,.069,.337)
    a.block(-111,INDIGO,-1.271,-.04,1.335,.486,.015,.298)
    a.block(-91,ALLOY,-1.271,-.284,1.088,.38,.194,.037)
    if kind:
        a.block(-87,ASH,.332,.116,1.027,.974,.536,.044)
        pitcher(a,.191,.152,1.049,CELADON)
        for i in (0,1):
            china(a,.533,.237-.247*i,1.049,i,1,True)
            a.drum(-89,CLOVE,.533,.237-.247*i,1.117,.091,.005,14)
            china(a,1.456,-.219+.373*i,1.005,0,4-i,False)
        for j in range(5):jar(a,-.584+j*.21,-.276,1.005,j,True)
    else:
        for j in range(6):
            book(a,.802,.083,1.013+j*.053,.459,.051,PAINT[(4*j+7)%9],False)
            book(a,1.167+.091*j,-.084,1.005,.392+.027*(j%4),.087,PAINT[(j*7+5)%9])
        a.block(-96,IVORY,-.364,-.151,1.021,.566,.405,.032)
        for j in range(5):
            a.block(-96,ALLOY,-.419,-.009-.046*j,1.038,.331,.008,.002)
        a.pole(-90,BRASS,(-.063,-.29,1.05),(.015,-.064,1.05),.009,n=5)
    return a

def public_desk(p,tea):
    name=TITLE[1+tea]
    service=3195+tea
    customer=2000000+service*10
    worker=customer+200000
    product='tea' if tea else 'book'
    # The service, sale and roster refer to distinct addresses. Assign
    # the actual counter number to this new roster, retaining the original
    # numbering of every previously-installed market and its shift.
    p.site(service,'shop',name,-5.25,1.19,.0,90,
        extra='空中楼阁 霞堤商街12号或13号 '+('八楼 工夫茶 俯瞰商街' if tea else '七楼 书店 阅读 自习'),
        floor=7+tea,opens=HOURS[tea+1][0],closes=HOURS[tea+1][1])
    p.site(customer,'activity',name+' · 柜台',.0,3.76,.0,-90,extra=product+' '+str(service))
    p.site(worker,'shifts',name+' · 值班',.0,1.486,.0,90,extra=str(customer))
    p.put(till(tea),y=2.629,k=13,dry=True)
    p.test('order'+str(service),.0,3.76,.0)
    p.checkpath('customer'+str(service),[(.0,5.491,.0),(.0,3.76,.0)])
    for route,pts in enumerate(([(.0,1.486,.0),(-2.882,1.486,.0),(-3.67,2.162,.0),(-5.25,1.714,.0)],
            [(.0,1.486,.0),(1.972,1.486,.0),(2.711,1.681,.0),(2.711,2.443,.0)])):
        for pt in pts:p.plans.record('duty',worker,route,*p.at(*pt))
        p.checkpath('duty'+str(worker)+'s'+str(route),pts,.323)
    p.shot('order'+str(service),-.104,4.344,.0,272.,-11.,hour=15.67)
    bar=Shape()
    bar.block(91,NIGHT,.0,.722,2.492,3.834,.112,.574)
    for side in (-1.,1.):
        bar.drum(90,BRONZE,side*1.526,.717,2.766,.032,.319,8)
    p.put(bar,k=13,dry=True)
    p.sign(SIGNS[2+tea],name,'茶座' if tea else '书店',0.,.784,2.492,3.731,.477,pi,
           fg='fff4c5',bg='264e42' if tea else '25324a',motif=3,indoor=True)
    light(p,.12,2.147,3.026,'tube')

def reading(p,d):
    public_desk(p,0)
    for i in range(3):
        make(p,'bookcase',3.418+i*1.359,.562,pi,var=2+i)
    for j in range(6):make(p,'bookcase',-4.829+j*1.469,d-.501,var=1+j)
    for j in range(3):
        make(p,'bookcase',-6.771,6.558+1.57*j,pi*.5,var=1+j)
    for j in range(3):
        x=-4.391+2.788*j
        # The last table is next to the diagonal aisle. Recess the
        # complete reading position, keeping both approaches walkable.
        y=(7.051,7.237,7.598)[j]
        make(p,'desk',x,y,pi,var=3+j)
        make(p,'bent',x,y+.785,.0,var=j)
        light(p,x,y-.017,3.021,'tube')
    for j in range(2):
        y=2.036+1.731*j
        make(p,'club',4.246,y,-pi*.5,var=2+j)
        make(p,'flowers',6.767,y,.0,var=2+j)
        light(p,5.556,y,3.021,'lamp')
    make(p,'planter',3.163,9.724,.0,var=1)
    make(p,'bent',-5.591,5.637,.37,var=1)
    p.checkpath('readside',[(-4.288,4.556,.0),(-4.288,5.825,.0),(-2.997,5.844,.0),
        (-2.997,9.353,.0),(2.116,9.353,.0)])
    p.checkpath('readbay',[(5.497,6.537,.0),(5.497,1.543,.0)])
    p.shot('leafing',-2.79,5.568,.0,109.,-8.,hour=14.)

def tea_floor(p,d):
    public_desk(p,1)
    for s in (-1.,1.):
        u=-3.641 if s<0 else 4.84
        v=d-2.733 if s<0 else 2.649
        q=p.shift(u,v,.0,0. if s<0 else pi*.5)
        for j in (-1,1):
            start=q.shift(x=j*1.359)
            a=Shape()
            a.block(88,NUT,0,0,.689,1.406,.868,.095)
            a.block(87,CEDAR,0,0,.736,1.33,.798,.037)
            for x in (-.476,.476):
                a.block(88,BROWN,x,.0,.354,.129,.611,.698)
            a.block(-89,INDIGO,.0,.0,.758,.694,.511,.009)
            pitcher(a,-.064,.073,.764,IVORY)
            china(a,.184,-.097,.766,4,1,True)
            china(a,-.312,-.08,.766,2,1,True)
            start.put(a,k=13,dry=True)
            for i in (-1.,1.):make(start,'dine',.0,.819*i,.0 if i>0 else pi,var=3+j)
            light(start,.0,.0,3.031,'pendant')
        q.checkpath('tea_seats'+str(int(s)),[(.0,-1.873,.0),(.0,1.743,.0)])
    for j in range(2):
        make(p,'club',1.04+1.841*j,d-1.223,(-1)**j*.472,var=5+j)
        make(p,'flowers',-6.724,7.251+2.337*j,.0,var=1+j)
    make(p,'palm',6.536,1.147,.0,var=1)
    light(p,1.811,d-1.347,3.049,'lamp')
    p.shot('tea_seating',-.914,7.167,.0,155.,-11.,hour=16.41)
    p.shot('tea_seating_dusk',-.914,7.167,.0,155.,-11.,hour=19.893)


def board(q,cell,title,sub,fg,bg,height,outer):
    # Two enamel faces, one on each side of a recessed lintel.
    plate=Shape()
    span=3.344
    plate.block(-91,NIGHT,.0,.0,height,span+.087,.103,.464)
    for sign in (-1.,1.):
        plate.block(-90,BRASS,sign*(span*.5+.031),.0,height,.039,.125,.485)
        plate.pole(-90,BRONZE,(sign*.976,.0,height+.172),(sign*.976,.0,3.153),.021,n=6)
    q.put(plate,k=10 if outer else 13,dry=True)
    for sign in (-1.,1.):
        q.sign(cell,title,sub,.0,sign*.06,height,span,.417,.0 if sign<0 else pi,
            fg=fg,bg=bg,motif=2,indoor=not outer)

def join(towers):
    if not towers:return
    north,south=[towers[key] for key in FLIGHTS]
    if north.node.plans is not south.node.plans:raise ValueError('separate banks')
    a=north.floor(CROSSINGS[0]).at()
    b=south.floor(CROSSINGS[0]).at()
    d=float(b[1]-a[1])
    off=float(b[0]-a[0])*.5
    if abs(d-10.98)>.01 or abs(off-5.25)>.01 or abs(a[2]-b[2])>.002:raise ValueError((a,b))
    base=Plot(north.node.plans,31,a+np.array([off,0.,0.]))
    with (base.plans.proof/'skywalks.tsv').open('w') as f:
        print(north.code,south.code,PIER,*a,*b,sep='\t',file=f)
    assert np.linalg.norm(north.front.at(.0,1.)-north.front.at()-[0.,-1.,0.])<.001
    assert np.linalg.norm(south.front.at(.0,1.)-south.front.at()-[0.,1.,0.])<.001
    base.pair(framing(d,True),framing(d,False))
    for i,method in enumerate((garden,reading,tea_floor)):
        q=base.shift(z=RISE*i).lit(HOURS[i])
        corridor(q,d,off,'sky'+str(i))
        method(q,d)
        for building in (north,south):
            hall=building.floor(CROSSINGS[i])
            board(hall.shift(.0,2.808),SIGNS[1],'竹庭 · 阅览 · 茶座','6 · 7 · 8',
                  'f5ebb3','244942',2.611,False)
            hall.shot('skyentry'+str(building.code)+'f'+str(i),.0,5.926,.0,270.,1.,hour=15.414)
    for j,building in enumerate((north,south)):
        p=building.front
        board(p.shift(.0,-1.259),SIGNS[0],'空中楼阁','6 – 8 层','ffedc5','2a4350',2.493,True)
        # The street remains an unobstructed public route, without
        # supports, hidden barriers or columns below the lower chord.
        p.shot('skyway'+str(j),4.837,-4.157,.0,124.,10.,hour=14.3)
    for x,label,yaw in ((-34.,'west',.0),(23.,'east',180.)):
        for h,key in ((13.272,'day'),(21.341,'night')):
            base.shot('suspension'+label+key,x,d*.5,-RISE*5-.062,yaw,32.,hour=h)
            base.shot('truss'+label+key,x*.528,d*.5,1.65,yaw,5.3,hour=h)
    base.checkpath('skyground',[(-17.,d*.5,-RISE*5-.062),(17.,d*.5,-RISE*5-.062)])

