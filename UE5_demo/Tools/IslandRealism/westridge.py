"""Access roads to the two settled benches of the Western Ridge.

At each house the door and foundation are fixed. At each junction the
centre of the existing side street supplies a matching tangent and datum.
"""
from waterworks import *
import rockface
from region import height,smooth,sample
from scipy.spatial import cKDTree
import motorway
import southpass
from coastroad import station

# Lower approach starting on the valley road near elevation 30.
FIRST=[
 (-237.,393.,29.446),(-253.,388.,30.17),(-278.,386.,32.22),
 (-301.,382.,34.98),(-309.,369.,36.96),(-302.,359.,38.5),
 (-286.,358.,40.43),(-267.,360.,42.564),(-245.,356.,45.47),
 (-224.,343.,47.44),(-216.,324.,49.466),(-216.,296.,50.2),
 (-216.,267.595,51.078)]

# A loop in the timber belt adds climbing distance. The road enters
# the high hamlet from its north side, above the two cottage porches.
HIGH=[
 (-696.,255.48,51.076),(-696.,278.,51.312),(-696.,300.,51.572),(-687.,320.,52.806),
 (-664.,322.,54.734),(-640.,312.,57.93),(-621.,290.,60.71),
 (-615.,269.,62.96),(-609.,251.,65.028),(-594.,236.,66.93),
 (-573.,228.,68.97),(-550.,227.,71.331),(-527.,237.,73.989),
 (-503.,255.,77.395),(-474.,258.,79.66),(-446.,251.,82.63),
 (-429.,251.,85.407),(-413.,267.,88.004),(-398.,278.,91.009),
 (-378.,275.,93.037),(-362.,272.,94.826),(-352.,276.,96.04),
 (-346.,285.,96.436)]

def sweep(p,vertices,tag,core=5.98,cap=.122):
    xy=np.array(vertices,float)
    ends=xy[[0,-1],:2]
    xyz,t,v=motorway.road_samples(xy,1.92)
    n=motorway.left(t)
    floor=height(p.h,ends)
    print('valley control',tag,'ground start/end',floor,xyz[[0,-1],2])
    turns=np.linalg.norm(np.gradient(t,axis=0),axis=1)/np.gradient(v)
    # Smooth the grade on the straight departure and arrival aprons.
    # All intermediate samples share one vertical curve. No spikes as
    # slope changes between project control points.
    even=np.minimum(v,v[-1]-v)
    weights=.62+.38*smooth(even/10.)
    curve=np.cumsum(np.r_[0.,(weights[1:]+weights[:-1])*.5*np.diff(v)])
    xyz[:,2]=xy[0,2]+(xy[-1,2]-xy[0,2])*curve/curve[-1]
    grade=np.gradient(xyz[:,2])/np.gradient(v)
    print(tag,'length',v[-1],'slope',np.max(abs(grade)),'radius',1./turns.max())
    assert np.max(abs(grade))<cap and turns.max()<.142
    p.stats['west_'+tag+'_m']=round(v[-1])
    p.stats['west_'+tag+'_grade_ppm']=round(1.e6*np.max(abs(grade)))
    border=tuple(float(a)for dim in xyz[:,:2].T for a in (dim.min(),dim.max()))
    h,coord,x,y=window(Local(p,(.0,.0,.0),.0),border,36.)
    k,l,d=station(xyz[:,:2],coord)
    idx=np.arange(len(v))
    proposed=np.interp(k,idx,xyz[:,2])
    ends=np.interp(k,idx,even)
    room=cv2.distanceTransform(np.uint8(p.roof==0),cv2.DIST_L2,5)
    clearance=sample(room,xyz[:,:2])
    print('edge clearance',tag,min(clearance),xyz[np.argmin(clearance)])
    print('road over original',tag,np.quantile(xyz[:,2]-height(p.h,xyz[:,:2]),[0,.1,.5,.9,1.]).round(2))
    strength=1.-smooth((d-core)/np.clip(8.+abs(proposed-h)*1.344,8.,28.))
    # Do not allow falloff on the far side of either trip end to bury
    # windows, driveways, cliff-side trees or the existing lane.
    drop=.043+.193*smooth(ends/8.21)
    crown=proposed-drop
    out=np.maximum(.0,np.maximum(-k,k-(len(v)-1)))*(v[1]-v[0])
    strength*=1.-smooth(out/5.676)
    strength*=smooth((sample(room,coord)-.78)/3.69)
    h+=strength*(crown-h)
    centre=xyz[:,:2]+1024.
    cv2.polylines(p.clear,[np.int32(centre)],False,1,18)
    accesses=((1,192.,200.8),) if tag=='lower' else ((1,v[-1]-18.,v[-1]),)
    southpass.pave(p,'west_'+tag,(xyz,t,v),mountain=True,accesses=accesses)
    # Connect one unbroken swathe between the street cost on each
    # approach and the central 6 m of the newly laid surface.
    cv2.polylines(p.nav,[np.int32(centre)],False,1,6)
    cv2.polylines(p.roofs,[np.int32(centre)],False,0,7)
    # The same curves are used for on-road collision validation.
    result=np.c_[xyz,t,v]
    np.savetxt(p.out.parent/('West_'+tag+'.tsv'),result,fmt='%.5f',delimiter='\t')
    return xyz,t,v

