"""Stonework and firebrick for the two sites. The survey outline and walking spine are fixed."""
from math import sin,cos,pi,sqrt,asin
import numpy as np
from village import iron,stone,cedar,zinc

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
