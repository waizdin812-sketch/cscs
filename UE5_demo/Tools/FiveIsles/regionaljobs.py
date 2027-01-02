"""Place nearby shifts across the outer passes as well as in the city.

Short trips matter at the quiet ends of the network. Count the long
section of a crossing, not cars turning into a yard next to one abutment.
Do not force a through car to take a scenic detour against its route.
"""
from collections import Counter
import numpy as np
from districts import DIST
from weekplan import frequency

def coast(stop):
    return DIST[stop.l.ward].coast

def outward(atlas,home,shop,edge):
    # Distances from each home via the whole specified directed lane
    # to each business. Compare with the driver's unforced quickest trip.
    i=atlas.numbers[edge,0];j=atlas.numbers[edge,1]
    before=[min((atlas.age[u,i]+e.cost for u,e in atlas.places(a)[0].items()),default=np.inf)
            for a in home]
    beyond=[min((atlas.age[j,v]+e.cost for v,e in atlas.places(b)[1].items()),default=np.inf)
            for b in shop]
    return np.add.outer(before,beyond)+atlas.edges[i,j].cost

def regional(atlas,home,work,direct,back,choice):
    employed=set()
    desks=set()
    # Use genuine local jobs on either side of the narrow ridge and
    # outer ferry ports. All matches retain the ordinary shortest route.
    def reserve(key,usable,want,strong=False):
        if not usable.any():return
        merit=(np.minimum(choice,163.)*.133+direct+back)
        a,b=np.where(usable&(choice<1.e6))
        # Different job types and drivers. No duplicated commute.
        kinds=Counter()
        for c in np.argsort(merit[a,b],kind='stable'):
            i,j=a[c],b[c]
            if i in employed or j in desks:continue
            job=work[j].door.job
            if kinds[job]>1 and not strong:continue
            choice[i,j]-=4300.
            employed.add(i);desks.add(j);kinds[job]+=1
            want-=1
            if want<=0:break
        print('local shifts',key,dict(kinds))
    for key in ('53_54','58_59','57_58','49_50','50_51','59_60'):
        a=outward(atlas,home,work,key+'+')
        b=outward(atlas,work,home,key+'-').T
        c=outward(atlas,home,work,key+'-')
        d=outward(atlas,work,home,key+'+').T
        out=(a<=direct+.0001)|(d<=back+.0001)
        ret=(b<=back+.0001)|(c<=direct+.0001)
        # A through trip on the long winding island needs two different
        # addresses on opposite sides of its ridge. Reserve those pairs
        # before the matching algorithm fills all the local posts.
        remote=key=='53_54'
        reserve(key,out&ret,12 if remote else 6)
        if remote or key in ('58_59','57_58','50_51','59_60'):
            reserve(key+' east',out&~ret,6 if remote else 3)
            reserve(key+' west',ret&~out,6 if remote else 3)
    for first,last in [('S','W'),('W','E'),('N','S')]:
        a=np.array([coast(v) for v in home])[:,None]
        b=np.array([coast(v) for v in work])[None,:]
        reserve(first+last,(a==first)&(b==last),3)
        reserve(last+first,(a==last)&(b==first),3)
    # Give both of the single-access towns passenger traffic throughout
    # the week. Prefer their new kerbs for local appointments.
    for k in (62,64):
        here=np.array([v.l.ward==k and getattr(v,'parallel',False) for v in home])
        there=np.array([v.l.ward==k and getattr(v,'parallel',False) for v in work])
        reserve(k,here[:,None]^there[None,:],8,True)

