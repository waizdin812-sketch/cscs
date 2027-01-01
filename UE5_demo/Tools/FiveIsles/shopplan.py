"""Lay out a sales floor around the *measured* ingress and duty routes.

Use the installed boutique as survey input. Do not move the counter, call
points, room doors or stairs to make a larger display fit. Each unit gets
a full size article first, then the secondary bay is fitted around it.
"""
from pathlib import Path
import math,sys,csv
from collections import Counter
import cv2
import numpy as np
from scipy.spatial import cKDTree
from shopware import *
import shoplight
from parcels import Plans,Plot
from wardplots import loadplan
from floorcheck import measure,rooms
from marketstalls import MARKETS

RES=24

def lines(file):
    with file.open(encoding='utf-8') as f:yield from csv.reader(f,delimiter='\t')

def box(x,y,w,d):
    return np.array([[x+a*w*.5,y+b*d*.5] for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])

class Aisle:
    def __init__(self,h,limit,nodes):
        self.width=h.width;self.depth=limit
        self.origin=np.array([h.width*.5,.0])
        self.route=np.zeros((round(limit*RES),round(h.width*RES)),'u1')
        self.solid=np.zeros_like(self.route)
        for kind,xy,height,_ in h.bins[0]:
            if height<.125:continue
            self.paint(self.solid,xy)
            if kind==12:
                # The closed pose alone does not reserve a moving leaf.
                for hinge in (xy[0],xy[-1]):
                    cv2.circle(self.solid,self.ij(hinge),round(RES*1.547),1,-1)
        for point in nodes:
            if abs(point[2]-h.z)>.188:continue
            u,v=h.local(point[:2])
            if abs(u)<h.width*.5 and -.833<=v<=limit+.829:
                cv2.circle(self.route,self.ij((u,v)),round(.836*RES),1,-1)
        self.paint(self.route,box(.0,limit*.5,2.31,limit))
        self.paint(self.route,box(.0,1.139,3.75,2.377))
        self.paint(self.route,box(.0,limit-.799,h.width,1.654))
        cv2.rectangle(self.route,(0,0),self.route.shape[::-1],1,round(1.029*RES))
        self.pieces=[]
        self.refresh()
    def ij(self,p):
        return np.rint((np.asarray(p)+self.origin)*RES).astype(np.int32)
    def paint(self,b,q):
        cv2.fillConvexPoly(b,cv2.convexHull(self.ij(q)),1)
    def refresh(self):
        # Leave a full browsing and seated circulation gap to either side.
        gap=cv2.distanceTransform(1-self.solid,cv2.DIST_L2,5)/RES
        self.good=(gap>=.917)&(self.route==0)
        self.free=cv2.distanceTransform(self.good.astype('u1'),cv2.DIST_L2,5)/RES
    def assign(self,model,off,dest,lift,screen=.0):
        # Evaluate both principal directions. The margins come from the
        # actual vertices including the glass, chair backs and an open book.
        vertices=np.vstack([np.asarray(v)[:,[0,2,1]] for v,t in model.parts.values() if v])
        lo=vertices.min(0);hi=vertices.max(0)
        assert lo[2]>-.061 and hi[2]<2.681,(dest,lo,hi)
        w,d=hi[:2]-lo[:2]
        best=None
        for j in (0,1):
            dx,dy=(w,d) if j==0 else (d,w)
            size=tuple(2*np.ceil((np.asarray([dx,dy])*.5+.061)*RES).astype(int)+1)
            ok=cv2.erode(self.good.astype('u1'),np.ones(size[::-1],'u1'),borderType=cv2.BORDER_CONSTANT,borderValue=0)
            y,x=np.nonzero(ok)
            if not len(x):continue
            xx=x/RES-self.origin[0]
            yy=y/RES
            # Trading counters face the queue. The long side of a booth
            # or bookcase can instead align with the sightline from outside.
            rank=((xx-dest[0])**2+1.319*(yy-dest[1])**2)**.5
            rank-=.77*np.minimum(self.free[y,x],1.87)
            rank+=.63*(off!=j)
            rank+=.837*(np.sign(xx)!=np.sign(dest[0]))
            if screen:rank+=.412*(yy<screen)
            n=rank.argmin()
            if best is None or rank[n]<best[0]:
                best=rank[n],xx[n],yy[n],dx,dy,j
        if best is None:return
        _,x,y,dx,dy,axis=best
        yaw=axis*(pi*.5 if x<0. else -pi*.5)
        if not axis and lift:yaw=pi
        self.paint(self.solid,box(x,y,dx+.029,dy+.029))
        self.pieces.append((x,y,dx,dy,hi[2]))
        self.refresh()
        return x,y,yaw,(lo+hi)*.5

