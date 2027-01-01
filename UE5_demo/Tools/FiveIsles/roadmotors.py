"""Standing utility vehicles for the small working yards.
The chassis, track, spindle offsets and door pivots come from the same
coach builder as the island's moving fleet. The loaded racks / boxes are
unique to these yards. No new AI driver is attached to parked equipment.
"""
from math import pi
from dataclasses import replace
from functools import lru_cache
from forms import Shape,ASH,TEAL,LEAF,CREAM,DARK,GREY,PLUM,BRASS,BRONZE,MIST,NUT,RUBBER,srgb,WHITE
from coachwork import TUBS,portal,rolling,shell,bike
from backlots import OCHRE,CITRON,SHED_RED,REEF,CHAR,GALV,SILVER,TEAK,PEACH,COAL

TYPES={
    'lumber':(8,'a47a44 556238 7c3d2d'),
    'linevan':(6,'c4b490 748c8b 967854'),
    'rescue':(2,'a64931 c77b34 52442e'),
    'courier':(5,'75584b 2e4e61 b8453a'),
    'coop':(8,'527473 374b58 775233'),
    'wagon':(2,'876d58 6d4c4b 35524c'),
    'classic':(7,'396663 443949 825032'),
    'tour':(1,'334254 994038 92765c')}

def frame_load(a,m,color):
    # A raised rack clears the roof, with a braced return on each side.
    for x in (m.tail+.234,m.stern-.173):
        for s in (-1,1):
            y=s*.846*m.side
            a.block(91,color,x,y,m.waist+.491,.082,.088,.986)
            a.strut(91,CHAR,(x,y,m.waist+.591),(x,y*.576,m.waist+.979),.045)
        a.block(91,color,x,.0,m.waist+.984,.115,m.side*2.047,.06)
    for s in (-1,1):
        a.block(91,GALV,(m.tail+m.stern)*.5,s*.837,m.waist+.98,m.stern-m.tail-.323,.081,.097)

def load(a,m,key,v,lite):
    if key=='lumber':
        frame_load(a,m,COAL)
        for j in range(7):
            y=(j-3)*.199
            for k in range(3):
                a.block(87,(ASH,TEAK,NUT)[(j+k+v)%3],-.959,y,m.waist+1.053+k*.069,
                        3.858-.133*((j+k)%3),.185,.061)
        if not lite:
            for x in (-2.516,-.852):
                a.block(-96,CITRON,x,.0,m.waist+1.199,.066,1.433,.064)
                for s in (-1,1):a.block(-96,CITRON,x,.708*s,m.waist+1.073,.066,.059,.299)
    elif key=='linevan':
        x=(m.tail+m.stern)*.5
        y=m.side*.83
        length=m.stern-m.tail
        a.block(92,CREAM,x,0.,m.waist+.374,length-.168,2*y,.911)
        a.block(91,COAL,x,.0,m.waist+.816,length-.079,2*y+.073,.119)
        if not lite:
            for s in (-1,1):
                a.block(91,SILVER,x,s*y,m.waist+.669,length-.163,.058,.042)
                a.block(-91,REEF,x,s*y,m.waist+.223,length-.184,.05,.162)
                a.block(-91,CHAR,x+.09,s*(y+.029),m.waist+.406,.263,.088,.043)
                for j in range(4):a.block(91,GREY,m.tail+.081,s*.377,m.waist+.22+j*.08,.051,.535,.028)
                a.block(91,CHAR,m.tail+.094,s*.412,m.waist+.604,.076,.203,.046)
            for j in (-1,1):
                a.pole(91,COAL,(m.tail,.392*j,m.waist+1.012),(.717,.392*j,m.waist+1.012),.038,n=6)
                for x in (m.tail+.233,m.stern-.171):a.block(91,COAL,x,.392*j,m.waist+.911,.092,.07,.193)
            for j in range(10):
                a.block(91,SILVER,m.tail+.193+.333*j,.0,m.waist+1.008,.033,.785,.058)
    elif key=='coop':
        for j in range(3):
            x=m.tail+.421+.576*j
            for s in (-1,1):
                a.block(87,ASH,x,.369*s,.921,.504,.656,.648)
                for i in range(3):
                    a.block(-87,NUT,x,.369*s,1.112+i*.121,.521,.687,.083)
                    a.block(-87,TEAK,x,.369*s,1.149+i*.121,.446,.621,.072)
                if not lite:
                    for i in range(6):
                        a.globe(-96,(CITRON,PEACH,SHED_RED)[(i+j+v)%3],
                                (x-.172+i%3*.166,.369*s-.149+(i//3)*.29,1.414),.098,n=7,high=.811,rows=4)
    elif key=='courier':
        a.block(91,COAL,-.929,.0,.873,.677,.588,.079)
        a.block(92,CREAM,-.941,.0,1.137,.606,.566,.509)
        a.block(91,REEF,-.942,.0,1.35,.649,.605,.089)
        a.block(-91,CITRON,-1.246,.0,1.144,.033,.428,.092)
        a.strut(91,CHAR,(-.221,.113,.484),(-.302,.434,.031),.039)
        a.block(91,CHAR,-.301,.433,.017,.143,.118,.033)
    elif key=='rescue':
        a.block(91,CHAR,-.135,.0,m.top+.081,.319,1.373,.114)
        for s in (-1,1):
            a.block(92,OCHRE,-.133,.47*s,m.top+.179,.288,.444,.119)
            a.block(-91,MIST,-.133,.856*s,m.waist*.568,.691,.292,.175)
    elif key=='wagon' and v:
        a.block(91,COAL,-.297,.0,m.top+.089,1.576,1.27,.077)
        a.block(92,GREY,-.361,.0,m.top+.227,1.423,1.085,.288)
        a.block(91,COAL,-.386,.0,m.top+.351,1.512,1.165,.117)
        for x in (-.964,.321):a.block(-91,BRONZE,x,.0,m.top+.255,.064,1.197,.374)

@lru_cache(None)
def parked(what,v,lite=False):
    typ,swatch=TYPES[what]
    m=replace(TUBS[typ],colour=swatch.split()[v])
    a=(bike if m.bike else shell)(m,lite)
    if not m.bike:
        for s in (-1,1):a.extend(portal(m,s<0,lite),(m.toe,s*.924*m.side,.0))
    tire=rolling(m,lite)
    for x in (m.front,m.rear):
        if m.bike:a.extend(tire,(x,.0,m.tyre))
        else:
            for s in (-1,1):a.extend(tire,(x,s*(m.side-.105),m.tyre),pi if s>0 else .0)
    load(a,m,what,v,lite)
    if not lite:
        # The shadowed steel floor and casings form the collision hull.
        # Keep stems, mirrors, trim and the cargo lashings ornamental.
        if m.bike:
            a.block(91,CHAR,-.157,.0,.542,1.217,.42,.426)
            for x in (m.front,m.rear):a.pole(114,RUBBER,(x,-.072,m.tyre),(x,.072,m.tyre),m.tyre*.854,n=10)
        else:
            a.block(91,CHAR,(m.nose+m.tail)*.5,.0,m.base+.196,
                    m.nose-m.tail-.225,m.side*1.742,.334)
            for x in (m.front,m.rear):
                for s in (-1,1):
                    a.pole(114,RUBBER,(x,s*(m.side-.221),m.tyre),(x,s*(m.side-.053),m.tyre),
                           m.tyre*.842,n=12)
    return a
