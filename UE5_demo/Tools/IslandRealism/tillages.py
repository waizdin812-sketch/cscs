"""Rong River farm. A gravity ditch, planted furrows and orange trees
share a service track with the village glasshouses and seed depot."""
from workshed import *
import byre,marine

EARTH=(.147,.079,.031)
SILT=(.213,.134,.071)
CHARTREUSE=(.179,.351,.068)
SKIN=(.561,.238,.023)
PEEL=(.72,.105,.016)
WATER=(.049,.139,.108)
RICE=(.441,.343,.098)
STEM=(.057,.153,.033)
STRAW=(.607,.473,.219)
DEW=(.241,.393,.374)
SHADE=(.136,.216,.209)
LEAD=(.312,.376,.331)
CLAYRED=(.281,.114,.053)
MESH=(.408,.489,.453)

@lru_cache(maxsize=12)
def cabbage(k):
    d=Mesh()
    rng=np.random.default_rng(164991+k)
    # Curl each outer leaf away from the heart. Its lighter central
    # rib and the two halves share a crease and an irregular wavy tip.
    for i in range(14):
        angle=2.4*i+rng.uniform(-.19,.17)
        x,y=cos(angle),sin(angle)
        a=np.array([x,y,.0]);b=np.array([-y,x,.0])
        size=(.84+rng.uniform(-.11,.11))*((14-i)/14)**.39
        shade=tint(CHARTREUSE if k%3==0 else STEM,.811+i*.044+rng.random()*.211)
        pts=[]
        for j,(r,z,w) in enumerate(((0.,.0,.014),(.11,.093,.091),(.232,.149,.124),(.361,.102,.094),(.398,.053,.012))):
            v=a*r*size+[0.,0.,z+i*.014*j*.25]
            pts.append((v-b*w*size+[.0,.0,.018*sin(i+j*1.66)],v+[.0,.0,-.016],v+b*w*size+[.0,.0,.026*cos(i+j*1.104)]))
        for j in range(4):
            f,l,r=pts[j];u,v,w=pts[j+1]
            for q in ([f,u,v,l],[l,v,w,r]):
                d.face(34,shade,q)
                d.face(34,tint(shade,.762),q[::-1])
            if i<6:
                d.beam(34,tint(shade,1.339),l,v,.008,.007,(x,y,.0))
    return d

@lru_cache(maxsize=9)
def vine(k):
    b,d=Mesh(),Mesh()
    rng=np.random.default_rng(16871+k)
    h=1.371+.161*sin(k*1.743)
    tube(b,4,TEAK,(.0,.0,.0),(.071,.011,h+.176),.017,6)
    for j in range(9):
        a=2.421*j+.35*k
        u,v=cos(a),sin(a)
        center=np.array([.034,.041,.116+j*.131])
        tip=center+(.297*u,.297*v,.183)
        tube(d,34,STEM,center,tip,.009,5,.004)
        for i in range(5):
            angle=a+(.73 if i%2 else -.73)*(1.-.187*i)
            unit=np.array([cos(angle),sin(angle),-.174]);side=np.array([-sin(angle),cos(angle),.019])
            s=center+(tip-center)*(.141+.171*i)
            m=s+unit*.099
            q=[s,m+side*.047,m+unit*.117-[.0,.0,.042],m-side*.044]
            d.face(34,tint(STEM,.79+.41*rng.random()),q)
            d.face(34,CHARTREUSE,q[::-1])
        if j%2:continue
        for r in range(3):
            root=center+[u*.14+r*.041,v*.139-r*.053,.001-.038*r]
            tone=(PEEL,SKIN,CHARTREUSE,PEEL)[(r+j+k)%4]
            produce.spindle(d,69,tone,*root,.049,.092,[(0.,.25),(.211,.817),(.51,1.),(.856,.882),(1.,.28)],7)
            tube(d,34,STEM,root+(.0,.0,.088),center+(.138*u,.136*v,.104),.006,5)
    return b,d

