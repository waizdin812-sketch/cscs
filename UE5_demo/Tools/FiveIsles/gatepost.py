"""Two-way shop blades at the entrance, lighted gate posts and paved walks.
Lettering and counters draw their name from the same registered shop slot.
"""
from math import atan2,pi
import numpy as np
from forms import (Shape,ASH,CEDAR,CREAM,NUT,DARK,BRONZE,BRASS,TEAL,MIST,LAMP,WHITE,
                   GREY,GLAZE,PLUM,LEAF,srgb,tone)
from backlots import (SLATE,CITRON,SHED_RED,BRICK,COAL,SILVER,TEAK,REEF,GALV,
                       OCHRE,PEACH,CHAR,STONE,COPPER,PINE,IVY,STRAW)
from placards import type_line
from verges import app_width

COLOUR={
    'N':(PINE,SHED_RED,SLATE,COPPER),'W':(BRICK,IVY,TEAL,STRAW),
    'S':(TEAL,PEACH,REEF,OCHRE),'E':(COAL,PLUM,BRICK,SLATE)
}
FACE=srgb('182026')

def lantern(a,c,x,y,z,frame=False):
    a.block(-91,COAL,x,y,z+.147,.311,.267,.041)
    a.block(-91,COAL,x,y,z-.134,.298,.26,.066)
    a.block(-123,LAMP,x,y,z,.232,.198,.229)
    if frame:
        for s in (-1,1):
            for t in (-1,1):
                a.block(-91,c,x+s*.119,y+t*.101,z,.029,.028,.244)

def blade(mode,c,boards):
    a=Shape()
    if mode==4:
        a.block(81,STONE,.0,.0,.189,.571,.547,.402)
        a.block(91,COAL,.0,.0,1.786,.182,.185,3.358)
        a.block(91,c,.0,.0,3.327,1.912,.299,.171)
        a.block(-110,LAMP,.0,.0,3.209,1.931,.325,.056)
        for j in range(boards):
            z=2.852-j*.625
            a.block(91,c,.0,.0,z,1.782,.28,.599)
            for s in (-1,1):
                a.block(-91,FACE,.0,s*.146,z,1.705,.043,.485)
        return a
    posts=(-1.269,1.269) if mode!=2 else (.0,)
    wood=mode in (0,1)
    yoke=TEAK if wood else COAL
    for x in posts:
        a.block(81,STONE,x,.0,.219,.524,.498,.449)
        a.block(87 if wood else 91,yoke,x,.0,1.818,.21,.222,3.323)
        for z in (.497,1.131,3.262):
            a.block(-91,BRONZE if wood else SILVER,x,.0,z,.271,.266,.114)
        if mode==3:lantern(a,BRASS,x,.0,3.621,True)
    if mode==0:
        for s in (-1,1):
            a.strut(92,c,(.0,.0,4.519),(1.937*s,.0,3.513),1.186,.123)
            a.strut(87,TEAK,(.0,.0,4.312),(1.912*s,.0,3.341),.169,.182)
        a.block(87,NUT,.0,.0,3.414,3.872,.251,.203)
        a.block(87,TEAK,.0,.0,3.898,.166,.144,.984)
    elif mode==1:
        a.block(87,TEAK,.0,.0,3.469,3.789,.242,.228)
        for s in (-1,1):
            a.strut(87,NUT,(1.269*s,.0,2.6),(1.767*s,.0,3.42),.141)
            a.block(-87,c,1.79*s,.0,3.519,.091,.29,.255)
    elif mode==2:
        # A round beacon, a hollow steel pylon and three light strips.
        # Keep the pylon inside the sign. Both lettering faces stand
        # 185 mm off the midline and need to clear the steel flange.
        a.block(91,COAL,.0,.0,1.886,.548,.214,3.748)
        a.pole(91,c,(.0,-.182,3.938),(.0,.182,3.938),.658,n=18)
        a.pole(-123,LAMP,(.0,-.197,3.938),(.0,.197,3.938),.493,n=18)
        for side in (-1,1):
            for j in range(3):
                a.block(-91,c,.0,.199*side,3.936+.139*(j-1),.729-.153*abs(j-1),.033,.059)
    else:
        a.block(91,SILVER,.0,.0,3.414,3.632,.373,.207)
        a.block(-123,LAMP,.0,.0,3.327,3.526,.413,.071)
    for j in range(boards):
        z=2.837-j*.826
        a.block(92,c,.0,.0,z,3.507,.24,.773)
        for s in (-1,1):
            a.block(-91,FACE,.0,.137*s,z,3.376,.06,.634)
            a.block(-110 if j==0 else -123,LAMP,.0,s*.168,z+.346,3.301,.059,.034)
            for u in (-1,1):
                a.pole(-91,BRASS,(u*1.676,s*.163,z),(u*1.676,s*.187,z),.042,n=7)
    return a

