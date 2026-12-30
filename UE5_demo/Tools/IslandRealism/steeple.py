"""Dressed arches on the surviving church fronts and the working dials.

The old clock faces and their hands were baked into the same part as
the window mullions. Bolt a weatherproof movement and a slightly wider
face onto each of the two existing supports.
"""
from stonework import *
from machinery import spin,HOUR,MINUTE

@lru_cache(maxsize=1)
def enamel():
    g,b=Mesh(),Mesh()
    for m,c,r,y0,y1,r2 in (
        (68,SOOT,1.649,-.117,.273,1.544),
        (68,BRONZE,1.698,-.129,-.103,1.662),
        (68,PATINA,1.62,-.166,-.111,1.667),
        (68,GOLD,1.516,-.191,-.162,1.523),
        (22,PAPER,1.437,-.219,-.174,1.49)):
        tube(g,m,c,(.0,y0,.0),(.0,y1,.0),r,48,r2)
    for i in range(60):
        t=i*pi/30
        def at(r,y):
            return (r*sin(t),y,r*cos(t))
        big=i%5==0
        h=1.024 if big else 1.285
        p=g if big else b
        p.beam(68,INK,at(h,-.231),at(1.372,-.231),.045,.092 if big else .035)
        if big:
            tube(b,68,BRONZE,at(.927,-.22),at(.927,-.253),.046,7)
            tube(b,68,OAK,at(1.56,-.151),at(1.56,-.213),.037,6)
    tube(g,68,CARMINE,(.0,-.436,.0),(.0,-.219,.0),.122,12)
    tube(b,68,GOLD,(.0,-.468,.0),(.0,-.432,.0),.083,12)
    return g,b

def hand(short):
    g=Mesh()
    w=.157 if short else .097
    z=.817 if short else 1.176
    col=INK if short else SOOT
    box(g,68,col,.0,.0,z*.349,w,.061,z*1.08)
    for side in (-1,1):
        u=(side*w*.684,.0,.81*z)
        g.beam(68,col,(.0,.0,.524*z),u,.062,w*.319)
        g.beam(68,col,u,(.0,.0,z),.062,w*.341)
    tube(g,68,col,(.0,-.029,-.201),(.0,.026,-.201),w*.737,9)
    return g

def clocks(s):
    g,b=enamel()
    for side in (-1,1):
        t=s.sub(8.69*side,-2.496,14.611)
        t.put(g,11);t.put(b,1)
        spin(t.sub(.0,-.302,.0),32,lambda:hand(True),0.,HOUR,reach=429.)
        spin(t.sub(.0,-.381,.0),33,lambda:hand(False),0.,MINUTE,reach=429.)
    s.scene.stats['tower_clocks']+=2
    # Only triggered at the hour by MixPlaces. Not an ambient loop.
    sound(s,'Toll',-8.69,-1.442,18.81,197.,1.02,44.67,hours=(7,22))

@lru_cache(maxsize=4)
def shutters(level):
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        x=side*1.508
        box(g,4,WOOD,x,.0,1.066,.147,.21,2.262)
        for z in (.271,1.732):
            box(b,68,BRONZE,x,-.138,z,.181,.061,.249)
    c=(SLATE,WOOD,VINE,MARINE)[level]
    box(g,68,INK,.0,.117,1.357,2.914,.064,2.891)
    for i in range(14):
        z=.31+.211*i
        a=1.432 if z<1.979 else max(.235,1.432**2-(z-1.979)**2)**.5
        t=.41+.025*cos(i*3.412)
        g.box(4,tint(c,.817+.27*cos(i*2.31)),(.0,-.006,z),(2*a,.23,.071),
              ((1,0,0),(0,cos(t),sin(t)),(0,-sin(t),cos(t))))
    return g,b

@lru_cache(maxsize=2)
def balustrade(key):
    g,d=Mesh(),Mesh()
    box(g,0,STONE,.0,.0,.098,3.674,.411,.193)
    box(g,0,LIME,.0,.0,.893,3.673,.31,.139)
    box(d,0,ALABASTER,.0,-.017,.791,3.639,.287,.054)
    for i in range(10):
        x=i*.339-1.521
        tube(g,0,LIME if key else TUFA,(x,.0,.193),(x,.0,.348),.114,7,.074)
        tube(g,0,ALABASTER,(x,.0,.338),(x,.0,.573),.077,7,.119)
        tube(g,0,LIME,(x,.0,.561),(x,.0,.831),.122,7,.081)
        tube(d,0,TUFA,(x,.0,.557),(x,.0,.615),.127,7)
    return g,d

