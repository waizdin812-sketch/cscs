"""North Bay airport. Landside and airside use separate circulation loops.
Keep the interpolated M1 entrance and the original runway centreline fixed.
"""
from interchange import *
from aeroplanes import jet,stairs,PEARL,ALUMINIUM,TYRE,SAPPHIRE
import causeways
from coach import parked
from functools import lru_cache

PAINT=(.828,.479,.047)
SLATE=(.11,.141,.153)
CONCRETE=(.373,.372,.344)
STEEL=(.192,.231,.239)
BROOM=(.325,.32,.287)
BLUEGREY=(.292,.382,.421)

@lru_cache(maxsize=1)
def cone():
    g=Mesh()
    box(g,8,COAL,0,0,.028,.376,.376,.056)
    tube(g,69,CIDER,(0,0,.046),(0,0,.617),.163,9,.032)
    for z,r in ((.25,.126),(.44,.083)):
        tube(g,69,MILK,(0,0,z),(0,0,z+.088),r,9,r-.021)
    return g

@lru_cache(maxsize=4)
def trainpart(j):
    g,b=Mesh(),Mesh()
    prime=j==0
    for x in (-.829,.833):
        for a in (-1,1):
            y=a*(.696 if prime else .604)
            r=.281 if prime else .217
            tube(g,8,TYRE,(x,y-.111,r),(x,y+.111,r),r,14)
            tube(b,68,BRUSH,(x,y-.124,r),(x,y+.124,r),r*.67,12)
            tube(b,69,CIDER,(x,y-.133,r),(x,y+.133,r),r*.247,8)
    cap(g,68,STEEL,0,0,.282 if prime else .22,2.373,1.282,.168)
    if prime:
        box(g,69,PEARL,.76,.0,.621,1.181,1.546,.687)
        box(g,69,CIDER,-.638,0,.6,.966,1.462,.596)
        cap(g,8,COAL,-.261,0,.694,.521,.613,.14)
        cap(g,8,COAL,-.497,0,.724,.103,.65,.671)
        for a in (-1,1):
            for x in (-.965,.489):
                cap(g,69,CIDER,x,a*.695,.761,.096,.079,1.227)
            box(b,67,MILK,1.357,a*.537,.741,.049,.267,.211)
            box(b,69,RED,-1.161,a*.514,.631,.087,.29,.122)
            for k in range(7):box(b,68,IRON,.744+k*.068,a*.779,.739,.021,.031,.202)
        box(g,70,GLASS,.467,0,1.39,.042,1.361,1.093)
        box(g,69,PEARL,-.205,0,1.963,1.786,1.61,.134)
        tube(b,69,AMBER,(-.608,0,2.02),(-.608,0,2.238),.116,9,.092)
        tube(b,68,COAL,(.037,0,.531),(.196,0,1.121),.047,8)
        tube(b,8,TYRE,(.18,0,1.07),(.194,0,1.122),.189,12)
    else:
        box(g,69,PAINT,0,0,.474,2.393,1.463,.178)
        for a in (-1,1):
            cap(g,69,PEARL,a*1.154,0,.547,.085,1.438,.896)
            for y in (-.672,.672):cap(b,68,STEEL,a*1.065,y,.481,.034,.03,1.009)
        for i in range(3):
            for k in (-1,1):
                if i==2 and k==1 and j==3:continue
                x=(i-1)*.683
                y=.32*k
                h=.32+.083*sin(k*2.+j+i)
                c=(COAL,RED,NAVAL,MIST,BLUE,TILE)[(j*3+i*2+k)%6]
                cap(b,69,c,x,y,.565,.616,.541,h)
                for f in (-1,1):box(b,68,BLACK,x+.174*f,y,.566+h*.5,.041,.569,h+.022)
                if j==1 or j==3 and i!=1:cap(b,69,TEAL if i==1 else CIDER,x,y,.57+h,.636,.569,.274)
        if j==2:
            box(g,55,BLUEGREY,0,0,1.488,2.394,1.469,.133)
            for a in (-1,1):
                box(b,59,FLAX,-.519,a*.712,1.024,1.273,.052,.91)
                for k in range(8):box(b,59,LIMESTONE,-1.129+k*.15,a*.747,1.021,.058,.061,.874)
        box(g,68,IRON,1.653,0,.297,1.018,.134,.093)
        box(g,69,PAINT,1.974,0,.31,.183,.162,.173)
    return g,b

