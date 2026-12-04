"""Generate render-only returns and bevels on the selected cf_dust street."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/characters'), str(ROOT / 'tools')]
from glb import CharacterFile
from bsp_to_gltf import gltf_write


def edge_profiles(key, pos, norm, uv, lm, indices):
    planes = defaultdict(list)
    for tri in indices:
        a,b,c = pos[tri]
        if np.linalg.norm(np.cross(b-a,c-a)) < 1e-5:
            continue
        for edge in (tri, np.roll(tri,1), np.roll(tri,2)):
            i,j,k = edge
            ends = sorted([tuple(pos[i].round(4)),tuple(pos[j].round(4))])
            planes[tuple(norm[i].round(3)),*ends].append(edge)
    output=[]
    for edges in planes.values():
        if len(edges)!=1: continue
        i,j,k=edges[0]; a,b,c=pos[[i,j,k]]; n=norm[i]; mid=(a+b)*.5
        x,y,z=mid
        if not (32<x<55 and -18<z<13 and -10.2<y<0): continue
        length=np.linalg.norm(b-a)
        if length<.18: continue
        axis=(b-a)/length
        if key.startswith('y-'):
            if abs(n[1])>.15: continue
            width,depth=.065,.075
        elif key=='a-010':
            if abs(axis[2])>.03 or abs(n[2])>.03: continue
            width,depth=.04,.028
        else:
            if abs(n[1])>.15 or abs(axis[1])>.18 or y>-7.0: continue
            width,depth=.045,.022
        inward=c-a-axis*np.dot(axis,c-a); inward/=np.linalg.norm(inward)
        if key.startswith('y-') and inward[1]>.92: width,depth=.10,.13
        if key=='a-006' and inward[1]>-.65: continue
        weights=np.linalg.pinv(np.column_stack([b-a,c-a])); profile=[(0,.001),(.18,depth),(.72,depth),(1,.001)]
        for (u,h),(v,g) in zip(profile,profile[1:]):
            side=inward*((v-u)*width)+n*(g-h)
            face=n*np.dot(side,inward)-inward*np.dot(side,n);face/=np.linalg.norm(face)
            ring=[]
            for p,t,lift in ((a,u,h),(b,u,h),(b,v,g),(a,v,g)):
                flat=p+t*width*inward; st=weights@(flat-a); coeff=np.r_[1-st.sum(),st]; ring.append(np.r_[flat+lift*n,face,coeff@uv[[i,j,k]],coeff@lm[[i,j,k]]])
            order=[0,1,2,0,2,3] if np.dot(np.cross(b-a,side),face)>0 else [0,2,1,0,3,2]
            output.extend(ring[t] for t in order)
    return np.array(output)


def build():
    src=CharacterFile(ROOT/'assets/maps/cf_dust.glb'); out=CharacterFile()
    for mesh in src.doc['meshes']:
        key=mesh['name'];
        if key not in ('y-002','y-004','a-006','a-010'): continue
        p=mesh['primitives'][0]; attrs=p['attributes']; values=[src.read(attrs[k]) for k in ('POSITION','NORMAL','TEXCOORD_0','TEXCOORD_1')]; data=edge_profiles(key,*values,src.read(p['indices']).reshape(-1,3))
        if not data.size: continue
        k=len(out.doc['meshes']); out.doc['materials'].append({'name':key,'doubleSided':True}); attr={name:out.add(data[:,lo:hi],kind,bounds=(name=='POSITION')) for name,lo,hi,kind in [('POSITION',0,3,'VEC3'),('NORMAL',3,6,'VEC3'),('TEXCOORD_0',6,8,'VEC2'),('TEXCOORD_1',8,10,'VEC2')]};out.doc['meshes'].append({'name':key,'primitives':[{'attributes':attr,'material':k,'indices':out.add(np.arange(len(data)),'SCALAR',5125)}]});out.doc['nodes'].append({'name':key,'mesh':k});out.doc['scenes'][0]['nodes'].append(k); print(key,len(data)//3,'triangles')
    gltf_write(ROOT/'assets/hd/cf_dust/street_trim.glb',out.doc,out.binary)

if __name__=='__main__': build()
