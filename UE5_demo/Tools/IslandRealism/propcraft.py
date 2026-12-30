"""Historic flying club exhibits. Each aircraft faces local -Y.
Dimensions follow the exhibit itself. Static aircraft are unmistakably
separate from the live regional service with a cabin and moving propellers.
"""
from oldair import *
from aeroplanes import shell,foil
import marine

CARBON=(.031,.037,.041)
RED=(.623,.065,.026)
OCHRE=(.793,.414,.026)
STEEL=(.241,.274,.274)
EMERALD=(.047,.236,.167)
CYAN=(.104,.414,.521)
LINEN=(.793,.704,.529)
GLASSBLUE=(.083,.206,.247)
BLADE=(.089,.067,.039)

def prop(b,y,z,n,r,wood=True):
    for j in range(n):
        phase=2*pi*j/n-.78
        u=np.array([cos(phase),.0,sin(phase)])
        v=np.array([-sin(phase),.0,cos(phase)])
        c=LINEN if wood else CARBON
        o=np.array([.0,y,z])
        # Blade pitch, sweep, taper and the distinctive enamelled tip.
        prev=None
        for q,w,a,h in ((.076,.034,.0,.077),(.244,.081,.015,.069),
                          (.51,.103,.037,.046),(.87,.073,-.012,.024),(.991,.031,-.047,.013),(1.,.012,-.056,.011)):
            p=o+r*(q*u+a*v)
            edge=np.array([p+v*dx*r*w+np.array([.0,dy*h+dx*h*.744,.0])for dx,dy in ((-1,-1),(-1,1),(1,1),(1,-1))])
            if prev is not None:
                for i in range(4):
                    k=(i+1)%4
                    b.face(69,RED if q>.89 and wood else OCHRE if q>.89 else c,[prev[i],prev[k],edge[k],edge[i]])
            prev=edge
    tube(b,68,STEEL,(0.,y-.103,z),(.0,y+.112,z),.173,13)
    tube(b,68,ALLOY,(0.,y-.092,z),(.0,y-.371,z),.161,13,.025)
    for i in range(8):
        x=.137*cos(i*pi/4.);v=z+.137*sin(i*pi/4.)
        tube(b,68,CHAR,(x,y-.111,v),(x,y-.133,v),.019,6)

def engine(b,y,z,n=9):
    tube(b,68,CARBON,(.0,y-.137,z),(.0,y+.312,z),.278,17)
    tube(b,68,ALLOY,(.0,y-.156,z),(.0,y-.242,z),.263,17,.222)
    for j in range(n):
        theta=j*2*pi/n
        def p(v,d,w=.0):return (v*cos(theta)+w*sin(theta),y+d,z+v*sin(theta)-w*cos(theta))
        tube(b,68,STEEL,p(.227,.034),p(.569,.034),.131,8,.155)
        for v in np.arange(.282,.566,.041):
            tube(b,68,ALLOY,p(v,.034),p(v+.015,.034),.162,10)
        tube(b,68,CHAR,p(.569,.034),p(.603,.034),.144,10)
        for u in (-.097,.097):
            tube(b,68,BRUSH,p(.216,-.123,u*.5),p(.536,-.121,u),.011,6)
            tube(b,68,STEEL,p(.57,.171,u),p(.527,.492,u),.029,6)
    for j in range(10):
        a=j*pi/5.
        x=.191*cos(a);h=z+.191*sin(a)
        tube(b,68,DARK,(x,y-.242,h),(x,y-.254,h),.019,6)

def tyre(g,b,x,y,z,r):
    tube(g,8,CARBON,(x-.111,y,z),(x+.111,y,z),r,16)
    for d in (-1,1):
        u=x+.111*d;v=x+.142*d
        tube(b,8,CARBON,(u,y,z),(v,y,z),r,15,r*.73)
        tube(b,68,STEEL,(v,y,z),(v+.012*d,y,z),r*.662,14)
        tube(b,69,ALLOY,(v+.011*d,y,z),(v+.039*d,y,z),r*.532,13)
        tube(b,68,CHAR,(v+.032*d,y,z),(v+.062*d,y,z),r*.183,12)
        for j in range(7):
            yy=y+.381*r*cos(j*2*pi/7.);zz=z+.381*r*sin(j*2*pi/7.)
            tube(b,68,CHAR,(v+.038*d,yy,zz),(v+.046*d,yy,zz),.024,6)

