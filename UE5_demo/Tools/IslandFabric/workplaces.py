"""Generate a job roster in the identical coordinate frame as the furniture.

An occupied seat has no independent scatter transform. Existing shop, mission
and police roles are not conversion candidates. Old office employees keep their
resident keys, including when the old nearest-door guess crossed a courtyard.
"""
import struct,sys,csv,json
from pathlib import Path
from collections import defaultdict,Counter
from math import atan2,degrees
import numpy as np

jobs=('type','mouse','drawing','receive','listen','discuss','read','break','present','file','copy','review')
def attach(p,f,key,label,pose):
    if not f.office:return
    matrix=pose[:12].reshape(3,4)[[0,2,1]][:,[0,2,1,3]].astype(float)
    for job,priority,anchor,facing in p.room_posts[key]:
        position=matrix[:,:3]@anchor+matrix[:,3]
        direction=matrix[:,:3]@facing
        heading=degrees(atan2(direction[1],direction[0]))
        f.posts.append((label,job,priority,*np.round(position,5),round(heading,3)))

def write(p,units):
    result=[]
    for f in units:
        if not f.office:continue
        from mesh import axes
        result.append(dict(door=f.door,level=int(f.level),building=p.names[f.door-1],
                programme=f.programme,trade=f.trade,shell=f.block,plan=f.walls,
                frame=axes(f.pose).tolist(),w=float(f.w),d=float(f.d),
                posts=f.posts,links=f.links))
    (p.out/'jobs.json').write_text(json.dumps(result,ensure_ascii=False,indent=1,default=float))

def occupants(rows,rooms):
    # Some of the original rooms use the nearest OUTSIDE door. Use the
    # actual occupied point and slab instead. Both ends must be supported.
    best={}
    ids=np.flatnonzero(rooms[:,7]==1)
    a=rooms[ids,:3]/100
    b=rooms[ids,3:6]/100
    for i,f in enumerate(rows):
        mat=np.asarray(f['frame'])
        inv=np.linalg.inv(mat[:,:3])
        begin=(a-mat[:,3])@inv.T
        end=(b-mat[:,3])@inv.T
        scale=np.array([f['w']+.04,f['d']+.04,.33])
        extent=np.maximum(abs(begin),abs(end))/scale
        for n in np.flatnonzero((extent<1).all(axis=1)):
            j=int(ids[n])
            rank=(np.linalg.norm(extent[n]),i)
            if j not in best or rank<best[j]:best[j]=rank
    result=defaultdict(list)
    for j,(_,i) in best.items():result[i].append(j)
    return result

def pick(f,old):
    # Select primary duties before auxiliary places. Alternate occupied seats
    # at a table, keep speakers and listeners together. File, reception and
    # paired drawing work take precedence over a lone spare workbench.
    cap={'foyer':4,'lounge':5,'office':8,'studio':9,'conference':9,'dispatch':3}[f['programme']]
    if f['shell']=='core':cap=min(cap,4)
    if f['shell']=='hall':cap+=1
    desks=[]
    gallery=f['shell']=='hall' and f['level']>1 and f['trade']=='architecture'
    for post in sorted(f['posts'],key=lambda a:a[2]):
        # The material samples in the gallery have a dedicated reviewer.
        samples=gallery and post[1]=='review' and not any(j[1]=='review' for j in desks)
        if post[2]>=3 and not samples and len(desks)>=max(1,len(old)):continue
        if any(np.linalg.norm(np.subtract(post[3:5],other[3:5]))<.728 for other in desks):continue
        desks.append(post)
    return desks[:max(len(old),cap)]

def assign(f,posts,old,rooms):
    if not old or not posts:return {}
    from scipy.optimize import linear_sum_assignment
    pts=np.array([r[3:5] for r in posts])
    mid=(rooms[old,:2]+rooms[old,3:5])*.005
    pairs=linear_sum_assignment(np.linalg.norm(mid[:,None,:]-pts,axis=-1))
    return {int(k):old[j] for j,k in zip(*pairs)}

