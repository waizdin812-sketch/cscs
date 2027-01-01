"""Roof pools, sheltered outdoor lounges and observation terraces.

A deck is designed in the building frame. X=0 is the axis of the front
door. The stair comes up through the rear, facing the water. Dimensions
and paths in this file are metres measured at the finished walking face.
"""
from rooms import *
from hearth import china,pitcher,ALLOY,CELADON
from joinery import fitting
from dataclasses import dataclass

ROPE=srgb('d4c9a7')
WHITING=srgb('e4ddd3')
CEDAR_RED=srgb('805034')
INK=srgb('2b4245')
MINT=srgb('529485')
PEWTER=srgb('8a9b9d')
OCEAN=srgb('306c8a')
SHALE=srgb('444245')
MOSS=srgb('556d48')
ORCHID=srgb('bf7856')
INDIGO=srgb('2e4e76')
ACCENT=(MINT,INK,ORCHID,OCEAN,INDIGO)

def cypress(g,x,y,z,seed):
    rng=np.random.default_rng(seed+75214)
    t=rng.uniform(1.034,1.756)
    g.drum(87,NUT,x,y,z,.038,t*.88,6,.008)
    for j in range(27):
        u=j/27
        a=j*2.401
        r=.237*(1-u)**.35
        dx=cos(a)*r*.48;dy=sin(a)*r*.48
        top=z+t*(.43+.56*u)
        g.pole(-104,tone(MOSS,.646+rng.uniform(0.,.85)),(x+dx,y+dy,top-t*.27),
               (x+dx*1.83,y+dy*1.83,top),r*.471,.004,n=6)

def trough(temperate,seed):
    g=Shape()
    c=PEWTER if temperate else WHITING
    g.block(81,c,0.,0.,.304,2.114,.779,.569)
    g.block(98,INK,0.,.0,.603,2.09,.769,.041)
    for s in (-1,1):
        g.block(-91,BRONZE,.0,.39*s,.514,2.147,.053,.06)
        for x in (-.97,.97):
            g.block(-88,CEDAR_RED,x,.397*s,.309,.113,.059,.605)
    for j in range(3):
        x=(j-1)*.63
        if temperate:
            cypress(g,x,.0,.62,seed+j)
        else:
            for n in range(15):
                angle=n*2.42+seed
                r=.296+.11*sin(n*1.9)
                u,v=cos(angle),sin(angle)
                points=[(x+u*r*f,v*r*f,.617+(.34+.26*abs(v))*sin(f*1.973)+.063*cos(n*9.))
                        for f in (0.,.63,1.)]
                p,q,h=points
                col=tone(LEAF,.6+.625*(n%3))
                g.pole(-104,col,p,q,.013,.042,n=5)
                g.pole(-104,col,q,h,.042,.003,n=5)
                if n%4==0:
                    g.globe(-114,(ORCHID,PAPER,MIST)[n%3],h,.076,6,.747,3)
    return g

