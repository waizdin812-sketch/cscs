"""G2 perimeter road. Derive a single closed loop across the same two
street surveys and the same bridge used by the live road atlas."""
from waterworks import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from region import height,sample,smooth
import motorway,sealink
from littoral import grid,measured,islands

# Survey anchors are intentionally on the through route. The north-west
# fort, south valley switchbacks and both fishing ports remain spur roads.
# Start at the south landing. The return leg is the new north-south span.
ANCHORS=[(2388.,2399.),(2179.,2422.),(1828.,2287.),(1522.,2093.),(1391.,2109.),
 (891.,2102.),(652.,2067.),(364.,2215.),(199.,2054.),(183.,2008.),(123.,1936.),(18.,1875.),(102.,1522.),
 (-48.,942.),(-121.,564.),(-69.,405.),(22.,368.),(71.,296.),(28.,251.),(-36.,241.),(-16.,180.),(-14.,92.),(122.,98.),(343.,134.),(693.,95.),
 (1084.,-69.),(1379.,107.),(1687.,-193.),(2035.,-59.),(2419.,152.),
 (2408.,537.),(2374.,801.),(2282.,1180.),(2271.,1548.)]

def through(p):
    """Work along the paint, avoiding the walls of adjacent buildings.
    Do not allow the new bridge itself to shortcut the land survey."""
    walk=np.where(p.nav==255,p.cost,p.nav)
    ignore=(p.roof>0)|(p.roofs==1)
    h=grid(measured(p))
    slope=np.hypot(*np.gradient(h))
    road=((p.road>49)|(walk==1))&~ignore
    # Close the thin seams between old painted street tiles and retain
    # their distance field for choosing the widest continuous lane.
    radius=cv2.distanceTransform(road.astype('u1'),cv2.DIST_L2,5)
    zone=cv2.morphologyEx(road.astype('u1'),cv2.MORPH_CLOSE,
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))).astype(bool)
    zone&=~ignore
    zone[1024+1721:1024+2214,1024+2232:1024+2552]=False
    labels,main,_=islands(zone)
    yy,xx=np.nonzero(labels==main)
    xy=np.column_stack((xx-1023.5,yy-1023.5))
    seek=cKDTree(xy)
    width=radius[yy,xx]
    penalties=(1.+3.19/np.maximum(width,.181)**1.45+5.2*(walk[yy,xx]==0)+
               7.15*np.minimum(1.,slope[yy,xx])**2+.212*(p.clear[yy,xx]>0))
    index=np.full(road.shape,-1,'i4')
    index[yy,xx]=np.arange(len(xx))
    links=[]
    for dx,dy in [(1,0),(0,1),(1,1),(-1,1)]:
        other=index[yy+dy,xx+dx]
        u=np.flatnonzero(other>=0);v=other[u]
        w=(penalties[u]+penalties[v])*.5*np.hypot(dx,dy)
        links.append((u,v,w))
    aa,bb,weight=map(np.concatenate,zip(*links))
    graph=coo_matrix((weight,(aa,bb)),shape=(len(yy),len(yy))).tocsr()
    ids=[]
    for pos in ANCHORS:
        gap,best=seek.query(pos,k=200)
        score=np.sqrt(gap**2+1.)+2.12*np.maximum(4.63-width[best],.0)
        found=np.argmin(score)
        assert gap[found]<41.,(pos,gap[found])
        ids.append(best[found])
    result=[ids[0]]
    last={ids[0]:0}
    for a,b in zip(ids,ids[1:]):
        _,prev=dijkstra(graph,directed=False,indices=a,return_predecessors=True)
        steps=[b]
        while steps[-1]!=a:
            previous=prev[steps[-1]]
            assert previous>=0,(xy[a],xy[b])
            steps.append(previous)
        for q in steps[-2::-1]:
            # Erase a spur when an anchor is a little inside a side lane.
            if q in last:
                while len(result)>last[q]+1:last.pop(result.pop())
            else:
                last[q]=len(result);result.append(q)
    centre=xy[result]
    centre[0]=p.bay[-1,:2]
    centre[-1]=p.bay[0,:2]
    retain=np.ones(len(centre),bool)
    for j in range(len(centre)-12):
        if not retain[j]:continue
        delta=centre[j+12:j+94]-centre[j]
        close=np.flatnonzero(np.einsum('ij,ij->i',delta,delta)<27.)
        if len(close):retain[j+1:j+12+close[-1]]=False
    centre=centre[retain]
    assert np.linalg.norm(np.diff(centre,axis=0),axis=1).max()<14.
    centre[1:-1]=gaussian_filter1d(centre,4.264,axis=0,mode='nearest')[1:-1]
    # Resample once. Keeps the measurement and the direction signs on
    # the same chainage, independent of road bearing and diagonal steps.
    chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
    pos=np.linspace(0.,chain[-1],round(chain[-1]) +1)
    route=np.column_stack([np.interp(pos,chain,col) for col in centre.T])
    print('G2 mainland',len(route),'width 10/50/90',np.quantile(sample(radius,route),[.1,.5,.9]))
    assert np.linalg.norm(np.diff(route,axis=0),axis=1).min()>.1
    return route

