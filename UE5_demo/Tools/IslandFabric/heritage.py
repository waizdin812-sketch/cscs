"""Stonework and firebrick for the two sites. The survey outline and walking spine are fixed."""
from math import sin,cos,pi,sqrt,asin
import numpy as np
from village import iron,stone,cedar,zinc

def gate(f,ground):
    # At the road, the timber collar saddles the lintel on the two octagonal piers.
    for s in (-1,1):
        x=2*s
        for y in (-9.258,-8.742):
            f.box(6,cedar,(x,y,2.994),(.948,.089,.258))
            for u in [-.318,.318]:
                f.box(20,iron,(x+u,y,3.003),(.064,.122,.332))
            f.beam(4,cedar,(x,y,2.47),(s*1.049,y,2.986),.176,.161)
        # Recessed base flares into a drained pad at the lower course.
        f.box(35,stone,(x,-9,ground(x,-9)+.01),(1.311,1.292,.224))
    for j in range(5):
        a,b=-2.932+j*1.202,-1.75+j*1.202
        for side in (-1,1):
            start=3.496+.023*side
            # Two covering stones flanking the ridge shed water to the outer face.
            y=-9+side*.441
            f.beam(35,(.462,.491,.47),((a+b)/2,-9,start),((a+b)/2,y,3.294),b-a,.103,(1,0,0))
        f.box(35,(.38,.392,.374),((a+b)*.5,-9,3.557),(b-a,.161,.112))

def mound(f,at,number):
    """Retain the foot of a mound where the slope sheds soil towards the lane."""
    from craft import loft
    toe=at(0,-1.11,0)
    head=at(0,.71,0)
    edge=(at(.55,-.25,0)[2]-at(-.55,-.25,0)[2])
    if head[2]-toe[2]>.035 or number%5 in (2,3):
        # Three short sections follow the actual ground and bend with the toe.
        for i,(a,b) in enumerate([(-.758,-.29),(-.279,.269),(.281,.739)]):
            if i==0 and number%5==3:continue
            def station(x,w,dz):return at(x,-1.167+.731*x*x+w,dz)
            ring=[station(x,w,-.132) for x,w in [(a,-.096),(b,-.089),(b,.088),(a,.098)]]
            top=[station(x,w,.136-.051*abs(x)) for x,w in [(a,-.086),(b,-.089),(b,.062),(a,.079)]]
            loft(f,35,(.446,.435,.374),[ring,top])
    if abs(edge)>.049:
        s=1 if edge<0 else -1
        for i in range(3):
            a,b=i*.48-.739,i*.48-.273
            f.beam(35,(.498,.486,.413),at(s*.683,a,.021),at(s*.689,b,.024),.163,.159,(1,0,0))

