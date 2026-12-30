"""South Sound crossing for G2. All geometry, feet, navigation and
traffic use one arc length parameter, in metres from the north coast.
"""
from waterworks import *
from region import sample,height,smooth
from scipy.spatial import cKDTree
import motorway
from visitors import WALK

NACRE=(.59,.632,.596)
COAMING=(.09,.206,.245)
CABLE=(.749,.734,.592)
VERMILION=(.606,.139,.052)
OCEAN=(.047,.151,.192)
SEAM=(.061,.063,.062)
SOLID=(.421,.406,.381)
CROWN=(.393,.447,.457)
WIDTH=8.278
VERGE=2.473

# The main river span is straight so that each fan of stays connects on
# a plane outside the balustrade. Curvature starts on the approach spans.
NORTH=np.array([2271.32,1548.16,18.09])
SOUTH=np.array([2388.136,2398.962,16.936])
CONTROLS=[
 NORTH,[2294.,1578.,18.942],[2313.,1621.,20.234],[2324.,1677.,21.636],
 [2329.,1751.,24.678],[2333.,1822.,27.077],[2337.,1902.,29.356],
 [2341.,1982.,30.22],[2345.,2062.,29.881],[2349.,2142.,28.026],
 [2355.,2208.,25.456],[2373.,2264.,23.194],[2388.,2311.,21.287],
 [2396.,2342.,19.736],[2395.,2374.,18.267],SOUTH]

