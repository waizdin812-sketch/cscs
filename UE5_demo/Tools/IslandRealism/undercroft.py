"""Survey of the improvised undercroft. The node graph is purely a build
tool. Collision is on the actual unequal slopes, turns and broken openings.
Changing a station updates its two adjoining passage ends, light positions,
recess triggers, the proof walks and the corresponding door in one place.
"""
from feverwood import *
from collections import deque,defaultdict
from math import atan2
from random import Random
import struct

FIRST=(0,-1)
THEATRE=(-3,5)
ISOLATION=(3,5)
TARGETS=(THEATRE,ISOLATION)
DOWN=.17
FLIGHT=DOWN*16
LOW=PLANE-4.*FLIGHT
CEIL=2.858
WIDTH=1.237
LEVEL=40.219
NEIGHBOURS=((1,0),(0,1),(-1,0),(0,-1))
MOULD=(.039,.081,.065)
WAX=(.309,.359,.334)
PEEL=(.279,.284,.246)
MILD=(.146,.261,.221)
STAIN=(.043,.072,.069)
WATER=(.064,.079,.072)
CABLE=(.057,.046,.039)
TILE=(.316,.349,.297)
HAZE=(.583,.812,.739)
OXIDE=(.277,.113,.057)
TAR=(.027,.027,.021)

def adjacent(h):
    for i,j in NEIGHBOURS:yield h[0]+i,h[1]+j

def pair(i,j):return tuple(sorted((i,j)))

def links(edges):
    result=defaultdict(list)
    for i,j in edges:result[i].append(j);result[j].append(i)
    return result

def itinerary(steps,h,end):
    # Breadth-first itinerary, only for the generated audit.
    found={h:None}
    pending=deque([h])
    while pending:
        k=pending.popleft()
        if k==end:
            route=[k]
            while found[k]!=None:k=found[k];route.append(k)
            return list(reversed(route))
        for j in steps[k]:
            if j not in found:found[j]=k;pending.append(j)
    return []

def tunnels():
    fields=[(x,y)for y in range(-5,6) for x in range(-5,6) if (x,y)!=(0,0)]
    pool=set(fields)
    rng=Random(917263)
    # Grow away from the entry, jumping back to an older fork. Keep the
    # two sealed wards deep in different branches, with no straight run.
    for attempt in range(200):
        unused=pool-{FIRST}
        choices=[FIRST]
        tree=[]
        while choices:
            node=choices[-1] if rng.random()<.871 else rng.choice(choices)
            options=[q for q in adjacent(node) if q in unused]
            if not options:choices.remove(node);continue
            dest=rng.choice(options);tree.append(pair(node,dest));unused.remove(dest);choices.append(dest)
        old=links(tree)
        paths=[itinerary(old,FIRST,end) for end in TARGETS]
        if min(map(len,paths))>=26 and sum(len(old[q])==1 for q in fields)>=23:break
    assert not unused and len(tree)==len(fields)-1
    extra=[(i,j) for i in fields for j in adjacent(i)if i<j and j in pool and (i,j)not in tree and not {i,j}&{FIRST,*TARGETS}]
    rng.shuffle(extra)
    holes=[]
    for i,j in extra:
        if len(itinerary(links(tree+holes),i,j))<10:continue
        new=links(tree+holes+[(i,j)])
        if min(len(itinerary(new,FIRST,h))for h in TARGETS)<15:continue
        holes.append((i,j))
        if len(holes)==6:break
    assert len(holes)==6
    graph=links(tree+holes)
    crawl=[]
    for end in TARGETS:
        path=itinerary(graph,FIRST,end)
        options=[pair(i,j)for i,j in zip(path[2:-2],path[3:-1])if pair(i,j) in tree and pair(i,j)not in crawl]
        if options:crawl.append(rng.choice(options))
    other=[p for p in tree if p not in crawl and not set(p)&{FIRST,*TARGETS} and len(graph[p[0]])<3]
    crawl+=rng.sample(other,8-len(crawl))
    locations={}
    for i,j in fields:
        x=i*7.54+rng.uniform(-1.121,1.013)
        y=j*7.289+rng.uniform(-.981,.982)
        z=LOW+.82*sin(.613*i+.626*j)+.39*cos(j*.821-1.617*i)+rng.uniform(-.24,.24)
        if (i,j)in TARGETS:x,y,z=i*7.54,36.706,LOW+(.272 if i>0 else -.463)
        if (i,j)==FIRST:x,y,z=.958,-7.728,LOW
        locations[i,j]=np.array([x,y,z])
    return locations,tree+holes,graph,holes,crawl

