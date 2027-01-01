"""Landmarks for lived-in working yards on the new roads.
The open side of each group faces local -Y. Datum is the top of
the cobbles or planks. Key fixtures are modelled in both distance bands.
"""
from math import pi,cos,sin
from functools import lru_cache
import numpy as np
from forms import (Shape,srgb,tone,BLACK,DARK,BRASS,BRONZE,CEDAR,ASH,NUT,WHITE,MIST,GLAZE,CREAM,
                   PLUM,TEAL,COPPER,LEAF,PAPER,GREY,DENIM,RUBBER,LAMP)
from parks import SLATE,CHAR,STONE,SALT,BRICK,IVY,GRAIN,PINE,SCORIA,STRAW,MOSS,bench_mesh
from forecourts import SAND,SHED_RED,OCHRE,SAFETY,ENAMEL,SHINGLE,LOAM
from benchstock import object_model
from yardcraft import WINGS
from waysides import snow_kit,net_shade,reef_rack,newsbox,snow_porch,goods_corner,city_cantilever

GALV=srgb('928f80')
SILVER=srgb('b3ae9d')
RUST=srgb('9c482e')
COAL=srgb('333c40')
TEAK=srgb('91613c')
REEF=srgb('567d80')
CITRON=srgb('cea349')
VINE=srgb('859144')
TAR=srgb('36383b')
PEACH=srgb('d17645')
AQUA=srgb('50a698')
GLINT=srgb('dadbc5')

def hoop(a,m,c,z,r,h=.063,x=0.,y=0.,n=24):
    a.lathe(m,c,(x,y,z),[(r-.054,.0),(r,.0),(r,h),(r-.054,h)],n)

def ladder(a,p,h,n=0):
    x,y,z=p
    for s in (-1,1):
        a.block(91,GALV,x+.293*s,y,z+h*.5,.047,.073,h)
        for t in np.linspace(.479,h-.641,max(2,n)):
            a.block(-91,COAL,x+.293*s,y+.154,z+t,.066,.36,.066)
    for t in np.arange(.312,h-.21,.346):
        a.pole(-91,SILVER,(x-.292,y,z+t),(x+.293,y,z+t),.021,n=7)

def water_tower(v,lite=False):
    a=Shape()
    wall=(TEAK,REEF,GALV)[v];cap=(PINE,BRICK,COAL)[v]
    h=(4.431,6.643,5.261)[v]
    n=12 if lite else 24
    for s in (-1,1):
        for t in (-1,1):
            x,y=1.413*s,1.413*t
            a.block(81,STONE,x,y,.242,.734,.734,.513)
            a.strut(91,SLATE,(x,y,.484),(x*.792,y*.792,h),.21)
            if not lite:a.block(-91,CHAR,x,y,.553,.441,.443,.125)
            u=(x,y,.772)
            w=((-x if s==t else x)*.819,(y if s==t else -y)*.819,h-.211)
            a.strut(91,BRONZE,u,w,.108)
            if not lite:
                a.strut(-91,COAL,(u[0],u[1],w[2]),(w[0],w[1],u[2]),.038)
                a.strut(91,SLATE,(x*.89,y*.89,h*.538),(-x*.89,y*.89,h*.538),.091)
    a.drum(91,CHAR,0,0,h-.178,1.886,.288,n)
    a.drum(87 if v==0 else 92,wall,0,0,h,1.617,2.961,n,1.683)
    a.drum(92,cap,0,0,h+2.953,1.933,1.03,n,.278)
    a.drum(91,GALV,0,0,h+3.911,.319,.46,n)
    a.drum(92,cap,0,0,h+4.339,.49,.261,n,.084)
    if not lite:
        for j in range(6):hoop(a,-91,COAL,h+.211+.518*j,1.65+.0113*j)
        if v==0:
            for j in range(24):
                t=j*pi/12
                a.strut(-87,NUT,(1.617*cos(t),1.617*sin(t),h+.11),(1.679*cos(t),1.679*sin(t),h+2.938),.044)
        for j in range(17):
            t=-1.33+5.798*j/16
            x,y=1.827*cos(t),1.827*sin(t)
            a.block(91,GALV,x,y,h+.583,.053,.054,1.024,t)
            if j:
                for level in (.646,1.029):a.strut(-91,COAL,(last[0],last[1],h+level),(x,y,h+level),.061)
            last=x,y
        ladder(a,(.0,-1.986,.413),h+.724,4)
        a.block(81,STONE,.0,-1.993,.18,.861,.501,.359)
        a.block(91,GALV,.0,.0,.826,.681,.645,1.669)
        a.drum(91,COAL,0,0,1.634,.148,h-1.771,n)
        for r in (1.864,h-1.212):a.drum(-91,COPPER,.0,.0,r,.193,.095,14)
        a.pole(91,BRICK,(0,-.307,1.204),(0,-.641,1.204),.136)
    return a