def connections(book,slots,out):
    """Weekend travel between distant coasts, including the north and south.

    A home and workplace can be on different islands, but the working shift
    and the drive home still have to fit the same day. Longer trips can use
    a free day. Match only real shops with a free bay, in opening hours.
    """
    from itertools import combinations
    from weekplan import occupied,dates,day_trip,service,audit
    from postmarks import HOME
    busy=occupied(book)
    traffic=Counter()
    drivers=[]
    free=[]
    for person in book.users:
        available=127
        for leg in person.legs:
            mask=dates(person,leg)
            available&=~mask
            a,b=leg.drive.start,leg.drive.end
            if isinstance(a,int) or isinstance(b,int):continue
            # The islands at the two northern corners have their own road
            # links. They cannot stand in for travelling to the main range.
            if max(a.l.ward,b.l.ward)>55:continue
            for d in range(7):
                if mask&(1<<d):traffic[coast(a),coast(b),d]+=1
        if available and len(person.legs)<=22 and person.home.l.ward<=55:
            drivers.append(person)
            free.append(available)
    shops=[s for s in slots if s.l.ward<=55 and busy[s]!=127 and s.door.job not in HOME and service(s) in (4,6,11)]
    if not drivers or not shops:return
    homes=[p.home for p in drivers]
    there=book.atlas.costs(homes,shops)
    back=book.atlas.costs(shops,homes).T
    region=np.array([coast(s) for s in shops])
    source=np.array([coast(s) for s in homes])
    offers=there+back
    # One real hour is a whole game day. Keep time to walk in and out,
    # shop and get back before midnight, including the slower vehicles.
    usable=offers<3070.
    seen=Counter()
    jobs=Counter()
    taken=set()
    with (out/'longvisits.tsv').open('w') as report:
        for first,last in combinations('NSWE',2):
            near=(source==first)[:,None]&(region==last)[None,:]
            far=(source==last)[:,None]&(region==first)[None,:]
            for day in range(7):
                missing=2-min(traffic[first,last,day],traffic[last,first,day])
                if missing<=0:continue
                date=1<<day
                available=np.array([bool(k&date) and i not in taken for i,k in enumerate(free)])
                open_bays=np.array([not (busy[s]&date) for s in shops])
                grid=usable&available[:,None]&open_bays[None,:]
                # Prefer one departure from each shore. A round trip still
                # carries traffic both ways if only one town has a second
                # off-duty driver or the other shops have no spare bays.
                for attempt in range(4):
                    if attempt>=2 and missing<=0:break
                    forward=(day+attempt)%2==0
                    a,b=np.where(grid&(near if forward else far))
                    choice=offers[a,b]+book.rng.uniform(0.,185.,len(a))
                    for row,j in enumerate(b):
                        stop=shops[j]
                        choice[row]+=seen[stop.l.ward]*61.+jobs[stop.door.job]*37.
                    for index in np.argsort(choice,kind='stable')[:72]:
                        if missing<=0:break
                        i,j=a[index],b[index]
                        driver,stop=drivers[i],shops[j]
                        phase=(day+driver.rota)%7
                        if i in taken or phase not in (5,6) or busy[stop]&date:continue
                        if driver.work==stop or any(row.drive.end==stop for row in driver.legs):continue
                        visit=day_trip(book,driver,(),stop,1<<phase)
                        if not visit:continue
                        leg,home=driver.legs[-2:]
                        print(day,driver.home.key,driver.home.l.ward,stop.key,stop.l.ward,
                              stop.door.job,*np.round((leg.drive.length,home.drive.length,leg.begin,
                              *visit,home.end),2),file=report,sep='\t')
                        driver.legs.sort(key=lambda row:(row.days,row.begin))
                        book.busy.add(stop)
                        busy[stop]|=date
                        taken.add(i)
                        seen[stop.l.ward]+=1
                        jobs[stop.door.job]+=1
                        traffic[first,last,day]+=1
                        traffic[last,first,day]+=1
                        missing-=1
                        break
    print('inter-island days off',len(taken),'free drivers',len(drivers),
          'min per day',{a+b:min(traffic[a,b,d] for d in range(7))
                         for a in 'NSWE' for b in 'NSWE' if a!=b},flush=True)
    audit(book)

def coverage(book,out):
    roads=book.atlas.lanes
    counts={key:np.zeros(32,'i4') for key in roads}
    through=Counter()
    for person in book.users+book.old:
        for item in person.legs:
            days=frequency(item)
            for r in item.drive.runs:
                if r.label not in roads:continue
                lane=roads[r.label]
                total=lane.length
                # The measured town streets include up to 109.7 m past
                # the start of the approach, on the central square.
                start=0. if np.linalg.norm(r.p[0]-lane.xyz[0])<.05 else None
                finish=total if np.linalg.norm(r.p[-1]-lane.xyz[-1])<.05 else None
                if start is None:
                    j=np.argmin(np.linalg.norm(lane.xyz[:,:2]-r.p[0,:2],axis=1))
                    start=lane.s[j]
                if finish is None:
                    j=np.argmin(np.linalg.norm(lane.xyz[:,:2]-r.p[-1,:2],axis=1))
                    finish=lane.s[j]
                marks=total*(np.arange(32)+.5)/32.
                counts[lane.key][(marks>=start)&(marks<=finish)]+=days
                a=111. if isinstance(lane.a,int) else 1.
                b=111. if isinstance(lane.b,int) else 1.
                if start<a and finish>total-b:through[lane.key]+=days
    with (out/'corridors.tsv').open('w') as f:
        for key,c in sorted(counts.items()):
            print(key,round(roads[key].length,2),through[key],min(c[2:-2]),*c,file=f,sep='\t')
    print('low coverage',[(k,through[k],int(min(c[2:-2]))) for k,c in counts.items()
                           if through[k]<=15 or min(c[2:-2])<=15])

