"""Select a whole block before placing a precinct. Units are metres."""
import numpy as np
from scipy.ndimage import maximum_filter,minimum_filter
from scipy.spatial import cKDTree
from pathlib import Path
import json

def blocks(centres,h,space,clear,road,doors):
    from scipy.ndimage import distance_transform_edt
    lots=np.array(json.loads((Path(__file__).parent/'IslandFabric/lots.json').read_text()))
    homes=cKDTree(np.vstack([lots[:,1:3],[p[:2] for k,(_,p) in doors.items() if k<=243]]))
    street=distance_transform_edt(road!=1)*2
    plots=minimum_filter(clear,13)[::2,::2].astype(bool)
    top=maximum_filter(h,5)
    slopes=top-minimum_filter(h,5)
    can_build=plots&(space>=8)&(slopes<=.85)&(h>2.6)
    groups=[]
    for number,(label,cx,cy) in enumerate(centres):
        urban=label in ('北铸','松原','黄莺','明湾','海峡','空港','南埠','鹭溪','西汀')
        trade=['商店','饭店','住宅']
        if urban:
            venues=['游戏厅','网吧','电影院','酒吧','工厂']
            trade.extend([venues[number%5],venues[(number+2)%5]])
        if number:trade.insert(2,'警察局' if urban else '警务所')
        best=None
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            y,x=np.nonzero(can_build[max(0,(cy+1024)//2-246):(cy+1024)//2+246,
                                     max(0,(cx+1024)//2-246):(cx+1024)//2+246])
            x+=max(0,(cx+1024)//2-246)
            y+=max(0,(cy+1024)//2-246)
            r=np.hypot(x*2-1023.5-cx,y*2-1023.5-cy)
            valid=(x>28)&(x<2019)&(y>28)&(y<2019)&(r<490)
            for prior in groups:
                valid&=np.hypot(x*2-1023.5-prior[2][1][0],y*2-1023.5-prior[2][1][1])>295
            x=x[valid];y=y[valid]
            score=r[valid].copy()
            for idx in range(len(trade)):
                i=x-6*dy*(idx-2);j=y+6*dx*(idx-2)
                a=i+5*dx;b=j+5*dy
                good=can_build[j,i]&(space[b,a]>=6)&(space[j+3*dy,i+3*dx]>=6)
                grade=abs(h[b,a]-top[j,i])
                good&=(grade<.70)&(abs(h[j+3*dy,i+3*dx]-top[j,i])<.41)
                score[~good]=np.inf
                score+=slopes[j,i]*78+grade*36+np.minimum(street[b,a],110)*.37
            if not np.isfinite(score).any():continue
            short=np.argsort(score)[:320]
            near=homes.query(np.column_stack((x[short],y[short]))*2-1023.5)[0]
            score[short]+=np.minimum(near,250)*.6
            k=short[np.argmin(score[short])]
            if best is None or score[k]<best[0]:best=(score[k],x[k],y[k],dx,dy)
        if best is None:raise ValueError('no buildable street for '+label)
        _,x,y,dx,dy=best
        yaw=round(np.degrees(np.arctan2(dy,dx)))
        row=[]
        for idx,kind in enumerate(trade):
            i=x-6*dy*(idx-2);j=y+6*dx*(idx-2)
            p=np.array([i*2-1023.5,j*2-1023.5,top[j,i]+.085])
            row.append((kind,p,yaw))
            space[j-3:j+4,i-3:i+4]=0
        groups.append(row)
        at=row[2][1]
        print('block',label,at.round(1),yaw,'centre',round(np.linalg.norm(at[:2]-[cx,cy])),
              'near',round(homes.query(at[:2])[0]),'street',round(street[y+5*dy,x+5*dx]),*trade)
    return groups
