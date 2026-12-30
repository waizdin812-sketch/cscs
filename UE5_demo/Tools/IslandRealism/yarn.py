"""Tileable height, slope and fibre orientation for close-up surfaces.

These are linear data maps. U follows the direction of the short hairs on
the neck and the warp of the fabric. The renderer filters them by footprint.
"""
from pathlib import Path
import sys
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

def sheets(home,N=1536):
    rng=np.random.default_rng(289240561)
    y,x=np.mgrid[:N,:N].astype('f')
    def unit(a):return (a-a.mean())/max(a.std(),1.e-5)
    def noise(v,u):
        return unit(gaussian_filter(rng.standard_normal((N,N),'f'),(v,u),mode='wrap'))
    def remap(field,u,v):
        return cv2.remap(field,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def rounded(a):return np.uint8(np.clip(a*255.+.5,.0,255.))
    def save(name,h,t):
        h=gaussian_filter(unit(h),.58,mode='wrap')
        u=np.roll(h,-1,axis=1)-np.roll(h,1,axis=1)
        v=np.roll(h,-1,axis=0)-np.roll(h,1,axis=0)
        b=np.stack([.5+.216*u,.5+.216*v,.5+.139*unit(t)],axis=2)
        path=home/('T_'+name+'_M.png')
        Image.fromarray(rounded(b)).save(path)
        print('fibre data',path.name,tuple(map(int,b.shape)))
    # Clumps a few mm apart. The density changes with curl and crossing.
    u=x+noise(14,34)*3.838
    v=y+noise(21,78)*5.813+noise(23,25)*1.733
    bundles=remap(noise(2.29,27.31),u,v)
    guard=remap(noise(.43,11.847),u,v+.143*bundles)
    hair=remap(noise(.63,6.953),x,v+noise(7,11)*.551)
    down=remap(noise(.227,3.116),x,v+noise(19,21)*.861)
    save('Bristle',hair+.74*guard+.373*down+.412*bundles,
         .692*hair+.321*guard+.327*bundles+.137*noise(14,33))
    # Broken twill with alternating over-and-under and individual piles.
    twopi=np.float32(2*np.pi)
    u=(x+.429*noise(5,32)+1.532*noise(42,51))/8.
    v=(y+.378*noise(19,7)+1.289*noise(37,41))/8.
    warp=.5+.5*np.cos(twopi*u)
    weft=.5+.5*np.cos(twopi*v)
    weave=.5+.5*np.sin(twopi/3.*(u+v))
    strand=np.maximum(warp*(.51+.47*weave),weft*(1.-.491*weave))
    knap=noise(.46,.63)
    grain=noise(1.49,2.541)
    save('Twill',strand+.076*knap+.097*grain,strand+.091*knap+.073*grain+.103*noise(11,16))

if __name__=='__main__':sheets(Path(sys.argv[1]))
