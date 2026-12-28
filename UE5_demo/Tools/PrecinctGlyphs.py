"""Supplement the map's fixed font without changing existing glyph indices."""
from pathlib import Path
import sys
from PIL import Image,ImageFont,ImageDraw

target=Path(sys.argv[1])
font=ImageFont.truetype(str(Path(__file__).resolve().parents[2]/'assets/ui/NotoSansSC.ttf'),54)
im=Image.new('RGBA',(128,64))
draw=ImageDraw.Draw(im)
for i,ch in enumerate('鹭溪'):
    draw.text((32+64*i,29),ch,font=font,anchor='mm',stroke_width=1,fill='white')
im.save(target)