def edge(loc,i,j):
    # A sheared corridor meets axis-aligned rooms exactly, without T-gaps.
    # Only one local dimension varies over a cross-section.
    u,v=loc[i],loc[j]
    along=np.array([j[0]-i[0],j[1]-i[1],0.])
    right=np.array([along[1],-along[0],0.])
    a=u+along*WIDTH
    b=v-along*WIDTH
    return a,b,right

def summary(p):
    loc,allways,graph,holes,crawl=tunnels()
    s=survey(p)
    grades=[]
    rows=[]
    for n,(i,j) in enumerate(allways):
        a,b,e=edge(loc,i,j)
        span=np.linalg.norm((b-a)[:2])
        grade=abs((b-a)[2])/span
        grades.append(grade)
        kind='breach' if (i,j) in holes else 'crawl' if (i,j) in crawl else 'hall'
        rows.append((n,kind,*i,*j,*np.round(a,4),*np.round(b,4),round(grade,3)))
    assert max(grades)<.51
    p.stats['cellar_forks']=sum(len(q)>=3 for q in graph.values())
    p.stats['cellar_blind_ends']=sum(len(graph[v])==1 and v not in (*TARGETS,FIRST)for v in loc)
    p.stats['cellar_edges']=len(allways)
    p.stats['cellar_breaches']=len(holes)
    p.stats['cellar_crouch']=len(crawl)
    p.stats['cellar_run_m']=round(sum(np.linalg.norm(loc[i]-loc[j])for i,j in allways))
    print('wards topology',len(loc),len(allways),'blind',p.stats['cellar_blind_ends'],'junctions',p.stats['cellar_forks'],
          'm',p.stats['cellar_run_m'],'grades',round(max(grades),4))
    if p.out.is_dir():
        with (p.out.parent/'Infirmary.tsv').open('w')as f:
            print('edge','type','ix','iy','jx','jy','ax','ay','az','bx','by','bz','slope',sep='\t',file=f)
            for row in rows:print(*row,sep='\t',file=f)
    for end in TARGETS:
        path=itinerary(graph,FIRST,end)
        length=sum(np.linalg.norm(loc[i]-loc[j])for i,j in zip(path,path[1:]))
        full=itinerary(links([v for v in allways if v not in holes]),FIRST,end)
        print('ward route',end,'length',round(length,1),'original',round(sum(np.linalg.norm(loc[i]-loc[j])for i,j in zip(full,full[1:])),1))
        p.stats['cellar_to_%s_m'%('isolation'if end==ISOLATION else 'theatre')]=round(length)

UP=np.array([.0,.0,1.])
X=np.array([1.,.0,.0])
Y=np.array([.0,1.,.0])

def reach(s,a,b):
    # Tile origins are metres. Keep a coordinate frame per passage for
    # sub-centimetre details and to avoid loading the maze at a distance.
    q=(a+b)*.5
    return s.sub(*q),a-q,b-q

