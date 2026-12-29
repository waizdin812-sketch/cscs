"""The grade-separated B1 bus link above the north districts.
Positive Y faces the kerb in each direction. Stairs and lift meet the same
landing. The binary survey is also the route followed by the moving wheels.
"""
import struct
from citywork import *
from coach import models,parked,BAY
from region import crc,writeint,smooth
from shopfit import fixtures,stools
from rolling import BRUSH,SEA

LINE_Y=355.4
LEVEL=21.24
LANE=2.094
KERB=1.446
HEIGHT=.319
WEST,EAST=1915.,2387.
R=12.
STOPS=[(1958.,6.248,'中央车站'),(2102.,8.284,'客运中心'),(2190.,8.377,'滨河路'),(2344.,8.524,'新港街')]
INK='#145555'
PALE=(.731,.719,.627)

def bend(x):
    return LANE+(R-LANE)*smooth((35.-min(x-WEST,EAST-x))/35.)

class Service:
    def __init__(self,p):
        points=[];stops=[];self.shaft=[]
        for sign in (1,-1):
            right=sign==1
            end=EAST if right else WEST
            order=STOPS if right else STOPS[::-1]
            for x in np.arange(WEST,EAST+.5)[::sign]:
                y=LINE_Y+sign*bend(x)
                for u,z,name in order:
                    if abs(x-u)<.01:
                        stops.append(len(points))
                        origin=Local(p,(x,y,z),0. if right else pi)
                        self.shaft.append((name,origin.sub(4.727,5.284),origin.sub(0,0,LEVEL-z)))
                points.append([x,y])
            for a in np.arange(1,48)*(pi/48):
                points.append([end+sign*R*sin(a),LINE_Y+sign*R*cos(a)])
        pts=np.asarray(points[stops[0]:]+points[:stops[0]+1])
        self.stops=np.int32(stops)-stops[0]
        self.points=np.c_[pts,np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]]
        assert len(self.stops)==8 and np.linalg.norm(pts[-1]-pts[0])<1.e-6
        arm=pts[1:]-pts[:-1];v=arm/np.linalg.norm(arm,axis=1,keepdims=True)
        radius=np.linalg.norm(arm,axis=1)/np.maximum(1.e-5,np.linalg.norm(v-np.roll(v,1,0),axis=1))
        p.stats.update(bus_stops=len(STOPS),bus_metres=round(self.points[-1,2],2),bus_min_radius=round(float(radius.min()),2))
        assert np.min(radius)>10.,np.min(radius)
        for i,(_,_,s) in enumerate(self.shaft):
            j=self.stops[i]
            for k in range(-7,8):assert np.linalg.norm(pts[(j+k)%(len(pts)-1)]-s.xy(k,0))<1.e-5
    def save(self,p,survey):
        data=[writeint(len(self.stops),len(self.points)),struct.pack('<fff',LEVEL,0.,0.)]
        with (p.out.parent/'bus.tsv').open('w') as f:
            for j,(label,access,stop) in enumerate(self.shaft):
                encoded=label.encode('utf-8')
                data.append(struct.pack('<i4f48s',int(self.stops[j]),*access.origin,access.angle,encoded))
                print(j+1,label,*np.round(access.origin,3),*np.round(stop.origin,3),round(stop.angle*180/pi),round(self.points[self.stops[j],-1],2),sep='\t',file=f)
        data.append(np.ascontiguousarray(self.points,'<f4').tobytes())
        pack=b''.join(data)
        (p.out/'Buses.rdg').write_bytes(struct.pack('<iII',16003,survey,crc(pack))+pack)

def support(s,width,level):
    g,b=Mesh(),Mesh()
    base=float(height(s.scene.h,s.origin[None,:2])[0])-level
    assert base< -3,(s.origin,base)
    box(g,0,STONE,0,0,base,2.471,2.897,1.771)
    box(g,0,TILE,0,0,base*.5-1.228,1.769,1.804,-base-.742)
    cap(g,0,STONE,0,0,-2.664,2.439,width-.217,.892)
    for a in (-1,1):
        cap(g,0,STONE,0,a*(width*.314),-1.846,.802,.718,.467)
        box(b,9,IRON,0,a*(width*.314),-1.365,1.284,.944,.122)
        g.beam(0,TILE,(0,0,-4.183),(0,a*(width*.35),-2.354),1.695,.569,(1,0,0))
        for j in range(4):
            box(b,59,YELLOW if j%2 else BLACK,0,a*.917,base+.974+j*.236,1.728,.046,.241)
        tube(b,9,ASH,(-.933,a*.827,base),(-.933,a*.827,-2.367),.083,8)
    s.put(g,solid=True);s.put(b,1)
    footprint(s,0,0,2.437,2.936,0,None,1)
    s.scene.stats['bus_piers']+=1

