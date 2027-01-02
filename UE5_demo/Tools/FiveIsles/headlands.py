"""Public stops on the high causeways and the cutting east of the port.

Keep the alignment, every main deck and the guard on the outside of every
curve. The exposed coast gets a pile-supported landing, not a solid fill.
The three-metre joins are calculated in the same coordinates as roads.py.
"""
from dataclasses import dataclass
from pathlib import Path
from math import pi,atan2,degrees,radians,sin,cos,hypot,ceil
import numpy as np
import csv,struct,sys
from atlas import frame,Batch,store
from scree import packed
from parcels import Plans,Plot
from roadbook import Survey
from roads import buffer
from land import pixel
from forms import (Shape,srgb,tone,BRONZE,BRASS,CREAM,DARK,MIST,GREY,WHITE,
                   TEAL,ASH,NUT,CEDAR,LAMP,DENIM,COPPER,PLUM)
from parks import SCORIA,BRICK,PAVERS,PINE,BLOCK,STONE,SLATE,RUST,CHAR
from civic import station,route_map
from tradecraft import service_counter
from flights import steps,frame_deck
from verges import face

BLUE=srgb('205f77')
FAWN=srgb('d9c5a3')
OCHRE=srgb('dfa74c')
RED=srgb('b64a35')
WAVE=srgb('3e8c87')
BONE=srgb('e1d9c0')
INK=srgb('1c303a')

@dataclass(frozen=True)
class Stop:
    key:str
    chain:int
    side:int
    address:int
    title:str
    ward:int
    width:float
    depth:float
    rise:float
    ramp:float
    piled:bool
    def guard(self,r):
        s=self.chain-3.
        assert self.piled and s%6==0.
        j=max(0,int(np.searchsorted(r.s,s,side='right'))-1)
        return r.at(s)+r.axes[j]*(r.edge-.12)*self.side+[0.,0.,.071]

def openings(path,world,plan,report):
    """Identify a railing by all of mesh, placement, page and material.
    Require all components of the local guard, including its reflectors.
    Two stops on the same road have distinct anchors and separate cuts.
    """
    with (report/'openings.tsv').open('w') as log:
        for coast in ('S','W'):
            group=[row for row in plan if row.piled and
                   ((world.links[row.key].coast=='S')==(coast=='S'))]
            if group:cut_panels(path,world,group,coast,log)

def cut_panels(path,world,plan,coast,log):
    sample=Batch()
    components=sample.family('railing',lambda:buffer(coast,False))
    expected={}
    data=packed(path)
    n,page_count=struct.unpack_from('<ii',data)
    offset=8
    for i in range(n):
        begin=offset
        nv,nt=struct.unpack_from('<ii',data,offset)
        offset+=8+44*nv+4*nt
        for ref,slot in components:
            if offset-begin==len(sample.meshes[ref]) and data[begin:offset]==sample.meshes[ref]:
                assert abs(slot) not in expected
                expected[abs(slot)]=i
    assert len(expected)==len(components)==(3 if coast=='S' else 2),expected
    out=bytearray(data[:offset])
    sockets={row.key+'@'+str(row.chain):row.guard(world.links[row.key]) for row in plan}
    targets={(name,slot) for name in sockets for slot in expected}
    opened=[]
    for _ in range(page_count):
        kind,u,v,page,qty=struct.unpack_from('<5i',data,offset)
        offset+=20
        part=data[offset:offset+88*qty]
        offset+=len(part)
        if kind==10:
            rows=np.frombuffer(part,'<f4').reshape(qty,22)
            bits=rows.view('<i4')
            indices=[]
            for slot,mesh in expected.items():
                candidates=np.flatnonzero((bits[:,0]==mesh)&(bits[:,1]==slot))
                if not candidates.size:continue
                xyz=rows[candidates][:,[9,17,13]]
                for name,anchor in sockets.items():
                    gap=np.linalg.norm(xyz-anchor,axis=1)
                    for j in np.flatnonzero(gap<.03):
                        targets.remove((name,slot))
                        indices.append(candidates[j])
                        opened.append((name,slot,mesh,*np.round(xyz[j],4),round(gap[j],6)))
            if indices:
                qty-=len(indices)
                part=np.delete(np.frombuffer(part,'V88'),indices).tobytes()
        assert qty>0
        out.extend(struct.pack('<5i',kind,u,v,page,qty))
        out.extend(part)
    assert offset==len(data) and not targets,targets
    assert len(out)==len(data)-88*len(opened)
    for item in opened:print(*item,sep='\t',file=log)
    store(path,out)

