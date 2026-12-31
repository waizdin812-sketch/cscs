"""Re-set 11 table aisles and 84 upstairs vanities without replacing
the original island art. Runtime checks the survey CRC and the mesh IDs.
"""
import struct
import sys
import zlib
import numpy as np
from atlas import store,DATA
from pathlib import Path
from town_doors import overlay,payload

def changes(models):
    # Each of these dining rooms was fitted out as one mesh per finish.
    # Move both benches, legs, table, dishes and the place settings together.
    for mid,components in [
        (.14,(105,106,108,109)),(.25,(623,624,626,627)),(-.9,(721,722,723,724)),
        (.41,(238,239,241,242)),(-.39,(260,261,262,263))]:
        for model in components:
            vertices,tris=models[model]
            x,y,z=vertices[:,[0,2,1]].T
            pick=(abs(x-mid)<1.082)&(y>.794)&(y<4.813)&(z<.933)
            # The centre of the table moves 1.315 m from the axis. Both
            # wall returns are preserved even in the narrowest café.
            yield model,pick,1.,np.sign(mid)*1.315-mid
    for model in range(10509,10514):
        v,ix=models[model]
        x,y,z=v[:,[0,2,1]].T
        # Compress the desks across the row only. Preserve blackboard,
        # lectern, and the positions of books and chair legs on their desks.
        for sign in (-1.,1.):
            yield model,(y<5.88)&(sign*x>.041),.85,sign*.457

def bake(dest,proof):
    raw=payload(DATA/'Weathered')
    order=[]
    ids=set()
    portals=[]
    for kind,mask,models,page in overlay(raw,order):
        if mask!=1 or kind not in (10,15):continue
        for slot in np.flatnonzero(page[:,0].view('<i4')==3170):
            row=page[slot]
            ids.add(row[[9,13,17]].tobytes())
    assert len(ids)==84
    cases=[]
    for kind,mask,models,page in overlay(raw,order):
        if mask!=1 or kind not in (10,15):continue
        for slot,row in enumerate(page):
            if row[[9,13,17]].tobytes() not in ids:continue
            model=int(row[:1].view('<i4')[0])
            v=models[model][0]
            assert model>=0 and abs(v[:,0]).max()<.831 and abs(v[:,2]).max()<.64,(slot,model)
            cases.append((order[0],slot,model,1342))
    shifts=[]
    proof.mkdir(parents=True,exist_ok=True)
    with (proof/'moves.tsv').open('w') as out:
        for model,mask,scale,dx in changes(models):
            v,tris=models[model]
            # Never split a triangle where two unrelated fixtures meet.
            flags=mask[tris]
            assert flags.any() and np.all(flags.max(axis=1)==flags.min(axis=1)),(model,mask.sum(),flags.shape)
            delta=np.diff(np.r_[0,mask.astype('i1'),0])
            for a,b in zip(np.flatnonzero(delta==1),np.flatnonzero(delta==-1)):
                shifts.append((model,len(v),a,b,round(scale*1000),round(dx*1000)))
            print(model,mask.sum(),scale,dx,sep='\t',file=out)
    buf=bytearray(struct.pack('<iIii',1,zlib.crc32(raw),len(shifts),len(cases)))
    for rec in shifts:buf.extend(struct.pack('<6i',*rec))
    for rec in cases:buf.extend(struct.pack('<4i',*rec))
    print('furniture',len(shifts),'records',len(cases),'relocated',len(ids))
    store(dest/'Clearances.bin',buf)
if __name__=='__main__':bake(*map(Path,sys.argv[1:3]))
