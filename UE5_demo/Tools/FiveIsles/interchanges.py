"""Through lanes from old block roads to five regional approaches.

Coordinates below are engineering stations on the existing pavements. The
Z samples are from a metre grid traced on the shipping collision meshes.
Connect only at a drive travelling in the right direction on this street.
"""
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict
import sys,math
import numpy as np
from scipy.ndimage import gaussian_filter1d,median_filter
from scipy.interpolate import CubicSpline
from motorgraph import (chain,sample,heading,unit,bezier,cross,check,eased,axis,
                        clean,joined,motorways,junctions,GATES)
from causeways import Deck,MOUTHS
from tieins import TIES,landing_z

# In each direction use the last common point on an existing motor route.
# Matching a previous parking shuffle or a parallel road would strand a car.
PINS={
 'stone':(12678,12649),'west':(5946,5883),'oyster':(1208,1236),
 'viaduct':(66740,67002),'basalt':(67530,67609),
 'S1west':(40414,40430),'S1east':(68776,68733),
 'G2north':(58758,58880),'G2south':(68096,68146)}
# The earlier city grid used a different street survey and parking plan.
# Match the direction and altitude at each mouth on that survey as well.
SURVEY_PINS={
 'stone':(12439,12381),'west':(5570,5511),'oyster':(1226,1237),
 'viaduct':(66522,66785),'basalt':(67307,67382),
 'S1west':(40355,40384),'S1east':(68475,68439),
 'G2north':(58657,58778),'G2south':(67822,67869)}
SHEETS={'S1west':'G1A','S1east':'G1B','G2north':'G2A','G2south':'G2B','basalt':'G2B'}
# The archive has two drive traces here only 1.81 m apart. Move the
# approach and the city trace together at the exact shared knot. The
# old bay numbers and their own parking manoeuvres remain unchanged.
STONE_SHOULDER=np.array([.611,-.691])
# Centreline fillets, from the existing street towards its crossing.
RIMS={
 'stone':[(-61.027,-539.62),(-64.227,-544.19),(-68.5485,-547.06),
          (-73.4,-547.97),(-80.22,-548.9308),(-86.16,-551.16),
          (-90.75,-555.26),(-93.2,-562.3)],
 'west':[(-375.3,140.54),(-387.,139.8),*[a[:2] for a in TIES['crest'][-1]],(-688.2,198.3),
         (-695.13,211.3),(-695.8,227.81),(-698.02,235.79),(-703.6,239.51)],
 'hill':[(-12.,270.2),(-23.,268.4),(-32.,269.1),(-40.,272.7),(-46.,276.),
         (-54.,281.),(-62.,286.),(-66.8,289.81),
         *[a[:2] for a in reversed(TIES['pass'][-1])],
         (-216.4,276.),(-214.10,256.8),(-213.88,225.5),(-216.5,193.),(-216.8,161.3),
         (-224.,148.),(-240.,139.),(-257.,137.4),(-281.1,140.86),(-299.,137.74),
         (-319.,138.6),(-336.,140.84),(-346.,139.1),(-356.,137.04)],
 'oyster':[(-725.4,2761.42),(-733.48,2779.77),(-741.26,2795.72),(-746.52,2807.5),
           (-751.19,2825.53),(-751.71,2846.11),(-752.26,2855.38),(-755.56,2863.5),
           (-763.61,2866.61),(-784.,2867.03),(-801.34,2867.)],
 'viaduct':[(2354.14,865.91),(2356.65,872.11),(2362.26,875.54)],
 'basalt':[(2359.,2469.48),(2354.35,2473.72),(2348.68,2481.),
           (2340.59,2489.48),(2335.4,2495.74),(2333.01,2501.42)],
 'S1west':[(1427.11,166.96),(1439.21,180.96),(1447.04,190.7),(1448.56,197.59),
           (1446.63,203.71),(1443.66,206.82),(1439.86,207.17)],
 'S1east':[(2387.6,121.88),(2376.62,119.31),(2369.74,116.94),(2365.85,112.33)],
 'G2north':[(2223.74,1506.98),(2241.7,1520.11),(2257.95,1534.72)],
 'G2south':[(2373.46,2463.77),(2367.36,2463.6),(2364.31,2459.81),(2364.24,2455.64),
            (2371.43,2442.07),(2382.97,2415.59)],
 'sound':[(2377.,2429.83),(2369.,2448.67),(2360.,2466.53),(2351.52,2477.32),(2345.54,2484.51),
          (2339.,2491.15),(2335.39,2495.75),(2333.35,2500.46)]}

def deck_lane(source,sign,key):
    # Keep the old speedway median clear, taper the lanes before the
    # narrowing at each ramp. Preserve superelevation on the outside bend.
    p=source
    margin=np.minimum(p[:,7],p[-1,7]-p[:,7])
    # The stripe at ~4 m separates two lanes going the same way. Hold
    # the outer lane at the deck's measured centre and taper into town.
    spread=eased((margin-(11. if key=='S1' else 4.))/61.)
    outer=np.minimum(6.028 if key=='S1' else 5.952,p[:,5]-1.47)
    width=1.846+(outer-1.846)*spread
    v=p[:,:3]+np.c_[-p[:,4],p[:,3],p[:,6]]*(sign*width[:,None])
    v[:,2]+=.021
    if key=='S1':
        # Street junction intersects the first and last few metres of the
        # viaduct. Turning traffic must enter beyond the marked noses.
        keep=(p[:,7]>=11.1)&(p[:,7]<=p[-1,7]-10.1)
        v=v[keep]
    return v[::sign]