@lru_cache(maxsize=12)
def ridge(k):
    g,b=Mesh(),Mesh()
    rng=np.random.default_rng(16124+k)
    sections=[]
    for y in np.linspace(-2.131,2.131,9):
        u=rng.uniform(-.047,.047)
        sections.append([(x+u,y,z+rng.uniform(-.022,.021))for x,z in [(-.611,-.024),(-.421,.086),(-.238,.153),(.111,.164),(.382,.112),(.629,-.025)]])
    for j in range(8):
        for i in range(5):
            q=sections[j][i:i+2]+sections[j+1][i:i+2][::-1]
            g.face(36,tint(SILT,.74+rng.random()*.426),q,normal=(0,0,1))
        for i in range(4):
            x=rng.uniform(-.561,.561);y=-1.966+.521*j+rng.uniform(-.24,.214)
            z=.174-.183*(abs(x)*1.781)**2
            box(b,36,tint(EARTH,1.336*rng.uniform(.61,1.33)),x,y,z,.094,.127,.064)
    return g,b

def fields(s):
    # Double crop beds and a windblown grain field, separated by a cart track.
    rng=np.random.default_rng(168629)
    for j in range(2):
        x=-47.827+j*21.383
        t=s.sub(x,-26.891,.1)
        yards.surface(t,.0,.0,18.432,35.441,36,EARTH,-.082,4)
        for i in range(14):
            u=-8.332+1.282*i
            for r in range(8):
                g,b=ridge((j*9+5*i+r*3)%12)
                v=t.sub(u,-14.917+4.262*r,-.066)
                v.put(g,10,True);v.put(b,3)
                if j==0:
                    for n in range(7):
                        y=-1.859+.617*n
                        if rng.random()<.037:continue
                        v.plant(28,rng.uniform(-.114,.152),y,.11,rng.uniform(.831,1.359),rng.uniform(.0,6.28),1)
                        if n%3==0:v.plant(17,-.269,y,.096,.67,rng.random()*6.28,3)
                else:
                    for k in range(5):
                        if rng.random()<.08:continue
                        v.sub(rng.uniform(-.108,.108),-1.68+.827*k,.153,rng.uniform(.0,6.28)).put(cabbage((i+k+r)%7),1)
        for i in range(10):
            for a in (-1,1):
                t.plant(6 if i%3 else 7,8.938*a,-16.857+i*3.614,-.109,.197+rng.uniform(.0,.088),rng.uniform(.0,6.28),1)
        footprint(t,.0,.0,18.549,34.692,4,0,1)
        byre.splitrail(t.sub(.0,-18.139,.0,pi).sub(-8.996,.0),17.99,.776)
    p=s.scene
    p.stats['furrows']+=28
    sound(s,'Rustle',-45.914,-25.513,1.553,49.,.271,9.,pitch=1.087)
    walk(s,-37.263,-42.429,-37.194,-11.443,.066,16,(5,19))
    landmark(s,'榕河农田',-37.183,-12.974,.071)

@lru_cache(maxsize=9)
def oranges(k):
    g=Mesh()
    rng=np.random.default_rng(167772+k)
    for i in range(18):
        a=i*2.4+.153*k
        u,v=cos(a),sin(a)
        h=.781+.561*rng.random();z=1.721+.92*rng.random()
        x,y=h*u,h*v
        tube(g,4,TEAK,(.0,.0,1.217),(x,y,z+.048),.028,5,.009)
        for j in range(rng.integers(1,4)):
            q=x+.096*j,y-.066*j,z-.064*j-.071
            produce.spindle(g,69,tint(SKIN if i%4 else PEEL,1.13+.14*sin(i*1.713)),*q,.071,.129,
                [(0.,.12),(.14,.73),(.44,1.),(.751,.912),(.951,.52),(1.,.14)],8)
            side=np.array([v,-u,.0])*.038
            c=np.array(q)+(.0,.0,.13)
            tip=c+np.array([u*.14,v*.16,.046])
            g.face(34,CHARTREUSE,[c,(c+tip)*.5+side,tip,(c+tip)*.5-side],normal=(0,0,1))
    return g

