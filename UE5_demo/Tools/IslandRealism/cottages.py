"""Building envelopes for the three surveyed village layouts.

The original plan still owns the footprint, window openings, floor slab,
stair, furniture and door. Rebuild the roof framing and entrance together,
so an earlier ridge or porch cannot show through the new profile.
"""
from math import cos,sin,pi
import numpy as np
from civic_parts import *

TERRA=(.369,.121,.047)
SLATE=(.126,.167,.192)
OCHRE=(.558,.289,.103)
CELADON=(.072,.183,.159)
UMBRA=(.229,.149,.089)
FINISH=(SLATE,TERRA,CELADON,UMBRA,(.232,.282,.291),(.183,.218,.136))
SHUTTERS=(JADE,(.228,.066,.034),(.064,.135,.193),TEAK,(.483,.388,.202),IRON)

def skylight(g,b,x,y,z,run,height,width,tint):
    """Tall flashing and a glazed lantern set perpendicular to the ridge."""
    cap(g,4,TEAK,x,y,z,width,run,height)
    for s in (-1,1):
        box(b,11,GLASS,x,y+s*(run*.5+.047),z+height-.44,width-.24,.085,.653)
        for v in np.linspace(-width*.425,width*.425,6):
            box(b,9,IRON,x+v,y+s*(run*.5+.103),z+height-.44,.046,.057,.691)
    pitched(g,b,x,y,z+height,width+.36,run+.36,.395,tint,55,tint,0,False)

def flue(g,b,x,y,z,top,brick):
    if brick:
        box(g,1,(.441,.23,.131),x,y,(z+top)/2,.641,.708,top-z)
        cap(b,0,TILE,x,y,top-.071,.862,.838,.146)
        for s in (-1,1):
            tube(b,5,TERRA,(x+.158*s,y,top+.07),(x+.158*s,y,top+.426),.129,9,.103)
            tube(b,5,UMBRA,(x+.158*s,y,top+.405),(x+.158*s,y,top+.483),.131,9)
    else:
        tube(b,9,IRON,(x,y,z),(x,y,top),.093,9)
        tube(b,9,ZINC,(x,y,top),(x,y,top+.205),.276,9,.029)
        for h in (top-.659,top-.14):tube(b,9,ZINC,(x,y,h),(x,y,h+.077),.125,9)

def vent(b,x,y,z,width,height,side,accent):
    box(b,4,TEAK,x,y,z,width,.14,height)
    box(b,9,IRON,x,y+side*.081,z,width-.107,.079,height-.112)
    for a in np.arange(-height*.5+.118,height*.5-.091,.117):
        box(b,59,accent,x,y+.139*side,z+a,width-.128,.098,.068)
    box(b,0,STONE,x,y+side*.052,z-height*.5,width+.158,.31,.064)

def ridge(g,b,points,w,d,h,m,c,cover,roof,accent,project=.62,timber=False):
    """Extrude a roof section. Split gables into trapezoids, never fans
    over a re-entrant roofline. Each joint has a bargeboard and drip edge.
    """
    t=d+project
    for j,((x1,h1),(x2,h2)) in enumerate(zip(points,points[1:])):
        p=np.array((x1,-t,h+h1))
        q=np.array((x2,-t,h+h2))
        g.beam(cover,roof,p+[0,t,0],q+[0,t,0],t*2,.142)
        for s in (-1,1):
            left=max(x1,-w)
            right=min(x2,w)
            if right-left>.002:
                lz=h+h1+(h2-h1)*(left-x1)/(x2-x1)
                rz=h+h1+(h2-h1)*(right-x1)/(x2-x1)
                # Gable panel extends to the nearest wall cap.
                panel=[(left,s*d,h-.052),(right,s*d,h-.052),(right,s*d,rz),(left,s*d,lz)]
                g.face(m,c,panel,normal=(0,s,0))
                if timber:
                    n=int((right-left)/.47)+1
                    for a in np.linspace(.029,.971,n):
                        z=lz*(1.-a)+rz*a
                        u=left+(right-left)*a
                        if z-h>.19:box(b,4,TEAK,u,s*(d+.046),(z+h)/2,.065,.107,z-h)
            b.beam(4,accent,(x1,s*t,h+h1-.087),(x2,s*t,h+h2-.087),.171,.178)
            b.beam(cover,roof,(x1,s*t,h+h1+.058),(x2,s*t,h+h2+.058),.19,.071)
        if j:
            b.beam(cover,roof,(x1,-t-.07,h+h1+.074),(x1,t+.07,h+h1+.074),.187,.103,(1,0,0))
        if cover==55:
            for y in np.arange(-t+.11,t,.58):b.beam(9,accent,(x1,y,h+h1+.067),(x2,y,h+h2+.067),.024,.053)
    for i,(x,r) in enumerate((points[0],points[-1])):
        s=1 if i else -1
        if r>0:box(g,m,c,s*w,0,h+r*.5,.172,2*d,r)
        box(b,4,TEAK,x,0,h+r-.091,.149,2*t,.222)
        box(b,9,IRON,x+.082*s,0,h+r-.149,.121,2*t+.193,.092)
        for y in np.linspace(-d+.083,d-.083,9):
            b.beam(4,WOOD,(s*(w-.11),y,h-.279),(x,y,h+r-.117),.094,.086)
        drain(b,s*(w+.048),d+.158,.036,h+r-.196)