def rudder(g,shape,z,c):
    pts=np.array([[.0,y,v+z]for y,v in shape])
    for a in (-1,1):
        g.face(69,c,pts+(a*.045,.0,.0),normal=(a,0,0))
    for i,j in enumerate(np.roll(pts,-1,axis=0)):
        q=pts[i]
        g.face(69,ALLOY,[q-(.045,.0,.0),j-(.045,.0,.0),j+(.045,.0,.0),q+(.045,.0,.0)])

def vintage(s):
    g,b,d=Mesh(),Mesh(),Mesh()
    # Taildragger with two open seats, wooden propeller and wire bracing.
    shell(g,69,RED,[(y,.0,z,r,h) for y,z,r,h in ((-2.18,1.714,.639,.645),
       (-1.96,1.728,.685,.669),(-1.24,1.673,.674,.653),(-.73,1.624,.606,.631),
       (.18,1.552,.561,.612),(1.4,1.366,.483,.544),(2.71,1.196,.354,.387),
       (4.31,.964,.205,.211),(5.321,.878,.108,.156),(5.668,.908,.029,.093))],20)
    for j in (.0,.918):
        z=2.148-.211*j
        tube(b,6,DRIFT,(.0,j,z-.171),(.0,j,z+.041),.387,11)
        tube(b,68,CARBON,(.0,j,z+.039),(.0,j,z+.057),.351,12)
        box(b,6,CREOSOTE,.0,j+.273,z+.053,.449,.15,.261)
        g.beam(70,GLASSBLUE,(-.338,j-.289,z+.139),(.338,j-.289,z+.139),.048,.291)
        tube(d,68,ALLOY,(-.362,j-.29,z+.29),(.362,j-.29,z+.29),.021,6)
        for x in (-.349,.349):tube(d,68,ALLOY,(x,j-.29,z-.057),(x,j-.29,z+.296),.014,6)
    for j,z in enumerate((1.034,3.476)):
        y=-1.481-j*.318
        foil(g,[((.0,y,z),(0,1.594,.0),.175),((3.781,y+.066,z+.062),(.0,1.584,0),.162),
                ((5.481,y+.211,z+.166),(.0,1.414,0),.124),((5.691,y+.321,z+.194),(.0,1.078,0),.078)],RED if not j else OCHRE)
    foil(g,[((.0,4.168,.994),(0,1.214,0),.178),((1.71,4.521,1.018),(0,.97,0),.105),
            ((1.98,4.864,1.024),(0,.521,0),.061)],LINEN)
    rudder(g,[(3.887,.964),(4.711,2.031),(5.242,2.312),(5.487,2.279),(5.654,2.049),(5.612,.792)],0.,RED)
    tube(g,69,OCHRE,(0.,-2.197,1.714),(.0,-2.592,1.714),.699,20,.677)
    engine(b,-2.735,1.714)
    prop(b,-3.079,1.714,2,1.409)
    for sign in (-1,1):
        for y in (-1.19,-.142):
            a=(.578*sign,y,1.112);q=(4.442*sign,y,1.204)
            c=(1.028*sign,y-.318,3.481);r=(4.608*sign,y-.279,3.591)
            tube(g,69,LINEN,q,r,.048,8)
            tube(g,68,CARBON,(.286*sign,y,2.206),c,.042,8)
            tube(d,68,STEEL,a,r,.011,5)
            tube(d,68,STEEL,c,q,.011,5)
        centre=(sign*1.08,-1.309,.407)
        for y in (-1.754,-.33):tube(g,68,STEEL,(.27*sign,y,1.218),centre,.059,8)
        tyre(g,b,*centre,.406)
        for turn in (-1,1):box(b,69,TRIM,sign*1.08,-1.309+turn*.349,.092,.386,.177,.195)
        tube(d,68,STEEL,(.227*sign,4.118,.97),(1.78*sign,4.851,1.076),.015,5)
        tube(b,69,LINEN,(4.89*sign,-.822,3.643),(4.89*sign,-.822,3.686),.45,16)
        tube(b,69,RED,(4.89*sign,-.822,3.688),(4.89*sign,-.822,3.694),.267,14)
    tube(g,68,STEEL,(.0,4.65,.78),(.0,5.059,.175),.05,7)
    tyre(g,b,0.,5.067,.173,.173)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    footprint(s,.0,.0,11.931,3.874,0,0,1)
    footprint(s,.0,.951,3.84,9.42,0,0,1)

