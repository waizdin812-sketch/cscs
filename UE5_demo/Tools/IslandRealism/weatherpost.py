"""South Ferry FM studio, cellular mast and coastal weather garden.

The radio engineer, observer and mast share an access lane on a
surveyed clear lot. Local instruments turn independently of the player.
"""
from waterworks import *
import machinery
from powerstation import cable

CHALK=(.681,.705,.648)
BRICKRED=(.629,.054,.031)
BLACKOUT=(.034,.047,.059)
WHITEOUT=(.781,.793,.747)
COAST=(.029,.221,.257)
WARMTH=(.399,.172,.081)
SHALE=(.068,.106,.114)

def anemometer():
    g=Mesh()
    tube(g,69,BLACKOUT,(0,0,-.075),(0,0,.103),.076,10,.057)
    for j in range(3):
        a=j*2.*pi/3.
        e=np.array([cos(a),sin(a),0])
        facing=np.array([-sin(a),cos(a),0])
        mid=.422*e
        tube(g,68,BRUSH,0.*e,mid,.022,6)
        # A cup is open on the drag side, with a rolled return at its rim.
        def cup(ang,r):
            return mid+.144*(sin(ang)*(e*cos(r)+np.array([0.,0.,sin(r)]))-cos(ang)*facing)
        for k in range(12):
            u=k*pi/6;v=u+pi/6
            for i in range(4):
                p=.048+i*.381
                q=p+.381
                pts=[cup(p,u),cup(p,v),cup(q,v),cup(q,u)]
                n=np.mean(pts,axis=0)-mid
                g.face(69,BRICKRED,pts,normal=n)
                g.face(69,SHALE,pts,normal=-n)
            tube(g,68,PEWTER,cup(pi/2,u),cup(pi/2,v),.012,5)
    return g

def radar():
    g=Mesh()
    # Paraboloid on a pitched yoke, with a separately formed rear rib cage.
    tube(g,68,PEWTER,(0.,.0,-.088),(.0,.0,.494),.546,16)
    tube(g,69,COAST,(0.,.0,.431),(.0,.0,.632),.636,15)
    for side in (-1,1):
        y=side*.738
        g.beam(69,SEAWHITE,(.0,y*.56,.317),(-.128,y,1.819),.296,.34)
        tube(g,68,RIVET,(-.133,y*.812,1.812),(-.133,y*1.328,1.812),.236,10)
    tube(g,69,CHALK,(-.146,-.748,1.804),(-.146,.746,1.804),.195,12)
    tube(g,68,BRUSH,(-.537,0.,1.629),(.389,0.,2.073),.392,12)
    axis=np.array([cos(.432),0,sin(.432)])
    side=np.array([-sin(.432),0.,cos(.432)])
    rise=np.array([0.,1.,0.])
    origin=np.array([.318,.0,2.039])
    def p(k,r,off=.0):
        a=k*pi/18
        return origin+axis*(r*r*.175+off)+r*(side*cos(a)+rise*sin(a))
    s=g.start(69)
    for k in range(36):
        for u in range(5):
            r=.031+.379*u
            quad=[p(k,r),p(k+1,r),p(k+1,r+.379),p(k,r+.379)]
            g.face(69,WHITEOUT,quad,normal=axis)
            g.face(69,CHALK,[q-.061*axis for q in quad],normal=-axis)
            if k%3==0:tube(g,68,PEWTER,p(k,r,-.097),p(k,r+.38,-.094),.051,6)
        tube(g,69,COAST,p(k,1.927,-.029),p(k+1,1.927,-.029),.056,7)
        if k%9==0:tube(g,68,PEWTER,p(k,1.786),origin+1.569*axis,.039,7)
    g.curve(69,s,.86)
    tube(g,69,BRICKRED,origin+1.323*axis,origin+1.723*axis,.215,12,.077)
    return g

