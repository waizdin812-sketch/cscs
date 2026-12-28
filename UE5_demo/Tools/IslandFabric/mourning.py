"""Mortised portal, memorial alcove, abandoned earth chapel, buried tread.

Roof pitches and surviving bays share common eave and purlin datums. The
chapel and the smaller niches reuse the existing wall's collision strip.
"""
from math import pi,sin,cos,hypot
import random
import numpy as np
from burial import BARK,LEAF,UP,smooth,unit
from craft import loft,lathe

rock=(.319,.337,.297)
pale=(.379,.379,.337)
lime=(.449,.416,.351)
slate=(.154,.166,.154)
timber=(.177,.102,.062)
dark=(.087,.061,.044)
moss=(.114,.153,.068)
clinker=(.284,.264,.226)
def tone(c,a):return np.array(c)*a
def relief(x,y):
    # Short side slopes, never an obstacle on the central walking spine.
    # The foundations, loose humus and the vegetation all use this surface.
    if abs(x)<1.328:return 0.
    shoulder=smooth((abs(x)-1.328)/6.374)
    fall=smooth((16.2-abs(x))/5.851)*smooth((16.14-abs(y))/6.469)
    west=1. if x<0 else .819
    h=.219+.631*smooth((y+10.5)/18.6)+.249*cos(.39*y+.277*x)
    h+=.156*sin(x*.74+y*.32)+.069*cos(1.351*x-.37*y)
    h+=.436*smooth((y+4)/6.) if x<0 else .464*smooth((y+6.8)/7.)
    return shoulder*fall*west*max(.131,h)

class Frame:
    def __init__(self,xyz,a=0):
        self.origin=np.asarray(xyz)
        self.X=np.array([cos(a),sin(a),0])
        self.Y=np.array([-sin(a),cos(a),0])
        self.axes=np.stack((self.X,self.Y,UP))
    def __call__(self,x,y,z):return self.origin+self.X*x+self.Y*y+UP*z
    def block(self,g,m,c,p,s,omit=()):
        g.box(m,c,self(*p),s,self.axes,omit)
    def pier(self,g,c,x,y,profile):
        rings=[]
        for h,w,d in profile:
            q=min(w,d)*.194
            rings.append([self(x+a,y+b,h) for a,b in [(-w+q,-d),(w-q,-d),(w,-d+q),(w,d-q),
                        (w-q,d),(-w+q,d),(-w,d-q),(-w,-d+q)]])
        loft(g,35,c,rings)

def tiled(f,A,x0,y0,w,d,ridge,pitch,age,scale=1.,damaged=False):
    """End rise, bellcast, round covers, ridge spine and exposed roof bed.
    Upper courses overlap the lower ones. Lost tiles also reveal missing
    boards, with surviving purlins underneath the hole.
    """
    rng=random.Random(int((x0+9.4)*730+d*38+ridge*97))
    r=rng.uniform
    def point(x,t,dz=0):
        up=(abs(x)/w)**5
        h=ridge-pitch*(1.-max(0.,1.-abs(t))**1.438)+dz
        h+=scale*(.137+.196*abs(t))*up
        return A(x0+x,y0+t*d,h)
    def broken(x,t):
        return damaged and (.39+w*.231<x<w*.82 and t<-.08 and t>-.842+.128*sin(x*8) or x>w*.734 and t<-.728)
    for face in (-1,1):
        steps=np.linspace(0,1,max(4,int(d/.324)+1))
        count=int(round(2*w/(.18*scale)))
        width=w*2/count
        # A shadow gap remains between the separate eave pan and the rafter.
        for k in range(count):
            x=-w+width*k
            x2=x+width
            if k%3==1:
                for start,stop in zip(steps,steps[1:]):
                    if damaged and .49*w<x<.64*w and start>.61:continue
                    f.beam(4,tone(timber,.84),point(x,start*face,-.097*scale),point(x,stop*face,-.097*scale),
                        .094*scale,.154*scale,A.X)
            for j,(a,b) in enumerate(zip(steps,steps[1:])):
                if broken(x,face*(a+b)/2) or (age and b==1 and r(0,1)<age*.182):continue
                a=face*a
                b=face*b
                col=tone(slate,r(.741,1.164))
                if age and (abs(b)>.58 and (k+j)%13<3 or k==1):
                    col=np.array(moss)*r(.71,1.25)
                e=[point(x,a),point(x2,a),point(x2,b,-.012),point(x,b,-.012)]
                f.face(35,col,e,normal=UP)
                if abs(b)==1:
                    f.face(35,tone(col,.64),[e[2],e[3],e[3]-UP*.073*scale,e[2]-UP*.073*scale],normal=A.Y*face)
                # Separate trough and round cap. The underside remains dark
                # and is not bridged across the damaged bay.
                last=None
                for u,v in [(-.042,-.002),(-.033,.039),(.0,.057),(.032,.041),(.044,.0)]:
                    q=point(x+u*scale,a,v*scale)
                    t=point(x+u*scale,b+face*.031,(v+.007)*scale)
                    if last is not None:f.face(35,tone(col,1.02),[last[0],q,t,last[1]],normal=UP)
                    last=q,t
        for k in range(6):
            a=-w+k*w/3
            b=a+w/3
            if broken((a+b)/2,face*.79):continue
            f.beam(4,timber,point(a,face*.792,-.164*scale),point(b,face*.792,-.164*scale),.133*scale,.17*scale,A.Y)
    for a,b in zip(np.linspace(-w,w,17),np.linspace(-w,w,17)[1:]):
        if damaged and a>w*.45 and a<w*.68:continue
        f.beam(35,tone(slate,.827),point(a,0,.062*scale),point(b,0,.062*scale),.168*scale,.162*scale,A.Y)
    for side in (-1,1):
        last=point(side*w*.93,0,.09*scale)
        for i in range(1,4):
            end=point(side*w*(.929+.024*i),0,scale*(.095+.029*i*i))
            f.beam(35,rock,last,end,.136*scale,(.162-.031*i)*scale,A.Y)
            last=end

