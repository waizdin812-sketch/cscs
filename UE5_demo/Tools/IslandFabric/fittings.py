"""Metre-space fittings. Faces are generated on a workshop datum before placing a unit."""
from mesh import Mesh,pi,cos,sin,np
from village import cedar,zinc,white,iron,stone

Oak=(.622,.437,.268)
Ash=(.814,.67,.45)
Bone=(.886,.829,.701)
Ink=(.054,.079,.091)
Felt=(.22,.326,.329)
Glass=(.212,.339,.368)
Clay=(.493,.211,.113)
Canvas=(.732,.653,.472)
Paper=(.843,.847,.768)
Night=(.09,.137,.226)
Steel=(.533,.551,.566)
Teal=(.109,.308,.294)
Light=(.964,.704,.351)
Sea=(.237,.381,.476)

class Placed(Mesh):
    """A single pass through local coordinates, sharing buffers for the entire enclosing room."""
    def __init__(self,parent,x=0,y=0,yaw=0,z=0,flip=1):
        self.parts=parent.parts
        w=np.array([x,y,z])
        c,s=cos(yaw),sin(yaw)
        self.rot=np.array([[flip*c,-s,0],[flip*s,c,0],[0,0,1]])
        self.p=w
        self.reverse=flip<0
        if isinstance(parent,Placed):
            self.rot=parent.rot@self.rot
            self.p=parent.p+parent.rot@w
            self.reverse^=parent.reverse
    def face(self,m,c,p,uv=None,normal=None):
        pts=np.asarray(p)
        if self.reverse:
            pts=pts[::-1]
            if uv is not None:uv=uv[::-1]
        super().face(m,c,pts@self.rot.T+self.p,uv,None if normal is None else self.rot@normal)

class Room:
    def __init__(self,parent=None,*offset):
        self.posts=[] if parent is None else parent.posts
        if parent is None:self.fixed,self.close=Mesh(),Mesh()
        else:self.fixed,self.close=(Placed(m,*offset) for m in (parent.fixed,parent.close))
    def at(self,x=0,y=0,yaw=0,z=0,flip=1):
        return Room(self,x,y,yaw,z,flip)
    def post(self,job,priority=0):
        # The person and the seat share the same chain of local transforms.
        # Positions are on the finished floor, +Y is the facing direction.
        q=self.at().fixed
        self.posts.append((job,priority,q.p.copy(),q.rot[:,1].copy()))
        return self

def lathe(g,m,color,base,rings,n=10):
    """Rings (radius,height) around a common axis. Annular interiors use the return profile."""
    xy=np.column_stack((np.cos(np.arange(n)*2*pi/n),np.sin(np.arange(n)*2*pi/n)))
    prev=None
    start=g.start(m)
    for radius,z in rings:
        ring=np.c_[xy*radius,np.full(n,z)]+base
        if prev is not None:
            for j in range(n):
                pts=[prev[j-1],prev[j],ring[j],ring[j-1]]
                if r0==0:pts.pop(0)
                if radius==0:pts.pop()
                g.face(m,color,pts)
        prev=ring;r0=radius
    g.curve(m,start,.43)

def padded(g,color,center,size,sag=0.,tilt=0.):
    """Upholstered panels with a sprung crown and a pulled-in seam, in metres."""
    xy=[]
    start=g.start(23)
    w,d,h=np.array(size)*.5
    for a in np.arange(12)*pi/6:
        x,y=cos(a),sin(a)
        xy.append((w*np.sign(x)*abs(x)**.51,d*np.sign(y)*abs(y)**.51))
    t=np.asarray(xy)
    def pts(scale,z):
        y=t[:,1]*scale
        return np.c_[t[:,0]*scale,y*cos(tilt)-h*z*sin(tilt),h*z*cos(tilt)+y*sin(tilt)]+center
    old=None
    for sc,z in [(.87,-.95),(1,-.53),(.984,.45),(.87,.848)]:
        row=pts(sc,z)
        if old is None:g.face(23,color,row[::-1])
        else:
            for j in range(len(row)):g.face(23,color,[old[j-1],old[j],row[j],row[j-1]])
        old=row
    cap=np.array([0,-h*1.06*sin(tilt),h*1.06*cos(tilt)-sag])+center
    for j in range(len(row)):g.face(23,color,[row[j-1],row[j],cap])
    g.curve(23,start,.24)

