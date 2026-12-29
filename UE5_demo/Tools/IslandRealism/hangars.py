"""Walk-in hangars, maintenance, warehouses and apron rescue."""
from interchange import *
from functools import lru_cache
from math import ceil
import freight,wirework,yards,runway,aeroplanes
from porttown import trace

TRIM=(.096,.141,.146)
LIGHT=(.681,.701,.674)
CLADDING=(.48,.52,.517)
YELLOW_LINE=(.782,.481,.062)
FIRE=(.486,.046,.026)
SERVICE=(.113,.22,.264)

@lru_cache(maxsize=32)
def bent(w,h,rise,c):
    # Clear-span steel truss, tied web and folded column flanges.
    g,d=Mesh(),Mesh()
    r=w*.5-.375
    box(g,68,c,0.,.0,h-.531,w-.31,.373,.232)
    for a in (-1,1):
        x=r*a
        cap(g,0,yards.CONCRETE,x,.0,.0,.712,.714,.902)
        cap(g,68,c,x,.0,.78,.218,.338,h-.688)
        for j in (-1,1):cap(d,68,c,x+.147*j,.0,.816,.069,.491,h-.736)
        g.beam(68,c,(x,.0,h-.134),(0.,.0,h+rise-.119),.37,.264)
        g.beam(68,c,(x,.0,h-2.439),(.843*x,.0,h-.55),.228,.261)
        for i in range(7):
            t=i/7.;k=(i+1)/7.
            x0=x*(1.-t)
            g.beam(68,c,(x0,.0,h-.51),(x0,0.,h-.131+t*rise),.136,.112)
            g.beam(68,c,(x0,.0,h-.51),(x*(1.-k),0.,h-.142+k*rise),.151,.129)
            for j in (-1,1):
                box(d,68,BRUSH,x0,.121*j,h-.454,.33,.038,.356)
        for y in (-.212,.219):box(g,69,YELLOW_LINE,x,y,1.058,.45,.139,1.336)
        for z in (.629,1.081,1.533):box(d,69,BLACK,x,.0,z,.458,.611,.128)
    return g,d

@lru_cache(maxsize=32)
def sliding(w,h,tone):
    g,b=Mesh(),Mesh()
    cap(g,55,tone,0.,.0,0.,w,.197,h)
    for a in (-1,1):
        for z in (.581,h-.337):
            box(g,68,TRIM,0.,a*.121,z,w,.119,.23)
        for i in range(3):
            x=(i-1)*w*.338
            for side in (-1,1):
                box(b,68,BRUSH,x+side*w*.139,a*.119,h*.406,.053,.067,1.226)
            box(g,68,TRIM,x,a*.117,h*.406,w*.297,.061,1.266)
            box(b,68,BLUE,x,a*.149,h*.406,w*.255,.041,.996)
        cap(g,68,TRIM,a*(w*.5-.071),.0,0.,.119,.353,h)
        for i in range(4):
            box(b,69,AMBER,a*(w*.5-.096),-.21,.365+i*.469,.155,.082,.202)
    return g,b

