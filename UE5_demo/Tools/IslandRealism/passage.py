"""Two different moored passenger vessels with boardable main and upper decks.
The regional survey stores the original southwest hull in its static surfaces.
Only faces inside that berth are replaced. The ferry route data is untouched.
"""
from marine import *
from porttown import trace
from junction import BOARD,SUN,BRASS,PINE,POST
from junctiontrain import seat
from aeroplanes import shell
import shopfit
from math import atan2

SAPPHIRE=(.021,.089,.147)
MARINE=(.03,.219,.23)
RED=(.647,.066,.026)
CHARCOAL=(.071,.088,.093)
SAIL=(.793,.812,.78)
COPPER=(.777,.412,.124)
VINYL=(.334,.387,.372)
CREW=(.167,.236,.268)
LIGHTBLUE=(.197,.348,.377)

def oldship(p):
    s=p.sites[4][1]
    count=0
    for j in (6,7):
        _,v,f=p.legacy[j]
        x,y=s.local(v[:,:2]*.01).T
        ship=(abs(x)<113.22)&(y<-19.64)&(y>-52.47)
        remove=ship[f].all(1)
        count+=int(remove.sum())
        if j in p.removals:
            remove|=np.unpackbits(np.frombuffer(p.removals[j],dtype='u1'),bitorder='little')[:len(f)].astype(bool)
        p.removals[j]=np.packbits(remove,bitorder='little').tobytes()
    assert 35000<count<94000,count
    p.stats['old_static_ship']=count

def lifeline(g,b,a,c,post=SALT,top=TEAK,base=0.,plank=True):
    v=np.subtract(c,a)
    n=max(1,round(np.linalg.norm(v)/2.633))
    def pos(f,h):return (*((np.array(a)+f*v)[:2]),base+h)
    if plank:g.beam(68,post,pos(0.,.074),pos(1.,.074),.14,.128,(0,0,1))
    g.beam(4,top,pos(0.,1.124),pos(1.,1.124),.084,.103,(0,0,1))
    g.beam(68,post,pos(0.,.62),pos(1.,.62),.043,.045,(0,0,1))
    for i in range(n+1):
        tube(b,68,post,pos(i/n,.054),pos(i/n,1.106),.032,6)
        if i%2==0:tube(b,68,BRUSH,pos(i/n,.094),pos(i/n,.186),.072,7)
    for h in (.258,.437,.836,.973):b.beam(68,post,pos(0.,h),pos(1.,h),.016,.018,(0.,0.,1.))

