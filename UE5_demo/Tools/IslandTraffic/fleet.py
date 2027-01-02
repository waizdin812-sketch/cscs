"""Original modular street fleet. X points to the bonnet, Y to passenger side.

The shell stops at the wheel wells and door opening. Wheels and the driver's
leaf have their own datums. Far versions keep the proportions, silhouette
and windows and omit parts that cannot be seen from the road.
"""
from math import pi,sin,cos,atan2
from pathlib import Path
from dataclasses import dataclass
import sys,struct,zlib,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'IslandFabric'))
from mesh import Mesh

paint=(.117,.239,.316)
rubber=(.018,.023,.029)
seam=(.006,.009,.013)
cab=(.087,.09,.103)
silver=(.432,.506,.521)
rib=(.138,.168,.183)
ivory=(.732,.769,.664)
glass=(.074,.171,.226)
red=(.644,.024,.014)
amber=(1.,.272,.026)
white=(.86,.942,.99)
black=(.018,.022,.03)

@dataclass
class Design:
    shape:str
    nose:float
    tail:float
    track:float
    front:float
    rear:float
    tyre:float
    shoulder:float
    top:float
    screen:float
    header:float
    back:float
    deck:float
    doors:int=4

types=[
    Design('Saloon',2.343,2.387,.904,1.388,-1.396,.338,.912,1.463,1.043,.314,-1.018,-1.74),
    Design('Estate',2.312,2.465,.921,1.408,-1.438,.351,.943,1.559,1.031,.354,-1.817,-2.214),
    Design('Panel',2.161,2.721,.967,1.412,-1.517,.362,1.014,2.028,1.207,.522,-2.456,-2.57,2),
    Design('Taxi',2.357,2.311,.922,1.406,-1.352,.342,.967,1.526,1.118,.347,-1.129,-1.778),
    Design('Hatch',1.982,2.073,.864,1.291,-1.238,.309,.946,1.498,1.032,.291,-1.452,-1.914),
    Design('Pickup',2.426,2.77,.994,1.487,-1.66,.385,1.128,1.808,1.142,.53,-.722,-.803,2),
    Design('Chiller',2.254,2.714,.986,1.428,-1.589,.381,1.069,2.017,1.207,.684,-.659,-.740,2),
    Design('Shuttle',2.247,2.648,.951,1.402,-1.413,.372,1.028,1.883,1.205,.597,-2.183,-2.497)
]

def polygon(g,m,c,row,face):
    g.face(m,c,np.array(row),normal=face)

def tube(g,m,c,A,B,r,n=8):
    a,b=np.asarray(A),np.asarray(B)
    t=b-a;t=t/np.linalg.norm(t)
    x=np.eye(3)[np.argmin(abs(t))]
    u=np.cross(x,t);u=u/np.linalg.norm(u)
    v=np.cross(t,u)
    arc=[r*(cos(2*pi*i/n)*u+sin(2*pi*i/n)*v) for i in range(n)]
    base=g.start(m)
    for lo,hi in zip(arc[-1:]+arc[:-1],arc):
        polygon(g,m,c,[a+lo,a+hi,b+hi,b+lo],lo+hi)
    g.curve(m,base)
    polygon(g,m,c,[b+p for p in arc],t)
    polygon(g,m,c,[a+p for p in arc],-t)

def axle(g,m,c,rings,n):
    # Tyre section and bead seats on the +Y side of the axle.
    base=g.start(m)
    a=np.arange(n)*2*pi/n
    for (r,d),(q,e) in zip(rings,rings[1:]):
        for j in range(n):
            k=j-1
            x=(cos(a[k])+cos(a[j]))*.5;z=(sin(a[k])+sin(a[j]))*.5
            polygon(g,m,c,[(r*cos(a[k]),d,r*sin(a[k])),(r*cos(a[j]),d,r*sin(a[j])),
                           (q*cos(a[j]),e,q*sin(a[j])),(q*cos(a[k]),e,q*sin(a[k]))],
                    ((e-d)*x,r-q,(e-d)*z))
    g.curve(m,base,.59)

