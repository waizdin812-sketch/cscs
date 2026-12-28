"""Full-height and low-backed rooms occupying *clear* rectangular floor areas.
The same clearance test reserves the furniture and the room around it.
"""
from fittings import *
from ergonomics import Powder,Alloy,Denim,Graphite,Black,tube,lcd_panel
from workrooms import glassline,shelf,ceiling
from apartments import partition,opening

def carpet(g,w,d,x=0,y=0,chairs=True):
    # Cut a contiguous field of 50 cm tiles to fit the partition returns.
    # Encode offset to the chair track only for wheeled workstation bays.
    u=0 if chairs else 19.
    p=[(x+i*w*.5,y+j*d*.5,.011) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    g.face(40,(.345,.395,.425) if chairs else (.469,.432,.381),p,
           [(a+u,b) for a,b,_ in p])
    for s in (-1,1):
        g.box(20,Powder,(x+s*w*.5,y,.008),(.024,d,.013),omit=(-3,))
        g.box(20,Powder,(x,y+s*d*.5,.008),(w,.024,.013),omit=(-3,))

def raft(r,w,d,top,grille=True):
    """Panel islands with a recessed field, a real return-air slot, duct and suspension."""
    g,b=r.fixed,r.close
    # A thin subframe supported by threaded hangers carries the acoustic deck.
    z=top
    for s in (-1,1):
        b.box(20,Powder,(s*w/2,0,z+.042),(.043,d,.106))
        b.box(20,Powder,(0,s*d/2,z+.042),(w+.043,.043,.106))
        for t in [-1,1]:
            x=(w/2-.305)*s
            y=(d/2-.316)*t
            b.box(9,Steel,(x,y,(z+3.625)/2),(.024,.024,3.625-z))
        b.box(20,Alloy,(s*(w/2-.305),0,z+.067),(.071,d,.095))
    def field(x1,x2,y1,y2):
        if x2-x1<.007 or y2-y1<.007:return
        p=[(x1,y1,z),(x1,y2,z),(x2,y2,z),(x2,y1,z)]
        b.face(41,Paper,p,[(x+w/2,y+d/2) for x,y,_ in p])
    if not grille:
        field(-w*.5,w*.5,-d*.5,d*.5)
        return
    x=-w/2+1.2
    y=d/2-.578
    field(-w/2,w/2,-d/2,y-.164)
    field(-w/2,w/2,y+.164,d/2)
    field(-w/2,x-.556,y-.164,y+.164)
    field(x+.556,w/2,y-.164,y+.164)
    b.box(20,Graphite,(x,y,z+.065),(1.119,.336,.103),omit=(3,))
    for j in range(7):
        b.box(20,Powder,(x,y+(j-3)*.043,z-.003),(1.12,.019,.035),
              [(1,0,0),(0,.866,-.5),(0,.5,.866)],omit=(-1,1,3))

def print_rail(r,width):
    # Clamping sheet rail under a cork-faced pinboard and a low row of sliding files.
    n=3
    g,b=r.fixed,r.close
    g.box(4,cedar,(0,.0,1.717),(width,.096,1.201))
    g.box(23,Canvas,(0,-.051,1.711),(width-.069,.035,1.129))
    b.box(9,Steel,(0,-.106,1.148),(width+.049,.136,.033))
    b.box(20,Graphite,(0,-.089,2.236),(width-.113,.045,.049))
    for i in range(n):
        x=(i-1)*.698
        y=-.086
        b.box(22,Paper,(x,y,1.812),(.577,.012,.827))
        # An ink plot, not a second illuminated monitor. A physical A1 sheet.
        drawing(r.at(x,-.094),.508,.293,[8,18,19][i],1.964)
        for j in range(2):
            b.box(9,Graphite,(x+.187*(j*2-1),-.109,2.194),(.043,.023,.082))
        # Scale plan, elevations and a keyed schedule below the main view.
        drawing(r.at(x,-.094),.508,.271,[19,9,1][i],1.631)
        b.box(9,Alloy,(x-.221,-.109,1.434),(.021,.022,.021))
    cupboard(r.at(0,-.349),width-.023,.529,.846,4,Ash,True)
    for s in (-1,1):
        tube(b,22,Paper,(-.729,-.363+s*.076,.916),(.189,-.363+s*.076,.916),.062,9)

def drawing(r,w,h,index,z):
    # A print uses the same source graphic as a workstation, with no backlight.
    u=(index%4)*512
    v=(index//4)*288
    coords=[((u+a)/2048.,(v+b)/2048.) for a,b in [(5,283),(507,283),(507,5),(5,5)]]
    r.close.face(44,white,[(-w/2,0,z-h/2),(w/2,0,z-h/2),(w/2,0,z+h/2),(-w/2,0,z+h/2)],coords,(0,-1,0))

def divisional(r,kind):
    # The private rooms are entered from the main corridor, at negative Y.
    # Partition types follow confidentiality, desk depth and access needs.
    g,b=r.fixed,r.close
    office=kind in ('draft_bay','code_bay','sales_bay','review_bay')
    if office:
        width=5.136 if kind!='review_bay' else 5.091
        depth=5.259 if kind!='review_bay' else 4.615
        w=width*.5
        d=depth*.5
        carpet(b,width-.182,depth-.168,chairs=kind!='review_bay')
        raft(r,width-.082,depth-.084,3.313 if kind!='sales_bay' else 3.394)
        if kind=='draft_bay':
            # Half-height screen of plots separates the design bank from a parallel team.
            partition(r,0,d-.088,3.92,2.546,.138)
            print_rail(r.at(0,d-.192),2.354)
            glassline(r.at(-w+.082,d-.842,pi/2),1.63,2.546)
            g.box(6,Oak,(-w+.083,d-.829,2.568),(.168,1.741,.048))
            g.box(6,Oak,(0,d-.088,2.568),(3.948,.17,.048))
        elif kind=='code_bay':
            partition(r,0,d-.091,width-.102,3.316)
            glassline(r.at(w-.073,.471,pi*.5),depth-.964,3.326)
            g.box(23,Felt,(0.,d-.194,1.576),(3.217,.08,1.413))
            for sign in [-1,1]:
                cupboard(r.at(sign*.657,d-.418),1.254,.441,.909,2,Oak)
                book(b,sign*.712,d-.461,.923,Clay,.302,.211,.047)
        elif kind=='sales_bay':
            for s in [-1,1]:
                # A low boundary on one side, acoustic screen with a transom on the other.
                height=1.264 if s<0 else 2.26
                partition(r.at(s*(w-.098),0,pi/2),0,.0,depth-.154,height,.089,3,Paper)
                g.box(4,Ash,(s*(w-.098),.0,height+.022),(.117,depth-.091,.046))
            for i in range(3):
                g.box(23,Denim,(w-.181,.977*(i-1),1.41),(.081,.934,1.165))
        else:
            glassline(r.at(-w+.06,0,pi/2),depth-.062,3.316)
            partition(r,0,d-.083,width-.149,3.313)
            g.box(6,Oak,(0.,d-.176,1.53),(2.343,.083,1.358))
            g.box(22,Paper,(0.,d-.231,1.531),(2.284,.032,1.281))
            drawing(r.at(-.063,d-.248),2.,1.129,1,1.52)
            cupboard(r.at(.11,d-.419),2.912,.467,.735,4,Ash)
            for j in range(3):book(b,.45,d-.402,.747+j*.041,Night,.281,.211,.041)
    elif kind=='welcome_bay':
        # Freestanding reception wall, integrated coat store and a point for enquiries.
        partition(r,0,2.329,4.56,3.298)
        raft(r.at(0,.088),4.76,4.743,3.297)
        g.box(6,Oak,(.353,2.208,1.587),(3.562,.139,2.512))
        g.box(20,Graphite,(.76,2.08,1.852),(2.092,.127,1.114))
        lcd_panel(r.at(.76,2.006),1.859,1.844,1.035,0)
        cupboard(r.at(-1.794,1.853),.762,.697,2.325,1,Ash)
        b.box(12,Light,(.353,2.092,2.868),(3.57,.123,.037))
    elif kind=='waiting_bay':
        carpet(b,4.019,3.632,y=.294,chairs=False)
        raft(r.at(0,.297),4.161,3.86,3.314,False)
        # Perimeter rails hold a screen of slats to the rear of the sofa.
        for z in (.092,2.041):
            g.box(4,cedar,(0,2.044,z),(3.748,.145,.091))
        for j in range(16):
            x=.206*(j-7.5)
            g.box(4,Ash,(x,2.044,1.066),(.056,.138,2.126),
                  [(.915,.404,0),(-.404,.915,0),(0,0,1)])
        for s in (-1,1):
            g.box(20,iron,(s*1.69,2.044,.074),(.093,.412,.101))
    elif kind=='refectory':
        # Tiled spill zone with a built-in service sideboard.
        g.box(38,Paper,(0,1.884,1.06),(3.119,.127,2.119))
        cupboard(r.at(-.024,1.566),2.892,.458,.938,4,Ash)
        for j in range(5):lathe(b,22,Bone,(-.952,1.534,.946+j*.029),[(.076,0),(.118,.036),(.114,.042),(.075,.013),(0,.013)],10)
        for j in range(3):mug(b,.289+.235*j,1.528,.945,Teal)
        for x in (-.916,.724):
            g.box(4,Oak,(x,1.667,1.684),(1.219,.339,.038))
            for j in range(4):mug(b,x-.347+.239*j,1.659,1.705)
    else:raise ValueError(kind)
    return r

def make(name):
    return divisional(Room(),name)

wraps={'cad':'draft_bay','desk':'sales_bay','engineering':'code_bay','session':'review_bay',
       'reception':'welcome_bay','parlour':'waiting_bay','cafe':'refectory'}
