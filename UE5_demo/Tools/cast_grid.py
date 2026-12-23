"""Composite four synchronized FBX renders without resizing the source frames."""
from pathlib import Path
import subprocess,os,sys,csv
from PIL import Image,ImageDraw,ImageFont

ff=os.environ['FF']
actors=sys.argv[2:]
assert len(actors)==4
zh=ImageFont.truetype(sys.argv[1],39)
en=ImageFont.truetype('/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',33)
colors=['#b6e9fd','#c5eca5','#ffce92','#f7b9df']
rows=list(csv.reader((Path(actors[0])/'scene/Ridge/Art/takes.csv').open(encoding='utf-8-sig')))[1:]
args=[ff,'-nostdin','-hide_banner','-loglevel','error','-filter_complex_threads','8']
filters=[]
for j,actor in enumerate(actors):
    folder=Path(actor)/'studio'
    assert all((folder/f'{i:05d}.jpg').is_file() for i in range(1681)), actor
    args+=['-threads','3','-framerate','30','-i',str(folder/'%05d.jpg')]
    filters.append(f'[{j}:v]scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[base{j}]')
args+=['-f','rawvideo','-pix_fmt','rgba','-s','580x576','-r','30','-i','pipe:0','-i',actors[0]+'/chapters.txt']
filters.append('[4:v]split=4[l0][l1][l2][l3]')
for j in range(4):
    filters.append(f'[l{j}]crop=580:144:0:{144*j}[id{j}]')
    filters.append(f'[base{j}][id{j}]overlay=40:38:shortest=1[t{j}]')
filters.append('[t0][t1][t2][t3]xstack=inputs=4:layout=0_0|1920_0|0_1080|1920_1080,drawbox=x=1917:y=0:w=6:h=2160:c=0x15202B:t=fill,drawbox=x=0:y=1077:w=3840:h=6:c=0x15202B:t=fill[out]')
args+=['-filter_complex',';'.join(filters),'-map','[out]','-map_chapters','5','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-threads','16','-c:v','libx264','-preset','veryfast','-crf','16','-g','30','-movflags','+faststart','Grid4K.mp4']
with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
    total=0
    for row in rows:
        a=Image.new('RGBA',(580,576))
        d=ImageDraw.Draw(a)
        for j,actor in enumerate(actors):
            y=j*144
            d.rounded_rectangle((0,y,570,y+136),radius=14,fill=(12,23,34,213))
            d.rectangle((0,y+12,6,y+124),fill=colors[j])
            d.text((30,y+14),actor.upper(),font=en,fill=colors[j])
            d.text((30,y+66),row[0][:2]+'   /   '+row[1],font=zh,fill='white')
        pixels=a.tobytes()
        assert int(row[6])==total
        for i in range(int(row[6]),int(row[7])+1):
            proc.stdin.write(pixels)
            total+=1
        print(total,row[1],flush=True)
    proc.stdin.close()
    assert proc.wait()==0 and total==1681
