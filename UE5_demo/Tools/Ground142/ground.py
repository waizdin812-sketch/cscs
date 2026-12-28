"""Terrain controls in island metres and periodic fine-scale surface scans."""
from pathlib import Path
import sys,struct,cv2,numpy as np
from collections import Counter
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from inventory import load
from PIL import Image
cv2.setNumThreads(1)
a,data,art=map(Path,sys.argv[1:])
rng=np.random.default_rng(142834)
h,models,pages=load(data/'Union')
stats=Counter()
for kind,_,_,rows in pages:
    for slot,n in zip(*np.unique(rows.view('<i4')[:,1],return_counts=True)):
        if slot in (7,8,16,27,28) or kind==5:stats[kind,slot]+=n
print('base pages',stats)
def write(key,*channels):
    img=np.stack(channels,-1)
    assert np.isfinite(img).all()
    print(key,img.shape,img.mean((0,1)),img.std((0,1)))
    Image.fromarray(np.uint8(np.clip(img*255,0,255))).save(art/('LW_'+key+'.png'),compress_level=2)
def noise(width,rows,cols):
    return cv2.resize(rng.standard_normal((rows,cols),dtype='f'),(width,width),interpolation=cv2.INTER_CUBIC)
def sat(a):return np.clip(a,0,1)
layers=np.load(a.parent/'0047_规划对照/base/layers.npz')
assert np.max(abs(layers['ue']-h))<.01
road=np.uint8(layers['mask']>100)
roof=np.fromfile(data/'Lanwan/Navigator/Roof.bin','u1').reshape(road.shape)
cost=np.fromfile(data/'Lanwan/Route.bin','u1').reshape(road.shape)
def distance(m):return cv2.distanceTransform(np.uint8(~m.astype(bool)),cv2.DIST_L2,5)
inside=distance(road==0)
outside=distance(road)
building=distance(roof)
large=noise(4096,129,129)
crumb=noise(4096,786,786)
verge=sat(1-outside/3.6+.17*crumb+.2*large)*sat(1.1-inside*.58)
foundation=sat(1-building/2.5)*.74
disturb=np.maximum(verge,foundation)
gy,gx=np.gradient(h,2)
grade=np.hypot(gx,gy)
slope=cv2.resize(grade,(4096,4096))
low=cv2.resize(cv2.GaussianBlur(h,(0,0),3)-h,(4096,4096))
damp=sat(.39+low*.41+.15*large+.089*crumb)*sat(1-slope*2.6)
# Seed the cropped soil underneath and between the raised rows.
plots=np.loadtxt(a/'tiles/crop/fields.tsv',delimiter='\t',skiprows=1,usecols=(1,2))
farm=np.zeros(road.shape,'f')
for x,y in plots.astype(int)+1024:
    cv2.rectangle(farm,(x-7,y-10),(x+7,y+10),1,-1)
farm=cv2.GaussianBlur(farm,(0,0),.76)
write('ReliefMap',disturb,damp,sat(slope*1.65),farm)
# Striated aggregate and loose gravel. R aggregate, G hairline cracks,
# B edge chips and coarse stones, A repair discoloration.
n=2048
y,x=np.mgrid[:n,:n].astype('f')/n
def periodic(s,t=None):
    t=t or s
    return cv2.remap(rng.standard_normal((t,s),dtype='f'),x*s,y*t,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
fine=periodic(n)
granule=periodic(720)
bed=periodic(231)
pits=sat((granule+.38*fine+.48*bed-1.32)*1.8)
lines=np.zeros((n,n),np.uint8)
def fault(p,ang,length,r,branch):
    for j in range(length):
        ang+=rng.normal(0,.29)
        q=p+np.array([np.cos(ang),np.sin(ang)])*rng.uniform(2,10)
        for xx in (-n,0,n):
            for yy in (-n,0,n):
                off=np.array([xx,yy])
                cv2.line(lines,np.int32(p+off),np.int32(q+off),int(rng.uniform(110,250)),r,cv2.LINE_AA)
        if branch and rng.random()<.04:fault(q,ang+rng.choice([-1,1])*.83,rng.integers(9,30),1,False)
        p=q
for j in range(14):fault(rng.uniform(0,n,2),rng.random()*6.28,rng.integers(24,138),rng.integers(1,4).item(),True)
crack=cv2.GaussianBlur(lines,(3,3),.62)/255.
write('Fracture',.51+.093*fine+.109*granule+.06*bed,crack,pits,.52+.128*periodic(7)+.08*periodic(24)+.037*bed)
# Keep positions, triangle orientation, UVs and collision surfaces. Split by
# physical use before material binding. Reuse the old sections for non-ground.
def stream(out,key,v,faces):
    ids,remap=np.unique(faces,return_inverse=True)
    out.write(struct.pack('<iii',key,len(ids),faces.size))
    v[ids].astype('<f4').tofile(out);remap.astype('<i4').tofile(out)
c=Counter()
with (data/'Preview.bin').open('rb') as src,Path('Preview.bin').open('xb') as out:
    while b:=src.read(12):
        m,n,t=struct.unpack('<iii',b)
        v=np.fromfile(src,'<f4',n*11).reshape(n,11)
        f=np.fromfile(src,'<i4',t).reshape(-1,3)
        if m not in (53,54,56) or n<100000:
            out.write(b);v.tofile(out);f.tofile(out);continue
        p=v[f,:3]*.01
        center=p.mean(1)
        height=map_coordinates(h,((center[:,:2][:,::-1]+1024)*.5).T,order=1,mode='nearest')
        size=np.ptp(p,axis=1)
        rgb=v[f[:,0],6:9]
        key=np.full(len(f),m)
        if m==54:
            ds,ix=cKDTree(plots).query(center[:,:2])
            d=abs(center[:,:2]-plots[ix])
            selected=(d[:,0]<7.1)&(d[:,1]<9.6)&(abs(center[:,2]-height)<.72)
            key[selected]=62
            print('field plots',len(np.unique(ix[selected])))
        else:
            flat=(v[f[:,0],5]>.87)&(abs(center[:,2]-height)<3.4)&(size[:,0]*size[:,1]>1.45)
            flat|=(size[:,0]*size[:,1]>1800)&(v[f[:,0],5]>.94)&(m==53)
            key[flat]=60
            key[flat&(rgb.mean(1)<.235)]=61
        for slot in np.unique(key):
            sel=key==slot
            c[int(slot)]+=sel.sum()
            if slot>=60:
                # Orthonormal XY frame for the new world-space paving samples.
                q=v.copy()
                q[:,9:11]=q[:,:2]/100
                stream(out,int(slot),q,f[sel])
            else:stream(out,int(slot),v,f[sel])
print('preview triangles',c)
assert min(c[j] for j in (60,61,62))>0