def granary(v,lite=False):
    a=Shape()
    cap=(SHED_RED,PINE,CITRON)[v]
    metal=(SILVER,GALV,MIST)[v]
    n=14 if lite else 28
    for j,h in enumerate(((7.74,6.04),(5.79,8.58),(8.62,8.62))[v]):
        x=(j-.5)*4.74
        a.drum(81,GREY,x,.0,-.085,2.248,.593,n)
        a.drum(91,metal,x,.0,.407,2.107,h-.419,n)
        a.drum(92,cap,x,.0,h-.057,2.227,1.316,n,.413)
        a.drum(91,COAL,x,.0,h+1.228,.474,.423,n)
        if lite:continue
        for z in np.arange(.817,h-.059,.47):hoop(a,-91,GALV,z,2.148,.076,x)
        for jn in range(0,28,2):
            t=jn*2*pi/28
            a.pole(-91,CHAR,(x+2.124*sin(t),2.124*cos(t),.374),
                   (x+2.124*sin(t),2.124*cos(t),h),.033,n=6)
        a.block(91,cap,x,-2.09,1.294,1.017,.244,1.784)
        for s in (-1,1):
            a.block(-91,COAL,x+.513*s,-2.172,1.211,.078,.181,1.971)
        for i in range(10):
            a.block(-91,tone(cap,1.27),x,-2.223,.653+.146*i,.888,.067,.072)
    apex=10.834+v*.317
    a.block(91,SLATE,.0,.0,apex*.5,.376,.46,apex)
    a.block(81,GREY,.0,.0,.451,.803,.986,.902)
    a.block(91,cap,.0,.0,apex,1.016,.928,.733)
    for i,h in enumerate(((7.74,6.04),(5.79,8.58),(8.62,8.62))[v]):
        x=(i-.5)*4.74
        a.pole(91,SILVER,(.0,.0,apex),(x,.0,h+1.594),.173,n=9)
    if not lite:
        ladder(a,(.0,-.414,.968),apex-1.266,6)
        a.drum(91,TAR,0.,0.,apex+.371,.134,.138,12)
        a.globe(-123,SHED_RED,(.0,.0,apex+.554),.109,n=8)
    return a

def polytunnel(v,lite=False):
    # Open on both ends. Curved glazing stops above the gravel base.
    a=Shape()
    c=(TEAL,LEAF,BRONZE)[v]
    def rib(y,t,r=2.512):return (r*cos(t),y,1.224+r*sin(t))
    for s in (-1,1):
        a.block(81,STONE,s*2.466,.0,.339,.239,7.86,.69)
        a.block(91,c,s*2.466,.0,.724,.27,7.871,.145)
        a.block(111,GLAZE,s*2.508,.0,1.003,.04,7.801,.462)
        a.block(87,NUT,s*1.563,.0,.272,1.542,7.554,.532)
        a.block(86,LOAM,s*1.563,.0,.537,1.408,7.496,.081)
        if not lite:
            for j in range(4):
                a.block(-87,TEAK,s*1.563,-3.59+j*2.39,.571,1.501,.089,.107)
            a.block(-91,GALV,s*1.475,.0,2.412,.039,7.992,.041)
            for j in range(8):
                a.pole(-87,TEAK,(s*1.471,j-3.451,.567),(s*1.476,j-3.451,2.409),.023,n=5)
    n=8 if lite else 16
    for i in range(n):
        p,q=i*pi/n,(i+1)*pi/n
        a.face(111,tone(GLAZE,.894+.044*(i%3)),
               [rib(-3.897,p),rib(-3.897,q),rib(3.897,q),rib(3.897,p)])
    for y in np.linspace(-3.923,3.923,3 if lite else 7):
        for i in range(n):
            a.strut(91,SILVER,rib(y,i*pi/n),rib(y,(i+1)*pi/n),.084,.117)
        for s in (-1,1):a.block(91,SILVER,s*2.511,y,.939,.105,.104,.634)
    for t in np.linspace(.0,pi,5 if lite else 9):
        a.strut(91,c,rib(-3.962,t),rib(3.962,t),.079)
    a.block(91,c,.0,.0,3.781,.223,7.993,.093)
    for s in (-1,1):
        for sign in (-1,1):
            a.block(91,c,sign*.891,s*3.924,1.749,.12,.142,3.518)
        a.block(91,GALV,.0,s*3.924,2.49,4.349,.12,.103)
    return a

