"""Map facilities to surveyed entrances in the installed island.

Read the three public address sources used by FLanwan. A four-neighbour
component tests the metre grid rather than the distance to any walkable
island. This is a network test, separate from the UE collision sweeps.
"""
from pathlib import Path
from dataclasses import dataclass
import argparse
import sys
import math
import csv
import re
import cv2
import numpy as np
from audit_landmarks import PROJECT, check, decode, main_component, nearest

# Each service has a distinct primary address. The final token detects
# accidental reordering in Places.tsv or a changed precinct survey.
GROUPS=(
('居住与社区','居民区/2585/晴庭 公寓楼/2435/公寓 村落/2500/村 社区中心/2394/社区中心 公共食堂/2512/食堂 浴室/2509/洗浴 洗衣房/2513/洗衣 公园/2514/公园'),
('商业与文化','菜市场/2447/农贸 鱼市场/2577/鱼市场 超市/2518/超市 便利店/2320/便利店 餐馆/2433/餐馆 银行/2517/银行 邮局/2575/邮政 旅馆/2468/酒店 图书馆/2390/图书馆 电影院/2324/电影院 体育馆/2584/体育馆 广场/2515/广场'),
('教育与医疗','幼儿园/2516/幼儿园 学校/2381/学校 职业培训中心/2525/培训 医院/2456/医院 社区诊所/2399/诊所 急救站/2396/急救站 药房/2444/药房'),
('行政与救援','市政厅/2389/市政厅 警察局/2308/警察局 消防站/2388/消防 海上救援站/2533/海上救援 应急指挥中心/2519/应急指挥 避难所/2521/避难所'),
('交通与港口','环岛公路/2589/环岛公路 桥梁/2571/大桥 公交总站/2454/客运中心 火车站/2383/火车站 铁路货场/2570/货场 机场/2530/机场 直升机停机坪/2583/停机坪 轮渡站/2384/客运港 货运码头/2579/货运码头 渔港/2578/渔港 灯塔/2534/灯塔 加油站/2576/加油站'),
('农业与渔业','农田/2542/农田 果园/2543/果园 温室/2548/温室 畜禽养殖场/2546/畜禽养殖 水产养殖场/2551/水产养殖 灌溉渠/2545/灌溉 种子库/2549/种子库 粮仓/2547/粮仓 冷库/2553/冷库 食品加工厂/2552/食品加工 晒鱼场/2550/晒鱼'),
('工业与维修','造船厂/2537/造船 修船厂/2538/修船 机修厂/松原机修厂/机修厂 汽修厂/2526/汽修 木工坊/2527/木工 建材厂/2528/建材 仓库/2588/仓库 废品回收站/2540/回收'),
('供水、能源与通信','水库/2554/水库 水井/2544/水井 集雨池/2557/集雨池 海水淡化厂/2560/海水淡化 净水厂/2559/净水 水塔/2556/水塔 泵站/2558/泵站 排水渠/2562/排水 污水处理厂/2561/污水 垃圾处理站/2541/垃圾 发电站/2504/核电站 风力发电场/2566/风力 光伏电站/2564/光伏 储能站/2563/储能 变电站/2565/变电 通信基站/2569/通信 广播站/2567/广播 气象站/2568/气象'),
('防灾与储备','防波堤/2536/防波 海堤/2535/海堤 应急物资仓库/2520/物资 饮水供应点/2523/饮水 食品配给站/2524/食品配给 临时安置点/2522/临时安置'))

@dataclass
class Door:
    title:str
    x:float
    y:float
    z:float

