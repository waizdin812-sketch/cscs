"""Window and stair assemblies shared by civic buildings and schools.

In local metres the entrance faces -Y. The modules include their reveals
and jambs. All circulation, sills, walls and landing guards are solid.
"""
import numpy as np
from math import pi,sin,cos,ceil
from region import Local
from mesh import Mesh

IRON=(.065,.085,.097)
ZINC=(.31,.34,.34)
CREAM=(.65,.59,.47)
LINEN=(.75,.72,.65)
TILE=(.43,.42,.39)
ASH=(.154,.136,.122)
WOOD=(.33,.177,.083)
TEAK=(.165,.079,.041)
STONE=(.245,.225,.197)
JADE=(.024,.108,.082)
WHITE=(.89,.855,.753)
GLASS=(.18,.28,.315)
RED=(.435,.046,.024)
H=3.66
def box(g,m,c,x,y,z,w,d,h,**opts):
    g.box(m,c,(x,y,z),(w,d,h),**opts)

def tube(g,m,c,p,q,r,segments=10,r2=None):
    p=np.array(p);q=np.array(q)
    a=q-p
    a=a/np.linalg.norm(a)
    b=np.cross(a,(1,0,0) if abs(a[0])<.8 else (0,1,0));b=b/np.linalg.norm(b)
    e=np.cross(a,b)
    start=g.start(m)
    curve=[b*cos(t)+e*sin(t) for t in np.linspace(0,2*pi,segments+1)]
    for x,y in zip(curve,curve[1:]):
        g.face(m,c,[p+x*r,p+y*r,q+y*(r2 or r),q+x*(r2 or r)])
    g.curve(m,start)
    g.face(m,c,[q+x*(r2 or r) for x in curve[:-1]],normal=a)
    g.face(m,c,[p+x*r for x in curve[:-1]],normal=-a)

def cap(g,m,c,x,y,z,w,d,h):
    box(g,m,c,x,y,z+h*.5,w,d,h)

def wall(g,material,tone,l,r,y,z=0,h=H,t=.22):
    if r>l+.001:box(g,material,tone,(l+r)/2,y,z+h/2,r-l,t,h)

def window(g,b,m,c,l,r,y,z=0,sill=.92,head=2.94,sign=-1,lead=IRON,sun=False,blind=0):
    x=(l+r)/2
    width=r-l
    mid=z+(head+sill)/2
    opening=head-sill
    wall(g,m,c,l,r,y,z,sill)
    wall(g,m,c,l,r,y,z+head,H-head-.012)
    box(g,19,GLASS,x,y,mid,width,.036,opening)
    cap(b,0,TILE,x,y+sign*.06,z+sill-.091,width+.14,.42,.095)
    for a in (sill,head,(head-.43) if width>1.1 else (sill+opening*.5)):
        box(b,9,lead,x,y,z+a,width,.116,.063)
    num=max(1,round(width/.83))
    for a in np.linspace(l+.03,r-.03,num+1):
        box(b,9,lead,a,y,mid,.061,.113,opening)
    if sun:
        cap(b,51,CREAM,x,y+sign*.326,z+head+.036,width+.22,.82,.086)
        for a in (l+.12,r-.12):
            b.beam(9,lead,(a,y+sign*.13,z+head-.24),(a,y+sign*.61,z+head+.04),.033,.039,(1,0,0))
    if blind:
        depth=.47+blind*.42
        for i in range(round(depth/.089)):
            box(b,20,CREAM,x,y-sign*.155,z+head-.052-i*.089,width,.054,.081)

def door(g,b,m,c,x,y,z,width,lead=IRON,top=2.46):
    wall(g,m,c,x-width*.5,x+width*.5,y,z+top,H-top-.012)
    for s in (-1,1):
        box(b,9,lead,x+s*(width*.5-.036),y,z+top*.5,.078,.29,top)
        box(b,9,ZINC,x+s*(width*.5-.036),y,z+.24,.092,.31,.48)
    box(b,9,lead,x,y,z+top-.042,width,.29,.084)
    cap(b,9,ZINC,x,y,z+.006,width,.26,.016)

def pitched(g,b,x,y,z,w,d,rise,paint,m=5,c=(.46,.171,.093),hip=0.,across=True):
    # Tiled or standing-seam roof with folded fascia, eave and ridgeline.
    ends=w*.5;span=d*.5
    if not across:ends,span=span,ends
    def pt(i,j,h):return (x+i,y+j,z+h) if across else (x+j,y-i,z+h)
    for s in (-1,1):
        a=pt(-ends,s*span,0)
        e=pt(ends,s*span,0)
        h=pt(ends-hip,0,rise)
        k=pt(-ends+hip,0,rise)
        g.face(m,c,[a,e,h,k],normal=(0,0,1))
        g.face(4,paint,[np.array(q)-[0,0,.12] for q in [a,e,h,k]],normal=(0,0,-1))
        b.beam(9,ASH,a,e,.12,.17,(0,0,1))
        left=pt(s*ends,-span,0);right=pt(s*ends,span,0);peak=pt(s*(ends-hip),0,rise)
        g.face(m if hip else 51,c if hip else paint,[left,right,peak],normal=(s,0,0) if across else (0,-s,0))
        for end in (left,right):
            g.beam(m,c,end,peak,.17,.18,(0,0,1))
    g.beam(m,c,pt(hip-ends-.15,0,rise),pt(ends-hip+.15,0,rise),.22,.19,(0,0,1))

