"""Utility plant equipment used by both waterworks and the outfall.
Metres, with +Y in the direction of flow for a pump module.
"""
from workshed import *
import marine

BLUEPIPE=(.052,.249,.34)
JADEPIPE=(.091,.306,.241)
BLUEGREY=(.249,.34,.362)
SEAWHITE=(.629,.672,.632)
WARNING=(.74,.31,.031)
AMBERPIPE=(.628,.295,.053)
PEWTER=(.202,.22,.222)
LIMESTONE=(.477,.433,.341)
AQUA=(.046,.174,.162)
DARKSEA=(.018,.054,.048)

def guard(g,b,p,q,h=1.116,colour=BRUSH,basic=False):
    p=np.asarray(p);q=np.asarray(q)
    v=q-p
    n=max(1,round(np.linalg.norm(v)/2.486))
    for j in range(n+1):
        u=p+v*(j/n)
        tube(g,68,PEWTER,u,u+(.0,.0,h),.048,7)
        if not basic:
            box(b,68,STEELWORK,*u,.193,.193,.087)
            tube(b,69,WARNING,u+(.0,.0,h-.219),u+(.0,.0,h-.121),.054,7)
    for z in (.511*h,h):
        tube(g,68 if z<h else 69,colour,p+(.0,.0,z),q+(.0,.0,z),.041 if z<h else .059,7)

def ladder(g,b,x,y,lo,hi,shroud=True):
    for a in (-1,1):
        u=x+a*.291
        tube(g,68,RIVET,(u,y,lo),(u,y,hi+.919),.044,7)
        for z in np.arange(lo+.207,hi,1.477):
            tube(b,68,BRUSH,(u,y,z),(u,y+.387,z),.041,6)
            box(b,68,PEWTER,u,y+.387,z,.188,.091,.181)
    n=max(1,round((hi-lo)/.296))
    for j in range(n):
        z=lo+(hi-lo)*(j+.66)/n
        tube(b,68,BRUSH,(x-.292,y,z),(x+.292,y,z),.029,7)
        if shroud and j%4==0 and z>lo+1.89:marine.ring(b,x,y-.121,z,.429,.026,WARNING,flat=True)
    if shroud and hi-lo>2.781:
        for i in range(5):
            u=x+.422*cos(i*pi*.25);v=y-.123-.422*sin(i*pi*.25)
            tube(b,68,BRUSH,(u,v,lo+2.136),(u,v,hi+.537),.022,6)

def gauge(b,x,y,z):
    tube(b,68,BRUSH,(x,y,z-.216),(x,y,z),.038,7)
    tube(b,68,RIVET,(x,y+.036,z),(x,y-.081,z),.162,13)
    tube(b,22,SEAWHITE,(x,y-.079,z),(x,y-.092,z),.136,13)
    for j in range(11):
        a=3.878-.449*j
        box(b,69,SLATE,x+.107*cos(a),y-.098,z+.107*sin(a),.014,.008,.017)
    a=1.57+.967*sin(x+6.53*y+z*1.23)
    tube(b,69,RESCUE,(x,y-.107,z),(x+.107*cos(a),y-.108,z+.105*sin(a)),.012,5)
    tube(b,68,BLACK,(x,y-.108,z),(x,y-.123,z),.023,6)

def valve(g,b,x,y,z,r=.233,c=BLUEPIPE,hand=RESCUE):
    # Valve stem is vertical, through-pipe runs along X. The axial
    # coupling includes castellated bolts around the backs of the flanges.
    tube(g,68,c,(x-.43,y,z),(x+.43,y,z),r*1.168,13)
    for i in (-1,1):
        u=x+.414*i
        tube(g,68,c,(u-.062,y,z),(u+.062,y,z),1.476*r,14)
        for j in range(10):
            v=y+1.291*r*cos(.62832*j);h=z+1.291*r*sin(.62832*j)
            tube(b,68,BRUSH,(u-.084,v,h),(u+.087,v,h),.032,6)
    tube(b,69,c,(x,y,z),(x,y,z+.409),r*.952,9,r*.64)
    tube(b,68,BRUSH,(x,y,z+.376),(x,y,z+.687),.044,7)
    marine.ring(b,x,y,z+.644,.294,.029,hand,flat=True)
    for j in range(4):
        a=pi*.5*j
        tube(b,69,hand,(x,y,z+.644),(x+.297*cos(a),y+.297*sin(a),z+.644),.021,6)

