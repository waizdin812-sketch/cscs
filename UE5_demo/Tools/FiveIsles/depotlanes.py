"""Private calls at the end of the public feeder streets.

Coordinates here are measured from the start of a public turning head.
Each employee follows the signed carriageway, has a separate stopping
place and must complete the walk round the parked vehicle. The entrance
and exit together contain exactly one turn, wholly on the paved head.
"""
from types import SimpleNamespace
import numpy as np
from motorgraph import cross,unit,heading,axis,chain,eased,bezier
from motorcourts import CIRCLES,arc,APRONS
from itineraries import Edge,Section
from feeders import PIERS

# Stable directory ordinal, forecourt station, flank, lateral coordinate
# from the centre, activity, hours, public name. Never use a shop identity
# (especially an old market stall) for a separate collection counter.
CALLS={
    'coconut':(0,-8.83,1,7.21,'ferry',6,22,'椰渡候船处'),
    'lights':(1,-10.24,-1,7.04,'ferry',5,23,'灯海换乘亭'),
    'repair':(2,-8.17,1,7.18,'ferry',5,22,'东坞客货签收处'),
    'grit':(3,-9.36,-1,7.12,'ferry',7,21,'砾岸船班站'),
    'reef':(4,-8.92,1,7.19,'ferry',6,22,'礁湾接驳亭'),
    # Set back from all four private carriage entrances by the tavern.
    # A drop-off here can coexist with the timber club's long pickup.
    'ridge':(5,-19.91,1,6.61,'timber',7,21,'灰脊山货过秤处'),
    'silver':(6,-6.16,-1,6.73,'post',7,22,'银帆宅配处'),
    'logyard':(7,-5.82,1,5.57,'timber',6,18,'黑松林场料台'),
    'adit':(8,-1.97,-1,5.71,'watch',7,18,'七号井口巡护站'),
    'arches':(9,-8.26,1,6.04,'post',6,21,'桥荫里收发亭'),
    'exchange':(10,-6.23,-1,6.78,'post',7,22,'金汇百货收货台'),
    'ice':(11,-6.38,-1,6.62,'watch',6,20,'冷库值守站'),
    'salt':(12,-3.54,1,5.81,'timber',7,19,'盐运检修台'),
    'tideline':(13,-16.34,1,5.63,'post',6,20,'潮脚里分送处'),
    'paddle':(14,-4.98,-1,5.61,'fresh',5,19,'短桨市集过秤处'),
}

# Position of the operator facing the service opening in the local frame
# of the parked vehicle. Dimensions cover the long-tail van as well.
DESK_X=-.32
DESK_Y=3.36
WALK=((0.,-1.683),(-2.7,-1.683),(-3.38,-1.536),(-3.683,-1.122),
      (-3.683,.982),(-3.321,1.475),(-2.752,1.817),(-.86,1.94),
      (DESK_X,2.312),(DESK_X,DESK_Y))