def orchard(s):
    rng=np.random.default_rng(16312)
    for j in range(6):
        y=-40.071+5.407*j
        for i in range(8):
            x=13.518+5.684*i+rng.uniform(-.473,.461)
            u=s.sub(x,y+rng.uniform(-.226,.377),-.003)
            k=i*7+j
            size=rng.uniform(3.617,4.779)
            u.plant(10+(k%2),.0,.0,-.118,size,k*1.847,11)
            u.sub(.0,.0,.0,k*.618).put(oranges(k%6),1)
            for a in (-1,1):
                u.plant((1,6,25,23)[k%4],a*.52,rng.uniform(-.332,.317),-.087,.219,a*k*2.42,3)
            footprint(u,.0,.0,1.544,1.441,0,0,1)
        if j in (1,4):
            m=Mesh()
            tube(m,69,RAIL,(10.313,y+.633,.017),(56.319,y+.633,.017),.039,6)
            s.put(m,1)
    s.scene.stats['orchard_trees']+=48
    landmark(s,'榕河柑橘果园',16.371,-26.581,.047)
    walk(s,16.473,-37.817,16.462,-13.413,.038,16,OFFICE)
    sound(s,'Rustle',33.71,-24.893,2.014,51.,.24,5.,pitch=.971)


def drawell(t):
    g,b,d=Mesh(),Mesh(),Mesh()
    # Five staggered courses form an open well. A narrow coping,
    # a hand-operated spindle and a rope hold the bucket above the water.
    rng=np.random.default_rng(168021)
    for j in range(5):
        for i in range(14):
            a=(i+.5*(j%2))*(pi/7)
            r=.911+rng.uniform(-.033,.037)+.042*(j==4)
            def edge(p):return r*cos(a+p),r*sin(a+p),.099+.211*j
            g.beam(0,tint(COBBLE,.748+.539*rng.random()),edge(-.219),edge(.219),.434 if j==4 else .379,.212,
                   (cos(a),sin(a),.0))
    tube(b,73,WATER,(.0,.0,.102),(.0,.0,.181),.827,21)
    for a in (-1,1):
        x=1.31*a
        cap(g,4,OAK,x,.0,-.04,.196,.22,2.926)
        box(g,0,COBBLE,x,.0,.178,.361,.376,.521)
        for y in (-1,1):
            g.beam(6,BEIGE,(x,.0,1.911),(x,.94*y,2.448),.114,.114,(1,0,0))
            g.beam(6,OAK,(x,.0,3.222),(x,1.521*y,2.428),.146,.138,(1,0,0))
        box(g,6,OAK,.0,a*1.287,2.497,3.394,.14,.177)
        for i in range(15):
            u=(i-7)*.249
            b.beam(55,tint(CLAYRED,1.038+.124*cos(i*2.312+a)),(u,.0,3.311),(u,1.683*a,2.45),
                   .262,.098,(1,0,0))
            tube(d,1,REDWOOD,(u,.0,3.383),(u,a*1.696,2.528),.058,7)
    tube(g,1,REDWOOD,(-1.91,.0,3.353),(1.91,.0,3.353),.109,9)
    tube(g,4,TEAK,(-1.547,.0,1.782),(1.551,.0,1.782),.092,11)
    for i in range(17):
        u=-.154+.021*i
        tube(b,4,STRAW,(u,.0,1.782),(u+.018,.0,1.782),.111,12)
    tube(b,4,STRAW,(-.152,-.107,1.793),(-.152,-.107,1.119),.013,5)
    tube(b,9,SLATE,(1.509,.0,1.782),(1.509,-.173,1.439),.041,7)
    tube(b,4,TEAK,(1.509,-.173,1.439),(1.789,-.173,1.439),.047,7)
    marine.ring(b,-.152,-.107,.929,.191,.012,BRUSH)
    produce.spindle(b,68,SLATE,-.152,-.107,.557,.224,.399,[(0.,.761),(.926,1.),(1.,1.045)],12)
    tube(b,73,WATER,(-.152,-.107,.938),(-.152,-.107,.96),.207,14)
    for h in (.577,.931):
        marine.ring(b,-.152,-.107,h,.191 if h<.9 else .229,.018,IRON,flat=True)
    place(t,(g,b,d),11)
    footprint(t,.0,.0,3.13,2.319,0,0,1)
    named(t.sub(-1.313,-.139,1.479),'榕河老井',.574,.231,'#634125',style='plain',material=6)
    landmark(t,'榕河水井',.0,-2.278)
    sound(t,'Seep',.0,-.316,.69,11.,.14,1.9,(0,24),(3.,8.))