def scanner(t):
    g,b,d=Mesh(),Mesh(),Mesh()
    tube(g,0,CEMENT,(0.,.0,-.093),(0.,.0,.493),2.487,20)
    for k in range(4):
        def pt(i,z):
            a=(k+i)*pi*.5+pi*.25
            r=1.883-.061*z
            return r*cos(a),r*sin(a),z
        tube(g,68,CHALK,pt(0,.283),pt(0,12.462),.145,8)
        for j in range(6):
            z=j*2.+.43
            tube(g,68,CHALK,pt(0,z),pt(1,z),.083,6)
            tube(g,68,BRUSH,pt(0,z),pt(1,z+2.),.062,6)
            tube(g,68,BRUSH,pt(1,z),pt(0,z+2.),.062,6)
        for z in (4.387,8.38):tube(g,69,BRICKRED,pt(0,z),pt(1,z),.121,7)
    tube(g,68,SLATE,(.0,.0,12.317),(.0,.0,12.573),2.341,16)
    for i in range(16):
        def deck(j):return (2.223*cos(j*pi/8.),2.223*sin(j*pi/8.),12.556)
        if i not in (11,12):guard(g,b,deck(i),deck(i+1),.934,BRICKRED,True)
    ladder(g,b,0.,-1.817,.248,12.671)
    tube(g,68,CHALK,(.0,.0,12.527),(.0,.0,13.427),.561,15)
    place(t,(g,b,d),11)
    machinery.spin(t.sub(.0,.0,13.415),20,radar,5.717,machinery.SLEW,reach=422,phase=117.)
    footprint(t,.0,.0,4.946,4.967,0,0,1)
    sound(t,'Relay',.0,.0,2.418,18.,.231,gap=(12.,18.))
    sound(t,'Rotor',.0,.0,13.282,42.,.163,3.,pitch=1.317)