def screen(p,kind,w,d,cloth,slope):
    # A rigid pergola in the northern mountains, sailcloth cabana on the
    # reef, or a metal lattice with shadow fins on downtown roof terraces.
    g=Shape()
    timber=kind!=1
    m,c=(87,NUT) if timber else (91,INK)
    h=2.683 if kind==1 else 2.555
    def peak(t):return h+(1.-abs(t)**1.6)*slope
    for s in (-1,1):
        for f in (-1,1):
            x=s*w*.5;y=f*d*.5
            g.block(81,PEWTER,x,y,.126,.243,.248,.252)
            g.block(m,c,x,y,h*.51,.141,.144,h*1.02)
            g.strut(-m,c,(x,y,h-.574),(x-.548*s,y,h),.108,.092)
            g.block(-90,BRONZE,x,y,.319,.151,.154,.14)
            g.drum(-91,PEWTER,x,y,h+.108,.104,.079,8)
        g.block(m,c,s*w*.5,0.,h,.157,d+.486,.198)
        g.block(m,c,0.,s*d*.5,h+.038,w+.429,.152,.217)
        g.block(-123,LAMP,.0,s*(d*.5-.091),h+.024,w-.461,.029,.053)
    n=max(8,round(w/.337))
    for j in range(n+1):
        t=2.*j/n-1
        x=t*w*.5
        if kind!=2:
            g.block(-m,tone(c,1.37),x,.0,peak(t)+.146,.099,d+.136,.143)
        if kind==0 and j%3==0:
            for sign in (-1,1):
                g.strut(-87,ASH,(x,sign*d*.5,h),(x,sign*d*.5,peak(t)+.16),.066,.077)
        if j==n:break
        u=t+2./n
        xx=u*w*.5
        if kind==0:
            for sign in (-1,1):
                g.strut(87,NUT,(x,sign*d*.5,peak(t)+.048),
                        (xx,sign*d*.5,peak(u)+.048),.144,.119)
            g.strut(95,SHALE,(x,.0,peak(t)+.228),(xx,.0,peak(u)+.228),d+.334,.051)
        if kind==2:
            # A shallow hanging fold between ribs, with a scalloped valance.
            for a,b,l,r in ((x,(x+xx)/2,0.,-.084),((x+xx)/2,xx,-.084,0.)):
                z0=h+.163+l+slope*cos(pi*a/w)
                z1=h+.163+r+slope*cos(pi*b/w)
                g.strut(96,cloth,(a,.0,z0),(b,.0,z1),d+.169,.037)
                g.strut(-96,cloth,(a,-d*.5-.084,z0-.126),(b,-d*.5-.084,z1-.126),.021,.312)
            if j in (0,n-1):
                g.block(-87,ASH,x if not j else xx,.0,h+.109,.052,d+.214,.068)
    if kind==2:
        for sign in (-1,1):
            for f in (-1,1):
                for j in range(7):
                    y=f*(d/2-j*.053)
                    x=sign*(w*.5+.13+.024*sin(2.094*j))
                    a=(x,y,h+.07)
                    b=(x,y+f*.183,1.193)
                    e=(x,y,.093+.025*sin(j*1.411))
                    g.strut(-96,tone(WHITING,1.-.024*j),a,b,.082,.061,up=(1,0,0))
                    g.strut(-96,tone(WHITING,1.-.023*j),b,e,.082,.061,up=(1,0,0))
                g.block(-97,cloth,sign*(w*.5+.106),f*(d/2+.015),1.193,.252,.409,.077)
    p.put(g,k=10,dry=False)

def drybench(seed):
    a=Shape()
    wood=WOOD[seed%len(WOOD)]
    a.block(88,wood,0.,.0,.207,2.036,.706,.388)
    loft(a,97,WHITING,0.,.0,.403,2.071,.729,.168,.056)
    for s in (-1.,1.):
        for j in range(4):
            a.block(-87,tone(wood,.821+.117*j),.0,.371*s,.072+.074*j,1.984,.019,.053)
    for i in range(3):
        for j in range(3-i):
            y=-.169+j*.157+i*.078
            a.pole(-97,ACCENT[(seed+i+j)%5],(-.946,y,.576+i*.135),(-.429,y,.576+i*.135),.077,n=10)
            a.pole(-97,PAPER,(-.544,y,.576+i*.135),(-.511,y,.576+i*.135),.079,n=10)
            a.pole(-97,WHITING,(-.439,y,.576+i*.135),(-.419,y,.576+i*.135),.037,n=8)
    a.block(-87,NUT,.487,-.017,.527,.726,.511,.054)
    pitcher(a,.638,.0,.554,CELADON)
    for s in (-1,1):china(a,.313,.134*s,.554,seed,1,True)
    return a

def scope(p,x,y,yaw,solar):
    g=Shape()
    g.drum(91,INK,.0,.0,.0,.239,.127,12,.129)
    g.drum(91,PEWTER,.0,.0,.117,.058,1.123,10)
    g.drum(-90,BRASS,.0,.0,.156,.078,.193,10)
    for s in (-1,1):
        g.block(91,INK,.146*s,.0,1.328,.036,.127,.303)
        u=.091*s
        g.pole(91,INDIGO,(u,-.188,1.525),(u,.206,1.485),.076,.106,12)
        g.pole(-91,RUBBER,(u,-.188,1.525),(u,-.28,1.533),.061,.049,n=12)
        g.pole(-90,ALLOY,(u,.169,1.488),(u,.226,1.484),.115,.118,n=12)
        g.pole(-111,GLAZE,(u,.225,1.484),(u,.235,1.483),.089,n=12)
    g.pole(-90,BRASS,(-.216,.0,1.436),(.216,.0,1.436),.053,n=10)
    if solar:
        for j in range(32):
            a=pi*j/16
            u=.689 if j%4 else .513
            g.strut(-90,BRASS,(cos(a)*u,sin(a)*u,.022),(.806*cos(a),.806*sin(a),.022),.029,.018)
    p.put(g,x,y,.0,yaw)