def shed(v,lite=False):
    # A double drain, a shallow offset mono-pitch or a canvas sail.
    a=Shape()
    cap=(SHED_RED,REEF,STRAW)[v]
    w=3.834
    b=2.526
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*(w-.476),t*(b-.363)
            h=3.282 if v!=1 else 3.717-.354*t
            a.block(81,STONE,x,y,.219,.531,.5,.453)
            a.block(87 if v!=1 else 91,TEAK if v!=1 else GALV,x,y,h*.5,.211,.189,h)
            if not lite:
                a.strut(91,COAL,(x,y,h-.986),(x*.694,y,h-.091),.114)
                a.strut(91,COAL,(x,y,h-.983),(x,y*.561,h+.041 if v==1 and t>0 else h-.139),.112)
                a.block(-91,COAL,x,y,.558,.247,.223,.191)
        a.block(91,COAL,.0,s*2.169,3.257 if v!=1 else 3.687-.354*s,7.511,.192,.183)
    if v!=1:
        for t in (-1,1):
            a.strut(92 if v==0 else 96,cap,(.0,.0,4.493),(w*t,.0,3.265),5.181,.166)
            if not lite:
                for j in range(12):
                    a.strut(-91,tone(cap,1.346),(.03*t,-2.492+j*.453,4.594),
                            (w*t,-2.492+j*.453,3.365),.047,.062)
                for j in range(3):
                    a.strut(87,NUT,(.0,(j-1)*2.431,4.282),(w*t,(j-1)*2.431,3.083),.139,.154)
        a.block(92,SLATE,.0,.0,4.556,.22,5.328,.121)
    else:
        a.strut(92,REEF,(.0,-2.583,4.268),(.0,2.583,3.457),7.964,.239)
        if not lite:
            for i in range(16):
                x=-3.823+i*.51
                a.strut(-91,GLINT,(x,-2.582,4.393),(x,2.582,3.582),.061,.041)
            a.pole(91,GALV,(-4.,2.599,3.331),(4.,2.599,3.331),.117)
            a.drum(91,GALV,3.535,2.592,.0,.102,3.363,9)
    if not lite:
        for t in (-1,1):
            a.drum(-91,COAL,t*1.575,.0,2.943,.025,1.064 if v==1 else .91,6)
            a.drum(-91,SLATE,t*1.575,.0,2.837,.317,.186,11,.149)
            a.globe(-123,LAMP,(t*1.575,.0,2.819),.183,n=8,high=.631,rows=4)
    return a

def joinery_shop(v,lite=False):
    a=shed(v,lite)
    for s in (-1,1):
        a.block(87,NUT,s*2.71,.443,.552,.121,2.832,1.121)
        a.block(87,NUT,s*2.06,.443,.552,.101,2.832,1.121)
        for j in range(9):
            z=.159+.137*j
            d=3.73-.113*((j+v)%5)
            a.block(87,(CEDAR,TEAK,ASH)[(j+v)%3],s*2.396,.627,z,.554,d,.126)
            if not lite:a.block(-87,ASH,s*2.396,.622-d*.5,z,.538,.025,.114)
    if not lite:a.extend(object_model('saw',v),(.0,1.143,.0))
    return a

