"""Make lossless UE import maps from local CC0 Poly Haven 2k JPG sets.
Usage: python bake.py path/to/src RidgeData Art/Surfaces
The source directories contain diff, nor (OpenGL), rough, ao and disp JPGs.
The engine only needs the cooked packages. No downloads at runtime.
"""
from pathlib import Path
import sys,json
import cv2
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import union

SCANS=dict(Granite='rock_face_03',Rubber='asphalt_02',Patch='road_damaged_2',Chip='rocky_trail',
           Wheat='farm_furrows',Bed='farm_soil',Gravel='gravelly_sand',Moss='leafy_grass',Steppe='withered_grass',
           Silt='brown_mud_leaves_01',Needles='forest_leaves_02',Shore='coast_sand_01',Grit='rocks_ground_05',
           Stone='rough_concrete',Cast='dirty_concrete',Lime='concrete_wall_003',Mortar='preconcrete_wall_001',
           Rough='white_plaster_rough_02',Rose='red_plaster_weathered',Red='red_bricks_02',Wash='brick_wall_02',
           Lath='weathered_planks',Beams='weathered_plank_siding',Pine='wood_floor_worn',Ash='oak_veneer_01',
           Deck='old_wood_floor',Slate='roof_tiles_14',Clay='clay_roof_tiles_02',Iron='rusty_metal_02',
           Tin='corrugated_iron',Terrazzo='terrazzo_tiles',Porcelain='square_tiles',Quarry='dirty_tiles',
           Pavement='concrete_pavers_02',Cobble='cobblestone_floor_08',Plaza='large_grey_tiles',Limewash='painted_plaster_wall')
cv2.setNumThreads(1)
rng=np.random.default_rng(17632)
def sat(a):return np.clip(a,0,1)
def save(path,data):
    assert np.isfinite(data).all()
    Image.fromarray(np.uint8(sat(data)*255+.5)).save(path,compress_level=2)
def read(path,size,mode):
    x=Image.open(path).convert(mode)
    if x.size!=(size,size):x=x.resize((size,size),Image.Resampling.LANCZOS)
    return np.array(x)
def prepare(key):
    d=src/SCANS[key]
    n=2048 if key in ('Granite','Rubber','Grit','Lime','Red','Cast','Rough','Shore','Moss','Slate','Pavement','Plaza','Silt','Lath','Cobble','Chip') else 1024
    c=read(d/'diff.jpg',n,'RGB')
    normal=read(d/'nor.jpg',1024,'RGB')
    normal[:,:,1]=255-normal[:,:,1]
    def channel(tag,default):
        p=d/(tag+'.jpg')
        return read(p,1024,'L') if p.exists() else np.full((1024,1024),default,'u1')
    masks=np.dstack((channel('rough',180),channel('ao',255),channel('disp',128)))
    for tag,data in (('C',c),('N',normal),('M',masks)):
        Image.fromarray(data).save(out/('T_'+key+'_'+tag+'.png'),compress_level=2)
    avg=np.power(c[::4,::4].astype('f')/255,2.2).mean((0,1))
    return key,dict(asset=d.name,license='CC0',url='https://polyhaven.com/a/'+d.name,mean=avg.tolist(),size=n)

def faults(n):
    # A crack loses width and continuity away from the break. Copy segments
    # across the tile boundary *before* filtering the shoulders and crevices.
    canvas=np.zeros((n,n),'u1')
    def fissure(p,angle,length,rad,depth):
        drift=angle
        for j in range(length):
            angle=.77*angle+.23*drift+rng.normal(0,.37)
            q=p+rng.uniform(3,14)*np.array([np.cos(angle),np.sin(angle)])
            width=max(1,round(rad*(1-j/length)**.45*rng.uniform(.7,1.3)))
            offset=np.floor(p/n)*n
            for i in (-n,0,n):
                for k in (-n,0,n):
                    a=np.int32(p-offset+(i,k))
                    if min(a)<-24 or max(a)>n+24:continue
                    cv2.line(canvas,a,np.int32(q-offset+(i,k)),int(rng.uniform(165,255)),width,cv2.LINE_AA)
            if depth and rng.random()<.057:fissure(q,angle+rng.choice([-1,1])*rng.uniform(.5,1.4),int(rng.integers(8,46)),rad*.62,depth-1)
            p=q
    for _ in range(21):fissure(rng.uniform(0,n,2),rng.uniform(0,6.28),int(rng.integers(42,161)),rng.uniform(1.3,5.5),2)
    return canvas.astype('f')/255