def sign(plan,q,cases,shops,style):
    c=COLOUR[plan.coast][(style+plan.ward)%4]
    boards=min(2,len(shops))
    q.model(('yard.blade',style,c,boards),lambda:blade(style,c,boards),k=10)
    for direction in (.0,pi):
        field=q.shift(theta=direction)
        for j,h in enumerate(shops[:boards]):
            if style==4:
                type_line(field,cases,h.sign,min(.402,1.62/len(h.sign)),.0,-.185,2.852-j*.625)
            else:
                type_line(field,cases,h.sign,min(.584,3.119/len(h.sign)),.0,-.185,2.837-j*.826)

def plaque(q,cases,address,style):
    # A low service hatch for post and parcels, below a lit metal number.
    c=(TEAL,BRICK,SLATE,IVY)[style]
    def stand():
        a=Shape()
        a.block(81,STONE,.0,.0,.108,1.541,.698,.236)
        for s in (-1,1):
            a.block(87,TEAK,.541*s,.0,.823,.119,.127,1.343)
            lantern(a,BRONZE,.541*s,.0,1.644,True)
        a.block(91,c,.0,.0,.769,1.335,.49,.719)
        a.block(91,SLATE,.0,.0,1.143,1.424,.58,.103)
        a.block(-91,CHAR,.0,-.256,.941,.748,.043,.073)
        a.block(-91,BRASS,.0,-.291,.997,.829,.082,.044)
        a.block(91,c,.0,.0,1.354,1.353,.116,.327)
        a.block(-110,LAMP,.0,-.053,1.537,1.131,.166,.041)
        a.block(-91,FACE,.0,-.064,1.354,1.285,.041,.261)
        for j in range(5):a.block(-91,MIST,.483,-.263,.943-.086*j,.089,.052,.039)
        return a
    q.model(('yard.post',style),stand,k=10)
    type_line(q,cases,str(address),.221,.0,-.101,1.354)

def path_piece(mat,c,v):
    a=Shape()
    a.block(-mat,c,.0,.0,.008,1.,1.,.014)
    for s in (-1,1):
        a.block(-mat,tone(c,.56),.0,s*.463,.017,1.,.069,.013)
        if v:a.block(-mat,tone(c,1.18),.0,s*.391,.016,1.,.048,.009)
    return a

def walkway(p,plot,rng):
    """One distinct inlay at each step. The path across the court is
    broken at the central return so the paving never flickers at a join."""
    if plot.lot.elevated:return
    style=plot.rank%3
    mat,c=rng.choice({'W':[(87,TEAK),(84,STRAW),(82,BRICK),(81,CREAM)],
                      'N':[(84,ASH),(87,CEDAR),(81,GREY)],
                      'E':[(82,BRICK),(82,MIST),(81,SLATE),(81,STONE)],
                      'S':[(84,CREAM),(88,ASH),(82,TEAL),(84,STRAW)]}[plot.coast])
    width=rng.choice([1.523,1.611,1.961])
    lateral=[h.porch[0] for h in plot.doors if not h.side]
    back=plot.lane
    def part(x,y,x2,y2,z,wide):
        size=np.hypot(x-x2,y-y2)
        if size<.152:return
        # Use a fixed two-metre field length for long runs, to keep
        # the texture scale in the same range as the masonry around it.
        n=max(1,int(round(size/1.956)))
        for j in range(n):
            t=(j+.5)/n
            p.model(('path.inlay',mat,c,style),lambda:path_piece(mat,c,style),
                    x+t*(x2-x),y+t*(y2-y),z,atan2(y2-y,x2-x),10,
                    size=(size/n,wide,1.),hard=False)
    if lateral and (len(lateral)>1 or abs(lateral[0])>2.96):
        x0,x1=min(0.,min(lateral))-.754,max(0.,max(lateral))+.754
        part(x0,back,x1,back,.0,width)
    if back>4.:
        # Pedestrians keep to the sides of a wide central drive.
        for s in (-1,1):part(2.316*s,.869,2.316*s,back-width*.5,.0,1.293)
    for h in plot.doors:
        u,v=h.porch
        a,b=h.at(h.entry,-2.062)
        if h.side:
            start=h.side*(2.986 if back>4. else 0.)
            part(start,v,a,b,.003,1.479)
        else:part(u,min(v,back+width*.5),a,b,.003,1.476)
