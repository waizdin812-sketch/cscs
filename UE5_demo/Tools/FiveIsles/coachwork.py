"""Bespoke traffic for the outer islands, built from longitudinal sections.
Frame is the axle centreline, +X forward, +Z up. Each pattern carries its
own driving position, door hinge and road contact dimensions. No original
city vehicle mesh, image or brand is consumed here.
"""
from dataclasses import dataclass
from parcels import *
from clubyards import MOTORS
import sys

CLEAR=srgb('4e6871')
ROWING=srgb('70442e')
NICKEL=srgb('bac1be')
STEEL=srgb('44505c')
LINEN=srgb('d1b88b')
PLATE=srgb('e7d8ae')
TAR=srgb('1b2024')
PAD=srgb('28302d')
RED=srgb('df2616')
AMBER=srgb('ff8b25')
IVORY=srgb('e3dbce')

@dataclass(frozen=True)
class Tub:
    key:int
    front:float
    rear:float
    nose:float
    tail:float
    side:float
    tyre:float
    waist:float
    top:float
    colour:str
    trim:str
    case:str
    @property
    def bike(self):return self.case=='two'
    @property
    def utility(self):return self.case in ('forest','ridge')
    @property
    def truck(self):return self.utility or self.case=='patrol'
    @property
    def fast(self):return self.case in ('gt','speed','muscle')
    @property
    def toe(self):return self.front-self.tyre-.11
    @property
    def back(self):return self.rear+self.tyre+.096
    @property
    def crown(self):return self.toe-(.519 if self.fast else .318 if self.truck else .438)
    @property
    def stern(self):
        if self.utility:return -.698
        return self.back+(.279 if self.fast else -.351 if self.case in ('patrol','trail') else .019)
    @property
    def post(self):return self.stern+.122 if self.utility or self.fast else -.379
    @property
    def base(self):return .283 if self.truck else .176 if self.fast else .209
    @property
    def paint(self):return srgb(self.colour)
    @property
    def inside(self):return srgb(self.trim)
    @property
    def seat(self):return (-.195,-self.side*.461,self.base+.247)
    @property
    def opening(self):return self.toe-self.post

# Different hard points underlie the grand tourer, race coupe, pillarless
# lowrider, tour limousine, local SUV and the two work-bed lengths.
TUBS=[
    Tub(0,1.717,-1.643,2.662,-2.863,.985,.368,1.071,1.542,'16202a','b8976c','long'),
    Tub(1,1.538,-1.269,2.439,-2.207,.993,.354,.923,1.293,'31565d','b88c64','gt'),
    Tub(2,1.571,-1.499,2.561,-2.724,1.016,.421,1.206,1.889,'4d5555','a87259','trail'),
    Tub(3,1.561,-1.449,2.606,-2.908,1.024,.344,.918,1.311,'651a35','ead5a0','low'),
    Tub(4,1.405,-1.373,2.464,-2.253,1.022,.354,.928,1.239,'e76128','38373a','speed'),
    Tub(5,.966,-.793,1.332,-1.219,.451,.353,.733,1.262,'491e22','4d3022','two'),
    Tub(6,1.678,-1.597,2.687,-2.836,1.048,.424,1.263,1.931,'3d5255','b99376','ridge'),
    Tub(7,1.529,-1.357,2.571,-2.557,.969,.368,.976,1.394,'b27739','453b36','muscle'),
    Tub(8,1.617,-1.636,2.481,-2.827,1.006,.423,1.112,1.783,'865039','705e45','forest'),
    Tub(9,1.431,-1.282,2.248,-2.053,.942,.398,1.151,1.884,'424d38','524f42','patrol')]

def sheet(a,m,c,v,back=None):
    a.face(m,c,v)
    if back is not None:a.face(m,back,v[::-1])

def hoops(a,m,c,x,y,z,r,thick,n):
    ring=lambda i:(x+r*cos(i*2*pi/n),y,z+r*sin(i*2*pi/n))
    for j in range(n):a.pole(m,c,ring(j),ring(j+1),thick,n=5,cap=False)

