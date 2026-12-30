"""Mingwan, the low crossing beside the eastern hot springs.

The original opposing traffic paths are the control survey. They remain
at the original datum. Both pedestrian walks follow the same chainage.
The wider viewpoints are carried by the seawall, above the riprap toe.
"""
from stonework import *
import streetscape,bluffs
from region import sample,height,smooth
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import struct,zlib

BASE=(.252,.249,.221)
WEATHER=(.361,.332,.281)
GRASS=(.352,.401,.286)
BLUE=(.058,.131,.161)
IRON_OXIDE=(.391,.133,.067)
ENAMEL=(.663,.686,.643)
M=104
L=2.457

def centre(s):
    src=(s.scene.data/'Union/Services.rdg').read_bytes()
    b=zlib.decompress(src[4:])
    v,n,m,total=struct.unpack_from('<4i',b)
    k=32
    if v>=13253:k+=4+4*struct.unpack_from('<i',b,k)[0]
    for j in range(n):
        count=struct.unpack_from('<i',b,k+8)[0]
        k+=(44 if v>=13254 else 28)+12*count
    lanes=[]
    for j in range(141):
        start,end,z=struct.unpack_from('<3i',b,k)
        if j in (138,140):
            xy=np.frombuffer(b,'<f4',8*z,k+12).reshape(-1,8)[:,:3]*.01
            loc=s.local(xy[:,:2])
            use=(loc[:,1]>15.)&(loc[:,1]<337.)&(loc[:,0]>-44.)&(loc[:,0]<76.)
            x,y=loc[use].T
            q=np.argsort(y)
            assert y.min()<46. and y.max()>314. and np.diff(y[q]).min()>.1,(j,x,y)
            lanes.append(PchipInterpolator(y[q],x[q]))
        k+=12+32*z
    y=np.arange(43.,321.,.25)
    x=gaussian_filter1d((lanes[0](y)+lanes[1](y))*.5,5)
    lengths=np.r_[.0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    # Even station spacing gives continuous edge rails through the bends.
    pos=np.arange(M+1)*L+21.
    x,y=(np.interp(pos,lengths,a) for a in (x,y))
    heading=-np.arctan2(np.gradient(x),np.gradient(y))
    sep=(lanes[0](y)-lanes[1](y))*np.cos(heading)
    assert 3.<sep.min() and sep.max()<4.3,(sep.min(),sep.max())
    axis=np.stack([x,y],1)
    cross=np.stack([np.cos(heading),np.sin(heading)],1)
    data=[]
    for d in (-4.311,-2.,.0,2.,4.311):
        xy=(axis+cross*d)@s.rot+s.origin[:2]
        data.append(height(s.scene.h,xy)-s.origin[2])
    z=np.maximum.reduce(data)
    z=np.maximum(gaussian_filter1d(z,1.27),z-.058)
    z+=.184
    print('Mingwan',np.round(axis[[0,-1]],2),'min/max',np.round([sep.min(),sep.max(),z.min(),z.max()],3))
    return axis,cross,z,heading

@lru_cache(maxsize=8)
def posts(side,mark):
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,0,WEATHER,.0,.0,.057,.277,.349,.218)
    box(g,68,BLUE,.0,.0,.59,.102,.128,1.085)
    box(b,68,TIN,.0,.0,.189,.207,.253,.043)
    for i in (-1,1):
        for j in (-1,1):
            tube(d,68,BRONZE,(i*.071,j*.088,.177),(i*.071,j*.088,.247),.022,6)
    for j in (.427,.769,1.111):
        box(b,68,ENAMEL,.0,.0,j,.119,.15,.049)
    if mark:
        box(b,68,BLUE,.0,.0,1.253,.168,.124,.287)
        for sign in (-1,1):
            box(d,22,GOLD if side*sign>0 else CARMINE,.0,.072*sign,1.269,.116,.034,.114)
    return g,b,d

@lru_cache(maxsize=6)
def roadpost(side,i):
    g,b=Mesh(),Mesh()
    tube(g,68,TIN,(.0,.0,-.064),(.0,.0,.712),.073,8)
    box(g,68,TIN,.0,.0,.127,.242,.242,.067)
    tube(b,68,BASE,(-side*.138,.0,.573),(side*.1,.0,.573),.038,6)
    if i==0:
        box(g,68,BLUE,.0,.0,.818,.121,.139,.261)
        for j in (-1,1):
            box(b,22,GOLD if j==side else PAPER,.0,.091*j,.872,.106,.042,.131)
    return g,b