def floats(s):
    g,b,d=Mesh(),Mesh(),Mesh()
    # High-wing postal seaplane with two pontoons, tie-down cradles,
    # mooring eyes, boarding steps, a long stabiliser and twin door windows.
    rows=((-4.041,2.798,.334,.401),(-3.672,2.778,.62,.611),(-2.241,2.791,.759,.741),
          (-1.24,2.958,.964,.997),(-.524,3.016,.982,1.087),(1.476,2.985,.972,1.037),
          (3.14,2.883,.771,.874),(4.546,2.948,.549,.599),(6.171,3.106,.292,.351),
          (7.42,3.167,.213,.277),(8.134,3.181,.07,.146))
    shell(g,69,CLOUD,[(y,.0,z,r,h) for y,z,r,h in rows],22)
    for x in (-1,1):
        for i in range(1,len(rows)):
            y,z,r,h=rows[i];a,e,w,v=rows[i-1]
            b.face(69,CYAN,[(x*(w+.007),a,e+.11),(x*(r+.007),y,z+.11),
                    (x*(r+.007),y,z-.121),(x*(w+.007),a,e-.121)],normal=(x,0,0))
        for j,(y,v,h) in enumerate(((-1.035,.926,.609),(-.112,.782,.607),
                                     (.826,.763,.571),(1.684,.648,.548),(2.429,.549,.523))):
            t=np.interp(y,[k[0]for k in rows],[k[2]for k in rows])
            box(b,68,STEEL,x*(t-.05),y,3.391,.147,v,h)
            box(b,70,GLASSBLUE,x*(t+.019),y,3.391,.042,v-.092,h-.108)
        b.face(70,GLASSBLUE,[(x*.027,-2.18,3.486),(x*.791,-1.904,3.266),
                 (x*.817,-1.29,3.806),(x*.027,-1.356,3.951)],normal=(x*.3,-1,.4))
        rows2=((-3.917,.893,.062,.054),(-3.392,.778,.287,.188),
               (-2.42,.711,.423,.302),(-.25,.651,.528,.424),(.541,.618,.487,.399),(.581,.755,.451,.339),
               (2.341,.738,.397,.279),(4.862,.787,.29,.211),(5.843,.911,.101,.136))
        shell(g,68,ALLOY,[(y,1.339*x,z,r,h)for y,z,r,h in rows2],16)
        for y in (-1.421,2.194):
            tube(g,68,COVER,(.614*x,y,2.304),(1.338*x,y-.027,1.018),.091,8)
            tube(g,68,STEEL,(.0,y,.822),(1.239*x,y,.818),.059,8)
            box(g,6,DRIFT,x*1.328,y,.169,1.538,.884,.307)
            for sign in (-1,1):
                box(b,69,JACK,x*1.339+.482*sign,y,.376,.294,.81,.239)
        tube(b,68,CARBON,(x*1.331,-1.399,1.006),(.613*x,2.194,2.233),.016,5)
        tube(g,69,CYAN,(x*.656,-1.069,2.394),(x*5.576,-.764,4.238),.077,7)
        tube(g,69,CYAN,(x*.696,1.213,2.377),(x*5.59,.496,4.239),.067,7)
        for j in range(3):
            box(b,68,STEEL,x*1.304,-.479,1.136+.327*j,.573,.191,.063)
        for y in (-3.124,4.434):
            marine.ring(d,1.325*x,y,1.027,.086,.017,CHAR,False)
        tube(b,69,RED if x<0 else EMERALD,(x*8.743,.125,4.361),(x*8.812,.125,4.361),.079,8)
    foil(g,[((.0,-1.544,4.077),(.0,2.714,0),.327),
            ((4.72,-1.282,4.197),(.0,2.392,.0),.286),
            ((8.454,-.688,4.32),(.0,1.571,.0),.151),((8.806,-.397,4.324),(.0,1.101,0),.069)],CLOUD)
    foil(g,[((.0,6.31,3.17),(.0,1.721,0),.19),((2.877,6.992,3.341),(.0,1.048,0),.094)],CYAN)
    rudder(g,[(5.961,3.25),(7.364,5.571),(7.886,5.72),(8.426,3.176)],.0,CYAN)
    prop(b,-4.131,2.782,3,1.614,False)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    footprint(s,.0,.543,4.931,10.867,0,0,1)