def rolling(v,lite=False):
    # Wheels centred at zero, cast positive X. Mirror to the opposite
    # spindle at assembly. Radial sections include the shoulder and bead.
    a=Shape()
    r=v.tyre
    s=.099 if v.bike else .138 if v.fast else .121
    outer=r*(.693 if v.truck else .742 if v.key!=3 else .64)
    profile=[(outer,-s+.009),(r*.86,-s-.002),(r*.94,-s+.008),(r,-s*.683),(r,s*.683),
             (r*.94,s-.008),(r*.86,s+.002),(outer,s-.009),(outer,-s+.009)]
    normal=[[1,0,0],[0,0,-1],[0,1,0]]
    a.lathe(-114,TAR,(0.,0.,0.),profile,16 if lite else 32,orient=normal)
    a.lathe(-91,NICKEL,(0.,0.,0.),[(outer*.885,-s),(outer,-s),(outer,s),(outer*.885,s),(outer*.885,-s)],
        16 if lite else 26,orient=normal)
    a.pole(-91,STEEL,(0,-s*.513,0),(0,s*.513,0),outer*.742,n=19)
    a.pole(-91,NICKEL,(0,-s,0),(0,s,0),outer*.258,n=11)
    for tx in ((-1.,1.) if v.bike else (-1.,)):
        y=s*tx
        spokes=7 if lite else (12,7,6,21,5,21,8,9,6,5)[v.key]
        for j in range(spokes):
            theta=j*2.*pi/spokes
            for d in ((-.117,.117) if v.fast and not lite else (0.,)):
                a.strut(-91,BRASS if v.key in (1,3) else NICKEL,
                    (.023*cos(theta),y,.023*sin(theta)),(.959*outer*cos(theta+d),y*.79,.959*outer*sin(theta+d)),
                    .019 if spokes>11 else .047,.013 if v.bike else .022)
        if not lite:
            if v.key in (0,3,5,7):hoops(a,-96,IVORY,0,y*1.011,0,r*.854,.014,30)
            for j in range(5):
                x=.044*cos(j*1.2566);z=.044*sin(j*1.2566)
                a.pole(-91,BLACK,(x,y,z),(x,y*1.103,z),.009,n=6)
    if not lite and v.key in (9,2,8,6):
        for j in range(32):
            t=j*pi/16
            a.strut(-114,RUBBER,(r*cos(t),s*.823,r*sin(t)),(r*cos(t+.045),-s*.823,r*sin(t+.045)),.027,.019)
    return a

def chair(a,v,x,y):
    base=v.base+.198;h=.534 if v.fast else .651
    cover=v.inside
    a.block(-114,PAD,x,y,base-.093,.537,.548,.252)
    a.block(-97,cover,x,y,base+.041,.546,.527,.132)
    a.strut(-97,cover,(x-.217,y,base),(x-.346,y,base+h),.557,.122)
    for s in (-1.,1.):
        a.strut(-97,tone(cover,.64),(x-.191,y+s*.244,base+.109),(x-.315,y+s*.244,base+h-.051),.104,.149)
        a.block(-97,tone(cover,.76),x,y+s*.229,base+.092,.521,.076,.094)
        a.pole(-91,NICKEL,(x-.333,y+.092*s,base+h-.032),(x-.356,y+.092*s,base+h+.154),.013)
    a.block(-97,cover,x-.358,y,base+h+.156,.149,.34,.167)
    for j in range(5):
        z=.15+j*.071
        a.block(-97,tone(cover,.808),x-.14-z*.211,y,base+z,.021,.326,.011)

