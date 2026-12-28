"""Audit floor organisation by active use, door position and access at human scale."""
import csv,json,ast,sys
from collections import Counter,defaultdict
from pathlib import Path
from math import atan2

def rows(path):return csv.DictReader(path.open(encoding='utf-8-sig'),delimiter='\t')
def audit(layer,out):
    jobs=json.loads((layer/'jobs.json').read_text())
    rooms={(int(r['door']),int(r['level'])):r for r in rows(layer/'rooms.tsv')}
    people=defaultdict(list)
    for r in rows(layer/'roster.tsv'):
        people[int(r['door']),int(r['level'])].append(r)
    service=Counter()
    problems=defaultdict(list)
    seen,plans,organisations=defaultdict(list),defaultdict(list),defaultdict(list)
    byfloor=[]
    for f in jobs:
        d,k=int(f['door']),int(f['level'])
        entry=rooms[d,k]
        staff=people[d,k]
        count=Counter(x[0] for x in f['plan'])
        wide=f['shell']!='core'
        work=wide and f['programme'] in ('office','conference','studio')
        levels=[d,k,entry['tenancy'],round(f['w'],1),round(f['d'],1),dict(count),len(staff)]
        if not len(staff):problems['unoccupied'].append(levels)
        if work and count['corner']+count['side']<2:problems['few_full_rooms'].append(levels)
        if wide and not f['plan']:problems['no_partition'].append(levels)
        if work and not f['plan']:problems['open_office'].append(levels)
        if work and len(set(p['job'] for p in staff))<2:problems['single_job'].append(levels)
        if work:service['work']+=1
        service[f['shell']]+=1
        service.update(count)
        service['staff']+=len(staff)
        if work:service['enclosed_offices']+=bool(count['corner']+count['side'])
        # Do not include wall finish, clerk identities, naming or screen variants.
        # Detect a duplicate even when chairs are moved within the same zone.
        use=lambda u:2 if u>4.8 else -2 if u< -4.8 else 0
        mods=[(key,1 if x>=0 else -1,use(y),round(angle*2/3.14159265)) for key,x,y,angle in ast.literal_eval(entry['modules']) if not key.endswith(('_bay','_front')) and key not in ('room_sign','sideboard')]
        wall=[]
        for w in f['plan']:
            if w[0]=='wing':wall.append((w[0],w[1],w[3]))
            else:wall.append((w[0],w[1],w[2],round(2*w[4]),round(2*w[5]),w[6]))
        key=(tuple(sorted(wall)),tuple(sorted(mods)))
        seen[key].append([d,k])
        plans[key[0]].append([d,k])
        organisations[tuple(sorted(mods))].append([d,k])
        byfloor.append([d,entry['name'],k,f['trade'],entry['tenancy'],count['corner'],count['side'],count['front'],count['wing'],len(staff),
            ', '.join(x['job'] for x in staff),json.dumps(f['plan'],ensure_ascii=False)])
    dup=[v for v in seen.values() if len(v)>1]
    samehouse=[v for v in dup if len(set(t[0] for t in v))<len(v)]
    info=dict(buildings=len(set(f['door'] for f in jobs)),levels=len(jobs),metrics=service,
        problems=problems,duplicates=dup,in_building=samehouse,wall_groups=len(plans),
        repeated_walls=[v for v in plans.values() if len(v)>1],uses=len(organisations),
        by_name={str(q[0]):q[1] for q in byfloor})
    print('office audit',info['buildings'],len(jobs),service)
    print('geometry and zoning',len(seen),'reused',dup[:32],'within house',samehouse[:21])
    print('wall groups',len(plans),'uses',len(organisations),'issues',{k:len(v) for k,v in problems.items()})
    for k,v in problems.items():print(k,v[:12])
    (out/'office-layouts.json').write_text(json.dumps(info,ensure_ascii=False,indent=1))
    with (out/'分层岗位与门洞.csv').open('w',encoding='utf-8-sig') as fp:
        w=csv.writer(fp)
        w.writerow(['门牌','地址','楼层','机构','部门','双面围合','侧厅围合','局部隔墙','分翼','岗位数','操作','以楼心为原点的实际分隔'])
        w.writerows(byfloor)

if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