def power(s):
    g,d=Mesh(),Mesh()
    for x in (-.691,.691):
        box(g,68,JADE,x,.0,.657,.123,.235,1.384)
        box(g,68,CHAR,x,.0,.076,.197,1.381,.13)
        box(g,0,SHELL,x,.0,-.01,.452,1.583,.126)
    box(g,68,STEEL,.0,.341,1.112,1.434,.219,.152)
    engine(d,.0,1.184)
    prop(d,-.379,1.184,3,.919,False)
    s.put(g,10,True);s.put(d,1)
    footprint(s,.0,.0,2.131,1.778,0,0,1)


def glazing(g,rows,a):
    # Cabin profile is the same elliptical loft as the hull. Follow
    # its curvature in both directions, including the folded chin glass.
    # An opaque blue backing stops the yellow fairing from showing
    # through the thin reflective laminate on oblique views.
    profile=np.array(rows)
    def at(y,f,r=.026):
        h,w,d=(np.interp(y,profile[:,0],q) for q in profile[:,2:].T)
        return np.array([a*(w+r)*sin(f),y,h+(d+r)*cos(f)])
    def pane(l,r,start,end,roll=0.,zinc=True):
        def p(u,v,margin=.033):
            q=l+(r-l)*u
            return at(q,start+(end-start)*v+roll*u,margin)
        for i in range(6):
            for j in range(5):
                for mat,color,off in ((69,(.013,.051,.076),.029),(70,GLASSBLUE,.042)):
                    edge=[p((i+u)/6.,(j+v)/5.,off) for u,v in ((0,0),(0,1),(1,1),(1,0))]
                    g.face(mat,color,edge,normal=(a,-.99,.381))
        for k in (0,1):
            c=STEEL if zinc else CARBON
            for j in range(6):
                tube(g,68,c,p(j/6.,k,.052),p((j+1)/6.,k,.052),.024,6)
                tube(g,68,c,p(k,j/6.,.052),p(k,(j+1)/6.,.052),.028,7)
    pane(-3.453,-2.384,.032,1.334,-.006,False)
    pane(-2.329,-1.57,.054,1.359,.089)
    pane(-3.328,-2.416,1.511,2.043,.063,False)
    pane(-1.462,-.439,.698,1.472)
    pane(-.262,.712,.747,1.445)
    pane(.846,1.658,.793,1.493)
    # Sliding doors, grab rails, fasteners and reflective strip around
    # the service hatch. Extrapolated boxes would float on the nose.
    for left,right in ((-1.489,-.397),(-.315,1.771)):
        for j in range(8):
            u,v=left+(right-left)*j/8,left+(right-left)*(j+1)/8
            for theta in (.646,2.286):
                tube(g,68,STEEL,at(u,theta),at(v,theta),.018,6)
            for y in (left,right):
                tube(g,68,CARBON,at(y,.646+.205*j),at(y,.851+.205*j),.016,6)
            point=at(u,2.26)
            tube(g,68,ALLOY,point,point+(a*.031,.0,.0),.016,6)
        tube(g,68,ALLOY,at(left+.182,1.632,.071),at(left+.414,1.632,.071),.028,7)
    for l,r,c in ((-3.051,1.751,RED),(1.78,2.3,LINEN),(3.84,4.23,RED),(4.29,4.77,LINEN),
                  (4.79,5.241,RED),(5.301,5.694,LINEN),(5.753,6.158,RED)):
        for i in range(10):
            for j in range(3):
                u=l+(r-l)*i/10.;v=l+(r-l)*(i+1)/10.
                q=1.931 if l<3 else .0
                h=.087 if l<3 else pi/3
                g.face(69,c,[at(u,q+h*j),at(v,q+h*j),at(v,q+h*(j+1)),at(u,q+h*(j+1))],normal=(a,.0,.0))
    for i in range(5):
        u=-3.173+i*.171;v=u+.171
        tube(g,68,STEEL,at(u,.811,.066),at(v,.811,.066),.018,6)
    tube(g,68,STEEL,at(-3.176,1.391,.074),at(-2.87,.811,.071),.021,7)
    # Hoist beam and rescue cable are outboard of the open sliding door.
    if a==1:
        tube(g,68,STEEL,(.817,.833,2.684),(1.896,.833,2.941),.064,7)
        tube(g,68,ALLOY,(.971,1.413,2.484),(1.896,.833,2.941),.057,7)
        tube(g,68,CARBON,(1.882,.67,2.957),(1.882,.999,2.957),.161,11)
        tube(g,68,STEEL,(1.882,.814,2.955),(1.882,.814,2.182),.011,6)
        tube(g,69,RED,(1.882,.814,2.17),(1.882,.814,2.414),.051,7,.082)
        for j in range(10):
            def c(i):
                return (1.882,.814+.079*sin(.628*i),2.131+.079*cos(.628*i))
            tube(g,68,STEEL,c(j),c(j+1),.021,6)
    for i in range(4):
        y=2.04+.137*i
        tube(g,68,CARBON,at(y,.726,.042),at(y,1.167,.042),.039,7)

