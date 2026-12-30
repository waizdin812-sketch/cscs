"""Keep scheduled walks on the clear side of the refurbished entrances.

Re-plan only segments which cross a new solid. Original destination keys,
vehicle tours, activity times and binary route order are preserved.
"""
import heapq
import numpy as np
from region import Local,struct,crc,writeint,cv2,pi,height
from mesh import place
SCALE=5
EXTENT=48
MID=SCALE*EXTENT

def solids(p,s):
    def nearby(x,y):
        return (x-s.origin[0])**2+(y-s.origin[1])**2<112.**2
    new=np.zeros((MID*2+1,)*2,'uint8')
    base=new.copy()
    def draw(mask,v,f,row):
        pts=place(row,v[:,[0,2,1]])
        pts[:,2]-=s.origin[2]
        if np.min(pts[:,2])>1.93 or np.max(pts[:,2])<.284:return
        pts[:,:2]=s.local(pts[:,:2])
        tris=pts[f.reshape(-1,3)]
        t=tris[(tris[:,:,2].min(1)<1.93)&(tris[:,:,2].max(1)>.284)]
        for tri in np.rint(MID+t[:,:,:2]*SCALE).astype('i4'):
            cv2.fillConvexPoly(mask,tri,255)
    for (kind,x,y,mask),entries in p.groups.items():
        if kind not in (10,21) or not nearby(x,y) or mask:continue
        for block in entries:
            row=np.frombuffer(block,'<f4')
            idx=row.view('<i4')[0]
            if idx<0 or row[2]<0:continue
            data=p.pool[idx]
            n,k=struct.unpack_from('<ii',data)
            draw(new,np.frombuffer(data,'<f4',count=n*11,offset=8).reshape(-1,11),
                np.frombuffer(data,'<i4',offset=8+n*44),row)
    for kind,x,y,rows in p.pages:
        if kind!=10 or not nearby(x,y):continue
        for row in rows:
            model=int(row[:2].view('<i4')[0])
            if model<0:continue
            draw(base,*p.models[model],row)
    def gap(img):return cv2.distanceTransform(255-img,cv2.DIST_L2,5)/SCALE
    return gap(new),gap(np.maximum(base,new))

def walk(a,b,cost):
    # Pay a premium for reaching a turn less than a metre from a wall.
    h,w=cost.shape
    ax,ay=map(int,a);bx,by=map(int,b)
    moves=[(i,j,np.hypot(i,j)) for i,j in [(1,0),(-1,0),(0,1),(0,-1),(-1,-1),(1,1),(-1,1),(1,-1)]]
    via={(ax,ay):None}
    scores={(ax,ay):0.}
    queue=[(0.,0.,ax,ay)]
    while queue:
        _,g,x,y=heapq.heappop(queue)
        if (x,y)==(bx,by):
            track=[]
            while (x,y)!=(ax,ay):
                track.append((x,y))
                x,y=via[x,y]
            track.append((ax,ay))
            return np.array(track[::-1])
        if scores[x,y]<g:continue
        for dx,dy,metres in moves:
            u=x+dx;v=y+dy
            if not 0<u<w-1 or not 0<v<h-1:continue
            rate=float(cost[v,u])
            if not rate:continue
            goal=g+rate*metres
            if scores.get((u,v),1.e30)<=goal:continue
            scores[u,v]=goal;via[u,v]=x,y
            heapq.heappush(queue,(goal+((u-bx)**2+(v-by)**2)**.5,goal,u,v))
    raise ValueError(('no connection',a,b))