def bracket(f,A,x,y,z,a,c,scale=1.):
    # Corbelled knee from a post to a lintel. Relief follows the load path.
    pts=[(0,-.657),(.177,-.641),(.183,-.496),(.253,-.394),(.406,-.351),(.513,-.171),(.658,-.145),(.676,0),(0,0)]
    sides=[]
    for v in (-.135,.135):
        surf=[A(x+a*u*scale,y+v*scale,z+h*scale) for u,h in pts]
        sides.append(surf)
        for k in range(1,len(pts)-1):
            f.face(35,c,[surf[-1],surf[k-1],surf[k]],normal=A.Y*v)
    for j in range(len(pts)):
        f.face(35,tone(c,.81),[sides[0][j-1],sides[1][j-1],sides[1][j],sides[0][j]])

def portal(g,f,ground):
    A=Frame((0,-9,0))
    # Clear opening 3.36 m. Piers taper between wide splayed feet and
    # sockets bearing the first tie. Loss of a rear buttress exposes its bed.
    for sign in (-1,1):
        x=2*sign
        A.pier(g,rock,x,0,[(-.44,.527,.493),(.177,.551,.507),(.257,.466,.452),
                 (.317,.453,.442),(.421,.357,.358),(1.459,.293,.294),(3.451,.245,.254),
                 (3.5,.307,.31),(3.614,.327,.333),(3.689,.225,.224),(4.173,.219,.227)])
        bracket(f,A,sign*1.824,0,2.758,-sign,pale,.927)
        for s in (-1,1):
            if sign==-1 and s==1:continue
            # Leaning prop to the pier. A broad toe on the cut rain side.
            loft(g,35,rock,[[A(x+u*.146,s*(b+v*d),z)
                     for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))[::s]]
                for z,b,d in [(-.176,.572,.385),(.341,.569,.376),(.682,.482,.246),
                              (.768,.448,.203),(1.28,.303,.101)]])
        for v in (-.306,.306):
            A.block(f,35,rock,(x,v,3.146),(.487,.091,.573))
        A.block(g,35,pale,(sign*1.739,0,3.679),(1.574,.526,.218))
        A.block(f,35,rock,(sign*1.918,0,3.995),(.807,.373,.446))
        A.block(f,35,rock,(sign*1.197,0,4.113),(.196,.368,.914))
        tiled(f,A,sign*1.908,0,.813,.561,4.389,.302,.46,.616)
    A.block(g,35,pale,(0,0,3.005),(4.678,.415,.509))
    A.block(f,35,rock,(0,0,3.596),(3.956,.494,.174))
    A.block(f,35,rock,(0,0,4.004),(2.355,.289,.656))
    A.block(f,35,pale,(0,0,4.409),(3.051,.507,.174))
    for x in (-.999,-.355,.355,.999):
        A.block(f,35,rock,(x,0,4.695),(.222,.27,.508))
        A.block(f,35,pale,(x,0,4.899),(.329,.529,.134))
    tiled(f,A,0,0,1.67,.672,5.168,.348,.486,.726)
    from ashlar import tablet
    tablet(f,A)
    # Three worn granite paving slabs meet the current grading on each side.
    for j in (-1,0,1):
        w=1.519-abs(j)*.162
        y=j*.493
        rng=random.Random(16+j)
        stops=[-w,-.418+.061*j,.427+.084*j,w]
        for a,b in zip(stops,stops[1:]):
            rings=[]
            for z in (-.096,.081+rng.uniform(-.016,.019)):
                ring=[]
                for x,v in ((a,-.233),(b-.027,-.233),(b-.023,.241),(a,.219)):
                    p=A(x,y+v,0)
                    ring.append(p+UP*(ground(*p[:2])+z))
                rings.append(ring)
            loft(g,35,tone(pale,rng.uniform(.713,1.093)),rings)

