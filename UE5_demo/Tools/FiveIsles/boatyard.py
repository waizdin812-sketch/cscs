"""Custom boats of the White Sail marina.

The lofting stations are longitudinal X, the waterline is Z=0. The trim,
seats, windscreen and lines attach to the same sheer as the hull, including
on the dry slip. Low detail keeps the superstructure and navigation gear.
"""
from joinery import *

GEL=srgb('f4f2ea')
FOAM=srgb('d9e8e6')
SHADOW=srgb('182733')
GLASS=srgb('2a505d')
KEEL=srgb('16272a')
TEAK=srgb('b18259')
DECK=srgb('c09573')
WHARF=srgb('654230')
CANVAS=srgb('edd3a4')
BUFF=srgb('be865a')
STEEL=srgb('82969f')
NIGHT=srgb('192b4c')
TIDE=srgb('285f66')
LIME=srgb('3aba99')
PORT=srgb('c94833')
LENS=srgb('e1e8d2')
ORANGE=srgb('de662c')
WEATHERED=srgb('7d918a')
HULL_PAINT=(NIGHT,GEL,srgb('793c2d'),TIDE,srgb('315678'),srgb('64382e'),FOAM,srgb('697271'))
SEATS=(FOAM,BUFF,CANVAS,NIGHT,WHARF,GEL,SHADOW,TEAK)
KINDS=('runabout','flybridge','launch','pilot','cat','hardtop','fisher','dive')

def decklight(a,x,z,w,l=1.,c=GEL):
    # Navigation lamps use a coloured lens inside a small steel hood.
    for s in (-1.,1.):
        a.block(91,c,x,s*w,z,.22,.078,.147)
        a.block(-123,LIME if s>0 else PORT,x+.017,s*(w+.041),z,l*.135,.044,.078)

def rounded(x0,x1,y,z,r,n):
    r=min(r,y*.997,(x1-x0)*.49)
    points=[]
    for j,(x,u) in enumerate(((x1-r,y-r),(x0+r,y-r),(x0+r,-y+r),(x1-r,-y+r))):
        for v in np.linspace(j*pi*.5,(j+1)*pi*.5,n):
            points.append((x+r*cos(v),u+r*sin(v),z))
    return np.asarray(points)
def cabins(a,lines,small,glazing=()):
    # Different tumblehome front and aft. Glazing band follows the corner
    # radius. Slim chrome and black rubber differ from the pane itself.
    n=2 if small else 5
    loops=[rounded(*row[:5],n) for row in lines]
    for i,(bot,top) in enumerate(zip(loops,loops[1:])):
        mat,c=lines[i][5:]
        start=a.start(mat)
        for j in range(len(bot)):
            a.face(mat,c,[bot[j-1],bot[j],top[j],top[j-1]])
        a.curve(mat,start,.696)
        if not small and i in glazing:
            for j in (0,n-1,n,2*n-1,2*n,3*n-1,3*n,4*n-1):
                a.strut(91,SHADOW,bot[j],top[j],.057)
            for j in (n,3*n):
                for t in (.318,.722):
                    a.strut(91,SHADOW,bot[j]*t+bot[j-1]*(1.-t),top[j]*t+top[j-1]*(1.-t),.076)
    a.face(lines[0][5],lines[0][6],loops[0][::-1])
    a.face(lines[-1][5],lines[-1][6],loops[-1])