@lru_cache(None)
def shelter(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    for j in (-1,1):
        for l in (-1,1):
            x=j*.612;y=l*.398
            cap(g,0,CEMENT,x,y,-.149,.293,.281,.352)
            cap(g,69,CHALK,x,y,.142,.088,.092,1.977)
            for a in range(2):box(d,68,SLATE,x,y*1.139,1.497+a*.557,.037,.022,.062)
        g.beam(68,BRUSH,(-.607,.391*j,.267),(.607,.391*j,1.397),.044,.046)
        g.beam(68,BRUSH,(.607,.391*j,.267),(-.607,.391*j,1.397),.044,.046)
        for i in range(10):
            z=1.467+.07*i
            g.beam(69,CHALK if i%5 else WHITEOUT,(.0,.327*j,z+.041),(.0,.436*j,z-.038),
                   1.196,.024,(1,0,0))
            g.beam(69,CHALK,(.566*j,.0,z+.041),(.65*j,.0,z-.038),.741,.024)
        box(b,68,BRUSH,.523*j,-.469,1.833,.067,.066,.199)
    box(g,69,SHALE,.0,.0,1.781,1.188,.712,.692)
    box(g,69,CHALK,.0,.0,1.384,1.472,.911,.106)
    box(g,69,CHALK,.0,.0,2.174,1.516,1.117,.086)
    box(g,69,WHITEOUT,.0,.0,2.31,1.579,1.149,.094)
    return g,b,d

def garden(s):
    # White Stevenson screens, weighing rain gauge and mast are on
    # natural turf between narrow paths. The central path reaches each bay.
    fence(s,[(10.723,3.818),(4.663,3.818),(4.668,21.967),(22.531,21.962),
             (22.531,3.819),(13.78,3.819)])
    yards.surface(s,12.235,11.211,2.418,21.05,60,CEMENT,.071)
    yards.surface(s,13.381,11.881,15.622,2.132,60,CEMENT,.083)
    for j in range(2):
        t=s.sub(7.531,6.273+2.523*j,.034)
        place(t,shelter(j))
        footprint(t,.0,.0,1.457,.964,0,0,1)
        named(t.sub(.817,-.21,.816,pi*.51),'WX   /   0'+str(j+1),.684,.191,'#193338',style='plain')
    g,b=Mesh(),Mesh()
    for j in range(2):
        x=15.641+3.734*j
        y=7.216
        box(g,0,GRANITE,x,y,.087,1.391,1.396,.329)
        tube(g,69,CHALK,(x,y,.23),(x,y,1.344),.354,14)
        tube(g,68,BRUSH,(x,y,1.321),(x,y,1.423),.458,15)
        tube(b,68,BLACKOUT,(x,y,1.409),(x,y,1.436),.412,15)
        for i in range(12):
            a=i*pi/6.
            tube(b,68,PEWTER,(x+.421*cos(a),y+.421*sin(a),1.369),
                    (x+.536*cos(a),y+.536*sin(a),1.672),.012,5)
        footprint(s,x,y,1.523,1.442,0,0,1)
    x,y=7.561,17.562
    tube(g,0,COBBLE,(x,y,-.091),(x,y,.517),.793,12)
    tube(g,68,CHALK,(x,y,.451),(x,y,9.978),.156,10,.059)
    tube(b,68,CHALK,(x-.807,y,10.),(x+.836,y,10.),.054,7)
    for i in (-1,1):
        tube(b,68,RIVET,(x+i*.79,y,10.),(x+i*.79,y,10.341),.048,6)
    g.beam(69,BRICKRED,(x-.79,y-.397,10.349),(x-.79,y+.327,10.349),.069,.055,(1,0,0))
    box(g,69,BRICKRED,x-.791,y-.313,10.359,.048,.247,.231)
    for j in range(3):
        a=2*pi*j/3.
        base=x+2.217*cos(a),y+2.217*sin(a),.116
        box(g,0,CEMENT,*base,.427,.416,.41)
        tube(b,68,SLATE,base,(x,y,7.516),.018,5)
    machinery.spin(s.sub(x+.79,y,10.361),19,anemometer,141.2,machinery.CUPS,reach=163)
    footprint(s,x,y,4.57,4.649,0,0,1)
    place(s,(g,b),11)
    scanner(s.sub(17.923,17.538,.019))
    yards.post(s.sub(14.77,3.216,.042),'地面观测场','WX   /   01 – 06','#184050')
    measured_path(s,'weather_garden',[(12.21,.591,.059),(12.21,11.83,.08),(19.285,11.83,.083)],True)
    spot(s,10.042,8.483,174.,3,.0,OFFICE)
    walk(s,12.298,4.618,12.274,17.579,.087,6,OFFICE)
    sound(s,'Rustle',7.781,13.133,2.581,18.,.172,pitch=1.27)
    s.scene.stats['meteorology_instruments']+=6

def transmitter(t):
    g,b,d=Mesh(),Mesh(),Mesh()
    # Triangular lattice taper; narrow bands brace the obstruction lights.
    def p(k,z,r=.0):
        a=2*pi*k/3.-.5*pi
        w=3.314-.0648*z+r
        return np.array([cos(a)*w,sin(a)*w,z])
    for i in range(3):
        x,y,z=p(i,.0)
        box(g,0,GRANITE,x,y,.289,1.819,1.754,.953)
        box(b,68,PEWTER,x,y,.803,1.237,1.279,.136)
        for j in range(10):
            u=.65+4.274*j
            h=u+4.274
            c=BRICKRED if j%2 else CHALK
            tube(g,69,c,p(i,u-.021),p(i,h+.047),.157-.006*j,8)
            tube(g,69,c,p(i,h),p(i+1,h),.101,7)
            tube(g,69,c,p(i,u),p(i+1,h),.083,7)
            tube(g,69,c,p(i,h),p(i+1,u),.083,7)
            tube(b,69,c,p(i,(u+h)*.5),p(i+1,(u+h)*.5),.066,6)
    for k,z in enumerate((24.827,35.136,42.751)):
        r=4.224-z*.062
        tube(g,68,BRUSH,(.0,.0,z-.13),(.0,.0,z+.087),r,12)
        for j in range(12):
            def pt(i,h):return r*cos(pi*i/6.),r*sin(pi*i/6.),z+h
            for u in (.49,.971):tube(b,68,CHALK,pt(j,u),pt(j+1,u),.038,6)
            tube(b,68,BRUSH,pt(j,.0),pt(j,.987),.044,6)
        for j in range(3):
            a=j*2.*pi/3.+k*.171
            def at(x,y,h):return np.array([x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),h])
            for side in (-1,1):
                q=at(r-.016,.6*side,z)
                tube(g,68,PEWTER,q-(0.,0.,.224),q+(0.,0.,3.417),.067,7)
                top=at(r+.682,.6*side,z+3.385)
                bottom=at(r+.771,.6*side,z+1.694)
                g.beam(69,WHITEOUT,bottom,top,.459,.222,at(0,1,0))
                for v in (bottom,top):
                    tube(b,68,BRUSH,v,v-.87*at(1.,0,.0),.047,7)
                cable(b,bottom,q,.116,.038,BLACKOUT,4)
                if k==0 and side<0:
                    tube(g,69,CHALK,at(r-.114,.0,1.406+z),at(r+.743,.0,1.406+z),.613,16,.704)
                    tube(g,69,PEWTER,at(r+.715,.0,1.406+z),at(r+.814,.0,1.406+z),.741,17)
    tube(g,68,BRUSH,(0.,.0,41.),(.0,.0,49.174),.146,7,.064)
    tube(g,66,BRICKRED,(0.,.0,49.128),(.0,.0,49.66),.169,9,.112)
    for z in (45.781,46.762,47.761):
        tube(g,69,BRICKRED,(-.443,.0,z),(.443,.0,z),.068,6)
    ladder(b,d,0.,-1.006,1.217,24.938)
    t.put(g,0);t.put(b,11);t.put(d,3)
    # Low-level impact proxies are independent of the skyline.
    solid=Mesh()
    for j in range(3):
        x,y,z=p(j,.0)
        box(solid,32,GRANITE,x,y,.181,1.837,1.765,1.177)
        tube(solid,32,PEWTER,p(j,.531),p(j,9.163),.196,6)
    t.put(solid,10,True)
    footprint(t,.0,.0,7.21,8.644,0,0,1)
    sound(t,'Rotor',.0,.0,23.273,72.,.117,8.,pitch=.747)
    sound(t,'Relay',-3.382,1.317,1.636,20.,.136,4.,gap=(14.,27.))
    t.scene.stats['antenna_panels']+=18

