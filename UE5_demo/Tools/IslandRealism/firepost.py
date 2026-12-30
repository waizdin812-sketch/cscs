"""Fitting out the four retained fire watches and testing their public entrances.

The forecourt and engine bay use the same axes as the historic watch-room
door. The paired vehicle bays mirror with the tower on alternate streets.
"""
from workshed import *
from civic import BRIGADES
from freight import truck,FLEETRED
from porttown import trace
from region import height
import numpy as np

STRIPE=(.742,.673,.286)
HOSE=(.782,.681,.462)
CORD=(.117,.118,.093)
RED=(.416,.041,.017)

@lru_cache(maxsize=1)
def hydrant():
    g,d=Mesh(),Mesh()
    for a,b,r,q,c in ((.0,.111,.257,.257,RAIL),(.102,.189,.211,.152,RED),(.181,.772,.143,.143,FLEETRED),
                      (.763,.836,.198,.204,RED),(.836,.943,.181,.069,FLEETRED),(.943,.985,.044,.044,RAIL)):
        tube(g,69,c,(.0,.0,a),(.0,.0,b),r,14,q)
    for side in (-1,1):
        for x,u,r,c in ((.113,.239,.083,FLEETRED),(.211,.279,.098,BRUSH),(.269,.307,.088,STRIPE),(.298,.326,.033,RAIL)):
            tube(g,68,c,(x*side,.0,.586),(u*side,.0,.586),r,11)
    for x in (-1,1):
        for y in (-1,1):
            tube(d,68,BRUSH,(x*.122,y*.127,.062),(x*.122,y*.127,.148),.022,6)
    for j in range(11):
        def loop(k):return (-.286+.572*(k/11),-.107-.124*sin(k*pi/11),.586-.284*sin(k*pi/11))
        tube(d,68,RAIL,loop(j),loop(j+1),.009,5)
    tube(g,68,BRUSH,(0.,-.10,.463),(0.,-.215,.463),.113,14)
    tube(d,69,RED,(0.,-.199,.463),(0.,-.235,.463),.086,12)
    return g,d

def hose_cart(q):
    g,d=Mesh(),Mesh()
    # A trolley, three canvas coils in a shallow rack and hose couplings.
    cap(g,68,RAIL,.0,.0,.153,1.709,.55,.093)
    for side in (-1,1):
        x=side*.731
        tube(g,68,BRUSH,(x,.217,.174),(x,.219,1.069),.041,8)
        tube(d,68,BRUSH,(x,-.238,.398),(x,.238,.398),.027,8)
        for y in (.218,-.218):
            tube(d,68,RAIL,(x-.041,y,.099),(x+.041,y,.099),.099,10)
    tube(g,68,BRUSH,(-.738,.221,1.046),(.738,.221,1.046),.032,7)
    for j in range(3):
        x=(j-1)*.462
        tube(g,78,HOSE,(x,.111,.489),(x,-.096,.489),.224,17)
        for l in range(7):
            r=.039+.025*l
            for n in range(15):
                def ring(k):return (x+r*cos(k*2.*pi/15),-.104,.489+r*sin(k*2.*pi/15))
                tube(d,78,HOSE if l%3 else STRIPE,ring(n),ring(n+1),.01,5)
        tube(g,68,BRUSH,(x,.0,.489),(x,-.198,.489),.064,10)
        tube(d,68,CORD,(x,-.181,.489),(x,-.202,.489),.045,10)
    q.put(g,10,True);q.put(d,3)
    footprint(q,.0,.0,1.707,.64,0)

