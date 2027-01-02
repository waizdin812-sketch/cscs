"""Place occasional errands into gaps in the actual seven-day timetable.

The old two-part pattern remains the default. A selective appointment also
names the phases of the driver's own rota on which it runs. A bay next to
a workplace is free for another person on the employee's day off. This
calendar rotates into common, absolute weekdays before allocating a space.
No home, original service or office order is lent to a visitor.
"""
from collections import Counter,defaultdict
from dataclasses import replace
import numpy as np
from driveclock import through,foot
from postmarks import HOME,DEPARTMENTS

def phases(row):
    return row.week or ((31 if row.days&1 else 0)|(96 if row.days&2 else 0))

def dates(driver,row):
    week=phases(row)
    return ((week>>driver.rota)|(week<<(7-driver.rota)))&127

def encoded(row):
    return row.days|(row.week<<2)

def frequency(row):
    return phases(row).bit_count()

def service(place):
    job=place.door.job
    if job in ('medical','watch','radio','tanks','office','archive','packer','store','cargo','garden'):
        return 0
    if job in ('bake','noodle','coffee','tea','meal','soup','grill'):return 4
    if job=='pharma':return 5
    if job in ('repair','tyre','sew','boats','forge'):return 11
    if job not in DEPARTMENTS:return 0
    return 6

def drive(book,member,first,last,purpose):
    from dutybook import Shift
    runs=book.atlas.route(first,last)
    trip=through(book.crossings.choose(runs,member),book.city,first,last,purpose,member.cruise)
    length=(foot(first,book.city)+foot(last,book.city))/member.pace
    return Shift(1,0.,(trip.duration+length+4.6)*24.,trip)

def chain_visit(book,person,source,home,target,leg,phase):
    """An extra stop in a return trip, with enough time to walk inside."""
    from dutybook import window
    a=drive(book,person,source,target,service(target))
    b=drive(book,person,target,home,0)
    if not book.valid(((a.drive,a.end),(b.drive,b.end))):return
    if min(a.drive.length,b.drive.length)<195.:return
    if (a.drive.length+b.drive.length)>leg.drive.length*1.21+970.:return
    lo,hi=window(target)
    t=leg.begin+a.end
    if not (lo+.125<t/3600.<hi-.53):return
    if a.drive.why==4 and not 10.8<t/3600.<21.25:return
    stay=book.rng.uniform(.48,.94) if a.drive.why in (4,11) else book.rng.uniform(.26,.64)
    leave=t+stay*3600.
    if leave>(hi-.09)*3600. or leave+b.end>23.76*3600.:return
    # Keep all five outward trips and four of the straight returns.
    leg.week=31^phase
    person.legs.extend((replace(a,begin=leg.begin,end=t,week=phase),
                        replace(b,begin=leave,end=leave+b.end,week=phase)))
    return t,leave

# A contractor can collect repaired gear or drop off plans on a day off.
# A patient needs an appointment close to home, never a cross-map emergency
# trip. The bounds only tighten the listed opening hours of these desks.
# Values are activity, window, maximum normal one-way time and eligible jobs.
APPOINTMENTS={
    'medical':(14,8.,18.,280.,None),
    'archive':(2,9.,17.,682.,(0,1,7)),
    'office':(2,8.,17.,682.,(0,1,7)),
    'artist':(2,9.,18.,682.,(0,1,4)),
    'timber':(11,8.,18.,681.,(1,3,4,5)),
    'nets':(11,7.,18.,605.,(1,3,4,5)),
    'garden':(6,7.,18.,495.,None),
    'grain':(6,7.,17.,495.,(3,4,5)),
}

def hours(target,appointment):
    from dutybook import window
    lo,hi=window(target)
    if appointment:
        _,opens,closes,_,_=APPOINTMENTS[target.door.job]
        lo=max(lo,opens)
        hi=min(hi,closes)
    return lo,hi

def day_trip(book,person,prior,target,phase,free_at=0.,appointment=False):
    """Give one of the owner's two days off a different destination."""
    home=person.home
    activity=APPOINTMENTS[target.door.job][0] if appointment else service(target)
    a=drive(book,person,home,target,activity)
    b=drive(book,person,target,home,0)
    if not book.valid(((a.drive,a.end),(b.drive,b.end))):return
    if min(a.drive.length,b.drive.length)<370.:return
    lo,hi=hours(target,appointment)
    if appointment and max(a.drive.duration,b.drive.duration)>APPOINTMENTS[target.door.job][3]:return
    length=book.rng.uniform(.69,1.66)
    left=max(7.26,(free_at+a.end)/3600.+.91,lo+.16)
    right=min(23.38-b.end/3600.,hi-.19)-length
    if right<=left+.21:return
    arrive=book.rng.uniform(left,right)
    if a.drive.why==4:
        goal=book.rng.choice([8.3,12.24,18.69])+book.rng.uniform(-.54,.54)
        arrive=float(np.clip(goal,left,right))
    t=3600.*arrive
    leave=t+3600.*length
    for row in prior:row.week=96^phase
    person.legs.extend((replace(a,days=2,begin=t-a.end,end=t,week=phase),
                        replace(b,days=2,begin=leave,end=leave+b.end,week=phase)))
    return t,leave

