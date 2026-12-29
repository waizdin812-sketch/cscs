"""Regional jet stands at North Bay. Model local forward is -Y.
The fuselage, nacelles and wing skins use engineering sections in metres.
All liveries are fictional. The same airframe serves each operator.
"""
from interchange import *

PEARL=(.798,.821,.786)
ALUMINIUM=(.451,.481,.475)
SAPPHIRE=(.026,.081,.127)
AZURE=(.019,.296,.384)
FLAME=(.726,.136,.038)
LARCH=(.024,.209,.134)
TYRE=(.021,.023,.024)
UNLIT=(.011,.025,.041)
CHROME=(.612,.655,.64)
TAILS=[(SAPPHIRE,AMBER,'海 岬   A I R'),(FLAME,PEARL,'岛 屿   L I N E'),(LARCH,AMBER,'山 川   J E T')]

def angle(i,n):return (i%n)*2.*pi/n
def shell(g,m,c,rows,n=20,closed=True,inside=False):
    # Each ring is (y,x,z,horizontal radius,vertical radius).
    ix=g.start(m)
    def ring(y,x,z,r,h):return [(x+r*cos(angle(i,n)),y,z+h*sin(angle(i,n)))for i in range(n)]
    points=[ring(*row)for row in rows]
    for a,b in zip(points,points[1:]):
        for i in range(n):
            j=(i+1)%n
            face=(a[i],b[i],b[j],a[j])
            g.face(m,c,face[::-1]if inside else face)
    g.curve(m,ix,.40)
    if closed:
        for i,d in ((0,-1),(-1,1)):g.face(m,c,points[i],normal=(0,d,0))

sections=[
    (-18.66,3.161,.055,.047),(-18.52,3.171,.448,.322),
    (-18.13,3.191,.857,.637),(-17.54,3.224,1.211,.947),
    (-16.871,3.273,1.519,1.194),(-16.176,3.442,1.698,1.553),
    (-15.449,3.568,1.794,1.841),(-14.451,3.601,1.893,1.956),
    (-12.8,3.6,1.918,1.99),(-6.1,3.60,1.925,2.),(3.,3.60,1.925,2.),
    (11.8,3.60,1.918,1.99),(13.41,3.762,1.791,1.792),
    (15.3,4.01,1.497,1.447),(16.88,4.202,1.138,1.083),
    (18.39,4.387,.678,.686),(19.84,4.47,.244,.226),(20.41,4.441,.106,.127)]
def skin(side,y,z,off=.007):
    # Interpolate vertically on the actual elliptic airframe. The backing
    # paint is offset by millimetres, not a box cutting across the hull.
    for a,b in zip(sections,sections[1:]):
        if y<=b[0]:
            f=(y-a[0])/(b[0]-a[0])
            _,zc,r,h=[p+f*(q-p)for p,q in zip(a,b)]
            return (side*(r*max(0.,1.-((z-zc)/h)**2)**.5+off),y,z)
    raise ValueError(y)

def brow(g,side):
    # A windscreen crosses both the crown and the side of the nose.
    # Sample each pane on the body rather than cutting a chord through it.
    profile=np.asarray(sections)
    def point(t,f):
        y=np.interp(t,[.0,.47,.79,1.],[ -17.721,-17.294,-16.385,-15.491])*(1.-f)
        y+=np.interp(t,[.0,.47,.79,1.],[-16.641,-16.192,-15.378,-14.926])*f
        z,r,h=[np.interp(y,profile[:,0],col)for col in profile[:,1:].T]
        a=np.interp(t,[.0,.47,.79,1.],[0.,.672,1.088,1.218])*(1.-f)
        a+=np.interp(t,[.0,.47,.79,1.],[0.,.502,.746,.933])*f
        return (side*(r+.023)*sin(a),y,z+(h+.023)*cos(a))
    for u,v in [(.018,.454),(.487,.764),(.801,.991)]:
        for a in np.linspace(0.,.75,4):
            for j in range(6):
                l=u+(v-u)*j/6.;r=u+(v-u)*(j+1)/6.
                g.face(69,(.022,.053,.066),[point(l,a),point(r,a),point(r,a+.25),point(l,a+.25)],normal=(side,-.421,1.))

