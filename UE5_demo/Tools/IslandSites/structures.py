"""Metre-scale building and transport kit for the outer districts of Lanwan.

Local +X is along the facade, +Y points inside and +Z is up. Use open
returns, frames, slabs and rails for visible edges, and a separate nearby
layer for hardware. All helpers produce the Union on-disk vertex format.
"""
from __future__ import annotations
from pathlib import Path
import sys,math
from math import sin,cos,pi,tau
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'IslandFabric'))
from mesh import Mesh,transform
import hashlib
from collections import defaultdict

# Reflectances are linear vertex tints. Slots refer to the shared island
# surfaces, including timber end grain, directional paving and clear glass.
cream=(.725,.687,.585)
porcelain=(.838,.847,.813)
chalk=(.728,.746,.731)
sand=(.586,.533,.416)
cement=(.475,.475,.436)
darkcast=(.276,.285,.267)
flint=(.174,.189,.193)
pitch=(.143,.154,.152)
charcoal=(.071,.083,.09)
rubber=(.023,.026,.028)
coal=(.043,.055,.066)
slate=(.108,.151,.191)
nickel=(.522,.559,.581)
aluminium=(.627,.642,.639)
steel=(.239,.279,.31)
brass=(.711,.451,.162)
leather=(.321,.135,.07)
timber=(.493,.301,.162)
ply=(.647,.461,.289)
tile=(.622,.597,.523)
umber=(.255,.173,.129)
clay=(.524,.207,.121)
brick=(.424,.186,.114)
ochre=(.824,.499,.101)
ivory=(.858,.784,.629)
warning=(.903,.618,.064)
signal=(.711,.067,.037)
bay=(.057,.202,.276)
teal=(.034,.262,.264)
ink=(.023,.076,.142)
moss=(.176,.221,.128)
sage=(.315,.348,.245)
grass=(.189,.272,.111)
salt=(.724,.782,.811)
sea=(.125,.253,.284)
pane=(.238,.373,.416)
skyglass=(.319,.508,.58)
warm=(.998,.79,.51)
lit=(.91,.954,.943)
forward=np.array((0.,-1.,0.))
up=np.array((0.,0.,1.))
east=np.array((1.,0.,0.))

def shade(c,s):
    return tuple(np.clip(np.asarray(c)*s,0.,1.))

def unit(p):
    p=np.asarray(p,float)
    n=np.linalg.norm(p,axis=-1,keepdims=True)
    if np.min(n)<1e-8:raise ValueError(('zero length direction',p))
    return p/n

def basis(yaw):
    c,s=cos(yaw),sin(yaw)
    return np.array([(c,s,0.),(-s,c,0.),(0.,0.,1.)])

def moved(p,origin,yaw=0.):
    return np.asarray(p)@basis(yaw)+origin

def rect(x,y,w,d):
    return np.array([(x-w*.5,y-d*.5),(x+w*.5,y-d*.5),(x+w*.5,y+d*.5),(x-w*.5,y+d*.5)])

def box(m,s,c,x,y,z,w,d,h,yaw=0.,omit=()):
    if min(w,d,h)<=.00005:raise ValueError(('empty box',x,y,z,w,d,h))
    m.box(s,c,(x,y,z),(w,d,h),basis(yaw) if yaw else None,omit)

def beam(m,s,c,a,b,width,depth,side=None,omit=()):
    a,b=np.array(a,float),np.array(b,float)
    d=unit(b-a)
    if side is None:side=up if abs(d[2])<.9 else east
    n=unit(np.cross(d,side))
    m.box(s,c,.5*(a+b),(np.linalg.norm(a-b),width,depth),(d,np.cross(n,d),n),omit)

def strip(m,s,c,path,width,h=0.,sloped=False):
    p=np.asarray(path,float)
    if p.shape[1]==2:p=np.column_stack([p,np.full(len(p),h)])
    side=unit(np.cross(up,np.gradient(p,axis=0)))
    a,b=p-side*(width*.5),p+side*(width*.5)
    for i in range(len(p)-1):
        m.face(s,c,[a[i],a[i+1],b[i+1],b[i]],normal=up)

def rings(m,s,c,points,radii,n=12,caps=True,smooth=True,side=None):
    """Tapered circular or oval, normal to the line from base to end."""
    a=np.asarray(points,float);axis=unit(a[-1]-a[0])
    if side is None:side=up if abs(axis[2])<.88 else east
    b=unit(np.cross(axis,side));v=unit(np.cross(b,axis))
    angle=np.arange(n)*(tau/n)
    radii=np.asarray(radii)
    if radii.ndim==0:radii=np.full(len(a),radii)
    if radii.ndim==1:radii=np.column_stack((radii,radii))
    rc=a[:,None,:]+v*radii[:,0,None,None]*np.cos(angle)[None,:,None]+b*radii[:,1,None,None]*np.sin(angle)[None,:,None]
    bands(m,s,c,rc,caps,smooth)

def tube(m,s,c,a,b,r,n=10,end=True,soft=True):
    rings(m,s,c,[a,b],r,n,end,soft)