def access(p):
    take_up(p)
    a=sweep(p,FIRST,'lower')
    b=sweep(p,HIGH,'high')
    weststeps(p,a)
    rockface.weather(p)
    verges(p,a,b)

def take_up(p):
    """Retire the two blind ends and the 1 in 2 inclined street.
    Match the authored bridge tiles by coordinates in the three maps.
    The last lower landing on the town side is kept."""
    import union
    slabs={(-704,256),(-224,256),(-704,288),(-704,320),(-704,352),(-224,288),(-224,320),(-224,352),
           (-192,320),(-192,352),(-160,352),(-128,352),(-128,320),(-96,320)}
    bars={(-696,306),(-216,297)}
    for code,version in ((1,'Union'),(2,'Survey'),(4,'Classic')):
        if code==1:models,pages=p.models,p.pages
        else:_,models,pages,_,_=union.scene(p.data,version)
        skip={tuple(q[:2])for q in p.revisions[code]}
        count=0
        ramps=0
        for i,(kind,x,y,rows)in enumerate(pages):
            if not (-794<=x<=0 and 142<=y<=455):continue
            for j,r in enumerate(rows):
                idx,m=r[:2].view('<i4')
                if idx<0 or (i,j)in skip:continue
                org=r[[9,17,13]]
                # The sloping asphalt ribbon and the lane masks are
                # separate splines in world space. Unlike the abutments,
                # they all have zero origin. Keep the flat town approach.
                if kind==5 and m in (3,28) and np.all(np.abs(org)<.001):
                    pts,faces=models[idx]
                    if len(pts)in (242,484):
                        coord=pts[:,:3]@r[6:18].reshape(3,4)[[0,2,1],:3].T+org
                        lo,hi=coord.min(0),coord.max(0)
                        if (lo[0]>-221 and hi[0]<-69 and lo[1]>286 and hi[1]<348 and
                                lo[2]>16.4 and hi[2]<56. and hi[1]>321):
                            p.revisions[code].append((i,j,idx,m))
                            keep=coord[faces,1].mean(axis=1)<302.22
                            if keep.any():
                                sel,index=np.unique(faces[keep].ravel(),return_inverse=True)
                                p.add(pts[sel],index.reshape(-1,3),m,r[6:],10 if m==28 else 11,
                                      m==28,r[3:6],code)
                            ramps+=1
                            continue
                slab=kind==14 and m==0 and tuple(org[:2])in slabs
                road=kind==5 and m in (3,28) and abs(float(org[2])-51.)<.06 and (
                    (abs(float(org[0])+216.)<.13 and 267.<=org[1]<=330.) or
                    (abs(float(org[0])+696.)<.13 and 255.<=org[1]<=318.))
                bar=kind==0 and m==9 and tuple(org[:2])in bars
                if kind==14 and m==35 and -235<org[0]<-91 and 308<org[1]<362:
                    p.revisions[code].append((i,j,idx,m))
                if not (slab or bar or road):continue
                v=models[idx][0][:,:3]@r[6:18].reshape(3,4)[[0,2,1],:3].T+org
                if v[:,2].min()<16.91 or v[:,2].max()>55.5:continue
                p.revisions[code].append((i,j,idx,m))
                count+=1
        print('retired western tiles',version,count,'ramp finishes',ramps)
        assert ramps==12,(version,ramps)
        p.stats['west_removed_splines_'+version]=ramps
        p.stats['west_retired_'+version]=count
        if code!=1:del models,pages

