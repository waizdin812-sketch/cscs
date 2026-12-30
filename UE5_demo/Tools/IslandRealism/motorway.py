"""S1 coastal expressway. Arc-length samples support the beams, bridge
bearings, traffic lanes and precise overnight markings with one survey."""
from citywork import *
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
from region import Local,height,sample,rot,smooth,crc,writeint
import struct

ALIGN=np.array([
 [1444.3,209.6,8.465],[1426.5,201.47,9.052],[1391.,202.,11.6],[1360.,231.,14.71],
 [1354.,276.,17.28],[1375.,319.,20.62],[1421.,340.,23.95],
 [1548.,341.,25.894],[1649.,349.,25.14],[1730.,358.5,22.626],
 [1814.,345.,21.785],[1897.,314.,24.725],[1948.,316.,28.098],
 [2031.,372.2,31.803],[2087.,394.21,28.861],[2184.,395.74,22.707],
 [2296.,393.41,19.174],[2372.,382.,20.631],[2438.,367.,24.522],
 [2519.,354.,27.883],[2574.,321.,28.347],[2599.,256.,26.803],
 [2591.,150.,26.13],[2572.,80.,24.806],[2534.,45.,22.319],
 [2495.,34.,19.711],[2446.,40.,15.804],[2382.,69.,10.734],[2363.,114.,8.877]
],float)

# Each ramp starts on the outside of its acceleration/deceleration lane.
# Coordinates are ordered from the high end towards the local road.
def branches():
    return [
        [[1780.2,366.402,21.987],[1808.,363.6,20.754],[1834.,374.,18.552],
         [1843.,399.,16.271],[1834.,425.,13.901],[1812.,434.,11.703],
         [1793.,426.,10.009],[1784.,407.,8.735],[1781.,385.5,8.207]],
        [[1449.32,331.83,24.62],[1474.,330.9,23.892],[1511.,319.,20.773],
         [1554.,305.,17.043],[1595.,300.,13.266],[1629.,303.4,10.483],[1650.,300.,8.891]],
        [[2312.,379.9,19.258],[2286.,381.2,18.371],[2240.,379.609,15.154],
         [2196.,378.37,11.64],[2160.,378.,8.849],[2145.,378.,8.071]],
        [[2351.,398.409,20.002],[2313.,406.903,18.554],[2271.,411.83,15.671],
         [2216.,413.76,12.357],[2172.,413.19,9.672],[2137.,411.7,8.05]]]

def road_samples(controls,step=3.0):
    c=np.array(controls,float)
    t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1))]
    curve=CubicSpline(t,c[:,:2],bc_type='natural')
    rise=PchipInterpolator(t,c[:,2])
    v=np.linspace(0,t[-1],int(t[-1]*4)+1)
    u=curve(v)
    axis=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(u,axis=0),axis=1))]
    samples=np.linspace(0.,axis[-1],round(axis[-1]/step)+1)
    s=np.interp(samples,axis,v)
    path=np.c_[curve(s),rise(s)]
    direction=curve(s,1);direction/=np.linalg.norm(direction,axis=1,keepdims=True)
    return path,direction,samples

def summary(path,d,v):
    r=np.linalg.norm(np.diff(d,axis=0),axis=1)/np.diff(v)
    g=np.diff(path[:,2])/np.diff(v)
    print('road length',round(v[-1],2),'min radius',1./r.max() if r.max()>0 else np.inf,path[np.argmax(r)],'grade',abs(g).max(),path[np.argmax(abs(g))])
    return g


# Stations are in metres along the carriageway. + lateral is the passenger
# side of a vehicle travelling with the increasing chainage.
HALF=9.16
SLIP=3.06
TAPS=[(604.,1,1),(274.,-1,1),(1168.,-1,-1),(1210.,1,-1)]
SALMON=(.596,.154,.051)
STONEWALL=(.424,.398,.345)
BARRIER=(.518,.493,.441)
SEAM=(.047,.046,.037)
GALV=(.291,.328,.327)
PALM=(.036,.182,.134)
SHALE=(.142,.157,.165)
WINTER=(.113,.195,.238)
CREST=(.042,.12,.123)

