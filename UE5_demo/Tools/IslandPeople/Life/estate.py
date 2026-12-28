"""Survey actual installed 8132 floor plates before binding any beds."""
import numpy as np
from inventory import load,unpack,entries
from mesh import axes

def plates(root):
    _,models,pages=load(root)
    reader=unpack(root/'Fabric.rdg')
    magic,n,t,k,c,d,e=reader.ints(7)
    assert magic==8132 and n==len(models) and t==len(pages)
    models.extend(reader.model() for _ in range(k))
    for _ in range(c):
        i,j,v,f=reader.ints(4)
        assert len(models[i][0])==v and models[i][1].size==f
        models[i]=models[j]
    gone={reader.ints(3) for _ in range(d)}
    pages.extend(reader.page() for _ in range(e))
    bounds={}
    for page,slot,kind,i,m,row in entries(pages):
        if i<0 or kind not in (1,3,10,11,13,14,15,16,17,18) or (page,slot,i) in gone or m==32:continue
        if i not in bounds:
            v,f=models[i]
            if len(v)==0 or f.size==0:continue
            q=np.ascontiguousarray(v[:,[0,2,1]])
            a,b=q.min(0),q.max(0)
            bounds[i]=q,f,(b+a)*.5,(b-a)*.5
        q,f,mid,r=bounds[i]
        mat=axes(row)
        centre=mat[:,:3]@mid+mat[:,3]
        half=np.abs(mat[:,:3])@r
        if max(half[:2])>63. or half[2]<.001 and m==19: continue
        yield i,m,kind,q,f,centre,half,mat
def interior(data):
    return np.fromfile(data/'Lanwan/Interior.bin',dtype='<f4').reshape(-1,8)