def wear(n=2048):
    y,x=np.indices((n,n),dtype='f')/n
    def periodic(w,h=None):
        h=h or w
        return cv2.remap(rng.standard_normal((h,w),dtype='f'),x*w,y*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def blur(im,s):
        pad=int(4*s)+2
        return cv2.GaussianBlur(np.pad(im,pad,mode='wrap'),(0,0),s)[pad:-pad,pad:-pad]
    grit=periodic(n)
    patch=sum(.58**i*periodic(6*2**i) for i in range(9))
    chips=periodic(360)+.64*periodic(141)+.48*grit
    rain=sum(.63**i*periodic(44*2**i,4*2**i) for i in range(6))
    stains=.48+.16*patch+.066*periodic(164)+.027*grit
    scuffs=sat(.5+.148*rain+.07*patch+.045*chips)
    grain=sat(.5+.154*chips+.06*grit)
    save(out/'T_Weather_M.png',np.dstack((stains,scuffs,grain)))
    cut=faults(n)
    fringe=blur(cut,5)
    pit=sat((chips+1.54*fringe+patch*.41-2.18)*1.5)
    joint=blur(cut,.68)
    erosion=sat(blur(cut,2.1)*.76+fringe*.75+pit*.38+.45*joint)
    save(out/'T_Fracture_M.png',np.dstack((joint,erosion,pit)))
    h=-.72*joint-.42*erosion-.31*pit+.06*grain
    grad=lambda i:np.roll(h,-1,i)-np.roll(h,1,i)
    normal=np.dstack((-grad(1),-grad(0),np.ones_like(h)))
    save(out/'T_Fracture_N.png',.5+.5*normal/np.linalg.norm(normal,axis=2,keepdims=True))

def geography(data):
    # Signed terrain height with centimetre-scale precision, shelf grime and
    # tree-floor distribution. No use of repeated local UVs at page joins.
    h,m,p,doors,b=union.scene(data)
    assert h.min()>-40 and h.max()<216
    u=sat((h+40)/256)
    # UE texture streaming with 2048 texels across the world. Store height
    # separately to avoid sampling a block-compressed material colour as height.
    hf=(u[1:,1:]+u[1:,:-1]+u[:-1,1:]+u[:-1,:-1])*.25
    Image.fromarray(np.uint16(hf*65535+.5)).save(out/'T_Height_H.png')
    trees=np.zeros((2048,2048),'f')
    for k,x,y,rows in p:
        if k!=4:continue
        a=rows[np.isin(rows.view('<i4')[:,0],[-1,-2,-4])]
        ix,iy=np.floor((a[:,[9,17]]+1024)*.5).astype(int).clip(0,2047).T
        np.add.at(trees,(iy,ix),1)
    shadow=sat(cv2.GaussianBlur(trees,(0,0),1.5)*8.4)
    damp=cv2.GaussianBlur(h,(0,0),3.)-h
    ridge=cv2.resize(damp,(2048,2048))
    def field(n):
        return cv2.resize(rng.standard_normal((n,n),dtype='f'),(2048,2048),interpolation=cv2.INTER_CUBIC)
    cover=.48+.15*field(61)+.12*field(170)+.071*field(421)+.038*field(1246)
    save(out/'T_Woodland_M.png',np.dstack([shadow,cover,.48+ridge*.34+.16*field(245)]))
    print('Terrain',h.min(),h.max(),'Woodland',shadow.mean(),flush=True)

if __name__=='__main__':
    src,data,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(6) as pool:meta=dict(pool.map(prepare,SCANS))
    (out/'surfaces.json').write_text(json.dumps(meta,indent=2))
    print('PBR',len(meta),flush=True)
    wear()
    geography(data)