def rotor(s):
    g,b=Mesh(),Mesh()
    # Clear rescue cabin, chin windows and a long tail boom carrying
    # the stabiliser, VHF whip and the raised anti-torque rotor.
    rows=[(-3.471,.0,1.535,.226,.338),(-3.116,.0,1.546,.857,.721),
          (-2.437,.0,1.731,1.226,1.068),(-1.501,.0,1.816,1.338,1.24),
          (.494,.0,1.816,1.357,1.269),(1.749,.0,1.925,1.237,1.146),
          (2.441,.0,2.132,.871,.941),(3.632,.0,2.295,.467,.542),
          (6.841,.0,2.767,.242,.284),(8.298,.0,2.946,.139,.155)]
    shell(g,69,OCHRE,rows,21)
    shell(g,68,RED,[(-1.316,.0,3.026,.51,.188),(-.786,.0,3.126,.742,.371),
           (.802,.0,3.093,.817,.349),(1.776,.0,2.934,.533,.267)],13)
    rudder(g,[(7.328,2.894),(8.019,4.649),(8.59,4.768),(8.397,2.43),(7.81,2.361)],.0,RED)
    foil(g,[((.0,6.358,2.798),(.0,1.393,.0),.167),((2.112,6.776,2.892),(.0,.908,.0),.105)],OCHRE)
    for a in (-1,1):
        glazing(b,rows,a)
        tube(g,68,STEEL,(1.228*a,1.738,1.868),(1.617*a,1.553,2.603),.056,7)
        tube(g,69,RED,(1.617*a,1.553,2.603),(1.617*a,1.553,3.092),.163,8)
        for y in (-1.426,1.527):
            tube(g,68,STEEL,(.618*a,y,.871),(1.567*a,y,.093),.086,8)
        tube(g,68,STEEL,(1.567*a,-2.348,.093),(1.567*a,2.47,.093),.09,8)
        tube(g,68,STEEL,(1.567*a,-2.899,.478),(1.567*a,-2.348,.093),.09,8)
        tube(b,68,CARBON,(.437*a,.698,3.264),(.437*a,1.981,3.331),.192,10)
        tube(b,68,STEEL,(1.502*a,.874,.541),(1.5*a,-1.267,.538),.036,8)
        for y in (-1.257,.86):
            tube(b,68,STEEL,(1.502*a,y,.536),(.774*a,y,.89),.037,7)
        for j in range(7):box(b,68,CHAR,.77*a,.089+.074*j,3.159,.143,.047,.216)
    # Under-nose observation pod, landing lights and blade beacons.
    tube(b,68,STEEL,(.0,-2.787,.974),(.0,-2.787,.648),.127,10)
    tube(b,68,LINEN,(-.242,-2.807,.704),(.242,-2.807,.704),.216,12)
    tube(b,68,CARBON,(.0,-2.833,.713),(.0,-3.015,.677),.172,11)
    tube(b,69,GLASSBLUE,(.0,-3.011,.677),(.0,-3.087,.676),.106,11)
    tube(b,66,RED,(.0,8.113,4.597),(.0,8.113,4.827),.089,8)
    tube(b,68,CARBON,(.0,2.31,2.823),(.0,2.619,3.653),.027,6,.014)
    tube(g,68,STEEL,(.0,.0,3.297),(.0,.0,4.079),.093,10)
    for z in (3.47,3.78,3.976):
        tube(b,68,ALLOY,(.0,.0,z-.065),(.0,.0,z+.047),.247,10)
    for j in range(4):
        theta=.253+j*pi*.5
        u=np.array([sin(theta),cos(theta),.0])
        n=(cos(theta),-sin(theta),.0)
        root=u*.34+(0.,.0,4.041)
        mid=u*5.632+(0.,.0,3.921)
        tip=u*6.032+(0.,.0,3.829)
        g.beam(68,CHAR,root,mid,.267,.05,n)
        g.beam(69,LINEN,mid,tip,.261,.05,n)
        tube(b,68,ALLOY,(.0,.0,4.03),u*.857+(0.,.0,4.041),.078,8)
        tube(b,68,STEEL,(.0,0.,3.676),u*.679+(0.,.0,4.011),.033,7)
    tube(g,68,ALLOY,(-.071,8.245,4.083),(.571,8.245,4.083),.111,9)
    for j in range(3):
        u=np.array([0.,sin(j*2.*pi/3.+.19),cos(j*2.*pi/3.+.19)])
        o=np.array([.549,8.245,4.083])
        b.beam(68,CHAR,o,o+u*.92,.061,.152,(1.,.0,.0))
        b.beam(69,LINEN,o+u*.92,o+u*1.031,.062,.154,(1.,.0,.0))
    s.put(g,10,True);s.put(b,11)
    footprint(s,.0,.271,3.993,7.074,0,0,1)

