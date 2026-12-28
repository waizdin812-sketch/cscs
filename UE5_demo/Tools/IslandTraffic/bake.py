"""Bake the daily vehicle layer from a verified island and its housing roster."""
from pathlib import Path
from collections import Counter
from argparse import ArgumentParser
import csv,hashlib,math,sys,struct,zlib,json,time
import numpy as np
from roadway import Roadbed,table
from skeletons import CentreLines
from parking import LotBook
from timetable import Dispatch,BODIES,REASONS,PROFESSIONS
from wheelpaths import arc

PROTOCOL=13253
def rows(outfile,header,values):
    with outfile.open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow(header.split());w.writerows(values)

def export(dispatch,out):
    road=dispatch.road
    schedules=dispatch.owners
    stops=dispatch.stops
    tracks={}
    start=[]
    raw=bytearray()
    def ints(*v):
        raw.extend(struct.pack('<%di'%len(v),*v))
    for person in schedules:
        for leg in person.runs:tracks.setdefault(leg.drive,len(tracks))
    assert 0<len(tracks)<=10500 and 0<len(stops)<=6800 and 0<len(schedules)<=3100
    # Cache guards against accidental pairing with an older desk list,
    # a different patrol road map or an outdated layout.
    tables=[road.fit/n for n in ('Office.bin','Homes.bin','Route.bin')]
    tables.append(road.data/'Lanwan/PoliceRoads.bin')
    assert tables[-1].is_file()
    ints(PROTOCOL,len(stops),len(tracks),len(schedules))
    raw.extend(struct.pack('<4I',*(zlib.crc32(f.read_bytes()) for f in tables)))
    # Only add cells beneath a surveyed deck. Guiding people and vehicles
    # on a bridge must not repaint the heightfield or the original cost grid.
    paint=np.flatnonzero(road.extra).astype('<i4')
    if not 0<len(paint)<180000:raise ValueError('implausible road additions')
    ints(len(paint))
    raw.extend(paint.tobytes())
    positions=[]
    for s in stops:
        b=s.bay
        path=s.approach
        assert 2<=len(path)<800
        n=b.face
        p=b.point
        heading=math.degrees(math.atan2(n[1],n[0]))
        ints(s.code(),b.id,len(path))
        raw.extend(struct.pack('<4f',*(p*100),heading))
        raw.extend((path*100).astype('<f4').tobytes())
        positions.append((s.index,s.place.code,s.place.zone,s.place.title,s.place.use,s.place.town,
                      b.id,b.node,b.group,*np.round(p,4),*np.round(b.edge,5),*np.round(n,7),
                      round(heading,3),*np.round(b.slope,6),round(b.sight,4),round(b.span,2),
                      round(arc(path)[-1],3),*np.round(path[-1],4)))
    rows(out/'stalls.tsv','stop door region label use town bay node group x y z lip_x lip_y nx ny yaw sx sy error road_half walking_m end_x end_y end_z',positions)
    by_bay={s.bay.id:s.index for s in stops}
    for t in tracks:
        assert 6<=len(t.data)<5500
        assert (np.diff(t.data[:,3].astype('f'))>0).all()
        assert np.linalg.norm(t.data[0,:3]-stops[by_bay[t.a]].bay.point*100)<.04
        assert np.linalg.norm(t.data[-1,:3]-stops[by_bay[t.b]].bay.point*100)<.04
        ints(by_bay[t.a],by_bay[t.b],len(t.data))
        raw.extend(t.data.astype('<f4').tobytes())
    rows(out/'roads.tsv','drive from_stop to_stop metres seconds junctions samples',(
         (k,by_bay[t.a],by_bay[t.b],round(t.span,3),round(t.seconds(),3),t.junctions,len(t.data))
         for t,k in tracks.items()))
    jobs=[]
    for i,o in enumerate(schedules):
        ints(o.home.index,o.destination.index,o.occupation,o.vehicle,o.desk,o.flat,o.mask,len(o.runs))
        raw.extend(struct.pack('<f',o.pace))
        for j,r in enumerate(o.runs):
            ints(tracks[r.drive],r.action,r.days)
            raw.extend(struct.pack('<f',r.start))
            duration=r.duration(o.pace)
            in_car=r.start+(r.a.time(o.pace)+2.3)*24.
            park=in_car+r.drive.seconds()*24.
            off=r.start+duration
            jobs.append((i,j,PROFESSIONS[o.occupation],BODIES[o.vehicle],o.desk,o.flat,o.mask,r.days,
                       REASONS[r.action],tracks[r.drive],r.a.index,r.b.index,r.a.code(),r.b.code(),
                       r.a.place.title,r.b.place.title,round(r.start),round(in_car),round(park),round(off)))
    assert len(raw)<80*1024*1024
    data=struct.pack('<I',len(raw))+zlib.compress(raw,6)
    (out/'Services.rdg').write_bytes(data)
    rows(out/'itineraries.tsv','driver step role vehicle order flat rota days purpose route origin destination start_door end_door from_label to_label leave_s board_s park_s arrive_s',jobs)
    rows(out/'pinches.tsv','problem x y count',((k,x*8+4,y*8+4,n) for (k,x,y),n in dispatch.routes.failed.most_common()))
    rows(out/'crossings.tsv','name users min_dist group nearest_x nearest_y',
         (crossing(port,tracks,dispatch.book.net) for port in road.works))
    rows(out/'fronts.tsv','code title use village available departures arrivals',
        ((p.code,p.title,p.use,p.town,len(p.bays),p.out,p.into) for p in dispatch.places.values()))
    used={s.code() for s in stops}
    dd=Counter(z[8] for z in jobs)
    metrics=dict(version=PROTOCOL,programs=len(schedules),legs=len(jobs),stalls=len(stops),
                 drives=len(tracks),directions=len({(r[12],r[13]) for r in jobs}),roles=dispatch.progress,
                 purposes=dd,bodies=Counter(BODIES[o.vehicle] for o in schedules),
                 staffed=len({o.destination.code() for o in schedules if o.desk>=0}),
                 employees=len(dispatch.used_desks),units=len(dispatch.used_flats),
                 doors=len(used),city_doors=sorted(c for c in used if c<=243),
                 district=sorted(c for c in used if 2307<=c<10000),
                 country=sum(c>=10001 for c in used),
                 towns=sorted({s.place.town for s in stops if s.place.town}),
                 origins=len({o.home.code() for o in schedules}),
                 floors=len({(dispatch.staff[i]['door'],dispatch.staff[i]['level']) for i in dispatch.used_desks}),
                 walking=np.round(np.percentile([s[-4] for s in positions],[25,50,90,99,100]),1).tolist(),
                 driving=np.round(np.percentile([t.span for t in tracks],[10,50,90,99,100]),1).tolist(),
                 raw=len(raw),packed=len(data),sha256=hashlib.sha256(data).hexdigest())
    print('transport',json.dumps(metrics,ensure_ascii=False,default=int),flush=True)
    (out/'traffic.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=1,default=int),encoding='utf8')
    return dispatch

def crossing(port,routes,net):
    centre=port.rows[len(port.rows)//2,:2]
    dist,k=net.tree.query(centre)
    reach=np.array([np.min(np.linalg.norm(path.data[:,:2]*.01-centre,axis=1)) for path in routes])
    return [port.name,int(np.sum(reach<5.63)),round(reach.min(),2),net.group[k],*net.xy[k]]

def build(data,fit,out,tide):
    out.mkdir(exist_ok=True)
    from entrances import source,Doors
    src=source(data)
    road=Roadbed(data,fit,tide,src)
    from streetworks import save_crossings
    save_crossings(road,out)
    doors=Doors(road,src)
    del src
    net=CentreLines(road)
    book=LotBook(net)
    book.entrances=doors
    service=Dispatch(book).run()
    return export(service,out)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('data','fit','out'):p.add_argument(n,type=Path)
    p.add_argument('--mask',type=Path,default=Path(__file__).resolve().parents[1]/'IslandFabric/Tide_R.png')
    a=p.parse_args()
    build(a.data,a.fit,a.out,a.mask)
