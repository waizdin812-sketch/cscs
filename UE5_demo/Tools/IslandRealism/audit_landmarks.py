"""Read the actual installed Ridge region without modifying the original surveys.

Call directly with python audit_landmarks.py. --overlay permits a staging
directory to be checked before installation. Requires numpy and OpenCV.
"""
import argparse
import re
import struct
import zlib
from pathlib import Path
import numpy as np
import cv2

PROJECT=Path(__file__).resolve().parents[2]
HEIGHTS=2049**2
CELLS=4096**2

def check(ok,what):
    if not ok:
        raise ValueError(what)

def payload(folder):
    data=(folder/'Island.rdg').read_bytes()
    if len(data)==16:
        tag,n,crc,count=struct.unpack('<iiIi',data)
        check(tag==-16001 and 0<n<384*1024**2 and 1<count<=32,'island header')
        parts=[folder/f'Island.{i:02}.rdg' for i in range(count)]
        check(all(0<f.stat().st_size<50000000 for f in parts),'island part size')
        data=b''.join(f.read_bytes() for f in parts)
        check(len(data)==n and zlib.crc32(data)==crc,'island parts')
    n,crc=struct.unpack_from('<iI',data)
    check(0<n<=704*1024**2,'uncompressed size')
    raw=zlib.decompress(data[8:])
    check(len(raw)==n and zlib.crc32(raw)==crc,'island checksum')
    return raw

def decode(root,folder,*,include_clearance=False):
    raw=payload(folder)
    version,district,key,masks=struct.unpack_from('<iIIi',raw)
    check(16001<=version<=16012 and 0<=masks<=512,'version/masks')
    check(zlib.crc32((root/'DistrictSurfaces.bin').read_bytes())==district,'district checksum')
    survey=bytearray()
    for i in range(16):
        part=(root/'Union'/f'Map{i:02}.rdg').read_bytes()
        size=struct.unpack_from('<I',part,4)[0]
        block=zlib.decompress(part[8:])
        check(len(block)==size,'height page')
        survey.extend(block)
        if len(survey)>=16+4*HEIGHTS:
            break
    old=np.frombuffer(survey,'<f4',HEIGHTS,16).reshape(2049,2049)
    check(zlib.crc32(old)==key,'terrain checksum')
    k=16
    previous=-1
    for _ in range(masks):
        batch,n,span=struct.unpack_from('<iii',raw,k)
        check(previous<batch<512,'unordered district masks')
        previous=batch
        check(0<n<=10_000_000 and span==(n+7)//8,'mask size')
        k+=12+((span+3)//4)*4
    if version>=16002:
        for _ in range(3):
            _,n=struct.unpack_from('<ii',raw,k)
            check(n>=0,'revision count')
            k+=8+16*n
    dz=np.frombuffer(raw,'<i2',HEIGHTS,k).reshape(2049,2049)
    h=old+.01*dz.astype('f')
    overlay=np.frombuffer(raw,'u1',CELLS,k+2*HEIGHTS+2).reshape(4096,4096)
    if include_clearance:
        clear=np.frombuffer(raw,'u1',CELLS,k+2*HEIGHTS+2+2*CELLS).reshape(4096,4096)
        return h,overlay.copy(),clear.copy()
    return h,overlay.copy()

def main_component(mask):
    _,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(mask),connectivity=4)
    i=int(stats[1:,cv2.CC_STAT_AREA].argmax())+1
    return labels==i

def nearest(mask,x,y):
    a,b=int(x+1024),int(y+1024)
    i,j=max(a-392,0),max(b-392,0)
    rr,cc=np.nonzero(mask[j:b+393,i:a+393])
    return np.hypot(cc+i-1023.5-x,rr+j-1023.5-y).min(initial=np.inf)

def verify(root,folder):
    cv2.setNumThreads(1)
    h,overlay=decode(root,folder)
    src=(PROJECT/'Source/Ridge/Posts48.inl').read_text(encoding='utf-8')
    sites=re.findall(r'Add48\(TEXT\("([^"]+)"\),([^)]*)\)',src)[:6]
    check(len(sites)==6,'door list')
    dry=main_component(h>.42)
    passed=True
    print('layout\tid\tplace\tbase_m\teffective_m\theight_m\tfloor_m\tmainland\tmain_walk\tpassed')
    for layout in ('Lanwan','Classic'):
        base=np.fromfile(root/layout/'Route.bin','u1').reshape(4096,4096)
        cost=np.where(overlay==255,base,overlay)
        connected=main_component(cost>0)
        for k,(title,coords) in enumerate(sites):
            x,y,z,_,_=map(float,coords.split(','))
            a,b=int(x+1024),int(y+1024)
            i,j=a//2,b//2
            u,v=(x+1024)*.5-i,(y+1024)*.5-j
            ground=np.array([1-v,v]) @ h[j:j+2,i:i+2] @ np.array([1-u,u])
            land=dry[round((1024+y)*.5),round((1024+x)*.5)]
            walk=connected[b,a]
            before=nearest(base,x,y)
            after=nearest(connected,x,y)
            ok=bool(walk and land and after<=.71 and abs(ground-z)<.26)
            passed&=ok
            print(layout,2380+k,title,f'{before:.3f}',f'{after:.3f}',f'{ground:.3f}',
                  f'{z:.3f}',int(land),int(walk),int(ok),sep='\t')
    return passed

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=PROJECT/'Content/RidgeData')
    cli.add_argument('--overlay',type=Path)
    args=cli.parse_args()
    raise SystemExit(0 if verify(args.root,args.overlay or args.root/'Weathered') else 1)
