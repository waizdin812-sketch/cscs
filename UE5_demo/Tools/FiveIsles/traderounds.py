"""Daytime movements between a workplace and other real premises.

A baked delivery has four walks, a loading or handover interval, a trip
out and a trip back. Fit it between the employee's arrival at work and the
first scheduled departure from work, including any existing errand. Never
move an older resident's shift or reserve somebody else's private bay.
"""
from collections import Counter
from dataclasses import replace
import numpy as np
from postmarks import HOME,DEPARTMENTS
from weekplan import drive,dates,frequency

# Activity identifiers come from FLanwan::JourneyName. The driver goes to
# collect a consignment, to restock a customer, or to make a service stop.
SHOP=set(DEPARTMENTS)
KITCHEN=set('tea coffee bake grill meal noodle soup'.split())
FOOD=KITCHEN|set('supplies fresh provision dairy preserve store fish smoke'.split())
SUPPLY=set('store cargo packer post supplies provision'.split())
PARTS=set('forge repair tool tyre salvage tanks timber boats'.split())
GROWERS=set('grain fresh dairy seed garden'.split())
NIGHT=set('radio tanks supplies medical watch cargo store packer'.split())
CRAFT=set('basket loom sail sew nets kiln music camera toy tackle design pearl artist'.split())
CUSTOMERS=[
    (GROWERS,FOOD|{'seed','packer','garden','grain','floral'},9),
    ({'fish','nets','smoke'},FOOD|{'packer','nets','boats'},10),
    ({'post'},SHOP|{'office','archive','medical','store','timber','watch','sleep'},10),
    ({'medical','pharma'},{'medical','pharma'},10),
    ({'salvage','tyre','repair','boats','forge'},PARTS|{'sail','tackle','radio','oars','nets','dive'},11),
    ({'watch','radio'},{'radio','watch','medical','tanks','climb','dive','sleep'},8),
    ({'office','artist','design'},{'design','office','artist','garden','archive','kiln','music'},2),
    (SUPPLY|{'tanks','timber'},SHOP|{'office','sleep','forge','boats','nets'},10),
    (KITCHEN,GROWERS|{'fish','packer','preserve','store','provision','supplies'},15),
    (CRAFT,PARTS|SUPPLY|CRAFT,15),
    ({'sleep','soup','dive','oars','climb'},SUPPLY|{'sew','boats','tackle'},15)]

# Prioritise a district with only one arterial or few shops of its own.
# Selection is still made by travel time, using the standard road graph.
RIM={46,49,50,51,53,54,55,56,57,58,59,60,61,62,63,64}
UNITS={k:{t:why for a,b,why in reversed(CUSTOMERS) if k in a for t in b}
       for k in set.union(*(a for a,_,_ in CUSTOMERS))}

def rounds(book,slots,occupied,out):
    from dutybook import window
    shops=[v for v in slots if v.door.job not in HOME and occupied[v]!=127]
    work=[p for p in book.users if p.work.door.job in UNITS]
    if not shops or not work:return
    weights=np.array([v.l.ward in RIM for v in shops])
    orders=[p.work for p in work]
    outward=book.atlas.costs(orders,shops)
    back=book.atlas.costs(shops,orders).T
    # Warehouse, port, village and street shop hours are independent.
    early=np.array([window(q)[0] for q in shops])*3600.
    late=np.array([window(q)[1] for q in shops])*3600.
    runs=Counter()
    customers=Counter()
    dates_used=Counter()
    trips=Counter()
    rng=book.rng
    priorities=np.asarray([.4 if q.l.ward in RIM else .0 for q in orders])
    sequence=np.argsort(rng.random(len(work))-priorities,kind='stable')
    with (out/'dispatches.tsv').open('w') as log:
        for i in sequence:
            member=work[i]
            source=orders[i]
            kind=source.door.job
            margin=book.rng.uniform(.28,.56)*3600.
            # The central and outlying residents have different weekends.
            # This pass only inserts a visit into a new resident's workday.
            first=max(t.end for t in member.legs if t.days==1 and t.drive.end==source)
            last=min(t.begin for t in member.legs if t.days==1 and t.drive.start==source)
            durations=outward[i]+back[i]
            reasons=np.array([UNITS[kind].get(v.door.job,0) for v in shops])
            minimum=22. if kind in NIGHT else 53.
            allowed=(reasons!=0)&(outward[i]>minimum)&(back[i]>minimum)
            allowed&=durations<(last-first-2.*margin)/24.
            allowed&=(early+1052.<last)&(late>first+1560.)
            typical=rng.uniform(158.,567.) if kind in SUPPLY|PARTS|GROWERS else rng.uniform(82.,263.)
            preference=abs(durations-typical)+rng.uniform(.0,139.,len(shops))-148.*weights
            preference+=np.asarray([customers[q]*64. for q in shops])
            rank=np.argsort(np.where(allowed,preference,np.inf),kind='stable')
            for j in rank[:12]:
                if not allowed[j] or not np.isfinite(preference[j]):break
                target=shops[j]
                if source.court.rank==target.court.rank or member.home.court.rank==target.court.rank:continue
                free=[k for k in range(5) if not occupied[target]&(1<<((k-member.rota)%7))]
                if not free:continue
                # Upper bound in atlas travel time leaves headroom for the
                # actual driveway, boarding and walks on both sides.
                why=int(reasons[j])
                a=drive(book,member,source,target,why)
                if a.drive.length<183. or a.end+margin>=last-first:continue
                b=drive(book,member,target,source,16 if kind=='post' else 20)
                if b.drive.length<183. or not book.valid(((a.drive,a.end),(b.drive,b.end))):continue
                stay=rng.uniform(.223,.562)*3600.
                begin=max(first+margin+a.end,early[j]+.1*3600.)
                end=min(last-margin-b.end,late[j]-.1*3600.)-stay
                if end-begin<300.:continue
                received=rng.uniform(begin,end)
                leave=received+stay
                each=2 if kind in SUPPLY|PARTS|GROWERS or weights[j] else 1
                free.sort(key=lambda k:dates_used[(target.l.ward,(k-member.rota)%7)]+rng.uniform(.0,1.))
                phases=free[:each]
                week=sum(1<<k for k in phases)
                extra=replace(a,begin=received-a.end,end=received,week=week)
                member.legs.extend((extra,replace(b,begin=leave,end=leave+b.end,week=week)))
                book.busy.add(target)
                occupied[target]|=dates(member,extra)
                customers[target]+=1
                for k in phases:dates_used[target.l.ward,(k-member.rota)%7]+=1
                runs[why]+=frequency(extra)
                for sec in a.drive.runs+b.drive.runs:trips[sec.label]+=frequency(extra)
                print(member.home.key,source.key,kind,source.l.ward,target.key,target.door.job,target.l.ward,
                      why,week,round(extra.begin),round(received),round(leave),round(leave+b.end),
                      *window(target),round(a.drive.length),round(b.drive.length),file=log,sep='\t')
                break
    print('business calls',sum(customers.values()),'weekly',sum(runs.values()),'reasons',runs,
          'service stops',len(customers),'busy aisles',trips.most_common(7))