def brass_floor(q,w,d,c,wood=False):
    a=Shape()
    a.block(-88 if wood else -85,c,0,.0,.009,w,d,.017)
    for s in (-1,1):
        a.block(-90,BRONZE,s*(w*.5-.117),.0,.026,.019,d-.202,.019)
        a.block(-90,BRONZE,.0,s*(d*.5-.117),.026,w-.212,.021,.019)
    if wood:
        count=int(w/.195)
        for j in range(1,count):
            a.block(-87,tone(c,.488),w*(j/count-.5),.0,.019,.014,d-.278,.007)
    q.put(a,hard=False)


def counter(q,span,seed):
    # Local front at -Y. Cabinet returns and shelf rails leave room behind
    # the bar for the service run. Stools have a curved upholstered back.
    length=span*.5
    c=ACCENT[seed%5]
    g=Shape()
    g.block(88,NUT,0.,.0,.477,span,.562,.953)
    g.block(85,WHITING,0.,-.085,1.003,span+.212,.884,.101)
    g.block(-123,LAMP,0.,-.315,.927,span-.078,.039,.028)
    g.block(-91,BRASS,0.,-.43,.221,span-.162,.053,.063)
    for s in (-1,1):
        g.block(91,BRONZE,(length-.129)*s,-.371,.223,.059,.168,.049)
        g.block(88,c,(length-.013)*s,.0,.477,.126,.59,.898)
        g.block(-90,BRONZE,(length+.044)*s,.0,.857,.018,.591,.079)
    count=int(span/.077)
    for j in range(1,count):
        g.block(-87,tone(ASH,1.+.12*sin(j*.472)),span*(j/count-.5),-.294,.498,.048,.035,.786)
    q.put(g)
    g=Shape()
    for s in (-1,1):
        g.block(87,NUT,s*(length-.096),1.679,1.114,.117,.514,2.227)
    for z in (.233,.711,1.169,1.597,2.06):
        g.block(87,ASH,0.,1.692,z,span,.474,.057)
        g.block(-90,BRASS,0.,1.451,z+.102,span,.018,.031)
        if z>1:
            g.block(-123,LAMP,.0,1.542,z-.049,span-.241,.025,.023)
    g.block(91,c,0.,1.935,1.133,span,.057,1.907)
    for j in range(int(span/.667)):
        x=-length+.372+j*.661
        china(g,x,1.71,.268,j,4,True)
        if j%2:
            pitcher(g,x,1.683,.744,c)
        else:china(g,x,1.683,.744,seed+j,7,False)
        for i in range(-1,2):
            drink(g,x+i*.175,1.689,1.199,2+(j+i)%3*3)
            drink(g,x+i*.175,1.718,1.627,(j+i)%2*3)
    q.put(g)
    count=int(span/.894)
    for j in range(count):
        x=span*((j+.5)/count-.5)
        g=Shape()
        g.drum(91,INK,0.,.0,0.,.271,.089,12,.18)
        g.drum(91,BRONZE,0.,.0,.087,.052,.592,10)
        g.drum(91,INK,0.,.0,.197,.201,.041,12)
        g.drum(88,CEDAR_RED,0.,.0,.652,.179,.076,12,.265)
        g.drum(97,c,0.,.0,.722,.26,.087,16,.244)
        for i in range(6):
            a=-.93+i*.31
            b=a+.31
            u,v=.247*sin(a),-.247*cos(a)
            if i in (0,5):
                g.block(-90,BRASS,u,v,.861,.042,.042,.341)
            g.strut(97,c,(u,v,.99),(.247*sin(b),-.247*cos(b),.99),.058,.136)
        drink(g,0.,.597,1.054,j+1)
        q.put(g,x,-.943,.0)
    q.test('sky.bar',0.,.872)
    q.test('sky.stool',.0,-1.987)

