"""Apartment utilities, wet fitting returns and window treatments."""
from fittings import *
from ergonomics import Alloy,Black,Powder,Graphite,Denim,tube,cord

def towels(r,w,c):
    g=r.close
    # A towel folds over a wall rail. Both sides hang under their own weight.
    tube(g,9,Alloy,(-w/2,0,0),(w/2,0,0),.014)
    for s in (-1,1):tube(g,9,Steel,(s*(w/2-.041),.006,0),(s*(w/2-.041),.107,0),.019)
    rows=[]
    start=g.start(23)
    for j,(y,z) in enumerate([(.036,-.353),(.029,-.117),(.021,.0),(.011,.023),
                              (-.012,.021),(-.021,.003),(-.028,-.155),(-.051,-.551)]):
        row=[]
        for k in range(10):
            x=(k-4.5)*w*.069
            slack=-z
            row.append((x,y+.049*slack*sin(k*2.46),z+.024*slack*cos(k*.73)))
        if rows:
            for a in range(1,len(row)):
                g.face(23,c,[row[a-1],row[a],rows[-1][a],rows[-1][a-1]])
        rows.append(row)
    g.curve(23,start)

def shower(r):
    # Waterproof return replaces the usual wall behind the shower fitting.
    # A raised threshold would obstruct the service route, so the drain is flush.
    g,b=r.fixed,r.close
    g.box(38,Paper,(3.046,6.719,1.236),(1.658,.093,2.421))
    g.box(38,Paper,(3.851,5.914,1.217),(.043,1.526,2.383))
    for x in (3.361,3.655):
        tube(b,9,Steel,(x,6.546,1.013),(x,6.681,1.013),.033)
        tube(b,9,Alloy,(x,6.657,1.013),(x,6.681,1.013),.059)
    tube(g,9,Alloy,(3.296,6.531,1.013),(3.715,6.531,1.013),.05)
    tube(b,9,Steel,(3.712,6.531,1.013),(3.757,6.531,1.013),.056)
    tube(b,9,Alloy,(3.522,6.539,1.029),(3.522,6.539,2.197),.021)
    tube(b,9,Steel,(3.522,6.539,1.894),(3.522,6.683,1.894),.025)
    tube(b,9,Alloy,(3.522,6.546,2.188),(3.522,6.12,2.188),.021)
    lathe(g,9,Steel,(3.522,6.125,2.102),[(0,.0),(.163,0),(.157,.032),(.038,.051),(.024,.096)],12)
    lathe(b,26,Ink,(3.522,6.125,2.093),[(0,0),(.147,.002)],12)
    b.box(9,Steel,(3.513,6.391,.034),(.578,.122,.007))
    for k in range(4):b.box(26,Ink,(3.513,6.351+.026*k,.039),(.518,.012,.004))
    towels(r.at(3.787,4.924,-pi/2,z=1.293),.714,Sea)
    # Toilet seat is an open ceramic ring, supported by two hinges.
    ring=[]
    for x,y,z in [(.214,.206,.442),(.242,.226,.477),(.214,.189,.495),(.165,.149,.482),(.151,.138,.449)]:
        ring.append([(2.675+cos(a)*x,5.951+sin(a)*y,z) for a in np.arange(14)*pi/7])
    begin=b.start(26)
    for lo,hi in zip(ring,ring[1:]):
        for j in range(14):b.face(26,Paper,[lo[j-1],lo[j],hi[j],hi[j-1]])
    b.curve(26,begin,.34)
    for s in (-1,1):b.box(9,Alloy,(2.46,5.951+.098*s,.454),(.108,.041,.058))
    lathe(b,22,Bone,(2.468,4.664,.78),[(.04,0),(.043,.118),(.026,.143),(.028,.166),(0,.166)],10)
    b.box(26,Black,(2.49,4.664,.957),(.09,.024,.024))

def entrance(r,plan,division):
    from interior_bays import drawing
    g,b=r.fixed,r.close
    # Weatherstrip, inside latch wall switch and the light over the hallway.
    b.box(26,Paper,(2.26,-2.547,1.19),(.023,.132,.124))
    b.box(26,Bone,(2.277,-2.546,1.196),(.014,.088,.092))
    b.box(9,Alloy,(2.264,-4.742,1.69),(.068,.444,.066))
    for y in [-4.592,-4.727,-4.862]:
        tube(b,9,Steel,(2.288,y,1.694),(2.346,y,1.733),.013)
    b.box(23,(.27,.286,.248),(2.925,-3.572,.016),(1.136,1.253,.014),omit=(-3,))
    lathe(b,20,Powder,(3.195,-3.554,3.441),[(.146,0),(.157,.102),(.089,.223),(.078,.297)],12)
    lathe(b,12,Bone,(3.195,-3.554,3.442),[(0,0),(.146,0)],12)
    # The kitchen work light is attached underneath the wall cupboards.
    b.box(20,Powder,(2.603,-1.033,1.577),(.175,1.151,.033))
    b.box(12,Paper,(2.607,-1.033,1.555),(.121,1.08,.012))
    # Keep a clear entry route along the inner party wall for every plan.
    if plan in (1,4,5):
        g.box(4,Ash,(5.849,-2.337,1.226),(1.987,.256,.057))
        for s in (-1,1):
            g.box(4,Oak,(5.849+s*.877,-2.337,2.485),(.073,.108,2.492))
        for i in range(7):
            x=5.849+.211*(i-3)
            g.box(4,Oak,(x,-2.337,2.497),(.055,.135,2.499),
                  [(.921,.389,0),(-.389,.921,0),(0,0,1)])
    else:
        from homelife import last
        last(r.at(2.767,-5.799,.143),Denim if plan==3 else Clay)
        book(b,3.012,-6.214,.754,Teal)
    if plan==2:
        # A window bench at the foot of the bed.
        cupboard(r.at(5.934,division+.281,pi),1.521,.367,.437,3,Ash)
        padded(g,Canvas,(5.953,division+.281,.482),(1.519,.376,.091),.004)
    else:
        # A small print on the room side of the bedroom wall. Leave the
        # sliding leaf's entire run clear on the other side of the partition.
        face=r.at(5.802,division-.103)
        face.fixed.box(4,Oak,(0.,0.,1.747),(1.256,.059,.851))
        face.close.box(22,Paper,(0.,-.034,1.747),(1.201,.026,.806))
        drawing(face.at(0,-.052),1.077,.606,20 if plan==0 else 18,1.747)
    # Storage over the wardrobe.
    g.box(6,Ash,(2.312,2.806,2.793),(.147,1.927,.531))
    for s in (-1,1):
        g.box(6,Oak,(2.401,2.806+s*.457,2.784),(.033,.897,.493))
        b.box(9,zinc,(2.435,2.806+s*.083,2.713),(.057,.047,.045))

