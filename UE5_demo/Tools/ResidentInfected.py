"""Rebake 118 CSCS zombie palettes using original clip times. Run in a staging directory."""
import struct,json,sys
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
p=Path(sys.argv[1]).parent
for i,(key,v) in enumerate(json.load(open(p/'assets/catalog.json'))['bio']['classes'].items()):
 name='Z%02d'%i
 f=open(p/v['model'][6:],'rb');f.seek(12);size,h=struct.unpack('<II',f.read(8));g=json.loads(f.read(size));f.read(8);data=f.read()
 def buf(k):
  a=g['bufferViews'][k];start=a.get('byteOffset',0);return data[start:start+a['byteLength']]
 def read(k):
  a=g['accessors'][k];return np.frombuffer(buf(a['bufferView']),{5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 skin=g['skins'][0];nodes=g['nodes'];bones=skin['joints'];bind=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 joints=[]
 for pr in g['meshes'][0]['primitives']:
  j=read(pr["attributes"]["JOINTS_0"])
  joints.append(j)
 j=np.concatenate(joints)
 used=np.unique(j)
 # Local Y is forward. Measure heading from the shoulders.
 matrices=[]
 for action in ("idle","walk","run","shoot","death"):
  clip=next(a for a in g['animations'] if a['name']==v['animations'][action])
  end=float(max(read(s["input"]).max() for s in clip["samplers"]))
  count=round(end*30)+1
  assert 2<=count<=512
  local=np.broadcast_to(np.eye(4),(count,len(nodes),4,4)).copy()
  for k,node in enumerate(nodes):
   local[:,k,:3,3]=node.get('translation',[0]*3);local[:,k,:3,:3]=Rotation.from_quat(node.get('rotation',[0,0,0,1])).as_matrix()
  for ch in clip['channels']:
   s=clip['samplers'][ch['sampler']];t=read(s['input']).ravel();val=read(s['output']);tar=ch['target'];k=tar['node']
   if len(t)<2:q=np.tile(val[0],(count,1))
   else:
    at=np.linspace(0,end,count).clip(t[0],t[-1]);b=np.searchsorted(t,at).clip(1,len(t)-1);a=b-1;alpha=((at-t[a])/np.maximum(1e-9,t[b]-t[a]))[:,None]
    sign=np.where((val[a]*val[b]).sum(1,keepdims=True)<0,-1,1) if val.shape[1]==4 else 1
    q=val[a]*(1-alpha)+val[b]*sign*alpha
   if tar['path']=='rotation':local[:,k,:3,:3]=Rotation.from_quat(q).as_matrix()
   elif tar['path']=='translation':local[:,k,:3,3]=q
  def apply(k):
   for c in nodes[k].get('children',[]):local[:,c]=local[:,k]@local[:,c];apply(c)
  apply(0)
  if action=='idle':
   by={x['name']:local[0,k,:3,3] for k,x in enumerate(nodes)}
   right=by['Bip01 R Thigh']-by['Bip01 L Thigh'];right[1]=0;right/=np.linalg.norm(right)
   up=np.array([0,1,0]);front=np.cross(up,right)
   print(right.round(2),front.round(2),[(a,x.round(2)) for a,x in by.items() if a.endswith('L Toe0') or a.endswith('L Foot')])
   rot=np.stack([-right,front,up])
  mat=local[:,bones]@bind
  out=np.zeros((count,128,3,4),'f4');out[:,:len(used)]=rot@mat[:,used,:3,:];out[:,:,:,3]*=100
  matrices.append(out)
 arr=np.concatenate(matrices)
 lengths=[len(x) for x in matrices]
 assert len(used)<=128 and np.isfinite(arr).all()
 out=Path(name+'.ani')
 out.write_bytes(struct.pack('<6i',13403,*lengths)+arr.astype('<f4').tobytes())
 assert out.stat().st_size<50000000
 print(name,key,lengths,out.stat().st_size)
