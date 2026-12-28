"""Bake a walkable coastal quarter on the 132 survey. All coordinates in metres."""
from houses import shop
from surface import relief,render
from structures import *
from sites import height
import csv,struct,json,cv2
a,out=map(Path,sys.argv[1:])
render(out)
coast=json.loads((a/'shore/coast.json').read_text())
h=np.load(a.parent/'0047_规划对照/base/layers.npz')['ue']
data=a/'adapt/town/compiled'
roof=np.fromfile(data/'Roof.bin','u1').reshape(4096,4096)
route=np.fromfile(data/'Route.bin','u1').reshape(roof.shape)
roads=(route==1)|(np.load(a.parent/'0047_规划对照/base/layers.npz')['mask']>96)
def ground(x,y):return float(height(h,np.array([[x,y]]))[0])
clear=np.zeros_like(roof)
def bounds(x1,y1,x2,y2):
 return np.s_[int(y1)+1024:int(math.ceil(y2))+1025,int(x1)+1024:int(math.ceil(x2))+1025]
def space(s):return not (np.any(roof[s]) or np.any(roads[s]))
stream=(out/'quarter.bin').open('wb')
def put(mat,v,f):
 assert np.isfinite(v).all() and f.max()<len(v)
 stream.write(struct.pack('<3i',int(mat),len(v),f.size))
 stream.write(v.astype('<f4').tobytes());stream.write(f.astype('<i4').tobytes())
def emit(m,x,y,z,ang=0.):
 for mat,v,f in m.arrays():
    v=v.copy()
    v[:,[1,2]]=v[:,[2,1]];v[:,[4,5]]=v[:,[5,4]]
    v[:,:3]=moved(v[:,:3],(x,y,z),ang)*100.
    v[:,3:6]=v[:,3:6]@basis(ang)
    if mat==52:v[:,10]*=.5
    put(mat,v,f)
# A narrow dune ridge outside the shop walk. Keep crossings level, flatten at all furniture.
Y,X=np.mgrid[916:1080:.5,2566:2634:.5]
Z=height(h,np.stack((X,Y),-1))
def smooth(k):
 k=np.clip(k,0.,1.)
 return k*k*(3-2*k)
U,V=((np.stack((X,Y),-1)-coast['origin'])@basis(math.radians(coast['yaw']))[:2,:2].T).transpose(2,0,1)
bank=smooth((V-33)/4)*smooth((45-V)/3)
bank*=smooth((77-abs(U))/5)*smooth((Z-1.2)/2)
for y in [948,992,1038,1055]:bank*=smooth((abs(Y-y)-2.5)/4)
bank[:2,:]=0;bank[-2:,:]=0;bank[:,:2]=0;bank[:,-2:]=0
surface,flow=relief(Z,bank,out)
dy,dx=np.gradient(surface,.5)
normal=np.stack([-dx,-dy,np.ones_like(dx)],-1)
normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
tone=np.clip(.94+.037*np.sin(2.6*V+.3*np.sin(U))+.046*np.cos(.47*U+.9*V)-.035*np.minimum(flow,5)+.025*np.sin(X*Y),.57,1.12)
color=(np.array([.41,.332,.238])+smooth(Z/1.5)[...,None]*[.32,.27,.20])*tone[...,None]
v=np.concatenate([np.stack([X,Y,surface+.066],-1)*100,normal,color,np.stack([X,Y],-1)],-1).reshape(-1,11)
j,i=np.where((abs(U[:-1,:-1])<77)&(V[:-1,:-1]<44+1.2*np.sin(.6*U[:-1,:-1]))&(Z[:-1,:-1]>-.21))
b=j*X.shape[1]+i
w=X.shape[1]
from surface import sandbank
sandbank(out)
v[:,9]=(v[:,0]*.01-2565)/70
v[:,10]=.5+.5*(v[:,1]*.01-915)/166
put(52,v,np.stack([b,b+w+1,b+1,b,b+w,b+w+1],-1))
print('shore relief',round((surface-Z).max(),3),len(b)*2)
addresses=[]
for k,y in enumerate([928,939,956,967,978,1001,1012,1024,1047,1063,1074]):
 w=[8.7,9.35,7.8,9.75,8.25][k%5]
 d=7.4+(k%3)*.52
 n=[2,3,2,2,3,2,3,2,1,2,1][k]
 for x in range(2558+(k*7)%5,2565):
    s=bounds(x-d-1,y-w/2-1,x+3,y+w/2+1)
    if not space(s):continue
    z=ground(x,y)
    if min(ground(x-d,y+sign*w*.5) for sign in [-1,1])<z-.72:continue
    emit(shop(k,w,d,n),x,y,z+.033,pi/2)
    addresses.append((k,x,y,z,n))
    clear[s]=1
    break
print('row',addresses)
assert len(addresses)>=7
with (out/'row.tsv').open('w') as fp:
 for item in addresses:print(*item,sep='\t',file=fp)
# Shore path, two approaches, lamp brackets and resting bays.
m=Mesh()
def board(x0,x1,y0,y1,s,c):
 q=[(x,y,ground(x,y)+.083) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
 m.face(s,c,q,normal=up)
for j in range(760):
 y=923+j*.20
 board(2564,2568,y,y+.194,4,shade(timber,1.27+.11*sin(j*51.7)))
clear[bounds(2563,923,2569,1075)]=1
for y in (948,992,1038):
 for x in range(2563,2500,-1):
    s=bounds(x,y-1.6,x+1,y+1.6)
    if not space(s):break
    clear[s]=1
    board(x,x+1,y-1.6,y+1.6,7,cement)
 print('footpath',x,y,'road' if roads[s].any() else 'yard')
 for x in np.arange(2568,2581,.25):board(x,x+.247,y-1.6,y+1.6,4,ply)
for y in range(930,1074,16):
 if min(abs(y-t) for t in (948,992,1038))<3:continue
 x=2567.65
 z=ground(x,y)
 tube(m,9,coal,(x,y,z),(x,y,z+3.81),.064)
 tube(m,9,steel,(x,y,z+3.77),(x-.82,y,z+3.77),.046)
 rings(m,9,teal,[(x-.78,y,z+3.79),(x-.78,y,z+3.57)],[.074,.36])
 tube(m,12,warm,(x-.78,y,z+3.47),(x-.78,y,z+3.56),.15)
 for k in range(4):box(m,4,timber,x+.22+k*.124,y+2,z+.54,.119,1.85,.065)
 for sign in [-1,1]:box(m,9,slate,x+.413,y+2+sign*.75,z+.27,.51,.093,.53)
emit(m,0,0,0)
stream.close()
clear.tofile(out/'row.u8')