def drying(v,lite=False):
    a=Shape()
    for s in (-1,1):
        x=s*2.601
        a.block(87,NUT,x,.0,1.253,.156,.169,2.506)
        a.drum(91,GALV,x,.0,.0,.178,.362,9)
        a.block(87,CEDAR,x,.0,2.319,.116,1.74,.148)
        for t in (-1,1):
            a.strut(87,TEAK,(x,.0,1.849),(x,.632*t,2.288),.083)
    for row,y in enumerate((-.628,.604)):
        def pt(x):return np.array((x,y,2.339-.174*(1.-(x/2.597)**2)))
        for j in range(8):
            a.strut(-91,BRONZE,pt((j-4)*.651),pt((j-3)*.651),.021)
        for i in range(5):
            x=(i-2)*.963
            t=(i+row*3+v)%7
            if t==1:continue
            c=(WHITE,CREAM,CITRON,MIST,PEACH,REEF,DENIM)[t]
            width=.411 if t%3 else .309
            height=1.092-.106*(t%4)
            def fold(j,z):
                u=x+width*(.333333*j-1.)
                return pt(u)+(0.,.087*z*cos(j*2.378+t)+.211*z,-height*z)
            for j in range(6):
                piece=[fold(j,.0),fold(j,1.),fold(j+1,1.),fold(j+1,.0)]
                a.face(-97,c,piece)
                a.face(-97,c,piece[::-1])
                if not lite:
                    a.strut(-97,tone(c,.617),fold(j,.899),fold(j+1,.899),.023,.054)
            if not lite:
                for s in (-1,1):
                    q=pt(x+width*.727*s)
                    a.block(-87,ASH,*q,.034,.046,.151)
    return a


def canoe(v,lite=False):
    # A pair of upside-down cedar hulls. The flared gunwale has a
    # different sheer and rocker from the rounded keel.
    a=Shape()
    for s in (-1,1):
        x=1.49*s
        a.block(87,TEAK,x,.0,.087,.248,2.373,.16)
        a.block(87,CEDAR,x,.18,1.172,.197,.202,2.313)
        for j in range(2):
            a.block(87,NUT,x,-.108,.596+j*1.128,.177,1.942,.15)
            a.strut(87,TEAK,(x,.16,.218+1.128*j),(x,-.948,.591+j*1.128),.121)
    rings=9 if lite else 18
    for i in range(2):
        color=(OCHRE,TEAL,SHED_RED,IVY)[(i+v)%4]
        def contour(k,t):
            f=k*2./rings-1.
            span=max(.064,1.-(abs(f)**(2.28+.345*i)))
            return 3.217*f,-.532+.468*span*cos(t),.616+1.128*i+.371*span*sin(t)+.248*f**4
        for k in range(rings):
            for j in range(8):
                t=j*pi/8
                u=(j+1)*pi/8
                quad=[contour(k,t),contour(k+1,t),contour(k+1,u),contour(k,u)]
                # Draw the inside in matt wood below the thin lacquer.
                a.face(89,color,quad)
                a.face(87,ASH,quad[::-1])
            for t in (.0,pi):a.strut(87,TEAK,contour(k,t),contour(k+1,t),.048,.059)
            if not lite:
                for t in (.348,pi-.348):a.strut(-91,CREAM,contour(k,t),contour(k+1,t),.023)
        if not lite:
            for k in (0,rings):
                a.pole(-87,NUT,contour(k,0.),contour(k,pi),.046,n=7)
            a.strut(-87,ASH,(-2.612,.367,.707+i*1.113),(2.334,.367,.721+i*1.113),.122,.039)
            a.block(-87,NUT,2.172,.367,.722+i*1.113,.817,.182,.068)
    return a

def cargo(v,lite=False):
    a=Shape()
    c=(REEF,OXIDE,TEAK)[v]
    a.block(92,c,.0,.0,1.344,5.973,2.345,2.483)
    for s in (-1,1):
        for j in (0,1):
            a.block(91,COAL,.0,1.177*s,.092+2.459*j,6.079,.132,.183)
            a.block(91,COAL,2.976*s,.0,.092+2.459*j,.13,2.311,.183)
        for t in (-1,1):
            a.block(91,COAL,2.994*s,1.183*t,1.316,.113,.122,2.629)
        if lite:continue
        for j in range(21):a.block(-92,tone(c,.772),-2.816+j*.28,1.185*s,1.349,.14,.084,2.231)
        a.block(-92,MIST,1.773*s,1.242*s,1.407,1.273,.038,.688)
        for j in range(6):a.block(-91,c,1.776*s+(.124 if j%2 else .0),1.264*s,1.207+.084*j,.812-.18*(j%2),.02,.041)
        for y in (.553,-.553):
            a.block(91,tone(c,.824),3.012*s,y,1.315,.074,1.06,2.224)
            for sign in (-1,1):
                u=y+sign*.306
                a.drum(91,SILVER,3.093*s,u,.16,.041,2.323,8)
                for j in range(4):
                    a.block(-91,COAL,3.103*s,u,.219+j*.705,.102,.169,.102)
            a.block(91,SILVER,3.146*s,y,.978,.059,.712,.059)
    return a