def fence(g,b,x1,x2,y,z=0.,paint=SEA):
    n=max(2,round(abs(x2-x1)/2.23))
    cap(g,0,CURB,(x1+x2)/2,y,z,abs(x2-x1)+.072,.248,.237)
    for h in (.439,1.161):box(g,9,paint,(x1+x2)/2,y,z+h,abs(x2-x1),.082,.084)
    for x in np.linspace(x1,x2,n+1):cap(g,20,paint,x,y,z+.201,.078,.115,1.017)
    for x in np.linspace(x1,x2,n*12+1):box(b,9,ZINC,x,y,z+.681,.03,.028,.864)

def causeway(p):
    # Continuous hollow concrete beams and bearings. Leave roads and the
    # police route at ground level completely clear of piers.
    for i,(x,w) in enumerate(((1915,23.),(1940,8.),(1976,8.),(1990,8.),(2049,8.),
            (2080,8.),(2105,8.),(2130,8.),(2150,8.),(2181,8.),(2203,8.),(2218,8.),
            (2237,8.),(2269,8.),(2299,8.),(2324,8.),(2344,8.),(2367,15.),(2387,23.))):
        s=Local(p,(x,LINE_Y,LEVEL),0.)
        support(s,w,LEVEL)
    # One long through-truss clears the houses on both sides of Anping St.
    bridge=Local(p,(2019.5,LINE_Y,LEVEL),0.)
    g=Mesh()
    for a in (-1,1):
        y=a*4.614
        for z in (-.534,5.721):box(g,20,SEA,0,y,z,59.41,.428,.491)
        for j in range(11):
            x=-29.5+5.9*j
            cap(g,20,SEA,x,y,-1.11,.309,.395,6.867)
            if j<10:
                g.beam(20,SEA,(x,y,.122 if j%2 else 5.677),(x+5.9,y,5.677 if j%2 else .122),.259,.345)
            if a==1:
                box(g,20,SEA,x,0,5.673,.295,9.54,.396)
                box(g,20,SEA,x,0,-1.152,.393,9.34,.284)
    bridge.put(g,11)
    # End turning decks narrow into the two-lane running section.
    joints={WEST,EAST,1950.,2352.}
    for x,_,_ in STOPS:joints.update((x-7.79,x+7.79))
    xs=sorted(set(np.arange(1950.,2352.,18.)).union(np.arange(WEST,1951.,3.),
        np.arange(2352.,EAST,3.),joints))
    for j,(x,u) in enumerate(zip(xs,xs[1:])):
        if u-x<.002:continue
        t=(x+u)*.5;s=Local(p,(t,LINE_Y,LEVEL),0.)
        g,b,f=Mesh(),Mesh(),Mesh()
        half=(u-x)*.5
        span=bend(t)+2.345
        at_stop=any(abs(t-v)<7.789 for v,*_ in STOPS)
        def row(a,d,z):
            return (a-t,d,z)
        def slice_(a,r,z):return row(a,(bend(a)+abs(r))*np.sign(r),z)
        # A common central plate joins the two moving lanes all the way
        # through the flared turns.
        def edge(a):return bend(a)+(1.426 if at_stop else 2.348)
        w0=edge(x);w1=edge(u)
        for z,m,c in ((0,8,ASPHALT),(-.443,0,STONE)):
            g.face(m,c,[row(x,-w0,z),row(u,-w1,z),row(u,w1,z),row(x,w0,z)],normal=(0,0,-1 if z else 1))
        for a in (-1,1):
            g.face(0,TILE,[row(x,a*w0,0),row(u,a*w1,0),row(u,a*w1,-.445),row(x,a*w0,-.445)],normal=(0,a,0))
            g.beam(0,STONE,slice_(x,a*.086,-.846),slice_(u,a*.086,-.846),1.38,.89)
            g.beam(0,TILE,slice_(x,a*.09,-1.254),slice_(u,a*.09,-1.254),2.051,.177)
            if not at_stop:
                g.beam(0,CURB,slice_(x,a*2.174,.266),slice_(u,a*2.174,.266),.297,.556)
                g.beam(20,SEA,slice_(x,a*2.183,.871),slice_(u,a*2.183,.871),.089,.091)
                for k in np.linspace(x,u,max(2,int((u-x)/2.87)+1)):
                    box(f,9,IRON,*slice_(k,a*2.183,.652),.084,.084,.485)
            for dy,tone in ((1.189,MILK),(-1.423,YELLOW)):
                q=(x,u)
                def guide(k,d):return row(k,(bend(k)+dy+d)*a,.013)
                b.face(59,tone,[guide(x,-.054),guide(u,-.054),guide(u,.054),guide(x,.054)],normal=(0,0,1))
        s.put(g,10,True);s.put(b,1);s.put(f,3)
        footprint(s,0,0.,u-x+.091,span*2+.748,None,None,1)
    for end,turn in ((EAST,0.),(WEST,pi)):
        s=Local(p,(end,LINE_Y,LEVEL),turn)
        g,b=Mesh(),Mesh()
        for k in range(32):
            a=pi*k/32.;v=pi*(k+1)/32.
            def pt(t,r,h=0.):return (r*sin(t),r*cos(t),h)
            for z in (0,-.443):
                g.face(0 if z else 8,STONE if z else ASPHALT,[(0,0,z),pt(a,R+2.35,z),pt(v,R+2.35,z)],normal=(0,0,-1 if z else 1))
            g.beam(0,TILE,pt(a,R+2.19,.071),pt(v,R+2.19,.071),.31,1.09,(0,0,1))
            g.beam(20,SEA,pt(a,R+2.19,.863),pt(v,R+2.19,.863),.074,.094,(0,0,1))
            g.beam(9,IRON,pt(a,R+2.19,.544),pt(a,R+2.19,.923),.094,.094)
            for r,c in ((R+1.189,MILK),(R-1.423,YELLOW)):
                b.face(59,c,[pt(a,r-.054,.014),pt(v,r-.054,.014),pt(v,r+.054,.014),pt(a,r+.054,.014)],normal=(0,0,1))
            g.beam(0,STONE,pt(a,R,-.846),pt(v,R,-.846),1.463,.851,(0,0,1))
        s.put(g,10,True);s.put(b,1)
        footprint(s,7.25,0,14.67,29.72,None,None,1)
        support(s.sub(8.791,0.),15.13,LEVEL)

