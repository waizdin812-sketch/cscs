"""Bake wall finish and coastal elevation at the density used by the UE view."""
import numpy as np
import cv2
from pathlib import Path
from scipy.ndimage import gaussian_filter
from PIL import Image
cv2.setNumThreads(1)

def layers(h,w,seed):
    rand=np.random.default_rng(seed)
    def noise(x,y):
        return cv2.resize(rand.standard_normal((y,x)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
    return noise

def render(out):
    # Four unique 8 m x 3 m courses. Texture v runs down from the eaves.
    sheets=[]
    y,x=np.mgrid[0:768,0:2048].astype('f')
    for i,color in enumerate([(219,198,163),(203,136,107),(177,194,186),(214,179,111)]):
        n=layers(*x.shape,107+i)
        large=n(10,6)
        mid=n(70,29)
        small=n(302,158)
        sand=n(2048,768)
        spills=np.maximum(0,n(80,3)+.31*n(421,6)-.98)
        tide=np.clip((y-657+16*mid+32*large+9*small)/106,0,1)
        salt=np.exp(-((y-661+20*large+13*mid+5*small)/12)**2)
        rust=np.maximum(0,n(215,4)-1.44)*np.clip(1-y/600+.16*mid,0,1)
        grain=large*6+mid*5+small*5+sand*7+salt*14-23*spills*(1-y/850)-31*tide
        recess=np.clip((mid+large*.7+small*.63+sand*.32-1.69)*1.8,0,1)
        height=.37*small+.19*sand-1.45*recess
        dy,dx=np.gradient(height)
        cavity=np.maximum(0,gaussian_filter(height,2.)-height)
        pigment=np.array(color)+grain[...,None]-tide[...,None]*[18,14,12]-rust[...,None]*[9,49,62]
        pigment-=recess[...,None]*[27,22,16]+cavity[...,None]*13
        sheets.append(np.uint8(pigment.clip(1,250)))
        normal=np.stack([-dx,dy,np.ones_like(x)],-1)
        normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
        Image.fromarray(np.uint8(127.5*(normal+1))).save(out/f'normal{i}.png')
        Image.fromarray(np.uint8((201-37*tide+15*recess+sand*6).clip(40,250))).save(out/f'rough{i}.png')
    Image.fromarray(np.vstack(sheets)).save(out/'Salt.png')

def relief(h,mask,out):
    # Distributed runoff downhill, with a fixed wet edge and fixed access lanes.
    n=layers(*h.shape,72)
    lift=np.maximum(0,.37+.24*n(18,8)+.082*n(62,27)+.023*n(187,83))
    z=h+lift*mask
    flow=np.ones_like(z)
    for k in range(18):
        diff=[np.maximum(0,z-np.roll(z,s,a)) for s,a in [(1,0),(-1,0),(1,1),(-1,1)]]
        weight=sum(diff)+.0001
        wash=np.minimum(lift*mask,weight*.045*np.minimum(flow,5))*mask
        nextflow=np.ones_like(flow)
        z-=wash
        for d,(s,a) in zip(diff,[(1,0),(-1,0),(1,1),(-1,1)]):
            nextflow+=np.roll(.84*flow*d/weight,-s,a)
            z+=np.roll(.56*wash*d/weight,-s,a)*mask
        flow=nextflow
        z=np.maximum(h,z)
    np.savez_compressed(out/'dune.npz',bed=h,offset=z-h,flow=flow,mask=mask)
    return z,flow

def sandbank(out):
    # Dedicated UV region with near-shore, damp and dry deposits.
    h,w=3072,2048
    n=layers(h,w,621)
    y,x=np.mgrid[:h,:w].astype('f')
    x=2565+x*70/w
    y=915+y*166/h
    water=2616+.076*(y-998)-x
    band=water+.63*n(10,15)+.11*n(180,325)
    low=np.clip((9-band)/6,0,1)
    ridge=np.cos(14*band+.16*y+n(25,50))
    grit=n(w,h)
    sand=grit*8+n(37,80)*4+ridge*3+n(8,18)*5+n(201,496)*3
    sand-=np.maximum(0,grit-1.7)*41+low*34
    sand+=17*np.exp(-((band-5.3)/.27)**2)
    rgb=sand[...,None]+[206,184,144]
    rgb+=low[...,None]*[-14,-7,1]
    wall=np.asarray(Image.open(out/'Salt.png'))
    Image.fromarray(np.vstack([wall,np.uint8(np.clip(rgb,0,255))])).save(out/'Salt.png',compress_level=2)
