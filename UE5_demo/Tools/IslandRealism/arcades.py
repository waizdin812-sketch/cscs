"""Shopping galleries in the existing three-storey atria.

Five street elevations, street-side modules and counters share the original
arched frame and threshold. All dimensions are measured in its local axes.
"""
from citywork import *
from shopfit import indoor,handset,espresso,stock,till
from visitors import walk,spot,RETAIL,TALK
from produce import spindle

# ID order deliberately excludes the other four service and station halls.
PORTALS=[
 (2428.,921.,4.2210555,.085,'日 光 商 场','SOLANA    /    GALLERIA','#39352d'),
 (2478.,991.,4.160096,.47,'棕 榈 中 庭','PALM    /    ATRIUM','#075048'),
 (2429.,1080.,5.7723193,.15,'绿 庭 商 廊','GREEN    /    ARCADE','#325446'),
 (2324.,1282.,9.946249,.36,'阁 楼 公 寓','THE    LOFTS    /    147','#542d1e'),
 (2164.,603.,8.95081,.15,'设 计 中 心','DESIGN    /    CENTRE','#152a48')]
BEESWAX=(.716,.526,.242)
COPPER=(.51,.235,.082)
LAUREL=(.074,.146,.086)
OXBLOOD=(.276,.051,.046)
COAST=(.021,.192,.201)
CLOUD=(.756,.752,.685)
MUSLIN=(.696,.594,.473)
PAINT=[BEESWAX,COAST,LAUREL,OXBLOOD,INDIGO]

def arc(g,m,c,x,y,z,r,t0,t1,w,d,n=30):
    def p(t):return x+r*cos(t),y,z+r*sin(t)
    for j in range(n):
        g.beam(m,c,p(t0+(t1-t0)*j/n),p(t0+(t1-t0)*(j+1)/n),d,w,(0.,1.,0.))

def ray(g,b,x,y,z,r):
    for m,c,k,w in ((20,BEESWAX,.931,.028),(20,COPPER,.881,.036),(12,MILK,.512,.056)):
        arc(g,m,c,x,y,z,r*k,0,pi*2,r*w,.123,48)
    for i in range(52):
        a=i*pi/26.
        u=.583*r
        t=(.838 if i%2 else .748)*r
        b.beam(20,BEESWAX,(x+u*cos(a),y,z+u*sin(a)),(x+t*cos(a),y,z+t*sin(a)),.106,.043,(0.,1.,0.))
    tube(g,20,COPPER,(x,y+.197,z),(x,y+.038,z),r*.477,40)
    tube(g,20,BEESWAX,(x,y+.031,z),(x,y-.082,z),r*.377,40)
    for i in range(5):
        box(b,12,MILK,x,y-.114,z+(.071*i-.142)*r,r*(.712-.036*abs(2-i)),.055,.037)

