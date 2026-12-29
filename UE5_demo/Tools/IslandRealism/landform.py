"""Survey-aware regrading, erosional relief, forest edge and verge masks."""
import numpy as np
import cv2
from scipy.ndimage import map_coordinates
from region import sat,smooth,height,sample,HERE

def distance(mask):
    return cv2.distanceTransform(np.uint8(~mask.astype(bool)),cv2.DIST_L2,5)
def shrink(a):
    return cv2.resize(a,(2049,2049),interpolation=cv2.INTER_AREA)
def slope(h):
    return np.hypot(*np.gradient(h,2))

def terrain(plan):
    rng=np.random.default_rng(70169)
    def field(n):
        return cv2.resize(rng.standard_normal((n,n),dtype='f'),(2049,2049),interpolation=cv2.INTER_CUBIC)
    h=plan.h
    grade=slope(h)
    road=plan.road>47
    # Protect flats under all collision-bearing lots, the tram alignment and
    # portals as well as both sides of the coast road. Blend over several cells.
    keep=(plan.roof>0)|(plan.felling>0)|road|(plan.cost==1)|(plan.cost==3)
    rim=shrink(distance(keep))
    free=smooth((rim-3.)/10.)*smooth((h-1.5)/3.6)
    ridge=smooth((grade-.135)/.71)
    edge=smooth((grade-.027)/.23)
    low=cv2.GaussianBlur(h,(0,0),2.4)-h
    # Micro-catchments, gullies and exposed spurs in the old straight ramps.
    shelf=field(316)*.38+field(717)*.24+field(1447)*.104
    folds=(np.abs(field(142))-.71)*1.18+field(86)*.62
    ridged=folds+.57*shelf-sat(low*.46)*.71
    bump=free*(shelf*.072+edge*shelf*.21+ridge*ridged)
    # Keep the crest of the drivable strip intact, wear a shallow gutter
    # into the unbuilt shoulder. Avoid lowering authored footings.
    shoulder=shrink(distance(road))
    away=shrink(distance((plan.roof>0)|(plan.felling>0)))
    ditch=np.exp(-((shoulder-2.75)/1.07)**2)*smooth((away-3.)/3.)*smooth((h-1.6)/2.)
    bump-=ditch*(.067+.015*field(426))*(1.-ridge)*smooth((shoulder-1.)/1.3)
    # Avoid unintended changes in passability on navigable grades.
    easy=(shrink(np.uint8(plan.cost==4)*255)>100)&(grade<.5)
    bump[easy]=np.clip(bump[easy],-.13,.13)
    h+=np.round(bump*100.)*.01
    plan.stats['ridged_samples']=int((abs(bump)>.17).sum())
    plan.stats['gutter_samples']=int((ditch>.4).sum())

def terrace(site,x0,x1,y0,y1,fade=5.,drop=.11):
    """Fit a flat bench below the finished pavement and join to the slope.
    The exact building datum and grade are shared by collision and rendering."""
    center=site.origin[:2]
    ext=int(max(map(abs,(x0,x1,y0,y1)))+fade)+6
    a,b=np.int32((center+1024)*.5)
    r=ext//2+2
    win=np.s_[max(b-r,0):b+r,max(a-r,0):a+r]
    # Only sample the vertices touched by this individual building.
    yy,xx=np.mgrid[win[0].start:min(2049,win[0].stop),win[1].start:min(2049,win[1].stop)]
    xy=np.stack((2*xx-1024,2*yy-1024),axis=2)
    u,v=np.moveaxis(site.local(xy),-1,0)
    dist=np.hypot(np.maximum(0,np.maximum(x0-u,u-x1)),np.maximum(0,np.maximum(y0-v,v-y1)))
    scene=site.scene
    h=scene.h[win]
    k=1.-smooth((dist-1.85)/fade)
    outside=(sample(scene.road,xy)>65)|(sample(scene.roof,xy)>0)
    k[(dist>1.6)&outside]=0
    new=site.origin[2]-drop
    h+=k*(new-h)
    return h.min(),h.max()