class Crossing:
    def __init__(self,p):
        self.p=p
        self.path,self.t,self.m=motorway.road_samples(CONTROLS,2.695)
        self.n=motorway.left(self.t)
        self.ends=np.minimum(self.m,self.m[-1]-self.m)
        self.lane=WIDTH-(WIDTH-5.746)*smooth(1.-self.ends/71.63)-1.774*smooth(1.-self.ends/9.284)
        self.edge=self.lane+VERGE-.624*smooth(1.-self.ends/14.722)
        self.curb=.122*smooth((self.ends-1.173)/7.461)*smooth((self.m[-1]-self.m-34.)/10.8)
        self.roll=np.zeros(len(self.m))
        self.abut()
    def at(self,k,r=0.,z=0.):
        return self.path[k]+np.r_[self.n[k]*r,z+self.roll[k]*r]
    def site(self,k,r=0.,z=0.,turn=0.):
        return Local(self.p,self.at(k,r,z),atan2(*self.t[k,::-1])+turn)
    def idx(self,m):
        return int(np.argmin(abs(self.m-m)))
    def abut(self):
        p=self.p
        for j in (0,-1):
            x=self.path[j,:2]
            u=np.linspace(-self.edge[j],self.edge[j],19)
            profile=height(p.h,x+u[:,None]*self.n[j])
            wheel=abs(u)<4.05
            angle=np.clip(np.polyfit(u[wheel],profile[wheel],1)[0],-.046,.046)
            level=max((profile-u*angle)[wheel])+.052
            dist=abs(self.m-self.m[j])
            self.path[:,2]+=smooth(1.-dist/41.838)*(level-self.path[j,2])
            self.roll+=smooth(1.-dist/17.66)*angle
            print('G2 join',j,x.round(2),profile.round(3),round(level,3),angle)
        grade=motorway.summary(self.path,self.t,self.m)
        p.stats['sound_grade_ppm']=int(1000000*np.max(np.abs(grade)))
        assert np.max(abs(grade))<.106
        # Grade the north and south mouths only. No filled wall under
        # the viaduct. At both ends the public footpath joins the old verge.
        for j in (0,-1):
            span=156.
            ids=np.flatnonzero(abs(self.m-self.m[j])<=span)
            pts=self.path[ids,:2]
            h,xy,_,_=window(Local(p,(.0,.0,.0),0.),(*[float(q) for a in pts.T for q in (a.min(),a.max())],),29.)
            dist,nearest=cKDTree(pts).query(xy)
            ix=ids[nearest]
            d=xy-pts[nearest]
            r=(d*self.n[ix]).sum(axis=-1)
            run=(d*self.t[j]).sum(axis=-1)*(1 if not j else -1)
            away=abs(self.m[ix]-self.m[j])+np.where(ix==j%len(self.m),run,0.)
            width=self.edge[ix]
            alpha=(1.-smooth((dist-width-2.146)/7.655))*smooth((away+5.81)/6.091)
            alpha*=1.-smooth((away-127.)/21.)
            alpha[sample(p.roof,xy)>0]=0.
            high=self.path[ix,2]+self.roll[ix]*r
            top=high-.106-.244*smooth(away/5.)-.047*np.maximum(-away,.0)
            shoulder=(1.-smooth((away-6.)/18.))*(1.-smooth((abs(r)-width-1.)/4.122))
            if j:
                # The coastal spur forks on the village side. Keep the
                # transition level across the shoulder and the meeting lane.
                join=(r<.0)&(away<57.)
                grade=1.-smooth((away-34.)/23.)
                reach=1.-smooth((abs(r)-6.1)/7.584)
                top=np.where(join,top+(.021+.282*smooth(away/5.))*grade,top)
                force=np.where(join,smooth((away+4.)/6.8)*reach*grade,0.)
                shoulder=np.maximum(shoulder,force)
            h+=alpha*(np.minimum(h,top)+np.maximum(.0,top-h)*shoulder-h)
    def deck(self):
        """Continuous carriageway, with a lower tongue at every independent
        streaming joint and a sloped transition to each raised footway."""
        for start in range(0,len(self.m)-1,12):
            end=min(len(self.m)-1,start+12)
            site=Local(self.p,self.path[(start+end)//2],.0)
            g,b,d,f,beam=Mesh(),Mesh(),Mesh(),Mesh(),Mesh()
            def pt(i,r,z=.0):return self.at(i,r,z)-site.origin
            for i in range(start,end):
                j=i+1
                run=self.m[j]-self.m[i]
                t=self.site(i)
                side=self.n[i]
                limit=min(self.ends[i],self.ends[j])
                width=self.lane[i:j+1]
                edge=self.edge[i:j+1]
                curb=self.curb[i:j+1]
                footprint(t,run*.5,0.,run+.371,2.*self.edge[i]+4.,None,0,1)
                footprint(t,run*.5,0.,run+.413,2.*self.lane[i],1)
                def point(k,r,z=.0):
                    return pt(i+k,r[k] if np.ndim(r) else r,z[k] if np.ndim(z) else z)
                def strip(v,m,c,l,r,z=.0,high=None,normal=(0,0,1)):
                    if high is None:high=z
                    v.face(m,c,[point(0,l,z),point(1,l,z),point(1,r,high),point(0,r,high)],normal=normal)
                def paint(x,w,c):strip(d,59,c,x-w*.5,x+w*.5,.012)
                strip(g,8,ASPHALT,-width,width)
                # In the distance a single underside plus edge and longitudinals
                # give the span a distinct silhouette above the water.
                strip(beam,0,SOLID,-edge,edge,-.553,normal=(0,0,-1))
                strip(beam,0,CROWN,-.643*edge,.643*edge,-2.142,normal=(0,0,-1))
                if i==start or j==end:
                    for k in ([i] if i==start else [])+([j] if j==end else []):
                        l,r=pt(k,-self.edge[k],-.022),pt(k,self.edge[k],-.022)
                        q=np.r_[self.t[k]*.142,.0]
                        g.face(68,IRON,[l-q,r-q,r+q,l+q],normal=(0.,0.,1.))
                if limit>25.:
                    g.beam(0,SOLID,pt(i,.0,.324),pt(j,.0,.324),.627,.686,(*side,.0))
                    b.beam(68,BRUSH,pt(i,.0,.738),pt(j,.0,.738),.226,.167,(*side,.0))
                    if i%2==0:
                        b.box(68,IRON,pt(i,.0,.977),(.129,.139,.442))
                        b.box(69,AMBER,pt(i,.0,1.087),(.163,.167,.176))
                if i%12==0 and limit>11.:
                    d.beam(68,SEAM,pt(i,-width[0],.007),pt(i,width[0],.007),.012,.083,(0,0,1))
                    b.beam(68,CROWN,pt(i,-edge[0],-.63),pt(i,edge[0],-.63),.136,.218,(0,0,1))
                for a in (-1,1):
                    outside=(*side*a,0.)
                    walk_width=edge[0]-width[0]
                    footprint(t,run*.5,a*(width[0]+walk_width*.5),run+.523,walk_width+.14,2)
                    strip(g,52,yards.PAVEMENT,width*a,edge*a,curb)
                    if max(curb)>.0:
                        lip=[point(0,width*a),point(1,width*a)]
                        lip.extend(point(k,width*a,curb) for k in (1,0) if curb[k]>.0)
                        g.face(0,TILE,lip,normal=(*side*(-a),0.))
                    strip(b,0,CROWN,width*a,(width+.213)*a,curb+.014)
                    strip(beam,0,NACRE,edge*a,edge*a,-.559,curb,outside)
                    strip(beam,68,COAMING,edge*a+.018*a,edge*a+.018*a,-.462,-.257,outside)
                    strip(beam,0,CROWN,edge*a*.643,edge*a*.817,-2.141,-.548,outside)
                    if limit<31.:
                        strip(g,0,TILE,(edge-.427)*a,(edge-.427)*a,-6.521,-.489,outside)
                    paint((width-.31)*a,.148,MILK)
                    if limit>3.:paint(.511*a,.126,GOLD)
                    if limit>51. and i%4<=1:paint(width*.497*a,.131,MILK)
                    if limit<10. or (a<0 and self.m[-1]-self.m[j]<46.):continue
                    # Road restraint and a separate seaward pedestrian rail.
                    out=(edge-.129)*a
                    inner=(width+.209)*a
                    for h,r in ((.602,.033),(1.237,.118)):
                        b.beam(68,COAMING,point(0,out,h+curb),point(1,out,h+curb),r,r,(*side,.0))
                    g.beam(68,COAMING,point(0,out,.987+curb),point(1,out,.987+curb),.093,.091,(*side,.0))
                    b.beam(68,BRUSH,point(0,inner,.662+curb),point(1,inner,.662+curb),.127,.266,(*side,.0))
                    b.beam(68,ALLOY,point(0,inner-.031*a,.579+curb),point(1,inner-.031*a,.579+curb),.178,.047,(*side,.0))
                    for x,h in ((out,1.246),(inner,.738)):
                        g.box(68,COAMING,point(0,x,h*.5+curb),(.124,.147,h))
                        b.box(68,CROWN,point(0,x,curb+.058),(.263,.273,.123))
                    for k in range(1,13):
                        pos=point(0,out,curb)*(1.-k/13.)+point(1,out,curb)*k/13.
                        f.box(68,OCEAN,pos+(.0,.0,.521),(.031,.037,.948))
                    if i%3==0:b.box(69,AMBER,point(0,inner,.921+curb),(.113,.109,.086))
                if i%16==4 and limit>39.:motorway.dual_light(self.site(i,.0,.831))
                if i%26==11 and limit>47.:
                    sound(t,'Rubber',.0,2.974,.316,49.,.117,6.,(5,24),gap=(6.,13.),pitch=.762)
                    sound(t,'Pass',.0,-8.831,1.123,67.,.163,6.,pitch=1.12)
            site.put(g,10,True);site.put(beam,0);site.put(b,11);site.put(d,1);site.put(f,3)
            # One distant strip fills the gap between the dihedral rails.
            far=Mesh()
            for i in range(start,end):
                j=i+1
                strip(far,8,ASPHALT,-self.edge[i:j+1],self.edge[i:j+1],-.17)
            site.put(far,0)
        self.p.stats['south_sound_metres']=round(self.m[-1])
    def columns(self):
        # Place the taller pylons about the centre of the navigable span.
        towers=[self.idx(358.),self.idx(528.)]
        sound=(self.m[towers[1]]-self.m[towers[0]])
        self.p.stats['cable_clear_span_m']=round(sound,2)
        for k in towers:
            self.tower(k)
        for a in (0,1):
            end=self.m[-1] if a else .0
            toe=self.m[towers[a]]+(1 if a else -1)*80.924
            for x in np.linspace(toe,end,int(abs(toe-end)/34.26)+1)[:-1]:
                j=self.idx(x)
                u=self.site(j)
                ground=height(self.p.h,[self.at(j,r)[:2] for r in (-5.,.0,5.)])
                base=float(min(ground)-u.origin[2])
                if base<-3.611:
                    jacket(u,base-1.246)
                    self.p.stats['coast_piers']+=1
        print('main span',sound,'clear',(self.path[towers[0]:towers[1],2]-2.142).min())
    def tower(self,k):
        # Portal piers frame the carriageway and the two footways.
        # The lower legs rise from pile caps protected by fender rings.
        s=self.site(k)
        z=float(s.origin[2])
        datum=-z
        g,b=Mesh(),Mesh()
        h=54.438
        def arm(level):return 12.947-.073*max(.0,level-7.224)
        for a in (-1,1):
            y=12.947*a
            depth=float(height(self.p.h,[s.xy(.0,y)])[0])-z-3.51
            for dx in (-2.873,.0,2.873):
                for dy in (-1.615,1.615):
                    tube(b,0,SOLID,(dx,y+dy,depth),(dx,y+dy,datum-.841),.946,8)
            box(g,0,CROWN,.0,y,datum+.629,10.377,7.416,4.692)
            box(g,0,NACRE,.0,y,datum+2.857,10.672,7.66,.666)
            box(g,0,CROWN,.0,y,(datum-.623)*.5,5.148,3.832,-datum+1.127)
            for j in (-1,1):
                for i in range(5):
                    x=4.142*(i*.5-1.)
                    tube(b,68,IRON,(x,y+j*3.788,datum-.814),(x,y+j*3.788,datum+1.758),.289,9)
                for i in range(4):
                    base=datum-.481+.571*i
                    box(b,69,IRON if i%2 else AMBER,5.236*j,y,base,.317,5.717,.571)
            for level in (datum+3.537,datum+4.354,-6.517,-3.911):
                box(g,0,NACRE,.0,y,level,5.348,4.487,.581)
            for x in (-1.533,1.533):
                tube(b,68,COAMING,(x,y+1.961*a,datum+3.619),(x,y+1.961*a,-4.412),.163,8)
            # Tapered pale concrete side faces and red outer fillet.
            def ring(v,w):
                yy=a*arm(v)
                return [(i*w,yy+j*(w*.641),v)for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
            profile=((-1.818,2.461),(7.224,2.358),(17.137,2.092),(42.648,1.771),(h,1.461))
            for (v,w),(l,r)in zip(profile,profile[1:]):
                start=ring(v,w);end=ring(l,r)
                for j in range(4):
                    m=(j+1)%4
                    g.face(0,NACRE,[start[j],start[m],end[m],end[j]])
                for side in (-1,1):
                    g.beam(69,VERMILION,(side*w,arm(v)*a,v),(side*r,arm(l)*a,l),.657,.159)
            box(g,0,COAMING,.0,a*arm(h),h,3.29,2.331,.741)
            box(g,69,NACRE,.0,a*arm(h),h+.391,3.429,2.471,.211)
            for dx in (-1.,1.):
                tube(b,68,BRUSH,(dx,arm(h)*a,h+.341),(dx,arm(h)*a,h+1.147),.116,7)
                tube(g,66,(1.,.011,.009),(dx,arm(h)*a,h+.826),(dx,arm(h)*a,h+1.418),.22,9)
            # Ten swept pairs of cable stays. The bearings slope with
            # the local tangent so no anchor is suspended over a shoulder.
            for sign in (-1,1):
                for j in range(10):
                    h0=20.746+j*3.149
                    m=self.idx(self.m[k]+sign*(11.533+7.348*j))
                    r=self.at(m,(self.edge[m]+.549)*a,-.476)
                    head=(sign*1.831,arm(h0)*a,h0)
                    toe=(*s.local(r[:2]),r[2]-z)
                    v=np.array(head)-toe
                    L=np.linalg.norm(v)
                    call=np.asarray(toe)
                    tube(g,68,CABLE,toe,head,.116,7,.101)
                    for delta,stop in ((.0,1.744),(L-1.493,L)):
                        tube(b,68,COAMING,call+v*(delta/L),call+v*(stop/L),.224,8,.174)
                    box(g,0,CROWN,*toe,1.273,1.887,1.488)
                    box(b,68,COAMING,*toe,1.299,1.931,.623)
                    self.p.stats['cable_stays']+=1
        for level,span,w,h0 in ((-3.807,28.481,5.164,3.684),(12.694,24.99,3.78,2.326),(49.382,19.631,2.864,3.103)):
            box(g,0,NACRE,.0,.0,level,w,span,h0)
            for j in (-1,1):
                box(g,69,VERMILION,j*w*.5,.0,level+.121,.126,span,h0*.271)
                if level>-.5:
                    box(b,66,GLINT,.0,.397*j*span,level-.506*h0,.653,2.657,.143)
        for a in (-1,1):
            named(s.sub(1.997*a,.0,12.671,.5*pi*a),'南 浦 跨 海 大 桥',10.687,1.43,'#195264',style='plain',kind=11)
            g.beam(0,CROWN,(.0,arm(12.)*a,16.87),(.0,a*7.111,13.353),3.4,1.122,(1,0,0))
        s.put(g,0);s.put(b,11)
        self.p.stats['span_pylons']+=1

def jacket(s,below):
    g,b=Mesh(),Mesh()
    wl=-s.origin[2]
    for a in (-1,1):
        y=a*5.083
        tube(g,0,CROWN,(.0,y,below),(.0,y,-4.341),1.384,12,1.163)
        box(g,0,NACRE,.0,y,-4.237,3.41,3.282,1.297)
        for side in (-1,1):
            g.beam(0,SOLID,(.0,y,max(-9.411,below)),(.0,y+side*2.678,-3.814),1.616,1.263,(1,0,0))
        if wl-1.517>below:
            tube(g,0,CROWN,(.0,y,wl-1.617),(.0,y,wl+1.661),2.581,12,2.128)
            for i in range(4):
                z=wl+.311*i
                tube(b,69,IRON if i%2 else AMBER,(.0,y,z),(.0,y,z+.31),2.423-.036*i,12)
        box(b,68,COAMING,.0,y,-2.302,1.898,2.071,.444)
    box(g,0,SOLID,0.,.0,-3.571,3.084,17.811,2.046)
    box(g,0,NACRE,0.,.0,-2.631,3.302,18.467,.337)
    s.put(g,0);s.put(b,11)

def crossharbour(p):
    road=Crossing(p)
    road.deck()
    road.columns()
    world=Local(p,(0.,0.,0.),.0)
    for a,name in ((1,'outer'),(-1,'inner')):
        for code,r in (('walk',.5*(road.lane+road.edge)),('drive',.634*road.lane),('pass',.312*road.lane)):
            line=[road.at(k,a*x,(road.curb[k] if code=='walk' else .0)+.027) for k,x in enumerate(r)]
            measured_path(world,'sound_'+name+'_'+code,line,code!='pass')
        for along in (104.,314.,482.,586.,745.):
            k=road.idx(along)
            u=road.at(k,a*(road.lane[k]+1.061),.143)
            v=road.at(k+7,a*(road.lane[k+7]+1.061),.143)
            if a<0:u,v=v,u
            # Split the walk at the joints to avoid cutting a corner on
            # the steeper approach spans.
            if np.linalg.norm(road.t[k+7]-road.t[k])<.085:
                site=Local(p,u,.0)
                spot(site,.0,.0,.0,5 if k%3==0 else -1,.0,DAILY,WALK,tuple(v-u))
    p.bay=np.c_[road.path,road.t,road.lane,road.roll,road.m].astype('<f4')
    with (p.out.parent/'CoastalDeck.tsv').open('w')as f:
        print('x','y','z','dx','dy','lane','roll','metres',sep='\t',file=f)
        for x in p.bay:print(*x.round(5),sep='\t',file=f)
    for q,txt,side in ((58.,'北堤',-1),(road.m[-1]-56.,'南堤',1)):
        k=road.idx(q)
        x=.5*(road.lane[k]+road.edge[k])*side
        s=road.site(k,x,road.curb[k])
        landmark(s,'南浦跨海大桥·'+txt,.0,.0,.023)
    print('crossing added',p.stats['span_pylons'],p.stats['cable_stays'],len(p.bay))
