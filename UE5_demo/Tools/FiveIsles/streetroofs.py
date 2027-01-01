"""Deep eaves, street galleries and service roofs of the outer approaches."""
import math
import numpy as np
from parcels import Plot,Shape,ASH,NUT,CEDAR,BRASS,BRONZE,CREAM,WHITE,MIST,GREY,BLACK,DARK,COPPER,LAMP,GLAZE
from forms import tone,srgb,pi,TEAL,LEAF,PLUM
from masonry import Shell,RISE
from postmarks import DEPARTMENTS,SUPPORT,HOME
from placards import nameplate,type_line
from streetdress import air_cond

SLATE=srgb('354852')
ASPHALT=srgb('4a5255')
WALL=srgb('bcb3a2')
STEEL=srgb('536066')
VARNISH=srgb('653b28')
CEMENT=srgb('867f75')
STAIN=srgb('8a5140')
LIME=srgb('dde0cd')

def snowlight(state,active):
    # Only a working porch fixture enters the pooled road-light selection.
    lens=-110 if active else -123
    a=Shape()
    c=[BRASS,SLATE,BRONZE][state]
    a.block(91,SLATE,0.,.0,.0,.133,.057,.386)
    if state==0:
        a.strut(-90,c,(0,0,.0),(0,-.427,.148),.044)
        a.pole(-90,c,(0,-.427,.15),(0,-.427,.0),.023)
        a.drum(-91,SLATE,0,-.427,-.07,.182,.092,10,.119)
        a.globe(lens,LAMP,(0,-.427,-.089),.106,n=9,high=.9)
    elif state==1:
        a.block(-91,c,0.,-.061,.0,.253,.166,.417)
        for j in range(3):
            a.block(lens,LAMP,0.,-.157,j*.096-.096,.198,.046,.068)
    else:
        a.drum(90,c,.0,-.107,-.243,.097,.473)
        for z in (-.185,.13):
            a.drum(lens,LAMP,.0,-.107,z,.103,.044)
    return a

def gatehood(style,coast):
    a=Shape()
    width=1.561 if style!=1 else 1.89
    colour={'N':SLATE,'E':PLUM,'S':TEAL,'W':STAIN}[coast]
    # Stand clear of the opening arc and the transom on the street.
    if style==0:
        for sign in (-1,1):
            x=sign*width
            a.strut(95,colour,(.0,-.874,3.371),(x,-.874,2.809),1.873,.102)
            for y in (-.244,-1.748):
                a.strut(87,VARNISH,(0.,y,3.29),(x,y,2.749),.114,.122)
            a.strut(87,NUT,(x*.844,-.144,2.258),(x*.844,-1.467,2.718),.114,.122)
            a.block(-92,STEEL,x,-.922,2.784,.148,1.899,.184)
        a.pole(92,colour,(.0,-.021,3.377),(.0,-1.803,3.377),.091,cap=True)
    elif style==1:
        # Light canvas over the front opening. The edge scallops are
        # separate from the two folding tubular stays.
        for j in range(9):
            x=width*((j-4)/4.5)
            c=colour if j%2==0 else tone(CREAM,.846)
            a.strut(96,c,(x,-.106,3.026),(x,-1.693,2.693),width*2./9.+.002,.064)
            a.block(-96,c,x,-1.677,2.621,width*2./9.,.066,.144)
        for side in (-1,1):
            a.pole(-91,STEEL,(width*side*.955,-.163,2.15),(width*side*.955,-1.632,2.671),.026)
    elif style==2:
        for side in (-1,1):
            x=width*side
            a.strut(91,STEEL,(x,-.154,3.062),(x,-1.451,2.69),.045)
            a.block(91,STEEL,x,-.817,2.65,.082,1.419,.136)
        a.block(111,GLAZE,.0,-.788,2.657,3.04,1.365,.074)
        a.block(91,DARK,.0,-1.483,2.652,3.209,.084,.094)
    else:
        a.block(87,VARNISH,0,-.858,2.769,3.216,1.693,.176)
        a.block(92,colour,0,-.877,2.889,3.294,1.77,.109)
        for j in range(7):a.block(-87,ASH,(j-3)*.483,-.896,2.677,.113,1.659,.131)
        for sign in (-1,1):
            a.block(87,NUT,sign*1.314,-.34,2.412,.117,.119,.833)
            a.strut(87,NUT,(sign*1.313,-.359,2.117),(sign*1.313,-1.149,2.662),.103)
    return a