def solana(s,g,b):
    # Deep-edged stone ribbons held away from the screen wall by bronze
    # outriggers. Their fold becomes a vaulted marquee over the entrance.
    for a in (-1,1):
        for n,x in enumerate([3.148,7.753,11.889]):
            home=3.5 if not n else -.067
            cap(g,0,MUSLIN,a*x,-21.426,home,.572,.671,11.83-home)
            for h,d,w in [(0.,.437,.843),(.424,.461,.714),(3.449,.268,.941),(7.243,.241,.792),(11.067,.832,1.018)]:
                if h+.4<home:continue
                box(b,20,BEESWAX,x*a,-21.468,h+d*.5,w,w+.03,d)
            for i in (-1,0,1):cap(b,20,COPPER,a*x+i*.123,-21.799,home,.046,.112,11.253-home)
        # Pillars are offset from the old planters at x = 2.165.
        cap(g,51,TEAK,a*3.148,-21.444,-.063,.471,.512,3.598)
        for k in (0,1):
            x=5.468 if not k else 9.832
            arc(g,0,CREAM,x*a,-21.4,6.78,2.247,0.,pi,.464,.634)
            arc(b,20,BEESWAX,x*a,-21.735,6.78,2.216,0.,pi,.072,.115)
            for i in range(-3,4):
                span=i*.471
                cap(g,20,BEESWAX,x*a+span,-21.304,.149,.081,.192,6.642+(4.13-span*span)**.5)
            for h in (.11,1.14,3.29,4.431,6.68):box(g,20,BEESWAX,x*a,-21.355,h,4.354,.224,.117)
        cap(g,0,CREAM,7.569*a,-21.236,9.033,8.904,.419,2.627)
        for i in range(23):
            x=a*(3.46+i*.382)
            h=9.548+.192*sin(i*pi/11)
            cap(g,20,COPPER,x,-21.576,h,.162,.321,11.801-h)
            cap(b,20,BEESWAX,x,-21.763,h+.055,.083,.063,11.758-h)
        cap(g,0,SHELL,7.633*a,-21.323,.0,9.273,.573,1.129)
        cap(g,59,TEAK,a*7.544,-21.469,3.213,8.839,.296,.869)
        named(s.sub(a*7.544,-21.685,3.688),'珠宝首饰   /   JEWELLERY' if a<0 else '数码生活   /   DIGITAL',
              4.621,.497,'#39352d','#ffeacc',style='plain')
    for z,c,w,m in ((11.778,COPPER,.226,20),(11.985,MUSLIN,.354,0),(12.326,BEESWAX,.111,20)):
        cap(g,m,c,0.,-21.309,z,25.143,.979,w)
    for q in (-1.,1.):
        g.beam(20,COPPER,(q*3.183,-21.785,7.663),(q*2.91,-25.12,3.798),.066,.054)
        for h in (5.572,7.659):
            tube(b,20,BEESWAX,(q*3.19,-21.541,h),(q*3.19,-21.938,h),.117,9)
        box(g,20,BEESWAX,q*3.227,-23.224,3.531,.309,4.621,.467)
    ray(g,b,0,-21.549,8.337,2.541)
    for z in (6.466,10.253):box(g,20,BEESWAX,0,-21.255,z,6.42,.632,.131)
    for z,d,c in ((3.284,.17,TEAK),(3.455,.086,BEESWAX),(3.541,.48,ASH),(4.024,.124,BEESWAX)):
        cap(g,20,c,0,-23.221,z,7.682,4.954,d)
    for i in range(-9,10):
        for j in range(5):tube(b,12,LAMP,(i*.37,-25.344+j*.708,3.279),(i*.37,-25.344+j*.708,3.201),.067,8)
    for i in (-1,0,1):box(b,66,LAMP,i*2.385,-24.4,3.231,1.673,.25,.066)
    title,second,bg=PORTALS[0][4:]
    named(s.sub(0.,-25.765,3.751),title,6.911,.957,bg,'#ffe5a8',second,style='ribbon',kind=11)

def veil(s,g,b,key):
    # A pair of bent reveals gives each bay apparent depth even in profile.
    c=PAINT[key];paint=COAST if key==1 else COPPER if key==2 else BRUSH
    h=11.483 if key<3 else 7.651
    for a in (-1,1):
        for x in (3.171,7.461,11.771):
            cap(g,51,c,x*a,-21.291,-.053,.581,.414,h)
            for z in (.34,3.67,7.481,11.071):
                if z>h:continue
                cap(b,20,paint,x*a,-21.38,z,.788,.69,.106)
        cap(g,0,SHELL,a*7.495,-21.313,-.054,9.111,.692,.712)
        for i in range(19):
            x=a*(3.003+.501*i)
            v=sin(i*.346)
            if key==1:
                # A pleated turquoise screen sweeps around the glazed corner.
                ub=3.329-.822*v
                for j in range(7):
                    t=j/7;u=t+1/7
                    def pt(m):
                        return (x-.279*a*sin(m*pi),-21.507-(.883+.418*v)*sin(m*pi),ub+(h+.519-ub)*m)
                    g.beam(20,COAST if i%4 else AQUA,pt(t),pt(u),.133,.369,(1.,0.,0.))
                cap(b,20,CLOUD,x,-21.533,.656,.068,.192,ub-.538)
            elif key==2:
                # Timber members alternate with horizontal planters.
                cap(g,4,WOOD,x,-21.683,.591,.157,.566,h-.103)
                cap(b,20,COPPER,x,-21.95,.727,.118,.109,.492)
            elif key==4:
                for j in (0,1):
                    x2=x-.491*a*(1 if j else -1)
                    z=3.81*j
                    if i not in (0,1,18):
                        g.beam(20,LINEN if (i+j)%3 else c,(x,-21.47,z+.071),(x2,-21.47,z+3.767),.369,.099,(0,1,0))
        if key==2:
            for j in range(3):
                z=3.421+3.797*j
                cap(g,20,c,a*7.443,-21.886,z,9.362,.841,.632)
                cap(b,20,BEESWAX,a*7.443,-22.326,z+.068,9.392,.027,.081)
                for i in range(21):
                    x=a*(3.11+.429*i)
                    s.plant([2,3,4,11][(j+i)%4],x,-22.053,z+.514,.5+.284*sin(i+j*.948),i*2.348)
    for z in np.arange(3.582,h,3.8):
        cap(g,20,c,0,-21.259,z,24.462,.566,.477)
        cap(b,20,CLOUD,0,-21.567,z+.139,24.594,.097,.066)
    cap(g,20,c,0,-21.387,h+.109,24.539,.827,.237)
    title,second,bg=PORTALS[key][4:]
    cap(g,20,c,0,-22.954,3.406,9.508,4.212,.38)
    for i in (-1,0,1):box(b,66,LAMP,i*3.,-23.017,3.372,1.88,.298,.055)
    for a in (-1,1):
        g.beam(20,BRUSH,(a*2.853,-21.379,5.817),(a*2.853,-24.81,3.723),.098,.117)
    named(s.sub(0,-25.174,3.748),title,7.068,.96,bg,second=second,style='transit' if key==4 else 'plain',kind=11)

