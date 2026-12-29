"""Graded land and engineered approaches to the island's transport sites.

Terrain vertices at two-metre intervals feed the very same height delta used
by the live landscape. In particular, a high airport datum must blend into its
shoreline instead of exposing a vertical platform all the way to sea level.
"""
from interchange import *
from region import smooth,sat
from math import ceil

def window(s,bounds,extra=0):
    a,b,c,d=bounds
    corners=np.array([s.xy(x,y)for x in (a,b)for y in (c,d)])
    l,t=np.int32(np.floor((corners.min(0)+1024-extra)*.5)).clip(0,2048)
    r,f=np.int32(np.ceil((corners.max(0)+1024+extra)*.5)).clip(0,2048)
    iy,ix=np.mgrid[t:f+1,l:r+1]
    world=np.stack((ix*2-1024,iy*2-1024),-1)
    u,v=np.moveaxis(s.local(world),-1,0)
    return s.scene.h[t:f+1,l:r+1],world,u,v

def pad(u,v,x0,x1,y0,y1,r=0.):
    # Signed distance, rounded corners on the outer embankment.
    a=np.maximum(x0-u,u-x1)+r
    b=np.maximum(y0-v,v-y1)+r
    return np.hypot(np.maximum(a,0.),np.maximum(b,0.))+np.minimum(np.maximum(a,b),0.)-r

def coast_noise(shape,seed,spans=(101.,39.,14.,5.)):
    """Non-periodic relief in metres. Larger tongues carry smaller spurs."""
    rng=np.random.default_rng(seed)
    w,h=shape[1],shape[0]
    def band(size):
        src=rng.standard_normal((max(3,ceil(h*2./size)),max(3,ceil(w*2./size))),dtype='f')
        return cv2.resize(src,(w,h),interpolation=cv2.INTER_CUBIC)
    a,b,c,d=map(band,spans)
    return np.tanh(.81*a+.53*b+.32*c+.105*d),.39*b+.24*c+.087*d

def grade(p,j):
    """Bench at the original entrance datum. Preserve the adjacent alleys,
    existing road embankments and the mouth of both ferry slips."""
    title,s=p.sites[j]
    _,_,z=s.origin
    if j==2:
        bounds=(-710,710,-151,285)
        boxes=[(-196,193,-131,194,48),(-693,693,178,275,21),
               (-243,229,86,222,35),(-146,119,-144,-53,22)]
        feather=79.
    elif j==3:
        bounds=(-137,104,-114,124)
        boxes=[(-107,81,-91,93,28),(21,81,-76,109,18),(-138,-65,-86,37,29)]
        feather=33.
    elif j in (4,5):
        bounds=(-176,180,-21,118)
        boxes=[(-149,146,-13,77,19),(-163,-42,15,74,13),(62,163,10,81,18)]
        feather=31.
    else:
        assert j==0
        bounds=(-275,258,-161,199)
        boxes=[(-237,228,-148,187,21),(-255,-125,-109,162,32),(165,242,-84,108,28)]
        feather=51.
    h,world,u,v=window(s,bounds,feather*1.93)
    dist=np.minimum.reduce([pad(u,v,*row)for row in boxes])
    spur,wave=coast_noise(u.shape,161601+j)
    slack=smooth((dist-1.6)/(feather*.3))
    # Preserve every pad. Spread the skirt out into asymmetric points and
    # pockets, then return to soundings before reaching the survey edge.
    spread=feather*(1.09+slack*spur*.52)
    if j==2:spread*=1.-.27*smooth((v-271.)/36.)
    if j==0:spread*=1.-.39*smooth((v-178.)/35.)
    amplitude=1.-smooth((dist-2.35)/spread)
    h0=z-.085+.015*np.sin(v*.167+u*.094)+.021*np.cos(v*.29-u*.138)
    h0+=slack*(wave*1.39+.113*np.sin(.86*u+v*.354))
    if j==2:
        # The old survey ends a low standard gauge line at the eastern
        # toe of the airport. Form a cutting for its terminal sidings.
        cut=1.-smooth((pad(u,v,162.,195.,-166.,-71.,7.)-1.1)/19.)
        h0+=cut*(p.sites[3][1].origin[2]-.955-h0)
    if j==3:
        # Track bed runs under the platform edge and the arrival canopy.
        slope=1.-smooth((abs(u-60.)-5.)/4.9)
        h0+=slope*(z-.955-h0)
    if j in (4,5):
        # Retain deep water at the actual boarding faces, keep the ticket
        # halls and the merchant row on uninterrupted earth up to shore.
        amplitude*=smooth((v+20.2)/6.9)
        amplitude=np.maximum(amplitude,smooth((v+20.)/4.)*
            (1.-smooth((v-71.)/17.))*(1.-smooth((np.abs(u)-103.)/9.)))
        landward=1.-smooth((pad(u,v,-145.,147.,48.,86. if j==4 else 87.,18.)-1.)/(21.+spur*9.))
        amplitude=np.maximum(amplitude,landward*smooth((z+.17-h)/.81))
    protect=(sample(p.road,world)>51)|(sample(p.roof,world)>0)
    if j in (4,5,3):amplitude*=1.-smooth(cv2.GaussianBlur(protect.astype('f'),(0,0),1.27)*1.99)
    amplitude[protect]=0.
    p.stats['shore.'+title]=int((amplitude>.5).sum())
    h+=amplitude*(h0-h)
    return s

