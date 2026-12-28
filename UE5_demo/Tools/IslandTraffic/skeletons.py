"""Road centre lines, junctions and arcs in the traversable part of the carriageway."""
import math
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from roadway import field,unit,perp,read

def medial(mask):
    """Two-pass Zhang-Suen thinning. Preserve the graph at corners and T junctions."""
    lut=np.zeros((2,256),bool)
    for n in range(256):
        p=[bool(n&(1<<k)) for k in range(8)]
        if not 2<=sum(p)<=6:continue
        if sum(int(b and not a) for a,b in zip(p,p[1:]+p[:1]))!=1:continue
        north,east,south,west=p[::2]
        lut[0,n]=not ((north and east and south) or (east and south and west))
        lut[1,n]=not ((north and east and west) or (north and south and west))
    grid=mask.astype('u1')
    grid[[0,-1],:]=0
    grid[:,[0,-1]]=0
    x=np.flatnonzero(grid)
    d=grid.shape[1]
    offsets=(-d,1-d,1,1+d,d,d-1,-1,-1-d)
    flat=grid.ravel()
    while True:
        count=len(x)
        for phase in (0,1):
            token=sum(flat[x+k]<<j for j,k in enumerate(offsets))
            erase=lut[phase,token]
            flat[x[erase]]=0
            x=x[~erase]
        if count==len(x):break
    return grid

def lane_clearance(road):
    """Keep the centre line on top of a raised deck, between its kerbs.

    The base mask includes the old pavement below a ramp and at the foot
    of the dyke. Thinning their union can put a junction outside the deck,
    then the grade filter correctly rejects the drop to the lower road.
    Separate the two surfaces only for routing. Preserve usable tie-ins.
    """
    protected=np.zeros(len(road.bays)+1,bool)
    offset=1
    for work in road.works:
        s=work.rows[:,-1]
        count=len(s)-1
        if work.family in ('old','ramp','causeway','retained'):
            station=(s[:-1]+s[1:])*.5
            active=np.ones(count,bool)
            if work.family!='old':active&=station>5.
            if work.family in ('causeway','retained'):active&=station<s[-1]-5.
            if work.family=='causeway':
                # The precinct road joins the low western approach.
                active&=work.rows[:-1,0]>877.
            protected[offset:offset+count]=active
        offset+=count
    deck=protected[road.profile].astype('u1')
    margin=cv2.dilate(deck,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    free=road.open & road.tarmac & ((margin==0)|(road.profile>0))
    return cv2.distanceTransform(free.astype('u1'),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)

def neighbours(image,bare,heights):
    y,x=np.nonzero(image)
    index=np.full(image.shape,-1,'i4')
    index[y,x]=np.arange(len(x))
    a0,b0=[],[]
    for dx,dy in ((1,0),(0,1),(1,1),(1,-1)):
        hit=index[y+dy,x+dx]
        ok=hit>=0
        # No one-pixel right triangle where a bend meets a straight.
        if dx*dy:ok&=(image[y,x+dx]+image[y+dy,x]==0)
        step=math.hypot(dx,dy)
        ok&=abs(heights[y,x]-heights[y+dy,x+dx])<.33*step
        if dx*dy:ok&=(bare[y,x+dx]|bare[y+dy,x])
        a0.append(np.flatnonzero(ok));b0.append(hit[ok])
    a,b=map(np.concatenate,(a0,b0))
    return x,y,a,b

class CentreLines:
    def __init__(self,road):
        self.road=road
        space=lane_clearance(road)
        bare=road.open&road.tarmac
        # A pixel is one metre. Retain at least one car width at narrow spots.
        shape=medial((space>1.82)&bare)
        for run in range(2):
            x,y,a,b=neighbours(shape,bare,road.z)
            pts=np.column_stack([x,y])-1023.5
            w=np.linalg.norm(pts[b]-pts[a],axis=1)
            width=np.minimum(space[y[a],x[a]],space[y[b],x[b]])
            grade=abs(road.z[y[b],x[b]]-road.z[y[a],x[a]])/w
            # Prefer adequate-width through roads, particularly on slopes.
            cost=w*(1.+.85*np.clip((3.78-width)/2.47,0.,1.)+1.34*grade)
            # Prefer the surveyed clear deck over any strip of the former
            # track still exposed beyond its shoulder.
            cost*=np.where(road.extra[y[a],x[a]],.835,1.)
            net=csr_matrix((cost,(a,b)),shape=(len(pts),len(pts)))
            net=net+net.T
            nc,id=connected_components(net,directed=False)
            counts=np.bincount(id)
            if not run:
                keep=counts[id]>=42
                shape[y[~keep],x[~keep]]=0
        self.net=net
        self.group=id;self.count=counts
        self.size=net.shape[0]
        self.xy=pts;self.tree=cKDTree(pts)
        self.cut=space[y,x]
        self.alt=road.z[y,x]
        self.degrees=np.diff(net.indptr)
        self.joints=cKDTree(pts[self.degrees>2])
        print('road graph',len(pts),'nodes',len(a),'links',nc,'components',sorted(counts)[-10:],flush=True)
        print('clear half widths',np.round(np.percentile(self.cut-.5,[0,10,25,50,75,90,100]),2))
    def path(self,prev,target):
        seq=[target]
        while prev[target]>=0:
            target=prev[target]
            seq.append(target)
        return np.array(seq[::-1])
    def cost(self,src):
        return dijkstra(self.net,indices=src,return_predecessors=True)
    def stretch(self,i,steps):
        # Both sides of a prospective forecourt must be clear, straight and
        # continuous. No bays over a junction throat or at an abutment.
        def advance(j):
            last=i
            out=[j]
            for k in range(steps-1):
                if self.degrees[j]!=2:return None
                a,b=self.net.indices[self.net.indptr[j]:self.net.indptr[j+1]]
                prev=last
                last=j
                j=a if b==prev else b
                out.append(j)
            return out
        if self.degrees[i]!=2:return
        lower,higher=map(advance,self.net.indices[self.net.indptr[i]:self.net.indptr[i+1]])
        if lower is None or higher is None:return
        strip=np.array(lower[::-1]+[i]+higher)
        path=self.xy[strip]
        tangent=unit(path[-1]-path[0])
        deviations=(path-path[steps])@perp(tangent)
        if np.ptp(deviations)>1.58:return
        if np.ptp(self.cut[strip[2:-2]])>1.91:return
        if np.max(abs(np.diff(self.alt[strip])))>.139:return
        return tangent,strip