def hull(s,r,length,fast):
    main=MARINE if fast else SAPPHIRE
    # Several separate frames shape the sheer, chine, raised foredeck
    # and boot stripe. A second slender underwater hull supports the cat.
    shape=[(-.50,.746,0.),(-.492,.884,.0),(-.466,.957,0.),(-.417,1.,0.),(.272,1.,.0),
          (.332,.974,.0),(.377,.904,.051),(.427,.731,.497),(.482,.319,1.179),(.5,.063,1.537)]
    for j,((x0,w0,h0),(x1,w1,h1)) in enumerate(zip(shape,shape[1:])):
        x0*=length;x1*=length
        t=s.sub((x0+x1)*.5,0.)
        g,b,d=Mesh(),Mesh(),Mesh()
        def frame(x,w,h,side):
            z=.0 if fast else -2.87
            x-=.5*(x0+x1)
            return [(x,w*y*r*side,v)for y,v in [(0.,h),(.988,h),(1.,h-.166),(1.,h-.551),
                    (.998,h-.813),(.997,-1.787+h*.516),(.982,-3.107+h*.127),(.954,-3.483),
                    (.916,-3.722),(.799,-5.39),(.586,-7.262+z*.174),(.164,-7.831+z*.196),(.0,-7.911+z*.133)]]
        for side in (-1,1):
            a=frame(x0,w0,h0,side);q=frame(x1,w1,h1,side)
            for k,(m,c) in enumerate([(4 if not fast else 52,WOOD if not fast else VINYL),
                    (69,SALT),(69,main),(69,PILOT),(69,SAIL),(69,main),(69,main),(69,RED),
                    (69,OXIDE),(69,OXIDE),(69,TAR),(9,TAR)]):
                if fast and k>=5:continue
                pts=[a[k],q[k],q[k+1],a[k+1]]
                g.face(m,c,pts if side>0 else pts[::-1])
            if j in (0,8):
                row=a if j==0 else q
                for k in range(1,5 if fast else 11):
                    z=row[k][2]
                    z1=row[k+1][2]
                    if abs(z-z1)<.01:continue
                    g.face(69,main,[row[k],row[k+1],(row[k][0],0.,z1),(row[k][0],0.,z)],normal=(-1 if j==0 else 1,0,0))
            if j==3:
                # The passenger gate is the only break on the quay side.
                start=a[1][0];end=q[1][0];mid=-(x0+x1)*.5
                for x,y in ([(start,mid-2.441),(mid+2.441,end)]if side<0 else[(start,end)]):
                    lifeline(g,b,(x,.984*r*side),(y,.984*r*side))
                for x in np.arange(start+.682,end,2.526):
                    if abs(x-mid)<2.451:continue
                    tube(b,68,TAR,(x,side*(r-.41),-1.245),(x,side*(r+.063),-1.245),.244,10)
                    tube(b,68,BRUSH,(x,side*(r+.041),-1.245),(x,side*(r+.071),-1.245),.187,10)
                for x in np.arange(start+2.32,end,8.431):
                    if abs(x-mid)<2.993:continue
                    ring(d,x,(r-.039)*side,.729,.361,.092,FLAME,True)
            else:
                for z in (.36,1.101):
                    tube(g,68,SALT,np.add(a[1],[0,0,z]),np.add(q[1],[0,0,z]),.049,7)
                for k in np.linspace(.0,1.,max(2,round((x1-x0)*.54))):
                    u=np.array(a[1])*(1-k)+k*np.array(q[1])
                    tube(b,68,SALT,u,u+[0.,0.,1.113],.038,7)
            tube(b,69,TAR,a[4],q[4],.112,7)
            if j<7:
                pos=(np.array(a[2])+q[2])*.5
                box(b,68,BRUSH,*pos,.163,.161,.285)
        t.put(g,10,True);t.put(b,11);t.put(d,3)
    g,b=Mesh(),Mesh()
    lifeline(g,b,(-.5*length,-.74*r),(-.5*length,.74*r))
    if fast:
        for a in (-1,1):
            # Rotated fair hull sections, tapering to a split bow.
            c=Mesh()
            rows=[(-x*length,.0,-3.744+z,1.842*w,2.821*w+.079)for x,w,z in shape[::-1]]
            shell(c,69,main,rows,16)
            s.sub(.0,a*r*.676,.0,pi*.5).put(c,10,True)
            for x in np.arange(-length*.44,length*.419,3.817):box(g,68,POST,x,a*r*.316,-1.826,.27,r*.492,.444)
    for a in (-1,1):
        for x in (-.421*length,.27*length):
            bollards(s.sub(x,a*(r-1.728),.092),True)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0.,0.,length*.85,2.*r,2,0,1)

