"""Surveyed transitions between central drives, bridges and the district roads."""
from pathlib import Path
from collections import Counter
import sys,numpy as np
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.spatial import cKDTree
from motorgraph import chain,sample,heading,unit,bezier,cross,check,eased,axis,clean,joined
from citylanes import City,Native
# Anchors on streets already in use, facing the island or express road.
# The downhill approach stays on the original pass around the west cliff.
MOUTHS={
 'stone':(-56.2,-532.2,6.1,-.841,-.54),
 'west':(-363.,137.,51.1,-1.,0.),
 'oyster':(-716.,2741.,8.21,-.46,.89),
 'viaduct':(2354.,856.,7.55,0.,1.),
 'basalt':(2367.,2466.2,14.8,-.943,.331),
 'S1west':(1410.,155.,7.43,.69,.73),
 'S1east':(2399.,126.,8.98,-.912,-.391),
 'G2north':(2207.,1491.,15.6,.726,.69),
 'G2south':(2381.,2460.6,14.93,-.93,.37)}
def survey(old,deck,out):
    city=City(old);net=Native(city)
    frames=Deck(deck)
    with (out/'heads.tsv').open('w') as f:
        for name,(x,y,z,u,v) in MOUTHS.items():
            front=unit(np.array([u,v]))
            for sign in (1,-1):
                point=np.array([x,y,z])+np.r_[cross(front)*sign*1.8,0.]
                ids=net.nearest(point,front*sign,9)
                for j,m in enumerate(ids):
                    print(name,sign,j,m,*net.p[m,:3].round(3),round(net.p[m,4],1),
                          np.where(net.core==net.lab[m])[0][0],file=f,sep='\t')
    with (out/'owners.tsv').open('w') as f:
        for key,(x,y,z,u,v) in MOUTHS.items():
            counts=[]
            for sign in (1,-1):
                front=unit(np.array([u,v]))
                ids=net.nearest(np.array([x,y,z])+np.r_[cross(front)*sign*1.8,0.],front*sign,2)
                if not len(ids):continue
                costs,_=net.seek(int(ids[0]),sign>0)
                dest=net.frombay if sign>0 else net.tobay
                access=[min((costs[part[0]] for part in dest.get(owner.home,[])),default=np.inf)
                        for owner in city.drivers]
                counts.append(np.array(access))
            if len(counts)==2:
                together=np.maximum(*counts)
                ready=np.array([not any(row[2]&2 for row in own.legs) for own in city.drivers])
                print(key,*[int(np.sum((together<dist)&ready)) for dist in [500,1000,2000,4000,6000,10000,1.e8]],
                      'all',np.isfinite(together).sum(),'rest',ready.sum(),file=f,sep='\t')
    with (out/'ramp.tsv').open('w') as f:
        for key,points in {'oyster':[(-750,y) for y in range(2868,2780,-2)],
                           'west':[(x,147) for x in range(-590,-440,4)]}.items():
            for x,y in points:
                d=np.arange(-6,7)
                v=np.column_stack((x+d,y+d*0) if key=='oyster' else (x+d*0,y+d))
                print(key,x,y,*frames.sample(key,v).round(2),file=f,sep='\t')
    import pickle
    with open('net.pkl','wb') as f:pickle.dump(net,f,protocol=5)
class Deck:
    def __init__(self,source):
        self.grid={}
        for key,v in np.load(source).items():
            corner=v[:,:2].min(axis=0)
            spacing=float(np.diff(np.unique(v[:,0])).min())
            xy=np.rint((v[:,:2]-corner)/spacing).astype(int)
            blocks=np.zeros((*(xy.max(axis=0)+1),3))
            blocks[xy[:,0],xy[:,1]]=v[:,[3,4,5]]
            self.grid[key]=(corner,blocks,spacing)
    def sample(self,name,xy):
        o,p,scale=self.grid[name]
        return map_coordinates(p[:,:,0],((xy-o)/scale).T,order=1,mode='nearest')
if __name__=='__main__':survey(*map(Path,sys.argv[1:]))