def records(root,folder):
    sys.path.append(str(PROJECT/'Tools/IslandBorough'))
    from plots import Blocks
    plots=Blocks(root/'Lanwan/PoliceRoads.bin')
    doors={}
    for key,title,p,yaw in plots.districts:
        if key==44:continue
        a=math.radians(yaw)
        doors[key]=Door(title+'警察局',*(p+[5.5*math.cos(a),5.5*math.sin(a),.0]))
    for q in plots.plots:
        if q.role!=4:
            doors[q.door]=Door(q.name,*q.at(0.,-5.5))
    data=(PROJECT/'Source/Ridge/Posts48.inl').read_text(encoding='utf-8')
    sites=re.findall(r'Add48\(TEXT\("([^"]+)"\),([^)]*)\)',data)
    check(len(sites)==30,'original address count')
    for i,(title,coord) in enumerate(sites):
        doors[2380+i]=Door(title,*map(float,coord.split(',')[:3]))
    with (folder/'Places.tsv').open(encoding='utf-8')as f:
        for i,(num,title,x,y,z) in enumerate(csv.reader(f,delimiter='\t')):
            check(int(num)==2410+i,'address numbering')
            doors[int(num)]=Door(title,float(x),float(y),float(z))
    check(set(doors)==set(range(2307,max(doors)+1)),'non-contiguous doors')
    return doors,plots.plots

def precincts(cost,plots):
    # FLanwan::OpenBlocks runs after the weathered overlay. X is the
    # outward normal in FIslandPrecinct and -Y in the building generator.
    x,y=np.mgrid[-4:5,-5:6]
    for q in plots:
        a=math.radians(q.yaw)
        r=np.floor(1024+q.p[1]+x*math.sin(a)+y*math.cos(a)).astype(int)
        c=np.floor(1024+q.p[0]+x*math.cos(a)-y*math.sin(a)).astype(int)
        cost[r,c]=0

def catalogue(doors):
    names={d.title:k for k,d in doors.items()}
    output={}
    for group,items in GROUPS:
        for body in items.split():
            typ,k,token=body.split('/')
            k=int(k)if k.isdigit()else names[k]
            check(token in doors[k].title and k not in output,body)
            output[k]=(group,typ)
    check(len(output)==88 and len(set(output.values()))==88,'number of distinct services')
    return output

def measure(root,folder,out,strict):
    cv2.setNumThreads(1)
    out.mkdir(exist_ok=True,parents=True)
    h,nav=decode(root,folder)
    land=main_component(h>.42)
    doors,plots=records(root,folder)
    guide=catalogue(doors)
    passed=True
    rows=[]
    for layout in ('Lanwan','Classic'):
        base=np.fromfile(root/layout/'Route.bin','u1').reshape(nav.shape)
        cost=np.where(nav==255,base,nav)
        precincts(cost,plots)
        network=main_component(cost>0)
        total=0
        outside=[]
        for k,d in sorted(doors.items()):
            x,y,z=d.x,d.y,d.z
            c,r=int(1024+x),int(1024+y)
            check(2<=c<4094 and 2<=r<4094,str(k))
            centre=network[r,c]
            dist=math.hypot(c-1023.5-x,r-1023.5-y)if centre else nearest(network,x,y)
            count=int(network[r-1:r+2,c-1:c+2].sum())
            land_cell=land[round((1024+y)*.5),round((1024+x)*.5)]
            ok=bool(centre and dist<=.71)
            if k in guide:
                total+=int(ok)
                passed&=ok
            if not ok:
                outside.append((k,d.title,round(dist,2)))
                if strict:passed=False
            rows.append((layout,k,d.title,*guide.get(k,('','')),round(x,3),round(y,3),round(z,3),int(ok),round(dist,3),count,int(land_cell),int(cost[r,c])))
        print(layout,'facilities',total,'of',len(guide),'all',len(doors)-len(outside),'of',len(doors),'others',outside)
    with (out/'services.tsv').open('w',encoding='utf-8',newline='')as f:
        a=csv.writer(f,delimiter='\t',lineterminator='\n')
        a.writerow('layout id title group service x y z connected distance_m neighbours dry_mainland cost'.split())
        a.writerows(rows)
    return passed

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=PROJECT/'Content/RidgeData')
    cli.add_argument('--overlay',type=Path)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--strict',action='store_true',help='check all public destinations, including other addresses')
    args=cli.parse_args()
    raise SystemExit(0 if measure(args.root,args.overlay or args.root/'Weathered',args.out,args.strict) else 1)
