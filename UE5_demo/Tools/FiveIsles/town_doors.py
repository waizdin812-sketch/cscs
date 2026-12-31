"""Locate entrances in the installed centre. Use the same axes, mask and
wall modules as the island, including the revised cottages and boarding houses.
No baked centre mesh is duplicated or edited by this tool.
"""
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from parcels import *
from atlas import DATA,TOOLS
sys.path.insert(1,str(TOOLS/'IslandRealism'))
import union
from mesh import place,axes
from inventory import Reader
from audit_landmarks import payload,CELLS,HEIGHTS
from scipy.spatial import cKDTree

def overlay(raw=None,ordinal=None):
    r=Reader(payload(DATA/'Weathered') if raw is None else raw)
    version,_,_,masks=r.ints(4)
    assert 16008<=version<=16012
    for _ in range(masks):
        _,_,n=r.ints(3)
        r.cursor+=(n+3)//4*4
    for _ in range(3):
        _,n=r.ints(2)
        r.cursor+=n*16
    r.cursor+=2*HEIGHTS+2+CELLS*4
    blocks=r.ints(1)[0]
    r.cursor+=blocks*36
    n,t=r.ints(2)
    assert 0<n<=50000 and 0<t<=50000,(n,t)
    models=[r.model() for _ in range(n)]
    for j in range(t):
        if ordinal is not None:ordinal[:]=[j]
        kind,x,y,mask,count=r.ints(5)
        page=r.array(count,22)
        if kind not in (1,3,10,11,12,14,15):continue
        yield kind,mask,models,page

def centres(v,t):
    # Heads and both jambs are independent metalwork, sometimes in the
    # same draw call as the windows. Test widths in the facade's local axes.
    # Front quadrilaterals have normals along Y and two coplanar triangles.
    tri=v[:,[0,2,1]]
    ids=t[(v[t[:,0],5]<-.9999)&(v[t[:,1],5]<-.9999)&(v[t[:,2],5]<-.9999)]
    if not len(ids):return []
    pts=tri[ids];bottom=pts.min(axis=1);top=pts.max(axis=1)
    dx,dy,dz=(top-bottom).T
    jamb=(np.abs(dx-.078)<.001)&(dz>=2.12)&(dz<3.26)
    heads=(dx>1.08)&(dx<6.)&(np.abs(dz-.084)<.001)
    if not jamb.any() or not heads.any():return []
    mx,my,mz=((bottom+top)*.5).T
    spans=[]
    for j in np.flatnonzero(heads):
        ends=[]
        for k in (-1.,1.):
            candidates=np.flatnonzero(jamb&(np.abs(mx-mx[j]-k*(dx[j]*.5-.036))<.002)&
                         (np.abs(my-my[j])<.002)&(np.abs(top[:,2]-top[j,2])<.002))
            if len(candidates):ends.append(candidates[0])
        if len(ends)==2:
            attrs=(mx[j],my[j]+.145,bottom[ends[0],2],dx[j],dz[ends[0]]-.084)
            if not any(np.linalg.norm(np.subtract(q,attrs))<.003 for q in spans):spans.append(attrs)
    return spans

def civic():
    cache={}
    placements=[]
    hinges=[]
    for kind,mask,models,rows in overlay():
        if kind==12:
            hinges.append(place(rows[0],(0,.74,1.24)));continue
        for idx in np.flatnonzero(np.isin(rows[:,1].view('<i4'),[9,68])):
            row=rows[idx]
            model=int(row[:1].view('<i4')[0])
            if model<0:continue
            if model not in cache:cache[model]=centres(*models[model])
            for x,y,z,w,h in cache[model]:
                xx,yy,zz=place(row,(x,y,z))
                angle=atan2(row[14],row[6])
                candidate=(xx,yy,zz,angle,w,h,'public',model,mask)
                if not any(np.linalg.norm(np.subtract(a[:3],candidate[:3]))<.15 for a in placements):placements.append(candidate)
    return placements,hinges

def country(edition):
    import homesteads
    _,m,p,_,base=union.scene(DATA,edition)
    entries=[];hinges=[]
    for recipe,row,edits in homesteads.lots(m,p,base,edition=='Classic'):
        style,hand,_,_=recipe
        dx=hand*.89 if style in ('shop','home') else 0.
        width={'market':4.2,'shop':1.72,'home':1.72,'farm':2.8}[style]-.232
        angle=atan2(row[14],row[6])
        entries.append((*place(row,(dx,-4.,0.)),angle,width,2.455,style,hand,0))
        if style=='shop':
            # The balcony slab has a 115 mm topping above the first-storey beam.
            entries.append((*place(row,(0.,-2.59,3.495)),angle,1.708,2.304,'balcony',hand,0))
    for kind,x,y,rows in p:
        if kind==12 and len(rows)>1:hinges.append(place(rows[0],(0,.74,1.24)))
    return entries,hinges

