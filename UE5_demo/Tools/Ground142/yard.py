import struct,sys
from pathlib import Path
import numpy as np
src,out=map(Path,sys.argv[1:])
# Remove only complete vehicle triangles in the isolated motor-pool
# bays. Rails and painted lines occupy separate sections.
vehicles=[(-741-i*9,-727,.075*(i%3-1)) for i in range(10) if i%3]+[(-671,-715,.13)]
with src.open('rb') as f,out.open('xb') as stream:
    while b:=f.read(12):
        tag,n,k=struct.unpack('<iii',b)
        v=np.fromfile(f,'<f4',n*11).reshape(n,11)
        faces=np.fromfile(f,'<i4',k).reshape(-1,3)
        if tag==55 and n>100000:
            keep=np.ones(len(faces),bool)
            for x,y,a in vehicles:
                u,w=(v[:,:2]/100-[x,y]).T
                p=u*np.cos(a)+w*np.sin(a)
                q=-u*np.sin(a)+w*np.cos(a)
                inside=(abs(p)<1.88)&(abs(q)<3.94)&(v[:,2]>1540)&(v[:,2]<1980)
                rows=inside[faces].all(1)
                print(x,y,rows.sum(),inside[faces].any(1).sum(),v[inside,2].min(),v[inside,2].max())
                assert rows.sum()>1500 and np.array_equal(rows,inside[faces].any(1))
                keep[rows]=False
            used,idx=np.unique(faces[keep],return_inverse=True)
            faces=idx.astype('<i4').reshape(-1,3)
            v=v[used]
        stream.write(struct.pack('<iii',tag,len(v),faces.size))
        v.tofile(stream);faces.tofile(stream)