def recorder(t):
    # Foam and timber diffusers alternate with observation windows.
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        x=7.561*side
        for j in range(11):
            y=5.464+.699*j
            c=BLACKOUT if j%2 else SHALE
            box(g,34,c,x,y,1.812,.341,.654,2.76)
            for k in range(4):
                box(d,6,WARMTH if j%4 else BEIGE,x-.187*side,y+.147*(k-1.5),1.843,
                    .044+.122*sin(1.819*j+k)**2,.083,2.713)
        box(g,68,BLACKOUT,side*4.973,4.146,.556,5.932,.263,1.054)
        box(g,68,BLACKOUT,side*4.973,4.146,3.749,5.932,.263,1.922)
        box(g,18,GLASS,side*4.986,4.146,1.94,5.667,.12,1.796)
        for j in (-1,1):
            cap(g,6,OAK,side*4.973+2.877*j,4.146,.0,.176,.267,4.716)
        box(g,34,SHALE,side*5.047,12.986,1.88,4.931,.253,2.972)
        for i in range(18):
            box(b,6,BEIGE,side*5.047+(i-8.5)*.269,12.803,1.867,.168,.214,.447+2.192*sin(i*.37)**2)
        footprint(t,side*4.973,4.146,5.919,.493,0)
        # A pair of 6.5 inch near-fields per console, on isolation feet.
        centre=side*4.716
        for a in (-1,1):
            x=centre+1.357*a
            box(g,68,SLATE,x,9.481,.774,.278,.312,.047)
            box(g,68,BLACKOUT,x,9.481,.978,.247,.322,.369)
            box(b,68,SHALE,x,9.319,.978,.245,.024,.362)
            for r,z in ((.089,.918),(.036,1.092)):
                tube(b,68,BLACKOUT,(x,9.307,z),(x,9.29,z),r,20)
                tube(d,68,BRUSH,(x,9.29,z),(x,9.282,z),r*.83,18,r*.241)
                tube(d,68,BLACKOUT,(x,9.283,z),(x,9.273,z),r*.247,12)
            box(d,66,LEAF,x+.081,9.302,.835,.009,.018,.009)
        box(g,4,WARMTH,centre,9.134,.713,3.542,1.208,.077)
        for j in (-1,1):
            cap(g,68,SLATE,centre+1.358*j,9.141,.0,.082,.999,.707)
            box(b,68,BLACKOUT,centre+1.358*j,9.134,.052,.323,1.124,.082)
        cap(g,6,WARMTH,centre,9.599,.17,2.697,.094,.531)
        footprint(t,centre,9.134,3.702,1.231,0)
        for k in range(2):
            u=side*(4.253+.952*k)
            # Pivot and cable originate beside the console. The microphone
            # sits a hand's breadth from the seated presenter.
            lower=(u+.376*side*(2*k-1),8.828,.756)
            joint=(lower[0]+.081*side,8.665,1.246)
            mic=(u+.072,8.412,1.191)
            tube(b,68,BLACKOUT,lower,joint,.013,8)
            tube(b,68,BLACKOUT,joint,mic,.012,8)
            for j in (lower,joint,mic):
                tube(b,68,PEWTER,j,(j[0],j[1],j[2]+.034),.029,9)
            tube(b,68,BRUSH,mic,(u+.051,8.383,1.054),.031,11)
            tube(d,34,SHALE,(u+.055,8.39,1.123),(u+.047,8.374,1.028),.044,10)
            tube(b,34,BLACKOUT,(u+.047,8.324,1.091),(u+.047,8.312,1.091),.059,16)
            cable(d,joint,mic,.066,.004,BLACKOUT,8)
            box(g,34,COAST,u,8.044,.421,.439,.45,.081)
            tube(b,68,SLATE,(u,8.042,.014),(u,8.042,.431),.052,9)
            for q in range(5):
                theta=q*pi*.4
                x=u+.237*cos(theta);y=8.042+.237*sin(theta)
                tube(b,68,PEWTER,(u,8.042,.162),(x,y,.061),.021,6)
                tube(d,68,BLACKOUT,(x-.025,y,.051),(x+.025,y,.051),.052,7)
            box(g,34,SHALE,u,7.834,.696,.426,.086,.431)
            footprint(t,u,8.036,.514,.632,0)
            if k==0 or side<0:
                spot(t,u,8.166,90.,(4,20,3)[k+int(side>0)],.011,(6,23),SEATED)
        # Seventeen fader strips with rotary EQ, channel status and LED bars.
        box(b,68,BLACKOUT,centre,8.923,.791,1.304,.625,.076)
        for j in range(17):
            x=centre+.071*(j-8)
            box(d,68,BRUSH,x,8.749,.833,.007,.196,.009)
            box(d,69,BRICKRED if j%6==0 else CHALK,x,8.752+.081*cos(5.2*j),.846,.037,.026,.024)
            for n in range(4):
                tube(d,68,COAST if n%2 else PEWTER,(x,8.993+.054*n,.834),(x,8.993+.054*n,.861),.014,8)
            for n in range(1+int(4.91*abs(sin(.591*j)))):
                box(d,66,LEAF if n<4 else AMBER,x,8.896+.011*n,.838,.029,.008,.008)
        for k in (-1,1):
            x=centre+.298*k
            box(g,68,SLATE,x,9.441,.856,.057,.063,.229)
            box(g,68,BLACKOUT,x,9.392,1.09,.573,.068,.344)
            box(b,69,DARKSEA,x,9.351,1.09,.548,.024,.321)
            for n in range(44):
                level=.016+.086*abs(sin(n*.363)*sin(.818*k*n))
                box(d,66,JADEPIPE,x+(n-21.5)*.011,9.33,1.11,.008,.006,level)
                box(d,66,AMBER,x+(n-21.5)*.011,9.33,.998,.008,.006,level*.478)
        # Closed-back headphones left on a desktop stand between shifts.
        x=centre-.978;y=9.016
        box(b,68,BLACKOUT,x,y,.769,.184,.194,.033)
        tube(b,68,BRUSH,(x,y,.768),(x,y,1.015),.009,8)
        tube(b,68,BRUSH,(x,y-.041,1.015),(x,y+.047,1.015),.014,8)
        for a,q in zip(np.linspace(0,pi,19),np.linspace(0,pi,19)[1:]):
            b.beam(68,BLACKOUT,(x+.098*cos(a),y,.916+.117*sin(a)),
                     (x+.098*cos(q),y,.916+.117*sin(q)),.032,.012,(0.,1.,0.))
        for sign in (-1,1):
            tube(d,34,SHALE,(x+.065*sign,y,.904),(x+.107*sign,y,.904),.053,12)
        cable(d,(x-.091,y,.879),(centre-.641,8.808,.811),.081,.004,BLACKOUT,13)
    box(b,68,BLACKOUT,.0,13.079,2.473,4.317,.131,2.44)
    named(t.sub(.0,12.937,2.868),'南 风 渡    /    FM 97.3',3.713,.761,'#163649',style='plain')
    named(t.sub(.0,12.922,2.063),'直 播 中     O N   A I R',2.347,.563,'#9a2724',style='plain')
    place(t,(g,b,d),1)
    for side in (-1,1):bench(t.sub(side*4.874,2.92),2,int(side>0))
    measured_path(t,'studio',[(0.,-5.693,.0),(.0,2.,.01),(0.,11.906,.011),(4.116,11.913,.02)],True)
    sound(t,'Relay',-1.821,9.171,1.347,12.,.162,3.,gap=(8.,14.))
    sound(t,'Duct',4.131,4.917,3.143,19.,.104)
    t.scene.stats['radio_desks']+=2

