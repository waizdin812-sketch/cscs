"""Domestic joinery. Dimensions at finished height, cabinet faces towards -Y.
Tapered parts have explicit shoulders and grain anchored at the lower end.
"""
from math import sin,cos,pi
import numpy as np
from fittings import Ash,Oak,Teal,Clay,Canvas,cedar,Steel,iron,Ink,zinc,Bone,Paper,Sea,padded

def stile(g,wood,foot,head,lower,upper,close=True):
    # Cross-sections are parallel to floor. The stock is cut flush against
    # the subframe, even when the cabinet or dining leg is splayed.
    p,q=np.array(foot),np.array(head)
    length=float(np.linalg.norm(q-p))
    rings=[]
    for size,o in [(lower,p),(upper,q)]:
        w,d=size
        rings.append([o+np.array([a*w*.5,b*d*.5,0.]) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    a,b=rings
    for j in range(4):
        axis=j%2
        g.face(4,wood,[a[j-1],a[j],b[j],b[j-1]],
               [(0,0),(0,lower[1-axis]),(length,upper[1-axis]),(length,0)])
    if close:
        g.face(4,wood,a[::-1])
        g.face(4,wood,b)

def leaf(g,wood,yz,z1,z2):
    # Steam-bent back rail, a thin board following the sitter's shoulder arc.
    # Thickness is constant along its curve. Grain follows the rail horizontally.
    front=[]
    for x,y in yz:
        front.append([(x,y+.013,z1),(x,y-.012,z1),
                      (x*1.043,y-.035,z2+.019*cos(x*6)),(x*1.043,y-.009,z2+.019*cos(x*6))])
    for a,b in zip(front,front[1:]):
        for j in range(4):
            ring=[a[j-1],a[j],b[j],b[j-1]]
            g.face(6,wood,ring,[(x,z+y*.28) for x,y,z in ring])
    g.face(6,wood,front[0])
    g.face(6,wood,front[-1][::-1])

def sidechair(r,wood,fabric):
    g,b=r.fixed,r.close
    # Open area beneath the curved back, pegged continuous back legs.
    for s in (-1,1):
        stile(g,wood,(s*.224,.227,.003),(s*.183,.167,.419),(.029,.034),(.052,.052))
        stile(g,wood,(s*.192,-.242,.003),(s*.188,-.173,.418),(.034,.037),(.049,.055))
        stile(g,wood,(s*.188,-.173,.404),(s*.207,-.214,.786),(.049,.054),(.034,.043))
        g.box(4,wood,(s*.187,-.007,.387),(.038,.301,.067),omit=(-2,2))
        b.beam(4,wood,(s*.196,-.202,.217),(s*.205,.182,.236),.024,.028,(1,0,0))
    for y in (-.172,.164):
        g.box(4,wood,(0,y,.382),(.335,.039,.063),omit=(-1,1))
    # Webbed seat under an upholstered cushion tapers toward the back.
    ring=[(-.188,-.193),(.188,-.193),(.221,.099),(.209,.192),(.159,.217),
          (-.159,.217),(-.209,.192),(-.221,.099)]
    from ergonomics import shell
    shell(g,6,wood,[[(x,y,z) for x,y in ring] for z in (.409,.43)])
    padded(g,fabric,(0,.013,.464),(.466,.449,.084),.011)
    leaf(g,wood,[(-.243,-.188),(-.197,-.221),(-.101,-.248),(0.,-.259),
                (.101,-.248),(.197,-.221),(.243,-.188)],.707,.847)
    for x in (-.093,.093):
        stile(b,wood,(x,-.179,.409),(x*1.24,-.246,.723),(.035,.019),(.052,.023),False)

def panel_table(r,w,d,h,wood,desk):
    a,b=r.fixed,r.close
    # A timber top meets two breadboard ends with individual shoulders.
    # Long workshop tables use twin cross-frames on a through stretcher.
    slab=.046 if not desk else .036
    z=h-slab
    end=min(w*.083,.076)
    span=w-2*end
    a.box(6,wood,(0,0,h-slab*.5),(span,d,slab),omit=(1,-1))
    for sign in (-1,1):
        a.box(6,wood,(sign*(w-end)*.5,.0,h-slab*.5),(end-.0014,d,slab))
    for s in (-1,1):
        x=s*(w*.5-min(.126,w*.134))
        a.box(4,wood,(x,0,z-.039),(.072,d-.106,.078),omit=(3,))
        if w>2.36 and not desk:
            a.box(6,Oak,(x,0,.058),(.109,d-.084,.09))
            for k in (-1,1):
                a.beam(4,wood,(x,k*(d/2-.121),.086),(x,k*.068,z-.036),.069,.086,(1,0,0))
                b.beam(4,wood,(x,k*.047,z-.252),(x,k*(d/2-.105),z-.059),.046,.061,(1,0,0))
            b.box(4,Ash,(x+s*.071,.0,.287),(.026,.127,.145))
        else:
            for k in (-1,1):
                y=k*(d/2-.112)
                stile(a,wood,(x+s*.061,y+k*.051,.002),(x,y,z-.045),
                      (.039,.04),(.071,.069))
                b.box(4,cedar,(x-s*.055,y-k*.031,z-.071),(.057,.081,.09),omit=(3,))
        a.box(4,wood,(0,s*(d/2-.11),z-.046),(2*abs(x)-.067,.039,.092),omit=(3,1,-1))
    if w>2.36 and not desk:
        a.box(6,wood,(0,0,.269),(w-.136,.071,.103))
    elif h<.56:
        # A low slatted shelf sits on two tenons, clear of the floor.
        for x in (-abs(x),abs(x)):
            b.box(4,wood,(x,0,.123),(.047,d-.128,.043))
        for k in (-1,0,1):
            b.box(6,Ash,(0,k*(d-.197)/3.,.151),(w-.184,(d-.217)/3.,.025))
    if desk:
        # Slung pencil drawer, two runners with a finger pull under the lip.
        x=w*.249
        span=w*.308
        for s in (-1,1):a.box(4,wood,(x+s*span/2,.019,z-.093),(.038,d-.131,.186))
        a.box(6,Ash,(x,-.016,z-.107),(span-.049,d-.088,.136),omit=(-2,))
        a.box(6,wood,(x,-d/2+.009,z-.103),(span-.027,.046,.157))
        bridge(b,x,-d/2-.016,z-.091,.152)

def bridge(b,x,y,z,width):
    for v in [-1,1]:
        b.box(9,zinc,(x+v*(width/2-.012),y-.016,z),(.017,.035,.016),omit=(2,))
    b.box(9,Steel,(x,y-.039,z),(width,.021,.015))

def carcass(r,w,d,h,n,paint,drawers,opening=None):
    """Fitted units sit on a recessed toe kick. Optional cut-out in local
    coordinates (centre-x, centre-y, span-x, span-y) for a true inset basin.
    """
    g,b=r.fixed,r.close
    k=w/n
    kick=.085 if h<1.16 else .105
    top=h-.025
    t=.021
    g.box(4,cedar,(0,.044,kick/2),(w-.114,d-.115,kick),omit=(-3,3))
    # Build the two sides, bottom and back. The inside remains hollow.
    g.box(6,paint,(0,d/2-.018,(kick+top)/2),(w-.039,.036,top-kick),omit=(3,-3,1,-1))
    g.box(6,paint,(0,.014,kick+.013),(w-.039,d-.075,.026),omit=(-1,1,-3))
    for j in range(n+1):
        x=(j/n-.5)*(w-t)
        edge=top-.213 if opening and abs(x-opening[0])<opening[2]*.5+t else top
        g.box(6,paint,(x,.013,(kick+edge)/2),(t,d-.029,edge-kick),omit=(3,-3))
    workplane(g,6,paint,0.,0.,h-.0095,w+.022,d+.016,.031,opening)
    count=3 if drawers else 1
    for i in range(n):
        x=-w/2+(i+.5)*k
        slot=top-kick-.012
        for j in range(count):
            # Deep file drawers under shallow stationery drawers.
            a,c=([0.,.395,.748,1.][j:j+2] if drawers else (0.,1.))
            z=kick+.008+slot*(a+c)*.5
            rise=slot*(c-a)-.008
            front=-d/2-.015
            g.box(6,paint,(x,front+.013,z),(k-.01,.029,rise))
            if drawers:
                bridge(b,x,front,z+min(.046,rise*.18),min(.174,k*.524))
                # Shadowed interior lips, visible between closed fronts.
                b.box(4,cedar,(x,front+.061,z-rise/2),(k-.034,.063,.039),omit=(1,-1))
            else:
                off=x+(-1 if i%2 else 1)*(k/2-.067)
                level=min(h*.667,1.039)
                for dz in (-.081,.081):
                    b.box(9,zinc,(off,front-.023,level+dz),(.018,.046,.019),omit=(2,))
                b.box(9,Steel,(off,front-.048,level),(.017,.024,.187))
                if h>1.6:
                    # A recessed field lies between two outer stiles on tall doors.
                    for side in (-1,1):
                        g.box(4,paint,(x+side*(k/2-.042),front-.009,z),(.059,.018,rise-.012),omit=(2,))
                        g.box(4,paint,(x,front-.009,z+side*(rise/2-.053)),(k-.142,.018,.08),omit=(2,1,-1))

def workplane(g,m,c,x,y,z,w,d,h,opening=None):
    if opening is None:
        g.box(m,c,(x,y,z),(w,d,h))
        return
    ox,oy,sx,sy=opening
    for side in (-1,1):
        a=ox+side*sx*.5
        b=x+side*w*.5
        g.box(m,c,((a+b)*.5,y,z),(abs(b-a),d,h))
        a=oy+side*sy*.5
        b=y+side*d*.5
        g.box(m,c,(ox,(a+b)*.5,z),(sx,abs(b-a),h),omit=(-1,1))

def bowl(r,w):
    # Square at the deck, round in the drawn base. The strainer is 0.17 m
    # below the rim. Its collar overlaps the rolled lip of the cutout.
    g,b=r.fixed,r.close
    loops=[]
    for dx,dy,z in [(.501*w,.243,-.002),(.497*w,.241,.013),(.416*w,.208,.012),(.396*w,.201,-.122),(.347*w,.159,-.164)]:
        row=[]
        for k in range(16):
            x,y=cos(k*pi/8),sin(k*pi/8)
            exponent=.125 if dx>.44*w else .405
            row.append((np.sign(x)*abs(x)**exponent*dx,np.sign(y)*abs(y)**exponent*dy-.039,z))
        loops.append(row)
    for a,c in zip(loops,loops[1:]):
        for j in range(len(a)):g.face(9,Steel,[a[j-1],a[j],c[j],c[j-1]])
    g.face(9,Steel,loops[-1])
    from fittings import lathe
    lathe(b,9,iron,(.016,.038,-.164),[(.044,0),(.044,.003),(.029,.004),(.026,-.004),(0,-.004)],12)
    for sign in (-1,1):
        b.box(9,Steel,(.016+sign*.008,.038,-.16),(.004,.047,.003))