def gangway(s,r,key):
    # Boarding at X=0, landing spanning the water gap to the actual quay.
    t=s.sub(.0,-r+.483)
    g,b=Mesh(),Mesh()
    cap(g,68,PEWTER_GREY,0.,-1.86,-.102,4.769,4.15,.181)
    for j in range(22):
        box(b,68,BRUSH,0.,.061-.183*j,.088,4.586,.022,.014)
    for a in (-1,1):
        lifeline(g,b,(2.274*a,-3.88),(2.274*a,.113),SAIL,TEAK,.047)
        patchtop(b,69,PILOT,a*2.117,-1.861,.102,.093,3.983)
        tube(g,68,SALT,(a*2.28,-3.813,.057),(a*2.28,-3.813,3.308),.087,8)
    t.put(g,10,True);t.put(b,1)
    named(t.sub(0.,-3.813,3.055),'登 船 口    /    GATE   '+str(key),4.766,.751,BOARD,material=68,style='transit',back=True)
    spot(t,-1.424,-2.449,16.,10,.097,ALL,TALK)
    spot(t,1.589,-1.283,-161.,3,.097,DAILY)
    footprint(t,0.,-2.164,3.971,6.939,2,0,1)
    trace(s,'boarding'+str(key),[(0.,-r-5.773,.083),(.0,-r+.391,.094),(0.,-r+3.721,.079),(.0,-.193,.078)])

PEWTER_GREY=(.412,.459,.468)
def stay(s,x0,x1,r,center,opening):
    # The handrail runs across the back of the stairwell. Leave both
    # flight exits open on the forward side of each landing.
    g,b=Mesh(),Mesh()
    if not opening:
        cap(g,4,WOOD,(x0+x1)*.5,0.,-.222,x1-x0,2*r,.222)
    else:
        for u,v in ((x0,center-1.623),(center+1.623,x1)):
            cap(g,4,WOOD,(u+v)*.5,.0,-.222,v-u,2.*r,.222)
        for a,c in ((-r,-2.499),(2.433,r)):cap(g,4,WOOD,center,(a+c)*.5,-.223,3.247,c-a,.223)
        lifeline(g,b,(center-1.684,2.533),(center+1.684,2.533))
        for a in (-1,1):lifeline(g,b,(center+1.697*a,-2.49),(center+1.697*a,2.49))
    for a in (-1,1):
        lifeline(g,b,(x0,a*(r-.166)),(x1,a*(r-.166)))
        x=x0 if a<0 else x1
        lifeline(g,b,(x,.0-r+.183),(x,r-.183))
        for z,c in ((-.109,SALT),(-.231,CREW)):
            box(g,69,c,(x0+x1)*.5,a*(r-.041),z,x1-x0,.151,.184)
    s.put(g,10,True);s.put(b,1)

def bulkhead(s,span,main,h=3.375,opening=1.591):
    # Alternating panel sizes leave a fully clear, raised portal at the mid point.
    g,b=Mesh(),Mesh()
    n=max(1,round((span-opening*2)/4.719))
    w=(span*.5-opening)/n
    for side in (-1,1):
        for j in range(n):
            x=side*(opening+w*(j+.5))
            box(g,69,SAIL,x,0.,.356,w,.192,.712)
            box(g,69,SAIL,x,0.,h-.393,w,.192,.786)
            box(g,69,main,x,.0,h-.431,w,.235,.294)
            box(g,68,CREW,x,0.,.746,w,.241,.116)
            box(g,68,SALT,x,0.,h-.786,w,.156,.102)
            box(g,70,LIGHTBLUE,x,0.,h*.5,w,.042,h-1.47)
            box(g,69,SAIL,x+side*(w*.5-.127),.0,h*.5,.254,.248,h)
            for t in (-1,1):
                box(b,68,BRUSH,x+t*(w*.5-.291),.0,h*.5,.045,.164,h-1.524)
                box(b,68,CREW,x,.0,h-1.213,w,.094,.059)
                if j%3==0:
                    tube(b,68,BRUSH,(x-w*.397,t*.21,.966),(x+w*.405,t*.21,.966),.033,7)
        box(g,68,CREW,opening*side,0.,h*.5,.228,.288,h)
        box(b,68,SALT,opening*side,0.,1.19,.251,.333,.127)
        box(b,66,LAMP,opening*side,.0,2.779,.221,.331,.185)
        box(b,69,main,opening*side,0.,.295,.238,.311,.209)
    box(g,69,SAIL,.0,0.,(h+2.574)*.5,opening*2,.197,h-2.574)
    box(b,68,CREW,.0,.0,2.532,opening*2,.257,.119)
    s.put(g,10,True);s.put(b,1)

