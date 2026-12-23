"""Stationary two-handed pistol stance and closed camera path for Ridge."""
import csv,math
from cast_timeline import road
from cast_plant import neutral_frame

def orbit(art,seq,poses,route):
    frame=neutral_frame(seq)
    path=art/'route.csv'
    x,y,base_z=map(float,route[frame][:3])
    # Preserve the original shot's camera height independently of boot height.
    z=road(x,y)
    stance=poses[frame]
    count=480
    radius=353.
    with path.open('w',newline='') as out:
        writer=csv.writer(out)
        for i in range(count+1):
            a=math.tau*(i/count-1/8)
            writer.writerow([x,y,base_z,0,x+4,y,z+91,x+4+radius*math.cos(a),
                             y+radius*math.sin(a),z+117,0,0,0,0,int(i==0)])
    with (art/'takes.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['章节','动作','来源','片段','源起帧','源末帧','起帧','末帧'])
        writer.writerow(['手枪环拍','平瞄','UAL',seq[frame][1],seq[frame][2],seq[frame][2],0,count])
    return [stance]*(count+1)