def table(r,w,d,h,wood,desk=False):
    from cabinetry import panel_table
    panel_table(r,w,d,h,wood,desk)

def chair(r,wood=Oak,fabric=Felt):
    from cabinetry import sidechair
    sidechair(r,wood,fabric)

def linen(r,color,base,w,d):
    x,y,z=base
    points=[]
    start=r.fixed.start(23)
    # Quilt edge falls beyond the end of the mattress. Slightly bowed in the middle.
    for j,(sy,drop) in enumerate([(.5,0),(.37,.007),(-.10,.017),(-.43,.002),(-.50,-.035),(-.514,-.121),(-.517,-.266)]):
        row=[]
        for i,(sx,end) in enumerate([(-.519,-.231),(-.508,-.082),(-.486,-.014),(-.413,.013),
                                   (-.267,.029),(-.145,.004),(.021,.016),(.175,.008),
                                   (.257,.038),(.327,.019),(.421,.008),(.479,-.021),(.51,-.079),(.523,-.223)]):
            # The weight of the two folded corners pulls the hem out. Keep
            # the quilt continuous where it comes over the footboard.
            dz=.021*sin(i*2.121+j*.81)*(.46+.54*abs(sy))
            settle=min(1.,abs(sx)**6*64.)
            dx=settle*.022*cos(1.793*j+sx)
            dy=min(1.,max(0.,(-sy-.39)*9.))*.023*sin(.92*i+j*.28)
            row.append((x+sx*w+dx,y+sy*d+dy,z+end+drop+dz))
        if len(points):
            for i in range(1,len(row)):r.fixed.face(23,color,[row[i-1],row[i],points[i],points[i-1]])
        points=row
    r.fixed.curve(23,start,.38)

def bed(r,w=1.58,color=Teal):
    a,b=r.fixed,r.close
    # Side rails house the sprung platform. Feet terminate on the finished
    # surface. A lower toe space makes the underside readable from the door.
    a.box(4,Oak,(0,0,.305),(w-.124,1.944,.107),omit=(3,))
    for side in [-1,1]:
        for y in (-.934,.923):
            a.box(4,Oak,(side*(w/2-.071),y,.116),(.104,.107,.232),omit=(3,))
        a.box(6,cedar,(side*(w/2-.023),0,.283),(.063,2.065,.238))
        a.box(6,Oak,(side*(w/2-.056),1.06,.591),(.096,.117,1.182))
        a.box(6,cedar,(0,1.071,.747+side*.314),(w-.113,.081,.131))
    for x in np.linspace(-w*.337,w*.337,5):
        a.box(4,Oak,(x,1.071,.742),(.069,.047,.602),omit=(3,-3))
    a.box(6,Oak,(0,-1.009,.278),(w-.061,.069,.249))
    padded(a,Bone,(0,0,.472),(w-.041,2.00,.257),.007)
    linen(r,color,(0,-.29,.638),w+.086,1.54)
    padded(b,Bone,(0,.358,.658),(w+.014,.278,.069),sag=.007)
    n=2 if w>1.34 else 1
    for i in range(n):
        x=(i-.5*(n-1))*w/n
        edge=i-(n-1)*.5
        support=r.at(x,.716+edge*.053,.142*edge,z=.68)
        padded(support.close,Paper,(0.,0.,0.),(min(.731,w/n-.055),.491,.229),.048,.199-edge*.087)
        padded(a,Canvas,(x,1.006,.934),(w/n-.142,.098,.394),.008,-.116)
    b.box(6,Oak,(0,1.068,1.165),(w+.06,.177,.054))

