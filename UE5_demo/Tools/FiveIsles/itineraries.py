"""Join regional streets, local turning arcs, the old city and private bays.

Only forward-facing public lanes enter the graph. The starts and ends of
personal parking manoeuvres belong to the driver, not to other travellers.
Each pair of districts can use different outward and return routes.
"""
from dataclasses import dataclass,field
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.sparse.csgraph import floyd_warshall
from scipy.spatial import cKDTree
from motorgraph import (chain,heading,unit,sample,axis,clean,eased,cross,joined,bezier,
                        junctions,check,motorways,GATES)
from interchanges import Approaches,STONE_SHOULDER

# Crossing a residential street at 30 km/h takes longer than following
# an uninterrupted elevated carriageway. Use the same pace for routing
# and driving so the destination determines the preferred approach.
TOWN=8.34

@dataclass
class Section:
    label:str
    p:np.ndarray
    speed:float
    flags:int=0
    merge:float=.0
    @property
    def distance(self):
        return chain(self.p)[-1]
    def cost(self):
        return self.distance/self.speed

def respace(p,step):
    s=chain(p)
    return sample(p,s,np.linspace(0.,s[-1],int(np.ceil(s[-1]/step))+1))

# Clear the canal service steps, the drainage lip on the stone road,
# the southbound kerbs and a loading frontage below the east approach.
# Positions and lateral clearances are in metres on the centre survey.
# Use a fixed offset over each obstacle and ease back into the same lane
# on either side, retaining the original junction and driveway tangents.
CLEARANCES=(
    # The centre road archive sometimes runs along a steep drainage
    # facet, invisible from above. Keep each flow on its own carriageway.
    (-368.6,2411.8,14.34,144.5,.449,3.9,8.),
    (-68.9,-544.2,6.30,56.8,-.73,1.9,6.8),
    (-61.45,-536.5,6.15,33.2,.255,1.6,6.6),
    (428.61,163.56,7.32,151.64,.352,2.17,7.6),
    (733.45,10.85,6.17,124.,-.261,2.7,8.),
    (733.45,14.91,6.17,-158.88,-.343,2.8,7.8),
    (1296.1,31.3,3.57,-135.5,-.829,3.5,12.),
    # Both skew joints on the older suspension bridge now have a
    # continuous steel cover. Keep to the surveyed lanes across them.
    (1341.3,1331.1,11.99,57.2,-.29,2.8,7.4),
    (1342.4,1328.,11.95,-123.8,-.189,2.,7.2),
    # Keep the inside rear tyre on the paved round-off north of the
    # retail crossroads. The four crossing kerbs themselves are dropped.
    (2216.07,1010.7,7.31,-125.1,-1.284,3.19,10.75),
    # The inside lane sweeps past the paired loading entrance. Use
    # the width of the shop-side return for vehicles coming the other way.
    (2215.23,1015.24,7.32,51.6,.848,6.1,10.8),
    (2359.,875.8,7.492,-95.3,-3.047,14.2,16.8),
    (2475.67,2456.05,17.28,62.64,-.453,2.8,8.67),
)
_CORNERS=np.asarray(CLEARANCES)
_LIMITS=_CORNERS[:,5]+_CORNERS[:,6]

def skirt(fine,t):
    xy=fine[:,:2]
    lo=xy.min(0)
    hi=xy.max(0)
    nearby=np.all((_CORNERS[:,:2]>=lo-_LIMITS[:,None])&(_CORNERS[:,:2]<=hi+_LIMITS[:,None]),axis=1)
    for x,y,z,bearing,amount,span,taper in _CORNERS[nearby]:
        reach=span+taper
        # Follow the same carriageway even at the two-level crossings.
        near=(np.abs(xy[:,0]-x)<=reach)&(np.abs(xy[:,1]-y)<=reach)&(np.abs(fine[:,2]-z)<1.35)
        if not np.any(near):continue
        direction=np.deg2rad(bearing)
        u=np.array([np.cos(direction),np.sin(direction)])
        ids=np.flatnonzero(near)
        along=unit(xy[np.minimum(ids+1,len(t)-1)]-xy[np.maximum(ids-1,0)])@u
        distance=np.linalg.norm(xy[ids]-(x,y),axis=1)
        # Two parallel lanes also pass the long loading frontage. Change
        # only a trace on its kerb side, not an adjacent clear carriageway.
        if span>10. and not np.any((distance<1.49)&(along>.934)):continue
        ramp=eased((reach-distance)/taper)*eased((along-.53)/.345)
        ends=np.minimum(t[ids],t[-1]-t[ids])
        xy[ids]+=cross(u)*(amount*ramp*eased((ends-.61)/taper))[:,None]

