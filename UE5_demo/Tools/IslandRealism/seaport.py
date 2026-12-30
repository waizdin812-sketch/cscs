"""Southwest packet hall and Northeast hydrofoil terminal. Depth and
signage deliberately address both an arriving boat and the bus concourse.
The centre aisle starts at the original passenger marker on the quay."""
from interchange import *
from porttown import trace
import yards,junction
from marine import OXIDE,HEMP,OCEAN,PILOT,SALT,TAR,GRIP,WAVE,FOAM,FLAME,rope,ring

EVERGREEN=(.051,.165,.136)
MOCHA=(.23,.112,.053)
CEDAR=(.385,.193,.071)
LIME=(.742,.67,.546)
SANDSTONE=(.471,.402,.332)
VIRIDIAN=(.029,.251,.244)
SILVER=(.641,.673,.682)
KOBE=(.578,.077,.024)
PRUSSIAN=(.013,.068,.094)
WARM=(.986,.792,.514)
R=32.184
D=22.626

def roof_height(x,east):
    # The timber span repeats every third bay at the packet hall,
    # with a tall glazed central monitor. The express roof is a sail.
    if east:
        return 9.534+2.316*cos((x+5.737)*.138)+.043*x+.164*sin(x*.417)
    width=(R+2.196)*.4
    j=round(x/width)
    return 7.354+(1.-abs(x-j*width)*2./width)*(4.626 if j==0 else 2.372)

def rafters(s,east):
    span=R+2.196
    lead=OCEAN if east else EVERGREEN
    win=VIRIDIAN if east else GRIP
    m=68 if east else 4
    bottom=5.036 if east else 6.362
    steps=38 if east else 10
    g,f,b=Mesh(),Mesh(),Mesh()
    xvalues=np.linspace(-span,span,steps+1)
    front,back=-4.458,D+4.458
    def h(x):return roof_height(x,east)
    for i,(x,v)in enumerate(zip(xvalues,xvalues[1:])):
        # Layered, lipped, hollow roof with skylights in three sets.
        for j,(y,q)in enumerate(zip([front,1.,6.127,9.261,14.793,18.431],[1.,6.127,9.261,14.793,18.431,back])):
            lite=j in (2,4) and i%4 in (1,2)
            surface=70 if lite else (68 if east else 55)
            colour=GLASS if lite else SILVER if east else tint(EVERGREEN,.887+.088*cos(i*2.16))
            pts=[(x,y,h(x)),(v,y,h(v)),(v,q,h(v)),(x,q,h(x))]
            g.face(surface,colour,pts)
            soffit=SALT if east else tint(WOOD,1.37)
            g.face(70 if lite else m,colour if lite else soffit,[(a,c,z-.227)for a,c,z in pts[::-1]])
            for yy in (y,q):
                f.beam(68,lead,(x,yy,h(x)-.137),(v,yy,h(v)-.137),.186,.366,(0,1,0))
            if lite:
                for t in (.24,.5,.76):
                    u=x+(v-x)*t
                    z=h(x)+(h(v)-h(x))*t
                    b.beam(68,BRUSH,(u,y,z-.096),(u,q,z-.096),.074,.253,(1,0,0))
        for y in (front,back):
            g.beam(68,lead,(x,y,h(x)-.167),(v,y,h(v)-.167),.197,.647,(0,1,0))
            f.beam(68,FOAM,(x,y,h(x)+.158),(v,y,h(v)+.158),.324,.104,(0,1,0))
        for y in (.0,D):
            # Glazed triangular spandrels with steel glazing bars.
            p=[(x,y,bottom-.062),(v,y,bottom-.062),(v,y,h(v)-.231),(x,y,h(x)-.231)]
            g.face(70,LIGHTBLUE if east else GLASS,p,normal=(0,1 if y>0 else -1,0))
            for t in [0.,.333,.667]if not east else [0.]:
                u=x*(1.-t)+v*t
                z=h(x)*(1.-t)+h(v)*t
                box(f,68,lead,u,y,(z+bottom)*.5-.061,.102,.235,z-bottom+.061)
        if east and i%3==0:
            box(f,68,win,x,(back+front)*.5,h(x)-.066,.193,back-front,.371)
        if not east:
            n=6
            for u in np.linspace(x,v,n+1)[:-1]:
                box(f,4,TEAK,u,(back+front)*.5,h(u)-.315,.174,back-front,.194)
    for y in np.linspace(.0,D,5):
        for i,(a,c) in enumerate(zip(xvalues,xvalues[1:])):
            # Thick curved/peaked truss every 5.66 metres.
            if east:
                g.beam(68,SILVER,(a,y,h(a)-.441),(c,y,h(c)-.441),.339,.484,(0,1,0))
                f.beam(68,OCEAN,(a,y,h(a)-.786),(c,y,h(c)-.786),.196,.127,(0,1,0))
            else:
                box(g,4,MOCHA,(a+c)*.5,y,bottom-.176,c-a,.316,.412)
                g.beam(4,CEDAR,(a,y,h(a)-.362),(c,y,h(c)-.362),.372,.393,(0,1,0))
                u=a if i%2 else c
                v=a+c-u
                box(g,4,MOCHA,u,y,(h(u)-.537+bottom)*.5,.191,.308,h(u)-bottom-.169)
                for t in (.47,.94):
                    w=u*(1.-t)+v*t
                    f.beam(4,CEDAR,(u,y,bottom+.019),(w,y,h(w)-.326),.18,.218,(0,1,0))
                for sign in (-1,1):
                    box(b,68,TAR,u,y+sign*.195,bottom,.426,.063,.727)
                    for zz in (-.212,0.,.212):
                        tube(b,68,BRUSH,(u,y+sign*.218,bottom+zz),(u,y+sign*.256,bottom+zz),.05,6)
    for side in (-1,1):
        # End returns and fascia close the roof and its overhang.
        x=side*span
        box(g,68,lead,x,D*.5,h(x)-.164,.274,back-front,.613)
        cap(g,68,lead,side*R,D*.5,bottom-.144,.173,D,h(R*side)-bottom+.043)
        box(b,68,BRUSH,side*(R+.061),D*.5,bottom-.177,.09,D,.103)
        for y in (.238,D-.238):
            for j,x in enumerate((3.672,12.12,21.394,R-.209)):
                x*=side
                z=h(x)-.36
                tube(g,m,SILVER if east else CEDAR,(x,y,.127),(x,y,z),.224,9,.174)
                cap(g,0,SANDSTONE,x,y,.0,.696,.685,.859)
                box(g,68,lead,x,y,.929,.522,.563,.151)
                for sign in (-1,1):
                    delta=sign*2.113
                    tube(f,m,lead,(x,y,z-2.579),(x+delta,y,h(x+delta)-.443),.128,8)
        for x in (4.458,15.687,25.819):
            for y in np.linspace(2.47,D-2.47,4):
                lightwell(s.sub(x*side,y,4.567 if east else 5.252),2.771,h(x*side)-(4.843 if east else 5.529))
    s.put(g,10,True);s.put(f,11);s.put(b,1)
    return bottom

