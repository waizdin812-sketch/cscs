"""Tileable directional gravity and capillary-wave textures. Float spectral
derivatives give normals without the dark borders of finite differencing."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

def swells(folder):
    n=1024
    rng=np.random.default_rng(529630)
    x,y=np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)
    r=np.hypot(x,y)
    r[0,0]=1.
    random=np.fft.fft2(rng.standard_normal((n,n)))
    # Windward crests are steeper, with a smaller counter-swell.
    direction=(.71*x+.703*y)/r
    phillips=np.exp(-29./(r*r)-.000091*r*r)*(.094+direction**4)/r**4
    wave=random*np.sqrt(phillips)
    wave[0,0]=0.
    def p(q):
        field=np.fft.ifft2(q).real
        return field/(field.std()+1e-9)
    z=p(wave)
    dx=p(1.j*x*wave)
    dy=p(1.j*y*wave)
    detail=p(random/r**.95)
    up=np.clip(1.+.17*z,.53,1.86)
    normal=np.dstack((-dx*.31*up,-dy*.29*up,np.ones_like(z)))
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    def save(label,a):
        data=np.uint8(np.clip(.5+255.*a,0,255))
        Image.fromarray(data).save(folder/('T_Estuary_'+label+'.png'))
    save('N',.5+.5*normal)
    foam=.157*p((random/r**1.38)*(1.-np.exp(-r*r*.000121)))
    ridge=.5+.176*p(1.j*wave*(.351*x+.449*y))
    save('M',np.stack((.49+.171*z,.28+foam+.131*detail,ridge),axis=-1))

if __name__=='__main__':swells(Path(sys.argv[1]))