def interior(a,v):
    c=v.inside
    for s in (-1.,1.):chair(a,v,v.seat[0],v.seat[1]*s)
    if not v.utility:
        x=min(-.772,v.stern+.13)
        a.block(-97,c,x,0,v.base+.214,.436,v.side*1.553,.241)
        a.block(-97,c,x-.252,0,v.base+.478,.108,v.side*1.58,.545)
        for y in (-.497,.497):a.block(-97,c,x-.23,y,v.base+.822,.132,.314,.19)
    # Hooded instrument panel, two pedals, angled steering column,
    # column stalk, console, gear selector and rear-view mirror.
    a.block(-114,PAD,.781,0,v.waist-.199,.472,v.side*1.656,.292)
    a.block(-87,ROWING,.527,0,v.waist-.177,.053,v.side*1.648,.093)
    a.block(-114,TAR,.469,0,v.waist-.169,.114,.403,.248)
    a.block(-91,CLEAR,.405,0,v.waist-.174,.014,.36,.215)
    a.block(-114,TAR,.052,0,v.base+.117,1.221,.231,.238)
    a.pole(-91,NICKEL,(.232,0,v.base+.184),(.174,0,v.base+.431),.018)
    a.globe(-114,TAR,(.174,0,v.base+.431),.041,10)
    y=v.seat[1]
    z=v.waist-.179
    a.pole(-114,TAR,(.613,y,z-.136),(.244,y,z),.048)
    def at(t,r):return (.242+.052*sin(t),y+r*cos(t),z+r*sin(t))
    for i in range(21):
        a.pole(-114,TAR,at(i*2*pi/21,.193),at((i+1)*2*pi/21,.193),.018,n=6)
        if i%7==0:a.strut(-91,STEEL,(.242,y,z),at(i*2*pi/21,.193),.041,.013)
    a.pole(-114,TAR,(.22,y,z),(.257,y,z),.064)
    for j in range(2):
        a.block(-114,TAR,.713,y+.177*j,v.base+.121,.049,.105,.166)
        a.pole(-91,BLACK,(.493,y+j*.106-.057,v.waist-.116),(.566,y+j*.106-.057,v.waist-.116),.083)
        a.pole(-96,IVORY,(.486,y+j*.106-.057,v.waist-.116),(.484,y+j*.106-.023,v.waist-.072),.005)
    a.block(-91,NICKEL,v.crown+.168,0,v.top-.19,.071,.254,.073)
    a.strut(-91,STEEL,(v.crown+.072,0,v.top-.051),(v.crown+.167,0,v.top-.188),.021)

def portal(v,left,lite=False):
    a=Shape()
    s=-1. if left else 1.
    w=v.side
    x0=v.post;x1=v.toe
    q=v.crown
    z=v.waist
    h=v.top-.091
    layer=[(v.base+.045,.924),(v.base+.167,.975),(.64*z,1.),(.911*z,.981),(z,.919)]
    def point(i,x):
        height,k=layer[i]
        return (x,k*w*s,height)
    def quad(m,c,pts,back=None):
        sheet(a,m,c,pts if left else pts[::-1],back)
    for j in range(4):
        quad(-91,v.paint,[point(j,x0),point(j,x1),point(j+1,x1),point(j+1,x0)],tone(v.inside,.63) if not lite else None)
    low=point(4,x0);front=point(4,x1)
    high=(x0,.788*w*s,h)
    top=(q,.788*w*s,h)
    quad(-111,CLEAR,[low,front,top,high],CLEAR)
    a.strut(-91,TAR,low,high,.057)
    a.strut(-91,NICKEL,low,front,.044,.032)
    a.strut(-91,v.paint,front,top,.08,.061)
    a.strut(-91,v.paint,high,top,.067)
    if not lite:
        a.strut(-91,TAR,point(0,x0),low,.018)
        a.strut(-91,NICKEL,point(1,x0),point(1,x1),.021)
        a.block(-91,NICKEL,x0+.195,s*.995*w,z*.844,.223,.049,.041)
        a.pole(-91,NICKEL,(x1-.211,s*.913*w,z-.033),(x1-.285,s*1.109*w,z+.087),.033)
        a.block(-91,v.paint,x1-.317,s*1.122*w,z+.117,.143,.176,.113)
        a.block(-91,NICKEL,x1-.392,s*1.122*w,z+.117,.011,.158,.093)
        a.block(-97,v.inside,(x0+x1)*.5,s*.899*w,z-.212,x1-x0-.142,.115,.083)
    part=Shape()
    part.extend(a,(-x1,-s*.924*w,0))
    return part