# Surveyed centre of the northern approach in map metres, including the
# depression below the upper road. Fade the adjustment down the side
# streets, and leave the driveways of the other valley where they are.
_PASS=cKDTree(respace(np.asarray([
    (-54.67,-532.96,6.),(-32.67,-516.41,6.),(-20.96,-517.74,6.35),
    (3.65,-531.24,7.39),(17.26,-537.34,7.97),(30.2,-529.55,8.33),
    (41.12,-521.15,8.64),(50.35,-509.54,8.88),(55.56,-496.25,8.99),
    (58.38,-482.51,9.),(63.45,-470.12,8.95),(73.49,-462.14,8.8),
    (86.59,-459.,8.58),(114.54,-456.61,8.11),(117.28,-441.46,8.51),
    (107.8,-400.43,9.95),(102.5,-344.93,12.52),(106.12,-289.53,15.69),
    (111.94,-277.37,15.95),(128.33,-254.32,13.72),(140.56,-229.07,10.3),
    (149.44,-187.21,5.04),(149.5,-145.1,2.2),(149.5,-117.,2.22),
    (149.41,-60.88,5.45),(146.36,-46.49,5.),(135.97,-36.23,4.48),
    (110.9,-23.03,3.52),(98.8,-9.,3.2)]),.67))

def pass_lanes(fine,t,mouth):
    """Separate the two old tyre traces on the paved northern pass.

    The city network switches between archived individual journeys.
    Apply the same separation wherever they share a carriageway, whether
    the destination is a city address or another coast. Ease in from a
    driveway, and use exactly the ramp's displacement at the joining pin.
    """
    xy=fine[:,:2]
    mask=((xy[:,0]>-63.)&(xy[:,0]<161.)&(xy[:,1]>-546.)&(xy[:,1]<-9.)
          &(fine[:,2]>1.)&(fine[:,2]<17.))
    ids=np.flatnonzero(mask)
    if not len(ids):return
    x,y=xy[ids].T
    # Lower valley, two high bends, then the cut under the river road.
    # The last turn opens onto the city streets at the original offsets.
    valley=(x<128.)&(y< -334.)
    cutting=(x>92.)&(y>=-334.)
    offset=np.where(valley,(.425+.541*eased((-y-431.)/23.))*eased((-y-338.)/40.),0.)
    offset+=np.where(cutting,.404*eased((y+326.)/30.)*eased((-y-9.)/14.),0.)
    # A turning car approaches the lane gradually, including the short
    # turn after backing out. Estimate its tangent across several knots.
    tangent=unit(xy[np.minimum(ids+4,len(t)-1)]-xy[np.maximum(ids-4,0)])
    # On the inside of the mill bend two occupied spaces are angled
    # into the uphill lane. Give their outermost corners extra clearance.
    along=eased((tangent[:,1]-.56)/.27)
    offset-=.332*along*eased((18.2-np.hypot(x-53.15,y+501.78))/11.3)
    offset*=eased((11.62-_PASS.query(fine[ids,:3])[0])/6.72)
    shift=cross(tangent)*offset[:,None]
    for end,sign in ((t[ids],-1),(t[-1]-t[ids],1)):
        blend=eased((end-.34)/9.3)[:,None]
        shift*=blend
        if mouth==sign:shift+=(1.-blend)*sign*STONE_SHOULDER
    xy[ids]+=shift

