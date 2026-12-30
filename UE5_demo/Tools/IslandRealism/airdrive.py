"""A short hillside street from the higher village road to the air park.
The east gate sits 9.8 m below that road; a direct fall-line connection
is impractical. Follow the contour, then curve across the last shoulder.
"""
from oldair import *
import sealink,motorway
from scipy.spatial import cKDTree
import curbgarden,citywork,rockface
from mesh import transform

def subgrade(s,points,r,street=False):
    controls=np.array([s.sub(*q).origin for q in points])
    road,t,station=motorway.road_samples(controls,.157)
    loc=s.local(road[:,:2])
    region=tuple(float(a) for v in loc.T for a in (v.min(),v.max()))
    h,world,x,y=window(s,region,18.)
    distance,j=cKDTree(road[:,:2]).query(world)
    target=road[j,2]
    # Hold the shoulder below the crossfall of the deck and avoid a
    # buried footway on the outside of a bend. Leave the village parking
    # strip at its original height on the opposite side of the road.
    d=distance-r
    fade=1.-smooth((d-2.296)/6.52)
    if street:
        fade*=1.-smooth((station[j]-station[-1]+1.177)/1.531)
        # Feather the bank up to the gravel parking spurs. All spurs
        # retain their original datum and the wheel-stop profiles.
        fade*=1.-smooth((x-77.91)/3.167)*smooth((y+117.108)/3.417)
        fade[(x>79.1)&(y> -113.694)]=.0
        fade[(x>88.61)&(y< -118.671)]=.0
    else:
        fade[x<28.]=.0
    bottom=target-.209-.093*np.exp(-np.square((d-.211)*1.36))
    h+=fade*(bottom-h)
    return road,t,station

def walls(s,road,t,station,r):
    # Guard the lower edge and leave a view over the old tower. The
    # outside face is divided into construction lifts with drain holes.
    g,b=Mesh(),Mesh()
    for j in range(87):
        k=np.searchsorted(station,11.53+j*1.354)
        if k>=len(road)-10:break
        l=min(len(road)-1,k+9)
        for side in (-1,1):
            def point(i,w,z):
                n=np.array([-t[i,1],t[i,0]])
                return np.r_[s.local(road[i,:2]+n*w*side),road[i,2]+z-s.origin[2]]
            upper=side==1
            outward=(s.rot@np.array([-t[k,1],t[k,0]]))*side
            if upper:
                # Show more of the battered retaining face at the foot
                # of the hill and taper it away near the village.
                cap=.29+3.977*(1.-smooth((station[k]-12.)/55.))
                cap2=.29+3.977*(1.-smooth((station[l]-12.)/55.))
                lo=point(k,r+.967,-.476);hi=point(k,r+1.126,cap)
                a=point(l,r+.967,-.476);z=point(l,r+1.126,cap2)
                col=tint(PEBBLE,.914+.108*cos(j*2.113))
                g.face(0,col,[lo,a,z,hi],normal=(*-outward,.0))
                inset=np.r_[outward*.288,.0]
                b.face(0,col,[lo+inset,hi+inset,z+inset,a+inset],normal=(*outward,.0))
                b.face(0,col,[hi,hi+inset,z+inset,z],normal=(.0,.0,1.))
                if j in (0,86):
                    b.face(0,col,[lo,hi,hi+inset,lo+inset])
                    b.face(0,col,[a,a+inset,z+inset,z])
                # A filled verge spanning from the foot of the wall to
                # the exposed kerb. Its edges run below the slab.
                bank0,bank1=point(k,r-.043,-.037),point(l,r-.043,-.037)
                top0,top1=point(k,r+1.096,.012),point(l,r+1.096,.012)
                g.face(36,(.193,.152,.11),[bank0,bank1,top1,top0],normal=(.0,.0,1.))
                b.beam(0,PEBBLE,bank0,bank1,.148,.157,(*outward,.0))
                for i in range(3):
                    x,y,h=point(k+2*i,r+.368+.166*sin(2.2*i+2.35*j),-.059)
                    s.plant((2,4,16,5,3)[(j+i)%5],x,y,h,.421+.213*sin(i+1.219*j),.732*i+j)
                b.beam(0,SHELL,hi,z,.481,.134,(*outward,.0))
                if cap>1.071:
                    b.beam(0,CHAR,lo,hi,.044,.054,(*outward,.0))
                    if j%2==1:
                        tube(b,68,CHAR,point(k,r+.858,.471),point(k,r+1.131,.471),.087,8)
                continue
            if station[k]<14. or station[l]>113.:continue
            ha=point(k,r+.066,.0);hb=point(l,r+.066,.0)
            under=point(k,r+.066,-6.233);under2=point(l,r+.066,-6.233)
            g.face(0,PEBBLE,[under,ha,hb,under2],normal=(*outward,.0))
            b.beam(0,SHELL,ha,hb,.28,.12,(*outward,.0))
            for h1 in (.458,1.128):
                g.beam(68,JADE,ha+(0.,0.,h1),hb+(0.,0.,h1),.096,.09,(.0,.0,1.))
            tube(g,68,JADE,ha-(.0,.0,.031),ha+(.0,.0,1.162),.059,7)
            for k2 in range(8):
                aa=ha+(hb-ha)*((k2+.5)/8.)
                tube(b,68,ALLOY,aa+(.0,.0,.14),aa+(.0,.0,1.092),.019,5)
            if j%4==0:
                tube(b,0,SHELL,under,ha,.426,9)
    s.put(g,10,True);s.put(b,11)
    for a in (-1,1):
        c=road[:,0:2]+np.stack([-t[:,1],t[:,0]],axis=1)*a*(r+.72)
        sel=(station>13.1)&(station<111.)
        win,xy=bounds(c,4.2)
        d,i=cKDTree(c[sel]).query(xy)
        s.scene.nav[win][d<.974]=0