def edit(s,start,blocks,mask):
    raw=s.local(start[:,:2])
    xy=np.rint(raw*SCALE+MID).astype(int)
    inside=(np.abs(raw).max(1)<EXTENT-.6)&(abs(start[:,2]-s.origin[2])<.68)
    x,y=xy.clip(0,MID*2).T
    hit=np.nonzero(inside&(blocks[y,x]<1.09))[0]
    if not len(hit):return
    lo=hit[0];hi=hit[-1]
    for _ in range(12):
        if lo==0 or not inside[lo-1]:break
        lo-=1
        if hit[0]-lo>=4 and mask[y[lo],x[lo]]>=1.5:break
    for _ in range(12):
        if hi+1==len(raw) or not inside[hi+1]:break
        hi+=1
        if hi-hit[-1]>=4 and mask[y[hi],x[hi]]>=1.5:break
    clear=(mask>=.64).astype('uint8')
    clear[[0,-1],:]=0;clear[:,[0,-1]]=0
    _,region,stats,_=cv2.connectedComponentsWithStats(clear,connectivity=8)
    # A clear pixel can be inside an enclosed garden, or the opposite
    # side of a wall. Join on the same public space at both ends.
    left,right=(int(region[y[j],x[j]]) for j in (lo,hi))
    use=left if left and left==right else int(stats[1:,cv2.CC_STAT_AREA].argmax())+1
    def seek(k):
        if mask[y[k],x[k]]>=.79 and region[y[k],x[k]]==use:return xy[k]
        v,u=np.nonzero((mask>1.286)&(region==use))
        select=((u-x[k])**2+(v-y[k])**2).argmin()
        return np.array((u[select],v[select]))
    a=seek(lo);b=seek(hi)
    if left!=right:
        print('walk join',s.origin,lo,hi,xy[lo],a,xy[hi],b)
    cost=1.+3.14*np.maximum(0.,1.951-mask)**2
    old=np.ones(mask.shape,'uint8')
    cv2.polylines(old,[xy[lo:hi+1].astype('i4')],False,0)
    cost+=.021*cv2.distanceTransform(old,cv2.DIST_L2,3)
    cost[mask<.64]=0
    track=walk(a,b,cost)
    if len(track)==1:track=np.vstack([track,track])
    # Smooth stair-step direction changes but never move a point into a wall.
    work=track.astype(float)
    for i in range(8):
        trial=.25*work[2:]+.5*work[1:-1]+.25*work[:-2]
        tx,ty=np.rint(trial).astype(int).T
        safe=mask[ty,tx]>.91
        work[1:-1][safe]=trial[safe]
    k=np.unique(np.r_[np.arange(0,len(work)-1,3),len(work)-1])
    part=(work[k]-MID)/SCALE
    revised=part@s.rot+s.origin[:2]
    coords=np.column_stack((revised,np.full(len(part),s.origin[2]-.059)))
    return lo,hi,coords

def routes(p,check=0):
    source=(p.data/'Union/Life.bin').read_bytes()
    n=struct.unpack_from('<i',source)[0]
    a=4
    paths=[]
    for j in range(n):
        size,motor,u,v=struct.unpack_from('<4i',source,a)
        assert 2<=size<=5000
        pts=np.frombuffer(source,'<f4',size*3,a+16).reshape(-1,3)
        paths.append([size,motor,u,v,pts])
        a+=16+12*size
    assert a==len(source)
    changed=set()
    extra=[]
    bounds={}
    if p.stats.get('fair_cabins'):
        site=p.historic_streets[182].sub(-14.,11.)
        extra.append(('fair',site.origin,site.angle))
        bounds['fair']=(35.8,36.8)
    for label,site,half_size in getattr(p,'walk_districts',()):
        extra.append((label,site.origin,site.angle))
        bounds[label]=half_size
    with (p.out.parent/'detours.tsv').open('w') as out:
        for label,xyz,angle in [('police',(2050,235,8.16),pi/2-.04),
                ('hospital',(1880,551,25.299513),pi/2-.39),
                ('rail',(1919.,272.,4.557686),pi/2-.11),
                ('crescent',(-621.,2638.,8.47),.0),
                ('piazza',(-24.071,46.042,4.86),.13),
                ('belfry',(-220.071,-76.958,9.81),.13),
                *extra,
                ('mall',(2428.,921.,4.2210555),pi/2-.085)]:
            s=Local(p,xyz,angle)
            blocks,mask=solids(p,s)
            count=0
            for j,route in enumerate(paths):
                size,motor,u,v,pts=route
                if motor:continue
                change=edit(s,pts*.01,blocks,mask)
                if change is None:continue
                lo,hi,part=change
                # West of the concourse the walk joins a rising hillside.
                # A flat plaza datum would put the route beneath the slope.
                half=(20.,29.) if label in ('rail','mall') else (41.,42.)
                if label=='crescent':half=(49.,49.)
                if label in bounds:half=bounds[label]
                if label in ('piazza','belfry'):half=(46.9,41.9)
                outside=(abs(s.local(part[:,:2]))>half).any(1)
                part[outside,2]=height(p.h,part[outside,:2])
                revised=np.vstack((pts[:lo],part*100.,pts[hi+1:])).astype('<f4')
                assert 1<len(revised)<=5000 and np.isfinite(revised).all()
                route[0]=len(revised);route[4]=revised
                changed.add(j);count+=1
                print('%s_%d'%(label,j),*np.round(part.ravel(),4),sep='\t',file=out)
            print('footways',label,count)
        if any(label=="meadow" for label,_,_ in extra):
            import meadowwalk
            changed.update(meadowwalk.reroute(paths,out))
    data=writeint(n)+b''.join(writeint(size,motor,u,v)+q.tobytes() for size,motor,u,v,q in paths)
    head=struct.pack('<iIII',16001,check,crc(source),crc(data))
    (p.out/'Footways.rdg').write_bytes(head+data)
    p.stats['new_footways']=len(changed)
    assert 234 in changed
