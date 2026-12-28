"""Real frames, operable entrance leaves and distinct branch, kiosk and street shells."""
from fittings import *
from ergonomics import tube,Graphite,Alloy,Powder,Black
from village import window,truss
from workrooms import ceiling

Blue=(.048,.127,.275)
Marine=(.061,.219,.282)
Bronze=(.345,.237,.146)
Umber=(.361,.163,.107)
Cement=(.607,.645,.651)
frames={'station':Blue,'post':Marine,'flat':Bronze,'net':Teal,'bar':Night,'garage':Powder,
        'shop':(.081,.271,.18),'kitchen':Umber,'cinema':(.274,.085,.128),'arcade':(.234,.168,.322)}

def leaf(style):
    """Pivot at the hinge. +Y extends along the leaf and +X faces the street.
    The invisible game collision leaf is 78 x 1470 x 2480 mm.
    """
    r=Room()
    g=r.fixed
    police=style=='security'
    wood=style=='wood'
    tint=Blue if police else Oak if wood else Graphite
    m=6 if wood else 20
    base=.814 if police else 1.057 if wood else .234
    for y in (.062,1.418):
        g.box(m,tint,(0,y,1.248),(.081,.104,2.453))
    for z,w in ((2.418,.113),(.074,.101),(base,.084)):
        g.box(m,tint,(0,.74,z),(.075,1.255,w))
    for s in (-1,1):
        # Hinges on the approach side, continuous compression gasket,
        # a stainless kick plate and the actual two-sided pull.
        g.box(20,Alloy,(s*.036,.74,.179),(.012,1.251,.119))
        for y in (.125,1.355):g.box(26,Black,(s*.018,y,(2.389+base)/2),(.02,.017,2.308-base))
        for z in (.948,1.445):tube(g,9,Alloy,(s*.043,1.302,z),(s*.129,1.302,z),.017)
        tube(g,9,Alloy,(s*.119,1.302,.894),(s*.119,1.302,1.501),.021,10)
        g.box(20,Alloy,(s*.048,1.41,1.053),(.019,.081,.164))
        g.box(26,Ink,(s*.062,1.41,1.063),(.008,.016,.034))
        for z,h in ((base+.049,.023),(2.352,.019)):
            g.box(9,Alloy,(s*.027,.74,z),(.018,1.228,h))
    for z in (.256,1.23,2.231):
        tube(g,9,zinc,(.043,.011,z-.067),(.043,.011,z+.067),.023)
        g.box(9,Alloy,(.048,.045,z),(.015,.068,.098))
    if police or wood:
        g.box(m,tint,(0,.74,(base+.093)*.5),(.053,1.256,base-.096))
        if wood:
            for y in (.433,1.047):
                for s in (-1,1):g.box(6,Oak,(s*.029,y,.519),(.022,.554,.622))
        else:g.box(20,Paper,(.027,.74,.47),(.009,1.256,.116))
    else:
        g.box(20,Graphite,(0,.74,.149),(.048,1.251,.105))
    # Single glazing within a deeply seated black rubber gasket.
    g.face(18,Glass,[(0,y,z) for y,z in ((.109,base+.035),(1.371,base+.035),(1.371,2.37),(.109,2.37))],normal=(1,0,0))
    for z,h in [(1.168,.063),(1.247,.031)]:
        g.box(20,Paper if z<1.2 else tint,(0,.739,z),(.009,1.216,h))
    g.box(20,Graphite,(-.073,.351,2.386),(.082,.392,.084))
    g.beam(20,Alloy,(-.102,.322,2.431),(-.181,.092,2.455),.022,.022)
    return r

