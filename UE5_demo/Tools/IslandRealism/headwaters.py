"""Heron Creek impoundment above the village filtration works.
The west abutment meets a graded maintenance drive across the street
from the waterworks. Z=0 at crest level. The catchment lies at -Y.
"""
from waterworks import *
from causeways import coast_noise,pad
from region import sat
import bluffs

CREST=(105.,-104.,17.716)
LEVEL=-2.203

def head(p):
    q=frame(p,'supply')
    return q.sub(CREST[0],CREST[1],CREST[2]-q.origin[2])

def shore(x,y):
    # Two narrow meanders reach between the shoulder and the north spur.
    a=x+4.236*np.sin(y*.119)+1.335*np.sin(x*.327+y*.259)
    b=y+3.163*np.sin(x*.178)+.789*np.sin(x*.471-y*.4)
    def lobe(u,v,r,d):
        return (np.hypot((a-u)/r,(b-v)/d)-1.)*min(r,d)
    return np.maximum(-y*0.+y+1.081,np.minimum.reduce([
        lobe(-4.327,-26.41,45.781,38.111),lobe(17.91,-44.713,28.116,32.017),
        lobe(-16.416,-53.632,21.614,26.882),lobe(-1.38,-67.318,18.046,31.474),
        lobe(29.348,-64.061,12.648,24.12),lobe(7.814,-78.831,11.228,26.211)]))

def earth(t):
    p=t.scene
    h,xy,x,y=window(t,(-77.,69.,-128.,29.),7.)
    before=h.copy()
    d=shore(x,y)
    # Bed and bank connect well beyond the wetted edge. Blend into
    # steeper virgin rock earlier than on the low, downhill side.
    spur,grit=coast_noise(h.shape,167457,(26.41,13.82,6.452,3.107))
    dam=pad(x,y,-51.,51.,-1.194,3.739,.853)
    old=h-t.origin[2]
    top=LEVEL+.19+1.206*spur+.343*grit
    edge=top+2.04+.319*spur+.137*grit
    bed=top-np.minimum(-d*.583,7.737)
    shape=np.minimum(bed,edge+.171*np.maximum(.0,d-5.412))
    shape=np.maximum(shape,LEVEL+1.026*smooth(d/2.571)-10.*smooth((4.-d)/3.124))
    ramp=1.-smooth((d-6.673)/np.clip(25.-.14*old,12.,26.))
    rim=old+ramp*(shape-old)
    near=1.-smooth((dam-.6)/9.333)
    # Expose the concrete retaining face directly over the lake.
    near*=smooth((y+4.639)/3.1)
    rim+=near*(-.327-rim)
    keep=(sample(p.road,xy)>30)|(sample(p.roof,xy)>0)|(sample(p.clear,xy)>0)
    h[:]=np.where(keep,h,t.origin[2]+rim)
    assert np.all(h[keep]==before[keep])
    # Draw the reservoir only where its outer edge is buried by rock.
    # Coarse two-metre faces used for this water also subdivide the
    # reflected sun highlight over the two narrow arms at the rear.
    g=Mesh()
    for l in range(-114,-2,2):
        for i in range(-60,62,2):
            if shore(i+1.,l+1.)>4.:continue
            g.face(73,AQUA,[(i,l,LEVEL),(i+2.,l,LEVEL),(i+2.,l+2.,LEVEL),(i,l+2.,LEVEL)],normal=(0,0,1))
    t.put(g,11)
    # Apply navigation and vegetation masks at exact 1 m cell centres.
    a,b=np.floor(xy.min(axis=(0,1))+1024).astype(int)
    c,e=np.ceil(xy.max(axis=(0,1))+1024).astype(int)
    j,i=np.mgrid[b:e,a:c]
    foot=np.stack([i,j],-1)-1023.5
    u,v=np.moveaxis(t.local(foot),-1,0)
    z=height(p.h,foot)-t.origin[2]
    r=shore(u,v)
    touch=(r<5.43)&(p.road[j,i]<31)&(p.roof[j,i]==0)
    flooded=touch&(z<LEVEL+.196)&(v<-1.99)
    p.nav[j[flooded],i[flooded]]=0
    p.clear[j[touch],i[touch]]=1
    p.roofs[j[touch],i[touch]]=0
    p.stats['reservoir_m2']=int(flooded.sum())
    p.stats['reservoir_storage_m3']=int(np.maximum((LEVEL-z[flooded]),.0).sum())
    assert not (flooded&(r>4.821)).any()
    if not hasattr(p,'freshwater'):p.freshwater=[]
    p.freshwater.append((j[flooded].astype('i4'),i[flooded].astype('i4')))
    # Quarry spalls and reeds are planted in the drawdown band.
    rng=np.random.default_rng(160217)
    banks=np.flatnonzero(touch&(z>=LEVEL-.146)&(z<LEVEL+1.869)&(v< -8.)&(r<4.821))
    for idx in rng.choice(banks,min(328,len(banks)),replace=False):
        x0,y0,z0=u.flat[idx],v.flat[idx],z.flat[idx]
        if rng.random()<.454:
            t.plant(17 if z0<LEVEL+.814 else 8,x0,y0,z0-.079,rng.uniform(.41,1.039),idx*.427,1)
        else:
            t.plant(rng.integers(6,9),x0,y0,z0-.263,rng.uniform(.341,.891),idx*.172,11)
    print('reservoir',p.stats['reservoir_m2'],p.stats['reservoir_storage_m3'],len(banks),'road overlap',int(np.count_nonzero(keep&(d<2.31))))

