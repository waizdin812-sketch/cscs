"""Pack the optional five-island extension to Union/Services.rdg.

Geometry is shared, clocks are per journey. Private parking knots are
never published as taxi roads. Missing or stale source surveys leave
the original timetable fully usable.
"""
from collections import Counter,defaultdict
from pathlib import Path
import struct,sys,zlib,io
import shutil
import numpy as np
from atlas import store
from citylanes import City,Native
from causeways import Deck
from districts import DIST
from motorgraph import motorways,chain,axis,heading,check
from pullouts import spaces,HOME
from itineraries import Atlas
from dutybook import Book
from driveclock import foot,angle
from clearways import condition
from weekplan import extras,appointments,encoded,frequency

def ribbon(sec):
    tang=axis(sec.p)
    zero=np.zeros(len(tang))
    # Only the surveyed public streets through the centre overlap the
    # legacy street grid. A bridge, ramp or private stop never does.
    flags=sec.flags | (32 if sec.label.startswith('street_') else 0)
    return np.c_[sec.p*100.,zero,heading(tang),np.degrees(np.arctan(tang[:,2])),
                 zero,zero+flags].astype('<f4')

def columns(rows):
    # Keep equal bytes together for the standard bank compressor. Fields
    # are little endian. This step must never round a position or a clock.
    return rows.view(np.uint8).reshape(len(rows),-1).T.tobytes()

def pack(book,slots,world,out,roster=None):
    city=book.city
    bays=sorted((q for q in slots if q in book.busy),key=lambda s:s.number)
    keys={s:i+len(city.stops) for i,s in enumerate(bays)}
    assert len({s.door.key for s in bays})==len(bays)
    assert not {20000+s.number for s in bays}.intersection(v.bay for v in city.stops)
    for s in bays:
        walk=chain(s.walk)
        assert 2<=len(walk)<=256 and walk[-1]<=154.99 and np.min(np.diff(walk))>.002,s.key
        assert np.linalg.norm(s.walk[0]-s.park)<2.1,s.key
        assert np.min(np.linalg.norm(s.walk[1:-1]-s.sill,axis=1))<.001,s.key
    groups=book.users+book.old
    curves=[row.drive for person in groups for row in person.legs]
    poses=[ribbon(s) for s in book.atlas.public]
    for sec,v in zip(book.atlas.public,poses):
        peak=float(np.max(abs(v[:,5])))
        assert peak<30.,(sec.label,peak,v[np.argmax(abs(v[:,5]))])
        assert np.max(np.linalg.norm(np.diff(v[:,:3],axis=0),axis=1))<1079.,sec.label
    public=len(poses)
    poses.extend(c.data for c in curves)
    nodes=np.concatenate(poses)
    nodes[:,3]=0.
    nodes[:,4:7]=np.round(nodes[:,4:7],2)
    names,first,index=np.unique(nodes.view('V32').ravel(),return_index=True,return_inverse=True)
    order=np.argsort(first)
    shared=names.view('<f4').reshape(-1,8)[order]
    # Sequential references along a shared street cost almost nothing.
    index=np.argsort(order)[index.ravel()]
    assert np.isfinite(shared).all() and np.max(abs(shared[:,5]))<30.
    ids=np.split(index.astype('<i4').ravel(),np.cumsum([len(q) for q in poses])[:-1])
    assert len(ids)==len(poses) and len(shared)<2400000
    assert sum(map(len,ids[:public]))<1200000
    stream=io.BytesIO()
    def put(fmt,*items):
        stream.write(struct.pack('<'+fmt,*items))
    survey=(world/'Roads.tsv').read_bytes().replace(b'\r\n',b'\n')
    put('i3I7i',18363 if city.classic else 18362,city.crc,zlib.crc32(survey),city.express_crc,
        len(city.drivers),len(shared),public,len(bays),len(curves),len(book.users),len(book.old))
    stream.write(columns(shared))
    for cells in ids[:public]:
        assert 1<len(cells)<22000
        put('i',len(cells))
        stream.write(cells.tobytes())
    for s in bays:
        put('iii4f',s.door.key,20000+s.number,len(s.walk),*s.park*100.,s.facing)
        stream.write((s.walk*100.).astype('<f4').tobytes())
    for trip,path in zip(curves,ids[public:]):
        assert 1<len(path)<28000
        step=np.linalg.norm(np.diff(trip.data[:,:3],axis=0),axis=1)
        dt=np.diff(trip.data[:,3])
        assert np.max(step-2700.*dt)<2.9,(trip.start,trip.end,np.max(step/dt))
        put('3i',keys.get(trip.start,trip.start),keys.get(trip.end,trip.end),len(path))
        stamps=np.empty((len(path),2),'<i4')
        stamps[:,0]=path
        stamps.view('<f4')[:,1]=trip.data[:,3]
        words=stamps.view('<u4')
        stream.write(columns(np.diff(words,axis=0,prepend=np.zeros_like(words[:1]))))
    leg=0
    for person in groups:
        if person.legacy<0:
            put('5ifi',keys[person.home],keys[person.work],person.duty,person.model,
                person.rota,person.pace,len(person.legs))
        else:put('ii',person.legacy,len(person.legs))
        for row in person.legs:
            put('3if',leg,row.drive.why,encoded(row),row.begin)
            leg+=1
    assert leg==len(curves)
    print('clock',len(nodes),'shared',len(shared),'bytes',stream.tell(),'public',public,'bays',len(bays))
    assert stream.tell()<176*1024*1024
    name='HighwaysClassic.bin' if city.classic else 'HighwaysSurvey.bin' if city.survey else 'Highways.bin'
    store(out/name,stream.getvalue())
    if not city.classic:
        from atlas import DATA
        from bridgeparking import rebuild
        rebuild(DATA if roster is None else roster,city.survey,out,None,city.crc)

