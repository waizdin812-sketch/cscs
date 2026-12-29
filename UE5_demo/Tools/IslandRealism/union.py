"""Read the render layers in ARidgeIsland::Decode order, in metres."""
from pathlib import Path
import sys
from collections import Counter, defaultdict
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'IslandFabric'))
import inventory

def scene(data,layout='Union'):
    h,m,p=inventory.load(data/'Union')
    f=inventory.unpack(data/layout/'Fabric.rdg')
    version,b,n,a,c,r,t=f.ints(7)
    assert version in (8132,8133) and b==len(m) and n==len(p)
    m.extend(f.model() for _ in range(a))
    for old,new,nv,ni in f.array(c,4,'<i4'):
        assert len(m[old][0])==nv and m[old][1].size==ni
        m[old]=m[new]
    for page,slot,idx in f.array(r,3,'<i4'):
        rec=p[page][3][slot].view('<i4')
        assert rec[0]==idx
        rec[0]=-1000
    p.extend(f.page() for _ in range(t))
    doors=f.array(f.ints(1)[0],5)
    return h,m,p,doors,b

def records(pages):
    out=[]
    for k,x,y,rows in pages:
        if k==12:rows=rows[1:]
        ids=rows.view('<i4')[:,0]
        take=ids!=-1000
        if k in (3,13):
            take &= ~np.isin(ids,[19,20,21,25,26,27,28,29,51,52,53,54,68,69,70,71])
        out.append(np.column_stack((rows[take],np.full(int(take.sum()),k,dtype='f4'))))
    return np.concatenate(out)

def axes(rec):
    return rec[:,6:].reshape(-1,4,4)[:,[0,2,1],:3]

def origins(rec):
    return rec[:,[9,17,13]]

def report(data,folder):
    h,m,p,doors,b=scene(data)
    rows=records(p)
    print('base',b,'models',len(m),'pages',len(p),'doors',len(doors),'records',len(rows))
    ids,fin=rows[:,:2].view('<i4').T
    groups=rows[:,22].astype(int)
    with (folder/'slots.txt').open('w') as f:
        for k in np.unique(groups):
            print(k,'pages',sum(g==k for g,*_ in p),'records',int((groups==k).sum()),'finishes',Counter(fin[groups==k].tolist()).most_common(),file=f)
        print('native',Counter(ids[ids<0].tolist()),file=f)
    keys,npick,nums=np.unique(np.stack([groups,fin,ids],axis=1),axis=0,return_index=True,return_counts=True)
    def show(arr):return ' '.join('%.2f'%x for x in arr)
    with (folder/'families.txt').open('w') as f:
        for j in np.argsort(-nums):
            k,mat,i=keys[j]
            rec=rows[npick[j]]
            v=m[i][0] if i>=0 else np.zeros((1,11))
            print('%d %d %d %d %d'%(k,mat,i,nums[j],len(v)),show(v[:,[0,2,1]].min(0)),show(v[:,[0,2,1]].max(0)),':',show(rec[[9,17,13]]),'axes',show(np.linalg.norm(axes(rec[None,:22])[0],axis=0)),show(rec[3:6]),file=f)
    raw=(data/'DistrictSurfaces.bin').read_bytes()
    stream=inventory.Reader(raw)
    with (folder/'district.txt').open('w') as f:
        while stream.cursor<len(raw):
            mat,n,l=stream.ints(3)
            v=stream.array(n,11)
            idx=stream.array(l,1,'<i4')
            print(mat,n,show(v[:,:3].min(0)/100),show(v[:,:3].max(0)/100),show(v[:,6:9].mean(0)),file=f)
    print('route',[(file.name,file.stat().st_size) for file in (data/'Lanwan').glob('*.bin')])
if __name__=='__main__':
    report(*map(Path,sys.argv[1:]))
