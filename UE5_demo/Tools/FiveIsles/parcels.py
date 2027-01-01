"""Map records and reusable drawing tools. World metres, local front at -Y.
Only generated, local object references are written. All transforms, route
anchors, lot exclusions and floorplan measurements use the same frame.
"""
import csv
import math
from pathlib import Path
from collections import OrderedDict,Counter
import numpy as np
from forms import *
from atlas import Batch
from districts import DIST,REGION

class Plans:
    def __init__(self,out,proof,book):
        self.out=Path(out);self.out.mkdir(parents=True,exist_ok=True)
        self.proof=Path(proof);self.proof.mkdir(parents=True,exist_ok=True)
        self.book=book
        self.rows=[]
        self.signs={}
        self.land=[]
        self.plates=[]
        self.tests=[]
        self.ids=set()
        self.templates={}
        self.b=Batch()
        self.leaves=0
    def record(self,*v):
        def field(value):
            if isinstance(value,(float,np.floating)):return str(round(float(value),4))
            return str(value)
        row=tuple(map(field,v))
        assert all(q and '\t' not in q and '\n' not in q for q in row),v
        self.rows.append(row)
    def tag(self,n,name,subtitle='',fg='f4e8ce',bg='25404a',motif=0):
        key=n
        content=(key,name,subtitle or ' ',fg,bg,motif)
        if n in self.signs:assert self.signs[n]==content,(key,name,self.signs[n])
        else:
            assert 0<=n<512,n
            self.signs[n]=content
        return n
    def stamp(self,label,p,yaw,pitch=-4,hour=13,front=0,mode=''):
        # Negative heights in the isolated camera request an absolute foot level.
        x,y,z=p
        assert z>0,(label,p)
        self.plates.append((label,x,y,-z,yaw,pitch,hour,front,*([mode] if mode else [])))
    def test(self,label,p):self.tests.append((label,*p))
    def sites(self,code,ward,kind,name,p,yaw=0,extra='-',opens=0,closes=24,floor=0):
        assert code not in self.ids,(code,name)
        self.ids.add(code)
        self.record('site',code,ward,kind,name,*p,yaw,extra,opens,closes,floor)
    def street(self,rect,zone=0):
        assert len(rect)>2 and zone in (0,1,2,4,255)
        self.land.append((zone,*np.round(np.asarray(rect)[:,:2].ravel(),3)))
    def pack(self,suffix=''):
        if self.b.pages:self.b.write(self.out/(self.book+suffix+'.rdg'))
        self.b=Batch()
    def end(self):
        def table(folder,name,rows):
            if not rows:return
            with (folder/name).open('w',encoding='utf8',newline='\n') as f:
                for r in rows:
                    print(*[round(float(q),4) if isinstance(q,(np.floating,float)) else q for q in r],sep='\t',file=f)
        self.pack()
        table(self.out,'Blocks_'+self.book+'.tsv',self.rows)
        table(self.out,'Plots_'+self.book+'.tsv',self.land)
        table(self.out,'Signs_'+self.book+'.tsv',self.signs.values())
        table(self.proof,self.book+'.views',self.plates)
        if self.tests:table(self.proof,'tests.views',[('qa183','lots',0,0,0,0,12,0),*self.tests])
        print(self.book,'sites',len(self.ids),'features',len(self.rows),'doors',self.leaves,'signs',len(self.signs),'checks',len(self.tests))
        print(Counter(row[0] for row in self.rows))

