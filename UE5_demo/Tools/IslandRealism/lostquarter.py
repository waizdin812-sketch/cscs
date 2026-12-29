"""Old Shui Kou. An empty, walkable town on the east arm of the cape."""
from decay import *
from southpass import OLD
from porttown import trace
import yards,fleet
from functools import lru_cache

ASHLAR=(.307,.316,.298)
BLEACH=(.472,.451,.369)
PAINT=(.142,.206,.21)
NIGHT=(.036,.047,.043)
LINING=(.366,.304,.216)

@lru_cache(maxsize=3)
def junk(k):
    g,b=Mesh(),Mesh()
    body=(PAINT,OXIDE,LINING)[k]
    high=1.426 if not k else 1.847 if k==2 else 1.31
    back=2.087 if k==2 else 1.343
    front=-1.249 if k!=2 else -1.731
    fleet.mould(g,body,[(.198,.763,-2.241,2.198),(.474,.938,-2.341,2.37),
                        (.758,.925,-2.289,2.32),(.828,.876,-2.158,2.177)],9)
    for a in (-1,1):
        # Open window pillars. No mirrors, clearcoat, intact glass or occupants.
        for u,v in [(front,front+.51),(.149,.149),(back,back-.226)]:
            g.beam(9,body,(.866*a,u,.769),(.746*a,v,high),.086,.078,(1,0,0))
        for y in [-1.472,1.478]:
            if (y<0)==(a>0) or k==0:fleet.tyre(b,a,.897,y,.267)
            else:
                tube(b,9,OXIDE,(.859*a,y,.251),(.993*a,y,.251),.218,12)
                tube(b,9,NIGHT,(.99*a,y,.251),(1.034*a,y,.251),.106,8)
            if y<0:
                tube(b,20,NIGHT,(a*.612,-2.27,.584),(a*.612,-2.42,.584),.156,12)
                tube(b,9,OXIDE,(a*.612,-2.417,.584),(a*.612,-2.422,.584),.084,12)
        for j in range(4):
            box(b,9,OXIDE,.934*a,-.68+.543*j,.593,.022,.461,.077+j*.021)
        box(b,4,DIRT,a*.469,.046,1.034,.663,.164,.525)
        box(b,4,BITUMEN,a*.469,.039,1.324,.46,.13,.164)
    if k!=1:
        fleet.mould(g,body,[(high-.036,.776,front+.37,back-.181),(high+.052,.767,front+.461,back-.269),
                             (high+.089,.696,front+.632,back-.356)],9)
    else:
        g.beam(9,body,(.025,front+.47,high),(.031,back-.185,1.018),1.54,.128,(1,0,0))
        b.beam(9,OXIDE,(-1.074,-2.431,.078),(.837,-2.321,.446),.183,.089)
    box(b,9,NIGHT,.0,-2.362,.583,.812,.072,.261)
    for i in range(7):box(b,9,OXIDE,.108*(i-3),-2.421,.583,.054,.074,.276)
    for j in range(3):box(b,9,OXIDE,.0,2.351,.463+j*.116,1.683,.092,.034)
    return g,b

def wreck(s,k):
    g,b=junk(k%3)
    s.put(g,10,True);s.put(b,1)
    footprint(s,.0,.0,2.117,4.716,0)
    litter(s.sub(.812,-2.226),k)
    s.scene.stats['old_vehicle_shells']+=1