def summarize(book,slots,out):
    def place(a):return ('C'+str(a)) if isinstance(a,int) else a.key
    def region(a):return 'C' if isinstance(a,int) else DIST[a.l.ward].coast
    def title(a):return 'city'+str(book.city.stops[a].door) if isinstance(a,int) else str(a.door.key)+a.door.job
    def spot(a):return 0 if isinstance(a,int) else a.l.ward
    legs=0
    busiest=Counter()
    occasions=Counter()
    samples=np.zeros(1440,'i4')
    kinds=Counter()
    routes=Counter()
    moves=Counter()
    shifts=Counter()
    total=np.zeros(4)
    with (out/'trips.tsv').open('w') as result:
        for j,p in enumerate(book.users+book.old):
            who=p.legacy if p.legacy>=0 else len(book.city.drivers)+j
            for item in p.legs:
                r=item.drive
                a,b=r.start,r.end
                first=item.begin+24.*(foot(a,book.city)/p.pace+2.3)
                last=first+24.*r.duration
                days=frequency(item)
                start=first
                finish=item.end
                levels=(np.arange(1440)*60.>=start)&(np.arange(1440)*60.<last)
                samples[levels]+=days
                kinds[region(a),region(b)]+=days
                routes[spot(a),spot(b)]+=days
                moves[spot(b)]+=days
                total+=days*np.array([r.length,r.duration,item.end-item.begin,1.])
                if item.days&1:shifts[p.duty]+=1
                for sec in r.runs:
                    busiest[sec.label]+=days
                occasions[r.why]+=days
                print(legs,who,encoded(item),p.rota,p.duty,p.model,r.why,place(a),place(b),title(a),title(b),
                      spot(a),spot(b),round(item.begin,3),round(start,3),round(last,3),round(finish,3),
                      round(r.length,2),round(r.duration,3),round(r.bend,3),round(r.steep,3),round(r.kink,1),
                      ' '.join(sec.label for sec in r.runs),file=result,sep='\t')
                legs+=1
    with (out/'loads.tsv').open('w') as f:
        for key in [*book.atlas.lanes,'G2+','G2-','S1+','S1-']:
            print(key,busiest[key],file=f,sep='\t')
    with (out/'weekly.tsv').open('w') as f:
        for (a,b),n in sorted(routes.items()):print(a,b,n,file=f,sep='\t')
    with (out/'minute.tsv').open('w') as f:
        for t,s in enumerate(samples):print(t,s/7.,file=f,sep='\t')
    print('travel/day',np.round(total/7.,2),'hourly in motion',(samples.reshape(24,60).mean(axis=1)/7.).round(1))
    print('exchanges',sorted(kinds.items()),'unique ward pairs',len(routes),'destination wards',len(moves))
    print('purposes',occasions)
    print('bridge',[ (key,busiest[key]) for key in ('G2+','G2-','S1+','S1-','viaduct+','viaduct-','stone+','stone-','west+','west-','oyster+','oyster-','basalt+','basalt-')])
    print('never used',[k for k in book.atlas.lanes if not busiest[k]])
    with (out/'drivers.views').open('w') as f:
        print("qa183\tdrivers\t0\t0\t0\t0\t12\t0",file=f)
        app=book.atlas.app
        base=app.net.p[app.pins['viaduct',1]]
        for i in range(15,65):
            x,y,z=DIST[i].point
            print('to'+str(i),*base[:3],base[4],x,y,file=f,sep='\t')
            for k,road in book.atlas.lanes.items():
                if road.a!=i:continue
                print('from'+str(i)+k,*road.xyz[3],heading(road.xyz[4]-road.xyz[3]),*base[:2],file=f,sep='\t')
    return busiest