def bands(m,s,c,rc,caps=True,smooth=True,closed=True):
    rc=np.asarray(rc)
    n=rc.shape[1]
    begin=m.start(s)
    ctr=rc.mean(axis=1)
    for i,(a,b) in enumerate(zip(rc,rc[1:])):
        for j in range(n if closed else n-1):
            k=(j+1)%n
            out=(a[j]+a[k]+b[j]+b[k])*.25-.5*(ctr[i]+ctr[i+1])
            m.face(s,c,[a[j],a[k],b[k],b[j]],normal=out)
    if smooth:m.curve(s,begin,.52)
    if caps:
        m.face(s,c,rc[0],normal=ctr[0]-ctr[1])
        m.face(s,c,rc[-1],normal=ctr[-1]-ctr[-2])

def extrude(m,s,c,poly,v,caps=True):
    """Extrude an ordered convex outline through a real structural depth."""
    p=np.array(poly,float);q=p+v
    middle=(p.mean(0)+q.mean(0))*.5
    for i in range(len(p)):
        m.face(s,c,[p[i-1],p[i],q[i],q[i-1]],normal=(p[i-1]+q[i])*.5-middle)
    if caps:
        m.face(s,c,p,normal=-np.array(v))
        m.face(s,c,q,normal=v)

def profile(m,s,c,p,q,section,left=(0,1,0),caps=True):
    dx=unit(np.subtract(q,p))
    dy=unit(left)
    dz=unit(np.cross(dx,dy))
    outline=[p+dy*a+dz*b for a,b in section]
    extrude(m,s,c,outline,np.subtract(q,p),caps)

def copy_into(dest,src,offset=(0,0,0),yaw=0.,scale=(1.,1.,1.)):
    b=basis(yaw);p=np.asarray(offset)
    for k,(v,f) in src.parts.items():
        if not v:continue
        data=np.array(v,float)
        data[:,[0,2,1]]=data[:,[0,2,1]]*scale@b+p
        data[:,[3,5,4]]=unit((data[:,[3,5,4]]/scale)@b)
        w,g=dest.parts[k]
        idx=np.asarray(f)+len(w)
        if np.prod(scale)<0:idx=idx[:,::-1]
        w.extend(map(tuple,data));g.extend(map(tuple,idx))

def divide(a,b,step):
    return np.linspace(a,b,max(2,1+int(math.ceil(abs(b-a)/step))))

def rails(m,a,b,height=1.1,gap=1.85,c=steel,kick=False,count=2,cap=nickel):
    a,b=np.asarray(a),np.asarray(b)
    n=math.ceil(np.linalg.norm(b-a)/gap)
    for u in np.linspace(0.,1.,n+1):
        p=a*(1-u)+b*u
        beam(m,20,c,p,p+up*height,.058,.059,omit=(-1,1))
        if kick:box(m,20,c,*p[:2],p[2]+.035,.148,.148,.07,omit=(-3,))
    for z in np.linspace(.315,height-.265,count):
        beam(m,20,c,a+up*z,b+up*z,.037,.033)
    tube(m,20,cap,a+up*height,b+up*height,.038,8)
    if kick:beam(m,20,c,a+up*.09,b+up*.09,.16,.031)

def cartwheel(m,x,y,z,r=.165,w=.126):
    rings(m,26,rubber,[(x,y+t*w,z) for t in (-.5,-.33,.33,.5)],[r*.88,r,r,r*.88],12)
    tube(m,20,steel,(x,y-.535*w,z),(x,y+.535*w,z),r*.582,10)
    tube(m,20,nickel,(x,y-.57*w,z),(x,y+.57*w,z),r*.235,8)

def anglebeam(m,a,b,size,c=steel):
    x,y,z=np.asarray(a)
    d=np.subtract(b,a)
    side=unit(np.cross(d,up if abs(d[2])<np.linalg.norm(d)*.8 else east))
    thru=unit(np.cross(side,d))
    beam(m,20,c,a,b,size*.1,size*.818,side)
    for i in [-1,1]:
        shift=thru*i*size*.459
        beam(m,20,c,a+shift,b+shift,size*.634,size*.094,side)

def bench(back=True,arm=True):
    m=Mesh()
    for x in [-.77,.77]:
        beam(m,20,slate,(x,-.119,.047),(x,.128,.402),.074,.084,east)
        beam(m,20,slate,(x,.217,.033),(x,.04,.38),.076,.083,east)
        box(m,20,slate,x,.015,.034,.109,.486,.068,omit=(-3,))
        box(m,20,slate,x,0,.385,.08,.489,.062)
        if back:beam(m,20,slate,(x,.16,.36),(x,.34,.916),.056,.064,east)
        if arm:
            beam(m,20,slate,(x,-.14,.41),(x,-.122,.657),.044,.041)
            box(m,20,nickel,x,.055,.661,.067,.407,.035)
    for i in range(5):
        box(m,4,timber,0,i*.096-.192,.446,1.984,.082,.055)
    if back:
        for i in range(3):
            beam(m,4,ply,(-.992,.185+i*.039,.61+i*.107),(.992,.185+i*.039,.61+i*.107),.051,.093,(0,1,-.32))
    return m
