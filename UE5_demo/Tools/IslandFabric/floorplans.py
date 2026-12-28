"""Discover live floor-by-floor placements from structural layers, never from camera locations."""
import numpy as np
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
from mesh import axes,place
from inventory import entries
from math import atan2, pi
import csv
from dataclasses import dataclass

@dataclass
class Floor:
    page:int
    model:int
    pose:np.ndarray
    door:int
    level:int
    w:float
    d:float
    block:str
    programme:str
    def local(self,q):
        t=axes(self.pose)
        return (q-t[:,3])@np.linalg.inv(t[:,:3]).T
    def world(self,q):return place(self.pose,q)
    def in_room(self,q):
        x,y,z=q
        return abs(x)<self.w-.085 and abs(y)<self.d-.085 and -.045<z<3.165
    def affine(self,x,y,yaw=0,flip=1,z=0):
        c,s=np.cos(yaw),np.sin(yaw)
        mat=axes(self.pose)@np.array([[c*flip,-s,0,x],[s*flip,c,0,y],[0,0,1,z],[0,0,0,1]])
        return np.r_[mat[[0,2,1]][:,[0,2,1,3]].ravel(),np.ones(4)].astype('<f4')

def use(door,name,level,block):
    def has(*xs):return any(x in name for x in xs)
    if block=='hall':
        if has('铁路','车站','升降站'):return 'transit'
        if has('阁楼公寓'):return 'high_flat' if level>1 else 'entry'
        if has('商场','商廊','中庭'):return 'retail' if level<3 else 'food'
        return 'studio' if level==1 else 'office'
    if block=='villa':return 'vacant' if has('空置') else 'lodge'
    if block=='civic':
        if has('航站'):return 'departures' if level<3 else 'office'
        if has('浴场'):return 'spa' if level>1 else 'foyer'
        return 'foyer' if level==1 else ('exhibit' if level%2==0 else 'books')
    if block=='nave':return 'cloister' if has('修院','修道','遗址') else 'exhibit'
    if block=='pavilion':
        if has('网吧'):return 'screens'
        if has('咖啡','餐馆'):return 'food'
        if has('仓','工作室'):return 'workshop'
        if has('阅览室'):return 'books'
        return 'lodge'
    if block=='tower':
        if level==1:return 'foyer'
        if has('花园公寓','云上花园','公馆','大酒店'):return 'hotel' if has('酒店') else 'high_flat'
        if has('商城','艺术馆','体育馆'):return 'exhibit' if '艺术' in name else 'food'
        if level==2:return 'studio'
        if level%6==0:return 'conference'
        if level%4==1:return 'lounge'
        return 'office'
    if has('医院','外科','健康','济安路','康宁路','药房','诊所','医务'):return 'clinic' if level==1 or not has('药房') else 'flat'
    if has('警察','派出所','雷达站','安平街','交汇路1号 东楼'):return 'dispatch'
    if has('纪念','展览','会所','博物'):return 'exhibit'
    if has('公寓','公馆','排屋','宿舍','住宅','旧楼','旅馆','望海阁') or level>1 and has('小餐馆','杂货','面包','熟食','理发','书店','工坊','酒馆','钟表','花店','修理','工作室','咖啡','餐厅','超市','便利','铁匠','服装','商行'):
        if level==1:
            if has('公寓','公馆','排屋','旅馆','宿舍','望海阁'):return 'entry'
            if has('旧楼'):return 'store'
        return 'flat'
    if has('书店','图书'):return 'books'
    if has('面包','餐','酒馆','咖啡','熟食','茶室','美食'):return 'food'
    if has('理发'):return 'salon'
    if has('库','货栈','木作','工坊','修','铁匠'):return 'workshop'
    if has('店','杂货','售票','超市','商店','便利','钟表铺'):return 'store'
    if has('剧院'):
        if level==1:return 'store'
        if level in (2,3):return 'exhibit'
        if level==4:return 'food'
        return 'studio'
    return 'studio'