def mantle(s,k):
    # In the original facade the central arch and each wing had visible
    # ends hanging above the paving. The posts engage the existing spring
    # stones. Retain the clear space needed for the original latch.
    for side in (-1,1):
        q=s.sub(2.889*side,-.541,-.013)
        pier(q,3.264,TUFA if k==155 else LIME,.464,True)
        b=Mesh()
        for u in (-1,1):
            x=side*8.689+1.512*u
            for level in range(3):
                z=level*4.28-.015
                box(b,0,STONE,x,-2.135,z+.931,.307,.332,2.062)
                box(b,0,LIME,x,-2.141,z+1.875,.391,.387,.147)
                box(b,0,TUFA,x,-2.141,z+.137,.411,.427,.319)
        s.put(b,11)
        for j in range(1,3):
            q=s.sub(side*8.689,-2.124,4.28*j-.081)
            g,d=balustrade(int(k==166))
            q.put(g,11);q.put(d,1)
            if k==166:
                g,d=shutters((j+side)%4)
                q=q.sub(.0,.659)
                q.put(g,11);q.put(d,1)
            else:
                for i in range(8):
                    t=q.sub((i-3.5)*.342,-.174,.891,i*1.17)
                    t.put(publicworks.petal((j+side+2)%5),3)
                box0=Mesh()
                box(box0,4,VINE,.0,-.185,.906,2.827,.365,.267)
                q.put(box0,1)
        # Finely divided oak doors to the side niches, lamp and a canopy.
        # Place against the inner wall. Do not introduce extra door IDs.
        q=s.sub(8.687*side,-.109,.0)
        g,d=shutters(3 if k==166 else 2)
        q.put(g,11);q.put(d,1)
        lamp=Mesh()
        x=side*4.998
        z=3.114
        box(lamp,68,INK,x,-.218,z,.211,.377,.77)
        lamp.beam(68,INK,(x,-.323,z-.144),(x,-1.113,z+.226),.093,.097,(1.,.0,.0))
        tube(lamp,68,BRONZE,(x,-1.113,z-.037),(x,-1.113,z+.314),.057,8)
        tube(lamp,68,INK,(x,-1.113,z-.182),(x,-1.113,z+.044),.326,8,.092)
        tube(lamp,67,BULB,(x,-1.113,z-.671),(x,-1.113,z-.18),.169,8,.254)
        for i in range(6):
            a=i*pi/3
            start=(x+.181*cos(a),-1.113+.181*sin(a),z-.661)
            end=(x+.26*cos(a),-1.113+.26*sin(a),z-.132)
            lamp.beam(68,INK,start,end,.024,.026)
        tube(lamp,68,INK,(x,-1.113,z-.799),(x,-1.113,z-.659),.062,8,.211)
        s.put(lamp,1)
    if k==166:clocks(s)

def rose(s,key):
    # Leaded radial glass covers the old plain white pane without blocking
    # the stone wheel. The old reflection remains visible in the openwork.
    pal=(MARINE,CARMINE,IVORY,GLASS,GOLD,VINE) if key==155 else (GLASS,GOLD,MARINE,PITCH,CARMINE,SHELL)
    b,d=Mesh(),Mesh()
    t=s.sub(.0,-.407,9.191)
    for i in range(32):
        a=i*pi/16
        def at(r,k=.0):
            return (r*sin(a+k*pi/16),-.03,r*cos(a+k*pi/16))
        for j,(r0,r1) in enumerate(((.641,1.288),(1.529,2.493),(2.678,2.927))):
            c=pal[(i*(1+j)+j*3+key)%len(pal)]
            g=b if j==1 else d
            g.face(70,tint(c,1.123),[at(r0,.139),at(r0,.861),at(r1,.898),at(r1,.102)],normal=(.0,-1.,.0))
            if j==1:
                diamond=np.array([at(1.696,.5),at(2.173,.194),at(2.397,.5),at(2.173,.806)])
                d.face(68,pal[(i+2)%len(pal)],diamond-(.0,.009,.0),normal=(.0,-1.,.0))
        b.beam(68,BRONZE,at(3.04),at(3.04,1.),.084,.067)
        if i%2==0:d.beam(68,BRONZE,at(1.397),at(1.397,1.),.036,.044)
    t.put(b,11);t.put(d,1)