def flare(terrain,grid,q,a,b,u,v,sign,width):
    # Fit a smooth centre line and offset towards the right in the actual
    # travel direction. Blend to the two borrowed tangents at the ends.
    w0,w1=width
    left=a[:2]-sign*w0*cross(u)
    right=b[:2]-sign*w1*cross(v)
    control=np.vstack((left,q,right))
    s=chain(control)
    crv=CubicSpline(s,control,axis=0,bc_type=((1,u),(1,v)))
    stations=np.linspace(0.,s[-1],1+math.ceil(s[-1]/.641))
    z=crv(stations)
    t=unit(crv(stations,1))
    blend=eased(stations/s[-1])
    step=w0+(w1-w0)*blend
    # Keep long-wheelbase vans in the middle of the wide carriageway
    # while the grade changes at the toe of the hill. Ease the inbound
    # stone lane away from the steep, diagonal drainage channel as well.
    if grid=='hill' and sign==1:
        gap=np.linalg.norm(z-(-73.,294.74),axis=1)
        step-=.726*eased((12.03-gap)/9.18)
    if grid=='stone' and sign==-1:
        gap=np.linalg.norm(z-(-60.49,-538.),axis=1)
        step-=.242*eased((6.39-gap)/4.75)*eased(stations/4.16)
    # Both viaduct shoulders now have surveyed off-road parking.
    # Maintain the original lane width through the narrowing.
    xy=z+cross(t)*(sign*step[:,None])
    if grid=='hill':
        # The loading bays in the upper market sit at the same elevation
        # as its pavement. Use the deck datum here, not the parked roofs.
        h=np.where((xy[:,1]<265.)&(xy[:,0]<-190.),51.052,terrain.sample('banks',xy))
    else:h=terrain.sample(grid,xy)
    h=landing_z(grid,xy,h)
    h=gaussian_filter1d(median_filter(h,3,mode='nearest'),1.274,mode='nearest')+.02
    smooth=eased((4.2-stations)/4.2)
    h+=(a[2]-h[0])*smooth+(b[2]-h[-1])*smooth[::-1]
    raw=np.c_[xy,h]
    raw[0]=a;raw[-1]=b
    return raw[::sign]

class Approaches:
    def __init__(self,net,terrain,roads):
        self.net=net
        self.ports=SURVEY_PINS if net.city.survey else PINS
        self.sheets=terrain
        self.lines={}
        self.moves={}
        self.pins={}
        self.south={}
        self.hill={}
        for key,index,first,last in [('S1',0,'S1west','S1east'),('G2',5,'G2north','G2south')]:
            for sign in (1,-1):
                line=deck_lane(net.city.express[index],sign,key)
                self.lines[key,sign]=line
                self.apron(first,sign,line,2.01)
                self.apron(last,-sign,line,1.975)
        for key in GATES:
            for sign in (1,-1):
                road=roads[key+('+' if sign==1 else '-')]
                self.apron(key,sign,road.xyz,road.offset)
        for sign in (1,-1):
            lower=((14397,14364) if net.city.survey else (14620,14586))[int(sign<0)]
            upper=self.pins['west',sign]
            self.pins['pass',sign]=lower
            self.hill[sign]=flare(terrain,'hill',RIMS['hill'],net.p[lower,:3],net.p[upper,:3],
                net.tangent[lower]*sign,net.tangent[upper]*sign,sign,(1.795,1.76))
            line=self.lines['G2',sign][::sign]
            approach=roads['basalt'+('+' if sign>0 else '-')].xyz[::sign]
            self.south[sign]=flare(terrain,'G2B',RIMS['sound'],line[-1],approach[0],
                unit(line[-1,:2]-line[-2,:2]),unit(approach[1,:2]-approach[0,:2]),sign,(1.846,1.829))

    def apron(self,name,sign,block,offset):
        pin=self.ports[name][int(sign<0)]
        self.pins[name,sign]=pin
        start=self.net.p[pin,:3].copy()
        if name=='stone':start[:2]+=sign*STONE_SHOULDER
        u=self.net.tangent[pin]*sign
        p=block[::sign]
        first=unit(p[1,:2]-p[0,:2])
        self.moves[name,sign]=flare(self.sheets,SHEETS.get(name,name),RIMS[name],
                                  start,p[0],u,first,sign,(1.76,offset))

    def ribbons(self):
        for k,v in [*self.moves.items(),*self.lines.items()]:
            yield k[0]+('+' if k[1]>0 else '-'),v
        for sign,v in self.south.items():yield 'sound'+('+' if sign>0 else '-'),v
        for sign,v in self.hill.items():yield 'hill'+('+' if sign>0 else '-'),v