def fender(a,v,front,lite):
    # The return is cut over the tyre. Door and wheel are independent
    # collision-free moving parts, so neither is painted on a flat slab.
    n=9 if lite else 17
    radius=v.tyre+.046
    station=v.front if front else v.rear
    def arch(t):return (station-radius*cos(t),v.tyre+radius*sin(t))
    ring=[(station-radius,v.base+.016)]+[arch(i*pi/(n-1)) for i in range(n)]+[(station+radius,v.base+.016)]
    panels=[(v.toe if front else v.tail,v.base+.023)]+ring+[(v.nose if front else v.back,v.base+.023)]
    rim=BLACK if v.truck else NICKEL
    for s in (-1.,1.):
        def shoulder(x):return (x,s*v.side*.98,v.waist*.937)
        def flank(x,z):return (x,s*v.side,z)
        for j,((x,z),(y,h)) in enumerate(zip(panels,panels[1:])):
            if x!=y:
                lo,hi=flank(x,z),flank(y,h)
                if j==0:hi=flank(y,v.tyre)
                elif j==len(panels)-2:lo=flank(x,v.tyre)
                a.face(-91,v.paint,[lo,hi,shoulder(y),shoulder(x)],normal=(0,s,0))
                a.face(-91,v.paint,[shoulder(x),shoulder(y),(y,s*v.side*.919,v.waist),(x,s*v.side*.919,v.waist)],normal=(0,s,1))
            if j and j<len(panels)-2:
                lo,hi=flank(x,z),flank(y,h)
                if not lite:a.pole(-91,rim,lo,hi,.028 if v.truck else .015,n=6,cap=False)
                a.face(-114,TAR,[lo,hi,(y,s*v.side*.706,h),(x,s*v.side*.706,z)],normal=(station-x,0,v.tyre-z))
            if j in (0,len(panels)-2):
                k=x if j==0 else y
                end=y if j==0 else x
                a.face(-91,v.paint,[(k,s*v.side,v.base+.025),(end,s*v.side,v.base+.025),(end,s*v.side,v.tyre)],normal=(0,s,0))
    span=v.nose-v.toe if front else v.back-v.tail
    center=(v.nose+v.toe)*.5 if front else (v.back+v.tail)*.5
    a.block(-114,TAR,center,0,v.waist*.448,span,v.side*1.325,v.waist*.629)
    if not front and v.utility:return
    # Rounded bonnet, deck and pinstripe in transverse sections.
    line=np.linspace(-.92,.92,9 if not lite else 5)
    pts=lambda y:(center-span*.5,v.side*y,v.waist+.083*(1.-(y/.92)**2))
    for j in range(len(line)-1):
        lo=pts(line[j]);hi=pts(line[j+1])
        p1,p2=np.array([lo,hi])+[span,0,0]
        a.face(-91,v.paint,[lo,p1,p2,hi])
    if front and v.fast:
        for s in (-1.,1.):
            a.block(-91,TAR,center,v.side*s*.273,v.waist+.081,span-.031,.128,.019)
            for j in range(4):
                a.block(-91,BLACK,center+.113*j,v.side*s*.536,v.waist+.066,.049,.229,.019)
    if not front and v.key in (4,7):
        a.block(-91,BLACK,v.tail+.088,0.,v.waist+.212,.224,v.side*1.763,.044)
        for s in (-1.,1.):a.block(-91,v.paint,v.tail+.132,.609*s,v.waist+.089,.071,.055,.222)

