"""Create households, a contract or errand, and return journeys on the same car.

Only buildings with entrances are serviced. 244..2306 are map labels in
the legacy atlas. They do not become physical stores by being destinations.
"""
from dataclasses import dataclass,field as member
from collections import defaultdict,Counter
import random,math,numpy as np
from roadway import table
from wheelpaths import arc,Routes

REASONS=('回家','上班','交图','送客','用餐','买药','采购','探亲','巡查','农货交割','商铺补货','修理取件','换班','接客','到诊','装货','回车站','入库','接人','市场出摊','回店','送站','交班','买早餐')
BODIES=('三厢轿车','旅行车','厢式货车','出租车','两厢车','皮卡','冷藏车','七座车')
PROFESSIONS=('职员','技工','采购者','种植户','市集商户','配送员','客运司机','夜班职员','照护者')
@dataclass(eq=False)
class Place:
    code:int
    zone:str
    title:str
    use:str
    town:int
    bays:list
    xyz:np.ndarray
    household:list=member(default_factory=list)
    order:list=member(default_factory=list)
    out:int=0
    into:int=0

@dataclass(eq=False)
class Stop:
    place:Place
    bay:object
    approach:np.ndarray
    index:int=-1
    def time(self,pace):
        return arc(self.approach)[-1]/pace
    def code(self):
        return self.place.code

@dataclass(eq=False)
class Run:
    a:Stop
    b:Stop
    drive:object
    action:int
    start:float
    days:int
    def duration(self,pace):
        return (self.a.time(pace)+self.drive.seconds()+self.b.time(pace)+4.6)*24

@dataclass(eq=False)
class Owner:
    occupation:int
    vehicle:int
    desk:int
    flat:int
    mask:int
    pace:float
    home:Stop
    destination:Stop
    runs:list=member(default_factory=list)
    def leg(self,ab,drive,purpose,start,days=3):
        a,b=ab
        run=Run(a,b,drive,purpose,start,days)
        assert drive.a==a.bay.id and drive.b==b.bay.id
        self.runs.append(run)
        return start+run.duration(self.pace)

def use(code,name,road):
    if code>=10001:return road.villages[code-10001]['type']
    if code>=2307:
        role=next(x for x in road.boroughs if int(x['door'])==code)['type']
        return dict(flat='home',post='office',station='office',kitchen='diner',garage='repair',bar='diner').get(role,'shop')
    if '旧宅' in name or '遗址' in name or '无铭' in name:return 'skip'
    if 37<=code<=42 or 46<=code<=48 or code==241:return 'clinic'
    if 188<=code<=201 or code==134:return 'depot'
    if code in (143,144,145,146,202,203,204):return 'terminal'
    if code in (17,149,243):return 'lodge'
    if code==239:return 'post'
    if any(t in name for t in ('花园','公寓','排屋','公馆','阁楼','白桦小筑','山庄','山舍','望海阁')):return 'home'
    if any(t in name for t in ('面包','熟食','餐馆','咖啡','酒馆')):return 'diner'
    if '药房' in name:return 'pharmacy'
    if any(t in name for t in ('工坊','工作室','钟表')):return 'repair'
    if any(t in name for t in ('商场','商城','中心商','店','花店','书店','商廊','影城','补给')):return 'shop'
    if code in (44,39,240) or code<=16 or code==148:return 'office'
    return 'public'