def wall(g,b,a,d,inward,k,rng):
    u=rng.uniform
    lift=UP*CEIL
    m=53 if k%5 else 3
    g.face(m,tint(MORTAR,u(.69,1.03)),[a,d,d+lift,a+lift],normal=inward)
    def q(r,z,bias=.013):return a+(d-a)*r+inward*bias+UP*z
    def strip(slot,c,low,high,depth):
        b.face(slot,c,[q(0,low,depth),q(1,low,depth),q(1,high,depth),q(0,high,depth)],normal=inward)
    strip(59,tint(MILD,u(.683,1.03)),.06,1.218,.009)
    strip(9,CABLE,.0,.087,.023)
    strip(59,ALGAE,1.21,1.26,.016)
    strip(59,PEEL,1.273,1.31,.015)
    # Plaster has delaminated at several heights. Make irregular exposed
    # patches and mineral streaks from roof to base, not a tinted rectangle.
    for j in range(4):
        x=u(.104,.864)
        z=u(.28,1.02) if j else u(1.5,2.226)
        rx=u(.021,.111)
        ry=u(.124,.422)
        c=tint(PEEL if j%2==0 else MOULD,u(.577,1.061))
        loop=[]
        for n in range(21):
            phi=pi*2.*n/21
            radius=.79+.16*sin(phi*3.7+k)+u(-.213,.163)
            loop.append(q(x+rx*cos(phi)*radius,max(.0,z+ry*sin(phi)*radius),.021+j*.001))
        for n,v in enumerate(loop):
            b.face(53,c,[q(x,z,.021+j*.001),loop[n-1],v],normal=inward)
            if n%4==1:
                m=v+inward*.002
                b.face(36,tint(c,.811),[m,m+(d-a)*.00247,m+(d-a)*.0011-UP*u(.042,.213)],normal=inward)
    for j in range(9):
        t=u(.069,.92)
        width=u(.002,.031)
        high,low=(2.857,u(.17,2.717)) if j<6 else (u(.19,.638),.0)
        b.face(36,tint(STAIN,u(.416,1.186)),[q(t-width,high,.029),q(t+width,high,.029),q(t+.013,low,.027)],normal=inward)
    # Thin crack and a second short fracture diverging from it.
    x=u(.16,.78)
    points=[q(x+.043*sin(j*2.321+k*.85),2.641-.247*j,.035)for j in range(8)]
    for p,r in zip(points,points[1:]):b.face(9,TAR,[p,p+(d-a)*.002,r+(d-a)*.001,r],normal=inward)
    b.face(9,TAR,[points[4],points[4]+UP*.018,points[5]+(d-a)*.09],normal=inward)

def leak(b,a,d,right,k):
    rng=np.random.default_rng(k+52808)
    u=rng.uniform
    # Water follows the slope of the floor and laps against one wall.
    for side in (-1,1):
        if u(.0,1.)<.226:continue
        t=u(.32,.68)
        width=min(t,.99-t)*u(.28,.987)
        depth=u(.311,.989)
        p=a+(d-a)*t+right*side*(WIDTH-.168)+.011*UP
        c=tint(WATER,u(.48,.921))
        for q in range(3):
            cf=p if not q else p+right*side*(-depth*u(.71,1.34))+(d-a)*width*u(-.956,.944)
            rx,ry=(width,depth) if not q else (width*u(.066,.193),depth*u(.048,.139))
            count=43 if not q else 9
            ring=[]
            for j in range(count):
                phase=j*2.*pi/count
                spread=(.82+.13*sin(3*phase+k)+.093*sin(7*phase+q)+u(-.071,.077))
                dz=(d-a)*cos(phase)*rx*spread
                inward=right*side*min(.166,ry*sin(phase)*spread)
                ring.append(cf+dz+inward)
            for j,v in enumerate(ring):
                b.face(72,c,[cf,ring[j-1],v],normal=UP)
                if not q:
                    wet=cf-UP*.003+(v-cf)*1.097
                    prior=cf-UP*.003+(ring[j-1]-cf)*1.097
                    b.face(36,tint(WAX,.463),[ring[j-1]-UP*.003,v-UP*.003,wet,prior],normal=UP)
    if k%3==1:
        pos=a*.39+d*.61+right*.619
        tube(b,9,OXIDE,pos+UP*2.781,pos+UP*2.333,.063,7)
        for j in range(4):
            z=(.2+j)*.573
            tube(b,70,HAZE,pos+UP*z,pos+UP*(z+.064),.013,4,.004)