def wheel(spec,lo):
    g=Mesh()
    r=spec.tyre
    w=r*.327
    rim=r*.641
    if lo:
        axle(g,9,rubber,[(r*.58,-w),(r,-w),(r,w),(r*.58,w)],11)
        polygon(g,9,silver,[(rim*cos(a*pi/5),w,rim*sin(a*pi/5)) for a in range(10)],(0,1,0))
        return g
    axle(g,9,rubber,[(rim,-w),(r*.889,-w*1.044),(r*.982,-w*.918),(r,-w*.65),
                    (r,w*.65),(r*.982,w*.891),(r*.854,w*1.021),(rim,w*.995)],24)
    for edge in [-.51,.0,.51]:
        axle(g,9,seam,[(r+.0011,w*edge-.006),(r+.0011,w*edge+.006)],24)
    # A machined lip with separate spokes, hub, lugs and ventilated disc.
    axle(g,9,silver,[(rim*.937,w*.794),(rim*1.034,w*.985),(rim*1.004,w*1.035),(rim*.92,w*.992)],22)
    tube(g,9,rib,(0,-w,0),(0,w*.409,0),rim*.934,20)
    tube(g,9,silver,(0,w*.42,0),(0,w*.904,0),rim*.348,14)
    tube(g,9,seam,(0,w*.908,0),(0,w*.968,0),rim*.134,10)
    for j in range(5):
        a=j*pi*.4
        u=np.array([cos(a),0.,sin(a)])
        t=np.array([-sin(a),0.,cos(a)])
        at=u*rim*.236
        tube(g,9,cab,at+[0,w*.9,0],at+[0,w*.97,0],rim*.039,5)
        for sign in (-1,1):
            p=at+[0,w*.836,0]
            q=u*rim*.959+t*rim*sign*.235+[0,w*.966,0]
            g.beam(9,silver,p,q,.027,.024)
    return g

def stamped(g,m,c,stations):
    """Closed section on an X spline, bottom to shoulder to crowned top."""
    start=g.start(m)
    rings=[]
    for x,half,base,cap in stations:
        d=cap-base
        section=[(-.85,0.),(.85,0.),(.97,.168),(1.,.715),(.938,.915),(.738,.967),
                 (.31,1.),(-.31,1.),(-.738,.967),(-.938,.915),(-1.,.715),(-.97,.168)]
        rings.append([(x,y*half,base+d*z) for y,z in section])
    for row,nxt in zip(rings,rings[1:]):
        for j in range(len(row)):
            a,b=row[j-1],row[j]
            norm=np.cross(np.subtract(b,a),[1.,0.,0.])
            polygon(g,m,c,[a,b,nxt[j],nxt[j-1]],norm)
    g.curve(m,start,.71)
    polygon(g,m,c,rings[0],(-1,0,0))
    polygon(g,m,c,rings[-1],(1,0,0))

def lamps(s,g,part,lo):
    # Recessed optics follow the tapered corners. Flashers and the brake
    # lamps live in separate sections so stationary cars do not glow.
    half=s.track
    for direction,x in [(1,s.nose),(-1,-s.tail)]:
        top=s.shoulder*(.712 if direction>0 else .812)
        for side in (-1,1):
            w=half*(.614 if direction>0 else .679)
            length=.377 if direction>0 else .284
            a=np.array([x,side*w,top])
            tint=white if direction>0 else red
            g.box(9,seam,a-(.023*direction,0,0),(.063,length+.041,.157))
            g.box(9,tint if direction<0 else silver,a+(direction*.013,0,0),(.022,length,.084))
            if not lo:
                for j in (0,1):
                    b=a+(direction*.026,side*(.096*j-.102),0.)
                    tube(g,9,rib,b-(.019*direction,0,0),b,.049,12)
                    tube(g,9,tint,b,b+(.004*direction,0,0),.039,12)
                lamp=part[3 if direction<0 else 4]
                lamp.box(12,tint,a+(direction*.029,0,.046),(.011,length*.91,.022))
                led=a+(direction*.029,side*.096,-.038)
                g.box(9,(.55,.144,.013),led,(.009,.081,.024))
                part[5 if side<0 else 6].box(12,amber,led+(.006*direction,0,0),(.007,.079,.022))
                if direction<0:part[7].box(12,ivory,a+(-.029,0.,-.046),(.008,.142,.024))
    # Recessed number plate and air intakes. The grille has gaps between
    # slats for the radiator and separate fog light housings below.
    for sign,x in [(1,s.nose),(-1,-s.tail)]:
        z=.446 if sign==1 else .485
        if sign==1:
            g.box(9,seam,(x+.007,0,z+.017),(.037,1.246,.278))
            if not lo:
                for h in (-.099,-.04,.035,.097):
                    g.box(9,rib,(x+.029,0,z+.023+h),(.039,1.197,.021),omit=(-1,))
        g.box(9,cab,(x+.048*sign,0,z),(.032,.49,.145))
        g.box(9,(.187,.385,.471),(x+.066*sign,0,z),(.009,.444,.118))
        if not lo:
            for side in (-1,1):
                g.box(9,seam,(x-.012*sign,side*.706,.314),(.051,.263,.078))
                g.box(9,rib,(x+.023*sign,side*.736,.32),(.031,.169,.022))