def stair_tower(base,top):
    # Accessible elevator and a 1.63 m clear return stair. Four paired flights
    # are fitted to the local surveyed ground height (different at each stop).
    g,f,b=Mesh(),Mesh(),Mesh()
    span=top-base.origin[2]
    inc=span/4
    step=inc/24.
    run=3.56
    for level in range(4):
        h=inc*level
        cap(g,0,TILE,0,run+.88,h+inc*.5-.217,3.763,1.797,.217)
        cap(g,22,TILE,0,-.826,h+inc-.212,3.752,1.652,.212)
        for a in (-1,1):
            x=a*.916
            start=0. if a<0 else run
            bottom=h+(inc*.5 if a>0 else 0.)
            for j in range(12):
                y=start-a*(j+.5)*run/12.
                cap(g,22,TILE,x,y,bottom+(j+1)*step-.221,1.772,run/12+.002,.221)
                box(b,59,IRON,x,y+a*.126,bottom+(j+1)*step+.006,1.718,.036,.011)
            for edge in (-1,1):
                u=x+edge*.851
                g.beam(20,BRUSH,(u,start,bottom+1.027),(u,start-a*run,bottom+1.027+inc*.5),.062,.061,(1,0,0))
                g.beam(0,STONE,(u,start,bottom-.167),(u,start-a*run,bottom-.167+inc*.5),.113,.211,(1,0,0))
                for j in range(6):
                    y=start-a*(2*j+.51)*run/12.
                    box(b,20,SEA,u,y,bottom+(j*2+1)*step+.458,.038,.042,.904)
        if level!=3:
            fence(g,b,-1.899,1.91,-1.578,h+inc)
    for a in (-1,1):
        for y in (-1.633,5.379):
            cap(g,0,TILE,a*1.911,y,-.087,.264,.264,span+2.898)
        cap(g,19,GLASS,a*1.946,1.895,.311,.036,6.881,span+2.44)
        for j in range(7):
            cap(f,20,SEA,a*1.921,-1.142+j,0,.068,.076,span+2.68)
        for j in range(10):box(f,20,BRUSH,a*1.943,1.864,.349+inc*.5*j,.112,7.094,.104)
        box(f,9,IRON,a*1.946,1.924,span+2.297,.146,7.343,.261)
    cap(g,19,GLASS,0,5.422,.314,3.808,.031,span+2.418)
    cap(g,0,TILE,0,5.36,0.,3.887,.189,.911)
    for j in range(5):cap(f,20,SEA,-1.683+j*.837,5.411,.126,.088,.131,span+2.504)
    for j in range(9):
        box(f,9,SEA,0,5.42,.311+j*inc*.5,3.872,.148,.123)
        if j%2:
            box(f,67,LAMP,.03,5.22,1.992+j*inc*.5,1.546,.198,.089)
    cap(g,0,STONE,0,2.062,span+2.58,4.297,7.286,.244)
    cap(f,9,SEA,0,2.062,span+2.613,4.482,7.421,.184)
    base.put(g,10,True);base.put(f,1);base.put(b,3)
    footprint(base,0,1.865,4.167,7.154,0,1,1)
    footprint(base,-.9,-.68,1.591,3.94,4)
    named(base.sub(0,-1.717,2.663),'B1   上站台',3.314,.413,INK,style='plain')

