"""Rebuild from the installed survey. The four masks have separate erosion,
substrate, shelter, tree line and water profiles. One cell is four metres.
"""
from pathlib import Path
import csv
import math
import sys

import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

from atlas import DATA,TOOLS,store
from districts import *
from routes import arterials,ports,DOCKS,follow
ORIGIN=-5120
EDGE=3073
PITCH=4.
COUNT=EDGE,EDGE
ORIGINAL=8_877_876.
TARGET={'N':.90,'W':1.,'E':.85,'S':.805}
SCALES={'N':1.029,'W':1.028,'E':1.016,'S':.997}
# Each polygon follows a separate drainage basin. Coastal noise is specified
# in metres, not pixels of a display chart.
BEACH={
'N':[(-530,-1400),(-860,-1670),(-1090,-2200),(-935,-2520),(-1240,-2800),
    (-732,-3540),(-412,-3720),(-337,-4190),(131,-4690),(510,-4810),(960,-4240),
    (1640,-4390),(1850,-3930),(2220,-3820),(2060,-3380),(2713,-2780),
    (2360,-2200),(1990,-1900),(1478,-2080),(1350,-1650),(1080,-1380),(994,-1140),
    (426,-1070),(342,-880),(-130,-889),(-382,-1160)],
'W':[(-1050,-360),(-1470,-572),(-1880,-1135),(-2380,-1230),(-2616,-990),(-3050,-1360),
    (-3880,-1170),(-4256,-740),(-4070,-288),(-4640,170),(-4810,682),(-4116,1136),
    (-4180,1780),(-3740,2194),(-3612,2572),(-3052,2480),(-2870,2212),(-2404,2384),
    (-1960,2048),(-1732,2190),(-1328,1856),(-1484,1584),(-840,1290),(-791,484)],
'E':[(3510,792),(3740,527),(3792,8),(4222,-234),(4334,-628),(4884,-761),
    (5223,-563),(5350,-771),(5860,-645),(5832,-324),(6420,-337),(6593,345),
    (6370,718),(6736,923),(6600,1640),(6211,1602),(6070,2228),(5810,2494),
    (5610,2982),(5120,2870),(4810,2477),(4422,2560),(3886,2240),(3790,1634),
    (4050,1470),(3610,1190)],
'S':[(32,3652),(588,3643),(735,3916),(1192,3646),(1512,3414),(1850,3672),
    (1841,4005),(2220,4034),(2638,4512),(2550,4810),(2708,5070),(2411,5432),
    (2474,5920),(2216,6161),(2197,6508),(1771,6658),(1244,6240),(877,6498),
    (309,6054),(396,5815),(-186,5650),(-672,4804),(-234,4510),(-288,4110)]}