def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def left(d):return d[...,::-1]*[-1,1]

class Span:
    def __init__(self,p,controls,main=None,k=-1):
        self.p=p
        self.tap={}
        self.k=k
        self.main=main is None
        if self.main:
            path,t,v=road_samples(controls,2.72)
        else:
            station,self.side,self.turn=TAPS[k]
            a=int(np.argmin(abs(main.v-station)))
            main.tap[a]=(self.side,self.turn)
            q=main.path[a].copy()
            q[:2]+=main.normal[a]*self.side*(HALF+SLIP)
            # At the fork both cross-sections have the same location, tangent
            # and elevation. Progressively open the nose of the gore.
            ab=main.direction[a]*self.turn
            pts=np.array(controls,float)
            pts[0]=q
            path,t,v=road_samples(pts,2.15)
            t[0]=ab
            self.inner=-self.side*self.turn
        self.v=v
        self.path=path
        self.direction=t
        self.normal=left(t)
        self.ends=np.minimum(v,v[-1]-v) if self.main else v[-1]-v
        self.w=HALF-(HALF-4.931)*smooth((51.-self.ends)/50.) if self.main else SLIP+.33*smooth((12.-self.ends)/12.)
        self.fit()
        self.reserved=set()
        self.bearings=[]
    def fit(self):
        # Allow the mouth of a ramp to follow a crossfall. Full centreline
        # grade is restored within a car length of leaving the old street.
        pp=self.path
        p=self.p
        ends=[-1,0] if self.main else [-1]
        self.roll=np.zeros(len(pp))
        for i in ends:
            dist=abs(self.v-self.v[i])
            row=pp[i,:2]
            wing=self.normal[i]*self.w[i]
            l,m,r=height(p.h,[row-wing,row,row+wing])
            dz=np.clip((r-l)/(2.*self.w[i]),-.041,.041)
            # At the foot of a slip the uphill verge can be 40 cm above
            # the crown. Match the wheel path and let the banking run
            # into the verge instead of making a step across the lane.
            z=(max(m,l+dz*self.w[i],r-dz*self.w[i]) if self.main else m)+.056
            pp[:,2]+=(z-pp[i,2])*smooth((19.-dist)/19.)
            self.roll+=dz*smooth((9.-dist)/9.)
        g=summary(pp,self.direction,self.v)
        assert np.max(abs(g))<.117,('approach grade',self.k)
        # Trench in the southern slope. Only cut the uphill bank, leaving all
        # original patrol lanes and entrance levels unchanged.
        ns=round(self.v[-1]*1.5)
        along=np.linspace(0.,self.v[-1],ns+1)
        spine=np.stack([np.interp(along,self.v,q) for q in pp.T],axis=1)
        tree=cKDTree(spine[:,:2])
        cells=np.floor((spine[:,:2]+1024)*.5).astype(int)
        r=10 if self.main else 6
        b,a=np.mgrid[-r:r+1,-r:r+1]
        indices=np.unique(((cells[:,0,None]+a.ravel())+2049*(cells[:,1,None]+b.ravel())).ravel())
        yy,xx=divmod(indices,2049)
        pts=np.stack((xx,yy),axis=1)*2.-1024
        dist,i=tree.query(pts)
        edge=dist-np.interp(along[i],self.v,self.w)
        cut=1.-smooth((edge-1.43)/5.6)
        end=np.minimum(along[i],along[-1]-along[i]) if self.main else along[-1]-along[i]
        cut*=smooth((end-2.5)/4.1)
        keep=(sample(p.roof,pts)>0)|(sample(p.road,pts)>89)|(sample(p.cost,pts)==1)
        cut[keep]=0.
        old=p.h[yy,xx]
        lowered=old-cut*np.maximum(0.,old-spine[i,2]+.335)
        if not self.main:
            # A residual ridge in the public road shoulder used to emerge
            # through the last two metres of the inside wheel track. Match
            # the side slope up to the tip and preserve the street beyond.
            across=((pts-pp[-1,:2])@self.normal[-1])
            behind=((pp[-1,:2]-pts)@self.direction[-1])
            reach=smooth((self.w[-1]+1.4-abs(across))/1.74)*smooth((behind+.2)/1.45)
            reach*=smooth((12.-behind)/4.)*(sample(p.roof,pts)==0)
            shoulder=spine[i,2]+across*np.interp(along[i],self.v,self.roll)
            lowered-=reach*np.maximum(0.,lowered-shoulder+.096)
        p.h[yy,xx]=lowered
        footprint=(dist<np.interp(along[i],self.v,self.w)+4.935)
        if self.main:
            for pos,side,turn in TAPS:
                between=(pos-along[i])*turn
                footprint|=(dist<HALF+2.*SLIP+3.9)&(between>-3.)&(between<64.)
        for u in (0,1):
            for j in (0,1):p.clear[2*yy[footprint]+u,2*xx[footprint]+j]=1
        p.stats['road_cut']+=int((old-p.h[yy,xx]>.05).sum())
    def cross(self,k,y,z=0.):
        return self.path[k]+np.r_[self.normal[k]*y,z+self.roll[k]*y]
    def site(self,k):
        return Local(self.p,self.path[k],atan2(*self.direction[k,::-1]))
    def merge(self,i,a):
        for pos,(side,turn) in self.tap.items():
            if a!=side:continue
            d=(self.v[i]-self.v[pos])*turn
            if -64.<d<=.0001:return 2.*SLIP*smooth((d+64.)/58.)
        return 0.
    def prepare(self):
        n=len(self.v)
        self.width={a:np.array([self.w[j]+self.merge(j,a) for j in range(n)]) for a in (-1,1)}
        # At a fork the shared outer kerb ends at the start of the splitter.
        self.seam={(j,side) for j,(side,turn) in self.tap.items() if turn==1}
        self.seam|={(j-1,side) for j,(side,turn) in self.tap.items() if turn<0}
    def geometry(self):
        self.prepare()
        for start in range(0,len(self.v)-1,11):
            stop=min(start+11,len(self.v)-1)
            base=Local(self.p,self.path[(start+stop)//2],0.)
            deck,casting,marking,rail=Mesh(),Mesh(),Mesh(),Mesh()
            for i in range(start,stop):
                def at(k,y,z=0.):return self.cross(k,y,z)-base.origin
                l=self.v[i];r=self.v[i+1]
                def ribbon(g,mat,colour,lo,hi,h=0.,n=(0,0,1)):
                    g.face(mat,colour,[at(i,lo[0],h),at(i,hi[0],h),at(i+1,hi[1],h),at(i+1,lo[1],h)],normal=n)
                def paint(center,thickness,c=MILK,level=.018):
                    ribbon(marking,59,c,np.array(center)-thickness*.5,np.array(center)+thickness*.5,level)
                w=self.w[i:i+2]
                low=-self.width[-1][i:i+2].copy()
                high=self.width[1][i:i+2].copy()
                if (i,1) in self.seam:high=w
                if (i,-1) in self.seam:low=-w
                ribbon(deck,8,ASPHALT,low,high)
                # Adjacent streaming cells have independent local origins.
                # After the two float conversions Chaos can miss a ray on
                # the exact expansion joint. Place a recessed steel joint
                # plate under each one, including the ends of the slips.
                if i==start or i==stop-1:
                    for delta in ([0] if i==start else [])+([1] if i==stop-1 else []):
                        j=i+delta
                        u=at(j,low[delta],-.026)
                        v=at(j,high[delta],-.026)
                        margin=np.r_[self.direction[j]*.136,0.]
                        deck.face(20,SHALE,[u-margin,v-margin,v+margin,u+margin],normal=(0,0,1))
                ribbon(casting,0,STONEWALL,low,high,-.413,(0,0,-1))
                # Flanges with two longitudinal box girders, weep and chamfer.
                for sign,edge in [(-1,low),(1,high)]:
                    def profile(g,sheet,m,c,side=1.):
                        for (s,z),(u,h) in zip(sheet,sheet[1:]):
                            up=-(u[0]-s[0])*sign
                            g.face(m,c,[at(i,s[0],z),at(i+1,s[1],z),at(i+1,u[1],h),at(i,u[0],h)],
                                   normal=(*((h-z)*self.normal[i]*sign*side),up*side))
                    profile(casting,[(edge,-.415),(edge,.001)],0,BARRIER)
                    # Close the backs of the approach retaining walls where
                    # the clearance is too low for columns and pedestrians.
                    ends=self.bearings
                    if i>=ends[-1] or (self.main and i<ends[0]):
                        profile(deck,[(edge-sign*.176,-4.825),(edge-sign*.176,-.38)],0,STONEWALL)
                        if i%2==0:
                            b=at(i,edge[0]-.12*sign,-2.589)
                            rail.box(0,STONE,b,(.157,.171,4.283))
                    web=(.333 if self.main else .025)*w*sign
                    toe=(.81 if self.main else .862)*w*sign
                    profile(casting,[(web,-.403),(web,-1.125),(web+.239*sign,-1.356),
                                     (toe-.309*sign,-1.356),(toe,-1.083),(toe,-.414)],0,STONEWALL)
                    # Open level end for turning from the town road.
                    mouth=min(self.ends[i:i+2])
                    if mouth>4.31:
                        profile(deck,[(edge,.46),(edge,-.05),(edge-.386*sign,-.05),
                                      (edge-.386*sign,.149),(edge-.243*sign,.473),(edge,.46)],0,BARRIER,-1.)
                        u=at(i,edge[0]-.142*sign,.783)
                        b=at(i+1,edge[1]-.142*sign,.783)
                        casting.beam(20,GALV,u,b,.287,.106,(0,0,1))
                        rail.beam(20,ALLOY,u+[0,0,.127],b+[0,0,.127],.044,.131,(0,0,1))
                        rail.box(20,BRUSH,u-[0,0,.169],(.142,.167,.461))
                        if i%3==0:
                            rail.box(59,GOLD if sign>0 else MILK,u+[0,0,.184],(.112,.128,.072))
                    if self.main:
                        if int(l/6)%2 and mouth>34.:paint(w*sign*.455,.14,CREAM)
                        paint(w*sign*.886,.147)
                        if np.any(abs(edge)>w+.26):
                            paint(edge-sign*.825,.145)
                    else:paint(edge-sign*.649,.136)
                if self.main:
                    if self.ends[i]>17. and self.ends[i+1]>17.:
                        a=at(i,0,.334);b=at(i+1,0,.334)
                        deck.beam(0,BARRIER,a,b,.704,.388,(0,0,1))
                        if i%2==0:
                            rail.box(20,SHALE,a+[0,0,.523],(.219,.149,.427))
                            rail.box(59,GOLD,a+[0,0,.693],(.232,.158,.076))
                    for side in (-1,1):paint(np.full(2,side*.481),.12,GOLD)
                if i%11==3:
                    s=(at(i,low[0]+.311,.022),at(i,high[0]-.311,.022))
                    marking.beam(59,SEAM,*s,.011,.132,(0,0,1))
                if (i%22==7 and self.main and self.ends[i]>26. and max(high[0],-low[0])<9.4
                        and all(abs(i-j)>2 for j in self.reserved)):
                    dual_light(self.site(i).sub(0,0,.682))
            base.put(deck,10,True);base.put(casting,11);base.put(marking,11);base.put(rail,1)
        self.p.stats['expressway_m' if self.main else 'ramps_m']+=round(self.v[-1])

def dual_light(s):
    g,b=Mesh(),Mesh()
    tube(g,20,GALV,(0,0,-.086),(0,0,6.614),.112,8,.067)
    tube(g,20,SHALE,(0,0,-.082),(0,0,.566),.157,9,.122)
    for i in (-1,1):
        tube(g,20,GALV,(0,0,5.88),(0,i*1.112,6.74),.055,8)
        tube(g,20,GALV,(0,i*1.112,6.74),(0,i*3.287,7.12),.054,8,.042)
        box(b,20,WINTER,0,i*3.39,7.024,.367,1.048,.163)
        box(b,66,LAMP,0,i*3.39,6.929,.313,.905,.057)
        tube(b,20,GALV,(0,0,6.556),(0,i*1.531,6.801),.027,6)
    s.put(g,11);s.put(b,1)

def viaduct_pier(s,main):
    p=s.scene
    g,b=Mesh(),Mesh()
    z=s.origin[2]
    bed=float(height(p.h,s.origin[None,:2])[0])
    bottom=min(bed-1.447,bed-abs(bed)*.15)-z
    top=-1.982
    marine=bed<1.15
    width=13.711 if main else 4.617
    r=1.379 if main else .85
    assert top>bottom+.1
    tube(g,0,STONEWALL,(0,0,bottom),(0,0,top),r,12,.91*r)
    if marine:
        tube(g,0,STONE,(0,0,-z-2.29),(0,0,-z+1.136),2.729,12,2.411)
        for i in range(5):
            tube(b,59,SEAM if i%2 else GOLD,(0,0,-z+.176+i*.179),(0,0,-z+.369+i*.179),2.569,12)
    else:
        cap(g,0,STONE,0,0,bottom,2*r+.38,2*r+.875,1.803)
    cap(g,0,TILE,0,0,-2.846,r*2.19,width,.939)
    for a in (-1,1):
        y=a*width*.368
        box(g,0,STONE,0,y,-1.686,r*1.438,.977,.482)
        box(b,20,SEAM,0,y,-1.417,r*1.586,1.082,.132)
        g.beam(0,STONEWALL,(0.,0.,max(bottom+1.,-5.163)),(0.,y,-2.537),r*1.68,.885,(1,0,0))
        if main:
            box(b,0,TILE,0,a*6.855,-2.296,2.912,.133,.385)
            tube(b,20,BRUSH,(r,a*.299,bottom+.325),(r,a*.299,-2.564),.087,7)
    s.put(g,solid=True);s.put(b,1)
    footprint(s,0,0,2*r+.565,2*r+.689,0,None,1)
    p.stats['motorway_piers']+=1

def piers(p,spans):
    # Keep the footings outside every original road, plot, bus platform and
    # police lane. Place a longer trussed span wherever a crossing needs it.
    from pathlib import Path
    import sys
    sys.path.append(str(Path(__file__).resolve().parents[1]/'IslandBorough'))
    from plots import Blocks
    road=Blocks(p.data/'Lanwan/PoliceRoads.bin')
    zones=np.uint8((p.cost==1)|(p.road>28)|(p.roof>0)|(p.roofs==1))
    for r,pts in road.routes:
        cv2.polylines(zones,[np.int32(pts[:,:2]+1024)],False,1,9)
    for lot in road.plots:
        corners=[lot.at(x,y,0) for x,y in ((-7,-4),(7,-4),(7,14),(-7,14))]
        cv2.fillConvexPoly(zones,np.int32(np.asarray(corners)[:,:2]+1024),1)
    for a,b,c,d in [(1898,346,2402,365),(2064,306,2146,340),(1990,337,2022,371)]:
        cv2.rectangle(zones,(a+1024,b+1024),(c+1024,d+1024),1,-1)
    for x in (1958,2102,2190,2344):
        cv2.rectangle(zones,(x+1014,1362),(x+1034,1397),1,-1)
    usable=cv2.distanceTransform(1-zones,cv2.DIST_L2,5)
    for span in spans:
        path=span.path
        bed=height(p.h,path[:,:2])
        clear=sample(usable,path[:,:2])
        allow=(clear>(2.73 if span.main else 1.91))&(path[:,2]-bed>3.46)&(span.ends>9.)
        step=31. if span.main else 21.
        x=0.
        while x+step*.68<span.v[-1]:
            cost=abs(span.v-x-step)
            choice=np.flatnonzero(allow&(span.v>x+.597*step)&(span.v[-1]-span.v>10.))
            if not len(choice):break
            j=int(choice[np.argmin(cost[choice])])
            gap=span.v[j]-x
            if gap>step*1.57:print('long span',span.k,round(x,1),round(gap,1),path[j].round(2))
            viaduct_pier(span.site(j),span.main)
            span.bearings.append(j)
            x=span.v[j]
        assert len(span.bearings)>1
        print('supports',span.k,len(span.bearings),'lead and tail',np.round(span.v[span.bearings[0]],1),np.round(span.v[-1]-x,1))

def arch(span,center,length,h,paint):
    # Through-arch ribs with separate cable shoes, cross-bracing and tie beams.
    i0=np.argmin(abs(span.v-center+length*.5))
    i1=np.argmin(abs(span.v-center-length*.5))
    lo,hi=span.v[[i0,i1]]
    for i in range(i0,i1):
        org=Local(span.p,span.path[i],0.)
        g=Mesh()
        def rod(j,a,top=True):
            t=(span.v[j]-lo)/(hi-lo)
            return span.cross(j,(HALF-.19)*a,-.375+(4*h*t*(1.-t) if top else 0.))-org.origin
        for a in (-1,1):
            u,v=rod(i,a),rod(i+1,a)
            b,e=rod(i,a,False),rod(i+1,a,False)
            g.beam(20,paint,u,v,.606,.591,(0,0,1))
            g.beam(20,paint,b,e,1.162,.637,(0,0,1))
            if i>i0 and not (i-i0)%2:
                tube(g,20,GALV,b,u,.054,7)
                tube(g,20,paint,b,b+[0,0,1.69],.12,8)
            if u[2]>8.112 and v[2]>8.112:
                if not(i-i0)%4:g.beam(20,paint,u,rod(i,-a),.427,.374,(0,0,1))
                if i+4<i1 and rod(i+4,-a)[2]>7.774 and not(i-i0)%4:
                    g.beam(20,paint,u,rod(i+4,-a),.157,.138,(0,0,1))
        org.put(g,11)
    span.p.stats['bridge_arches']+=1

def guide(span,station,direction,title,subtitle,turn=False):
    j=int(np.argmin(abs(span.v-station)))
    base=span.site(j).sub(0,0,0,0. if direction==1 else pi)
    g,b=Mesh(),Mesh()
    tube(g,9,GALV,(0,0,.226),(0,0,7.094),.124,10)
    for z in (5.84,6.84):
        tube(g,9,GALV,(0,0,z),(0,8.013,z),.092,8)
    for i in range(10):
        g.beam(20,GALV,(0,i*.793,5.84+i%2),(0,(i+1)*.793,6.84-i%2),.068,.068,(1,0,0))
    sign=base.sub(-.218,4.312,6.306,-pi*.5)
    named(sign,title,6.616,1.683,'#14543f',second=subtitle,style='frame',kind=11)
    named(sign.sub(-2.256,0,1.107),'出口   EXIT' if turn else 'S1   沿海高速',2.147,.464,
          '#e19828' if turn else '#144b3c','#131e21' if turn else '#fff8e3',style='plain',kind=11)
    for y in (1.917,4.362,6.611):
        box(b,9,GALV,-.509,y,5.393,1.071,.065,.077)
        box(b,20,IRON,-.948,y,5.481,.171,.631,.147)
        box(b,12,CREAM,-.838,y,5.522,.047,.554,.132)
    base.put(g,11);base.put(b,1)
    span.reserved.add(j)

def signpost(span,k,start=True):
    x=24.1 if start else span.v[-1]-24.1
    direction=(1 if start else -1) if k<0 else (1 if k%2==0 else -1)
    j=np.argmin(abs(span.v-x))
    s=span.site(j).sub(0,direction*(span.w[j]-.24),.13,0 if direction>0 else pi)
    g=Mesh()
    tube(g,20,GALV,(0,0,-.111),(0,0,2.759),.046,7)
    for color,r,h in ((RED,.436,.0),(LINEN,.367,-.033)):
        tube(g,59,color,(h,0,2.56),(h+.041,0,2.56),r,14)
    named(s.sub(-.089,0,2.562,-pi/2),'30' if k>=0 else '50',.521,.329,'#ebe6da','#20201f',style='plain')
    s.put(g,1)

class Survey:
    def __init__(self,roads):
        self.axes=[]
        for road in roads:
            path=road.path
            v=road.v
            # Reserve sub-metre precision along both merging approaches.
            self.axes.append(np.c_[path,road.direction,road.w,road.roll,v].astype('<f4'))
    def save(self,p,checksum):
        # Keep the five carriageways of the original S1 together. The
        # optional sixth alignment carries the South Sound traffic. Follow
        # it with the surveyed 2D centreline for the full coastal circuit.
        circuit=hasattr(p,'circuit')
        axes=self.axes+([p.bay] if circuit else [])
        body=bytearray(struct.pack('<iII',16001,checksum,len(axes)))
        for axis in axes:
            body.extend(writeint(len(axis)))
            body.extend(axis.tobytes())
        if circuit:
            loop=np.asarray(p.circuit,'<f4')
            assert loop.shape[1]==2 and 20<=len(loop)<=24000
            assert np.array_equal(loop[0],loop[-1]) and np.linalg.norm(np.diff(loop,axis=0),axis=1).max()<32.
            body.extend(writeint(len(loop)))
            body.extend(loop.tobytes())
        (p.out/'Express.rdg').write_bytes(struct.pack('<I',crc(body))+body)
        with (p.out.parent/'S1.tsv').open('w') as f:
            print('road','x','y','z','vx','vy','half','tilt','metres',sep='\t',file=f)
            for i,axis in enumerate(self.axes):
                for v in axis:print(i,*v.round(5),sep='\t',file=f)

def expressway(p):
    main=Span(p,ALIGN)
    ramps=[Span(p,a,main,k) for k,a in enumerate(branches())]
    spans=[main,*ramps]
    piers(p,spans)
    arch(main,854,77.4,12.198,SALMON)
    arch(main,1579,126.,19.197,WINTER)
    for k,d,t,en,b in [(57,1,'新港街     /     北港','NORTHPORT     •     NORTH PIER',0),
                        (482,1,'榕市步行街    ↗','RONGSHI     /     EXIT 1     120 m',1),
                        (773,-1,'榕市步行街   /   西岸','RONGSHI      •      WEST COAST',0),
                        (972,1,'北铸客运中心    /    新港街','NORTH TERMINAL    •    NORTHPORT',0),
                        (1249,-1,'客运中心    ↗','NORTH TERMINAL   /   EXIT 2     80 m',1),
                        (1527,-1,'新港街   /    北铸中央站','NORTHPORT     •     CENTRAL',0),
                        (1826,1,'高速终点     /     海岸路','END OF S1      •      130 m',1),
                        (1875,-1,'北铸中央站    /    西岸','CENTRAL       •       WEST COAST',0)]:
        guide(main,k,d,t,en,bool(b))
    for i,span in enumerate(spans):
        span.geometry()
        signpost(span,i-1)
        if span.main:signpost(span,i-1,False)
    p.express=Survey(spans)
    p.destination('S1 西岸入口',main.site(0))
    p.destination('S1 东岸入口',main.site(-1))