def drain(b,x,y,z,extent,sign=1):
    tube(b,9,ZINC,(x,y,z+.21),(x,y,z+extent),.051,7)
    tube(b,9,ZINC,(x,y,z+.22),(x,y+sign*.19,z+.1),.053,7)
    for h in np.arange(.54,extent,2.23):box(b,9,IRON,x,y,z+h,.133,.14,.042)

def parapet(g,c,x,y,z,w,d,h=.46):
    for s in (-1,1):
        for dx,dy,l,r in ((0,s*(d*.5-.09),w,.18),(s*(w*.5-.09),0,.18,d-.36)):
            cap(g,51,c,x+dx,y+dy,z,l,r,h)
            cap(g,0,TILE,x+dx,y+dy,z+h,l+.054,r+.054,.062)


def stair(g,b,x,y,z,finish=22,guard=IRON):
    """Return stair. x,y at front edge of slab opening, centre line.
    Width 3.16, length 4.86. Two flights of 11 risers per floor.
    """
    run=.296
    rise=H/22
    travel=11*run
    cap(g,finish,TILE,x,y+travel+.78,z+H*.5-.2,3.16,1.56,.2)
    for side in (-1,1):
        a=x+side*.813
        v=y if side<0 else y+travel
        f=z if side<0 else z+.5*H
        for j in range(11):
            t=v-side*(j+.5)*run
            cap(g,finish,TILE,a,t,f+(j+1)*rise-.232,1.53,run+.002,.232)
            box(b,9,IRON,a,t+side*.112,f+(j+1)*rise+.005,1.5,.039,.012)
        for offs in (-.725,.725):
            u=a+offs
            g.beam(9,guard,(u,v,f+.995),(u,v-side*travel,f+.995+H*.5),.066,.066,(1,0,0))
            g.beam(0,STONE,(u,v,f-.18),(u,v-side*travel,f-.18+H*.5),.12,.23,(1,0,0))
            for j in range(0,11,2):
                box(b,9,guard,u,v-side*(j+.5)*run,f+(j+1)*rise+.435,.037,.034,.925)
    box(g,9,guard,x,y+travel+.036,z+H*.5+.99,.224,.075,.063)

def plantbed(where,length,tree=0,turn=0,height=.38):
    g,b=Mesh(),Mesh()
    cap(g,0,STONE,0,0,0,length,1.45,height)
    cap(b,36,(.165,.12,.063),0,0,height,length-.21,1.235,.037)
    for a in (-1,1):
        cap(b,0,TILE,0,a*.655,height,length,.14,.085)
        cap(b,0,TILE,a*(length*.5-.07),0,height,.14,1.164,.085)
    where.put(g,solid=True)
    where.put(b,kind=1)
    where.nav(0,0,length,1.35)
    if tree:where.plant(10+(turn%3),0,0,height-.019,tree,turn*2.81,10)
    for i,t in enumerate(np.linspace(-length*.5+.4,length*.5-.4,max(2,int(length/.58)))):
        if tree and abs(t)<.3:continue
        where.plant([2,4,3,2][(i+turn)%4],t,.162*cos(i*3.25),height+.025,.42+.19*sin(i+turn*.61),i+turn)

def bench(site,width=1.87):
    b,g=Mesh(),Mesh()
    cap(g,4,WOOD,0,0,.393,width,.52,.081)
    for j in range(4):
        box(b,4,TEAK,0,.25,.568+.108*j,width,.047,.086)
        box(b,4,TEAK,0,-.19+.13*j,.479,width,.117,.018)
    for s in (-1,1):
        x=s*width*.376
        box(g,9,IRON,x,.219,.44,.064,.064,.88)
        box(g,9,IRON,x,-.19,.185,.064,.064,.37)
        box(b,9,IRON,x,0,.36,.072,.52,.077)
    site.put(g,solid=True);site.put(b,kind=1)
    site.nav(0,0,width,.55)

def light(b,x,y,z,width):
    box(b,9,IRON,x,y,z,width+.08,.264,.098)
    box(b,12,(.63,.546,.421),x,y,z-.062,width,.19,.036)

def fan(b,x,y,z,w=1.12):
    box(b,9,CREAM,x,y,z,w,.49,.73)
    box(b,9,IRON,x-w*.119,y-.248,z,w*.59,.018,.59)
    for i in range(12):
        box(b,9,ZINC,x-w*.119,y-.276,z-.258+.046*i,w*.61,.041,.017)
    for a in (-1,1):box(b,9,IRON,x+a*.361*w,y,z-.41,.069,.63,.099)
    tube(b,9,ASH,(x+.373*w,y,z+.28),(x+.373*w,y+.35,z+.62),.058,6)

