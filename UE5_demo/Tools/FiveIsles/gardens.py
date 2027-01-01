"""Surveyed planting in a yard, flower bed or traffic-free public square.

A tree belongs to an exact planting hole. These records reference the sculpted
forest species, share their winter material, and use the same bole for blocking.
The procedural forest on the hills stays independent of the street grid.
"""
from math import pi
import struct,random
from pathlib import Path
from atlas import store
from neighbourhoods import QUARTERS,DIST

SPECIES='Spruce Larch Birch Willow Holm Pear Poplar Plane Mangrove Palm Banyan Bay Pine Banana Heath Copper'.split()
GARDENS={
    'needle':'Spruce Larch Birch Pine',
    'brook':'Birch Willow Larch Copper',
    'stone':'Pine Birch Heath Larch',
    'woodlot':'Spruce Pine Larch Birch',
    'grain':'Poplar Pear Holm',
    'field':'Poplar Holm Pear',
    'fruit':'Pear Pear Holm Copper',
    'reed':'Willow Poplar Birch Bay',
    'dry':'Pine Holm Copper',
    'salt':'Bay Pine Holm',
    'garden':'Copper Plane Bay Holm',
    'canal':'Willow Bay Plane',
    'civic':'Plane Plane Copper Bay',
    'court':'Plane Copper Bay',
    'boulevard':'Plane Plane Holm Poplar',
    'freight':'Poplar Copper Pine',
    'beach':'Palm Bay Banana',
    'grove':'Banyan Palm Banana',
    'lagoon':'Banana Mangrove Palm Bay',
    'sand':'Bay Palm Pine',
    'rain':'Palm Banana Banyan',
    'wharf':'Bay Copper Pine',
    'port':'Bay Pine Palm',
    'scrub':'Heath Copper Pine',
    'wind':'Pine Birch Heath',
    'quarry':'Pine Heath Larch'
}

class Nursery:
    def __init__(self,seed=38219):
        self.random=random.Random(seed)
        self.planted=[]
    def pins(self,p,x,y,style,spread=1.,base=0.,height=1.,yaw=None):
        # Explicit ground level keeps a raised planter and its root together.
        if yaw is None:yaw=self.random.random()*2*pi
        xyz=p.at(x,y,base)
        j=SPECIES.index(style) if isinstance(style,str) else style
        assert .145<spread<2.05 and .145<height<2.05
        assert -5120.<xyz[0]<7168. and -5120.<xyz[1]<7168.
        assert 0<=j<24
        self.planted.append((j,*xyz,yaw,spread,height))
    def tree(self,p,x,y,k,v,small=False,base=0.,species=None,narrow=False):
        biome=QUARTERS[k].gardens
        coast={'N':'needle','W':'field','E':'civic','S':'beach'}[DIST[k].coast]
        picks=GARDENS.get(biome,GARDENS[coast]).split()
        style=species or picks[v%len(picks)]
        if small and style in ('Banyan','Spruce','Willow'):
            style={'Banyan':'Banana','Spruce':'Larch','Willow':'Birch'}[style]
        size=self.random.uniform(.486,.756) if small else self.random.uniform(.766,1.029)
        if style=='Heath':size*=1.42
        return self.pins(p,x,y,style,size*(.729 if narrow else .903),base,size*self.random.uniform(.879,1.123))
    def ground(self,p,k,x,y,w,d,qty,base=0.,flavour=0):
        # Tuck perennials between trees; species 1 belongs to agricultural rows.
        choices=([2,3,4,6],[0,3,4,6],[4,5,6,7],[0,4,5,7])[flavour%4]
        for j in range(qty):
            u=x+self.random.uniform(-.5,.5)*w
            t=y+self.random.uniform(-.5,.5)*d
            q=self.random.uniform(.49,.92)
            self.pins(p,u,t,16+self.random.choice(choices),q,base,q*self.random.uniform(.866,1.285))
    def save(self,out,proof):
        if not self.planted:return
        records=bytearray(struct.pack('<ii',1,len(self.planted)))
        with (Path(proof)/'gardens.tsv').open('w') as fp:
            for row in self.planted:
                records.extend(struct.pack('<i6f',*row))
                print(*[round(float(i),4) for i in row],sep='\t',file=fp)
        assert len(records)==8+28*len(self.planted)
        assert len(self.planted)<65536
        store(Path(out)/'Gardens.bin',records)
        print('garden plants',len(self.planted),'woody',sum(r[0]<16 for r in self.planted))
