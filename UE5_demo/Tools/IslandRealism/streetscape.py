"""Derive street lighting and verge planting from the served road network.

A distance field gives the near curb and the direction perpendicular to it.
Keep every older lantern and respect building doors, tree trunks, frequent
pedestrian paths, divided road decks and the islands' undeveloped coast.
"""
from math import atan2,pi
from functools import lru_cache
import cv2
import numpy as np
from scipy.spatial import cKDTree
from citywork import *
from landform import distance,slope
from region import Local,height,sample

def mark(array,xy,r=0):
    if not len(xy):return
    pts=np.int32(np.floor(np.asarray(xy)+1024)).clip(0,4095)
    if r==0:
        array[pts[:,1],pts[:,0]]=1
    else:
        for q in pts:cv2.circle(array,q,r,1,-1)

def roadsides(p):
    lampmask=np.zeros_like(p.cost)
    avoid=np.zeros_like(lampmask)
    tree=np.zeros_like(lampmask)
    building=np.zeros_like(lampmask)
    for k,x,y,rows in p.pages:
        ids,fin=rows[:,:2].view('<i4').T
        if k==4:
            mark(tree,rows[np.isin(ids,[-1,-2,-4])][:,[9,17]])
        if k in (1,13):
            mark(lampmask,rows[((fin==12)&(ids==2758))][:,[9,17]])
        if k==12:
            mark(avoid,rows[:1,[9,17]],3)
        if k!=10:continue
        # Reserve building aprons and fitted structures. Broad horizontal
        # panels are checked by the road masks, they have no vertical post.
        for r,idx in zip(rows,ids):
            if idx<0:continue
            v=p.models[idx][0]
            if len(v)<3 or np.ptp(v[:,1])<.53:continue
            tr=r[6:18].reshape(3,4)
            xy=v[:,:3]@tr[[0,2],:3].T+tr[[0,2],3]
            if np.ptp(xy,axis=0).max()>145:continue
            cv2.fillConvexPoly(building,cv2.convexHull(np.int32(xy+1024)),1)
    for key,entries in p.groups.items():
        if key[0]not in (1,11,14,10,21):continue
        for item in entries:
            row=np.frombuffer(item,'<f4')
            id,slot=row.view('<i4')[:2]
            if slot==66:mark(lampmask,[row[[9,17]]])
            if key[0]==21:mark(avoid,[row[[9,17]]],6)
    # Some harbours and large district buildings predate streamed pages.
    for j,(slot,v,f) in enumerate(p.legacy):
        if slot%100==12:mark(lampmask,v[:,:2]*.01)
    mark(avoid,p.doors[:,:2],4)
    for xy in (p.data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines():
        q=list(map(float,xy.split('\t')[2:4]))
        mark(avoid,[q],3)
    # Aerial signals are sparse on open roads. Favor frontage over vacant
    # farmland, and keep unlit wilderness and trailheads genuinely dark.
    lane=p.road>73
    nearest=distance(lane)
    relief=cv2.resize(slope(p.h),(4096,4096),interpolation=cv2.INTER_LINEAR)
    shoulder=(nearest>=1.37)&(nearest<=2.76)&(p.road<29)&(relief<.188)
    shoulder&=(p.cost==4)&(p.clear==0)&(p.roof==0)&(avoid==0)
    shoulder&=(distance(tree)>2.75)&(distance(lampmask)>16.4)
    dist=distance(building)
    shoulder&=(dist>2.32)&(dist<79.)
    inside=distance(~lane)
    softer=cv2.GaussianBlur(nearest-inside,(0,0),2.375)
    dy,dx=np.gradient(softer)
    shoulder&=(np.hypot(dx,dy)>.64)
    y,x=np.nonzero(shoulder)
    u,v=x-1023.5,y-1023.5
    distance_to=dist[y,x]
    # A long bracket over the street points toward, never away from, traffic.
    alpha=np.arctan2(-dx[y,x],dy[y,x])
    width=inside[(y-5.*np.cos(alpha)).round().astype(int).clip(0,4095),
                 (x+5.*np.sin(alpha)).round().astype(int).clip(0,4095)]
    coords=np.column_stack([u,v])
    alt=height(p.h,coords)
    rng=np.random.default_rng(982751)
    weight=rng.random(len(x))+.39*abs(nearest[y,x]-1.916)+.22*(width<1.8)+.018*distance_to
    grid=cKDTree(coords)
    allowed=(alt>2.1)&(width>.68)
    keep=[]
    for j in np.argsort(weight):
        if not allowed[j]:continue
        spacing=24.7 if distance_to[j]<23. else 33.9 if distance_to[j]<49. else 46.
        allowed[grid.query_ball_point(coords[j],spacing)]=False
        keep.append(j)
    print('verge lights',len(keep),'candidates',len(x))
    return [(float(u[j]),float(v[j]),float(alt[j]),float(alpha[j]),int(width[j]>1.835),float(distance_to[j]))for j in keep]

@lru_cache(maxsize=None)
def assembly(style,side):
    g,b=Mesh(),Mesh()
    h=(5.584,7.114,4.671,6.218)[style]
    c=(IRON,BRUSH,BOTTLE,INDIGO)[style]
    tube(g,68,c,(0,0,-.227),(0,0,h-.152),.097,7,.048)
    tube(g,68,STONE,(0,0,-.343),(0,0,.161),.224,7,.193)
    tube(g,68,c,(0,0,.098),(0,0,.812),.157,7,.125)
    for z in (.184,.79,h-.735):
        tube(b,68,BRUSH,(0,0,z),(0,0,z+.067),.174 if z<1 else .084,7)
    for a in (-1,1):
        box(b,69,ALLOY,a*.137,0,.413,.036,.125,.313)
        for j in (-1,1):box(b,68,IRON,a*.154,0,.423+j*.112,.024,.019,.017)
    if style==2:
        tube(g,68,c,(0,0,h-.252),(0,0,h-.109),.195,7,.225)
        tube(g,66,(.93,.773,.463),(0,0,h-.109),(0,0,h+.325),.184,7,.254)
        tube(g,68,c,(0,0,h+.325),(0,0,h+.592),.382,7,.059)
        for j in range(6):
            x=.199*cos(j*pi/3);y=.199*sin(j*pi/3)
            tube(b,68,c,(x,y,h-.11),(x*1.28,y*1.28,h+.344),.014,5)
    else:
        reach=(1.817,2.212,0.,2.091)[style]
        for sign,d,level in [(-1,reach,h)]+([(1,.946,h-1.977)]if side else []):
            tube(g,68,c,(0,0,level-.421),(0,sign*d*.38,level-.045),.066,6)
            tube(g,68,c,(0,sign*d*.373,level-.045),(0,sign*d,level+.028),.056,6,.039)
            tube(b,68,c,(0,.0,level-.764),(0,sign*d*.61,level-.016),.029,5)
            box(g,68,c,0.,sign*d,level,.356,.792,.142)
            box(g,66,LAMP,0.,sign*d,level-.081,.292,.596,.056)
            for j in range(6):box(b,68,BRUSH,0.,sign*d+.053*j-.19,level+.081,.294,.021,.042)
    return g,b

def lights(p):
    stock=roadsides(p)
    file=p.out.parent/'LampPosts.tsv'
    with file.open('w')as f:
        for x,y,z,angle,broad,near in stock:
            district=int((x+1024)//187+(y+1024)//213)
            style=(1 if district%3 else 3)if broad else (0 if district%2 else 2)
            double=near<16. and broad
            g,b=assembly(style,double)
            lamp=Local(p,(x,y,z+.035),angle)
            lamp.put(g,1,False)
            lamp.put(b,3,False)
            print(x,y,z,angle,style,int(double),near,sep='\t',file=f)
    p.stats['verge_lights']=len(stock)