# Channels, banks and water elevations. Curves have no jumps in tangents at
# survey knots. The lake is carved separately with a closed contour.
STREAMS=[
('N',15,[(670,-4392,277),(728,-3930,224),(590,-3620,179),(632,-3332,142),(759,-3000,106)]),
('N',17,[(752,-2852,106),(664,-2660,91),(632,-2436,77),(619,-2216,59),
         (594,-1972,39),(536,-1884,31),(701,-1610,13),(651,-1330,2.7),(672,-1020,.16)]),
('W',14,[(-2208,-648,47),(-2344,-419,36),(-2772,-132,29),(-2634,136,24),(-2376,311,17),(-2240,228,15),
         (-2034,410,10),(-1936,652,7),(-2032,844,5),(-2352,1108,3.1),(-2252,1492,1.9),(-2321,1844,.55),(-2172,2244,.15)]),
('W',9,[(-2252,1492,1.9),(-2596,1568,1.5),(-2752,1812,.72),(-2672,2476,.17)]),
('E',20,[(6152,924,9),(5692,1130,7),(5264,1136,4),(4672,1156,2),(4384,1072,1.1),
         (4272,964,.9),(4304,588,.7),(4440,278,.38),(4556,-188,.32),(4764,-840,.12)]),
('S',11,[(1720,5200,32),(1952,5328,14),(2176,5400,5),(2312,5544,1.8),(2620,5496,.14)]),
('S',9,[(1272,4572,9),(932,4564,7),(680,4616,3),(532,4684,1.2),(442,4704,.12)])]
PONDS=[
('N',762,-2952,233,182,106.,6.),('N',708,-3998,84,75,232.,3.),
('N',-899,-2452,57,30,56.,2.),('W',-1308,245,62,38,13.,1.7),
('W',-2984,933,94,58,7.8,2.5),('W',-2652,1220,78,56,4.8,1.8),
('W',-2172,1304,52,43,3.,1.4),('W',-2316,1424,81,95,2.8,1.6),
('E',5584,1472,62,37,6.7,1.56),('S',1924,5312,56,66,14.2,3.7)]
from routes import HAMLETS
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)
def lerp(a,b,f):return a+(b-a)*f
def pixel(p):return np.rint((np.asarray(p)-ORIGIN)/PITCH).astype('i')
def path_cv(points):return pixel(np.asarray(points)[:,:2])
def box_distance(x,y,sx,sy):return np.hypot(np.maximum(0,np.abs(x)-sx),np.maximum(0,np.abs(y)-sy))
def sample_world(h,x,y):
    u,v=(np.asarray(x)-ORIGIN)/PITCH,(np.asarray(y)-ORIGIN)/PITCH
    i=np.minimum(np.floor(u).astype('i'),EDGE-2);j=np.minimum(np.floor(v).astype('i'),EDGE-2)
    a=u-i;b=v-j
    return np.where(a+b<=1,h[j,i]+a*(h[j,i+1]-h[j,i])+b*(h[j+1,i]-h[j,i]),
                  h[j+1,i+1]+(1-a)*(h[j+1,i]-h[j+1,i+1])+(1-b)*(h[j,i+1]-h[j+1,i+1]))

def read_core():
    sys.path.insert(0,str(TOOLS/'IslandRealism'))
    from audit_landmarks import decode
    h,nav=decode(DATA,DATA/'Weathered')
    default=np.fromfile(DATA/'Lanwan/Route.bin','u1').reshape(nav.shape)
    return {'h':h,'grid':np.where(nav==255,default,nav)}

