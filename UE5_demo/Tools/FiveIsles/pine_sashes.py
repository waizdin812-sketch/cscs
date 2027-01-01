"""Operating doors in the older valley street. The original outer shutters
stay folded against the wall. The glazed winter leaf closes just inside the
reveal. Coordinates refer to the same cabin pivots as Union/Town.hulls.
"""
import sys
from parcels import *
from town_doors import entrance_lite

# Ordered with the historical shop fronts (081). They are not address or
# mission ids. The three existing F actions remain on the customer side.
VALLEY=(
    (516,125,'cafe'),(532,125,'bakery'),(549,125,'tavern'),(564,125,'books'),
    (591,125,'post'),(611,125,'market'),(630,125,'pharmacy'),
    (518,153,'cycles'),(545,153,'repair'),(602,153,'ranger'),
    (597,185,'west'),(619,185,'orchard'),(646,185,'creek'),
    (608,213,'stone'),(634,213,'porch'),(656,213,'inn'),
)
CASES=tuple(srgb(q) for q in ('365144','8e482d','35485f','845831','3a6764','784437'))

def shop(j,wood):
    c=CASES[j%len(CASES)]
    t=entrance_lite(c,'wood' if wood else 'aluminium')
    # Pharmacy, market and cycle shop use a push bar at elbow height.
    if not wood:
        for face in (-1.,1.):
            t.block(-91,BRONZE,.097*face,.731,1.048,.041,1.186,.083)
            for side in (.171,1.296):
                t.block(-91,DARK,.059*face,side,1.048,.089,.088,.087)
    else:
        for h in (.244,1.175,2.052):
            t.drum(-91,BRASS,.004,.029,h,.041,.142,9)
        # Boxed top and inset sill plate match the painted sign band.
        for f in (-1.,1.):
            t.block(-87,tone(c,.817),.047*f,.74,.422,.017,1.178,.293)
            t.block(-90,BRONZE,.064*f,.74,.422,.023,.454,.087)
    return t

def register(q,j,x,y,who):
    site=Plot(q,1,(x-896.,y,51.172),pi if y in (153,213) else .0)
    dx=(-1.7,0.,-.6)[j%3]
    sill=site.shift(dx,4.966)
    c=CASES[j%6]
    hinge=1 if j in (0,4,6,7,9,11,12,15) else -1
    public=j<10 or j==15
    wood=j not in (4,5,6,7,8)
    def jambs():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,c,s*.847,.0,1.276,.093,.132,2.552)
            a.block(-90,BRONZE,s*.847,.083,.128,.104,.036,.248)
        a.block(87,tone(c,.92),.0,-.007,2.514,1.718,.162,.113)
        return a
    sill.model(('valley.trim',c),jambs,k=10,dry=True)
    def nosing():
        # The old 51.096 m cobbles met the 51.172 m boards abruptly.
        # Taper before the projecting stone plinth, retaining the full
        # swept clearance of the door and the existing street level.
        from walklinks import top
        m=top(81,srgb('948773'),1.681,[(-.07,.003),(.176,.003),(1.051,-.074)],False)
        for s in (-1.,1.):
            m.strut(-90,BRONZE,(s*.768,.18,.008),(s*.768,1.04,-.067),.052,.011)
        for i in range(4):
            t=(i+1)*.19
            m.block(-91,DARK,0.,.176+t,.007-.088*t,1.445,.023,.008)
        return m
    sill.model('valley.nosing',nosing,k=10)
    sill.door(('valley.front',j),.801*hinge,0.,.0,pi*.5*hinge,
              lambda:shop(j,wood) if public else entrance(87,c,style=j%2),
              span=1.58,height=2.456)
    sill.checkpath('valley'+str(j),[(.0,1.236,.0),(.0,-1.477,.0)],step=.24)
    sill.shot('valley_'+who,.492,3.677,.012,-97.12,-6,hour=12.714)
    if j>=10:
        bath=site.shift(1.08 if j%2 else -1.08,-5.,.017)
        bath.door(('valley.bath',j%2),.498,.0,.0,pi*.5,
                  lambda:entrance(87,NUT if j%2 else CEDAR,screen=bool(j%2)),
                  inside=True,span=.976,height=2.387)
        bath.checkpath('valley_bath'+str(j),[(0.,1.084,.0),(0.,-1.163,.0)],step=.21)
        bath.shot('valley_bath'+str(j),.074,1.894,.0,-92.6,-11,hour=13.45)

def build(dest,proof):
    q=Plans(dest,proof,'ValleyLeaves')
    for j,row in enumerate(VALLEY):register(q,j,*row)
    assert q.leaves==22
    q.end()

if __name__=='__main__':build(*sys.argv[1:3])