def splice(xy,alignment,lead=12):
    """Follow actual surveyed bridge decks rather than the old paved
    bank left in the diffuse atlas at each abutment."""
    tree=cKDTree(xy)
    gaps,(a,b)=tree.query(alignment[[0,-1],:2])
    if a>b:alignment=alignment[::-1];a,b=b,a
    assert max(gaps)<31. and a>lead and b+lead<len(xy),(gaps,a,b)
    # Blend the tangent on the last few metres of the original street.
    point=alignment[:,:2]
    last=xy[a-lead:a]
    first=xy[b+1:b+lead+1]
    def approach(seq,head):
        diff=head[1]-head[0]
        steps=np.arange(1,lead+1)[:,None]
        end=head[0]-steps*diff/max(.001,np.linalg.norm(diff))
        return seq+(end-seq)*smooth(1.-steps/(lead+1))
    return np.vstack((xy[:a-lead],approach(last[::-1],point)[::-1],point,
                      approach(first,point[::-1]),xy[b+lead+1:]))

def resample(xy):
    k=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    return np.column_stack([np.interp(np.linspace(0.,k[-1],1+round(k[-1])),k,v)for v in xy.T])

def station(xy,coords):
    """Continuous projected distances. A nearest sample alone creates
    a visible staircase on the steepest parts of the west coast."""
    d,i=cKDTree(xy).query(coords)
    direction=np.gradient(xy,axis=0)
    speed=np.linalg.norm(direction,axis=1)
    direction/=speed[:,None]
    delta=coords-xy[i]
    along=(delta*direction[i]).sum(axis=-1)
    r=(delta*motorway.left(direction[i])).sum(axis=-1)
    return i+along/speed[i],r,d