def span(s,w,d,h,rise,trim,tone,section=6.,backdoor=True):
    n=max(2,round(d/section))
    p=s.scene
    # The floor passes continuously through the open apron doors.
    yards.jointed(s,0,d*.5,w+.814,d+.643,60,yards.CONCRETE,.047,4.812)
    footprint(s,.0,d*.5,w,d,2,1,1)
    for a in (-1,1):
        footprint(s,a*w*.5,d*.5,1.12,d,0,1,1)
        p.stats['steel_bays']+=n
    g,b=Mesh(),Mesh()
    cap(g,68,trim,.0,d*.5,h+rise-.031,.55,d+1.259,.255)
    # The top light is physically glazed between the roof sheets.
    for a in (-1,1):
        x=a*w*.5
        for i in range(9):
            u=i/9.;v=(i+1.)/9.
            x0=x*u;x1=x*v
            z0=h+rise*(1.-u)
            z1=h+rise*(1.-v)
            clear=i==3
            for y,side in ((0.,-1),(d,1)):
                if i==8:
                    g.face(55,tone,[(x0,y,z0),(x1,y,z1),(x0,y,h)],normal=(0,side,0))
                else:
                    g.face(55,tone,[(x0,y,z0),(x1,y,z1),(x1,y,h),(x0,y,h)],normal=(0,side,0))
                g.beam(68,trim,(x0,y,z0),(x1,y,z1),.872,.393)
                if i<8:box(g,68,trim,x0,y,h+(z0-h)*.5,.118,.219,z0-h)
            # Folded roof with top and underside, exposed purlins, ridge trim.
            g.beam(70 if clear else 55,GLASS if clear else tone,(x0,d*.5,z0+.071),(x1,d*.5,z1+.071),d+.629,.133)
            box(g,68,trim,x1,d*.5,z1-.123,.143,d+.415,.201)
            if clear or i in (0,2,4):
                for j in range(2*n+1):
                    y=j*d/(2*n)
                    b.beam(68,BRUSH,(x0,y,z0+.138),(x1,y,z1+.138),.062,.068)
        cap(g,0,yards.FERRO,x,d*.5,-.26,.293,d,.964)
        cap(g,55,tone,x,d*.5,.692,.218,d,h-3.829)
        cap(g,55,trim,x,d*.5,h-1.154,.233,d,1.171)
        cap(g,70,GLASS,x,d*.5,h-3.151,.079,d,2.06)
        for k in range(n*4+1):
            cap(b,68,trim,x,k*d/(4*n),h-3.184,.184,.076,2.191)
        for z in (.733,1.121,h-3.166,h-1.211,h-.076):
            box(g,68,trim,x,d*.5,z,.293,d,.15)
        box(g,68,BRUSH,x+a*.18,d*.5,h-.251,.202,d+.601,.177)
        for k in (0,n//2,n):
            y=d*(.039+.922*k/n)
            tube(g,68,BRUSH,(x+.209*a,y,-.159),(x+.209*a,y,h-.254),.093,7)
            for z in (1.064,2.781,h-.986):box(b,68,trim,x+.193*a,y,z,.251,.229,.087)
        bw=w*.5-(1.31 if backdoor else .0)
        cap(g,55,tone,a*(w-bw)*.5,d,.0,bw,.207,h)
        for z in (.769,2.908,h-1.227):
            box(g,68,trim,a*(w-bw)*.5,d,z,bw,.323,.155)
        footprint(s,a*(w-bw)*.5,d,bw,.482,0,1,1)
    if backdoor:
        cap(g,55,tone,.0,d,3.271,2.643,.206,h-3.251)
        for a in (-1,1):cap(g,68,trim,a*1.29,d,.0,.138,.419,3.383)
        box(g,68,trim,.0,d,3.313,2.794,.419,.168)
        for a in (-1,1):bollard(s.sub(1.519*a,d+.416,.037),AMBER)
    for j in range(n+1):
        t=s.sub(0.,j*d/n,.0)
        frame,details=bent(w,h,rise,trim)
        t.put(frame,10,True);t.put(details,1)
        if j>0:
            for x in ((-w*.296,0.,w*.296) if w>=29. else (-w*.242,w*.242)):
                lightwell(t.sub(x,-.35,h-1.112),3.724 if w>19. else 2.329,.696)
    s.put(g,10,True);s.put(b,1)
    p.stats['service_halls']+=1

def tools(s,c=FIRE):
    g,b=Mesh(),Mesh()
    cap(g,69,c,.0,.0,.107,.788,.51,.831)
    for x in (-.319,.319):
        for y in (-.194,.194):
            tube(b,69,BLACK,(x-.029,y,.064),(x+.029,y,.064),.068,7)
    for j in range(5):
        box(b,69,c,0.,-.269,.211+.146*j,.711,.044,.129)
        box(b,68,ALLOY,0.,-.298,.257+.145*j,.621,.035,.037)
    box(g,68,BRUSH,.0,.0,.963,.829,.563,.087)
    for i in range(3):box(b,68,IRON,.104*i,-.04,1.021,.043,.317,.036)
    s.put(g,10,True);s.put(b,1)

def wide(s,base=False):
    w=52.;d=43.;h=14.61
    lead=wirework.OLIVE if base else SERVICE
    tone=wirework.MOSS if base else LIGHT
    span(s,w,d,h,4.592,lead,tone)
    g,b=Mesh(),Mesh()
    cap(g,55,lead,0.,0.,12.718,w,.259,h-12.718)
    for a in (-1,1):
        box(g,68,TRIM,0.,.366*a,12.822,w+.631,.502,.273)
        for i in range(3):
            t=s.sub(a*(22.61-.332*i),.514*i+.419)
            frame,detail=sliding(6.077,12.698,tint(tone,.956+i*.039))
            t.put(frame,10,True);t.put(detail,1)
        for j in range(5):
            z=.232+j*.784
            box(b,69,AMBER,a*18.977,1.193,z,.042,1.383,.378)
        box(g,68,TRIM,a*19.011,1.18,6.422,.105,1.487,12.673)
        for x in (18.12,20.513):bollard(s.sub(a*x,-.813,.054),AMBER)
        for i in range(5):
            y=5.521+i*7.131
            for x in (18.748,22.512):patchtop(b,59,YELLOW_LINE,a*x,y,.064,.076,7.127)
            patchtop(b,59,YELLOW_LINE,a*20.633,y-3.55,.064,3.849,.08)
        for y in (9.751,29.611):
            freight.rack(s.sub(23.822*a,y,.052,pi*.5*a),3,int(y+a*2))
        for i in range(6):
            cap(g,69,lead,a*25.746,3.411+i*7.319,.523,.381,.571,10.527)
            tube(b,68,BRUSH,(24.829*a,3.411+i*7.319,.116),(24.829*a,3.411+i*7.319,1.241),.204,9)
    patchtop(b,59,YELLOW_LINE,0.,14.222,.063,.119,33.)
    patchtop(b,59,LINEN,0.,5.719,.066,28.788,.126)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(0.,-.514,14.221),'飞 行 勤 务    /    01' if base else '北 湾 机 务    /    A 1',
          17.433,2.156,'#2b362b' if base else '#154757',material=68,kind=11,style='transit',
          second='AIR SERVICE' if base else 'AIRCRAFT MAINTENANCE')
    for a in (-1,1):
        for i in range(3):tools(s.sub(a*(10.753+i*.976),6.312+i*.603,.051,.43*a),lead if i%2 else FIRE)
    s.scene.stats['hangars']+=1