class Style:
    def __init__(self,key,design):
        self.use,self.hand,self.trade,self.plan=key
        self.design=design
        self.roof_colour=FINISH[(self.plan+self.trade*2+design)%len(FINISH)]
        self.trim=SHUTTERS[(self.plan+design*5+self.hand)%len(SHUTTERS)]
    def roof(self,g,b,w,d,h,m,c):
        j=self.design
        tint=self.roof_colour
        s=self.hand
        accent=self.trim
        farm=self.use=='farm'
        top=2.77 if farm else 2.241
        span=w+.647
        # Solid attic floor, insulated rim, shadow line above the windows.
        box(g,3,CREAM,0,0,h-.035,2*w+.093,2*d+.15,.094)
        for side in (-1,1):
            box(b,4,accent,0,side*(d+.064),h-.111,2*w+.26,.187,.236)
        if j==0:
            # Flared coastal hipped roof. Small brass lantern in the ridge.
            pitched(g,b,0,0,h+.037,2*span,2*d+1.264,top*.83,c,5,tint,2.839,False)
            skylight(g,b,0,.344,h+top*.482,2.436,top*.543,1.473,accent)
            for side in (-1,1):
                box(b,4,accent,0,side*(d+.607),h-.042,2*span,.164,.186)
                box(b,9,IRON,side*span,0,h-.072,.123,2*d+1.23,.164)
                drain(b,side*w,d+.18,0,h-.1)
        elif j==1:
            # Tall gambrel above narrow-street farm workshops.
            high=top+.965
            ridge(g,b,[(-span,.031),(-w*.642,high*.766),(0,high),
                       (w*.642,high*.766),(span,.031)],w,d,h,4,WOOD,5,tint,accent,timber=True)
            vent(b,0,-d-.163,h+1.318,1.518,1.51,-1,accent)
            box(b,4,TEAK,0,-d-.598,h+2.327,.142,1.142,.195)
            tube(b,9,IRON,(0,-d-1.033,h+2.298),(0,-d-1.033,h+1.788),.027,6)
        elif j==2:
            # South-light clerestory over a pair of unequal pitched bays.
            a=s*.965
            ridge(g,b,[(-span,.038),(a-.12,top+.74),(a+.12,top-.39),(span,.038)],
                  w,d,h,m,c,55,tint,accent)
            for y in np.linspace(-3.418,3.418,8):
                box(b,11,GLASS,a+.068,y,h+top+.156,.262,.786,.832)
                box(b,9,IRON,a+.158,y+.409,h+top+.156,.177,.072,1.051)
            vent(b,a-.93,-d-.144,h+.978,1.12,.73,-1,accent)
            flue(g,b,-s*w*.72,2.4,h,h+2.145,False)


        elif j==3:
            # Rendered coastal house, low parapet, rooftop washroom, barrel
            # water heater and a shade pergola rather than another ridge.
            cap(g,0,STONE,0,0,h,2*w+.76,2*d+.74,.225)
            parapet(g,c,0,0,h+.225,2*w+.36,2*d+.37,.568)
            cap(g,m,c,s*1.864,1.96,h+.23,3.167,3.21,1.956)
            cap(g,55,accent,s*1.864,1.96,h+2.186,3.692,3.684,.165)
            vent(b,s*1.864,.216,h+1.174,1.119,.674,-1,accent)
            x=-s*2.183
            tube(b,9,ZINC,(x,2.053,h+.238),(x,2.053,h+1.89),.747,16)
            for y in (.427,1.016,1.814):
                tube(b,9,IRON,(x,2.053,h+y),(x,2.053,h+y+.071),.769,16)
            tube(b,9,IRON,(x,2.774,h+1.827),(x,3.664,h+.28),.08,7)
            for a in (-1,1):
                for p in (-1,1):box(b,4,TEAK,x+1.328*a,-1.58+1.268*p,h+.996,.094,.108,1.54)
                box(b,4,TEAK,x+a*1.328,-1.583,h+1.771,.148,3.,.152)
            for p in np.arange(-3.,-.061,.266):box(b,4,WOOD,x,p,h+1.9,3.276,.15,.087)
        elif j==4:
            # Recessed attic with twin gables and a lead valley.
            ridge(g,b,[(-span,.031),(-w*.514,top*.76),(0,.237),(w*.514,top*.927),(span,.031)],
                  w,d,h,51,c,5,tint,accent)
            for a in (-1,1):
                vent(b,w*.514*a,-d-.138,h+.821,.968,.814,-1,accent)
                box(b,4,TEAK,w*.514*a,-d-.089,h+.283,w*.616,.124,.127)
            flue(g,b,-s*w*.426,2.6,h,h+top+.26,True)
        elif j==5:
            # Staggered skillion, exposed tall wall with narrow clerestory.
            heights=(.052,top*.895) if s>0 else (top*.895,.052)
            ridge(g,b,[(-span,heights[0]),(span,heights[1])],w,d,h,m,c,55,accent,IRON)
            vent(b,s*w*.428,-d-.138,h+.692,2.574,.793,-1,tint)
            for j in range(5):
                u=s*(w+.087)
                box(b,11,GLASS,u,(j-2)*1.256,h+.817,.095,1.17,.798)
                box(b,9,IRON,u+s*.093,(j-2)*1.256,h+.817,.083,.061,.878)
            flue(g,b,s*w*.69,2.147,h,h+top+.321,False)
        elif j==6:
            # Transverse ridge, timber dormer projecting into the street pitch.
            pitched(g,b,0,0,h+.023,span*2,2*d+1.28,top,c,5,tint)
            x=-s*1.446
            cap(g,4,TEAK,x,-2.726,h+.122,2.74,3.107,1.481)
            pitched(g,b,x,-2.892,h+1.61,3.318,3.714,.938,WOOD,5,tint,0.,False)
            for u in (x-.548,x+.548):
                box(b,11,GLASS,u,-4.298,h+.901,.979,.063,1.072)
                box(b,9,accent,u,-4.358,h+.901,.043,.083,1.135)
                box(b,9,accent,u,-4.358,h+.901,.994,.086,.045)
            cap(b,0,TILE,x,-4.31,h+.311,2.515,.251,.085)
            flue(g,b,s*w*.687,.083,h,h+top+.71,True)
        else:
            # Framed saltbox and projecting fish-store loft.
            ridge(g,b,[(-span,.05),(s*1.486,top*1.118),(span,.05)],
                  w,d,h,4,WOOD,5,tint,accent,timber=True)
            x=s*1.462
            cap(g,4,WOOD,x,-d-.209,h+.21,2.083,.589,1.393)
            vent(b,x,-d-.568,h+.931,1.624,1.052,-1,accent)
            b.beam(55,accent,(x,-d,h+1.855),(x,-d-.867,h+1.618),2.376,.117,(1,0,0))
            flue(g,b,-s*w*.73,2.394,h,h+1.778,False)
        for p in (-1,1):
            if j in (3,6):drain(b,p*w,d+.18,0,h+.048)
    def porch(self,g,b,x,r,w):
        tone=self.trim
        cover=self.roof_colour
        j=(self.design+self.plan)%5
        l=r+.305
        if j==0 or j==3:
            pitched(g,b,x,-4.926,2.899,2*l+.192,2.281,.62 if j==0 else .94,WOOD,
                    55 if j==0 else 5,cover,0.,False)
            for k in (-1,1):
                b.beam(4,TEAK,(x,-6.09,3.361 if j==0 else 3.684),(x+k*l,-6.09,2.873),.139,.121)
        else:
            if j==2:
                x=0.;l=w+.199
                for a in (-1,1):box(g,4,TEAK,a*(w-.29),-5.34,1.383,.158,.158,2.764)
            g.beam(5 if j==1 else 55,cover,(x,-3.977,3.038),(x,-5.962,2.793),2*l,.128,(1,0,0))
            for t in np.linspace(x-l+.08,x+l-.08,int(2*l/.423)):
                b.beam(4,tone,(t,-4.088,2.942),(t,-6.055,2.684),.063,.104,(1,0,0))
            box(b,4,tone,x,-5.982,2.691,2*l+.063,.103,.189)
        for s in (-1,1):
            box(b,0,STONE,x+s*.92*l,-4.219,.41,.16,.172,.836)
        if j in (1,2,4):
            tube(b,9,IRON,(x,-5.453,2.724),(x,-5.453,2.543),.02,6)
            tube(b,9,IRON,(x,-5.453,2.48),(x,-5.453,2.573),.134,9,.047)
            tube(b,12,CREAM,(x,-5.453,2.401),(x,-5.453,2.492),.063,8)


