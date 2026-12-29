"""Cape power station. Fictional skyline, visitors' hall and service courts."""
from interchange import *
from functools import lru_cache
import yards,wirework,freight,logistics,hangars,porttown,valley
from southpass import PLANT
from porttown import trace

MARBLE=(.614,.643,.631)
BAND=(.553,.097,.047)
PEARL=(.751,.742,.694)
POND=(.077,.15,.151)
STEEL=(.287,.312,.314)
PEACOCK=(.053,.237,.31)
BALTIC=(.041,.113,.153)
BUFF=(.472,.378,.214)
CHALK=(.682,.658,.574)
NAVY='#18384d'

def cylinder(g,m,c,r,z,h,n=48):
    tube(g,m,c,(0.,0.,z),(0.,0.,z+h),r,n)

def profile(g,m,c,levels,n=52,reverse=False):
    # Continous longitudinal UVs and averaged normals on curved concrete.
    ix=g.start(m)
    for j in range(n):
        a=2*pi*j/n
        def pos(u,r,z):
            return (r*cos(u),r*sin(u),z)
        for i,((r,h),(r1,h1))in enumerate(zip(levels,levels[1:])):
            b=2*pi*(j+1)/n
            u=np.array([pos(a,r,h),pos(b,r,h),pos(b,r1,h1),pos(a,r1,h1)])
            arc=(r+r1)*pi/n
            tex=np.array([(j*arc,h),((j+1)*arc,h),((j+1)*arc,h1),(j*arc,h1)])
            tone=tuple(v*(1.+.036*sin(j*1.891+i*.36)+.042*cos(j*.533))for v in c)
            if reverse:u=u[::-1];tex=tex[::-1]
            g.face(m,tone,u,tex)
    g.curve(m,ix,.91)

def gallery(g,b,r,z,n,walkway=1.07):
    for i in range(n):
        def at(j,x,h):
            return ((r+x)*cos(j*pi*2./n),(r+x)*sin(j*pi*2./n),h+z)
        g.face(68,BRUSH,[at(i,-.061,.0),at(i,walkway,.0),at(i+1,walkway,.0),at(i+1,-.061,.0)],normal=(0,0,1))
        g.beam(68,STEEL,at(i,walkway,-.071),at(i+1,walkway,-.071),.158,.147,(0,0,1))
        for q in (1.121,.513):
            b.beam(69,AMBER,at(i,walkway,q),at(i+1,walkway,q),.057,.051,(0,0,1))
        b.beam(68,IRON,at(i,walkway,0.),at(i,walkway,1.143),.049,.061)
        if i%2==0:
            g.beam(68,STEEL,at(i,-.063,-1.058),at(i,walkway,-.074),.119,.138,(0,0,1))

@lru_cache(maxsize=1)
def cooling():
    # Two-piece silhouette. The upper rim stays on screen from the pass.
    g,sky,b,f=Mesh(),Mesh(),Mesh(),Mesh()
    def radius(h):return 12.723*np.sqrt(1.+((h-58.351)/34.622)**2)
    def pt(i,r,z):return (r*cos(i*pi/24.),r*sin(i*pi/24.),z)
    h1=6.727;top=75.377
    low=radius(h1);high=radius(top)
    levels=[(radius(h),h)for h in np.linspace(h1,top,26)]
    profile(sky,0,CHALK,levels,72)
    profile(sky,0,(.178,.184,.172),[(r-.421,h)for r,h in levels[::2]+levels[-1:]],48,True)
    profile(sky,0,MARBLE,[(high-.489,top-.34),(high+.637,top-.34),(high+.637,top+.336),
                           (high-.607,top+.336),(high-.607,top-.34)],72)
    profile(sky,0,TILE,[(low+.126,h1-.661),(low+.126,h1+.082),(low-.481,h1+.082)],72)
    cylinder(g,0,STONE,26.677,-1.332,2.601,72)
    cylinder(g,0,CHALK,26.998,1.26,.348,72)
    cylinder(g,68,POND,25.917,1.607,.022,72)
    for i in range(48):
        # Twin inclined feet are visible against the dark wet fill.
        q=pt(i,25.717,1.543)
        for side in (-1,1):
            r=pt(i+.51*side,low-.217,h1-.193)
            g.beam(0,TILE,q,r,.567,.53,(0,0,1))
        tube(g,0,STONE,q,pt(i,25.717,1.934),.658,9)
        u=pt(i,low-.773,1.614)
        v=pt(i+1,low-.773,1.614)
        b.face(55,(.106,.118,.118),[u,v,(*v[:2],h1),(*u[:2],h1)])
        if i%4==2:
            tube(sky,66,BAND,pt(i,high,top+.28),pt(i,high,top+.87),.217,8)
        if i%2==1:
            for j in range(3):
                z=h1+.624+16.324*j
                h=h1+.624+16.324*(j+1)
                q=pt(i,radius(z)+.147,z)
                v=pt(i,radius(h)+.14,h)
                mid=pt(i,radius((h+z)*.5)+.211,(h+z)*.5)
                b.beam(0,STONE,q,mid,.122,.074,(0,0,1))
                b.beam(0,STONE,mid,v,.122,.074,(0,0,1))
    for z in (8.7,27.31,42.51,52.112,64.141):
        r=radius(z)
        profile(b,0,STONE,[(r+.109,z-.053),(r+.067,z+.053)],72)
    for i in range(4):
        x,y,_=pt(12*i+2,26.941,.0)
        tube(g,68,STEEL,(x,y,1.592),(x,y,7.682),.411,12)
        b.beam(68,STEEL,(x,y,7.682),pt(12*i+2,low-.091,7.756),.744,.754,(0,0,1))
        for z in np.linspace(1.91,7.613,5):tube(f,68,BRUSH,(x,y,z),(x,y,z+.135),.503,10)
    gallery(sky,sky,high+.16,top+.056,64,.754)
    return g,sky,b,f