def train(s,units=3):
    for j in range(units+1):
        u=s.sub(-3.228*j,0.,0.)
        g,b=trainpart(j if j<=3 else 1)
        u.put(g,10,True);u.put(b,1)
        footprint(u,0,0,2.745,1.657,0)
    spot(s,.192,-1.447,151.,6,.017,DAILY,TALK)
    spot(s,-.807,-1.329,-21.,5,.016,DAILY)
    s.scene.stats['luggage_carts']+=units

@lru_cache(maxsize=1)
def flood():
    g,b=Mesh(),Mesh()
    cap(g,0,STONE,0,0,0,.994,.994,.667)
    tube(g,68,STEEL,(0,0,.66),(0,0,15.43),.243,10,.115)
    for i in range(5):
        x=(i-2)*.657
        for z in (15.35,15.924):
            box(b,68,IRON,x,.094,z,.562,.494,.512)
            box(b,66,GLINT,x,-.172,z-.061,.486,.061,.396)
            box(b,69,BRUSH,x,-.201,z+.232,.553,.25,.057)
        cap(g,68,STEEL,x,0.,14.711,.066,.063,1.614)
    box(g,68,STEEL,0.,0.,14.819,3.447,.184,.17)
    for a in (-1,1):g.beam(68,BRUSH,(0,0,13.481),(a*1.238,0,14.709),.057,.064)
    cap(b,69,TEAL,.244,0,.682,.282,.375,.611)
    return g,b

def mast(s):
    g,b=flood();s.put(g,11);s.put(b,1)
    footprint(s,0,0,1.,1.,0)
    for a in (-1,1):
        for b in (-1,1):bollard(s.sub(a*.911,b*.87),AMBER)
    s.scene.stats['apron_lights']+=1

def control(s):
    g,b=Mesh(),Mesh()
    tube(g,0,CONCRETE,(0,0,0),(0,0,1.92),5.8,16,4.87)
    tube(g,51,TILE,(0,0,1.92),(0,0,24.817),4.87,16,3.187)
    for j in range(16):
        a=pi*j/8.
        u,v=cos(a),sin(a)
        if not j%2:
            g.beam(69,PEARL,(u*4.731,v*4.731,1.87),(u*3.191,v*3.191,24.48),.475,.463,(-v,u,0))
            for k in range(6):
                z=3.18+k*3.4
                r=4.841-(z-1.92)*.073
                x,y=u*r,v*r
                g.beam(69,NAVAL,(x,y,z),(x-.135*u,y-.135*v,z+1.866),1.195,.209,(-v,u,0))
                g.beam(68,BRUSH,(x+.108*u,y+.108*v,z+.56),(x+.108*u-.025*u,y+.108*v-.025*v,z+.728),1.248,.185,(-v,u,0))
        a2=pi*(j+1)/8.
        n,m=cos(a2),sin(a2)
        for r,h,q,k,c in [(3.2,23.133,6.416,26.592,BLUEGREY),(6.416,26.621,6.611,27.68,PANEL),
                           (5.23,27.712,6.533,31.034,GLASS),(6.837,31.196,6.072,31.704,GLINT)]:
            g.face(70 if h==27.712 else 69,c,[(u*r,v*r,h),(n*r,m*r,h),(n*q,m*q,k),(u*q,v*q,k)],normal=(u,v,0))
        g.beam(69,IRON,(u*5.23,v*5.23,27.68),(u*6.579,v*6.579,31.143),.164,.196,(-v,u,0))
        cap(b,68,STEEL,6.445*u,6.445*v,27.734,.069,.069,1.022)
        for z in (28.278,28.787):
            tube(b,68,ALUMINIUM,(6.445*u,6.445*v,z),(6.445*n,6.445*m,z),.046,6)
        g.beam(69,PANEL,(u*3.261,v*3.261,22.792),(u*6.284,v*6.284,26.593),.172,.263,(-v,u,0))
    for z,r,h,c in ((23.08,3.691,.311,BRUSH),(26.563,6.557,.308,IRON),(27.569,6.747,.231,NAVAL),
        (30.971,6.918,.263,SAPPHIRE),(31.701,6.178,.179,NAVAL),(31.879,3.232,1.217,BLUEGREY)):
        tube(g,69,c,(0,0,z),(0,0,z+h),r,16)
    tube(g,68,BRUSH,(0,0,33.),(0,0,37.),.564,10,.391)
    box(g,69,PEARL,0,0,37.331,6.083,.685,.684)
    box(g,68,NAVAL,0,-.345,37.311,5.885,.055,.321)
    for a in (-1,1):
        tube(b,68,BRUSH,(a*4.377,0.,31.781),(a*4.377,0.,35.479),.086,7,.041)
        cap(b,69,CORAL,a*4.377,0.,35.46,.124,.151,.266)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0,0,10.6,10.6,0,1,1)
    t=s.sub(0,-6.74)
    boxgate=Mesh()
    cap(boxgate,51,PANEL,0,-.056,0.,6.058,5.974,4.08)
    cap(boxgate,69,NAVAL,0,-3.106,.0,2.498,.122,3.047)
    for x in (-.632,.632):cap(boxgate,69,SLATE,x,-3.179,.855,1.112,.051,2.02)
    box(boxgate,68,NAVAL,0,-3.647,3.118,5.,1.673,.142)
    t.put(boxgate,10,True)
    named(t.sub(0,-3.164,3.558),'空中交通管制  ·  ATC',5.321,.653,'#223f58',material=68)
    footprint(t,0,0,6.,6.,0)
    spot(t,-1.882,-3.887,-65.,10,.021,ALL)
    p=s.scene
    p.stats['control_towers']+=1


