"""The public side of each roadside workplace.

In the counter frame the parking lane runs in front of y=-1.67.
The driver's walk wraps around the left of the parked car. Keep the
gap between the posts entirely open. Heavy items sit on the flat part
of the new pavement. Slender objects belong to their own support.
"""
from math import pi,cos,sin
import numpy as np
from forms import (Shape,DARK,RUBBER,WHITE,TEAL,BRASS,BRONZE,LAMP,MIST,CREAM,
                   PAPER,ASH,CEDAR,NUT,COPPER,BLACK,GREY,srgb,tone)
from roads import SAFETY,STEEL

ORANGE=srgb('c94721')
PALE=srgb('aac2bc')
COLD=srgb('7298a7')
CARMINE=srgb('a3332b')

def seats():
    g=Shape()
    for s in (-1.,1.):
        x=.647*s
        g.block(91,STEEL,x,0.,.203,.099,.57,.406)
        g.strut(91,STEEL,(x,.206,.346),(x,.365,.873),.096,.081)
        g.block(91,MIST,x,.0,.039,.217,.672,.078)
    for i in range(6):
        g.block(87,tone(CEDAR,.78+i*.075),0.,.238-i*.097,.442,1.736,.087,.074)
    for i in range(3):
        g.block(87,tone(ASH,1.-i*.14),.0,.212+i*.032,.583+i*.114,1.773,.062,.099)
    return g

def wing(palm):
    # Offset bench shelter. A single front corner stays cantilevered
    # above the foot traffic. Ridge heights follow the two host roofs.
    g=Shape()
    steel=not palm
    m=91 if steel else 87
    c=STEEL if steel else NUT
    g.block(m,c,3.422,.94,1.218,.139,.141,2.446)
    g.block(81,GREY,3.422,.94,.181,.236,.245,.362)
    g.strut(m,c,(3.422,.94,1.483),(3.422,-.553,2.319),.106,.102)
    for y,z in ((.96,2.452),(-.648,2.288)):
        g.block(m,c,2.59,y,z,2.101,.108,.115)
    g.strut(m,c,(3.434,-.856,2.287),(3.434,1.088,2.478),.132,.133)
    if palm:
        for i in range(9):
            y=-.96+i*.257
            g.strut(93,tone(ASH,.82+.087*(i%3)),(2.59,y,2.427+y*.104),
                    (2.59,y+.31,2.466+y*.104),2.307,.069)
        # A woven side screen below the lee edge.
        g.block(87,NUT,2.559,.998,1.115,1.832,.1,.108)
        for i in range(6):
            g.block(-87,ASH,1.775+.287*i,.993,1.663,.152,.058,1.012)
    else:
        g.strut(92,COLD,(2.586,-.889,2.346),(2.586,1.223,2.561),2.284,.113)
        for x in (1.678,2.094,2.51,2.926,3.342,3.654):
            g.strut(-91,MIST,(x,-.889,2.405),(x,1.223,2.62),.038,.034)
        g.block(91,COLD,2.583,-.881,2.353,2.288,.092,.161)
    return g

def pennants():
    g=Shape()
    g.drum(91,BRONZE,0.,.0,.0,.071,4.574,8,.043)
    g.drum(81,GREY,0.,0.,.0,.201,.266,8,.125)
    g.drum(-90,BRASS,0.,0.,4.52,.073,.118,8,.039)
    # Two folded signal flags sewn to separate halyards. Reverse the
    # lining for the view from the beach, including the swallowtail.
    for index,(height,c) in enumerate(((4.37,CARMINE),(3.766,TEAL))):
        for i in range(5):
            def edge(n,upper):
                u=n*.215
                return (-.022-u,.164*sin(n*1.647),height+.057*cos(2.3*n)-.092*u-(0 if upper else .427))
            a,b,c1,d=edge(i,True),edge(i+1,True),edge(i+1,False),edge(i,False)
            f=WHITE if i==1+index else c
            if i<4:
                g.face(-119,f,[a,b,c1,d]);g.face(-119,f,[a,d,c1,b])
            else:
                mid=np.mean([a,b,c1,d],axis=0)
                for face in ([a,b,mid],[mid,c1,d],[d,a,mid]):
                    g.face(-119,f,face);g.face(-119,f,face[::-1])
    return g

def ring():
    g=Shape()
    # A hung life ring with a hollow centre and four reflective bindings.
    for i in range(16):
        def at(j):
            return (.383*cos(j*pi/8.),.0,.383*sin(j*pi/8.))
        g.pole(-119,CREAM if i%4==0 else ORANGE,at(i),at(i+1),.098,n=6,cap=False)
    g.block(-91,STEEL,.0,.093,.547,.652,.079,.06)
    for side in (-1.,1.):
        g.strut(-91,STEEL,(.244*side,-.039,.315),(.244*side,.093,.548),.037)
    return g

