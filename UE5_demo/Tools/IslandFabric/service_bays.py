"""Objects tied to the work carried out in the front half of a compact bay.
All counter fronts face -Y. The shared public crossing is at -3.57 m.
"""
from fittings import *
from ergonomics import Powder,Alloy,Graphite,Black,tube,lcd_panel
from circulation import legend

def pump(g,x,y,z,h,tint,spout=True):
    # Ceramic dispenser, threaded cap and horizontal pump.
    lathe(g,22,tint,(x,y,z),[(.042,0),(.046,.012),(.046,h-.035),
          (.033,h-.019),(.017,h-.011),(.017,h)],9)
    lathe(g,26,Ink,(x,y,z+h),[(.02,0),(.019,.014),(.01,.016),(.009,.031),(0,.033)],8)
    if spout:g.box(26,Graphite,(x-.021,y,z+h+.03),(.076,.018,.012))

def trolley(r,care=True):
    # Six-sided casters on offset forks; open sides allow the shallow bins
    # to be removed independently of the fixed top and lower return tray.
    a,b=r.fixed,r.close
    metal=Alloy if care else Graphite
    for x in (-.279,.279):
        for y in (-.185,.185):
            a.box(20,metal,(x,y,.496),(.035,.035,.83))
            b.box(26,Black,(x,y-.016,.085),(.052,.067,.052))
            tube(b,26,Ink,(x-.021,y-.038,.047),(x+.021,y-.038,.047),.047,8)
    for z in (.163,.506,.844):
        a.box(20,metal,(0,0,z),(.597,.414,.041),omit=(-3,))
        for s in (-1,1):
            b.box(20,metal,(s*.294,0,z+.03),(.014,.434,.088))
            b.box(20,metal,(0,s*.208,z+.019),(.592,.014,.069))
    for y in (-.178,.178):
        b.beam(20,metal,(.271,y,.831),(.373,y,.981),.03,.03)
    tube(b,20,metal,(.373,-.188,.981),(.373,.188,.981),.017)
    if care:
        for j in range(3):
            b.box(26,Sea,(j*.169-.169,-.035,.603),(.156,.268,.137))
            b.box(22,Paper,(j*.169-.169,-.172,.614),(.096,.007,.048))
        for j in range(3):padded(b,Paper,(.089,.023,.222+j*.079),(.31,.257,.072))
        for j in range(3):pump(b,-.195+.12*j,.09,.867,[.188,.144,.164][j],(Teal,Paper,Clay)[j])
        b.box(26,Canvas,(.129,-.099,.883),(.232,.147,.032))
        b.box(22,Paper,(.134,-.103,.902),(.204,.116,.007))
    else:
        for j in range(3):
            lathe(b,9,Alloy,(.126,0,.186+.068*j),[(.142,0),(.16,.015),(.157,.053),(.126,.06),(.125,.016)],11)
        for j in range(2):
            b.box(20,Teal,(-.131+.27*j,.01,.605),(.245,.329,.152))
            b.box(9,Steel,(-.131+.27*j,-.163,.623),(.091,.016,.031))
        for z in (.876,.909):
            b.box(4,Oak,(-.071,.0,z),(.361,.222,.031))

def examination(r):
    """A sliding step and adjustable examination couch replace the ward bed.
    Park a supply cart beside the lamp and keep the left flank clear.
    """
    g,b=r.fixed,r.close
    fine=r.at(-.369,.065)
    c,d=fine.fixed,fine.close
    for x in (-.297,.297):
        for y in (-.729,.729):
            c.box(20,Alloy,(x,y,.374),(.055,.055,.692))
            d.box(26,Graphite,(x,y,.028),(.074,.073,.056))
        c.box(20,Steel,(x,-.029,.621),(.059,1.777,.077))
        c.beam(20,Powder,(x,.081,.643),(x,.694,.859),.043,.053,(1,0,0))
    c.box(20,Paper,(0,-.272,.667),(.736,1.217,.067))
    padded(c,Teal,(0,-.292,.751),(.758,1.23,.128))
    padded(c,Teal,(0,.672,.884),(.758,.716,.123),0.,.377)
    tube(d,22,Paper,(-.318,.98,1.075),(.318,.98,1.075),.075,12)
    d.face(22,Paper,[(-.29,.937,1.114),(.29,.937,1.114),(.29,.328,.873),(-.29,.328,.873)],normal=(0,0,1))
    for j in (0,1):
        z=.166*(j+1)
        x=-.753+.198*j
        c.box(20,Powder,(x,-.264,z),(.237,.523,.059))
        d.box(26,(.347,.371,.389),(x,-.264,z+.036),(.208,.509,.014))
        for y in (-.475,-.053):c.box(20,Steel,(x,y,z*.5),(.038,.046,z-.027))
    # Hinged examination light anchored to the end wall.
    g.box(3,Bone,(0,1.417,1.562),(3.473,.153,3.118))
    g.box(20,Powder,(.662,1.309,1.884),(.266,.133,.403))
    path=[(.662,1.283,1.857),(.661,.784,2.165),(.061,.393,1.985)]
    for a,t in zip(path,path[1:]):
        tube(g,20,Steel,a,t,.03)
        tube(b,20,Teal,(a[0]-.069,*a[1:]),(a[0]+.069,*a[1:]),.054)
    lathe(g,20,Alloy,(.06,.401,1.839),[(.139,0),(.158,.026),(.117,.102),(.04,.144),(0,.151)],13)
    lathe(b,12,Paper,(.06,.401,1.835),[(0,0),(.143,0),(.142,.018)],13)
    trolley(r.at(.949,-.306,-.123))
    g.box(20,Graphite,(-1.061,1.288,1.721),(.597,.113,.417))
    lcd_panel(r.at(-1.061,1.225),1.722,.552,.314,4)
    b.box(20,Paper,(.911,1.297,1.195),(.523,.082,.112))
    for x in (.725,.862,1.):b.box(26,Alloy,(x,1.243,1.203),(.069,.031,.067))