def bower(q,style,span,depth,seed,dining_set=False):
    # Maintain a central opening on the front. In the mountain lodges
    # wind slats are on the windward side only, not across the view.
    c=ACCENT[seed%5]
    brass_floor(q,span+.36,depth+.323,ASH if style!=1 else CREAM,style!=1)
    screen(q,style,span,depth,c,.66 if style==0 else (.188 if style==2 else 0.))
    if style!=2:
        g=Shape()
        for j in range(int(span/.186)-1):
            x=-span*.5+.209+j*.186
            g.block(87 if not style else 91,ASH if not style else PEWTER,x,depth*.5,
                    1.362,.111,.114,2.281,(-.58 if style else .074))
        for z in (.286,2.384):
            g.block(-90,BRONZE,0.,depth*.5-.066,z,span,.041,.071)
        q.put(g)
    if dining_set:
        dining(q,0.,0.,var=seed%5)
    else:
        var=seed%7
        q.model(('fit','sofa',var),lambda:fitting('sofa',var),.0,depth*.5-.695,.0,.0,k=10)
        detail(q,'tea',0.,depth*.5-1.873,v=var)
        for s in (-1,1):
            q.model(('fit','club',var),lambda:fitting('club',var),(span*.5-.648)*s,-.414,.0,
                    -s*pi*.623,k=10)
    q.test('sky.bower',0.,-depth*.5-.61)
    for x in (-span*.5+.248,span*.5-.248):
        lantern(q,x,depth*.5-.249,2.561,seed)

def lantern(q,x,y,top,seed):
    def create():
        g=Shape()
        g.drum(-90,BRONZE,0.,0.,-.447,.018,.447,6)
        g.drum(-123,LAMP,.0,.0,-.744,.128,.369,10,.118)
        for j in range(10):
            a=pi*.2*j
            g.drum(-87,CEDAR_RED,.13*cos(a),.13*sin(a),-.786,.013,.427,5)
        for z in (-.39,-.809):g.drum(-90,INK,.0,.0,z,.157,.044,10)
        return g
    q.model(('roof.lantern',),create,x,y,top,.0,10,hard=False)

def settee(q,seed):
    # A slatted high-backed reading bench around the observation terrace.
    timber=WOOD[seed%8]
    g=Shape()
    for s in (-1,1):
        g.block(81,SHALE,.933*s,.0,.236,.184,.658,.472)
        g.strut(91,INK,(.933*s,.284,.291),(.933*s,.47,1.269),.081,.078)
        g.block(91,INK,.933*s,.0,.717,.066,.641,.058)
        g.block(91,INK,.933*s,-.249,.592,.059,.059,.277)
    for j in range(6):
        g.block(87,timber,.0,-.276+.106*j,.461,2.276,.093,.061)
        g.block(87,timber,.0,.287+j*.021,.654+j*.109,2.276,.073,.094)
    loft(g,97,ACCENT[seed%5],.0,-.017,.498,1.778,.551,.073)
    q.put(g)
    q.test('sky.settee',.0,-1.01)

def compass(q,r):
    g=Shape()
    g.drum(-85,INK,.0,.0,.009,r+.08,.024,40)
    for j in range(64):
        a=pi*j/32
        b=a+pi/32
        g.strut(-90,BRASS,(r*cos(a),r*sin(a),.042),(r*cos(b),r*sin(b),.042),.039,.011)
        t=r-(.332 if j%4==0 else .139)
        g.strut(-90,WHITING,(t*cos(a),t*sin(a),.042),(r*cos(a),r*sin(a),.042),.024,.011)
    for j in range(8):
        a=j*pi/4
        t=r*(.856 if not j%2 else .555)
        for s in (-1,1):
            tri=[(.0,.0,.039),(cos(a)*t,sin(a)*t,.039),
                 (cos(a+s*pi/8)*r*.278,sin(a+s*pi/8)*r*.278,.039)]
            g.face(-90,BRASS if s<0 else WHITING,tri if s>0 else tri[::-1])
    g.drum(-90,BRASS,0.,.0,.042,.184,.012,14)
    q.put(g,hard=False)


