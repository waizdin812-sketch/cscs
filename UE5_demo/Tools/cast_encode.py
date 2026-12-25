"""Encode consecutive UE frames with an unobtrusive bilingual shot index."""
import csv,json,subprocess,sys,hashlib,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
t=Path(sys.argv[1]);ff=os.environ['FF']
studio='--studio' in sys.argv
rows=list(csv.reader((t/'takes.csv').open(encoding='utf-8-sig')))[1:]
assert rows and int(rows[0][6])==0
assert all(int(a[7])+1==int(b[6]) for a,b in zip(rows,rows[1:]))
print('takes',len(rows),'unique',len({r[3] for r in rows}))
print('by source',{s:len({r[3] for r in rows if r[2]==s}) for s in {r[2] for r in rows}})
zh=ImageFont.truetype(sys.argv[2],30)
en=ImageFont.truetype('/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',18)
def badge(row):
    seq,title,source,clip,*_=row
    img=Image.new('RGBA',(413,100))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((0,0,405,95),radius=8,fill=(8,18,21,205))
    d.rectangle((0,0,5,95),fill=(206,239,121,255))
    family={'Library':'CAST   /   LIBRARY','Pistol':'GASP   /   PISTOL','Rifle':'GASP   /   RIFLE','UAL':'QUATERNIUS   /   UAL'}[source]
    d.text((22,12),seq[:2]+'   •   '+family,font=en,fill='#cef18e')
    d.text((21,43),title,font=zh,fill='white',stroke_width=1)
    a=np.asarray(img)
    return (a[:,:,2::-1].astype('f'),a[:,:,3:].astype('f')/255)
badges=[badge(r) for r in rows]
def data(i):
    if '--solo' in sys.argv:
        return (Path('shot4/Ridge/Saved/Encounter')/f'{i:05d}.bgra').read_bytes()
    if studio:
        with Image.open(Path('studio')/f'{i:05d}.jpg') as shot:
            return shot.convert('RGBA').tobytes('raw','BGRA')
    cam,k=(1,i) if i<545 else (2,i-545) if i<1041 else (3,i-1041)
    return (Path(f'shot{cam}/Ridge/Saved/Encounter')/f'{k:05d}.bgra').read_bytes()
def timecode(n):
    s,ms=divmod(round(n/30*1000),1000)
    return f'{s//3600:02}:{s//60%60:02}:{s%60:02},{ms:03}'
subs=[];marks=[';FFMETADATA1']
for r in rows:
    subs.append(f'{len(subs)+1}\n{timecode(int(r[6]))} --> {timecode(int(r[7])+1)}\n{r[0]}  ·  {r[1]}\n')
for ch in dict.fromkeys(r[0] for r in rows):
    group=[r for r in rows if r[0]==ch]
    marks+=['[CHAPTER]','TIMEBASE=1/30','START='+group[0][6],'END='+str(int(group[-1][7])+1),'title='+ch]
Path('chapters.txt').write_text('\n'.join(marks))
Path('Gign.srt').write_text('\n'.join(subs),encoding='utf-8-sig')
html=(t/'view.html').read_text().replace('__DATA__',json.dumps(rows,ensure_ascii=False))
if studio:html=html.replace('UE 5.6.1','FBX 离线预览').replace('Gign.mp4','Studio.mp4').replace('路面','地面')
Path('Studio.html' if studio else 'Watch.html').write_text(html)
args=[ff,'-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','30','-i','pipe:0','-i','chapters.txt','-map','0:v','-map_chapters','1','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','12','-preset','veryfast','-crf','16','-g','24','-movflags','+faststart','Gign.mp4']
distinct=set();j=0
if studio:args[-1]='Studio.mp4'
with subprocess.Popen(args,stdin=subprocess.PIPE) as p:
    for i in range(int(rows[-1][7])+1):
        buf=data(i)
        assert len(buf)==1920*1080*4,i
        distinct.add(hashlib.md5(buf).digest())
        im=np.frombuffer(bytearray(buf),dtype=np.uint8).reshape((1080,1920,4))
        if i>int(rows[j][7]):j+=1
        rgb,a=badges[j]
        roi=im[36:136,40:453,:3]
        roi[:]=roi*(1-a)+rgb*a
        p.stdin.write(im)
        if i%240==0:print('encoded',i)
    p.stdin.close()
    assert p.wait()==0
print('distinct frames',len(distinct))
