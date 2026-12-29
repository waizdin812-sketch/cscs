"""Join the current exterior door survey with the exact furniture recipe.

Bed routes follow the same local coordinates used by IslandPeople/Life/
bedrooms.py. A street revision can translate a whole cottage, change its
interior plan or replace a shop with an agricultural building. Never infer
which family lives there from the order models were packed in.
"""
from math import degrees,atan2
import numpy as np
import struct
from region import crc

def entrances(rows,doors):
    positions=np.array([r[5:]for r in rows],float)
    c,s=positions[:,3:].T
    offsets=np.array([int(k[1])*.89 if k[0] in ('home','shop')else 0 for k in rows])
    entry=positions[:,:3]+np.stack([c*offsets+s*4,s*offsets-c*4,0*offsets],axis=1)
    dist=np.linalg.norm(entry[:,None]-doors[None,:,:3],axis=2)
    lot=dist.argmin(1)
    assert len(set(lot))==len(lot)==len(doors)
    assert np.max(dist.min(1))<.03 and np.max(abs(np.stack([s,-c],axis=1)-doors[lot,3:]))<.006
    return {10000+index:row for index,row in sorted(zip(lot,rows)) if row[0] in ('home','shop')}

def sleeping_place(address,row):
    style,hand,trade,plan,design,x,y,z,c,s=row
    a=np.array([x,y,z],float)
    ex=np.array([c,s,0.],float);ey=np.array([-s,c,0.],float)
    sill=a+(.89*hand)*ex-4*ey
    def at(x,y):return a+ex*x+ey*y
    if style=='home':
        kind=2
        ex*=hand
        if plan in (0,3,5):
            route=[at(.34,.17),at(-1.5,.41),at(-2.56,.67)]
            centre,direction=at(-2.65,2.54),-ey
        else:
            route=[at(.34,.17),at(-.89,.58),at(-.99,1.93)]
            centre,direction=at(-2.59,2.66),ex
    else:
        assert style=='shop'
        kind=3
        a[2]+=3.495
        route=[at(1.93,-.94),at(-1.56,-.85),at(-3.31,.217)]
        centre,direction=at(-3.531,2.275),-ey
    feet=centre+1.395*direction
    if np.linalg.norm(route[-1]-feet)>.035:route.append(feet)
    bearing=degrees(atan2(direction[1],direction[0]))
    return struct.pack('<5i2f',address,-1,kind,2,len(route),bearing,142.9)+(np.array([sill,*route])*100.).astype('<f4').tobytes()

def revise(p,base,sites):
    # Preserve all flat, shared-room and row-house bytes including their
    # address IDs and measured mattress widths. Write the current rural set
    # in door order, in the same place in the assignment priority list.
    tag,n=struct.unpack_from('<2i',base)
    assert tag==13812
    cursor=8;result=[];added=False
    for _ in range(n):
        key,flat,kind,mirror,steps=struct.unpack_from('<5i',base,cursor)
        end=cursor+28+12*(1+steps)
        if kind not in (2,3):result.append(base[cursor:end])
        elif not added:
            result.extend(sleeping_place(key,row) for key,row in sites.items())
            added=True
        cursor=end
    assert added and cursor==len(base)
    payload=struct.pack('<2i',tag,len(result))+b''.join(result)
    header=struct.pack('<4I',16001,crc((p.data/'Union/Fabric.rdg').read_bytes()),crc(base),crc(payload))
    (p.out/'Households.rdg').write_bytes(header+payload)
    return payload