@lru_cache(maxsize=16)
def luminaire(k,working=True):
    b=Mesh()
    box(b,9,RUST,.0,.0,.0,1.06,.344,.126)
    for side in (-1,1):
        if working:
            box(b,67,tint(HAZE,.62+.05*(k%4)),.0,side*.067,-.081,.927,.081,.027)
        elif side>0:
            tube(b,20,PEEL,(-.451,.056,-.086),(.271,.034,-.247),.026,7)
        for j in range(3):
            x=(j-1)*.411
            b.beam(9,CHAR,(x,-.184,-.112),(x,.184,-.112),.017,.019,(1.,0.,0.))
    return b

def junction(s,p,dirs,k,rng):
    g,b=Mesh(),Mesh()
    x=WIDTH
    corners=[np.array(q)for q in ((-x,-x,.0),(x,-x,.0),(x,x,.0),(-x,x,.0))]
    g.face(0,TILE,corners,normal=UP)
    # The separate sloped floor ends and flat hub are transformed from
    # different local frames. Back the joint with 19 mm of bearing concrete
    # on all four sides, 4 mm below the finish. This avoids sub-mm cracks
    # after UE packs the two components into single precision for Chaos.
    box(g,32,BLACK,.0,.0,-.061,2*x+.038,2*x+.038,.114)
    g.face(53,MINERAL,np.asarray(corners)+UP*CEIL,normal=-UP)
    for i,m in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
        n=np.array([*m,.0])
        if m in dirs:continue
        a=corners[i]
        d=corners[(i+1)%4]
        wall(g,b,a,d,-n,k+i,rng)
        if len(dirs)==1 or (k+i)%8==0:
            # Dead-end service boards and disused call stations.
            t=s.sub(*(n*(x-.071)),atan2(-m[0],m[1]))
            b0=Mesh()
            box(b0,9,CHAR,.0,.0,1.66,.843,.119,.75)
            box(b0,9,STALE,.0,-.063,1.66,.747,.082,.648)
            for j in range(5):
                box(b0,9,BLACK,-.244,-.11,1.883-.051*j,.174,.028,.017)
                box(b0,9,BLACK,.017+.069*j,-.119,1.538,.05,.043,.116)
            for j in range(3):
                tube(b0,9,RUST,(.135*j-.187,.0,.071),(.135*j-.187,.0,1.388),.032,6)
            t.put(b0,1)
    if k%3==0:leak(b,np.array([.0,-x,.0]),np.array([.0,x,.0]),X,k)
    s.put(g,10,True);s.put(b,1)
    s.sub(.0,.0,CEIL-.104).put(luminaire(k%8,k%4==0 or p in TARGETS or p==FIRST),1)
    if len(dirs)==1 and k%4:
        s.sub(-.719,.58,.067,.33*k).put(decay.broken(k%9,.51),1)
    if len(dirs)>2 and k%3==1:sound(s,'Duct',.891,.821,2.491,11.,.141,1.,pitch=.71+.22*cos(k*.54)**2)

def conduit(b,a,d,right,k):
    # A mix of slung electrical service, cold water line and rusty hot return.
    base=right*(WIDTH-.139)*(-1 if k%3==0 else 1)
    for j,(r,c) in enumerate(((.091,RUST),(.054,CHAR),(.033,WAX))):
        delta=base+UP*(2.473-j*.202)
        tube(b,9,c,a+delta,d+delta,r,7)
        for h in (.057,.713):
            p=a+(d-a)*h+delta
            tube(b,9,CHAR,p,p+(d-a)*.028,r*1.28,7)
    for t in (.07,.721):
        p=a+(d-a)*t+base*.891
        b.beam(9,OXIDE,p+UP*1.961,p+UP*2.831,.068,.046)
        for h in (2.038,2.223,2.369):
            b.beam(9,CHAR,p+UP*h,p+UP*h+.21*base,.057,.046,(.0,.0,1.))
    depth=.371+.127*sin(k*.563)
    for j in range(2):
        delta=base*.571+UP*(2.721+j*.049)
        decay.sag(b,9,CABLE,a+delta,d+delta,depth+.121*j,.022,7)
    if k%5==2:
        p=(a+d)*.5-.873*base
        for j in range(3):
            end=p+right*.04*j+UP*(.912+.381*cos(k+j))
            b.beam(9,CABLE,p+UP*2.829,end,.024,.021)

