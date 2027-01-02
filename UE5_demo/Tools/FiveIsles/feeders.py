"""Survey junctions for village services and the five public ferry piers.

A junction divides the original pair of through lanes at the measured
distance on the road. Keep both directions and give the minor street a
real turn-in only. End passenger service on the street before the gangway.
No general route to the air station or onto the narrow cliff footpath.
"""
from pathlib import Path
from collections import Counter,defaultdict
import sys,math
import numpy as np
from motorgraph import (Lane,chain,cross,eased,unit,check,motorways,ward_axis,
                         BLOCK,heading,axis,square,junctions,sample)
from routes import FEEDERS

PIERS={'coconut':41,'lights':35,'repair':38,'reef':46,'grit':62}
ALL={name for name,*_ in FEEDERS}|set(PIERS)
VILLAGES={q[0]:q for q in FEEDERS}

def gate(name):
    return 'wharf_'+name

def setback(name):
    from motorcourts import CIRCLES
    return CIRCLES[name][1] if name in CIRCLES else 10.4

def extension(arms,name,gap=None):
    road=arms[name]
    links={}
    ward=PIERS.get(name,25 if name=='ridge' else None)
    hub=ward if ward else gate('cutoff') if name=='adit' else 'at_'+name
    end=gate(name)
    a=-109.7 if ward else 10.2
    b=road.run-(setback(name) if gap is None else gap)
    if b-a<21.:raise ValueError((name,road.run))
    # Pier and mountain roads use the same datum as the square already
    # built by roads.pad_lanes. Each direction is on its own side.
    s=np.linspace(a,b,math.ceil((b-a)/2.862)+1)
    from bellmouths import grade
    points=road.at(s)
    points[:,2]=grade(road,s)
    side=road.cross(s)
    half=road.half
    offset=min(1.854,half*.471)
    if half<2.5:offset=max(.0,half-.994)
    width=np.full(len(s),offset)
    if ward:
        pin,t=ward_axis(road,ward,False)
        how=s+119.9
        mask=s<=.0
        points[mask]=pin+how[mask,None]*t
        side[mask]=cross(t)
        width+=( (2.29 if road.coast=='E' else 1.813)-offset)*eased((154.-how)/52.)
    for d in (1,-1):
        label=name+('+' if d>0 else '-')
        p=points.copy()
        p[:,:2]+=side*(d*width[:,None])
        p[:,2]+=.018
        speed=6.16 if half<2.6 else 8.24 if half<3.38 else 9.62
        links[label]=Lane(label,hub if d==1 else end,end if d==1 else hub,name,
                          s[::d],p[::d],d,speed,offset)
    return links

def projection(q,p):
    ray=np.diff(q[:,:2],axis=0)
    r=np.clip(np.sum(ray*(p[:2]-q[:-1,:2]),axis=1)/np.sum(ray*ray,axis=1),0.,1.)
    foot=q[:-1,:2]+r[:,None]*ray
    d=np.linalg.norm(foot-p[:2],axis=1)
    k=np.argmin(d)
    return d[k],k,r[k]

def split(arms,groups,name):
    parent=VILLAGES[name][2]
    p=arms[name].coords[0]
    ops=[]
    for lane in groups.values():
        if lane.source!=parent or lane.direction<0:continue
        opposite=groups[lane.key[:-1]+'-']
        centre=(lane.xyz+opposite.xyz[::-1])*.5
        d,i,k=projection(centre,p)
        marker=lane.stations[i]+k*(lane.stations[i+1]-lane.stations[i])
        ops.append((d,marker,lane,opposite))
    if not ops:raise ValueError((name,parent))
    d,s,positive,negative=min(ops,key=lambda r:r[0])
    if d>4.32:raise ValueError((name,parent,positive.key,d,p))
    radius=10.2
    # Find the same station on both sides of the trunk, even in a bend
    # where the distance measured on the inner lane is a little shorter.
    if min(s-min(positive.stations),max(positive.stations)-s)<radius+19.1:
        raise ValueError(('junction too close to previous fork',name,positive.key,s,positive.stations[[0,-1]]))
    for lane in (positive,negative):
        way=lane.direction
        step=way*radius
        seen=groups.pop(lane.key)
        for i,(a,b,left,right) in enumerate(((lane.a,'at_'+name,.0,lane.where(s-step)),
                                            ('at_'+name,lane.b,lane.where(s+step),lane.length))):
            tag=str(i if way>0 else 1-i)
            k=lane.key[:-1]+'~'+tag+lane.key[-1]
            positions=lane.slice(left,right)
            arc=chain(positions)
            stamps=np.interp(left+arc,lane.s,lane.stations)
            groups[k]=Lane(k,a,b,parent,stamps,positions,way,lane.speed,lane.offset)
    return positive.key,d,s