@lru_cache(maxsize=1)
def dome():
    g,b,sky,d=Mesh(),Mesh(),Mesh(),Mesh()
    r=15.262;h=24.273
    cylinder(g,0,TILE,r+.682,-1.16,2.272,56)
    cylinder(g,0,STONE,r+.223,1.107,3.64,56)
    profile(sky,51,MARBLE,[(r,4.56),(r,h+.016)],64)
    profile(sky,69,PEARL,[(r*cos(a),h+r*.744*sin(a))for a in np.linspace(0,pi*.4999,16)],64)
    for z in (5.063,17.89,21.418,h-.271):
        profile(b,68,STEEL,[(r+.079,z),(r+.079,z+.249)],64)
    for i in range(24):
        x=r*cos(i*pi/12.);y=r*sin(i*pi/12.)
        tube(b,68,STEEL,(x,y,4.562),(x,y,h+.021),.094,7)
        for j in range(4):
            f=lambda a:((r+.071)*cos(a)*cos(i*pi/12.),(r+.071)*cos(a)*sin(i*pi/12.),h+(r+.071)*.744*sin(a))
            tube(b,68,BRUSH,f(j*pi/8.),f((j+1)*pi/8.),.065,7)
    gallery(b,d,r,16.178,44,1.447)
    gallery(b,d,r,23.844,44,.953)
    cylinder(sky,68,BRUSH,.946,h+r*.726,.812,14)
    cylinder(sky,68,IRON,.117,h+r*.743,2.563,9)
    cylinder(sky,66,CORAL,.132,h+r*.743+2.461,.382,9)
    return g,sky,b,d

def towers(s):
    for k in range(2):
        for cx,cy,fn,r,h in [(-79.53,7.471+k*67.822,cooling,26.969,76.),
                               (24.171+k*52.673,76.28,dome,16.,35.)]:
            t=s.sub(cx,cy)
            g,sky,b,f=fn()
            t.put(g,10,True);t.put(sky,0);t.put(b,11);t.put(f,1)
            for i in range(-int(r),int(r)+1,2):
                width=2*np.sqrt(max(1.,r*r-i*i))+.981
                footprint(t,0.,i,width,2.027,0,1,1)
            if r<20.:
                # Continuous lower shell behind the visitor elevation.
                block=Mesh()
                cylinder(block,0,STONE,r-1.044,3.947,19.87,48)
                t.put(block,10,True)
                named(t.sub(.0,-15.442,10.972),f'南 岬    /    0{k+1}',4.92,1.319,NAVY,material=68,kind=11)
            else:
                named(t.sub(.0,-22.419,9.703),f'循 环 水   /   {k+1}',5.852,1.413,'#324440',material=68,kind=11)
    s.scene.stats['cooling_towers']+=2
    s.scene.stats['reactor_domes']+=2