class Dispatch:
    def __init__(self,book):
        self.book=book
        self.road=road=book.road
        self.routes=Routes(book)
        self.rng=random.Random(132511)
        self.owners=[]
        self.by_kind=defaultdict(list)
        self.stops=[]
        self.places={}
        self.issues=Counter()
        self.progress=Counter()
        self.home_records=table(road.fit,'tenants')
        self.staff=table(road.fit,'roster')
        self.neighbours={}
        for k,(name,p) in road.places.items():
            if 243<k<2307:continue
            kind=use(k,name,road)
            if kind=='skip':continue
            town=int(road.villages[k-10001]['town']) if k>=10001 else 0
            zone=table(road.fit,'villages')[town-1]['地名'] if town else name[:2]
            available=[b for b in book.available(k) if book.net.count[b.group]>120]
            self.places[k]=Place(k,zone,name,kind,town,available,p)
        for i,row in enumerate(self.home_records):
            k=int(row['door'])
            if k not in self.places:continue
            self.places[k].household.append(i)
            if self.places[k].use=='public':self.places[k].use='home'
        for i,row in enumerate(self.staff):
            k=int(row['door'])
            if k in self.places:self.places[k].order.append(i)
        for p in self.places.values():
            if p.bays:
                self.by_kind[p.use].append(p)
                if p.order:self.by_kind['employer'].append(p)
                if p.household and p.use!='home':self.by_kind['home'].append(p)
        self.taken=book.taken
        self.used_desks=set()
        self.used_flats=set()
        self.draw={}
        print('stops by role',[(k,len(v)) for k,v in self.by_kind.items()])
    def pool(self,*kinds):
        return list(dict.fromkeys(p for kind in kinds for p in self.by_kind[kind]))
    def walk(self,bay,door):
        path=self.book.walk(bay,door)
        if path is not None and hasattr(self.book,'entrances'):
            path=self.book.entrances.approach(path,door)
        if path is not None and arc(path)[-1]<189.8:return path
    def choices(self,p,options,distance,group=None):
        # Weight by travel impedance, available job capacity and the
        # difference between local shopping and a regional journey.
        if not options:return []
        key=p.code,tuple(q.code for q in options)
        if key not in self.neighbours:
            d=np.linalg.norm(np.array([q.xyz[:2] for q in options])-p.xyz[:2],axis=1)
            self.neighbours[key]=[(q,s) for q,s in zip(options,d) if 71.<s<1870.]
        def cost(q,s):
            fav=min(12,len(q.order)) if q.order else 0
            priority=1. if q.into or q.out else .613
            if q.household:priority*=.86
            if p.town and q.town==p.town:priority*=1.31
            return (abs(s-distance)*.642+s*.226+125.)*(.671+self.rng.random()*.824)*priority*(1.+q.into/(4+fav))
        values=[]
        for q,s in self.neighbours[key]:
            if group is not None and not any(b.group==group and b.id not in self.taken for b in q.bays):continue
            values.append((cost(q,s),q.code,q))
        values.sort()
        return [v[2] for v in values]
    def parking(self,p,limit=3,group=None,ban=()):
        yielded=0
        for b in p.bays:
            if b.id in self.taken or b.id in ban or (group is not None and b.group!=group):continue
            path=self.walk(b,p.code)
            if path is None:continue
            yield Stop(p,b,path)
            yielded+=1
            if yielded==limit:return
    def match(self,pool,q,as_destination,distance):
        for s in self.parking(q,3):
            candidates=self.choices(q,pool,distance,s.bay.group)
            weights,_=self.routes.tree(s.bay.node)
            for t in candidates[:19]:
                # A desk is allocated once. Keep reception staffed and
                # avoid using a pharmacy or a bedroom as a loading dock.
                if as_destination and t.town and t.out>=1:continue
                if as_destination and not t.town and t.out>=max(3,len(t.household)):continue
                bays=[b for b in t.bays if b.id not in self.taken and b.group==s.bay.group and
                      84.<weights[b.node]<2390.]
                for b in bays[:1]+bays[5:6]+bays[14:15]:
                    pair=self.routes.pair(s.bay,b)
                    if pair is None:continue
                    path=self.walk(b,t.code)
                    if path is None:continue
                    other=Stop(t,b,path)
                    if as_destination:return other,s,pair[::-1]
                    return s,other,pair
        self.issues['unmatched',q.use]+=1
    def via(self,a,b,pool,limit=6,blocked=()):
        # A third stop is only selected when a direct connection exists
        # from the previous bay and onward to the next one.
        for p in self.choices(a.place,pool,382,a.bay.group)[:limit]:
            if p.code in (a.code(),b.code()):continue
            for c in self.parking(p,1,a.bay.group,(a.bay.id,b.bay.id,*blocked)):
                there=self.routes.get(a.bay,c.bay)
                if there is None:continue
                back=self.routes.get(c.bay,b.bay)
                if back is not None:return c,there,back
    def commit(self,owner):
        days=3
        # Every workday and day-off program must end where the car and
        # resident started. Midnight and save reload cannot splice trips.
        for day in (1,2):
            location=owner.home
            end=-1
            for r in owner.runs:
                if not r.days&day:continue
                assert location is r.a and r.start>end
                location=r.b
                end=r.start+r.duration(owner.pace)
            assert location is owner.home
            if end>86130.:
                self.issues['late']+=1
                return False
        for s in dict.fromkeys([owner.home]+[r.b for r in owner.runs]):
            assert s.bay.id not in self.taken
            self.stops.append(s)
            s.index=len(self.stops)-1
            self.taken.add(s.bay.id)
            if s is owner.home:s.place.out+=1
            else:s.place.into+=1
        self.owners.append(owner)
        if owner.desk>=0:self.used_desks.add(owner.desk)
        if owner.flat>=0:self.used_flats.add(owner.flat)
        self.progress[PROFESSIONS[owner.occupation]]+=1
        return True
    def new(self,h,d,job,vehicle,order=-1):
        rooms=[k for k in h.place.household if k not in self.used_flats]
        return Owner(job,vehicle,order,self.rng.choice(rooms) if rooms else -1,self.rng.randrange(7),
                     self.rng.uniform(1.225,1.546),h,d)
    def typical(self,h,d,pair,job=0,order=-1):
        rng=self.rng
        body=rng.choice([0,0,1,4,4,7] if job!=1 else [1,2,5,4])
        o=self.new(h,d,job,body,order)
        # First and last opening tasks have different shifts from desk work.
        shift=int(self.staff[order]['shift']) if order>=0 else 0
        if job==7:
            start=(.27+rng.random()*3.21)*3600
        else:
            start=(6.51 if shift==1 else 7.21 if job==0 else 6.39)*3600+rng.triangular(0.,4240.,1960.)
        there,back=pair
        arrive=o.leg((h,d),there,12 if job==7 else 1,start,1)
        close=max(arrive+3.7*3600.,(10.3 if job==7 else 16.03 if shift==1 else 16.71)*3600+rng.triangular(0,6390,3390))
        extra=rng.random()
        activity=self.via(d,d,self.pool('diner','market','shop'),blocked=(h.bay.id,)) if extra<.469 and arrive<39960 and job!=7 else None
        if activity:
            e,one,two=activity
            t=o.leg((d,e),one,4 if e.place.use=='diner' else 6,11.34*3600+rng.uniform(0,3600),1)
            t=o.leg((e,d),two,1,t+rng.uniform(490,2045),1)
            close=max(close,t+480)
        if activity is None and extra<.648:
            trip=self.via(d,h,self.pool('shop','market','diner','pharmacy','clinic','home'))
            if trip:
                e,one,two=trip
                event=dict(diner=4,clinic=14,pharmacy=5,home=7).get(e.place.use,6)
                t=o.leg((d,e),one,event,close,1)
                o.leg((e,h),two,0,t+rng.uniform(770,1940),1)
            else:o.leg((d,h),back,0,close,1)
        else:o.leg((d,h),back,0,close,1)
        if rng.random()<.53:
            # Rest days use a local destination and a later start.
            trip=self.via(h,h,self.pool('diner','shop','public','home','market'),blocked=tuple(r.b.bay.id for r in o.runs))
            if trip:
                e,one,two=trip
                t=o.leg((h,e),one,dict(diner=4,home=7,public=7).get(e.place.use,6),rng.uniform(9.,15.)*3600,2)
                o.leg((e,h),two,0,t+rng.uniform(960,5200),2)
        return self.commit(o)

    def errands(self,a,b,pair,job):
        """An out-and-back shopping visit, appointment or evening meal."""
        rng=self.rng
        use=b.place.use
        action=dict(diner=4,lodge=7,clinic=14,pharmacy=5,home=7,terminal=18,
                    repair=11,office=2,public=7).get(use,6)
        dawn=False
        if action==4:
            slot=rng.randrange(8)
            dawn=slot==0
            at=(6.52 if dawn else 10.86 if slot<5 else 16.76)*3600+rng.triangular(0,4690,1800)
            if dawn:action=23
        elif action==14:at=rng.uniform(7.15,15.36)*3600
        elif action==18:at=rng.uniform(5.28,19.31)*3600
        else:at=rng.choice([8.1,9.88,12.2,15.81,17.03])*3600+rng.uniform(0,5840.)
        o=self.new(a,b,job,rng.choice([0,1,1,4,4,5,7,7]))
        t=o.leg((a,b),pair[0],action,at,3 if job==8 else 2 if rng.random()<.13 else 3)
        end=t+rng.triangular(641,4080,1760)
        if action==7:end+=2080
        if action in (18,23):end=t+rng.uniform(335,895)
        o.leg((b,a),pair[1],0,end,o.runs[0].days)
        return self.commit(o)
    def carrier(self,a,b,pair,job):
        """Early farm delivery, restocking shuttle, or scheduled hire service."""
        rng=self.rng
        taxi=job==6
        farm=job==3
        body=3 if taxi else rng.choice([5,5,2,6]) if farm else rng.choice([5,2,6,2,6])
        o=self.new(a,b,job,body)
        # Terminals are duty depots for late/early runs. A farm sends
        # produce to the market at opening, then returns for a second load.
        at=((.143 if rng.random()<.22 else 5.347 if rng.random()<.64 else 10.168) if taxi else 4.71 if farm else 5.218)*3600+rng.uniform(0.,4898.)
        rounds=rng.randint(5,7) if taxi else rng.randint(1,2) if farm else rng.randint(3,5)
        delay=283 if taxi else 920 if farm else 510
        pool=self.pool('lodge','terminal','clinic','employer','public','home') if taxi else self.pool('shop','market','diner')
        nextstop=self.via(b,a,pool)
        # Re-use the rank, but alternate between returning with a fare from
        # the hotel and calling at an outlying address after the station.
        alt=self.via(b,a,pool,9,(nextstop[0].bay.id,)) if taxi and nextstop else None
        if alt and alt[0].code()==nextstop[0].code():alt=None
        purpose=3 if taxi else 9 if farm else 10
        for i in range(rounds):
            # Departures are spread across service windows. Avoid pointless
            # loops by requiring a distinct destination and unloading time.
            time=at if not i else max(at+i*rng.uniform(1.45 if taxi else 2.29,1.99 if taxi else 2.85)*3600,end+rng.uniform(239 if taxi else 644,913 if taxi else 1755))
            if time>73500.:break
            first=len(o.runs)
            t=o.leg((a,b),pair[0],purpose,time)
            call=nextstop if i%2==0 else alt
            if call:
                c,one,two=call
                t=o.leg((b,c),one,13 if taxi else 10,t+rng.uniform(delay,delay*1.62))
                end=o.leg((c,a),two,16 if taxi else 0 if farm else 17,t+rng.uniform(delay,delay*1.92))
            else:
                end=o.leg((b,a),pair[1],16 if taxi else 0 if farm else 17,t+rng.uniform(delay,delay*2.04))
            if end>85200:
                o.runs=o.runs[:first]
                break
            if end>75450:break
        if not o.runs:return False
        return self.commit(o)
    def run(self):
        rng=self.rng
        def shuffle(seq):
            values=list(seq);rng.shuffle(values)
            return values
        homes=self.pool('home')
        market=self.pool('market','shop','diner')
        # Offer schedules round-robin by district and floor, so reserved
        # parking in the CBD cannot consume the rural service first.
        seats={p:sorted(p.order,key=lambda j:(int(self.staff[j]['level']),self.staff[j]['job'] in ('receive','present'))) for p in self.pool('employer')}
        for p,keys in seats.items():
            if len(keys)>7:
                front=next((k for k in keys if self.staff[k]['level']=='2' and self.staff[k]['job'] in ('type','mouse','drawing')),keys[0])
                keys.remove(front)
                rng.shuffle(keys)
                keys.insert(0,front)
        def shifts(pass_no):
            added=0
            for d in sorted(shuffle(seats),key=lambda x:len(x.bays)):
                if not seats[d]:continue
                slots=seats[d]
                if pass_no>0 and sum(b.id not in self.taken for b in d.bays)<2:continue
                if d.code>2306 or (len(d.order)<10 and pass_no>2):continue
                match=self.match(homes,d,True,rng.uniform(302.,943.))
                if match:
                    key=slots.pop(0)
                    job=7 if int(self.staff[key]['shift'])==2 and pass_no%2==1 else 0
                    added+=int(self.typical(*match,job,key))
            return added
        shifts(0)
        # A town or farm has its own address, not the ID of the nearest capital.
        areas=defaultdict(list)
        for p in self.pool('farm','home'):
            if p.town:areas[p.town].append(p)
        for subset in areas.values():
            for p in sorted(subset,key=lambda p:p.use!='farm'):
                pair=self.match(market,p,False,rng.uniform(187,751))
                if pair and (self.carrier(*pair,3) if p.use=='farm' else self.errands(*pair,2)):break
        # Reserve ranks and clinic access before office commuters occupy
        # all the nearby bays. Stagger the early, day and evening shifts.
        for run in range(4):
            for p in shuffle(self.pool('terminal','lodge','clinic')):
                if p.use=='clinic' and run>1:continue
                m=self.match(self.pool('office','terminal','lodge','public','clinic','home'),p,False,rng.uniform(324,1127))
                if m:self.carrier(*m,6)
            if run>=2:continue
            for p in shuffle(self.pool('depot','market','repair')):
                if p.town and run:continue
                m=self.match(market,p,False,rng.uniform(302,1107))
                if m:self.carrier(*m,5)
        for j in range(1,19):
            added=shifts(j)
            if not added and j>6:break
        print('scheduled work and freight',self.progress,self.issues,self.routes.reason,flush=True)
        services=self.pool('clinic','diner','shop','market','repair','pharmacy','public','terminal','home')
        # At least one outward or inward trip per staffed village counter
        # and district frontage, where road and sidewalk are connected.
        for d in shuffle(self.places.values()):
            if d.into or not d.bays:continue
            if d.use not in ('clinic','market','diner','pharmacy','terminal','shop','repair','post','public','office') and d.code<2307:continue
            if d.use in ('farm','home'):continue
            m=self.match(homes,d,True,rng.uniform(243,802))
            if m:self.errands(*m,8 if d.use in ('clinic','pharmacy') else 2)
        for k in range(13):
            for a in shuffle(self.pool('home','farm','lodge')):
                if a.out>=max(1 if a.town else 5,len(a.household)):continue
                if not any(b.id not in self.taken for b in a.bays):continue
                if a.use=='farm':
                    m=self.match(market,a,False,rng.uniform(226,974))
                    if m:self.carrier(*m,3)
                elif k%3==0 or (not a.town and k%3==1):
                    m=self.match(self.pool('repair','public','diner','shop','office','lodge','terminal'),a,False,rng.uniform(262,1012))
                    if m:self.typical(*m,1)
                else:
                    m=self.match(services,a,False,rng.uniform(142,864))
                    if m:self.errands(*m,2)
            if len(self.owners)>1510:break
        # Commercial fleets and shift relief on the high-demand city links.
        for _ in range(5):
            if len(self.owners)>1650:break
            d=shuffle(self.pool('depot','terminal','lodge','repair','market'))
            for base in d:
                if base.town and base.out:continue
                if base.use=='repair' and base.out>=3:continue
                if base.use in ('depot','market','repair'):
                    m=self.match(self.pool('diner','market','shop','clinic'),base,False,rng.uniform(234,1224))
                    if m:self.carrier(*m,5)
                else:
                    m=self.match(self.pool('lodge','terminal','clinic','public','office','diner','shop'),base,False,rng.uniform(237,795))
                    if m:self.carrier(*m,6)
        print('travel programs',len(self.owners),len(self.stops),self.progress,'allocation',self.issues,flush=True)
        print('dropped paths',self.routes.reason,self.book.rejections,flush=True)
        return self
