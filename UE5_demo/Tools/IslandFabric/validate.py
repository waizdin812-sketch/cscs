from inventory import *
from collections import Counter
from scipy.ndimage import label
from pathlib import Path
import csv
data,out=map(Path,sys.argv[1:3])
_,models,pages=load(data/'Union')
r=unpack(out/'Fabric.rdg')
magic,base,size,added,changed,pruned,bins=r.ints(7)
assert (magic,base,size)==(8133,len(models),len(pages))
records=Counter()
faces=0
for i in range(added):
    v,f=r.model()
    models.append((v,f))
    assert len(v)>=3 and len(f) and f.max()<len(v) and np.isfinite(v).all()
    n=np.linalg.norm(v[:,3:6],axis=1)
    assert n.min()>.88 and n.max()<1.12,(i,n.min(),n.max())
    faces+=len(f)
for i in range(changed):
    a,b,v,f=r.ints(4)
    assert len(models[a][0])==v and models[a][1].size==f
    if v in [480,456] and np.ptp(models[a][0][:,0])>13.9:
        assert np.array_equal(models[a][0][:,:2],models[b][0][:,:2])
        assert (models[b][0][:,2]<=models[a][0][:,2]).all()
    models[a]=models[b]
hidden=set()
for i in range(pruned):
    p,s,idx=r.ints(3)
    k=pages[p][0]
    assert (p,s) not in hidden and 0<=p<len(pages) and 0<=s<len(pages[p][3])
    hidden.add((p,s))
    assert pages[p][3].view('i')[s,0]==idx
    assert idx<0 or (k in (3,13) and 6575<=idx<6630) or (k==16 and 6910<=idx<base) or (k==13 and 1405<=idx<=1410)
for _ in range(bins):
    k,x,y,rows=r.page()
    assert k in (1,10,13,14,15,17,18)
    assert len(rows)>0
    for a in rows:
        i,m=a[:2].view('i')
        plant=i in (-3,-5) and k==1 and m==0 and a[2]==-1 and .17<=a[11]<=1.68
        if plant:assert abs(a[21]+(.48 if i==-5 else 1.35))<.0001
        assert (plant or base<=i<len(models)) and 0<=m<=49 and np.isfinite(a[2:]).all()
        if k==17:assert a[2]<0
        if k==18:assert a[2]>0
        if m==32:assert k==10 and a[2]>0 and len(models[i][0])==4
        assert abs(np.linalg.det(a[6:18].reshape(3,4)[:,:3]))>.001
        records[k]+=1
n,=r.ints(1)
porches=r.array(n,5)
assert n==len((out/'parcels.tsv').read_text().splitlines())-1 and np.isfinite(porches).all()
steps,=r.ints(1)
for _ in range(steps):
    slot,=r.ints(1)
    upper,lower=r.array(2,3)
    assert 0<=slot<n and abs(upper[2]-lower[2]-3.495)<.001
    assert np.linalg.norm(lower[:2]-porches[slot,:2])<5.1
r.done()
print('geometry',added,faces,'changed',changed,'clear',pruned,'pages',bins,'rows',records)
def read(p):return np.fromfile(p,'u1').reshape(4096,4096)
old=read(data/'Lanwan/Route.bin');new=read(out/'Route.bin')
roof=read(out/'Roof.bin');prior=read(data/'Lanwan/Navigator/Roof.bin')
change=new!=old
print('changed cells',change.sum(),np.unique(old[change],return_counts=True))
assert np.all(old[change]==4) and np.all(new[change]==0) and np.all(change[prior!=roof])
from PIL import Image
def types(path):
    r,g,b=np.asarray(Image.open(path).convert("RGB")).transpose(2,0,1)
    return ((r==22)&(g==44)&(b==52))|(((r>140)&(g>130)&(r>g)&(b<172)).astype('u1')*2)
assert np.array_equal(types(data/'Lanwan/Chart.png'),types(out/'Chart.png'))
# Every connected walkable component should remain connected, including all island approaches.
deltas=[]
for c in [old,new]:
    lab,n=label(c!=0)
    regions=np.bincount(lab.ravel())
    print('navigation',n,regions[1:].max(),sum(regions[1:]>100))
    if c is old:before=lab;n0=n
    else:
        assert n==n0
        assert np.array_equal((before>0)&~change,lab>0)
        pair=np.unique((before.astype('i8')*(n+1)+lab)[lab>0])
        assert len(pair)==n
for name in ('Journeys','Life'):
    r=Reader((data/'Union'/(name+'.bin')).read_bytes())
    if name=='Journeys':assert r.ints(1)==(11901,)
    num,=r.ints(1)
    for i in range(num):
        n=r.ints(3)[-1] if name=='Journeys' else r.ints(4)[0]
        p=r.array(n,3)[:,:2]/100+1024
        x,y=np.int32(p).T
        assert not np.any(change[y,x])
    r.done();print('unchanged itinerary points',name,num)
rows=list(csv.DictReader((out/'parcels.tsv').open(),delimiter='\t'))
assert steps==sum(row['type']=='shop' for row in rows)
r=Reader((out/'Blocks.bin').read_bytes())
n,=r.ints(1)
assert n==199+len(rows)
for i in range(n):
    z,count,idx=r.ints(3);v=r.array(count,2,'<i4');f=r.array(idx//3,3,'u1')
    assert f.max()<len(v)
    if i>=199:
        site=rows[i-199]
        assert np.linalg.norm(np.array([float(site[a]) for a in ('x','y')])-v.mean(0)/100)<.02
r.done()
print('chart footprints',n)
print('VALIDATED')