def depot(s,title,labels,style=0,depth=23.,w=8.22,parked=(),closed=(),bg=None):
    """Multipurpose steel shed. All open bays share a through aisle."""
    n=len(labels);spanx=w*n
    lead,tone,ink=((FIRE,LIGHT,'#912413'),(wirework.OLIVE,wirework.MOSS,'#283427'),
                   (SERVICE,CLADDING,'#103e54'),(TRIM,yards.TAUPE,'#303938'))[style]
    if bg is None:bg=ink
    span(s,spanx,depth,8.418,2.261,lead,tone,section=5.78)
    g,b=Mesh(),Mesh()
    cap(g,55,lead,.0,0.,5.783,spanx,.272,2.644)
    for j,x in enumerate(np.linspace(-spanx*.5,spanx*.5,n+1)):
        cap(g,68,lead,x,.0,.0,.416,.527,6.427)
        cap(g,0,yards.TAUPE,x,.0,.052,.591,.681,1.293)
        for z in (.443,.983):
            box(b,69,AMBER,x,.0,z,.604,.696,.267)
        bollard(s.sub(x,-1.327,.056),AMBER)
        if j==n:continue
        u=x+w*.5
        h=5.569 if j not in closed else .083
        footprint(s,x,.0,.712,1.262,0)
        cap(g,55,tone,u,-.102,h,w-.397, .219,6.361-h)
        cap(g,68,TRIM,u,-.136,h,w-.403,.315,.176)
        for k in range(30):
            z=h+.28+k*.194
            if z>=6.32:break
            box(b,68,yards.FERRO,u,-.224,z,w-.447,.044,.039)
        if j in closed:
            footprint(s,u,.0,w,.52,0)
            for k in range(-2,3):
                box(b,68,TRIM,u+k*w*.162,-.241,1.786,w*.123,.103,.521)
                box(b,68,BLUE,u+k*w*.162,-.303,1.786,w*.109,.053,.439)
        for a in (-1,1):
            patchtop(b,59,YELLOW_LINE,u+a*(w*.5-.721),7.689,.062,.118,20.)
            box(b,68,TRIM,u+a*(w*.5-.263),-.218,2.913,.119,.108,5.799)
            box(b,66,GLINT,u+a*w*.379,-.169,6.751,.746,.17,.183)
        named(s.sub(u,-.252,6.979),str(labels[j]),w*.533,.993,bg,material=68,style='plain')
        if j<len(parked) and parked[j]>=0:freight.truck(s.sub(u,5.691+1.177*(j%3),.057),parked[j])
    named(s.sub(.0,-.592,8.858),title,min(15.191,.617*spanx),1.616,bg,material=68,kind=11,style='transit')
    for x in (-spanx*.36,spanx*.36):
        t=s.sub(x,depth-2.354,.052)
        freight.rack(t,2,int(abs(x)*3))
        tools(t.sub(1.24,-1.324),lead)
    s.put(g,10,True);s.put(b,1)
    s.scene.stats['garage_bays']+=n