OXIDE=srgb('9b432f')

def fruitstall(v,lite=False):
    a=Shape()
    c=(SHED_RED,ENAMEL,PEACH)[v]
    for side in (-1,1):
        x=1.952*side
        for sign in (-1,1):
            height=2.674+.139*sign
            a.block(87,TEAK,x,sign*.873,height*.5-.007,.112,.118,height)
            a.strut(87,NUT,(x,sign*.87,1.891),(x*.741,sign*.87,2.501+.191*sign),.081)
        a.block(87,CEDAR,.0,side*.873,2.597+.139*side,4.172,.124,.114)
        a.block(87,NUT,x,.0,.469,.231,1.877,.112)
    for j in range(12):
        color=CREAM if j%2 else c
        x=(j-5.5)*.398
        a.strut(96,color,(x,-1.422,2.462),(x,1.234,2.894),.401,.054)
        a.block(-96,color,x,-1.409,2.352,.401,.076,.24)
        if not lite:
            a.pole(-96,color,(x,-1.429,2.259),(x,-1.392,2.259),.166,n=12)
    if not lite:
        # Separate scales, boxes and produce stay visible up close.
        tags=['fresh','dairy','fish']
        a.extend(object_model('offer:market:'+tags[v],v),(.0,-.459,.0))
        a.extend(object_model('crate',v),(-1.122,.41,.0),.08)
    else:a.block(87,CEDAR,.0,-.561,.462,2.84,.78,.924)
    return a

def crate_stack(v,lite=False):
    a=Shape()
    for j in range(3):
        x=(j-1)*1.383
        a.block(87,TEAK,x,.0,.127,1.24,1.164,.224)
        if not lite:
            for i in range(6):a.block(-87,CEDAR,x,(i-2.5)*.189,.241,1.271,.153,.052)
        for i in range(1+(v+j*2)%3):
            z=.612+i*.761
            c=(TAR,CEDAR,SAND,NUT)[(i+j+v)%4]
            a.block(87,c,x,.0,z,1.132,1.062,.729)
            if not lite:
                for u in (-.411,.411):a.block(-91,COAL,x+u,.0,z,.033,1.076,.741)
                a.block(-96,GLINT,x,-.539,z,.47,.02,.35)
                for row in range(4):
                    a.block(-91,DENIM,x-.039,-.554,z-.084+.053*row,.283-.079*(row%2),.022,.024)
                for s in (-1,1):a.block(-87,TEAK,x,.0,z+.274*s,1.166,1.109,.113)
    return a


def parasol(v,lite=False):
    a=Shape()
    a.drum(91,COAL,.0,.0,.0,.368,.136,12)
    a.drum(91,COAL,.0,.0,.128,.057,2.601,10)
    a.drum(87,TEAK,.0,.0,.841,.944,.085,22)
    a.drum(91,GALV,.0,.0,.729,.221,.118,9)
    a.drum(-91,BRASS,.0,.0,2.917,.084,.238,11)
    for j in range(10):
        tint=(PEACH,TEAL,CITRON)[v] if j%2 else CREAM
        t=j*2*pi/10
        u=(j+1)*pi/5
        def rim(t,z):return (1.911*cos(t),1.911*sin(t),z)
        a.face(-96,tint,[(.0,.0,3.041),rim(t,2.446),rim(u,2.446)])
        a.face(-96,tint,[rim(t,2.439),(.0,.0,3.034),rim(u,2.439)])
        a.face(-96,tint,[rim(t,2.446),rim(t,2.231),rim(u,2.231),rim(u,2.446)])
        if not lite:a.strut(-91,COAL,(.0,.0,2.989),rim(t,2.415),.039)
    if not lite:
        for i in range(4):
            t=i*pi*.5+.19*v
            if i==v and v>0:continue
            x,y=1.279*cos(t),1.279*sin(t)
            a.extend(object_model('chair',v),(x,y,.0),t-pi*.5+.013*i)
            a.drum(-85,MIST,.615*cos(t),.615*sin(t),.934,.139,.016)
            a.drum(-85,WHITE,.615*cos(t),.615*sin(t),.941,.071,.142)
            a.drum(-85,TEAK,.615*cos(t),.615*sin(t),1.076,.058,.011)
    return a

