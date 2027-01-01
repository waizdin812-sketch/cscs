"""Nursery stock built in metres, exclusively for the island interiors.

The collision vessel stays inside the surveyed pot circle. The visible
plant has a root flare, actual curved blades and a darker lower surface.
"""
from math import pi,sin,cos
import numpy as np
from forms import srgb,tone,NUT,BRONZE,ASH,PAPER

SOIL=srgb('473524')
OLIVE=srgb('879953')
SILVER=srgb('97bea4')
PALM=srgb('669651')
BASIL=srgb('53865b')
LIME=srgb('b2bb68')
Z=np.array([0.,0.,1.])

def stem(phase):
    return np.array([cos(phase),sin(phase),0.]),np.array([-sin(phase),cos(phase),0.])

def blade(a,start,end,axis,span,bow,colour,fold=.17,n=6,flick=0.,line=True):
    # A shallow canoe section with individual curl towards the apex.
    rows=[]
    for t in np.linspace(0,1,n+1):
        amp=span*(.015+.985*sin(pi*t**.921)**.755)
        u=start+(end-start)*t+Z*(4*t*(1-t)*bow)+axis*flick*sin(pi*t)*t
        rows.append((u-axis*amp-Z*(amp*fold),u,u+axis*amp-Z*(amp*fold)))
    for sign in (1,-1):
        base=a.start(-109)
        for j,(p,q) in enumerate(zip(rows,rows[1:])):
            for i in range(2):
                face=np.array((p[i],p[i+1],q[i+1],q[i]))
                k=(1.14-.069*i+.047*j/n) if sign==1 else .864
                a.face(-109,tone(colour,k),face[::-sign])
        a.curve(-109,base,.47)
    if line:
        for j,(p,q) in enumerate(zip(rows,rows[1:])):
            left=axis*(.00261-j/n*.00193)
            h=Z*.000914
            a.face(-109,tone(colour,1.53),[p[1]-left+h,q[1]-.79*left+h,q[1]+.79*left+h,p[1]+left+h])

def pot(a,size,var,hue):
    shape=var%4
    profiles=(
        ((.158,0),(.177,.024),(.234,.342),(.243,.38),(.243,.432),(.215,.437),(.209,.366)),
        ((.154,0),(.153,.031),(.205,.068),(.246,.217),(.23,.344),(.202,.39),(.198,.427),(.179,.43),(.17,.365)),
        ((.191,0),(.191,.035),(.221,.071),(.221,.383),(.235,.389),(.235,.431),(.204,.434),(.2,.361)),
        ((.167,0),(.181,.054),(.207,.101),(.237,.329),(.207,.414),(.217,.431),(.186,.43),(.173,.364))
    )
    a.lathe(83 if shape!=2 else 87,hue if shape!=2 else ASH,(0,0,0),
            [(x*size,z*size) for x,z in profiles[shape]],n=20)
    r=(.207,.169,.199,.172)[shape]
    a.drum(-105,SOIL,0,0,.364*size,r*size,.033*size,n=16)
    for height,radius,width in (((.407,.244,.008),(.354,.238,.004)) if shape==0 else
                        ((.397,.204,.007),(.21,.248,.012)) if shape==1 else
                        ((.352,.223,.026),(.092,.223,.022)) if shape==2 else ((.425,.219,.006),(.117,.211,.011))):
        a.lathe(-90 if shape!=2 else -91,BRONZE,(0,0,0),
            [(radius*size,(height+j*width)*size) for j in (0,1)],n=20)
    if size>.67:
        for i in range(9):
            v,tangent=stem(i*2.4+var)
            cx,cy,_=v*(.09+.013*(i%6))
            a.globe(-105,tone(ASH,.47+.21*(i%4)),(cx,cy,.398),.018-.002*(i%4),n=5,rows=3)