def loft(s,g,b):
    c=(.339,.149,.084)
    for a in (-1,1):
        for x in (2.81,5.881,8.953,11.979):
            cap(g,51,c,x*a,-21.261,-.051,.536,.449,8.396)
            cap(g,0,STONE,x*a,-21.313,-.051,.633,.529,.884)
            for h in (3.354,7.139):
                cap(b,0,SHELL,x*a,-21.45,h,.611,.314,.129)
                cap(b,0,CURB,x*a,-21.446,h+.146,.687,.429,.167)
        for z in (.913,4.658):
            for x in (4.345,7.418,10.469):
                cap(g,51,c,x*a,-21.257,z-.924,2.782,.429,1.036)
                cap(g,0,TILE,x*a,-21.471,z,2.761,.296,.151)
                for j in range(-1,2):
                    box(b,20,BLACK,x*a+j*.718,-21.251,z+1.492,.064,.172,2.762)
                for j in range(3):box(b,20,BLACK,x*a,-21.228,z+.769+j*.704,2.66,.17,.057)
                arc(b,51,OXBLOOD,x*a,-21.442,z+.093,2.821,1.083,pi-1.083,.231,.308,19)
        for z in (3.471,7.219):
            for x in np.arange(2.97,12.05,.236):cap(b,0,CREAM,x*a,-21.524,z,.113,.226,.212)
    cap(g,51,c,0,-21.339,7.641,24.366,.596,.673)
    cap(g,0,STONE,0,-21.33,8.313,24.678,.83,.191)
    cap(g,20,IRON,0,-23.061,3.416,6.273,4.447,.314)
    for a in (-1,1):
        g.beam(20,BLACK,(a*2.597,-21.48,5.73),(a*2.597,-25.168,3.561),.097,.089)
        cap(b,66,LAMP,a*1.864,-23.571,3.369,.671,.247,.067)
    title,second,bg=PORTALS[3][4:]
    named(s.sub(0,-25.381,3.761),title,5.608,.921,bg,second=second,kind=11)

@lru_cache(maxsize=10)
def jewellery(pattern):
    # Pale velvet busts, a necklace made up of linked beads and an earring tray.
    b=Mesh()
    for j in range(4):
        x=(j-1.5)*.398
        c=IRON if (j+pattern)%3 else MILK
        spindle(b,34,c,x,0,0,.169,.32,[(0,.559),(.18,.82),(.382,1),(.635,.923),(.76,.463),(1,.442)],13,scale=.511)
        for t in range(23):
            u=(t-11)/11.
            z=.085+.151*u*u
            v=-.088+.073*abs(u)**3
            spindle(b,20,BEESWAX if j else BRUSH,x+.095*u,v,z,.0107 if t!=11 else .023,.022 if t!=11 else .046,
                    [(0,.67),(.39,1.),(.76,.899),(1.,.452)],6)
    return b