def stores(g,b,recipe,design):
    """Keep the occupied upstairs terrace clear. Equipment goes on the side
    opposite the existing solar heater. Corners line up with the pier grid."""
    style,s,trade,allocation=recipe
    c=FINISH[design%len(FINISH)]
    tone=SHUTTERS[(design+trade)%len(SHUTTERS)]
    if style=='shop':
        x=-s*2.423
        h=6.555
        if design in (0,5,3):
            cap(g,51,CREAM,x,1.061,h,3.235,4.17,1.912)
            if design==3:
                pitched(g,b,x,1.061,h+1.919,3.671,4.609,.794,WOOD,5,c,0.,False)
            else:
                cap(g,55,c,x,1.061,h+1.912,3.573,4.65,.231)
            vent(b,x,-1.141,h+1.043,1.944,.751,-1,tone)
            flue(g,b,x-s*.82,2.703,h+1.914,h+2.916,design==0)
        elif design in (2,6):
            # Side gallery above the flat roof with an open lath canopy.
            for a in (-1,1):
                for j in (-1,1):
                    box(g,4,tone,x+a*1.657,.079+1.913*j,h+1.175,.146,.148,2.35)
                box(g,4,WOOD,x+a*1.657,.079,h+2.331,.13,4.25,.216)
            if design==6:pitched(g,b,x,.079,h+2.43,3.922,4.472,1.13,WOOD,5,c)
            else:
                for y in np.linspace(-1.894,2.045,13):
                    box(b,4,WOOD,x,y,h+2.489,3.842,.117,.137)
        else:
            for j in range(1+design%2):
                u=x+(j-.5)*1.87
                tube(g,9,ZINC,(u,1.127,h),(u,1.127,h+1.614),.716,14)
                tube(b,9,tone,(u,1.127,h+1.617),(u,1.127,h+1.943),.742,14,.15)
                for z in (.246,1.425):
                    tube(b,9,IRON,(u,1.127,h+z),(u,1.127,h+z+.05),.747,14)
                tube(b,9,IRON,(u,1.795,h+1.42),(u,2.344,h+.112),.055,6)
        for a in (-1,1):
            u=3.4*a
            if (design+a)%3:
                b.beam(55,c,(u,-2.747,6.235),(u,-3.882,5.93),2.369,.082,(1,0,0))
                for v in (u-.982,u+.982):
                    b.beam(9,IRON,(v,-2.753,5.673),(v,-3.785,5.894),.048,.054,(1,0,0))
            else:
                for y in np.arange(0,1.,.18):
                    box(b,4,tone,u,-2.734,5.844-y,1.94,.144,.111)
            drain(b,a*5.072,4.151,0.,h-.149)
        box(g,59,tone,0,-2.963,6.441,10.414,.174,.217)
        return
    # Market halls have four existing roof structures. Vary the projecting
    # pier and lantern displays on the front without obscuring the shop name.
    if trade==2:
        x=s*2.005
        cap(g,51,CREAM,x,.808,4.171,3.491,3.681,1.915)
        cap(g,55,c,x,.808,6.086,3.761,4.064,.179)
        vent(b,x,-1.174,5.143,2.534,.787,-1,c)
    for a in (-1,1):
        u=4.951*a
        box(g,59,tone,u,-4.293,1.538,.492,.253,3.05)
        for t in np.linspace(0.,1.48,6):
            box(b,4,TEAK,u,-4.477,1.08+t,.536,.124,.078)
        if design%2 or a*s>0:
            u=a*4.382
            b.beam(9,IRON,(u,-4.237,3.535),(u,-5.274,3.535),.048,.066,(1,0,0))
            tube(b,9,ZINC,(u,-5.133,3.546),(u,-5.133,3.226),.025,6)
            tube(b,9,IRON,(u,-5.133,3.16),(u,-5.133,3.276),.205,12,.071)
            tube(b,12,(.71,.495,.219),(u,-5.133,3.038),(u,-5.133,3.159),.084,9)
    box(g,9,IRON,0,-5.669,2.681,10.874,.176,.174)