class Landing:
    def __init__(self,world,book,row):
        self.info=world
        self.stop=row
        link=world.links[row.key]
        s=row.chain
        x,y,deck=link.at(s)
        n=link.cross(s)*row.side
        yaw=atan2(-n[0],n[1])
        pos=np.array([x+n[0]*link.edge,y+n[1]*link.edge,deck+row.rise+.091])
        self.p=Plot(book,row.ward,pos,yaw)
        self.link=link
        self.axis=frame(yaw)[:2,:2]
        self.start=row.ramp
        self.end=row.ramp+row.depth
        self.w=row.width*.5
        self.mid=(self.start+self.end)*.5
        self.sea=row.piled
        self.a=Shape()
        self.tag='port'+str(row.address)
        self.p.parcel(.0,self.mid,row.width+.78,row.depth+.76,1)
        self.p.parcel(.0,.5*self.start,6.82,self.start+.5,1)
        # The reverse view up the Silver cutting is several metres above
        # the garden. A fixed tangent at the entrance would be underground.
        for title,travel,hour in (('drive',1,12.73),('drive2',-1,15.35)):
            station=s-35.6*row.side*travel
            deck_point=link.at(station)
            deck_point[:2]+=link.cross(station)*row.side*travel*min(link.half*.47,2.1)
            deck_point[2]+=.096
            delta=self.p.at(.0,self.start+.84,1.11)-deck_point-[.0,.0,1.6]
            book.stamp(self.tag+title,deck_point,degrees(atan2(delta[1],delta[0])),
                       degrees(atan2(delta[2],hypot(*delta[:2]))),hour=hour)
        self.p.shot(self.tag+'vista',-19.,-15.,14.,46.,-26.,hour=10.41)
        self.p.shot(self.tag+'arrival',1.52,-7.,-row.rise,96.,7,hour=13.46)
        self.p.shot(self.tag+'night',-9.41,-6.36,.0,56.,5,hour=19.47)
    def terrain(self,x,y):
        pt=self.p.at(x,y,.0)
        return float(self.info.ground(pt[:2]))-pt[2]
    def entrance(self):
        row=self.stop
        r=self.link
        points=(r.s-row.chain)*row.side
        span=2.933 if row.piled else 3.154
        sections=np.array(sorted({-span,.0,span,*[float(x) for x in points if .132<abs(x)<span-.13]}))
        s=row.chain+sections*row.side
        n=np.stack([np.interp(s,r.s,v) for v in r.axes.T],axis=-1)
        corners=r.at(s)+n*row.side*(r.edge-.294)+[.0,.0,.097]
        first=corners-self.p.p
        first[:,:2]=first[:,:2]@self.axis.T
        last=np.stack((sections*2.51/span,np.full_like(s,self.start+.051),np.full_like(s,.012)),axis=-1)
        a=self.a
        for j in range(len(s)-1):
            quad=[first[j],first[j+1],last[j+1],last[j]]
            face(a,87 if row.piled else 82,ASH if row.piled else PAVERS,quad)
            a.face(-81,STONE,[pt-[.0,.0,.324] for pt in quad[::-1]])
        for i,sign in ((0,-1),(-1,1)):
            edge=first[i]+[.0,.321,.0]
            foot=last[i]
            a.strut(87 if row.piled else 81,NUT if row.piled else BLOCK,
                    edge-[.0,.0,.179],foot-[.0,.0,.179],.237,.427)
            if row.piled:
                a.baluster(91,INK,edge,foot,1.089)
                a.drum(98,BONE,*edge[:2],edge[2]-.794,.176,1.826,10,.141)
                a.drum(-90,BRASS,*edge[:2],edge[2]+1.02,.169,.105,11)
                a.drum(-110,LAMP,*edge[:2],edge[2]+1.122,.113,.145,10)
                a.drum(-91,INK,*edge[:2],edge[2]+1.261,.163,.045,11)
            else:
                a.strut(81,SCORIA,edge-[.0,.0,.594],foot-[.0,.0,.594],.194,.941)
        for i in np.linspace(-.75,.75,3):
            z=float(np.interp(i*span,sections,first[:,2]))
            self.p.checkpath(self.tag+'gate'+str(int(i*10)),[(i*span,-1.,z),(i*span,-.206,z),
                            (i*2.51,self.start+.051,.012),(i*2.51,self.start+.837,.0)],.31)
    def base(self,m=87,c=CEDAR):
        a=self.a
        q=self.stop
        x=self.w
        y=self.start
        d=self.end
        mid=self.mid
        a.block(m,c,.0,mid,-.194,q.width,q.depth,.388)
        self.entrance()
        if self.sea:
            for k in (-1.,1.):
                a.block(87,NUT,x*k,mid,-.211,.232,q.depth+.08,.576)
                a.baluster(91,INK,(k*2.51,y,0),(k*x,y,0),1.102)
                a.baluster(91,INK,(k*x,y,0),(k*x,d,0),1.102)
                a.block(87,ASH,k*(x-.174),mid,.028,.345,q.depth,.065)
            a.baluster(91,INK,(-x,d,0),(x,d,0),1.102)
            # Terminate the raised perimeter trim either side of the
            # entrance. The full-length bearer stays below the walking face.
            a.block(87,NUT,.0,d,-.202,q.width+.331,.168,.568)
            a.block(87,NUT,.0,y,-.311,q.width+.331,.168,.568)
            for sign in (-1.,1.):
                a.block(87,NUT,sign*(x+2.669)*.5,y,.021,x-2.349,.168,.122)
            for j in np.linspace(y+.67,d-.67,1+ceil((q.depth-1.34)/4.61)):
                a.block(81,STONE,.0,j,-.679,q.width,.588,.603)
                for i in np.linspace(-x+.758,x-.758,1+ceil((q.width-1.516)/6.41)):
                    bottom=self.terrain(i,j)-1.41
                    assert bottom<-1.136,(q.key,i,j,bottom)
                    a.drum(81,CREAM,i,j,bottom,.429,-.811-bottom,12,.356)
                    a.drum(91,INK,i,j,-1.132,.399,.192,14)
                    if bottom<-3.924:
                        for t in (-1,1):
                            if abs(i+2.017*t)>x:continue
                            a.strut(91,SLATE,(i,j,-3.019),(i+t*2.014,j,-.954),.268,.262)
            for j in np.linspace(-x+.489,x-.489,1+ceil((2*x-.978)/2.331)):
                a.block(87,NUT,j,mid,-.449,.219,q.depth+.064,.306)
        else:
            a.block(81,STONE,.0,mid,-1.167,q.width-.167,q.depth-.114,1.78)
            for t in (-1,1):
                a.block(81,CREAM,t*x,mid,-.066,.253,q.depth+.053,.309)
                a.block(81,STONE,t*(x+2.541)*.5,y,-.071,x-2.53,.179,.298)
        self.p.put(a,k=10)
        self.p.checkpath(self.tag+'apron',[(-x+1.07,y+1.19,.0),(x-1.07,y+1.19,.0)])
        return self.p
    def report(self,log):
        q=self.stop
        # Highest possible ground on the walkable deck and its apron.
        xx,yy=np.meshgrid(np.linspace(-self.w,self.w,81),np.linspace(self.start,self.end,51))
        pts=np.stack((xx,yy),axis=-1)@self.axis+self.p.p[:2]
        clearance=self.p.p[2]-self.info.ground(pts)
        peak=np.unravel_index(np.argmin(clearance),clearance.shape)
        col,row=pixel(self.p.p[:2])
        print(q.address,q.title,q.key,q.chain,q.side,self.info.ward[row,col],*np.round(self.p.p,3),
              round(float(clearance.min()),4),round(float(clearance.max()),4),round(xx[peak],2),round(yy[peak],2),
              sep='\t',file=log,flush=True)
        assert clearance.min()>.029,(q,clearance.min(),xx[peak],yy[peak])


def vending(p,row,kind,kind_name,service,product,inscription,period,lettering=None):
    """The open-air vendor owns a real till, visible stock and a roster."""
    code=row.address
    title=row.title
    p.site(code,kind,title,.0,-1.686,.0,-90.,extra=kind_name,opens=period[0],closes=period[1])
    from shopfitting import EQUIVALENT
    service_counter(p.lit(period),service,code%4,code,fascia=inscription,
                    craft=EQUIVALENT.get(product,product),lettering=lettering)
    station(p,code,title,.0,-1.24,90.,product,alt=(.0,1.075))
    for i,dx in enumerate((-.83,.83)):
        line=[(.0,1.075,.0),(dx,1.075,.0),(dx,1.287,.0)]
        for point in line:p.plans.record('duty',2200000+10*code,i,*p.at(*point))
        p.checkpath('quay.'+str(code)+'.'+str(i),line)
    p.checkpath('service.'+str(code),[(.0,-1.24,.0),(1.884,-1.24,.0),(1.884,1.075,.0),(.0,1.075,.0)])
    p.shot('service'+str(code),1.166,-3.096,.0,109,-12,hour=12.47)