@lru_cache(maxsize=1)
def weir():
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        y=1.038*a
        cap(g,0,COBBLE,.0,y,-.16,.657,.497,1.669)
        cap(g,68,RIVET,.0,y,.57,.266,.284,1.746)
        box(b,69,MANGO,.0,y,2.122,.288,.316,.156)
        for j in range(3):
            tube(b,9,BRUSH,(-.194,y,.928+.336*j),(-.114,y,.928+.336*j),.052,7)
        cap(g,68,BRUSH,.01,.367*a,-.334,.18,.731,1.277)
    box(g,68,STEELWORK,.0,.0,2.267,.358,2.552,.191)
    tube(b,68,LEAD,(.0,.0,.67),(.0,.0,2.747),.059,8)
    for i in range(16):tube(b,68,SLATE,(.0,.0,1.221+.052*i),(.0,.0,1.246+.052*i),.077,8)
    marine.ring(b,.0,.0,2.578,.301,.026,RESCUE,flat=True)
    for j in range(4):
        a=j*pi*.5
        tube(b,69,RESCUE,(.0,.0,2.578),(.307*cos(a),.307*sin(a),2.578),.021,6)
    return g,b

def irrigation(t):
    # Raised flume, bed below bank and narrow gaps at each drop board.
    # The centre truck route and three footbridges span the channel.
    rng=np.random.default_rng(160667)
    for i in range(28):
        u=t.sub((i-13.5)*4.123,.0)
        g,b=Mesh(),Mesh()
        box(g,0,CEMENT,.0,.0,.019,4.135,1.859,.329)
        for a in (-1,1):
            y=1.013*a
            box(g,0,tint(COBBLE,.899+.177*rng.random()),.0,y,.146,4.114,.279,.601)
            box(b,53,CEMENT,.0,y,.456,4.098,.301,.063)
            box(b,36,EARTH,.0,.893*a,.336,4.099,.053,.132)
            for j in range(3):
                if rng.random()<.213:continue
                u.plant(17 if i%3 else 8,rng.uniform(-1.93,1.98),y*1.319,-.084,rng.uniform(.283,.707),i*j,1)
        box(b,73,WATER,.0,.0,.303,4.123,1.84,.053)
        place(u,(g,b),11)
    footprint(t,.0,.0,115.653,2.903,0,0,1)
    for x in (-48.715,-16.563,9.821,42.737):
        place(t.sub(x,.0),weir(),11)
        sound(t,'Forebay',x,.0,.394,19.,.187,3.,pitch=.968+.074*cos(x))
    for x,w in ((-37.18,2.771),(.0,9.8),(16.448,2.949),(51.156,2.453)):
        u=t.sub(x,.0)
        g,b=Mesh(),Mesh()
        box(g,60,CEMENT,.0,.0,.481,w,2.832,.174)
        for a in (-1,1):
            g.beam(60,CEMENT,(.0,1.39*a,.483),(.0,5.67*a,-.04),w,.171,(1.,.0,.0))
            xx=a*(w*.5-.063)
            for j in range(7):
                y=(j-3)*1.321
                z=.564-max(.0,abs(y)-1.39)*.122
                cap(g,68,HARBOR,xx,y,z-.137,.082,.114,1.137)
                box(b,69,CIDER,xx,y,z+.931,.091,.127,.088)
                for dh in (.56,.992):
                    if j:tube(g,68,HARBOR,(xx,prev[0],prev[1]+dh),(xx,y,z+dh),.047,7)
                prev=(y,z)
        place(u,(g,b),11)
        footprint(u,.0,.0,w-.352,11.821,1 if w>4 else 2,0,1)
        measured_path(u,'farm_crossing_'+str(round(x)),[(.0,y,max(.045,.568-max(.0,abs(y)-1.41)*.122))
                for y in (-6.424,-5.64,-1.394,1.394,5.64,6.424)],True)
    landmark(t,'榕河灌溉渠',-37.18,.0,.615)


