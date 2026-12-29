"""Movable components. Every group is a reusable model in vehicle space."""
from platforms import *
RUBBER=(.017,.019,.022)
BLACKOUT=(.021,.041,.054)
MINT=(.072,.411,.394)

def car(p,cab):
    # +X points along the line's increasing chainage. Ends are mirrored
    # at assembly time. The centre car is the player's walk-in passenger car.
    g=Mesh()
    lean=7.112
    cap(g,20,BRUSH,0,0,-.227,14.292,2.938,.207)
    cap(g,59,(.241,.241,.229),0,0,-.02,14.269,2.929,.026)
    cap(g,9,IRON,0,0,-.68,8.031,2.184,.447)
    for i in (-1,1):
        x=i*4.868
        cap(g,9,IRON,x,0,-.743,2.662,2.049,.457)
        box(g,9,IRON,i*6.886,0,-.387,1.274,.49,.227)
        for u in (-.946,.946):
            tube(g,9,BLACK,(x+u,-1.259,-.627),(x+u,1.259,-.627),.159,8)
            for a in (-1,1):
                tube(g,9,IRON,(x+u,a*.647,-.63),(x+u,a*.853,-.63),.388,12)
                tube(g,9,ZINC,(x+u,a*1.254,-.63),(x+u,a*1.34,-.63),.177,8)
                box(g,9,IRON,x+u*.62,a*1.191,-.572,1.837,.177,.266)
    # Formed roof, HVAC housings and ducts.
    cap(g,20,ALLOY,0,0,2.446,14.263,2.751,.227)
    cap(g,9,BRUSH,0,0,2.665,14.191,2.178,.181)
    cap(g,20,PAPER,0,0,2.331,14.115,2.711,.129)
    for i in (-1,1):
        g.beam(20,ALLOY,(-7.115,i*1.39,2.432),(7.115,i*1.39,2.432),.417,.328,(0,1,i))
        g.beam(20,PAPER,(-7.087,i*1.178,2.275),(7.087,i*1.178,2.275),.466,.143,(0,1,-i))
        box(g,12,GLOW,0,i*.746,2.308,13.941,.205,.064)
        box(g,20,ZINC,0,i*.583,2.315,13.962,.038,.066)
        cap(g,9,ALLOY,i*3.94,0,2.819,3.11,1.75,.233)
        for j in range(13):box(g,9,IRON,i*3.94+(j-6)*.218,0,3.057,.12,1.365,.034)
        tube(g,20,BRUSH,(-6.842,i*.654,2.027),(6.842,i*.654,2.027),.028,9)
        for x in (-6.466,-4.719,-2.712,0,2.712,4.719,6.466):
            tube(g,20,BRUSH,(x,i*.654,2.),(x,i*.654,2.317),.021,7)
    for s in (-1,1):
        y=s*1.43
        for a,b in ((-7.1,-4.47),(-2.85,2.85),(4.47,7.1)):
            x=(a+b)/2;w=b-a
            box(g,20,PAPER,x,y,.464,w,.13,.924)
            box(g,20,PAPER,x,y,2.174,w,.13,.448)
            box(g,9,BLACKOUT,x,y,.914,w,.15,.158)
            box(g,9,BLACKOUT,x,y,1.959,w,.15,.153)
            box(g,59,SEA,x,s*1.499,.629,w,.034,.266)
            box(g,59,JAFFA,x,s*1.505,.398,w,.018,.048)
            box(g,20,ALLOY,x,y,.166,w,.138,.19)
            n=3 if w>4 else 1
            dw=w/n
            for j in range(n):
                q=a+(j+.5)*dw
                box(g,19,GLASS,q,y,1.442,dw-.211,.024,.908)
                for u in (-1,1):box(g,9,BLACKOUT,q+u*(dw/2-.057),y,1.445,.121,.145,1.06)
                for z in (.998,1.883):box(g,20,BRUSH,q,y,z,dw-.155,.105,.039)
                box(g,9,BRUSH,q,s*1.353,.921,dw,.069,.124)
        box(g,59,SEA,0,y,2.307,14.264,.137,.213)
        for x in (-CARS/4,CARS/4):
            box(g,20,IRON,x,y,2.184,1.64,.127,.216)
            box(g,59,SUN,x,s*1.31,.023,1.591,.227,.035)
            p.atlas.label(g,'留意空隙   MIND THE GAP',(x,s*1.351,2.156),1.418,.142,
                          '#101f2b','#ffd384',(0,-s,0),'plain')
            for d in (-1,1):
                box(g,9,IRON,x+d*.82,y,1.024,.061,.151,2.048)
                tube(g,20,BRUSH,(x+d*.909,s*.728,.012),(x+d*.909,s*.728,2.192),.026,8)
                tube(g,20,BRUSH,(x+d*.909,s*.728,1.21),(x+d*.909,s*1.38,1.21),.024,7)
                box(g,19,GLASS,x+d*.899,s*1.049,.834,.016,.598,.749)
        # Sculpted slung bench seats on both sides. Allow standing space
        # between the opposing rows, and leave the door pockets clear.
        for j in range(-11,12):
            if 5<=abs(j)<=8 or (cab and j>9):continue
            x=j*.564
            tone=MINT if j%5 else JAFFA
            chair(g,x,s,tone)
            box(g,20,BRUSH,x,s*1.113,.329,.545,.415,.16)
            tube(g,9,BLACK,(x,s*.654,2.055),(x,s*.654,1.917),.022,6)
            grip(g,x,s*.654,1.921)
        p.atlas.label(g,'M1   环岛线   ISLAND LOOP',(0,1.531*s,2.141),3.022,.271,
                      '#122632','#ffd584',(0,s,0),'plain')
        p.atlas.label(g,'M1   澜湾地铁   LANWAN METRO',(0.,1.541*s,.625),2.683,.249,
                      '#104c56','#f2ebdd',(0,s,0),'plain')
        p.atlas.label(g,'M1   环岛线   ISLAND LOOP',(0,1.351*s,2.141),3.022,.271,
                      '#122632','#ffd584',(0,-s,0),'plain')
    # Gangway surrounds and the light-coloured, swept nose of a driving cab.
    for s in (-1,1):
        if cab and s>0:continue
        box(g,20,PAPER,s*7.027,0,1.19,.131,2.849,2.379)
        box(g,9,IRON,s*6.914,0,1.06,.084,1.178,2.12)
        box(g,20,BRUSH,s*6.871,0,1.052,.026,1.074,2.104)
        box(g,9,INK,s*6.849,0,1.392,.046,1.026,.821)
        print_at(g,0,(s*6.814,0,1.397),.961,(-s,0,0))
        p.atlas.label(g,'M1   环岛线   ISLAND LOOP',(s*6.815,0,1.931),.971,.159,
                      '#122632','#ffd584',(-s,0,0),'plain')
        for y in (-.896,.896):
            box(g,9,BLACK,s*7.172,y,1.163,.192,.13,2.326)
            box(g,20,ALLOY,s*6.933,y,1.062,.053,.061,2.12)
    if cab:
        cap(g,59,SEA,7.027,0,-.139,.273,2.751,1.039)
        cap(g,9,INK,7.096,0,.897,.182,2.721,1.479)
        box(g,19,GLASS,7.197,0,1.543,.026,2.488,1.101)
        cap(g,20,PAPER,7.082,0,2.371,.174,2.674,.206)
        cap(g,9,IRON,6.277,0,0,.128,2.731,2.39)
        print_at(g,1,(6.196,0,1.432),1.861,(-1,0,0))
        p.atlas.label(g,'M1   环岛线   ISLAND LOOP',(7.197,0,2.243),2.165,.216,
                      '#122632','#ffd584',(1,0,0),'plain')
        for a in (-1,1):
            box(g,9,BLACK,7.172,a*.949,.611,.106,.608,.388)
            for u in (-.145,.145):tube(g,12,GLOW,(7.21,a*.949+u,.61),(7.251,a*.949+u,.61),.107,12)
            box(g,20,PAPER,7.087,a*1.354,1.151,.144,.156,2.515)
            box(g,9,IRON,7.226,a*.911,1.094,.041,.716,.033)
        cap(g,9,ASH,7.118,0,-.427,.16,2.719,.331)
    return g

