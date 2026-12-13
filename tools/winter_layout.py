"""Generate road alignments and village sites from the imported height field."""
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator, CubicSpline
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
import json
v=np.fromfile('/tmp/terrain.bin','f').reshape(-1,3)
x,i=np.unique(v[:,0],return_inverse=True)
z,j=np.unique(v[:,2],return_inverse=True)
h=np.zeros((len(x),len(z)))
h[i,j]=v[:,1]
ground=RegularGridInterpolator((x,z),h)
roads=[]
def road(points,fly=0):
    p=np.array(points)
    distance=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    t=np.linspace(0,distance[-1],int(distance[-1]/5)+1)
    path=CubicSpline(distance,p)(t)
    normal=np.gradient(path,axis=0)[:,::-1]*[1,-1]
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    terrain=ground(path)
    y=np.maximum(terrain,2.1)+.11
    if fly:
        y=np.maximum(y,fly*np.clip(np.minimum(t,t[-1]-t)/95,0,1)+2.2)
    if len(p)>2:
        y=np.maximum(y,ground(path+normal*4)+.09)
        y=np.maximum(y,ground(path-normal*4)+.09)
    for a in (y,y[::-1]):
        for k in range(1,len(a)):a[k]=max(a[k],a[k-1]-1.3)
    y=np.maximum(y,gaussian_filter1d(y,1.7))
    roads.append([int(fly),np.c_[path[:,0],y,path[:,1],terrain].round(3).tolist()])
for z0 in [-500,-430,-320,-210,-108,112,212,324,435,505]:
    road([(-327,z0),(128,z0)])
for x0 in [-310,-220,-152,78,125]:
    road([(x0,-516),(x0,516)])
for z0 in [-204,-115,138,210]:
    road([(-510,z0),(-307,z0)])
for x0 in [-480,-395]:road([(x0,-220),(x0,222)])
road([(-505,-156),(-353,-156),(-252,-156),(-110,-156),(82,-156),(275,-156)],14)
road([(-485,163),(-247,163),(-104,163),(86,163),(325,163)],20)
road([(28,-512),(28,-240),(30,-120),(60,0),(30,120),(28,240),(28,512)],8)
for z0,level in [(-156,16.2),(163,22.2)]:
    for sign in [-1,1]:
        road([(-226,z0),(-171,z0),(-121,z0+sign*18),(-70,z0+sign*39),(28,z0+sign*58),(122,z0+sign*58)],level-2.2)
for sign in [-1,1]:
    road([(-305,sign*214),(-396,sign*242),(-507,sign*297),(-497,sign*331),(-395,sign*315),(-363,sign*357),(-465,sign*391),(-507,sign*429),(-421,sign*458),(-333,sign*495),(-250,sign*505)])
    road([(106,sign*209),(225,sign*215),(324,sign*261),(410,sign*288),(503,sign*305),(507,sign*353),(403,sign*338),(316,sign*365),(329,sign*406),(450,sign*413),(507,sign*457),(448,sign*495),(325,sign*497),(115,sign*505)])
road([(110,-102),(235,-90),(334,-42),(411,-78),(498,-113),(514,-78),(421,-29),(386,23),(461,9),(513,42),(432,86),(325,115),(123,112)])
road([(176,-471),(198,-285),(206,-150),(208,0),(206,142),(221,275),(143,474)],10)
road([(-151,374),(-76,374),(54,374),(200,374),(301,374)],26)
road([(-152,-374),(-85,-374),(79,-374),(210,-374),(307,-374)],36)
# S-bends with level slip-road junctions. Pin both ends to the sampled road deck.
for idx in [21,22,23,33,34,35]:
    fly,rows=roads[idx]
    a=np.array(rows)
    u=np.linspace(0,1,len(a))
    axis=2 if idx in [21,22,34,35] else 0
    a[:,axis]+=np.sin(u*6*np.pi)*np.sin(u*np.pi)*(10 if axis==2 else 6)
    a[:,3]=ground(a[:,[0,2]])
    a[:,1]=np.maximum(a[:,1],a[:,3]+.12)
    roads[idx][1]=a.round(3).tolist()