def shell(v,lite=False):
    a=Shape()
    p=v.paint;w=v.side;base=v.base
    z=v.waist;t=v.top-.091
    a.block(-114,TAR,(v.nose+v.tail)*.5,0,base+.05,v.nose-v.tail-.146,w*1.361,.109)
    a.block(-91,p,(v.toe+v.back)*.5,0,base+.03,v.toe-v.back,1.893*w,.119)
    for side in (-1.,1.):
        rear=v.tail if v.utility else v.back
        inner=side*w*.788;outer=side*w*.919
        door=v.post
        if door-v.back>.016:
            a.block(-91,p,(v.back+door)*.5,.935*w*side,(z+base)*.5,door-v.back,.102,z-base)
            if not v.utility:
                a.block(-91,NICKEL,(v.back+door)*.5,side*.997*w,.847*z,.223,.039,.041)
                a.pole(-91,NICKEL,(v.back,outer,z),(door,outer,z),.018)
                a.pole(-91,TAR,(v.back,outer,z),(v.back,.79*w*side,t),.043)
        a.strut(-91,p,(door,outer,z),(door,inner,t),.07)
        a.strut(-91,NICKEL,(v.stern,inner,t),(v.crown,inner,t),.092,.048)
        a.strut(-91,p,(v.stern,inner,t),(v.back,outer,z),.171)
        a.strut(-91,p,(v.crown,inner,t),(v.toe,outer,z),.109,.078)
        if door>v.stern+.021:
            pts=[(v.back,outer,z),(door,outer,z),(door,inner,t),(v.stern,inner,t)]
            sheet(a,-111,CLEAR,pts,CLEAR)
        a.strut(-91,STEEL if v.truck else p,(v.back,side*w*.957,base+.041),(v.toe,side*w*.957,base+.041),.074,.112)
        if v.utility:
            a.block(-91,p,(v.tail+v.stern)*.5,.896*w*side,z-.053,v.stern-v.tail,.206,.19)
            a.block(-91,BLACK,(v.tail+v.stern)*.5,.877*w*side,z+.066,v.stern-v.tail,.214,.042)
        if v.truck and not v.utility:
            a.strut(-91,STEEL,(v.stern,inner,t+.133),(v.crown,inner,t+.133),.066,.067)
            for x in np.linspace(v.stern,v.crown,4):
                a.strut(-91,STEEL,(x,inner,t+.136),(x,inner,t),.05)
        if v.key==9:
            a.block(-91,p,v.rear-.16,outer*.951,z+.193,.756,.13,.434)
    roof_v=np.linspace(-1,1,9 if not lite else 5)
    def arc(y,x):return (x,.795*w*y,v.top-.091*y*y)
    for u,j in zip(roof_v,roof_v[1:]):
        a.face(-91,p,[arc(u,v.stern),arc(u,v.crown),arc(j,v.crown),arc(j,v.stern)])
        for edge,foot in ((v.stern,v.back),(v.crown,v.toe)):
            glass=[(foot,.921*w*u,z),(foot,.921*w*j,z),arc(j,edge),arc(u,edge)]
            sheet(a,-111,CLEAR,glass,CLEAR)
    # Arched wings, shell and end treatment.
    for front in (False,True):fender(a,v,front,lite)
    if v.utility:
        a.block(-114,TAR,(v.tail+v.stern)*.5,0,z*.716,v.stern-v.tail,w*1.693,.224)
        a.block(-91,p,v.stern,0.,z*.724,.156,1.744*w,z*.612)
        if v.key==8:
            for j in range(7):
                y=(j-3)*.203
                a.pole(-86,NUT,(v.tail-.113,y,1.053),(v.stern-.221,y,.998),.107,n=12)
                a.pole(-87,ASH,(v.tail-.139,y,1.053),(v.tail-.111,y,1.053),.091,n=11)
        else:
            for j in range(8):a.block(-114,PAD,(v.tail+v.stern)*.5,(j-3.5)*.196,z*.716+.127,v.stern-v.tail-.03,.071,.04)
    for s in (-1.,1.):
        x=v.tail if s<0 else v.nose
        a.block(-91,p,x,0.,(base+z)*.5,.062,1.917*w,z-base)
        a.block(-91,NICKEL if not v.truck else STEEL,x+.041*s,0.,base+.126,.137,2.014*w,.128)
        a.block(-91,BLACK,x+.05*s,0.,base+.325,.056,.551,.196)
        a.block(-96,PLATE,x+.089*s,0.,base+.325,.021,.471,.163)
        if not lite:
            for h in range(7):
                a.block(-96,TAR,x+.103*s,(h-3)*.057,base+.325,.009,.033,.053+(h%3)*.023)
    x=v.nose+.065
    c=z*.793
    a.block(-91,BLACK,x,0,c,.107,.984*w,.259 if v.truck else .219)
    if not lite:
        for j in range(19):
            a.block(-91,NICKEL,x+.063,(j-9)*.048,c,.027,.021,.241 if v.truck else .194)
    a.pole(-91,BRASS,(x+.076,0,c),(x+.109,0,c),.074,n=9)
    for side in (-1.,1.):
        y=.723*w*side
        if v.key in (9,3,7,8,1):
            for j in (-1.,1.):
                a.pole(-91,NICKEL,(x-.081,y+.116*j,c),(x+.055,y+.116*j,c),.11,n=15)
                a.pole(-123,LAMP,(x+.054,y+.116*j,c),(x+.076,y+.116*j,c),.089,n=15)
        else:
            a.block(-91,NICKEL,x-.03,y,c,.097,.431,.171)
            a.block(-123,LAMP,x+.022,y,c,.048,.383,.112)
        a.block(-117,AMBER,x+.052,side*w*.891,c-.155,.049,.084,.061)
        a.block(-91,BLACK,v.tail-.061,y,z*.794,.081,.526,.188)
        a.block(-117,RED,v.tail-.118,y,z*.793,.059,.443,.132)
        a.block(-91,NICKEL,v.tail-.131,y,z*.767,.061,.467,.013)
        a.pole(-91,NICKEL,(v.tail-.134,y,base+.022),(v.tail+.337,y,base+.022),.054,n=12)
        a.pole(-114,BLACK,(v.tail-.14,y,base+.022),(v.tail-.13,y,base+.022),.043,n=11)
    if not lite:interior(a,v)
    return a