@lru_cache(maxsize=6)
def pump(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    col=(BLUEPIPE,JADEPIPE,BLUEGREY,AMBERPIPE)[k%4]
    cap(g,60,COBBLE,.0,.0,.0,1.622,3.747,.292)
    cap(g,68,PEWTER,.0,.0,.271,1.359,3.343,.173)
    for a in (-1,1):
        for y in (-1.14,.314,1.248):
            box(g,68,col,a*.361,y,.512,.291,.279,.337)
            tube(d,68,BRUSH,(a*.512,y,.442),(a*.512,y,.581),.046,7)
        u=a*.811
        tube(g,68,col,(u,1.317,.978),(u*2.14,1.317,.978),.207,11)
    # Cast motor, cooling ribs, cowling, guarded coupling and volute.
    for y0,y1,r,c in ((-1.518,-1.129,.576,col),(-1.147,.051,.471,col),(.013,.173,.506,col),
                      (.161,.216,.328,PEWTER),(.191,.823,.277,WARNING),(.76,1.323,.49,col),
                      (1.311,1.711,.592,col),(1.694,1.813,.48,PEWTER)):
        tube(g,68,c,(.0,y0,.979),(.0,y1,.979),r,16)
    for j in range(19):
        a=j*2.*pi/19
        tube(b,68,col,(.498*cos(a),-1.172,.979+.5*sin(a)),(.498*cos(a),.047,.979+.5*sin(a)),.033,5)
    tube(b,68,FELT,(.0,-1.543,.979),(.0,-1.517,.979),.479,17)
    for j in range(8):
        marine.ring(d,.0,-1.552,.979,.085+.053*j,.013,col)
    for a in (-1,1):
        tube(b,68,col,(a*.511,-1.577,.978),(.0,-1.575,.978+.473*a),.026,6)
    box(g,69,col,.0,-.69,1.467,.491,.611,.29)
    box(d,68,PEWTER,.013,-1.007,1.493,.351,.022,.151)
    for j in range(5):box(d,69,SEAWHITE,.0,-1.024,1.541-j*.023,.274-.03*(j%3),.01,.012)
    tube(g,68,col,(.0,1.329,.978),(.89,1.329,.978),.236,11)
    tube(g,68,col,(.0,1.329,.978),(-.89,1.329,.978),.236,11)
    valve(g,b,.945,1.316,.983,.207,col)
    gauge(d,.0,1.281,1.731)
    return g,b,d

def pumps(t,count,tone=0):
    for i in range(count):
        x=(i-(count-1)*.5)*3.417
        v=t.sub(x,.0)
        place(v,pump(tone%4))
        footprint(v,.0,.0,1.951,3.717,0)
    footprint(t,.0,1.322,count*3.421,.831,0)
    u=count*3.417*.5-.143
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        tube(g,68,BLUEGREY,(a*u,1.31,.071),(a*u,1.31,.981),.248,10)
        tube(b,68,PEWTER,(a*u,1.31,.0),(a*u,1.31,.142),.403,11)
    place(t,(g,b))
    t.scene.stats['motor_pumps']+=count
    sound(t,'Liftpump',.0,.0,1.016,31.,.371,5.,pitch=.89+.071*tone)

@lru_cache(maxsize=6)
def steelvessel(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(SEAWHITE,COLDSTEEL,JADEPIPE,AMBERPIPE)[k%4]
    for i in (-1,1):
        for a in (-1,1):cap(g,68,PEWTER,.813*i,.822*a,.013,.13,.141,.679)
    profile=[(.0,.159),(.019,.571),(.049,.857),(.11,1.),(.89,1.),(.949,.873),(.986,.581),(1.,.231)]
    produce.spindle(g,68,c,.0,.0,.384,1.423,5.821,profile,20)
    for z in (1.023,2.896,4.339,5.612):
        tube(b,68,BRUSH,(.0,.0,z),(.0,.0,z+.077),1.459,19)
    tube(g,68,BLUEPIPE,(.0,.0,6.121),(.0,.0,6.778),.238,9)
    tube(b,68,PEWTER,(.0,.0,6.231),(.0,.0,6.344),.384,10)
    tube(g,68,BLUEPIPE,(.0,-1.187,1.63),(.0,-1.923,1.63),.199,10)
    tube(g,68,BLUEPIPE,(.0,-1.918,.593),(.0,-1.918,1.642),.201,10)
    valve(g,b,.0,-1.921,.597,.198,BLUEPIPE)
    gauge(d,.0,-1.428,1.983)
    return g,b,d

COLDSTEEL=(.318,.462,.47)

def manifold(t,n,k):
    g,b=Mesh(),Mesh()
    u=(n-1)*1.811
    for i in range(n):
        x=(i-(n-1)*.5)*3.622
        v=t.sub(x,.0)
        place(v,steelvessel(k),11)
        named(v.sub(.0,-1.472,3.741),'F / %02d'%(1+i),.987,.413,'#174655',style='plain')
    for y,z in ((-1.919,.6),(.0,6.711)):
        tube(g,68,BLUEPIPE,(-u-1.193,y,z),(u+1.193,y,z),.206,12)
        for i in (-1,1):
            tube(g,68,BLUEPIPE,((u+1.193)*i,y,z),((u+1.193)*i,1.876,z),.208,11)
    for a in (-1,1):
        x=a*(u+1.193)
        tube(g,68,BLUEPIPE,(x,1.876,.0),(x,1.876,6.728),.211,10)
    place(t,(g,b),11)
    footprint(t,.0,-.083,n*3.632,4.486,0)
    t.scene.stats['pressure_vessels']+=n