# The service road between the east shops has perpendicular parking
# on both sides. The old journeys run just 1.4 m apart here.
# Survey of the centre of the driveable paving, including the flush
# stone strips. The last six metres open onto a crossing with the avenue.
_EAST_SHOPS=CubicSpline(
    [2061.,2070.,2078.,2088.,2098.,2108.,2118.,2128.,2138.,2148.,2158.,
     2168.,2178.,2188.,2198.,2204.,2211.],
    [860.34,861.55,862.8,864.47,866.08,868.16,870.83,873.97,877.83,
     882.19,887.45,893.18,898.41,903.08,906.38,907.91,909.17])

def shop_lanes(fine,t):
    """Follow the two sides of the crescent, keeping the parking tangents."""
    x,y,z=fine.T
    near=(x>2059.)&(x<2213.)&(y>850.)&(y<920.)&(z>6.48)&(z<8.07)
    if not near.any():return
    # Use neighbours on the same curve, including at the street mouth.
    ids=np.flatnonzero(near)
    slope=_EAST_SHOPS(x[ids],1)
    guide=unit(np.column_stack((np.ones(len(ids)),slope)))
    direction=unit(fine[np.minimum(ids+4,len(t)-1),:2]-fine[np.maximum(ids-4,0),:2])
    along=(direction*guide).sum(axis=1)
    side=(y[ids]-_EAST_SHOPS(x[ids]))*guide[:,0]
    # Some historical traces already use the full width when a driver
    # comes out of a space. Limit correction to the lane itself. Blend
    # a turn across the opposing lane, never the adjacent service street.
    signed=side*np.sign(along)
    follow=eased((abs(along)-.74)/.215)*eased((signed+.24)/.64)
    move=np.clip(1.393-signed,0.,.99)*np.sign(along)*follow
    span=eased((x[ids]-2065.)/12.)*eased((2207.35-x[ids])/7.55)
    shift=np.zeros((len(fine),2))
    shift[ids]=(move*span)[:,None]*cross(guide)
    shift=gaussian_filter1d(shift,3.49,axis=0,mode='constant')
    shift*=eased((np.minimum(t,t[-1]-t)-.42)/8.15)[:,None]
    fine[:,:2]+=shift

# The old van reversed up to the opposite edge. Its longer replacement
# needs to start unwinding the turn slightly earlier. Carry the offset
# over the gear change and ease back into the surveyed forward lane.
_REVERSE_ENDS=(
    (2062.67,854.25,.116,-.589),(2145.69,874.8,.234,-.617),
    (27.18,-565.08,.603,.036))

def depart(spur,f,tail,mouth):
    backward=spur[:f+1,:3]
    forward=trace(np.vstack((spur[f:-1],tail)),mouth)
    for x,y,dx,dy in _REVERSE_ENDS:
        if not f or np.hypot(spur[0,0]-x,spur[0,1]-y)>.09:continue
        backward=backward.copy()
        delta=np.array([dx,dy])
        run=chain(backward)
        backward[:,:2]+=delta*eased((run-.2)/min(6.68,run[-1]-.2))[:,None]
        forward[:,:2]+=delta*eased((15.6-chain(forward))/13.5)[:,None]
        break
    return backward,forward

def trace(p,mouth=0):
    """Remove sub-metre noise from lane merges, keeping the endpoints."""
    p=clean(p[:,:3],.05)
    if len(p)<3:return p
    fine=respace(p,.53)
    t=chain(fine)
    # Reflect the line (not the points) to preserve endpoint tangents.
    def blur(a,sig):
        wings=min(len(a)-1,18)
        full=np.concatenate((2.*a[0]-a[wings:0:-1],a,2.*a[-1]-a[-2:-wings-2:-1]))
        return gaussian_filter1d(full,sig,axis=0,mode='nearest')[wings:-wings]
    fine[:,:2]=blur(fine[:,:2],2.883)
    fine[:,2]=blur(fine[:,2],1.838)
    skirt(fine,t)
    fine[[0,-1]]=p[[0,-1]]
    pass_lanes(fine,t,mouth)
    shop_lanes(fine,t)
    return respace(fine,1.176)