def markings(t,k):
    g=Mesh()
    # The tow line is continuous through to the taxiway. Offset safety
    # marks lead drivers around the nose and behind the wing tips.
    patchtop(g,59,PAINT,0,9.155,.011,.202,51.261)
    for i in range(4):
        y=-12.133-i*1.32
        patchtop(g,59,PAINT,0,y,.014,3.337-i*.214,.163)
    for side in (-1,1):
        for a,b in [((.0,-23.661),(11.7,-23.661)),((11.7,-23.661),(20.593,-7.844)),
                    ((20.593,-7.844),(20.593,11.244)),((20.593,11.244),(14.11,22.411))]:
            x,y=a;u,v=b
            strip(g,59,CORAL,x*side,y,u*side,v,.234,.012)
            strip(g,59,MILK,(x+.316)*side,y,(u+.316)*side,v,.079,.013)
        for i in range(9):
            y=-20.742+i*.968
            strip(g,59,PAINT,side*19.175,y,side*23.241,y+1.766,.112,.012)
        for y in (-19.117,6.521,16.573):
            t.sub(side*(19.074 if y>0 else 6.211),y).put(cone(),1)
    patchtop(g,59,PAINT,0,-26.319,.014,6.03,2.95)
    # Stencilled numerals are made out of worn pavement paint.
    digits=((0,1,2,4,5,6),(2,5),(0,2,3,4,6),(0,2,3,5,6),(1,2,3,5))
    for x,value in ((-.998,0),(.998,k+1)):
        for i,(dx,dy,u,v) in enumerate([(0,1.058,1.39,.23),(-.6,.557,.207,.963),(.6,.557,.207,.963),
                    (.0,0.,1.394,.214),(-.6,-.561,.207,.933),(.6,-.561,.207,.933),(0.,-1.064,1.39,.208)]):
            if i in digits[value]:patchtop(g,59,COAL,x+dx,dy-26.319,.018,u,v)
    t.put(g,11)

def boarding(s,x,y,target,k):
    t=s.sub(x,y,.052)
    jet(t,(0,1,2,0)[k])
    stairs(t.sub(-2.763,-13.338,.003,-pi/2),k)
    markings(t,k)
    train(t.sub(9.891,-15.517,.004,pi/2),1+k%3)
    if k in (1,2):
        train(t.sub(13.661,10.157,.0,-pi*.492),2)
    p=t.scene
    # Painted passenger lane out from the glass door to the stair vehicle.
    bend=x-11.7
    line=[(target,36.176),(target,54.336),(bend,y-20.344),(bend,y-13.338),(x-7.81,y-13.338)]
    g=Mesh()
    for (x0,y0),(x1,y1) in zip(line,line[1:]):
        dx,dy=x1-x0,y1-y0
        a=atan2(dy,dx)
        shift=np.array([-sin(a),cos(a)])*1.262
        for j in (-1,1):
            u,v=shift*j
            strip(g,59,MILK,x0+u,y0+v,x1+u,y1+v,.172,.073)
        n=max(1,round(hypot(dx,dy)/7.13))
        for j in range(n):
            f=(.5+j)/n
            floorarrow(g,x0+f*dx,y0+f*dy,.074,a,PAINT,1.725)
    s.sub(0,0).put(g,1)
    walk(s,target-.421,38.417,target-.263,51.112,.059,mesh=(3,18,-2,4)[k])
    walk(s,target,55.315,bend,y-20.344,.058,mesh=(20,4,19,3)[k])
    for j in range(k%3+1):spot(t,-8.923-j*1.111,-13.17+.203*sin(j),8.,(18,20,-2,4,3)[k+j],.006,DAILY)
    spot(t,3.29,-20.459,106.,5 if k%2 else 6,.009,DAILY)
    walk(t,-14.615,-6.671,-8.199,-9.493,.004,mesh=6)
    if k<2:p.destination('北湾机坪 · %02d 机位'%(k+1),t,-12.18,-16.8,.06)