def chamber(g,f,A,w,full=True):
    rng=random.Random(int(562+w))
    r=rng.uniform
    # The surviving west-wall bay has a raised pedestal and three shrines.
    # Stone corners support timber posts, purlins and the exposed roof truss.
    h=2.861 if full else 1.221
    z0=.539 if full else .234
    step=.197 if full else .143
    n=3 if full else 1
    depth=.577 if full else .462
    span=w*2/n
    A.block(g,35,rock,(0,0,-.228),(2*w,1.051,1.037 if full else .731))
    for j in range(n):
        x=-w+(j+.5)*span
        A.block(g,35,tone(pale,r(.85,1.17)),(x,0,z0-.143),(span-.012,1.273,.271))
        for k in range(int((h-z0)/step)+1):
            z=z0+.5*step+k*step
            length=span/3.
            for l in range(4):
                a=max(-span*.5,-span*.5+length*(l-.5*(k%2)))
                b=min(span*.5,-span*.5+length*(l+1-.5*(k%2)))
                if b-a<.047:continue
                if full and j==2 and k>6 and l>1:continue
                A.block(g,35 if k<2 else 1,tone(clinker,r(.641,1.187)),(x+(a+b)*.5,depth-.14,z),
                        (b-a-.009,.254,step-.005),omit=(1,-1,3,-3))
        if full:
            for sign in (-1,1):
                # A split solid lower panel and a mortised grille above.
                u=x+sign*(span/2-.333)
                tilt=sign*.036 if j!=2 else -.187
                if j==2 and sign==1:continue
                def side(a,z):return A(u+a+tilt*(z-z0),-.379,z)
                for t in (-.208,.208):f.beam(4,timber,side(t,z0),side(t,h-.041),.074,.073,A.Y)
                for z in (z0+.086,z0+.897,h-.164,h-.049):
                    f.beam(4,timber,side(-.225,z),side(.225,z),.079,.092,A.Y)
                for k in range(3):
                    dx=(k-1)*.111
                    f.beam(4,tone(timber,r(.674,1.27)),side(dx,z0+.127),side(dx,z0+.881),.041,.109,A.Y)
                for i in range(5):
                    dx=(i-2)*.068
                    f.beam(4,dark,side(dx,z0+.924),side(dx,h-.205),.029,.027,A.Y)
                for i in range(5):
                    z=z0+1.077+i*.208
                    f.beam(4,dark,side(-.195,z),side(.195,z),.026,.031,A.Y)
            # The back niche darkens behind a hanging tablet. The last
            # shutter is missing where the roof and rear wall failed.
            if j!=2:
                A.block(f,4,dark,(x,.127,1.579),(.501,.136,1.298))
                A.block(f,4,timber,(x,.127,.906),(.649,.265,.152))
                for x1 in (-.236,.236):A.block(f,4,timber,(x+x1,.045,1.579),(.044,.045,1.342))
                A.block(f,4,timber,(x,.128,2.286),(.613,.272,.127))
        bowl=A(x,-.214,z0-.002)
        lathe(f,35,dark,bowl,[(0,.082),(.061,.09),(.073,.139),(.184,.144),(.204,.113),(.131,.108)],15)
    for j in range(n+1):
        x=j*span-w
        if full:
            lathe(g,35,rock,A(x,-.402,z0-.12),[(0,.207),(.214,.204),(.336,.124)],10)
            begin=g.start(4)
            lathe(g,4,tone(timber,r(.75,1.26)),A(x,-.402,z0+.178),[(0,.129),(h-z0-.132,.108)],12)
            g.curve(4,begin,.698)
            for sign in (-1,1):
                if 0<=j+sign*.5<=n:bracket(f,A,x,-.391,h,sign,timber,.589)
        else:
            A.pier(g,pale,x,-.33,[(.14,.113,.114),(.32,.125,.124),(.382,.092,.095),
                               (1.107,.087,.088),(1.188,.142,.133),(1.31,.142,.144)])
        if j in (0,n):
            for k in range(int((h-z0)/step)+1):
                z=z0+.5*step+k*step
                if full and j and k>8:continue
                A.block(g,35 if not full else 1,tone(rock,r(.751,1.169)),(x,.05,z),(.212,.837,step-.006))
    for y in [-.36,.381]:A.block(g,4 if full else 35,timber if full else pale,(0,y,h+.052),(2*w+.451,.249,.164))
    pitch=1.161 if full else .506
    ridge=h+pitch+.21
    if full:
        for c in range(n+1):
            x=c*span-w
            A.block(g,4,timber,(x,0,h+.166),(.145,1.91,.163))
            A.block(f,4,dark,(x,0,h+.674),(.173,.126,1.145))
            for s in (-1,1):
                f.beam(4,timber,A(x,s*.721,h+.195),A(x,.0,ridge-.143),.126,.139,A.X)
        A.block(g,4,dark,(-.479,0,ridge-.128),(2*w-.598,.166,.22))
        # Fallen right purlin and two rafters still hung from the last post.
        f.beam(BARK,timber,A(w-.026,.181,h+.336),A(w-1.438,-.911,z0+.026),.143,.164,A.X)
        f.beam(4,timber,A(w-.342,-.374,2.836),A(w+.231,-.73,.337),.128,.104,A.Y)
    tiled(f,A,0,0,w+.287,1.226 if full else .81,ridge,pitch,.941 if full else .715,1. if full else .682,full)
    if full:
        from ashlar import vines
        vines(f,A,w,ridge)
    for sign in (-1,1):
        x=sign*(w+.064)
        if full and sign==1:continue
        normal=sign*A.X
        for i in (-1,1):
            f.face(35,rock,[A(x,0,h+.107),A(x,i*depth,h+.104),A(x,0,ridge-.046)],normal=normal)
    for k in range(3 if full else 2):
        y=-.646-k*.235
        x=-span if full else 0
        A.block(g if k==0 else f,35,tone(pale,r(.695,.881)),(x,y,z0-.162-k*.141),
                (span*.607+.122*k,.277,.282))
    # Broken pan tiles and short sections of dressed sill, clustered under
    # the absent roof, not uniformly strewn around every memorial.
    for i in range(30 if full else 8):
        x=(w-.458 if full else w*.397)+r(-.715,.636)
        y=-.618-r(.061,.941)
        a=r(-2.86,2.41)
        p=A(x,y,.038+.097*smooth((y+1.18)*1.06))
        ax=A.X*cos(a)+A.Y*sin(a)
        ay=-A.X*sin(a)+A.Y*cos(a)
        dx,dy=r(.061,.228),r(.044,.139)
        base=[p+ax*u*dx+ay*v*dy for u,v in [(-1,-1),(.737,-1),(1,.326),(-.4,.939),(-1,.367)]]
        loft(f,35,tone(slate if i%3 else rock,r(.663,1.246)),[[q-UP*.068 for q in base],
                            [p+(q-p)*.839+UP*r(.008,.103) for q in base]])

