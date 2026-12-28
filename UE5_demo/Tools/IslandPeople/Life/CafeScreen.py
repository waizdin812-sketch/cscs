"""Build the single shared flipbook for occupied internet cafe screens."""
from math import pi,sin,cos
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys

def text(g,pos,s,n,c,anc='mm',sw=0):
    g.text(pos,s,font=ImageFont.truetype(font,n),fill=c,anchor=anc,stroke_width=sw,stroke_fill=c)

def race():
    atlas=Image.new('RGB',(2048,864))
    # Everything remains on the cafe monitor. The camera films the room normally.
    for f in range(48):
        t=f*2*pi/48
        im=Image.new('RGB',(512,288),'#164b6e');g=ImageDraw.Draw(im)
        for y in range(122):
            g.line((0,y,512,y),fill=(30+y,100+y,202+y//3))
        g.ellipse((332,35,394,97),fill='#FFDD80')
        for r,k in enumerate([48,27]):
            xy=[(x,112-k*.6-(sin(x*.018+r*15+1.5*sin(t))*.61+.44)*k-15*(sin(x*.063+t+r)+.44)) for x in range(-10,531,10)]
            g.polygon([*xy,(531,145),(-10,145)],fill=['#599497','#1D6575'][r])
        def pt(z,x):
            curve=92*sin(t+.3)*(1-z)**2
            return (256+curve+x*(10+309*z),114+182*z)
        g.rectangle((0,115,512,296),fill='#519B77')
        for k in range(16,-1,-1):
            z0=(max(0,(k+(f%6)/6-1))/16)**2
            z1=((k+(f%6)/6)/16)**2
            for w,c in [(1.09,'#FAF4DF' if k%2==0 else '#D94648'),(1.,['#485667','#435264'][k%2])]:
                g.polygon((pt(z0,-w),pt(z0,w),pt(z1,w),pt(z1,-w)),fill=c)
            if k%2:
                for u in [-.35,.35]:
                    g.polygon((pt(z0,u-.016),pt(z0,u+.016),pt(z1,u+.016),pt(z1,u-.016)),fill='white')
            if k%3==0:
                for u in (-1.3,1.3):
                    x,y=pt(z0,u);w=36*(z0+.12)
                    g.polygon(((x-w,y),(x+w,y),(x,y-3*w)),fill='#103F41')
        for x,y,r,color in [(pt(.15,-.44)[0],146,11,'#FCC367'),(pt(.3,.44)[0],169,18,'#25A9CD'),(256-67*sin(t),247,52,'#F55329')]:
            g.rounded_rectangle((x-r*1.22,y-r*.45,x+r*1.22,y+r*.34),r*.1,fill='#182635')
            g.rounded_rectangle((x-r,y-r*.9,x+r,y+r*.24),r*.18,fill=color)
            g.rounded_rectangle((x-.74*r,y-r*.8,x+.74*r,y-r*.29),r*.13,fill='#172B3D')
            for s1 in [-1,1]:
                g.ellipse((x+s1*r*.69-r*.15,y-.15*r,x+s1*r*.69+r*.15,y+.07*r),fill='#FFEAA2')
        g.rectangle((0,0,512,36),fill='#102538')
        text(g,(16,16),'BAY  /  SPRINT',19,'#F8DD74','lm')
        text(g,(492,16),f'{161+int(10*cos(t))}  KM/H',19,'white','rm')
        atlas.paste(im.resize((256,144),Image.Resampling.LANCZOS),(256*(f%8),144*(f//8)))
    return atlas

if __name__=='__main__':
    font=sys.argv[1]
    race().save(Path(sys.argv[2])/'CafeGame.png')
