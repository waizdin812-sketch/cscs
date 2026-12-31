"""Build original inventory sprites from vector primitives. Pillow + DejaVu Sans Bold."""
import argparse
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

args = argparse.ArgumentParser()
args.add_argument('output', type=Path)
args.add_argument('--font', default='DejaVuSans-Bold.ttf')
args.add_argument("--cjk",required=True)
opt = args.parse_args()
S = 3
atlas = Image.new('RGBA', (1920, 1280))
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
silver='667681 c5d1d0 fcfdf8 a5b6b7 596976'
paper='9caeb5 fdfef7 ecece4 bdcac6 81999f'
def cross(x,y,r,c):
    rect(x-r,y-r//3,2*r,2*r//3,c,2)
    rect(x-r//3,y-r,2*r//3,2*r,c,2)
def drink(i):
    colors=['b30515 ff3942 ea101f 930712','007339 48c973 00994c 004e35','679ad8 bfeaff 448ddd 24429d',
            'e37e11 ffdc50 f6950a b54204','ab3017 f8a237 ce5813 8c1508','a36706 f9cf50 da9e2d 934c0e',
            '007781 77dfce 17ae9a 066268','b78b4c fbe4a7 e8b46b 9f5823','125dc7 55caff 0072dd 003464',
            '3c1e18 a97750 703c2a 371a14','b7386d ffb7c1 f86a90 b3275e']
    c=colors[i]
    word=['COLA','SPRITE','YOGURT','ORANGE','ICE TEA','HONEY','COCO','SOYA','SPORT','DOUBLE','BERRY'][i]
    if i<2:
        rect(99,48,122,223,silver,18,0)
        rect(91,62,138,196,c,19,0)
        rect(91,92,138,151,c,0,0)
        oval(98,39,124,21,silver)
        oval(105,41,110,14,'83949a')
        oval(132,43,40,7,'314248')
        rect(152,44,30,6,'e3eeeb',3)
        rect(96,48,128,7,silver)
        if not i:
            for j in range(9):
                d.line([xy(x,198+j+10*math.sin((x-91)*.04)) for x in range(92,229)],'#fff4dc',S)
            label(160,148,'Cola',47,126,'fffdf5')
            label(160,111,'CLASSIC',13,110,'fffdf5')
        else:
            oval(145,89,66,66,'e7f336')
            poly([(93,154),(224,117),(217,173),(99,202)],'12478a')
            label(160,159,'Sprite',37,126,'fafffa')
            label(160,216,'LEMON',14,100,'ecff8c')
        label(160,240,'330 ml',11,90,'ffffff')
        line([(102,83),(102,118)],'ffc7b3' if not i else 'a1fcbc',2)
    elif i in (2,5,7,9,10):
        top={2:117,9:107,10:71}.get(i,62)
        poly([(77,top),(243,top),(218,268),(102,268)],paper)
        poly([(80,top+17),(240,top+17),(221,243),(99,243)],c)
        rect(70,top-8,180,20,silver if i==2 else '252c32 484541 171c21',6)
        if i==10:
            rect(180,18,13,55,'f9d6eb ffffff ec6aa7',3,0)
            oval(81,44,158,39,'fce8de f7a9b6')
        if i==2:
            oval(69,92,182,29,'ffffff 8ecbfb 4979ba')
            oval(114,185,92,42,'fffdf9')
        if i==9:label(160,211,'ESPRESSO',14,115,'ffe5bd')
        else:label(160,206,'MILK' if i in (2,7,10) else 'LEMON',14,102,'29456b' if i==2 else 'fffde3')
        label(160,159,word,31,128,'fffefd')
    else:
        rect(123,39,74,70,c,15,0)
        rect(121,29,78,34,'e8f0ec e1e2cc 909f9c',7,0)
        for x in range(125,199,5):line([(x,33),(x,57)],'929c93',1)
        rect(85,82,150,192,c,39,0)
        for y in (105,116,244,255):rect(88,y,144,6,c,3,0)
        rect(83,127,154,109,paper,6,0)
        oval(124,164,72,64,c)
        label(160,151,word,25,140,'143450')
        if i==8:poly([(164,167),(137,198),(158,198),(149,222),(185,186),(164,186)],'effe38')
        else:label(160,195,'100%' if i!=4 else 'TEA',16,59,'ffffff')
        line([(102,120),(102,109),(111,96)],'fff3ca',3)
def aid(i):
    c=['da5942','23aeb0','24908e','c45e45','1b9bb1','c63835','6754b3','df4436','ec7720','138c92','cf3429','4576b0'][i]
    word=['PATCH','COTTON','GAUZE','WRAP','SPRAY','STOP','CARE','FIRST AID','TRAIL','MEDICAL','RESCUE','TRAUMA'][i]
    if i in (0,1,2,6):
        rect(32,77,212,165,paper,5,0)
        rect(33,92,210,43,c)
        label(139,113,word,26,183,'fffdf0')
        cross(80,185,30,c)
        for y in range(162,205,10):rect(123,y,86,3,'71898d')
        if not i:
            rect(121,200,169,54,'cc9163 f5d8ae bb7345',25)
            rect(180,204,49,46,'e8aa7a')
            for x in range(141,277,10):
                if not 180<x<233:
                    for y in range(214,244,10):oval(x,y,4,4,'a06441')
        else:
            for j in range(3):rect(165+j*7,138+j*8,102,99,'f9ffff d6e7df 9dafb4',9)
            cross(230,203,24,c)
    elif i in (3,4):
        if i==4:
            rect(136,54,48,63,silver,6,0)
            rect(128,33,91,33,paper,7,0)
            rect(212,40,9,17,c)
        rect(91,89,138,178,paper,21,0)
        rect(89,116,142,37,c)
        label(160,135,word,23,128,'ffffff')
        cross(160,202,32,c)
        if i==3:
            oval(90,67,140,51,'f7f2dd d6cbaa')
            oval(126,76,68,27,'584e45 a28868')
            rect(178,211,111,47,'efe0cf caaf91')
            for x in range(182,288,6):line([(x,214),(x,255)],'b39976',1)
    else:
        dark='21373c'
        rect(104,48,112,64,dark,15)
        rect(118,61,84,49,'425359',9)
        rect(124,65,72,35,'202b2e',6)
        rect(27,87,266,170,'26373b 6d8180 16252d',24)
        rect(34,95,252,150,c+' '+c+' 362c31',19)
        rect(34,139,252,7,dark)
        if i in (5,7,8,9):
            for x in range(43,280,7):rect(x,138,3,6,'b6aaa2')
            rect(199,134,12,30,silver,3)
            rect(49,165,222,65,c,9)
        else:
            for x in (49,243):
                rect(x,98,29,150,dark,6)
                rect(x-3,128,35,36,silver,5,0)
                rect(x+2,139,25,15,dark)
        label(160,118,word,22,150,'fffde6')
        cross(160,194,35,'ffffff')
for idx in range(23):
    tile=Image.new('RGBA',(320*S,320*S))
    d=ImageDraw.Draw(tile)
    oval(48,251,224,30,'142024')
    if idx<11:drink(idx)
    else:aid(idx-11)
    atlas.paste(tile.resize((320,320),Image.Resampling.LANCZOS),(320*(idx%6),320*(idx//6)))
font=ImageFont.truetype(opt.cjk,54)
for i,ch in enumerate('性昔浓碧级综菌酸'):
    ImageDraw.Draw(atlas).text((1632+64*(i%5),989+64*(i//5)),ch,font=font,anchor='mm',stroke_width=1,fill='white')
atlas.save(opt.output)
