"""Bake lobby hand contacts from the 7201 LOD0 skin. Requires NumPy and SciPy.

Run on the content worker with an input Lobby directory and an independent
output directory. With no operator names, process the entire Roster.tsv.
"""
from pathlib import Path
import concurrent.futures as cf
import struct, sys, zlib
import numpy as np
from scipy.spatial.transform import Rotation

source=Path(sys.argv[1])
out=Path(sys.argv[2])
names="Pelvis Spine Chest Neck Head ClavicleL ArmL ElbowL WristL ThighL KneeL AnkleL ToeL ClavicleR ArmR ElbowR WristR ThighR KneeR AnkleR ToeR BicepProxL BicepDistL ForeProxL ForeDistL ElbowFoldL QuadProxL QuadDistL ShinRollL PatellaL BicepProxR BicepDistR ForeProxR ForeDistR ElbowFoldR QuadProxR QuadDistR ShinRollR PatellaR SpineMid HairBack GluteL LittleL LittleTipL RingL RingTipL MiddleL MiddleTipL IndexL IndexTipL ThumbL ThumbTipL GluteR LittleR LittleTipR RingR RingTipR MiddleR MiddleTipR IndexR IndexTipR ThumbR ThumbTipR".split()
# Rest pivots of the 63-joint character export, UE centimetres.
J={}
for side,sign in [('L',1),('R',-1)]:
 for name,p in dict(Arm=[15.9,-2.2,141.],Elbow=[28.2,-4.2,118.],Wrist=[39.1,2.,100.],
                    Little=[40.5,.9,91.4],Ring=[41.6,2.8,91.],Middle=[42.3,4.8,91.],
                    Index=[42.5,6.8,91.2],Thumb=[38.8,6.8,95.8],ThumbTip=[37.9,7.9,93.4]).items():
  J[name+side]=np.array(p)*[sign,1.,1.]

def raw(n):
 with (source/(n+'.rig')).open('rb') as f:
  version,count,indices,length=struct.unpack('<4i',f.read(16))
  if version!=7201 or not 0<count<=500000:raise ValueError(n)
  buf=zlib.decompress(f.read(length))
  if len(buf)!=68*count+4*indices:raise ValueError(n)
  p=np.frombuffer(buf,'<f',count*12).reshape(count,12)[:,:3]
  j=np.frombuffer(buf,'B',count*4,48*count).reshape(count,4)
  w=np.frombuffer(buf,'<f',count*4,52*count).reshape(count,4)
  tr=np.frombuffer(buf,'<i4',indices,68*count).reshape(-1,3)
  return p,tr,j,w

def unit(x):return x/np.linalg.norm(x)
def rot(x,y,z):return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def pivot(c,R,d):
 m=np.eye(4);m[:3,:3]=R;m[:3,3]=d-R@c;return m
def aim(x,y):
 u=unit(x);v=unit(y);ax=np.cross(u,v)
 if np.linalg.norm(ax)<1e-8:
  if u@v>0:return np.eye(3)
  ax=np.cross(u,np.eye(3)[np.argmin(abs(u))])
 return Rotation.from_rotvec(unit(ax)*np.arccos(np.clip(u@v,-1,1))).as_matrix()
def pos(m,p):return m[:3,:3]@p+m[:3,3]
def solve(A,B,C,a,c,pole):
 u=unit(c-a);D=np.linalg.norm(c-a);l=np.linalg.norm(A-B);h=np.linalg.norm(B-C)
 D=min(D,l+h-.05);k=(D*D+l*l-h*h)/(2*D)
 b=a+k*u+unit(pole-(u@pole)*u)*np.sqrt(max(0,l*l-k*k))
 return pivot(A,aim(B-A,b-a),a),pivot(B,aim(C-B,a+D*u-b),b)
# Distinct short fore ends and magazines need their own support point.
supports=dict(m4a1=(23,2.9,2.85,0),awp=(18,1.3,2.2,0),m3=(26,.35,1.9,0),
 xm1014=(25,2.4,1.7,0),mp5navy=(24,4.8,1.8,0),p90=(13,-1,1.8,0),
 ak47=(27,2.65,1.5,.36),aug=(11,-1.4,1.4,-1),scout=(16,1.9,1.55,0),
 m249=(22,2.8,2.5,0),mg3=(25,4,2.4,.25))