for idx in [21,22,23,33,34,35]:
    a=np.array(roads[idx][1])
    for n,k in enumerate(range(25,len(a)-20,32)):
        start=a[k,[0,2]]
        t=a[k+1,[0,2]]-start
        t/=np.linalg.norm(t)
        side=t[::-1]*[1,-1]*(-1 if n%2 else 1)
        length=max(80,a[k,1]*4.8)
        candidates=[]
        for sign,forward in [(1,1),(-1,1),(1,-1),(-1,-1)]:
            tangent=t*forward
            end=start+tangent*length*.65+side*sign*length*.73
            if max(abs(end))>550 or ground([end])[0]<1.8:continue
            road([start,start+tangent*length*.29+side*sign*7,start+tangent*length*.55+side*sign*length*.35,end])
            ramp=np.array(roads[-1][1])
            u=np.linspace(0,1,len(ramp))
            ramp[:,1]=np.maximum(ramp[:,1],a[k,1]+(ramp[-1,1]-a[k,1])*u)
            ramp[0,1]=a[k,1]
            if max(abs(np.diff(ramp[:,1])))>1.55:
                roads.pop()
                continue
            roads.pop()
            if ramp[-1,1]-ramp[-1,3]>.52 or ramp[-1,1]>=ramp[0,1]-2:continue
            cost=0
            for j,(elevated,other) in enumerate(roads):
                if j==idx: continue
                other=np.array(other)
                offsets=ramp[3:,None,:]-other[None,:,:]
                crossing=np.hypot(offsets[:,:,0],offsets[:,:,2])<9
                gap=np.abs(offsets[:,:,1])
                cost+=np.sum(crossing & (gap>.35) & (gap<4.5))
            if np.any((np.abs(ramp[:,0])<68)&(np.abs(ramp[:,2])<80)):cost+=200
            candidates.append((cost,ramp))
        if candidates:
            selected=min(candidates,key=lambda pair:pair[0])[1]
            roads.append([1,selected.round(3).tolist()])
from scipy.spatial import cKDTree
tree=cKDTree(np.concatenate([np.array(r[1])[:,[0,2]] for r in roads]))
plots=[]
rng=np.random.default_rng(111)
for x0 in range(-498,501,42):
    for z0 in range(-485,501,42):
        if abs(x0)<75 and abs(z0)<85:continue
        d=tree.query([x0,z0])[0]
        if (d<16 or d>105) and (x0,z0) not in [(174,-23),(174,19),(174,61)]:continue
        samples=ground([[x0+a,z0+b] for a in [-9,0,9] for b in [-9,0,9]])
        if min(samples)<.7 or np.ptp(samples)>1.2:continue
        y=max(samples)+.09
        kind=int(rng.choice([0,1,2,3],p=[.39,.36,.21,.04]))
        kind={(174,-23):4,(174,19):5,(174,61):6}.get((x0,z0),kind)
        plots.append([x0,round(y,3),z0,kind])
# Campus blocks and infill beside residential streets.
for x0 in [149,174,233,257,-278,-251,-190,104]:
    for z0 in range(-65,90,28):
        if x0==174 or tree.query([x0,z0])[0]<15:continue
        if any(abs(x0-x)<23 and abs(z0-z)<24 for x,y,z,k in plots):continue
        samples=ground([[x0+a,z0+b] for a in [-9,0,9] for b in [-9,0,9]])
        if min(samples)<.7 or np.ptp(samples)>1.25:continue
        plots.append([x0,round(max(samples)+.09,3),z0,int(rng.choice([0,1,2]))])
print('buildings',len(plots),'roads',len(roads),'km',sum(len(r[1]) for r in roads)*.005)
Path('assets/maps/winter/layout.json').write_text(json.dumps(dict(roads=roads,plots=plots),separators=(',',':')))