def rows(s,n,k,full,style):
    g,b,d=Mesh(),Mesh(),Mesh()
    for j in range(n):
        x=1.173*j
        for i in range(k):
            y=1.041*i
            u=s.sub(x,y,0.,pi*.5)
            chair,back=seat(style)
            u.put(chair,10,True);u.put(back,3)
            if (17*j+i+full)%9 in (1,4):
                spot(u,.216,.028,-90,-1,.018,DAILY,SEATED)
                if (j+full)%4==0:spot(u,-.216,.029,-85,4,.018,RETAIL,CHAT)
        if j%2==0:
            box(b,67,LAMP,x,(k-1)*.52,3.296,.266,k*.947,.094)
            tube(g,68,SALT,(x,k*1.041-.529,.0),(x,k*1.041-.529,3.441),.076,7)
            box(b,68,BRUSH,x,(k-1)*.52,2.229,.097,k*1.024,.061)
            box(b,68,BRUSH,x,k*1.041-1.,2.774,.057,.068,1.043)
    for h,w,c in ((2.294,.687,SAIL),(2.397,.051,BRUSH)):
        box(b,68,c,(n-1)*.586,k*1.041-1.,h,1.173*n,w,.144)
    s.put(g,10,True);s.put(b,1)
    s.scene.stats['ferry_seats']+=n*k*2

@lru_cache(maxsize=3)
def mess(accent):
    g,b=Mesh(),Mesh()
    box(g,4,WOOD,.0,.0,.792,1.628,.809,.104)
    box(g,68,BRUSH,.0,.0,.347,.345,.336,.694)
    for a in (-1,1):
        y=a*.791
        box(g,68,CREW,.0,y,.213,1.621,.464,.413)
        box(g,51,accent,.0,y,.426,1.694,.551,.138)
        g.beam(51,accent,(0.,y+a*.232,.414),(.0,y+a*.306,1.074),1.675,.177,(1,0,0))
        for i in (-1,1):
            x=i*.421
            tube(b,22,MILK,(x,a*.183,.844),(x,a*.183,.892),.161,10,.179)
            if i==a:tube(b,22,SALT,(x+.254,a*.124,.844),(x+.254,a*.124,.972),.058,9,.066)
    shopfit.condiments(b,.091,.024,.844)
    return g,b