def shell(spec,lo,seat_rise=0.,finish=None):
    s=spec
    parts=[Mesh() for _ in range(8)]
    g=parts[0]
    door=parts[1] if not lo else g
    wheels=wheel(s,lo)
    w=s.track
    z=s.shoulder
    roof=s.top
    van=s.shape in ('Panel','Chiller','Shuttle')
    truck=s.shape in ('Pickup','Chiller')
    base=.241 if truck else .17
    hinge=.672 if s.shape!='Hatch' else .594
    seamx=-.566 if s.doors==2 else -.487
    if s.shape=='Chiller':hinge=.784
    lip=s.tyre+.061
    # Floor and inner tub. A split casing permits actual daylight through
    # the gap below the front and rear suspension.
    g.box(9,rubber,(0,0,base+.086),(s.nose+s.tail-1.51,w*1.365,.151))
    g.box(9,cab,((hinge+seamx)*.5,0.,base+.156),(hinge-seamx,2*w-.16,.037))
    # Bumper overhangs and radiator meet the ends of the apron panels.
    for x,end in [(s.nose,1),(-s.tail,-1)]:
        xs=[x-end*.524,x-end*.211,x-end*.031,x]
        widths=[w*.963,w*.957,w*.907,w*.838]
        if end<0:xs=xs[::-1];widths=widths[::-1]
        if finish is None or end<0:
            stamped(g,9,paint,[(x1,y,base+.014,z*.859) for x1,y in zip(xs,widths)])
        if finish is None:
            g.box(9,rubber,(x-end*.135,0.,base+.017),(.321,w*1.742,.106))
        else:
            finish.bumper(g,s,x,end,base,lo)
    if finish is not None:
        finish.bonnet(g,s,lo)
    else:
        stamped(g,9,paint,[(s.screen-.147,w*.931,z*.841,z+.027),
                            (s.front,w*.992,z*.751,z+.04),
                            (s.nose-.214,w*.943,z*.676,z-.043),(s.nose-.008,w*.864,z*.674,z-.139)])
    if not truck:
        stamped(g,9,paint,[(-s.tail+.006,w*.824,z*.66,z-.016),
                          (-s.tail+.226,w*.945,z*.719,z+.072),
                          (s.deck+.056,w*.952,z*.81,z+.071)])
    # Windscreen and header geometry varies independently of the bonnet.
    # Vans have taller glass and a shorter scuttle. Rear slopes depend on
    # luggage capacity, not on the paint scheme.
    shoulder=w*.956
    roofedge=w*(.881 if van else .803)
    win=19 if not lo else 9
    glasscolour=glass if not lo else (.041,.075,.104)
    def window(x0,x1,y0,y1,z0,z1,sign):
        slant=np.array([z1-z0,0.,x0-x1])*sign
        prev=None
        for y in ([-1.,-.59,.59,1.] if not lo else [-1.,1.]):
            bend=(1-y*y)*.042*sign
            row=[(x0+bend,y*y0,z0),(x1+bend*.63,y*y1,z1)]
            if prev:polygon(g,win,glasscolour,[prev[0],row[0],row[1],prev[1]],slant)
            prev=row
        for side in [-1.,1.]:
            p=np.array([x0,side*y0,z0])
            q=np.array([x1,side*y1,z1])
            if finish is None:
                tube(g,9,paint,p-[0,0,.036],q+[0,0,.043],.057 if van else .048,6 if lo else 9)
            else:
                finish.pillar(g,s,p,q,sign,side,lo)
    window(s.screen,s.header,shoulder,roofedge,z-.006,roof-.077,1)
    if s.shape!='Panel':window(s.deck,s.back,shoulder,roofedge,z+.024,roof-.077,-1)
    if finish is None:
        stamped(g,9,paint,[(s.back-.078,roofedge*.956,roof-.108,roof-.046),
                             (s.back+.167,roofedge,roof-.103,roof-.009),
                             ((s.back+s.header)*.5,roofedge,roof-.096,roof),
                             (s.header-.126,roofedge,roof-.108,roof-.017),
                             (s.header+.055,roofedge*.979,roof-.106,roof-.061)])
    else:
        finish.canopy(g,s,roofedge,lo)
    for side in [-1,1]:
        face=(0.,side,0.)
        target=door if side<0 else g
        def point(x,h):
            t=(h-base)/(z-base)
            if finish is not None and x>=s.screen:
                return finish.wing(s,x,h,side,base)
            return (x,side*w*(.93+.07*sin(t*pi*.823)),h)
        # Wheel arches are cut through; four independently rotating tyres
        # sit behind a folded lip and a dark inner wheelhouse.
        slices=[]
        for axle_x in (s.rear,s.front):
            arc=[-lip,-lip*.947,-lip*.766,-lip*.442,0.,lip*.442,lip*.766,lip*.947,lip]
            if lo:arc=arc[::2]
            elif finish is not None:arc=[-lip*cos(pi*j/18) for j in range(19)]
            contour=[(axle_x+dx,s.tyre+max(0.,lip*lip-dx*dx)**.5) for dx in arc]
            for i,((l,la),(r,ra)) in enumerate(zip(contour,contour[1:])):
                polygon(g,9,paint,[point(l,la),point(r,ra),point(r,z),point(l,z)],face)
                def bead(x,h,add):
                    return (x+(x-axle_x)*add,side*(w+.008),(h-s.tyre)*(1.+add)+s.tyre)
                polygon(g,9,rib if truck else paint,[bead(l,la,0),bead(r,ra,0),bead(r,ra,.105),bead(l,la,.105)],face)
                if not lo:
                    poly=[bead(l,la,0),bead(r,ra,0),(r,side*(w-.257),ra),(l,side*(w-.257),la)]
                    polygon(g,9,rubber,poly,(axle_x-l,0.,s.tyre-la))
            for sign in [-1,1]:
                x=axle_x+sign*lip
                polygon(g,9,black,[point(x,base),point(x,s.tyre),(x,side*(w-.241),s.tyre),
                                   (x,side*(w-.241),base)],(-sign,0,0))
        a,b=s.rear+lip,s.front-lip
        cuts=[(-s.tail+.168,s.rear-lip,g),(a,seamx-.009,g),
              (seamx,hinge,target),(hinge+.008,b,g),(s.front+lip,s.nose-.163,g)]
        for x0,x1,m in cuts:
            if x1-x0<.012:continue
            for lo_z,hi_z in zip((base,base+.118,z-.136),(base+.118,z-.136,z)):
                polygon(m,9,paint,[point(x0,lo_z),point(x1,lo_z),point(x1,hi_z),point(x0,hi_z)],face)
            if not lo:
                m.box(9,rubber if truck else cab,((x0+x1)/2,side*(w*.962),base+.071),
                      (x1-x0,.045,.046))
        g.box(9,rubber,((a+b)*.5,side*(w-.066),base),(b-a,.122,.081))
        if not lo:
            # A shallow return on the driver opening and separate door card,
            # inner pull, sill seal, glass guide and mirror stalk.
            for x in [hinge+.022,seamx-.026]:
                g.box(9,seam,(x,side*(w-.073),(z+base)*.5),(.045,.099,z-base))
            target.box(9,cab,((hinge+seamx)/2,side*(w-.079),(z+base)*.5),
                       (hinge-seamx,.082,z-base-.024))
            target.box(9,rubber,(-.207,side*(w-.155),z-.211),(.449,.086,.075))
            target.box(9,silver,(-.284,side*(w+.011),z-.125),(.183,.031,.029))
            for x in [-.354,-.215]:
                target.box(9,cab,(x,side*(w-.006),z-.125),(.026,.041,.035))
            if s.doors>2:
                g.box(9,silver,(a+.16,side*(w+.011),z-.125),(.165,.034,.026))
            if finish is None:
                tube(target,9,cab,(hinge-.103,side*w,z),(hinge-.079,side*(w+.139),z+.097),.025,7)
                target.box(9,paint,(hinge-.081,side*(w+.123),z+.137),(.098,.192,.119))
                target.box(9,silver,(hinge-.139,side*(w+.139),z+.136),(.025,.161,.092))
            else:
                finish.mirror(target,s,hinge,side)
                finish.relief(g,target,s,side,seamx,hinge,lip,base)
        def glasspane(m,a0,a1,b0,b1,tint=glasscolour,material=win):
            polygon(m,material,tint,[(a0,side*shoulder,z),(a1,side*shoulder,z),
                   (b1,side*roofedge,roof-.084),(b0,side*roofedge,roof-.084)],face)
        # Long cargo van blanks its rear glazing. A truck has a solid rear
        # wall with a small view port, a taxi keeps a rear three-quarter light.
        # Fixed vent light between the mirror and the A-pillar keeps the
        # hinge from carrying the windscreen surround into the driver's lap.
        apex=min(hinge-.043,s.header-.081)
        glasspane(target,seamx+.033,hinge,seamx+.037,apex)
        glasspane(g,hinge,s.screen,apex,s.header)
        if not lo:tube(target,9,seam,(hinge,side*shoulder,z),(apex,side*roofedge,roof-.084),.016,6)
        tube(g,9,seam,(seamx,side*shoulder,z-.055),(seamx,side*roofedge,roof-.062),.058,6)
        if s.doors>2:
            centre=-1.178 if s.shape in ('Shuttle','Estate','Hatch') else -1.064
            if centre>s.back+.095:
                glasspane(g,s.deck,centre,s.back,centre+.08)
                tube(g,9,cab,(centre,side*shoulder,z),(centre+.08,side*roofedge,roof-.065),.046,6)
                glasspane(g,centre,seamx,centre+.08,seamx)
            else:glasspane(g,s.deck,seamx,s.back,seamx)
            if not lo:
                for x,t in [(s.deck,s.back),(s.screen,s.header)]:
                    tube(g,9,seam,(x,side*shoulder,z),(t,side*roofedge,roof-.084),.033,6)
        else:
            glasspane(g,s.deck,seamx,s.back,seamx,paint,9)
        if not lo:
            for m,l,r in [(target,seamx,hinge),(g,s.deck,seamx),(g,hinge,s.screen)]:
                m.box(9,seam,((l+r)*.5,side*shoulder,z), (r-l,.04,.048))
            tube(g,9,paint,(s.back,side*roofedge,roof-.084),(s.header,side*roofedge,roof-.084),.034,7)

    if not lo:
        # Model the dashboard and seats behind glass, leaving space for
        # actual people. Driver hips sit on the same datum as the cabin rig.
        if finish is None:
            g.box(9,cab,(.736,0.,z-.16),(.387,1.538,.267))
            g.box(9,rubber,(.512,-.38,z-.061),(.122,.373,.154))
        # Taller regional cabins share the car's seated pose. Move the
        # column, steering wheel, console and upholstery together, leaving
        # the dashboard and windscreen on the shell's own shoulder line.
        first_seat=g.start(9)
        if finish is None:
            tube(g,9,seam,(.639,-.388,.641),(.392,-.388,.891),.054)
            for i in range(14):
                def rim(a):return (.395-.064*sin(a),-.388+.181*cos(a),.889+.169*sin(a))
                tube(g,9,rubber,rim(i*pi/7),rim((i+1)*pi/7),.015,5)
        g.box(9,cab,(.216,0.,.451),(.681,.196,.181))
        for row in ([0.,-.956] if s.doors==4 else [0.]):
            for side in (-1,1):
                y=side*.395
                g.box(9,cab,(row+.144,y,.426),(.458,.491,.129))
                angle=1.437
                axes=((sin(angle),0.,cos(angle)),(0,1.,0.),(-cos(angle),0.,sin(angle)))
                g.box(9,cab,(row-.132,y,.742),(.121,.484,.619),axes)
                for k in (-1,1):
                    tube(g,9,rib,(row-.173,y+.096*k,1.014),(row-.184,y+.096*k,1.139),.011,6)
                g.box(9,rubber,(row-.188,y,1.169),(.127,.251,.163),axes)
        if seat_rise:
            assert 0.<seat_rise<=.32
            vertices=g.parts[9][0]
            for index in range(first_seat,len(vertices)):
                x,h,y,*rest=vertices[index]
                vertices[index]=(x,h+seat_rise,y,*rest)
    if s.shape=='Taxi':
        # Lit roof locator, two-tone sill and a narrow checker between
        # the front and rear handles. The lamp is physically supported.
        g.box(9,seam,(-.29,0.,roof+.017),(.264,.515,.052))
        stamped(g,9,(.967,.638,.056),[(-.4,.215,roof+.029,roof+.142),
                (-.251,.223,roof+.031,roof+.158),(-.183,.218,roof+.031,roof+.131)])
        for side in (-1,1):
            t=door if side<0 else g
            t.box(9,black,(.071,side*(w+.002),.622),(1.037,.014,.145))
            g.box(9,black,(-.694,side*(w+.002),.622),(.383,.014,.145))
            if not lo:
                for j in range(13):
                    t.box(9,ivory,(-.394+j*.077,side*(w+.013),.591+.065*(j%2)),(.068,.011,.056))
    if s.shape in ('Estate','Shuttle'):
        for side in (-1,1):
            l=s.back+.139
            r=s.header-.294
            if not lo:
                tube(g,9,rib,(l,side*.618,roof-.019),(l+.14,side*.618,roof+.057),.029,7)
                tube(g,9,rib,(r,side*.618,roof-.019),(r-.14,side*.618,roof+.057),.029,7)
            tube(g,9,rib,(l+.097,side*.618,roof+.048),(r-.097,side*.618,roof+.048),.024,7)
    if s.shape=='Pickup':
        x=-1.754;length=1.85
        g.box(9,rubber,(x,0,.687),(length,1.842,.12))
        for side in (-1,1):
            g.box(9,rib,(x,side*.899,.928),(length,.104,.398))
            g.box(9,cab,(x,side*.919,1.124),(length,.159,.038))
        g.box(9,paint,(-s.tail+.076,0.,.96),(.116,1.823,.326))
        g.box(9,seam,(-s.tail+.011,0.,1.),(.037,.278,.056))
        if not lo:
            # Stackable ventilated fruit crates behind the cab and straps
            # at the actual hold-downs, only in the produce vehicle.
            for a in [-1.214,-1.867]:
                for b in [-.47,0.,.47]:
                    g.box(9,(.062,.171,.118),(a,b,.908),(.602,.442,.313))
                    for rise in [1.051,.795]:
                        g.box(9,(.103,.256,.126),(a,b,rise),(.616,.457,.039))
                    for j in range(4):
                        g.box(9,black,(a-.303,b-.154+.097*j,.923),(.007,.061,.13))
                for sign in (-1,1):
                    tube(g,9,amber,(a,.899*sign,.798),(a,.681*sign,1.087),.014,5)
                tube(g,9,amber,(a,-.681,1.087),(a,.681,1.087),.014,5)
    elif s.shape=='Chiller':
        # Separate insulated load box clears the cab roof and rests on
        # chassis rails. A condenser sits on the forward bulkhead.
        g.box(9,ivory,(-1.743,0.,1.642),(1.856,1.907,1.796))
        for side in (-1,1):
            g.box(9,silver,(-1.73,side*.942,2.543),(1.938,.046,.052))
            g.box(9,rib,(-1.741,side*.964,1.224),(1.84,.044,.115))
            g.box(9,cab,(-2.686,side*.012,1.648),(.061,.016,1.694))
        g.box(9,silver,(-.613,0.,2.261),(.399,1.177,.372))
        if not lo:
            for j in range(7):g.box(9,rubber,(-.407,0.,2.135+.044*j),(.029,.975,.023))
    elif s.shape=='Panel':
        g.box(9,paint,(-s.tail+.083,0.,1.354),(.173,1.797,1.205))
        for side in (-1,1):
            g.box(9,paint,(-s.tail+.166,side*.887,1.441),(.245,.075,1.059))
            g.box(9,rib,(-1.453,side*.939,1.332),(1.742,.038,.046))
    if s.shape in ('Panel','Chiller'):
        for side in [-1,1]:
            x=-s.tail-.022
            r=1.925 if s.shape=='Panel' else 2.496
            # Rear seals, vertical locking bars and four hinge straps.
            g.box(9,rubber,(x,side*.012,(r+.836)*.5),(.046,.023,r-.836))
            if not lo:
                tube(g,9,silver,(x-.026,.337*side,.834),(x-.026,.337*side,r-.044),.022,7)
                for j in (1.059,r-.165):
                    g.box(9,rib,(x,side*.81,j),(.075,.219,.067))
                g.box(9,cab,(x-.044,.228*side,1.213),(.073,.264,.04))
    if finish is not None:finish.lamps(s,g,parts,lo)
    else:lamps(s,g,parts,lo)
    track=w-s.tyre*.317
    if lo:
        for axle_x in (s.rear,s.front):
            for side in (-1,1):
                for material,vertices,indices in wheels.arrays():
                    v,f=g.parts[material]
                    first=len(v)
                    for q in vertices:
                        x,h,y,nx,nh,ny,*other=q
                        v.append((x*side+axle_x,h+s.tyre,(track+y)*side,nx*side,nh,ny*side,*other))
                    f.extend((a+first,b+first,c+first) for a,b,c in indices)
    else:
        parts[2]=wheels
        for m,(v,f) in door.parts.items():
            for i,q in enumerate(v):v[i]=(q[0]-hinge,q[1],q[2]+w,*q[3:])
    return (hinge,-w,0.,s.front,s.rear,track,s.tyre,s.nose,s.tail,w,s.top),parts