def weststeps(p,approach):
    import stonecut
    # Lead from a break in the road rail across a level stone path.
    # Sample the actual height of that kerb, independent of spline length.
    xyz,t,v=approach
    k=np.argmin(abs(v-196.4))
    n=motorway.left(t)[k]
    tilt=-np.clip(.387*np.gradient(t,axis=0)[k].dot(n)/np.gradient(v)[k],-.019,.019)
    z=xyz[k,2]+tilt*4.17+.074
    foot=xyz[k,:2]+n*3.794
    join=xyz[k,:2]+n*9.59
    head=np.array([-188.77,345.12])
    s=Local(p,(*head,z),.0)
    root=Local(p,(0.,0.,0.),.0)
    short=(foot,join,head)
    for j,(a,b) in enumerate(zip(short,short[1:])):
        dx,dy=b-a
        length=hypot(dx,dy)
        t=Local(p,(*a,z),atan2(dy,dx))
        width=1.789 if not j else 1.522
        h,c,u,r=window(t,(-10.,length+10.,-19.,19.),3.)
        d=pad(u,r,.72,length+1.,-2.48,2.48,.81)
        weight=(1.-smooth(d/10.121))*smooth((c[:,:,0]-foot[0]-.07)/2.71)
        h+=weight*(z-.31-h)
        g=Mesh();bld=Mesh()
        left=.452 if j==0 else -1.238
        # Keep the acute corner of this diagonal apron behind the
        # first riser. Otherwise it hangs over the flight by one metre.
        right=length+(1.118 if not j else -1.368)
        mid=(right+left)*.5
        box(g,0,SLATE,mid,.0,-.467,right-left,width*2.,.841)
        for row in range(5):
            box(g,52,CEMENT if row in (1,2,3)else stonecut.SILL,mid,(row-2)*width*.4,-.05+j*.007,right-left,.4*width-.018,.102)
        if j:
            for side in (-1,1):
                r=side*(width-.103)
                stonecut.handrail(g,bld,1.127,length-3.841,r,.0,.0)
                stonecut.post(t.sub(1.529,r,.0),side)
                stonecut.post(t.sub(length-4.277,r,.0),side)
        t.put(g,10,True);t.put(bld,1)
        footprint(t,mid,.0,right-left+1.34,2.*width+2.347,0,0,1)
        footprint(t,mid,.0,right-left+1.436,2.*width-.157,2,0,1)
    measured_path(root,'G2_ledge_westpass',[(*a,z+.011) for a in short],True)
    # The outward side of the landing is a small lookout over the town.
    h,c,u,r=window(s,(-23.,19.,-19.,22.))
    d=pad(u,r,-4.26,2.42,-3.3,4.4,1.144)
    h+=(1.-smooth(d/10.42))*(z-.255-h)
    g=Mesh();b=Mesh()
    for centre,width,y,depth in ((-2.051,5.23,1.127,6.11),(1.38,1.642,2.619,3.117)):
        box(g,0,SLATE,centre,y,-.344,width,depth,.519)
        box(g,7,COBBLE,centre,y,-.059,width,depth,.131)
    for a,q in (((-4.49,-.45,.0),(-4.49,4.,.0)),((-4.49,4.,.0),(2.,4.,.0)),((2.,4.,.0),(2.,1.57,.0))):
        guard(g,b,a,q,1.174,JADEPIPE)
    for x in (-3.743,-.869):
        box(g,0,GRANITE,x,3.04,.187,.233,.48,.401)
    for i in range(6):
        box(g,4,REDWOOD,-2.307,2.853+i*.084,.425,3.256,.077,.057)
    s.put(g,10,True);s.put(b,1)
    footprint(s,-1.22,1.127,7.356,6.718,0,0,1)
    footprint(s,-1.11,.181,5.591,4.614,2,0,1)
    spot(s,-3.587,1.552,21.,mesh=18,hours=(9,18))
    sound(s,'Rustle',.23,1.881,1.77,46.,.362,pitch=.81)
    last=stonecut.stair(s,'westhill',(-100.611,312.883,18.275),12,15,1.917,(-91.73,301.991),1)
    stonecut.post(last.sub(.0,-1.972,.02),5)
    # Low wayfinding board, normal to the incoming track.
    stonecut.post(s.sub(.814,2.631,.06),7)
    named(s.sub(.716,2.404,1.65,-.369),'西岭步道',2.42,.74,'#235852',second='RIDGE STEPS   /   180',kind=11)
    landmark(s,'西岭步道观景台',-1.822,.473,.019)

def verges(p,a,b):
    for tag,road,distance,side,label,sub in (
        ('lower',a,26.,1,'西岭老街   ↑','RIDGE ROAD    /    W2'),
        ('lower',a,167.,-1,'山径观景台','VIEWPOINT    30 m'),
        ('high',b,29.,1,'云杉坳   ↑','SPRUCE HOLLOW  /  W3'),
        ('high',b,234.,-1,'连续弯道','SLOW     /     20'),
        ('high',b,412.,1,'进村慢行','WATCH FOR WALKERS')):
        path,t,v=road
        i=np.argmin(abs(v-distance))
        x,y=path[i,:2]+motorway.left(t)[i]*side*7.236
        level=height(p.h,np.array([(x,y)]))[0]
        z=max(path[i,2]-.686,level)
        site=Local(p,(x,y,z),atan2(t[i,1],t[i,0]))
        southpass.marker(site,label,sub)
        sound(site,'Pass' if distance<40 else 'Rustle',.0,.0,1.477,61.,.34,pitch=.913 if side<0 else 1.057)
    end=Local(p,b[0][-1],.0)
    sound(end,'Village',2.9,6.6,2.38,57.,.33,5.,(6,21))
    landmark(end,'云杉坳山村',.0,.0,.034)