def lounge(s,r,length,fast,k):
    u=s.sub(.0,.0,H)
    main=MARINE if fast else SAPPHIRE
    centre=-5.946
    x0=-.401*length;x1=.303*length
    stay(u,x0,x1,r-.74,centre,True)
    a=x0+2.328;c=x1-2.118
    w=r-2.489
    # Make the large passenger gate coincide with the gangway. The
    # longer stern run has its own service hatch beside the coffee bar.
    span=c*2
    for i in (-1,1):
        bulkhead(s.sub(.0,i*w),span,main)
        bulkhead(s.sub(a if i<0 else c,.0,.0,pi*.5),w*2,main)
        named(s.sub(.0,w*i,2.965,pi if i>0 else 0.),'快 船 客 舱' if fast else '一 层   /   客 舱',3.134,.603,
              '#16454e' if fast else '#0b2a45',style='transit',material=68)
    g,b=Mesh(),Mesh()
    for i in (-1,1):
        box(g,69,SAIL,(a-c)*.5,i*w,1.681,-a-c,.229,3.362)
        box(g,69,main,(a-c)*.5,i*w,2.938,-a-c,.268,.296)
        for x in np.arange(a+.719,-c-.316,1.712):
            tube(b,68,BRUSH,(x,i*(w-.144),1.762),(x,i*(w+.144),1.762),.417,11)
            tube(b,69,OCEAN,(x,i*(w-.153),1.762),(x,i*(w+.153),1.762),.329,11)
        for x in np.linspace(a,c,round((c-a)/4.826)+1):
            if abs(x)<2.911:continue
            tube(g,68,SALT,(x,(r-1.049)*i,.0),(x,(r-1.049)*i,3.46),.109,8)
            box(b,67,LAMP,x,(r-1.744)*i,3.402,.944,.18,.067)
        # Independent rows of sprung seats, overhead luggage carriers
        # and seat lamps, with a transverse aisle between groups.
        for j,(lo,hi) in enumerate(((2.994,(c+.161)*.51),((c+.161)*.51+1.416,c-1.157))):
            n=max(2,int((hi-lo)/1.173)+1)
            for h in range(1 if fast else 2):
                row=1.713+3.636*h
                step=2 if h==0 else 3
                t=s.sub(lo,row if i>0 else -row-(step-1)*1.041)
                rows(t,n,step,j+2*h+k+i,h+k-1 if h==0 else 2)
        for x in np.arange(-12.837,a+9.28,-3.677):
            t=s.sub(x,i*(w-1.389),0.,pi*.5)
            solid,detail=mess(MARINE if fast else PLUM)
            t.put(solid,10,True);t.put(detail,3)
            if int(abs(x))%3:
                spot(t,i*.421,.759,-89.,-1,.044,RETAIL,SEATED)
            box(b,67,LAMP,x,i*(w-1.523),3.36,.619,.184,.106)
    stair(g,b,centre,-2.499,0.,22,IRON)
    # The enclosed service bay and the exterior baggage deck are
    # separate from the landing so there is a clear through route.
    box(g,69,main,centre,2.561,1.715,3.247,.23,3.43)
    named(s.sub(centre,2.697,1.709,pi),'救 生 衣   /   LIFE VEST',2.393,.574,'#a23418',style='transit',material=68)
    for i in (-1,1):
        box(b,68,SALT,centre+i*1.676,-.029,1.696,.104,5.082,3.361)
        box(b,68,CREW,centre+i*1.668,-2.565,1.71,.174,.19,3.437)
    named(s.sub(centre,-2.593,2.894),'↑    观 景 甲 板',3.196,.596,BOARD,style='transit',material=68)
    s.put(g,10,True);s.put(b,1)
    t=s.sub(a+2.274,1.019,.0)
    if fast:
        concession(t,main)
    else:
        shopfit.indoor(shopfit.bistro)(t.sub(2.13,.0),8.191,w-.979,main)
        spot(t,-.971,3.932,2.,4,.017,RETAIL,TALK)
    spot(s,-3.038,1.199,-116.,4,.012,DAILY,TALK)
    spot(s,-3.275,.199,73.,3,.012,DAILY)
    for i in (-1,1):
        walk(s,3.699*i,i*.132,c-2.689 if i>0 else -1.948,i*.131,.01,-1,DAILY)
        walk(s,c-3.283,i*(w+.706),a+3.216,i*(w+.706),.01,-1,DAILY)
    spot(s,c+2.604,1.794,53.,6,.01,DAILY)
    tag='vessel'+str(k)
    trace(s,tag+'front',[(0.,.0,.0),(c+2.422,.0,.0)])
    trace(s,tag+'climb',[(0.,-3.888,.0),(centre-.813,-3.888,.0),
           (centre-.813,-2.499,.0),(centre-.813,.757,H*.5),(centre-.813,1.379,H*.5),
           (centre+.813,1.379,H*.5),(centre+.813,.757,H*.5),(centre+.813,-2.499,H),
           (centre+.813,-3.636,H),(2.66,-3.636,H)])
    trace(s,tag+'lee',[(0.,-r+1.783,.0),(a+1.272,-r+1.783,.0)])
    return u,x0,x1