@lru_cache(maxsize=2)
def alternator(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    cap(g,0,TILE,0,0,.0,5.362,10.631,1.393)
    c=(PEACOCK,BALTIC)[k]
    for i in (-1,1):
        cap(g,68,STEEL,1.499*i,.0,1.381,.815,10.45,.541)
    tube(g,69,c,(.0,-4.691,3.253),(.0,4.691,3.253),1.936,24)
    for i in range(8):
        y=-4.117+i*1.174
        tube(b,68,STEEL,(0.,y,3.253),(0.,y+.124,3.253),2.091,24)
        for j in range(9):
            x=1.988*cos(j*pi/8.);h=3.253+1.988*sin(j*pi/8.)
            tube(d,68,BRUSH,(x,y-.079,h),(x,y+.164,h),.069,6)
    for i in (-1,1):
        tube(b,68,STEEL,(.0,4.61*i,3.253),(.0,4.816*i,3.253),1.439,20)
        tube(b,68,BRUSH,(.0,4.711*i,3.253),(.0,5.553*i,3.253),.517,12)
        box(g,68,STEEL,i*2.696,.0,1.368,.81,11.611,.241)
        for j in range(7):
            cap(b,69,AMBER,i*3.024,(j-3)*1.756,1.477,.06,.067,1.141)
        for z in (1.943,2.614):
            box(b,69,AMBER,i*3.024,.0,z,.067,10.543,.057)
        for j in range(5):
            z=.219+j*.223
            y=-6.981+j*.311
            box(g,68,STEEL,i*2.482,y,z,.871,.332,.129)
    return g,b,d


def rigging(s):
    # A covered gallery spans the service lane above vehicle clearance.
    b,g=Mesh(),Mesh()
    for x in np.linspace(-30.347,30.347,6):
        for a in (-1,1):
            y=a*2.532
            cap(g,0,TILE,x,y,-.571,1.212,1.113,1.239)
            cap(g,68,PEACOCK,x,y,.571,.291,.326,7.516)
            box(b,68,BRUSH,x,y,.812,.573,.611,.371)
            g.beam(68,PEACOCK,(x,y,5.716),(x,.782*a,7.611),.271,.251,(1,0,0))
        box(g,68,BALTIC,x,0,7.713,.378,5.678,.487)
    for j in range(5):
        x=-30.347+j*12.1388
        for a in (-1,1):
            for z in (8.12,10.43):
                box(g,68,PEACOCK,x+6.0694,a*2.532,z,12.162,.187,.182)
            for k in range(4):
                y=2.531*a
                u=x+3.0347*k
                g.beam(68,STEEL,(u,y,8.08),(u+3.031,y,10.429),.126,.135)
                b.beam(68,STEEL,(u+3.031,y,8.08),(u,y,10.429),.095,.096)
        for k,c in enumerate((BRUSH,BALTIC,PEACOCK)):
            y=k*1.321-1.321
            tube(g,68,c,(x,y,8.62),(x+12.139,y,8.62),.524,14)
            tube(b,68,IRON,(x,y,8.62),(x+.141,y,8.62),.598,14)
    box(g,55,STEEL,0.,.0,10.467,61.132,5.511,.134)
    s.put(g,10,True);s.put(b,1)

def courtyard(s):
    hall=s.sub(54.918,-19.51)
    hangars.span(hall,74.647,48.31,16.91,4.11,BALTIC,MARBLE)
    g,b=Mesh(),Mesh()
    box(g,55,PEACOCK,.0,.0,13.43,74.731,.414,6.921)
    box(g,68,STEEL,.0,-.316,10.214,74.761,.419,.462)
    for j in (-1,1):
        for k in range(4):
            x=j*(6.661+8.483*k)
            cap(g,68,BALTIC,x,.0,.0,.724,.639,10.414)
            cap(g,0,STONE,x,.0,.0,1.068,1.076,1.869)
            for h in (.411,1.117):box(b,69,GOLD,x,.0,h,1.097,1.103,.328)
            for m in range(3):box(b,69,IRON,x,-.344,14.14+.33*m,5.611,.052,.161)
            box(b,66,GLINT,x,-.334,10.806,1.687,.252,.344)
        cap(g,55,MARBLE,j*34.329,0.,.0,5.902,.342,10.)
    named(hall.sub(.0,-.339,12.655),'南 岬 核 电 站     /     主 厂 房',26.6,3.239,NAVY,
           second='SOUTH CAPE    •    GENERATING STATION',style='transit',kind=11,material=68)
    for j,x in enumerate((-26.31,-9.31,9.31,26.31)):
        for k in range(2):
            t=hall.sub(x,13.764+17.94*k,.063)
            a,m,d=alternator(j%2)
            t.put(a,10,True);t.put(m,11);t.put(d,1)
            footprint(t,.0,.0,6.654,14.7,0)
            for a in (-1,1):
                box(b,69,AMBER,x+3.519*a,13.724+17.94*k,.065,.123,15.723,.013)
            spot(t,4.671,2.34,152.,5+(j+k)%2,.026,ALL,TALK)
            hangars.tools(t.sub(4.53,4.03,.031),PEACOCK)
    # Maintenance gantry, side rails and short, unloaded chain fall.
    for j in (-1,1):
        box(g,68,STEEL,34.4*j,24.,12.413,.751,48.,.928)
        box(g,69,GOLD,0.,23.623+1.775*j,13.473,69.241,.923,1.163)
        box(b,68,IRON,0.,23.623+1.775*j,12.91,69.281,1.023,.074)
    box(g,68,STEEL,14.7,23.623,13.791,5.678,5.631,1.361)
    for j in range(3):
        tube(b,68,IRON,(14.51+j*.172,23.623,8.31),(14.51+j*.172,23.623,13.362),.039,7)
    box(b,69,GOLD,14.694,23.623,8.46,.839,.418,.938)
    hall.put(g,10,True);hall.put(b,1)
    for x in (-17.387,.0,17.388):
        walk(hall,x,5.311,x,41.134,.061,6 if x else 5,ALL)
    trace(hall,'power_door',[(0.,-9.37,.094),(0.,.413,.074),(0.,43.32,.067)])
    trace(hall,'power_aisle',[(-31.063,3.717,.064),(31.232,3.717,.066)])
    yards.post(hall.sub(-9.938,-4.276,.068),'厂 房   /   01','TURBINE HALL',NAVY)

@lru_cache(maxsize=2)
def pylon(k):
    g,b=Mesh(),Mesh()
    def vertex(i,j,n):return np.array([i*(3.214-.527*n),j*(3.214-.483*n),n*4.631+.51])
    for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        cap(g,0,TILE,i*3.214,j*3.214,-2.73,1.41,1.42,3.231)
        for n in range(5):
            p,q,r,t=vertex(i,j,n),vertex(i,j,n+1),vertex(-j,i,n),vertex(-j,i,n+1)
            g.beam(68,STEEL,p,q,.211,.197)
            for a,c in ((p,t),(r,q),(q,t)):g.beam(68,BRUSH,a,c,.093,.081,(0,0,1))
        g.beam(68,STEEL,vertex(i,j,5),(i*.223,j*.237,28.46),.157,.169)
    for i in (-1,1):
        for j,(w,z)in enumerate(((6.494,17.431),(5.617,21.762),(4.862,25.413))):
            box(g,68,BRUSH,i*w*.5,.0,z,w,.413,.247)
            g.beam(68,STEEL,(i*w,.0,z),(i*.714,.0,z+2.292),.174,.163)
            x=(w-.316)*i
            tube(g,68,BALTIC,(x,0.,z-1.581),(x,0.,z),.112,8)
            for m in range(6):
                h=z-.316-m*.183
                tube(b,22,PEARL,(x,.0,h-.057),(x,.0,h+.041),.251,10,.17)
    return g,b

def cables(s,count,interval):
    g,b=pylon(0)
    for j in range(count):
        t=s.sub(.0,interval*j)
        t.put(g,11);t.put(b,1)
        for a in (-1,1):
            for i in (-1,1):footprint(t,a*3.214,i*3.214,1.692,1.692,0)
        if j+1==count:continue
        d=Mesh()
        for a in (-1,1):
            for x,z in [(6.178,15.85),(5.301,20.181),(4.546,23.832)]:
                def pt(v):return (x*a,interval*v,z-6.768*v*(1-v))
                for k in range(14):d.beam(68,IRON,pt(k/14.),pt((k+1)/14.),.041,.043,(1,0,0))
        t.put(d,11)

def facility(p):
    s=Local(p,PLANT,0.)
    # Set the public approach and two pedestrian exits first. This old
    # survey is water, so all outside lanes and inspection walks must be explicit.
    for y,lo,hi in [(-95.,-117.,117.),(-38.,-117.,117.),(40.,-119.,117.),(110.,-119.,117.)]:
        t=s.sub((lo+hi)*.5,y,.0)
        valley.alley(t,hi-lo,8.317,.034,(-117.,-38.,0.,117.),True,y!=110.)
    for x in (-117.,-38.,.0,117.):
        v=-127.139 if not x else -96.318
        u=110.242
        t=s.sub(x,(u+v)*.5,.0,pi*.5)
        valley.alley(t,u-v,10.374 if not x else 7.843,.049,
                     tuple(y-(u+v)*.5 for y in (-95.,-38.,40.,110.)),True,True)
    for x,y,w,d in [(-78.61,-67.187,63.052,41.621),(-79.,38.836,61.407,141.413),
                     (58.357,-64.23,99.148,45.076),(54.717,.913,91.53,72.846),(58.,75.,99.634,57.411)]:
        yards.jointed(s,x,y,w,d,60,yards.CONCRETE,.017,4.918)
    gate=s.sub(.0,-114.597,.053)
    wirework.run(s,[(-7.634,-114.731),(-126.179,-114.731),(-126.179,120.144),
                    (126.137,120.144),(126.137,-114.731),(7.634,-114.731)])
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        t=gate.sub(a*6.014,.221,.0,pi if a<0 else 0.)
        wirework.booth(t)
        wirework.reader(gate.sub(a*3.636,-.632),a<0,True)
        footprint(gate,a*5.673,0.,4.746,6.472,0)
        cap(g,0,TILE,a*7.812,.0,-.751,.944,.827,7.161)
        cap(g,68,BALTIC,a*7.812,.0,6.34,1.211,1.743,.741)
        box(b,66,GLINT,3.82*a,.0,5.676,2.213,.171,.274)
        for i in range(8):
            t=gate.sub(a*(14.561+i*14.546),7.336,.021)
            pit(t,i%3,6.874+.32*(8-i))
        spot(gate,a*4.946,-2.246,-93.,9 if a==1 else 10,.017,ALL)
    box(g,68,BALTIC,0.,0.,6.412,19.533,4.871,1.073)
    box(g,68,PEACOCK,0.,.0,7.006,20.211,4.927,.236)
    gate.put(g,10,True);gate.put(b,11)
    named(gate.sub(.0,-2.478,6.41),'南 岬 核 电 站',14.91,1.241,NAVY,material=68,kind=11)
    trace(s,'power_front',[(.0,-127.11,.089),(.0,-96.,.078),(.0,106.38,.093)])
    trace(s,'power_court',[(-108.31,-38.,.094),(114.573,-38.,.091)])
    towers(s)
    courtyard(s)
    rigging(s.sub(-23.14,14.473))
    cables(s.sub(-19.21,-77.724,.0),3,26.873)
    hangars.depot(s.sub(-79.,-78.11),'设 备 养 护',('一','二','三','四','五','六'),2,24.637,8.437,(1,-1,1,0,-1,2),(1,))
    porttown.tall(s.sub(.0,.0,.012),[(30.691,-74.713,29.861,('南岬 · 能源展馆','lobby',3,4,2)),
        (64.343,-74.313,22.749,('职 工 食 堂','diner',2,3,1))],85)
    for x in (-55.,-102.):
        for i in range(3):
            freight.pallet(s.sub(x-1.427*i,-49.36,.024),i)
    for k in range(3):
        logistics.generator(s.sub(89.139,-80.427+8.615*k,.035,pi*.5),k)
    for i in range(2):
        yards.parking(s.sub(46.216,-54.85+i*7.011,.031,pi if i==1 else 0.),21,5.361,2.754,2605+i,.39,.021)
        yards.planter(s.sub(29.114+34.169*i,-81.681,.023),18.37,1+i)
        for j in range(5):
            t=s.sub(13.687+18.637*j,-85.748,.026)
            if not i:lamp(t,1,1.34)
            else:spot(t,2.638,.343,-60.,5+j%2,.067,DAILY)
    for i in range(3):
        walk(s,-5.711,-86.+49.23*i,-5.711,-56.+49.23*i,.097,6 if i else 9,ALL)
        spot(s,-35.631,57.+17.53*i,-173.,5+i%2,.069,ALL)
    for i in range(4):
        t=s.sub(106.247,-22.361+17.772*i,.017)
        freight.container(t,(i+2)%6,17+i)
    p.destination('南岬核电站',s,.0,-109.,.089)
    p.destination('南岬能源展馆',s,30.691,-75.741,.068)
    p.stats['power_sites']+=1