def apron(g,w,d,finish,lip):
    # The recessed step cut remains clear. All relief is on the outside
    # of the retaining walls or across the coping. No hidden blocking box.
    stone=finish==4
    cedar=finish==3
    rng=np.random.default_rng(round(w*d*431.))
    for s in (-1,1):
        for i in range(2):
            along=pi*.5 if not i else .0
            normal=(w*.5+.242,0.) if not i else (.0,d*.5+.242)
            length=d+.451 if not i else w*.5-.916
            x=s*normal[0] if not i else (length*.5+.916)*s
            y=0. if not i else normal[1]
            wrap=Shape()
            limit=length*.5
            if stone:
                for k in range(3):
                    n=max(5,round(length/.487))-k
                    span=length/n
                    for j in range(n):
                        # Taper the corners of each basalt panel individually.
                        u=-limit+span*(j+.5)
                        c=tone(SHALE,rng.uniform(.741,1.317))
                        top=.189+.307*k
                        wrap.block(-81,c,u,.0,top,span-.011,rng.uniform(.1,.233),.304)
                        if k==2 and j%3:
                            wrap.globe(-81,c,(u,.0,.992),min(.255,.467*span),6,rng.uniform(.43,.9),4)
            elif cedar:
                for j in range(8):
                    wrap.block(-87,tone(CEDAR_RED,.9+.073*j),.0,.0,.087+.112*j,length,.112,.103)
                for j in range(2):
                    wrap.block(-90,BRONZE,.0,.0,.235+.553*j,length,.154,.052)
            else:
                cover=(WHITING,PEWTER,MINT,INK)[finish%4]
                n=max(3,round(length/.586))
                for j in range(n):
                    wrap.block(-85,tone(cover,1.+.063*(j%3)),length*((j+.5)/n-.5),.0,.486,
                               length/n-.013,.071,.816)
                wrap.block(-91,INK,0.,.0,.114,length,.089,.118)
                wrap.block(-123,LAMP,0.,.0,.801,length,.091,.029)
            g.extend(wrap,(x,y,.0),along)
        n=max(1,int(d/.546))
        for j in range(1,n):
            g.block(-90,tone(lip,.516),(w*.5+.119)*s,d*(j/n-.5),1.033,.311,.012,.006)
    if finish in (3,4):
        # Stone spillway with a bamboo feed, away from the ladder.
        x=1.53-w*.5
        y=-d*.5-.144
        g.block(81,SHALE,x,y,1.163,1.456,.483,.288)
        for j in range(2):
            u=x+.368*(j-.5)
            g.drum(87,ASH,u,y,1.306,.098,.565,9)
            g.pole(87,ASH,(u,y,1.744),(u,y+.557,1.609),.085,n=10)
            g.pole(-87,INK,(u,y+.557,1.609),(u,y+.564,1.608),.066,n=10)
            for t in (1.365,1.84):g.drum(-87,BRONZE,u,y,t,.105,.037,10)
        g.block(87,NUT,x,y,1.57,1.36,.087,.079)
    elif finish in (1,2):
        for j in range(math.ceil(w/1.816)):
            x=w*((j+.5)/math.ceil(w/1.816)-.5)
            g.block(-123,MIST,x,-d*.5-.264,.228,.827,.017,.043)