def entry(r,w,kind,urban,recess):
    a,b=r.fixed,r.close
    paint=frames[kind]
    police=kind in ('station','post')
    y=-3.6+recess
    # The ground-storey piers and head extend to the rear face of the frame.
    # The passage remains 1.50 m wide with the leaf open.
    for s in (-1,1):
        a.box(0,stone,(s*1.011,-3.6+recess*.5,1.349),(.289,.395+recess,2.698))
        a.box(20,paint,(s*.822,y,1.274),(.149,.224,2.548))
        a.box(9,zinc,(s*.759,y+.068,1.242),(.036,.056,2.484))
        b.box(9,Alloy,(s*.887,y-.13,1.284),(.041,.031,2.552))
        b.box(20,paint,(s*1.009,-3.803,1.258),(.27,.031,2.5))
        a.box(0,Cement,(s*1.022,-3.833,.155),(.325,.144,.31))
    a.box(3,white,(0,-3.6+recess*.5,2.976),(2.298,.392+recess,.752))
    a.box(20,paint,(0,y,2.565),(1.812,.228,.123))
    # A brushed metal threshold bridges the joint to the drained landing.
    b.box(9,zinc,(0,y-.07,.0065),(1.537,.422,.013))
    for i in (-1,0,1):
        b.box(26,Graphite,(0,y-.201+i*.023,.015),(1.476,.012,.005))
    b.box(40,Ink,(0,y+.762,.009),(1.633,1.048,.016))
    if police:
        a.box(20,paint,(0,-4.011,2.972),(2*w+.22,.588,.777))
        for s in (-1,1):
            a.box(20,paint,(s*(w-.294),-3.854,1.373),(.623,.5,2.746))
            a.box(0,Cement,(s*(w-.294),-3.896,.153),(.662,.566,.306))
            for z in (1.041,1.247):b.box(20,Paper,(s*(w-.294),-4.109,z),(.621,.027,.083))
        # A call point, speaker slots and a pass reader at hand height.
        b.box(20,Graphite,(1.037,-3.865,1.402),(.193,.082,.419))
        b.box(26,Black,(1.037,-3.91,1.447),(.161,.02,.236))
        for i in range(4):b.box(9,Alloy,(1.036,-3.925,1.331+i*.019),(.133,.009,.006))
        tube(b,9,Steel,(1.037,-3.901,1.264),(1.037,-3.93,1.264),.026)
        # Posts are outside the door sweep. The slot behind the fascia drains
        # into the return at the right corner of the canopy.
        width=4.636 if urban else 3.854
        a.box(20,paint,(0,-4.606,2.653),(width,2.149,.132))
        a.box(20,Paper,(0,-4.716,2.587),(width-.139,1.821,.034))
        for s in (-1,1):
            b.box(12,Paper,(s*1.121,-4.921,2.562),(1.027,.123,.018))
            b.beam(20,Steel,(s*(width*.5-.145),-3.953,3.269),
                   (s*(width*.5-.145),-5.609,2.735),.039,.039)
            b.box(9,zinc,(s*(width*.5-.096),-4.73,2.763),(.069,1.881,.112))
        b.box(9,zinc,(0,-5.681,2.709),(width+.033,.041,.128))
    else:
        a.box(20,paint,(0,-4.009,2.996),(2*w-.357,.591,.776))
        shop=kind not in ('flat','garage')
        if shop:
            for s in (-1,1):
                x=s*(w*.5+.54)
                u=(w-1.35)*.5
                a.face(34,paint,[(x+q*u,v,z) for q,v,z in [(-1,-4.261,2.656),(-1,-5.032,2.402),(1,-5.032,2.402),(1,-4.261,2.656)]],normal=(0,-.314,.949))
                b.box(34,paint,(x,-5.04,2.354),(2*u,.035,.121))
                for k in [-1,1]:
                    b.beam(20,zinc,(x+k*(u-.076),-3.942,2.2),(x+k*(u-.076),-5.017,2.391),.034,.04)
        a.box(20,paint,(0,-4.256,2.583),(2.474,1.26,.098))
        b.box(12,Paper,(.093,-4.52,2.522),(1.177,.171,.027))
    # The address plaque itself is shared with the source district data.
    for x in [-1.677,1.677]:
        b.box(20,Graphite,(x,-4.233,3.402),(.053,.603,.084))
        b.box(12,Paper,(x,-4.494,3.348),(.473,.113,.025))

def upper(r,w,kind,n):
    g,b=r.fixed,r.close
    police=kind=='station'
    home=kind=='flat'
    paint=frames[kind]
    # Staff offices have a controlled row of lights over the service floor.
    # Housing has a real recessed drying balcony and a separate door bay.
    edge=-3.282 if police else -3.017 if home else -3.395
    top=3.494
    for floor in range(n):
        z=3.51+floor*2.955
        top=z+2.955
        wall=Bone if home else Paper if police else Cement
        if police:
            from sentry import administration
            administration(r,w,z,edge,floor)
        g.box(1 if home else 3,wall,(0,3.56,z+1.47),(2*w,.325,2.94))
        for s in [-1,1]:
            g.box(3,wall,(s*(w-.097),(edge+3.623)*.5,z+1.471),(.289,3.623-edge,2.942))
            if police:
                g.box(20,Blue,(s*(w-.28),edge-.184,z+1.466),(.557,.61,2.939))
            if home:
                g.box(3,wall,(s*(w-.14),-3.546,z+1.466),(.35,1.234,2.932))
        count=4 if police else 3
        width=(2*w-(1.118 if police else .417))/count
        for k in range(count):
            x=(k-(count-1)*.5)*width
            low=.056 if home and k==1 else .781
            window(g,b,x,edge,z+low,width-.319,2.399-low,3,wall,z,top)
            for s in (-1,1):g.box(3,wall,(x+s*(width*.5-.079),edge,z+1.474),(.159,.366,2.948))
            # Curtains and a modest interior depth rather than a view through
            # the empty ends of the building. Constrain each blind to its reveal.
            length=.586 if k in (0,count-1) and floor==0 else 1.441 if home else .947
            b.box(34,Canvas,(x,edge+.108,z+2.384-length*.5),(width-.449,.026,length))
            b.box(20,Alloy,(x,edge+.108,z+2.384-length),(width-.416,.051,.039))
            if police:
                b.box(20,Paper,(x,edge+1.033,z+2.638),(width-.49,.329,.081))
                b.box(12,Paper,(x,edge+1.033,z+2.58),(width-.71,.281,.033))
        if home:
            g.box(0,Cement,(0,-3.554,z),(2*w+.217,1.523,.146))
            for s in (-1,1):
                g.box(20,iron,(s*(w-.1),-3.822,z+.554),(.049,.857,1.108))
            for x in np.linspace(-w+.083,w-.083,27):
                g.box(20,iron,(x,-4.241,z+.565),(.037,.037,1.121),omit=(3,-3))
            for h in (.149,1.128):g.box(20,iron,(0,-4.241,z+h),(2*w-.116,.073,.067))
        g.box(0,Cement,(0,.09,top),(2*w+.365,7.466,.198))
        g.box(20,paint,(0,edge-.259,top-.032),(2*w+.186,.33,.241))
    for s in (-1,1):
        g.box(0,white,(s*(w-.099),0,top+.213),(.185,7.382,.502))
        g.box(0,white,(0,s*3.577,top+.213),(2*w-.098,.207,.502))
        b.box(20,Alloy,(0,s*3.577,top+.48),(2*w+.097,.291,.049))
    g.box(20,Alloy,(-w*.446,1.162,top+.663),(2.096,1.433,1.118))
    g.box(20,Graphite,(-w*.446,.426,top+.644),(1.885,.068,.816))
    for i in range(7):b.box(20,Powder,(-w*.446,.37,top+.293+i*.12),(1.815,.093,.045))
    if police:
        g.box(3,Paper,(2.638,1.284,top+1.113),(2.934,3.096,2.093))
        g.box(20,Blue,(2.638,1.284,top+2.184),(3.152,3.327,.142))
        tube(g,9,zinc,(2.895,.74,top+2.276),(2.895,.74,top+5.083),.037)
        for i in range(3):tube(g,9,zinc,(2.446,.74,top+4.048+i*.31),(3.321,.74,top+4.048+i*.31),.018)