def lighting(s):
    for x in (-143.,-71.,-.9,71.,143.):
        mast(s.sub(x,53.731,.063,pi))
    # Keep a full wing span clear for A5's turn back to the stand.
    for x in (-168.,-61.,3.,69.,142.):
        mast(s.sub(x,77.921,.046,.41))
        mast(s.sub(x,115.304,.046,.29))
    for x in range(-573,600,50):
        for a in (-1,1):
            g=Mesh()
            tube(g,68,STEEL,(0,0,-.164),(0,0,.127),.084,7)
            tube(g,66,GLINT,(0,0,.12),(0,0,.271),.154,8,.11)
            s.sub(x,233.+a*22.601).put(g,11)
    # Mark real runway thresholds, aiming points and shoulders.
    for j in range(24):
        g=Mesh()
        for y in (-21.478,21.478):patchtop(g,59,MILK,0,y,.027,49.98,.254)
        if j in (0,23):
            for side in (-1,1):
                for f in range(6):patchtop(g,59,MILK,0,side*(3.142+f*3.026),.027,31.527,1.714)
        if j in (5,18):
            for side in (-1,1):patchtop(g,59,MILK,0,side*10.44,.026,36.,5.834)
        if j in (3,7,9,14,16,20):
            for side in (-1,1):
                for f in range(3):patchtop(g,59,MILK,0,side*(8.319+2.041*f),.027,11.137,.955)
        s.sub(-575+j*50.,233.).put(g,11)

def apron(p):
    import yards
    s=causeways.air(p)
    # Restore the portal, rail and terminal masks after the terrain bench.
    yards.jointed(s,0.,96.983,319.6,121.94,60,CONCRETE,.033,4.92)
    yards.lane(s.sub(0,47.19),300.,7.468,.047,arrows=True,paint=None,cutouts=[(x,2.6)for x in (-46.,-26.,26.,46.)])
    for x in (-46.,-26.,26.,46.):yards.crossing(s.sub(x,47.19),7.468,2.554,.068)
    for x in (-87.,-144.,89.,144.):
        yards.surface(s,x,14.33,49.44,43.36,z=.019)
    # Passenger doors, terminal apron and a two-way baggage access road.
    for x in range(-64,65,8):
        if abs(x)%20==4:continue
        bollard(s.sub(x,42.957,.045),PAINT)
        if abs(x)%16==0:grate(s.sub(x,43.612,.049))
    for x in (-53.,-21.,21.,53.):
        t=s.sub(x,39.34,.043,pi)
        seats(t,5,0,1)
        binbox(s.sub(x+2.887,39.312,.048))
    parked(s.sub(-91.126,41.172,.061,0.),1)
    parked(s.sub(69.324,39.817,.04,pi),0)
    for idx,(x,y,target)in enumerate([(-96.,93.,-46.),(-29.,87.,-26.),(35.,86.,26.),(102.,92.,46.)]):
        boarding(s,x,y,target,idx)
    control(s.sub(89.,23.,.033))
    lighting(s)
    # Parallel taxiway and three exits. Preserve the old centre transfer.
    for x in (-137.,0.,137.):
        yards.surface(s,x,183.77,23.94,53.24,8,ASPHALT,.018)
        g=Mesh()
        patchtop(g,59,PAINT,0,-.058,.01,.237,53.032)
        for v in (13.514,14.311,15.09,15.897):
            for i in range(13):
                if v>15 and i%2:continue
                patchtop(g,59,PAINT,i*1.749-10.57,v,.013,1.743,.233)
        s.sub(x,183.77,.018).put(g,11)
    for i in range(6):
        x=50.*i-125.
        g=Mesh()
        patchtop(g,59,PAINT,0,0,.013,49.997,.248)
        for a in (-1,1):
            for j in range(5):
                patchtop(g,59,MILK,(j-2)*10.,a*12.08,.013,4.035,.244)
        s.sub(x,141.537,.055).put(g,11)
    for x in (-96.,-29.,35.,102.):
        g=Mesh()
        patchtop(g,59,PAINT,0,0,.013,.204,24.)
        for sign in (-1,1):
            pts=[(sign*9.*(1.-cos(j*pi/16.)),3.+9.*sin(j*pi/16.)) for j in range(9)]
            for a,b in zip(pts,pts[1:]):strip(g,59,PAINT,*a,*b,.211,.012)
        s.sub(x,129.537,.055).put(g,11)
    p.stats['active_stands']=4