@lru_cache(maxsize=2)
def glassbay(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    hue=DEW if k else SHADE
    for a in (-1,1):
        x=7.219*a
        box(g,0,CEMENT,x,.0,.269,.268,3.119,.662)
        box(g,70,hue,x,.0,1.068,.043,3.123,.939)
        box(g,68,LEAD,x,.0,1.583,.135,3.124,.094)
        box(g,68,LEAD,x,.0,3.08,.135,3.124,.146)
        # Tilted upper lights, ventilated eaves and drip channel.
        b.beam(70,hue,(x,.0,2.944),(x+.641*a,.0,2.413),3.107,.042)
        box(b,68,STEELWORK,x+.186*a,.0,2.984,.296,3.157,.189)
        for j in range(4):
            u=x*(1.-.25*j)
            v=x*(1.-.25*(j+1))
            z=3.113+.432*j
            g.beam(70,tint(hue,1.137+.039*sin(j)),(u,.0,z),(v,.0,z+.433),3.122,.066)
            box(g,68,MESH,u,.0,z,.081,3.125,.151)
            for y in (-1.53,.0,1.53):
                b.beam(68,LEAD,(u,y,z),(v,y,z+.433),.073,.137)
                box(d,68,BRUSH,u,y,z+.063,.133,.119,.061)
                if y<.0:
                    tube(b,68,LEAD,(u,y,3.011),(v,y,z+.376),.031,6)
                    tube(b,68,LEAD,(v,y,3.011),(v,y,z+.376),.032,6)
        for y in (-1.528,.0):
            cap(g,68,MESH,x,y,.0,.099,.078,3.131)
            tube(b,68,LEAD,(x,y,2.071),(x+.621*a,y,2.431),.021,6)
        for j in range(3):
            u=a*(1.783+1.878*j)
            tube(b,68,BRUSH,(u,-1.566,2.701),(u,1.565,2.701),.037,6)
            for y in (-1.,1.):
                tube(d,69,RAIL,(u,y,2.711),(u,y,2.617),.031,7,.067)
    tube(b,68,MESH,(.0,-1.56,4.83),(.0,1.56,4.83),.111,7)
    box(g,68,LEAD,.0,-1.524,3.013,14.527,.053,.13)
    box(b,67,LAMP,.0,-1.523,2.929,1.37,.137,.051)
    return g,b,d

def glasshouse(t,k):
    footprint(t,.0,10.927,14.481,21.847,4,1,1)
    yards.surface(t,.0,10.887,2.219,22.368,56,COBBLE,.008,2)
    rng=np.random.default_rng(161182+k)
    for i in range(7):place(t.sub(.0,1.56+3.12*i),glassbay(k),11)
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        for j in range(3):
            u=(1.797+1.873*j)*side
            cap(g,36,SILT,u,11.238,.0,1.067,17.487,.311)
            for a in (-1,1):
                box(g,6,TEAK,u+.521*a,11.241,.128,.088,17.628,.396)
                box(g,6,BEIGE,u,11.241+a*8.784,.123,1.133,.094,.379)
            tube(b,69,RAIL,(u+.334,2.239,.328),(u+.334,20.364,.328),.025,6)
            footprint(t,u,11.24,1.189,17.771,0)
            for i in range(22):
                if rng.random()<.089:continue
                v=t.sub(u+rng.uniform(-.127,.112),2.94+.777*i,.313,rng.random()*6.28)
                if k:
                    v.put(cabbage((i+j+k)%7),1)
                else:
                    l,h=vine((i+side*j)%6)
                    v.put(l,1);v.put(h,3)
        for a in range(2):
            v=t.sub(.0,a*21.84,.0,a*pi)
            m=Mesh()
            x=side*4.431
            cap(m,70,DEW,x,.0,-.022,5.654,.067,3.069)
            cap(m,68,LEAD,x,.0,-.032,5.66,.152,.416)
            for i in range(5):box(m,68,BRUSH,(1.623+i*1.396)*side,.0,1.527,.081,.142,3.133)
            for z in (1.22,2.873):box(m,68,STEELWORK,x,.0,z,5.641,.147,.083)
            if side>0:
                for f in (-1,1):
                    m.face(70,DEW,[(-7.222,.018*f,3.01),(7.222,.018*f,3.01),(.0,.018*f,4.812)],normal=(0,f,0))
                box(m,68,BRUSH,.0,.0,3.054,14.5,.144,.132)
            v.put(m,10,True)
            footprint(v,x,.0,5.684,.519,0,1,1)
        footprint(t,7.166*side,10.922,.641,21.954,0,1,1)
    place(t,(g,b),11)
    name=('番茄温室','育苗温室')[k]
    named(t.sub(.0,-.13,3.516),name,4.826,.804,'#274730',second=('A      TOMATOES','B      NURSERY')[k],style='plain')
    if k:
        cabinets(t.sub(-5.218,.814,.0,pi),2,2)
        spot(t,4.267,1.516,78.,16,.02,(6,19))
    else:
        for i in range(3):t.sub(3.912+.747*i,1.037,.0,.02*i).put(produce.batch(0),1)
        walk(t,.019,4.933,.054,18.821,.038,16,(5,18))
    sound(t,'Spray',-.16,10.114,2.061,19.,.139,3.,(5,19),(13.,31.),.828+.117*k)
    measured_path(t,'glasshouse_'+str(k),[(.0,-2.051,.05),(.0,2.62,.008),(.0,23.537,.013)],True)

@lru_cache(maxsize=3)
def cornstore(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    h=10.316+1.644*(k==1)
    tube(g,60,COBBLE,(.0,.0,-.121),(.0,.0,.47),4.085,24)
    tube(g,55,THERMAL,(.0,.0,.458),(.0,.0,h),3.657,32)
    tube(g,55,MOSS,(.0,.0,h),(.0,.0,h+2.123),3.94,32,.621)
    tube(g,68,BRUSH,(.0,.0,h+1.969),(.0,.0,h+2.49),.639,12)
    for j in range(20):
        a=2*pi*j/20
        u,v=cos(a),sin(a)
        cap(b,68,BRUSH,3.616*u,3.622*v,.398,.139,.143,h-.31)
        tube(b,68,SHADE,(3.957*u,3.957*v,h+.041),(.69*u,.69*v,h+2.197),.053,6)
    for j in range(10):
        z=.573+j*(h-.683)/9.
        tube(b,68,STEELWORK,(.0,.0,z),(.0,.0,z+.069),3.691,32)
    for i in (-1,1):
        tube(b,68,RIVET,(.271*i,-3.871,.311),(.271*i,-3.871,h+1.037),.042,7)
        b.beam(68,LEAD,(.271*i,-3.866,h+.166),(.271*i,-.423,h+2.452),.096,.137,(1,0,0))
    for j in range(31+5*(k==1)):
        z=.773+.309*j
        tube(d,68,STEELWORK,(-.266,-3.872,z),(.266,-3.872,z),.031,7)
        if j>6 and j%3==0:marine.ring(d,.0,-3.981,z,.454,.027,MANGO,flat=True)
    for i in range(12):
        y=-3.825+.298*i
        z=h+.251+.196*i
        tube(d,68,STEELWORK,(-.302,y,z),(.32,y,z),.034,7)
    box(g,68,SHADE,1.661,-3.293,1.316,1.263,.663,1.742)
    tube(b,68,BRUSH,(1.671,-3.386,1.962),(1.671,-4.862,1.277),.323,10,.272)
    for i in range(4):box(d,68,LEAD,1.656,-3.599,.693+.213*i,1.076,.129,.061)
    return g,b,d

def granary(t):
    g,b=Mesh(),Mesh()
    for i in range(3):
        x=(i-1)*10.396
        u=t.sub(x,.0)
        place(u,cornstore(i),11)
        footprint(u,.0,-.431,8.39,9.179,0,1,1)
        named(u.sub(-1.581,-3.494,6.471,-.43),'榕河  0'+str(i+1),1.721,.941,'#264945',style='plain')
        tube(g,68,THERMAL,(x,.0,12.01),(x,.0,16.078),.281,10)
        box(b,68,BRUSH,x,.0,15.843,1.127,1.139,.893)
        for a in (-1,1):
            x1=x+a*.782
            tube(g,68,BRUSH,(x1,5.328,.0),(x1,5.328,16.121),.137,8)
            b.beam(68,BRUSH,(x1,5.314,10.832),(x1,.0,15.696),.119,.119,(1,0,0))
            footprint(t,x1,5.328,.56,.54,0)
    box(g,68,SHADE,.0,.0,16.227,23.,1.172,.711)
    box(b,68,ALLOY,.0,.0,15.869,23.361,2.468,.147)
    for a in (-1,1):
        tube(b,68,RIVET,(-11.634,1.129*a,16.987),(11.634,1.129*a,16.987),.042,6)
        for x in np.arange(-11.61,11.677,1.451):cap(b,68,LEAD,x,1.138*a,15.857,.051,.051,1.146)
    box(g,55,LEAD,.0,5.341,8.846,1.237,1.617,17.818)
    box(b,68,SHADE,.0,5.341,17.188,2.33,2.427,2.114)
    box(b,55,RIVET,.0,5.341,18.303,2.711,2.766,.174)
    tube(b,68,BRUSH,(.0,5.118,17.991),(.0,.0,16.41),.419,10)
    place(t,(g,b),11)
    landmark(t,'榕河粮仓',.0,-6.547)
    sound(t,'Mill',.0,.0,8.239,44.,.316,7.,(6,19))
    t.scene.stats['grain_silos']+=3


@lru_cache(maxsize=5)
def sack(k):
    g,d=Mesh(),Mesh()
    cloth=(STRAW,CLAY,MAGNOLIA,BEIGE,THERMAL)[k]
    produce.spindle(g,34,cloth,.0,.0,.0,.286,.772,[(.0,.818),(.059,.951),(.349,1.),(.647,.934),
                    (.746,.847),(.828,.57),(.89,.166),(.927,.183),(1.,.371)],11,.039,.789,.017*k)
    for a in range(3):
        tube(d,4,TEAK,(.0,.017*k,.669+a*.015),(.0,.017*k,.687+a*.014),.083,8)
    box(d,34,MOSS,.0,-.214,.368,.218,.022,.168)
    for j in range(4):box(d,34,MAGNOLIA,-.02,-.227,.412-.031*j,.13-.047*(j%2),.009,.014)
    return g,d

@lru_cache(maxsize=4)
def library(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    for i in (-1,1):
        for a in (-1,1):
            cap(g,68,MOSS,i*1.352,.351*a,.0,.066,.061,2.418)
    grain=(RICE,STRAW,STEM,OXIDE)[k]
    for j in range(4):
        z=.173+.529*j
        box(g,68,RIVET,.0,.0,z,2.821,.791,.067)
        for i in range(7):
            x=(i-3)*.371
            tube(b,70,THERMAL,(x,.0,z+.035),(x,.0,z+.386),.149,9)
            tube(b,69,MOSS,(x,.0,z+.387),(x,.0,z+.44),.156,10)
            h=.336-.136*abs(cos(i+3.917*j+k))
            tube(d,36,tint(grain,.893+.14*cos(i+j)),(x,.0,z+.072),(x,.0,z+h),.154,9)
            box(d,59,CREAM,x,-.143,z+.23,.161,.042,.113)
            box(d,59,HARBOR,x,-.167,z+.247,.118,.014,.027)
            for r in range(7):box(d,59,FELT,x-.041+.014*r,-.168,z+.206,.006,.008,.033)
    return g,b,d

def seedbank(t):
    gardenbuilding(t,'榕河种子库','RONG RIVER    /    SEED BANK',22.639,15.583,1,MOSS,'#224135',True,False,51,4.616)
    for i in (-1,1):
        for j,legend in enumerate(('稻   谷','玉   米','豆   类','瓜   菜')):
            v=t.sub(6.461*i,3.641+3.027*j,.0,-i*pi*.5)
            place(v,library(j),1)
            footprint(v,.0,.0,2.919,.986,0)
            named(v.sub(.0,-.337,2.117),legend,.949,.287,'#764020',style='plain',material=6)
            for k in range(5+j%2):
                u=t.sub(i*(8.915+.688*(k//3)),2.891+j*3.021+.588*(k%3),.021,.481*cos(j*2.81+k))
                place(u,sack((j+k//3)%5))
            footprint(t,i*9.013,3.621+j*3.021,1.816,1.916,0)
        cabinets(t.sub(7.415*i,14.761),3,1)
        spot(t,5.267*i,5.621,.0 if i>0 else 180.,16,.021,(7,17))
    # Sorting bench with specimen envelopes and an inspection lamp.
    b,d=Mesh(),Mesh()
    box(b,6,BEIGE,.0,12.746,.842,5.296,1.362,.126)
    for i in (-1,1):
        for a in (-1,1):cap(b,68,RIVET,2.416*i,12.746+.511*a,.0,.103,.104,.83)
    for j in range(23):
        x=-2.133+.383*(j%12)
        y=12.443+.654*(j//12)+.049*sin(j*2.8)
        box(d,34,STRAW if j%2 else THERMAL,x,y,.918,.249,.316,.023)
        box(d,59,STEM,x,y+.079,.932,.214,.061,.006)
        for i in range(16):
            box(d,34,tint(RICE,.76+.391*sin(i)),x+.084*sin(i*1.9),y-.067+.053*sin(i),.938,.016,.034,.013)
    place(t,(b,d))
    footprint(t,.0,12.738,5.468,1.499,0)
    spot(t,-.761,13.928,-91.,18,.018,(6,17),TALK)
    sound(t,'Chiller',7.342,14.231,2.428,21.,.218,4.,pitch=.823)
    measured_path(t,'farm_seed',[(.0,-3.078,-.081),(.0,.346,.02),(.0,11.576,.016)],True)
    landmark(t,'榕河种子库',.0,-2.861,.0)

def cooperative(p):
    s=parcel(p,'field',True,10.34,False)
    byre.splitrail(s.sub(-60.37,54.77),120.746)
    for a in (-1,1):
        byre.splitrail(s.sub(a*60.377,-54.712,.0,pi*.5),109.451)
        byre.splitrail(s.sub(a*9.918,-54.712,.0,.0 if a>0 else pi),50.47)
        if a>0:byre.splitrail(s.sub(5.928,-54.712),4.)
    yards.surface(s,.0,-26.059,9.673,59.416,56,COBBLE,.047,1)
    yards.surface(s,.0,25.979,9.678,51.011,56,COBBLE,.047,1)
    for y,w,d in ((-48.783,113.93,4.394),(4.408,112.98,5.627),(32.763,112.1,5.841)):
        yards.surface(s,.0,y,w,d,56,BEIGE,.059,4)
    fields(s)
    orchard(s)
    drawell(s.sub(-11.281,-28.311))
    irrigation(s.sub(.0,-4.037))
    byre.dairy(s.sub(-41.8,13.,.121))
    byre.pen(s.sub(-24.,13.,.019))
    landmark(s,'榕河畜禽养殖场',-41.8,9.81)
    granary(s.sub(-39.648,43.372))
    for k in range(2):glasshouse(s.sub(17.068+25.776*k,8.214,.021),k)
    landmark(s,'榕河温室',17.068,5.166)
    seedbank(s.sub(19.211,36.624,.121))
    yards.parking(s.sub(44.32,37.521),7,5.436,3.376,65,.44,.071)
    for j in range(3):
        u=s.sub(-16.173,39.42+j*4.093,.022)
        for i in range(5):
            phase=(i+2*j)%3
            v=u.sub(i*1.773,.0,.0,.013*i)
            place(v,byre.hay(phase))
            if j<2 and i<4:place(v.sub(.833,.0,1.325),byre.hay((phase+1)%3))
        footprint(u,3.72,.0,9.14,2.221,0)
    freight.truck(s.sub(-29.716,35.402,.113,.034),3,'榕河   /   农事社配送')
    freight.forklift(s.sub(-15.421,32.438,.069,-.883),1,2)
    for i in range(7):tree(s,33.916+3.697*i,50.133+.478*sin(i),i,6.248,False)
    for i,y in enumerate((-49.431,-24.931,3.471,26.461,49.933)):
        for a in (-1,1):lamp(s.sub(a*(5.663+.31*sin(i)),y,.03,a*pi*.5))
    # Keep tests on the dry portions of each track. The arch of the
    # irrigation bridge has a separate stepped series of measurements.
    measured_path(s,'farm_south',[(.0,-55.709,.062),(.0,-10.136,.047)],True)
    measured_path(s,'farm_north',[(.0,2.181,.047),(.0,47.181,.047)],True)
    measured_path(s,'farm_barn',[(.0,4.131,.057),(-41.8,4.131,.057),(-41.8,13.31,.144),
                  (-41.8,24.456,.144)],True)
    measured_path(s,'farm_seedtrail',[(.0,32.782,.046),(19.22,32.782,.056),(19.22,44.871,.136)],True)
    measured_path(s,'farm_harvest',[(.0,-48.821,.061),(-37.178,-48.821,.061),(-37.178,-10.431,.044)],True)
    walk(s,-41.615,3.842,-10.194,3.871,.074,16,(5,18))
    walk(s,26.142,4.212,49.71,4.124,.078,17,(6,18))
    spot(s,-12.891,11.954,81.,17,.021,(5,19))
    sound(s,'Village',8.192,31.212,1.432,32.,.194,6.,(7,20))
