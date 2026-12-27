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
        if parent is None:self.fixed,self.close=Mesh(),Mesh()
        else:self.fixed,self.close=(Placed(m,*offset) for m in (parent.fixed,parent.close))
    def at(self,x=0,y=0,yaw=0,z=0,flip=1):
        return Room(self,x,y,yaw,z,flip)

def lathe(g,m,color,base,rings,n=10):
    """Rings (radius,height) around a common axis. Annular interiors use the return profile."""
    xy=np.column_stack((np.cos(np.arange(n)*2*pi/n),np.sin(np.arange(n)*2*pi/n)))
    prev=None
    for radius,z in rings:
        ring=np.c_[xy*radius,np.full(n,z)]+base
        if prev is not None:
            for j in range(n):
                pts=[prev[j-1],prev[j],ring[j],ring[j-1]]
                if r0==0:pts.pop(0)
                if radius==0:pts.pop()
                g.face(m,color,pts)
        prev=ring;r0=radius

def padded(g,color,center,size,sag=0.,tilt=0.):
    """Upholstered panels with a sprung crown and a pulled-in seam, in metres."""
    xy=[]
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

def table(r,w,d,h,wood,desk=False):
    a,b=r.fixed,r.close
    a.box(6,wood,(0,0,h-.028),(w,d,.056))
    for s in (-1,1):
        u=s*(w/2-.125)
        b.box(4,wood,(u,0,h-.091),(.078,d-.04,.07))
        for k in [-1,1]:
            v=k*(d/2-.115)
            a.beam(4,wood,(u+s*.072,v+k*.057,.014),(u,v,h-.067),.063,.062)
        a.box(4,wood,(0,s*(d/2-.122),h-.103),(w-.23,.046,.096))
    if desk:
        b.box(6,wood,(w*.26,-.02,h-.142),(w*.36,d-.075,.173))
        b.box(6,Oak,(w*.26,-d*.5,h-.142),(w*.356,.043,.163))
        b.box(9,iron,(w*.26,-d*.5-.043,h-.142),(.159,.052,.023))

def chair(r,wood=Oak,fabric=Felt):
    a,b=r.fixed,r.close
    for s in [-1,1]:
        a.beam(4,wood,(s*.217,.239,.013),(s*.190,.171,.428),.044,.047)
        a.beam(4,wood,(s*.19,-.226,.012),(s*.195,-.173,.429),.044,.047)
        a.beam(4,wood,(s*.196,-.177,.422),(s*.216,-.257,.886),.041,.043)
        b.box(4,wood,(s*.19,0,.39),(.047,.397,.069))
    a.box(6,wood,(0,0,.419),(.465,.436,.044))
    padded(b,fabric,(0,.013,.466),(.468,.45,.077))
    a.box(4,wood,(0,-.242,.795),(.458,.052,.184),[(1,0,0),(0,.985,.174),(0,-.174,.985)])
    b.box(4,wood,(0,-.229,.623),(.381,.047,.043))

def linen(r,color,base,w,d):
    x,y,z=base
    points=[]
    # Quilt edge falls beyond the end of the mattress. Slightly bowed in the middle.
    for j,(sy,drop) in enumerate([(.5,0),(.37,.007),(-.10,.017),(-.43,.002),(-.50,-.035),(-.514,-.121),(-.517,-.266)]):
        row=[]
        for i,(sx,end) in enumerate([(-.5,-.184),(-.496,-.064),(-.465,.003),(-.26,.026),(0,.012),(.29,.022),(.465,.011),(.496,-.083),(.5,-.197)]):
            dz=.012*sin(i*5.125+j*.621)
            row.append((x+sx*w,y+sy*d,z+end+drop+dz))
        if len(points):
            for i in range(1,len(row)):r.fixed.face(23,color,[row[i-1],row[i],points[i],points[i-1]])
        points=row

def bed(r,w=1.58,color=Teal):
    a,b=r.fixed,r.close
    a.box(6,Oak,(0,0,.194),(w-.113,1.923,.34),omit=(-3,))
    for side in [-1,1]:
        a.box(6,cedar,(side*(w/2-.023),0,.283),(.063,2.065,.238))
        b.box(6,Oak,(side*(w/2-.056),1.06,.612),(.096,.117,1.129))
    a.box(6,cedar,(0,1.071,.61),(w-.113,.085,1.038))
    a.box(6,Oak,(0,-1.009,.278),(w-.061,.069,.249))
    a.box(23,Bone,(0,0,.477),(w-.07,1.968,.212))
    linen(r,color,(0,-.29,.638),w+.086,1.54)
    padded(b,Bone,(0,.358,.658),(w+.014,.278,.069),sag=.007)
    n=2 if w>1.34 else 1
    for i in range(n):
        x=(i-.5*(n-1))*w/n
        padded(b,Paper,(x,.698,.687),(min(.71,w/n-.058),.465,.196),tilt=.134)
        b.box(6,Ash,(x,1.013,.951),(w/n-.156,.055,.297))
    b.box(6,Oak,(0,1.068,1.165),(w+.06,.177,.054))