class Basin:
    def __init__(self,side):
        self.key=side
        self.seed=np.random.default_rng(18310+'NWES'.index(side))
        pts=path_cv(BEACH[side])
        l,t=np.maximum(0,pts.min(axis=0)-170)
        r,b=np.minimum(EDGE,pts.max(axis=0)+170)
        self.offset=np.array([l,t],dtype='i')
        self.roi=np.s_[t:b,l:r]
        j,i=np.mgrid[t:b,l:r].astype('f')
        self.x=x=ORIGIN+i*PITCH
        self.y=y=ORIGIN+j*PITCH
        self.shape=x.shape
        field=np.zeros(self.shape,'u1')
        cv2.fillPoly(field,[pts-self.offset],1)
        coast=(cv2.distanceTransform(field,cv2.DIST_L2,5)-cv2.distanceTransform(1-field,cv2.DIST_L2,5))*PITCH
        coast+=self.noise(256)*40+self.noise(108)*18+self.noise(44)*7+self.noise(18)*2.
        self.anchor=np.full(self.shape,-4000.,'f')
        if side=='N':
            # Neck width grows from the existing stone headland to 1.4 km.
            c=np.clip((-y-646.)/620.,0.,1.)
            width=202+c*535+21*self.noise(195)
            neck=np.minimum(-y-615.,np.minimum(width-np.abs(x-81-58*c),y+1520.))
            self.anchor=np.maximum(self.anchor,neck)
            self.limit=np.minimum(-y-603,(-y-601.)*1.31+235.-np.abs(x-70))
            self.limit=np.minimum(self.limit,np.maximum(-y-1067.,np.minimum(x+412,660-x)))
        elif side=='W':
            coast_x=-704.-93*np.cos(y*.0043)+102*np.sin(y*.00193)+self.noise(175)*18
            neck=np.minimum(coast_x-x,np.minimum(816+44*self.noise(185)-np.abs(y-684),x+1730.))
            self.anchor=np.maximum(self.anchor,neck)
            self.limit=np.minimum(coast_x-x+16.,np.minimum(y+467,-y+1808)+np.maximum(0,-x-1024)*1.8)
        elif side=='E':
            self.limit=x-3392.
        else:self.limit=y-3364.
        for w in mainland(side):
            rad=211 if side=='E' else 176
            self.anchor=np.maximum(self.anchor,rad+23.-box_distance(x-w.x,y-w.y,48,48))
        for _,(i,u,v,z) in HAMLETS.items():
            if DIST[i].coast==side:
                site=DIST[i]
                ridge=np.ones(self.shape,'u1')
                cv2.line(ridge,pixel((u,v))-self.offset,pixel((site.x,site.y))-self.offset,0,1)
                self.anchor=np.maximum(self.anchor,167.-PITCH*cv2.distanceTransform(ridge,cv2.DIST_L2,5))
        for road in arterials()+ports():
            if road.side!=side or road.kind in ('bridge','pier','s8','land','chain','trail','span','tube'):continue
            sheet=np.ones(self.shape,'u1')
            cv2.polylines(sheet,[path_cv(road.sample())-self.offset],False,0,1)
            self.anchor=np.maximum(self.anchor,86.-PITCH*cv2.distanceTransform(sheet,cv2.DIST_L2,3))
        # Solve the area of the outer coast independent of hill steepness.
        lo,hi=-512.,512.
        for _ in range(15):
            amount=(lo+hi)*.5
            field=np.minimum(self.limit,np.maximum(coast+amount,self.anchor))
            if np.count_nonzero(field>0)*16<ORIGINAL*TARGET[side]*SCALES[side]:lo=amount
            else:hi=amount
        self.field=gaussian_filter(field,4.)+self.noise(93)*7.+self.noise(26)*2.7
        self.h=self.relief()
        self.wet=np.zeros(self.shape,'f')
        self.mat=np.zeros(self.shape,'u1')
        self.carve()
        self.level()
        self.zones()
        if side=='N':
            self.h=np.minimum(self.h,np.maximum(7.,10+(-y-620)*.093)+np.maximum(-y-1360,0)*.47)
        print(side,'contour change',round(amount,2),'m level',np.round([self.h.min(),self.h.max()],2))
    def noise(self,gap):
        h,w=self.shape
        a=self.seed.standard_normal((max(2,int(h*4/gap)),max(2,int(w*4/gap))),dtype='f')
        return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
    def relief(self):
        x,y,f=self.x,self.y,self.field
        wide=self.noise(325);base=self.noise(118);scree=self.noise(67)
        angular=1.-np.abs(self.noise(224)+.4*scree)
        fine=.36*self.noise(18)+.16*self.noise(9)
        def peak(u,v,a,b):
            return np.exp(-(((x-u)/a)**2+((y-v)/b)**2))
        if self.key=='N':
            raw=7.+np.maximum(0.,-y-546)*.049+wide*24+angular*36+base*10+scree*3.6
            raw+=186*peak(-517,-3167,585,585)+216*peak(1456,-4064,740,500)
            raw+=134*peak(192,-4380,515,386)+172*peak(1646,-2412,312,415)
            raw-=44*peak(606,-2470,428,556)
            raw+=fine*1.6
            h=lerp(1.2+f*.073,np.maximum(7.,raw),smooth(f/311.))
        elif self.key=='W':
            raw=28.6-.0158*y+8.*wide+3.6*base+1.5*scree
            raw+=54*peak(-3368,-604,542,625)+39*peak(-1864,-569,335,487)
            raw=lerp(raw,3.3+base*.62+wide*.94,smooth((y-1130)/720))
            raw=lerp(raw,30+wide*5+base*2,smooth((x+1600)/750.))
            h=lerp(.87+f*.046,np.maximum(2.2,raw+fine*.57),smooth(f/277.))
        elif self.key=='E':
            raw=9+5.*wide+1.8*base+.6*scree
            raw+=68*peak(5404,302,520,605)+33*peak(6108,1230,360,392)
            raw+=21*peak(4544,-276,401,257)+18*peak(5904,2220,274,490)
            h=lerp(1.4+f*.096,np.maximum(4.8,raw+fine*.23),smooth(f/131))
        else:
            raw=15.+12.*wide+5.5*base+1.8*scree
            raw+=134*peak(1788,5560,426,555)+102*peak(1154,4376,419,293)
            raw+=102*peak(2070,6136,385,347)+65*peak(193,5376,443,256)
            gentle=smooth((5400-y)/925)*smooth((2390-x)/612)
            h=lerp(.74+f*.047,np.maximum(3.,raw+fine*.56),smooth(f/(98+gentle*178)))
        sea=np.maximum(-30.,f*(.13 if self.key!='S' else .07)+.71+fine*.23)
        return np.where(f<0,sea,h).astype('f')

    def carve(self):
        for side,width,knots in STREAMS:
            if side!=self.key:continue
            path=follow(knots,1.5)
            mask=np.zeros(self.shape,'f')
            for p,q in zip(path_cv(path)-self.offset,path):
                u,v=p
                if 0<=u<self.shape[1] and 0<=v<self.shape[0]:mask[v,u]=float(q[2])
            dist,ind=distance_transform_edt(mask==0,return_indices=True)
            level=mask[tuple(ind)]
            radius=width*(1+.12*self.noise(48))
            dx=dist*4-radius
            depth=2.8 if side=='N' else 1.6
            bank=level+np.clip(dx*.23,-depth,2.7)+self.noise(26)*.13
            weight=smooth((self.field+14.)/76.)*(1-smooth((dx-8.)/(94. if side=='N' else 51.)))
            self.h=lerp(self.h,bank,weight.astype('f'))
            self.wet=np.where((dx<1)&(self.field>-18.),level,self.wet)
        for key,u,v,a,b,z,depth in PONDS:
            if self.key!=key:continue
            d=(np.hypot((self.x-u)/a,(self.y-v)/b)-1)*min(a,b)
            d+=np.minimum(a,b)*.046*self.noise(36)
            bank=z+np.clip(d*.17,-depth,2.)
            self.h=lerp(self.h,bank,(1.-smooth((d-8)/61.))*smooth(self.field/90.))
            self.wet=np.where((d<2)&(self.field>70),z,self.wet)
    def level(self):
        def terrace(u,v,sx,sy,z,fade):
            b=box_distance(self.x-u,self.y-v,sx,sy)
            alpha=smooth(b/fade*(1+.17*self.noise(87)))
            self.h=lerp(z,self.h,alpha)
            self.wet[(alpha<.55)|(self.wet<self.h-.44)]=0
        for w in mainland(self.key):
            a=145 if self.key=='E' else 122
            terrace(w.x,w.y,a,a-8,w.z,104 if self.key!='N' else 165)
        for _,(i,u,v,z) in HAMLETS.items():
            if DIST[i].coast==self.key:terrace(u,v,64,56,z,75)
        for name in ('coconut','lights','repair','reef'):
            u,v,z,theta=DOCKS[name]
            if (self.key,name) not in [('S','coconut'),('S','reef'),('E','lights'),('E','repair')]:continue
            q=math.radians(theta)
            dx=self.x-u;dy=self.y-v
            run=dx*math.cos(q)+dy*math.sin(q);off=dy*math.cos(q)-dx*math.sin(q)
            # Dredge only beyond the jetty. A real sea channel must be
            # present along the entire approach.
            taper=smooth((run+45.)/99.)*smooth((176.-np.abs(off))/142.)
            self.h=lerp(self.h,np.maximum(-16.,3.5-run*.16),taper)
            extend=np.maximum(np.abs(off)-23,np.abs(run+29)-55)
            self.h=lerp(z-.28,self.h,smooth(extend/24.))
            self.wet[extend<46.]=0
    def zones(self):
        # Follow passes and banks between towns. Watershed slopes penalise
        # a ward's reach across the mountain behind it.
        cost=np.full(self.shape,1e10,'f')
        boundary=self.noise(170)
        self.ward=np.zeros(self.shape,'u1')
        for w in mainland(self.key):
            metric=np.hypot(self.x-w.x+boundary*18.,self.y-w.y+self.h*.16)+np.abs(self.h-w.z)*1.08
            choose=metric<cost
            self.ward[choose]=w.key;cost[choose]=metric[choose]
        self.h=self.h.astype('f')

