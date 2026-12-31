"""Working piers and elevated nature walks. Follow a measured polyline to
the real shoreline, never a flat board hung from a building. The centre and
both edges share one freeboard profile, rail bearings and collision surface.
"""
from civic import *
from land import sample_world
from scipy.interpolate import CubicSpline

class Survey:
    def __init__(self,source):
        with np.load(Path(source).parent/'fields.npz') as data:
            self.h=data['top']
            self.shipping=data['road']
        from scipy.spatial import cKDTree
        self.roadbed=cKDTree([list(map(float,row.split('\t')[1:3]))
                            for row in (Path(source)/'Roads.tsv').read_text().splitlines()])
    def approaches(self,p,zone,x_extent,start,end,draft,clearance):
        # Include docking manoeuvres in the survey. A landing could
        # otherwise pass four bathymetry probes while straddling a pier.
        u,v=np.meshgrid(np.arange(-x_extent,x_extent+1.,1.),np.arange(start,end+1.,1.))
        xy=np.stack([u.ravel(),v.ravel()],axis=1)@np.array([[cos(p.a),sin(p.a)],[-sin(p.a),cos(p.a)]])+p.p[:2]
        margin=self.roadbed.query(xy)[0].min()
        depth=-self.at(xy).max()
        print(zone,'under hull',round(depth,2),'nearest road axis',round(margin,2),len(xy),'probes')
        assert margin>=clearance and depth>=draft,(zone,depth,margin)
    def at(self,xy):
        return sample_world(self.h,xy[...,0],xy[...,1])
    def lot(self,plot,reach,lengths,depth=0.):
        return np.stack([plot.at(x,y,depth)[:2] for x,y in zip(reach,lengths)])