def duty(s,k):
    p=s.scene
    hand,top,_=BRIGADES[k]
    x=-hand*5.377
    truck(s.sub(x,8.077,.087))
    code={8:'西岭',13:'东港',21:'南岬',28:'桥西'}[k]
    # Engine shutter rolls into the overhead box, leaving 3.98 m
    # clearance below the existing lintel for a 3.76 m vehicle.
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,68,RAIL,x,.456,4.192,4.863,.781,.527)
    for side in (-1,1):
        box(g,68,RIVET,x+side*2.489,.354,2.005,.109,.12,4.01)
        for j in range(3):
            z=.304+.321*j
            box(d,69,STRIPE,x+side*2.488,.271,z,.088,.039,.168)
    for j in range(6):
        box(b,69,RED,x,.12,3.986+.067*j,4.852,.107,.047)
    for z in (1.191,1.434,1.661):
        box(g,68,BRUSH,x,12.792,z,4.231,.086,.191)
    for side in (-1,1):
        # Tall reflective strips and floor-mounted bollards at the
        # garage corners, leaving the public door and the apron open.
        for ax in (2.457,8.614):
            u=side*ax
            v=-1.078
            tube(g,68,RAIL,(u,v,.0),(u,v,.12),.177,9)
            tube(g,69,STRIPE,(u,v,.087),(u,v,1.106),.092,10)
            for z in (.38,.774,.977):
                tube(b,69,CORD,(u,v,z),(u,v,z+.089),.094,10)
            tube(b,68,BRUSH,(u,v,1.084),(u,v,1.123),.095,10)
        # Drip line, light and louvres under the eaves.
        y=-.55
        q=side*5.53
        box(g,68,BRUSH,q,y,top-.147,5.618,.676,.082)
        box(b,67,(.875,.789,.611),q,y-.166,top-.213,3.423,.179,.038)
        for i in range(11):
            box(b,68,RAIL,q+.317*(i-5),y-.166,top-.208,.011,.193,.059)
        for i in range(11):
            a=.447+.488*i
            box(b,68,BRUSH,side*2.213,a,top-.38,.126,.097,.673)
        for z in (2.716,2.991):
            tube(b,69,RED,(side*2.149,.236,z),(side*2.149,12.743,z),.054,7)
        box(g,69,(.671,.633,.512),side*2.213,3.525,1.635,.049,5.618,1.953)
        box(g,68,RAIL,side*2.163,3.524,2.662,.087,5.614,.083)
        box(g,69,RED,side*2.131,3.524,1.036,.035,5.617,.138)
        for i in range(5):
            u=side*2.14
            v=1.304+.988*i
            box(b,68,RAIL,u,v,1.816,.105,.798,.919)
            box(b,69,HOSE,u-side*.063,v,1.816,.021,.725,.836)
            for j in range(13):
                box(d,69,CORD,u-side*.08,v,2.15-.053*j,.013,.571-.221*(j%3==0),.011)
        # Raised wheels on the overhead garage track.
        z=top-.093
        box(g,68,RAIL,side*2.53,6.426,z,.077,12.769,.106)
    # Exhaust hose, return pipe and flexible rings in the open bay.
    for r in (.0,.131):
        tube(g,68,RIVET,(x+1.76,.35,top-.259-r),(x+1.76,10.354,top-.259-r),.076,9)
    for j in range(12):
        def duct(i):return (x+1.613+sin(.36*i)*.227,9.342+.17*i,top-.181-i*.251)
        tube(b,69,CORD,duct(j),duct(j+1),.112,8)
        tube(d,68,BRUSH,duct(j),np.array(duct(j))*.91+np.array(duct(j+1))*.09,.118,8)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    for side in (-1,1):
        named(s.sub(side*5.51,-.225,4.229),'备勤车库   /   02' if side==hand else '应急出动   /   01',
              2.479,.333,'#8e1e17',material=68,style='plain')
        border(s.sub(side*9.115,-4.921,.0,pi*.5),4.858,1.021,k+(1 if side>0 else 2),glow=False)
    named(s.sub(x,3.636,.839),f'澜消 {k+1:02d}  119',.583,.149,'#20395a',material=68,style='plain',kind=3)
    named(s.sub(.0,6.421,.677),code+'   /   24 小时值班',2.477,.381,'#8f211a',material=68,style='plain')
    place(s.sub(hand*7.463,-2.372),hydrant())
    hose_cart(s.sub(hand*5.263,-1.711,.007,.096))
    footprint(s,hand*7.463,-2.372,.844,.729,0)
    spot(s,x+hand*1.817,2.011,-71. if hand>0 else -109.,15,.093,(7,20))
    spot(s,hand*4.262,-2.479,124.*hand,15,.017,(9,16),TALK)
    walk(s,-hand*1.599,7.628,-hand*1.601,10.91,.083,10,(7,22))
    sound(s,'Relay',.0,6.8,1.952,14.,.181,2.63,gap=(13.,51.),pitch=.907)
    sound(s,'Duct',x,9.693,3.998,11.,.227,2.88,(6,21),pitch=1.19)
    measured_path(s,'guild_firewatch'+str(2380+k),[(.0,-7.383,.019),(.0,-.658,.057),(.0,1.513,.09),(.0,5.541,.095)],True)
    measured_path(s,'guild_engine'+str(2380+k),[(x,-6.984,.019),(x,-.711,.057),(x,.783,.086),(x,2.659,.092)],True)
    p.stats['ready_bays']+=1

def stations(p):
    for k in BRIGADES:duty(p.sites[k][1],k)
