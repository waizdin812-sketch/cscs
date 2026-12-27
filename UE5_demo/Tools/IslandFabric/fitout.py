"""Lay out real rooms on the live island floor plates, before the exterior joinery pass."""
import csv
from collections import Counter
from functools import partial
from math import pi
import numpy as np
from floorplans import floors,contents
from clearances import FloorGrid,owner_records
from apartments import unit
from public_rooms import small_suite
import suites

def install(p,key,build):
    """Create a spring-loaded task chair or a whole room only once. Return its floor envelope."""
    if not hasattr(p,'room_bounds'):p.room_bounds={}
    if key in p.room_bounds:return p.room_bounds[key]
    room=build()
    low=np.array([1e5,1e5,1e5]);high=-low
    for label,g in [('solid',room.fixed),('detail',room.close)]:
        if not g.parts:continue
        # Dedicated woven fabric & glazed wet-room tile. Outdoor signage, cushions
        # bundled with legacy meshes and existing glass retain their previous slots.
        if 23 in g.parts:g.parts[34]=g.parts.pop(23)
        if 7 in g.parts:
            if 38 not in g.parts:g.parts[38]=g.parts.pop(7)
            else:raise ValueError(key)
        p.register((key,label),g)
        for i,m in p.cache[key,label]:
            v,_=p.added[i-len(p.models)]
            xyz=v[:,[0,2,1]]
            low=np.minimum(low,xyz.min(0))
            high=np.maximum(high,xyz.max(0))
    assert low[2]>-.07 and high[2]<3.86,(key,low,high)
    p.room_bounds[key]=low,high
    return low,high

def attach(p,key,family,pose,centre=None):
    # The same pages carry every instance of a finish, including finish-only details.
    # Upholstery silhouettes belong to the solid set. Pulls, crockery and long
    # service wires can be removed at close range without changing walkable space.
    for label,k in [('solid',18),('detail',17)]:
        if (key,label) in p.cache:
            p.put((key,label),family if k==18 else 'interior_detail',pose,kind=k,solid=k==18,origin=centre)

def neighbourhood(p,f,top):
    # The sunniest corner gets the writing desk. Top-floor owners retain a longer
    # dining room in the other flat. Smaller live/work units sit above retail.
    name=p.names[f.door-1]
    result=[]
    for s in (-1,1):
        if f.programme=='flat':
            sunny=f.world((s,0,0))[1]<f.world((0,0,0))[1]
            gallery=top or any(w in name for w in ('工作室','书店','公馆','旅馆','望海阁'))
            plan={(True,False):1,(False,False):0,(True,True):2,(False,True):3}[sunny,gallery]
            key=('apartment',plan)
            install(p,key,partial(unit,plan,top))
            attach(p,key,'residential_unit',f.affine(0,0,flip=s),f.world((s*4.45,0,0)))
            result.append(('unit'+str(plan),4.45*s,0.,s))
        else:
            upper=f.level>1 and f.programme=='clinic'
            key=('stair_bay',f.programme,s,upper)
            install(p,key,partial(small_suite,f.programme,s,upper))
            attach(p,key,'public_'+f.programme,f.affine(4.51*s,0))
            result.append((f.programme,4.51*s,0.,s))
    return result

# Corner order is near left, near right, far left, far right viewed from the street.
# The building use, depth, setback and entry side determine these requests. An aisle
# or atrium can remove individual requests. Nothing is placed on an unsupported corner.
corner={
    'foyer':('reception',None,'parlour','gallery'),
    'entry':('reception','parlour','library','parlour'),
    'office':('desk','desk','conference','screened'),
    'studio':('desk','desk','screened','desk'),
    'conference':('parlour','screened','conference','huddle'),
    'lounge':('kitchen','parlour','library','parlour'),
    'exhibit':('gallery','gallery','gallery','parlour'),
    'high_flat':('parlour','parlour','suite','suite'),
    'hotel':('hotel','hotel','hotel','hotel'),
    'retail':('shop','shop','reception','shop'),
    'transit':('bench','bench','bench','bench'),
    'departures':('bench','bench','bench','bench'),
    'food':('cafe','cafe','cafe','kitchen'),
    'spa':('lockers','lockers','vanity','vanity'),
    'cloister':('pew','pew','pew','pew'),
    'screens':('desk','desk','desk','reception'),
    'workshop':('machine','crates','boxroom','machine'),
    'books':('library','library','bookcase','bookcase'),
    'lodge':('parlour','cafe','dorm','kitchen'),
    'vacant':(None,None,'crates',None),
}
compact={
    'reception':'sofa','desk':'pair','suite':'dorm','hotel':'dorm','parlour':'sofa',
    'screened':'pair','conference':'huddle','library':'bookcase','kitchen':'vanity',
    'shop':'boxroom','gallery':'bookcase','lockers':'vanity','machine':'boxroom'
}

