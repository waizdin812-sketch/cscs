"""Build original inventory sprites from vector primitives. Pillow + DejaVu Sans Bold."""
import argparse
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont

args = argparse.ArgumentParser()
args.add_argument('output', type=Path)
args.add_argument('--font', default='DejaVuSans-Bold.ttf')
opt = args.parse_args()
src = Path(__file__).resolve().parents[1] / 'Source/Ridge/AmmoTypes.inl'
labels = re.findall(r'RIDGE_PACK\(\w+,\d+,TEXT\("(.+?)弹药包"\)', src.read_text(encoding='utf8'))
assert len(labels) == 35
S = 3
atlas = Image.new('RGBA', (2560, 1600))
def xy(*v): return tuple(round(i*S) for i in v)
def paint(shape, colors, start, end, axis=1):
    mask = Image.new('L', tile.size)
    shape(ImageDraw.Draw(mask))
    ramp = Image.new('RGB', tile.size)
    brush = ImageDraw.Draw(ramp)
    palette = [bytes.fromhex(c) for c in colors.split()]
    for i in range(tile.width):
        pos = min(1,max(0,(i/S-start)/(end-start)))*(len(palette)-1)
        j = min(int(pos),len(palette)-2)
        col = tuple(round(a+(b-a)*(pos-j)) for a,b in zip(palette[j],palette[j+1]))
        brush.line((0,i,tile.width,i) if axis else (i,0,i,tile.height),col)
    tile.paste(ramp,mask=mask)
def poly(points,col):
    p = [xy(x,y) for x,y in points]
    if ' ' not in col: d.polygon(p,'#'+col);return
    h = [y for x,y in points]
    paint(lambda b:b.polygon(p,255),col,min(h),max(h))
def line(points,col,w=2):
    d.line([xy(x,y) for x,y in points],'#'+col,round(w*S),joint='curve')
def rect(x,y,w,h,c,r=2,axis=1):
    bounds=xy(x,y,x+w,y+h)
    if ' ' in c:
        paint(lambda b:b.rounded_rectangle(bounds,S*r,255),c,y if axis else x,y+h if axis else x+w,axis)
    else: d.rounded_rectangle(bounds,S*r,'#'+c)
def oval(x,y,w,h,c):
    bounds=xy(x,y,x+w,y+h)
    if ' ' in c:paint(lambda b:b.ellipse(bounds,255),c,y,y+h)
    else:d.ellipse(bounds,'#'+c)
def label(x,y,s,sz,width,c):
    f=ImageFont.truetype(opt.font,S*sz)
    f=ImageFont.truetype(opt.font,int(S*sz*min(1,S*width/f.getlength(s))))
    d.text(xy(x,y),s,'#'+c,font=f,anchor='mm')
steel='414e52 a0b0af 687677 303b41'
brass='725032 ffce78 fff0b1 dba456 84502a'
def ammo(i):
    short=i in (0,2,7,8,9,18,19,20,22,28,29)
    heavy=i in (10,12,27,31,32,33,34)
    shell=i in (11,31,32)
    accent=('58daca','ffb060','8ac9ff','e38d66','b2dc6e','d7a5f4')[i%6]
    if i==34:accent='ffe072'
    tag={11:'12 GA',32:'RKT',33:'SPEC',34:'UNIV'}.get(i,labels[i])
    y=130 if short else 87 if heavy else 106
    side='785129' if i==34 else '273337'
    face='e0be6a 916027 62371b' if i==34 else '718083 364649 273236'
    if heavy:
        rect(84,y-44,117,40,steel,10)
        rect(95,y-34,95,35,'202b30',4)
    poly([(13,y+4),(68,y-30),(243,y-30),(189,y+4)],'b5bcb4 667578')
    poly([(189,y+4),(243,y-30),(243,219),(189,254)],side)
    rect(13,y+3,177,251-y,face,4)
    for a in (y+4,244):
        rect(11,a,181,10,'b6c4bf 596869 1a2325',3)
        poly([(192,a),(245,a-34),(245,a-24),(192,a+10)],'526165 1e282e')
    for x in (23,157):
        rect(x,y+9,21,24,'1e282e')
        rect(x+3,y+10,15,18,steel)
        rect(x+4, y+19,13,3,'242c2d')
    rect(26,y+37,151,202-y,'162127',4)
    rect(26,y+37,151,8,accent)
    label(102,(y+249)*.5,tag,39 if not short else 32,139,'fff7de')
    rect(28,211,58,19,accent)
    label(57,220,'LW',15,44,'162127')
    for j in range(12):rect(98+6*j,212,2 if j%3 else 4,17,'d7e1cf',0)
    for j in range(3):line([(199,y+33+j*11),(232,y+12+j*11)],'798586',4)
    if i==34:
        for k in range(2):
            line([(198,150+k*22),(216,125+k*22),(234,128+k*22)],accent,7)
    # Display samples stand beside the case.
    for j in range(2 if heavy or shell else 3):
        w=38 if heavy or shell else 26
        x=300-w-j*(w+4)
        b=267+j*9
        h=(72 if short else 121 if not heavy else 148)-j*14
        t=b-h
        if shell:
            rect(x,t,w,h,'6b1c19 eb5640 b22b21 6a1716',6,0)
            oval(x,t-4,w,10,'ffab78 a33123')
            for a in range(4):rect(x+5+a*8,t+7,1,h-9,'732f26')
        else:
            oval(x+4,t-39,w-8,63,'ffd9a1 c67743 773d2a')
            rect(x+4,t-19,w-8,28,'7d412a ffbb78 9e4d30',5,0)
            poly([(x+4,t),(x+w-4,t),(x+w,t+14),(x,t+14)],'f8db90 815124')
            rect(x,t+11,w,h-12,brass,3,0)
        rect(x-1,b-24,w+2,16,brass,2,0)
        rect(x+1,b-8,w-2,5,'55371e')
        rect(x-2,b-4,w+4,7,brass,2,0)

