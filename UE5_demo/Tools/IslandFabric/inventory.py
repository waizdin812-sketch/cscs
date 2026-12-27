"""Read the active Union layers using RidgeIsland::Decode semantics (little endian)."""
from pathlib import Path
import numpy as np
import zlib,struct,sys
from collections import Counter,defaultdict
class Reader:
    def __init__(self,b):
        self.b=b
        self.cursor=0
    def ints(self,n):
        data=struct.unpack_from('<%di'%n,self.b,self.cursor)
        self.cursor+=4*n
        return data
    def array(self,rows,width,dtype='<f4'):
        a=np.frombuffer(self.b,dtype,rows*width,self.cursor).reshape(rows,width)
        self.cursor+=a.nbytes
        return a
    def model(self):
        n,i=self.ints(2)
        assert i%3==0
        return self.array(n,11),self.array(i//3,3,'<u4')
    def page(self):
        k,x,y,n=self.ints(4)
        return k,x,y,self.array(n,22)
    def done(self):
        assert self.cursor==len(self.b)
def unpack(path):
    data=path.read_bytes()
    b=bytearray(zlib.decompress(data[4:]))
    assert len(b)==struct.unpack_from('<I',data)[0]
    return Reader(b)
def load(root):
    b=bytearray()
    for i in range(16):
        raw=(root/f'Map{i:02}.rdg').read_bytes()
        total,size=struct.unpack_from('<II',raw)
        block=zlib.decompress(raw[8:])
        assert size==len(block)
        b.extend(block)
        if len(b)==total:break
    assert len(b)==total
    r=Reader(b)
    version,n,t,l=r.ints(4)
    assert version==6505
    terrain=r.array(2049,2049)
    r.array(l,3)
    models=[r.model() for _ in range(n)]
    pages=[r.page() for _ in range(t)]
    r.done()
    r=unpack(root/'Furniture.rdg')
    version,base,m,p=r.ints(4)
    assert version==8114 and base==n
    models.extend(r.model() for _ in range(m))
    for _ in range(p):
        slot,k,x,y,count,size=r.ints(6)
        assert pages[slot][:3]==(k,x,y) and len(pages[slot][3])==count
        rows=r.array(size,22)
        if k!=13 or slot%3:pages[slot]=k,x,y,rows
    r.done()
    r=unpack(root/'Streetcraft.rdg')
    version,m,p=r.ints(3)
    assert version==8116
    base=len(models)
    models.extend(r.model() for _ in range(m))
    for _ in range(p):
        k,x,y,rows=r.page()
        rows.view('<i4')[:,0]+=base
        pages.append((k,x,y,rows))
    r.done()
    return terrain,models,pages
def live(k,i):
    return i>=0 and not (k in (3,13) and (19<=i<=21 or 25<=i<=29 or 51<=i<=54 or 68<=i<=71))
def entries(pages):
    for page,(k,x,y,rows) in enumerate(pages):
        for slot,row in enumerate(rows):
            i,m=row[:2].view('<i4')
            if (k==12 and slot==0) or not live(k,i):continue
            yield page,slot,k,int(i),int(m),row
if __name__=='__main__':
    terrain,models,pages=load(Path(sys.argv[1]))
    out=Path(sys.argv[2])
    print(len(models),len(pages),terrain.min(),terrain.max())
    sample={}
    stats=Counter()
    totals=defaultdict(Counter)
    for p,s,k,i,m,row in entries(pages):
        key=k,i,m
        stats[key]+=1
        totals[k][m]+=1
        sample.setdefault(key,row)
    with (out/'models.tsv').open('w') as f:
        print('kind model finish count vertices minXYZ maxXYZ originXYZ axisXYZ'.replace(' ','\t'),file=f)
        for key in sorted(stats,key=lambda a:(a[0],-stats[a],a[1])):
            k,i,m=key
            v=models[i][0][:,[0,2,1]]
            if not len(v):continue
            r=sample[key]
            fmt=lambda a:','.join('%.3f'%u for u in a)
            print(k,i,m,stats[key],len(v),fmt(v.min(0)),fmt(v.max(0)),fmt(r[[9,17,13]]),fmt(r[[6,14,10]]),sep='\t',file=f)
    for k in sorted(totals):print(k,totals[k].most_common())
    for i in [2704,2705,2993,2994,5784,2756]:
        a,f=models[i]
        print(i,a[:4],f[:2])