def carriageways(p):
    def strip(point):
        for kind,x,y,rows in p.pages:
            if kind!=10 or abs(x-point[0])>114 or abs(y-point[1])>114:continue
            for row in rows:
                idx,mat=row[:2].view('<i4')
                if mat!=8 or idx<0:continue
                o=row[[9,17,13]]
                if np.linalg.norm(point-o[:2])>.21:continue
                # Original carriageways have two half-width strips, each
                # quad following the road crown. Final sections use some
                # common vertices at the steel expansion joint.
                v=p.models[idx][0][:,:3]@row[6:18].reshape(3,4)[[0,2,1],:3].T+o
                mid=np.vstack((v[3::8],v[(len(v)-1)//8*8+2]))
                assert len(mid)>20 and np.linalg.norm(np.diff(mid,axis=0),axis=1).max()<3.
                return mid
        raise ValueError(('missing surveyed road deck',point))
    west=strip((951.18,-47.40))
    east=strip((1195.74,-48.09))[::-1]
    red=np.vstack((west,np.linspace(west[-1],east[0],93)[1:-1],east))
    return red,strip((943.36,2109.97)),gully(p)

def gully(p):
    """Carry the G2 across the drainage hollow instead of taking
    through traffic into the old museum forecourt."""
    s=Local(p,(0.,0.,0.),0.)
    points=[(186.313,2076.91,11.039),(174.,2074.932,11.124),
            (156.,2066.,11.501),(140.,2052.,11.536),
            (131.,2036.,11.003),(128.5,2021.,10.572),
            (128.5,2011.937,10.444)]
    chain=sealink.bridge(s,'G2_gully',points,11.57,bridge=True)
    cv2.polylines(p.clear,[np.int32(chain[:,:2]+1024)],False,1,19)
    for endpoint,j in ((0,1),(-1,-2)):
        pos=chain[endpoint]
        normal=chain[j,:2]-pos[:2]
        normal/=np.linalg.norm(normal)
        site=Local(p,pos,atan2(normal[1],normal[0]))
        slab=Mesh()
        box(slab,0,LIMESTONE,6.381,.0,-1.75,.934,11.549,2.586)
        for a in (-1,1):
            slab.beam(0,PEWTER,(1.15,5.721*a,-1.49),(6.471,5.721*a,-1.55),.197,2.551)
            box(slab,0,SEAWHITE,6.387,4.959*a,-1.169,1.013,.563,1.371)
            box(slab,68,ALLOY,6.899,4.959*a,-.577,.093,.462,.217)
        site.put(slab,11)
        h,xy,x,y=window(site,(-7.,14.,-16.,16.))
        end=smooth((x+5.513)/5.46)*(1.-smooth((x-5.1)/6.72))
        alpha=end*(1.-smooth((abs(y)-6.0)/6.74))
        h+=alpha*(pos[2]-.042-.011*abs(y)-h)
        k=site.sub(6.21,5.589,.4,pi*.5)
        named(k,'榕 河 溪 桥',1.759,.384,'#363928',back=True,kind=11)
        for v in (-.629,.629):
            g=Mesh()
            tube(g,68,BRUSH,(v,.068,-.409),(v,.068,.124),.047,7)
            k.put(g,1)
    centre=Local(p,chain[len(chain)//2],.0)
    sound(centre,'Rubber',.0,.0,.266,37.,.093,5.,(6,22),gap=(8.,14.),pitch=1.143)
    return chain

def cut(p,xy,ends,extra=12.,width=5.9,fall=9.652):
    dist,(a,b)=cKDTree(xy).query(ends)
    assert a<b and max(dist)<18.,(ends,dist)
    xy=xy[a:b+1]
    pos=np.arange(len(xy))
    surf=height(p.h,xy)
    route=np.interp(pos,(0,pos[-1]),surf[[0,-1]])
    h,coords,_,_=window(Local(p,(0.,0.,0.),0.),tuple(v for c in xy.T for v in (c.min(),c.max())),width+fall)
    t,r,d=station(xy,coords)
    top=np.interp(t,pos,route)
    blend=(1.-smooth((d-width)/fall))*smooth(t/extra)*smooth((pos[-1]-t)/extra)
    blend[sample(p.roof,coords)>0]=0.
    h+=blend*(top-.006*abs(r)-h)
    print('G2 grading',ends,np.round([surf[0],surf[-1]],3),len(xy))
    return xy

def circuit(p):
    xy=through(p)
    decks=carriageways(p)
    for deck in decks:
        xy=splice(xy,deck)
    xy=resample(xy)
    free_fields(p,xy)
    adjust_crossings(p,xy)
    crests(p,xy)
    ridge=cut(p,xy,[(-21.,1004.),(-72.,883.)],19.,6.878,7.01)
    import stonecut
    cv2.polylines(p.clear,[np.int32(ridge+1024)],False,1,29)
    stonecut.ledge(p)
    stonecut.breastwork(p,ridge)
    # Leave the whole cliff-side house at its original finish level.
    # Reconnect the carriageway in the valley at the foot of the cut.
    ml=np.zeros_like(p.nav)
    cv2.polylines(ml,[np.int32(xy+1024)],False,1,4)
    mask=(ml>0)&(p.roof==0)&(p.roofs!=1)
    p.nav[mask]=1
    p.clear[mask]=1
    elevation=height(p.h,xy)
    for deck in decks:
        t,r,d=station(deck[:,:2],xy)
        on=(t>=0)&(t<=len(deck)-1)&(d<3.)
        elevation[on]=np.interp(t[on],np.arange(len(deck)),deck[:,2])
    for deck in decks:
        cv2.polylines(p.nav,[np.int32(deck[:,:2]+1024)],False,1,4)
        cv2.polylines(p.roofs,[np.int32(deck[:,:2]+1024)],False,0,4)
    datum(p,xy,elevation)
    waymark(p,xy,elevation)
    roadside(p,xy)
    p.circuit=np.vstack((xy[::5],p.bay[::3,:2],p.bay[-1,:2]))
    p.circuit[-1]=p.circuit[0]
    z=np.gradient(elevation)
    road=sample(p.road,xy)
    nav=sample(p.nav,xy)
    ids=np.flatnonzero((abs(z)>.157)|(road<42)|(nav!=1))
    for k in np.split(ids,1+np.flatnonzero(np.diff(ids)>8)):
        if len(k):print('G2 junction',k[0],k[-1],xy[k[0]].round(2),xy[k[-1]].round(2),
                        round(max(abs(z[k])),2),min(road[k]),min(nav[k]))
    p.stats['G2_metres']=round(np.linalg.norm(np.diff(xy,axis=0),axis=1).sum()+p.bay[-1,7])
    np.savetxt(p.out.parent/'G2.tsv',np.c_[np.zeros(len(xy)),xy,elevation],
               header='line\tx\ty\tz',comments='',fmt='%d\t%.4f\t%.4f\t%.4f')
    print('G2 circumference',p.stats['G2_metres'])

def exitboard(s,title,line):
    # Single column outside the walkway. Bolt plates; diagonal anti-twist
    # braces and a short back rail so the assembly is readable from behind.
    a=Mesh();b=Mesh()
    tube(a,68,BRUSH,(.0,.0,-.591),(.0,.0,4.389),.123,10,.084)
    tube(a,68,CURB,(.0,.0,-.454),(.0,.0,.277),.236,8)
    tube(b,68,STEELWORK,(.0,.0,.264),(.0,.0,.302),.204,8)
    for i in range(6):
        x=.162*cos(i*pi/3);y=.162*sin(i*pi/3)
        tube(b,68,PEWTER,(x,y,.292),(x,y,.337),.022,6)
    for z in (3.347,4.113):
        box(a,68,ALLOY,.0,.0,z,.115,3.561,.109)
        box(b,68,BRUSH,.0,.0,z,.251,.293,.097)
    for sign in (-1,1):
        tube(b,68,ALLOY,(.0,.0,2.613),(.0,sign*1.321,3.345),.046,8)
    named(s.sub(-.168,.0,3.733,-pi/2),title,3.88,1.123,'#0a535e',second=line,material=68,frame=PEWTER,kind=11)
    s.put(a,11);s.put(b,1)

def waymark(p,xy,elevation):
    b=p.bay
    for ix,sign,second in ((17,1,'G2    /    SOUTH SOUND     •     南埠'),(-21,-1,'G2    /    SOUTH SOUND     •     北铸')):
        x,y,h,u,v,w,roll,_=b[ix]
        site=Local(p,(x,y,h),atan2(v,u))
        r=(w+2.353)*sign
        exitboard(site.sub(.0,r,.128+roll*r,.0 if sign>0 else pi),'G2   南浦跨海大桥',second)


def free_fields(p,xy):
    # Legacy fence posts, seed rows and mulch were placed by parcel
    # before the last terrain and road pass. Keep their off-road faces.
    road=np.zeros_like(p.nav)
    cv2.polylines(road,[np.int32(xy+1024)],False,1,9)
    for k in (7,8):
        mat,v,f=p.legacy[k]
        assert mat==(54 if k==7 else 62)
        sel=sample(road,v[:,:2]*.01)[f].any(1)
        if k in p.removals:
            prev=np.unpackbits(np.frombuffer(p.removals[k],'u1'),bitorder='little')
            sel|=prev[:len(f)].astype(bool)
        p.removals[k]=np.packbits(sel,bitorder='little').tobytes()
        p.stats['clear_crops_'+str(k)]=int(sel.sum())
    # Also trim the replacement vegetation. Signs and street lights use
    # other models even where they share the same visibility cell.
    import struct
    for (layer,u,v,mask),rows in p.groups.items():
        if layer!=1 or mask:continue
        keep=[]
        for rec in rows:
            model=struct.unpack_from('<i',rec)[0]
            if model in (-5,-6,-7):
                q=np.frombuffer(rec,'<f4')[[9,17]]
                if sample(road,q):
                    p.stats['cleared_rows']+=1
                    continue
            keep.append(rec)
        rows[:]=keep
    for key in [key for key,rows in p.groups.items() if not rows]:del p.groups[key]

def smoothgrade(p,xy,start,end):
    tree=cKDTree(xy)
    gap,(i,j)=tree.query((start,end))
    assert max(gap)<12.,(start,end,gap)
    local=xy[min(i,j)-12:max(i,j)+13]
    h,coords,_,_=window(Local(p,(0.,0.,0.),0.),tuple(v for col in local.T for v in (col.min(),col.max())),13.)
    t,r,d=station(local,coords)
    target=gaussian_filter1d(height(p.h,local),6.47,mode='nearest')
    line=np.interp(t,np.arange(len(local)),target)
    weight=(1.-smooth((d-3.41)/4.75))*smooth(t/14.)*smooth((len(local)-t-1)/14.)
    weight[sample(p.roof,coords)>0]=0.
    h+=weight*(line-.0092*abs(r)-h)

def crests(p,xy):
    for a,b in [((1530,2229),(1510,2184)),((1492,2174),(1467,2151)),((259,2135),(249,2116)),
                ((72,305),(68,282)),((16,255),(3,253)),((7,114),(4,93)),
                ((98,93),(121,103)),((184,126),(232,151)),((364,125),(388,131)),
                ((2399,661),(2395,675)),((2186,1476),(2218,1503))]:
        smoothgrade(p,xy,a,b)
    # Ease the south edge of the Xiling junction onto the concrete
    # crossing. The old strip ends 13 cm above the verge here.
    h,coords,u,v=window(Local(p,(67.45,278.7,0.),0.),(-10.,10.,-10.,10.))
    h+=.118*(1.-smooth((np.hypot(u,v)-1.536)/6.768))
    # The last two metres meet a tongue in the concrete approach deck.
    for k,n in ((0,-1),(-1,0)):
        x,y,z,u,v,_,roll,_=p.bay[n]
        site=Local(p,(x,y,z),atan2(v,u))
        h,coords,left,side=window(site,(-9.,9.,-11.,11.))
        away=left*(1. if k==0 else -1.)
        alpha=smooth(1.-np.maximum(away,.0)/7.126)*smooth((away+2.782)/2.382)
        alpha*=1.-smooth((abs(side)-4.97)/4.9)
        h+=alpha*(z+roll*side-.023-.036*away-h)


def adjust_crossings(p,xy):
    """At the railway overpass two diagonal approaches were overlaid
    on an older straight deck. Keep the abutments, open the guard rails
    on the true carriageway. Drop kerbs across three older crosswalks.
    Match by origin and finish on each island layout, never by mesh id.
    """
    import union
    zones=((2368,864),(2336,1152),(2304,1152))
    seek=cKDTree(xy)
    for variant,version in ((1,'Union'),(2,'Survey'),(4,'Classic')):
        if variant==1:models,pages=p.models,p.pages
        else:_,models,pages,_,_=union.scene(p.data,version)
        disabled={tuple(q[:2])for q in p.revisions[variant]}
        for i,(kind,x,y,rows) in enumerate(pages):
            if kind not in (10,14,11):continue
            if not (1370<x<1655 and -228<y<4 or 2175<x<2460 and 780<y<1250):continue
            for j,row in enumerate(rows):
                rid,mat=row[:2].view('<i4')
                if rid<0 or (i,j) in disabled:continue
                o=row[[9,17,13]]
                raised=mat in (0,7) and tuple(o[:2]) in zones
                fence=mat in (20,21,22,7) and np.linalg.norm(o[:2]-(1516.,-112.))<.08
                if not raised and not fence:continue
                v,f=models[rid]
                a=row[6:18].reshape(3,4)[[0,2,1],:3]
                world=v[:,:3]@a.T+o
                d=seek.query(world[:,:2])[0]
                keep=np.ones(len(f),bool)
                if fence:
                    keep=np.min(d[f],axis=1)>4.36
                    # At the end of a piece a face may span the whole
                    # opening. A centroid test also catches those strips.
                    keep&=seek.query(world[f,:2].mean(1))[0]>4.36
                    if keep.all():continue
                else:
                    if world[:,2].max()<7.54 or d.min()>5.1:continue
                    v=v.copy()
                    cap=7.472+.22*smooth((d-3.63)/1.762)
                    drop=np.maximum(0.,world[:,2]-cap)
                    if drop.max()<.002:continue
                    v[:,:3]-=drop[:,None]*np.linalg.inv(a)[:,2]
                p.revisions[variant].append((i,j,rid,mat))
                if keep.any():
                    use,index=np.unique(f[keep].ravel(),return_inverse=True)
                    p.add(v[use],index.reshape(-1,3),mat,row[6:],kind,kind==10,row[3:6],variant)
                p.stats['repaired_kerb_'+version]+=1
        if variant!=1:del models,pages
    # Grade the road to the asphalt at both city boundary seams.
    for x,y in ((2363.,864.),(2304.,1161.)):
        h,coords,u,v=window(Local(p,(x,y,0.),0.),(-18.,18.,-18.,18.))
        d=seek.query(coords)[0]
        weight=(1.-smooth((d-3.9)/3.42))*(1.-smooth((np.hypot(u,v)-3.689)/8.61))
        h+=weight*(7.468-h)

def datum(p,xy,z):
    """Recover the railway overpass and the commercial centre street
    level by vertical projection onto the actual paved triangles. No
    adjustment to collision or to terrain is made by the survey."""
    surfaces=((1528.52,-120.01),(1504.23,-108.97),(1516.,-112.),
              (2338.,910.),(2284.,1089.))
    for kind,cx,cy,rows in p.pages:
        if kind!=10 or not (1380<cx<1650 and -196<cy<5 or 2145<cx<2450 and 793<cy<1250):continue
        for r in rows:
            idx,mat=r[:2].view('<i4')
            if idx<0 or mat!=8:continue
            o=r[[9,17,13]]
            if not any(np.linalg.norm(o[:2]-q)<.081 for q in surfaces):continue
            verts,faces=p.models[idx]
            v=verts[:,:3]@r[6:18].reshape(3,4)[[0,2,1],:3].T+r[[9,17,13]]
            for pt in v[faces]:
                a,b,c=pt
                basis=(pt[1:,:2]-a[:2])
                if abs(np.linalg.det(basis))<.0001:continue
                sel=np.flatnonzero(((xy>=pt[:,:2].min(0))&(xy<=pt[:,:2].max(0))).all(1))
                if not len(sel):continue
                t=(xy[sel]-a[:2])@np.linalg.inv(basis)
                k=(t.min(1)>=-.00001)&(t.sum(1)<=1.00001)
                hi=t[k]@(pt[1:,2]-a[2])+a[2]
                z[sel[k]]=np.maximum(z[sel[k]],hi)


def roadside(p,xy):
    """Locate signs off the driving and passing lanes. Find a real strip of
    verge for each one instead of alternating them between buildings."""
    posts=[]
    dirs=np.gradient(xy,axis=0)
    dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    targets=[
        (291,1,'旧 港    /    南 埠','G2   •   OLD PORT     /     NANBU'),
        (1227,-1,'南浦跨海大桥   ↑','G2   •   SOUTH SOUND'),
        (1834,1,'南岬镇   /   西汀机场','G2   •   SOUTH CAPE     /     WEST AIRPORT'),
        (2451,-1,'南埠学校    /    客运港','G2   •   NANBU     /     FERRY'),
        (3271,1,'西岭    /    桥西','G2   •   XILING     /     QIAOXI'),
        (3833,-1,'榕河    /    西汀机场','G2   •   RONGHE     /     WEST AIRPORT'),
        (4264,1,'西岭    /    西北基地','G2   •   XILING     /     NORTHWEST'),
        (5524,1,'涧口站    /    北湾机场','G2   •   RAILWAY     /     NORTH AIRPORT'),
        (5921,-1,'松原    /    西岭','G2   •   SONGYUAN     /     XILING'),
        (6624,1,'北湾机场    /    北铸','G2   •   NORTH AIRPORT     /     BEIZHU'),
        (7051,-1,'涧口站    /    桥西','G2   •   RAILWAY     /     QIAOXI'),
        (7572,1,'北铸    /    东北客运港','G2   •   BEIZHU     /     FERRY'),
        (8509,1,'明湾    /    南浦跨海大桥','G2   •   MINGWAN     /     SOUTH SOUND'),
        (9643,-1,'北铸市区    /    S1 高速','G2   •   BEIZHU     /     S1')]
    def stake(m,side,extent):
        start=np.searchsorted(d,m)
        candidates=[]
        for i in range(max(32,start-76),min(len(d)-20,start+77),3):
            if sample(p.road,xy[i])<140:continue
            if abs(dirs[i-7]@dirs[i+7])<.983:continue
            q=dirs[i]*side
            across=np.array([-q[1],q[0]])
            pts=xy[i]+np.arange(4.9,12.1,.5)[:,None]*across
            good=(sample(p.road,pts)<41)&(sample(p.clear,pts)==0)&(sample(p.roof,pts)==0)
            good&=(sample(p.roofs,pts)!=1)&(sample(p.cost,pts)>1)&(sample(p.nav,pts)==255)
            j=np.flatnonzero(good)
            if not len(j):continue
            a=pts[j[0]]
            circle=a+np.array([(.0,.0),q,-q,across*extent,-across*extent])
            z=height(p.h,circle)
            if (z[0]<1.3 or np.ptp(z)>.526 or abs(z[0]-height(p.h,[xy[i]])[0])>.52 or
                sample(p.roof,circle).any() or sample(p.clear,circle).any() or (sample(p.road,circle)>116).any()):continue
            if posts and np.linalg.norm(a-posts,axis=1).min()<18.:continue
            candidates.append((abs(m-d[i])+2.*j[0]+5.*np.ptp(z),i,a,z[0],q))
        if not candidates:return
        score,i,a,z,q=min(candidates,key=lambda c:c[0])
        posts.append(a)
        return Local(p,(*a,z),atan2(q[1],q[0])),d[i]
    records=[]
    for m,sgn,name,other in targets:
        res=stake(m,sgn,1.8)
        if not res:continue
        site,along=res
        exitboard(site,name,other)
        records.append((name,along,*site.origin))
        p.stats['G2_boards']+=1
    for k in range(20):
        res=stake(k*500.+27,1 if k%2 else -1,.55)
        if not res:continue
        site,along=res
        g=Mesh()
        box(g,0,CURB,.0,.0,.341,.245,.606,1.243)
        box(g,0,SEAWHITE,.0,.0,.973,.263,.616,.169)
        cap(g,69,WARNING,.0,.0,.131,.254,.623,.112)
        site.put(g,1)
        title='G2   %.1f'%(round(along/100.)/10.)
        named(site.sub(-.088,.0,.704,-pi/2),title,.563,.269,'#163c30',material=68,frame=BRUSH)
        p.stats['G2_markers']+=1
    np.savetxt(p.out.parent/'G2Signs.tsv',np.array(records,dtype=object),fmt='%s',delimiter='\t')