def scatter(plan):
    # Biome is sampled only near the moving player. The upper nibble
    # selects an assemblage, lower bits control mean cluster coverage.
    rng=np.random.default_rng(18123)
    side=4096
    def grow(a):return cv2.resize(a,(side,side),interpolation=cv2.INTER_LINEAR)
    def field(n):return grow(rng.standard_normal((n,n),dtype='f'))
    h=grow(plan.h)
    grade=grow(slope(plan.h))
    cover=np.zeros((2048,2048),'f')
    for kind,x,y,rows in plan.pages:
        if kind!=4:continue
        trees=rows[np.isin(rows.view('<i4')[:,0],[-1,-2,-4])]
        ix,iy=np.int32((trees[:,[9,17]]+1024)*.5).clip(0,2047).T
        np.add.at(cover,(iy,ix),1)
    cover=grow(cv2.GaussianBlur(cover,(0,0),1.37))*10.
    humus=.54+.18*field(231)+.13*field(682)+.089*field(1532)
    thick=np.uint8(np.clip(humus*15,1,15))
    biome=plan.biome
    grass=(h>1.)&(grade<.67)
    forest=(cover>.34)&grass
    dry=(grade>.35)|(humus<.35)
    biome[grass]=16+thick[grass]
    biome[forest]=32+thick[forest]
    biome[dry&grass]=48+thick[dry&grass]
    coast=(h>.7)&(h<2.6)
    biome[coast]=64+thick[coast]//2
    rock=(grade>=.67)&(h>1.9)
    biome[rock]=80+thick[rock]
    verge=distance(plan.road>49)
    gravel=(verge<2.24)&(verge>0)&(h>1.6)&(grade<.71)
    biome[gravel]=96+thick[gravel]
    # No growth in a navigation lane, under foundations or on town squares.
    keep=(plan.roof>0)|(plan.clear>0)|(plan.felling>0)|(plan.road>=46)|(plan.cost==1)|(plan.cost==3)
    # Rasterize real walkable panels. One metre of clearance is enough to
    # prevent blades poking through sloped stairs and low garden walls.
    solid=np.zeros_like(plan.biome)
    for k,x,y,rows in plan.pages:
        if k!=10:continue
        ids,fin=rows.view('<i4')[:,:2].T
        for r,idx in zip(rows,ids):
            if idx<0:continue
            v=plan.models[idx][0]
            if len(v)<3:continue
            z0=r[13];ground=height(plan.h,np.array([[r[9],r[17]]]))[0]
            if z0>ground+15:continue
            mat=r[6:18].reshape(3,4)
            corners=(v[:,:3]@mat[[0,2],:3].T+mat[[0,2],3])
            if np.ptp(corners,axis=0).max()>170:continue
            hull=cv2.convexHull(np.int32(corners+1024))
            cv2.fillConvexPoly(solid,hull,1)
    made=cv2.dilate(solid,np.ones((3,3),'u1')).astype(bool)
    keep|=made
    biome[keep]=0
    # A house plot has a cropped lawn, the shoulder has loose aggregate,
    # and the carriageway has only a few chips and no blades. District
    # building aprons and translated streets are independent of the road UV.
    garden=distance(solid)<9.
    lawn=garden&grass&~made&(plan.clear==0)&(plan.roof==0)&(plan.road<30)&(plan.cost==4)&(verge>=2.5)
    biome[lawn]=128+thick[lawn]
    grit=(plan.road>132)&(plan.roof==0)&~made&(plan.clear==0)&(grade<.22)&(h>1.86)
    biome[grit]=112+thick[grit]
    plan.stats['garden_cells']=int(lawn.sum())
    plan.stats['grit_cells']=int(grit.sum())
    # Existing agency buildings and retaining walls have separate batches.
    # Clear the actual triangles of the walkways, including divided paths.
    for j,(slot,v,f) in enumerate(plan.legacy):
        if slot not in (0,7,8,28,54,60,61,62):continue
        if j in plan.removals:
            rem=np.unpackbits(np.frombuffer(plan.removals[j],'u1'),bitorder='little')[:len(f)]
            f=f[rem==0]
        a=v[f,:3]*.01
        if not len(a):continue
        sides=np.ptp(a,axis=1)
        ok=(sides[:,0]>.11)&(sides[:,1]>.11)&(sides[:,0]<144)&(sides[:,1]<144)
        for tri in np.int32(a[ok,:,:2]+1024.):cv2.fillConvexPoly(biome,tri,0)
    outskirts(plan,biome,grade,verge,humus,cover)
    plan.stats['biome_cells']=int(np.count_nonzero(biome))
    plan.stats['woodland_cells']=int(np.count_nonzero((biome>>4)==2))

def outskirts(plan,biome,grade,verge,humus,cover):
    """Outcrops follow contours. In woods, put shrubs and young broadleaf
    trees near the edges of existing stands. Keep the drivable survey clear.
    """
    rng=np.random.default_rng(441913)
    zone=biome>>4
    allowed=(zone>0)&(zone<6)
    space=distance(~allowed)
    mask=(space>2.2)&(verge>2.9)&(zone!=4)
    moist=mask&(grade<.52)&(humus>.34)
    def locations(test,interval):
        # Stratified samples, not a regular one-tree-per-cell grid.
        n=(4096//interval)
        y,x=np.mgrid[:n,:n]*interval
        x+=rng.integers(0,interval,size=x.shape)
        y+=rng.integers(0,interval,size=y.shape)
        ok=test[y,x]
        xy=np.column_stack([x[ok],y[ok]])-1024.+rng.random((int(ok.sum()),2))
        return xy,height(plan.h,xy)
    from bluffs import outcrops,woodland_edge
    outcrops(plan,mask,space,grade,locations,rng)
    woodland_edge(plan,biome,space,grade,verge,cover,humus,locations,rng)
    xy,z=locations(moist,14)
    for (x,y),h in zip(xy,z):
        j,i=int(y+1024),int(x+1024)
        close=cover[j,i]>.18
        chance=rng.random()
        if chance<(.22 if close else .112) and space[j,i]>5.8 and verge[j,i]>7:
            d=rng.uniform(3.82,8.06)
            plan.instance(int(rng.integers(10,13)),(x,y,h-.235),rng.uniform(0,6.283),d,11)
            plan.stats['saplings']+=1
        if chance<.64 or close:
            d=rng.uniform(.41,1.27)
            plan.instance(int(rng.choice([16,2,3,16,4])),(x,y,h-.062),rng.uniform(0,6.283),d,1)
            plan.stats['thickets']+=1