def picnic(v,lite=False):
    a=Shape()
    base=(IVY,SHED_RED,DENIM)[v]
    wood=(TEAK,ASH,CEDAR)[v]
    for s in (-1,1):
        x=s*.811
        for t in (-1,1):
            a.strut(87,base,(x,t*.792,.025),(x,t*.189,.839),.121,.114)
            a.block(-91,COAL,x,t*.789,.036,.185,.239,.066)
            if not lite:
                a.strut(87,base,(x,.0,.388),(.0,t*.146,.851),.08)
                a.pole(-91,BRONZE,(x-.112,t*.503,.391),(x+.112,t*.503,.391),.041,n=7)
        a.block(87,base,x,.0,.378,.134,2.054,.121)
        a.block(87,base,x,.0,.771,.137,.946,.115)
        for t in (-1,1):
            a.block(87,wood,.0,s*(.863+t*.1),.47,2.58,.191,.081)
    for i in range(5):
        a.block(87,tone(wood,.92+.08*(i%3)),.0,(i-2)*.211,.869,2.623,.197,.08)
    return a

def bench_row(v,lite=False):
    a=bench_mesh(v)
    if lite:return a
    # A pair of small waste hoppers share a frame instead of freestanding bags.
    a.block(91,COAL,1.988,.194,.532,.103,.123,1.064)
    for j in (0,1):
        y=.025
        x=1.773+j*.451
        a.block(91,(REEF,SLATE)[j],x,y,.478,.398,.431,.812)
        a.block(-91,COAL,x,y,.878,.422,.469,.042)
        a.block(-91,(CITRON,AQUA)[j],x,y,.984,.422,.469,.172)
        a.block(-91,TAR,x,-.132,.992,.262,.177,.061)
        a.block(-91,WHITE,x,-.198,.681,.298,.032,.094)
    return a

def raised(v,lite=False):
    a=Shape()
    w=(3.637,1.916,5.516)[v]
    d=(1.251,1.916,2.127)[v]
    m,c=((87,TEAK),(81,STONE),(80,BRICK))[v]
    a.block(m,c,.0,.0,.264,w,d,.561)
    a.block(86,LOAM,.0,.0,.538,w-.132,d-.139,.099)
    for s in (-1,1):
        a.block(m,tone(c,.64),.0,s*(d*.5-.057),.578,w,.166,.136)
        a.block(m,tone(c,.64),s*(w*.5-.066),.0,.578,.189,d-.241,.136)
    if not lite:
        for s in (-1,1):
            for t in (-1,1):
                a.block(91,COAL,s*(w*.5-.081),t*(d*.5-.067),.276,.218,.193,.587)
            for j in (0,1):
                a.block(-91,GALV,.0,s*d*.5,.149+.233*j,w+.047,.028,.043)
    return a

def hire(v,lite=False):
    a=Shape()
    for i in (-1,1):
        x=i*1.317
        a.drum(91,SLATE,x,.0,.0,.159,.303,10)
        a.drum(91,GALV,x,.0,.295,.077,2.113,11)
    a.block(91,DARK,.0,.0,.62,3.,.148,.124)
    a.block(91,DARK,.0,.0,1.912,3.,.148,.124)
    for j in range(5):
        t=(j-2)*.484
        c=(PEACH,CITRON,SHED_RED,DENIM,TEAL)[(v+j)%5]
        for s in (-1,1):
            y=s*.193
            a.strut(89,ASH,(t,y,.034),(t,y,2.326),.043,.046)
            a.strut(89,c,(t,y,1.923),(t,y,2.453),.215,.049)
            a.strut(89,c,(t,y,.054),(t,y,.568),.218,.051)
            a.pole(-91,COAL,(t,y,.967),(t,y,1.343),.034,n=6)
    return a

