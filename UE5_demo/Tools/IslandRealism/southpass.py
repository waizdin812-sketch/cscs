"""The only approach to the southern valley is the switchback pass.

The road is surveyed in world metres. Fit the elevation of the cape to
the carriageway and drive every edge treatment from the same arc lengths.
"""
from interchange import *
from region import smooth,sat
from causeways import window,coast_noise,pad
from scipy.spatial import cKDTree
from porttown import trace
import motorway,yards
from math import radians
from functools import lru_cache

# Each pair of successive hairpins climbs a different side of the ridge.
SWITCHES=[
(465.,2430.),(465.,2442.),(460.,2466.),(440.,2488.),(410.,2505.),(393.,2530.),
(400.,2550.),(436.,2563.),(540.,2565.),(586.,2572.),(612.,2586.),
(619.,2604.),(602.,2626.),(565.,2633.),(462.,2627.),(399.,2641.),
(358.,2666.),(349.,2690.),(365.,2711.),(400.,2719.),(505.,2709.),
(587.,2716.),(626.,2732.),(642.,2756.),(630.,2780.),(595.,2794.),
(530.,2787.),(466.,2799.),(425.,2825.),(415.,2849.),(433.,2868.),
(476.,2876.),(578.,2860.),(662.,2862.),(711.,2871.),(737.,2859.),
(743.,2835.),(729.,2810.),(705.,2783.),(694.,2751.),(699.,2719.),
(718.,2694.),(745.,2686.),(782.,2694.),(805.,2714.),(813.,2743.),
(798.,2786.),(794.,2826.),(813.,2856.),(850.,2876.),(886.,2874.),
(910.,2856.),(915.,2828.),(900.,2798.),(871.,2767.),(859.,2735.),
(867.,2699.),(894.,2665.),(942.,2646.),(978.,2646.),(1006.,2646.)]
TOWN=(1102.,2646.,68.)
# Datums are for the roads, including the crown. Kerbs are raised separately.
VALLEY=[
 (1198.,2646.,68.),(1219.,2646.,67.8),(1245.,2638.,66.35),(1271.,2614.,63.86),
 (1300.,2577.,59.9),(1333.,2551.,56.6),(1350.,2545.,55.4),(1360.,2544.,55.4),(1371.,2543.,55.4),(1379.,2544.,55.1),
 (1419.,2557.,52.8),(1449.,2581.,49.5),(1465.,2608.,46.9),(1470.,2648.,44.1),
 (1470.,2664.,44.1)]
# A second descent follows the steep outside of the river valley to the coast.
LOWER=[(1470.,2664.,44.1),(1470.,2677.,44.1),(1470.,2691.,43.43),
       (1470.,2713.,41.63),(1470.,2722.,41.1),(1470.,2728.,41.1)]
SADDLE=(1360.,2544.,55.4)
PLANT=(1470.,2855.,41.1)
OLD=(1710.,2664.,44.1)
HAMLET=(1102.,2844.,68.)
CAMP=(1254.,2736.,68.)
# A quieter hamlet in the lee of the second saddle.
PINES=(1360.,2441.,55.4)

def survey(p):
    xy=np.asarray(SWITCHES)
    distance=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    start=height(p.h,xy[:1])[0]+.07
    # A vertical easing at the top permits vehicles to see the break of slope.
    crest=distance[34];end=distance[-1]
    def rise(a,lo,hi,ease):
        u=np.minimum(a-lo,hi-a).clip(0,ease)
        return (np.clip(a-lo-ease*.5,0,hi-lo-ease)+
            np.where(a<(lo+hi)*.5,1.,-1.)*np.where(u<ease*.5,.5*u*u/ease,.5*(ease-u)**2/ease))/(hi-lo-ease)
    top=min(136.,start+.088*(crest-93.),TOWN[2]+.094*(end-crest-101.))
    z=start+(top-start)*rise(distance,0,crest,93.)+(TOWN[2]-top)*rise(distance,crest,end,101.)
    # The joining edge follows the existing pavement for four metres.
    z[1]=start+.28
    samples=motorway.road_samples(np.c_[xy,z],2.214)
    p.stats['pass_col_cm']=round(top*100)
    return samples