def nursery(a,style,var,hue):
    mini=style=='flowers'
    size=.29 if mini else 1.
    pot(a,size,var,hue)
    rng=np.random.default_rng(9123+var%7)
    origin=Z*.393*size
    if style=='palm':
        # Dwarf date palm with a bunch of canes and tapered paired pinnae.
        for j in range(3):
            v,side=stem(var+j*2.0944)
            base=origin+.047*v
            crown=Z*(1.284-j*.16)+v*.103
            a.pole(-87,tone(ASH,.67),base,crown,.025,top=.014,n=7)
            for t in (.21,.38,.72,.83):
                p=base+(crown-base)*t
                a.pole(-87,NUT,p,p+Z*.014,.024-.011*t,n=7,cap=False)
            for i in range(3):
                face,cross=stem(var+2.0944*j+(i-1)*.682)
                height=(.187,.526,.09)[i]+rng.uniform(-.114,.16)
                reach=.438-i*.034
                def arc(t):
                    return crown+face*reach*t+Z*(height*t+.264*sin(pi*t*.985))
                for n in range(5):
                    a.pole(-109,OLIVE,arc(n*.2),arc(n*.2+.2),.008-.0009*n,top=.0036,n=4,cap=False,soft=False)
                for k in range(1,8):
                    t=.098+.104*k
                    c=arc(t)
                    for side in (-1,1):
                        length=.073+.12*sin(t*pi)
                        end=c+(cross*side+face*.529-Z*(.34+t*.23))*length
                        blade(a,c,end,face,.0235,.032,tone(PALM,.89+.051*((j+i+k)%5)),.34,n=2,line=False)
                blade(a,arc(.8),arc(1.)+face*.068,cross,.028,.016,PALM,.32,n=2,line=False)
        return
    family=var%3
    for i in range(8 if mini else 14):
        t=i*2.39996+.116*var
        u,v=stem(t)
        lift=rng.uniform(.032,.12)
        span=rng.uniform(.61,1.035)
        base=origin+u*lift*size
        if mini:
            head=base+size*(Z*rng.uniform(.377,.753)+u*rng.uniform(.059,.257))
            a.pole(-109,OLIVE,base,head,.003,top=.0018,n=5,cap=False)
            mid=base+.51*(head-base)
            blade(a,mid,mid+u*.066+Z*.012,v,.012,.027,BASIL,n=4,line=False)
            ring=(srgb('ffd4ad'),srgb('ed9185'),srgb('c2a0b6'),PAPER)[var%4]
            a.globe(-113,tone(ASH,1.34),head,.0072,n=6,rows=3)
            for j in range(5):
                f,h=stem(j*pi*.4+i)
                for side in (-1,1):
                    edge=head+f*.012+h*.0079*side+Z*.0066
                    apex=head+f*.019+Z*.006
                    rib=head+f*.012+Z*.0041
                    for way in (-1,1):a.face(-113,tone(ring,.98+.063*side),[head,edge,apex,rib][::way])
            continue
        if family==0:
            # Broad, curved cast iron plant leaves on short petioles.
            tip=base+u*(.36*span)+Z*(.547+.332*cos(i*1.53))*span
            root=base+u*.121*span+Z*(.131+.054*(i%3))
            a.pole(-109,BASIL,base,root,.0061,top=.004,n=5,cap=False)
            blade(a,root,tip,v,.087*span,.112+.033*(i%3),tone(BASIL,span+.452),
                  .312,8,.086*sin(t))
        elif family==1:
            # Upright striped blades emerge directly from the soil.
            tip=base+u*rng.uniform(.041,.21)+Z*(.415+.753*span-.139*(i%3))
            blade(a,base,tip,v,.043+.009*(i%3),.061,tone(SILVER,.73+.113*(i%5)),.258,6,.055*sin(t))
        else:
            # Arching rosette, with a distinct lower tier of hanging leaves.
            tip=base+u*(.403-.0177*i)*span+Z*(-.118+i*.067)
            blade(a,base,tip,v,.056+.008*(i%3),.247+.073*(i%2),tone(OLIVE,.83+.077*(i%6)),.308,8,.055*cos(t),False)