def watch(v,lite=False):
    a=Shape()
    c=(PINE,COAL,TEAL)[v]
    for s in (-1,1):
        x=1.836*s
        a.block(81,STONE,x,.0,.224,.534,.621,.473)
        a.block(87,NUT,x,.0,1.536,.193,.236,2.812)
        a.strut(87,TEAK,(x,0.,2.329),(x*.626,.0,2.916),.112)
    a.block(87,NUT,.0,.0,1.813,3.726,.154,1.945)
    for s in (-1,1):
        a.strut(92,c,(0.,.0,3.431),(.0,.811*s,2.828),4.438,.152)
        a.block(87,TEAK,.0,.0,1.776+s*.927,3.847,.193,.144)
    if not lite:
        # Survey panels. Diagrammatic trail, map folds and elevation bars.
        a.block(-96,CREAM,-.356,-.089,1.742,2.4,.019,1.541)
        for j in range(11):
            for k in range(2):
                def pt(i):return (-1.437+i*.211,-.139-k*.01,1.687+(.103*k+.266)*cos(i*.763+v+k)+.156*sin(i*1.61+k))
                a.strut(-91,REEF if not k else BRICK,pt(j),pt(j+1),.027)
            if j%2:a.pole(-91,OCHRE,pt(j),(pt(j)[0],-.177,pt(j)[2]),.056,n=7)
            a.block(-91,tone(c,1.712),-1.391+j*.202,-.136,1.163,.128,.032,.091+.133*sin(j*.51)**2)
        a.block(-96,c,1.241,-.089,1.738,.664,.041,1.564)
        for j in range(9):
            a.block(-96,CREAM if j%3 else CITRON,1.241,-.116,2.34-.148*j,.398+.098*(j%3),.017,.047)
        a.block(-123,LAMP,.0,-.163,2.752,2.891,.118,.047)
    return a


def roost(v,lite=False):
    # Mountain waiting shelter doubles as a covered log and salt store.
    a=snow_porch(v)
    if not lite:
        a.extend(bench_mesh(v),(.0,.611,.0))
        a.extend(snow_kit(v))
    return a

def jetty(v,lite=False):
    a=net_shade(v)
    if not lite:
        a.extend(bench_mesh(3),(.957,.503,.0))
        a.extend(reef_rack(v),(-1.867,.0,.0))
    return a

def waiting(v,lite=False):
    a=city_cantilever(v)
    if not lite:
        for s in (-1,1):a.extend(bench_mesh(v),(1.57*s,.537,.0))
        a.extend(newsbox(v),(3.117,-.482,.0))
    return a

def smithy(v,lite=False):
    a=shed(v,lite)
    if not lite:
        a.extend(object_model('tyres',v),(-2.304,.12,.0),pi*.5)
        a.extend(object_model('tools',v),(-.16,1.65,.0))
        a.extend(object_model('gas',v),(2.277,.596,.0),-pi*.5)
    return a