# Centre, inclination, half thickness and handguard offset in the lobby mesh frame.
handles={
 'usp':(-.55,-.15,18,1.07,0),'deagle':(.10,-.35,9,1.03,0),
 'm1911':(-.42,-.15,17,1.08,0),'glock18':(-.25,-.22,21,1.12,0),
 'm4a1':(2,-1.6,20,1.32,0),'ak47':(1.6,-.65,14,1.16,.36),
 'awp':(-5.7,-2,25,1.18,0),'scout':(-7,-.25,25,1.1,0),
 'm3':(1.65,-2.35,18,1.4,0),'xm1014':(.35,-1.5,14,1.36,0),
 'mp5navy':(2.45,-1.8,24,1.25,0),'aug':(-4.4,1,21,1.5,-1),
 'p90':(3.4,-.2,12,1.68,0),'m249':(.6,-1.1,11,1.32,0),'mg3':(-.4,-.85,18,1.46,.25)}
def axes(u,t):
 u=unit(u);n=unit(np.cross(u,t))
 return np.stack([u,np.cross(n,u),n],axis=1)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def groups(p,tr,j,w,side,depth):
 f=42 if side=='L' else 53
 k=j[np.arange(len(p)),w.argmax(1)]
 ids=np.where((k>=f)&(k<=f+7)&(p[:,2]<100-depth))[0]
 m=np.full(len(p),-1);m[ids]=np.unique(p[ids].round(4),axis=0,return_inverse=True)[1]
 tri=m[tr];edge=tri[:,[0,1,1,2,2,0]].reshape(-1,2)
 edge=edge[edge.min(1)>=0]
 graph=coo_matrix((np.ones(len(edge)),(edge[:,0],edge[:,1])),shape=(m.max()+1,m.max()+1))
 n,labels=connected_components(graph,directed=False)
 labels=labels[m[ids]]
 return [ids[labels==a] for a in np.unique(labels) if np.sum(labels==a)>=8]

def clean(p,tr,j,w):
 # UV seams split the same fingertip into several vertex islands. Weld for
 # component detection only. Do not change the mesh, UVs or the source rig.
 j=j.copy();w=w.copy();fix=[];complete=0;offsets={'L':0.,'R':0.}
 for side,f in [('L',42),('R',53)]:
  for depth in [10.8,11.1,11.45,11.8,12.1]:
   parts=groups(p,tr,j,w,side,depth)
   if len(parts)!=4:continue
   parts.sort(key=lambda ids:p[ids,1].mean())
   spacing=np.diff([p[g,1].mean() for g in parts])
   if spacing.min()<.84 or spacing.max()>4.1:continue
   complete+=1
   for i,g in enumerate(parts):
    d=100.-p[g,2]
    base=f+2*i
    u=np.clip((d-(11.25 if i==0 else 11.55))/1.95,0.,1.)
    b=np.rint(255*u*u*(3.-2.*u)).astype('B')
    fix.extend(zip(g.tolist(),[base]*len(g),b.tolist()))
    j[g]=[base,base+1,0,0]
    w[g]=0
    w[g,0]=1.-b/255.
    w[g,1]=b/255.
   break
  else:
   # Some exports keep the middle fingers joined further down, or place
   # the entire finger fan lower than the stock skeleton. Find its own span.
   k=j[np.arange(len(p)),w.argmax(1)]
   ids=np.where((k>=f)&(k<=f+7)&(p[:,2]<92))[0]
   if len(ids)<50:continue
   d=100-p[ids,2];length=np.percentile(d,99)
   shift=float(np.clip(length-16.6,-1.,3.9));offsets[side]=shift
   near=d>=10.35+shift
   y=p[ids,1]
   low,high=np.percentile(y[near],[3,97])
   anchors=np.linspace(low+.54,high-.54,4)
   # Prefer connected tips. If the surface is joined, use the knuckle line.
   for cut in np.arange(10.3+shift,13.3+shift,.32):
    parts=sorted(groups(p,tr,j,w,side,cut),key=lambda a:p[a,1].mean())
    if len(parts)!=4:continue
    centers=np.array([p[g,1].mean() for g in parts])
    if np.diff(centers).min()>.9 and np.diff(centers).max()<4.1:
     anchors=centers;break
   digit=np.argmin(abs(y[:,None]-anchors),axis=1)
   for i in range(4):
    base=f+2*i
    for root in [True,False]:
     sel=(digit==i)&((d<shift+11.5)==root)
     g=ids[sel]
     if root:
      pair=(8 if side=='L' else 16,base);u=np.clip((d[sel]-shift-9.15)/2.35,0.,1.)
     else:
      pair=(base,base+1);u=np.clip((d[sel]-shift-11.5)/1.95,0.,1.)
     b=np.rint(255*u*u*(3.-2.*u)).astype('B')
     fix.extend(zip(g.tolist(),[base+100*int(root)]*len(g),b.tolist()))
     j[g]=[*pair,0,0];w[g]=0
     w[g,0]=1.-b/255.;w[g,1]=b/255.
 return j,w,fix,complete,offsets