def shell(s,k,floors,title):
    rng=np.random.default_rng(31534+k)
    n=4+k%3;d=10.146+k%3*1.312
    a=4.118;w=n*a
    sx=-w*.5+2.15;sy=d-5.21
    m,c=[(51,LIME),(1,FIREBRICK),(51,LINING),(60,ASHLAR)][k%4]
    g,b,f=Mesh(),Mesh(),Mesh()
    # Use a complete surviving stair on the least damaged side of the block.
    footprint(s,0.,d*.5,w+.46,d+.72,0,0,1)
    cap(g,60,ASHLAR,.0,d*.5,-.323,w+.46,d+.47,.391)
    for j in range(floors):
        z=.068+j*H
        if j:
            length=w-(j-1)*a*.573
            left=-w*.5
            cap(g,60,ASHLAR,left+length*.5,sy*.5,z-.219,length,sy,.219)
            width=length-3.861
            cap(g,60,SLATE,left+length-width*.5,sy+(d-sy)*.5,z-.222,width,d-sy,.222)
            cap(g,0,STONE,left+.222,sy+(d-sy)*.5,z-.22,.444,d-sy,.221)
        for i in range(n+1):
            x=a*(i-n/2)
            if j==floors-1 and i>=n-1:continue
            for side in (.0,d):
                cap(g,60,STONE,x,side,z-.036,.394,.414,H+.026)
        if j+1<floors:stair(g,b,sx,sy,z,60,OXIDE)
        for side in (.0,d):
            for i in range(n):
                x=(i+.5-n*.5)*a
                if j==floors-1 and i>=n-1:continue
                # Sleeper lintels over missing bays. Jagged half-height
                # ends are laid out course by course throughout the interior.
                if j<floors-1 or i==0:
                    cap(g,60,ASHLAR,x,side,z+H-.37,a,.478,.371)
                if j==0 and side==0. and i==1:continue
                if (i+j+k+bool(side))%5==1 or j==floors-1 and i:
                    h=rng.uniform(1.08,3.16)
                    ruin(g,b,x,side,a-.326,z,h,1 if i<2 else -1,rng,m,c)
                    if not side:s.sub(x,-.203,z+h*.71).put(hanging((k+i+j)%5),1)
                    continue
                col=adjust(c,rng.uniform(.74,1.))
                cap(g,m,col,x,side,z,a-.34,.248,.824)
                cap(g,m,col,x,side,z+2.61,a-.34,.248,.691)
                for sg in (-1,1):
                    cap(g,m,col,x+sg*1.536,side,z+.817,.756,.248,1.802)
                box(b,0,STONE,x,side,z+.832,2.423,.331,.066)
                if rng.random()<.75:openframe(b,x,side,z+.848,2.271,1.757,3)
                if rng.random()<.34:
                    b.beam(4,DIRT,(x-1.336,side-.191,z+.962),(x+1.347,side-.175,z+2.127),.055,.223)
                if not side and rng.random()<.32:s.sub(x,-.182,z+2.672).put(hanging((i+k)%5),1)
        cap(g,m,c,-w*.5,d*.5,z,.26,d,H)
        if j+1<floors:
            cap(g,m,c,w*.5,d*.19,z,.274,d*.38,H-.181)
            cap(g,m,c,w*.5,d*.899,z,.274,d*.202,H-.182)
            cap(g,60,ASHLAR,w*.5,d*.5,z+H-.537,.4,d,.451)
        if j+1==floors:
            cap(g,60,SLATE,-w*.5+2.041,d*.5,z+H-.213,4.173,d+.32,.213)
            f.beam(55,SLATE,(-w*.5+a,.0,z+H-.081),(-w*.5+2.28*a,.0,z+1.071),3.366,.187)
            for u in range(4):
                y=.217+u*1.732
                f.beam(9,OXIDE,(sx,y,z+H-.17),(sx+6.043,y,z+2.72-.44*u),.112,.159)
        else:
            # Rust-streaked shelf balconies, sometimes missing entire rails.
            x=-w*.5+a*.494
            cap(g,60,ASHLAR,x,-.787,z+H-.251,a+.386,1.564,.177)
            for i in range(7-k%4):
                cap(b,9,OXIDE,x-1.92+.604*i,-1.499,z+H-.07,.043,.049,1.013)
            b.beam(9,OXIDE,(x-1.952,-1.497,z+H+.974),(x+1.93-.63*(k%4),-1.63,z+H+.926-.411*(k%3)),.062,.066)
        for i in range(4):
            x=rng.uniform(-w*.5+4.52,w*.5-2.)
            y=rng.uniform(3.42,d-.121)
            if i%2==0:s.sub(x,y,z,rng.uniform(.0,6.28)).put(broken((i+k)%5),1)
            else:s.sub(x,y,z).put(trail((i+j)%6),3)
    # One standing slab and collapsed roof sheets against the right gable.
    g.beam(60,STONE,(w*.5-3.91,d*.5,.163),(w*.5+1.316,d*.5,3.721),3.254,.273)
    for j in range(6):
        f.beam(9,OXIDE,(w*.5+1.039,4.2+.239*j,3.434),(w*.5+2.234,4.3+.222*j,3.531+.146*j),.031,.029)
    if title:
        named(s.sub(.0,-.296,3.152),title,min(7.711,w*.41),.902,['#532f24','#344541','#3e3d32'][k%3],
              fg='#b6a889',material=9,kind=11)
    s.put(g,10,True);s.put(b,1);s.put(f,11)
    for j in range(n+1):
        x=a*(j-n/2)
        t=s.sub(x,-1.013,.0,.464*j)
        litter(t,k+j)
        if j%2==0:t.plant(4,x*.014,.0,.0,1.234+.521*(j%3),j*.713)
    # Only register the doorway and a short dry strip up to the staircase.
    e=a*(1.5-n*.5)
    # The graded plateau falls away towards the road. Run the lip of the
    # porch into the actual heightfield to avoid an abrupt concrete edge.
    door=s.sub(e,.0)
    landing=Mesh()
    profile=[(-4.451,None),(-2.689,.034),(-.257,.052),(.123,.065)]
    def endpt(side,point):
        y,z=point
        x=side*1.635
        if z is None:z=float(height(s.scene.h,[door.xy(x,y)])[0])-s.origin[2]-.031
        return x,y,z
    for r,v in zip(profile,profile[1:]):
        landing.face(60,COBBLE,[endpt(-1,r),endpt(1,r),endpt(1,v),endpt(-1,v)],normal=(0,0,1))
        for sign in (-1,1):
            l,u=endpt(sign,r),endpt(sign,v)
            landing.face(0,STONE,[l,u,(*u[:2],-.494),(*l[:2],-.494)],normal=(sign,0,0))
    door.put(landing,10,True)
    footprint(s,e,1.311,1.946,7.497,2,1,1)
    footprint(s,(e+sx)*.5,2.532,abs(e-sx)+1.766,1.271,2,1,1)
    footprint(s,sx-.813,(sy+2.41)*.5,1.281,sy-1.496,2,1,1)
    trace(s,'old_building_%d'%k,[(e,-2.37,.043),(e,2.427,.09),(sx-.813,2.44,.109),(sx-.813,sy-.41,.093)])
    if floors>1:
        trace(s,'old_stairs_%d'%k,[(sx-.813,sy-.41,.102),(sx-.813,sy,.127),
           (sx-.813,sy+3.256,1.934),(sx-.813,sy+4.031,1.94),(sx+.813,sy+4.031,1.94),
           (sx+.813,sy+3.256,1.94),(sx+.813,sy,H+.128),(sx+.813,sy-1.379,H+.079)])
    s.scene.stats['old_buildings']+=1

