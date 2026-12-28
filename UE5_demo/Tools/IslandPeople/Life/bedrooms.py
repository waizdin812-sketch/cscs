"""Bind the measured edge of furnished beds to compatible homes.
Takes the output directory of IslandFabric/rebuild.py (compiled/) and the
staged Citizens directory. A replaced layout is rejected in game by door,
landing, floor and room number checks. All lengths passed to UE are cm.
"""
from pathlib import Path
import numpy as np
import csv,struct,sys,math
from collections import Counter

def read(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t'))

def bake(base,stage,data=None):
    slots=[]
    def append(key,flat,room,approach,at,pillow,out,width,cat):
        # Panelled village rooms and the mezzanine have no safe place
        # to swing a foot outward. Leave through the unobstructed end.
        if cat in (2,3):
            out=-pillow
            feet=at+out*1.395
            mirrored=2
        else:
            feet=at+out*(width*.5+.325)-pillow*.36
            assert abs(np.dot(out,pillow))<1e-3
            mirrored=int(np.cross(out,pillow)[2]<0)
        yaw=math.degrees(math.atan2(out[1],out[0]))
        if len(room)==0:room=[feet]
        if np.linalg.norm(room[-1]-feet)>.035:room.append(feet)
        assert len(room)<=6
        assert max(np.linalg.norm(p-feet) for p in room)<12.
        slots.append((key,flat,cat,mirrored,len(room),np.stack([approach,*room]).ravel()*100,yaw,width*100))
    rows=read(base/'households.tsv')
    residents=read(base/'tenants.tsv')
    for i,(h,r) in enumerate(zip(rows,residents,strict=True)):
        door,level,plan,side=(int(h[k]) for k in ['door','level','plan','side'])
        assert (door,level,plan,side)==tuple(int(r[k]) for k in ['door','level','plan','side'])
        matrix=np.array([float(h['m'+str(j)]) for j in range(12)]).reshape(3,4)
        ex=side*matrix[:,0];ey=matrix[:,1]
        at=lambda x,y:matrix[:,3]+ex*x+ey*y
        entry=at(2.172,-3.57)
        assert np.linalg.norm(entry-[float(r[k]) for k in 'xyz'])<1.e-3
        room=[at(3.966,-1.953),at(4.131,-.058),at(4.182,1.672),at(4.228,2.31)]
        if plan in (1,3,4):
            append(door,i,room,entry,at(5.354,5.369),ey,-ex,1.569,0)
        else:
            room+=[at(4.29,3.89)]
            append(door,i,room,entry,at(5.373,5.407),ex,-ey,1.438,0)
        if plan==4:
            append(door,i,[at(3.868,-3.456),at(3.612,-4.416),at(3.71,-4.831)],entry,at(5.599,-5.743),-ex,ey,1.278,1)
    rank=Counter()
    for lot,r in enumerate(read(base/'parcels.tsv')):
        town=int(r['town'])
        kind=r['type']
        order=rank[town];rank[town]+=1
        if kind not in ('home','shop'):continue
        plan=(lot*3+order//3+town)%(8 if kind=='home' else 3)
        x,y,z,c,s,door=[float(r[v]) for v in ['x','y','z','c','s','door']]
        origin=np.array([x,y,z]);ex=np.array([c,s,0.]);ey=np.array([-s,c,0.])
        entry=origin+ex*door-4.*ey
        if kind=='home':
            ex*=np.sign(door)
            at=lambda x,y:origin+ex*x+ey*y
            if plan in (0,3,5):
                append(10000+lot,-1,[at(.34,.17),at(-1.5,.41),at(-2.56,.67)],entry,at(-2.65,2.54),ey,ex,1.429,2)
            else:
                append(10000+lot,-1,[at(.34,.17),at(-.89,.58),at(-.99,1.93)],entry,at(-2.59,2.66),-ex,-ey,1.429,2)
        else:
            at=lambda x,y:origin+ex*x+ey*y+np.array([0.,0.,3.495])
            append(10000+lot,-1,[at(1.93,-.94),at(-1.56,-.85),at(-3.31,.217)],entry,at(-3.531,2.275),ey,-ex,1.429,3)
    if data is not None:
        from plots import Blocks
        borough=Blocks(data/'Lanwan/PoliceRoads.bin')
        for plot in borough.plots:
            if plot.kind!='flat':continue
            w=4.85 if plot.urban else 4.15
            hand=1 if math.sin(plot.angle)>.51 else -1
            at=lambda x,y:plot.at(hand*x,y,0.)
            # Hinged entry and a second opening at the rear of the galley.
            entry=plot.at(-.74,-3.281,0.)
            room=[at(.13,-.9),at(-1.39,-.51),at(-1.4,.63),at(-w+2.42,1.318)]
            append(plot.door,-2,room,entry,at(-w+1.37,2.186),
                   plot.rot[:,1],hand*plot.rot[:,0],1.363,4)
    stage.mkdir(parents=True,exist_ok=True)
    print('beds',len(slots),Counter(x[2] for x in slots),'sides',Counter(x[3] for x in slots))
    with (stage/'RestSites.bin').open('wb') as f:
        f.write(struct.pack('<2i',13812,len(slots)))
        for door,flat,kind,mirror,n,v,yaw,width in slots:
            f.write(struct.pack('<5i2f',door,flat,kind,mirror,n,yaw,width))
            f.write(v.astype('<f4').tobytes())
            if door==28 and flat==57:print('park apt',v.round(1),mirror,yaw)
if __name__=='__main__':bake(*map(Path,sys.argv[1:]))