def hatch(g,side,y,open_door):
    for j in range(14):
        a=2.74+j*.15
        v=2.89+j*.15
        for w,c,off in [(.566,IRON,.021),(.526,UNLIT if open_door else PEARL,.032)]:
            for f in (-1,1):
                k=w-.078 if j in (0,13)else w
                g.face(69,c,[skin(side,y,a,off),skin(side,y+f*k,a,off),
                     skin(side,y+f*k,v,off),skin(side,y,v,off)],normal=(side,0,0))
    if open_door:
        # Interior reveal with a lit vestibule above the stair landing.
        for xx in (-1,1):
            for j in range(9):
                p=2.772+j*.212
                tube(g,68,BRUSH,skin(side,y+xx*.512,p,.059),skin(side,y+xx*.512,p+.212,.059),.026,5)
        box(g,67,GLINT,-1.785,y,4.523,.028,.587,.045)
    else:
        porthole(g,side,y-.176,4.125,.211,.267,UNLIT,.051)
        box(g,68,SAPPHIRE,skin(side,y,3.639,.067)[0],y+.192,3.639,.041,.247,.054)

def porthole(b,side,y,z,w,h,c,off=.011):
    ring=[]
    for i in range(12):
        a=angle(i,12)
        def lobe(v):return np.sign(v)*abs(v)**.68
        ring.append(skin(side,y+.5*w*lobe(cos(a)),z+.5*h*lobe(sin(a)),off))
    b.face(69,c,ring,normal=(side,0,0))

def foil(g,rows,c=PEARL):
    # Interpolated camber at each station, folded skins and trailing edges.
    # Row = reference point, chord vector and full thickness.
    for side in (-1,1):
        profile=[(0,0),(.042,.36),(.21,.61),(.43,.56),(.79,.245),(1.,.024),
                 (1.,-.043),(.79,-.131),(.21,-.329),(.053,-.25)]
        last=None
        ix=g.start(69)
        for xyz,d,t in rows:
            u=np.array(xyz);axis=np.array(d)
            points=[(u+axis*s+t*np.array([0,0,h]))*[side,1,1]for s,h in profile]
            if last is not None:
                for i in range(len(profile)):
                    j=(i+1)%len(profile)
                    verts=[last[i],points[i],points[j],last[j]]
                    g.face(69,ALUMINIUM if i in (0,4,8,9)else c,verts if side==1 else verts[::-1])
            last=points
        g.curve(69,ix,.714)
        g.face(69,ALUMINIUM,last,normal=(side,0,0))

def fin(g,c,flash):
    shape=[(9.334,5.23),(12.821,6.01),(16.971,11.723),(19.274,11.647),(18.278,8.19),(18.53,4.617)]
    def chord(z):return .301-(z-4.62)*.028
    for side in (-1,1):
        def mark(curve,k):return [(side*(chord(z)+k),y,z)for y,z in curve]
        pts=mark(shape,0.)
        for i in range(1,len(shape)-1):g.face(69,c,[pts[0],pts[i],pts[i+1]],normal=(side,0,0))
        for stripe in [[(14.081,7.592),(16.829,9.125),(18.63,9.651),(15.159,8.957)],
                       [(14.886,7.646),(17.646,8.951),(18.466,9.053),(16.981,8.207)]]:
            g.face(69,flash,mark(stripe,.011),normal=(side,0,0))
        if side==-1:left=pts
    for a,b in zip(range(len(shape)),[1,2,3,4,5,0]):
        g.face(69,ALUMINIUM if a==1 else c,[left[a],pts[a],pts[b],left[b]])

@lru_cache(maxsize=1)
def hull():
    g,b=Mesh(),Mesh()
    shell(g,69,PEARL,[(y,0.,z,r,h)for y,z,r,h in sections],36)
    foil(g,[((1.13,-5.819,2.371),(0,9.238,0),.996),
            ((5.48,-3.622,2.64),(0,6.963,-.09),.613),
            ((10.4,-.479,3.046),(0,4.571,-.12),.386),
            ((16.72,3.339,3.636),(0,1.692,-.054),.154),
            ((17.39,3.868,3.942),(0,1.417,-.049),.116)])
    foil(g,[((.36,13.676,4.719),(0,4.921,0),.476),
            ((6.94,17.956,5.877),(0,1.405,0),.154)])
    for side in (-1,1):
        brow(b,side)
        for i in range(34):
            y=-11.37+.674*i
            if -1.98<y<-.152:continue
            porthole(b,side,y,4.045,.37,.51,ALUMINIUM)
            porthole(b,side,y,4.049,.292,.422,UNLIT if i%11!=5 else MILK,.023)
        for y in (-13.338,-1.031,12.171):hatch(b,side,y,y< -10 and side<0)
        # Flap seams, slats and four anti-shock fairings.
        for x,y,z,w in [(4.3,2.059,2.389,2.5),(7.827,2.766,2.636,2.346),(11.77,3.423,2.978,1.932),(14.712,4.175,3.256,1.361)]:
            shell(b,69,CHROME,[(y-j*w,side*x,z,r,r*.883) for j,r in ((.524,.06),(.1,.179),(-.28,.143),(-.5,.026))],8)
        b.beam(68,IRON,(side*5.481,2.2,2.69),(side*16.691,4.543,3.663),.022,.024)
        b.beam(68,ALUMINIUM,(side*5.49,-3.591,2.662),(side*16.721,3.358,3.677),.115,.102)
        box(b,66,CORAL if side<0 else JADE,side*17.38,3.886,4.019,.083,.183,.082)
    for y,z in [(-7.8,5.593),(8.248,5.598),(-.092,5.591)]:
        g.beam(69,PEARL,(0,y,z-.114),(0,y+.112,z+.272),.247,.061,(0,1,0))
    tube(b,69,CORAL,(0,3.721,5.571),(0,3.721,5.72),.088,8)
    return g,b