@lru_cache(maxsize=4)
def stonecap(choice):
    g,d=Mesh(),Mesh()
    box(g,0,WEATHER,.0,.0,.134,.393,.501,.541)
    box(g,0,STONE,.0,.0,.437,.439,.569,.121)
    tube(g,68,BLUE,(.0,.0,.428),(.0,.0,1.041),.109,8)
    tube(d,68,TIN,(.0,.0,.523),(.0,.0,.602),.131,8)
    tube(d,68,BLUE,(.0,.0,1.096),(.0,.0,1.215),.174,8,.124)
    tube(d,67,IVORY if choice else BULB,(.0,.0,.998),(.0,.0,1.115),.153,8)
    return g,d


def waterside(s,axis,cross,z,angle,side):
    p=s.scene
    stations=np.arange(M+1)
    view=33 if side<0 else 73
    # The clear walking line is continuous, even inside a belvedere.
    h=3.847*smooth((6.-abs(stations-view))/3.)
    outer=6.949+h
    w=axis+side*5.658*cross
    # Keep the old crown and tyre contacts. End the two raised walks in
    # flush aprons. Both leads are over existing solid ground.
    taper=smooth(np.minimum(stations,M-stations)/3.)
    line=np.array(z)
    terrain=height(p.h,w@s.rot+s.origin[:2])-s.origin[2]
    line=np.maximum(line*taper+(terrain+.049)*(1.-taper),terrain+.032)
    def point(i,offset,h=.0):return np.r_[axis[i]+side*offset*cross[i],line[i]+h]
    def local(i,offset,h=.0,d=.0):return s.sub(*point(i,offset,h),angle[i]+d)
    def zone(i,n,f,a,b,mask,cost,margin):
        shape=np.array([point(i,n),point(i,f),point(i+1,b),point(i+1,a)])
        xy=shape[:,:2]@s.rot+s.origin[:2]
        cv2.fillConvexPoly(mask,np.int32(np.rint((xy+1023.5)*16)),int(cost),shift=4)
    rng=np.random.default_rng(211+side)
    # Separate strips to keep streams culled to their local bend.
    for start in range(0,M,6):
        g,b,d=Mesh(),Mesh(),Mesh()
        org=point(start,5.7)
        cell=s.sub(*org)
        for i in range(start,min(start+6,M)):
            o,e=outer[i:i+2]
            def pos(v,r,h=.0):
                return (1.-v)*point(i,r,h)+v*point(i+1,r,h)-org
            def lip(v,h=.0):
                return (1.-v)*point(i,o,h)+v*point(i+1,e,h)-org
            def band(near,far,m,c,h=.0):
                pts=[pos(.0,near,h),pos(.0,far,h),pos(1.,far,h),pos(1.,near,h)]
                if side<0:pts.reverse()
                g.face(m,c,pts,normal=(.0,.0,1.))
            band(4.186,4.593,0,WEATHER,.028)
            band(4.593,5.963,52,tint(STONE,.943+.153*sin(i*2.941)))
            pts=[pos(.0,5.963),lip(.0),lip(1.),pos(1.,5.963)]
            if side<0:pts.reverse()
            g.face(52,tint(SHELL,.96+.136*cos(.277+i*2.691)),pts,normal=(.0,.0,1.))
            # A plinth with expansion joints, topped by a coping course.
            low=-1.67 if abs(i-view)>7 else -5.82
            for a,t,mat,c in ((low,-.515,0,BASE),(-.515,-.256,1,WEATHER),(-.256,.0,0,BASE)):
                pts=[lip(.0,a),lip(1.,a),lip(1.,t),lip(.0,t)]
                if side<0:pts.reverse()
                g.face(mat,c,pts,normal=(*np.array(side*cross[i]),.0))
            pts=[pos(.0,4.186,-1.2),pos(1.,4.186,-1.2),pos(1.,4.186,.029),pos(.0,4.186,.029)]
            if side>0:pts.reverse()
            g.face(0,BASE,pts,normal=(*np.array(-side*cross[i]),.0))
            for k,dh in ((0,.0),(1,.5)):
                d.beam(7,BASE,pos(dh+.017,4.593,.002),lip(dh+.017,.002),.017,.007)
            # Alongside traffic, a two-lobe steel guard on a galvanised
            # post. Farther out a deeper concrete parapet with open rails.
            if 1<=i<M-1:
                g.beam(0,tint(WEATHER,.94+.138*sin(i)),lip(.001,.046),lip(.999,.046),.412,.292)
                for level in (.51,.695):
                    g.beam(68,TIN,pos(.0,4.296,level),pos(1.,4.296,level),.093,.227)
                    b.beam(68,BASE,pos(.0,4.229,level),pos(1.,4.229,level),.062,.094)
                for level in (.43,.769,1.111):
                    elem=g if level in (.43,1.111) else b
                    elem.beam(68,BLUE,lip(.0,level),lip(1.,level),.076,.081)
                if i%3==1:
                    d.beam(22,IVORY,lip(.09,1.156),lip(.16,1.156),.072,.012)
            zone(i,4.14,o+.369,4.14,e+.369,p.clear,1,.0)
            zone(i,4.14,o+.369,4.14,e+.369,p.roofs,0,.0)
            zone(i,4.14,o+.369,4.14,e+.369,p.nav,0,.0)
            zone(i,5.051,o-.623,5.051,e-.623,p.nav,2,.0)
            # Riprap descends into the water. Position each boulder on
            # the original slope so the submerged side has real depth.
            for j in range(4):
                u=(j+rng.uniform(.05,.95))*.25
                r=o*(1.-u)+e*u
                r+=rng.uniform(.92,2.07) if j%2 else rng.uniform(2.07,4.46)
                a=pos(u,r)+org
                xy=s.xy(*a[:2])
                on=float(height(p.h,[xy])[0])
                if on<-1.96 or on>5.61:continue
                size=rng.uniform(.69,1.717) if j%2 else rng.uniform(1.176,2.346)
                # Bury more of each uphill corner.
                tilt=-side*rng.uniform(.279,.636)
                spin=s.angle+angle[i]+rng.uniform(-.579,.613)
                xyz=(*xy,on-.592*size)
                bluffs.pitched(p,(8,20,22,9,21)[(i+j)%5],xyz,spin,tilt,
                    (size*.927,size*rng.uniform(.878,1.353),size),11 if j%2==0 else 1)
                p.stats['armour_boulders']+=1
                if j==3 and on>1.161 and i%2:
                    s.plant((3,4,16)[(i//2)%3],*a[:2],on-s.origin[2]-.064,.661+i%4*.107,i*1.741,1)
        cell.put(g,10,True);cell.put(b,1);cell.put(d,3)
    for i in range(1,M):
        t=local(i,outer[i])
        if i in (view-3,view+3):
            a,b=stonecap(int(side>0))
            t.put(a,10,True);t.put(b,1)
        else:
            a,b,d=posts(side,i%4==2)
            t.put(a,10,True);t.put(b,1);t.put(d,3)
        u=local(i,4.437)
        a,b=roadpost(side,i%3)
        u.put(a,10,True);u.put(b,3)
        if i%13==(3 if side<0 else 10):
            lamp=local(i,4.677,.009,-side*pi*.5)
            g,d=streetscape.assembly(3,True)
            lamp.put(g,10,True);lamp.put(d,1)
            p.stats['mingwan_lights']+=1
    measured_path(s,'guild_seawall%d'%(side+1),[(*xy,q) for xy,q in zip(w,line)],True)
    # The sheltered bench backs face traffic. Keep the seats away from
    # the kerb line and from the outer viewpoint rail.
    t=local(view,8.432,.019,side*pi*.5)
    publicworks.bench(t.sub(-1.563,.0),2,1)
    publicworks.bench(t.sub(1.563,.0),1,2 if side>0 else 0)
    x=view+3
    spot(s,*point(x,9.823)[:2],degrees(angle[x])+(171. if side<0 else 3.),-1,line[x]+.013,(7,19))
    for i in range(7+side*2,M-7,19):
        j=i+5
        a=point(i,5.796)
        b=point(j,5.796)
        if (i//19)%2:a,b=b,a
        spot(s,*a[:2],.0,-1,a[2]+.018,(6,19),1,(*b[:2],b[2]+.018))
    measured_path(s,'guild_terrace%d'%(side+1),[point(view-3,5.737),point(view-3,8.984),point(view-2,9.693),
        point(view,9.741),point(view+2,9.603),point(view+3,9.147),point(view+3,5.794)],True)
    sound(t,'Spray',.0,-3.671,-1.921,63.,.271,9.44,pitch=.89 if side<0 else 1.093)
    sound(t,'Pierbell',8.417,-12.613,-2.414,114.,.131,6.,(5,23),(41.,115.),1.053)
    p.stats['seawall_walk_m']+=round(L*M,1)

def crossing(p):
    s=fronts(p)[181].sub(.74,.0)
    axis,cross,z,angle=centre(s)
    for side in (-1,1):waterside(s,axis,cross,z,angle,side)