class Plot:
    def __init__(self,plans,key,point,theta=0.,service=None):
        self.plans=plans;self.key=key;self.p=np.asarray(point,float);self.a=theta
        self.service=service
    @property
    def b(self):return self.plans.b
    def at(self,x=0,y=0,z=0):
        return local(self.p,self.a,(x,y,z))
    def shift(self,x=0,y=0,z=0,theta=0):
        return Plot(self.plans,self.key,self.at(x,y,z),self.a+theta,self.service)
    def lit(self,hours):
        return Plot(self.plans,self.key,self.p,self.a,hours)
    def put(self,m,x=0,y=0,z=0,a=0,k=10,*,size=(1.,1.,1.),hard=True,dry=False,tint=(1,1,1),flag=0,center=None):
        if self.service is not None and k in (13,17):
            # Only diffuser pages need a programme. Keep their low bits,
            # sort them separately and retain door and vehicle metadata.
            slots=m.parts if isinstance(m,Mesh) else (material for _,material in m)
            if any(abs(slot)==110 for slot in slots):
                opens,closes=self.service
                assert .0<=opens<24 and .0<=closes<=24 and flag<256
                start,stop=math.floor(opens),math.ceil(closes)
                if start==stop:start,stop=0,24
                flag|=(1<<23)|(start<<8)|(stop<<13)
        self.b.put(m,self.at(x,y,z),self.a+a,k,scale=size,flag=flag,solid=hard,exposure=0. if dry else 1.,tint=tint,centre=center)
    def pair(self,near,far,x=0,y=0,z=0,a=0,**kw):
        self.put(near,x,y,z,a,**kw)
        self.put(far,x,y,z,a,k=11,flag=1,hard=False)
    def model(self,key,build,x=0,y=0,z=0,a=0,k=13,**kw):
        self.put(self.b.family(key,build),x,y,z,a,k,**kw)
    def sign(self,n,label,caption,*args,fg='f4e8ce',bg='25404a',motif=0,indoor=False):
        self.plans.tag(n,label,caption,fg,bg,motif)
        x,y,z,w,h,angle=args
        def marker():
            s=Shape();s.sign(n,0.,0.,0.,w,h)
            return s
        self.model(('sign',n,w,h),marker,x,y,z,angle,13 if indoor else 10)
    def parcel(self,x,y,w,d,zone=0,pad=.0):
        self.plans.street([self.at(x+i*(w*.5+pad),y+j*(d*.5+pad)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],zone)
    def site(self,code,kind,title,x,y,z,heading=-90,**kwargs):
        self.plans.sites(code,self.key,kind,title,self.at(x,y,z),math.degrees(self.a)+heading,**kwargs)
    def test(self,label,x,y,z=0.):
        self.plans.test(label,self.at(x,y,z))
    def shot(self,label,x,y,z,yaw,tilt=-4,**kw):
        self.plans.stamp(label,self.at(x,y,z),math.degrees(self.a)+yaw,tilt,**kw)
    def checkpath(self,label,points,step=.42):
        n=0
        for p,q in zip(points,points[1:]):
            for v in np.linspace(p,q,1+int(math.ceil(np.linalg.norm(np.subtract(q,p))/step)),endpoint=False):
                self.test(label+'.'+str(n),*v);n+=1
        self.test(label+'.'+str(n),*points[-1])
    def door(self,style,x,y,z,angle,design,inside=False,span=1.47,height=2.48):
        # ARidgeDoor consumes the world pose of the first record, with the
        # remaining models attached in hinge-local space. Never merge leaves.
        self.plans.leaves+=1
        pivot=self.at(x,y,z)
        parts=self.b.family(('leaf',style),design)
        assert parts
        args=dict(centre=pivot,unique=self.plans.leaves,exposure=0.,flag=32 if inside else 0)
        assert .83<span<1.806 and 2.06<height<2.971
        self.b.put(parts[:1],pivot,self.a+angle,kind=12,scale=(1.,span/1.47,height/2.48),**args)
        self.b.put(parts,(0,0,0),0,kind=12,**args)

def railbox(m,c,a,b,h0,h1,width):
    u,v=np.array([*a,(h0+h1)/2]),np.array([*b,(h0+h1)/2])
    s=Shape()
    s.strut(m,c,u,v,width,h1-h0)
    return s

def plank(m,c,w=1,d=1,h=1):
    s=Shape();s.block(m,c,0,0,0,w,d,h);return s

def island_plots(plans,ward):
    return Plot(plans,ward,DIST[ward].point)

def entrance(m,c,handle=BRASS,screen=False,style=0):
    a=Shape()
    a.block(m,c,0,.745,1.25,.069,1.46,2.45)
    for face in (-1,1):
        for y in (.082,1.398):a.block(-m,tone(c,.75),.045*face,y,1.25,.027,.11,2.43)
        for z in (.108,.878,2.381):a.block(-m,tone(c,.72),.043*face,.743,z,.025,1.32,.124)
        if screen:
            for j in range(15):
                a.strut(-88,tone(c,.92+(.09 if j%2 else 0)),(.054*face,.14,1.014+.09*j),(.054*face,1.334,1.014+.09*j),.055,.068)
        elif style:
            for j in range(4):
                a.block(-m,tone(c,.81+j%2*.21),.038*face,.29+.302*j,1.618,.025,.278,1.29)
            for z in (.324,.576):
                a.block(-m,tone(c,.83),.045*face,.755,z,.023,1.124,.207)
        else:
            for z in (.53,1.632):
                a.block(-m,tone(c,1.12),.046*face,.729,z,.03,1.13,.49 if z<1 else 1.19)
        a.block(-90,handle,.072*face,1.318,1.08,.03,.101,.23)
        a.pole(-90,handle,(.078*face,1.318,1.11),(.126*face,1.318,1.11),.022)
        a.pole(-90,handle,(.126*face,1.252,1.11),(.126*face,1.404,1.11),.017)
        a.drum(-91,DARK,.091*face,1.30,1.01,.008,.028)
    for z in (.22,1.18,2.22):a.drum(-91,handle,.039,.025,z,.029,.111)
    return a
