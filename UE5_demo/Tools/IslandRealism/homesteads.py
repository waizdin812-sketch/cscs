"""Identify live building shells by geometry, not by historical lot number.

The street works moved some cottages. Match their exact mesh corners, paint,
UV seams and winding and keep the current door, hand and floor elevation.
"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import sys,itertools
import numpy as np
from region import Local,Mesh,crc
from civic_parts import *
import union,village,craft,domestic

def recipes():
    for hand in (-1,1):
        for trade in range(4):
            for style,n in [('home',8),('farm',4),('market',1),('shop',3)]:
                for plan in range(n):
                    yield style,hand,trade+4 if style=='shop' else trade,plan

def key(v,f):return len(v),len(f),crc(v),crc(f)

@lru_cache(maxsize=None)
def original(recipe):
    shell,details,*_=village.house(*recipe)
    return [(kind,key(v,f),mat) for kind,g in ((10,shell),(1,details)) for mat,v,f in g.arrays()]

def survey(models,pages,first):
    codes={key(v,f):j for j,(v,f) in enumerate(models) if j>=first}
    buildings=defaultdict(dict)
    potential=set()
    for j,(kind,x,y,rows) in enumerate(pages):
        if kind not in (1,10):continue
        for k in np.flatnonzero(rows[:,:1].view('<i4').ravel()>=first):
            row=rows[k]
            model,finish=map(int,row[:2].view('<i4'))
            tr=row[6:18].tobytes()
            buildings[tr][kind,model,finish]=(j,int(k),row)
            if kind==10 and finish==5:potential.add(tr)
    matched={}
    used=Counter()
    for recipe in recipes():
        pieces=[(kind,codes.get(tag,-1),mat) for kind,tag,mat in original(recipe)]
        source=set(pieces)
        for tr,group in buildings.items():
            if tr in matched or not source.issubset(group):continue
            records=[group[part] for part in pieces]
            matched[tr]=recipe,records
            used[recipe[0]]+=1
    print('house match',dict(used),'missing',len(potential-set(matched)))
    for tr in sorted(potential-set(matched))[:4]:print('unknown',list(buildings[tr])[:14])
    return list(matched.values())

if __name__=='__main__':
    h,m,p,doors,first=union.scene(Path(sys.argv[1]))
    actual=survey(m,p,first)
    print('MATCH',len(actual),len(doors),len(set(recipe for recipe,group in actual)))
    report=Path(sys.argv[2])
    with (report/'houses.tsv').open('w') as f:
        for j,(key,group) in enumerate(actual):
            q=group[0][2]
            print(j,*key,*q[[9,17,13,6,14]],sep='\t',file=f)
    for mid in [2685,2689,2890,3546,4163]:
        v,f=m[mid]
        print('wall',mid,v[:,[0,2,1]].min(0),v[:,[0,2,1]].max(0),v[0,:3])
    hist=Counter()
    for kind,x,y,rows in p:
        if kind!=10:continue
        for r in rows:
            i,mat=r[:2].view('<i4')
            if i<0 or mat not in (1,3):continue
            v=m[i][0]
            if len(v) not in (456,480):continue
            q=tuple(v[:,[0,2,1]].min(0).round(2)),tuple(v[:,[0,2,1]].max(0).round(2))
            hist[q]+=1
    print('walls',hist.most_common(8))


# The original material batches mix eaves, windows, stair trim and furniture.
# Substitute only the faces in the roof and the porch cover. Comparing the
# oriented corners lets the Classic survey keep all of its own UVs and floors.
class Bare:
    def porch(self,*args):pass
    def roof(self,*args):pass

def surfaces(recipe,bare=False):
    shell,trim,*_=village.house(*recipe,exterior=Bare() if bare else None)
    return {(kind,mat):(v,f.reshape(-1,3))
            for kind,mesh in ((10,shell),(1,trim)) for mat,v,f in mesh.arrays()}

def facets(v,f):
    return list(np.ascontiguousarray(v[f,:3],'<f4').reshape(-1,9).view('S36').reshape(-1))

def geom(v,f):return len(v),len(f),crc(v[:,:3].copy()),crc(f)

@lru_cache(maxsize=1)
def reference():
    catalogue=defaultdict(list);cuts={}
    for recipe in recipes():
        native=surfaces(recipe)
        for (kind,mat),(v,f) in native.items():
            catalogue[kind,mat,geom(v,f)].append(recipe)
        if recipe[0] not in ('farm','home'):continue
        plain=surfaces(recipe,True)
        reject={}
        for k,(v,f) in native.items():
            gone=Counter(facets(v,f))
            if k in plain:gone.subtract(facets(*plain[k]))
            assert all(n>=0 for n in gone.values()),(recipe,k)
            if +gone:reject[k]=+gone
        assert (10,5) in reject
        cuts[recipe]=reject
    return catalogue,cuts

@lru_cache(maxsize=4)
def gutters(farm,hip):
    b=Mesh()
    domestic.rainline(b,4.55 if farm else 4.15,4.,3.12,hip,farm)
    return {(1,m):Counter(facets(v,f)) for m,v,f in b.arrays()}

def lots(models,pages,first,classic):
    catalogue,cuts=reference()
    parts=defaultdict(list)
    for j,(kind,x,y,rows) in enumerate(pages):
        if kind not in (10,1):continue
        for k in np.flatnonzero(rows[:,:1].view('<i4').ravel()>=first):
            row=rows[k]
            i,mat=map(int,row[:2].view('<i4'))
            parts[row[6:18].tobytes()].append((kind,mat,i,j,int(k),row))
    for components in parts.values():
        if not any(k==10 and m==19 for k,m,*_ in components):continue
        scores=Counter()
        for k,m,i,*_ in components:
            candidates=catalogue[k,m,geom(*models[i])]
            scores.update(candidates)
        assert scores
        best,n=scores.most_common(1)[0]
        assert n>=5,(best,n)
        if best[0] in ('shop','market'):
            yield best,components[0][-1],()
            continue
        # A mirrored farm with closed shutters can give tied signatures. The
        # actual ridge, porch and chimney faces must all agree on one hand.
        for choice,count in scores.most_common():
            if count<n-1 or choice[0]!=best[0]:continue
            removal=cuts[choice]
            outstanding={k:g.copy() for k,g in removal.items()}
            # 8132 predates the stormwater downpipes and collection channels.
            if classic:
                for k,faces in gutters(choice[0]=='farm',bool(choice[2]&2)).items():
                    outstanding[k]-=faces
            replace=[]
            for k,m,i,j,slot,row in components:
                if (k,m) not in outstanding:continue
                v,f=models[i]
                todo=outstanding[k,m]
                accepted=np.ones(len(f),dtype=bool)
                for t,signature in enumerate(facets(v,f)):
                    if todo[signature]:
                        todo[signature]-=1
                        accepted[t]=False
                if not accepted.all():
                    replace.append((k,m,i,j,slot,row,accepted))
            if all(not +q for q in outstanding.values()):
                yield choice,components[0][-1],replace
                break
        else:
            raise ValueError(('roof mismatch',best,n,components[0][-1][[9,17]],[(k,sum((+q).values())) for k,q in outstanding.items()]))

def design_set():
    # Stable spatial bag of variants. Penalize an identical neighbour even
    # when it happens to fall across a chunk boundary.
    prior=[]
    def choose(x,y):
        seed=crc(np.rint([x*20,y*20]).astype('<i4'))
        scores=np.random.default_rng(seed).random(8)
        for u,v,j in prior:
            d=(x-u)**2+(y-v)**2
            if d<150**2:scores[j]+=min(5,5000./max(1.,d))
        j=int(np.argmin(scores))
        prior.append((x,y,j))
        return j
    return choose

from cottages import Style,stores

@lru_cache(maxsize=None)
def covering(recipe,design):
    g,b=Mesh(),Mesh()
    style,hand,trade,plan=recipe
    if style in ('home','farm'):
        farm=style=='farm'
        w=4.55 if farm else 4.15
        material=1 if farm else 3
        new=Style(recipe,design)
        new.roof(g,b,w,4.,3.12,material,(.75,.67,.54) if farm else (.91,.83,.71))
        new.porch(g,b,0 if farm else hand*.89,1.55+.22*(plan%4),w)
    else:stores(g,b,recipe,design)
    return [(kind,mat,v,f) for kind,shape in ((10,g),(1,b)) for mat,v,f in shape.arrays()]

def wall_shelves(plan,mask,models,pages,report):
    """Seat the loose books in already baked mezzanines on their shelf.

    The old detail batch contains both the books and the light fixture.
    Locate the book blocks and their printed spines in room coordinates,
    so rebuilt rooms, different shop hands and neighbouring props are safe.
    """
    from mesh import place,axes
    from scipy.spatial import cKDTree
    from math import atan2
    rooms=[Local(plan,(x,y,z+3.495),atan2(sn,cs))
           for kind,hand,trade,allocation,design,x,y,z,cs,sn in report if kind=='shop']
    if not rooms:return
    tree=cKDTree([t.origin[:2] for t in rooms])
    for page,(layer,x,y,rows) in enumerate(pages):
        if layer!=17:continue
        select=np.flatnonzero(np.isin(rows[:,1].view('<i4'),[29,34]))
        if not len(select):continue
        distances,indices=tree.query(rows[select][:,[9,17]])
        for slot,d,idx in zip(select,distances,indices):
            if d>7.8:continue
            r=rows[slot];model,mat=map(int,r[:2].view('<i4'))
            if model<0:continue
            s=rooms[idx]
            v,f=models[model]
            q=place(r,v[:,[0,2,1]])
            q[:,:2]=s.local(q[:,:2]);q[:,2]-=s.origin[2]
            inside=np.all((q>[-1.612,-.168,1.494])&(q<[-.57,.168,1.822]),axis=1)
            if int(inside.sum())!=(28 if mat==29 else 112):continue
            if np.any(inside[f].any(axis=1)!=inside[f].all(axis=1)):continue
            delta=np.linalg.solve(axes(r)[:,:3],np.r_[s.xy(0,3.583)-s.origin[:2],0.])
            moved=v.copy()
            moved[inside,:3]+=delta[[0,2,1]]
            plan.revisions[mask].append((page,int(slot),model,mat))
            plan.add(moved,f,mat,r[6:],15,False,r[3:6],mask)
            plan.stats['shelf_parts.'+str(mask)]+=1

def renew(plan):
    import envelopes
    import aerials
    from arcades import landings
    facades={}
    plan.rural_plans={}
    for mask,version in ((1,'Union'),(2,'Survey'),(4,'Classic')):
        if mask==1:m,p,base=plan.models,plan.pages,plan.base
        else:_,m,p,doors,base=union.scene(plan.data,version)
        facades[mask]=envelopes.survey(m,p)
        landings(plan,mask,m,p)
        catalog=sorted(lots(m,p,base,mask==4),key=lambda a:(a[1][9],a[1][17]))
        assert len(catalog)==len(plan.doors),(version,len(catalog))
        select=design_set();count=Counter()
        report=[]
        for recipe,r,edits in catalog:
            shape,hand,trade,allocation=recipe
            tr=r[6:].copy()
            x,y=tr[3],tr[11]
            design=select(x,y)
            count[shape]+=1
            for kind,mat,i,page,index,row,keep in edits:
                plan.revisions[mask].append((page,index,i,mat))
                if keep.any():
                    v,f=m[i]
                    used,remap=np.unique(f[keep].reshape(-1),return_inverse=True)
                    plan.add(v[used],remap.reshape(-1,3),mat,row[6:],kind,kind==10,row[3:6],mask)
            roof=covering(recipe,design)
            aerials.cottage(plan,recipe,design,tr,roof,mask)
            for kind,mat,v,f in roof:
                plan.add(v,f,mat,tr,kind,kind==10,(1,1,1),mask)
            report.append((shape,hand,trade,allocation,design,x,y,tr[7],tr[0],tr[8]))
        wall_shelves(plan,mask,m,p,report)
        with (plan.out.parent/(version+'.tsv')).open('w') as stream:
            for row in report:print(*row,sep='\t',file=stream)
        if mask in (1,2):
            plan.rural_plans[mask]=(report,plan.doors if mask==1 else doors)
        print('residential',version,dict(count),len(plan.revisions[mask]))
        for key,v in count.items():plan.stats[version+'.'+key]=v
        del m,p,catalog
    envelopes.add_to(plan,facades)
    aerials.tower(plan,facades)
    import streetvideo
    streetvideo.install(plan,facades)