def cutting(s,road,t,station,r):
    """Rock ribs and natural regrowth above the retained part of the
    east bank. Anchor each piece to the final two-metre ground survey."""
    p=s.scene
    shapes=[]
    for i in range(8):
        ((_,v,f),)=rockface.profile(i).arrays()
        shapes.append(p.intern(v,f))
    rng=np.random.default_rng(15627)
    for j in range(112):
        k=np.searchsorted(station,16.421+j*.813)
        a=atan2(*t[k,::-1])
        side=np.array([-sin(a),cos(a)])
        pt=road[k,:2]+side*(r+rng.uniform(2.882,4.481))
        x,y=s.local(pt)
        if x>80.611 or y< -102.719:continue
        h0,h1,h2=height(p.h,np.stack([pt-side*1.4,pt,pt+side*1.41]))
        if h2-h0>.417 and rng.random()<.748:
            along=rng.uniform(.71,2.363)
            thickness=min(1.847,.424+(h2-h0)*rng.uniform(.123,.476))
            depth=rng.uniform(.46,1.117)
            pose=transform((*pt,h1-.327*thickness),a+rng.uniform(-.193,.232),
                           (along,depth,thickness))
            c=rng.uniform(.54,1.241)
            p.record(int(rng.choice(shapes)),10,pose,10,True,(c,c*.936,c*.867),False)
        else:
            p.instance(int(rng.choice([2,3,4,16])),(*pt,h1-.163),a+.37*j,rng.uniform(.564,1.671),1)
        if j%7==3 and h1>14.4:
            a0=pt+.46*side
            z=float(height(p.h,a0[None,:])[0])
            p.instance(int(rng.choice([10,11,12])),(*a0,z-.669),a+.42*j,rng.uniform(3.844,5.614),11)

def crossing(s,path):
    # The old gutter has a raised lip on the village side. Carry the
    # new asphalt across it, then feather all three exposed edges into
    # the original motor lane. The pedestrian route crosses the same
    # table. Preserve the two parking approaches flanking the junction.
    p=s.scene
    end=path[-1]
    start=path[-2]
    q=Local(p,end,atan2(*(end-start)[1::-1]))
    g,d=Mesh(),Mesh()
    grid=np.array([-8.617,-7.481,-6.233,-5.212,-3.312,.0,3.312,5.212,6.233,7.481,8.617])
    steps=np.array([-.471,-.163,.0,.612,1.491,2.517,3.649])
    def at(x,y):
        fall=smooth(max(x/3.649,(abs(y)-5.193)/3.434))
        level=.016-.006*abs(x)-(.372-.0093*y)*fall
        return np.array((x,y,level))
    for y,b in zip(grid,grid[1:]):
        for x,a in zip(steps,steps[1:]):
            g.face(8,yards.ASPHALT,[at(x,y),at(a,y),at(a,b),at(x,b)],normal=(.0,.0,1.))
        if abs(b+y)*.5>5.21:
            top=[at(steps[0],y),at(steps[0],b)]
            g.face(0,PEBBLE,[top[0],top[1],top[1]-(.0,.0,.661),top[0]-(.0,.0,.661)],normal=(-1.,.0,.0))
    for v in (steps[-1],):
        for y,b in zip(grid,grid[1:]):
            a,c=at(v,y),at(v,b)
            g.face(0,PEBBLE,[a,a-(.0,.0,.731),c-(.0,.0,.731),c],normal=(1.,.0,.0))
    for sign in (-1,1):
        for x,a in zip(steps,steps[1:]):
            lo=at(x,8.617*sign);hi=at(a,8.617*sign)
            g.face(0,PEBBLE,[lo,hi,hi-(.0,.0,.731),lo-(.0,.0,.731)],normal=(.0,sign,.0))
    q.put(g,10,True)
    for i in range(-4,5):
        y=i*.758
        z=.044
        d.face(59,SKIN,[(-3.624,y-.205,-.062),(-.384,y-.205,z),
                        (-.384,y+.205,z),(-3.624,y+.205,-.062)],normal=(.0,.0,1.))
    q.put(d,1)
    measured_path(q,'guild_village_join',[(x,.0,at(x,.0)[2]+.048)for x in steps]+[(4.176,.0,-.209)],True)

