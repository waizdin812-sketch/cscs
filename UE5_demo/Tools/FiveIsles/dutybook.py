"""One car per household slot. Visitors fit round the original working week.

Give deliveries, early starts and changing shifts different hours. A resident
living by a turn may work five wards away. A journey to town uses a real
central bay which is free that day, and includes its original walk indoors.
"""
from dataclasses import dataclass,field
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse.csgraph import dijkstra
from postmarks import HOME,DEPARTMENTS
from driveclock import through,foot
from itineraries import TOWN
from passing import Crossings
from motorgraph import chain

TRADE={
    'bake':4,'noodle':4,'tea':4,'coffee':4,'meal':4,'soup':4,'grill':4,
    'fish':6,'fresh':6,'preserve':6,'dairy':6,'smoke':6,'seed':6,
    'repair':11,'tyre':11,'forge':11,'boats':11,'timber':11,
    'pharma':5,'medical':14,'grain':9,'radio':12,'tanks':12,'watch':12,
    'nets':10,'salvage':11,'cargo':15,'store':17,'packer':15,'office':2,'post':2,
    'artist':2,'archive':2,'garden':6}
def purpose(stop):
    if stop.door.job in HOME:return 7
    return TRADE.get(stop.door.job,6)
def window(stop):
    if hasattr(stop,'hours'):return stop.hours
    return DEPARTMENTS.get(stop.door.job,(0,24))[-2:]

def vehicle(place,rng):
    k=place.door.job
    def pick(seq):return int(rng.choice(seq))
    if k in ('post','cargo','store','packer','tanks'):return 5,pick([2,5,2,7])
    if k in ('grain','garden','dairy','seed','fish','fresh','smoke'):
        return 3,pick([5,1,6,2,6])
    if k in ('medical','pharma'):return 8,pick([4,0,7,1])
    if k in ('office','archive','artist'):return 0,pick([0,1,4,7])
    if k in ('watch','radio'):return 7,pick([5,4,0,1])
    if k in ('forge','boats','timber','nets','repair','tyre','salvage'):
        return 1,pick([2,5,4,1])
    return 4,pick([0,1,2,4,7,5])

@dataclass
class Driver:
    home:object
    work:object
    model:int
    duty:int
    pace:float
    rota:int
    cruise:float
    legacy:int=-1
    legs:list=field(default_factory=list)

@dataclass
class Shift:
    days:int
    begin:float
    end:float
    drive:object
    week:int=0

def leisure(city):
    rooms=defaultdict(list)
    houses={q.home for q in city.drivers}
    appointments={}
    for old in city.drivers:
        for t,action,days,start,finish in old.legs:
            a,b,_=city.links[t]
            rooms[a].append((old.number,-1,days))
            rooms[b].append((old.number,action,days))
            if action:appointments[b]=action
    for key,row in rooms.items():
        if key in houses or any(s&2 for _,_,s in row):continue
        if len({z for z,_,_ in row})!=1:continue
        owner=city.drivers[row[0][0]]
        # An office visitor drops off work, a station visitor picks
        # somebody up. Do not assign a second person to an employee's desk.
        activity=appointments.get(key,6)
        if activity in (1,12,22):activity=2
        if activity in (3,13,16,21):activity=18
        if activity in (19,20,23):activity=6 if activity!=23 else 4
        yield key,owner.rota,activity

def compatible(city,driver):
    return not any(row[2]&2 for row in driver.legs)