def fitroad(h,xy,road,margin=27.,join=False):
    path,tangent,along=road
    dist,indices=cKDTree(path[:,:2]).query(xy)
    # Limit the projection to a narrow corridor and use the adjoining
    # segments. This avoids ridges where one curve passes close to another.
    here=dist<margin+13.
    q=xy[here]
    idx=indices[here]
    indices=np.column_stack((np.maximum(0,idx-1),np.minimum(len(path)-2,idx)))
    a=path[indices];d=path[indices+1]-a
    proj=sat(((q[:,None,:]-a[:,:,:2])*d[:,:,:2]).sum(axis=2)/(d[:,:,:2]**2).sum(axis=2))
    r=a+d*proj[:,:,None]
    distances=np.linalg.norm(r[:,:,:2]-q[:,None,:],axis=2)
    ii=distances.argmin(axis=1)
    gap=distances.min(axis=1)
    z=r[np.arange(len(q)),ii,2]
    # Preserve the small ups and downs beyond the ditch, never within the
    # ribbon. At a hairpin the upper and lower benches remain disjoint.
    cut=z-.214
    delta=cut-h[here]
    band=np.where(delta>0,margin*1.12,margin*.846)
    strength=1.-smooth((gap-7.64)/band)
    if join:
        strength*=smooth((np.linalg.norm(q-path[0,:2],axis=1)-2.33)/4.38)
    h[here]+=delta*strength
    return dist

def cape(p,roads):
    world=Local(p,(0.,0.,0.),0.)
    h,xy,x,y=window(world,(180,1910,2230,3070))
    before=h.copy()
    a,b=coast_noise(x.shape,53109,(177.,79.,24.,7.))
    c,d=coast_noise(x.shape,238003,(74.,31.,13.,5.4))
    # The high spine dips at the pass and divides into two sea cliffs.
    def oval(cx,cy,rx,ry,angle=0.):
        u=(x-cx)*cos(angle)+(y-cy)*sin(angle)
        v=(y-cy)*cos(angle)-(x-cx)*sin(angle)
        return 1.-(u/rx)**2-(v/ry)**2
    heights=[(468,2655,225,267,.15,78),(522,2823,264,169,.194,123),
             (673,2839,225,174,-.11,151),(775,2735,179,187,.191,152),
             (880,2788,158,218,-.247,102),(901,2619,123,159,.448,113),
             (1059,2689,271,283,.076,104),(1062,2871,171,145,.135,92),
             (1214,2816,199,202,.38,103),(1240,2595,252,245,-.23,99),
             (1365,2524,171,197,.071,96),(1460,2617,188,217,.118,76),
             (1540,2717,176,193,.5,93),(1659,2683,199,192,.608,98),
             (1734,2686,133,172,.625,86),(1484,2856,203,174,-.17,74)]
    z=np.maximum.reduce([oval(*v[:-1])*v[-1] for v in heights])
    z+=a*19.16+b*4.231+c*5.391+d*1.82
    # Preserve the tiny original island at the foot of the northern bay.
    reach=smooth((y-2444.)/143.)*smooth((y-2411.-.08*(x-470.))/110.)
    reach+=(1.-reach)*smooth((x-904.)/123.)
    reach*=smooth((y-2261.)/68.)*smooth((3066.-y)/62.)
    reach*=smooth((x-198.)/57.)*smooth((1906.-x)/57.)
    z=np.minimum(z,198.67)
    h+=reach*np.maximum(z-h,0.)
    # Flat town centres and house plots, with a separate patch for each
    # district. Drainage between them remains natural and follows the relief.
    for site,w,depth,fade in [(TOWN,204.,185.,51.),(HAMLET,149.,131.,46.),
        (CAMP,131.,110.,31.),(PINES,116.,119.,41.),(OLD,157.,148.,56.),
        (PLANT,263.,254.,40.)]:
        xx,yy,zz=site
        dist=pad(x,y,xx-w*.5,xx+w*.5,yy-depth*.5,yy+depth*.5,16.)
        fringe=smooth((dist-2.21)/fade)
        ground=zz-.172+.023*np.sin(x*.16+y*.145)+.014*np.sin(y*.441-x*.137)
        h+=(ground-h)*(1.-fringe)
    for j,road in enumerate(roads):
        m=fitroad(h,xy,road,21.2 if j==0 else 15.36,j==0)
        if j==0:
            # Road shoulders must tie into the hills, including at the col.
            p.stats['pass_touched_vertices']=int((m<8.).sum())
    # At a shared junction the feather of a flat side road must not
    # overrule the steeper centreline of the branch below it.
    for road in roads[2::-1]:
        fitroad(h,xy,road,2.1,road is roads[0])
    protect=(sample(p.road,xy)>56)|(sample(p.roof,xy)>0)
    h[protect]=before[protect]
    assert float(abs(h-p.orig[1627:2048,602:1468]).max())<321.
    # Except for explicit lanes, the cut hillsides are not a valid footpath.
    # Keep both stock surveys north of the old road completely intact.
    yy,xx=np.mgrid[2450:3037,244:979]
    locked=(yy>=2464)&(xx<960)&(yy>=np.maximum(2454.,2445.+.097*(xx-464)))
    nav=p.nav[3474:4061,1268:2003]
    nav[locked]=0
    p.stats['cape_formerly_wet']=int(np.sum((before<.42)&(h>.42)))*4