def staff_group(f,posts):
    """Colour the sight-line graph, starting at the busiest table.

    The order of the jobs list is by duty and can put the next person at
    the far side of the floor. Seat neighbours take precedence over the
    overall number of copies of each resident.
    """
    if not posts:return []
    xy=np.asarray([p[3:5] for p in posts])
    dist=np.linalg.norm(xy[:,None,:]-xy,axis=-1)
    near=(dist<3.51)&(dist>.01)
    choices={}
    cuts={}
    used=Counter()
    while len(choices)<len(posts):
        def need(k):
            neighbours=[choices[j] for j in choices if near[k,j]]
            return len(set(neighbours)),near[k].sum(),-posts[k][2],-k
        k=max((j for j in range(len(posts)) if j not in choices),key=need)
        room,job=posts[k][:2]
        start={'receive':1,'present':0,'drawing':2,'file':1,'discuss':0}.get(job,(k+f['level'])%3)
        def proximity(m,style=None):
            return sum((1/max(.1,dist[k,j])**2) for j in choices if dist[k,j]<6.5 and
                       m==choices[j] and (style is None or style==cuts[j]))
        model=min(range(3),key=lambda m:(proximity(m),used[m],(m-start)%3))
        if room in ('server','engineering','pods','radio','radar'):
            order=(2,1,0)
        elif job in ('receive','present','discuss') or f['trade'] in ('finance','law'):
            order=(0,1,2)
        elif job in ('drawing','file','read','break'):
            order=(2,1,0)
        else:
            order=(1,0,2)
        def cost(style):
            same=sum(1 for j in choices if near[k,j] and cuts[j]==style)
            return proximity(model,style),order.index(style)+same*1.16
        cuts[k]=min(order,key=cost)
        choices[k]=model
        used[model]+=1
    return [(choices[k],cuts[k]) for k in range(len(posts))]

def roster(data,out):
    rows=json.loads((out/'jobs.json').read_text())
    rooms=np.fromfile(data/'Lanwan/Interior.bin','<f4').reshape(-1,8)
    owned=occupants(rows,rooms)
    details=[]
    unfilled=[]
    skipped=[]
    payload=bytearray()
    for i,f in enumerate(rows):
        d,k=f['door'],f['level']
        old=owned[i]
        posts=pick(f,old)
        if not posts:unfilled.append((d,k))
        match=assign(f,posts,old,rooms)
        for j in old:
            if j not in match.values():skipped.append((j,d,k))
        used=Counter()
        team=staff_group(f,posts)
        for slot,(room,job,_,x,y,z,heading) in enumerate(posts):
            j=match.get(slot,-1)
            model,dress=team[slot]
            used[model]+=1
            shift=2 if f['trade'] in ('network','dispatch','shipping') and room in ('server','radio','radar','engineering') and used[model]==1 else 1 if job=='receive' else 0
            # Screen work and meetings have independent offsets. No phase
            # is shared by two occupants in the same group.
            phase=(slot*23+k*7+d*11)%89
            payload.extend(struct.pack('<8i4f',j,d,k,jobs.index(job),model,dress,phase,shift,x*100,y*100,z*100,heading))
            details.append([d,f['building'],k,f['programme'],f['trade'],room,job,j,model,dress,phase,shift,x,y,z,heading])
    with (out/'roster.tsv').open('w',encoding='utf-8-sig') as fp:
        w=csv.writer(fp,delimiter='\t')
        w.writerow(('door','name','level','use','trade','room','job','old_index','model','dress','phase','shift','x','y','z','heading'))
        w.writerows(details)
    packed=struct.pack('<4i',13241,len(rooms),len(details),len(jobs))+payload
    (out/'Office.bin').write_bytes(packed)
    print('staffed buildings',len(set(r[0] for r in details)),'levels',len(rows)-len(unfilled),'of',len(rows),
          'employees',len(details),'retained ids',sum(1 for r in details if r[7]>=0),Counter(r[6] for r in details))
    print('unfilled',unfilled,'unmatched',len(skipped),skipped[:23])
    (out/'attendance.json').write_text(json.dumps(dict(empty=unfilled,retained_patrols=skipped)))

if __name__=='__main__':roster(*map(Path,sys.argv[1:]))