def loggia(style):
    a=Shape()
    iron=style==1
    mat,c=(91,SLATE) if iron else (87,VARNISH if style==0 else NUT)
    stone=81 if iron else 87
    a.block(stone,GREY if iron else CEDAR,.0,-1.129,-.08,4.386,2.311,.146)
    a.block(mat,c,.0,-2.25,-.121,4.447,.136,.293)
    for s in (-1,1):
        x=s*2.139
        a.block(mat,c,x,-1.114,-.113,.124,2.268,.263)
        a.baluster(mat,c,(x,-.179,.0),(x,-2.211,.0),height=.984,spacing=1.047)
        a.strut(mat,c,(s*1.918,-.22,-.634),(s*1.918,-2.12,-.135),.13)
    a.baluster(mat,c,(-2.135,-2.235,.0),(2.135,-2.235,.0),height=.987,spacing=1.126)
    if style==1:
        for j in range(3):
            a.block(111,GLAZE,(j-1)*1.414,-2.184,.519,1.369,.062,.764)
    if style==2:
        for j in range(4):a.block(87,tone(ASH,1.11),.0,-2.223,.231+j*.181,4.261,.108,.073)
    return a

def upstairs(b,door):
    from joinery import make
    v=door.theme%5
    for j in b.gallery:
        p=b.floor(j).shift(door.entry)
        k=1 if door.coast=='E' else 2 if door.coast=='S' else 0
        p.model(('road.loggia',k),lambda:loggia(k),k=10)
        for s in (-1,1):
            style='flowers' if (v+j)%3==0 else 'chair' if s>0 else 'planter'
            make(p,style,1.461*s,-1.26,-s*1.169,var=(v+j)%3,k=10)
        p.checkpath(b.label+'gallery'+str(j),[(.0,1.526,.0),(.0,-1.546,.0)])
        p.shot('bay'+str(door.key)+'_'+str(j),.0,-1.316,.0,-74.,-15.,hour=16.436)

def flue(v):
    a=Shape()
    c=[STAIN,SLATE,CEMENT,STEEL][v]
    if v==3:
        a.drum(91,STEEL,0.,.0,-1.058,.218,2.27)
        for z in (-.123,.55,1.116):
            a.drum(91,GREY,.0,.0,z,.253,.061)
        a.drum(91,DARK,.0,.0,1.196,.219,.27,9,.128)
        return a
    a.block(80 if v==0 else 81,c,.0,.0,-.032,.724,.661,2.12)
    for z in (.24,1.029):a.block(81,GREY,0.,.0,z,.841,.749,.124)
    for s in (-1,1):
        a.drum(91,STEEL,s*.192,.0,1.049,.146,.366,10)
        a.drum(91,DARK,s*.192,.0,1.419,.183,.041,10)
    return a

def receiving(v):
    # Dipoles share a stub mast and a triangular support spider.
    a=Shape()
    a.drum(91,STEEL,.0,.0,-.877,.096,3.943,7,.052)
    a.pole(91,DARK,(-1.,0,2.97),(1.,0,2.97),.028)
    for j in range(7):
        x=-.926+j*.301
        r=.241+.069*j
        a.pole(-91,MIST,(x,-r,3.016),(x,r,3.016),.023,n=6)
    for x,y in ((.54,-.54),(-.54,-.54),(.0,.668)):
        a.strut(91,STEEL,(x,y,-.676),(.0,.0,.834),.052)
    a.block(91,DARK,.0,.0,1.962,.221,.158,.291)
    return a

def solar(heater):
    a=Shape()
    for x in (-1.141,1.141):
        a.strut(91,DARK,(x,-.83,.019),(x,-.83,.322),.071)
        a.strut(91,DARK,(x,.781,.0),(x,.781,1.171),.081)
        a.strut(91,STEEL,(x,-.89,.274),(x,.811,1.188),.094)
    for s in (-1,1):
        a.strut(92,SLATE,(s*.708,-.931,.351),(s*.708,.872,1.283),1.376,.095)
        for j in range(7):
            x=s*.708+(j-3)*.207
            a.strut(-91,MIST,(x,-.933,.408),(x,.868,1.341),.021)
        for j in range(9):
            y=-.889+.216*j
            a.block(-91,MIST,s*.708,y,.831+y*.516,1.373,.021,.017)
    if heater:
        a.pole(91,WALL,(-1.389,.799,1.458),(1.376,.799,1.458),.241,n=14)
        for s in (-1,1):
            a.pole(-91,SLATE,(s*1.121,.799,1.458),(s*1.16,.799,1.458),.252,n=14)
            a.strut(90,BRONZE,(s*1.344,.844,1.453),(s*1.139,1.201,-.076),.05)
    return a