@lru_cache(maxsize=3)
def operator(k):
    c,flash,title=TAILS[k]
    g=Mesh()
    fin(g,c,flash)
    for side in (-1,1):
        for a,b in zip(sections[2:-2],sections[3:-1]):
            for j,(color,offset,h)in enumerate(((c,0.,.396),(flash,.442,.067))):
                def stripe(row,i):
                    y,z,r,d=row
                    return skin(side,y,z-d*(.528-i*h*.5-offset*.5),.023)
                g.face(69,color,[stripe(a,0),stripe(b,0),stripe(b,1),stripe(a,1)],normal=(side,0,0))
        for a,b in [(-.062,.062)]:
            xyz=[(17.279,3.908,3.878),(17.879,4.823,5.436),(17.99,5.595,5.736),(17.33,5.262,3.901)]
            for x in (a,b):
                g.face(69,c,[(side*(u+x),v,w)for u,v,w in xyz],normal=(side*x,0,0))
            for i in range(4):
                q=xyz[i];r=xyz[(i+1)%4]
                g.face(69,c,[(side*(u+x),v,w)for (u,v,w),x in ((q,a),(q,b),(r,b),(r,a))])
    return g


@lru_cache(maxsize=1)
def undercarriage():
    g,b=Mesh(),Mesh()
    for x,y,l,w in [(0.,-13.151,.362,.183),(-3.477,1.783,.598,.406),(3.477,1.783,.598,.406)]:
        tube(g,68,CHROME,(x,y,l),(x,y,2.19),.107,10,.157)
        tube(b,68,BRUSH,(x,y,l+.364),(x,y,1.63),.141,10,.18)
        tube(b,68,IRON,(x,y,l+.278),(x*.825,y-.85,1.922),.076,9)
        tube(b,68,ALUMINIUM,(x-w,y,l),(x+w,y,l),l*.214,9)
        for side in (-1,1):
            a=x+side*.117
            q=a+side*w
            tube(g,8,TYRE,(a,y,l),(q,y,l),l,16)
            tube(b,68,IRON,(q,y,l),(q+side*.022,y,l),l*.673,14)
            tube(b,68,CHROME,(q+side*.016,y,l),(q+side*.039,y,l),l*.478,13)
            tube(b,68,BRUSH,(q+side*.039,y,l),(q+side*.066,y,l),l*.246,11)
            for i in range(7):
                u,v=y+l*.35*cos(angle(i,7)),l+l*.35*sin(angle(i,7))
                tube(b,68,IRON,(q,u,v),(q+side*.043,u,v),.023,5)
        for a in [-1,1]:box(b,69,AMBER,x,y+a*l,.069,w*2+.14,.171,.137)
    for side in (-1,1):
        for y in (-2.85,-3.4):
            b.beam(68,ALUMINIUM,(side*5.76,y,1.61),(side*5.86,y+.68,2.85),.346,.143,(1,0,0))
    return g,b