LIGHTBLUE=(.181,.391,.431)
def departure(s,east):
    leaf=VIRIDIAN if east else EVERGREEN
    title='东 北 客 运 港' if east else '西 南 客 运 港'
    service='NORTHEAST   /   FAST  FERRIES' if east else 'SOUTHWEST    PASSENGER   PIER'
    bg='#0e384f' if east else '#124335'
    width=6.413
    roof=rafters(s,east)
    g,b=Mesh(),Mesh()
    for i in (-1,1):
        y=.0 if i<0 else D
        t=s.sub(.0,y,.0,pi if i>0 else 0.)
        portal(t,width,leaf)
        for sign in (-1,1):
            x=sign*(R+width*.5)*.5
            xmid=sign*(R-.217)
            w=R-width*.5
            glazing(t.sub(x,.0),w,roof-.094,.448,leaf,1.713,1 if not east else 0)
            # Ledged panels and a brick dado around each window line.
            box(g,68,leaf,x,y,roof-.086,w,.433,.187)
            box(g,0,SANDSTONE,x,y,.496,w,.522,.151)
            box(g,68,leaf,x,y,3.734,w,.45,.231)
            for j in range(3):
                ty=y+i*(.504+.191*j)
                box(b,68,SILVER if east else CEDAR,x,ty,3.618+.082*j,w,.178,.076)
            for j in range(5):
                box(b,68,TAR,x+sign*(j-2)*5.98,y+i*.521,3.619,.095,1.007,.123)
            tube(g,68,SILVER if east else GRIP,(xmid,y+i*.476,.0),(xmid,y+i*.476,roof),.128,8)
            for z in (1.267,3.037,4.373):
                tube(b,68,TAR,(xmid,y+i*.476,z),(xmid,y+i*.476,z+.113),.159,8)
        box(g,68,leaf,.0,y,(3.279+roof)*.5,width,.468,roof-3.274)
        for x in (-3.427,3.427):
            cap(g,68,leaf,x,y+i*1.261,.0,.118,2.903,3.368)
            for yy in (.513,1.672,2.559):box(b,68,BRUSH,x,y+i*yy,1.614,.14,.082,3.084)
        # Cantilevered glass entrance visor with paired stainless ties.
        box(g,70,GLASS,.0,y+i*2.591,3.451,9.117,5.253,.176)
        for x in (-4.431,-2.047,2.047,4.431):
            box(g,68,leaf,x,y+i*2.671,3.392,.178,5.467,.211)
            if abs(x)>4.:
                tube(g,68,BRUSH,(x,y+i*4.928,3.55),(x,y+i*.217,4.424),.042,7)
                box(g,68,leaf,x,y+i*.254,4.417,.364,.158,.182)
            else:
                # Inside outriggers stay below the name board.
                tube(g,68,BRUSH,(x,y+i*2.923,3.327),(x,y+i*.162,3.034),.04,7)
            box(b,67,WARM,x,y+i*3.582,3.253,.151,1.714,.074)
        for x in (-4.763,-1.55,1.55,4.763):
            box(g,68,leaf,x,y+i*.25,5.437,.132,.289,2.022)
        for z in (4.768,6.341):box(g,68,leaf,.0,y+i*.331,z,11.127,.107,.122)
        box(g,68,leaf,.0,y+i*5.193,3.384,9.162,.211,.191)
        named(t.sub(.0,-.461,5.564),title,11.393,1.898,bg,'#fbf0cf',second=service,style='plain',material=68,kind=11)
        named(t.sub(.0,-5.52,3.103),'候 船 大 厅    /    ENTRANCE' if i>0 else '抵 港   ·   到 达  /  ARRIVAL',6.326,.689,bg,material=68,style='transit',back=True)
    for sign in (-1,1):
        x=R*sign
        for i,y in enumerate((4.213,D-4.213)):
            glazing(s.sub(x,y,.0,sign*pi*.5),8.426,roof-.066,.633,leaf,1.33,0)
        box(g,51 if east else 1,SILVER if east else MOCHA,x,D*.5,roof*.5,.424,D-16.852,roof)
        box(g,68,leaf,x,D*.5,roof-.081,.41,D,.227)
        box(g,0,SANDSTONE,x,D*.5,.527,.472,D,.217)
        spot(s,sign*3.371,1.5,137. if sign>0 else 33.,9 if sign>0 else 10,.094,ALL)
    s.put(g,10,True);s.put(b,1)
    floor(s,.0,D*.5,R*2,D,22 if east else 52,(.664,.674,.673)if east else LIME,1.221,leaf,.08)
    footprint(s,.0,.0,3.988,3.761,2,1,1);footprint(s,.0,D,3.988,3.761,2,1,1)
    return bg