class Hand:
 def __init__(self,p,j,w,side,shift=0.):
  self.shift=shift
  self.s=1 if side=='L' else -1
  self.side=side
  f=42 if self.s==1 else 53
  x,y,z=p.T
  use=(abs(x-39*self.s)<9)&(abs(y-2)<17)&(z>78)&(z<104)
  p=p[use];d=100-p[:,2];j=j[use];w=w[use];k=j[np.arange(len(p)),w.argmax(1)]
  def center(m,default):
   return np.median(p[m],axis=0) if m.sum()>3 else default
  mcp=[];pip=[];self.tips=[]
  for i,b in enumerate(['Little','Ring','Middle','Index']):
   m=(k==f+2*i)|(k==f+2*i+1)
   base=center(m&(abs(d-shift-10.6)<1.2),J[b+side]-[0,0,1.5])
   middle=center(m&(abs(d-shift-12.7)<1.),base-[.45*self.s,0,2.25])
   mcp.append(base);pip.append(middle)
   distal=m&(d>12.7+shift)
   q=np.percentile(d[distal],73) if distal.any() else 14
   end=center(distal&(d>=q-.35),middle-[.85*self.s,0,1.6])
   if end[2]>middle[2]-.55:end=middle-[.5*self.s,0,1.3]
   self.tips.append(end)
  self.mcp=np.array(mcp);self.pip=np.array(pip)
  self.c=self.mcp.mean(0);self.c[2]=89.7-shift
  self.wrist=center((abs(d-3.7)<.95),J['Wrist'+side]+[1.4*self.s,0,-3.7])
  self.wrist[2]=96.3
  self.elbow=J['Elbow'+side]
  self.shoulder=J['Arm'+side]
  across=self.mcp[3]-self.mcp[0]+.5*(self.mcp[2]-self.mcp[1])
  across[0]=np.clip(across[0],-2,2);across[2]=0
  self.R=axes(self.c-self.wrist,across)
  self.width=np.clip(np.linalg.norm(self.mcp[3]-self.mcp[0])/6.,.87,1.4)
  self.thumb=center((k==f+9)&(abs(d-8.2)<1.3),J['ThumbTip'+side])
  self.thumbbase=center((k==f+8)&(abs(d-6)<1.2),J['Thumb'+side])
 def pose(self,M,gun,key):
  s=self.s;side=self.side
  def setm(k,m):M[names.index(k+side)]=m[:3]
  if s==1 and key not in supports:
   # Relaxed off hand retains the model's own resting finger curl.
   a=self.shoulder;wrist=J['WristL']
   hi,lo=solve(a,self.elbow,wrist,a,np.array([30.,6,100]),np.array([1.,-1.,-2.]))
   for k in ['Arm','BicepProx','BicepDist']:setm(k,hi)
   for k in ['Elbow','ForeProx','ForeDist','ElbowFold']:setm(k,lo)
   hand=pivot(wrist,aim(J['MiddleL']-wrist,np.array([1.,1,-9.])),pos(lo,wrist))
   for k in ['Wrist','Little','Ring','Middle','Index','Thumb','ThumbTip','LittleTip','RingTip','MiddleTip','IndexTip']:setm(k,hand)
   return
  if s==1:
   reach,h,r,y=supports[key]
   c=np.array([reach,y+r-.06,h-1.18])
   basis=axes(np.array([.08,1,.105]),np.array([1.,0,0]))
   spread=.97
  else:
   x,z,tilt,r,y=handles[key]
   phi=rot(0,tilt,0)
   c=np.array([x,y,z])+phi@np.array([1.52,r+1.24,.36])
   basis=phi@axes(np.array([1.,-.10,0]),np.array([0.,0,1.]))
   spread=np.clip(.97/self.width,.75,1.02)
  R=basis@np.diag([1.,spread,1.])@self.R.T
  palm=pivot(self.c,R,c)
  if key not in supports:
   # Pistol pose is driven from the shoulder out. Place the elbow first,
   # then carry the palm directly along the forearm, preserving bone lengths.
   a=self.shoulder
   b=a+unit(np.array([-6.,13.,-21.]))*np.linalg.norm(self.elbow-a)
   axis=unit(np.array([.62,.79,.105]))
   wrist=b+axis*np.linalg.norm(self.wrist-self.elbow)
   hi=pivot(a,aim(self.elbow-a,b-a),a)
   lo=pivot(self.elbow,aim(self.wrist-self.elbow,wrist-b),b)
   # Solve gun orientation from this model's palm axis, keeping sights up.
   local=R@(self.c-self.wrist)
   align=axes(axis,np.array([0.,0.,1.]))@axes(local,np.array([0.,0.,1.])).T
   gun[:]=pivot(pos(palm,self.wrist),align,wrist)
   assert unit(pos(gun@palm,self.c)-wrist)@unit(wrist-b)>.99999
  else:
   wrist=pos(gun@palm,self.wrist)
   hi,lo=solve(self.shoulder,self.elbow,self.wrist,self.shoulder,wrist,np.array([s*1.3,-.92,-2.]))
  for k in ['Arm','BicepProx','BicepDist']:setm(k,hi)
  # The imported meshes use Elbow directly for the distal forearm.
  # Twist it along its own shaft, without changing the elbow or wrist centre.
  u=unit(self.wrist-self.elbow)
  roll=gun[:3,:3]@basis@self.R.T
  aligned=aim(roll@u,lo[:3,:3]@u)@roll
  delta=Rotation.from_matrix(aligned@lo[:3,:3].T).as_rotvec()
  for k,amount in [('Elbow',.68),('ElbowFold',.2),('ForeProx',.36),('ForeDist',.84)]:
   setm(k,pivot(self.elbow,Rotation.from_rotvec(amount*delta).as_matrix()@lo[:3,:3],pos(lo,self.elbow)))
  setm('Wrist',gun@palm)
  for i,k in enumerate(['Little','Ring','Middle','Index']):
   root=self.mcp[i].copy();root[2]=89.65-self.shift
   joint=self.pip[i].copy();joint[2]=87.65-self.shift
   distal=self.tips[i]-joint
   if s==1:
    # Follow the underside, then turn up the outside. The stock pose
    # already curls, so align each phalanx rather than adding fixed angles.
    along=(i-1.5)*1.99*min(self.width,1.19)
    start=np.array([reach+along,y+r-.12,h-1.14])
    point=np.array([reach+along+.1,y+r+1.08,h+.82])
    direction=np.array([.035,-.25 if r>=2.5 else -.17,1.])
   elif i==3:
    # Keep the index outside and parallel to the receiver in this idle.
    start=np.array([x+2.14,y+r+1.02,z+3.6])
    point=np.array([x+4.20,y+r+.78,z+4.12])
    direction=np.array([1.,-.04,.04])
   else:
    mid=np.array([x,y,z])
    level=(i-1.5)*1.78+.40
    start=mid+phi@np.array([1.72,r+1.15,level])
    point=mid+phi@np.array([3.16,.19,level])
    direction=phi@np.array([-.80,-1.,.02])
   a=aim(R@(joint-root),point-start)@R
   setm(k,gun@pivot(root,a,start))
   # Swing in two stages to keep roll continuous around the fingertip.
   b=aim(a@distal,direction)@a
   if s<0 and i<3:
    along=unit(direction);b=(np.eye(3)-.16*np.outer(along,along))@b
   setm(k+'Tip',gun@pivot(joint,b,point))
  if s>0:
   t0=c+np.array([3.75,-r-2.2,2.05])
   t1=np.array([reach+4.6,y-r-.49,h+1.86])
  else:
   t0=np.array([x,y,z])+phi@np.array([-3.45,-.1,3.10])
   t1=np.array([x,y,z])+phi@np.array([-2.1,-1.9,3.27])
  thumb=R@(self.thumb-self.thumbbase)
  if np.linalg.norm(thumb)<.1:thumb=R@np.array([0.,0.,-1.])
  tr=aim(thumb,t1-t0)@R
  setm('Thumb',gun@pivot(self.thumbbase,R,.55*t0+.45*pos(palm,self.thumbbase)))
  setm('ThumbTip',gun@pivot(self.thumb,tr,t1))