def cycle(paint,carrier):
    """A parked step-through bicycle, supported at the front axle rack."""
    a=Shape()
    rubber=srgb('29252a')
    hub=.356
    for x in (-.55,.55):
        for r,thick,m,c in ((.331,.028,-94,rubber),(.298,.013,-91,MIST)):
            a.lathe(m,c,[x,0.,hub],[(r+thick*cos(t),thick*sin(t)) for t in np.linspace(.0,pi*2,8)],36,
                    orient=((1,0,0),(0,0,1),(0,-1,0)))
        for j in range(15):
            t=j*2*pi/15
            a.pole(-91,MIST,(x,.024*(1-2*(j%2)),hub),(x+.297*cos(t),.0,hub+.297*sin(t)),.003, n=5,cap=False)
        a.pole(91,CHAR,(x,-.074,hub),(x,.074,hub),.041,n=8)
        for sign in (-1,1):
            start=x,sign*.057,hub
            a.pole(91,paint,start,(-.226,.0,.817) if x<.0 else (.441,.0,.703),.017,n=7)
            if x<.0:a.pole(91,paint,start,(-.053,.0,.325),.018,n=7)
    a.pole(91,paint,(-.226,.0,.824),(-.053,.0,.325),.024,n=8)
    a.pole(91,paint,(-.053,.0,.325),(.425,.0,.761),.033,n=9)
    a.pole(91,paint,(-.213,.0,.771 if not carrier else .622),(.414,.0,.827),.022,n=8)
    a.pole(-91,MIST,(-.226,.0,.817),(-.247,.0,.882),.012,n=8)
    a.block(94,NUT,-.202,.0,.899,.223,.132,.056)
    a.pole(91,CHAR,(.441,.0,.703),(.362,.0,1.035),.025,n=9)
    a.pole(91,CHAR,(.362,.0,1.035),(.431,.0,1.037),.017,n=8)
    for sign in (-1.,1.):
        a.pole(91,MIST,(.431,.0,1.037),(.387,.194*sign,1.088),.016,n=9)
        a.pole(94,rubber,(.387,.194*sign,1.088),(.317,.282*sign,1.088),.022,n=9)
        a.pole(-91,SLATE,(-.053,.068*sign,.325),(-.047,sign*.083,.325+.168*sign),.012,n=6)
        a.block(-94,CHAR,-.047,sign*.126,.325+.168*sign,.068,.099,.024)
    a.pole(-91,CHAR,(-.053,-.054,.325),(-.053,-.08,.325),.092,n=15)
    for z in (.274,.424):a.strut(-91,CHAR,(-.553,-.067,.344+(z-.325)*.45),(-.053,-.067,z),.012)
    if carrier:
        a.block(91,SLATE,-.572,.0,.757,.371,.242,.027)
        for j in (-1,1):
            a.strut(-91,SLATE,(-.55,j*.063,hub),(-.691,j*.102,.764),.015)
            a.block(94,NUT,-.597,.137*j,.582,.309,.136,.293)
            a.block(-94,CEDAR,-.597,.148*j,.697,.332,.151,.091)
            a.block(-90,BRASS,-.597,.231*j,.671,.063,.01,.061)
    return a

def station_rack(p):
    a=Shape()
    for j in range(5):
        y=-1.62+.81*j
        for x in (.288,.809):
            a.drum(91,SLATE,x,y,.012,.034,.666,9)
            a.drum(-91,BRONZE,x,y,.035,.072,.053,10)
        a.strut(91,SLATE,(.288,y,.67),(.809,y,.67),.069)
    for x in (.288,.809):a.block(91,DARK,x,.0,.028,.089,3.701,.06)
    p.put(a)
    for j,c in enumerate((RED,PINE,BLUE)):
        p.model(('bicycle',j),lambda:cycle(c,j!=1),.0,-1.62+.81*(j if j<2 else 3)+.127,.0,k=10)

def port_cafe(landing,sign):
    """Folded copper canopy with a brick spine against the road cutting."""
    from parks import sit,refuse,drainage
    from benchstock import object_model
    p=landing.base(82,PAVERS)
    q=landing.stop
    w=landing.w
    f=landing.start
    b=landing.end
    a=Shape()
    for j in (-1,1):
        a.block(80,BRICK,j*(w-1.76),b-.11,.873,3.512,.243,2.163)
        a.block(81,CREAM,j*(w-1.76),b-.11,1.964,3.569,.299,.154)
        a.block(81,STONE,j*(w-.161),b-1.243,.361,.326,2.446,1.009)
        a.block(81,CREAM,j*(w-.161),b-1.243,.897,.383,2.512,.121)
    a.block(80,BRICK,-1.046,b-.223,1.477,2*w-4.738,.42,3.512)
    a.block(81,FAWN,-1.046,b-.223,3.222,2*w-4.631,.494,.164)
    a.block(81,BLOCK,-1.046,b-.491,.362,2*w-4.631,.158,.768)
    for x in (-8.17,-2.11,3.812):
        a.block(81,STONE,x,f+2.426,.238,.566,.528,.523)
        a.block(91,INK,x,f+2.426,1.846,.221,.263,2.832)
        for y,z in ((f+.192,3.886),(b-.411,3.282)):
            a.strut(91,INK,(x,f+2.426,2.196),(x,y,z),.189,.154)
            a.strut(91,CHAR,(x,f+2.426,3.154),(x,y,z),.179,.126)
        a.block(91,COPPER,x,f+2.426,2.061,.257,.309,.224)
    # Concave wing; long roof ribs end in the central collector.
    for x in (-8.721,-2.11,4.427):
        a.block(91,DARK,x,f+2.48,3.246,.197,.276,.256)
    for y,z in ((f-.427,4.152),(b+.248,3.759)):
        a.block(92,TEAL,-2.126,y,z,13.819,.203,.256)
        a.block(-90,BRASS,-2.126,y,z-.096,13.836,.237,.034)
        a.strut(92,TEAL,(-2.126,f+2.476,3.338),(-2.126,y,z),13.784,.143)
        a.strut(-87,NUT,(-2.126,f+2.476,3.232),(-2.126,y,z-.116),13.758,.084)
        for x in np.linspace(-8.943,4.697,18):
            a.strut(92,BLUE,(x,f+2.476,3.391),(x,y,z+.083),.057,.082)
            a.strut(-87,CEDAR,(x,f+2.476,3.191),(x,y,z-.167),.067,.084)
    a.block(91,INK,-2.136,f+2.476,3.311,13.77,.223,.229)
    for x in (-5.11,.859):
        for y,z in ((f+1.303,3.384),(f+4.376,3.212)):
            a.block(-91,DARK,x,y,z,2.21,.279,.119)
            a.block(-110,LAMP,x,y,z-.076,2.099,.237,.051)
    for j in range(16):
        x=-1.31+j*.294
        a.block(87,NUT,x,b-.531,1.997,.165,.173,2.31,-.17)
        a.block(-90,BRASS,x,b-.629,1.156,.134,.06,.172)
    for x in (-8.004,-2.421):
        a.block(91,INK,x,f-.467,3.851,.156,.166,.679)
        a.block(-110,LAMP,x,f-.719,3.818,.089,.077,.481)
    p.put(a)
    p.sign(sign,q.title,'咖啡 · 骑行驿站',-5.211,f-.623,3.867,5.164,.694,.0,bg='183549',fg='ffe2aa',motif=1)
    deskx,desky=-5.131,b-2.617
    other=p.shift(deskx,desky)
    vending(other,q,'cafe','帆港 青砖 路口 咖啡 自行车','food','coffee',sign,(6,20))
    p.put(object_model('bottles',2),deskx-2.431,desky+.753,.0,pi*.5,k=13,dry=True)
    p.checkpath(landing.tag+'coffee',[(0.,f+1.23,.0),(deskx,f+1.23,.0),(deskx,desky-1.24,.0)])
    p.checkpath(landing.tag+'map',[(0.,f+1.23,.0),(5.628,f+1.23,.0),(5.628,b-2.542,.0)])
    sit(p,-.153,b-1.061,.0,0)
    sit(p,2.37,b-1.061,.0,0)
    route_map(p,5.439,b-.841,3)
    refuse(p,-8.328,f+3.634,2)
    drainage(p,-6.015,f+.316,w=2.364)
    drainage(p,4.117,f+.316,w=2.364)
    station_rack(p.shift(7.62,b-2.683))
    p.shot('portCycles',3.654,f+1.62,.0,34.,-11.,hour=11.25)
    p.shot('portRest',6.109,f+2.601,.0,160.,-6.,hour=13.11)


