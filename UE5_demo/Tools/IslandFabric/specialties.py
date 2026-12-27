"""Clinical equipment and archive rooms in the compact civic cores."""
from fittings import *
from ergonomics import tube,Alloy,Powder,Graphite,Denim,Black,task_seat,worktop,computer,lcd_panel
from workrooms import shelf,ceiling
from apartments import opening,partition
from offices import guest_seat

def cart(r):
    # Two pressed trays on caster forks with a raised push handle.
    g,b=r.fixed,r.close
    for x in (-.312,.312):
        for y in (-.209,.209):
            tube(g,9,Alloy,(x,y,.073),(x,y,.956),.019,6)
            tube(b,26,Black,(x-.014,y-.012,.045),(x+.014,y-.012,.045),.044)
            b.box(20,Steel,(x,y,.094),(.066,.087,.044))
    g.rail(9,Alloy,[(.312,-.21,.949),(.35,-.195,1.067),(.35,.197,1.067),(.312,.209,.949)],
           [(.017*cos(a),.017*sin(a)) for a in np.linspace(0,pi*2,7)],(1,0,0))
    for z in (.296,.868):
        g.box(9,Steel,(0,0,z),(.613,.417,.037))
        for sign in [-1,1]:
            b.box(9,Alloy,(0,sign*.207,z+.032),(.603,.016,.064))
            b.box(9,Alloy,(sign*.301,0,z+.032),(.02,.399,.064))
    for i in range(3):b.box(22,Paper,(.087-.08*i,.012,.339+i*.048),(.257,.301,.048))
    for i in (-1,1):
        lathe(b,26,Bone,(.134,.106*i,.887),[(.063,0),(.067,.116),(.044,.142),(.05,.149),(.05,.188),(0,.188)],10)
    lathe(b,9,Alloy,(-.153,-.077,.887),[(.079,0),(.099,.065),(.091,.065),(.067,.012),(0,.012)],10)

def rehab(r):
    # Parallel rails on a low walking deck and a transfer bench by the wall bars.
    g,b=r.fixed,r.close
    g.box(6,Ash,(0,0,.039),(1.314,3.197,.078))
    for s in [-1,1]:
        x=.474*s
        for y in (-1.108,1.108):
            g.box(20,Teal,(x,y,.097),(.238,.212,.045))
            tube(g,20,Teal,(x,y,.102),(x,y,.682),.054)
            tube(g,9,Alloy,(x,y,.68),(x,y,.954),.034)
            tube(b,26,Graphite,(x,y,.651),(x,y,.711),.059)
            tube(b,26,Ink,(x,y,.606),(x+.092*s,y,.606),.021)
        tube(g,9,Alloy,(x,-1.425,.943),(x,1.425,.943),.028)
        for y in (-1.409,1.409):tube(b,26,Teal,(x,y-.027,.943),(x,y+.027,.943),.032)
        g.box(4,Oak,(s*.442,4.262,.235),(.127,.474,.469))
        b.box(20,Steel,(s*.442,4.29,.072),(.185,.731,.132))
    padded(g,Sea,(0,4.262,.51),(1.374,.747,.155))
    for s in [-1,1]:
        g.box(4,Oak,(s*.964,6.306,1.218),(.102,.162,2.436))
        for z in (.167,2.169):g.box(20,Powder,(s*.964,6.548,z),(.151,.476,.084))
    for z in (.228,.573,.923,1.273,1.623,1.973,2.323):
        tube(g,4,Oak,(-.976,6.238,z),(.976,6.238,z),.034)
    cart(r.at(-1.42,3.206,pi*.5))

