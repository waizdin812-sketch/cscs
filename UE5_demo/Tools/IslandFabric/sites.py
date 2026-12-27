import struct
"""Lay out village streets against the actual Cook source road mask and playable terrain."""
import cv2
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.spatial import cKDTree
import json,sys
from inventory import load,entries
cv2.setNumThreads(1)
def height(h,xy):
    return map_coordinates(h,np.moveaxis((np.asarray(xy)[...,::-1]+1024)*.5,-1,0),order=1,mode='nearest')
def margins(mask):
    contours,_=cv2.findContours((mask>127).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    for loop in contours:
        if len(loop)<46:continue
        p=gaussian_filter1d(loop[:,0].astype(float),2.1,axis=0,mode='wrap')-1023.5
        d=np.roll(p,-2,0)-np.roll(p,2,0)
        d/=np.maximum(.001,np.linalg.norm(d,axis=1)[:,None])
        # Orient so positive local Y goes inland, away from the road.
        n=np.c_[-d[:,1],d[:,0]]
        x,y=(p+2*n+1024).astype(int).clip(0,4095).T
        if np.mean(mask[y,x])>127:d=-d;n=-n
        yield p,d,n

def parcels(data,mask,h,models,pages,out):
    lan=data/'Lanwan'
    cost=np.fromfile(lan/'Route.bin','u1').reshape(4096,4096)
    roof=np.fromfile(lan/'Navigator/Roof.bin','u1').reshape(cost.shape)
    reserve=np.uint8((cost!=4)|(mask>62)|(roof!=0))
    for name in ('Journeys','Life'):
        raw=(data/'Union'/(name+'.bin')).read_bytes()
        a=4 if name=='Journeys' else 0
        count,=struct.unpack_from('<i',raw,a);a+=4
        for _ in range(count):
            if name=='Journeys':
                _,_,n=struct.unpack_from('<3i',raw,a);a+=12;motor=True
            else:
                n,motor,_,_=struct.unpack_from('<4i',raw,a);a+=16
            pts=np.frombuffer(raw,'<f4',3*n,a).reshape(n,3)[:,:2]/100+1024;a+=12*n
            cv2.polylines(reserve,[np.int32(pts)],False,1,6 if motor else 3)
        assert a==len(raw)
        print(name,count)
    doors=np.loadtxt(lan/'Doors.tsv',delimiter='\t',usecols=(2,3),max_rows=243)
    objects=[]
    for _,_,k,i,m,r in entries(pages):
        if k not in (0,1,3,10,11,12,14) or m in (13,24):continue
        x,y=r[[9,17]]
        if x==0 and y==0:continue
        objects.append((x,y))
    for x,y in objects:cv2.circle(reserve,(round(x)+1024,round(y)+1024),12,1,-1)
    for x,y in doors:cv2.circle(reserve,(round(x)+1024,round(y)+1024),48,1,-1)
    # Reserve the new western approach, including its verges.
    for _,_,k,i,m,r in entries(pages):
        if k==5 and m==28:
            v=models[i][0]
            pts=v[:,[0,2]]@r[[6,8,14,16]].reshape(2,2).T+r[[9,17]]
            cv2.polylines(reserve,[np.int32(pts+1024)],False,1,10)
    clearance=cv2.distanceTransform(1-reserve,cv2.DIST_L2,5)
    options=[]
    for j,(p,d,n) in enumerate(margins(mask)):
        x,y=(p-2*n+1024).astype(int).clip(0,4095).T
        ok=(mask[y,x]>170)&((np.roll(d,7,0)*np.roll(d,-7,0)).sum(1)>.90)
        for setback in (10,15,21):
            centers=p+n*setback
            x,y=np.int32(centers+1024).clip(0,4095).T
            idx=np.where(ok&(clearance[y,x]>8.6))[0][::3]
            if not len(idx):continue
            uv=np.mgrid[-6:7:2,-5:6:2].reshape(2,-1).T
            xy=centers[idx,None]+uv[:,0:1]*d[idx,None]+uv[:,1:]*n[idx,None]
            z=height(h,xy)
            front=centers[idx]-n[idx]*4
            street=height(h,p[idx])
            walk=p[idx,None]+np.linspace(0,setback-4,17)[None,:,None]*n[idx,None]
            heights=height(h,walk)
            grad=np.max(abs(np.diff(heights,axis=1)),axis=1)/(setback-4)*16
            x,y=np.int32(walk[:,3:]+1024).clip(0,4095).transpose(2,0,1)
            good=(z.min(1)>1.6)&(np.ptp(z,axis=1)<1.16)&(grad<.14)&(cost[y,x].min(1)>0)&(mask[y,x].max(1)<85)
            for a in np.where(good)[0]:
                ix=idx[a];floor=max(z[a].max()+.08,heights[a,-1]+.09)
                if floor-heights[a,-1]>.62:continue
                options.append([*centers[ix],floor,*d[ix],setback,j,ix,np.ptp(z[a]),street[a]])
    opt=np.array(options)
    print('options',opt.shape)
    # Favour a walkable neighbourhood on both sides of a road; leave stretches of open country.
    tree=cKDTree(opt[:,:2])
    buckets=tree.query_ball_point(opt[:,:2],94)
    score=np.array([sum(opt[b,5]==10)+len(b)*.35 for b in buckets])/(1+opt[:,8])
    towns=[];plots=[]
    for a in np.argsort(-score):
        center=opt[a,:2]
        if any(np.linalg.norm(center-t[0])<285 for t in towns):continue
        lots=[]
        for row in sorted(opt[buckets[a]],key=lambda x:x[5]+5*x[8]+np.linalg.norm(x[:2]-center)*.12):
            if any(np.linalg.norm(row[:2]-b[:2])<18 for b in lots):continue
            start=row[:2]-np.array([-row[4],row[3]])*row[5]
            if any(np.linalg.norm(start-b[:2])<11 for b in lots):continue
            lots.append(row)
            if len(lots)>=18:break
        if len(lots)<5:continue
        towns.append((center,lots))
        for b in lots:plots.append([len(towns),*b])
        if len(towns)==40:break
    print('towns',len(towns),len(plots))
    im=Image.fromarray(np.uint8(np.where((cost!=0)[:,:,None],[52,84,69],[21,38,48])))
    im.paste('#9ea59b',mask=Image.fromarray(mask))
    im=im.resize((1024,1024));dr=ImageDraw.Draw(im)
    for x,y in doors:
        u,v=(np.array([x,y])+1024)/4;dr.rectangle((u-1,v-1,u+1,v+1),fill='#85c3f9')
    for j,(c,rows) in enumerate(towns):
        print(j+1,len(rows),np.round(c,1),rows[0][2:6].round(3))
        for b in rows:
            u,v=(b[:2]+1024)/4;dr.rectangle((u-1,v-1,u+1,v+1),fill='#ffb042')
        u,v=(c+1024)/4;dr.text((u+5,v-16),str(j+1),fill='white')
    im.save(out/'villages.png')
    (out/'lots.json').write_text(json.dumps(plots,indent=1))
    return plots
if __name__=='__main__':
    data,road,out=map(Path,sys.argv[1:])
    h,M,P=load(data/'Union')
    parcels(data,np.array(Image.open(road).convert('RGB'))[:,:,0],h,M,P,out)