def footbridge(f,key,course,deck=2.623,width=4.547,finish=87,colour=ASH,grade=.137,trail=False,
               end_level=None,freeboard=.189,zone='jetty',bars=True,rail=BASE,light_spacing=8):
    origin=island_plots(f,key)
    field=f.cove
    points=np.array(course,float)+origin.p[:2]
    along=np.r_[0.,np.linalg.norm(np.diff(points,axis=0),axis=1).cumsum()]
    control=CubicSpline(along,points,bc_type='natural') if len(points)>2 else None
    t=np.linspace(0.,along[-1],max(3,int(math.ceil(along[-1]/3.741))+1))
    xy=control(t) if control else np.linspace(points[0],points[-1],len(t))
    space=np.r_[0.,np.linalg.norm(np.diff(xy,axis=0),axis=1).cumsum()]
    bearing=np.gradient(xy,axis=0)
    forward=bearing/np.linalg.norm(bearing,axis=1)[:,None]
    cross=forward[:,[1,0]]*[1.,-1.]
    sx=width*.5
    edge=np.array([field.at(xy+cross*j*sx) for j in (-1.,0.,1.)]).max(0)
    # Sample the whole ramp, not just the pylon centres.
    y0=np.maximum(deck,edge+freeboard)
    for b in [-1.,0.,1.]:
        rail_line=xy+cross*sx*b
        crown=field.at(.5*(rail_line[1:]+rail_line[:-1]))+freeboard
        y0[:-1]=np.maximum(y0[:-1],crown)
        y0[1:]=np.maximum(y0[1:],crown)
    y0[0]=max(origin.p[2]+.036,edge[0]+.034)
    if end_level is not None:y0[-1]=max(y0[-1],end_level)
    z=np.max(y0[:,None]-grade*np.abs(space[:,None]-space[None,:]),axis=0)
    if abs(z[0]-origin.p[2])>.393:raise ValueError(('first plank',key,z[0],origin.p))
    assert np.abs(np.diff(z)/np.diff(space)).max()<grade+.001
    xyz=np.c_[xy,z];st=np.c_[cross,np.zeros(len(z))]
    lands=field.at(xy)
    if np.any(xy<-5107.) or np.any(xy>7152.):raise ValueError((key,xy[-1]))
    print('profile',key,zone,round(space[-1],1),'rise',round(z.max()-z.min(),2),'max gap',
          round((z-lands).max(),1),'end',xyz[-1].round(2),'land',round(lands[-1],2))
    def world(i,d=0.,h=0.):return xyz[i]+st[i]*d+[0.,0.,h]
    ident=zone+str(key)
    wood=finish in (86,87,88)
    for start in range(0,len(t)-1,8):
        last=min(start+8,len(t)-1)
        ref=xyz[(start+last)//2].round()
        u=Plot(f,key,ref)
        a=Shape();v=Shape()
        def pt(i,d=0.,h=0.):return world(i,d,h)-ref
        for i in range(start,last):
            l=pt(i,-sx);r=pt(i,sx);p=pt(i+1,-sx);q=pt(i+1,sx)
            # Adjoining ends use the very same bearing; overlap the joint
            # a few millimetres for replicated centimetre transforms.
            delta=(p+q-r-l)*.002
            anchor=[l-delta,r-delta,q+delta,p+delta]
            f.street(np.array(anchor)+ref,1)
            a.face(finish,colour,anchor)
            v.face(finish,colour,anchor)
            a.face(-finish,BASE,[h-[0,0,.246] for h in anchor[::-1]])
            for side in (-1,1):
                d=sx*side
                a.strut(91,rail,pt(i,d,-.144),pt(i+1,d,-.144),.149,.343)
                if bars:
                    for layer in (.442,.73,1.093):
                        a.strut(86 if wood else 91,rail if layer<1. else colour,pt(i,d,layer),
                            pt(i+1,d,layer),.092 if layer>1. else .057)
                    a.strut(91,rail,pt(i,d,-.237),pt(i,d,1.147),.112)
                    if i==last-1:a.strut(91,rail,pt(i+1,d,-.237),pt(i+1,d,1.147),.112)
                if i%2==0:
                    top=pt(i,d*.793,-.159)
                    # At a cliff the two pile toes can be tens of metres
                    # apart vertically. Sample each foundation separately.
                    foot=world(i,d*.793)
                    span=max(.624,z[i]-float(field.at(foot[:2]))+1.26)
                    base=top-[0.,0.,span]
                    a.pole(86 if wood else 81,BASE,base,top,.205 if wood else .323,n=8)
                    v.strut(81,BASE,base,top,.379)
                    if span>1.286:
                        a.strut(91,rail,top-[0.,0.,min(3.326,span-.417)],pt(i,.0,-.155),.172)
                        a.pole(91,GALV,top-[0.,0.,.437],top-[0.,0.,.188],.252 if wood else .37,n=9)
                if light_spacing and (i%light_spacing==0):
                    loc=pt(i,d,1.159)
                    a.drum(91,BASE,*loc,.12,.101,10)
                    a.drum(-123,LAMP,*pt(i,d,1.258),.104,.179,10)
                    a.drum(91,rail,*pt(i,d,1.417),.137,.073,10)
            for ratio in np.arange(10)*.1:
                a.strut(-87 if wood else -81,tone(colour,.52),
                         (1.-ratio)*l+ratio*p+[0.,0.,.007],(1.-ratio)*r+ratio*q+[0.,0.,.007],.014,.013)
        u.pair(a,v)
    origin.checkpath(ident,xyz-origin.p,step=.79)
    for s in (-1.,1.):
        origin.checkpath(ident+'side'+str(int(s)),xyz+st*(s*sx*.56)-origin.p,step=1.86)
    theta=lambda k:atan2(forward[k,1],forward[k,0])-pi*.5
    for j in (.18,.628,.921):
        i=int(j*(len(xyz)-1))
        q0=Plot(f,key,xyz[i],theta(i))
        q0.shot(ident+'_'+str(int(j*10)),.0,.0,.089,91.,-7.,hour=8.173 if j<.3 else 16.325)
    return Plot(f,key,xyz[-1],theta(-1))

def stagepad(p,w,d,mat=87,c=CEDAR,cut=4.75,rails=True,back_gap=0.,drop=17.5):
    t=p.shift(y=d*.5)
    g=Shape()
    t.parcel(0,0,w,d,1)
    g.block(mat,c,.0,.0,-.192,w,d+.073,.384)
    for y in np.linspace(-d*.5+.884,d*.5-.884,max(2,1+int(d/6.48))):
        for x in np.linspace(-w*.5+.887,w*.5-.887,max(2,1+int(w/5.51))):
            span=drop
            if hasattr(p.plans,'cove'):
                foot=t.at(x,y)
                span=max(2.,foot[2]-float(p.plans.cove.at(foot[:2]))+1.6)
            g.drum(81,BASE,x,y,-span,.262,span-.312,9)
            g.drum(91,GALV,x,y,-1.028,.306,.417,9)
        g.block(91,BASE,.0,y,-.541,w-.921,.415,.424)
    for h in (-1.,1.):
        if rails:
            g.baluster(91,GALV,(h*w*.5,-d*.5,.0),(h*w*.5,d*.5,.0),1.047,2.2)
            for offset,gap in ((-d*.5,cut),(d*.5,back_gap)):
                if w-gap>.41:g.baluster(91,GALV,(h*gap*.5,offset,.0),(h*w*.5,offset,.0),1.047,2.2)
    for j in np.arange(-d*.5+.237,d*.5,.243):
        g.block(-87,tone(c,.5),0.,j,.005,w,.017,.01)
    t.pair(g,plank(mat,c,w,d,.018))
    t.shot('pier'+str(p.key),.0,-d*.5+1.021,.139,92,-9,hour=16.644)
    return t