def lines(s,key):
    wires=Mesh()
    prev=None
    for i in range(7):
        x=-67.+i*20.641;y=6.61
        z=7.174 if i!=4 else 3.01
        lean=(.283,.673,.042,1.531,.93,.214,.391)[i]
        u=s.sub(x,y)
        g,b=Mesh(),Mesh()
        tube(g,4,DIRT,(0.,0.,-.321),(lean,.36,z),.183,9,.126)
        if i!=4:
            box(g,9,OXIDE,lean,.36,z-.253,2.151,.103,.169)
            b.beam(9,OXIDE,(lean,.36,z-.6),(lean,-1.611,z+.14),.061,.089,(1,0,0))
            box(b,9,OXIDE,lean,-1.611,z+.128,.416,.712,.197)
            box(b,51,DAMP,lean,-1.611,z+.016,.381,.631,.097)
            for j in (-1,0,1):
                tube(b,22,ASH,(lean+j*.893,.36,z-.18),(lean+j*.893,.36,z+.103),.072,7)
        if prev:
            for j in (-1,1):
                a=(prev[0]+j*.893,y+.36,prev[1])
                q=(x+lean+j*.893,y+.36,z)
                sag(wires,9,BITUMEN,a,q,.63+.18*j if i<4 else 1.42+.32*j)
        prev=(x+lean,z)
        u.put(g,10,True);u.put(b,1)
        footprint(u,.25,.0,1.311,1.116,0)
    s.put(wires,11)

def strip(s,w,d,mark,k):
    rng=np.random.default_rng(8025+k)
    yards.surface(s,.0,.0,w,d,8,(.172,.148,.119),.048+k*.002,2)
    b=Mesh()
    for i in range(int(w/1.93)):
        x=-w*.5+1.91*i+1.03
        if mark and rng.random()<.791:patchtop(b,59,adjust(LIME,rng.uniform(.47,1.)),x,.04,.064,1.542,.086)
        for side in (-1,1):
            y=d*.5*side
            if rng.random()<.671:box(b,0,COBBLE,x,y,.043,1.914,.21,rng.uniform(.083,.291))
            if rng.random()<.33:s.sub(x,y*.81,.063,.227*i).put(trail(i%5),1)
            if rng.random()<.051:litter(s.sub(x,y,.054,i*.814),i)
        if i%3!=1:continue
        y=rng.uniform(.727,3.061)*(-1)**i
        q=np.arange(11)*2*pi/11
        u=rng.uniform(.42,1.293)*np.cos(q)*rng.uniform(.72,1.,11)
        v=rng.uniform(.19,.73)*np.sin(q)*rng.uniform(.65,1.,11)
        for scale,m,c in [(1.,56,STONE),(.76,60,DIRT)]:
            b.face(m,c,np.array([x+u*scale,y+v*scale,q*.0+.0675-.0083*scale]).T,normal=(0,0,1))
    s.put(b,1)