def station(r):
    # Stock room with a separate linen store and two push carts.
    g,b=r.fixed,r.close
    partition(r,-.299,1.394,3.321,2.882)
    cupboard(r.at(-.302,.949),3.311,.706,.913,5,Bone,True)
    g.box(20,Graphite,(.523,1.233,1.786),(1.366,.139,.851))
    lcd_panel(r.at(.523,1.151),1.784,1.268,.73,10)
    for i in range(3):
        x=-1.306+i*.335
        g.box(20,Sea,(x,1.246,1.556),(.304,.151,.501))
        b.box(26,Paper,(x,1.158,1.537),(.166,.024,.278))
        b.box(26,Ink,(x,1.118,1.392),(.096,.069,.073))
    cart(r.at(-1.201,-.563,.035))
    cart(r.at(1.239,-.232,-.279))
    shelf(r.at(1.671,4.395,-pi/2),3.102,2.217,'store')
    shelf(r.at(-1.691,4.864,pi/2),2.667,2.217,'store')
    table(r.at(.087,5.652),1.781,.698,.836,Ash)
    for z in range(4):padded(b,Paper,(.276,5.658,.873+z*.068),(.612,.397,.081),.005)

def consult(r,side):
    g,d=r.fixed,r.close
    # Lowered front desk, guest and clinician on opposing sides.
    h=worktop(r.at(-.269,.118,pi),1.858)
    computer(r.at(-.577,.132,pi),h,4)
    task_seat(r.at(-.411,.933,pi+.146),Sea)
    guest_seat(r.at(-.071,-.763,.277))
    cupboard(r.at(1.599,.566,-pi*.5),1.967,.524,1.257,3,Paper)
    book(d,.217,-.023,h+.001,Teal)
    opening(r,0,2.061,-2.164,2.164,side*.908,1.366,h=3.612)
    # An examination couch with a separate inclined head section.
    for sx in (-.331,.331):
        for sy in (3.73,5.077):
            tube(g,20,Powder,(sx,sy,.036),(sx,sy,.692),.045)
            g.box(26,Ink,(sx,sy,.024),(.103,.109,.048))
        g.box(9,Alloy,(sx,4.433,.689),(.067,1.815,.084))
    padded(g,Denim,(0,4.053,.773),(.847,1.488,.128),.006)
    padded(g,Sea,(0,5.149,.88),(.846,.708,.134),.006,.29)
    for s in (-1,1):g.beam(20,Alloy,(.259*s,4.986,.657),(.259*s,5.291,.851),.032,.027,(1,0,0))
    cart(r.at(side*1.357,5.22,pi/2))
    g.box(20,Bone,(-1.759*side,5.423,1.286),(.199,.207,2.548))
    g.beam(9,Steel,(-1.759*side,5.423,2.516),(-.572*side,4.738,2.367),.052,.054)
    lathe(g,20,Bone,(-.572*side,4.738,2.192),[(.213,0),(.207,.078),(.091,.133),(.062,.184)],14)
    lathe(d,12,Paper,(-.572*side,4.738,2.193),[(0,0),(.204,.001)],14)

def catalogue(r):
    g,d=r.fixed,r.close
    for sign in (-1,1):
        shelf(r.at(sign*1.625,.214,-sign*pi/2),3.218,2.254,'archive')
    opening(r,0,2.352,-2.151,2.151,0.,1.417,3.576)
    cupboard(r.at(.012,5.873),3.455,.837,1.256,5,Ash,True)
    table(r.at(-.011,4.18),2.655,1.087,.865,Oak)
    d.box(22,Bone,(-.287,4.163,.876),(1.347,.835,.019))
    book(d,.342,4.074,.886,Clay)
    for s in (-1,1):
        tube(d,22,Paper,(.816,4.187+s*.169,.937),(1.126,4.187+s*.169,.937),.067,9)
    tasklight(d,-1.089,4.422,.869,Teal)

def arrange(r,name,side):
    if name=='physio':rehab(r)
    elif name=='supply':station(r)
    elif name=='consult':consult(r,side)
    elif name=='catalogue':catalogue(r)
    else:raise ValueError(name)
    ceiling(r.close,3.575)
    ceiling(r.close,3.602,0,4.524)
    return r
