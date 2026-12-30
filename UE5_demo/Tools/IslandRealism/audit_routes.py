"""Offline counterpart of Lan::Solve's metre grid and endpoint selection.

Report disconnected cells separately from physically distant buildings.
Inside a building a blocked cell may be correct. The relevant failure for
the street guide is an unreachable or too distant centre for an address.
"""
import argparse
import csv
import math
from pathlib import Path
import re
import numpy as np
import cv2
from region import height
from audit_services import records,precincts,Door,decode,check,PROJECT

def builtins(folder):
    names=(folder/'VillageNames.inl').read_text(encoding='utf-8')
    body=(folder/'Lanwan.cpp').read_text(encoding='utf-8')
    body=body.split('namespace MapSites',1)[1].split('static constexpr int BaseKey=',1)[0]
    body=body.replace('#include "VillageNames.inl"',names)
    rows=re.findall(r'\{(-?[.\d]+),(-?[.\d]+),TEXT\("([^"]+)"\)\}',body)
    check(len(rows)>12,'map key list')
    return {-10000-i:Door(title,float(x),float(y),.0) for i,(x,y,title)in enumerate(rows)}

def directory(data,overlay):
    doors,plots=records(data,overlay)
    rows=(data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines()
    for i,row in enumerate(rows):
        key,title,x,y,z=row.split('\t')
        check(int(key)==i+1 and i+1 not in doors,'legacy door number')
        doors[i+1]=Door(title,float(x),float(y),float(z))
    doors.update(builtins(PROJECT/'Source/Ridge'))
    return doors,plots

def endpoints(cost,doors):
    count,regions,stats,_=cv2.connectedComponentsWithStats(np.uint8(cost!=0),connectivity=4)
    primary=np.argmax(stats[1:,cv2.CC_STAT_AREA])+1
    for key,door in sorted(doors.items(),reverse=True):
        x,y=door.x,door.y
        col,row=math.floor(x+1024),math.floor(y+1024)
        y0,x0=max(0,row-12),max(0,col-12)
        sample=regions[y0:row+13,x0:col+13]
        j,i=np.nonzero(sample)
        # Use strict distance < 1200 cm and row-major tie resolution.
        a,b=i+x0-1023.5,j+y0-1023.5
        d=(a*100-x*100)**2+(b*100-y*100)**2
        nearest=-1 if len(i)==0 else int(np.argmin(d))
        if nearest<0 or d[nearest]>=1200**2:
            yield key,door,'outside',-1.,None,None,0
        else:
            group=sample[j[nearest],i[nearest]]
            result='ok' if group==primary else 'separate'
            yield key,door,result,math.sqrt(d[nearest])*.01,a[nearest],b[nearest],stats[group,cv2.CC_STAT_AREA]

def audit(data,overlay,out):
    cv2.setNumThreads(1)
    terrain,nav=decode(data,overlay)
    doors,plots=directory(data,overlay)
    # Only the first 243 old addresses have built doorways. The entries
    # hidden behind the planned-lot filter are grounded at map load.
    keys=range(244,2307)
    xy=np.array([(doors[k].x,doors[k].y) for k in keys],dtype='f')
    for k,z in zip(keys,height(terrain,xy)):doors[k].z=float(z)
    out.mkdir(exist_ok=True,parents=True)
    passed=True
    for mode in ('Lanwan','Classic'):
        cost=np.fromfile(data/mode/'Route.bin',dtype='u1').reshape(nav.shape)
        np.copyto(cost,nav,where=nav!=255)
        precincts(cost,plots)
        def service(k):return 'place' if k<0 else 'built' if k<=243 else 'plan' if k<2307 else 'public'
        rows=[]
        with (out/(mode+'.tsv')).open('w',encoding='utf-8',newline='')as f:
            write=csv.writer(f,delimiter='\t',lineterminator='\n').writerow
            write('id title x y z result gap cell_x cell_y component'.split())
            for k,d,code,delta,a,b,size in endpoints(cost,doors):
                item=k,d.title,d.x,d.y,d.z,code,round(delta,3),a,b,size
                write(item);rows.append(item)
        with (out/(mode+'.txt')).open('w',encoding='utf-8')as f:
            for key in ('public','built','plan','place'):
                group=[a for a in rows if service(a[0])==key]
                bad=[a for a in group if a[5]!='ok']
                far=[a for a in group if a[5]=='ok'and a[6]>4.92]
                passed&=not bad and not far
                print(mode,key,'reachable',len(group)-len(bad),'of',len(group),'far',len(far))
                for a in bad+far:print(*a,sep='\t',file=f)
    return passed

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--root',type=Path,default=PROJECT/'Content/RidgeData')
    args.add_argument('--overlay',type=Path)
    args.add_argument('--out',type=Path,required=True)
    args.add_argument('--strict',action='store_true')
    cli=args.parse_args()
    tested=audit(cli.root,cli.overlay or cli.root/'Weathered',cli.out)
    raise SystemExit(int(cli.strict and not tested))