def sofa(r,c=Felt,width=2.12):
    g,d=r.fixed,r.close
    g.box(6,cedar,(0,0,.168),(width-.106,.748,.096))
    padded(g,c,(0,0,.286),(width,.867,.214))
    for s in (-1,1):
        for y in (-.31,.31):g.box(4,cedar,(s*(width/2-.204),y,.075),(.092,.08,.136),omit=(-3,))
        padded(g,c,(s*(width*.5-.081),-.03,.493),(.182,.893,.467),tilt=.093)
    n=max(1,round((width-.33)/.77))
    span=(width-.315)/n
    for j in range(n):
        x=(j-(n-1)*.5)*span
        padded(g,c,(x,-.092,.433),(span-.007,.756,.195),.018)
        padded(g,c,(x,.309,.688),(span+.006,.259,.732),tilt=-.154)
    pillow=r.at(-width/2+.377,.046,-.221,z=.712)
    padded(pillow.close,Canvas,(0,0,0),(.425,.244,.467),.018,-.247)

def book(g,x,y,z,color=Teal,w=.235,l=.316,h=.043):
    for side in (-1,1):
        g.box(23,color,(x,y,z+h*.5+side*(h*.5-.00175)),(w,l,.0035),omit=(-1,))
    g.box(23,color,(x-w*.5+.002,y,z+h*.5),(.005,l,h),omit=(1,))
    g.box(22,Paper,(x+.004,y,z+h/2),(w-.016,l-.011,h-.007),omit=(-1,-3,3))

def mug(d,x,y,z,c=Bone):
    lathe(d,22,c,(x,y,z),[(.033,0),(.046,.092),(.04,.095),(.035,.012),(0,.01)],10)
    d.rail(22,c,[(x+.039+.034*cos(a),y,z+.049+.033*sin(a)) for a in np.linspace(-pi/2,pi/2,7)],
            [(.008*cos(a),.008*sin(a)) for a in np.linspace(0,2*pi,6)],(0,1,0))

def fixture(d,x,y,z,h=2.15,wide=.22,shade=Teal):
    d.box(9,iron,(x,y,z-.041),(.138,.138,.079))
    d.box(9,Ink,(x,y,(h+z)/2),(.018,.018,z-h))
    lathe(d,20,shade,(x,y,h),[(wide,-.024),(wide,.014),(.069,.172),(.054,.218),(0,.218)],12)
    lathe(d,12,Light,(x,y,h),[(0,-.019),(wide*.947,-.017)],12)

def tasklight(d,x,y,z,c=Teal):
    lathe(d,20,c,(x,y,z),[(.117,0),(.114,.025),(.026,.035),(.025,.367)],10)
    d.beam(9,zinc,(x,y,z+.338),(x+.143,y,z+.476),.026,.026)
    lathe(d,20,c,(x+.135,y,z+.355),[(.111,0),(.079,.102),(.026,.125),(0,.125)],10)
    lathe(d,12,Light,(x+.135,y,z+.355),[(0,.002),(.096,0)],10)

def cupboard(r,w,d,h,n=2,paint=Oak,drawers=False,opening=None):
    from cabinetry import carcass
    carcass(r,w,d,h,n,paint,drawers,opening)

def tap(b,x,y,z):
    lathe(b,9,Steel,(x,y,z),[(.047,0),(.042,.035),(.024,.061),(.024,.142)],8)
    b.rail(9,Steel,[(x,y,z+.117),(x,y,z+.285),(x,y-.048,z+.348),(x,y-.163,z+.348),(x,y-.233,z+.311),(x,y-.233,z+.243)],
        [(.018*cos(a),.018*sin(a)) for a in np.linspace(0,2*pi,9)],(1,0,0))
    b.beam(9,zinc,(x,y,z+.084),(x+.118,y-.092,z+.132),.025,.025)

def sink(r,w=.67,bowl=False):
    """Mount the inset bowl on a raised flange and run the waste into the cabinet."""
    g,b=r.fixed,r.close
    if bowl:
        lathe(g,22,Bone,(0,-.05,0),[(.119,0),(.188,.042),(.225,.117),(.2,.117),(.168,.057),(.043,.022),(0,.022)],16)
    else:
        from cabinetry import bowl as drawn_sink
        drawn_sink(r,w)
    if bowl:lathe(b,9,iron,(0,-.026,.022),[(.036,0),(.032,.009),(0,.009)],9)
    tap(b,0,.214,0)