def pathlist(p):
    def line(points):return motorway.road_samples(points,2.214)
    return [survey(p),line(VALLEY),line(LOWER),
        line([(1102.,2732.,68.),(1102.,2753.,68.),(1102.,2783.,68.)]),
        line([(1201.,2688.,68.),(1214.,2688.,68.),(1235.,2697.,68.)]),
        line([(1360.,2544.,55.4),(1360.,2525.,55.4),(1360.,2499.,55.4)]),
        line([(1470.,2664.,44.1),(1524.,2664.,44.1),(1561.,2655.,44.1),
              (1608.,2664.,44.1),(1639.,2664.,44.1)])]

def test(p):
    paths=pathlist(p)
    for i,(path,d,v)in enumerate(paths):
        gradient=motorway.summary(path,d,v)
        assert np.max(abs(gradient))<.116,i
    cape(p,paths)
    checkbed(p,paths)

def checkbed(p,paths):
    for k,(path,d,v)in enumerate(paths):
        left=motorway.left(d)
        pts=path[:,None,:2]+np.linspace(-5.18,5.18,9)[None,:,None]*left[:,None,:]
        diff=path[:,None,2]-height(p.h,pts)
        z=path[:,2]
        print('fitted',k,len(v),round(v[-1],1),np.round([z.min(),z.max(),diff.min(),diff.max()],3),'at',np.round(path[np.unravel_index(diff.argmin(),diff.shape)[0]],2))
        assert float(diff.min())>-.115 and float(diff.max())<1.05,(k,diff.min(),diff.max())


STEEL=(.317,.344,.333)
PINE=(.134,.168,.087)
IRONOXIDE=(.274,.136,.083)
TAR=(.111,.113,.102)
SIGN='#194735'
SEAMS=(.074,.067,.055)

@lru_cache(maxsize=1)
def stanchion():
    g=Mesh()
    cap(g,0,STONE,0.,.0,-.186,.367,.368,.444)
    cap(g,68,IRON,.0,.0,.157,.124,.146,1.131)
    for j in range(3):
        box(g,69,AMBER if j%2 else BLACK,0.,.0,1.098+j*.145,.163,.176,.153)
    return g