def wind_cups():
    """Cup anemometer. The drive axis is the central bronze spindle."""
    a=Shape()
    a.drum(-90,BRASS,.0,.0,-.286,.133,.462,16,.072)
    for j in range(3):
        arm=Shape()
        arm.pole(-91,INK,(.0,.0,.0),(1.278,.0,.0),.041,n=10)
        # Shape each cup with an inner wall, rounded lip and blind back.
        arm.lathe(-92,RED,(1.422,.0,.0),
                  [(.0,-.304),(.172,-.246),(.266,-.167),(.318,-.046),(.327,.148),
                   (.286,.154),(.274,-.04),(.222,-.133),(.148,-.211),(.0,-.242)],
                  19,orient=((1,0,0),(0,0,-1),(0,1,0)))
        arm.lathe(-91,BONE,(1.422,.0,.0),[(.326,.091),(.336,.091),(.336,.126),(.327,.132)],
                  19,orient=((1,0,0),(0,0,-1),(0,1,0)))
        a.extend(arm,angle=j*pi*2/3)
    return a

def optic():
    a=Shape()
    a.lathe(91,INK,(.0,.0,.0),[(.38,.0),(.38,.106),(.217,.129),(.139,.246),
                 (.097,.841),(.17,.877),(.167,1.081),(.0,1.081)],20)
    for i in range(6):
        u=i*pi/3
        a.drum(-91,BRONZE,.284*cos(u),.284*sin(u),.1,.034,.035,6)
    for j in (-1.,1.):
        a.strut(91,BLUE,(j*.106,.0,.937),(j*.306,.0,1.41),.092,.078)
        a.pole(90,BRASS,(j*.241,.0,1.412),(j*.342,.0,1.412),.087,n=14)
        x=j*.118
        a.pole(91,CREAM,(x,-.243,1.381),(x,.233,1.418),.089,.131,18)
        a.pole(91,DARK,(x,-.295,1.374),(x,-.221,1.382),.058,n=15)
        a.pole(91,INK,(x,.216,1.417),(x,.297,1.423),.139,n=16)
        a.pole(-91,WAVE,(x,.291,1.422),(x,.304,1.424),.109,n=14)
    a.block(91,DARK,.0,.0,1.403,.473,.085,.085)
    return a

def lifesaver(p,x,y,yaw,label):
    a=Shape()
    a.block(87,ASH,.0,.0,.764,.217,.161,1.56)
    a.block(91,BLUE,.0,-.047,1.293,.927,.067,1.047)
    pivot=(.0,-.174,1.304)
    orient=((1.,0,0),(0,0,1.),(0,-1.,0))
    for i in range(4):
        for start,angle,c in ((.0,.267,BONE),(.267,pi*.5-.267,RED)):
            a.lathe(94,c,pivot,[(.296+.084*cos(t),.084*sin(t)) for t in np.linspace(.0,pi*2,10)],
                    n=3 if c==BONE else 12,tilt=start+pi*.5*i,angle=angle,orient=orient)
        def link(t):
            u=(i+t)*pi*.5+.134
            r=.368+.078*sin(t*pi)
            return r*cos(u),-.185,1.304+r*sin(u)
        for j in range(9):a.pole(-96,FAWN,link(j/9),link((j+1)/9),.016,n=7)
    a.block(91,INK,.0,-.076,1.838,1.016,.374,.093)
    a.block(-110,LAMP,.0,-.233,1.784,.47,.044,.041)
    p.model(('safety station',label),lambda:a,x,y,0.,yaw,10)