def compound(g,f,ground):
    # Inner face of the original western boundary wall. Its structural
    # thickness now supports a votive hall facing the centre of the plot.
    chamber(g,f,Frame((-12.045,1.716,ground(-12,1.716)),pi*.5),3.231)
    for s,x in enumerate((4.356,5.966)):
        chamber(g,f,Frame((x,-9.,ground(x,-9.)),pi),.634 if s else .703,False)

def deadfall(f,ground):
    rng=random.Random(78731)
    r=rng.uniform
    # Snapped branches, lower than knee level. Leave the main tread open.
    for a,b,c,d in [(-7.82,-8.26,-4.6,-7.1),(5.24,3.813,2.081,3.329),(-.962,5.84,-2.229,5.916),
                    (-9.51,10.867,-6.151,11.212),(10.68,-2.885,11.167,.56),(-.947,-10.6,-3.141,-11.66)]:
        def sample(t,n):
            x=a+(c-a)*t+n*(d-b)
            y=b+(d-b)*t-n*(c-a)
            return np.array([x,y,ground(x,y)+.103+.057*sin(t*pi)])
        last=sample(0.,0)
        for i in range(1,9):
            end=sample(i*.125,r(-.031,.031))
            width=.11-i*.011
            f.beam(BARK,tone(timber,.642),last,end,width,width,UP)
            if i>1:
                tip=sample(i*.125+r(.04,.206),r(.072,.282)*(-1)**i)
                branch=last*.4+tip*.6+UP*r(-.117,.214)
                f.beam(BARK,timber,last,branch,width*.651,width*.588,UP)
                f.beam(BARK,dark,branch,tip,width*.282,width*.316,UP)
            last=end