@lru_cache(maxsize=2)
def chevron(direction):
    g=Mesh()
    cap(g,68,STEEL,.0,.0,-.391,.073,.072,2.451)
    box(g,68,IRON,.0,.0,1.926,.073,1.316,.956)
    box(g,69,GOLD,-.047,.0,1.926,.031,1.261,.881)
    for i in (-1,1):
        for j in (-1,1):
            g.beam(69,BLACK,(-.073,i*.273-.173*direction,1.925+j*.357),
                   (-.073,i*.273+.174*direction,1.925),.166,.026,(1,0,0))
    return g

def marker(t,title,second):
    g=Mesh()
    for i in (-1,1):
        cap(g,0,STONE,.0,1.37*i,-1.781,.457,.49,2.067)
        cap(g,68,IRON,.0,1.37*i,.078,.133,.132,3.451)
    for z in (2.357,3.3):box(g,68,STEEL,-.127,.0,z,.123,4.342,.113)
    t.put(g,11)
    named(t.sub(-.239,0.,2.837,-pi*.5),title,4.641,1.52,SIGN,second=second,material=68,kind=11,style='transit')

def pave(p,key,road,primary=False,arm=False,mountain=False,accesses=()):
    path,tangent,v=road
    n=len(v)-1
    left=motorway.left(tangent)
    taper=np.minimum(v,v[-1]-v)
    w=5.291 if primary else 4.662
    lane=w-1.566
    # Evenly sampled, banked at the outer half of each bend. Max crossfall
    # at the edge is below the pedestrian step tolerance.
    curvature=np.gradient(tangent,axis=0)/np.gradient(v)[:,None]
    k=(curvature*left).sum(1)
    tilt=-np.clip(k*.387,-.019,.019)*smooth((taper-8.)/9.)
    bed=-.007 if arm else 0.
    def at(i,across,h=.0):
        return path[i]+np.r_[left[i]*across,h+bed+across*tilt[i]]
    def loc(i,y,z=.0,angle=0.):
        return Local(p,at(i,y,z),atan2(tangent[i,1],tangent[i,0])+angle)
    edge_points=np.stack([path[:,:2]+left*w,path[:,:2]-left*w],axis=1)
    rope=(np.abs(k)>.0207)&(taper>12.)
    verge=np.stack([path[:,:2]+left*11.,path[:,:2]-left*11.],axis=1)
    tall=height(p.h,verge)-path[:,None,2]
    for start in range(0,n,13):
        stop=min(start+13,n)
        tile=Local(p,path[(start+stop)//2],0.)
        g,b,f,d=Mesh(),Mesh(),Mesh(),Mesh()
        def pos(i,x,h=.0):return at(i,x,h)-tile.origin
        for j in range(start,stop):
            pts=edge_points[[j,j+1]].reshape(4,2)
            def nav(t,mask,num):cv2.fillConvexPoly(mask,np.int32(np.rint((t+1023.5)*16)),num,shift=4)
            # A single envelope covers both shoulders and the road crown.
            # Overlapping ends also keep crowns away from the inside curve.
            footprint(loc(j,0.),1.106,0.,4.51,2.*w+5.81,None,0,1)
            nav(pts[[0,2,3,1]],p.nav,1)
            def ribbon(g,m,c,x,h,y,z,normal=(0.,0.,1.)):
                g.face(m,c,[pos(j,x,h),pos(j+1,x,h),pos(j+1,y,z),pos(j,y,z)],normal=normal)
            def strip(g,m,c,x,width,z):
                ribbon(g,m,c,x-.5*width,z,x+.5*width,z)
            strip(g,8,TAR if primary else ASPHALT,.0,2.*w,0.)
            if j==start or j==n-1:
                # Extend the buried bearing beyond the last sample as well
                # as under each page boundary. Yards lap onto the tongue.
                for i in ([j] if j==start else [])+([n] if j==n-1 else []):
                    e=np.r_[tangent[i]*(1.251 if i==n else .273),0.]
                    a,q=pos(i,-w,-.013),pos(i,w,-.013)
                    g.face(68,IRON,[a-e,q-e,q+e,a+e],normal=(0.,0.,1.))
            for side in (-1,1):
                across=left[j]*side
                fixed=min(taper[j:j+2])
                crossing=any(side==sg and v[j]<end and v[j+1]>begin for sg,begin,end in accesses)
                handle=(primary or mountain) and fixed>7.8 and not crossing
                curb=.075*smooth((fixed-3.)/4.)
                track=np.array([at(j,side*lane),at(j+1,side*lane),
                      at(j+1,side*(w-.316)),at(j,side*(w-.316))])[:,:2]
                nav(track,p.nav,2)
                nav(track,p.roofs,0)
                if handle:
                    barrier=np.array([at(j,side*w),at(j+1,side*w),
                      at(j+1,side*(w+.719)),at(j,side*(w+.719))])[:,:2]
                    nav(barrier,p.nav,0)
                if curb>.002:
                    strip(g,56,STONE,side*(w+lane)*.5,w-lane,curb)
                    ribbon(g,0,CURB,side*lane,.0,side*lane,curb,-np.r_[across,.0])
                ribbon(b,0,TILE,side*w,-.531,side*w,curb,np.r_[across,.0])
                strip(b,52,ASH,side*(lane+.165),.238,curb+.007)
                if fixed>6.97:
                    strip(b,59,MILK,side*(lane-.223),.123,.016)
                    if primary or j%4<2:strip(b,59,GOLD,.119*side,.112,.011)
                # Heavy masonry on the inward cut, a W-beam and reflectors
                # over an exposed slope. A continuous safety kerb is solid.
                if handle:
                    x=side*(w-.041)
                    cut=tall[j,0 if side>0 else 1]
                    if cut>2.85:
                        hi=min(3.55,1.381+cut*.183)
                        ribbon(f,0,CURB,x,.021,x,hi,-np.r_[across,0.])
                        strip(f,0,STONE,x+side*.141,.372,hi)
                        ribbon(f,0,STONE,x+.358*side,.011,x+.358*side,hi,np.r_[across,0.])
                        if j%3==1:
                            b.box(68,IRON,pos(j,x-side*.05,.461),(.182,.181,.124))
                    else:
                        lo=.347
                        ribbon(f,0,STONE,x,.035,x,lo,-np.r_[across,0.])
                        strip(f,0,STONE,x+side*.059,.281,lo)
                        ribbon(f,0,STONE,x+side*.187,.0,x+side*.187,lo,np.r_[across,0.])
                        for rail in (.673,1.146):
                            f.beam(68,STEEL,pos(j,x,rail),pos(j+1,x,rail),.196,.097,(0,0,1))
                            b.beam(68,BRUSH,pos(j,x-side*.05,rail-.037),pos(j+1,x-side*.05,rail-.037),.027,.023,(0,0,1))
                        if j%2==0:
                            loc(j,x).put(stanchion(),1)
                            b.box(69,MILK,pos(j,x-side*.094,1.113),(.122,.147,.069))
                        if rope[j] and j%3==1 and side*k[j]<0:
                            loc(j,x+.246*side,.068,side*pi*.176).put(chevron(-side),11)
                            p.stats['curve_chevrons']+=1
                elif not crossing and fixed>7.57 and j%14==2:
                    lamp(loc(j,(w-.251)*side,.083,pi if side<0 else 0),1,1.167)
                if not crossing and (primary or mountain) and j%24==7 and fixed>8. and side==1:
                    if mountain:
                        lamp(loc(j,w-.133,.138),1,1.092)
                    else:
                        lamp(loc(j,w+.66,-.047),1,1.215)
            if j%5==3:
                # Silt, an intermittent asphalt repair seam and small washers.
                side=1 if j%2 else -1
                d.beam(8,SEAMS,pos(j,-.443,.007),pos(j+1,side*(lane-.5),.007),.013,.049,(0,0,1))
        tile.put(g,10,True);tile.put(f,10,True);tile.put(b,11);tile.put(d,1)
    root=Local(p,(.0,.0,.0),0.)
    for track_id,(a,z) in enumerate(((.0,.013),(w-1.032,.083),(-w+1.032,.083))):
        pts=[at(i,a,z)for i in range(n+1)]
        trace(root,'ridge_%s_%d'%(key,track_id),pts)
    if primary:
        for ix,u in enumerate((28.,606.,1264.,1724.,2125.,v[-1]-52.)):
            i=np.argmin(abs(v-u))
            titles=[('南岬镇    2.5 km','SOUTH CAPE   /   S8'),('连续回头弯','HAIRPIN BENDS'),('山口   ↑   南岬镇','PASS   /   S8'),
                    ('长下坡    减速','STEEP DESCENT'),('山谷居民区','VALLEY ROAD'),('南 岬 镇','SOUTH CAPE   /   S8')]
            marker(loc(i,w+3.79,.055),*titles[ix])
        p.stats['ridge_main_metres']=round(v[-1])
        p.stats['ridge_main_maxgrade_ppm']=round(1e6*np.max(abs(np.diff(path[:,2])/np.diff(v))))
        p.stats['ridge_main_radius_cm']=round(100./np.max(abs(k)))
    p.stats['ridge_network_metres']+=round(v[-1])

def woods(p):
    # Avoid the older stock forest, mapped roads and the top of the sea cliffs.
    rng=np.random.default_rng(604293)
    dy,dx=np.gradient(p.h,2.)
    grid=np.mgrid[2380:3030:6,218:1885:6].reshape(2,-1).T
    xy=(grid+rng.uniform(-2.682,2.682,grid.shape))[:,::-1]
    h=height(p.h,xy)
    old=height(p.orig,xy)
    slope=height(np.hypot(dx,dy),xy)
    ok=(old<.5)&(h>3.4)&(slope<1.233)&(sample(p.clear,xy)==0)&(sample(p.nav,xy)!=1)
    extra=.48+.391*np.sin(xy[:,0]*.0368+xy[:,1]*.019)*np.sin(xy[:,1]*.053)+.1*np.sin(xy[:,0]*.247)
    ok&=(extra>rng.uniform(.02,1.23,len(h)))
    for site,w,d in [(TOWN,200,180),(CAMP,132,114),(PINES,119,123),(HAMLET,153,135),
                     (PLANT,263,254),(OLD,157,148)]:
        ok&=(np.abs(xy[:,0]-site[0])>w*.5+6.)|(np.abs(xy[:,1]-site[1])>d*.5+6.)
    for k in np.flatnonzero(ok):
        x,y=xy[k]
        fir=rng.random()<.81
        tall=rng.uniform(4.612,13.571)
        ref=10 if fir else int(rng.integers(11,13))
        if slope[k]>.74:
            ref=int(rng.choice([2,3,4,16,16]))
            tall=rng.uniform(.836,1.968)
        p.instance(ref,(x,y,h[k]-.182-.251*slope[k]),rng.uniform(-pi,pi),tall,11)
        if tall>3.:
            p.stats['ridge_trees']+=1
            if rng.random()<.35:p.instance(4,(x+.73,y-.443,h[k]-.183),.3*tall,rng.uniform(.673,1.265))

def roads(p):
    sections=pathlist(p)
    cape(p,sections)
    checkbed(p,sections)
    keys=('s8','valley','power','farm','camp','pines','ruins')
    for i,(key,road) in enumerate(zip(keys,sections)):
        pave(p,key,road,i==0,i>2)
    woods(p)
    # Cross the summit on foot without acquiring a shortcut into the sea.
    main=sections[0][0]
    idx=int(main[:,2].argmax())
    p.destination('南岬山口 · S8',Local(p,main[idx],0.),.0,.0,.08)
    p.destination('南岬镇 · 西口',Local(p,main[-1],0.),.0,.0,.08)
    p.ridges=sections
    with (p.out.parent/'SouthPass.tsv').open('w')as out:
        print('part','x','y','z','u','v','distance',sep='\t',file=out)
        for key,(pts,d,length)in zip(keys,sections):
            for a,b,l in zip(pts,d,length):print(key,*np.round([*a,*b,l],4),sep='\t',file=out)