def bedside(r):
    a,b=r.fixed,r.close
    # Fold-up bedside guards connect to the steel chassis, not the duvet.
    for s in (-1,1):
        x=.514*s
        for y in (-.19,.491):
            b.beam(9,Alloy,(s*.39,y,.488),(x,y,.674),.029,.031)
            tube(b,20,Paper,(x,y,.648),(x,y,.953),.015)
        for z in (.747,.952):
            tube(b,20,Paper,(x,-.207,z),(x,.508,z),.021)
    a.box(20,Paper,(0,-.974,.656),(.887,.071,.326))
    b.box(20,Sea,(0,-1.015,.667),(.737,.024,.127))
    # Over-bed tray is supported from one side, with a U-foot under the bed.
    for y in (-.721,-.386):b.box(20,Alloy,(.296,y,.077),(.81,.036,.047))
    b.box(20,Alloy,(.694,-.553,.069),(.048,.396,.06))
    tube(b,20,Alloy,(.69,-.559,.068),(.69,-.559,1.006),.029)
    a.box(6,Ash,(.312,-.552,1.015),(.925,.394,.037))
    mug(b,.529,-.522,1.038,Sea)
    pump(b,1.184,.778,.789,.151,Paper)

def shop_counter(r,trade):
    from workrooms import welcome
    # Collect and return small items at the low end. The approach from the
    # left-hand side stays wide enough to reach both wings and the stairs.
    a,b=r.fixed,r.close
    if trade=='workshop':
        from public_rooms import workbench
        workbench(r.at(-.431,-.455))
        trolley(r.at(1.321,-.919,-pi/2),False)
        # Tall lockers behind the service bench, each with a raised plinth.
        cupboard(r.at(.347,1.333),2.507,.498,1.985,4,Teal)
        return
    if trade=='salon':
        from homelife import long_seat
        long_seat(r.at(-1.662,-.46,pi/2),2.23,Oak)
        cupboard(r.at(.535,-.777),1.821,.727,.955,3,Teal,True)
        # Bottle display on two timber shelves hung from a narrow backboard.
        a.box(4,Oak,(.513,1.423,1.512),(2.423,.117,2.263))
        for i in range(3):
            z=.831+i*.511
            a.box(6,Ash,(.509,1.217,z),(2.364,.328,.048))
            for j in range(7 if i<2 else 4):
                pump(b,-.382+.25*j,1.15,z+.025,(.244,.183,.213)[(i+j)%3],(Bone,Sea,Clay)[i])
        b.box(26,Ink,(.866,-.755,1.001),(.384,.229,.072))
        b.box(20,Alloy,(.862,-.743,1.122),(.067,.059,.264))
        b.box(26,Graphite,(.868,-.781,1.249),(.392,.082,.246))
        lcd_panel(r.at(.868,-.824),1.247,.366,.205,3)
        book(b,-.015,-.812,.957,Clay)
        return
    welcome(r.at(0,-.542))
    if trade=='store':
        from goods import jar
        for j in range(6):
            jar(b,-1.326+.191*j,-.959,j)
        b.box(20,Alloy,(-.783,-1.152,1.169),(.29,.032,.152))
        legend(b,15,-.783,-1.17,1.172,.274)
    if trade=='books':
        for i in range(4):book(b,-.213,-.928,1.152+i*.043,[Night,Bone,Clay,Teal][i],.273,.282,.041)