def hoist(s,delta):
    g,b=Mesh(),Mesh()
    # Shaft front sits 1.14 m in front of a waiting rider, on both levels.
    cap(g,0,TILE,0,2.471,-.068,2.573,2.531,delta+3.342)
    for a in (-1,1):
        box(b,20,SEA,a*1.289,2.449,delta*.5+1.507,.164,2.738,delta+3.327)
        for k in range(12):
            box(b,20,IRON,a*1.387,2.438,1.134+k*1.043,.081,1.876,.122)
    for z in (0.,delta):
        box(b,9,IRON,0,1.177,z+1.221,2.047,.125,2.48)
        for a in (-1,1):
            box(b,20,BRUSH,a*.458,1.098,z+1.183,.896,.09,2.36)
            box(b,20,ZINC,a*.922,1.069,z+1.19,.088,.079,2.376)
        box(b,9,IRON,1.132,1.113,z+1.178,.204,.122,.37)
        tube(b,12,LAMP,(1.132,1.026,z+1.172),(1.132,1.07,z+1.172),.047,8)
        named(s.sub(0.,1.062,z+2.609),'电梯   /   LIFT',1.876,.323,INK,style='plain')
    s.put(g,solid=True);s.put(b,1)
    footprint(s,0,2.534,2.892,2.605,0,1,1)