class Terrain:
    def __init__(self,core):
        self.core=np.full(COUNT,-30.,'f')
        self.core[1024:2049,1024:2049]=core['h'][::2,::2]
        self.central=np.zeros(COUNT,'u1')
        self.central[1024:2048,1024:2048]=core['grid'][::4,::4]
        self.h=np.full(COUNT,-30.,'f')
        self.region=np.zeros(COUNT,'u1')
        self.ward=np.zeros(COUNT,'u1')
        self.wet=np.zeros(COUNT,'f')
        self.cost=np.zeros(COUNT,'u1')
        self.road=np.zeros(COUNT,'u1')
        self.roads=arterials()+ports()
        for k,side in enumerate('NWES',1):
            a=Basin(side)
            roi=a.roi
            use=a.h>self.h[roi]
            self.h[roi][use]=a.h[use]
            self.ward[roi][use]=a.ward[use]
            self.region[roi][use]=k
            self.wet[roi][use]=a.wet[use]
        inside=self.core>.42
        overlap=cv2.distanceTransform(inside.astype('u1'),cv2.DIST_L2,5)*4.
        self.h=np.where(inside,np.minimum(self.h,lerp(self.h,self.core-1.,smooth(overlap/84.))),self.h)
        self.h[inside&(overlap>85.)]=-30.
        self.wet[inside]=0.
        from tidelands import raise_necks
        raise_necks(self)
        from outerarc import shoulders
        shoulders(self,HAMLETS)
        from northarc import sculpt
        sculpt(self)
        self.grading()
        self.classify()
    def grading(self):
        # Roads are later surfaced with a separate millimetre-scale deck.
        # Reconstruct graded cut, shoulder and fill in the height grid first.
        target=np.zeros(COUNT,'f')
        half=np.zeros(COUNT,'f')
        typ=np.zeros(COUNT,'u1')
        for route in self.roads:
            path=route.sample(1.2)
            pix=path_cv(path)
            mask=np.ones(len(path),bool)
            if route.kind=='tube':
                cv2.polylines(self.road,[pix],False,1,2)
                continue
            if route.kind=='bridge':
                mask=(path[:,0]<=2568)|(path[:,0]>=3472)
            u,v=pix[mask].T
            target[v,u]=path[mask,2]
            half[v,u]=route.width*.5
            typ[v,u]='NWES'.index(route.side)+1
            cv2.polylines(self.road,[pix],False,1,2 if route.width<11 else 3)
        dist,idx=distance_transform_edt(target==0,return_indices=True)
        active=dist<49.
        j,i=np.where(active);k,l=idx[:,active]
        delta=(dist[active]*PITCH).astype('f')
        deck=target[k,l]
        margin=delta-half[k,l]
        here=self.h[j,i]
        old=self.core[j,i]
        # Grading in original terrain is confined to the approaches.
        fill=np.abs(deck-here)
        f=10.+np.minimum(137.,fill*1.32)
        f=np.where(old>0,16.,f)
        back=(j*4+ORIGIN>2820)&(j*4+ORIGIN<3300)
        f[back]=12.
        alpha=smooth((margin-6.)/f)
        flank=deck-.42-np.clip(margin-.8,0,28)*.06
        road=lerp(flank,here,alpha)
        keep=(self.wet[j,i]>.1)&(self.wet[j,i]<deck-1.)&(self.wet[j,i]>here)
        self.h[j,i]=np.where(keep,here,road)
        # Smooth the staircase of the nearest sample along each grade.
        graded=gaussian_filter(target,.85)
        factor=gaussian_filter((target>0).astype('f'),.85)
        spine=graded/np.maximum(factor,1.e-9)
        sel=target>0
        self.h[sel]=np.minimum(self.h[sel],spine[sel]-.30)
        self.wet[j,i]=np.where((self.wet[j,i]>road+.09)|keep,self.wet[j,i],0.)
        paint=(self.region[j,i]==0)&(road>-28.)
        self.region[j[paint],i[paint]]=typ[k[paint],l[paint]]
        for n,ward in enumerate([15,26,31,41],1):
            self.ward[(self.ward==0)&(self.region==n)]=ward
        self.south_headland()
        from outerarc import reopen
        reopen(self)
        from northarc import spans
        spans(self)
        from tidelands import tidal_channels
        tidal_channels(self)
        # The pier tapers below the surf. A branch's onshore cut-and-fill
        # must never grow a second beach underneath a berthed vessel.
        for terminal in ('coconut','reef','repair','lights','grit','falcon'):
            x,y,_,heading=DOCKS[terminal]
            a,b=pixel((x-136,y-136));u,v=pixel((x+136,y+136))
            patch=np.s_[b:v,a:u]
            yy,xx=np.mgrid[b:v,a:u]*PITCH+ORIGIN
            rad=np.radians(heading)
            ahead=(xx-x)*np.cos(rad)+(yy-y)*np.sin(rad)
            transverse=np.abs((xx-x)*np.sin(rad)-(yy-y)*np.cos(rad))
            width=27. if terminal=='coconut' else 17.
            cut=smooth((ahead-4.)/18.)*(1.-smooth((transverse-width)/22.))
            cut*=1.-smooth((ahead-86.)/38.)
            dredged=np.minimum(self.h[patch],np.maximum(-21.,-4.6-.13*ahead))
            self.h[patch]=lerp(self.h[patch],dredged,cut)
        # The two low-speed turnouts have a level central apron. Cut the
        # approach bank under the whole eased deck, including both tracks.
        for cx,cy,sill in [(2208,5244,22.2),(6324,3972,37.32)]:
            a,b=pixel((cx-80,cy-80));u,v=pixel((cx+80,cy+80))
            bank=np.s_[b:v,a:u]
            yy,xx=np.mgrid[b:v,a:u]*PITCH+ORIGIN
            r=np.hypot(xx-cx,yy-cy)
            eased=smooth((r-21.)/37.)
            cap=sill-.58+np.maximum(0.,r-10.)*.08*eased
            self.h[bank]=lerp(np.minimum(self.h[bank],cap),self.h[bank],smooth((r-48.)/21.))
        self.miner_row()
        # Keep the underlying centre mesh untouched. Taper under the
        # existing terrain, eliminating coplanar fragments at the boundary.
        taper=np.clip((self.h-self.core+.38)/1.5,0.,1.)
        self.h=np.where((self.core>-.7)&(taper<=.05),np.minimum(self.h,self.core-.65),self.h)
        self.h=np.rint(self.h*50).astype('<i2').astype('f')/50
        self.top=np.maximum(self.h,self.core)
    def miner_row(self):
        # The outside fill of the adit bends back over the first cottage.
        # Preserve its floor, front steps and original walk, with one extra
        # terrain cell beyond the walls for both triangle interpolation orders.
        _,u,v,sill=HAMLETS['断轨镇']
        i,j=pixel((u,v))
        patch=np.s_[j-16:j-5,i-17:i-4]
        z=self.h[patch]
        y,x=np.mgrid[-16:-5,-17:-4]*PITCH
        distance=box_distance(x+42.,y+42.,10.,6.)
        cut=(1.-smooth(distance/9.))*(self.road[patch]==0)
        self.h[patch]=lerp(z,np.minimum(z,sill),cut)
    def south_headland(self):
        # On the three return bends a nearest-road filter excavates the
        # same hill three times. Interpolate between the surveyed road beds,
        # then join the old slope and two independent headlands at low tide.
        a,b=pixel((628,2816));u,v=pixel((1312,3288))
        patch=np.s_[b:v,a:u]
        yy,xx=np.mgrid[b:v,a:u]*4.+ORIGIN
        path=next(t for t in self.roads if t.name=='s8').sample(3.35)
        old=self.core[patch]
        dist,idx=cKDTree(path[:,:2]).query(np.stack((xx,yy),axis=-1),k=1)
        bed=path[idx,2]-.45
        rng=np.random.default_rng(21911)
        def undulate(scale):
            raw=rng.standard_normal((round(472/scale),round(684/scale)))
            return cv2.resize(raw,xx.shape[::-1],interpolation=cv2.INTER_CUBIC)
        fault=undulate(36)*2.7+undulate(14)*.72
        headland=3110.+24*np.sin((xx-950)*.022)+19*np.sin((xx-787)*.039)+undulate(56)*11.
        outfall=np.minimum.reduce([headland-yy,xx-760.-fault,1193.-xx-fault])
        coast=np.clip(outfall*.32+fault*.55,-30.,59.)
        # A smooth surface between closely spaced bends using the old
        # piedmont as a boundary condition, with a short firm shelf for
        # the shoulder. Separate the quay from the western outcrop.
        coast=np.minimum(coast,(3100.-yy)*.52+np.maximum(xx-885.,0.)*.05+fault*.46)
        coast=np.maximum(coast,np.minimum((3115.-yy)*.34+fault*.33,(42.-abs(xx-867.))*.31))
        prior=np.maximum(gaussian_filter(old,2.45),coast)
        field=np.maximum(prior,bed-1.-1.1*dist)
        take=smooth((dist-6.)/8.)
        for _ in range(68):
            smoothbed=gaussian_filter(field,1.22)
            field=lerp(bed-.018*dist,smoothbed,take)
            field=lerp(field,prior,smooth((dist-34.)/57.))
        field+=fault*.53*smooth((dist-9.)/11.)
        field=np.maximum(field,np.clip(3.42-(yy-3108.)*.31-abs(xx-868.)*.27,-30.,3.42))
        apron=box_distance(xx-868.,yy-3105.,7.,5.)
        field=lerp(3.23,field,smooth(apron/9.))
        field=np.minimum(field,lerp(bed-.1,100.,smooth((dist-6.)/42.)))
        field=np.maximum(field,-30.)
        field=lerp(field,-30.,smooth((dist-96.)/19.))
        field=lerp(field,-30.,smooth((2900.-yy)/23.))
        self.h[patch]=field
        own=(field>old)&(field>-.42)
        self.region[patch][own]=4
        self.ward[patch][own]=41
        self.wet[patch][own]=0.
        # The new quay belongs to the old cape. Do not report the
        # destination district across the channel while standing here.
        self.ward[patch]=0
    def classify(self):
        j,i=np.indices(COUNT,dtype='f')
        x=i*PITCH+ORIGIN;y=j*PITCH+ORIGIN
        z=self.h
        valid=(z>-14)&(z>=self.core-.68)
        ext=valid&(self.core<.42)&(z>.42)&(self.wet<.1)
        gy,gx=np.gradient(self.top/4.)
        self.slope=np.hypot(gx,gy)
        # Coarse costs serve only outside the old fine graph. Keep old
        # bridge decks with their original walk masks, even over deep water.
        self.cost=np.where((self.top>.42)&(self.slope<.67)&(self.wet<.1),4,0).astype('u1')
        keep=(self.core>.42)|(self.central>0)
        self.cost[keep]=self.central[keep]
        self.cost[self.road>0]=1
        types=self.mat=np.zeros(COUNT,'u1')
        for n,m in enumerate((100,102,102,102),1):types[self.region==n]=m
        types[(self.region==1)&(z<145.)]=102
        types[(self.region==1)&(z>276.)&(self.slope<.36)]=103
        types[(self.region==2)&(z<6.)]=105
        types[(self.region==3)&(z<5.)]=103
        types[(self.region==4)&(z<5.)]=101
        types[(self.region==4)&(self.slope>.37)]=98
        types[(self.region==2)&(z<3.)]=104
        types[(self.slope>.55)&(self.region!=4)]=103
        types[self.wet>.1]=104
        types[~valid]=0
        seed=np.random.default_rng(612)
        def noise(n):return cv2.resize(seed.standard_normal((n,n),dtype='f'),(EDGE,EDGE),interpolation=cv2.INTER_CUBIC)
        k=noise(124)*.112+noise(440)*.081+noise(907)*.038
        desert=np.clip(noise(56)*.4+.19,0.,1.)*(self.region==2)
        col=np.zeros((*COUNT,3),dtype='f')
        for m,p in [(0,(.084,.07,.046)),(100,(.176,.161,.131)),(101,(.674,.544,.389)),
                    (102,(.087,.148,.035)),(103,(.159,.147,.144)),(104,(.253,.192,.124)),
                    (105,(.134,.114,.037)),(98,(.087,.075,.069))]:col[types==m]=p
        col[(self.region==1)&(types==102)]=(.093,.133,.058)
        col[(self.region==3)&(types==102)]=(.093,.178,.063)
        col[(self.region==4)&(types==102)]=(.061,.156,.037)
        col[(self.region==2)&(types==102)]=(.142,.153,.036)
        col[:,:,0]+=desert*.121;col[:,:,1]+=desert*.052
        col*=np.clip(1.+k,.56,1.44)[:,:,None]
        self.rgb=np.clip(np.rint(col*255),2,255).astype('u1')
        self.ward[(~valid)|(z<0.)]=0
        self.ext=ext
    def elevation(self,x,y):return sample_world(self.top,x,y)
    def write(self,folder,review):
        folder.mkdir(exist_ok=True,parents=True);review.mkdir(exist_ok=True,parents=True)
        data=np.zeros((*COUNT,8),'u1')
        data[:,:,0:2]=np.rint(self.h*50).astype('<i2').view('u1').reshape(*COUNT,2)
        data[:,:,2]=self.mat;data[:,:,3]=self.cost;data[:,:,4:7]=self.rgb;data[:,:,7]=self.ward
        store(folder/'Terrain.rdg',data.tobytes())
        with (folder/'Districts.tsv').open('w',encoding='utf8',newline='\n') as f:
            for w in WARDS:print(w.key,w.name+'区',w.landmark,*w.point,sep='\t',file=f)
        with (review/'areas.tsv').open('w',encoding='utf-8') as f:
            print('地区','新增陆地㎡','计入中心岛后比例的增量','坡度可行走㎡','缓坡且离水面有高度余量㎡',sep='\t',file=f)
            for idx,n in enumerate('NWES',1):
                valid=self.ext&(self.region==idx)
                area=valid.sum()*16
                print(REGION[n],area,round(area/ORIGINAL,4),np.sum(valid&(self.cost>0))*16,
                     np.sum(valid&(self.slope<.1)&(self.h>2.4))*16,file=f,sep='\t')
                print(n,'Land',area,'ratio',area/ORIGINAL)
        print('total',1+self.ext.sum()*16/ORIGINAL)
        self.draw(folder,review)
    def draw(self,folder,review):
        rgb=np.zeros((*COUNT,4),'u1')
        z=self.h
        real=(self.mat>0)&(z>.16)&(z>self.core+.04)
        gy,gx=np.gradient(z*.25)
        light=np.clip(.92+.54*gx+.42*gy,.53,1.29)
        for base,r in [((149,168,122),real),((115,145,100),real&(z>44)),
                       ((155,142,110),real&(z>118)),((213,214,201),real&(z>245)),
                       ((213,194,149),real&(z<4.))]:
            rgb[r,:3]=np.clip(light[r,None]*base,0,255).astype('u1')
        rgb[real,3]=255
        rgb[(self.wet>0)&(self.mat>0)]=(78,141,160,255)
        for r in self.roads:
            p=path_cv(r.sample(4.))
            cv2.polylines(rgb,[p],False,(96,87,71,255),4,cv2.LINE_AA)
            cv2.polylines(rgb,[p],False,(245,213,148,255),2,cv2.LINE_AA)
        cv2.imwrite(str(folder/'Outer.png'),rgb[:,:,[2,1,0,3]])

def bake(dest,review,cache=None,footprints=None):
    core=np.load(cache) if cache else read_core()
    land=Terrain(core)
    if footprints is not None:
        from bedrock import fracture
        fracture(land,footprints,review)
    land.write(dest,review)
    from relief import draw
    draw(vars(land),core,dest,review)
    np.savez(dest.parent/'fields.npz',h=land.h,top=land.top,cost=land.cost,mat=land.mat,region=land.region,
        ward=land.ward,road=land.road,slope=land.slope,wet=land.wet,rgb=land.rgb)
    for r in land.roads:
        p=r.sample(1.4)
        slope=np.diff(p[:,2])/np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)
        above=land.elevation(p[:,0],p[:,1])-p[:,2]
        i=np.argmax(above)
        print(r.name,'grade',round(abs(slope).max(),3),'above',round(above[i],2),np.round(p[i],1),'max fill',round(-above.min(),2))
    return land
if __name__=='__main__':bake(*map(Path,sys.argv[1:]))

