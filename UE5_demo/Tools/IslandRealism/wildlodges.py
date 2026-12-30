"""High timber lodge, small hotels and the vacant cottage on the old track.
Local zero is the middle of the hinge pair. Existing porch and room floors
are persistent, as are the flower boxes of the occupied houses.
"""
from stonework import *
import gardenflats,thermal
from thermal import LACQUER,BASALT,CEDAR,PINE,TEAL
from region import height

IVY=(.127,.161,.076)
ROT=(.158,.123,.085)
CHIP=(.398,.372,.317)
RUBBLE=(.334,.285,.219)

@lru_cache(maxsize=6)
def billet(style):
    g,d=Mesh(),Mesh()
    for j in range(8):
        for i in range(9-j//4):
            if (j>5 and (i+7*j+style)%7<2)or (j==7 and i>5):continue
            z=.091+.133*j
            x=(i-4)*.176+.079*(j%2)
            a=cos(1.829*i-4.176*j+style);b=sin(5.591*j+2.143*i)
            y=-.337+.046*b
            r=.078+.013*a
            tube(g,6,tint(ROT,.872+.31*b),(x,y,z),(x+.026*a,.319,z+.026*b),r,6)
            tube(d,4,tint(CEDAR,1.273+.255*a),(x,y-.008,z),(x,y+.013,z),r*.859,6)
            if (i+j)%5==1:
                tube(d,4,WOOD,(x+.021,y-.018,z+.024),(x+.021,y,z+.024),.014,5)
    return g,d

def firewood(t,n):
    g,b=Mesh(),Mesh()
    for i in range(n+1):
        x=(i-n*.5)*1.76
        box(g,6,WOOD,x,.0,.651,.121,.781,1.334)
        box(b,68,TIN,x,-.392,.538,.137,.017,.964)
    box(g,4,OAK,.0,.0,.019,n*1.768,.816,.119)
    box(g,55,SLATE,.0,.0,1.376,n*1.789+.247,.998,.114)
    t.put(g,10,True);t.put(b,1)
    for i in range(n):
        u=t.sub((i-(n-1)*.5)*1.76,.0,.068)
        g,d=billet(i%3)
        u.put(g,10,True);u.put(d,1)
    footprint(t,.0,.0,n*1.768,.92,0)

def kingpost(s,k):
    """New projecting gable over the centre of the existing porch."""
    g,b,d=Mesh(),Mesh(),Mesh()
    large=k==149
    a=3.392 if large else 2.687
    h=6.396 if large else 5.692
    w=4.696 if large else 4.294
    y=-w+.223
    wood=WOOD if large else PINE
    for sign in (-1,1):
        x=sign*a
        g.beam(55,SLATE if large else PATINA,(.0,y*.5,h),(x,y*.5,3.714),w,.131)
        g.beam(4,wood,(.0,y,h),(x,y,3.731),.218,.217)
        b.beam(68,BRONZE,(.0,y-.131,h+.033),(x,y-.131,3.767),.056,.123)
        for j in range(10):
            v=(j+.5)*.1
            u=x*v
            z=h*(1.-v)+3.714*v
            tube(d,68,CINDER,(u,y-.059,z+.098),(u,.0,z+.098),.032,7)
            if j<9:
                q=z-3.866
                box(g,4,tint(CEDAR if large else WOOD,.969+.191*cos(j*2.472)),u,y+.198,3.866+q*.5,
                    a*.1-.017,.228,q)
        u=.912*x
        box(g,4,wood,u,y+.393,3.031,.232,.284,1.449)
        for z in (.682,2.951,3.251):
            box(b,68,BRONZE,u,y+.394,z,.276,.321,.116)
            tube(d,68,INK,(u,y+.214,z),(u,y+.268,z),.041,6)
        g.beam(6,wood,(u,y+.39,2.863),(u-.784*sign,y+.39,3.69),.161,.153)
        b.beam(6,WOOD,(u,y+.409,2.586),(u,y+1.497,3.771),.159,.13,(1.,.0,.0))
        box(g,6,wood,u,y*.5,3.63,.179,w-.341,.213)
        b.beam(6,wood,(.0,y,4.019),(sign*1.883,y,h-.527*(h-3.747)),.117,.174)
        footprint(s,u,y+.396,.692,.71,0)
        # Low pair of caged lamps hanging under the sloping end braces.
        v=u*.692
        tube(b,68,INK,(v,y+.37,2.901),(v,y+.37,3.681),.017,6)
        tube(b,67,BULB,(v,y+.37,2.516),(v,y+.37,2.951),.157,9,.123)
        for z in (2.519,2.931):
            tube(b,68,BRONZE,(v,y+.37,z),(v,y+.37,z+.047),.19,9)
        for i in range(5):
            angle=i*2*pi/5.
            tube(d,68,INK,(v+.154*cos(angle),y+.37+.154*sin(angle),2.517),
              (v+.135*cos(angle),y+.37+.135*sin(angle),2.967),.012,5)
    box(g,6,wood,.0,y+.174,3.762,2*a+.416,.614,.269)
    box(g,4,wood,.0,y,(h+3.71)*.5,.181,.271,h-3.671)
    tube(g,68,BRONZE,(.0,y-.198,h-.209),(.0,.0,h-.209),.151,8)
    # Deep window shoulders let the gable read from the valley.
    for sign in (-1,1):
        left=7.339*sign
        g.beam(4,wood,(.0,-.627,9.826),(left,-.627,3.746),.41,.287)
        b.beam(68,BRONZE,(.0,-.833,9.913),(left,-.835,3.878),.054,.112)
        box(g,4,wood,4.417*sign,-.552,4.923,.192,.174,2.439)
        for j in range(6):
            x=(j+.5)*.533*sign
            z=9.581-.83*abs(x)
            if z<h+.251:continue
            box(b,68,INK,x,-.562,(z+h)*.5,.527,.098,z-h)
            box(b,70,GLASS,x,-.628,(z+h)*.5,.473,.021,z-h-.14)
            box(b,6,WOOD,x+.266,-.617,(z+h)*.5,.056,.083,z-h+.085)
        for i in range(3):
            xx=(i+1)*1.774*sign
            box(b,68,BRONZE,xx,-.746,9.823-.827*abs(xx),.164,.272,.156)
    s.put(g,11);s.put(b,1);s.put(d,3)
    for sign in (-1,1):
        post=Mesh()
        x=sign*a*.912
        box(post,4,wood,x,y+.393,1.188,.233,.283,2.324)
        box(post,0,BASALT,x,y+.398,.28,.424,.418,.877)
        s.put(post,10,True)
    title='原 木 旅 舍' if large else '松 风 山 庄'
    named(s.sub(.0,y-.251,3.483),title,4.551,.927,'#613725' if large else '#1b3835',
           second='WEST RIDGE   159 m' if large else 'PINE VALLEY  /  150',kind=11,material=6)

def vacant(s):
    """The house is still accessible through the original working door.
    Remove trimmed flowers, intact porch shade and the base garden pots.
    """
    p=s.scene
    def omit(a,j,m,slot):
        page=p.pages[a][3][j]
        assert tuple(page[:2].view('<i4'))==(m,slot) and m<p.base
        assert np.linalg.norm(s.local(page[[9,17]]))<18.
        for layout in (1,2,4):p.revisions[layout].append((a,j,m,slot))
    for j in range(8):omit(8022,j,2147+j%2,22+2*(j%2))
    for j in range(16):omit(8032,j,30+(j%8)%3,24)
    for j in range(32):omit(8033,j,1403+j%2,24-j%2)
    omit(8035,3,3542,6);omit(8035,4,3543,5)
    rng=np.random.default_rng(7983)
    g,b,d=Mesh(),Mesh(),Mesh()
    # The porch has an open stretch on its east end. The broken battens
    # sit over the surviving headers and overhang the side of the deck.
    for j in range(28):
        x=(j-13.5)*.504
        drop=.083+.117*abs(x)*rng.random()
        y=-3.74 if j>6 else rng.uniform(-4.211,-2.187)
        g.beam(4,ROT,(x,.0,3.736),(x+.095*cos(j),y,3.941-drop),.105,.158,(1.,.0,.0))
        if j in (0,3,4,6,7,8,9,11,19,22,26):continue
        for k in range(3):
            u=x+.178*(k-1)
            b.beam(55,tint(RUBBLE,.856+.311*rng.random()),(u,-.079,3.856),
                  (u+.039*sin(j),y+.046*rng.random(),4.037-drop),.183,.039,(1.,.0,.0))
    for j in range(4):
        x=(-5.818,-2.886,2.693,5.606)[j]
        for i in range(4):
            if i==2 and j==3:continue
            z=.611+i*.621
            u,v=x-rng.uniform(.951,1.278),x+rng.uniform(1.011,1.254)
            a=z+rng.uniform(-.278,.293);e=z+rng.uniform(-.257,.294)
            b.beam(4,tint(ROT,.752+rng.random()*.827),(u,-.597,a),(v,-.597,e),.112,.291)
            for xx,zz in ((u+.11,a),(v-.16,e)):
                tube(d,68,INK,(xx,-.672,zz),(xx,-.63,zz),.021,6)
        if j==0 or j==2:
            b.beam(6,WOOD,(x-.861,-.678,.236),(x+1.051,-.678,2.753),.113,.266)
        for i in range(4):
            xx=x+rng.uniform(-.981,.967)
            b.beam(4,CHIP,(xx,-.982,.061),(xx+.275,-.593,.157),.183,.047)
    for j in range(6):
        z=3.626-.021*j*j
        tube(b,68,RUST,(-7.11+.813*j,-3.567,z),(-7.11+.813*(j+1),-3.567,3.626-.021*(j+1)**2),.079,7)
        if j==3:
            tube(b,68,SOOT,(-4.114,-3.547,3.39),(-4.201,-4.127,1.473),.038,6)
    # Cover the old bare triangle with eroded plaster and a boarded loft.
    for i in range(15):
        u=(i-7)*.897
        top=9.431-.83*abs(u)
        box(g,4,tint(ROT,.966+.267*rng.random()),u,-.479,(top+3.893)*.5,.826,.161,top-3.893)
    box(g,6,SOOT,.0,-.581,6.734,1.651,.098,2.064)
    for j in range(3):
        box(b,6,WOOD,(j-1)*.732,-.646,6.716,.112,.161,2.253)
        b.beam(4,ROT,(-.96,-.749,6.114+j*.604),(.967,-.744,6.279+j*.477),.071,.191)
    s.put(g,11);s.put(b,1);s.put(d,3)
    for side in (-1,1):
        for j in range(28):
            x=side*(2.401+rng.random()*8.211)
            y=-4.116-rng.random()*2.641
            h=height(p.h,[s.xy(x,y)])[0]-s.origin[2]
            s.plant((3,4,6,16,16,27)[j%6],x,y,h-.037,rng.uniform(.42,1.46),j*2.41,1)
        for j in range(8):
            x=side*(2.413+.754*j)
            y=-3.91-.373*sin(j)
            z=height(p.h,[s.xy(x,y)])[0]-s.origin[2]
            t=s.sub(x,y,z-.137,j*2.44)
            t.put(thermal.riverstone(j%8),10,True)
            footprint(t,.0,.0,1.171,.911,0)
        for j in range(8):
            s.plant(16,side*(4.741+.717*cos(j)), -.694,1.239+.414*j,.954,1.813*j,1)
    for j in range(24):
        x=rng.uniform(-6.9,6.9)
        if abs(x)<1.715:continue
        t=s.sub(x,rng.uniform(-3.145,-1.456),.012,rng.uniform(.0,pi))
        b=Mesh()
        box(b,4,ROT,.0,.0,.031,rng.uniform(.24,1.195),.112,.037)
        t.put(b,3)
    sound(s,'Timber',-2.768,1.23,3.229,17.133,.427,2.253,(0,24),(13.,49.),.791)
    sound(s,'Seep',2.807,-3.741,.149,9.164,.361,1.371,(0,24),(9.,36.),.839)
    p.stats['vacant_porches']+=1

def sunroom(s,k):
    """Two matching villas, one overlooking the water, one on the meadow.
    Different rooflines and materials identify them from the next hillside.
    """
    shore=k==151
    frame=TEAL if shore else WOOD
    fascia=WHITE if shore else ALABASTER
    g,b,d=Mesh(),Mesh(),Mesh()
    for end in (-1,1):
        # Side rails terminate in stepped newels.
        for j in range(13):
            x=end*7.612
            y=-3.507+1.508*j
            box(g,6,frame,x,y,4.54,.111,.119,1.233)
            box(b,68,fascia,x,y,5.142,.151,.153,.067)
            if j==12:continue
            for z in (4.217,4.989):
                box(b,6,frame,x,y+.754,z,.093,1.519,.093)
            if j%3!=2:
                for m in range(1,7):
                    box(d,4,fascia,x,y+m*.216,4.61,.047,.048,.791)
            else:
                for i in (-1,1):
                    b.beam(6,frame,(x,y,4.615+i*.361),(x,y+1.514,4.615-i*.361),.084,.064,(1.,.0,.0))
        for j in range(11):
            x=(j-5)*1.521
            y=5.537+end*9.043
            if j not in (0,10):
                box(g,6,frame,x,y,4.514,.11,.136,1.19)
            if j==10:continue
            for z in (4.197,5.01):
                box(g,6,frame,x+.76,y,z,1.529,.104,.086)
            if shore:
                for i in (-1,1):
                    b.beam(4,fascia,(x,y,4.615+i*.36),(x+1.521,y,4.615-i*.36),.059,.081)
            else:
                for m in range(1,7):
                    box(b,4,fascia,x+.216*m,y,4.602,.063,.057,.826)
        # Louvered pairs on the front wall of the porch.
        for j in (2.198,6.273):
            x=j*end
            for u in (-1,1):
                box(g,6,frame,x+u*.408,-.534,1.894,.077,.189,3.081)
            for z in (.423,1.926,3.434):
                box(b,6,frame,x,-.547,z,.822,.177,.096)
            for n in range(19):
                h=.543+.151*n
                b.beam(4,tint(frame,.83+.184*cos(n*3.163)),(x,-.611,h),(x,-.52,h+.123),.747,.04,(1.,.0,.0))
        x=2.159*end
        box(g,4,frame,x,-3.342,1.874,.164,.164,3.746)
        box(g,0,BASALT,x,-3.345,.296,.307,.321,.693)
        footprint(s,x,-3.342,.59,.59,0)
        for m in (-1,1):
            b.beam(4,frame,(x,-3.34,2.811),(x+m*.718,-3.34,3.65),.121,.14)
        box(g,4,frame,x,-1.827,3.581,.155,3.58,.126)
    box(g,6,frame,.0,-3.677,3.834,15.837,.194,.342)
    box(b,68,fascia,.0,-3.789,3.933,15.839,.094,.081)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    if shore:
        named(s.sub(.0,-3.852,3.535),'白 桦 小 筑',3.62,.77,'#244840',second='BIRCH    ·    151',material=6)
        t=s.sub(3.167,2.732,3.913,-.188)
        g,b=Mesh(),Mesh()
        # A reused boom and a pair of spreaders. Signal flags are cut
        # from folded, double-sided panels and hang from separate halyards.
        tube(g,4,CEDAR,(.0,.0,-.097),(.0,.0,6.194),.127,10,.065)
        tube(g,4,WHITE,(-2.319,.0,4.912),(2.319,.0,4.912),.086,9)
        for side in (-1,1):
            x=2.219*side
            tube(b,68,BASALT,(.0,.0,5.89),(x,.0,4.914),.019,6)
            tube(b,68,BASALT,(x,.0,4.914),(x*.691,.0,.0),.016,6)
            tube(b,68,BASALT,(.0,.0,5.89),(.0,side*3.341,.0),.016,6)
            for j in range(3 if side<0 else 2):
                z=4.69-.856*j
                u=x*(1.-.309*(1.-z/4.914))
                color=(GOLD,MARINE,WHITE,CARMINE,TEAL)[j+3*(side>0)]
                for i in range(5):
                    def point(l,h):
                        return (u+l*.169-h*side*.039,.103*sin(l*1.74+j)+.093*cos(h*.45),
                                z-.02*l**1.56-h*.287)
                    for n in range(2):
                        a,b0,c0,d0=point(i,n),point(i+1,n),point(i+1,n+1),point(i,n+1)
                        c=color if n==0 else (CARMINE if color==WHITE else WHITE)
                        b.face(22,c,[a,b0,c0,d0],normal=(.0,-1.,.0))
                        b.face(22,c,[a,d0,c0,b0],normal=(.0,1.,.0))
        t.put(g,11);t.put(b,1)
        # Lifebelts on the painted uprights flanking the entrance.
        for side in (-1,1):
            b=Mesh()
            for j in range(28):
                def point(i):
                    a=i*pi/14
                    return (.353*cos(a),-.163,1.498+.353*sin(a))
                tube(b,22,CARMINE if j%7>1 else WHITE,point(j),point(j+1),.082,8)
                tube(b,34,SHELL,(point(j)[0]*1.297,-.13,1.498+.451*sin(j*pi/14)),
                       (point(j+1)[0]*1.297,-.13,1.498+.451*sin((j+1)*pi/14)),.018,5)
            s.sub(2.159*side,-3.349).put(b,1)
    else:
        named(s.sub(.0,-3.852,3.535),'草 甸 公 寓',3.533,.77,'#60452d',second='MEADOW    ·    01',material=6)
        t=s.sub(-2.715,1.783,3.92)
        g,b=Mesh(),Mesh()
        for u in range(5):
            x=(u-2)*1.926
            for side in (-1,1):
                box(g,4,frame,x,side*2.89,1.403,.166,.166,2.891)
                g.beam(4,frame,(x,side*3.54,2.646),(x,.0,3.233),.164,.224,(1.,.0,.0))
                if u==4:continue
                for i in range(8):
                    y=(i+.5)*.448*side
                    box(b,4,frame,x+.96,y,3.366-.166*abs(y),1.933,.121,.093)
                    if (i+u)%5:t.plant(16,x+.63,y,3.078-.169*abs(y),.747,(i+u)*2.31,1)
                if u==3 or side>0:continue
                box(b,22,(TEAL,PAPER,RUST)[u],x+.701,side*2.933,1.928,1.064,.043,1.671)
                for z in (1.182,2.619):
                    box(b,22,SHELL,x+.701,side*2.899-.071,z,.993,.028,.037)
        t.put(g,11);t.put(b,1)
        for j in range(3):
            curbgarden.bed(s.sub(4.554,3.162+3.931*j,3.916,pi*.5),3.56,2.132,392+j,.44,0,1)
        gardenflats.mail(s.sub(5.331,-.987,.0),2)
        publicworks.bench(s.sub(-5.217,-1.136,.01),1,1)
        sound(s,'Courtyard',-4.179,-2.198,1.671,18.7,.237,3.721,(6,20),(11.,33.),1.047)
    s.scene.stats['inherited_villas']+=1


def cyclehut(s):
    """A trail repair shop sharing the meadow's existing turnaround."""
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        x=4.718*side
        box(g,6,PINE,x,-.767,.349,4.252,.473,.919)
        box(g,4,CEDAR,x,-.798,.797,4.578,.562,.139)
        box(g,68,TEAL,x,-.961,3.512,4.863,1.763,.142)
        for j in range(7):
            u=x+(j-3)*.709
            box(g,68,TEAL,u,-.901,2.096,.074,.214,2.652)
            b.beam(68,TEAL,(u,-.77,2.955),(u,-1.684,3.461),.059,.057,(1.,.0,.0))
            box(b,68,SOOT,u,-1.655,3.609,.048,.421,.047)
            if j==6:continue
            for h in (2.653,3.297):
                box(b,68,TEAL,u+.354,-.911,h,.723,.171,.065)
            box(b,70,GLASS,u+.354,-.916,2.955,.677,.079,.593)
        box(g,4,WOOD,x,-1.703,3.446,4.771,.184,.314)
        box(b,68,GOLD,x,-1.804,3.481,4.772,.044,.051)
        for j in (-1,1):
            # Display two actual machines on hooks, at different heights.
            u=s.sub(x+.973*j,-1.045,1.167+.211*(side==j))
            a,k=gardenflats.cycle((side+2*j)%3)
            u.put(a,1);u.put(k,3)
            for v in (-1,1):
                box(d,68,TIN,x+.973*j+.179*v,-.979,2.289+.17*(j==side),.059,.167,.572)
        footprint(s,x,-.754,4.372,1.061,0)
    # A scale-like stepped outline, not another high flat parapet.
    for i in range(13):
        x=(i-6)*1.117
        y=6.917
        z=4.124+1.673*(1.-abs(i-6)/6.)**.57
        box(g,6,PINE,x,y,(3.764+z)*.5,1.113,14.26,z-3.764)
        box(g,55,TEAL,x,y,z+.024,1.216,14.616,.139)
        box(b,68,BRONZE,x,-.408,z,.038,.056,.162)
        for n in range(3):
            box(b,6,tint(CEDAR,.72+.21*sin(i*1.72)),x+(n-1)*.363,-.246,(z+3.817)*.5,
                .317,.142,z-3.791)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    named(s.sub(.0,-1.769,3.622),'芳 草 驿    山 地 骑 行',5.019,.962,'#16443b',
         second='MEADOW   02   /   BIKE REPAIR',material=6,kind=11)
    gardenflats.cycleport(s.sub(-4.963,-2.923,-.068),2)
    # Air pump, gauge, hose, and front wheel support.
    t=s.sub(5.489,-2.163,-.059)
    g,b=Mesh(),Mesh()
    box(g,0,BASALT,.0,.0,-.061,2.933,1.762,.209)
    x=.846
    tube(g,68,CARMINE,(x,.0,.0),(x,.0,1.227),.132,14)
    tube(g,68,INK,(x,.0,1.109),(x,-.159,1.109),.129,14)
    tube(b,22,WHITE,(x,-.159,1.109),(x,-.177,1.109),.112,14)
    tube(b,68,INK,(x,-.181,1.109),(x+.048,-.181,1.185),.009,5)
    for j in range(24):
        def hose(i):
            a=i*pi/12.
            return (.497+.227*cos(a),-.239,.517+.438*sin(a))
        tube(b,34,SOOT,hose(j),hose(j+1),.024,6)
    tube(b,68,SOOT,hose(0),(x,-.073,.497),.024,6)
    for j in (-1,1):
        tube(g,68,TIN,(.106,j*.084,.0),(.117,j*.084,.677),.034,7)
        tube(b,68,TIN,(.114,j*.087,.677),(.247,j*.087,.0),.026,6)
    t.put(g,10,True);t.put(b,1)
    a,b=gardenflats.cycle(1)
    t=t.sub(-.545,.0,.044)
    t.put(a,1);t.put(b,3)
    footprint(t,.438,.0,2.807,1.436,0)
    spot(s,6.817,-2.814,131.,17,-.057,(8,18),TALK)
    spot(s,5.261,-3.621,38.,-1,-.067,(8,18))
    sound(s,'Workshop',3.112,2.131,1.417,15.,.303,3.114,(8,18),(13.,42.),1.119)
    s.scene.stats['cycle_repair_stations']+=1

def mount(p):
    q=fronts(p)
    for k in range(149,155):
        s=q[k]
        q.remove(k)
        if k in (149,150):
            kingpost(s,k)
            firewood(s.sub(-5.232,-3.056,.019),2)
            if k==150:
                publicworks.bench(s.sub(5.219,-2.967,.011),0,1)
            else:
                firewood(s.sub(5.239,-3.063,.024),1)
            sound(s,'Timber',-3.116,-2.116,1.046,14.3,.205,2.365,(0,24),(23.,51.),.974+(k%2)*.097)
            sound(s,'Rustle',2.287,9.767,3.233,34.2,.223,4.2,pitch=.932+(k%2)*.094)
            p.stats['kingpost_lodges']+=1
        elif k in (151,153):sunroom(s,k)
        elif k==152:vacant(s)
        else:
            q.call(k,'芳草驿 · 山地骑行')
            cyclehut(s)
        if k!=154:footprint(s,.0,-2.903,1.576,4.091,2,0,1)
        if k not in (149,151):
            headlands.landing(s.sub(.74,.0,.0,pi*.5),'lodged%d'%k,-4.744,1.927,-.082 if k in (153,154)else .0)
    if not hasattr(p,'walk_districts'):p.walk_districts=[]
    p.walk_districts.append(('meadow',q[153].sub(-8.56,4.26),(26.,19.)))
    import meadowroad
    meadowroad.build(q[154])
    q.write()