def fit(n):
 p,tr,j,w=raw(n);j,w,fix,complete,offsets=clean(p,tr,j,w);L=Hand(p,j,w,'L',offsets['L']);R=Hand(p,j,w,'R',offsets['R'])
 data=bytearray(struct.pack('<iii',7402,len(p),len(fix)))
 for rec in fix:data+=struct.pack('<iBB',*rec)
 for key in handles:
  M=np.zeros((64,3,4),'<f')
  gun=pivot(np.zeros(3),rot(0,18,12),np.array([-7.,25.,114.])) if key in supports else np.eye(4)
  for hand in (L,R):hand.pose(M,gun,key)
  M[63]=gun[:3]
  assert np.isfinite(M).all(),(n,key)
  data+=struct.pack('16s',key.encode())+M.tobytes()
 folder=out/'Grips';(folder/(n+'.bin')).write_bytes(data)
 return n,len(data),complete
if __name__=='__main__':
 roster=sys.argv[3:] or [line.split('\t')[0] for line in (source/'Roster.tsv').read_text(encoding='utf-8-sig').splitlines() if line]
 (out/'Grips').mkdir(parents=True,exist_ok=True)
 with cf.ProcessPoolExecutor(8) as pool:
  res=list(pool.map(fit,roster))
 print('FITTED',len(res),sum(a for _,a,_ in res),sum(c for _,_,c in res),[n for n,a,c in res if c!=2][:8])