def shell(kind,urban):
    r=Room()
    g,b=r.fixed,r.close
    police=kind in ('station','post')
    w=4.85 if urban else 4.15
    home=kind=='flat'
    shop=kind in ('shop','kitchen','bar','arcade','net')
    material=1 if home or kind in ('garage','kitchen') else 3
    tone=Paper if police else (.786,.704,.658) if home else Bone if shop else Cement
    recess=.459 if police else .319 if home else .229
    g.box(0,Cement,(0,-.087,-.652),(2*w+.301,7.688,1.304),omit=(-3,))
    # Threshold and sheltered porch have the same datum. Four shoulders
    # of the opening meet the wall; its lintel is entirely above the door.
    g.box(material,tone,(0,3.539,1.694),(2*w,.304,3.388))
    g.box(0,Paper,(0,.049,3.423),(2*w+.442,7.615,.175))
    sill=.436 if shop else .967 if police else 1.035 if home else 1.486
    for s in (-1,1):
        g.box(material,tone,(s*(w-.072),.0,1.678),(.289,7.243,3.356))
        g.box(0,Cement,(s*(w-.072),.0,.166),(.359,7.457,.332))
        g.box(material,tone,(s*(w-.238),-3.564,1.685),(.616,.392,3.37))
        x0,x1=1.149,w-.522
        window(g,b,s*(x1+x0)*.5,-3.456,sill,x1-x0,2.591-sill,material,tone,0.,3.367)
        g.box(0,Cement,(s*(x1+x0)*.5,-3.645,sill-.034),(x1-x0+.078,.481,.068))
        for x in (x0+.023,x1-.023):
            b.box(20,frames[kind],(s*x,-3.603,(sill+2.589)*.5),(.058,.114,2.592-sill))
        if police:
            # Frost the lower portion of the interview window, leave daylight above.
            b.box(34,Paper,(s*(x1+x0)*.5,-3.428,1.241),(x1-x0-.178,.021,.424))
            b.box(20,Blue,(s*(x1+x0)*.5,-3.413,1.524),(x1-x0-.173,.021,.046))
        tube(g,20,Powder,(s*(w+.114),2.568,.199),(s*(w+.114),2.568,3.628),.052)
        tube(b,20,zinc,(s*(w+.114),2.568,.204),(s*(w+.327),2.568,.045),.056)
    entry(r,w,kind,urban,recess)
    if urban and kind!='garage':upper(r,w,kind,2 if home or police else 1)
    else:
        truss(g,b,w+.129,3.734,3.571,1.893,material,tone)
        if police:
            tube(g,9,zinc,(w-.616,1.717,3.566),(w-.616,1.717,6.378),.038)
            for k in range(3):
                tube(g,9,zinc,(w-1.17,1.717,5.637+k*.273),(w-.087,1.717,5.637+k*.273),.019)
        if kind=='garage':
            # Overhead extraction duct and a rectilinear louvred exhaust.
            g.box(20,Alloy,(w-1.099,2.14,4.181),(.923,.825,2.268))
            g.box(20,Graphite,(w-1.099,2.14,5.633),(1.012,1.037,.673))
            for i in range(5):
                g.box(9,Alloy,(w-1.099,1.577,5.398+i*.117),(1.101,.134,.053))
    return r