def approach(t):
    # Start within the waterworks bend. The ramp tangent runs into a
    # level maintenance bay fifty metres to the left of the sluices.
    s=t.sub(-55.181,.0)
    ground(s,-6.814,5.911,-3.721,5.653,6.727)
    dx,dy=-30.087,40.236
    angle=atan2(-dy,-dx)-.5*pi
    way=s.sub(.0,.0,.0,angle)
    yards.jointed(s,.0,.0,11.73,8.131,60,CEMENT,.053)
    walkin(way,'approach_catchment',.0,-hypot(dx,dy),6.449,True)
    for i in (-1,1):
        x=i*2.987
        for j in range(4):
            y=-10.932-9.673*j
            z=height(t.scene.h,way.xy(x,y)[None,:])[0]-t.origin[2]+.106
            bollard(way.sub(x,y,z),CIDER)
        for j in (0,1):
            y=-8.728-25.246*j
            z=height(t.scene.h,way.xy(i*3.597,y)[None,:])[0]-t.origin[2]
            lamp(way.sub(i*3.597,y,z,i*pi*.5),1)
    named(way.sub(-3.718,-5.007,2.391),'鹭 溪 水 库',3.468,.742,'#254442',second='HERON CREEK   /   017',style='plain')
    m=Mesh()
    for x in (-4.931,-2.525):cap(m,68,RIVET,x,-4.949,-.814,.14,.132,3.259)
    way.put(m,10,True)
    landmark(s,'鹭溪水库',2.278,.251)
    yards.post(s.sub(-4.11,-2.356),'取水塔   →','INTAKE 01')

def deck(t):
    # Sixteen sloping buttresses, a continuous concrete crest and three
    # radial gate hoists with separate trash grilles on the inlet side.
    g,b,d=Mesh(),Mesh(),Mesh()
    for j in range(17):
        x=(j-8)*6.113
        box(g,0,tint(CEMENT,.85+.182*sin(j*5.58)),x,-1.529,-7.113,6.123,2.421,14.014)
        g.beam(60,COBBLE,(x,1.263,-1.361),(x,7.143,-12.646),6.116,1.179,(1.,.0,.0))
        box(g,0,GRANITE,x,.126,-1.264,6.158,5.746,1.9)
        box(g,60,CEMENT,x,.0,-.293,6.151,6.476,.693)
        for a in (-1,1):
            box(b,53,SEAWHITE,x,3.05*a,.128,6.092,.296,.239)
            box(b,8,GRANITE,x-3.038,2.09*a,.058,.045,1.373,.01)
        if j%2==1:
            box(b,69,THERMAL,x,.0,.068,4.182,.103,.019)
            g.beam(0,GRANITE,(x,2.749,-.86),(x,8.981,-12.4),.946,2.27,(1,0,0))
    guard(g,b,(-51.731,2.931,.078),(51.36,2.931,.078),1.157)
    for lo,hi in ((-51.78,-23.64),(-20.171,51.716)):
        guard(g,b,(lo,-2.932,.078),(hi,-2.932,.078),1.157)
    for j in range(3):
        x=1.468+6.113*j
        for a in (-1,1):
            u=x+a*2.862
            cap(g,0,GRANITE,u,-3.534,-10.527,.629,2.968,17.541)
            tube(b,68,BRUSH,(x+1.671*a,-3.701,-4.711),(x+1.671*a,-3.701,6.44),.082,8)
            cap(b,68,COLDSTEEL,u,-4.889,-9.933,.231,.292,15.813)
        box(g,68,JADEPIPE,x,-4.417,-2.659,5.282,.568,7.311)
        for i in range(8):box(b,68,BLUEGREY,x,-4.753,-4.214+i*.701,5.241,.343,.162)
        box(g,0,CEMENT,x,-3.413,7.062,6.261,3.474,.727)
        box(b,55,COLDSTEEL,x,-3.511,7.661,6.318,3.933,.321)
        box(b,68,WARNING,x,-3.807,7.979,3.712,1.121,.448)
        for a in (-1,1):
            tube(b,68,RIVET,(x+1.187*a,-3.621,6.347),(x+2.081*a,-3.621,6.347),.451,13)
            for i in range(9):tube(d,68,BRUSH,(x+a*(1.319+i*.071),-3.621,6.346),(x+a*(1.349+i*.071),-3.621,6.346),.46,11)
        named(t.sub(x,-1.974,5.412,pi),'闸 0'+str(j+1),1.618,.671,'#29494d',style='plain')
    place(t,(g,b,d),11)
    footprint(t,.0,.0,104.221,10.237,0,0,1)
    footprint(t,.0,.0,105.827,4.236,2,0,1)
    measured_path(t,'sluice_crest',[(-55.581,.0,.077),(-48.64,.0,.073),(47.661,.0,.073)],True)
    for x in (-47.,-27.,-9.,17.,36.,49.):lamp(t.sub(x,2.57,.074))
    walk(t,-46.241,.91,-10.323,.987,.077,6,(6,18))
    sound(t,'Forebay',7.672,-3.7,-1.873,69.,.444,9.)
    sound(t,'Rustle',-31.621,-27.982,-1.167,49.,.214,6.)
    sound(t,'Liftpump',-21.829,-22.131,-1.471,29.,.247)


