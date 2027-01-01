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

# In each direction use the last common point on an existing motor route.
# Matching a previous parking shuffle or a parallel road would strand a car.
PINS={
 'stone':(12678,12649),'west':(5946,5932),'oyster':(1208,1236),
 'viaduct':(66740,67002),'basalt':(67530,67609),
 'S1west':(40414,40430),'S1east':(68776,68733),
 'G2north':(58758,58880),'G2south':(68096,68146)}
SHEETS={'S1west':'G1A','S1east':'G1B','G2north':'G2A','G2south':'G2B','basalt':'G2B'}
# Centreline fillets, from the existing street towards its crossing.
RIMS={
 'stone':[(-64.85,-541.56),(-68.83,-548.01),(-72.37,-551.22),(-78.72,-552.32),
          (-85.5,-552.48),(-90.43,-554.27),(-93.08,-559.63)],
 'west':[(-402.,138.39),(-441.,138.75),(-469.,140.9),(-487.,146.1),(-502.,154.8),
         (-518.,161.3),(-535.,163.7),(-555.,163.7),(-579.,161.),(-600.,158.7),
         (-616.,161.6),(-634.,168.6),(-652.,174.2),(-678.,190.),(-690.2,200.6),
         (-695.13,211.3),(-695.8,227.8),(-698.02,235.8),(-703.6,239.51)],
 'oyster':[(-725.4,2761.42),(-734.52,2781.72),(-741.4,2792.55),(-747.58,2807.69),
           (-751.43,2825.22),(-751.81,2846.11),(-752.02,2857.17),(-754.78,2864.13),
           (-761.31,2866.7),(-784.,2867.03),(-801.34,2867.)],
 'viaduct':[(2356.23,865.91),(2357.63,872.11),(2362.26,875.54)],
 'basalt':[(2359.,2470.24),(2354.29,2472.06),(2348.11,2478.79),
           (2340.97,2487.98),(2336.21,2492.86),(2333.52,2498.43)],
 'S1west':[(1427.11,166.96),(1439.21,180.96),(1447.04,190.7),(1448.82,197.39),
           (1446.56,202.91),(1442.28,205.5),(1437.03,206.36)],
 'S1east':[(2387.6,121.88),(2373.16,118.51),(2366.,115.95),(2364.82,110.19)],
 'G2north':[(2223.74,1506.98),(2241.7,1520.11),(2257.95,1534.72)],
 'G2south':[(2371.71,2465.05),(2366.31,2465.82),(2364.24,2461.12),
            (2371.43,2442.07),(2382.97,2415.59)],
 'sound':[(2377.,2429.83),(2369.,2448.67),(2360.,2466.53),(2352.23,2475.26),
          (2341.02,2487.89),(2336.17,2492.9),(2333.52,2498.45)]}

def deck_lane(source,sign,key):
    # Keep the old speedway median clear, taper the lanes before the
    # narrowing at each ramp. Preserve superelevation on the outside bend.
    p=source
    margin=np.minimum(p[:,7],p[-1,7]-p[:,7])
    spread=eased((margin-4.)/51.)
    width=1.846+(np.minimum(4.15,p[:,5]*.492)-1.846)*spread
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
    xy=z+cross(t)*(sign*step[:,None])
    h=terrain.sample(grid,xy)
    h=gaussian_filter1d(median_filter(h,3,mode='nearest'),1.274,mode='nearest')+.02
    smooth=eased((4.2-stations)/4.2)
    h+=(a[2]-h[0])*smooth+(b[2]-h[-1])*smooth[::-1]
    raw=np.c_[xy,h]
    raw[0]=a;raw[-1]=b
    return raw[::sign]

class Approaches:
    def __init__(self,net,terrain,roads):
        self.net=net
        self.sheets=terrain
        self.lines={}
        self.moves={}
        self.pins={}
        self.south={}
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
            line=self.lines['G2',sign][::sign]
            approach=roads['basalt'+('+' if sign>0 else '-')].xyz[::sign]
            self.south[sign]=flare(terrain,'G2B',RIMS['sound'],line[-1],approach[0],
                unit(line[-1,:2]-line[-2,:2]),unit(approach[1,:2]-approach[0,:2]),sign,(1.846,1.829))

    def apron(self,name,sign,block,offset):
        pin=PINS[name][int(sign<0)]
        self.pins[name,sign]=pin
        start=self.net.p[pin,:3]
        u=self.net.tangent[pin]*sign
        p=block[::sign]
        first=unit(p[1,:2]-p[0,:2])
        self.moves[name,sign]=flare(self.sheets,SHEETS.get(name,name),RIMS[name],
                                  start,p[0],u,first,sign,(1.76,offset))

    def ribbons(self):
        for k,v in [*self.moves.items(),*self.lines.items()]:
            yield k[0]+('+' if k[1]>0 else '-'),v
        for sign,v in self.south.items():yield 'sound'+('+' if sign>0 else '-'),v