def spacious(p,f,grid):
    result=[]
    def assign(label,x,y,theta=0,sweep=2.83,short=True):
        if not label:return False
        key=('suite',label)
        lo,hi=install(p,key,partial(suites.make,label))
        span=(hi-lo)[:2]*.5
        origin=(hi+lo)[:2]*.5
        c,s=np.cos(theta),np.sin(theta)
        mat=np.array([[c,-s],[s,c]])
        u,v=mat@origin
        w,d=abs(mat)@span
        # Fitted furniture and locked displays leave one side of their bay open.
        pos=grid.choose(x+u,y+v,w,d,sweep,.92 if label not in ('bench','pew') else .822)
        if pos is None:
            if short and label in compact:
                return assign(compact[label],x,y,theta,sweep,False)
            return False
        x,y=pos[0]-u,pos[1]-v
        attach(p,key,'room_'+label,f.affine(x,y,theta))
        result.append((label,round(x,3),round(y,3),round(theta,5)))
        return True
    w,d=f.w,f.d
    programme=f.programme
    for label,(side,back) in zip(corner[programme],[(-1,-1),(1,-1),(-1,1),(1,1)]):
        if f.block=='villa':x,y=4.2,3.26
        elif f.block=='nave':x,y=4.731,6.626
        elif f.block=='hall':x,y=8.482,12.47
        else:x,y=max(w*.614,w-6.019),max(d*.61,d-6.471)
        if w<10:x=5.608
        if d<10:y=d-2.301
        # A visitor approaches the reception from the front. Sleeping and
        # meeting rooms always face the lift. Desk banks are paired across it.
        theta=pi if back<0 and label not in ('reception','desk') else 0
        assign(label,side*x,back*y,theta)
    if f.block=='nave':
        for b in (-1,1):
            if programme=='cloister':
                for y in [-11.116,-8.797,-4.04,-1.823,.433,2.693,4.827,8.735]:
                    assign('pew',b*4.771,y,pi,.72)
            else:assign('gallery',b*6.063,1.48,-b*pi/2)
    elif programme in ('transit','departures'):
        for a in (-1,1):
            for b in (-1,1):
                for y in ([5.99,9.37,16.02] if f.block=='hall' else [5.968]):
                    assign('bench',a*7.39,b*y,0,1.744)
                if w>16:assign('bench',a*13.448,b*6.422,pi*.5,2.)
    elif programme not in ('vacant','lodge'):
        if w>13.1:
            sideKit={'foyer':'parlour','conference':'sofa','high_flat':'kitchen',
                     'hotel':'sofa','books':'library','spa':'lockers','exhibit':'gallery',
                     'lounge':'cafe','studio':'desk','office':'desk','food':'cafe'}
            for a in (-1,1):
                assign(sideKit.get(programme,'sofa'),a*(w-3.23),.421,-a*pi*.5)
        if d>15:
            for a in (-1,1):
                k='cafe' if programme in ('foyer','lounge','food','high_flat') else 'desk'
                if programme in ('retail','exhibit'):k='shop' if programme=='retail' else 'gallery'
                if programme=='hotel':k='sofa'
                assign(k,a*(w*.52),d-2.668,0,2.)
        if programme=='high_flat' and w<=13.1:
            for a in (-1,1):assign('vanity',a*(w-1.55),-.23,-a*pi*.5)
    return result

def prepare(p):
    """Return the exact loose-furniture instances to suppress during the old joinery pass."""
    units=floors(p)
    groups=contents(p,units)
    assert set(f.door for f in units)==set(range(1,len(p.names)-4))
    p.extents={}
    omit={(a,s) for li in groups.values() for a,s,*_ in li}
    records=owner_records(p,units,omit)
    changes=[]
    report=Counter()
    counts=Counter(f.door for f in units)
    with (p.out/'rooms.tsv').open('w',encoding='utf-8-sig') as fp:
        writer=csv.writer(fp,delimiter='\t')
        writer.writerow(('door','name','level','shell','use','x','y','z','replaced_records','placement_count','modules'))
        for j,f in enumerate(units):
            if f.block=='core':
                result=neighbourhood(p,f,counts[f.door]==f.level)
            else:
                grid=FloorGrid(p,f,records[j])
                result=spacious(p,f,grid)
            report[f.block]+=bool(result)
            if not result:
                print('retaining bespoke set',f.door,f.level,f.programme)
            prior=groups[j] if result else ()
            for page,slot,i,m,loc in prior:changes.append((page,slot,i))
            writer.writerow((f.door,p.names[f.door-1],f.level,f.block,f.programme,
                             *np.round(f.world((0,0,0)),4),len(prior),len(result),repr(result)))
    print('floors with furniture',report,'of',len(units),'suppressed records',len(changes),flush=True)
    for page,slot,i in changes:
        row=p.pages[page][3].view('<i4')
        assert row[slot,0]==i and i>=0
        row[slot,0]=-1000
    return changes

def restore(p,changes):
    """Restore identifiers before vegetation filtering to avoid treating indoor edits as trees."""
    for page,slot,i in changes:
        row=p.pages[page][3].view('<i4')
        assert row[slot,0]==-1000
        row[slot,0]=i
    p.cull.extend(changes)
