"""Match the walk from a parking bay to the physical hinge of the building.

Doors.tsv positions for the first 238 blocks are hinge pivots. A character
needs to approach the centre of the clear opening from the exterior side.
"""
import numpy as np
from scipy.spatial import cKDTree
from roadway import unit,perp,table
from inventory import load
from types import SimpleNamespace
from collections import Counter

def source(data):
    h,models,pages=load(data/'Union')
    return SimpleNamespace(h=h,models=models,pages=pages)

class Doors:
    def __init__(self,road,src):
        self.entry={}
        self.road=road
        floors={int(r['door']):np.array([float(r[k]) for k in 'xyz']) for r in table(road.fit,'rooms') if r['level']=='1'}
        positions=[]
        vectors=[]
        for k,x,y,rows in src.pages:
            if k==12 and len(rows)>1:
                positions.append(rows[0,[9,17,13]])
                vectors.append(unit(rows[0,[6,14]]))
        tree=cKDTree(positions)
        for k in range(1,239):
            point=road.positions[k]
            d,i=tree.query(point)
            if d>3.41:continue
            center=positions[i].astype(float)
            u=vectors[i]
            center[:2]+=.74*perp(u)
            if k in floors and (floors[k][:2]-center[:2])@u>0:u=-u
            self.entry[k]=center,u,'building'
        for r in road.boroughs:
            a=np.deg2rad(float(r['yaw']))
            u=np.array([np.cos(a),np.sin(a)])
            p=np.array([float(r['hinge_'+k]) for k in 'xyz'])
            p[:2]+=.74*perp(u)
            self.entry[int(r['door'])]=p,u,'district'
        for i,row in enumerate(road.villages):
            x,y,z,c,s,gap=(float(row[k]) for k in ('x','y','z','c','s','door'))
            u=np.array([s,-c])
            point=np.array([x+gap*c,y+gap*s,z])
            point[:2]+=4.*u
            self.entry[i+10001]=point,u,'porch'
        for k,(center,u,kind) in self.entry.items():
            facing=center.copy()
            facing[:2]+=(1.471 if kind=='porch' else 2.021)*u
            road.positions[k]=facing
        print('resolved doors',Counter(r[2] for r in self.entry.values()),'missing',sorted(set(range(1,239))-self.entry.keys()))
    def approach(self,path,k):
        if k not in self.entry:return path
        center,u,kind=self.entry[k]
        outside=self.road.positions[k]
        # Do not connect a walk which ends on the wrong side of the wall.
        towards=path[-1,:2]-center[:2]
        if towards@u<.486 or abs(towards@perp(u))>2.75:return
        interior=center.copy()
        # The open village porches are narrow. Keep to the checked walking
        # axis between the counters. Dispatch posts retain a free waiting area.
        interior[:2]-=u*(1.61 if kind=='porch' else 1.21 if kind=='district' else 2.056)
        tail=[center,interior]
        if np.linalg.norm(path[-1,:2]-outside[:2])>.165:tail.insert(0,outside)
        return np.vstack([path,*tail])