@lru_cache(maxsize=3)
def engine(k):
    c=TAILS[k][0]
    g,b=Mesh(),Mesh()
    def outer(g,m,c,shape,inward=False):
        shell(g,m,c,[(y,0,1.572,r,r*.936)for y,r in shape],24,False,inward)
    outer(g,69,c,[(-5.446,1.205),(-4.781,1.264),(-3.381,1.106),(-2.372,.832)])
    outer(g,68,CHROME,[(-5.446,1.205),(-5.623,1.121),(-5.635,1.051),(-5.541,.987)],True)
    outer(g,68,IRON,[(-5.541,.987),(-4.973,.948)],True)
    outer(g,68,ALUMINIUM,[(-2.372,.832),(-2.131,.81),(-1.391,.565),(-1.239,.51)])
    outer(g,68,COAL,[(-1.239,.51),(-1.352,.449),(-1.885,.396)],True)
    tube(g,68,UNLIT,(0,-5.0,1.572),(0,-2.14,1.572),1.005,24,.81)
    tube(g,68,IRON,(0,-2.258,1.572),(0,-.977,1.572),.492,18,.16)
    tube(b,68,BRUSH,(0,-5.469,1.572),(0,-4.965,1.572),.061,16,.289)
    for i in range(25):
        a=angle(i,25)
        def polar(r,t,y):return r*cos(a+t),y,1.572+.933*r*sin(a+t)
        b.face(68,ALUMINIUM,[polar(.25,0,-5.079),polar(.943,.365,-5.174),polar(.943,.555,-5.085),polar(.24,.191,-5.008)],normal=(0,-1,0))
    # Pylon continues into the wing spars, with a service band round the casing.
    g.beam(69,CHROME,(0,-4.221,2.463),(0,-1.085,2.588),.317,.625,(1,0,0))
    for y,r in ((-4.817,1.281),(-3.438,1.127)):
        outer(b,68,BRUSH,[(y,r),(y+.032,r)])
    return g,b

def jet(s,k):
    g,b=hull()
    s.put(g,10,True);s.put(b,11)
    g,b=undercarriage()
    s.put(g,10,True);s.put(b,1)
    s.put(operator(k),11)
    for sign in (-1,1):
        t=s.sub(5.76*sign,0)
        g,b=engine(k)
        t.put(g,10,True);t.put(b,1)
        # Fuselage lettering shares the departure-board texture.
        brand=Mesh()
        s.scene.atlas.label(brand,TAILS[k][2],(sign*1.713,-8.479,4.733),5.26,.612,
                            '#dce1db','#234457',normal=(sign,0.,0.),style='plain')
        # Project the atlas strip on to the sloping crown of the fuselage.
        for i,q in enumerate(brand.parts[63][0]):
            x,y,z=skin(sign,q[2],q[1],.055)
            brand.parts[63][0][i]=(x,z,y,sign*.821,.57,0.,*q[6:])
        s.put(brand,1)
    footprint(s,0,0,4.,37.1,0)
    for x in (-5.76,5.76):footprint(s,x,-3.51,2.8,5.,0)
    s.scene.stats['regional_jets']+=1

@lru_cache(maxsize=1)
def stairtruck():
    g,b=Mesh(),Mesh()
    # Top of the landing at 2.79m. Local +Y climbs towards the hatch.
    cap(g,68,BRUSH,0,0,2.66,1.851,1.623,.126)
    cap(g,69,PEARL,0,-1.703,.344,2.005,3.917,.528)
    for i in range(15):
        y=-5.154+i*.301
        h=(i+1)*.174
        cap(g,68,BRUSH,0,y,h-.173,1.716,.303,.173)
        box(b,69,AMBER,0,y-.128,h+.004,1.715,.041,.008)
        for j in (-1,1):box(b,68,IRON,j*.371,y+.013,h+.005,.64,.122,.008)
    for side in (-1,1):
        x=.851*side
        g.beam(69,PEARL,(x,-5.24,.216),(x,-.787,2.789),.108,.383,(1,0,0))
        g.beam(68,CHROME,(x,-5.24,1.151),(x,-.787,3.793),.067,.067,(1,0,0))
        g.beam(69,PEARL,(x,-5.24,.665),(x,-.787,3.317),.082,.396,(1,0,0))
        for y in (-5.241,-3.764,-2.263,-.787,.574):
            z=2.792+min(y+.787,0.)*.59
            cap(b,68,BRUSH,x,y,z,.038,.038,1.04)
        box(g,69,PEARL,x,-.044,3.272,.103,1.532,.758)
        box(g,68,CHROME,x,-.045,3.814,.073,1.493,.071)
        g.beam(68,BRUSH,(x,-.143,2.673),(x,-.582,.62),.143,.143,(1,0,0))
        g.beam(68,BRUSH,(x,-.143,2.673),(x,-2.31,.67),.071,.071,(1,0,0))
        for y in (-.273,-3.086):
            tube(g,8,TYRE,(side*.91,y,.319),(side*1.134,y,.319),.319,12)
            tube(b,68,ALUMINIUM,(side*1.12,y,.319),(side*1.165,y,.319),.168,12)
    return g,b

def stairs(s,stand=0):
    g,b=stairtruck()
    s.put(g,10,True);s.put(b,1)
    footprint(s,0.,-2.187,2.27,6.083,0)
    spot(s,1.62,-4.917,-143,6 if stand%2 else 5,.008,DAILY,TALK)
    spot(s,0,-1.843,90,(4,18,3,20)[stand],2.092,DAILY)
    spot(s,.037,-4.233,90,(3,4,19,-2)[stand],.698,DAILY)

