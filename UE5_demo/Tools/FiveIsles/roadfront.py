"""Bake the inter-district settlements into the standard island catalogue.

Selection and architecture are stable across stages. Keep the entrance
number of a house independent of its sales counter, its clerk or layout.
"""
from collections import Counter
from pathlib import Path
import math,sys,csv,time
import numpy as np
from parcels import Plans
from laybys import read_sites
from caravan import lots
from postmarks import assign,DEPARTMENTS,SUPPORT,HOME
from verges import parcel_frame
from placards import sort_type,issue
from streetroofs import construct
from entryways import Address
from trailrooms import Space,family

def numbers(program):
    return sort_type([a.sign for plot in program for a in plot.doors]+['维修休息车站加油停车卫生小卖店服务'])

def arrival(plot,ground,h,b):
    points=[]
    route=plot.approach(h)
    for u,v in route:points.append((u,v,.0))
    if h.lot.elevated:
        points.extend([(*h.at(h.entry,-1.176),.0),(*h.at(h.entry,-.49),.036)])
    else:points.extend([(*h.at(h.entry,-2.491),.0),(*h.at(h.entry,-1.62),b.elevation)])
    ground.checkpath('arrive'+str(h.key),points,.532)
    b.front.shot('arrival'+str(h.key),h.entry,-3.455,.16,91.,-8.,hour=13.134)
    b.front.shot('front'+str(h.key),h.entry,1.167,.0,90.+((h.theme%3)-1)*12.4,-11.,hour=14.327)
    if h.floors>1:
        b.front.shot('back'+str(h.key),b.well,h.d-8.263,.0,-90.,-11.,hour=12.31)

def stats(b):
    n=sum(len(rows) for rows in b.pages.values())
    geo=sum(map(len,b.meshes))
    return len(b.meshes),len(b.pages),n,geo,n*88+geo+20*len(b.pages)+8

def build(selection,out,qa,stage,filterkey=''):
    start=time.monotonic()
    schedule=assign(lots(selection))
    cases=numbers(schedule)
    print('letters',len(cases),'opened',len(schedule),flush=True)
    book=Plans(out,qa,'ZZRoadside')
    issue(book,cases)
    activity=Counter()
    with (qa/'units.tsv').open('w',encoding='utf8') as rows,(qa/'groups.tsv').open('w',encoding='utf8') as runs:
        for i,block in enumerate(schedule):
            lot=block.lot
            if filterkey and lot.link not in filterkey.split(','):continue
            p=parcel_frame(book,lot)
            previous=len(book.tests)
            for h in block.doors:
                if stage=='residential' and h.job not in HOME:continue
                try:
                    entry=Address(p.shift(h.x,h.y,.0,h.angle),h)
                    b=construct(entry,h,cases)
                    arrival(block,p,h,b)
                    for level in range(h.floors):
                        sp=Space(b,h,level)
                        if h.job in HOME or (h.sign and level>0):family(sp)
                        elif stage!='residential':
                            from stops import business
                            business(sp,cases)
                    activity[h.job]+=1
                    x,y,z=b.front.p
                    print(h.key,block.label,block.ward,h.module,h.coat,h.job,h.floors,h.plan,h.theme,h.circuit,
                          h.title,h.sign or '-',h.entry,h.side,b.well,h.w,h.d,x,y,z,b.front.a,
                          file=rows,sep='\t')
                except Exception:
                    print(h,flush=True)
                    raise
            line='stop_'+str(block.rank)
            p.shot(line,-.78,-lot.start,lot.z-lot.doorbase+.198,88.2,-1.,hour=15.17)
            p.shot(line+'roof',lot.size[0]*.43,-lot.start-5.,lot.z-lot.doorbase+17.295,117.,-25.,hour=13.447)
            print(block.label,len(book.tests)-previous,file=runs,sep='\t')
            if i%75==74:
                models,pages,instances,geo,raw=stats(book.b)
                print('built',i+1,len(book.ids),models,pages,instances,'geometry',geo,'raw',raw,
                      round(time.monotonic()-start,1),flush=True)
    print('states',stats(book.b),len(book.rows),activity,flush=True)
    book.end()

if __name__=='__main__':build(*map(Path,sys.argv[1:4]),*sys.argv[4:])