def sofa(r,c=Felt,width=2.12):
    g,d=r.fixed,r.close
    g.box(6,cedar,(0,0,.168),(width-.106,.748,.096))
    g.box(23,c,(0,0,.298),(width,.844,.222))
    for s in (-1,1):
        for y in (-.31,.31):g.box(4,cedar,(s*(width/2-.204),y,.075),(.092,.08,.136),omit=(-3,))
        padded(g,c,(s*(width*.5-.081),-.03,.493),(.173,.893,.46))
    n=max(1,round((width-.33)/.77))
    span=(width-.315)/n
    for j in range(n):
        x=(j-(n-1)*.5)*span
        padded(g,c,(x,-.092,.433),(span-.007,.756,.195),.018)
        padded(g,c,(x,.309,.688),(span+.006,.259,.732),tilt=-.154)
    padded(d,Canvas,(-width/2+.356,.096,.701),(.417,.204,.422),tilt=-.255)

def book(g,x,y,z,color=Teal,w=.235,l=.316,h=.043):
    g.box(23,color,(x,y,z+h/2),(w,l,h))
    g.box(22,Paper,(x+.004,y-.005,z+h/2),(w-.012,l-.005,h-.013),omit=(-1,-3,3))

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

def cupboard(r,w,d,h,n=2,paint=Oak,drawers=False):
    g,b=r.fixed,r.close
    k=w/n
    g.box(4,cedar,(0,.042,.05),(w-.132,d-.117,.10),omit=(-3,))
    g.box(6,paint,(0,.019,(h+.092)*.5),(w,d-.05,h-.092),omit=(-3,))
    g.box(6,paint,(0,.0,h-.01),(w+.029,d+.014,.032),omit=(-3,))
    for i in range(n):
        x=-w/2+(i+.5)*k
        for j in range(3 if drawers else 1):
            gap=(h-.125)/(3 if drawers else 1)
            z=.106+gap*(j+.5)
            g.box(6,paint,(x,-d/2+.011,z),(k-.011,.039,gap-.013),omit=(2,))
            if drawers:
                b.box(9,zinc,(x,-d/2-.042,z+.043),(.178,.044,.023))
            else:
                off=x+(-1 if i%2 else 1)*(k/2-.067)
                level=min(h*.69,1.05)
                for dz in (-.081,.081):b.box(9,zinc,(off,-d/2-.025,level+dz),(.023,.051,.018))
                b.box(9,zinc,(off,-d/2-.051,level),(.017,.025,.195))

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
        for a in [-1,1]:
            g.box(9,Steel,(a*w*.46,-.043,.022),(w*.082,.478,.045))
            g.box(9,Steel,(0,-.044+a*.221,.022),(w*.85,.037,.045))
        g.box(9,(.208,.22,.219),(0,-.042,.006),(w*.862,.42,.013))
    lathe(b,9,iron,(0,-.026,.022 if bowl else .015),[(.036,0),(.032,.009),(0,.009)],9)
    tap(b,0,.214,0)

def kitchen(r,wall=Teal):
    """2.88 m galley. Service back to wall, facing local -Y."""
    g,d=r.fixed,r.close
    cupboard(r.at(-.768,0),1.32,.609,.88,2,wall)
    cupboard(r.at(.353,0),.9,.609,.88,1,Ash,True)
    g.box(0,Bone,(-.312,-.017,.913),(2.29,.666,.061))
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
    """One monitor, articulated stem and separate keyboard. Front is local -Y."""
    g,d=r.fixed,r.close
    g.box(9,iron,(0,.21,level+.016),(.331,.221,.032))
    g.box(9,zinc,(0,.258,level+.173),(.072,.069,.302))
    g.box(26,Ink,(0,.201,level+.387),(.664,.082,.416))
    g.box(26,(.058,.128,.181),(0,.152,level+.387),(.632,.017,.379))
    g.box(26,iron,(.022,-.118,level+.02),(.428,.154,.041))
    for i in range(4):d.box(26,zinc,(.018,-.172+.038*i,level+.044),(.406,.027,.013))
    padded(d,Ink,(.362,-.107,level+.032),(.072,.108,.055))
    d.rail(26,Ink,[(.357,-.066,level+.019),(.385,.142,level+.01),(.307,.278,level+.013),(.031,.261,level+.231)],
           [(.005,-.004),(.006,.004),(-.005,.004),(-.004,-.004)])
    # UV atlas slots are shared with the in-game signage. The screen insert has its own cell.
    slot=250+hues%6
    u=slot%8/8;v=slot//8/32
    d.face(29,white,[(-.314,.142,level+.2),(.314,.142,level+.2),(.314,.142,level+.573),(-.314,.142,level+.573)],
           [(u+.0006,v+.030),(u+.124,v+.030),(u+.124,v+.0005),(u+.0006,v+.0005)],(0,-1,0))

def blind(r,width=1.79,h=2.21,cloth=Canvas):
    a,d=r.fixed,r.close
    a.box(4,Oak,(0,0,h+.115),(width+.22,.098,.079))
    for end in (-1,1):
        d.box(9,iron,(end*width*.48,.062,h+.117),(.058,.207,.049))
        for u in range(8):
            l=end*(width/2-.049*u)
            k=end*(width/2-.049*(u+1))
            y=(u%2)*.07
            d.face(23,cloth,[(l,y-.119,0),(k,-y-.049,.008),(k,-y-.061,h),(l,y-.109,h)],normal=(0,-1,0))