def aviation(p):
    s=p.sites[2][1]
    # North hangar receives a complete airframe, allow clearance for its tail.
    t=s.sub(-131.498,36.343,.0,pi)
    wide(t)
    aeroplanes.jet(t.sub(.0,20.291,.059),1)
    steps=t.sub(-2.763,6.953,.059,-pi*.5)
    frame,steel=aeroplanes.stairtruck()
    steps.put(frame,10,True);steps.put(steel,1)
    spot(steps,0.,-1.843,90,6,2.092,DAILY)
    for a in (-1,1):
        for i in range(3):
            t.sub(a*(6.352+i*3.912),10.277+i*.317,.061).put(runway.cone(),1)
        walk(t,a*19.622,5.713,a*19.622,34.387,.056,5 if a>0 else 6,DAILY)
        walk(t,a*10.46,3.985,a*18.213,3.871,.056,6,ALL)
        spot(t,a*6.791,13.574,87.,5 if a<0 else 6,.055,ALL)
    freight.forklift(t.sub(13.219,12.611,.051,-.397),0,0)
    freight.truck(t.sub(-17.798,34.151,.057,.398),3)
    walk(t,7.816,40.31,17.744,40.277,.058,5)
    for k in range(3):
        spot(t,16.367+.35*k,24.391+.923*k,-39.-k*103,(6,4,9)[k],.056,DAILY,TALK)
    trace(t,'ap_service',[(-11.443,-5.788,.063),(-11.458,3.771,.083),(-17.572,3.936,.066)])
    # Fire station and freight offices. A fire lane between them continues
    # past the tower and apron gate without crossing the jet stands.
    yards.surface(s,132.522,14.928,65.33,42.642,60,yards.CONCRETE,.034)
    u=s.sub(134.657,35.641,.0,pi)
    depot(u,'北 湾    /    机 场 消 防',('01   救 援','02   灭 火','03   备 勤','04   特 勤'),0,22.,8.113,(0,0,-1,-1),(3,))
    import fleet
    fleet.response(u.sub(4.18,3.19,.061),True)
    for x in (-9.146,-1.334,6.973):
        spot(u,x,1.741,-98.,15,.061,ALL)
        tools(u.sub(x,9.731,.056,-.36))
    walk(u,-13.342,-2.497,16.731,-2.669,.067,15)
    spot(u,8.471,-2.769,-5.,6,.042)
    spot(u,9.511,-2.647,-172.,15,.042)
    trace(u,'ap_fire',[(0.,-5.26,.074),(0.,-3.033,.081),(.921,-2.623,.082),(.957,13.118,.065)])
    for i in range(2):
        freight.truck(s.sub(108.462+i*5.281,17.773,.046,pi),3)
    for i in range(3):
        for j in range(2):
            freight.container(s.sub(154.81+i*2.69,9.181+8.111*j,.044,.016),i+j,i*3+j)
    freight.forklift(s.sub(155.939,26.566,.046,-1.571),0,3)
    for i in range(3):
        spot(s,153.285+i*1.145,22.671+.581*sin(i),76.,5+i%2,.056,DAILY)
    # Complete security boundary, following the apron shoulders. At the
    # service gates a separate raised arm keeps a foot passage open.
    for a in (-1,1):
        q=72.*a
        wirework.fence(s,a*66.,.082,a*67.745,.082)
        wirework.fence(s,76.329*a,0.,a*(104.9 if a<0 else 126.568),0.)
        t=s.sub(q,-.472,.043)
        wirework.reader(t.sub(-4.,0.),True,True)
        wirework.reader(t.sub(4.,0.),False,False)
        wirework.booth(t.sub(a*6.645,-2.691))
        yards.surface(t,0.,20.971,10.338,44.611,8,ASPHALT,.008)
        for lane in (-1,1):
            yards.surface(t,6.133*lane,21.364,1.947,39.884,52,yards.PAVEMENT,.083)
        yards.post(t.sub(a*5.158,1.086,.032),'机坪通道','STAFF   /   ACCESS')
        spot(t,-2.897,.787,6.,9,.03,ALL)
        spot(t,1.281,1.805,68.,10,.03,DAILY)
        trace(t,'ap_gate%d'%int(a),[(-1.641,-8.47,.042),(-1.641,6.611,.038)])
    # The security fence turns along the sides of the apron to meet a
    # perimeter track following both ends of the runway.
    wirework.fence(s,-158.,0.,-176.,0.)
    wirework.fence(s,136.411,0.,176.,0.)
    wirework.reader(s.sub(127.82,-1.104,.045),True,True)
    wirework.booth(s.sub(139.335,-2.886,.04))
    yards.surface(s,83.961,8.117,12.967,2.581,52,yards.PAVEMENT,.113)
    yards.surface(s,89.,12.596,2.774,9.711,52,yards.PAVEMENT,.105)
    yards.crossing(s.sub(72.,8.117,.0,pi*.5),10.521,2.44,.065)
    yards.post(s.sub(90.897,9.681,.074,pi*.5),'塔 台   →','CONTROL')
    yards.lane(s.sub(132.,5.77,.0,pi*.5),18.47,8.311,.059)
    for a in (-1,1):
        wirework.run(s,[(a*176,0),(a*176,134.),(a*156,164.),(a*156,186.),(a*662,186.),(a*675.,197.),(a*675.,266.)])
    wirework.fence(s,-675.,266.,675.,266.)
    yards.surface(s,-92.816,17.321,18.56,8.514,60,yards.CONCRETE,.034)
    for i in range(4):
        freight.pallet(s.sub(-86.746-3.114*i,17.317,.036,pi*.11*i),i%4)
    freight.forklift(s.sub(-99.161,18.158,.048,1.62),2,-1)
    p.destination('北湾机场 · 机务库',s,-121.228,38.016,.067)
    p.destination('北湾机场 · 消防站',s,134.,38.131,.067)