def bike(v,lite):
    a=Shape()
    fuel=v.paint
    for s in (-1.,1.):
        y=.149*s
        a.pole(-91,NICKEL,(v.rear,y,.348),(.168,y,.289),.043)
        a.pole(-91,NICKEL,(v.front,y,.348),(.529,y,1.173),.039)
        a.pole(-91,NICKEL,(-.77,y,.349),(-.526,y,.794),.047)
        a.pole(-91,TAR,(.541,y,1.15),(.021,y,.274),.053)
        a.pole(-91,TAR,(-.536,y,.749),(.143,y,.386),.041)
        if not lite:
            for j in range(6):
                h=j*.083
                a.pole(-91,NICKEL,(v.front-.43*h,y,.359+.821*h),(v.front-.43*h-.013,y,.384+.821*h),.061)
        a.block(-97,ROWING,-.736,s*.276,.698,.543,.206,.492)
        a.block(-97,TAR,-.736,s*.286,.839,.566,.22,.086)
        for j in (-.898,-.58):a.block(-90,BRASS,j,s*.403,.764,.046,.017,.064)
        a.pole(-91,NICKEL,(.42,y,1.117),(.196,s*.427,1.197),.024)
        a.pole(-114,TAR,(.257,.309*s,1.174),(.141,.486*s,1.217),.025)
        a.pole(-91,NICKEL,(.287,s*.312,1.159),(.364,s*.451,1.387),.011)
        a.block(-91,NICKEL,.364,s*.453,1.391,.058,.136,.081)
        a.block(-114,BLACK,.266,s*.268,.279,.233,.141,.043)
        a.pole(-91,NICKEL,(.148,y*1.5,.52),(-.211,y*1.69,.201),.051)
        a.pole(-91,NICKEL,(-.21,y*1.69,.2),(-1.083,y*1.72,.262),.069)
        a.pole(-114,BLACK,(-1.096,y*1.72,.262),(-1.082,y*1.72,.262),.051)
        a.pole(-117,AMBER,(.549,y,1.082),(.698,y,1.082),.044,n=11)
        a.pole(-91,STEEL,(-.082,y,.371),(.207*s-.071,y,.682),.129)
        for j in range(7 if not lite else 2):
            x=-.118+j*.052*s
            a.block(-91,NICKEL,x,y,.417+j*.047,.227,.153,.032)
    a.pole(-91,NICKEL,(-.116,-.223,.382),(-.116,.223,.382),.155,n=19)
    a.pole(-91,BLACK,(.499,0,1.122),(.711,0,1.099),.124)
    a.pole(-123,LAMP,(.705,0,1.1),(.723,0,1.1),.11)
    a.pole(-117,RED,(-1.162,0.,.718),(-1.107,0,.718),.071)
    a.block(-96,PLATE,-1.121,0.,.552,.043,.211,.142)
    a.globe(-91,fuel,(.207,0.,.838),.258,n=16,high=.74,rows=10)
    a.globe(-97,TAR,(-.214,0.,.719),.258,n=16,high=.224,rows=9)
    a.globe(-97,TAR,(-.498,0.,.834),.229,n=14,high=.323,rows=7)
    a.drum(-91,NICKEL,.211,0,1.016,.059,.03)
    for x in (v.front,v.rear):
        for j in range(10):
            def f(t):return (x+.411*cos(t),0.,.352+.411*sin(t))
            a.strut(-91,fuel,f(.435+.215*j),f(.65+.215*j),.266,.059)
    return a

def main(f):
    for v in TUBS:
        solid=bike if v.bike else shell
        origin=2000+v.key*16
        for j in range(2):
            f.b.put(solid(v,j==1),kind=20,solid=False,flag=origin+j)
            if not v.bike:
                f.b.put(portal(v,True,j==1),kind=20,solid=False,flag=origin+2+j)
                f.b.put(portal(v,False,j==1),kind=20,solid=False,flag=origin+4+j)
            f.b.put(rolling(v,j==1),kind=20,solid=False,flag=origin+6+j)
        f.record('auto',v.key,MOTORS[v.key],v.front,v.rear,v.nose,v.tail,v.side,v.tyre,
            v.top,v.toe,*(v.seat if not v.bike else (-.198,0,.719)),v.opening)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Coachwork'))

