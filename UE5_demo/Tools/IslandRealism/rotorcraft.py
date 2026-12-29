"""Unarmed island search-and-rescue utility helicopters, static on the pads."""
from interchange import *
from wirework import OLIVE,MOSS,ZINC_GRAY
from functools import lru_cache

CANOPY=(.055,.112,.132)
TINT=(.11,.194,.226)
TYRE=(.023,.026,.026)
KHAKI=(.244,.234,.163)
SHADOW=(.056,.066,.039)
LIME=(.76,.853,.184)
FOIL=(.289,.303,.281)

def loft(g,stations,mat,c,glazed=False):
    # Circular lower hull with slab-sided cabin between hip and shoulder.
    sections=[(0,1),(.535,.951),(.882,.707),(.986,.363),(1,-.236),(.873,-.719),
              (.579,-.913),(0,-1),(-.579,-.913),(-.873,-.719),(-1,-.236),(-.986,.363),(-.882,.707),(-.535,.951)]
    rings=[np.array([(x+w*u,y,z+h*v) for u,v in sections])for x,y,z,w,h in stations]
    start=g.start(mat)
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(len(a)):
            glass=glazed and i in (1,2,3) and j in (0,1,2,3,11,12,13,10)
            colour=CANOPY if i<3 else TINT
            used,shade=(69,colour) if glass else (mat,c)
            k=(j+1)%len(a)
            g.face(used,shade,[a[j],a[k],b[k],b[j]])
    g.curve(mat,start,.36)
    for a,normal in ((rings[0],(0,-1,0)),(rings[-1],(0,1,0))):
        g.face(mat,c,a,normal=normal)
    return rings

@lru_cache(maxsize=3)
def fuselage(paint):
    hull,metal,trim=Mesh(),Mesh(),Mesh()
    c=(OLIVE,KHAKI,MOSS)[paint]
    nose=[(0.,-5.773,1.473,.289,.182),(0.,-5.398,1.541,.842,.52),
        (0.,-4.831,1.813,1.069,.91),(0.,-4.106,1.919,1.204,1.101),
        (0.,-3.348,2.006,1.217,1.119),(0.,-.084,2.011,1.258,1.227),
        (0.,1.162,2.024,1.135,1.069),(0.,2.207,2.141,.783,.789),
        (0.,3.394,2.296,.511,.576),(0.,6.16,2.574,.333,.353),
        (0.,8.194,2.828,.246,.282),(0.,8.857,3.072,.143,.224)]
    rings=loft(hull,nose,68,c,True)
    for a,b in zip(rings[1:4],rings[2:5]):
        for j in (0,2,4,10,12):
            tube(metal,69,SHADOW,a[j],b[j],.051,6)
    for i in (1,3,4):
        for j in (0,1,2,3,10,11,12,13):
            tube(metal,69,c,rings[i][j],rings[i][(j+1)%14],.049,6)
    box(hull,69,SHADOW,0.,-1.146,3.044,1.551,3.413,.378)
    # Transmission, engine intakes, exhaust collars and the cabin doors.
    for side in (-1,1):
        x=side*.697
        loft(metal,[(x,-2.411,3.274,.315,.279),(x,-1.957,3.332,.481,.451),
             (x,.391,3.31,.46,.443),(x,1.166,3.312,.34,.299)],68,c)
        tube(metal,69,TYRE,(x,-2.473,3.273),(x,-2.398,3.273),.273,14)
        for i in range(6):
            box(trim,68,FOIL,x,-2.48,3.079+i*.078,.331+.13*sin(i*pi/5),.031,.029)
        tube(metal,68,FOIL,(x,1.164,3.312),(x*1.366,1.759,3.461),.248,14,.235)
        tube(metal,68,TYRE,(x*1.32,1.732,3.452),(x*1.396,1.801,3.475),.191,14)
        box(hull,69,c,1.243*side,-1.787,1.912,.105,2.889,1.614)
        box(metal,68,SHADOW,1.312*side,-1.831,2.119,.047,2.51,.906)
        for y in (-2.426,-1.246):
            box(metal,69,TINT,1.339*side,y,2.119,.029,1.092,.795)
        for z in (1.089,2.729):
            box(metal,68,SHADOW,1.291*side,-1.354,z,.082,3.702,.052)
        box(trim,68,FOIL,1.33*side,-2.863,1.49,.061,.211,.042)
        for y in np.linspace(-2.993,-.539,11):
            tube(trim,68,BRUSH,(1.281*side,y,1.176),(1.307*side,y,1.176),.015,6)
        box(hull,68,SHADOW,1.216*side,.346,2.104,.091,.78,.839)
        box(metal,69,CANOPY,1.272*side,.346,2.104,.039,.674,.737)
        box(metal,69,MILK,1.286*side,.349,1.561,.021,.713,.119)
        for y in (-2.798,-.98):
            tube(metal,68,IRON,(side*1.082,y,1.118),(side*1.656,y,.778),.043,7)
        tube(metal,68,IRON,(side*1.653,-2.813,.767),(side*1.653,-.956,.767),.044,8)
        # Sprung undercarriage with a dark tyre and a recessed metal hub.
        x=side*1.482;y=-2.834
        tube(hull,68,c,(side*.962,y,1.39),(x,y,.438),.139,9,.082)
        tube(metal,68,FOIL,(side*1.13,y-.487,1.391),(x,y,.41),.047,7)
        tube(hull,69,TYRE,(x-side*.103,y,.357),(x+side*.118,y,.357),.357,18)
        tube(metal,68,FOIL,(x+side*.108,y,.357),(x+side*.137,y,.357),.187,16)
        tube(metal,68,SHADOW,(x+side*.132,y,.357),(x+side*.159,y,.357),.077,10)
        for i in range(7):
            a=i*pi*2./7
            tube(trim,68,TYRE,(x+side*.13,y+.12*cos(a),.357+.12*sin(a)),
                 (x+side*.145,y+.12*cos(a),.357+.12*sin(a)),.023,6)
        # Stabiliser with the navigation lamps on opposite wingtips.
        metal.beam(68,c,(side*.164,6.994,2.883),(side*2.128,7.314,2.732),.874,.11)
        box(trim,66,CORAL if side<0 else (.152,.664,.312),side*2.12,7.316,2.77,.098,.263,.061)
        for y in (4.337,5.136,5.901):
            tube(metal,68,SHADOW,(side*(.555-.076*(y-3.68)),y,2.442),
                (side*(.554-.076*(y-3.68)),y,2.548),.024,6)
    tube(hull,68,IRON,(0.,6.571,2.446),(0.,7.019,.269),.072,8)
    tube(hull,68,IRON,(0.,5.383,2.216),(0.,7.019,.269),.052,8)
    tube(hull,69,TYRE,(-.082,7.049,.258),(.081,7.049,.258),.258,16)
    tube(metal,68,FOIL,(-.091,7.049,.258),(.091,7.049,.258),.129,12)
    tube(metal,69,c,(0.,-4.891,1.083),(0.,-5.249,.732),.213,10)
    tube(metal,67,LAMP,(0.,-5.262,.739),(0.,-5.311,.73),.13,10)
    for i,x in enumerate((-.586,.586)):
        tube(metal,68,IRON,(x,-5.07,1.237),(x,-6.23,1.004),.026,6)
        tube(metal,68,IRON,(x,2.398,2.756),(x,2.793,3.842),.021,6,.012)
    metal.beam(68,c,(0.,8.193,2.747),(0.,9.204,5.373),.785,.167,(0,1.,0.))
    metal.beam(68,c,(0.,8.218,2.814),(0.,8.671,1.797),.641,.14,(0,1.,0.))
    box(trim,66,CORAL,0.,9.214,5.444,.135,.141,.132)
    tube(metal,68,FOIL,(-.197,8.977,4.981),(.568,8.977,4.981),.146,10)
    for a in (0,.5*pi,pi,1.5*pi):
        def tp(dist):return (.54,8.977+dist*cos(a+.273),4.981+dist*sin(a+.273))
        metal.beam(68,IRON,tp(.126),tp(1.437),.037,.141,(1.,.0,.0))
        trim.beam(69,MILK,tp(1.273),tp(1.444),.046,.16,(1.,.0,.0))
    for low,hi,r in ((3.05,3.919,.303),(3.81,4.219,.144),(4.14,4.322,.273)):
        tube(metal,68,FOIL,(0.,-1.03,low),(0.,-1.03,hi),r,12)
    for i in range(4):
        a=.285+i*pi*.5
        def point(r,z):return (r*cos(a),-1.03+r*sin(a),z)
        tube(metal,68,BRUSH,point(.074,4.217),point(1.198,4.318),.072,8)
        tube(trim,68,IRON,point(.42,3.83),point(.713,4.28),.037,6)
        for d,e,z1,z2 in ((.732,3.67,4.312,4.348),(3.67,7.119,4.348,4.13),(7.119,7.64,4.13,4.058)):
            metal.beam(68,TYRE if d<7.1 else AMBER,point(d,z1),point(e,z2),.372,.066,(-sin(a),cos(a),0.))
    return hull,metal,trim