def ruins(p):
    s=Local(p,OLD,0.)
    # No spawn points, services or parked-car population in this district.
    before=len(p.activity)
    footprint(s,.0,.0,150.,143.,4,0,1)
    strip(s.sub(-2.744,.0),136.75,8.613,True,0)
    for i,x in enumerate((-60.,-17.,24.,63.)):
        strip(s.sub(x,.0,.0,pi*.5),101.141,6.137,False,i+1)
    for a in (-1,1):
        strip(s.sub(1.473,a*47.317),123.363,6.027,False,3-a)
    lines(s,0)
    layouts=[
        (-40.141,11.767,0.,3,'水 口 百 货'),(1.873,10.316,.013,2,'红 林 旅 社'),
        (43.11,11.47,.0,4,'五 金 交 电'),(-40.362,-11.311,pi,2,'老 车 站'),
        (3.371,-12.49,pi-.023,4,'水 口 影 剧 院'),(43.41,-11.431,pi,1,''),
        (-40.913,40.341,pi,1,''),(4.921,40.743,pi-.035,3,''),
        (45.817,39.817,pi,2,''),(-40.136,-40.083,.021,2,''),(48.172,-38.748,.0,1,''),
        (-41.23,54.934,.0,2,''),(33.26,-54.43,pi,3,'')]
    for k,(x,y,t,n,label) in enumerate(layouts):
        shell(s.sub(x,y,.0,t),k,n,label)
    for j,(x,y,a) in enumerate([(-51.,-4.89,1.83),(-33.,4.31,-1.45),(-9.2,-4.941,-.98),
             (16.134,-5.342,.143),(38.191,5.112,.881),(51.146,-4.854,-1.64),
             (-21.72,-25.,.163),(-12.89,16.711,-.351),(17.52,34.,2.436),
             (58.,20.,-.593),(-49.,50.927,1.484),(-56.,-13.471,.489),
             (-.47,-33.62,-.17),(4.11,-37.01,-.356)]):
        wreck(s.sub(x,y,.027,a),j)
    # Collapsed tradesmen's canopy at the old bus stand. Retain the open
    # vehicle trench and an exposed row of fire-blackened columns.
    g,b=Mesh(),Mesh()
    for j in range(6):
        x=-11.+j*5.
        h=3.871 if j<3 else 1.817 if j==3 else .247
        cap(g,60,SLATE,x,-41.1,.0,.381,.471,h)
        top=(x,-40.461,h+.024)
        if j:
            g.beam(55,SLATE,q,top,4.116,.21)
            for side in (-1,1):b.beam(9,OXIDE,np.array(q)+(0,side*2.,-.17),np.array(top)+(0,side*2.,-.17),.057,.162)
        q=top
        litter(s.sub(x,-41.),j+2)
    s.put(g,10,True);s.put(b,11)
    rng=np.random.default_rng(9237)
    for i in range(184):
        x,y=rng.uniform(-74.,75.),rng.uniform(-69.,68.)
        if abs(y)<4. or min(abs(x-u)for u in (-60.,-17.,24.,63.))<3.:continue
        if abs(abs(y)-47.317)<2.7:continue
        if any(abs(x-u)<14.4 and abs(y-v-cos(a)*5.)<8.4 for u,v,a,n,label in layouts):continue
        h=rng.uniform(.831,2.036)
        if i%4==0:s.plant(11+i%2,x,y,-.16,3.681+h*2.76,x*1.3,11)
        for j in range(i%3+1):s.plant(2+(i+j)%3,x+.617*j,y-.429*j,-.057,h*.814**j,i+3.*j,1)
    yards.post(s.sub(-66.47,-6.731,.071,-pi*.5),'旧 水 口    /    危 房','ABANDONED','#56341e')
    footprint(s,.0,.0,138.71,3.45,1,0,1)
    trace(s,'old_highstreet',[(-71.539,.0,.086),(61.,.0,.084)])
    p.destination('旧水口 · 无人区',s,-19.51,.261,.086)
    assert len(p.activity)==before
    p.stats['abandoned_population']=0
