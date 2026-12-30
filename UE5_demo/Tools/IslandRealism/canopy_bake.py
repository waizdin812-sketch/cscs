"""Pack the ortho base colour and inverse-opacity passes of Field trees.

The images are taken from the existing UE meshes with the same material
overrides as ARidgeIsland. Pad empty texels at each boundary to avoid
dull fringes after BC compression and mip filtering.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from PIL import Image

def plate(folder,species,column):
    def read(p):
        img=Image.open(folder/('spruce%d_%d_%d.png'%(species,column,p))).convert('RGBA')
        assert img.size==(1024,1024)
        return np.asarray(img)
    albedo,colour=read(0),read(1)
    foreground=albedo[:,:,:3].max(2)>3
    opacity=colour[:,:,3]<128
    print('spruce',species,column,'base',np.round(albedo.mean(axis=(0,1)),2),
          'coverage',round(foreground.mean(),4),round(opacity.mean(),4),flush=True)
    if foreground.mean()<.014 or foreground.mean()>.78:
        albedo=colour
        foreground=colour[:,:,:3].max(2)>3
    if np.mean(opacity!=foreground)<.002 and opacity.mean()>.01:
        mask=opacity
    else:mask=foreground
    assert .014<mask.mean()<.84,(folder,species,column,mask.mean())
    assert mask[:10].mean()<.004 and mask[-10:].mean()<.004
    assert mask[:,:10].mean()<.004 and mask[:,-10:].mean()<.004
    rgb=albedo[:,:,:3]
    assert np.mean(rgb[mask])>6.
    assert np.mean(np.ptp(rgb[mask],axis=1))>4.,'Missing leaf material'
    y,x=distance_transform_edt(~(mask&foreground),return_distances=False,return_indices=True)
    # Local coverage is also a coarse measure of self-occlusion.
    shade=1.066-.356*gaussian_filter(mask.astype('f4'),12.)
    if column!=3:shade*=np.linspace(1.11,.707,len(mask))[:,None]
    filled=np.clip(rgb[y,x]*shade[:,:,None],0,255).astype('u1')
    out=Image.fromarray(filled).resize((512,512),Image.Resampling.LANCZOS)
    out.putalpha(Image.fromarray(mask.astype('u1')*255).resize((512,512),Image.Resampling.LANCZOS))
    print('ink',np.percentile(rgb[mask],[15,50,85],axis=0).round().tolist())
    return out

def build(folder,out):
    sheet=Image.new('RGBA',(2048,2048))
    for row,species in enumerate([0,1,3]):
        for i in range(4):sheet.paste(plate(folder,species,i),(i*512,row*512))
    sheet.save(out)
    assert out.stat().st_size<50000000
if __name__=='__main__':
    import sys
    build(*map(Path,sys.argv[1:3]))