def yard(p):
    t=parcel(p,'signal',width=6.331,drive=False)
    # Keep both maintenance sheds clear of the guyed radio mast.
    promenade(t,.0,-2.193,5.786,43.426,.073)
    promenade(t,.0,.476,42.153,4.932,.088)
    promenade(t,.0,-19.946,42.374,5.143,.082)
    for side in (-1,1):
        s=t.sub(12.174*side,-16.661,.097)
        title,label,coat,banner=(
            ('南风渡广播站','FERRY  FM   /   97.3',WARMTH,'#6a3523') if side<0 else
            ('南风渡气象站','WEATHER   /   OBSERVATORY',COAST,'#174954'))
        yards.surface(s,.0,-.238,5.687,3.173,52,LIMESTONE,-.007)
        gardenbuilding(s,title,label,16.162,13.339,2 if side<0 else 3,coat,banner,side<0,True,
                       1 if side<0 else 53,4.751)
        landmark(s,title,.0,-2.378,-.013)
        if side<0:recorder(s)
        else:
            import refuge
            refuge.wallmap(s.sub(.0,12.818,2.462))
            for a in (-1,1):
                u=s.sub(3.417*a,6.522,.0,pi)
                billets.desk(u,int(a)+1)
                spot(u,.0,.925,-90.,4 if a<0 else 19,.019,ALL,SEATED)
                footprint(s,3.417*a,6.063,2.377,2.169,0)
                cabinets(s.sub(7.332*a,6.616,.0,-a*pi*.5),5)
                bench(s.sub(4.523*a,1.467,.0,pi),1,0)
            spot(s,-.796,11.361,79.,6,.013,ALL)
            measured_path(s,'met_office',[(.0,-4.313,-.007),(.0,2.076,.026),(.0,9.443,.04),
                                          (5.138,9.437,.021)],True)
            sound(s,'Duct',6.022,7.403,3.739,16.,.127)
            sound(s,'Relay',-.631,10.719,1.681,12.,.178,3.,pitch=.863)
        for y in (-20.716,.411):lamp(t.sub(21.792*side,y,.063,side*pi*.5),1)
    yards.surface(t,-12.974,12.872,17.773,17.673,56,GRANITE,.033)
    transmitter(t.sub(-12.844,13.824,.036))
    fence(t,[(-13.696,4.226),(-21.797,4.226),(-21.797,21.661),
             (-4.118,21.661),(-4.118,4.226),(-10.527,4.226)])
    yards.post(t.sub(-15.137,3.721,.052),'南风渡通信基站','MW   /   SITE  12','#214451')
    landmark(t,'南风渡通信基站',-12.063,3.736,.078)
    measured_path(t,'mast_service',[(-12.01,.037,.079),(-12.037,7.317,.051),
                                     (-7.876,7.313,.05),(-7.876,16.41,.06)],True)
    cabinets(t.sub(-19.73,12.381,.079,-pi*.5),6,1)
    spot(t,-18.318,14.192,176.,5,.072,OFFICE)
    garden(t)
    for side in (-1,1):
        v=side*12.171
        measured_path(t,'ferry_yard_'+str(side),[(.0,-23.434,.069),(.0,-19.649,.077),
                      (v,-19.649,.077),(v,-15.216,.11)],True)
        measured_path(t,'ferry_park_'+str(side),[(.0,-22.311,.064),(.0,.413,.079),
                      (v,.413,.077)],True)
        for j in range(4):
            tree(t,side*22.046,-15.453+j*4.115,j+3,6.348,False,.0)
    walk(t,-18.826,-19.788,-3.922,-19.722,.093,20)
    walk(t,1.138,-18.271,1.061,2.086,.082,4,OFFICE)
    avenues(t,.0,20.969,6.489,1)
    p.stats['broadcast_sites']+=1
