"""Footprints of fitted joinery, building fabric, counted desks and public paths.
For rebuilding the original centre only. No geometry is exported from this pass.
"""
from survey_rooms import *
from atlas import DATA
from clearances import owner_records, FloorGrid
from organisations import catalogue,occupier
from inventory import entries

def records(p,units,version):
    r=unpack(p.data/version/'Fabric.rdg')
    ver,n,m,added,changed,cull,bins=r.ints(7)
    assert n==len(p.models) and m==len(p.pages)
    p.models=list(p.models)
    p.models.extend(r.model() for _ in range(added))
    p.changed={};p.extents={}
    for i in range(changed):
        key,new,sz,t=r.ints(4)
        p.changed[key]=new
        p.models[key]=p.models[new]
    omit={(i,j) for i,j,k in (r.ints(3) for _ in range(cull))}
    art=[r.page() for _ in range(bins)]
    if ver==8132:
        n,models,art=classic(p)
        p.models.extend(models)
    nearby=owner_records(p,units,omit)
    centre=np.array([f.world((0,0,0)) for f in units])
    indices=np.array([k for k,f in enumerate(units) if f.block=='core'])
    tree=cKDTree(centre[indices])
    for page,slot,k,i,m,row in entries(p.pages):
        if k not in (3,10,11,13,16) or (page,slot) in omit:continue
        xyz=row[[9,17,13]]
        for j in indices[tree.query_ball_point(xyz,12.2)]:
            f=units[j]
            if abs(xyz[2]-f.pose[13])>4.:continue
            a=f.local(xyz)
            if np.max(np.abs(a[:2]))<=8.1:nearby[j].append((k,i,row))
    return nearby,assign(units,art),n if ver==8132 else 0

def classic(p):
    r=Reader((p.data/'Citizens/ClassicFurniture.bin').read_bytes())
    tag,add,bins,_=r.ints(4)
    assert tag==13809
    return len(p.models),[r.model() for _ in range(add)],[r.page() for _ in range(bins)]

def reserve_life(p,version):
    reserved=defaultdict(list)
    def keep(door,points):
        v=np.array(points,dtype='f').reshape(-1,3)*.01
        if len(v) and np.isfinite(v).all():reserved[door].append(v)
    if version=='Union':
        rows=read_desks(p.data)
        for line in rows:keep(int(line[1]),line.view('<f4')[8:11])
        r=unpack(p.data/'Union/Services.rdg')
        tag,count,*_=r.ints(8)
        if tag>=13253:r.ints(r.ints(1)[0])
        for i in range(count):
            door,bay,n=r.ints(3)
            assert 0<=n<4000,(i,n,tag)
            keep(door,r.array(1,4)[0,:3])
            if tag>=13254:r.ints(4)
            keep(door,r.array(n,3))
    else:
        r=Reader((p.data/'Citizens/ClassicWork.bin').read_bytes())
        tag,count,crc=r.ints(3)
        assert tag==13819
        for j in range(count):
            door,level,role=r.ints(3)
            keep(door,r.array(1,7)[0,3:6])
        r=Reader((p.data/'Citizens/ClassicPassages.bin').read_bytes())
        tag,count,*_=r.ints(5)
        assert tag==13826
        for j in range(count):
            door,use,station=r.ints(3)
            keep(door,r.array(1,3))
            n=r.ints(1)[0]
            assert 0<=n<4000,(j,n)
            keep(door,r.array(n,3))
    path='ClassicShops.bin' if version=='Classic' else 'CustomerSpots.bin'
    r=Reader((p.data/'Citizens'/path).read_bytes())
    tag,count=r.ints(2)
    for _ in range(count):
        door,_=r.ints(2)
        stops=r.array(1,13)[0]
        for k in (0,3,7):keep(door,stops[k:k+3])
    r.done()
    beds='ClassicBeds.bin' if version=='Classic' else 'RestSites.bin'
    r=Reader((p.data/'Citizens'/beds).read_bytes())
    tag,count=r.ints(2)
    assert tag in (13803,13812)
    for j in range(count):
        door,flat,style,mirror,n=r.ints(5)
        assert 2<=n<=6,n
        r.array(1,2 if tag==13812 else 1)
        keep(door,r.array(1+n,3))
    print('protected station paths',sum(map(len,reserved.values())))
    return reserved

def local_poly(f,matrix,v):
    return f.local(v[:,[0,2,1]]@matrix[:,:3].T+matrix[:,3])

