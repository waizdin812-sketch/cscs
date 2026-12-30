"""Outdoor city TV mounted over selected public tower entrances.

Local +Y points indoors, both for handed and mirrored openings. The screen
shares the wall's layout mask and the island CRC. Dimensions here are metres.
"""
from collections import defaultdict
from math import atan2,pi,degrees
import struct
import numpy as np
from region import Local,crc,sample
from citywork import Mesh,cap,box,tube,BRUSH,IRON,BLACK,ALLOY,GOLD
import envelopes

def candidates(p,facades):
    by_column=defaultdict(list)
    for where,recipe in facades.items():
        tr=np.frombuffer(where,'<f4')
        key=tuple(np.rint(tr[[3,11]]*4).astype(int))
        by_column[key].append((tr,recipe))
    for storeys in by_column.values():
        tr,r=min(storeys,key=lambda x:x[0][7])
        if not (r[1] and r[4]) or r[0] in (7,8):continue
        n=len(storeys)
        if n<7:continue
        # Some legacy windows have a negative tangent. Use the inward
        # vector from the actual doorway to place the brackets outside.
        s=Local(p,tr[[3,11,7]],atan2(-tr[2],tr[10]))
        grid=np.array([[s.xy(x,-y) for x in (-4.7,-2.25,0,2.25,4.7)]for y in range(3,32)])
        openair=sample(p.roof,grid)==0
        if not openair[:12,1:4].all() or openair[:19].mean()<.81:continue
        # Some doors open onto broad pedestrian plazas, with the road
        # entering from either side rather than directly in front.
        public=np.array([[s.xy(x,-y)for x in range(-28,29,2)]for y in range(3,40,2)])
        lane=sample(p.road,public)>73
        walk=(sample(p.roof,public)==0)&(sample(p.cost,public)>0)
        if not (lane&walk).any() and walk.mean()<.89:continue
        yield (*s.origin,s.angle,n)

def fit(p,site,storeys,mask,key):
    w=(10.88,11.84,12.16)[min(2,(storeys-7)//2)]
    h=w*9./16.
    # Above the canopy and the building's own name board, between piers.
    z=5.07+h*.5
    centre=site.sub(0.,-1.895,z)
    g,f=Mesh(),Mesh()
    trim=(BRUSH,(.192,.367,.379),(.486,.369,.209))[key%3]
    for a in (-1,1):
        for x in (1.405,4.211,5.571):
            u=a*x
            box(g,68,IRON,u,.622,0,.169,.151,h-.111)
            for high in (-h*.388,0.,h*.391):
                box(g,68,BRUSH,u,1.38,high,.147,1.424,.147)
                box(g,68,IRON,u,1.687,high,.311,.057,.391)
                tube(f,68,BRUSH,(u,.628,high-.273),(u,1.636,high+.382),.05,6)
        box(g,68,trim,0.,.081,a*(h*.5+.129),w+.589,.693,.219)
        box(g,68,IRON,a*(w*.5+.138),.085,0.,.214,.675,h+.069)
        box(g,68,BLACK,a*(w*.5+.031),-.129,0.,.069,.091,h+.091)
        for j in range(17):
            box(f,68,BLACK,a*(w*.5+.245),.019,(j-8)*.271,.042,.407,.103)
    for j in range(5):
        box(g,68,IRON,0.,.461,(j-2)*h*.218,w+.105,.193,.159)
    box(g,69,(.009,.013,.016),0.,.091,0.,w+.096,.461,h+.123)
    # A weatherproof power box, cable runs and service lights on the soffit.
    for x in (-3.465,3.465):
        box(f,68,BRUSH,x,.571,-h*.46,.726,.326,.579)
        tube(f,68,BLACK,(x,.697,-h*.461),(x,1.649,-h*.423),.057,7)
        for dx in (-.223,.223):
            box(f,69,BLACK,x+dx,.024,-h*.5-.242,.332,.261,.038)
            box(f,66,(1.,.792,.457),x+dx,.025,-h*.5-.265,.274,.207,.032)
    # A recessed standby plate remains visible while the first frame is
    # decoding or if the optional video files are removed.
    p.atlas.label(g,'岚湾视界    /    BAY   TV',(0.,-.149,.0),w*.72,h*.26,
                  '#112a36','#f6efe1',style='transit',second='C I T Y    B R O A D C A S T I N G')
    centre.put(g,11,False,detail=0 if mask==7 else mask)
    centre.put(f,1,False,detail=0 if mask==7 else mask)
    screen=centre.sub(0.,-.168)
    p.displays.append((mask,*screen.origin*100.,degrees(site.angle)+90.,w*100.))
    return w,z

def install(p,facades):
    pool=defaultdict(int)
    for mask,records in facades.items():
        for a in candidates(p,records):
            pool[a]|=mask
    ordered=sorted(pool)
    # A stable lottery, without selecting a whole row of neighbours.
    rng=np.random.default_rng(160274)
    rng.shuffle(ordered)
    chosen=[]
    p.displays=[]
    with (p.out.parent/'CityScreens.tsv').open('w')as f:
        for x,y,z,turn,count in ordered:
            mask=pool[x,y,z,turn,count]
            if any(np.hypot(x-u,y-v)<112. and mask&m for u,v,m in chosen):continue
            chosen.append((x,y,mask))
            key=int(rng.integers(0,10**6))
            s=Local(p,(x,y,z),turn)
            w,dz=fit(p,s,count,mask,key)
            print(len(chosen),mask,count,x,y,z,turn,w,dz,sep='\t',file=f)
            for bit in (1,2,4):
                if mask&bit:p.stats['video_towers.'+str(bit)]+=1
            if min(p.stats['video_towers.'+str(m)] for m in (1,2,4))>=14:break
    p.stats['video_candidates']=len(pool)
    print('city displays',len(p.displays),'of',len(pool),'mask counts',[p.stats['video_towers.'+str(m)] for m in (1,2,4)])
    assert 0<len(p.displays)<=96

def towers(p):
    # A later rebuild of the coastline can also use an existing street survey.
    if hasattr(p,'displays'):return
    import union
    catalog={1:envelopes.survey(p.models,p.pages)}
    for mask,version in ((2,'Survey'),(4,'Classic')):
        _,models,pages,_,_=union.scene(p.data,version)
        catalog[mask]=envelopes.survey(models,pages)
        del models,pages
    install(p,catalog)

def save(p,island_crc):
    assert 1<=len(p.displays)<=96
    # The low three bits retain the street survey mask. Bit three identifies
    # a smaller indoor screen, read only near a cinema doorway.
    version=16002 if any(r[0]&8 for r in p.displays) else 16001
    data=b''.join(struct.pack('<i5f',*r)for r in p.displays)
    head=struct.pack('<iIIi',version,island_crc,crc(data),len(p.displays))
    (p.out/'Displays.rdg').write_bytes(head+data)