def lookout(landing,sign):
    """An open navigation tower, with two full flights and a walk-around gallery."""
    from civic import motion
    from parks import sit,refuse
    p=landing.base(87,ASH)
    row=landing.stop
    floor=3.294
    ring=floor*2
    cy=landing.start+8.78
    c=p.shift(.0,cy,.017)
    # The stair rests just proud of the timber deck rather than sharing
    # coplanar quads with it. Solid ramps carry the walking collision.
    steps(c,2,floor,91,FAWN,INK,top=True,qa='tower')
    a=Shape()
    for i in (-1.,1.):
        for j in (-1.,1.):
            x,y=i*2.36,j*3.598
            a.block(81,STONE,x,y,.175,.704,.69,.429)
            a.block(91,INK,x,y,.432,.651,.624,.156)
            a.block(91,RED,x,y,ring*.5,.292,.292,ring-.187)
            for z in (.644,2.931,3.281,5.991):
                a.block(91,BONE,x,y,z,.335,.344,.207)
                for t in (-1,1):a.block(-90,BRASS,x+.17*t,y-.076,z,.052,.06,.06)
            a.strut(91,RED,(x,y,ring-2.219),(3.997*i,y,ring-.226),.191)
            a.strut(91,RED,(x,y,ring-2.219),(x,5.216*j,ring-.222),.191)
        for t in (.5,1.5):
            if i<0:continue
            z=floor*t
            a.block(91,INK,.0,3.211,z-.193,4.875,.196,.241)
            a.baluster(91,INK,(-2.076,3.354,z),(2.076,3.354,z),1.076)
            for j in (-1.,1.):a.baluster(91,INK,(2.078*j,1.622,z),(2.078*j,3.354,z))
        for t in (1.,2.):
            z=floor*t
            if i>0:a.block(91,INK,.0,-3.217,z-.203,4.872,.182,.236)
            if t==1 and i==1:
                a.baluster(91,INK,(-2.086,-3.353,z),(2.086,-3.353,z),1.076)
            if t==1:a.baluster(91,INK,(2.079*i,-1.618,z),(2.079*i,-3.367,z))
            a.block(91,RED,2.352*i,.0,z-.281,.276,7.443,.391)
        for idx in range(2):
            low=.504+idx*floor
            for j in (-1.,1.):
                a.strut(91,BONE,(i*2.367,-3.476*j,low),(i*2.367,3.476*j,low+2.512),.146,.135)
        a.block(91,RED,i*4.45,.0,ring-.197,.142,11.857,.496)
        a.block(91,RED,.0,i*5.879,ring-.197,8.931,.127,.496)
        a.baluster(91,INK,(4.371*i,-5.797,ring),(4.371*i,5.797,ring),1.162)
        a.baluster(91,INK,(-4.371,5.797*i,ring),(4.371,5.797*i,ring),1.162)
        for j in (-1.,1.):
            a.drum(91,INK,4.369*i,5.796*j,ring,.071,1.263,9)
            a.drum(-110,LAMP,4.369*i,5.796*j,ring+1.257,.116,.193,12)
            a.drum(-91,INK,4.369*i,5.796*j,ring+1.446,.141,.067,12,.066)
        # Wind braces support the daymark and the weather instruments.
        for j in (-1.,1.):
            a.block(91,RED,i*2.28,2.917*j,ring+1.629,.217,.244,3.32)
            a.strut(91,INK,(i*2.28,2.917*j,ring+2.14),(i*3.327,2.917*j,ring+3.207),.137)
            a.strut(91,INK,(i*2.28,2.917*j,ring+2.14),(i*2.28,3.804*j,ring+3.207),.137)
            a.block(-110,LAMP,i*2.51,3.351*j,ring+3.094,.309,.309,.074)
        a.block(91,INK,i*3.431,.0,ring+3.236,.152,8.108,.304)
        a.block(91,INK,.0,i*4.039,ring+3.236,6.911,.141,.304)
        a.strut(92,BONE,(3.428*i,.0,ring+3.345),(.0,.0,ring+4.167),8.21,.163)
        for j in range(11):
            y=-4.+j*.8
            a.strut(-92,RED,(3.437*i,y,ring+3.438),(.0,y,ring+4.265),.072,.059)
    frame_deck(a,87,ASH,8.883,11.756,.0,.0,.0,.0,ring,.241)
    for j in (-1.,1.):
        a.block(91,INK,.0,j*4.711,ring-.283,8.868,.19,.326)
        a.block(-110,LAMP,.0,j*4.711,ring-.471,2.776,.166,.066)
    # Pier-head light and weather mechanism on the ridge line.
    base=ring+4.152
    a.block(91,RED,.0,.0,base+.052,.268,8.39,.227)
    a.drum(91,INK,.0,.0,base,.261,1.337,17,.213)
    for i in (0,1,2):
        a.drum(91,BRONZE,.0,.0,base+.433*i,.31,.154,17)
    a.drum(91,RED,.0,.0,base+1.326,.574,.223,22)
    a.drum(-110,LAMP,.0,.0,base+1.524,.411,.864,24)
    for j in range(8):
        t=j*pi/4
        a.drum(91,INK,.463*cos(t),.463*sin(t),base+1.529,.029,.88,7)
    a.drum(91,RED,.0,.0,base+2.398,.631,.321,22,.17)
    a.drum(-90,BRASS,.0,.0,base+2.679,.088,.413,10)
    c.put(a)
    motion(c,3935,wind_cups,.0,.0,base+3.266,v=68.,mode=2,reach=416.)
    p.sign(sign,row.title,'风速 · 瞭望',.0,cy-6.026,ring-.141,5.017,.724,.0,bg='943528',fg='fff5d4',motif=3)
    upper=c.shift(z=ring)
    for i in (-1.,1.):
        upper.model('glass',optic,i*3.341,4.786,.0,-i*.364,10)
        upper.checkpath('horizon'+str(int(i)),[(1.02,-2.71,.0),(1.02,-4.528,.0),
                        (i*3.319,-4.528,.0),(i*3.319,3.681,.0)])
        upper.checkpath('crossdeck'+str(int(i)),[(i*3.21,3.738,.0),(i*2.163,4.707,.0),(.0,4.707,.0)])
        sit(p,i*5.752,cy-2.69,i*pi*.5,1)
        sit(p,i*5.752,cy+.071,i*pi*.5,1)
    p.site(row.address,'station',row.title,-1.024,cy-4.217,.0,-90.,extra='鸥沙 风针 大桥 登塔 观景 风速')
    p.checkpath('lookout',[(.0,landing.start+1.398,.0),(-1.021,cy-4.153,.0),(-1.021,cy-2.31,.017)])
    p.checkpath('around',[(-4.433,landing.start+1.509,.0),(-4.433,cy+4.393,.0),
                          (4.433,cy+4.393,.0),(4.433,landing.start+1.509,.0)])
    route_map(p,-6.128,cy+5.654,4)
    lifesaver(p,6.494,landing.start+.44,pi,1)
    refuse(p,-7.063,landing.start+2.721,1)
    p.shot('towerFeet',-1.123,cy-5.317,.0,90.,6.8,hour=12.71)
    upper.shot('towerGlasses',3.77,.895,.0,108.,-6.,hour=17.13)
    upper.shot('towerSea',.0,4.549,.0,73.,-8.,hour=13.72)
    upper.shot('towerRoad',.0,-4.471,.0,-83.,-17.,hour=16.384)
    p.shot('towerSky',24.9,cy+18.,13.266,-147.,-14.,hour=12.41)
    p.shot('towerWind',-3.278,cy-3.621,12.626,44.,-19.,hour=13.417)


