"""Bark, fallen needles, the incised tablet atlas and forest litter masks."""
from pathlib import Path
import numpy as np,sys,cv2
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont

def records(out,font):
    # Tool depth, legibility and exposed mineral along the lip of the cut.
    n=2048
    panels=Image.new('L',(n,n))
    draw=ImageDraw.Draw(panels)
    epitaphs=[
       ('无名氏之墓','壬戌年仲秋','众邻敬立'),('义冢','甲子孟冬','里人同立'),
       ('先人之墓','辛酉清明','阖里敬立'),('海难同胞之墓','乙丑年冬','乡民公立'),
       ('同乡合葬墓','仲春吉日','乡众捐立'),('孤魂之墓','己未季冬','里正立石'),
       ('故友之墓','丙寅年秋','同乡立'),('无名义冢','癸亥年春','村人敬立'),
       ('先考陈公之墓','癸酉春','孝男敬立'),('先妣林氏之墓','乙卯年秋','子孙同立'),
       ('先人合葬之墓','辛亥季春','裔孙敬立'),('故陈母周氏墓','丙辰清明','孝女立'),
       ('先考沈公之墓','己酉年秋','子孙敬立'),('义塚','清明重修','合乡公立'),
       ('无名氏墓','戊辰年冬','义庄立'),('同胞之墓','庚申清明','乡人敬立')]
    for i,words in enumerate(epitaphs):
        u=i%4*512
        v=i//4*512
        # A buried toe, chalked guide line, then separate chisel cuts. Short
        # stubs have no border. The panel UV excludes the slab's rebate.
        if i%3!=0:
            draw.rectangle((u+17,v+12,u+494,v+499),outline=143,width=3)
            draw.rectangle((u+27,v+21,u+484,v+490),outline=99,width=2)
        for k,text in enumerate(words):
            size=min(128,408//len(text)) if not k else 31
            ox=u+(256,393,106)[k]
            oy=v+([250,138,372][k])-(len(text)-1)*(size+4)*.5
            ft=ImageFont.truetype(str(font),size)
            for j,ch in enumerate(text):
                draw.text((ox,oy+j*(size+4)),ch,font=ft,anchor='mm',fill=252 if not k else 193)
    # The lower band belongs to the gate. Seen from the footpath the
    # dedication reads right to left. End cuts follow the recessed rebate.
    field=Image.new('L',(n,2560))
    field.paste(panels)
    draw=ImageDraw.Draw(field)
    face=ImageFont.truetype(str(font),304)
    for k,ch in enumerate('松鸦岭义冢'):
        draw.text((1728-352*k,2284),ch,font=face,anchor='mm',fill=242)
    for a in (29,54):
        draw.rounded_rectangle((a,2048+a,n-a,2560-a),radius=39,outline=117 if a<34 else 159,width=6)
    ink=np.asarray(field.resize((n,n),Image.Resampling.LANCZOS)).astype('f')/255
    d=cv2.distanceTransform(np.uint8(ink>.26),cv2.DIST_L2,5)
    w=gaussian_filter(ink,.72)
    depth=(.34+.66*np.clip(d/5,0,1))*w
    cut=np.maximum(0,gaussian_filter(ink,2)-w)
    Image.fromarray(np.uint8(np.clip(np.dstack((w,depth,cut*4))*255,0,255))).save(out/'LW_Rubbing.png')

def forest(out):
    n=1024
    rng=np.random.default_rng(721409)
    def pack(name,*channels):
        Image.fromarray(np.uint8(np.clip(np.dstack(channels)*255,0,255))).save(out/('LW_'+name+'.png'))
    def field(h,w):
        z=gaussian_filter(rng.standard_normal((n,n)),(h,w),mode='wrap')
        return z/z.std()
    # A longitudinal fissure opens between flaking bark scales.
    y,x=np.mgrid[:n,:n]/n
    split=y*17+.226*field(37,156)+.059*field(8,47)
    ridge=np.cos(2*np.pi*split)
    bark=np.maximum(ridge-.08,0)**2
    flakes=field(3,18)
    grain=field(1,12)
    pack('Bole',.53+.059*grain-.254*bark+.072*flakes,
          .58+.036*grain+.091*flakes-.39*bark,.765+.119*bark-.032*flakes)
    # Forest-floor relief. Red is fallen material, green is blade/leaf
    # geometry in the surface normal, blue is a mat of shaded moss.
    needle=np.zeros((n,n),'f')
    dry=np.zeros_like(needle)
    for i in range(1980):
        a=rng.uniform(0,2*np.pi)
        direction=np.array([np.cos(a),np.sin(a)])
        side=np.array([-direction[1],direction[0]])
        length=rng.uniform(24,71)
        centre=rng.uniform(0,n,2)
        tint=rng.uniform(.29,1.)
        def shape(points,shade,width=0):
            path=centre+np.outer(np.array(points)[:,0],direction)*length+np.outer(np.array(points)[:,1],side)*length
            low=(path.min(axis=0)//n).astype(int)
            high=(path.max(axis=0)//n).astype(int)
            for u in range(low[0],high[0]+1):
                for v in range(low[1],high[1]+1):
                    q=np.rint(path-[u*n,v*n]).astype(np.int32)
                    if width:cv2.polylines(needle,[q],False,float(shade),width)
                    else:cv2.fillPoly(dry,[q],float(shade))
        if i<136:
            # Lanceolate leaf with a raised midrib and exposed litter below.
            shape([(-.4,0),(-.316,.111),(-.104,.179),(.14,.156),(.56,.018),
                (.21,-.095),(-.097,-.137),(-.315,-.085)],tint)
            shape([(-.535,-.016),(-.12,.014),(.48,.026)],tint*.59,1)
        else:
            shape([(-.51,.024),(-.14,-.011),(.29,0),(.5,.026)],tint,int(rng.integers(1,3)))
            if i%3==0:shape([(-.51,.024),(-.14,.054),(.33,.099)],tint*.86,1)
    leaf=gaussian_filter(dry,.61,mode='wrap')
    pine=gaussian_filter(needle,.53,mode='wrap')
    damp=field(39,61)*.169+field(8,14)*.091+field(2,2)*.069
    tuft=np.maximum(field(1,1)+.69,0)
    pack('Litter',leaf+.77*pine,.334+tuft*.063+.36*leaf+.59*pine-.15*gaussian_filter(leaf,1.9,mode='wrap'),
         .446+damp+.069*tuft-.24*leaf)
if __name__=='__main__':
    target,font=map(Path,sys.argv[1:])
    target.mkdir(exist_ok=True,parents=True)
    forest(target)
    records(target,font)
