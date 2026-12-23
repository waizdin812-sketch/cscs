"""Shared prop materials, impact mark and synthetic rifle sound."""
import wave
from math import pi
import numpy as np

def build(Model,mat,out):
    mat('Graphite',(.028,.033,.038),rough=.37,metal=True)
    mat('Blued',(.06,.068,.072),rough=.29,metal=True)
    mat('Grip',(.016,.018,.019),rough=.84)
    mat('Edge',(.19,.18,.15),rough=.32,metal=True)
    mat('Glove',(.15,.115,.061),rough=.86)
    mat('Seam',(.055,.043,.031))
    mat('Cuff',(.086,.093,.063))
    mat('Indicator',(1.5,.25,.035),lit=True)
    from PIL import Image,ImageDraw
    rng=np.random.default_rng(197)
    y,x=np.mgrid[0:512,0:512]
    edge=np.exp(-np.minimum.reduce([x,y,511-x,511-y])/8)
    for key,col in [('Graphite',[41,45,49]),('Blued',[52,56,58]),('Glove',[93,77,50]),('Cuff',[57,55,40]),('Grip',[24,24,24])]:
        m=key in ['Graphite','Blued']
        fabric=np.sin(x*.72+y*.38)*np.cos(y*.91)
        grain=rng.standard_normal(x.shape)
        stain=np.array(Image.fromarray(rng.normal(size=(12,12)).astype('f')).resize((512,512),Image.Resampling.BICUBIC))
        scuffs=Image.new('L',(512,512))
        brush=ImageDraw.Draw(scuffs)
        for j in range(140):
            a,b=rng.integers(0,512,2)
            brush.line((a,b,a+int(rng.normal()*15),b+int(rng.normal()*6)),int(rng.integers(10,76)))
        shade=grain*5+stain*3+(edge*10+np.asarray(scuffs) if m else fabric*12)
        data=np.clip(np.array(col)+shade[:,:,None],0,255).astype('uint8')
        Image.fromarray(data).save(out/(key+'_grain.png'))
        dy,dx=np.gradient(shade*(.005 if m else .022))
        n=np.stack([-dx,dy,np.ones_like(dx)],axis=-1)
        n/=np.linalg.norm(n,axis=-1,keepdims=True)
        Image.fromarray(np.uint8(127.5*(n+1))).save(out/(key+'_micro.png'))
        rough=np.clip((.52 if m else .86)+stain*.048+grain*.023-edge*.12,.27,.98)
        Image.fromarray(np.uint8(255*rough)).save(out/(key+'_wear.png'))
        mat(key,diff=key+'_grain.png',normal=key+'_micro.png',roughmap=key+'_wear.png',metal=m)
    # The rifle and supporting glove are exported separately by closeup.build.
    mat('Parker',(.025,.029,.032),rough=.46,metal=True)
    mat('Gasket',(.006,.007,.008),rough=.78)
    mat('Optical',(.014,.10,.135),opacity=.088)
    mat('Engraving',(.38,.36,.31),rough=.66)
    mat('LED',(.86,.065,.009),lit=True)
    mat('Stitch',(.22,.166,.093),rough=.94)
    mat('Suede',(.064,.049,.032),rough=.93)
    chip=Model()
    chip.tube((-.004,0,0),(.004,0,0),.025,'Grip',11)
    chip.save('Scuff')
    rng=np.random.default_rng(72)
    t=np.arange(30000)/48000
    n=rng.standard_normal(len(t))
    rumble=np.convolve(n,np.ones(29)/5.4,'same')
    y=(n*np.exp(-100*t)+rumble*(np.exp(-18*t)+.26*np.exp(-6*t))+.73*np.sin(2*pi*t*(130-60*t))*np.exp(-21*t))
    with wave.open(str(out/'Report.wav'),'wb') as f:
        f.setparams((1,2,48000,0,'NONE',''))
        f.writeframes((30000*np.tanh(y*.65)).astype('<i2').tobytes())