def leaves(p,s,d):
    g=Mesh()
    # Outside sliding leaves on independent sides. The opposite doors remain
    # closed. Both cab ends use the same modules after their half turn.
    for i in (-1,1):
        x=CARS*i*.25+d*.408;y=1.526*s
        cap(g,20,PAPER,x,y,.035,.804,.068,.909)
        cap(g,59,SEA,x,y,.472,.808,.075,.254)
        cap(g,20,BRUSH,x,y,1.847,.804,.076,.209)
        for a in (-1,1):box(g,20,BRUSH,x+a*.354,y,1.374,.096,.07,.991)
        box(g,9,RUBBER,x-d*.393,y,1.047,.034,.093,2.089)
        box(g,19,GLASS,x,y,1.395,.613,.024,.908)
        box(g,59,SUN,x-d*.351,y,1.273,.027,.086,1.54)
        for z in (.964,1.821):box(g,9,BLACKOUT,x,y,z,.673,.073,.055)
        box(g,20,BRUSH,x,s*1.483,.411,.762,.053,.438)
    return g

def vehicles(p):
    local=Local(p,(0,0,0),0.)
    for i in range(2):local.put(car(p,i),80+i)
    for u,s in enumerate((-1,1)):
        for v,d in enumerate((-1,1)):local.put(leaves(p,s,d),82+2*u+v)


