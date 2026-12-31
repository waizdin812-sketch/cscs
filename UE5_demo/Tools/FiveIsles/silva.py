"""One deterministic forest cell for every terrain face pair.
Tree, vigour, understory and density share a uint16. The decoder uses the
same terrain triangles as the movement mesh, including in narrow valleys.
"""
from pathlib import Path
import sys
import numpy as np
import cv2
from PIL import Image

from atlas import store
from land import ORIGIN,EDGE,PITCH,sample_world
from districts import WARDS
from routes import HAMLETS,DOCKS
from northarc import AXIS as RUNWAY
from northarc import ORIGIN as AXLE

SIDE=EDGE-1

def grow(data,dest,review):
    dest.mkdir(parents=True,exist_ok=True)
    review.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(880359)
    rows,cols=np.ogrid[:SIDE,:SIDE]
    x=(ORIGIN+2.+cols*PITCH).astype('f4')
    y=(ORIGIN+2.+rows*PITCH).astype('f4')
    dims=(SIDE,SIDE)
    def noise(n):
        return cv2.resize(rng.standard_normal((n,n),dtype='f4'),dims,interpolation=cv2.INTER_CUBIC)
    def random():return rng.random(dims,dtype='f4')
    def box(x1,y1,w,d):
        return (abs(x-x1)<w)&(abs(y-y1)<d)
    def four(a,fn):
        return fn(fn(a[:-1,:-1],a[1:,:-1]),fn(a[:-1,1:],a[1:,1:]))
    src=np.load(data)
    face=src['h'];z=.5*(face[:-1,1:]+face[1:,:-1])
    wet=four(src['wet'],np.maximum)
    slope=four(src['slope'],np.maximum)
    region=src['region'][:-1,:-1]
    ward=src['ward'][:-1,:-1]
    present=four(src['mat'],np.minimum)>0
    land=present&(region>0)&(z>.46)&(wet<.1)&(slope<.573)&~box(1024.,1024.,2052.,2052.)
    margin=cv2.distanceTransform((src['road']==0).astype('u1'),cv2.DIST_L2,5)
    road=four(margin,np.minimum)*4
    clear=land&(road>=4.)
    # Keep turning aprons, doorways, flight approaches, boardwalks and
    # secondary urban corridors clear. Street tree sites are placed separately.
    north=region==1;west=region==2;east=region==3;south=region==4
    paving=np.zeros(dims,'u1')
    def apron(a,b,wx,wy):
        x1,y1=round((a-ORIGIN)/4),round((b-ORIGIN)/4)
        dx,dy=round(wx/4),round(wy/4)
        paving[max(0,y1-dy):y1+dy,max(0,x1-dx):x1+dx]=1
    for w in WARDS:apron(w.x,w.y,130,123)
    for name,(_,a,b,_) in HAMLETS.items():apron(a,b,74.,66.)
    for a,b,_,_ in DOCKS.values():apron(a,b,74,75)
    u=(x-AXLE[0])*np.cos(RUNWAY)+(y-AXLE[1])*np.sin(RUNWAY)
    v=(y-AXLE[1])*np.cos(RUNWAY)-(x-AXLE[0])*np.sin(RUNWAY)
    strip=(abs(u)<1670.)&(v> -146.)&((v<278.)|((u> -553.)&(u<209.)&(v<332.)))
    apron(6068,-3892,265,204)
    clear&=(paving==0)&~strip
    del u,v,margin
    water=cv2.distanceTransform(((wet<.1)&(z>.96)).astype('u1'),cv2.DIST_L2,5)*4.
    basin=noise(84)*.53+noise(169)*.429+noise(416)*.34
    local=noise(283)
    cliff=1.-np.clip((slope-.319)*3.91,0.,1.)
    ridge=(y< -2160.)&~west
    # Climate and aspect shift stand density gradually. The high passes
    # remain exposed. The low western valley is kept open for farming.
    tree=np.full(dims,-1,'i2')
    moist=np.clip(1.-water/62.,0.,1.)
    selector=local*.72+.67*random()
    probability=np.zeros(dims,'f4')
    shelter=np.clip(.61+.62*basin,.0,1.36)
    probability[north]=(.514*shelter*np.clip((249.+local*14.-z)/86.,0,1.))[north]
    probability[west]=(.123*shelter+.098*moist)[west]
    probability[east]=(.196*shelter+.039*moist)[east]
    probability[south]=(.473*shelter*np.clip((z+1.)/17.,.311,1.))[south]
    tree[north]=np.select([selector>.89,selector<-.431],[1,2],default=0)[north]
    tree[north&((water<45.)|(ward==60)|(ward==63))&(selector<.74)]=12
    tree[north&(z>182.)&(selector<-.11)]=14
    tree[north&(z>250.)]=-1
    tree[west]=np.select([selector<-.49,selector<.42,selector<1.1],[15,6,4],default=5)[west]
    tree[west&(water<43.)]=3
    tree[east]=np.select([selector<-.63,selector<.16,selector<1.113],[6,15,7],default=4)[east]
    tree[east&(water<55.)]=np.where(selector<.6,3,11)[east&(water<55.)]
    tree[(east|west)&ridge&(selector>.17)]=12
    tree[south]=np.select([selector<-.68,selector<.35,selector<1.16],[13,11,10],default=9)[south]
    tree[south&((water<61.)|(z<13.))]=9
    tree[south&(water<26.)&(z<7.)&((ward==55)|(ward==42)|(ward==51)|(ward==43))]=8
    probability[(tree==8)]*=2.17
    tree[~clear|(road<8.)|(random()>probability*cliff)|(slope>.503)]=-1
    # Field boundaries and fruit rows follow the farming belt, not the
    # random stand pattern. Rows keep their identity across sector edges.
    hedge=((cols+rows//7)%37==2)|((rows+cols//12)%27==3)
    grain=clear&west&(slope<.157)&(z>8.)&(z<79.)&((ward==23)|(ward==24)|(ward==27))&(local<.847)
    fruit=clear&((ward==25)|(ward==17))&(slope<.144)&(z>17.)&(road>8.)&(local<.231)
    tree[grain]=-1
    tree[grain&hedge&(road>8.)&(random()<.391)]=6
    tree[fruit]=-1
    tree[fruit&(rows%2==0)&(cols%2==1)&(random()<.963)]=5
    tone=np.rint(np.clip(3.91+noise(119)*1.1+random()*2.55-1.28-.011*np.maximum(z-120,0),0,7)).astype('u2')
    ground=np.where(north,np.where(local>.46,5,0),np.where(west,4,np.where(east,6,3)))
    ground[grain]=1
    ground[(west|east)&(water<28.)&(z<17.)]=2
    ground[south&((z<12.)|(slope>.416))]=4
    ground[(local<-.729)&(water>=31.)&~grain]=7
    fill=np.rint(np.clip(7.2+noise(512)*3.712+local*.792-slope*8.1,1,15))
    fill[grain|((water<28.)&(ground==2))]=14
    ground[~clear|(slope>.49)|(north&(z>237.))]=-1
    # Paths remain clear even when a jittered root is near a tile edge.
    bits=np.where(tree>=0,(tree+1)+(tone<<5),0).astype('<u2')
    bits|=np.where(ground>=0,((ground+1)<<8)+(fill.astype('u2')<<12),0).astype('<u2')
    assert not ((bits>0)&(strip|(paving!=0)|(road<4.))).any()
    assert bits.shape==dims
    store(dest/'Forest.bin',bits.tobytes())
    print('Trees',int(np.sum(tree>=0)),'floor',np.sum(ground>=0),'compressed', (dest/'Forest.bin').stat().st_size)
    print('Distribution',np.bincount(tree[tree>=0]).tolist(),np.bincount(ground[ground>=0]).tolist())
    with (review/'stands.tsv').open('w',encoding='utf8') as log:
        for w in WARDS:
            hit=(ward==w.key)
            trees=np.bincount(tree[hit&(tree>=0)],minlength=16)
            print(w.key,w.name,trees.sum(),np.sum(hit&(ground>=0)),*trees,sep='\t',file=log)
    paint=np.full(dims+(3,),[32,58,69],dtype='u1')
    paint[land]=[162,171,114];paint[grain]=[196,174,88];paint[present&(paving>0)]=[217,207,176]
    colours=np.array([(34,75,69),(66,111,60),(105,126,57),(114,134,61),(78,100,50),(132,159,71),
        (80,103,59),(83,106,63),(61,118,102),(99,139,36),(20,84,49),(45,108,63),
        (63,88,67),(59,145,90),(118,103,70),(154,88,42)],'u1')
    paint[tree>=0]=colours[tree[tree>=0]]
    paint[present&(road<2.)]=[229,197,123]
    Image.fromarray(paint).resize((1536,1536),Image.Resampling.BOX).save(review/'habitat.png')
    with (review/'Forest.views').open('w',encoding='utf8') as log:
        for w in WARDS:
            if w.key in (57,59,62,65) or not np.any((ward==w.key)&(tree>=0)):continue
            near=cv2.blur((tree>=0).astype('f4'),(9,9))
            j,i=np.unravel_index(np.argmax(near*((ward==w.key)&(slope<.18)&(tree<0)&land)),dims)
            xx=x[0,i];yy=y[j,0]
            if not land[j,i]:continue
            z0=sample_world(face,xx,yy)
            if w.key in [16,18,21,24,25,28,29,33,36,44,47,49,50,51,53,55,58,60,64]:
                print('trail'+str(w.key),xx,yy,-round(z0+.25,3),(w.key*37)%360,4,11.25,0,sep='\t',file=log)
                print('ridge'+str(w.key),xx-14,yy,-round(z0+29.,3),11.,-23,16.1,0,sep='\t',file=log)
        for k in [19,23,29,31,41,46,53,55,58,64,65]:
            w=WARDS[k-15]
            print('town'+str(k),w.x,w.y,-(w.z+64),-25,-23,17.,0,sep='\t',file=log)
if __name__=='__main__':grow(*map(Path,sys.argv[1:4]))

