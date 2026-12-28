"""Unique shore survey, breaking the regular spacing of the 0048 day beds."""
import sys,struct,json,math
from pathlib import Path
import numpy as np,cv2
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
cv2.setNumThreads(1)
a,source,out=map(Path,sys.argv[1:])
rng=np.random.default_rng(67242)
coast=json.loads((a/'shore/coast.json').read_text())
yaw=math.radians(coast['yaw'])
def rot(t):return np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]).T
# Local rows are mapped to world X,Y. Each parasol, open and closed
# canvas, frame and both loungers use the same rigid transformation.
centers=[]
for i in range(18):
    u=-61+i%9*14.6+math.sin(i*6.13)*2
    d=17+(i//9)*13+2.3*math.cos(i*2.6)
    if u>40 and d>23:continue
    centers.append(coast['origin']+np.array([u,d])@rot(-yaw))
centers=np.array(centers)
assert len(centers)==17
tree=cKDTree(centers)
drift=np.array([[.5,-.65],[-3.9,-4.6],[4.3,2.4],[-2.1,-2.9],[4.2,-4.4],[-3.3,3.9],[.7,-2.6],[-5.1,4.7],[1.4,-1.8],
                [3.4,4.3],[-2.6,-2.3],[3.3,-5.2],[-2.1,4.4],[3.6,2.4],[-1.7,-4.3],[4.1,-2.5],[-2.5,2.2]])
delta=np.radians([-17,32,-24,7,41,-15,20,-29,6,26,-6,-32,9,-39,24,-11,36])
target=centers+drift
sep=cKDTree(np.vstack([target,coast['cart'][:2]])).query(target,2)[0][:,1]
print('closest clusters',sep.min())
assert sep.min()>4.6
def move(xy):
    dist,i=tree.query(xy)
    assert dist.max()<2.6,dist.max()
    return target[i]+np.einsum('ni,nij->nj',xy-centers[i],rot(-delta[i])),i
blocks=[]
with source.open('rb') as f:
    while b:=f.read(12):
        tag,n,k=struct.unpack('<iii',b)
        v=np.fromfile(f,'<f4',11*n).reshape(n,11)
        faces=np.fromfile(f,'<i4',k).reshape(-1,3)
        blocks.append((tag,v,faces))
        if tag==58:sand=v
z=sand[:,2].reshape(328,136).astype(float)/100
def sample(p):
    return map_coordinates(z,[(p[:,1]-916)*2,(p[:,0]-2566)*2],order=1,mode='nearest')
def grid(p):
    return np.column_stack([np.round((p[:,0]-2566)*40),np.round((p[:,1]-916)*40)]).astype(int)
# Anchor each group at the midpoint of its two loungers. Blend the sand
# into a level seat around their feet rather than lifting a corner.
floor=sample(target)
ground=sample(centers)
dz=floor-ground
print('elevation changes',dz)
assert np.min(floor)>3.35
xy=sand[:,:2]/100
dist,idx=cKDTree(target).query(xy)
x,y=xy.T
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def grain(h,w):
    return cv2.resize(rng.normal(size=(h,w)).astype('f'),(136,328),interpolation=cv2.INTER_CUBIC).ravel()
avoid=1-ease((dist-1.85)/1.9)
swell=np.maximum(0,.085+.095*grain(27,14)+.045*grain(69,24)+.019*grain(148,56))
mask=ease((x-2579)/6)*ease((2612+.076*(y-998)-x)/6)*ease((74-abs(y-998))/5)
for t in (948,992,1038):mask*=ease((abs(y-t)-1.9)/2)
mask*=ease((np.hypot(x-coast['cart'][0],y-coast['cart'][1])-2.9)/2)
level=z.ravel()*(1-avoid)+floor[idx]*avoid
level+=mask*(swell-.027)*(1-avoid)
sand[:,2]=level*100
gy,gx=np.gradient(level.reshape(z.shape),.5)
normal=np.stack([-gx.ravel(),-gy.ravel(),np.ones(len(x))],axis=1)
sand[:,3:6]=normal/np.linalg.norm(normal,axis=1,keepdims=True)
sand[:,9:]=(xy-[2566,916])/[68,164]
sand[:,6:9]=(.95-.18*avoid)[:,None]*[1,.97,.91]
for tag,v,f in blocks:
    if tag//100 in (1,2,3):
        p,i=move(v[:,:2].astype(float)/100)
        v[:,:2]=p*100
        v[:,2]+=100*dz[i]
        v[:,3:5]=np.einsum('ni,nij->nj',v[:,3:5],rot(-delta[i]))
        assert (np.ptp(i[f],1)==0).all()
        if tag%100==54:
            # Strip oak from canvas. Return the group to its original
            # material and use its own fabric UV below.
            v[:,9:]*=1.8
with (out/'Preview.bin').open('xb') as fp:
    for tag,v,f in blocks:
        if tag//100 in (1,2,3) and tag%100==54:tag=tag//100*100+59
        assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
        fp.write(struct.pack('<3i',tag,len(v),f.size))
        v.tofile(fp);f.tofile(fp)
lines=(a/'tiles/Beds48.inl').read_text().splitlines()
for j in range(1,22):
    q=np.fromstring(lines[j].strip('{},'),sep=',')
    p,i=move(q[None,:2]/100)
    q[:2]=p[0]*100
    q[2]+=100*dz[i[0]]
    q[3]+=np.degrees(delta[i[0]])
    lines[j]='{'+','.join('%.6f'%a for a in q)+'},'
(out/'Beds48.inl').write_text('\n'.join(lines)+'\n')
np.save(out/'clusters.npy',target)
