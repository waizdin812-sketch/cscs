"""Long views of the real facades, airfields, slipways and bridge decks.

Only retain large faces. Keep source axes and page centres identical so
the painted centreline, deck and pier each change detail on their own
stream boundary. A reduced mesh is shared by every instance of its
original, including identical slab panels on both sides of the island.
"""
import struct
import numpy as np
from collections import Counter
from functools import lru_cache
from flightpath import bases

def landmarks(p):
    n=len(p.pool)
    tally=Counter()
    fields=bases(p)
    @lru_cache(None)
    def reduced(model,category):
        data=p.pool[model]
        nv,ni=struct.unpack_from('<ii',data)
        vert=np.frombuffer(data,'<f4',nv*11,8).reshape(-1,11)
        idx=np.frombuffer(data,'<i4',ni,8+44*nv).reshape(-1,3)
        xyz=vert[:,:3]
        # Skip interiors, ironmongery, safety covers and small trim.
        if np.max(np.ptp(xyz,axis=0))<(1.176 if category==2 else 2.296):return
        a,b,c=np.moveaxis(xyz[idx],1,0)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        threshold=(4.271,2.863,.298,1.247,1.81)[category]
        chosen=area>threshold
        if category==3:
            # Keep the complete silhouette of long curved shells such
            # as a water tower or a parked airliner's outer skin.
            chosen|=(area>.443)&(np.max(np.ptp(xyz,axis=0))>8.16)
        if not chosen.any():return
        count=np.count_nonzero(chosen)
        if count==len(idx):return model,nv,count
        selected,mapped=np.unique(idx[chosen].ravel(),return_inverse=True)
        v=vert[selected].copy()
        f=mapped.reshape(-1,3)
        # A daylight material shared by facade strips and roof edges.
        # Use hard normals on trimmed sheets, as on the source model.
        return p.intern(v,f),len(v),count

    for (kind,x,y,layout),group in list(p.groups.items()):
        if kind not in (10,11):continue
        air=any(abs(u)<655. and -465.<v<83. for u,v in
            (s.local(np.array([x,y]))for s in fields))
        target=(22,x,y,layout)
        for row in group:
            model,mat=struct.unpack_from('<ii',row)
            if model<0 or mat in (12,17,19,32,34,63,66,67,71,74):continue
            cat=0
            if mat in (8,28,60,61,52,56):cat=1
            if mat in (68,69,55):cat=3
            if mat in (18,38,70):cat=4
            if air and mat in (59,69,61,68):cat=2
            result=reduced(model,cat)
            if not result:continue
            code,nv,nf=result
            tint=struct.unpack_from('<3f',row,12)
            if cat==4:tint=(.42,.56,.637)
            finish=51 if mat not in (72,73) else mat
            p.groups[target].append(struct.pack('<ii4f',code,finish,-1.,*tint)+row[24:])
            tally['aerial_records']+=1
            tally['aerial_triangles']+=nf
            tally['aerial_vertices']+=nv
            if air:tally['airport_triangles']+=nf
    tally['aerial_megabytes']=round(sum(map(len,p.pool[n:]))/1048576.)
    print('plazas and infrastructure',tally)
    p.stats.update(tally)
