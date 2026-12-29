"""Build the original phone dial pad and independently addressable glyphs.

Run offline with a local sans-serif font. The game ships the PNG. No Python,
fonts or font lookups are needed on the player's machine.
"""
from argparse import ArgumentParser
from functools import lru_cache
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

scale = 3
bg = (8, 16, 25)
ink = (245, 250, 255)
frost = (159, 188, 208)
mint = (70, 229, 180)


def pt(*args):
    return tuple(round(a * scale) for a in args)


def disk(pen, x, y, r, color):
    pen.ellipse(pt(x-r, y-r, x+r, y+r), fill=color)


def box(pen, x, y, w, h, radius, color):
    pen.rounded_rectangle(pt(x, y, x+w, y+h), round(radius*scale), fill=color)


def stroke(pen, points, color, width):
    pen.line([pt(x,y) for x,y in points], fill=color, width=round(width*scale), joint="curve")
    for x,y in (points[0], points[-1]):
        disk(pen,x,y,width/2,color)


def receiver(pen, x, y, size):
    # The pickup symbol is drawn in a local, 100-unit box.
    points = [(-42,-37),(-29,-44),(-24,-44),(-20,-40),(-14,-22),(-15,-16),
              (-24,-8),(-20,0),(-12,10),(0,20),(9,24),(18,14),(25,14),
              (42,21),(44,25),(44,32),(37,42),(30,44),(17,42),(0,35),
              (-16,24),(-28,12),(-37,-3),(-44,-22),(-44,-31)]
    pen.polygon([pt(x+u*size/100, y+v*size/100) for u,v in points], fill=ink)


def build(font, output):
    @lru_cache(None)
    def face(size):
        return ImageFont.truetype(str(font), round(scale*size))

    canvas = Image.new("RGB", pt(1024,2048), bg)
    pen = ImageDraw.Draw(canvas)

    def label(x,y,text,size,color=ink):
        txt = face(size)
        l,t,r,b = pen.textbbox((0,0),text,font=txt)
        pen.text((round(x*scale-(l+r)/2), round(y*scale-(t+b)/2)),text,font=txt,fill=color)

    def dial_key(x,y,key,down):
        if key == 12:
            disk(pen,x,y,70,(33, 133, 99) if down else (28, 195, 124))
            receiver(pen,x,y,67)
            return
        c = (44, 57, 73) if not down else (62, 146, 142)
        disk(pen,x,y,72,(66, 85, 103) if not down else mint)
        disk(pen,x,y+1,71,c)
        main = '123456789*0#'[key]
        symbols = ['', 'ABC','DEF','GHI','JKL','MNO','PQRS','TUV','WXYZ','','+',''][key]
        if key == 9:
            for angle in (0, math.pi/3, 2*math.pi/3):
                u, v = 22*math.sin(angle), 22*math.cos(angle)
                stroke(pen,[(x-u,y-v),(x+u,y+v)],ink,6)
        else:
            label(x,y-(10 if key<9 or key==10 else 0),main,70)
        if symbols:
            label(x,y+36," ".join(symbols),17 if key != 10 else 23,ink if down else (206,226,236))

    # The visible glass uses the left 648 x 1404 texels. Subtle color along
    # the upper and lower edges keeps the display readable under auto exposure.
    for row in range(1404):
        glow = (max(0,1-row/290)**2 if row>=72 else 0) + max(0,(row-1150)/255)**2
        color = tuple(a+int(glow*b) for a,b in zip(bg,(5,17,22)))
        pen.line(pt(0,row,648,row),fill=color,width=scale)
    box(pen,0,0,648,74,0,bg)
    # Recessed front camera.
    disk(pen,324,40,19,(26,35,44))
    disk(pen,324,40,17,(2,4,7))
    disk(pen,324,40,10,(17,25,39))
    disk(pen,328,36,4,(67,87,117))
    for i in range(4):
        box(pen,464+i*8,53-5*(i+1),5,5*(i+1),2,ink)
    for radius in (13,21):
        pen.arc(pt(526-radius,51-radius,526+radius,51+radius),219,321,fill=ink,width=5*scale)
    disk(pen,526,48,3.5,ink)
    box(pen,559,31,44,22,6,ink)
    box(pen,561.5,33.5,39,17,4,bg)
    box(pen,564,36,29,12,2,ink)
    box(pen,605,37,3,10,1,ink)
    # A neutral contact portrait. Contact number, clock and active keys are
    # separate atlas tiles positioned at runtime by the handset mesh.
    disk(pen,324,169,69,(33,84,100))
    disk(pen,324,169,66,(23,62,78))
    disk(pen,324,153,20,(189,239,246))
    pen.chord(pt(287,180,361,230),180,360, fill=(189,239,246))
    box(pen,288,203,72,5,2.5,(189,239,246))
    for i in range(5):
        h = [11,23,33,21,11][i]
        box(pen,301+i*10,395-h/2,5,h,2.5,mint)
    for i in range(12):
        dial_key(149+i%3*175,524+i//3*176,i,False)
    dial_key(324,1242,12,False)
    # Small keypad and delete glyphs.
    for i in range(9):
        disk(pen,132+i%3*16,1226+i//3*16,4.6,frost)
    stroke(pen,[(473,1242),(489,1223),(522,1223),(526,1227),(526,1257),
                (522,1261),(489,1261),(473,1242)],frost,4)
    for s in [-1,1]:
        stroke(pen,[(496,1242-8*s),(512,1242+8*s)],frost,4)
    box(pen,218,1369,212,8,4,(226,234,239))
    for n, char in enumerate('0123456789:'):
        label(696+(n%5)*72,52+(n//5)*106,char,83)
    for i in range(13):
        dial_key(750+(i%2)*176,430+(i//2)*176,i,True)
    canvas.resize((1024,2048),Image.Resampling.LANCZOS).save(output)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("font",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    build(args.font,args.output)