class Depot:
    terminal=True
    def __init__(self,road,lanes):
        name=road.name
        self.route=name
        number,x,side,lateral,kind,first,last,self.title=CALLS[name]
        ward,gap,radius,length=CIRCLES[name]
        self.l=SimpleNamespace(ward=ward,link=name)
        self.door=SimpleNamespace(key=18420+number,job=kind)
        self.number=3200+number
        self.hours=(first,last)
        self.key='d'+str(number)
        self.lanes={}
        self.road=road
        self.end=road.run-gap
        self.center=x
        self.side=side
        self.offset=lateral
        self.length=length
        self.apron=name in APRONS
        self.pier=name in PIERS
        self.fan=name in ('coconut','reef')
        a=lanes[name+'+']
        b=lanes[name+'-']
        self.origin=(a.xyz[-1]+b.xyz[0])*.5
        along=unit((a.last-b.first)[:2])
        self.forward=np.r_[along,0.]
        self.right=np.r_[cross(along),0.]
        self.facing=float(heading(along*side))
        self.yaw=float(np.arctan2(along[1],along[0]))
        self.grade=float(a.last[2])
        # A nearly level stand on the sloping approaches. Keep the high
        # edge of each existing kerb inside the new wearing course.
        self.platform=float(road.at(self.end+x)[2]-self.origin[2]+.118)
        self.park=self.at(x,lateral,.018)
        self.walk=np.asarray([self.at(x+u*side,lateral+v,.015) for u,v in WALK])
        self.sill=self.walk[-2]
        self.station=self.sill+self.right*(.912*side)
        # No itinerary can take a private parking track as a shortcut.
        self.edges_by_lane=self.make(a,b,arc(lanes,name))

    def level(self,t):
        x=t-self.center
        natural=self.road.at(self.end+t)[...,2]-self.origin[2]
        change=eased((np.abs(x)-3.747)/5.642)
        return (1.-change)*self.platform+change*(natural+.118)
    def at(self,t,y,dz=.0):
        return self.origin+t*self.forward+y*self.right*self.side+np.array([0.,0.,self.level(t)+dz])
    def point(self,points):
        return (points-self.origin)@self.forward,((points-self.origin)@self.right)*self.side
    def lane_height(self,t,y):
        # The first metre of the inlay is a continuous drop from the
        # kerb to the original asphalt. Both wheel tracks fit the blend.
        ground=self.road.at(self.end+t)[...,2]-self.origin[2]
        f=eased((y-self.road.half+1.2)/1.18)
        level=self.level(t)
        if not self.pier:return ground+f*(level-ground)
        # Approach the level stand from a dropped kerb. The original
        # carriageway remains open underneath the first strip. Finish the
        # crossfall before the driver steps down on the inside of the van.
        edge=self.road.half+.041
        flat=self.offset-1.754
        a=np.clip((y-edge)/(flat-edge),.0,1.)
        crown=np.clip(level-ground,.048,.132)
        return ground+f*(crown*(1.-a)+(level-ground)*a)
    def branch(self,p,q,ta,tb):
        length=np.linalg.norm((q-p)[:2])
        points=bezier(p,q,ta,tb,length*.327,length*.327,int(np.ceil(length/.296)))
        t,y=self.point(points)
        z=self.origin[2]+self.lane_height(t,y)+.018
        distance=chain(points)
        weight=eased(np.minimum(distance,distance[-1]-distance)/4.132)
        # Through the far half of the turning head the original
        # carriageway and the new inlay have a common edge.
        weight*=1.-eased((t-.24)/5.61)
        points[:,2]+=weight*(z-points[:,2])
        return points
    def make(self,a,b,turn):
        # The tangent to the semicircle at the first and last point
        # points exactly along the stem, in opposite directions.
        upstream=15.71-self.center
        u=self.forward.copy()
        u[2]=self.grade
        sign=self.side
        if sign==1:
            original=a.slice(.0,a.length-upstream)
            toe=self.branch(original[-1],self.park,unit(original[-1]-original[-2]),self.forward)
            # The porch on the far corner in Tidefoot projects beyond
            # the adjoining shop. Merge on the stem, before the flare.
            join=0 if self.route=='tideline' else 40
            nose=self.branch(self.park,turn[join],self.forward,u)
            arrive=[Section(a.key,original,a.speed),Section(self.key+'in',toe,4.17,4)]
            depart=[Section(self.key+'out',nose,3.5,8),Section(self.key+'bend',turn[join:],4.12,16),
                    Section(b.key,b.xyz,b.speed)]
        else:
            original=b.slice(upstream,b.length)
            nose=self.branch(turn[88],self.park,-u,-self.forward)
            toe=self.branch(self.park,original[0],-self.forward,unit(original[1]-original[0]))
            arrive=[Section(a.key,a.xyz,a.speed),Section(self.key+'bend',turn[:89],4.12,16),
                    Section(self.key+'in',nose,3.5,4)]
            depart=[Section(self.key+'out',toe,4.17,8),Section(b.key,original,b.speed)]
        def edge(label,source,target,pieces):
            time=sum(q.cost() for q in pieces)+4.5
            return Edge(label,source,target,time,sum(q.distance for q in pieces),lambda:pieces)
        return ((b.key,1),edge(self.key,self.key,(b.key,1),depart)),\
               ((a.key,0),edge(self.key,(a.key,0),self.key,arrive))
    def edges(self,atlas):
        start,end=self.edges_by_lane
        return {atlas.numbers[start[0]]:start[1]},{atlas.numbers[end[0]]:end[1]}

def depots(links,lanes):
    assert CALLS.keys()==CIRCLES.keys()
    assert sorted(info[0] for info in CALLS.values())==list(range(len(CALLS)))
    return [Depot(links[name],lanes) for name in CALLS]