def bake(net,world,terrain,plots,dest,proof):
    condition(net,Path(__file__).parent)
    from feeders import public_streets
    links,lanes=motorways(world)
    lanes=public_streets(links,lanes)
    atlas=Atlas(net,terrain,lanes)
    slots=list(spaces(world,plots,links,lanes))
    market=Path(__file__).with_name('MarketAccess.tsv')
    if market.is_file():
        from townslots import bays
        stops=bays(lanes,market)
        assert not {q.number for q in slots}.intersection(q.number for q in stops)
        slots.extend(stops)
        # Both old and current layouts share the exact same kerb cuts.
        if not net.city.survey:shutil.copyfile(market,dest/market.name)
    print('regional',len(lanes),'turns',len(atlas.turns),'public',len(atlas.public),
          'berths',len(slots),flush=True)
    with (proof/'declined.tsv').open('w') as f:
        book=Book(atlas,np.random.default_rng(1836137),f)
        book.build(slots)
        # A full-day drive needs a free bay at the far end. Reserve these
        # visits before short errands fill the last days off of the shops.
        from regionaljobs import connections
        connections(book,slots,proof)
        extras(book,slots,proof)
        from depotlanes import depots
        from delivery import calls
        berths=depots(links,lanes)
        calls(book,berths,proof)
        appointments(book,slots,proof)
        slots.extend(berths)
    summarize(book,slots,proof)
    from passing import lanes_used
    from regionaljobs import coverage
    book.crossings.witness(proof)
    lanes_used(book.crossings,book,proof)
    coverage(book,proof)
    print('kerb destinations',Counter((q.l.ward,q.door.job in HOME)
          for q in book.busy if getattr(q,'parallel',False)))
    if not book.users:raise ValueError('no reachable household')
    return book,slots

def main(root,world,grid,plots,dest,proof):
    for layout in ('Union','Survey','Classic'):
        city=City(root,layout!='Union',classic=layout=='Classic')
        measurements=proof/layout
        measurements.mkdir(parents=True,exist_ok=True)
        book,slots=bake(Native(city),world,Deck(grid),plots,dest,measurements)
        pack(book,slots,world,dest,root)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
