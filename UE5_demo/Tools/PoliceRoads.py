"""Bake nearest-precinct routes from the island's metre grid and 2 m elevation field."""
import sys
import struct
from pathlib import Path
import numpy as np
import cv2
from PIL import Image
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
doors={}
for line in (lan/'Doors.tsv').read_text(encoding='utf-8-sig').splitlines():
    i,name,u,v,w=line.split('\t')[:5]
    doors[int(i)]=name,np.array([float(u),float(v),float(w)])
# Place district offices near the population centres, off the roadway and away
# from existing buildings and recorded commuter routes. Local +X faces the street.
centres=[('北铸',2048,236),('西岭',-465,165),('松原',120,50),('石鲸湾',280,-555),
         ('桥西',755,15),('黄莺',2375,835),('明湾',1960,930),('海峡',1370,1220),
         ('空港',2440,2410),('南风渡',1650,2220),('南埠',810,2010),('鹭溪',5,1900),
         ('西汀',-590,2500),('渡鸦岭',475,1170)]
assert '警察局' in doors[44][0]
stations=[44]
offices=[]
cv2.setNumThreads(1)
shoulder=np.array(Image.open(Path(__file__).parent/'IslandFabric/Tide_R.png').convert('L'))
roof=np.fromfile(lan/'Navigator/Roof.bin','u1').reshape(grid.shape)
clear=((grid==4)&(shoulder<=62)&(roof==0)).astype('u1')
road=np.where((shoulder[::2,::2]>127)&(road>0),1,road)
for file in ('Life','Journeys'):
    data=(lan.parent/'Union'/(file+'.bin')).read_bytes()
    at=4 if file=='Life' else 8
    for _ in range(struct.unpack_from('<i',data,at-4)[0]):
        if file=='Life':
            n=struct.unpack_from('<i',data,at)[0];at+=16
        else:
            n=struct.unpack_from('<i',data,at+8)[0];at+=12
        points=np.frombuffer(data,dtype='<f4',count=3*n,offset=at).reshape(-1,3)
        at+=n*12
        cv2.polylines(clear,[np.int32(points[:,:2]/100+1024)],False,0,4)
    assert at==len(data)
from PrecinctBlocks import blocks
rows=blocks(centres,h,space,clear,road,doors)
for number,((label,cx,cy),row) in enumerate(zip(centres,rows)):
    if number:
        _,centre,yaw=row[2]
        stations.append(len(doors)+number)
    else:
        centre=doors[44][1]
        yaw=0
    offices.append((label,centre,yaw))
    for _,p,heading in row:
        i,j=np.round((p[:2]+1023.5)/2).astype(int)
        dx,dy=np.round([np.cos(np.deg2rad(heading)),np.sin(np.deg2rad(heading))]).astype(int)
        for step in range(-3,4):
            road[j+5*dy+dx*step,i+5*dx-dy*step]=1
del clear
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
starts=[]
for k,(_,centre,yaw) in zip(stations,offices):
    at=centre.copy()
    if k!=44:
        at[:2]+=np.round([np.cos(np.deg2rad(yaw)),np.sin(np.deg2rad(yaw))])*10
    near=np.linalg.norm(xy-at[:2],axis=1)+np.abs(z-at[2])*6
    j=np.argmin(near+np.where(road[y,x]==1,0,5))
    assert near[j]<18
    starts.append(j)
    print('precinct',k,xy[j],z[j],near[j])
dist,prev,root=dijkstra(graph,directed=False,indices=starts,min_only=True,return_predecessors=True)
print('nodes',len(x),'reachable',np.isfinite(dist).sum())
# Reserve a destination per precinct first, then sample additional island tiles.
rng=np.random.default_rng(135)
accessible=np.flatnonzero(np.isfinite(dist)&(dist>65)&(space[y,x]>=5)&(z>3.5))
accessible=accessible[np.linalg.norm(xy[accessible]-xy[root[accessible]],axis=1)>65]
tree=cKDTree([p[:2] for _,p in doors.values()])
d=tree.query(xy[accessible])[0]
rank=np.where(road[y[accessible],x[accessible]]==1,0.,25.)+np.abs(d-72)*.24+rng.uniform(0,14,len(d))
slots={}
first={}
for n in rank.argsort():
    j=accessible[n]
    first.setdefault(root[j],j)
    cell=tuple(np.floor(xy[j]/210).astype(int))
    if cell not in slots: slots[cell]=j
selected=[]
routes=[]
coverage={k:0 for k in stations}
for j in [*first.values(),*slots.values()]:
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
    coverage[station]+=1
    assert np.linalg.norm(np.diff(smooth[:,:2],axis=0),axis=1).sum()>8
    routes.append(struct.pack('<ii',station,len(p))+(smooth*100).astype('<f4').tobytes())
    selected.append(xy[j])
s=np.array(selected)
print('routes',len(routes),'bounds',s.min(0),s.max(0),'near town',((s[:,0]>1750)&(s[:,1]>450)&(s[:,1]<1050)).sum())
assert 28<=len(routes)<=512
print('coverage',coverage)
assert min(coverage.values())>0
with output.open('xb') as f:
    f.write(struct.pack('<iii',13502,len(routes),len(stations)))
    for k,(label,centre,yaw) in zip(stations,offices):
        f.write(struct.pack('<i3fii',k,*(centre*100),yaw,-len(label)-1))
        f.write((label+'\0').encode('utf-16le'))
    f.writelines(routes)
    from PrecinctStreet import build as build_streets
    build_streets(f,rows,centres,h,lan.parents[3]/'assets/ui/NotoSansSC.ttf')
assert output.stat().st_size<50000000
