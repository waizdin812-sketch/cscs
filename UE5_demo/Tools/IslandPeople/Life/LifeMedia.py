"""Generate the supplemental Chinese glyph sheet and non-musical, dry UI effects.
Usage: python LifeMedia.py <Ridge project> <NotoSansSC.ttf> <staging output>
The old fixed glyph indices and recorded voice bank remain unchanged.
"""
import math,random,sys,struct
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
root,fontpath,out=map(Path,sys.argv[1:])
source=root/'Source/Ridge'
data=root/'Content/RidgeData'
extra=out/'Lanwan'
extra.mkdir(parents=True,exist_ok=True)
keys=(data/'Lanwan/Keys.txt').read_text('utf-8-sig')
words=''.join(f.read_text('utf-8-sig') for f in [*source.glob('*.inl'),*source.glob('*.cpp'),
    data/'Lanwan/Doors.tsv',data/'Lobby/Roster.tsv'])
required={c for c in words if '\u3400'<=c<='\u9fff' or c in '。！？：，、…《》－·（）—“”　‘’'}
letters=''.join(sorted(required-set(keys)-set('鹭溪')))
print('Font',len(letters),len(required),len(keys))
assert 0<len(letters)<=1024,(len(letters),letters[:30])
font=ImageFont.truetype(str(fontpath),54)
im=Image.new('RGBA',(2048,2048))
draw=ImageDraw.Draw(im)
for i,ch in enumerate(letters):
    draw.text((32+64*(i%32),29+64*(i//32)),ch,font=font,anchor='mm',stroke_width=1,fill='white')
im.save(extra/'LifeGlyphs.png')
(extra/'LifeGlyphs.txt').write_text(letters,'utf8')
sounds=out/'Citizens'
sounds.mkdir(exist_ok=True)
rate=24000
def make(name,duration,events):
    samples=[0.]*(round(rate*duration))
    rng=random.Random(name)
    for at,freq,tail,gain,rough in events:
        old=0
        for n in range(round(at*rate),len(samples)):
            t=n/rate-at
            thud=math.exp(-t/tail)*min(1.,max(0.,t*1600))
            noise=rng.uniform(-1,1)
            resonator=math.sin(2*math.pi*freq*(t+.0006*math.sin(t*63)))
            samples[n]+=thud*gain*((noise-old*.69)*rough+resonator*(1.-rough))
            old=noise
    scale=24000/max(abs(v) for v in samples)
    pcm=[round(v*scale*min(1.,(len(samples)-i-1)/240)) for i,v in enumerate(samples)]
    (sounds/(name+'.pcm')).write_bytes(struct.pack('<%dh'%len(pcm),*pcm))
    print(name, len(pcm),min(pcm),max(pcm))
# Button detent and spring, muted handset vibration, a page turn, a pen latch.
make('LifeAgree',.34,[(.01,390,.031,.86,.45),(.045,1550,.047,.28,.16),(.116,865,.032,.33,.36)])
make('LifeDecline',.26,[(.008,193,.045,.78,.34),(.084,112,.03,.68,.49)])
make('LifeNote',.48,[(.01,197,.064,.9,.17),(.02,1620,.05,.22,.1),(.205,202,.067,.8,.19)])
make('LifePaper',.39,[(j*.011,82,.024,(1.-abs(j-11)/13)*.62,1.) for j in range(1,22)]+[(.248,179,.034,.65,.63)])
