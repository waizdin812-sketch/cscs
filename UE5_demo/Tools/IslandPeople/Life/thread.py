"""Mark the jacket, sleeves and piping using the same tailored panels.

A mask for each cut is shared by all residents. The mask stops before any
retargeted fingers. Its values preserve the shade of seams and lapels.
"""
import struct, sys, zlib
from pathlib import Path
import numpy as np
import tailor
from skeleton import pivots
from loungewear import read_suit

def mask(p,model,style,level,clothes):
    g=tailor.Pattern(level)
    dark=(0.,0.,0.)
    mid=(.5,.5,.5)
    shirt=mid if style==1 else dark
    tailor.trousers(g,p,model,style,dark)
    tailor.sleeves(g,p,model,style,mid,shirt)
    tailor.jacket(g,p,model,style,mid,shirt)
    v,j,w,c,f=g.arrays()
    n=len(v)
    actual=clothes[0]
    assert len(actual)>=n and np.allclose(actual[:n,:3],v[:,:3],atol=.0001)
    keep=np.zeros(len(actual),dtype='u1')
    keep[:n]=c[:,0]
    assert np.count_nonzero(keep)>70
    return keep

def run(data,source,out):
    out.mkdir(exist_ok=True,parents=True)
    for m,p in enumerate(pivots(data)):
        for l in (0,1):
            prefix='Indoor' if m==1 else 'Wardrobe'
            raw=(source/f'{prefix}{m}_{l}.bin').read_bytes()
            magic,n,model,level=struct.unpack_from('<4i',raw)
            assert (magic,model,level)==(13244,m,l)
            at=16+n
            with (out/f'Thread{m}_{l}.bin').open('xb') as fd:
                fd.write(struct.pack('<iI',13811,zlib.crc32(raw)))
                for style in range(3):
                    part,at=read_suit(raw,at)
                    fabric=mask(p,m,style,l,part)
                    fd.write(struct.pack('<i',len(fabric)))
                    fd.write(fabric.tobytes())
                    print('tint',m,l,style,len(fabric),np.count_nonzero(fabric))
            assert at==len(raw)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