def grip(g,x,y,z):
    # Continuous rounded grip with a single mould seam on the top.
    outline=np.array([(0.,0.),(.119,-.153),(-.119,-.153)])
    path=[]
    for j,p in enumerate(outline):
        a=.24*outline[j-1]+.76*p;b=.24*outline[(j+1)%3]+.76*p
        for t in (0.,.333,.667,1.):path.append(a*(1-t)**2+2*p*t*(1-t)+b*t*t)
    axis=np.roll(path,-1,0)-np.roll(path,1,0)
    axis/=np.linalg.norm(axis,axis=1)[:,None]
    start=g.start(59)
    for i in range(len(path)):
        def point(k,u):
            a,b=path[k];v,w=axis[k];h=.019*cos(u)
            return (x+a+w*h,y+.019*sin(u),z+b-v*h)
        for k in range(7):
            a=k*2*pi/7;b=(k+1)*2*pi/7
            g.face(59,SUN,[point(i-1,a),point(i,a),point(i,b),point(i-1,b)])
    g.curve(59,start)
    tube(g,9,BLACK,(x,y,z-.034),(x,y,z+.034),.033,8)

def chair(g,x,s,tone):
    # Continuous mould with a waterfall front edge, a lumbar roll and a raised
    # rim between the priority seats. A small gap separates adjacent shells.
    profile=[(.812,.415),(.801,.465),(.814,.496),(.859,.504),(.983,.472),(1.128,.46),(1.206,.481),
             (1.238,.512),(1.252,.567),(1.253,.681),(1.268,.746),(1.316,.864),(1.341,.884),
             (1.36,.876),(1.36,.785),(1.317,.575),(1.312,.488),(1.286,.423),(1.249,.382),
             (1.07,.384),(.887,.39),(.812,.415)]
    start=g.start(59)
    def v(j,k):
        y,z=profile[j];u=(-.271,-.242,-.204,0,.204,.242,.271)[k]
        edge=(abs(u)/.272)**4
        return (x+u,s*(y-.029*edge*(z>.57)),z+.034*edge)
    for k in range(6):
        for j in range(1,len(profile)):
            pts=[v(j-1,k),v(j-1,k+1),v(j,k+1),v(j,k)]
            g.face(59,tone,pts if s>0 else pts[::-1])
    g.curve(59,start,.5)
    for k in (0,6):
        for j in range(7):
            g.face(59,tone,[v(j+1,k),v(j+2,k),v(20-j,k),v(21-j,k)],normal=(-1 if k==0 else 1,0,0))
        g.face(59,tone,[v(j,k) for j in range(8,15)],normal=(-1 if k==0 else 1,0,0))