def kitchen(r,wall=Teal):
    """2.88 m galley. Service back to wall, facing local -Y."""
    g,d=r.fixed,r.close
    from cabinetry import workplane
    cupboard(r.at(-.768,0),1.32,.609,.88,2,wall,opening=(-.063,-.054,.597,.421))
    cupboard(r.at(.353,0),.9,.609,.88,1,Ash,True)
    workplane(g,0,Bone,-.312,-.017,.913,2.29,.666,.061,(-.831,-.054,.597,.421))
    g.box(7,Paper,(-.3,.29,1.252),(2.335,.036,.622))
    sink(r.at(-.831,-.015,z=.944))
    g.box(26,Ink,(.329,-.042,.955),(.762,.471,.033))
    for x in [.154,.526]:
        lathe(d,20,iron,(x,-.068,.974),[(.136,0),(.14,.01),(.124,.018),(.12,0)],14)
        lathe(d,20,Steel,(x-.107,-.229,.974),[(.027,0),(.029,.033),(0,.034)],9)
    # Over-stove extraction shelf, metal duct and hanging carcasses above the sink.
    g.box(9,zinc,(.329,.011,1.841),(.875,.603,.118))
    d.box(20,Ink,(.329,-.297,1.842),(.813,.029,.057))
    d.box(12,Light,(.321,.08,1.774),(.43,.096,.012))
    g.box(9,zinc,(.333,.167,2.241),(.39,.257,.684))
    for i in range(2):
        x=-1.103+i*.633
        g.box(6,Ash,(x,.147,1.96),(.622,.331,.735))
        d.box(6,Oak,(x,-.032,1.96),(.608,.047,.72))
        d.box(9,iron,(x+.204,-.069,1.69),(.064,.048,.033))
    g.box(20,(.651,.665,.622),(1.13,.018,1.026),(.634,.596,2.05))
    for low,h in [(.067,.69),(.769,1.277)]:
        g.box(20,(.663,.68,.662),(1.131,-.319,low+h/2),(.634,.092,h))
        d.box(9,zinc,(.884,-.387,low+h*.625),(.029,.043,h*.4))
    mug(d,-.226,.111,.947,Teal)
    for i in range(3):
        lathe(d,22,Bone,(-1.273,-.024,.945+.043*i),[(.071,0),(.127,.068),(.114,.067),(.073,.017),(0,.017)],9)

def screen(r,level=.798,hues=0):
    from ergonomics import computer
    computer(r,level,hues)

def blind(r,width=1.79,h=2.21,cloth=Canvas):
    from ergonomics import tube
    a,d=r.fixed,r.close
    a.box(4,Oak,(0,0,h+.115),(width+.22,.098,.079))
    tube(d,9,iron,(-width*.5-.038,-.078,h+.047),(width*.5+.038,-.078,h+.047),.014,6)
    for end in (-1,1):
        d.box(9,iron,(end*width*.48,.062,h+.117),(.058,.207,.049))
        # Gathered heading on hooks, a tie-back near the sill and weighted hem.
        # Opposite panels hang at slightly different widths.
        old=[]
        start=d.start(23)
        for v,spread,drop in [(0,1.17,.036),(.066,1.14,.027),(.361,.71,.009),(.71,.99,.017),(1,1.,.0)]:
            row=[]
            for j in range(17):
                t=j/16
                x=end*(width*.5-.407*spread*t+.021*sin(3.4*v+j*.44)-.013*(end>0))
                y=-.089+.063*cos(j*pi*.5)*(.72+.28*v)+drop
                z=.024+h*v+.018*t*sin(4.28*t)*(1-v)
                row.append((x,y,z))
                if v==1 and j%4==0:d.box(9,zinc,(x,-.044,h+.041),(.013,.076,.065))
            if old:
                for j in range(1,len(row)):
                    d.face(23,cloth,[old[j-1],old[j],row[j],row[j-1]],normal=(0,-1,0))
            old=row
        d.curve(23,start,.08)
        d.box(23,cloth,(end*(width*.5-.158),-.081,.361*h+.015),(.317,.136,.069))
