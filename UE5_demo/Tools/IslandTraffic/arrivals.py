"""Join the UE foot survey to the daily traffic archive.

Run after the collision pass against the actual cooked geometry. Visited
bays do not change. Later appointments may move if a stair climb takes time.
"""
from pathlib import Path
import argparse,csv,json,struct,zlib,hashlib
from collections import Counter
import numpy as np
from wheelpaths import arc
from timetable import REASONS,PROFESSIONS,BODIES
from bake import rows
from roadway import table

class Data:
    def __init__(self,raw):
        self.data=raw
        self.at=0
    def fetch(self,t):
        value=struct.unpack_from('<'+t,self.data,self.at)
        self.at+=struct.calcsize('<'+t)
        return value
    def take(self,n):
        self.at+=n
        if self.at>len(self.data):raise ValueError('short record')
        return self.data[self.at-n:self.at]
    def positions(self,count):
        return np.frombuffer(self.take(count*12),dtype='<f4').reshape(count,3)

def readfield(data):
    src=Data(data)
    version,count=src.fetch('2i')
    if version!=13256:raise ValueError(version)
    index={}
    for _ in range(count):
        k,code,storey,gate,door,n=src.fetch('6i')
        if k in index or not 0<=k<count or not 0<=n<800:raise ValueError('foot survey index')
        points=src.positions(n)
        if n:
            if not np.isfinite(points).all() or n<2:raise ValueError(('empty entry',k))
            if n>1 and np.diff(arc(points)).min()<.02:raise ValueError(('zero leg',k))
            if not -1<=gate<n or not -1<=door<n:raise ValueError(('door index',k))
        index[k]=code,storey,gate,door,points
    if src.at!=len(data):raise ValueError('trailing records')
    return index

def shifts(all_legs,links,start_lens,end_lens,speed):
    """Retain the duty window whenever reachable. A later arrival cannot
    precede the time to park the same car and walk back to it again.
    """
    start=[]
    end=[]
    before=[]
    for drive,reason,days,begin in all_legs:
        a,b,dt=links[drive]
        start.append(begin)
        end.append(24.*((end_lens[a]+end_lens[b])/speed+dt+4.6))
        before.append(24.*((start_lens[a]+start_lens[b])/speed+dt+4.6))
    proposed=list(start)
    # Preserve the arrival at the first workplace even when leaving from
    # an upper floor. Respect the original day pattern for every leg.
    for mask in (1,2):
        ordered=[i for i,item in enumerate(all_legs) if item[2]&mask]
        if not ordered:continue
        first=ordered[0]
        for i in ordered:
            if all_legs[i][1] in (1,12) and i==first:
                proposed[i]=max(263.,start[i]-max(0.,end[i]-before[i]))
        last=-1
        for i in ordered:
            earliest=last+274. if last>=0 else 225.
            proposed[i]=max(proposed[i],earliest)
            last=proposed[i]+end[i]
        # Recover time from waiting periods before moving a shift. The rate
        # stays 24:1 for both driving and walking, including stair flights.
        if last>85830.:
            deadline=85830.
            for i in reversed(ordered):
                proposed[i]=min(proposed[i],deadline-end[i])
                deadline=proposed[i]-274.
        if proposed[first]<152.:return None
    for mask in (1,2):
        last=-10.
        for i,leg in enumerate(all_legs):
            if not mask&leg[2]:continue
            if proposed[i]<last+5. or proposed[i]+end[i]>85900.:return None
            last=proposed[i]+end[i]
    return proposed