def compile_fleet(out):
    output=bytearray()
    def header(*x):output.extend(struct.pack('<%di'%len(x),*x))
    header(13252,len(types))
    stats=[]
    for i,s in enumerate(types):
        for low in [False,True]:
            anchor,parts=shell(s,low)
            output.extend(struct.pack('<11f',*anchor))
            tri=0
            for k,mesh in enumerate(parts):
                arrays=list(mesh.arrays())
                header(len(arrays))
                for m,v,f in arrays:
                    points=v[:,[0,2,1,3,5,4,6,7,8,9,10]].copy()
                    assert np.isfinite(points).all() and f.max()<len(points) and f.min()>=0
                    a,b,c=points[f,:3].transpose(1,0,2)
                    assert np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1))>1e-9
                    header(m,len(points),f.size)
                    output.extend(points.astype('<f4').tobytes())
                    output.extend(f.astype('<i4').tobytes())
                    tri+=len(f)*(4 if k==2 else 1)
            stats.append((i,s.shape,int(low),tri,*anchor))
            print('fleet',s.shape,'low' if low else 'near',tri)
    with (out/'fleet.tsv').open('w') as f:
        log=csv.writer(f,delimiter='\t')
        log.writerow('style body distant tris hinge_x hinge_y hinge_z front rear y radius bonnet tail half_width roof'.split())
        log.writerows(stats)
    raw=struct.pack('<i',len(output))+zlib.compress(output,6)
    assert len(output)<18*1024*1024
    (out/'Fleet.rdg').write_bytes(raw)
    print('shared street models',len(output),len(raw))

if __name__=='__main__':
    compile_fleet(Path(sys.argv[1]))