def tunnel(s,i,j,loc,k,kind,rng):
    a,b,key=edge(loc,i,j)
    t,start,end=reach(s,a,b)
    g,d=Mesh(),Mesh()
    w=WIDTH*key
    slab=[start-w,start+w,end+w,end-w]
    floor=60 if k%7==3 else 0
    g.face(floor,tint(TILE,.83+.11*sin(k)),slab,normal=UP)
    g.face(53,MINERAL,np.array(slab)+UP*CEIL,normal=-UP)
    for r in (-1,1):
        wall(g,d,start+r*w,end+r*w,-r*key,k,rng)
    conduit(d,start,end,key,k)
    if k%4!=2:leak(d,start,end,key,k+580)
    t.put(g,10,True);t.put(d,1)
    u=atan2(key[1],key[0])
    axis=t.sub(.0,.0,.0,u)
    if kind=='crawl':squeeze(axis,k)
    elif kind=='breach':hole(axis,k)
    elif k%5==3:rustgate(axis,k)
    elif k%4==1:axis.sub(.0,.0,2.761).put(luminaire(k%8,k%8==1),1)
    if k%9==7:sound(t,'Seep',.37,.019,1.61,15.,.169,2.,pitch=.746+.137*cos(k))
    # Follow the centre of the sloping floor. Include both intersections.
    trace(s,'{}_{:03}'.format(kind,k),[loc[i]+.027*UP,a+.027*UP,b+.027*UP,loc[j]+.027*UP])
    return a,b

def squeeze(s,k):
    g,b=Mesh(),Mesh()
    top=1.476 if k==56 else 1.342+.054*sin(k)
    # A collapsed galvanised return plenum. This mesh actually blocks
    # standing capsules. Its underside clears a crouched head on the slope.
    box(g,55,STALE,.0,.0,(top+2.99)*.5,3.061,1.761,2.99-top)
    for side in (-1,1):
        for z in (top+.047,top+.361,top+1.16):
            box(b,9,RUST,.0,.886*side,z,2.899,.049,.086)
        for r in (-1,1):
            tube(b,9,OXIDE,(r*.963,.902*side,top+.06),(r*.834,.956*side,2.913),.06,7)
            box(b,9,CHAR,.847*r,.717*side,top-.029,.063,.361,.062)
        for j in range(12):
            x=-.989+.171*j
            b.beam(59,STRIPE,(x-.067,.922*side,top+.234),(x+.082,.922*side,top+.081),.087,.013)
    for x in (-.632,.537):box(b,9,MINERAL,x,.0,top-.019,.063,1.753,.049)
    s.put(g,10,True);s.put(b,1)
    for side in (-1,1):
        named(s.sub(.0,side*.94,top+.762,pi if side>0 else .0),'低 头',.983,.457,
            '#563520','#dfd7ad',second='CTRL   /   1.3 m',material=9,frame=RUST)
    sound(s,'Duct',.5,.41,1.164,8.,.24,1.,pitch=.581+.022*(k%4))

