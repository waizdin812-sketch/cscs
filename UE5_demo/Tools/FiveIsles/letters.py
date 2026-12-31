"""Additional Chinese glyphs used by the island survey and on-site services."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[2]
def glyphs(out,folders):
    old=root/'Content/RidgeData/Lanwan'
    known=set('鹭溪'+''.join((old/k).read_text('utf-8-sig') for k in ('Keys.txt','LifeGlyphs.txt')))
    files=[p for p in (root/'Source/Ridge').iterdir() if p.suffix in ('.cpp','.h','.inl')]
    files.extend(Path(__file__).parent.glob('*.py'))
    for folder in folders:files.extend(folder.glob('*.tsv'))
    text=''.join(''.join(set(p.read_text('utf-8-sig'))) for p in files)
    keys=sorted({ch for ch in text+'澜湾中心芦洲岛长汐岛月汀岛霁峰岛雪晴天气图层天气关闭车渡航线℃·°—'
                  if 127<ord(ch)<0xffff and ch not in known})
    assert 0<len(keys)<=64**2,len(keys)
    f=ImageFont.truetype(str(root.parent/'assets/ui/NotoSansSC.ttf'),35)
    pix=Image.new('RGBA',(40*64,40*64),(255,255,255,0))
    paint=ImageDraw.Draw(pix)
    for i,ch in enumerate(keys):
        x=40*(i%64)+20;y=40*(i//64)+20
        box=paint.textbbox((x,y),ch,font=f,anchor='mm')
        paint.text((2*x-(box[2]+box[0])/2.,2*y-(box[3]+box[1])/2.),ch,'white',font=f,anchor='mm')
    out.mkdir(parents=True,exist_ok=True)
    (out/'Letters.txt').write_text(''.join(keys),encoding='utf8')
    pix.save(out/'Letters.png')
    print('New letters',len(keys),''.join(keys)[:32])
if __name__=='__main__':glyphs(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