def stock(ground,h,deed,nodes,report):
    p=Plot(ground,h.k,(*h.xy,h.z),h.a)
    mode=deed.plan;v=deed.bias
    shelf_start=h.depth-7.245 if deed.floors>1 else h.depth-min(6.48,max(4.593,h.depth*.297+.254*(v%3)))
    a=Aisle(h,shelf_start,nodes)
    shoplight.rails(p,h,deed,shelf_start)
    knee=shelf_start*.52
    targets=((-deed.lean*2.034,3.052),(deed.lean*2.121,knee+.771),
        (-deed.lean*2.841,shelf_start-2.965),(deed.lean*2.049,2.832),
        (-deed.lean*h.width*.273,4.477),(deed.lean*h.width*.31,shelf_start-3.15))
    target_count=3+int(h.width>=15.9)+int(shelf_start>=11.682)+int(shelf_start>=13.1)
    if mode in ('toy','design','tea'):target_count+=1
    selected=[]
    for i in range(9):
        item=island_key(mode,v,i)
        if i>=6:item='menu'
        if len(selected)>=target_count or (item=='menu' and item in selected):continue
        shape=suite(item,mode,(v+i)%3)
        place=a.assign(shape,(i+v//7)%2,targets[i%len(targets)],False,4.76 if item=='facing' else .0)
        if place is None:continue
        x,y,theta,centre=place
        u=x-centre[0]*cos(theta)+centre[1]*sin(theta)
        w=y-centre[0]*sin(theta)-centre[1]*cos(theta)
        p.put(shape,u,w,.033,theta,k=13,dry=True)
        selected.append(item)
        print(h.code,mode,item,*np.round((u,w,theta,*a.pieces[-1][2:]),4),sep='\t',file=report)
    p.checkpath('shopway'+str(h.code),[(.0,1.123,.0),(.0,shelf_start-.957,.0)],.228)
    p.shot(str(h.code)+'_entry',.0,1.297,.0,90,-9,hour=13.26)
    p.shot(str(h.code)+'_back',.0,shelf_start-.941,.0,270,-7,hour=12.59)
    if selected:
        x,y,dx,dy,height=a.pieces[0]
        p.shot(str(h.code)+'_fixture',.0,max(1.191,y-1.645),.0,
            math.degrees(math.atan2(min(y-1.191,1.645),x)),-11.,hour=14.47)
    return a,selected

def load_paths(files):
    points=[]
    for source in files:
        for row in lines(source):
            if len(row)==4:points.append(tuple(map(float,row[1:])))
    nodes=np.array(points)
    return nodes,cKDTree(nodes[:,:2])

def decorate(source,plots,dest,proof,*qa):
    cv2.setNumThreads(1)
    deeds={d.code:d for k in range(15,65) for d in loadplan(plots,k)[0] if d.person<2}
    tables=Plans(dest,proof,'Shopfitting')
    nodes,index=load_paths(qa)
    parts,_=measure([source],rooms([source]))
    assert set(deeds)=={h.code for h in parts}
    summary=Counter()
    with (proof/'furniture.tsv').open('w') as f,(proof/'bays.tsv').open('w') as report:
        for h in sorted(parts,key=lambda row:row.code):
            route=nodes[index.query_ball_point(h.origin,36.)]
            a,display=stock(tables,h,deeds[h.code],route,f)
            summary.update(display)
            print(h.code,h.name,deeds[h.code].plan,len(display),*display,sep='\t',file=report)
            print(h.code,h.name,len(display),*display,flush=True)
    print('units',sum(summary.values()),summary)
    tables.end()

if __name__=='__main__':decorate(*map(Path,sys.argv[1:]))