def extended(arms,original,lines,report=None):
    lanes=original.copy()
    for name in sorted(lines):
        fork='-'
        if name not in PIERS and name not in ('ridge','adit'):
            fork=split(arms,lanes,name)
        spur=extension(arms,name)
        if report is not None:print(name,fork,round(spur[name+'+'].length,2),file=report,sep='\t')
        lanes.update(spur)
    return lanes

# Retain the main road and the surveyed curb-bay identities when a
# public side street adds a turn at a village or a ferry approach.
PUBLIC=frozenset(PIERS)|{'cutoff','adit','arches','ice','exchange','ridge','salt','silver',
                         'logyard','tideline','paddle'}

def public_streets(arms,original):
    return extended(arms,original,PUBLIC)

def former(roads,code,ward,inbound):
    # Resolve an unchanged historic address against either side of a
    # split trunk. No new building, walking line or ward number is needed.
    if code in roads:return roads[code]
    choices=[l for key,l in roads.items() if key.split('~')[0]+key[-1]==code and
             ward==(l.b if inbound else l.a)]
    if len(choices)!=1:raise ValueError((code,ward,inbound))
    return choices[0]

def explore(world,plots,out):
    from pullouts import spaces
    from postmarks import HOME
    arms,base=motorways(world)
    lines=set()
    with (out/'junctions.tsv').open('w') as log:
        # Preserve the diagnostics for individual tight approaches even
        # when another district still needs surveying.
        for name in sorted(ALL):
            try:
                extended(arms,base,lines|{name})
            except Exception as problem:
                print('recheck',name,repr(problem),flush=True)
                continue
            lines.add(name)
        lanes=extended(arms,base,lines,log)
    turns=junctions(lanes)
    classes=Counter()
    room=Counter()
    with (out/'wheels.views').open('w') as fp,(out/'arrivals.views').open('w') as walk,(out/'summary.tsv').open('w') as info,(out/'doors.tsv').open('w') as doors:
        print("qa183\twheel\t0\t0\t0\t0\t12\t0",file=fp)
        print("qa183\tlots\t0\t0\t0\t0\t12\t0",file=walk)
        for label,l in lanes.items():
            if label in base:continue
            nearby=[b for a,b in turns if a==label]
            opposite=[a for a,b in turns if b==label]
            print(l.source,label,l.a,l.b,round(l.length,1),' '.join(opposite) or '-',' '.join(nearby) or '-',file=info,sep='\t')
            if l.source in ALL:
                check(fp,label,l.xyz,.638)
                classes[l.source]+=1
        for (a,b),p in turns.items():
            if a in base and b in base:continue
            check(fp,a+b,p,.361)
            arc=chain(p)
            yaw=np.unwrap(np.radians(heading(axis(p))))
            bend=(np.interp(arc+1.42,arc,yaw)-np.interp(arc-1.42,arc,yaw))/2.84
            if np.max(abs(bend))>.29 or abs(np.diff(p[:,2])/np.diff(arc)).max()>.166:
                print('tight',a,b,round(max(abs(bend)),3),round(max(abs(np.diff(p[:,2])/np.diff(arc))),3))
        for slot in spaces(world,plots,arms,lanes):
            if slot.l.link not in lines:continue
            print(slot.key,slot.l.link,slot.l.ward,slot.door.job,slot.door.key,round(slot.l.chain,2),
                  round(arms[slot.l.link].run-slot.l.chain,2),*slot.park.round(3),file=doors,sep='\t')
            room[slot.l.link]+=1
            for (d,arrive),turn in slot.moving.items():
                check(fp,slot.key+('+' if d>0 else '-')+('a' if arrive else 'b'),turn.branch,.438)
            v=chain(slot.walk)
            for j,p in enumerate(sample(slot.walk,v,np.linspace(0.,v[-1],1+math.ceil(v[-1]/.336)))):
                print(slot.key+'.'+str(j),*p.round(5),file=walk,sep='\t')
    print('added',len(lanes)-len(base),len(turns),'roads',sorted(classes.items()),'places',sorted(room.items()))
    print('no stops',sorted(lines-room.keys()))

if __name__=='__main__':explore(*map(Path,sys.argv[1:]))