def aircraft(s,serial,paint):
    for m,k in zip(fuselage(paint),(10,11,1)):s.put(m,k,k==10)
    for a in (-1,1):
        named(s.sub(1.297*a,.32,1.559,pi*.5*a),'SAR   %03d'%serial,.69,.186,'#84846b','#252e1d',
              style='plain',material=68,kind=1)
    footprint(s,0.,-1.193,3.416,9.408,0,None,1)
    s.scene.stats['rescue_helicopters']+=1

def helipad(s,serial,paint):
    import yards
    yards.jointed(s,0.,0.,29.,29.,60,yards.CONCRETE,.039,4.821)
    g=Mesh()
    ring=np.linspace(0.,2.*pi,67)
    for a,b in zip(ring,ring[1:]):
        def xy(r,t):return (r*cos(t),r*sin(t),.059)
        g.face(59,AMBER,[xy(11.227,a),xy(11.227,b),xy(11.573,b),xy(11.573,a)],normal=(0,0,1))
    for a in (-1,1):
        patchtop(g,59,MILK,a*2.2,0.,.061,.771,7.799)
        for b in (-1,1):
            tube(g,68,BRUSH,(a*13.5,b*13.5,.022),(a*13.5,b*13.5,.169),.127,8)
            tube(g,66,AMBER,(a*13.5,b*13.5,.167),(a*13.5,b*13.5,.211),.087,8)
    patchtop(g,59,MILK,.0,.0,.063,4.36,.737)
    s.put(g,11)
    if paint>=0:aircraft(s.sub(0.,.0,.045,-.571 if paint else .694),serial,paint)
    s.scene.stats['rescue_pads']+=1
