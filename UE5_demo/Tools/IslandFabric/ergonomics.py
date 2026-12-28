"""Shared office furniture, in metres. The user sits at -Y facing the +Y wall.
Hard contact surfaces stay on the solid page. Short-range fittings follow the
parent rigidly but are kept out of the capsule and bullet collision cooks.
"""
from fittings import *
from displays import keyboard

Graphite=(.074,.092,.116)
Black=(.027,.039,.053)
Alloy=(.45,.499,.535)
Powder=(.313,.366,.387)
Denim=(.115,.232,.326)
Khaki=(.429,.381,.216)
DarkCork=(.233,.16,.103)

def shell(g,m,col,loops,cap=True):
    # Loops run anticlockwise when viewed from above the part. The base and
    # mouth use opposite winding. Faces of the inclined parts are not coplanar.
    if cap:g.face(m,col,loops[0][::-1])
    for a,b in zip(loops,loops[1:]):
        assert len(a)==len(b)
        for j in range(len(a)):g.face(m,col,[a[j-1],a[j],b[j],b[j-1]])
    if cap:g.face(m,col,loops[-1])

def tube(g,m,col,a,b,r,n=8,end=True):
    mark=g.start(m)
    u=np.asarray(b,dtype=float)-a
    u/=np.linalg.norm(u)
    s=np.cross(u,[0,0,1] if abs(u[2])<.91 else [1,0,0])
    s/=np.linalg.norm(s)
    t=np.cross(u,s)
    pts=[r*(s*cos(phi)+t*sin(phi)) for phi in np.arange(n)*(2*pi/n)]
    shell(g,m,col,[np.array(pts)+a,np.array(pts)+b],end)
    g.curve(m,mark,.34)

def cord(g,path,r=.004,flex=False):
    # Parallel transport of the small cable cross-section around the bend.
    p=np.asarray(path)
    if flex:
        # A flexible lead eases into the tangent of the adjacent plug. A
        # corner left in contact with the table must not dip under its top.
        p=np.array([p[0]]+[pt for i in range(1,len(p)-1)
                    for pt in (.31*p[i-1]+.69*p[i],.69*p[i]+.31*p[i+1])]+[p[-1]])
    cs=np.gradient(p,axis=0)
    loops=[]
    axis=np.array([1.,0.,0.])
    for i,c in enumerate(cs):
        c=c/np.linalg.norm(c)
        if abs(np.dot(c,axis))>.995:axis=np.eye(3)[np.argmin(abs(c))]
        t=np.cross(c,axis)
        t/=np.linalg.norm(t)
        axis=np.cross(t,c)
        loops.append([p[i]+r*v for v in (axis,t,-axis,-t)])
    shell(g,26,Black,loops,False)

def lcd_panel(r,z,w,h,index):
    left=index%4*512
    top=index//4*288
    # Four-texel guards protect the edge light seals through the mip chain.
    uv=[((left+u)/2048.,(top+v)/2048.) for u,v in [(5,283),(507,283),(507,5),(5,5)]]
    r.close.face(39,white,[(-w/2,0,z-h/2),(w/2,0,z-h/2),(w/2,0,z+h/2),(-w/2,0,z+h/2)],
                 uv,(0,-1,0))