class Book:
    def __init__(self,atlas,rng,log):
        self.atlas=atlas
        self.crossings=Crossings(atlas)
        self.city=atlas.net.city
        self.rng=rng
        self.users=[]
        self.old=[]
        self.log=log
        self.tracks=Counter()
        self.rejected=Counter()
        self.busy=set()

    def timed(self,owner,demands,across=None):
        parts=[]
        start=owner.home
        for desk,why in demands+[(owner.home,0)]:
            if across is None:lines=self.atlas.route(start,desk)
            else:
                first,last=across
                lines=self.atlas.across(start,desk,first,last)
                across=(last,first)
            drive=through(self.crossings.choose(lines,owner),self.city,start,desk,why,owner.cruise)
            seconds=(foot(start,self.city)+foot(desk,self.city))/owner.pace+4.6+drive.duration
            parts.append((drive,seconds*24.))
            start=desk
        return parts

    def bounds(self,drive):
        if drive.bend>.343:return 'turn'
        if drive.kink>28.:return 'steering'
        if drive.steep>.24:return 'slope'
        if drive.duration>=2200.:return 'time'
        # A route can be topologically valid yet visit the next island
        # just to reach a parking bay on the far side of the same street.
        # Never allocate such a drive. A short approach on the return
        # side of the terminal square is local access, not another span.
        seen={}
        for run in drive.runs:
            key=run.label
            if key not in self.atlas.lanes and key not in ('S1+','S1-','G2+','G2-'):continue
            other=key[:-1]+('+' if key[-1]=='-' else '-')
            if other in seen:
                if key[:-1] in ('S1','G2','viaduct'):return 'crossing'
                if min(run.distance,seen[other].distance)>112.:return 'out-and-back'
            if key in seen and key[:-1] in ('S1','G2','viaduct'):return 'loop'
            seen[key]=run
        return ''

    def valid(self,parts):
        for leg,world in parts:
            issue=self.bounds(leg)
            if issue:
                self.rejected[issue]+=1
                print(issue,leg.start if isinstance(leg.start,int) else leg.start.key,
                      leg.end if isinstance(leg.end,int) else leg.end.key,
                      round(leg.bend,3),round(leg.steep,3),round(leg.kink,2),
                      ' '.join(r.label for r in leg.runs),file=self.log,sep='\t')
                return False
        return True

    def trip(self,owner,desk,activity,days,shift=False,across=None):
        # Place the return in daylight unless visiting a shift post.
        parts=self.timed(owner,[(desk,activity)],across)
        if not self.valid(parts):return False
        (out,a),(back,b)=parts
        a/=3600.;b/=3600.
        rng=self.rng
        shop=window(desk) if not isinstance(desk,int) else (7,21)
        evening=not isinstance(desk,int) and desk.door.job in ('radio','watch','supplies','cargo','tanks','medical','packer','store')
        if isinstance(desk,int) and activity in (2,18,15):shop=(6,22)
        if not shift and activity==7:shop=(8,22)
        # Leave at least a quarter game hour on either side of midnight.
        if shift:
            duty=owner.duty
            wait=rng.uniform(2.74,5.1) if duty in (3,5) else rng.uniform(5.52,8.4)
            first=shop[0]-.23
            if first<.1 or evening:
                first=.24 if evening else 5.74
            earliest=max(first,a+.22)
            latest=min(shop[1]+.16,23.78-b)
            wait=min(wait,latest-earliest-.21)
            if wait<1.36:return False
            # Technical teams start before opening. The relief, supply
            # and night crews come later. No global rush-hour reset.
            u=rng.uniform()
            if evening:ratio=(.95+.05*u if u>.64 else .041*u if u<.36 else u)
            elif duty in (3,5,7):ratio=u
            elif duty==0:ratio=.38*u
            else:ratio=u if rng.random()<.48 else .4*u
        else:
            wait=rng.uniform(.51,1.41) if activity!=7 else rng.uniform(1.58,4.38)
            earliest=max(a+.24,shop[0]+.09)
            latest=min(23.76-b,shop[1]-.1)
            wait=min(wait,latest-earliest-.15)
            if wait<.36:return False
            # Day trips include breakfast, lunch, shopping and dinner.
            ratio=rng.uniform()
            if activity==4:
                target=rng.choice([8.15,12.44,18.35])+rng.uniform(-.75,.75)
                ratio=float(np.clip((target-earliest)/(latest-earliest-wait),.05,.95))
        arrive=earliest+(latest-wait-earliest)*ratio
        owner.legs.extend((Shift(days,(arrive-a)*3600.,arrive*3600.,out),
                           Shift(days,(arrive+wait)*3600.,(arrive+wait+b)*3600.,back)))
        for trip,_ in parts:
            for sec in trip.runs:self.tracks[sec.label]+=5*int(days&1!=0)+2*int(days&2!=0)
        self.busy.add(desk)
        self.busy.add(owner.home)
        return True

    def pairing(self,starts,goals,typical,allow=None,extra=None):
        outgoing=self.atlas.costs(starts,goals)
        returning=self.atlas.costs(goals,starts).T
        mean=(outgoing+returning)*.5
        choice=np.abs(mean-typical[:,None])+self.rng.uniform(0.,87.,size=mean.shape)
        if extra is not None:choice+=extra
        blocked=~np.isfinite(mean)|(mean>1130.)|(np.minimum(outgoing,returning)<80.)
        if allow is not None:blocked|=~allow
        choice[blocked]=1.e6
        if starts and not isinstance(starts[0],int) and goals and not isinstance(goals[0],int):
            from regionaljobs import regional
            regional(self.atlas,starts,goals,outgoing,returning,choice)
        if self.city.classic and starts and goals and isinstance(starts[0],int)!=isinstance(goals[0],int):
            # Many of the matching-numbered Classic kerbs cannot accept a
            # long vehicle. Give each accessible ward a first choice among
            # the legal pairs before bidding for a second stop in town.
            visiting=isinstance(starts[0],int)
            shores=goals if visiting else starts
            bids=choice.T if visiting else choice
            wards=np.array([s.l.ward for s in shores])
            towns=np.unique(wards)
            quotes=np.asarray([bids[wards==w].min(0) for w in towns])
            for row,column in zip(*linear_sum_assignment(quotes)):
                if quotes[row,column]>=1.e6:continue
                options=np.flatnonzero(wards==towns[row])
                i=options[bids[options,column].argmin()]
                bids[i,column]-=2400.
        a,b=linear_sum_assignment(choice)
        return [(i,j) for i,j in zip(a,b) if choice[i,j]<1.e6],choice

    def neighbours(self,owners,stops,limit=None):
        # The original payroll does not use the flyover. Match a household
        # to an open destination on the other bank on its two free days.
        # Compare the actual access times with the existing street route.
        people=[p for p in owners if p.home not in self.busy]
        available=[s for s in stops if s[0] not in self.busy]
        if not available or not people:return
        homes=[p.home for p in people]
        targets=[s[0] for s in available]
        net=self.atlas.net
        def local(reverse):
            best=np.full((len(people),len(targets)),np.inf)
            graph=net.gt if reverse else net.graph
            outgoing,arriving=(net.tobay,net.frombay) if reverse else (net.frombay,net.tobay)
            data=[(j,q[0],chain(q[1])[-1]) for j,v in enumerate(targets) for q in arriving[v]]
            ranks,indices,dist=map(np.array,zip(*data))
            for i,key in enumerate(homes):
                paths=outgoing[key]
                source=[p[0] for p in paths]
                cost=dijkstra(graph,indices=source,min_only=True)
                entry=min(chain(q[1])[-1] for q in paths)
                np.minimum.at(best[i],ranks,(entry+cost[indices]+dist)/TOWN+10.)
            return best
        def leg(places,port,enter):
            pin=self.atlas.numbers[port,1 if enter else -1]
            row=[self.atlas.access(k)[0 if enter else 1].get(pin) for k in places]
            return np.array([p.cost if p else np.inf for p in row])
        def via(source,dest,a,b):
            l=self.atlas.numbers[a,1]
            r=self.atlas.numbers[b,-1]
            return leg(source,a,True)[:,None]+self.atlas.age[l,r]+leg(dest,b,False)[None,:]
        direct=local(False)+local(True)
        same=np.equal.outer([p.rota for p in people],[v[1] for v in available])
        west,east='S1west','S1east'
        costs=[]
        x0=np.array([self.city.stops[k].p[:2] for k in homes])
        x1=np.array([self.city.stops[k].p[:2] for k in targets])
        radius=np.linalg.norm(x0[:,None]-x1[None,:],axis=-1)
        for a,b in [(west,east),(east,west)]:
            forward=via(homes,targets,a,b)
            back=via(targets,homes,b,a).T
            full=forward+back
            # Rule out a drive to the bridge and back to the same block.
            usable=(radius>690.)&(np.maximum(forward,back)<682.)&(full<direct*1.12+27.)&same
            usable&=np.not_equal.outer([p.work for p in people],targets)
            scores=np.full(full.shape,1.e6)
            scores[usable]=full[usable]+.22*abs(forward[usable]-back[usable])
            costs.append(scores)
        rank=np.minimum(*costs)+self.rng.uniform(0.,33.,size=same.shape)
        before=len(self.old)
        allocated=Counter()
        def excursion(i,j):
            person=people[i]
            if limit is not None and allocated[person.rota]>=limit:return
            k,rota,reason=available[j]
            if rank[i,j]>=1.e6 or person.home in self.busy or k in self.busy:return
            ports=(west,east) if costs[0][i,j]<=costs[1][i,j] else (east,west)
            if self.trip(person,k,reason,2,across=ports):
                self.old.append(person)
                allocated[person.rota]+=1
        for i,j in zip(*linear_sum_assignment(rank)):excursion(i,j)
        for i,person in enumerate(people):
            if person.home not in self.busy:
                for j in np.argsort(rank[i])[:12]:excursion(i,j)
        print('visits across town',len(self.old)-before,len(people),int((rank<1.e6).sum()),dict(allocated),flush=True)

    def build(self,slots):
        occupied=[]
        for i in slots:
            if i.door.job in HOME:occupied.append(i)
        rng=self.rng
        rng.shuffle(occupied)
        reserve=max(21,len(occupied)//13)
        priority=lambda p: p.l.ward in (62,64) and getattr(p,'parallel',False)
        occupied.sort(key=priority)
        # A single-sided residential space facing away from the sole
        # access to a long strait should not oblige its owner to cross it
        # twice. Give these homes to households without a motor commute.
        def constrained(place):
            if not getattr(place,'parallel',False):return False
            lane=next(iter(place.lanes.values()))
            return (lane.source=='viaduct' or
                    (lane.source in ('61_62','63_64') and place.l.ward in (61,63)))
        # Keep the relative order elsewhere, including the terminal towns.
        occupied.sort(key=lambda s:not constrained(s))
        selected=sorted(occupied[reserve:],key=lambda s:s.number)
        work=[s for s in slots if s.door.job not in HOME]
        # Start and end have their own park. Only a bay with another
        # approach is eligible for a later trip, even in the same yard.
        desired=rng.uniform(208.,796.,len(selected))
        jobs,rank=self.pairing(selected,work,desired)
        missing=[]
        def employ(i,j):
            home=selected[i];shop=work[j]
            if shop in self.busy or home.court.rank==shop.court.rank:return False
            duty,model=vehicle(shop,rng)
            member=Driver(home,shop,model,duty,rng.uniform(1.16,1.54),int(rng.integers(7)),rng.uniform(.904,1.102))
            if not self.trip(member,shop,12 if duty==7 else 1,1,True):return False
            self.users.append(member)
            return True
        for i,j in jobs:
            if not employ(i,j):missing.append(i)
        for i in missing:
            for j in np.argsort(rank[i])[:64]:
                if rank[i,j]>=1.e6:break
                if employ(i,j):break
        self.users.sort(key=lambda p:p.home.number)
        print('employed',len(self.users),Counter(d.duty for d in self.users),'failures',self.rejected,flush=True)

        # A few non-home spaces are a clerk's work bay during the week
        # and serve an out-of-town visitor on the two days the clerk is off.
        available=[(k,rota,action) for k,rota,action in leisure(self.city)
                   if all(self.atlas.access(k))]
        owners=[d for d in self.city.drivers if compatible(self.city,d) and all(self.atlas.access(d.home))]
        if self.city.classic:
            # Reserve a few real errands on opposite sides of the S1
            # flyover for each rota. Keep most bays for island arrivals.
            local=[Driver(d.home,d.work,d.model,d.duty,d.pace,d.rota,rng.uniform(.941,1.071),d.number)
                   for d in owners]
            self.neighbours(local,available,limit=5)
            available=[a for a in available if a[0] not in self.busy]
            owners=[d for d in owners if d.home not in self.busy]
        wants=[d for d in self.users]
        stops=[k for k,_,_ in available]
        same=np.equal.outer([p.rota for p in wants],[v[1] for v in available])
        target=rng.uniform(336.,928.,len(wants))
        if available and wants:
            request,cityrank=self.pairing([p.home for p in wants],stops,target,same)
            def downtown(i,j):
                k,rota,action=available[j]
                if k in self.busy:return False
                return self.trip(wants[i],k,action,2)
            for i,j in request:downtown(i,j)
            for i,p in enumerate(wants):
                if len(p.legs)>2:continue
                for j in np.argsort(cityrank[i])[:16]:
                    if cityrank[i,j]>=1.e6:break
                    if downtown(i,j):break
        print('to town',sum(len(p.legs)>2 for p in wants),len(available),'failures',self.rejected,flush=True)

        # Preserve all old runs, including weekends already in use. Use
        # the centre's unused rest days for a shore trip with a real purpose.
        stores=[s for s in slots if s not in self.busy]
        wants=[Driver(d.home,d.work,d.model,d.duty,d.pace,d.rota,rng.uniform(.941,1.071),d.number) for d in owners]
        rng.shuffle(wants)
        target=rng.uniform(270.,916.,len(wants))
        request,guests=self.pairing([p.home for p in wants],stores,target)
        def visit(i,j):
            p=wants[i];place=stores[j]
            if p.home in self.busy or place in self.busy:return False
            if not self.trip(p,place,purpose(place),2):return False
            self.old.append(p);return True
        for i,j in request:visit(i,j)
        for j,s in enumerate(stores):
            if s in self.busy:continue
            for i in np.argsort(guests[:,j])[:21]:
                if guests[i,j]>=1.e6:break
                if visit(i,j):break
        self.neighbours(wants,available)
        self.old.sort(key=lambda p:p.legacy)
        for p in self.users:
            p.legs.sort(key=lambda row:(row.days,row.begin))
        print('from town',len(self.old),'departures',sum(len(p.legs) for p in self.users+self.old),
              'used bays',sum(s in self.busy for s in slots),'failures',self.rejected,flush=True)