def boatyard():
    g=Shape()
    # A hand winch with the brake on the right-hand flange and a
    # fairlead at the bottom of the timber frame.
    for s in (-1.,1.):
        g.block(87,NUT,.64*s,.0,.752,.147,.29,1.504)
        g.block(91,DARK,.64*s,.0,.091,.27,.529,.182)
        g.pole(91,STEEL,(.477*s,.0,.735),(.569*s,.0,.735),.528,n=12)
        for h in (.371,1.109):
            g.block(-90,BRASS,.64*s,-.147,h,.193,.037,.103)
    g.block(87,CEDAR,0.,0.,1.442,1.637,.259,.133)
    g.block(91,DARK,.0,-.202,1.463,.114,.519,.073)
    g.pole(91,BLACK,(-.883,0.,.735),(.836,0.,.735),.083,n=8)
    for j in range(9):
        x=-.461+j*.104
        g.pole(-87,tone(ASH,.91+(j%2)*.151),(x,0.,.735),(x+.091,0.,.735),.401,n=10,cap=False)
    g.strut(-91,STEEL,(.815,0.,.735),(.815,-.181,.923),.037)
    g.pole(-91,DARK,(.815,-.181,.923),(.942,-.181,.923),.042,n=6)
    return g

def bureau():
    g=Shape()
    # A bank of parcel lockers supported by a shallow stainless plinth.
    g.block(91,STEEL,.0,.0,1.071,1.358,.562,1.849)
    g.block(81,GREY,.0,.0,.081,1.251,.509,.162)
    g.block(91,MIST,.0,-.059,2.051,1.525,.814,.132)
    for i in range(3):
        x=(i-1)*.444
        for j,z in enumerate((.48,1.016,1.42,1.788)):
            g.block(91,tone(PALE,.734+.093*((3*i+2*j)%5)) if i!=1 else COLD,
                    x,-.301,z,.417,.049,(.597,.427,.34,.34)[j])
            g.block(-91,DARK,x+.106,-.332,z+.054,.132,.021,.052)
            if j!=0:g.block(-119,CREAM,x-.104,-.332,z+.074,.117,.019,.068)
    return g

def log_rack():
    g=Shape()
    for s in (-1.,1.):
        g.block(87,NUT,s*.489,0.,.127,.214,.892,.254)
        for y in (-.411,.411):g.block(91,STEEL,s*.49,y,.523,.124,.072,1.012)
    for i,(y,z,r) in enumerate(((-.203,.434,.182),(.17,.413,.163),(-.04,.735,.196))):
        x=.739+.071*(i%2)
        g.pole(87,tone(CEDAR,.5+i*.118),(-x,y,z),(x,y,z),r,n=9)
        for s in (-1.,1.):
            g.pole(-87,ASH,(s*x,y,z),(s*(x+.008),y,z),r*.913,n=9)
    for x in (-.489,.489):
        g.strut(91,SAFETY,(x,-.439,1.027),(x,.452,1.027),.074,.022)
    return g

def weigh():
    g=Shape()
    # Freestanding ridge beam and a hanging tray on three rods.
    for s in (-1.,1.):
        g.block(87,NUT,.813*s,.24,1.101,.112,.145,2.202)
        g.block(91,STEEL,.813*s,.24,.085,.203,.532,.17)
        g.strut(87,ASH,(.813*s,.24,1.728),(.435*s,.24,2.073),.092)
    g.block(87,CEDAR,.0,.24,2.146,1.916,.175,.166)
    g.strut(91,STEEL,(.0,.24,2.144),(.0,.24,1.227),.04)
    for radius,col,y in ((.285,TEAL,.179),(.249,CREAM,.106)):
        g.pole(-91,col,(.0,y,1.728),(.0,y-.081,1.728),radius,n=14)
    g.strut(-91,ORANGE,(.0,.016,1.728),(-.144,.016,1.863),.02)
    for j in range(3):
        x,y=.473*cos(2*pi*j/3.),.473*sin(2*pi*j/3.)
        g.strut(-91,BRONZE,(x,y+.24,.573),(.0,.24,1.273),.022)
    g.drum(91,MIST,0.,.24,.452,.339,.129,12,.503)
    g.drum(-91,DARK,0.,.24,.582,.465,.017,12)
    return g

def crates():
    g=Shape()
    # A slatted two-tier market trolley with a tow handle and casters.
    for x in (-.51,.51):
        for y in (-.28,.28):
            g.pole(91,RUBBER,(x,y-.046,.118),(x,y+.046,.118),.122,n=8)
    g.block(91,TEAL,.0,.0,.269,1.533,.684,.102)
    g.strut(91,TEAL,(.644,.0,.303),(1.087,.0,1.024),.055)
    g.block(-91,RUBBER,1.087,.0,1.024,.078,.575,.081)
    for i in range(3):
        x=(-.324,.327,-.286)[i]
        h=.476+(.366 if i==2 else 0.)
        g.block(87,NUT,x,.0,h,.586,.514,.306)
        for k in range(3):
            g.block(-87,tone(ASH,.763+k*.117),x,-.266,h-.113+k*.113,.633,.045,.083)
        for hand in (-1.,1.):
            g.block(87,CEDAR,x+.27*hand,-.291,h,.074,.051,.363)
        for n in range(3):
            g.globe(-119,(ORANGE,TEAL,SAFETY)[i],(x+.177*(n-1),-.092,h+.184),.096,n=6,rows=3)
    return g