def mullet(style):
    # Tapered tails, fins, spine and belly have separate shell colours.
    a=Shape()
    back=(BLUE,SLATE,TEAL,RUST)[style]
    front=(FAWN,BONE,CREAM,OCHRE)[style]
    sections=[(.0,.004),(.037,.049),(.107,.077),(.251,.061),(.356,.024),(.426,.056)]
    for (z,r),(h,R) in zip(sections,sections[1:]):
        def point(t,l,w):
            u=t*pi/6
            return w*cos(u),w*.54*sin(u),l
        for j in range(12):
            tint=back if 2<=j<=4 else front if 7<=j<=10 else tone(front,.77)
            a.face(-94,tint,[point(j,z,r),point(j+1,z,r),point(j+1,h,R),point(j,h,R)])
    a.pole(-94,INK,(-.018,-.037,.074),(-.018,.037,.074),.012,n=7)
    a.strut(-91,CREAM,(.0,.0,.421),(.0,.0,.549),.009)
    return a

def clothesline():
    a=Shape()
    for t in (-1,1):
        a.drum(87,NUT,t*1.909,.0,.0,.097,2.268,9,.069)
        a.drum(-96,OCHRE,t*1.909,.0,1.918,.103,.246,9)
    for z in (1.093,2.071):
        a.pole(87,ASH,(-2.116,.0,z),(2.116,.0,z),.041,n=7)
        for j in range(15):
            u=j*.261-1.801
            a.extend(mullet((j+int(z))%4),(u,.0,z-.506),j*1.783)
    return a

def eelpot(v):
    a=Shape()
    for z,r in ((.026,.501),(.265,.472),(.514,.398),(.672,.261),(.717,.188)):
        a.lathe(87,CEDAR,(.0,.0,z),[(r+.024*cos(t),.024*sin(t)) for t in np.linspace(.0,pi*2,6)],n=15)
    for i in range(20):
        t=i*pi*.1
        c=(NUT,STRAW_WOOD,ASH)[(v+i)%3]
        loop=[(r*cos(t),r*sin(t),z) for z,r in ((.0,.502),(.265,.472),(.514,.398),(.672,.261),(.717,.188),(.413,.091))]
        for lo,hi in zip(loop,loop[1:]):a.strut(87,c,lo,hi,.024,.022)
    return a

STRAW_WOOD=srgb('b19666')

def fish_hall(landing,sign):
    """Open gabled smoking and drying shed near the split sand bar."""
    from benchstock import object_model
    from parks import refuse,sit
    q=landing.stop
    f=landing.start
    p=landing.base(87,CEDAR)
    # Shift the covered market to the left. Leave the right deck in sun.
    g=p.shift(-3.037,f+5.584)
    a=Shape()
    for s in (-1,1):
        edge=4.63*s
        a.strut(92,RED,(edge,.0,3.239),(.0,.0,5.466),7.989,.126)
        for k in range(23):
            y=-3.937+k*.358
            a.strut(-92,COPPER,(edge,y,3.312),(.0,y,5.547),.067,.051)
        a.block(87,NUT,edge,.0,3.183,.189,8.321,.299)
        a.block(87,NUT,.0,s*3.488,3.138,8.294,.211,.259)
        for j in (-3.419,-1.146,1.146,3.419):
            a.block(81,STONE,4.019*s,j,.106,.378,.386,.281)
            a.block(87,NUT,4.019*s,j,1.694,.241,.224,3.063)
            a.strut(87,ASH,(edge,j,3.067),(.0,j,5.368),.119,.192)
            a.strut(87,ASH,(4.019*s,j,2.35),(s*3.202,j,3.16),.133,.136)
            a.block(-96,FAWN,4.019*s,j,1.689,.269,.264,.294)
        for j in (-3.47,3.47):
            a.strut(87,CEDAR,(.0,j,3.177),(s*2.221,j,4.238),.151,.153)
            if s>0:a.block(87,ASH,.0,j,4.105,.19,.155,1.973)
            a.drum(-91,INK,s*2.574,j,2.423,.021,.698,8)
            a.globe(-110,LAMP,(s*2.574,j,2.443),.244,n=13,high=1.179)
            a.drum(-92,BLUE,s*2.574,j,2.542,.29,.158,13,.082)
    for j in range(27):
        a.block(87,(CEDAR,NUT,ASH)[j%3],(j-13)*.282,3.428,1.326,.237,.097,2.687)
    a.block(92,INK,.0,.0,5.517,.197,8.199,.174)
    a.block(87,ASH,.0,.0,3.187,8.301,.181,.226)
    g.put(a)
    g.sign(sign,q.title,'晒场 · 咸鱼',.0,-3.684,3.158,4.193,.586,.0,bg='1f4e58',fg='fbeacd',motif=0)
    vending(g,q,'market','鸥沙 椰渡 晾晒 鱼市','market','fish',sign,(5,17))
    g.put(object_model('bottles',1),-3.375,1.926,.0,pi*.5,k=13,dry=True)
    g.put(object_model('offer:market:fish',1),-2.964,-1.947,.0,pi*.5,k=13,dry=True)
    g.put(object_model('offer:market:smoke',2),3.073,1.57,.0,-pi*.5,k=13,dry=True)
    g.checkpath('dried',[(-.0,-4.533,.0),(.0,-1.249,.0),(-1.517,-1.249,.0)])
    for j in range(2):
        p.model('rack fish',clothesline,4.792,f+5.123+2.347*j,.0,-.104+.187*j,10)
    for j,(dx,dy) in enumerate(((3.149,2.58),(3.327,3.633),(6.783,3.461),(6.531,2.312))):
        p.model(('pot',j%3),lambda:eelpot(j%3),dx,f+dy,.0,.329*j,10)
    p.checkpath('washline',[(4.91,f+1.173,.0),(4.97,f+4.011,.0)])
    p.checkpath('inspect',[(1.964,f+1.191,.0),(1.971,f+8.961,.0),(6.807,f+8.986,.0)])
    lifesaver(p,landing.w-.304,f+6.214,-pi*.5,0)
    sit(p,4.57,landing.end-.763,.0,3)
    refuse(p,-7.387,landing.end-.823,1)
    p.shot('curing',6.044,f+2.042,.0,121.,-8.,hour=10.37)
    p.shot('fishworker',-3.135,f+2.982,.0,72.,-11.,hour=11.765)
    p.shot('fishroof',-7.873,f-7.845,5.383,52.,-13.,hour=15.812)