def process(source,report,out):
    audit=readfield(report.read_bytes())
    data=(source/'Services.rdg').read_bytes()
    raw=zlib.decompress(data[4:])
    if len(raw)!=struct.unpack_from('<I',data)[0]:raise ValueError('size')
    src=Data(raw)
    version,count,drives,programs=src.fetch('4i')
    if version!=13253 or len(audit)!=count:raise ValueError(('wrong matching layer',version,count,len(audit)))
    out.mkdir(exist_ok=True)
    output=bytearray(struct.pack('<4i',13254,count,drives,programs))
    output.extend(src.take(16))
    n=src.fetch('i')[0]
    output.extend(struct.pack('<i',n));output.extend(src.take(n*4))
    stops=table(source,'stalls')
    failed=[]
    places=[]
    old=[];new=[]
    for k in range(count):
        i,b,n=src.fetch('3i')
        coordinates=src.take(16)
        line=src.positions(n)
        old.append(arc(line)[-1]*.01)
        code,level,gate,door,actual=audit[k]
        if len(actual):
            if np.linalg.norm(actual[0]-line[0])>63.:raise ValueError(('mismatched survey',k))
            # The gate location is also used to find the correct door actor.
            if gate>=0 and np.linalg.norm(actual[gate,:2]-line[-2,:2])>3.:raise ValueError(('door mismatch',k))
            if gate<0:gate=len(actual)-2
            detail=1
        else:
            gate=len(line)-2
            actual=line
            detail=0
        if code:failed.append((k,i,code,level,stops[k]['label']))
        places.append([i,b,coordinates,gate,door,level,detail,actual,line,code])
        new.append(arc(actual)[-1]*.01)
    links=[]
    start=src.at
    for _ in range(drives):
        a,b,n=src.fetch('3i')
        curve=src.take(n*32)
        duration=struct.unpack_from('<f',curve,32*(n-1)+12)[0]
        links.append((a,b,duration))
    paths=src.data[start:src.at]
    schedules=bytearray()
    daybook=[]
    changed=0
    short=[]
    offices=apartments=0
    for driver in range(programs):
        role=src.fetch('8if')
        home,work,job,model,order,flat,rota,n,pace=role
        shiftspec=[src.fetch('3if') for _ in range(n)]
        times=shifts(shiftspec,links,old,new,pace)
        if times is None:
            # The IDs belong to this household. Never silently drop or
            # renumber a contact that was in the prior daybook.
            short.append(driver)
            for k in {links[drive][0] for drive,*_ in shiftspec}:
                line=places[k][8]
                places[k][3:8]=[len(line)-2,-1,1,0,line]
                new[k]=old[k]
            times=[step[-1] for step in shiftspec]
        if order>=0 and not places[work][-1] and places[work][6]:
            places[work][6]=2
            offices+=1
        if flat>=0 and places[home][4]>=0 and places[home][6]:
            places[home][6]=2
            apartments+=1
        schedules.extend(struct.pack('<8if',*role))
        for j,((road,why,days,before),begin) in enumerate(zip(shiftspec,times)):
            if abs(begin-before)>1:changed+=1
            a,b,dt=links[road]
            board=begin+24*(new[a]/pace+2.3)
            park=board+dt*24.
            end=park+24*(new[b]/pace+2.3)
            schedules.extend(struct.pack('<3if',road,why,days,begin))
            daybook.append((driver,j,PROFESSIONS[job],BODIES[model],order,flat,rota,days,REASONS[why],road,
                         a,b,places[a][0],places[b][0],stops[a]['label'],stops[b]['label'],
                         round(begin),round(board),round(park),round(end),places[a][5],places[b][5]))
    if src.at!=len(raw):raise ValueError('trailing itinerary')
    walk=[]
    for k,(door,bay,coord,gate,flat,level,flag,pts,_,code) in enumerate(places):
        output.extend(struct.pack('<3i',door,bay,len(pts)))
        output.extend(coord)
        output.extend(struct.pack('<4i',gate,flat,level,flag))
        output.extend(pts.astype('<f4').tobytes())
        walk.append((k,door,bay,round(old[k],2),round(new[k],2),len(pts),gate,flat,level,flag,code))
    output.extend(paths)
    output.extend(schedules)
    blob=struct.pack('<I',len(output))+zlib.compress(output,6)
    (out/'Services.rdg').write_bytes(blob)
    rows(out/'walks.tsv','stop door bay original_m actual_m samples gate suite level detail exception',walk)
    rows(out/'exceptions.tsv','stop door stage level address',failed)
    rows(out/'itineraries.tsv','driver step role vehicle order flat rota days purpose route origin destination start_door end_door from_label to_label leave_s board_s park_s arrive_s from_level to_level',daybook)
    summary=json.loads((source/'traffic.json').read_text(encoding='utf8'))
    summary.update(version=13254,raw=len(output),packed=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
                   surveyed=sum(bool(x[6]) for x in places),apartment_routes=apartments,
                   work_routes=offices,exceptions=Counter(row[2] for row in failed),
                   unscheduled=short,retimed=changed,
                   walking=np.round(np.percentile(new,[25,50,90,99,100]),2).tolist())
    (out/'traffic.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),encoding='utf8')
    print('linked footpaths',summary['surveyed'],count,'apartment/office',apartments,offices,
          'shift adjustments',changed,'short',short,'exceptions',summary['exceptions'],summary['walking'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','report','out'):p.add_argument(name,type=Path)
    args=p.parse_args()
    process(args.source,args.report,args.out)