def hole(s,k):
    g,b=Mesh(),Mesh()
    rng=np.random.default_rng(k+41859)
    for side in (-1,1):
        for j in range(12):
            w=.671+.133*sin(k*j*1.46)+(.341 if j>9 else .0)
            z=-.26+.263*j
            box(g,1,tint(MINERAL if j%3 else RUST,.813+.091*cos(j)),side*(1.421-w*.5),.0,z,w,.36,.268)
            for h in (-1,1):
                x=side*(1.444-w)
                b.beam(9,OXIDE,(x+side*.293,.184*h,z),(x-.117*side,.211*h,z-.121),.021,.023)
                c=tint(PEEL,rng.uniform(.719,1.088))
                b.face(53,c,[(x,.184*h,z+.127),(side*1.33,.184*h,z+.13),(side*1.33,.184*h,z-.133),
                    (x+side*rng.uniform(.029,.314),.184*h,z-.127)],normal=(0,h,0))
        for j in range(5):
            x=side*rng.uniform(.816,1.091)
            y=rng.uniform(-.712,.634)
            box(b,1,STRIPE,x,y,.023,.214,.139,.19)
    box(g,53,MINERAL,.0,.0,2.828,2.93,.438,1.024)
    for j in range(5):
        x=rng.uniform(-.493,.493)
        b.beam(9,OXIDE,(x,.0,2.639),(x+.13,.132,2.18+.173*sin(k+j)),.021,.022)
    decay.sag(b,9,TAR,(-1.,-.216,2.57),(.73,-.237,2.43),.356)
    s.put(g,10,True);s.put(b,1)

def rustgate(s,k):
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        box(g,9,OXIDE,side*1.012,.0,1.17,.147,.271,3.115)
        for z in (.316,2.02):
            box(b,9,BLACK,1.012*side,-.13,z,.093,.186,.236)
    box(g,9,RUST,.0,.0,2.587,2.674,.233,.212)
    s.put(g,10,True);s.put(b,1)
    # Half-open, warped leaf, bars still attached to the broken grille.
    t=s.sub(.939*(-1)**k,.0,.0,.117*sin(k))
    m=Mesh()
    box(m,9,STALE,.0,.622,.561,.091,1.264,1.111)
    box(m,9,CHAR,.0,.641,2.163,.099,1.278,.261)
    for y in (.03,1.218):box(m,9,RUST,.0,y,1.064,.11,.079,2.254)
    for y in (.237,.491,.879,.99):
        m.beam(9,OXIDE,(.0,y,1.08),(.0,y+.114,1.75+.363*cos(y*14.7+k)),.027,.033)
    t.put(m,10,True)

def maze(p):
    summary(p)
    loc,allways,graph,holes,crawl=tunnels()
    s=survey(p)
    rng=np.random.default_rng(106322)
    for k,(node,h) in enumerate(loc.items()):
        openings={(i-node[0],j-node[1])for i,j in graph[node]}
        if node in TARGETS or node==FIRST:openings.add((0,1))
        junction(s.sub(*h),node,openings,k,rng)
    p.breaches=[]
    for k,(i,j)in enumerate(allways):
        kind='crawl'if (i,j)in crawl else 'breach'if (i,j)in holes else 'passage'
        a,b=tunnel(s,i,j,loc,k,kind,rng)
        if (i,j)in holes[::2]:
            lip=s.sub(*((a+b)*.5)).origin
            recess=s.sub(*loc[j]).origin
            p.breaches.append((lip,recess))
    p.stats['cellar_recesses']=len(p.breaches)
    for end,tag in zip(TARGETS,('theatre','isolation')):
        x,y,z=loc[end]
        # Short level approach between the last junction and the ward seal.
        t=s.sub(x,y,z)
        g,b=Mesh(),Mesh()
        d=LEVEL-y
        lo=np.array([.0,WIDTH,.0]);hi=np.array([.0,d,.0])
        for side in (-1,1):
            wall(g,b,lo+X*side*WIDTH,hi+X*side*WIDTH,-X*side,9,rng)
        for r,slot,c,o in ((.0,0,TILE,UP),(CEIL,53,MORTAR,-UP)):
            g.face(slot,c,[v+UP*r for v in (lo-X*WIDTH,lo+X*WIDTH,hi+X*WIDTH,hi-X*WIDTH)],normal=o)
        t.put(g,10,True);t.put(b,1)
        trace(t,'to_'+tag,[(.0,.0,.027),(.0,d-.725,.027)])