def garden(landing,sign,nursery):
    """A public turning garden on the climb, separated from the hillside."""
    from parks import sit,drainage
    from civic import motion
    p=landing.base(82,FAWN)
    q=landing.stop
    f=landing.start
    b=landing.end
    p.site(q.address,'park',q.title,.0,f+2.241,.0,-90.,extra='帆港 银湾台 山坡 庭园')
    a=Shape()
    # A low course and a seat-height granite coping hold the cut.
    a.block(81,SLATE,.0,b-.233,.459,q.width,.477,1.732)
    a.block(81,CREAM,.0,b-.233,1.347,q.width+.14,.626,.125)
    for i in (-1.,1.):
        for j,(x,y,wd,dp) in enumerate(((5.807,b-2.04,1.723,3.35),(3.243,b-1.047,3.306,1.22))):
            a.block(81,BLOCK,x*i,y,.103,wd,dp,.887)
            a.block(81,BONE,x*i,y,.556,wd+.097,dp+.109,.145)
            a.block(84,SCORIA,x*i,y,.637,wd-.183,dp-.138,.041)
            for t in (-1,0,1):
                u=i*(x+j*t*1.041)
                v=y+(1-j)*t*1.01
                nursery.pins(p,u,v,'Heath' if t!=0 or j else ('Holm' if i>0 else 'Copper'),
                             .586 if t!=0 or j else .75,.536,.663)
                for k in range(8):
                    angle=pi*.25*k
                    nursery.pins(p,u+.403*cos(angle),v+.422*sin(angle),(16,19,22)[k%3],.827,.619,.78)
        sit(p,i*3.228,b-2.208,.0,1)
        a.block(-110,LAMP,i*3.239,b-1.679,.406,2.727,.071,.116)
        a.block(91,INK,i*5.911,b-3.853,.616,.284,.282,1.521)
        a.block(-110,LAMP,i*5.911,b-3.853,1.443,.322,.297,.147)
        a.block(91,INK,i*5.911,b-3.853,1.575,.377,.348,.131)
        # Raking aluminium fins at different heights recall the shipyard.
        for j in range(8):
            x=(1.428+j*.44)*i
            t=.697+j*.363
            z=2.907+1.651*cos(t)+.431*sin(j*1.781+i)
            a.pole(91,BLUE,(x,b-.62,1.106),(x+i*.17,b-.892,z+.716),.123,.088,10)
            a.pole(-90,BRASS,(x+i*.17,b-.892,z+.719),(x+i*.176,b-.899,z+.861),.102,.127,10)
    pivot=b-1.569
    a.drum(81,SLATE,.0,pivot,-.16,1.263,.479,24,1.221)
    a.drum(81,BONE,.0,pivot,.299,1.12,.339,24,.976)
    a.drum(90,BRONZE,.0,pivot,.627,.891,.116,24)
    a.drum(91,INK,.0,pivot,.741,.271,4.198,17,.109)
    a.drum(-110,LAMP,.0,pivot,1.107,.383,.246,17)
    a.drum(-91,DARK,.0,pivot,1.356,.409,.147,17,.173)
    a.drum(91,DARK,.0,pivot,4.354,.447,.237,17,.377)
    a.drum(-110,LAMP,.0,pivot,4.598,.347,.234,17)
    def sail():
        m=Shape()
        m.drum(90,BRONZE,.0,.0,-.274,.193,2.534,15,.052)
        for j in range(3):
            arm=Shape()
            for k in range(15):
                def hem(i,r):
                    t=i/15
                    u=1.494*t
                    radius=.096+(r-.096)*sin(t*pi)**.71
                    return radius*cos(u),radius*sin(u),.041+t*2.188
                x,y=hem(k,.253),hem(k,1.411)
                z,w=hem(k+1,1.411),hem(k+1,.253)
                panel=([x,z,w] if k==0 else [x,y,z] if k==14 else [x,y,z,w])
                arm.face(92,TEAL if j==0 else BONE,panel)
                arm.face(-92,BLUE if j==0 else OCHRE,panel[::-1])
                arm.strut(90,COPPER,y,z,.065)
                arm.strut(90,BRASS,x,w,.044)
            m.extend(arm,angle=j*pi*2/3)
        return m
    motion(p,3936,sail,.0,pivot,5.004,v=13.,mode=2,reach=247.)
    for j in range(15):
        t=j*2*pi/15
        a.drum(-91,TEAL,.791*cos(t),pivot+.791*sin(t),.747,.069,.039,10)
    p.put(a)
    drainage(p,.0,f+.437,w=3.215)
    p.checkpath('silverturn',[(-4.368,f+2.021,.0),(.0,f+2.021,.0),(4.368,f+2.021,.0)])
    p.shot('silverkinetic',-4.557,f+.041,.0,36.,22.,hour=10.49)


def dinghy():
    """A two-tone lapstrake hull on two padded cradles, with loose rigging."""
    a=Shape()
    def hull(t,r):
        # Flat transom and pronounced sheer at the stem.
        beam=1.003*(.77+.998*t-1.771*t*t)
        return (6.173*t-3.069,beam*r,.359+abs(r)**1.473*.816+.318*t**5)
    for i in range(21):
        t=i/21
        u=(i+1)/21
        for side in (-1,1):
            for j in range(7):
                r=j/7*side
                s=(j+1)/7*side
                turn=side
                points=[hull(t,r),hull(u,r),hull(u,s),hull(t,s)]
                a.face(87,ASH if j<6 else NUT,points[::turn])
                a.face(-92,RED if j==4 else BLUE if j<4 else BONE,points[::-turn])
            a.strut(87,NUT,hull(t,side),hull(u,side),.088,.112)
            if i in (3,8,12):
                h=abs(hull(t,side)[1])
                a.block(87,CEDAR,hull(t,0)[0],side*h*.407,.968,.43,h*.814,.097)
        a.strut(87,INK,hull(t,0.),hull(u,0.),.147,.106)
    for i in range(12):
        a.face(87,ASH,[hull(.0,i/6-1.),hull(.0,(i+1)/6-1.),(-3.069,.0,1.156)])
        a.face(-92,BLUE,[(-3.069,.0,1.156),hull(.0,(i+1)/6-1.),hull(.0,i/6-1.)])
    for t in (.246,.718):
        x=hull(t,0)[0]
        a.block(87,NUT,x,.0,.119,.384,2.582,.232)
        for j in (-1.,1.):
            a.strut(87,CEDAR,(x,.0,.187),(x,j*.967,.773),.234,.173)
            a.block(94,DARK,x,.0,.257,.387,.31,.126)
    a.drum(91,CREAM,.547,.0,.562,.063,7.683,14,.045)
    a.pole(91,DARK,(-2.679,.0,1.868),(.584,.0,1.868),.056,n=11)
    a.pole(-96,FAWN,(-3.059,.0,1.134),(.548,.0,8.229),.014,n=7)
    a.pole(-96,FAWN,(3.059,.0,1.527),(.548,.0,8.229),.014,n=7)
    for j in (-1.,1.):
        a.pole(-96,FAWN,hull(.538,j),(.54,.0,6.564),.009,n=6)
    # Battens shape the leech in three dimensions. Both sail faces are
    # visible from the head of the bridge, even from the opposite bank.
    for side,leng,lo,top in ((-1.,3.234,1.938,8.113),(1.,2.147,1.677,7.365)):
        def point(i,j):
            t=i/9
            s=j/4
            belly=sin(s*pi)*sin(t*pi*.78+.355)
            return .548+side*(.112+leng*s*(1.-t)**.943),.267*belly,lo+(top-lo)*t
        for i in range(9):
            for j in range(4):
                sheet=[point(i,j),point(i,j+1),point(i+1,j+1)]
                if i<8:sheet.append(point(i+1,j))
                c=RED if i in (3,4,7) else OCHRE if i==2 else BONE if side<0 else WAVE
                a.face(-96,c,sheet)
                a.face(-96,c,sheet[::-1])
            if i in (0,4,7):
                for j in range(4):a.strut(-96,ASH,point(i,j),point(i,j+1),.024)
    return a

