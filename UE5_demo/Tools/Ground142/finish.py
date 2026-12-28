"""Periodic height fields. RGB is sRGB encoded, alpha stores linear roughness."""
import numpy as np,cv2,sys
from pathlib import Path
from PIL import Image
src,out=map(Path,sys.argv[1:])
cv2.setNumThreads(1)
N=1024
y,x=np.mgrid[:N,:N].astype('f')/N
rng=np.random.default_rng(142)
def noise(a,b=None):
    b=b or a
    return cv2.remap(rng.standard_normal((b,a)).astype('f'),x*a,y*b,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def sat(a):return np.clip(a,0,1)
def finish(name,color,h,r):
    u,v=[(np.roll(h,1,k)-np.roll(h,-1,k))*.5 for k in (1,0)]
    normal=np.dstack([u,v,np.ones_like(u)])
    save(name,color,normal/np.linalg.norm(normal,axis=2,keepdims=True),r)
def save(name,color,n,r):
    c=sat(n*.5+.5)
    c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    for tag,pixels in [('Pigment',color),('Relief',255*np.dstack([c,np.clip(r,.18,.98)]))]:
        im=Image.fromarray(np.clip(pixels,0,255).astype('uint8'))
        im.save(out/(name+tag+'.png'),compress_level=2)
def rgb(a):return np.repeat(a[...,None],3,-1)
fine=noise(N)
medium=noise(120)
cloud=noise(6)
pits=sat((noise(309)+fine*.57+medium*.47-1.35)*1.4)
stain=sat(noise(42,3)*.55+noise(8)*.33-.36)
finish('Render',rgb(229+cloud*9+medium*6+fine*6-pits*47)-stain[...,None]*[24,31,39],fine*.13+medium*.4-pits*1.3,.82-.17*stain+.11*pits)
# Grain curls around periodically wrapped knots.
phase=y+.005*noise(4,12)+.002*noise(11,23)
knots=np.zeros_like(y)
for a,b in rng.random((7,2)):
    dx=(x-a+.5)%1-.5;dy=(y-b+.5)%1-.5
    d=(dx/.047)**2+(dy/.016)**2
    phase-=dy*np.exp(-d*.32)*.86
    knots+=np.exp(-d)*(.75+.25*np.cos(13*d))
grain=np.sin(phase*2*np.pi*82+noise(8,76))
fibre=noise(18,490)
split=sat((-fibre+noise(7,52)-2.4)*2)
finish('Oak',rgb(214+grain*13+fibre*12+fine*4+cloud*8-57*split-91*knots)+np.array([9,2,-4]),.39*grain+.26*fibre+.063*fine-1.2*split-.8*knots,.65+.09*grain+.14*split)
chip=sat((noise(13)+noise(64)*.6+medium*.47+fine*.21-1.79)*3)
scrape=sat((noise(16,690)+noise(7,17)*.45-2.32)*2)
rust=chip*sat(.52+noise(36)*.44)
finish('Iron',rgb(221+cloud*7+fine*4+medium*5+34*scrape)-rust[...,None]*[42,107,145]-stain[...,None]*[14,18,23],fine*.06-.52*chip-.48*scrape,.42+rust*.45+.07*medium+.14*stain-.19*scrape)
row=np.floor(y*6)
joint=np.minimum(abs((x*3+row*.5+.5)%1-.5)/3,abs((y*6+.5)%1-.5)/6)
gap=sat((.004-joint+.00065*medium+.00031*fine)*345)
tone=rng.normal(0,10,(6,3))[row.astype(int),np.floor(x*3+row*.5).astype(int)%3]
finish('Paver',rgb(221+tone+cloud*7+medium*6+fine*7-gap*72-pits*34),.12*fine+.38*medium-2.6*gap-.75*pits,.73+.13*gap+.08*medium)
ripples=np.sin(2*np.pi*(x*14+y*3)+.85*noise(5))
shell=sat((noise(204)+fine*.43-2.16)*2)
finish('Sand',rgb(231+fine*8+medium*5+ripples*5-shell*42)+[6,0,-11],.19*fine+1.12*ripples+.71*shell,.83+.05*medium)
def stack(key):
    return np.vstack([np.asarray(Image.open(src/f'{key}{i}.png')) for i in range(4)]).astype('f')
save('Salt',np.asarray(Image.open(src/'Salt.png'))[:3072],stack('normal')/127.5-1,stack('rough')/255)