def socket(f,at,w,lean):
    from craft import loft
    # Broad stone footing, smaller ledge and mortise lips on the uphill and downhill faces.
    rings=[]
    for extra,breadth,h in [(.202,.317,-.168),(.188,.306,.085),(.132,.218,.168)]:
        rings.append([at((w+extra)*a+lean*h,1.06+b*breadth,h) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    loft(f,35,(.463,.459,.422),rings)
    for sign in [-1,1]:
        f.beam(35,(.581,.546,.491),at(-w-.084,1.06+sign*.159,.177),at(w+.084,1.06+sign*.159,.177),.069,.076)

def chamber(g,f,x,loft):
    """Open firemouth with a curved return, ash sill, grates and a continuous hollow stack."""
    R=2.33
    mouth=.863
    start=.343
    a=asin(mouth/R)
    # Vertical courses below the springing line stop at both jambs.
    def throat(u,y,z):return (x+u,6-sqrt(R*R-u*u)+y,z)
    def at(q,z,r):return (x+r*sin(q),6-r*cos(q),z)
    side=list(np.linspace(a,2*pi-a,21))
    arc=list(np.linspace(pi,0,16))
    upper=[asin(mouth*cos(t)/R) for t in arc]
    clay=(.736,.537,.372)
    for l,r in zip(side,side[1:]):
        g.face(1,clay,[at(l,-.61,R),at(r,-.61,R),at(r,1.597,R),at(l,1.597,R)])
    for t,u in zip(arc,arc[1:]):
        floor=lambda t:throat(mouth*cos(t),0,start+mouth*sin(t))
        top=lambda t:throat(mouth*cos(t),0,1.597)
        g.face(1,clay,[floor(t),floor(u),top(u),top(t)])
    angles=upper[:-1]+side[:-1]
    # Open chimney. Air passes the inner refractory wall to a damaged crown on the shorter stack.
    height=9.981 if x<0 else 6.171
    def lip(q):return height+(.024*cos(5*q) if x<0 else .244*sin(q)+.097*sin(5*q))
    outer=[(1.597,R),(2.64,2.152),(3.61,1.893),(4.471,.956),(4.771,.74),
           (5.161,.722),(height-.33,.539),(height-.29,.608),(height,.608),
           (height,.382),(height-.39,.378),(5.143,.49),(4.298,.612)]
    def ring(i,q):
        z,r=outer[i]
        if i in (6,7,8,9,10):z+=lip(q)-height
        return at(q,z,r)
    for j in range(len(outer)-1):
        layer=1 if j<6 else 37
        for l,r in zip(angles,angles[1:]+angles[:1]):
            color=clay if j<8 else (.394,.311,.267)
            g.face(layer,color,[ring(j,l),ring(j,r),ring(j+1,r),ring(j+1,l)])
    for z,rad in [(1.65,2.35),(2.431,2.231),(5.11,.763)]:
        for l,r in zip(angles,angles[1:]+angles[:1]):
            f.face(9,iron,[at(l,z,rad),at(r,z,rad),at(r,z+.129,rad-.012),at(l,z+.129,rad-.012)])
        f.box(9,zinc,(x,6-rad,z+.069),(.318,.097,.183))
    # Each voussoir spans the curved outer skirt. Its inner edge returns into
    # the chamber. The two jambs and splayed walls continue behind the rim.
    def section(t,r,y):
        return throat(r*cos(t),y,start+r*sin(t))
    dark=(.341,.266,.209)
    for j,(a,b) in enumerate(zip(arc,arc[1:])):
        drop=.048 if j==7 else 0
        wedge=[(a-.007,mouth),(b+.007,mouth),(b+.007,1.16+drop),(a-.007,1.16+drop)]
        loft(g,37,(.816,.63,.437),[[section(t,r,z) for t,r in wedge] for z in [-.241-drop,.017]])
        g.face(37,dark,[section(a,mouth,-.234),section(b,mouth,-.234),section(b,mouth,1.48),section(a,mouth,1.48)])
        g.face(37,(.106,.087,.064),[(x,5.138,start),section(a,mouth,1.48),section(b,mouth,1.48)])
    for sign in (-1,1):
        u=sign*mouth
        g.box(37,clay,(x+sign*(mouth+.157),3.858,.104),(.318,.538,.478))
        g.face(37,dark,[throat(u,-.234,.079),throat(u,1.481,.079),throat(u,1.481,start),throat(u,-.234,start)])
    g.box(37,(.132,.109,.098),(x,5.22,.213),(1.736,.198,.272))
    g.box(37,(.656,.486,.341),(x,4.371,.014),(1.894,2.161,.182))
    for j in range(10):
        f.box(20,iron,(x-.727+j*.161,4.227,.129),(.069,1.274,.047))
    for s in (-1,1):
        # Side ties take thrust out of the arch at the shoulder of the drum.
        f.box(20,iron,(x+s*1.34,4.079,.877),(.107,.199,1.476))
        f.box(9,zinc,(x+s*1.34,4.014,1.48),(.177,.147,.097))