def sail_loft(landing,sign):
    """Porch under a loose canvas awning. A sailmaker shares the landing."""
    from benchstock import object_model
    p=landing.base(87,FAWN)
    q=landing.stop
    x=-5.528
    y=landing.start+5.143
    t=p.shift(x,y)
    d=p.shift(4.935,landing.start+5.324,theta=.283)
    d.put(dinghy(),k=10)
    a=Shape()
    for i in (-1,1):
        for j in (-1,1):
            a.drum(87,CEDAR,i*3.231,j*2.647,-.163,.134,4.717,11,.079)
            a.drum(91,INK,i*3.231,j*2.647,.0,.178,.467,12)
            a.drum(-90,BRASS,i*3.231,j*2.647,4.442,.123,.163,11)
            a.pole(-96,ASH,(i*3.231,j*2.647,4.562),(i*3.622,j*3.201,1.105),.024,n=7)
            a.drum(91,INK,i*3.622,j*3.201,.0,.098,1.219,9)
        a.strut(87,NUT,(-3.26,i*2.647,3.133),(3.263,i*2.647,3.133),.188)
        a.strut(87,NUT,(i*3.226,-2.652,3.133),(i*3.226,2.652,3.133),.161)
        a.strut(87,ASH,(i*3.206,-2.647,2.151),(i*2.179,-2.647,3.101),.121)
    def sheet(i,j):
        u=i/12*2-1
        v=j/10*2-1
        return 3.271*u,2.664*v,3.209+.68*(u*u+.95*v*v)
    for i in range(12):
        for j in range(10):
            tint=BLUE if i in (0,3,8,11) else BONE
            patch=[sheet(i,j),sheet(i+1,j),sheet(i+1,j+1),sheet(i,j+1)]
            a.face(-96,tint,patch)
            a.face(-96,tint,patch[::-1])
    a.block(87,DARK,.0,.0,3.146,6.492,.187,.153)
    for i in range(14):
        a.block(87,BLUE,(i-6.5)*.461,2.673,.957,.401,.11,1.996)
    for i in (-1.,1.):
        a.drum(-91,INK,i*2.372,.0,2.816,.029,.284,7)
        a.globe(-110,LAMP,(i*2.372,.0,2.792),.137,n=14)
    t.put(a)
    t.sign(sign,q.title,'帆装 · 船具',.0,-2.825,3.012,4.022,.661,.0,bg='264369',fg='feecc5',motif=6)
    vending(t,q,'shop','榕港 白帆 小艇 船具 帆具','boat','oars',sign,(7,18))
    t.put(object_model('oars',1),-2.581,-.034,.0,pi*.5,k=10)
    t.put(object_model('rods',0),2.514,-.043,.0,-pi*.5,k=10)
    lifesaver(p,landing.w-.249,landing.end-1.559,-pi*.5,2)
    p.checkpath('loft',[(.0,landing.start+1.155,.0),(x,landing.start+1.155,.0),(x,y-1.24,.0)])
    p.checkpath('dinghy',[(.0,landing.start+1.208,.0),(.0,landing.end-1.04,.0),(8.266,landing.end-1.04,.0)])
    p.shot('sailbow',8.889,landing.start+1.491,.0,131.,9.76,hour=14.416)
    p.shot('sailstern',.0,landing.start+2.219,.0,33.,13.11,hour=15.432)
    p.shot('sailcloth',-7.235,landing.start+.541,.0,70.,5.24,hour=12.321)


# Addresses above the sealed 733 roadside blocks have independent identity.
# Pile entries have centres on the midpoints of actual six-metre panels.
PLAN=(
    Stop('36_37',235,-1,18401,'帆港慢行驿站',36,18.864,6.466,.436,2.376,False),
    Stop('48_49',801,1,18402,'鸥沙观潮塔',48,15.847,15.171,.073,2.693,True),
    Stop('42_48',1527,-1,18403,'沙脊晒鱼行',48,16.202,10.927,.088,2.741,True),
    Stop('43_45',507,-1,18404,'双帆船具铺',45,19.417,9.749,.064,2.663,True),
    Stop('silver',81,1,18405,'银湾风帆园',36,13.852,5.816,.224,2.051,False),
    Stop('56_57',411,-1,18406,'雁翎候鸟台',56,18.424,11.619,.105,2.738,True),
    Stop('56_57',1377,1,18407,'筛贝绞盘行',57,18.742,11.217,.088,2.741,True),
    Stop('61_62',231,-1,18408,'海铃引航所',61,18.653,11.461,.112,2.736,True)
)

def install(data,ground,output,proof,previous):
    from gardens import Nursery
    from roadbook import read_rows
    info=Survey(data,ground/'fields.npz')
    occupied={int(row[0]) for row in read_rows(previous)}
    from placards import SLOTS
    available=[slot for slot in reversed(SLOTS) if slot not in occupied]
    from straitposts import bird_hide,hoist,pilots
    designers=(port_cafe,lookout,fish_hall,sail_loft,garden,bird_hide,hoist,pilots)
    assert len(available)>=len(PLAN)-1
    signs=iter(available)
    book=Plans(output,proof,'ZZWaysides')
    plants=Nursery(183988)
    with (proof/'headlands.tsv').open('w') as f:
        for row,build in zip(PLAN,designers,strict=True):
            deck=Landing(info,book,row)
            deck.report(f)
            if build is garden:garden(deck,None,plants)
            else:build(deck,next(signs))
        from coasthouses import PITCHES,DESIGN
        for row,build in zip(PITCHES,DESIGN,strict=True):
            deck=Landing(info,book,row)
            deck.report(f)
            build(deck)
    openings(output/'Roads.rdg',info,PLAN+PITCHES,proof)
    with (output/'Plants_ZZWaysides.tsv').open('w') as f:
        for item in plants.planted:print(*item,file=f,sep='\t')
    book.end()

if __name__=='__main__':install(*map(Path,sys.argv[1:]))