def occupied(book):
    busy=defaultdict(int)
    for who in book.users+book.old:
        busy[who.home]=127
        for item in who.legs:
            busy[item.drive.end]|=dates(who,item)
    return busy

def extras(book,slots,out):
    """Plan short detours as well as occasional trips to a different ward."""
    from dutybook import window
    owners=book.users
    shops=[s for s in slots if s.door.job not in HOME and service(s)]
    if not shops or not owners:return
    busy=occupied(book)
    atlas=book.atlas
    home=[p.home for p in owners]
    work=[p.work for p in owners]
    after=atlas.costs(work,shops)
    first=atlas.costs(home,shops)
    last=atlas.costs(shops,home).T
    immediate=atlas.costs(work,home).diagonal()
    keys=np.asarray([s.l.ward for s in shops])
    starts=np.asarray([window(s)[0] for s in shops])
    ends=np.asarray([window(s)[1] for s in shops])
    stats=Counter()
    ways=Counter()
    served=Counter()
    from traderounds import RIM,rounds
    frontier=np.isin(keys,sorted(RIM))
    with (out/'errands.tsv').open('w') as f:
        def book_stop(i,j,pattern,options):
            person=owners[i]
            target=shops[j]
            if target.court.rank in (person.home.court.rank,person.work.court.rank):return
            if served[target]>=2:return
            if target==person.work:return
            phases_free=[k for k in options if not busy[target]&(1<<((k-person.rota)%7))]
            if not phases_free:return
            k=int(book.rng.choice(phases_free))
            if pattern==1:
                row=next(v for v in person.legs if v.days==1 and v.drive.start==person.work)
                visit=chain_visit(book,person,person.work,person.home,target,row,1<<k)
            else:
                pair=[v for v in person.legs if v.days==2]
                # An all-day trip can already have its own day and bay.
                # Only split the original recurring weekend appointment.
                if len(pair) not in (0,2) or any(v.week for v in pair):return
                visit=day_trip(book,person,pair,target,1<<k)
            if not visit:return
            t,leave=visit
            date=(k-person.rota)%7
            busy[target]|=1<<date
            served[target]+=1
            stats[pattern]+=1
            ways[target.door.job]+=1
            book.busy.add(target)
            print(person.home.key,person.work.key,pattern,k,date,target.key,target.door.key,target.door.job,
                  round(t,2),round(leave,2),*window(target),file=f,sep='\t')
            return True
        for pattern,cap in ((2,.68),(1,.53)):
            sequence=list(book.rng.permutation(len(owners)))
            if pattern==2:
                # Give owners without a central-space booking first choice
                # of one excursion and leave their other day at home.
                sequence.sort(key=lambda i:len(owners[i].legs)>2)
            for i in sequence:
                if stats[pattern]>=round(len(owners)*cap):break
                person=owners[i]
                if pattern==1:
                    t=person.legs[1].begin/3600.+after[i]/150.
                    eligible=(starts<t+.3)&(ends>t+.45)&(after[i]>39.)&(last[i]>39.)
                    rating=after[i]+last[i]+book.rng.uniform(0.,118.,len(shops))
                    eligible&=rating<immediate[i]*1.32+244.
                    options=range(5)
                else:
                    typical=book.rng.uniform(159.,562.)
                    eligible=(first[i]>69.)&(last[i]>69.)&(first[i]+last[i]<1397.)
                    eligible&=(keys!=home[i].l.ward)&(keys!=work[i].l.ward)
                    rating=abs(first[i]+last[i]-2*typical)+book.rng.uniform(0.,134.,len(shops))-155.*frontier
                    options=(5,6)
                ranked=np.argsort(np.where(eligible,rating,np.inf))
                for j in ranked[:52]:
                    if not eligible[j] or not np.isfinite(rating[j]):break
                    if book_stop(i,j,pattern,options):break
    rounds(book,slots,busy,out)
    visitors(book,shops,busy,out)
    for person in owners:person.legs.sort(key=lambda row:(row.days,row.begin))
    print('occasional errands',stats,'stores',len(served),ways,flush=True)
    audit(book)

