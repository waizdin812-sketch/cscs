from pathlib import Path
import numpy as np,struct,sys
src,dst=map(Path,sys.argv[1:])
with src.open('rb') as f,dst.open('wb') as out:
    while b:=f.read(12):
        out.write(b)
        m,n,k=struct.unpack('<iii',b)
        v=np.fromfile(f,'<f4',n*11).reshape(n,11)
        if m==57:
            v[:,10]*=2
            assert v[:,10].max()<1
        if m==58:
            x,y,z=v[:,:3].T/100
            d=2616+.076*(y-998)-x+.27*np.sin(y*2)+.08*np.sin(4*x-y)
            wet=np.clip((9-d)/6,0,1)
            v[:,6:9]*=(1-.45*wet+.15*np.exp(-((d-5.3)/.31)**2))[:,None]*[.87,.77,.62]
        v.tofile(out)
        out.write(f.read(k*4))