def baggage(s):
    g,b=Mesh(),Mesh()
    for i in (-1,1):
        x=.646*i
        box(g,68,SILVER,x,0.,.512,.084,4.776,.947)
        box(g,68,PRUSSIAN,x,.0,.157,.095,4.813,.141)
        box(g,68,OCEAN,x,.0,1.372,.21,2.076,1.418)
        for y in (-2.013,2.013):box(g,68,PRUSSIAN,x,y,.416,.275,.193,.826)
        for x0 in (-.59,.59):
            tube(b,66,FLAME,(x0*i,-.977,2.149),(x0*i,-.977,2.296),.062,8)
    box(g,68,OCEAN,.0,.0,2.076,1.498,2.122,.243)
    box(g,68,TAR,.0,.0,.83,1.217,4.762,.129)
    for y in np.linspace(-2.292,2.292,33):tube(b,68,BRUSH,(-.608,y,.883),(.608,y,.883),.063,8)
    for y in (-.992,.992):
        for x in np.linspace(-.529,.529,13):
            box(b,69,TAR,x,y,1.518,.078,.035,.936+.048*cos(x*27))
    for a in (-1,1):
        x=1.571+.768*a
        box(g,68,FOAM,x,0.,1.221,.258,.551,2.431)
        box(b,69,VIRIDIAN,x,-.297,1.113,.127,.055,2.143)
    box(g,68,FOAM,1.572,.0,2.441,1.796,.593,.233)
    s.put(g,10,True);s.put(b,3)
    suitcase(s.sub(.0,-1.626,.955,.213),1)
    spot(s,1.178,-2.531,81.,5,.024,DAILY)
    spot(s,-1.098,.752,-36.,10,.027,ALL,TALK)
    footprint(s,.0,.0,1.274,4.713,0)
    s.scene.stats['port_security_lanes']+=1