class Hull:
    def __init__(self,edition,small):
        self.k=edition%8;self.far=small
        self.role=KINDS[self.k]
        self.boat=Shape()
        self.c=HULL_PAINT[self.k];self.cloth=SEATS[self.k]
        self.front=(7.433,7.486,7.29,7.357,7.16,7.451,6.514,6.829)[self.k]
        self.stern=(-6.799,-6.98,-6.84,-6.936,-6.82,-6.908,-6.114,-6.442)[self.k]
        self.beam=(2.014,2.146,1.874,2.218,2.24,2.178,1.91,2.043)[self.k]
        self.z=(1.164,1.481,1.034,1.365,1.284,1.281,1.195,1.009)[self.k]
        self.raised=self.role in ('pilot','flybridge','cat','fisher')
        self.painted=GEL if self.role not in ('launch','dive','pilot') else (WHARF if self.k==2 else STEEL)
    def sheer(self,u):return .447*max((u-.54)/.46,0.)**2+.047*math.cos(u*2.*pi)
    def radius(self,u):
        if self.role=='cat':return (.454+.021*sin(u*6))*max(.058,1.-max(.0,(u-.68)/.32)**2.84)
        return self.beam*(.048+.952*(1.-u**4.61)**.626)*(.832+.168*min(1.,u*3.273))
    def at(self,t,s,h=0.,ratio=1.,centre=0.):
        return np.array((self.stern*(1.-t)+self.front*t,centre+s*self.radius(t)*ratio,self.z+self.sheer(t)+h))
    def shell(self,centre):
        a=self.boat;raised=self.raised
        d=14 if self.far else 29
        # Keel, chine, dark boot top, coloured hull and deck flange.
        rows=[(-1.124-self.z,.07,.18,KEEL),(-.73-self.z,.53,.15,KEEL),
              (-.24-self.z,.812,.04,self.c),(.132-self.z,.912,.023,KEEL),
              (.213-self.z,.932,.0,self.c),(-.192,.995,0.,self.painted),(-.147,1.,.0,SHADOW),
              (-.108,1.015,0.,self.painted),(.0,1.,.0,self.painted)]
        hull=[]
        for i in range(d+1):
            t=i/d
            ring=[]
            for h,r,k,_ in rows:
                ring.append(self.at(t,1.,h,r,centre)+[k-t**6*abs(h)*.819,.0,.0])
            hull.append(np.asarray(ring))
        for s in (-1.,1.):
            for j in range(len(rows)-1):
                z,r,_,c=rows[j];mat=91 if j<5 else 121
                start=a.start(mat)
                for left,right in zip(hull,hull[1:]):
                    p=np.array([left[j],left[j+1],right[j+1],right[j]])
                    p[:,1]=centre+s*(p[:,1]-centre)
                    a.face(mat,c,p if s>0 else p[::-1])
                a.curve(mat,start,.547)
        for j,(l,r) in enumerate(zip(hull,hull[1:])):
            def mirror(p):return [p[0],2*centre-p[1],p[2]]
            a.face(91,KEEL,[l[0],r[0],mirror(r[0]),mirror(l[0])])
            a.face(87,DECK if self.role!='cat' else GEL,[mirror(l[-1]),mirror(r[-1]),r[-1],l[-1]])
        for end in (0,-1):
            rib=hull[end]
            for j in range(len(rows)-1):
                l,r=rib[j],rib[j+1]
                p=np.array([l,r,mirror(r),mirror(l)])
                a.face(91,rows[j][3],p,normal=((-1. if end==0 else 1.),0.,0.))
        if self.role=='cat':return
        if not self.far:
            for s in (-1.,1.):
                n=3 if raised else 5
                for k in range(n):
                    t=.236+.513*k/(n-1)
                    p=self.at(t,s,-.514,.996)
                    a.pole(-91,GEL,p-[.0,.102*s,0],p+[.0,.009*s,0],.119,n=12)
                    a.pole(-91,GLASS,p,p+[.0,.033*s,0],.084,n=13)
                # Long hull window on the coupe and galley of the flybridge.
                if self.k in (0,1,5):
                    for j in range(9):
                        def spot(k,h):return self.at(.284+.04*k,s,h,.994)
                        a.face(-91,SHADOW,[spot(j,-.658),spot(j,-.37),spot(j+1,-.37),spot(j+1,-.658)],normal=(0,s,0))
                    for t in (.295,.46,.618):
                        a.strut(-91,STEEL,self.at(t,s,-.681,1.),self.at(t,s,-.359,1.),.036)

    def rails(self):
        a=self.boat;z=self.z
        for s in (-1.,1.):
            n=13 if self.far else 29
            height=(.602 if self.raised else .372)+.104
            first=.0 if self.raised else .483
            def spot(t,h=.0):
                if self.k==4:
                    return (self.stern*(1.-t)+self.front*t,s*(1.712+self.radius(t)*.875),z+.094+self.sheer(t)+h)
                return self.at(t,s,h,.974)
            for j in range(n):
                u=first+(1.-first)*j/n
                v=first+(1.-first)*(j+1)/n
                a.strut(-91,LENS,spot(u,height),spot(v,height),.038)
                if not self.far and self.raised:a.strut(-91,STEEL,spot(u,height*.48),spot(v,height*.48),.018)
                if not j%2 or self.far:a.strut(91,STEEL,spot(u),spot(u,height),.035)
            if not self.far:
                # Gunwale cleats, fender lines and cylinders with rubber caps.
                for v in (.088,.324,.645,.805):
                    p=np.array(spot(v))+[0.,0.,.013]
                    a.block(-91,LENS,*p,.245,.096,.057)
                    a.strut(-91,STEEL,p+[-.154,0,.082],p+[.154,0,.082],.038)
                    for e in (-1,1):a.strut(-91,STEEL,p+[e*.059,0,.01],p+[e*.059,0,.091],.033)
                for t in (.168,.531,.739):
                    p=np.array(spot(t))
                    root=p+[.0,.22*s,-.114]
                    a.pole(-96,GEL,p+[0,0,.024],root,.011,n=5)
                    for elev,rad,hue,rise in ((-.679,.094,NIGHT,.081),(-.611,.129,FOAM,.517),(-.11,.096,NIGHT,.107)):
                        a.drum(-91,hue,*(root+[0,0,elev]),rad,rise,11)
        if self.k!=4:
            a.strut(-91,LENS,spot(1.,height),np.array(spot(1.,height))*[1.,-1.,1.],.039)
        # A canted swim platform. The hinge rails descend into the water.
        w=3.19 if self.k!=4 else 3.841
        loft(a,91,GEL,self.stern-.451,.0,z-.441,1.057,w,.176,.116,3)
        if not self.far:
            for j in range(7):a.block(-87,TEAK,self.stern-.883+j*.144,.0,z-.263,.121,w-.21,.027)
            for dy in (-.31,.31):
                a.strut(91,STEEL,(self.stern-.951,dy,z-.234),(self.stern-1.084,dy,z-1.414),.056)
            for h in (.416,.713,1.016,1.295):a.block(91,LENS,self.stern-.929-.118*h,.0,z-h,.122,.697,.046)
            for s in (-1,1):
                a.strut(91,STEEL,(self.stern+.181,s*1.292,z-.078),(self.stern-.814,s*1.298,z-.431),.086)
            for j in range(2):
                a.block(87,DECK,self.stern-.194+.234*j,.0,z-.157+.123*j,.289,1.224,.137)
    def helm(self,x,z,w=1.):
        a=self.boat
        loft(a,91,self.painted,x,.0,z,.514,1.81*w,.992,.164)
        if self.far:return
        for s in (-1,1):
            a.block(-91,SHADOW,x-.256,s*.63*w,z+.778,.022,.357,.237)
            a.block(-118,TIDE,x-.274,s*.63*w,z+.781,.013,.316,.186)
        centre=np.array([x-.535,.0,z+.812])
        a.pole(-91,STEEL,(x-.209,.0,z+.742),centre,.06,n=10)
        for j in range(18):
            def point(v):
                t=v*pi/9.
                return centre+np.array([.047*cos(t),.205*sin(t),.181*cos(t)])
            a.pole(-91,WHARF,point(j),point(j+1),.023,n=7,cap=False)
            if j%6==0:a.strut(-91,LENS,centre,point(j),.019)
        loft(a,97,self.cloth,x-1.252,.0,z+.417,.521,.667,.156,.083)
        loft(a,97,self.cloth,x-1.541,.0,z+.49,.134,.67,.483,.048)
        a.drum(91,STEEL,x-1.294,.0,z,.107,.482)
    def canvas(self,start,stop,w,z,h,c):
        a=self.boat
        for s in (-1.,1.):
            for x in (start+.113,stop-.247):
                a.pole(91,STEEL,(x-.217,s*(w-.084),z),(x,s*w,z+h),.049,n=7)
            for x in (start,stop):a.strut(-91,LENS,(x,s*w,z+h),(x-.111,.0,z+h+.129),.043)
            a.face(96,c,[(start-.113,s*w,z+h),(stop+.042,s*w,z+h),(stop-.069,.0,z+h+.131),
                         (start-.162,.0,z+h+.131)],normal=(0,0,1))
            a.face(96,tone(c,.65),[(start-.113,s*w,z+h),(stop+.042,s*w,z+h),(stop-.069,.0,z+h+.131),
                         (start-.162,.0,z+h+.131)],normal=(0,0,-1))
            a.block(-96,tone(c,.864),(start+stop)*.5,s*w,z+h-.063,stop-start,.047,.126)
    def radio(self,x,z,height):
        a=self.boat
        a.pole(91,GEL,(x,0.,z-.047),(x-.369,0.,z+height),.118,.061,n=10)
        a.block(91,STEEL,x-.33,.0,z+height-.155,.126,1.328,.071)
        a.drum(91,GEL,x-.372,.0,z+height-.039,.216,.132,11)
        a.block(91,LENS,x-.37,0.,z+height+.116,.132,1.41,.121)
        a.drum(-123,LAMP,x-.326,.0,z+height+.196,.061,.104)
        if self.far:return
        for s in (-1,1):
            a.pole(-91,BLACK,(x-.23,.543*s,z+height-.14),(x-.612,.575*s,z+height+.646),.027,.008,n=6)
        a.face(-96,PORT,[(x-.179,.0,z+.735),(x-1.03,.143,z+.344),(x-.243,.0,z+.275)])
    def canopy(self,x0,x1,w,base,roof,skew,palette,paint):
        a=self.boat
        # One bent windscreen section, raked front and aft edges, recessed
        # cover, rain gutter, transom trim and overhanging cap.
        slope=.68*skew
        z=base;h=roof
        lines=[
           (x0,x1,w,z,.349,91,paint),
           (x0+.033,x1-skew*.31,w-.046,h-.982,.381,91,palette),
           (x0+.099,x1-skew*.37,w-.096,h-.881,.331,91,GLASS),
           (x0+slope*.377,x1-skew,w-.227,h-.191,.421,91,SHADOW),
           (x0+slope*.383,x1-skew-.042,w-.249,h-.098,.429,91,palette),
           (x0-.293,x1-skew+.286,w+.029,h-.045,.492,91,palette),
           (x0-.157,x1-skew+.135,w-.117,h+.071,.532,91,paint)]
        cabins(a,lines,self.far,(2,))
        if not self.far:
            for s in (-1,1):
                a.strut(-91,STEEL,(x1-.427*skew,.453*s,h-.918),(x1-skew+.037,.791*s,h-.268),.018)
            # Back door with a separate dark seal, a raised frame and handle.
            a.block(91,SHADOW,x0-.008,.0,.5*(z+h)-.116,.091,1.169,h-z-.173)
            a.block(91,STEEL,x0-.063,.0,.5*(z+h)-.113,.066,1.103,h-z-.267)
            a.block(-91,GLASS,x0-.106,.0,.5*(z+h)-.079,.031,1.027,h-z-.386)
            a.strut(-90,LENS,(x0-.166,.347,z+.811),(x0-.166,.347,z+1.071),.041)
    def sofa(self,x,y,z,w,d,rot=0.):
        a=Shape()
        loft(a,91,self.painted,0.,0.,.0,w,d,.344,.084,3)
        loft(a,97,self.cloth,0.,0.,.323,w+.039,d+.033,.185,.077,3)
        loft(a,97,self.cloth,.0,.5*d-.03,.388,w+.012,.213,.476,.071,3)
        self.boat.extend(a,(x,y,z),rot)

    def sport(self):
        a=self.boat;z=self.z
        # Recessed dashboard, pilothouse in a single flying curve, a
        # convertible bimini or a long aluminium hard top.
        cabins(a,[
            (-1.806,4.737,1.711,z-.084,.382,91,GEL),
            (-1.743,4.314,1.622,z+.384,.547,91,SHADOW),
            (-1.648,4.151,1.616,z+.463,.571,91,GLASS),
            (-1.15,3.346,1.526,z+.641,.609,91,GEL),
            (-1.03,3.1,1.457,z+.735,.602,91,GEL)],self.far)
        self.helm(-1.826,z)
        reach=-1.043 if self.role=='runabout' else -.236
        cabinz=z+.636
        for s in (-1,1):
            # Front glazing and wraparound returns.
            edge=(-4.251,s*1.632,z+.568)
            mid=(-1.29,1.69*s,cabinz)
            tip=(reach,1.417*s,cabinz)
            brow=(reach-1.281,s*1.293,z+1.596)
            a.face(111,GLASS,[tip,brow,(reach-1.119,0.,z+1.693),(reach+.177,.0,cabinz)],normal=(1.,0.,1.))
            a.face(111,GLASS,[edge,mid,tip,brow],normal=(0,s,.2))
            a.strut(-91,GEL,edge,brow,.073)
            a.strut(-91,SHADOW,brow,(reach-1.099,.0,z+1.692),.072)
            a.strut(-91,GEL,tip,brow,.079)
            for x in (-4.471,-5.672):
                a.strut(91,GEL,(x,s*1.456,z),(x+.619,s*1.393,z+2.01),.146)
            a.strut(91,GEL,(-5.044,s*1.393,z+2.),(-3.78,s*1.393,z+2.),.129)
            if not self.far:self.sofa(-4.457,s*1.381,z,2.126,.642,-pi*.5 if s>0 else pi*.5)
        if self.role=='runabout':
            self.canvas(-5.124,-3.546,1.499,z,2.076,TIDE)
        else:
            loft(a,91,GEL,-3.272,0.,z+1.985,4.978,3.231,.164,.239)
            for s in (-1.,1.):a.strut(91,GEL,(-1.514,s*1.36,z+1.48),(-1.617,s*1.31,z+2.03),.119)
            if not self.far:
                for j in range(7):a.block(-91,GLASS,-2.991+.346*j,.0,z+2.156,.303,1.41,.024)
            self.radio(-4.639,z+2.14,.775)
        loft(a,97,BUFF if self.k==5 else FOAM,-6.194,0.,z-.068,1.116,3.146,.523,.115)
        if not self.far:
            for s in (-1,1):
                loft(a,97,self.cloth,1.522,.572*s,z+.729,2.574,1.039,.159,.083)
                loft(a,97,self.cloth,.405,.571*s,z+.874,.363,1.037,.161,.071)
        decklight(a,.812,z+.223,1.673)
    def tall(self):
        a=self.boat;z=self.z
        mono=self.role!='cat';ferry=self.role=='pilot'
        x0=-3.344 if mono else -4.937
        width=1.686 if mono else 1.998
        if not mono:
            # The bridge deck spans the bows with a trampoline ahead.
            a.block(91,GEL,-1.954,0.,z-.136,9.78,3.662,.251)
            a.block(87,TEAK,-1.87,0.,z-.021,9.52,3.519,.092)
            for x in (3.,5.786):a.block(91,GEL,x,0.,z-.017,.153,3.673,.194)
            for j in range(3 if self.far else 16):a.strut(91,LENS,(2.918,j*.151-1.136,z),(5.813,j*.151-1.136,z),.034)
            if not self.far:
                for x in np.linspace(3.11,5.588,12):a.block(-91,LENS,x,.0,z,.028,2.548,.019)
        tone1=ORANGE if ferry else GEL
        self.canopy(x0,3.576 if ferry else 3.241,width,z-.044,z+2.186,-.235 if ferry else .987,tone1,tone1)
        decklight(a,1.811,z+2.089,width)
        if ferry:
            self.radio(.11,z+2.245,1.721)
            for s in (-1,1):
                for x in (-1.451,1.551):
                    a.drum(91,GEL,x,s*.863,z+2.173,.313,.484,14)
                    a.drum(91,BLACK,x,s*.863,z+2.612,.324,.119,14)
                a.block(-120,ORANGE,-.771,s*2.126,.693,4.375,.048,.188)
                for x in (-6.061,-4.631):
                    a.drum(91,NIGHT,x,s*.862,z-.014,.543,.813,11)
                    a.drum(91,STEEL,x,s*.862,z+.807,.547,.087,11)
        elif mono:
            # Open upper lounge with stairs from the after cockpit.
            self.helm(-.441,z+2.23)
            self.canvas(-3.187,.699,1.372,z+2.255,2.107,NIGHT)
            self.sofa(-2.784,.0,z+2.227,2.384,.62,pi)
            for s in (-1,1):
                a.strut(91,GEL,(-2.951,1.478*s,z+2.484),(.482,1.318*s,z+3.061),.227,.381)
                for x in (-2.921,.317):a.strut(91,STEEL,(x,s*1.383,z+2.281),(x,s*1.377,z+4.333),.075)
                a.strut(91,STEEL,(-5.298,1.013+.383*s,z+.066),(-3.276,1.013+.383*s,z+2.206),.082)
                a.strut(-91,STEEL,(-5.298,1.013+.383*s,z+.926),(-3.276,1.013+.383*s,z+3.076),.051)
                for j in range(3):a.strut(-91,STEEL,(-5.298+j,1.013+.383*s,z+j*1.072),
                                                        (-5.298+j,1.013+.383*s,z+j*1.072+.864),.043)
            for i in range(11):
                a.block(87,TEAK,-5.212+i*.189,1.013,z+.123+i*.203,.244,.763,.143)
            self.radio(-2.314,z+4.469,1.012)
            self.sofa(-5.557,-.418,z,1.897,.639,pi)
            loft(a,97,FOAM,4.33,0.,z+.217,1.721,2.429,.252,.094)
        else:
            self.radio(-3.94,z+2.214,1.024)
            for s in (-1,1):
                loft(a,91,NIGHT,-1.227,s*.98,z+2.252,5.804,1.358,.057,.02,3)
                if not self.far:
                    for i in range(16):a.block(-91,STEEL,-3.929+i*.36,s*.98,z+2.285,.018,1.386,.015)
            self.sofa(-5.979,.0,z+.014,3.146,.568,pi)
    def open_deck(self):
        a=self.boat;z=self.z
        dive=self.role=='dive'
        launch=self.role=='launch'
        if launch:
            self.canopy(-2.603,3.017,1.446,z-.074,z+1.914,.437,WHARF,TEAK)
            self.canvas(-6.278,-2.703,1.61,z,1.893,CANVAS)
            self.sofa(-5.91,0,z,2.737,.623,pi)
            for s in (-1,1):self.sofa(-4.257,s*1.244,z,1.937,.512,-pi*.5*s)
            a.drum(91,GEL,-4.514,.0,z,.106,.764)
            a.drum(87,WHARF,-4.514,.0,z+.736,.638,.088,22)
            a.drum(90,BRASS,1.371,.0,z+1.971,.163,.71,14)
            a.pole(90,BRASS,(1.352,0,z+2.641),(1.694,0,z+2.716),.114,.236,n=14)
            for s in (-1,1):a.block(91,GEL,-1.531,s*1.336,z+2.,3.77,.073,.081)
        elif not dive:
            self.canopy(-1.562,2.714,1.348,z-.068,z+1.987,.512,TEAL,GEL)
            self.radio(-.246,z+2.01,1.303)
            for s in (-1.,1.):
                a.pole(91,STEEL,(-2.696,s*1.353,z),(-4.867,s*2.73,z+4.463),.091,.043)
                a.pole(-93,NIGHT,(-4.867,s*2.73,z+4.463),(-5.733,s*1.294,z+.158),.012)
                for i in range(3):
                    x=-5.462+i*.868
                    a.block(91,TIDE,x,s*1.125,z+.294,.735,.677,.586)
                    a.block(91,GEL,x,s*1.125,z+.578,.766,.704,.078)
        else:
            self.helm(1.258,z)
            self.canvas(-3.917,1.672,1.642,z,2.147,NIGHT)
            self.sofa(-5.563,.0,z,2.42,.53,pi)
            for s in (-1,1):
                a.block(91,GEL,-1.348,s*1.481,z+.251,4.991,.376,.516)
                for j in range(6):
                    x=-3.29+.63*j
                    a.drum(91,LENS,x,s*1.447,z+.411,.158,.673,9)
                    a.drum(-91,LIME,x,s*1.447,z+.889,.166,.103,9)
                    a.drum(91,BLACK,x,s*1.447,z+1.066,.058,.127,9)
                    a.strut(91,ORANGE,(x-.072,s*1.447,z+1.216),(x+.072,s*1.447,z+1.216),.057)
            for x in (2.39,3.271):loft(a,97,NIGHT,x,.0,z+.093,.731,2.261,.241,.078)
        decklight(a,1.896,z+.417,1.713)
    def finish(self):
        if self.k==4:
            for side in (-1,1):self.shell(1.712*side)
        else:self.shell(0.)
        self.rails()
        if self.k in (0,5):self.sport()
        elif self.k in (1,3,4):self.tall()
        else:self.open_deck()
        return self.boat