def shelter(bottom,s,title,next_label):
    surface=s.sub(0,0,HEIGHT)
    access=bottom.sub(-4.727,-5.284)
    g,b,f=Mesh(),Mesh(),Mesh()
    cap(g,0,STONE,0,4.009,-.566,15.591,5.147,.529)
    cap(g,52,PALE,0,4.009,-.038,15.593,5.147,.038)
    box(f,59,YELLOW,0,1.57,.009,15.533,.176,.014)
    for x in np.arange(-7.611,7.8,.334):
        box(b,59,GOLD,x,1.933,.013,.311,.313,.018)
        for y in (1.824,1.908,2.012):box(b,59,YELLOW,x,y,.029,.296,.037,.024)
    for a in (-1,1):
        # Guard the stop with two matching door apertures only.
        for j in range(3):
            y=2.192+j*1.927
            cap(g,20,SEA,a*7.664,y,.012,.133,.146,2.812)
        cap(g,19,GLASS,a*7.688,3.961,.231,.028,4.741,2.418)
        box(g,0,STONE,a*7.691,3.991,.151,.249,4.997,.314)
        for h in (.693,1.176,2.716):box(g,20,SEA,a*7.677,3.948,h,.116,4.841,.089)
        for h in (.386,1.367):box(f,20,SEA,a*7.655,3.969,h,.104,4.781,.048)
    for x1,x2 in ((-7.773,BAY[1]-.769),(BAY[1]+.769,BAY[0]-.769),(BAY[0]+.769,7.773)):
        fence(g,b,x1,x2,1.533,0.,SEA)
    for x1,x2 in ((-7.766,-5.596),(-1.78,3.395),(6.096,7.766)):
        fence(g,b,x1,x2,6.393,0.,SEA)
        cap(g,19,GLASS,(x1+x2)/2,6.455,.511,x2-x1,.027,2.287)
    for x in (-7.664,-1.815,3.291,7.641):
        cap(g,20,SEA,x,6.417,0,.141,.208,2.889)
        f.beam(9,ZINC,(x,6.411,2.146),(x,3.247,2.927),.116,.153,(1,0,0))
        box(f,9,SEA,x,3.945,2.898,.159,5.693,.183)
    # Glazed canopy roof, fascia, waiting benches and passenger information.
    cap(g,55,PALE,0,3.843,2.978,16.101,5.767,.164)
    for y in (1.041,6.711):box(f,20,SEA,0,y,2.949,16.213,.193,.384)
    for x in (-4.71,0.,4.71):box(f,66,LAMP,x,3.1,2.938,3.173,.242,.069)
    for x in (-6.484,.011,1.896):
        for k in range(-1,2):
            u=x+k*.519
            box(g,59,SEA,u,5.838,.447,.484,.483,.099)
            box(g,20,BRUSH,u,5.897,.229,.077,.068,.461)
            g.beam(59,SEA,(u,6.036,.401),(u,6.139,.941),.478,.064,(1,0,0))
    named(surface.sub(.694,6.194,1.929),'B1     '+title,3.62,.781,INK,second='下一站    /    '+next_label)
    named(surface.sub(-.287,1.131,2.573),'B1   '+title+'     /     '+next_label+' 方向',5.673,.513,INK,style='plain',back=True)
    surface.put(g,solid=True);surface.put(b,3);surface.put(f,1)
    stair_tower(access.sub(-3.692,6.594),surface.origin[2])
    hoist(bottom,surface.origin[2]-bottom.origin[2])
    named(access.sub(4.677,6.256,3.843),'B1   '+title,3.037,.677,INK,second='开往   '+next_label)
    s.scene.stats['bus_landings']+=1

def square(p,x,h,key):
    s=Local(p,(x,LINE_Y,h),0.)
    terrace(s,-9.75,9.75,-15.72,15.72,fade=4.762,drop=.18)
    g=Mesh()
    cap(g,52,CURB,0,0,-2.773,20.063,31.908,2.773)
    s.put(g,solid=True);footprint(s,0,0,20.672,32.513,4,0,1)
    for a in (-1,1):
        lamp(s.sub(a*8.422,13.229,.01),1,1.084)
        lamp(s.sub(a*8.422,-13.228,.01),1,1.084)
        for j in (-1,1):
            binbox(s.sub(a*8.392,j*4.215,.009))
            bollard(s.sub(a*9.413,j*5.978,.014))
        pit(s.sub(a*8.679,-6.496,.02),key,5.874)
    if key==0:
        grade_strip(s.sub(-2.417,-15.876,.001,pi),46.286,6.62,7,CURB)
        grade_strip(s.sub(-9.902,2.51,0,pi/2),45.629,4.073,52,CURB)
    if key==2:
        grade_strip(s.sub(-9.966,.074,0.,pi/2),14.33,4.94,52,CURB)
    if key==3:
        grade_strip(s.sub(0,-15.857,0.,pi),37.819,5.316,7,CURB)
        grade_strip(s.sub(-9.961,.02,0.,pi/2),14.426,4.838,52,CURB)
    p.destination('B1 '+STOPS[key][2]+'站',s,0.,-7.726,.081)

def corridor(p):
    models(p)
    p.coach=Service(p)
    for i,(x,z,_) in enumerate(STOPS):square(p,x,z,i)
    causeway(p)
    p.transit_finish=True
    for i,(name,s,q) in enumerate(p.coach.shaft):
        shelter(s,q,name,p.coach.shaft[(i+1)%8][0])
    p.transit_finish=False