def helmet(heavy):
    shell='99a6a6 58666a 1c252b' if heavy else 'ded4ac 989164 4b5139'
    oval(34,35,245,231,shell)
    oval(49,51,107,38,'c5cfcc 919e9e' if heavy else 'ede0bf c9bf92')
    poly([(21,152),(263,128),(279,163),(252,227),(130,220),(97,174),(19,174)],'121a1d')
    poly([(23,139),(207,126),(230,147),(18,164)],shell)
    line([(18,164),(219,147)],'101818',7)
    if heavy:
        poly([(39,165),(221,150),(198,217),(54,222)],'4d8189 16303d 09131b')
        poly([(49,169),(119,163),(82,210),(64,212)],'6998a1 274a54')
        poly([(34,216),(184,207),(238,171),(238,257),(141,289),(49,257)],shell)
        line([(39,216),(182,208),(236,174)],'111a20',7)
        for j in range(3):line([(73,229+j*11),(147,225+j*11)],'151d22',5)
        rect(222,147,54,102,steel,17)
        oval(232,164,32,32,'192427')
        oval(240,172,16,16,'889598')
    else:
        poly([(76,164),(146,162),(175,197),(156,259),(230,270),(102,281),(60,217)],'162023')
        line([(68,170),(111,267),(147,273),(232,183)],'726747',12)
        rect(110,257,28,23,steel)
        rect(199,129,64,95,shell,20)
        rect(207,146,46,61,'494835',14)
        for j in range(3):rect(215,154+j*15,30,6,'252c24')
    line([(183,126),(246,115),(266,132)],'20292a',16)
    for j in range(4):oval(184+j*18,120-j*3,9,9,'c2c6ad 495459')

def vest(heavy):
    tint='a69b72 655c44 463f31' if not heavy else '677682 344250 182029'
    seam='cabf9a' if not heavy else '8297a6'
    for x in (64,196):
        rect(x,23,60,100,tint,14)
        rect(x-3,52,66,28,'212827',5)
        rect(x+4,59,52,12,steel if heavy else '948061')
    if heavy:
        for x in (14,229):
            rect(x,65,75,102,tint,19)
            rect(x,88,75,7,'151d22')
        rect(106,35,108,65,tint,21)
        rect(120,39,80,18,'162126',7)
        poly([(53,185),(268,180),(245,297),(73,297)],tint)
    poly([(65,71),(106,69),(131,104),(188,104),(213,69),(254,71),(250,127),(277,156),(269,266),(51,266),(43,156),(70,127)],tint)
    for x in (40,231):
        rect(x,159,49,99,tint,6)
        for j in range(3):rect(x,168+30*j,49,16,'252b2b')
    rect(80,104,160,165,tint,14)
    line([(88,256),(88,115),(229,115),(229,256),(88,256)],seam,2)
    rect(112,122,96,32,'1b2224')
    label(160,138,'LV IV' if heavy else 'LV II',22,84,'dbe3dc')
    for j in range(4):
        rect(88,162+24*j,144,18,tint)
        for x in range(96,230,23):rect(x,162+24*j,2,18,seam)
    if heavy:
        for x in range(67,228,48):
            rect(x,176,43,102,'17212a',6)
            rect(x+1,175,40,89,tint,6)
            rect(x,172,42,37,steel,7)
            rect(x+12,179,16,43,'242b2d')
            oval(x+15,207,10,10,'8f978b')
    else:
        rect(39,221,242,24,'342e27')
        rect(134,214,52,39,steel,5)
        rect(145,223,30,21,'393630')

def dressing():
    # Flat, sealed field dressing with a rolled cotton compress and woven tail.
    rect(31,39,160,215,'eee8d6 c3beab f3f1df',10)
    for j in range(5):
        rect(34,44+3*j,154,1,'a59f90')
        rect(34,233+3*j,154,1,'a59f90')
    rect(32,65,158,31,'335d61')
    label(111,80,'FIELD  •  01',18,146,'f5f4dc')
    rect(92,108,35,91,'be3735')
    rect(64,136,91,35,'be3735')
    poly([(30,245),(141,181),(235,217),(128,286)],'c3b8a1 f7eed7')
    for j in range(12):
        line([(39+j*8,245+j*3),(136+j*8,190+j*3)],'bbaa90',1)
    rect(130,156,132,110,'f7f4e6 dad3bb f5efd9 b9b39e',11)
    for x in range(138,249,6):line([(x,161),(x,261)],'b3af98',1)
    rect(169,156,46,110,'982c28 f05246 bc3631 6e1915',4)
    rect(176,203,32,11,'fffbea')
    rect(186,192,11,32,'fffbea')
    for j in range(12):
        oval(220+j*3,156+j*4,80-j*6,110-j*8,'f7f4e0' if j%2 else 'c8baa0')

for idx in range(40):
    tile=Image.new('RGBA',(320*S,320*S))
    d=ImageDraw.Draw(tile)
    oval(33,257,250,24,'162121')
    if idx<35:ammo(idx)
    elif idx<37:helmet(idx==36)
    elif idx<39:vest(idx==38)
    else:dressing()
    atlas.paste(tile.resize((320,320),Image.Resampling.LANCZOS),(320*(idx%8),320*(idx//8)))
atlas.save(opt.output)
