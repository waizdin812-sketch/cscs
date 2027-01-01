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
from scipy.sparse.csgraph import floyd_warshall
from motorgraph import (chain,heading,unit,sample,axis,clean,eased,cross,joined,
                        junctions,check,motorways,GATES)
from interchanges import Approaches

@dataclass
class Section:
    label:str
    p:np.ndarray
    speed:float
    flags:int=0
    @property
    def distance(self):
        return chain(self.p)[-1]
    def cost(self):
        return self.distance/self.speed

def respace(p,step):
    s=chain(p)
    return sample(p,s,np.linspace(0.,s[-1],int(np.ceil(s[-1]/step))+1))

def trace(p):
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
    fine[[0,-1]]=p[[0,-1]]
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
        self.connect(edge)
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

    def connect(self,edge):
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
                def route(matrix=via,pin=ix,key=label):
                    raw=self.net.path(matrix,pin,False)
                    return [Section(key,trace(raw),11.26)]
                length=float(costs[ix])
                self.insert(label,a,b,length/10.61+1.,length,route)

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
                    if f:
                        answer.append(Section('back'+str(id),spur[:f+1,:3],2.287,1))
                    curve=trace(np.vstack((spur[f:-1],tail)))
                    answer.append(Section(label+'+',curve,10.85))
                    return answer
                index,spur=item
                curve=trace(np.vstack((tail,spur[1:])))
                return [Section(label+'-',curve,10.82)]
            area=origin if sign>0 else destination
            area[self.numbers[which]]=Edge('h'+str(key),key,which,value/10.41+5.,value,road)
        self.bays[key]=origin,destination
        return origin,destination

    def places(self,slot):
        if isinstance(slot,int):return self.access(slot)
        def parts(lane,travel,enter):
            stub=slot.moving[travel,enter]
            suffix='+' if travel>0 else '-'
            label=slot.key+suffix+('a' if enter else 'b')
            reverse=slot.rear==enter
            bay=Section(label,stub.branch if enter else stub.branch[::-1],2.31 if reverse else 3.43,1 if reverse else 0)
            approach=Section(label+'t',stub.tail,7.81)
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
    def route(self,initial,terminal):
        sec,u,v,a,b=min(self.candidates(initial,terminal),key=lambda x:x[0])
        path=[a,*self.journey(u,v),b]
        runs=[section for leg in path for section in leg.drive()]
        if not isinstance(initial,int) and not isinstance(terminal,int):
            for d,line in initial.lanes.items():
                if terminal.lanes[d].key!=line.key:continue
                s=initial.moving[d,False].station
                t=terminal.moving[d,True].station
                if t<=s+2.1 or (t-s)/line.speed+20.>=sec:continue
                first=self.places(initial)[0][self.numbers[line.key,1]].drive()
                last=self.places(terminal)[1][self.numbers[line.key,0]].drive()
                return first[:2]+[Section(line.key,line.slice(s,t),line.speed)]+last[1:]
        return runs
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

