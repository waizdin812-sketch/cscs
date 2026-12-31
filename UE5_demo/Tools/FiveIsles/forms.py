"""Construction details in metres, authored here for the outer shores."""
from math import atan2,cos,sin,pi,hypot,sqrt
import numpy as np
from atlas import Mesh,srgb,frame,transform,local,seg

DARK=srgb('273237')
BLACK=srgb('14181c')
BRONZE=srgb('9f7652')
BRASS=srgb('be9761')
WHITE=srgb('e0dbca')
MIST=srgb('b9cad1')
GLAZE=srgb('8bb5ca')
NUT=srgb('69432d')
CEDAR=srgb('97694c')
ASH=srgb('c5a472')
PAPER=srgb('ece6d4')
PLUM=srgb('593e44')
TEAL=srgb('176166')
DENIM=srgb('344e64')
COPPER=srgb('aa5c3c')
LEAF=srgb('526637')
LAMP=srgb('ffdb9e')
GREY=srgb('807e7b')
RUBBER=srgb('212323')
CREAM=srgb('d9c9ae')

def tone(c,s):return tuple(min(1.,max(.003,v*s)) for v in c)

class Shape(Mesh):
    def block(self,m,c,x,y,z,w,d,h,a=0,omit=()):
        assert w>0 and d>0 and h>0,(w,d,h)
        self.box(m,c,(x,y,z),(w,d,h),frame(a) if a else None,omit)
    def strut(self,m,c,p,q,w,d=None,up=None):
        a=np.asarray(p);b=np.asarray(q)
        distance=np.linalg.norm(b-a)
        if distance<.0001:return
        u=(b-a)/distance
        if up is None:up=(0,0,1) if abs(u[2])<.91 else (1,0,0)
        v=np.cross(up,u);v/=np.linalg.norm(v)
        self.box(m,c,(a+b)*.5,(distance,w,d or w),[u,v,np.cross(u,v)])
    def pole(self,m,c,p,q,r,top=None,n=9,cap=True,soft=True):
        a=np.array(p,float);b=np.array(q,float)
        axis=b-a
        size=np.linalg.norm(axis)
        if size<1.e-5:return
        axis/=size
        u=np.cross(axis,(0.,1.,0.) if abs(axis[1])<.91 else (1.,0.,0.))
        u/=np.linalg.norm(u);v=np.cross(axis,u)
        top=r if top is None else max(.001,top)
        t=np.arange(n)*2*pi/n
        unit=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v
        first=a+unit*r;last=b+unit*top
        start=self.start(m)
        for i in range(n):
            j=(i+1)%n
            x=i*r*2*pi/n;y=(i+1)*r*2*pi/n
            self.face(m,c,[first[i],first[j],last[j],last[i]],[(x,0.),(y,0.),(y,size),(x,size)])
        if soft:self.curve(m,start,.17)
        if cap:
            self.face(m,c,first[::-1]);self.face(m,c,last)
    def drum(self,m,c,x,y,z,r,h,n=12,top=None):
        self.pole(m,c,(x,y,z),(x,y,z+h),r,top,n)
    def lathe(self,m,c,p,profile,n=12,angle=2*pi,tilt=0.,smooth=True,orient=None):
        u=np.linspace(0,angle,n+1)+tilt
        rings=[]
        for r,z in profile:
            s=max(.0006,r)
            group=np.stack((s*np.cos(u),s*np.sin(u),np.full_like(u,z)),axis=1)
            if orient is not None:group=group@np.asarray(orient)
            rings.append(group+np.asarray(p))
        start=self.start(m)
        for a,b in zip(rings,rings[1:]):
            for j in range(n):
                self.face(m,c,[a[j],a[j+1],b[j+1],b[j]])
        if smooth:self.curve(m,start,.46)
    def globe(self,m,c,p,r,n=10,high=1.,rows=5):
        self.lathe(m,c,p,[(cos(t)*r,sin(t)*r*high) for t in np.linspace(-pi*.5,pi*.5,rows+1)],n)
    def baluster(self,m,c,p,q,height=1.,spacing=1.7,rounds=True):
        a=np.asarray(p);b=np.asarray(q)
        z=np.array((0,0,height))
        self.strut(m,c,a+z,b+z,.085,.065)
        for t in np.linspace(0,1,max(2,round(np.linalg.norm(b-a)/spacing)+1)):
            u=a+(b-a)*t
            self.strut(m,c,u,u+z,.058,.058)
        for k in (1,2):
            u=a+z*(k/3);v=b+z*(k/3)
            if rounds:self.pole(-m,tone(c,.81),u,v,.015,n=6,cap=False,soft=False)
            else:self.strut(-m,c,u,v,.033,.045)
    def sign(self,index,x,y,z,width,height,yaw=0.,case=BRONZE,back=True):
        # Card normals point towards local -Y. 8 columns x 64 rows.
        if back:self.block(91,case,x,y,z,width+.13,.102,height+.11,yaw)
        u=index%8/8;v=index//8/64
        p=np.array([[-width/2,-.056,-height/2],[width/2,-.056,-height/2],
            [width/2,-.056,height/2],[-width/2,-.056,height/2]])@frame(yaw)+[x,y,z]
        self.face(-125,(1,1,1),p,[(u,v+1/64),(u+1/8,v+1/64),(u+1/8,v),(u,v)])
    def extend(self,other,offset=(0,0,0),angle=0.,scale=(1.,1.,1.),palette=None):
        m=frame(angle)
        for slot,(v,f) in other.parts.items():
            if not v:continue
            src=np.asarray(v)
            pos=(src[:,[0,2,1]]*scale)@m+offset
            normals=(src[:,[3,5,4]]/scale)@m
            normals/=np.maximum(1.e-9,np.linalg.norm(normals,axis=1)[:,None])
            src[:,[0,2,1]]=pos;src[:,[3,5,4]]=normals
            if palette and slot in palette:
                slot,color=palette[slot]
                src[:,6:9]=color
            points,indices=self.parts[slot]
            indices.extend(map(tuple,np.asarray(f)+len(points)))
            points.extend(map(tuple,src))