def radio():
    g=Shape()
    # Collapsible aerial with two spreaders and a caged red obstruction light.
    g.block(91,STEEL,.0,.0,1.44,.123,.124,2.88)
    g.drum(91,STEEL,0.,.0,2.788,.065,2.22,7,.037)
    g.block(81,GREY,.0,.0,.126,.424,.483,.252)
    for x,z in ((.634,4.271),(.423,4.603)):
        g.block(-91,MIST,.0,.0,z,2.*x,.051,.051)
        for s in (-1.,1.):
            g.block(-91,STEEL,x*s,.0,z,.062,.052,.223)
    g.drum(-91,DARK,0.,.0,4.955,.099,.096,8)
    g.drum(-110,ORANGE,0.,.0,5.051,.077,.158,8,.062)
    return g

def aid():
    g=Shape()
    g.block(91,TEAL,.0,.0,1.039,.813,.408,1.949)
    g.block(81,GREY,.0,.0,.07,.95,.514,.14)
    g.block(91,MIST,.0,-.017,2.03,.984,.648,.075)
    for y,z in ((-.216,.563),(-.214,1.505)):
        g.block(91,PALE,.0,y,z,.741,.045,.861)
        g.block(-91,DARK,.292,y-.026,z,.041,.09,.274)
    g.block(-91,TEAL,-.043,-.244,1.511,.437,.027,.462)
    for w,h in ((.098,.352),(.324,.098)):
        g.block(-119,PAPER,-.043,-.263-(.005 if h>.1 else 0.),1.511,w,.013,h)
    for i in range(5):
        g.block(-91,STEEL,-.037,-.242,.36+i*.057,.386,.01,.029)
    return g

def gauge():
    g=Shape()
    # Twin isolation valves and pressure indicator at the brine pump.
    g.block(81,GREY,0.,.0,.124,1.366,.68,.248)
    for x in (-.453,.453):
        g.drum(91,COLD,x,.0,.187,.124,1.003,8)
        for h in (.338,.97):
            g.drum(91,MIST,x,.0,h,.171,.082,8)
        g.pole(-91,CARMINE,(x,-.241,.678),(x,-.344,.678),.19,n=10)
        g.pole(-91,DARK,(x,-.337,.678),(x,-.357,.678),.094,n=9)
        g.pole(91,STEEL,(x,.0,.678),(x,-.244,.678),.067,n=6)
    g.pole(91,COLD,(-.576,.0,1.203),(.576,.0,1.203),.129,n=9)
    g.drum(91,BRASS,.0,.0,1.224,.069,.483,7)
    g.pole(91,BRONZE,(0.,.062,1.724),(0.,-.116,1.724),.261,n=12)
    g.pole(-119,CREAM,(0.,-.139,1.724),(0.,-.117,1.724),.214,n=12)
    g.strut(-91,BLACK,(0.,-.153,1.724),(.079,-.153,1.878),.021)
    return g

def furnish(plot,key):
    # (position along pavement, depth, vertical offset). In particular
    # the mast never sits in front of the warrant desk or the driver's path.
    pieces={
        'coconut':[(seats,2.644,.424,0.),('palm',0.,0.,0.),(pennants,-2.476,.817,0.)],
        'lights':[(seats,2.644,.424,0.),('steel',0.,0.,0.),(bureau,-2.556,.584,0.)],
        'repair':[(boatyard,2.674,.395,0.),(ring,2.674,-.147,.916)],
        'grit':[(seats,-2.594,.387,0.),(pennants,2.917,.681,0.),(aid,2.217,.478,0.)],
        'reef':[(pennants,-2.472,.949,0.),(boatyard,2.737,.464,0.),(ring,-2.477,.796,1.554)],
        'ridge':[(weigh,2.648,.181,0.),(crates,-2.566,.553,0.)],
        'silver':[(bureau,2.63,.534,0.),(bureau,-2.544,.445,0.)],
        'logyard':[(log_rack,2.664,.322,0.),(log_rack,-2.527,.581,0.)],
        'adit':[(radio,-2.045,.918,0.),(aid,2.247,.486,0.),(seats,-2.542,.045,0.)],
        'arches':[(bureau,-2.575,.483,0.),(seats,2.644,.424,0.),('steel',0.,0.,0.)],
        'exchange':[(crates,-2.584,.185,0.),(bureau,2.45,.589,0.)],
        'ice':[(radio,2.903,.973,0.),(aid,-2.166,.505,0.),(gauge,2.65,.064,0.)],
        'salt':[(gauge,2.574,.36,0.),(crates,-2.531,.413,0.)],
        'tideline':[(seats,2.644,.424,0.),('palm',0.,0.,0.),(bureau,-2.463,.461,0.)],
        'paddle':[(weigh,2.658,.176,0.),(crates,-2.576,.552,0.),(pennants,-2.957,1.265,0.)],
    }
    for part,x,y,z in pieces[key]:
        if isinstance(part,str):
            plot.model(('stand shade',part),lambda:wing(part=='palm'),k=10)
        else:
            plot.model(('stand equipment',part.__name__),part,x,y,z,k=10)
