from pathlib import Path
import numpy as np,struct,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
src,dst=map(Path,sys.argv[1:])
with src.open('rb') as f,dst.open('xb') as out:
    while b:=f.read(12):
        out.write(b)
        m,n,k=struct.unpack('<iii',b)
        v=np.fromfile(f,'<f4',n*11).reshape(n,11)
        faces=np.fromfile(f,'<i4',k).reshape(-1,3)
        if m%100 in (53,54,55,56,58):
            # A shared integer translation per connected UV island leaves
            # interpolation and gradients intact, including across wrap seams.
            graph=coo_matrix((np.ones(k,'u1'),(faces.ravel(),faces[:,[1,2,0]].ravel())),shape=(n,n))
            count,ids=connected_components(graph,directed=False)
            uv=v[:,9:11]
            offsets=np.zeros((count,2),'f')
            offsets[ids]=np.round(uv)
            uv-=offsets[ids]
            if m==58:
                uv[:]=(v[:,:2]-[260000,99800])/310
            assert np.isfinite(v).all()
        v.tofile(out)
        faces.tofile(out)
