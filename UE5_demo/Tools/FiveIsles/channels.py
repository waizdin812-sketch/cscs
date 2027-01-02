"""Common station limits of the seven long spans and their ship channels.

Work on the packed road *instances*, to keep the exact same surface, line
markings and collision curves as the transport survey. The original paired
columns are superseded only when the corresponding long spans are present.
"""
from pathlib import Path
import struct
import numpy as np
from scipy.spatial import cKDTree

# Ends on stay bridges retain ordinary approach bearings. Elsewhere the
# arch feet, anchorages or truss bearings include the end foundations.
SPANS={
 'fly':(56,'56_60',540,936),
 'copper':(57,'56_57',684,990),
 'sail':(61,'36_61',432,864),
 'firn':(63,'63_20',828,1296),
 'larch':(51,'51_45',1224,1476),
 'brass':(55,'54_55',828,1008),
 'inlet':(61,'61_62',378,612)}

def piers(links):
    for tag,(ward,key,a,b) in SPANS.items():
        gap=18 if tag in ('sail','firn') else 0
        for station in range(a+gap,b-gap+1,18):
            yield key,station,links[key].at(station)

def clear(links,data,report=None):
    # Identify the ordinary pier by both its member dimensions and its
    # anchor on the 18 m grid. Expect exactly one at each station.
    points=list(piers(links))
    grid=cKDTree([p for _,_,p in points])
    match={}
    size,pages=struct.unpack_from('<2i',data)
    at=8
    pierset=set()
    for index in range(size):
        nv,ni=struct.unpack_from('<2i',data,at)
        v=np.frombuffer(data,'<f',11*nv,at+8).reshape(-1,11)
        if 30<=nv<=420 and ni>=120:
            # Stored axes use Y up. A paired pier has a single 1.75 m
            # wide cap, two round piles below and no above-deck material.
            if (abs(v[:,0].max()-.875)<.001 and abs(v[:,0].min()+.875)<.001 and
                abs(v[:,1].max()+.685)<.002 and v[:,1].min()<=-2. and
                v[:,2].max()>2.8 and v[:,2].min()<-2.8):
                pierset.add(index)
        at+=8+44*nv+4*ni
    start=at
    pieces=[]
    for j in range(pages):
        k,x,y,flags,count=struct.unpack_from('<5i',data,at)
        end=at+20+88*count
        if k==10:
            rows=np.frombuffer(data,'<f',22*count,at+20).reshape(-1,22)
            ids=rows.view('<i')
            cand=np.flatnonzero((ids[:,1]==81)&(rows[:,2]>0.))
            if cand.size:
                dist,near=grid.query(rows[cand][:,[9,17,13]])
                remove=np.zeros(count,dtype=bool)
                for i,d,t in zip(cand,dist,near):
                    if d>.037:continue
                    assert ids[i,0] in pierset,(points[t],ids[i,0],d)
                    assert t not in match,points[t]
                    remove[i]=True
                    match[t]=ids[i,0],d
                if np.any(remove):
                    kept=rows[~remove]
                    if len(kept):pieces.append(struct.pack('<5i',k,x,y,flags,len(kept))+kept.tobytes())
                    at=end
                    continue
        pieces.append(data[at:end])
        at=end
    assert at==len(data)
    if report:
        with (report/'open-water.tsv').open('w') as f:
            for i,(key,station,xyz) in enumerate(points):
                print(key,station,*xyz.round(4),*match.get(i,(-1,-1.)),file=f,sep='\t')
    if len(match)!=len(points):raise ValueError(('pier survey',len(match),[p for i,p in enumerate(points) if i not in match][:6]))
    print('open channels',len(SPANS),'ordinary foundations replaced',len(match))
    return b''.join([struct.pack('<2i',size,len(pieces)),data[8:start],*pieces])

