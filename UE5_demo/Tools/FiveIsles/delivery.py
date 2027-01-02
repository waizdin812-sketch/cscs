"""Calls at harbour desks, hill depots and the entrances to side markets.

A real work break is needed at both ends. The garage, appointments and
rota of the original city residents are immutable. Every supplementary
stop reserves its own bay for a calendar day, including the walk in both
directions. Only workplaces that can reasonably supply the call qualify.
"""
from collections import Counter,defaultdict
from dataclasses import replace
import numpy as np
from weekplan import drive,dates,audit
from feeders import PIERS

SUPPLIERS={'cargo','store','packer','supplies','provision','post'}
FOOD={'fish','fresh','smoke','dairy','grain','preserve','garden'}
SERVICE={'repair','tyre','forge','boats','nets','tanks','timber','tool','salvage','radio'}
SECURITY={'radio','medical','watch','pharma'}
TRANSFER={'sleep','office','post','camera','artist','tour','dive'}
CAR=0
ESTATE=1
CAB=3
COMPACT=4

def dispatch(job,driver,rank):
    """Activity numbers belong to the common resident journey display."""
    trade=driver.work.door.job
    if job in PIERS:
        if rank<3 and trade in TRANSFER and driver.model in (CAR,ESTATE,CAB,COMPACT):
            return 12,CAB  # report for a shift at a waterfront cab rank
        if trade in SUPPLIERS:return 15,None
        if trade in SERVICE:return 11,None
        if trade in FOOD:return 9,None
        if trade in SECURITY:return 8,None
    if job in ('ice','adit'):
        if trade in SECURITY:return 8,None
        if trade in SERVICE:return 11,None
    if job in ('tideline','arches'):
        if trade in SECURITY|SUPPLIERS:return 10,None
        if trade in SERVICE:return 11,None
        if trade in FOOD:return 9,None
    if job in ('ridge','logyard','salt','silver'):
        if trade in SERVICE:return 11,None
        if trade in SUPPLIERS:return 10,None
        if trade in SECURITY:return 8,None
    if job in ('paddle','exchange'):
        if trade in FOOD:return 9,None
        if trade in SUPPLIERS:return 10,None
        if trade in SERVICE:return 11,None
        if trade in {'sew','pearl','sail','artist','design','camera','music','toy','craft','tackle'}:return 15,None
    return None,None

def gaps(person,date):
    """Travel, handling and unloading must all fit in one visit at work."""
    prior=None
    for row in person.legs:
        if dates(person,row)&(1<<date):
            if prior and prior.drive.end==row.drive.start==person.work:
                yield prior.end,row.begin
            prior=row

def calls(book,stops,out):
    people=book.users
    workplaces=[q.work for q in people]
    arrive=book.atlas.costs(workplaces,stops)
    depart=book.atlas.costs(stops,workplaces).T
    minutes=arrive+depart
    # Work in a separate stream so that a new delivery cannot move
    # someone's home or change which days they visit their family.
    rng=np.random.default_rng(184203)
    available={(date,i):tuple(gaps(q,date)) for date in range(7) for i,q in enumerate(people)}
    assigned=set()
    counts=Counter()
    calls_by_vehicle=defaultdict(list)
    home_ward=Counter()
    def add(i,j,date,reason,model):
        person,target=people[i],stops[j]
        busy=available[date,i]
        if not busy:return False
        first,last=target.hours
        use=(reason==12)
        if use and person.model not in (CAR,ESTATE,CAB,COMPACT):return False
        # Two loading/duty breaks, including time to leave and return to
        # the original workplace. Require a full walk to the destination.
        handle=rng.uniform(.6,1.38) if use else rng.uniform(.23,.68)
        stay=handle*3600.
        turnaround=rng.uniform(.16,.29)*3600.
        if all(b-a<minutes[i,j]*24.+stay+2.*turnaround for a,b in busy):return False
        a=drive(book,person,person.work,target,reason)
        b=drive(book,person,target,person.work,20)
        if min(a.drive.length,b.drive.length)<202.:return False
        if not book.valid(((a.drive,a.end),(b.drive,b.end))):return False
        for opened,closed in sorted(busy,key=lambda q:q[0]-q[1]):
            lo=max(first*3600.+130.,opened+turnaround+a.end)
            hi=min(last*3600.-130.,closed-turnaround-b.end)-stay
            if hi<lo:continue
            received=rng.uniform(lo,hi)
            leave=received+stay
            week=1<<((date+person.rota)%7)
            if week>16:continue
            pair=(replace(a,begin=received-a.end,end=received,week=week),
                  replace(b,begin=leave,end=leave+b.end,week=week))
            if model is not None:person.model=model
            person.legs.extend(pair)
            person.legs.sort(key=lambda q:(q.days,q.begin))
            book.busy.add(target)
            counts[target.route]+=1
            calls_by_vehicle[person.model].append(target.route)
            home_ward[target.route,person.home.l.ward]+=1
            assigned.add(i)
            print(target.route,date,person.home.key,person.work.key,person.work.door.job,person.model,
                  target.key,target.door.key,reason,round(a.drive.length),round(b.drive.length),
                  *[round(q,2) for q in (opened,pair[0].begin,received,leave,pair[1].end,closed)],
                  file=log,sep='\t')
            return True
        return False
    with (out/'sidecalls.tsv').open('w') as log:
        # Give the least connected settlements first choice. Each of
        # their calls goes to a different employee, usually another ward.
        order=np.argsort(np.sum(minutes<623.,axis=0),kind='stable')
        days=rng.permutation(7)
        for turn,date in enumerate(days):
            for j in order:
                place=stops[j]
                # Four successive calls at an isolated emergency cabinet
                # would be implausible. Inspect those every other day.
                if place.route in ('ice','adit') and (date+j)%2:continue
                options=[]
                for i in np.flatnonzero(minutes[:,j]<1320.):
                    q=people[i]
                    if i in assigned or len(q.legs)>22:continue
                    reason,model=dispatch(place.route,q,turn)
                    if reason is None:continue
                    w=q.home.l.ward
                    score=abs(minutes[i,j]-rng.uniform(155.,524.))+.14*minutes[i,j]
                    score+=159.*home_ward[place.route,w]
                    if model==CAB:score-=900.
                    options.append((score,i,reason,model))
                for score,i,reason,model in sorted(options):
                    if add(i,j,date,reason,model):break
    missing={s.route for s in stops}-counts.keys()
    if missing:raise ValueError(('no suitable appointment',sorted(missing)))
    print('side streets',sum(counts.values()),dict(counts),
          'cars',Counter({k:len(v) for k,v in calls_by_vehicle.items()}))
    audit(book)