def fit(s,east,bg):
    k=5 if east else 4
    tag='cabin'+str(k)
    t=s.sub(.0,0.,.088)
    x=-19.211
    junction.tickets(t.sub(x,11.318),4,'船 票 服 务   /   FERRY','证件检验    ·    托运与咨询',2 if east else 1)
    # Pass the X-ray belt on the side facing the waiting room. A clear
    # aisle crosses behind the belt, then reaches each ticket queue.
    trace(t,tag+'sales',[(0.,8.416,.0),(-9.287,8.416,.0),(-9.287,4.798,.0),
                         (x-1.304,4.798,.0),(x-1.304,10.329,.0)])
    for j,(x,y,title,txt,use,style) in enumerate([
         (-27.117,12.867,'蓝 潮 小 馆' if east else '码 头 海 鲜 面','SEAFOOD   /   NOODLES','diner',2 if east else 1),
         (26.897,12.841,'旅行商店   /   便利','FOOD   •   SUNDRIES','mart',3),
         (-8.641,12.727,'鲸 港 咖 啡' if east else '望 海 茶 餐 厅','QUAY CAFÉ   /   OPEN 06 - 22','diner',3 if east else 0)]):
        junction.snack(t.sub(x,y),title,txt,use,8.671,9.32,style)
        trace(t,tag+'shop'+str(j),[(x,y-1.526,.0),(x,y+.726,.0),(x,y+3.739,.047)])
    hanging(t.sub(-.0,7.483,3.621,pi),'↑    登船口    /    BOARDING',6.911,roof_height(0.,east)-4.0,
            '←   候船区      售票处    →',bg,back='到达出口    /    ARRIVAL    ↑')
    hanging(t.sub(.0,17.834,3.831),'↑    出口      M1    公交站',6.868,roof_height(0.,east)-4.231,
            'TAXI    ·    METRO    ·    BUS',bg)
    if east:
        data=['01   西南客运港     涨潮快船     正在登船','02   岬角码头          高速客船     候  船','03   西南客运港     旅客快船     售  票']
    else:
        data=['01   东北客运港      蓝湾明珠     正在登船','02   外岛码头           客货联运     候  船','03   东北客运港      旅客快船     售  票']
    junction.timeboard(t.sub(10.613,10.814),'出 港   •   DEPARTURES',data,bg)
    baggage(t.sub(-5.861,4.365))
    for y,v,n,a in [(3.649,0,4,-1),(4.58,1,4,1),(7.853,2,2,-1),(8.681,2,2,1),
                    (14.588,1,3,-1),(15.473,1,3,1),(18.553,0,3,-1),(19.438,2,3,1)]:
        for i in range(n):
            x=18.981+5.745*i if n==2 else 6.964+5.985*i
            seats(t.sub(x,y,.0,.0 if a<0 else pi),6,(v+east)%4,(5,2,35,20,8,33,16)[(i+round(y)+k)%7])
            s.scene.stats['port_waiting_seats']+=6
    for i in range(2):seats(t.sub(-17.953-2.226*i,17.465,.0,pi*.5),6,i+1,17 if i else 10)
    spot(t,-13.563,12.61,-58.,6,.021,DAILY)
    spot(t,-2.681,12.493,5.,4,.02,RETAIL,TALK)
    spot(t,-1.611,12.633,-173.,19,.02,RETAIL)
    spot(t,-1.115,2.316,171.,3,.019,DAILY)
    spot(t,-2.136,2.436,-9.,4,.018,DAILY,TALK)
    suitcase(t.sub(-1.179,1.717,.0,.239),0)
    walk(t,1.242,1.967,1.242,21.305,.011)
    walk(t,-.481,18.351,-.481,2.136,.011,18)
    walk(t,25.226,11.882,3.644,11.882,.013,20)
    walk(t,-11.972,2.577,-28.761,2.548,.01,-1)
    trace(t,tag+'wait',[(0.,12.,.0),(19.713,12.,.0)])
    b=Mesh()
    for y in (3.771,10.82,17.56):
        floorarrow(b,-.811,y,.034,-pi*.5,EVERGREEN,1.783)
        floorarrow(b,1.146,y,.034,pi*.5,PILOT,1.768)
    for i in range(35):
        for a in (-1,1):
            patchtop(b,69,EVERGREEN,a*2.314,.374+.637*i,.033,.054,.534)
    t.put(b,1)
    s.scene.stats['ferry_halls']+=1

def terminals(p):
    for j in (4,5):
        s=p.sites[j][1]
        bg=departure(s,j==5)
        fit(s,j==5,bg)