def monitor(r,index,scale=1.,light=False,on_arm=0):
    a,b=r.fixed,r.close
    paint=Powder if light else Graphite
    # The image faces the typist. The sliding column, pivot pin and VESA pad
    # are all behind it. Only a recessed bottom lip projects in front.
    w,h=.581*scale,.327*scale
    z=.363 if scale>=.99 else .332
    if not on_arm:
        # A die-cast wishbone foot carries the telescoping rail. The clear
        # space around the neck takes the return from the video connector.
        for s in (-1,1):
            ribs=[]
            for x,y,t,rib_h in [(.154,-.064,.019,.012),(.105,.031,.024,.021),(.052,.091,.036,.034),(.004,.133,.042,.049)]:
                ribs.append([(x*s+u*t,y,z) for u,z in [(-1,.002),(-.78,rib_h),(.78,rib_h),(1,.002)]])
            shell(a,20,paint,ribs)
            b.box(26,Black,(.145*s,-.049,.002),(.032,.029,.004))
            a.beam(20,paint,(.035*s,.098,.02),(.032*s,.141,.181),.021,.038,(1,0,0))
        a.box(20,paint,(0,.147,.175),(.085,.04,.077))
        a.box(9,Alloy,(0,.131,.272),(.045,.029,.194))
        b.box(26,Black,(0,.156,.234),(.028,.013,.098))
    tube(b,9,Steel,(-.047,.11,z),(.047,.11,z),.025)
    a.box(20,paint,(0,.076,z),(.103,.071,.094))
    b.box(20,Black,(0,.053,z),(.146,.02,.128))
    # Rear electronics taper to a separate, slimmer display panel.
    a.box(26,Graphite,(0,.011,z-.003),(w+.022,.021,h+.033))
    loops=[]
    for depth,width,height,dz in [(.057,w*.506,.131,-.017),(.039,w*.683,.206,-.012),(.021,w*.925,h*.832,0)]:
        loops.append([(x*width*.5,depth,z+dz+y*height*.5) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    shell(a,26,paint,loops)
    for s in (-1,1):
        b.box(26,Black,(s*(w+.011)*.5,-.002,z),(.011,.009,h+.014))
        b.box(26,Black,(0,-.002,z+s*(h+.007)*.5),(w,.01,.009))
    b.box(26,paint,(0,-.001,z-h*.5-.014),(w+.021,.017,.018))
    # LED, physical switch bank and two banks of rear outlet louvers.
    b.box(12,(.044,.189,.153),(w*.44,-.0103,z-h*.5-.014),(.007,.002,.003))
    for j in range(4):b.box(26,Black,(w*.331+j*.012,.007,z-h*.5-.024),(.008,.007,.004))
    for s in (-1,1):
        for j in range(5):
            b.box(26,Black,(s*w*.301,.039,z+.011+j*.011),(.078,.007,.005),omit=(-2,))
    # Backing visible when the short-range emissive image is streamed out.
    a.face(26,(.028,.059,.074),[(-w/2,0,z-h/2),(w/2,0,z-h/2),(w/2,0,z+h/2),(-w/2,0,z+h/2)],normal=(0,-1,0))
    lcd_panel(r.at(0,-.003),z,w,h,index)
    # The lead enters the hinged raceway behind the machine, with enough
    # slack between the socket and guide to raise the screen.
    if not on_arm:
        cord(b,[(-.071,.053,z-.069),(-.062,.104,z-.123),(-.047,.082,.138),
                (.003,.093,.1),(.012,.155,.084),(.024,.193,.046),(.024,.22,-.019)],flex=True)
    b.box(26,Black,(-.071*(on_arm or 1),.053,z-.056),(.026,.021,.044))

def twin_mount(r):
    # Grommet clamp at the rear notch, one common riser and two independent
    # parallelogram arms. Centres of the trunnions follow the actual panel yaw.
    a,d=r.fixed,r.close
    lathe(a,20,Powder,(0.,.272,0.),[(.063,0),(.061,.021),(.029,.034),(.023,.043),(.023,.267),(.019,.272),(0,.272)],12)
    d.box(20,Graphite,(0.,.292,-.046),(.11,.103,.019))
    d.box(20,Powder,(0.,.33,-.022),(.061,.012,.067))
    for s in (-1,1):
        # Stagger the two root clevises to avoid colliding when folding.
        z=.174+.029*s
        lathe(d,20,Graphite,(0.,.272,z-.022),[(.032,0),(.032,.044),(.024,.047)],10)
        p=(0.,.272,z)
        e=(s*.145,.341,z)
        h=(s*(.264+.11*sin(.276)),.123+.11*cos(.276),.332)
        a.beam(20,Alloy,p,e,.037,.039,(0,0,1))
        for x,y,w in (e,h):
            tube(d,20,Graphite,(x,y,w-.036),(x,y,w+.038),.026)
            tube(d,9,Alloy,(x,y,w+.035),(x,y,w+.042),.017)
        for sign in (-1,1):
            rise=np.array([0.,0.,.022*sign])
            a.beam(20,Powder,e+rise,h+rise,.015,.035,(0,0,1))
        tube(d,9,Steel,e,h,.007,6)
        cord(d,[(s*.21,.193,.268),(s*.204,.249,.274),(s*.241,.294,.29),
                (e[0],e[1]+.008,z-.023),(.042*s,.299,z-.043),(.033*s,.308,.056),
                (.041*s,.331,.026),(.044*s,.34,-.02)],.005,True)

def keys(r):
    # A full tenkeyless case with staggered key rows, slope and separate navigation group.
    a,d=r.fixed,r.close
    edge=[(-.187,-.068),(.187,-.068),(.187,.068),(-.187,.068)]
    def height(y):return .012+.079*(y+.069)
    shell(a,26,Graphite,[[(x,y,.001) for x,y in edge],[(x,y,height(y)) for x,y in edge]])
    d.box(26,Black,(-.021,0,.018),(.303,.121,.009),[(1,0,0),(0,.9969,.0788),(0,-.0788,.9969)],omit=(-3,))
    def cap(x,y,w,mark):
        h=height(y)
        def pts(ex,ey,z):
            return [(x+s*ex,y+t*ey,h+z+t*.0008) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        base=pts(w*.5-.0006,.00896,.0018)
        top=pts(w*.5-.0022,.0074,.0105)
        shell(d,26,Graphite,[base,top],False)
        if mark is None:
            d.face(26,Ink,top)
        else:
            u,v=mark
            d.face(39,white,top,[((u+i)/2048,(v+j)/2048) for i,j in [(5,47),(111,47),(111,3),(5,3)]])
    for row,j,c,w,label in keyboard():
        # The legends are upside down on the source sheet relative to +Y.
        y=(row-2.5)*.019+(.004 if row==5 else -.002)
        cap(-.022+c*.019,y,w*.019,(j*116,1736+row*50))
    for j in range(3):
        for k in range(2):cap(.146+.019*j,.016+k*.019,.019,None)
    for j in range(2):d.box(12,(.032,.152,.174),(.149+.014*j,.054,.024),(.008,.005,.002))
    # Power and pointer leads are routed on the desk datum by computer().

def pointer(r):
    d=r.close
    d.box(23,(.132,.159,.181),(0,0,.0014),(.198,.189,.0028),omit=(-3,))
    # Palm dome narrows at the buttons. A separate scroll wheel sits in the split.
    sections=[(-.058,.013,.013),(-.042,.033,.033),(-.014,.036,.048),(.017,.031,.039),(.052,.028,.024),(.062,.017,.017)]
    start=d.start(26)
    shell(d,26,Ink,[[(x*w,y,.004+h*z) for x,z in [(-.95,.06),(-1,.56),(-.68,.91),(.0,1.),(.68,.91),(1,.56),(.95,.06)]] for y,w,h in sections])
    d.curve(26,start,.42)
    tube(d,26,Black,(-.005,.028,.036),(.005,.028,.036),.009)
    d.beam(26,Black,(0,.024,.042),(0,.058,.025),.002,.003,(1,0,0))

def computer(r,level,index=0,dual=False):
    # 27-inch flat panel, hinged rear stand and three input/monitor leads.
    work=r.at(z=level)
    if dual:
        for s in (-1,1):monitor(work.at(.264*s,.123,-.276*s),(index+(0 if s<0 else 1))%24,.874,True,s)
        twin_mount(work)
    else:monitor(work.at(-.023,.137),index%24,1.,index in (4,7,11,17))
    keys(work.at(-.037,-.168,-.033))
    pointer(work.at(.27,-.128,.082))
    b=work.close
    # The keyboard and mouse share the rear slot. Route both beside the clamp.
    start=[(.074,-.116,.014),(.081,-.089,.007)]
    mouse=[(.265,-.073,.015),(.261,-.046,.009),(.242,-.016,.006)]
    if dual:
        cord(b,start+[(.055,-.047,.005),(.02,.018,.005),(.048,.126,.005),
                      (.103,.229,.005),(.074,.338,.005),(.075,.348,-.025)],flex=True)
        cord(b,mouse+[(.187,.002,.005),(.127,.026,.005),(.118,.102,.005),
                      (.14,.217,.005),(.107,.337,.005),(.102,.349,-.026)],flex=True)
    else:
        cord(b,start+[(.111,-.05,.005),(.159,.011,.005),(.181,.083,.005),
                      (.171,.177,.005),(.115,.247,.005),(.093,.337,.005),(.09,.349,-.028)],flex=True)
        cord(b,mouse+[(.21,.024,.005),(.197,.142,.005),(.17,.222,.005),
                      (.151,.276,.005),(.137,.337,.005),(.133,.349,-.025)],flex=True)
    b.box(26,Black,(.094,.338,-.011),(.147,.038,.021))

def task_seat(r,colour,head=False):
    a,b=r.fixed,r.close
    # Centre column, pneumatic ram and separate under-seat tilt mechanism.
    lathe(a,20,Graphite,(0,0,0),[(.064,.092),(.089,.107),(.081,.153),(.054,.169),(.054,.237),(.043,.254)],10)
    tube(a,9,Steel,(0.,0.,.229),(0.,0.,.331),.032)
    a.box(20,Graphite,(0.,-.009,.34),(.191,.227,.077))
    b.beam(20,Alloy,(.034,0,.321),(.209,.055,.332),.013,.014)
    b.box(26,Black,(.233,.063,.331),(.091,.047,.024))
    # Scalloped star base with its five arms curving out from the centre hub.
    for i in range(5):
        cut=r.at(yaw=i*pi*.4)
        profiles=[]
        for x,w,top,bottom in [(.051,.044,.157,.103),(.132,.039,.126,.081),(.236,.03,.106,.069),(.301,.021,.103,.079)]:
            profiles.append([(x,-w,bottom),(x,w,bottom),(x,.77*w,top),(x,-.77*w,top)])
        shell(cut.fixed,20,Alloy if head else Graphite,profiles)
        swivel=cut.at(.286,0,.24 if i%2==0 else -.51)
        tube(swivel.close,9,Steel,(0.,0.,.044),(0.,0.,.097),.011)
        # Each double roller turns on a transverse axle set back from the swivel.
        swivel.close.beam(26,Black,(0,0,.073),(-.019,0,.036),.018,.022)
        for s in (-1,1):
            y=.014*s
            tube(swivel.close,26,Black,(-.019,y-.009,.035),(-.019,y+.009,.035),.034)
    # Saddle with a shallow dish and waterfall front, pressed into a distinct cradle.
    def pan(w,front,rise,at):
        return [(x*w,front+y,rise+z) for x,y,z in [
            (-.97,-.001,-.066),(-1.,0.,-.018),(-.88,0.,.007),
            (-.63,0.,.006),(0.,0.,at),(.63,0.,.006),(.88,0.,.007),
            (1.,0.,-.018),(.97,-.001,-.066),(.55,0.,-.081),(-.55,0.,-.081)]]
    edge=[(.204,-.225,.477,-.014),(.246,-.158,.487,-.015),(.257,-.04,.483,-.032),(.263,.16,.477,-.015),(.25,.218,.469,-.004),(.207,.249,.451,-.006)]
    # Convex webs bridge the cushion back and its lower shell.
    mark=a.start(23)
    shell(a,23,colour,[pan(*seq) for seq in edge])
    a.curve(23,mark,.32)
    shell(a,26,Graphite,[[(x*w,y,z+u) for x,u in [(-1,.014),(1,.014),(.69,-.014),(-.69,-.014)]]
                        for w,y,z in [(.159,-.21,.399),(.227,-.132,.39),(.218,.107,.386),(.168,.214,.374)]])
    # A bowed mesh back wraps the ribs above a forward lumbar cam. The cutouts
    # under the shoulder hoop allow the seat to articulate independently.
    contour=[(.509,-.236,.177),(.587,-.214,.22),(.669,-.216,.232),
             (.778,-.261,.222),(.945,-.303,.255),(1.043,-.314,.227),(1.081,-.321,.162)]
    spans=(-1.,-.8,-.44,0.,.44,.8,1.)
    def back(row,t):
        z,y,w=row
        return (t*w,y+.058*t*t,z-(.014*t*t if z>1.05 else 0))
    mark=a.start(43)
    for bottom,top in zip(contour,contour[1:]):
        for left,right in zip(spans,spans[1:]):
            points=[back(bottom,left),back(top,left),back(top,right),back(bottom,right)]
            a.face(43,colour,points,[(x,z) for x,_,z in points])
    a.curve(43,mark)
    for s in (-1,1):
        rib=[back(row,s) for row in contour]
        a.rail(26,Graphite,rib,[(-.017,-.016),(.017,-.016),(.017,.016),(-.017,.016),(-.017,-.016)],(1,0,0))
        b.beam(20,Black,(0,-.307,.617),(s*.195,-.237,.792),.036,.028,(0,1,0))
        # The forearm support is on a telescoping stem bolted under the pan.
        a.beam(20,Graphite,(s*.126,-.059,.363),(s*.288,-.051,.417),.041,.058)
        a.box(26,Black,(s*.287,-.049,.489),(.044,.078,.159))
        b.box(9,Steel,(s*.287,-.051,.603),(.033,.053,.114))
        b.box(26,Graphite,(s*.286,-.025,.655),(.048,.186,.033))
        padded(b,Ink,(s*.286,-.017,.681),(.076,.278,.044),.002)
    for edge in (contour[0],contour[-1]):
        b.rail(26,Graphite,[back(edge,t) for t in spans],[(-.016,-.012),(.014,-.012),(.014,.012),(-.016,.012),(-.016,-.012)])
    a.rail(20,Graphite,[(0,-.054,.331),(0,-.223,.354),(0,-.321,.466),(0,-.307,.627)],
           [(-.045,-.018),(.045,-.018),(.045,.018),(-.045,.018),(-.045,-.018)],(1,0,0))
    b.box(20,Powder,(0.,-.274,.637),(.329,.035,.057))
    for s in (-1,1):b.beam(26,Black,(s*.14,-.268,.633),(s*.215,-.183,.623),.037,.031)
    if head:
        b.box(20,Graphite,(0,-.35,1.098),(.058,.045,.21))
        padded(a,colour,(0,-.305,1.183),(.34,.157,.164),.014,.14)

def worktop(r,width=1.428,sit=True):
    """Work surface with a radiused keyboard recess and a rear cable cut-out.
    Concave faces are built as a strip of aligned sections instead of triangle fans.
    """
    a,d=r.fixed,r.close
    x0=width*.5
    h=.757 if sit else 1.038
    z=h-.034
    xs=[-x0,-x0+.028,-.474,-.378,-.201,0,.201,.378,.474,x0-.028,x0]
    edges=[-.342,-.383,-.383,-.364,-.341,-.338,-.341,-.364,-.383,-.383,-.342]
    back=[.375,.375,.375,.375,.312,.312,.312,.375,.375,.375,.375]
    for j in range(1,len(xs)):
        i=j-1
        outline=[(xs[i],edges[i]),(xs[j],edges[j]),(xs[j],back[j]),(xs[i],back[i])]
        for level,sign in [(h,1),(z,-1)]:
            # The whole top is one veneered substrate. Every strip across
            # the cable notch samples the same continuous longitudinal grain.
            a.face(42,Ash,[(x,y,level) for x,y in outline],outline,normal=(0,0,sign))
        for k in ([0,2]+([3] if i==0 else [])+([1] if j==len(xs)-1 else [])):
            x,y=outline[k];u,v=outline[(k+1)%4]
            a.face(4,Oak,[(x,y,z),(u,v,z),(u,v,h),(x,y,h)],
                   [(x+y,z),(u+v,z),(u+v,h),(x+y,h)])
    for s in [-1,1]:
        x=s*(x0-.105)
        # Bolted cantilever foot, extending rectangular post and transverse bracket.
        a.box(20,Powder,(x,.014,.051),(.084,.681,.048))
        for t in (-1,1):
            lathe(d,26,Black,(x,.014+.286*t,0),[(.031,.002),(.031,.018),(.012,.02),(.012,.035)],8)
        a.box(20,Powder,(x,.039,.299),(.083,.098,.47))
        a.box(20,Steel,(x,.039,(.507+z)/2),(.061,.077,z-.507))
        a.box(26,Black,(x,.039,.534),(.079,.091,.013))
        a.box(20,Powder,(x,.034,z-.028),(.093,.608,.054))
        for y in (-.185,.251):
            d.beam(20,Powder,(x,.036,z-.144),(x,y,z-.046),.052,.027,(1,0,0))
            tube(d,9,Steel,(x-.051,y,z-.031),(x+.051,y,z-.031),.009,6)
        d.box(20,Graphite,(0,s*.115,z-.029),(width-.224,.042,.054))
    # Bent sheet-tray, risers, power distribution and top cable flap.
    d.box(20,Graphite,(0,.289,z-.113),(width-.363,.137,.015))
    for s in [-1,1]:d.box(20,Powder,(s*.481,.288,z-.059),(.041,.131,.105))
    d.box(20,Powder,(0,.358,z-.085),(width-.363,.013,.065))
    d.box(26,Black,(0,.296,z-.076),(.606,.061,.053))
    for j in range(4):d.box(20,Steel,(-.223+.116*j,.264,z-.073),(.063,.012,.027))
    d.box(20,Alloy,(0,.338,h-.006),(.417,.039,.011))
    d.box(26,Graphite,(x0-.249,-.337,z-.024),(.137,.057,.045))
    d.box(26,Black,(x0-.249,-.368,z-.024),(.087,.011,.024))
    return h

def chassis(r):
    # Vent slots are in the removable front panel. Leave the bottom intake off the felt.
    g,b=r.fixed,r.close
    x,y=-.461,.107
    g.box(20,Graphite,(x,y,.343),(.173,.361,.374))
    for s in (-1,1):b.box(20,Alloy,(x+.088*s,y,.433),(.012,.348,.579))
    b.box(20,Powder,(x,y,.147),(.203,.391,.022))
    b.box(26,Black,(x,y-.189,.347),(.151,.019,.354))
    for i in range(11):
        b.box(26,Powder,(x,y-.201,.207+i*.014),(.14,.007,.006),omit=(2,))
    for j in (-1,1):
        b.box(9,Alloy,(x+j*.026,y-.201,.419),(.023,.006,.012))
        b.box(26,Black,(x+j*.026,y-.205,.419),(.019,.004,.008))
    tube(b,20,Steel,(x+.032,y-.2,.486),(x+.032,y-.21,.486),.012)
    cord(b,[(x,y+.18,.292),(x+.024,.354,.23),(-.32,.35,.326),(-.305,.333,.534),(-.19,.29,.632)],.006)

def island_table(r,style=0,one=False):
    """A two or four person serviced bank. The partition clips onto the cable spine."""
    g,b=r.fixed,r.close
    n=1 if one else 2
    width=1.443*n
    h=.757
    for s in (-1,1):
        for j in range(n):
            x=(j-(n-1)*.5)*1.443
            station=r.at(x,s*.419,pi if s==1 else 0)
            top=worktop(station)
            slot=2*j+(s>0)
            active=([8,1,7,19],[10,0,2,12],[11,23,14,6])[style]
            computer(station,top,active[slot],style==0 and slot in (0,3))
            if style==0 or slot==2:chassis(station)
            if slot==0:
                seat=station.at(-.057,-.804,-.175)
            else:
                # Elbows at the fore-edge. Leave the visitor-side chair free.
                job='drawing' if style==0 and slot==3 else 'mouse' if slot==2 else 'type'
                seat=station.at(-.012,-.663)
                seat.post(job,1 if slot==2 else 0)
            task_seat(seat,[Felt,Denim,Khaki][style],style==2 and j==0)
            if slot==1:book(station.close,-.481,-.017,top,Clay,.186,.247,.026)
            if slot in (1,2):mug(station.close,.534,-.174,top,Bone)
            if slot==3:tasklight(station.close,-.573,.167,top,Powder)
    for x in [-width*.422,width*.422]:
        b.box(20,Alloy,(x,0,.831),(.035,.094,.321))
        b.box(20,Powder,(x,0,h-.041),(.035,.334,.071))
    if style==2:
        g.box(23,Denim,(0,0,.983),(width-.013,.046,.48))
        b.box(9,zinc,(0,0,1.235),(width,.049,.022))
    else:
        # A slim common conduit leaves an open sight line between paired desks.
        g.box(20,Graphite,(0,0,.724),(width-.018,.072,.151))
        b.box(20,Powder,(0,0,.81),(width-.017,.078,.024))
