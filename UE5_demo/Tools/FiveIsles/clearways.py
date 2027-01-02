"""Apply a vehicle clearance survey only to the new through routes.

The old commuting tracks are samples, not surveyed traffic lanes. An
ordinary car can catch a verandah corner or brush a kerb at an inherited
turn. Exclude the obstructed public knots and individual private driveways
before planning, preserving the indices and the old schedule itself.
"""
from pathlib import Path
import csv
import numpy as np

def filename(net):
    if net.city.classic:return 'ClassicAccess.tsv'
    return 'SurveyAccess.tsv' if net.city.survey else 'CityAccess.tsv'

def signature(net):
    edition='classic' if net.city.classic else 'services'
    return f'{edition}\t{net.city.crc}\t{len(net.p)}\t{len(net.city.stops)}'

def record(net,probes,out):
    """Condense the UE footprint test into an input for later rebakes."""
    seen=set()
    reasons={}
    with probes.open() as f:
        for row in csv.reader(f,delimiter='\t'):
            label=row[0].partition(':')[0]
            if label.startswith('l'):continue  # optional lateral tests
            if label[0] not in 'nad':raise ValueError(label)
            seen.add(label)
            if int(row[8]):continue
            flag=('body' if int(row[6]) else 'surface' if float(row[5])<.78
                  else 'step' if float(row[7])>31.99 else 'grade')
            reasons.setdefault(label,set()).add(flag)
    for k in range(len(net.p)):
        if f'n{k}' not in seen:raise ValueError(f'unmeasured city knot {k}')
    with (out/filename(net)).open('w',newline='') as f:
        print(signature(net),file=f)
        for code in sorted(reasons,key=lambda s:(s[0],*map(int,s[1:].split('_')))):
            print(code,','.join(sorted(reasons[code])),file=f,sep='\t')

def condition(net,src):
    mask=np.zeros(len(net.p),dtype=bool)
    exclusions=set()
    with (src/filename(net)).open() as f:
        if f.readline().rstrip()!=signature(net):raise ValueError('city clearance survey is stale')
        for row in f:
            label,why=row.rstrip().split('\t')
            if label[0]=='n':
                mask[int(label[1:])]=True
            elif label[0] in 'ad':
                k,j=map(int,label[1:].split('_'))
                exclusions.add((label[0],k,j))
            else:raise ValueError(label)
    road=net.graph
    road.data[np.repeat(mask,np.diff(road.indptr))|mask[road.indices]]=0.
    road.eliminate_zeros()
    net.gt=road.T.tocsr()
    # Parking at the two old viaduct landings now has new private
    # manoeuvres. The roster keeps them for their original owners. Do
    # not sell the obsolete cut across the barrier as a visitor route.
    from bridgeparking import spaces
    private=spaces(net.city.survey) if not net.city.classic else {}
    for kind,table in [('a',net.tobay),('d',net.frombay)]:
        for code,options in table.items():
            table[code]=[edge for i,edge in enumerate(options)
                         if net.city.stops[code].bay not in private and (kind,code,i) not in exclusions and not mask[edge[0]]]
    print('clearance',filename(net),'closed knots',int(mask.sum()),'closed driveways',len(exclusions))