def intake(t):
    u=t.sub(-21.917,-24.737)
    g,b,d=Mesh(),Mesh(),Mesh()
    tube(g,0,COBBLE,(.0,.0,-11.431),(.0,.0,.412),3.286,24)
    tube(g,60,SEAWHITE,(.0,.0,.327),(.0,.0,.628),4.27,24)
    box(g,60,CEMENT,.0,13.197,.044,3.419,11.776,.472)
    g.beam(60,CEMENT,(.0,3.416,.342),(.0,7.441,.042),3.416,.559,(1,0,0))
    for i in (-1,1):
        x=1.558*i
        if i>0:g.beam(60,CEMENT,(.0,18.748,.044),(.0,22.031,-.18),3.426,.474,(1.,.0,.0))
        guard(g,b,(x,3.496,.608),(x,7.437,.323))
        guard(g,b,(x,7.426,.321),(x,18.753,.321))
        guard(g,b,(x,18.749,.321),(x,21.936,.064))
        for j in range(3):
            y=6.968+j*5.731
            tube(g,0,COBBLE,(x*.78,y,-13.847),(x*.78,y,.154),.271,10)
            tube(b,68,BLUEPIPE,(x*.777,y,-.884),(x*.777,y+5.62,-.884),.236,9)
    for j in range(19):
        a=1.97+j*.279
        q=4.089*cos(a),4.089*sin(a),.628
        if j:guard(g,b,prev,q,.991,BLUEPIPE,True)
        prev=q
    for i in range(12):
        a=pi*i/6.
        x,y=3.272*cos(a),3.272*sin(a)
        box(b,0,GRANITE,x,y,-2.218,.361,.411,4.947)
    for i in (-1,1):
        for a in (-1,1):
            cap(g,68,BLUEPIPE,i*1.871,a*1.531,.61,.229,.233,3.389)
            box(b,68,BLUEGREY,i*1.014,1.479*a,3.697,1.84,.219,.663)
            box(b,67,LAMP,i*1.013,1.422*a,3.338,.799,.157,.074)
        cap(g,1,CEMENT,i*1.953,.0,.621,.191,3.323,1.026)
        cap(g,70,AQUA,i*1.953,.0,1.622,.133,3.284,2.017)
        g.beam(55,BLUEPIPE,(i*2.613,.0,3.94),(.0,.0,5.08),4.698,.173)
        b.face(51,SEAWHITE,[(-2.127,i*1.729,3.677),(.0,i*1.729,5.074),(2.129,i*1.729,3.677)],normal=(0,i,0))
    box(g,55,SEAWHITE,.0,-1.576,2.219,3.884,.21,3.189)
    box(g,68,BRUSH,.0,.0,3.869,4.737,4.436,.247)
    place(u,(g,b),11)
    cabinets(u.sub(.0,-.996,.634),2,2)
    footprint(u,.0,12.931,2.841,24.817,2,0,1)
    footprint(u,.0,2.136,5.119,2.876,2,0,1)
    named(u.sub(.0,1.738,3.764,pi),'鹭 溪  /  取 水',3.731,.696,'#22393e',style='plain')
    landmark(u,'鹭溪取水塔',.041,2.817,.656)
    measured_path(u,'intake_gate',[(.0,24.747,.057),(.0,21.763,.057),(.0,18.691,.299),
                   (.0,7.439,.287),(.0,3.649,.618),(.0,2.846,.627)],True)
    sound(u,'Duct',.0,-1.234,1.329,14.,.226,3.)
    spot(u,-.91,.026,279.,6,.64,OFFICE)

def reservoir(p):
    t=head(p)
    earth(t)
    approach(t)
    ground(t,50.471,56.016,-3.036,3.617,6.72)
    deck(t)
    intake(t)
    stop=t.sub(51.119,.0)
    for a in (-1,1):bollard(stop.sub(.0,a*1.092,.069),WARNING)
    yards.post(stop.sub(1.338,-1.043,.0,.5*pi),'堤坝尽头','END OF DAM','#963719')
    p.stats['impoundments']+=1

