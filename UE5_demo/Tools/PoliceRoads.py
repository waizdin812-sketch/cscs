"""Bake nearest-precinct routes from the island's metre grid and 2 m elevation field."""
import sys
import struct
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

lan, height, output = map(Path,sys.argv[1:])
h = np.load(height)
grid = np.fromfile(lan/'Route.bin','u1').reshape(4096,4096)
# Search a 2 m lattice. The van needs room on both sides even on unpaved approaches.
space = distance_transform_edt(grid!=0)[::2,::2]
road = grid[::2,::2]
print('elevation',h.shape,'lattice',road.shape)
assert h.shape in ((2049,2049),(2048,2048))
h=h[:2048,:2048]
valid = (space>=2.8)&(h>1.25)
y,x = np.nonzero(valid)
index = np.full(h.shape,-1,np.int32)
index[y,x]=np.arange(len(x))
z=h[y,x]
xy = np.column_stack([x,y])*2-1023.5
weight = np.where(road[y,x]==1,1.,np.where(road[y,x]==3,2.8,5.))
# Road travel is preferred. Do not cross a cliff, a blocked corner or the sea.
edges=[]
for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
    a=np.flatnonzero((x+dx>=0)&(x+dx<h.shape[1])&(y+dy<h.shape[0]))
    b=index[y[a]+dy,x[a]+dx]
    ok=(b>=0)&(abs(z[a]-z[b])<=.48*np.hypot(dx,dy))
    if dx and dy:
        ok &= (index[y[a],x[a]+dx]>=0)&(index[y[a]+dy,x[a]]>=0)
    a,b=a[ok],b[ok]
    cost=np.hypot(dx,dy)*(weight[a]+weight[b])*(1+abs(z[a]-z[b])*.65)
    edges.append((a,b,cost))
a,b,cost=[np.concatenate(group) for group in zip(*edges)]
graph=csr_matrix((cost,(a,b)),shape=(len(x),len(x)))
del edges,a,b,cost
doors={}
for line in (lan/'Doors.tsv').read_text(encoding='utf-8-sig').splitlines():
    i,name,u,v,w=line.split('\t')[:5]
    doors[int(i)]=name,np.array([float(u),float(v),float(w)])
stations=[k for k,(label,_) in doors.items() if '警察局' in label or '派出所' in label]
assert stations
starts=[]
for k in stations:
    at=doors[k][1]
    near=np.linalg.norm(xy-at[:2],axis=1)+np.abs(z-at[2])*6
    j=np.argmin(near+np.where(road[y,x]==1,0,15))
    starts.append(j)
    print('precinct',k,xy[j],z[j],near[j])
dist,prev,root=dijkstra(graph,directed=False,indices=starts,min_only=True,return_predecessors=True)
print('nodes',len(x),'reachable',np.isfinite(dist).sum())
# Sample one parking site per tile, favouring road shoulders and populated areas.
rng=np.random.default_rng(135)
accessible=np.flatnonzero(np.isfinite(dist)&(dist>135)&(space[y,x]>=5)&(z>3.5))
tree=cKDTree([p[:2] for _,p in doors.values()])
d=tree.query(xy[accessible])[0]
rank=np.where(road[y[accessible],x[accessible]]==1,0.,25.)+np.abs(d-72)*.24+rng.uniform(0,14,len(d))
slots={}
for n in rank.argsort():
    j=accessible[n]
    cell=tuple(np.floor(xy[j]/210).astype(int))
    if cell not in slots: slots[cell]=j
selected=[]
routes=[]
for j in slots.values():
    if any(np.linalg.norm(xy[j]-p)<115 for p in selected):continue
    path=[j]
    while path[-1]!=root[j]:path.append(prev[path[-1]])
    p=np.asarray(path[::-1])
    xyz=np.column_stack([xy[p],z[p]])
    smooth=gaussian_filter1d(xyz,.83,axis=0,mode='nearest')
    smooth[[0,-1]]=xyz[[0,-1]]
    if np.max(np.linalg.norm(smooth[:,:2]-xyz[:,:2],axis=1))>.96:smooth=xyz
    assert len(p)<8192
    station=stations[starts.index(root[j])]
    routes.append(struct.pack('<ii',station,len(p))+(smooth*100).astype('<f4').tobytes())
    selected.append(xy[j])
s=np.array(selected)
print('routes',len(routes),'bounds',s.min(0),s.max(0),'near town',((s[:,0]>1750)&(s[:,1]>450)&(s[:,1]<1050)).sum())
assert 28<=len(routes)<=512
output.write_bytes(struct.pack('<ii',13501,len(routes))+b''.join(routes))
assert output.stat().st_size<50000000