def audit(p,units,j,records,art,bias,services,doorname):
    f=units[j]
    g=FloorGrid(p,f,records)
    mask=np.zeros_like(g.busy)
    mask[g.busy==1]=1
    mask[g.slab==0]=2
    anchors={}
    for page,index,k,row,offset in art:
        key=int(row.view('<i4')[0])
        v,t=p.models[key+bias]
        mat=axes(row)
        pts=local_poly(f,mat,v)
        if len(pts)==0 or pts[:,2].max()<.059 or pts[:,2].min()>2.6:continue
        xy=np.rint(pts[:,:2]/g.cell+g.origin).astype('i4')
        # Preserve clearance for both the solid body and protruding fittings.
        if k==18:
            anchor=tuple(np.round(offset[:2],3))
            anchors.setdefault(anchor,[]).append(key)
        footprint=np.zeros_like(mask)
        # Core homes are furnished in *one* multi-room mesh. Treating
        # its convex hull as a single cupboard seals all of the rooms.
        if f.block=='core' or np.ptp(xy,axis=0).max()>54:
            z=pts[t,2]
            ok=(z.min(axis=1)<2.6)&(z.max(axis=1)>.059)
            for tri in xy[t[ok]]:cv2.fillConvexPoly(footprint,tri,1)
            footprint=cv2.morphologyEx(footprint,cv2.MORPH_CLOSE,np.ones((3,3),'u1'))
        else:
            cv2.fillConvexPoly(footprint,cv2.convexHull(xy),1)
        mask[(footprint>0)&(mask==0)]=3 if k==18 else 4
    reserve=np.zeros_like(mask)
    for route in services:
        a=f.local(route)
        xy=np.rint(a[:,:2]/g.cell+g.origin).astype('i4')
        ok=(abs(a[:,2])<1.74)&(abs(a[:,0])<f.w+3.)&(abs(a[:,1])<f.d+3.)
        for k in np.flatnonzero(ok):
            cv2.circle(reserve,xy[k],9,1,-1)
            if k and ok[k-1]:cv2.line(reserve,xy[k-1],xy[k],1,17)
    # The central stair and lifts are the essential lobby access, also
    # used by older saves whose landing recorded only the door and level.
    def box(x,y,w,d):
        a,b,c,z=g.rect(x,y,w,d)
        reserve[b:z,a:c]=1
    box(0,0,1.14,f.d)
    if f.block in ('tower','hall','civic'):
        box(0.,.82,2.74,4.66)
        box(0.,-3.92,f.w,.82)
        box(0.,4.73,f.w,.68)
    elif f.block=='core':
        box(0.,.84,1.96,4.84)
        box(0.,-4.31,f.w,.76)
    for axis,side in f.links:
        if axis=='side':box(f.w*side*.5,0,f.w*.5,1.65)
        else:box(0.,f.d*side*.5,1.66,f.d*.5)
    mask[(mask==0)&(reserve>0)]=5
    return mask,np.array(list(anchors),'f').reshape(-1,2)

def extract(cache,out):
    cache.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    p=Pack(DATA,out)
    units=floors(p)
    catalogue(p,units)
    top=Counter(f.door for f in units)
    base=p.models
    for version in ('Union','Classic'):
        p.models=base
        services=reserve_life(p,version)
        nearby,art,bias=records(p,units,version)
        print(version,'eligible',len(units),len(nearby))
        floors_ok=Counter()
        arrays={}
        with (out/(version+'.tsv')).open('w',encoding='utf8',newline='\n') as table:
            for j,f in enumerate(units):
                k=f'{f.door}_{f.level}'
                title=p.names[f.door-1]
                slab,points=audit(p,units,j,nearby[j],art[j],bias,services[f.door],title)
                clear=int((slab==0).sum())
                if clear>0:floors_ok[f.block]+=1
                arrays['m'+k]=slab
                arrays['a'+k]=points
                arrays['p'+k]=f.pose
                print(k,title,f.block,f.programme,f.trade or '-',occupier(f,top[f.door]) or '-',
                      len(points),round(clear*.08**2,2),round((slab!=2).sum()*.08**2,2),sep='\t',file=table)
                if j%200==199:print(version,j,floors_ok)
        print('rooms with free space',floors_ok)
        np.savez_compressed(cache/(version+'.npz'),**arrays)
if __name__=='__main__':extract(*map(Path,sys.argv[1:]))