def grade(p):
    s,t=frames(p)
    retired_paths(p,[(10437,0,4187,*t.xy(58.,.0))])
    # The top tie is on the village carriageway between the two groups
    # of short parking aprons. The lower tie spans the east gate only.
    a,b=87.411,-122.327
    # The old surface has a stone gutter behind the last curve. Its
    # high point is 15 cm over the interpolated village terrain.
    h=survey(p,*t.xy(a,b))-t.origin[2]+.216
    curve=[(55.832,.0,.065),(59.818,-.019,.069),(65.552,-2.127,.231),
           (68.713,-7.832,.676),(69.266,-16.572,1.373),
           (68.289,-41.335,3.532),(68.247,-63.712,5.378),
           (69.106,-88.277,7.503),(71.144,-106.614,8.891),
           (75.677,-116.622,9.486),(81.148,-120.931,h-.145),(a,b,h)]
    rr,dt,u=subgrade(t,curve,5.21,True)
    path=sealink.bridge(t,'guild_south_gate',curve,10.42,False,False,.0,False,True)
    crossing(t,path)
    walls(t,rr,dt,u,5.21)
    cutting(t,rr,dt,u,5.21)
    mark(p,rr[:,:2],4.448)
    mask,xy=bounds(rr[:,:2],8.81)
    dd,ii=cKDTree(rr[:,:2]).query(xy)
    p.nav[mask][dd<3.316]=1
    qa=t.local(path[:,:2])
    measured_path(t,'guild_south_ramp',[(x,y,z-t.origin[2]+.024)for (x,y),z in zip(qa,path[:,2])],True)
    left=motorway.left(np.diff(path[:,:2],axis=0)/np.linalg.norm(np.diff(path[:,:2],axis=0),axis=1)[:,None])
    left=np.concatenate((left[:1],left))
    for sign in (-1,1):
        xy=t.local(path[:,:2]+sign*left*4.049)
        measured_path(t,'guild_apron_foot'+str(sign+1),[(x,y,z-t.origin[2]+.124) for (x,y),z in zip(xy,path[:,2])],True)
    # Connector from P1 under the community centre. No grading disturbs
    # either public stair. Maintain a safe 3.6 m clear carriageway here.
    q=t.local(s.xy(29.431,15.641))
    v=t.local(s.xy(35.004,15.641))
    link=[(*q,.033),(*v,.039),(46.36,-103.917,.042),(44.412,-95.381,.047),
          (43.862,-89.173,.054),(43.862,-85.739,.059)]
    subgrade(t,link,3.236)
    taxi=sealink.bridge(t,'guild_p2_street',link,6.472,False,False,.0,False,True)
    measured_path(t,'guild_p2_lane',[(x,y,z-t.origin[2]+.023) for (x,y),z in zip(t.local(taxi[:,:2]),taxi[:,2])],True)
    yards.post(t.sub(38.137,-87.122,.056,pi),'P2    邻里中心    ↑','UNDERCROFT  CAR  PARK',NAVAL)
    yards.post(t.sub(73.491,-125.137,9.549,-pi*.5),'航空公园    ↙','南场     /     AIRFIELD',NAVAL)
    for k in range(3):
        curbgarden.bed(t.sub(50.992,-97.131-8.331*k,.026,pi*.5),7.254,2.836,494+k,.394,1,2)
    sound(t,'Rubber',68.41,-48.271,5.481,36.1,.21,2.71,gap=(9.,27.))
    print('airpark approaches',round(float(h),3),np.round(q,2),np.round(v,2))
    p.stats['airpark_drive_m']=round(u[-1])