@dataclass
class Edge:
    name:str
    start:object
    end:object
    cost:float
    length:float
    material:object
    cache:list=field(default_factory=list)
    def drive(self):
        if not self.cache:self.cache.extend(self.material())
        return self.cache

def harbour_turn(pin):
    """Public right turn from the southern isthmus onto the harbour road.

    On the older centre survey all the arrivals at this gate stop in the
    port. The through lane starts beyond the junction. Follow the actual
    paving across the gap and overlap that lane in its direction of travel.
    """
    assert np.linalg.norm(pin-(-715.313,2741.411,8.401))<.08,pin
    entry=np.array([pin,(-712.203,2733.88,8.359),(-705.741,2718.962,8.351),
                    (-701.56,2709.125,8.351),(-700.706,2707.202,8.351)])
    exit_lane=np.array([(-689.745,2703.758,8.351),(-683.436,2709.599,8.351),
                        (-676.035,2716.145,8.351),(-669.54,2721.919,8.351)])
    turn=bezier(entry[-1],exit_lane[0],unit(entry[-1]-entry[-2]),
                unit(exit_lane[1]-exit_lane[0]),4.94,4.91,28)
    return trace(joined(entry,turn,exit_lane))

class Atlas:
    def __init__(self,net,terrain,roads):
        self.net=net
        self.app=Approaches(net,terrain,roads)
        self.lanes=roads
        self.numbers={}
        self.nodes=[]
        self.edges={}
        self.public=[]
        self.hub={}
        self.routers={}
        self.bays={}
        self.turns=junctions(roads)
        def edge(label,a,b,p,v,flags=0,delay=.0):
            piece=Section(label,p,v,flags)
            self.public.append(piece)
            self.insert(label,a,b,piece.cost()+delay,piece.distance,lambda:[piece])
        for a,line in roads.items():
            edge(a,(a,0),(a,1),line.xyz,line.speed)
        for (a,b),p in self.turns.items():
            edge(a+'_'+b,(a,1),(b,0),p,7.1,16,1.9)
        # A hailed car can leave a dead end via its paved terminal.
        # This is never a shortcut for trips between two addresses.
        from motorcourts import CIRCLES,arc
        for region in CIRCLES:
            if region+'+' in roads:
                self.public.append(Section('apron_'+region,arc(roads,region),4.9,16))
        for (key,sign),v in self.app.moves.items():
            name=key+('+' if sign>0 else '-')
            native=(key,sign)
            if key in GATES:
                other=(name,0 if sign>0 else 1)
            else:
                path,way={'S1west':('S1',1),'S1east':('S1',-1),
                          'G2north':('G2',1),'G2south':('G2',-1)}[key]
                other=(path+('+' if sign*way>0 else '-'),0 if sign>0 else 1)
            a,b=(native,other) if sign>0 else (other,native)
            edge('r'+name,a,b,v,9.55,16,.6)
        for (key,sign),v in self.app.lines.items():
            name=key+('+' if sign>0 else '-')
            edge(name,(name,0),(name,1),v,17.63)
        for sign,v in self.app.south.items():
            way='+' if sign>0 else '-'
            a,b=('G2'+way,1),('basalt'+way,0)
            if sign<0:a,b=('basalt-',1),('G2-',0)
            edge('sound'+way,a,b,v,11.12,16)
        edge('hill+',('pass',1),('west',1),self.app.hill[1],11.3)
        edge('hill-',('west',-1),('pass',-1),self.app.hill[-1],11.3)
        self.connect()
        if net.city.survey:
            # A passenger may continue inland instead of stopping at one
            # of the assigned port addresses. Keep private turns private.
            turn=harbour_turn(self.app.moves['oyster',-1][-1,:3])
            self.public.append(Section('street_oyster_harbour',turn,5.1,16))
        self.compile()

    def node(self,anchor):
        n=self.numbers.get(anchor)
        if n is None:
            n=len(self.nodes)
            self.numbers[anchor]=n
            self.nodes.append(anchor)
        return n
    def insert(self,label,a,b,cost,length,fn):
        u,v=self.node(a),self.node(b)
        if (u,v) in self.edges:assert self.edges[u,v].cost<cost,label
        else:self.edges[u,v]=Edge(label,a,b,cost,length,fn)
    def compile(self):
        size=len(self.nodes)
        cost=np.full((size,size),np.inf)
        for (u,v),link in self.edges.items():cost[u,v]=link.cost
        self.age,self.pred=floyd_warshall(cost,return_predecessors=True)
    def journey(self,u,v):
        if not np.isfinite(self.age[u,v]):raise ValueError((self.nodes[u],self.nodes[v]))
        steps=[]
        while u!=v:
            k=int(self.pred[u,v])
            steps.append(self.edges[k,v])
            v=k
        return steps[::-1]

    def connect(self):
        # Approach a regional driveway via the correct side of a city
        # street. The forward and reverse trees are deliberately distinct.
        for portal,id in self.app.pins.items():
            sign=portal[1]
            cost,via=self.net.seek(int(id),sign>0)
            self.routers[portal]=(cost,via)
        for a,(costs,via) in self.routers.items():
            if a[1]>0:continue
            for b,ix in self.app.pins.items():
                if b[1]<0 or a[0]==b[0] or not np.isfinite(costs[ix]):continue
                label='street_'+a[0]+'_'+b[0]
                mouth=-1 if a[0]=='stone' else 1 if b[0]=='stone' else 0
                def route(matrix=via,pin=ix,key=label,join=mouth):
                    raw=self.net.path(matrix,pin,False)
                    return [Section(key,trace(raw,join),TOWN)]
                length=float(costs[ix])
                self.insert(label,a,b,length/TOWN+1.,length,route)
                # Hired cars crossing the city use the same surveyed public
                # street between portals as their scheduled neighbours. An
                # exit onto a private driveway never becomes a through road.
                edge=self.edges[self.numbers[a],self.numbers[b]]
                if edge.name==label:self.public.extend(edge.drive())

    def access(self,key):
        # Cost in seconds from and to this bay at each reachable portal.
        if key in self.bays:return self.bays[key]
        origin={};destination={}
        for (name,sign),(cost,via) in self.routers.items():
            parts=self.net.frombay if sign>0 else self.net.tobay
            options=parts.get(key,())
            choices=[(cost[piece[0]]+chain(piece[1])[-1],i) for i,piece in enumerate(options)
                     if np.isfinite(cost[piece[0]]) and cost[piece[0]]>6.]
            if not choices:continue
            value,part=min(choices)
            pin=options[part][0]
            which=(name,sign)
            def road(item=options[part],back=sign>0,path=via,tag=name,id=key):
                tail=self.net.path(path,item[0],back)
                label='city'+str(id)+'_'+tag
                if back:
                    index,spur,f=item
                    answer=[]
                    reverse,curve=depart(spur,f,tail,1 if tag=='stone' else 0)
                    if f:
                        answer.append(Section('back'+str(id),reverse,2.287,1))
                    answer.append(Section(label+'+',curve,TOWN))
                    return answer
                index,spur=item
                curve=trace(np.vstack((tail,spur[1:])),-1 if tag=='stone' else 0)
                return [Section(label+'-',curve,TOWN)]
            area=origin if sign>0 else destination
            area[self.numbers[which]]=Edge('h'+str(key),key,which,value/TOWN+5.,value,road)
        self.bays[key]=origin,destination
        return origin,destination

    def places(self,slot):
        if isinstance(slot,int):return self.access(slot)
        if getattr(slot,'terminal',False):return slot.edges(self)
        def parts(lane,travel,enter):
            stub=slot.moving[travel,enter]
            suffix='+' if travel>0 else '-'
            label=slot.key+suffix+('a' if enter else 'b')
            parallel=getattr(slot,'parallel',False)
            reverse=not parallel and slot.rear==enter
            signal=(4 if enter else 8) if parallel else 0
            bay=Section(label,stub.branch if enter else stub.branch[::-1],2.31 if reverse else 3.43,1 if reverse else signal)
            approach=Section(label+'t',stub.tail,5.66 if parallel else 7.81,signal)
            if enter:return [Section(lane.key,lane.slice(0.,stub.station),lane.speed),approach,bay]
            return [bay,approach,Section(lane.key,lane.slice(stub.station,lane.length),lane.speed)]
        start={};stop={}
        for sign,lane in slot.lanes.items():
            for arrival,place in [(False,start),(True,stop)]:
                stub=slot.moving[sign,arrival]
                distance=stub.station if arrival else lane.length-stub.station
                to=(lane.key,0 if arrival else 1)
                place[self.numbers[to]]=Edge(slot.key,to,slot.key,distance/lane.speed+10.,distance,
                    lambda l=lane,d=sign,a=arrival:parts(l,d,a))
        return start,stop

    def candidates(self,first,last):
        for u,e in self.places(first)[0].items():
            for v,f in self.places(last)[1].items():
                seconds=e.cost+self.age[u,v]+f.cost
                if not np.isfinite(seconds):continue
                yield seconds,u,v,e,f
    def across(self,initial,terminal,first,last):
        u=self.numbers[first,1]
        v=self.numbers[last,-1]
        enter=self.access(initial)[0][u]
        leave=self.access(terminal)[1][v]
        return [sec for edge in (enter,*self.journey(u,v),leave) for sec in edge.drive()]

    def route(self,initial,terminal):
        alternative=min(self.candidates(initial,terminal),key=lambda x:x[0],default=None)
        sec=alternative[0] if alternative else np.inf
        # Two addresses on the same side of a cul-de-sac may have a
        # direct connection without a through path via either junction.
        if not isinstance(initial,int) and not isinstance(terminal,int):
            for d,line in initial.lanes.items():
                if d not in terminal.lanes or terminal.lanes[d].key!=line.key:continue
                s=initial.moving[d,False].station
                t=terminal.moving[d,True].station
                if t<=s+2.1 or (t-s)/line.speed+20.>=sec:continue
                first=self.places(initial)[0][self.numbers[line.key,1]].drive()
                last=self.places(terminal)[1][self.numbers[line.key,0]].drive()
                return first[:2]+[Section(line.key,line.slice(s,t),line.speed)]+last[1:]
        if not alternative:raise ValueError(('unreachable stops',initial,terminal))
        _,u,v,a,b=alternative
        path=[a,*self.journey(u,v),b]
        return [section for leg in path for section in leg.drive()]
    def costs(self,origins,goals):
        m,n=len(origins),len(goals)
        cut=np.full((m,len(self.nodes)),np.inf)
        for i,start in enumerate(origins):
            for u,e in self.places(start)[0].items():
                cut[i]=np.minimum(cut[i],self.age[u]+e.cost)
        result=np.full((m,n),np.inf)
        for j,goal in enumerate(goals):
            for v,f in self.places(goal)[1].items():
                result[:,j]=np.minimum(result[:,j],cut[:,v]+f.cost)
        # Include direct travel on a common stretch of road.
        byroad=defaultdict(list)
        for j,place in enumerate(goals):
            if isinstance(place,int):continue
            for d,road in place.lanes.items():byroad[road.key].append((j,place.moving[d,True].station))
        for i,home in enumerate(origins):
            if isinstance(home,int):continue
            for d,lane in home.lanes.items():
                s=home.moving[d,False].station
                for j,k in byroad[lane.key]:
                    if k>s+2.1:result[i,j]=min(result[i,j],(k-s)/lane.speed+20.)
        return result