def concession(t,main):
    g,b=Mesh(),Mesh()
    box(g,4,TEAK,1.216,2.199,.55,.836,3.866,1.099)
    box(g,0,MILK,1.216,2.199,1.107,.991,3.976,.11)
    shopfit.till(b,1.287,3.411,1.165)
    for i in range(12):
        x=1.224
        y=1.21+(i%4)*.143
        h=1.164+(i//4)*.151
        tube(b,69,(main,RED,SALT)[i%3],(x,y,h),(x,y,h+.15),.071,9)
    t.put(g,10,True);t.put(b,3)
    spot(t,.0,1.681,.0,4,.011,RETAIL,TALK)


@lru_cache(maxsize=2)
def rescue(closed):
    # Two arms per cradle at the davit. The fast ferry carries an open
    # utility launch, the overnight ferry an enclosed rescue capsule.
    g,b=Mesh(),Mesh()
    for sign in (-1,1):
        y=sign*1.861
        g.beam(68,SAIL,(-1.581,y,.047),(-1.581,y,3.299),.224,.258)
        g.beam(68,SAIL,(-1.581,y,3.223),(.516,y,3.474),.234,.26)
        g.beam(68,SALT,(-1.566,y,2.387),(-.638,y,3.308),.175,.206)
        box(g,68,BRUSH,-1.581,y,.151,.536,.459,.302)
        tube(b,68,TAR,(.047,y,3.402),(.047,y,2.637 if closed else 1.561),.024,6)
        for a in (-1,1):
            tube(b,68,BRUSH,(.047,y,2.637 if closed else 1.561),(a*.75,y,1.112),.025,6)
        box(g,68,BRUSH,.0,y,.253,2.302,.181,.286)
        for a in (-1,1):box(g,68,CREW,a*.724,y,.448,.234,.176,.245)
    shell(g,69,FLAME,[(-3.521,0.,1.211,.098,.099),(-3.184,.0,1.018,.699,.517),
          (-2.318,.0,.955,.987,.699),(-1.113,.0,.979,1.132,.776),(1.912,.0,.979,1.112,.776),
          (2.799,.0,.938,.801,.571),(3.202,.0,1.087,.233,.248)],12)
    for i in (-1,1):
        tube(b,68,TAR,(i*1.124,-1.058,1.034),(i*1.109,1.977,1.034),.087,7)
        for j in range(4):
            box(b,69,SALT,i*1.101,-1.18+j*.894,1.294,.098,.242,.111)
    if closed:
        shell(g,69,FLAME,[(-2.914,.0,1.441,.061,.146),(-2.001,.0,1.602,.768,.649),(-.822,.0,1.724,.924,.789),
              (1.47,.0,1.729,.935,.787),(2.561,.0,1.539,.549,.51),(2.793,.0,1.442,.086,.141)],10)
        for a in (-1,1):
            for j in range(4):
                box(b,68,SALT,a*.897,-.664+j*.618,1.898,.116,.501,.412)
                box(b,69,OCEAN,a*.904,-.664+j*.618,1.898,.122,.448,.359)
    return g,b

def wheelhouse(s,w,main):
    g,b,d=Mesh(),Mesh(),Mesh()
    # Reverse-raked glazing and an overhanging brow on the forward face.
    t=3.718
    box(g,69,SAIL,.0,.0,.517,2.*t,2*w,1.034)
    box(g,69,SAIL,.227,.0,3.538,2.*t+1.483,2*w+1.388,.326)
    box(g,69,main,.243,.0,3.318,2.*t+1.111,2*w+.963,.172)
    for a in (-1,1):
        x=a*t
        shift=.494 if a>0 else -.126
        g.face(70,LIGHTBLUE,[(x,-w,1.023),(x,w,1.023),(x+shift,w,3.339),(x+shift,-w,3.339)],normal=(a,0,0))
        n=round(w*1.35)
        for y in np.linspace(-w,w,n+1):
            g.beam(68,SAIL,(x,y,1.014),(x+shift,y,3.337),.143,.177,(0.,1.,0.))
            if a>0 and y<w:
                box(b,68,CREW,2.713,y+w/n,1.241,1.028,2*w/n,.497)
                box(b,66,AQUA,2.554,y+w/n,1.516,.394,w/n,.047)
                for j in range(3):tube(b,68,BRUSH,(2.392,y+w/n+j*.113,1.546),(2.476,y+w/n+j*.113,1.732),.027,6)
        g.face(70,LIGHTBLUE,[(-t,a*w,1.022),(t,a*w,1.022),(t+.499,a*w,3.353),(-t-.151,a*w,3.353)],normal=(0,a,0))
        for x in np.linspace(-t+.1,t-.093,6):box(g,68,SAIL,x,w*a,2.177,.148,.136,2.328)
        tube(b,68,BRUSH,(2.781,(w+.462)*a,3.617),(2.781,(w+.462)*a,4.191),.056,7)
        tube(d,66,(.71,.046,.019) if a>0 else (.051,.719,.263),(2.781,(w+.462)*a,4.192),(2.781,(w+.462)*a,4.426),.124,8)
        box(b,67,LAMP,.13,w*a*.55,3.212,1.25,.231,.143)
        for j in range(6):box(b,68,BRUSH,-t+.594,(w+.044)*a,1.348+j*.218,.574,.147,.044)
    for y,mesh in ((-1.243,4),(1.776,6)):
        spot(s,1.645,y,5.,mesh,1.051,ALL,TALK if mesh==4 else 0)
    # Radar, antennas, yardarms, port and starboard running lights.
    top=12.612
    tube(g,68,SALT,(-1.41,.0,3.611),(-1.41,.0,top),.215,9,.092)
    for a in (-1,1):
        tube(g,68,SALT,(-2.781,2.167*a,3.656),(-1.41,.0,9.41),.116,8,.086)
        for y,h in ((1.54,7.712),(.984,10.817),(2.399,5.09)):
            tube(b,68,BRUSH,(-1.41,.0,h),(-1.41,a*y,h),.081,6)
            tube(b,68,BRUSH,(-1.41,a*y,h),(-1.41,a*y,h+2.474),.019,6)
            tube(b,66,LAMP,(-1.41,a*y,h+.026),(-1.41,a*y,h+.199),.114,8)
        tube(b,68,SALT,(.714,a*2.885,3.598),(.714,a*2.885,4.768),.13,7)
        shell(b,69,SAIL,[(a*2.885+y,.714,4.917,r,r)for y,r in [(-.57,.185),(-.382,.441),(.0,.546),(.382,.441),(.57,.189)]],10)
        rope(b,(-1.41,0.,11.996),(-2.816,w*a,3.644),.094,.014,6,CREW)
    box(g,68,BRUSH,-.272,.0,7.792,2.082,.516,.143)
    tube(g,68,SAIL,(.544,.0,7.828),(.544,.0,8.469),.404,9,.25)
    box(g,69,SAIL,.544,-.09,8.521,.513,4.851,.263)
    s.put(g,10,True);s.put(b,11);s.put(d,1)

def funnel(s,main,fast):
    g,b=Mesh(),Mesh()
    w=1.882 if fast else 2.666
    h=5.9 if fast else 8.503
    box(g,69,SAIL,.0,.0,.613,6.828,w*2.24,1.226)
    # Swept stack built from elliptical horizontal rings with a rake.
    def point(t,z):
        return (cos(t)*2.621-z*.303,sin(t)*w,z)
    for a,c,col in [(1.219,h*.497,main),(h*.497,h*.649,PILOT),(h*.649,h*.918,main),(h*.918,h,TAR)]:
        start=g.start(69)
        for j in range(18):
            t=j*pi/9;v=t+pi/9
            g.face(69,col,[point(t,a),point(v,a),point(v,c),point(t,c)])
        g.curve(69,start,.393)
    g.face(69,TAR,[point(j*pi/9,h)for j in range(18)],normal=(0.,0.,1.))
    for i in (-1,1):
        x=-h*.303
        tube(g,68,CREW,(x,w*i*.473,h-.426),(x,w*i*.473,h+.77),w*.347,11)
        tube(b,68,TAR,(x,w*i*.473,h+.771),(x,w*i*.473,h+.795),w*.312,11)
        for j in range(8):box(b,68,SALT,1.312,w*i*1.121,.23+j*.117,3.71,.12,.041)
    s.put(g,10,True);s.put(b,11)

def ship(s,fast):
    main=MARINE if fast else SAPPHIRE
    r,length,k=(7.945,74.,2) if fast else (11.22,118.,1)
    t=s.sub(.0,-20.411-r,.034,pi)
    hull(t,r,length,fast)
    gangway(t,r,k)
    u,x0,x1=lounge(t,r,length,fast,k)
    wheelhouse(u.sub(x1-6.634,.0),r*.652,main)
    funnel(u.sub(x0+7.929,0.),main,fast)
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        for j,x in enumerate([-12.693] if fast else [-27.431,-16.195,4.936]):
            v=u.sub(x,(r-2.341)*side,0.,pi*.5*side)
            a,c=rescue(not fast)
            v.put(a,10,True);v.put(c,1)
        # Seating bays line the promenade around the enclosed saloon.
        if not fast:
            for x in (12.812,18.418):
                seats(u.sub(x,side*4.188,.0,pi if side>0 else .0),4,0,9,DAILY)
        for x in (x0+2.892,x1-2.017,-1.322):
            y=side*(r-1.323)
            tube(g,68,SALT,(x,y,0.),(x,y,2.766),.062,7)
            tube(b,68,SALT,(x,y,2.582),(x,y,2.731),.22,9,.263)
            tube(b,66,LAMP,(x,y,2.735),(x,y,2.811),.234,9,.113)
            ring(d,x,y,.982,.376,.072,FLAME,True)
        name='涌 潮    /    SURF  02' if fast else '蓝 湾 明 珠    /    PEARL'
        named(t.sub(5.53,side*(r+.084),-1.426,pi if side>0 else 0.),name,8.015,1.031,
              '#0a4649' if fast else '#07223f',style='plain',material=68,kind=11)
        # Fairleads extend in matching directions to the heavy shore bitts.
        sgn=side
        x=length*(.27 if sgn>0 else -.421)
        tx=x+sgn*12.416
        y=-r-4.776
        bollards(t.sub(tx,y,.036),True)
        for j in range(2):
            rope(b,(x-.237+.475*j,-r+1.729,.496-H),(tx-.222+j*.454,y,.474-H),.542,.066,8,HEMP)
        for x in np.arange(-length*.41,length*.264,5.711):
            if abs(x)<3.262 or abs(x-5.53)<4.51:continue
            tx=t.sub(x,side*(r+.089),-1.933,.0)
            f=Mesh()
            ring(f,.0,.0,.0,.594,.153,TAR)
            for i in (-1,1):rope(f,(i*.388,.0,.358),(i*.438,.0,1.872),.052,.023,5)
            tx.put(f,1)
        spot(u,1.113,(r-1.355)*side,90*side,-1,.013,DAILY)
    u.put(g,10,True);u.put(b,11);u.put(d,1)
    walk(u,x0+13.127,.0,-9.682,.0,.008,6,ALL)
    walk(u,.884,.0,x1-12.575,.0,.009,18,DAILY)
    spot(t,1.056,-1.781,-5.,3,.009,DAILY,TALK)
    spot(t,2.041,-1.612,169.,4,.009,DAILY)
    s.scene.stats['boardable_ferries']+=1

def ships(p):
    oldship(p)
    for j in (4,5):ship(p.sites[j][1],j==5)

