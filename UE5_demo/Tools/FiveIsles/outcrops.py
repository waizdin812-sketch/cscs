"""Weathered slabs grouped into one spur, seen at two distances.

Local Y points up the hillside. Build intersecting folded wedges with
a common dip and strike. Each stone closes beneath the slope and
retains its own ridge line. The detailed cut adds flakes at the roots.
"""
from dataclasses import dataclass
from math import cos,sin,pi
import numpy as np
from scipy.spatial import ConvexHull
from forms import Shape,srgb,tone

@dataclass(frozen=True)
class Facies:
    mat:int
    hue:str
    depth:float
    peak:float
    slip:float
    tooth:float
    beds:int
    run:float

CUTS={
    'gneiss':Facies(100,'685f5a',.317,.48,.33,.51,4,8.27),
    'spur':Facies(103,'665e57',.446,.646,.25,.321,3,6.81),
    'dike':Facies(103,'655c53',.376,.93,.216,.633,3,7.718),
    'basalt':Facies(98,'4f4947',.41,.596,.089,.538,4,5.271),
    'billow':Facies(98,'605955',.501,.537,.395,.241,3,5.94),
    'slab':Facies(100,'847661',.366,.34,.12,.375,4,6.84),
    'scree':Facies(103,'675e54',.634,.573,.137,.328,1,.914),
    'scoria':Facies(98,'51413c',.706,.582,.137,.396,1,.756),
}

class Outcrop:
    def __init__(self,style,salt):
        self.style=style
        self.style_key=(style,salt)
        self.cut=fac=CUTS[style]
        self.rng=rng=np.random.default_rng(77563*fac.mat+salt*373+fac.beds)
        self.tone=srgb(fac.hue)
        self.chip=rng.uniform(-1.,1.,2)
        self.shells=[]
        self.small=fac.beds==1
        self.lean=fac.slip*rng.uniform(.38,1.08)*rng.choice([-1.,1.])
        self.rise=fac.peak*rng.uniform(.715,1.131)
        # Continuity through a fault line matters more than a flat cap.
        # The crown and its two sides intersect the next lower plate.
        self.axis=rng.uniform(-.273,.273)
        self.crest=rng.uniform(-.368,.358)
        self.flank=rng.choice([-1.,1.])
        self.tilt=rng.uniform(.18,.48)
        self.blade(.0,.0,1.,fac.depth,self.rise,self.axis,1.)
        for i in range(1,fac.beds):
            length=rng.uniform(.411,.854)
            extent=rng.uniform(.61,.894)
            xx=(1.064-length)*self.flank*(1. if i%2 else -1.)
            yy=-fac.depth*(.46+.346*i)+rng.uniform(-.045,.09)
            peak=self.rise*rng.uniform(.594,.948)*(1.-.118*i)
            self.blade(xx,yy,length,fac.depth*extent,peak,self.axis+rng.uniform(-.154,.154),rng.uniform(.74,1.11))
        self.major=len(self.shells)
        if not self.small:
            for j in range(5):
                side=self.flank*(1. if j%2 else -1.)
                xx=side*rng.uniform(.123,.881)
                yy=-fac.depth*rng.uniform(.87,1.964)
                self.blade(xx,yy,rng.uniform(.131,.372),fac.depth*rng.uniform(.273,.526),
                           self.rise*rng.uniform(.06,.411),self.axis+rng.uniform(-.536,.536),rng.uniform(.68,1.13))
        pts=np.vstack([p for p,_ in self.shells])
        self.outside=np.linalg.norm(pts[:,:2],axis=1).max()/fac.run
        self.summit=float(pts[:,2].max()/fac.run)
        self.height=float(pts[:,2].min()/fac.run)
        self.feet=np.array([p[:4] for p,_ in self.shells])/fac.run
        self.toes=np.array([p[4:7] for p,_ in self.shells])/fac.run
        if not (self.outside<2.75 and self.height< -1.37):
            raise ValueError((self.style_key,self.outside,self.height))

    def blade(self,x,y,w,d,peak,bearing,albedo):
        # Side points drop well below the centreline at one end. Split
        # the opposite end and offset its shoulders to expose the bedding.
        fac=self.cut
        r=self.rng
        shoulder=self.flank*r.uniform(.226,.571)
        peak_x=np.clip(self.crest+r.uniform(-.166,.166),-.56,.56)
        basal=-2.158 if not self.shells else -2.126
        points=[(-.78,-.32,basal),(.816,-.48,basal),(.317,.824,basal),(-.35,.813,basal),
                (-.624,-.95,-.376),(.579,-1.13,-.451),(.224,-.94,-.654)]
        for s in (-1.,1.):
            approx=peak*(.15+.28*abs(s+shoulder))
            points.extend([(1.041*s,r.uniform(-.54,.21),-.243),
                           (r.uniform(.615,.92)*s,r.uniform(-.732,-.336),approx*r.uniform(.23,.76)),
                           (r.uniform(.5,.914)*s,r.uniform(.19,.757),approx*r.uniform(.55,1.19)),
                           (.575*s,r.uniform(.839,1.015),r.uniform(-.18,.06))])
        for crest,dip,amount in ((peak_x,-.167,1.),(peak_x+.243*self.flank,.33,.83),
              (peak_x-.227*self.flank,-.344,1.-fac.tooth*.52),(.047,-.763,.431),(-.14,.62,.392)):
            points.append((crest+r.uniform(-.097,.092),dip+r.uniform(-.179,.161),peak*amount))
        p=np.asarray(points)
        p[:,:2]+=r.uniform(-.084,.084,p[:,:2].shape)
        p[:4,:2]*=.451
        p[:,0]=p[:,0]*w+self.lean*np.maximum(.0,p[:,2])
        p[:,1]=p[:,1]*d+.061*p[:,2]
        ca=cos(bearing);sa=sin(bearing)
        p[:,:2]=p[:,:2]@np.array([[ca,sa],[-sa,ca]])+np.array([x,y])
        p[:,2]+=self.tilt*p[:,1]+.059*self.flank*p[:,0]
        self.shells.append((p*fac.run,albedo))

    def model(self,low):
        shape=Shape()
        fac=self.cut
        for ix,(cloud,albedo) in enumerate(self.shells):
            if low and ix>=self.major:break
            hull=ConvexHull(cloud)
            for triangle,eq in zip(hull.simplices,hull.equations):
                n=eq[:3]
                p=cloud[triangle]
                if low and np.max(p[:,2])<-.94*fac.run:continue
                k=np.argmax(abs(n))
                u,v=p[:,((1,2),(0,2),(0,1))[k]].T
                uv=np.column_stack((u+.164*v+self.chip[0],v-.217*u+self.chip[1]))
                dark=.722+.239*np.clip(np.mean(p[:,2])/fac.run+.384,.0,1.)+.094*max(.0,n[2])
                shape.face(fac.mat,tone(self.tone,dark*albedo),p,uv,normal=n)
        return shape

    def put(self,b,point,yaw,radius,spread,tall,colour,kind):
        scale=np.array([1.,spread,tall])*(radius/self.cut.run)
        near=b.family((self.style_key,False),lambda:self.model(False))
        b.put(near,point,yaw,10,scale=scale,tint=colour,solid=True,flag=2 if kind=='loose' else 0)
        if kind=='land':
            silhouette=b.family((self.style_key,True),lambda:self.model(True))
            b.put(silhouette,point,yaw,11,scale=scale,tint=colour,solid=False,flag=1)