def inspect(dest):
    dest.mkdir(parents=True,exist_ok=True)
    a,b=civic()
    print('retrofitted frame sizes',Counter((round(w,2),round(h,2)) for x,y,z,t,w,h,role,m,k in a))
    for edition in ('Union','Classic'):
        bins,doors=country(edition)
        doors+=b
        tree=cKDTree(np.array(doors))
        counts=Counter();measures=Counter()
        seen=np.empty((0,3))
        with (dest/(edition+'.tsv')).open('w',encoding='utf8') as out:
            for row in sorted(bins+a):
                x,y,z,t,w,h,role,m,mode=row
                anchor=np.array([x,y,z+1.24])
                exists=tree.query(anchor)[0]
                counts[role,exists<1.06]+=1
                if len(seen) and np.linalg.norm(seen-anchor,axis=1).min()<.103:raise ValueError(row)
                seen=np.vstack((seen,anchor))
                print(*[round(float(q),5) for q in row[:6]],role,m,mode,round(exists,4),sep='\t',file=out)
                measures[mode]+=1
        print(edition,'framed',counts,'masks',measures,'original doors',len(doors))

def entrance_lite(c,mode):
    a=Shape()
    panel=87 if mode=='wood' else 91
    a.block(111,GLAZE,0,.74,1.55,.026,1.369,1.682)
    a.block(panel,c,0,.742,.373,.069,1.464,.68)
    for y in (.066,1.42):a.block(panel,c,0.,y,1.248,.086,.106,2.431)
    for z in (.108,.694,2.399):
        a.block(panel,c,0.,.741,z,.089,1.47,.144)
    for s in (-1.,1.):
        a.block(-90,BRASS,s*.055,.74,.148,.022,1.248,.173)
        a.block(-96,CREAM,s*.02,.741,1.313,.011,1.277,.133)
        for z in (.991,1.459):a.pole(-91,BRASS,(s*.043,1.382,z),(s*.144,1.382,z),.016,n=6)
        a.drum(-91,BRASS,s*.139,1.382,.954,.023,.541,8)
    if mode=='wood':
        for y in (.521,.971):a.block(87,c,0.,y,1.593,.058,.052,1.541)
        a.block(87,c,0,.741,1.719,.058,1.274,.072)
    return a

def fit(plot,i,role,width,height):
    clear=width-.164 if role=='public' else width
    double=clear>=2.24
    span=(min(clear,2.937)*.5 if double else min(clear,1.54))-.025
    h=min(2.49,height-.029)
    mode=('solid' if role in ('farm','home') or clear<1.29 else
          'wood' if role in ('balcony','market') or i%5 in (1,2) else 'aluminium')
    options=(CEDAR,NUT,srgb('6f513b'),srgb('31535c'),srgb('805044'),srgb('50604b'),srgb('81573f'))
    c=options[i%7] if mode!='aluminium' else [DARK,TEAL,DENIM,BRONZE][i%4]
    style=i%2
    # Wide garage and market openings get a pair of leaves sharing a
    # centre line. Any remaining space is a real fixed glazed sidelight.
    side=(span+.021)*(1. if double else .5)
    def trim():
        a=Shape()
        for sign in (-1.,1.):
            x=sign*(side+.012)
            a.block(-91,c,x,0.,height*.5,.045,.145,height)
            wing=clear*.5-side
            if wing>.044:
                middle=sign*(side+wing*.5)
                a.block(111,GLAZE,middle,0.,height*.5,wing,.046,height)
                a.block(91,c,middle,0.,.341,wing,.074,.682)
                a.block(91,c,middle,0.,1.303,wing,.072,.09)
        if height-h>.074:
            a.block(111,GLAZE,0,0,(height+h)*.5,side*2,.043,height-h)
            a.block(91,c,0.,0.,h+.051,side*2,.14,.097)
        return a
    plot.model(('reveal',clear,height,c),trim,0,0,k=10,dry=True)
    for sign in ((-1.,1.) if double else (1.,)):
        plot.door(('centre',mode,c,style),side*sign,0.,0.,sign*pi*.5,
            lambda:entrance(87,c,style=style) if mode=='solid' else entrance_lite(c,mode),
            inside=role=='public' and clear<1.48,span=span,height=h)
    for n,y in enumerate((-.571,0.,.571)):
        plot.test(role+str(i)+'.'+str(n),0.,y)

def store_editions(source,dest,proof):
    for edition in ('Union','Classic'):
        q=Plans(dest,proof,'Fitted'+edition)
        counts=Counter()
        for i,row in enumerate((source/(edition+'.tsv')).read_text().splitlines()):
            raw=row.split('\t')
            x,y,z,t,w,h=map(float,raw[:6])
            kind=raw[6]
            assert float(raw[9])>1.06 and not int(raw[8])
            plot=Plot(q,1,(x,y,z),t)
            fit(plot,i,kind,w,h)
            # A short gangplank spans the gap between these four quayside
            # halls and their existing timber jetty. Both layouts share it.
            if kind=='public' and int(raw[7]) in (12671,6847,6723,6533):
                a=Shape()
                a.block(87,CEDAR,.0,-.491,-.096,2.21,1.057,.19)
                for x1 in (-.904,.904):a.block(-91,BRASS,x1,-.467,.006,.044,.883,.013)
                plot.put(a)
                plot.test('quay'+str(i),0.,-.839)
            key=(kind,round(w,2))
            if counts[key]<2:
                plot.shot(kind+str(i),.069,-3.02 if w>=1.48 else -1.786,0.,90,-8,hour=12.4)
            counts[key]+=1
        assert len(q.tests)>4000
        q.end()
        (proof/'tests.views').replace(proof/('tests'+edition+'.views'))
        print(edition,counts)

if __name__=='__main__':
    dest,proof=map(Path,sys.argv[1:3])
    if len(sys.argv)<4:inspect(proof);source=proof
    else:source=Path(sys.argv[3])
    store_editions(source,dest,proof)