def fishrack(v,lite=False):
    # Slatted racks, mesh shelves and individually split sun-dried fish.
    a=Shape()
    for side in (-1,1):
        for sign in (-1,1):
            x,y=side*2.327,sign*.717
            a.block(87,NUT,x,y,.96,.122,.128,1.918)
            a.drum(81,GREY,x,y,-.03,.147,.24)
        a.block(87,TEAK,.0,side*.713,1.898,4.982,.137,.122)
        a.block(87,TEAK,.0,side*.713,.966,4.822,.146,.121)
        a.strut(87,CEDAR,(2.331*side,.718,.301),(2.328*side,-.718,1.397),.073)
    for j in range(12):
        a.block(87,ASH,-2.195+j*.396,.0,.974,.109,1.51,.048)
        a.block(-91,GALV,-2.169+j*.39,.0,1.914,.011,1.401,.014)
    if not lite:
        for j in range(22):
            x=(j%11-5)*.391
            y=(j//11-.5)*.679
            z=1.038
            a.globe(-96,SILVER,(x,y,z),.112,n=8,high=.291,rows=3)
            a.pole(-96,(COPPER,MIST,PEACH)[v],(x,y-.244,z),(x,y+.143,z),.029,.089,9)
            a.strut(-96,ASH,(x-.017,y-.246,z),(x+.02,y-.246,z),.141,.018)
            t=1.651+.038*(j%4)
            a.drum(-96,tone(GALV,1.324),x,y,t-.224,.085,.432,8,.023)
            a.pole(-91,GALV,(x,y,t+.151),(x,y,1.927),.009,n=6)
    return a

def mailbox(v,lite=False):
    a=Shape()
    c=(SHED_RED,TEAL,DENIM)[v]
    for s in (-1,1):
        a.block(91,GALV,s*.542,.0,.731,.082,.099,1.462)
        a.block(81,GREY,s*.542,.0,.118,.238,.243,.231)
    a.block(91,c,.0,.0,1.226,1.568,.518,.843)
    a.block(92,CHAR,.0,.0,1.673,1.68,.615,.086)
    for j in range(6):
        x=(j%3-1)*.496;z=1.056+j//3*.389
        a.block(-91,tone(c,.714),x,-.265,z,.469,.064,.349)
        a.block(-91,DARK,x,-.307,z+.061,.331,.038,.055)
        a.block(-91,MIST,x-.081,-.304,z-.074,.178,.04,.079)
        if not lite:a.pole(-91,BRASS,(x+.142,-.314,z-.065),(x+.142,-.336,z-.065),.023,n=6)
    return a

def orchard(v,lite=False):
    a=Shape()
    # Quartered rings of stone around a raised oval planting bed.
    a.drum(81,SCORIA,.0,.0,-.016,2.079,.416,16)
    a.drum(86,LOAM,.0,.0,.34,1.906,.124,20)
    for j in range(16):
        t=j*pi/8
        a.block(81,(STONE,SAND,GREY)[v],2.031*cos(t),2.031*sin(t),.428,.325,.843,.213,t)
    if not lite:
        for j in range(10):
            t=(j-1)*pi/8
            a.block(87,CEDAR,2.173*cos(t),2.173*sin(t),.567,.494,.838,.088,t)
    return a

def treewall(v,lite=False):return raised(2,lite)
def shrub(v,lite=False):return raised(0,lite)
def pit(v,lite=False):return raised(1,lite)

YARDS={
  **WINGS,
  'tower':water_tower,'silos':granary,'glass':polytunnel,'loom':drying,'mill':joinery_shop,
  'trees':treewall,'bed':shrub,'pot':pit,'orchard':orchard,'mail':mailbox,
  'canoe':canoe,'cargo':cargo,'barrow':fruitstall,'crates':crate_stack,
  'cafe':parasol,'picnic':picnic,'seat':bench_row,'hire':hire,'chart':watch,
  'alpine':roost,'landing':jetty,'coach':waiting,'metal':smithy,'fish':fishrack
}
LOW={'alpine','landing','coach','metal','mill','silos','tower','glass','cargo','barrow','cafe',*WINGS}
EXTRA={'logs':'timber','pipe':'gas','tyre':'tyres','flower':'sprout','stock':'folded',
       'news':None,'salt':None,'mast':None}
@lru_cache(None)
def item(tag,v,lite=False):
    if tag=='news':return newsbox(v)
    if tag=='salt':return snow_kit(v)
    if tag=='mast':
        from lanes import lampstand
        return lampstand(COAL if v else DARK,int(v>0))
    if tag in EXTRA:return object_model(EXTRA[tag],v)
    return YARDS[tag](v,lite)

@lru_cache(None)
def bounds(tag,v):
    shapes=[item(tag,v)] if tag not in LOW else [item(tag,v),item(tag,v,True)]
    q=np.vstack([np.array(verts)[:,[0,2,1]] for a in shapes for verts,tris in a.parts.values() if verts])
    assert np.isfinite(q).all() and q[:,2].min()<.184 and q[:,2].max()<18.,(tag,v,q.min(0),q.max(0))
    return q.min(0),q.max(0)

def furnish(q,tag,v):
    for mode in range(1+int(tag in LOW)):
        q.model(('yard',tag,v,mode),lambda:item(tag,v,bool(mode)),k=10+mode,
                hard=not mode,flag=mode)

if __name__=='__main__':
    from atlas import Batch
    b=Batch()
    for tag in [*YARDS,*EXTRA]:
        for v in range(3):
            p,q=bounds(tag,v)
            print(tag,v,*np.round(p,3),*np.round(q,3))
            for mode in range(1+int(tag in LOW)):
                b.define(item(tag,v,bool(mode)))
    print(len(b.meshes),sum(map(len,b.meshes)))
