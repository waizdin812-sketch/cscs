"""Inside through lanes on the three divided crossings.

Use the inner stripe only for a continuous run with room to join before
and return after. A delivery turning off halfway along a frontage stays
in the outside lane. Never change an assigned strip in the middle of a
crossing because a cell streamed, a player overtook, or a clock advanced.
"""
from dataclasses import replace
from weekplan import frequency
import numpy as np
from motorgraph import chain,eased,cross,axis,check

def inside_lane(raw,sign,key,outer):
    # Use the measured camber and tangent of each deck. The two ramps
    # coincide with the ordinary lane for their first and last samples.
    p=raw
    if key=='S1':p=p[(p[:,7]>=11.1)&(p[:,7]<=p[-1,7]-10.1)]
    p=p[::sign]
    s=chain(outer)
    share=eased((np.minimum(s,s[-1]-s)-9.)/50.)
    half=2.018 if key=='S1' else 1.984
    centre=p[:,:3]+np.c_[-p[:,4],p[:,3],p[:,6]]*(sign*half)
    centre[:,2]+=.021
    return outer+(centre-outer)*share[:,None]

class Crossings:
    def __init__(self,atlas):
        self.strips={}
        for key,index in (('S1',0),('G2',5)):
            raw=atlas.net.city.express[index]
            for sign in (1,-1):
                name=key+('+' if sign==1 else '-')
                outside=atlas.app.lines[key,sign]
                inner=inside_lane(raw,sign,key,outside)
                self.keep(name,outside,inner)
        for name in ('viaduct+','viaduct-'):
            lane=atlas.lanes[name]
            # This survey includes the approach to the market square,
            # which extends 109.7 m past the last four-lane stripe.
            position=lane.stations
            margin=np.minimum(position-16.6,position.max()-109.7-position)
            amount=3.294*eased((margin-9.)/64.)
            inner=lane.xyz.copy()
            inner[:,:2]-=cross(axis(inner)[:,:2])*amount[:,None]
            self.keep(name,lane.xyz,inner)
    def keep(self,name,outer,inner):
        s=chain(outer)
        openings=np.linalg.norm(inner-outer,axis=1)
        assert openings.max()>3.2 and openings[:2].max()<.001 and openings[-2:].max()<.001
        ids=np.flatnonzero(openings>.071)
        assert not np.any(np.diff(ids)!=1)
        self.strips[name]=(outer,inner,s,ids[0],ids[-1])
    def choose(self,lines,owner):
        if owner.model in (2,5,6) or owner.cruise<1.012:return lines
        result=[]
        for sec in lines:
            stripe=self.strips.get(sec.label)
            if stripe is None:
                result.append(sec)
                continue
            outer,inner,s,a,b=stripe
            # A parking access can shorten a run. Do not assume that the
            # road label alone means this driver follows the full deck.
            if len(sec.p)!=len(inner) or np.max(abs(sec.p-outer))>.0009:
                result.append(sec)
                continue
            result.append(replace(sec,p=inner,merge=float(chain(inner)[b])))
        return result
    def witness(self,out):
        with (out/'strip.views').open('w') as f:
            print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=f)
            for name,(outer,inner,s,a,b) in self.strips.items():
                check(f,'inside'+name,inner,.927)
                check(f,'outside'+name,outer,.927)
                print(name,'split to merge',round(s[a]),round(s[b]),'separation',
                      round(np.linalg.norm(outer[len(s)//2]-inner[len(s)//2]),3))

def lanes_used(crossings,book,out):
    from collections import Counter
    loads=Counter()
    with (out/'strips.tsv').open('w') as f:
        k=0
        for person in book.users+book.old:
            for item in person.legs:
                for line in item.drive.runs:
                    if line.label not in crossings.strips:continue
                    outer,inner,*_=crossings.strips[line.label]
                    moving='inside' if line.p is inner else 'outside'
                    days=frequency(item)
                    loads[line.label,moving]+=days
                    print(k,line.label,moving,person.model,days,file=f,sep='\t')
                k+=1
    print('two-lane visits',sorted(loads.items()))
    for key in crossings.strips:
        assert loads[key,'inside'] and loads[key,'outside'],key