def sailplane(s):
    g,b=Mesh(),Mesh()
    shell(g,69,LINEN,[(y,.0,z,w,d) for y,z,w,d in ((-3.73,.86,.021,.034),(-3.48,.842,.289,.332),
        (-2.61,.858,.437,.491),(-1.681,.852,.492,.624),(-.44,.779,.471,.552),(.691,.774,.274,.312),
        (2.168,.798,.133,.157),(4.682,.931,.083,.106),(5.327,.962,.061,.069))],14)
    shell(b,69,(.019,.071,.113),[(y,.0,h,w,d) for y,h,w,d in ((-2.935,1.106,.143,.073),
        (-2.571,1.162,.303,.341),(-1.821,1.267,.417,.589),(-1.243,1.243,.394,.523),
        (-.487,1.14,.31,.256),(-.211,1.119,.138,.116))],13)
    for x,y,z,w in ((.0,-2.391,1.204,.343),(.0,-1.561,1.261,.418),(.0,-1.037,1.224,.381)):
        for j in range(12):
            def bow(k):
                return x+w*cos(k*pi/12.),y,z+w*1.44*sin(k*pi/12.)
            tube(b,68,BRUSH,bow(j),bow(j+1),.019,6)
    foil(g,[((.072,-.618,1.001),(.0,1.616,.0),.194),((3.273,-.548,1.084),(.0,1.386,.0),.147),
            ((7.567,-.416,1.558),(.0,.651,.0),.082),((9.913,-.282,1.792),(.0,.324,.0),.056)],LINEN)
    foil(g,[((.0,4.618,2.344),(.0,.984,.0),.153),((1.62,4.938,2.349),(.0,.496,.0),.065)],RED)
    rudder(g,[(3.94,.911),(4.732,2.357),(5.479,2.351),(5.262,.727)],0.,RED)
    for sign in (-1,1):
        box(g,4,DRIFT,sign*5.754,.034,.608,.166,.665,1.168)
        box(g,4,DRIFT,sign*5.754,.034,.063,1.034,1.177,.121)
        box(b,6,CREOSOTE,sign*5.754,.034,1.21,.368,.703,.148)
        tube(b,69,RED,(sign*9.843,-.134,1.785),(sign*9.917,-.134,1.995),.072,7,.037)
    tyre(g,b,.0,-.887,.281,.28)
    box(g,4,DRIFT,.0,4.29,.388,.416,.764,.82)
    s.put(g,10,True);s.put(b,11)
    footprint(s,.0,.0,20.291,2.839,0,0,1)
    footprint(s,.0,1.,1.777,9.648,0,0,1)
