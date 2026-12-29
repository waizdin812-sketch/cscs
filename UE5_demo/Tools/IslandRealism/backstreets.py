"""Find buildable frontage in existing settlements. Use actual shells, vehicles
and foot traffic. The post office directory includes unbuilt destinations.
Keep all three versions of finished houses clear when extending a street.
"""
import sys,struct
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from region import Local,cv2,sample,height
from landform import distance
from streetscape import mark
import sites

def streets(p):
    sys.path.append(str(Path(__file__).resolve().parent.parent/'IslandBorough'))
    from plots import Blocks
    b=Blocks(p.data/'Lanwan/PoliceRoads.bin')
    rows=(p.data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines()
    base=[(r[0],r[1],*map(float,r[2:]))for r in (line.split('\t')for line in rows[:243])]
    lots=p.rural_plans[1][0]
    plots=base+[('v'+str(i),r[0],*r[5:8])for i,r in enumerate(lots)]
    plots+=[('b'+str(h.door),h.name,*h.p)for h in b.plots]
    plots+=[('site'+str(j),title,*s.origin)for j,(title,s)in enumerate(p.sites)]
    return plots,b

def constraints(p,plots,police):
    # A route may not be flattened under a new plot, even by a surface
    # without blocking collision such as a verge or a pedestrian court.
    forbidden=np.uint8((p.cost!=4)|(p.felling>0)|(p.roof!=0)|(p.clear!=0)|(p.nav!=255))
    approach=np.uint8((p.roof!=0)|(p.clear!=0)|(p.cost==0))
    for family in ('Journeys','Life'):
        raw=(p.data/'Union'/(family+'.bin')).read_bytes()
        at=4 if family=='Journeys'else 0
        count,=struct.unpack_from('<i',raw,at);at+=4
        for j in range(count):
            if family=='Journeys':_,_,n=struct.unpack_from('<3i',raw,at);at+=12;motor=True
            else:n,motor,_,_=struct.unpack_from('<4i',raw,at);at+=16
            pts=np.frombuffer(raw,'<f4',n*3,at).reshape(n,3)[:,:2]*.01+1024;at+=12*n
            cv2.polylines(forbidden,[np.int32(pts)],False,1,5 if motor else 2)
        assert at==len(raw)
    for k,x,y,rows in p.pages:
        if k==10:
            ids,fin=rows.view('<i4')[:,:2].T
            for r,i in zip(rows,ids):
                if i<0:continue
                v=p.models[i][0]
                tr=r[6:18].reshape(3,4)
                xy=v[:,:3]@tr[[0,2],:3].T+tr[[0,2],3]
                if np.ptp(xy,axis=0).max()>160.:continue
                poly=cv2.convexHull(np.int32(xy+1024))
                cv2.fillConvexPoly(forbidden,poly,1)
                # A shallow existing shop ramp still occupies the whole
                # frontage. Pass over road slabs but clear independent
                # stoops, porch rails, ticket booths and the station wall.
                if abs(float(r[13]))>.001 and np.ptp(v[:,1])>.245:
                    cv2.fillConvexPoly(approach,poly,1)
        if k in (0,12,13,16):
            mark(forbidden,rows[:,[9,17]],2)
        if k==5:
            ids,mats=rows[:,:2].view('<i4').T
            for r,i in zip(rows[mats==28],ids[mats==28]):
                if i<0:continue
                v=p.models[i][0]
                pts=v[:,[0,2]]@r[[6,8,14,16]].reshape(2,2).T+r[[9,17]]+1024
                cv2.polylines(forbidden,[np.int32(pts)],False,1,9)
    for j,(slot,v,f) in enumerate(p.legacy):
        if slot==13:continue
        coords=np.int32(v[:,:2]*.01+1024.)
        if len(coords)>0:
            valid=(coords.min(1)>=0)&(coords.max(1)<4096)
            a=coords[valid]
            forbidden[a[:,1],a[:,0]]=1
    for k,lot in enumerate(plots):
        id=lot[0]
        pad=11 if id.isnumeric() else 9 if id.startswith('b')else 6
        if id.startswith('site'):
            j=int(id[4:])
            pad=(202,145,220,89,103,103)[j]if j<6 else 54 if j in (6,12,15,18,24)else 26
        mark(forbidden,[lot[2:4]],pad)
        mark(approach,[lot[2:4]],min(pad,8))
    for mask,(houses,doors) in p.rural_plans.items():
        for row in houses:
            mark(forbidden,[row[5:7]],7)
            mark(approach,[row[5:7]],6)
        mark(forbidden,doors[:,:2],4)
    for place in police.plots:
        mark(forbidden,[place.p[:2]],11)
    # Keep obstructions well away from all existing transit mouths.
    for q in p.destinations:
        if q[3]>=0:mark(forbidden,[q[1:3]],6)
    # Larger projects add a nav mask. Also reserve their solid vertices and
    # elevated bridge landings outside the foundation polygon.
    for (k,x,y,mask),group in p.groups.items():
        if k not in (10,21) or mask:continue
        for item in group:
            row=np.frombuffer(item,'<f4')
            idx=row.view('<i4')[0]
            if idx<0:continue
            blob=p.pool[idx]
            n=struct.unpack_from('<i',blob)[0]
            v=np.frombuffer(blob,'<f4',count=n*11,offset=8).reshape(-1,11)
            tr=row[6:18].reshape(3,4)
            q=v[:,:3]@tr[[0,2],:3].T+tr[[0,2],3]
            cv2.fillConvexPoly(forbidden,cv2.convexHull(np.int32(q+1024)),1)
    forbidden[p.road>51]=1
    return forbidden,cv2.dilate(approach,np.ones((3,3),'u1'))

def options(p,forbidden,approach):
    margin=distance(forbidden)
    cand=[]
    for j,(edge,side,n) in enumerate(sites.margins(p.road)):
        ok=(sample(p.road,edge-2*n)>162)&((np.roll(side,6,0)*np.roll(side,-6,0)).sum(1)>.854)
        for setback in (9.7,13.1,17.8):
            centre=edge+n*setback
            slack=sample(margin,centre)
            ids=np.flatnonzero(ok&(slack>7.56))[::3]
            if not len(ids):continue
            u,v=side[ids],n[ids]
            ring=np.mgrid[-5:6:2,-5:6:2].reshape(2,-1).T
            xy=centre[ids,None]+u[:,None]*ring[:,0:1]+v[:,None]*ring[:,1:2]
            h=height(p.h,xy)
            route=edge[ids,None]+np.linspace(0,setback-3.92,12)[None,:,None]*v[:,None]
            f=height(p.h,route)
            delta=np.ptp(h,axis=1)
            grade=abs(np.diff(f,axis=1)).max(1)*11./(setback-3.92)
            street=sample(p.road,route[:,4:]).max(1)
            openpath=sample(approach,route).max(1)==0
            elevation=np.maximum(f[:,-1]+.147,np.quantile(h,.61,axis=1)+.119)
            valid=(h.min(1)>1.98)&(delta<1.953)&(grade<.211)&openpath&(street<93)
            valid&=(abs(elevation-f[:,0])<.211*(setback-4))&(elevation-f[:,-1]<.832)
            for k in np.flatnonzero(valid):
                i=ids[k]
                cand.append((*centre[i],elevation[k],*u[k],setback,j,i,delta[k],f[k,0],slack[i]))
    return np.array(cand)

def scan(p):
    plots,b=streets(p)
    coords=np.array([r[2:4]for r in plots])
    a=options(p,*constraints(p,plots,b))
    np.savetxt(p.out.parent/'Open.tsv',a,fmt='%.6f',delimiter='\t')
    print('options',len(a))
    tree=cKDTree(coords)
    frontage=cKDTree(a[:,:2])
    near=tree.query(coords,k=2)[0][:,1]
    with (p.out.parent/'Blocks.tsv').open('w')as f:
        for i in np.argsort(-near):
            p0=coords[i];d=frontage.query(p0)[0]
            print(*plots[i],round(near[i],1),round(d,1),*[len(frontage.query_ball_point(p0,r))for r in (32,48,70,100)],sep='\t',file=f)
    return a,plots,near

def choose(a,plots,near):
    """Build short runs along the same kerb, or paired shopfronts facing
    across the road. A cul-de-sac must have a reason to go there."""
    coords=np.array([r[2:4]for r in plots])
    kdt=cKDTree(a[:,:2]);built=cKDTree(coords)
    avoid=built.query(a[:,:2])[0]
    perimeter=a[:,:2]+np.stack([a[:,4],-a[:,3]],axis=1)*a[:,5:6]
    free=(avoid>14.)
    records=[]
    taboo={'149','151','152','177','185','136','134','239','150','178'}
    for step,j in enumerate(np.argsort(-near)):
        tag,title=plots[j][:2]
        if tag in taboo or (tag.startswith('site') and int(tag[4:])<=5):continue
        if near[j]<39.7:break
        dest=coords[j]
        # Stay near a real block. Permit a longer connecting run on the
        # approach to a campus, ferry transfer or outlying clinic.
        radius=min(76.,max(43.,near[j]*.812))
        if tag in ('site6','site15','site18','site12','146','145','181','v235'):radius=102.
        if tag in ('11','12','13','18','v458'):radius=72.
        pool=np.asarray(kdt.query_ball_point(dest,radius),int)
        if not len(pool):continue
        count=4 if near[j]>74 else 3 if near[j]>53 else 2
        if tag in ('23','147','site19','17','180','181','24'):count=5
        chosen=[]
        for i in range(count):
            pool=pool[free[pool]]
            if not len(pool):break
            base=np.linalg.norm(a[pool,:2]-dest,axis=1)
            score=base+.74*a[pool,5]+4.517*a[pool,8]-np.minimum(12.,a[pool,10])*.317
            if i>0:
                gap=np.linalg.norm(a[pool,None,:2]-a[chosen,:2],axis=2).min(1)
                score=score*.194+abs(gap-16.)*.87+(a[pool,6]!=a[chosen[0],6])*5.
                score+=abs(a[pool,5]-a[chosen[0],5])*.724
                score[gap>37.]=np.inf
            else:
                neighbourhood=kdt.query_ball_point(a[pool,:2],27.,return_length=True)
                score-=np.minimum(neighbourhood,20)*.378
            ix=int(score.argmin())
            if not np.isfinite(score[ix]):break
            pick=pool[ix]
            if not i and base[ix]>34.:
                cluster=kdt.query_ball_point(a[pick,:2],34.)
                if not any(free[n] and np.linalg.norm(a[n,:2]-a[pick,:2])>15.4 for n in cluster):break
            chosen.append(pick)
            free[kdt.query_ball_point(a[pick,:2],15.31)]=False
            free[kdt.query_ball_point(perimeter[pick],9.712)]=False
        if len(chosen)<2 and chosen and np.linalg.norm(a[chosen[0],:2]-dest)>34.:continue
        for i,k in enumerate(chosen):
            records.append((tag,i,*a[k]))
    return records

def district(p):
    import infill
    a,plots,near=scan(p)
    rows=choose(a,plots,near)
    print('infill',len(rows),len(set(k[0]for k in rows)))
    assert rows
    with (p.out.parent/'Lanes.tsv').open('w')as f:
        for row in rows:print(*row,sep='\t',file=f)
    infill.develop(p,rows)