@dataclass
class Terrace:
    deck:Plot
    half:float
    d:float
    serial:int
    hot:bool
    build_pool:object
    bed:object
    shade:object

    def pool(self,x,y,w,d,angle,finish,via):
        p=self.deck
        t=p.shift(x,y,.0,angle)
        for u in (-1.,1.):
            for v in (-1.,1.):
                rx,ry,_=np.array([u*(w*.5+.443),v*(d*.5+.51),.0])@frame(angle)+[x,y,0.]
                assert abs(rx)<self.half-.318 and .318<ry<self.d-.383,(self.serial,rx,ry)
        self.build_pool(t,w,d,self.hot,finish=finish)
        xx=x-(d*.5+2.678)*sin(angle);yy=y+(d*.5+2.678)*cos(angle)
        route=[(.0,self.d-8.116,.0),*[(a,b,.0) for a,b in via],(xx,yy,.0)]
        p.checkpath('deck'+str(self.serial),route,.291)
        # Photograph both the arrival and the return towards the staircase.
        t.shot(str(self.serial)+'_edge',-.78,d*.5+3.385,.0,-83,-9,hour=15.143)
        p.shot(str(self.serial)+'_sky',.117,self.d-8.327,
               .0,math.degrees(atan2(y-self.d+8.327,x-.117)),-6,hour=17.02)

    def flowers(self,x,y,angle=0.,evergreen=False,variation=0):
        seed=(self.serial+variation)%4
        self.deck.model(('sky.trough',evergreen,seed),lambda:trough(evergreen,seed),
                        x,y,0.,angle,10)
    def towels(self,x,y,angle=0.):
        v=self.serial%6
        self.deck.model(('sky.towels',v),lambda:drybench(v),x,y,.0,angle,10)
    def relax(self,x,y,yaw,spread=1.042,shade=False,seed=0):
        q=self.deck.shift(x,y,.0,yaw)
        for i in (-1,1):
            v=(self.serial+i+seed)%8
            q.model(('sunbed',v),lambda:self.bed(v),i*spread,.0,.0,-.076*i,k=10)
        if shade:
            k=(self.serial+seed)%5
            q.model(('shade',k),lambda:self.shade(k),.0,.447,.0,.0,k=10)
        q.test('sky.relax',0.,-1.467)
    def photo(self,label,x,y,yaw,hour=15.48,z=.0,tilt=-6.417):
        self.deck.shot(str(self.serial)+'_'+label,x,y,z,yaw,tilt,hour=hour)

    def finance(self):
        # Trading tower. The original panorama point at (0,12.93) is on
        # an eight-point wind rose, with a clear sightline to the water.
        p=self.deck
        self.pool(-10.098,10.611,17.754,5.434,-pi*.5,1,[(0.,10.611)])
        compass(p.shift(0.,12.93),2.764)
        p.test('panorama3214',0.,12.93)
        for j,x in enumerate((-3.63,1.16,5.583,10.037)):
            a=(j-1.5)*.251+pi
            scope(p,x,1.427,a,True)
            p.test('sky.look',x,2.317)
        for j in range(3):
            self.flowers(-4.147+6.274*j,26.4,.0,False,j)
        self.flowers(-12.541,24.382,pi*.5)
        self.flowers(12.495,23.802,pi*.5)
        self.towels(-5.249,5.716,pi*.5)
        self.towels(-5.32,16.32,pi*.5)
        for j in range(2):
            q=p.shift(9.467,7.301+j*8.44,.0,-pi*.5)
            brass_floor(q,5.89,5.417,WHITING)
            screen(q,1,5.316,4.876,PEWTER,0.)
            if not j:self.relax(9.467,7.301,-pi*.5,1.207)
            else:
                settee(q.shift(.0,1.619),4)
                settee(q.shift(.0,-1.619,.0,pi),3)
                detail(q,'tea',.0,.0,v=3)
        settee(p.shift(6.162,23.463),5)
        settee(p.shift(-7.638,23.492),2)
        for j in range(2):
            self.flowers(13.731,8.117+j*7.103,pi*.5,False,j)
        self.photo('belvedere',10.812,24.762,-127.,15.478,1.37,-19)
        self.photo('binoculars',-4.61,4.49,-31.7,17.179)
        self.photo('longwater',-11.732,24.167,-79.141,21.321)

    def garden_hotel(self):
        # A long infinity edge facing the bay and a guest lounge behind.
        p=self.deck
        self.pool(-5.765,5.331,18.953,7.527,0.,2,[(-5.765,16.349)])
        for j in range(2):
            q=p.shift(11.392,5.209+j*8.37,.0,-pi*.5)
            bower(q,1,6.113,6.613,2+2*j,dining_set=(j==0))
            self.flowers(16.864,5.028+j*8.646,pi*.5,False,j)
        bar=p.shift(10.611,22.327)
        brass_floor(bar,10.913,6.492,NUT,True)
        screen(bar,1,9.471,5.791,INK,.0)
        counter(bar,6.766,1)
        for x in (-2.618,.0,2.618):lantern(bar,x,.0,2.772,1)
        for j in range(2):
            self.relax(-13.421+j*5.746,21.893,-.079+.087*j,1.033,True,j+2)
            self.flowers(-14.262+j*5.412,25.82,.0,False,j)
            self.flowers(-16.774,4.214+j*3.413,pi*.5,False,j)
        self.towels(-13.919,11.358)
        self.towels(2.511,11.57)
        settee(p.shift(.127,14.78),4)
        self.flowers(5.837,17.954,pi*.5)
        for x in (-4.874,2.694):
            self.flowers(x,25.847)
        self.photo('salon',5.527,16.195,46.,16.57)
        self.photo('cafe',11.021,18.269,94.,20.79,.0,-3.)
        self.photo('edgewater',-16.549,16.387,-35.73,12.14,.83,-12.4)
        self.photo('lawn',-5.836,13.176,129.2,15.82)

    def moon(self):
        p=self.deck
        # Reef resort. Two low canvas rooms stand to windward, their
        # fronts look across a narrow lap pool to the outer islands.
        self.pool(10.742,10.71,16.81,6.813,pi*.5,6,[(.0,10.71)])
        for j in range(2):
            q=p.shift(-10.748,5.163+j*8.493,.0,pi*.5)
            bower(q,2,5.644,5.93,j*2,False)
            self.flowers(-14.966,4.981+8.137*j,pi*.5,False,j)
        brass_floor(p.shift(6.94,21.974),7.11,4.09,CEDAR,True)
        for j,x in enumerate((-3.117,2.009)):
            self.relax(x,4.483,.047+j*.051,.954,True,j+1)
            self.flowers(x,1.284,.0,False,j)
        self.towels(4.391,15.941,-pi*.5)
        self.towels(4.968,7.418,-pi*.5)
        self.relax(6.775,21.973,-pi*.5,.894,False,1)
        q=p.shift(-9.141,21.119)
        brass_floor(q,10.283,6.25,CEDAR,True)
        screen(q,2,9.63,5.693,ORCHID,.274)
        counter(q,6.37,2)
        for s in (-1,1):lantern(q,s*2.79,.0,2.867,0)
        settee(p.shift(-4.004,12.878,.0,pi*.5),6)
        scope(p,13.104,22.194,.317,False)
        self.photo('canvas',-.937,8.83,165.724,14.168)
        self.photo('leeward',-3.417,14.079,129.,18.157)
        self.photo('reef',1.973,16.32,-51.3,12.87,1.043,-14.)


    def spring(self):
        p=self.deck
        north=self.serial==1940
        if north:
            self.pool(-3.99,5.361,12.152,7.642,.0,3,[(-3.99,14.097)])
            bower(p.shift(8.421,6.924,.0,-pi*.5),0,8.52,5.812,4)
            settee(p.shift(-11.763,6.451,.0,pi*.5),2)
            self.towels(-9.188,11.317)
            self.towels(.913,11.317)
            for j in range(2):
                self.flowers(-9.664+6.588*j,21.739,.0,True,j)
                self.flowers(12.21,4.772+j*4.132,pi*.5,True,j)
            q=p.shift(-7.773,17.538)
            brass_floor(q,7.258,5.128,NUT,True)
            screen(q,0,6.818,4.32,DENIM,.769)
            dining(q,.0,.0,var=3,people=6)
            self.relax(7.699,18.419,-.326,1.039,False)
            settee(p.shift(10.764,15.449,.0,-pi*.5),2)
            self.photo('snowbath',-11.382,14.681,-40.7,11.917,1.,-14.)
            self.photo('salon',1.847,12.652,-39.16,17.29)
        else:
            self.pool(7.729,8.552,12.887,6.857,pi*.5,4,[(.0,8.552)])
            bower(p.shift(-7.838,16.674),2,6.183,5.581,2,True)
            q=p.shift(-7.824,5.848,theta=pi*.5)
            screen(q,1,7.147,5.32,WHITING,.0)
            brass_floor(q,7.38,5.729,ASH,True)
            self.relax(-7.726,5.832,pi*.5,1.073)
            self.towels(2.074,3.587,pi*.5)
            self.towels(2.074,13.173,pi*.5)
            for j in range(3):
                self.flowers(-11.871,3.967+j*3.23,pi*.5,False,j)
                self.flowers(-9.783+3.189*j,20.726,.0,False,j)
            for j in range(2):
                self.flowers(7.26+3.392*j,20.804,.0,False,j)
            settee(p.shift(7.741,18.458),4)
            scope(p,-3.472,1.637,2.85,False)
            self.photo('hotbasin',10.734,17.149,-121.,14.514,.83,-12.13)
            self.photo('canopy',.02,11.786,-141.86,18.65)
        p.test('sky.spring',.0,self.d-8.954)

    def house(self):
        p=self.deck;code=self.serial
        x=self.half;d=self.d
        # Three estates share an address court, not a deck or a view.
        # Lengthways lap pools at the south and north edges. Narrower
        # roofs turn a plunge pool across the end wall instead.
        styles={
          1901:(0,-1,3),3156:(1,1,5),3171:(2,-1,6),3201:(1,-1,1),
          3251:(0,1,1),3257:(2,1,5),3263:(3,-1,6),3601:(3,1,2),
          3652:(1,-1,5),3657:(3,1,6),3662:(2,1,2),3670:(2,-1,2),
          3671:(1,1,1),3673:(3,-1,5),4401:(0,-1,6),5401:(1,1,4)
        }
        layout,s,finish=styles[code]
        evergreen=code in (1901,)
        canopy=0 if evergreen else 2 if code in (4401,3673,3652,3171,3601) else 1
        back=(x+2.724)*.5
        seed=code%8
        if layout in (1,3):
            # At the long edge a cleared aisle leads directly up the
            # ladder. Front end of the stair well remains the pivot.
            depth=min(5.929,.435*x+.094*(code%4))
            cx=(x-depth*.5-1.38)*s
            length=d-(8.311 if layout==1 else 10.076)
            cy=1.426+.5*length
            self.pool(cx,cy,length,depth,s*pi*.5,finish,[(.0,cy)])
            if layout==1:
                q=p.shift(-s*back,5.712,0.,s*pi*.5)
                bower(q,canopy,6.563,min(5.426,x-4.431),seed)
                self.towels(-s*back,10.229,pi)
            else:
                self.relax(-s*back,4.277,s*.621,.842,True)
                self.towels(-s*(x-1.277),8.737,pi*.5)
                settee(p.shift(-s*back,9.61),seed)
                self.flowers(-s*back,1.307,.0,evergreen)
            self.flowers(s*back,d-1.227,.0,evergreen)
        else:
            depth=min(5.724,d-13.515)
            length=min(12.407,x*(.947 if layout==2 else 1.063))
            cx=s*(x-.5*length-1.387)
            y=depth*.5+1.336
            self.pool(cx,y,length,depth,.0,finish,[(cx,d-8.116)])
            seat=-s*(x-3.51)
            if layout==2:
                self.relax(seat,4.397,s*.431,.942,not evergreen)
                self.flowers(seat,1.239,.0,evergreen)
                self.towels(seat,7.287,pi)
            else:
                q=p.shift(seat,4.688,.0,s*pi*.5)
                brass_floor(q,6.227,4.744,ASH,True)
                screen(q,canopy,5.744,4.372,MINT,.511 if evergreen else .0)
                self.relax(seat,4.688,s*pi*.5,1.073)
                self.towels(seat,8.553,pi)
            if x>10.66:
                self.flowers(-s*back,d-1.12,.0,evergreen)
        # The rear two bays sit outside the 4.2 m central stair shaft.
        width=min(x-4.508,6.827)
        yy=d-4.16
        if layout in (0,3):
            bower(p.shift(s*back,yy),canopy,width,4.963,seed,layout==0)
            if code==3673:
                station=p.shift(-s*back,yy)
                brass_floor(station,7.3,5.704,CEDAR,True)
                counter(station,4.983,3)
            else:
                settee(p.shift(-s*back,yy+.047),seed)
                scope(p,-s*(x-1.423),yy+1.653,-s*pi*.427,False)
        elif layout==2:
            bower(p.shift(-s*back,yy),canopy,width,4.88,seed,seed%2==1)
            dining(p,s*back,yy,var=seed)
            self.flowers(s*back,d-1.116,.0,False,seed)
        else:
            self.relax(s*back,yy,-.057*seed,.882,code%2==0)
            # The fourth corner is a single reading bay at small plots,
            # a six-place outdoor dining table in the two larger estates.
            if x>10.486:
                dining(p,-s*back,yy,var=seed,people=6)
            else:
                settee(p.shift(-s*back,yy+.331),seed)
            self.flowers(-s*back,d-1.092,.0,False)
        p.checkpath('rear'+str(code),[(-2.993,d-8.611,0.),(2.993,d-8.611,0.)])
        self.photo('terrace',-s*(x-1.388),d-7.764,-90+s*55.41,12.983)
        self.photo('couch',0.,d-8.285,32.774 if s==1 else 147.226,20.421)

def terrace(shell,hot,build_pool,bed,shade):
    assert shell.roof and abs(shell.well)<.001 and not shell.flight_y,shell.code
    p=shell.floor(shell.levels)
    t=Terrace(p,shell.width*.5,shell.depth,shell.code,hot,build_pool,bed,shade)
    p.test(shell.label+'view',.0,shell.depth-8.116)
    if shell.code==3210:t.finance()
    elif shell.code==3240:t.garden_hotel()
    elif shell.code==4440:t.moon()
    elif shell.code in (1940,5440):t.spring()
    else:t.house()