@lru_cache(maxsize=9)
def tray(k):
    b=Mesh()
    if k==0:return jewellery(k)
    if k==1:
        for i in range(6):handset(b,(i-2.5)*.26,0.,0.,i)
    if k==2:return espresso()
    if k==3:
        # A terracotta row of florist's posies.
        for j in range(5):
            x=(j-2)*.311
            spindle(b,22,OXBLOOD if j%2 else SHELL,x,0,0,.127,.216,[(0,.69),(.7,.95),(.771,1),(.936,1),(1,.931)],9)
            for v in range(5):
                t=v*pi*.4;z=.533+.086*sin(7*j+v)
                end=(x+.094*sin(t),.097*cos(t),z)
                tube(b,59,LAUREL,(x,0,.138),end,.007,5)
                for n in range(5):
                    q=n*pi*.4
                    u=end[0]+.034*cos(q);y=end[1]+.034*sin(q)
                    spindle(b,59,[RED,GOLD,LINEN,PLUM][j%4],u,y,z-.019,.037,.041,
                            [(0,.45),(.46,1),(1,.71)],5,shear=.41)
    if k==4:
        for i in range(10):
            x=(i%5-2)*.26;y=-.143+.257*(i//5)
            spindle(b,22,[PLUM,BLUE,TEAK,SHELL][i%4],x,y,.0,.089,.149,[(0,.748),(.18,.811),(.67,1.),(1.,.929)],10)
            arc(b,22,CREAM,x+.083,y,.089,.044,-pi/2,pi/2,.022,.018,9)
            tube(b,22,CREAM,(x,y,.15),(x,y,.152),.071,10)
    if k==5:
        for i in range(4):
            x=(i-1.5)*.413
            for j in range(2+i):
                box(b,59,[SHELL,PLUM,INDIGO,GREEN,UMBER][(i+j)%5],x-.01*j,.0,.022+.031*j,.231,.332,.031)
                box(b,22,LINEN,x-.01*j,-.005,.022+.031*j,.233,.324,.023)
                box(b,59,INDIGO,x-.01*j,-.043,.039+.031*j,.177,.026,.004)
    return b

TITLES=(('日晖珠宝','SOLANA   /   JEWELS','#513c29'),('潮汐数码','TIDAL   /   MOBILE','#173949'),
        ('云端咖啡','CLOUD   /   COFFEE','#6c3621'),('棕榈花铺','PALM   /   FLOWERS','#204c3d'),
        ('青瓷器物','CELADON   /   HOME','#153e41'),('绿庭书屋','GREEN   /   BOOKS','#28482a'))

@indoor
def vendor(s,k,upper=False):
    g,b=Mesh(),Mesh()
    c=[TEAK,INDIGO,OXBLOOD,BOTTLE,COAST,LAUREL][k]
    a=2.194
    cap(g,59,c,0.,3.131,.046,2*a,.193,3.194)
    cap(g,4,WOOD,0.,1.587,.0,a*2.,3.292,.04)
    cap(g,59,c,0.,1.397,3.034,4.645,3.699,.321)
    for sign in (-1,1):
        x=sign*a
        cap(g,20,BRUSH,x,1.563,0.,.118,3.311,.462)
        cap(g,19,GLASS,x,1.561,.46,.041,3.11,2.529)
        for y in (.038,1.55,3.065):
            cap(g,20,c,x,y,0.,.067,.094,3.221)
        box(b,9,BEESWAX,x,1.539,1.187,.082,3.162,.088)
        box(b,67,WHITE,x*.562,.906,3.011,1.052,.317,.078)
    # Three-sided service counter, with an open end for staff.
    x=.472
    cap(g,4,WOOD,x,.973,.018,3.19,.749,.899)
    cap(b,59,c,x,.584,.193,3.136,.037,.683)
    cap(g,22,SHELL,x,.978,.906,3.263,.846,.081)
    if k in (0,3,4):
        cap(b,19,GLASS,.74,.976,.986,2.406,.659,.427 if not k else .707)
        for side in (-1,1):cap(b,20,BEESWAX,.74+side*1.21,.679,.974,.023,.027,.452 if not k else .698)
    for i in range(24):
        cap(b,20,BEESWAX,x-1.449+.126*i,.553,.207,.012,.039,.629)
    till(b,-.601,1.007,.992)
    s.sub(.594,.95,.991).put(tray(k),kind=3)
    for j in range(3):
        u=(j-1)*1.318
        cap(g,4,WOOD,u,2.807,.0,1.296,.373,.873)
        for i in range(3):
            z=.911+i*.469
            cap(g,4,TEAK,u,2.801,z,1.293,.454,.046)
            stock(b,u,2.809,z+.046,1.167,.161,j*3+i+k)
            box(b,12,BEESWAX,u,2.587,z-.017,1.258,.041,.044)
    title,sub,ink=TITLES[k]
    named(s.sub(0,-.529,3.028),title,3.844,.721,ink,second=sub,style='plain')
    named(s.sub(0,2.958,2.571),sub,2.886,.428,ink,style='plain',kind=3)
    if not upper or k%2:
        spot(s,-.489,1.858,-87.,[19,4,20,18,3,19][k],.045,RETAIL)
        spot(s,.701,-.317,92.,-1,.017,RETAIL,clip=TALK)
    s.put(g,10,True);s.put(b,3)
    if not upper:footprint(s,.442,.84,3.151,.953,0)
    s.scene.stats['mall_counters']+=1

def edge(s,j):
    # Separate the long glass wings into bays and mark the edge of each slab.
    g,b=Mesh(),Mesh()
    n=3 if j<3 else 2
    c=PAINT[j]
    for k in range(n):
        z=3.8*k
        cap(g,20,c,0,-.217,z+3.329,42.526,.464,.486)
        cap(b,20,BRUSH,0,-.459,z+3.371,42.514,.171,.104)
        for i in range(-5,6):
            x=i*3.481
            if j==0:
                cap(g,0,CREAM,x,-.283,z,.477,.465,3.802)
                for a in (-.142,.142):cap(b,20,COPPER,x+a,-.548,z+.335,.058,.1,2.991)
            elif j==1:
                d=1.359 if (i+k)%2 else -1.359
                g.beam(20,c,(x-d,-.25,z),(x+d,-.25,z+3.647),.428,.157,(0.,1.,0.))
            elif j==2:
                for a in range(6):
                    u=x-.688+a*.285
                    cap(g,4,WOOD,u,-.306,z,.147,.433,3.738)
            elif j==3:
                cap(g,51,(.421,.148,.086),x,-.261,z,.72,.532,3.8)
                cap(g,51,(.421,.148,.086),x,-.212,z,3.481,.365,.739)
                cap(b,0,SHELL,x,-.285,z+.681,3.36,.448,.126)
                for q in (-.8,.8):cap(b,9,IRON,x+q,-.215,z+.741,.063,.149,2.754)
                box(b,9,IRON,x,-.219,z+2.149,3.471,.142,.094)
            else:
                box(g,20,INDIGO,x,-.273,z+1.916,.188,.38,3.835)
                for a in range(7):box(b,20,BRUSH,x,-.394,z+2.175+a*.161,3.467,.286,.071)
    cap(g,0,STONE,0,-.272,-.061,42.42,.442,.488)
    for a in (-1,1):
        for x in (19.13,20.693):
            cap(g,20,IRON,a*x,-.319,0.,.187,.371,3.843*n)
    s.put(g,11);s.put(b,1)

def landings(p,mask,models,pages):
    """Notch the wavy balcony where the old slab crossed the stair.

    Match the building's own shell on each street plan. Only the rim of
    the broad horizontal tiles changes. The treads and glass stay in place.
    At the upper landings pull furniture sets back towards the rear wall.
    """
    sites=[Local(p,(x,y,z),pi/2-a) for x,y,z,a,*_ in PORTALS[:3]]
    centres=np.array([s.origin[:2] for s in sites])
    fixed=set()
    for page,(kind,u,w,records) in enumerate(pages):
        if kind not in (3,10,17,18):continue
        if np.min(np.sum((centres-[u,w])**2,axis=1))>85.**2:continue
        for n,row in enumerate(records):
            idx,m=map(int,row[:2].view('<i4'))
            if idx<0 or (kind==10 and m not in (0,7,22)):continue
            xy=row[[9,17]]
            ds=np.sum((centres-xy)**2,axis=1)
            j=int(np.argmin(ds))
            if kind==10 and m in (0,7):
                # The buried road shoulder follows a former diagonal lane
                # underneath Green Arcade. Its steep kerb used to stick
                # 5 cm through the ground floor. Lower only survey tiles
                # inside this building. Preserve the functioning street.
                if j!=2 or ds[j]>42.**2 or abs(row[13])>.001:continue
                s=sites[j]
                v,f=models[idx]
                if np.max(v[:,1])-s.origin[2]>.32 or np.min(v[:,1])-s.origin[2]<-1.1:continue
                tr=row[6:].copy()
                if not np.allclose(tr[:12].reshape(3,4)[:,:3],np.eye(3),atol=.0001):continue
                q=s.local(v[:,[0,2]]+xy)
                edge=np.max(abs(q)-[11.93,20.96],axis=1)
                off=np.clip((1.74-edge)*.5,0.,1.)*.198
                if not off.any():continue
                v=v.copy()
                v[:,1]-=off
                p.revisions[mask].append((page,n,idx,m))
                p.add(v,f,m,tr,10,True,row[3:6],mask)
                p.stats['indoor_gutter_vertices']+=int((off>0).sum())
                continue
            if ds[j]>27.**2:continue
            s=sites[j];tr=row[6:].copy()
            if kind==10:
                if ds[j]>.12**2:continue
                v,f=models[idx]
                if len(v) not in (2932,1444):continue
                assert np.allclose(np.abs(tr[0:3:2]),np.abs([sin(PORTALS[j][3]),cos(PORTALS[j][3])]),atol=.001)
                # The survey mirrors X. Coordinates are stored X,Z,Y.
                strips=v[f.reshape(-1,3),:3]
                tri=(np.ptp(strips[:,:,1],1)<.002)&(strips[:,0,1]>3.79)
                tri&=(np.ptp(strips[:,:,0],1)>5.9)&(np.ptp(strips[:,:,2],1)<1.01)
                edge=np.unique(f.reshape(-1,3)[tri])
                x,z,y=v[edge,:3].T
                edge=edge[(y>=9.99)&(y<=17.01)&(abs(x)<5.574)]
                assert len(edge)>3
                v=v.copy()
                v[edge,0]=np.sign(v[edge,0])*5.574
                fixed.add(j)
                p.stats['mall_landing_edges']+=len(edge)
            elif kind==3:
                if idx not in (1405,1407,1409):continue
                x,y=s.local(xy)
                if abs(abs(x)-7.91)>.08 or min(abs(y+2.88),abs(y-4.12))>.095:continue
                if y>0 and row[13]-s.origin[2]>1.:continue
                # Slide planters toward the daylight column at the end
                # of each bay. Preserve their moulding, foliage and tint.
                v,f=models[idx]
                shift=(6.166 if y>0 else -6.128)-y
                tr[[3,11]]+=s.xy(0.,shift)-s.origin[:2]
            else:
                x,y=s.local(xy)
                if abs(y-18.4)>.07 or abs(abs(x)-4.4)>.14 or abs(row[13]-s.origin[2]-7.6)>.08:continue
                v,f=models[idx]
                tr[[3,11]]+=s.xy(0.,1.161)-s.origin[:2]
                p.stats['moved_landing_furniture']+=1
            p.revisions[mask].append((page,n,idx,m))
            # A moved table still has collision, small items are visual only.
            solid=kind in (10,18)
            p.add(v,f,m,tr,10 if solid else 3,solid,row[3:6],mask)
    assert len(fixed)==len(sites),(mask,fixed)

def bridge(s):
    # The central void in the palm house previously left two opposing
    # landings with a six metre drop between them.
    g,b=Mesh(),Mesh()
    box(g,0,SHELL,0.,9.0,3.668,6.174,2.166,.264)
    for sign in (-1,1):
        y=9.+sign*1.071
        box(g,20,COAST,0,y,3.651,6.242,.126,.328)
        box(g,19,GLASS,0,y,4.326,6.101,.042,1.074)
        box(g,20,BEESWAX,0,y,4.879,6.202,.078,.082)
        box(b,67,WHITE,0,y,3.47,5.996,.074,.037)
        for x in range(-3,4):box(b,20,BRUSH,x,y,4.317,.044,.079,1.133)
    s.put(g,10,True);s.put(b,1)

def interior(s,j):
    b=Mesh()
    c=PAINT[j]
    for a in (-1,1):
        for k,y in enumerate((-3.754,3.522)):
            kind=(1 if a<0 else 0)+2*j if not k else ((3-j)*2+(1 if a<0 else 2))%6
            vendor(s.sub(8.394*a,y,.01,-a*pi/2),kind)
        for k in range(1,3):
            kind=(j*2+(0 if a==1 else 3)+k)%6
            vendor(s.sub(8.394*a,-3.754,.013+k*3.8,-a*pi/2),kind,True)
        for k in range(3):
            # Vertical shop finders at the edge of the balcony.
            for y in (-15.971,1.798,14.743):
                x=6.404+.047*sin(y)
                z=3.8*k
                box(b,20,BRUSH,a*x,y,z+2.696,.798,.138,.064)
                box(b,59,c,a*x,y,z+2.294,.428,.108,.812)
                for side in (-1,1):
                    s.scene.atlas.label(b,str(k+1)+'F',(a*x,y+side*.068,z+2.284),.391,.773,'#143044','#eee4ce',(0,side,0),style='plain')
        walk(s,a*2.701,-19.219,a*2.381,-8.133,.018,mesh=-1,hours=RETAIL)
        walk(s,a*6.803,-9.571,a*6.596,-2.832,.021,mesh=-1,hours=RETAIL)
        walk(s,a*3.448,3.874,a*4.088,8.931,.021,mesh=-1,hours=RETAIL)
        for y in (-19.96,-16.974):
            cap(b,9,BRUSH,a*1.447,y,3.023,.043,.044,.548)
    named(s.sub(0,-19.96,2.942),'一层  零售     /    二层  生活     /    三层  餐饮',4.639,.583,PORTALS[j][-1],style='plain',back=True)
    named(s.sub(0,-16.974,2.962,pi),'出口   /   '+('M1    地铁' if j==0 else 'WAY OUT'),3.933,.533,'#145036',style='plain',back=True)
    if j==1:bridge(s)
    # Stainless tread nosings remain slightly proud of the walkable steps.
    for a in (-1,1):
        for k in range(2):
            for i in range(22):
                y=10.416+i*.3;z=k*3.8+(i+1)*3.8/22.
                box(b,20,BRUSH,a*4.32,y,z+.002,2.073,.035,.009)
                for q in (-1,1):box(b,59,GOLD,a*4.32+q*.951,y+.129,z+.006,.048,.281,.007)
    for side in (-1,1):
        # Fit the landing lights to the existing 3.80 m shop storeys.
        for k in range(2):
            for y in (-9.221,3.131,10.216):
                box(b,20,ALLOY,side*8.732,y,k*3.8+3.381,4.797,.219,.073)
                box(b,67,MILK,side*8.732,y,k*3.8+3.336,4.666,.169,.046)
    if j==0:
        s.scene.destination('日光商场 · 首饰与数码',s,1.29,-3.63,.04)
    if j==1:
        s.scene.destination('棕榈中庭 · 花铺与咖啡',s,1.24,-3.43,.04)
    if j==2:
        s.scene.destination('绿庭商廊 · 书屋与青瓷',s,1.29,-3.38,.04)
    s.put(b,1)
    s.scene.stats['galleries']+=1

def galleries(p):
    for j,(x,y,z,turn,*_) in enumerate(PORTALS):
        s=Local(p,(x,y,z),pi/2-turn)
        g,b=Mesh(),Mesh()
        if j==0:solana(s,g,b)
        elif j==3:loft(s,g,b)
        else:veil(s,g,b,j)
        s.put(g,10,True);s.put(b,1)
        for side in (-1,1):edge(s.sub(side*12.,0,0,side*pi/2),j)
        if j<3:interior(s,j)
        p.stats['improved_halls']+=1