def yacht(v,small=False):
    return Hull(v,small).finish()

def cradle(k):
    h=Hull(k,False);a=Shape();lift=2.176
    for s in (-1,1):
        a.block(91,STEEL,-.397,s*1.23,.247,11.121,.13,.262)
        a.block(91,TIDE,-.397,s*1.231,.26,11.111,.16,.143)
    for t in (.164,.372,.554,.746):
        x=h.stern*(1.-t)+h.front*t
        a.block(91,STEEL,x,.0,.128,.378,4.423,.251)
        a.block(87,WHARF,x,.0,.518,.871,.598,.683)
        a.block(87,TEAK,x,.0,.953,.938,.756,.195)
        for s in (-1,1):
            r=h.radius(t)
            support=(x+.156,s*(r*.535),lift-.744)
            leg=(x,s*1.918,.207)
            a.strut(91,TIDE,leg,support,.146,.191)
            a.strut(91,TIDE,(x,s*.692,.183),support,.118)
            a.strut(91,TIDE,leg,(x,s*1.312,.844),.089)
            a.strut(87,WHARF,(x+.134,s*r*.344,lift-.946),(x+.134,s*r*.684,lift-.404),.462,.154)
            a.block(91,GEL,x,s*1.94,.143,.421,.391,.097)
            for dx in (-.123,.123):
                a.drum(-91,STEEL,x+dx,s*1.942,.249,.049,.123,6)
            if t!=.164:
                a.strut(91,STEEL,(x+.008,s*1.114,1.033),(x-1.913,s*1.355,.214),.088)
    return a

def dry_cart(c):
    a=Shape()
    for s in (-1,1):
        a.block(91,STEEL,s*.6,0.,.296,.044,1.833,.092)
        for t in (-1,1):
            a.pole(91,RUBBER,(s*.56,t*.688,.149),(s*.674,t*.688,.149),.151,n=13)
            a.pole(-91,GEL,(s*.665,t*.688,.149),(s*.684,t*.688,.149),.093,n=9)
            a.strut(91,NIGHT,(s*.623,t*.799,.311),(s*.623,t*.799,1.162),.077)
    for level in (.36,.758,1.146):a.block(91,c,0.,0.,level,1.331,1.673,.083)
    for i in range(3):
        a.block(91,BUFF,.0,(i-1)*.468,.536,.993,.346,.267)
    for i in range(3):
        for k in range(2):
            x=(i-1)*.362;y=(k-.5)*.56
            a.drum(91,FOAM,x,y,1.188,.163,.327,11)
            a.drum(-91,HULL_PAINT[(2*i+k)%8],x,y,1.237,.165,.186,11)
            a.drum(91,LENS,x,y,1.507,.167,.031,11)
            a.drum(-91,HULL_PAINT[(i+k)%8],x,y,1.536,.117,.003,11)
    return a