def embankment(s,name,path,halfwidth,joining):
    """Lay the access street on a descending ridge of native ground.
    The road spline is fixed first, so a shoulder can never bury the deck
    or introduce a step onto the established island road. No water cells
    are marked walkable by this function.
    """
    from scipy.spatial import cKDTree
    length={'airport_bridge':67.,'rail_bridge':31.,'base_road':57.,
            'fastlink':42.,'packetrd':39.}[name]
    p=s.scene
    local=s.local(path[:,:2])
    bounds=tuple(float(a) for v in local.T for a in (v.min(),v.max()))
    h,xy,_,_=window(s,bounds,2.34*length+halfwidth)
    tree=cKDTree(path[:,:2])
    _,k=tree.query(xy)
    # Project to both adjoining spans. Closest-vertex sampling creates
    # transverse ribs along rising streets when the landscape is visible.
    k=np.stack([np.maximum(k-1,0),np.minimum(k,len(path)-2)],axis=-1)
    a=path[k];b=path[k+1];d=b-a
    t=sat(np.sum((xy[:,:,None,:]-a[:,:,:,:2])*d[:,:,:,:2],axis=-1)/np.sum(d[:,:,:,:2]**2,axis=-1))
    pnt=a+d*t[:,:,:,None]
    gaps=np.linalg.norm(xy[:,:,None,:]-pnt[:,:,:,:2],axis=-1)
    dist=np.min(gaps,axis=2)
    z=np.where(gaps[:,:,0]<gaps[:,:,1],pnt[:,:,0,2],pnt[:,:,1,2])
    spur,relief=coast_noise(h.shape,161731+len(path),(88.,33.,14.,5.))
    loc=dist-halfwidth-1.67
    fringe=smooth(loc/8.61)
    coast=(length*(1.17+.63*spur)+5.13)
    # Fold onto an existing mudflat at high tide. Vary bluff width along
    # the jutting ridge and flatten the last few metres into gravel bars.
    blend=1.-smooth((loc-4.7-2.41*spur)/coast)
    target=z-.277+fringe*(relief*.89-.071*loc)
    base=np.minimum(h,-.8)
    surface=base+blend*(target-base)
    if joining:
        run=np.linalg.norm(xy-path[-1,:2],axis=2)
        surface=h+(surface-h)*smooth((run-4.25)/9.72)
    protect=(sample(p.road,xy)>50)|(sample(p.roof,xy)>0)
    surface[protect]=h[protect]
    # Do not raise any other adjacent finished road or train bed.
    keep=(sample(p.clear,xy)!=0)&(h>.64)&(dist>halfwidth+2.2)
    surface[keep]=h[keep]
    p.stats['landward_road_samples']+=int(np.count_nonzero((h<.42)&(surface>.42)))
    np.maximum(h,surface,out=h)

def air(p):return grade(p,2)
def railhead(p):return grade(p,3)
def fort(p):return grade(p,0)
def quays(p):return [grade(p,j)for j in (4,5)]