def housing(p,b,h,cases):
    # Fit a shallow joist sandwich above the pier caps, instead of a
    # deep solid plinth through the underside of an elevated timber deck.
    if not b.base:
        def under():
            a=Shape()
            a.block(81,CEMENT,.0,h.d*.5,-.208,h.w+.011,h.d+.01,.361)
            a.block(b.inner,ASH if b.inner==112 else CREAM,.0,h.d*.5,-.041,h.w-.017,h.d-.024,.082)
            return a
        b.front.model(('shore.slab',h.module,b.inner),under,k=10,dry=True)
    nameplate(b.front,cases,h)
    if not h.sign and not b.gallery:
        hood=(h.plan+(h.coast=='S'))%4
        if hood==2 and h.coast in ('W','N'):hood=0
        if h.job in ('cargo','tanks','forge'):hood=3
        b.front.model(('gatehood',hood,h.coast),lambda:gatehood(hood,h.coast),h.entry,k=10)
    side=1 if h.entry<0 else -1
    v=h.theme%3
    lit=bool(h.sign) or h.job in ('watch','radio','tanks') or h.theme%3==0
    b.front.model(('doorlight',v,lit),lambda:snowlight(v,lit),h.entry+side*1.043,-.22,2.159,.0,10)
    # Enamel address number fixed to the door surround, below the awning.
    def plate():
        a=Shape()
        a.block(91,STEEL,0.,.0,0.,.784,.062,.216)
        a.block(-91,srgb('182026'),.0,-.039,0.,.741,.024,.179)
        for s in (-1,1):a.block(-90,BRASS,s*.341,-.062,.0,.025,.022,.127)
        return a
    x=h.entry+side*1.291
    b.front.model(('route.number',),plate,x,-.268,1.594,.0,10)
    type_line(b.front,cases,str(h.key),.129,x,-.325,1.594)
    upstairs(b,h)
    roof=b.floor(b.levels)
    if b.s.pitch:
        side_span=h.w if b.gable else h.d
        pitch=min(b.s.pitch,10.5/side_span)
        high=.383+pitch*side_span*.323
        x,y=(h.w*.177,h.d*.661) if b.gable else (h.w*.26,h.d*.677)
        x*=side
        if h.job in ('radio','watch') or (h.theme==2 and h.coast=='E'):
            roof.model(('radiohead',),lambda:receiving(0),x,y,high,.0,10)
        elif h.coast!='S' or h.job in ('bake','grill','soup','smoke','meal'):
            v=3 if h.job not in HOME and h.plan%2 else h.theme%3
            roof.model(('flue',v),lambda:flue(v),x,y,high,.0,10)
    else:
        if h.job=='radio' or h.plan%4==2:
            roof.model(('radiohead',),lambda:receiving(0),h.w*.29*side,h.d*.623,.0,.0,10)
        else:
            n=1 if h.w<11. else 2
            for j in range(n):
                u=(h.theme+j)%4
                roof.model(('box.ac',u),lambda:air_cond(u),side*(h.w*.5-1.67),h.d-1.384-j*1.64,.0,.0,10)
        if h.plan%3 or h.coast=='S':
            heat=h.coast in ('S','W')
            roof.model(('collector',heat),lambda:solar(heat),-side*h.w*.214,h.d*.416,.0,.0,10)

def construct(p,h,cases):
    high=h.job in DEPARTMENTS
    category=DEPARTMENTS[h.job][1] if high else SUPPORT[h.job][1]
    hours=DEPARTMENTS[h.job][-2:] if high else (.0,24.)
    brief=DEPARTMENTS[h.job][0] if high else SUPPORT[h.job][0].split()[0]
    tags=' '.join([h.region.name+'区',h.region.edge,'沿线',brief])
    hang=h.floors>=2 and h.module in 'ABCL' and h.job in HOME and h.theme%3!=1
    apt=(1,) if hang else ()
    if hang and h.floors>2 and h.plan%2:apt=(1,2)
    well=math.copysign(h.w*.5-2.711,1. if h.plan%2 else -1.) if h.floors>1 else .0
    wood=h.job in HOME or h.coast in ('N','W') and h.job in ('bake','coffee','tea','book')
    perched=h.lot.elevated
    b=Shell(p,h.key,h.coat,h.w,h.d,h.floors,elevation=.083 if perched else .097,
            entry=h.entry,well=well,shop=high,inner=112 if wood else 81 if h.theme%2 else 89,
            gable=h.plan%3!=2,awnings=high and not hang,deck_entry=perched,base=not perched,gallery=apt)
    b.build(category,h.title,extra=tags,hours=hours)
    housing(p,b,h,cases)
    return b