def floors(p):
    # The hinge is 74 cm to one side of the opening, at a measured depth from the centre.
    result=[]
    tower=defaultdict(dict)
    # Bespoke halls span several storeys in one mesh. Use a single structural
    # member per building, with measured support heights and an outward datum.
    halls={3397:3,3409:3,3421:3,3433:3,3450:3,3466:1,3477:1,3492:2,3504:2}
    cottages=(3513,3522,3530,3537,3546)
    pavilions=(3270,3283,3300,3316,3336,3356,3372)
    naves=(3559,3576,3592,3601)
    def special(page,i,r,family,w,d,count):
        # The forest pavilions are authored facing positive Y.
        q=r.copy()
        if family=='pavilion':
            q[[6,8,14,16]]*=-1
            q[13]+=.06
        entry_depth=(14. if w>16.5 else 13.) if family=='civic' else d
        dist,j=p.near.query(place(q,[-.74,-entry_depth,0])[:2])
        if family=='civic' and dist>.08:
            dist,j=min(p.near.query(place(q,[-.74,-depth,0])[:2]) for depth in (13.,14.))
        assert dist<.085,(i,dist,j)
        for h in range(count):
            pose=q.copy()
            pose[13]+=3.8*h
            level=1+round((pose[13]-p.doors[j,2])/3.8)
            assert abs(pose[13]-p.doors[j,2]-3.8*(level-1))<.06
            result.append(Floor(page,i,pose,j+1,level,w,d,family,use(j+1,p.names[j],level,family)))
    for page,slot,k,i,m,r in entries(p.pages):
        if k!=10:continue
        if i in halls:special(page,i,r,'hall',12.,21.,halls[i])
        elif i in pavilions:special(page,i,r,'pavilion',10.,12.,1)
        elif i in cottages:special(page,i,r,'villa',7.,7.,1)
        elif i in naves:special(page,i,r,'nave',11.,18.,1)
        elif 3610<=i<=3999 and m in (18,19):
            v=p.models[i][0][:,[0,2,1]]
            w,d,h=np.ptp(v,axis=0)
            if w>24 and d>19 and h>3.6 and h<3.9:
                special(page,i,r,'civic',float(w/2),float(d/2),1)
        elif i in (2678,2693,2708,3552):
            x,y,z=r[[9,17,13]]
            dist,j=p.near.query(place(r,[-.74,-7,0])[:2])
            assert dist<.08,(i,x,y,dist,j)
            level=1+round((z-p.doors[j,2])/3.8)
            assert 1<=level<100
            result.append(Floor(page,i,r,j+1,level,7.,7.,'core',use(j+1,p.names[j],level,'core')))
        elif m in (18,19) and i<2678:
            v=p.models[i][0][:,[0,2,1]]
            if not len(v):continue
            sz=np.ptp(v,axis=0)
            if min(sz[:2])<13 or sz[2]<2.8 or np.max(abs(v.min(0)[:2]+v.max(0)[:2]))>1.05:continue
            key=tuple(np.round(r[[9,17]],1))
            tier=round(float(r[13]),2)
            if tier not in tower[key]:
                tower[key][tier]=(page,i,r,sz[0]/2,sz[1]/2)
    for key,instances in tower.items():
        datum=instances[min(instances)]
        pos=place(datum[2],[-.74,-datum[4],0])
        dist,j=p.near.query(pos[:2])
        if dist>.65 or j>=24:continue
        for z,(page,i,r,w,d) in sorted(instances.items()):
            level=1+round((z-p.doors[j,2])/3.8)
            if abs(z-p.doors[j,2]-3.8*(level-1))>.07:continue
            result.append(Floor(page,i,r,j+1,level,w,d,'tower',use(j+1,p.names[j],level,'tower')))
    result.sort(key=lambda x:(x.door,x.level))
    assert len(set((f.door,f.level) for f in result))==len(result)
    return result

def contents(p,units):
    # Existing lamps, plants, integral stairs, wall bays and transfer bridges stay on their own pages.
    nav=cKDTree([f.world((0,0,0)) for f in units])
    groups=defaultdict(list)
    for page,slot,k,i,m,r in entries(p.pages):
        if k not in (3,13,16) or not (6575<=i<6630 or k==16 and i>=6910 or k==13 and 1405<=i<=1410):continue
        xy=r[[9,17,13]]
        choices=nav.query_ball_point(xy,34.)
        # A wall-facing table can be closer to the floor above than to the floor centre.
        # Test ownership by a projected rectangle and the vertex's own floor elevation.
        for j in sorted(choices,key=lambda j:abs(units[j].pose[13]-r[13])):
            loc=units[j].local(xy)
            if units[j].in_room(loc):
                if 1405<=i<=1410 and units[j].programme not in ('flat','lodge','vacant'):continue
                groups[j].append((page,slot,i,m,loc))
                break
    return groups

if __name__=='__main__':
    from pathlib import Path
    import sys
    from pack import Pack
    t=Path(sys.argv[2])
    p=Pack(Path(sys.argv[1]),t)
    results=floors(p)
    print('floors',len(results),Counter(f.block for f in results),Counter(f.programme for f in results))
    seen=contents(p,results)
    with (t/'layout_units.tsv').open('w') as fp:
        for j,f in enumerate(results):
            print(f.door,p.names[f.door-1],f.level,f.block,f.programme,f.model,round(f.w,2),round(f.d,2),len(seen[j]),sep='\t',file=fp)
    print('tower',Counter(f.door for f in results if f.block=='tower'))
    print('empty',Counter(f.programme for j,f in enumerate(results) if not seen[j]))