def appointments(book,slots,out):
    # Keep prior commerce and harbour routes intact, including their draws
    # from the scheduler's RNG. These are the last reservations of the week.
    places=[s for s in slots if s.door.job in APPOINTMENTS]
    visitors(book,places,occupied(book),out,True)
    audit(book)

def visitors(book,shops,busy,out,appointment=False):
    """Use the remaining off-duty hours of residents of the original town.

    A family with a prior engagement must finish the original drive home
    and walk indoors first. Reserve one free day at an actual destination,
    without lending any home bay or interrupting an existing appointment.
    """
    from dutybook import Driver
    from traderounds import RIM
    booked={p.legacy for p in book.old}
    pool=[]
    for d in book.city.drivers:
        if d.number in booked or d.home in book.busy or len(d.legs)>22:continue
        prior=[item for item in d.legs if item[2]&2]
        if prior and book.city.links[prior[-1][0]][1]!=d.home:continue
        free=max((row[-1] for row in prior),default=0.)
        if free>17.*3600. or not all(book.atlas.access(d.home)):continue
        pool.append((d,free))
    usable=[s for s in shops if busy[s]!=127]
    if not pool or not usable:return
    homes=[p.home for p,_ in pool]
    start=book.atlas.costs(homes,usable)
    back=book.atlas.costs(usable,homes).T
    fringe=np.isin([p.l.ward for p in usable],sorted(RIM))
    doors=np.array([hours(s,appointment) for s in usable])
    if appointment:
        limits=[APPOINTMENTS[s.door.job] for s in usable]
        radius=np.array([v[3] for v in limits])
    count=Counter()
    dest=Counter()
    report='appointments' if appointment else 'visitors'
    with (out/(report+'.tsv')).open('w') as f:
        # Begin with the tightest calendars, then allocate the longer trips.
        for i in sorted(range(len(pool)),key=lambda v:-pool[v][1]):
            d,free=pool[i]
            if d.home in book.busy:continue
            person=Driver(d.home,d.work,d.model,d.duty,d.pace,d.rota,
                          book.rng.uniform(.935,1.074),d.number)
            mask=sum(1<<((k-d.rota)%7) for k in (5,6))
            eligible=np.array([(busy[s]&mask)!=mask and dest[s]<2 for s in usable])
            early=np.maximum(doors[:,0]+.16,free/3600.+start[i]/150.+1.04)
            late=np.minimum(doors[:,1]-.32,23.32-back[i]/150.)
            eligible&=(early+1.08<late)&(start[i]>48.)&(back[i]>48.)
            if appointment:
                eligible&=np.maximum(start[i],back[i])<radius
                eligible&=np.array([v[4] is None or d.duty in v[4] for v in limits])
            if not np.any(eligible):continue
            desired=book.rng.uniform(122.,394.) if free else book.rng.uniform(244.,763.)
            rating=np.abs((start[i]+back[i])*.5-desired)-fringe*172.
            rating+=book.rng.uniform(.0,138.,len(usable))
            rating+=np.array([count[s.l.ward]*8. for s in usable])
            for j in np.argsort(np.where(eligible,rating,np.inf))[:33]:
                if not eligible[j]:break
                shop=usable[j]
                slots=[k for k in (5,6) if not busy[shop]&(1<<((k-d.rota)%7))]
                phase=int(book.rng.choice(slots))
                visit=day_trip(book,person,(),shop,1<<phase,free,appointment)
                if not visit:continue
                date=(phase-d.rota)%7
                assert person.legs[0].begin>free+.9*3600.
                busy[shop]|=1<<date
                count[shop.l.ward]+=1
                dest[shop]+=1
                book.old.append(person)
                book.busy.update((person.home,shop))
                arrive,leave=visit
                print(d.number,d.home,round(free,3),date,shop.l.ward,shop.door.key,shop.door.job,
                      *np.round([person.legs[0].begin,arrive,leave,person.legs[-1].end],2),
                      *doors[j],sep='\t',file=f)
                break
    book.old.sort(key=lambda person:person.legacy)
    print('city days off',report,sum(count.values()),'of',len(pool),'available, destinations',len(dest),
          'wards',len(count),flush=True)

def audit(book):
    # Prove that every day is a closed walk at the original home and a
    # space only serves one driver on a given date, including an off-day.
    assigned={}
    for person in book.users+book.old:
        assert 2<=len(person.legs)<=24
        for date in range(7):
            t,spot=0.,person.home
            for row in person.legs:
                if not dates(person,row)&(1<<date):continue
                assert spot==row.drive.start and t<row.begin<row.end<86400.-180.
                t=row.end
                spot=row.drive.end
                assert assigned.setdefault((spot,date),person) is person
            assert spot==person.home
    print('verified calendar',len(assigned),'occupied days')

