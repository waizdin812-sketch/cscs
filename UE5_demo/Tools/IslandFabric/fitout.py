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
import suites,tenancy,integral,interior_bays,circulation,departments
import organisations,workplaces

def install(p,key,build):
    """Create a spring-loaded task chair or a whole room only once. Return its floor envelope."""
    if not hasattr(p,'room_bounds'):p.room_bounds={}
    if key in p.room_bounds:return p.room_bounds[key]
    room=build()
    p.room_posts[key]=room.posts
    low=np.array([1e5,1e5,1e5]);high=-low
    for label,g in [('solid',room.fixed),('detail',room.close)]:
        if not g.parts:continue
        # Dedicated woven fabric & glazed wet-room tile. Outdoor signage, cushions
        # bundled with legacy meshes and existing glass retain their previous slots.
        # A bathroom can contain both new wall returns and the original
        # horizontal tile tray. Keep both and rebase the second index buffer.
        for src,dst in ((23,34),(7,38)):
            if src not in g.parts:continue
            v,f=g.parts.pop(src)
            verts,indices=g.parts[dst]
            offset=len(verts)
            indices.extend((a+offset,b+offset,c+offset) for a,b,c in f)
            verts.extend(v)
        p.register((key,label),g)
        for i,m in p.cache[key,label]:
            v,_=p.added[i-len(p.models)]
            xyz=v[:,[0,2,1]]
            low=np.minimum(low,xyz.min(0))
            high=np.maximum(high,xyz.max(0))
    assert low[2]>-.07 and high[2]<3.86,(key,low,high)
    for job,priority,anchor,_ in room.posts:
        if priority<3 and job in ('file','review','copy','present'):
            low[:2]=np.minimum(low[:2],anchor[:2]-.368)
            high[:2]=np.maximum(high[:2],anchor[:2]+.368)
    p.room_bounds[key]=low,high
    return low,high

def attach(p,key,family,pose,centre=None):
    # The same pages carry every instance of a finish, including finish-only details.
    # Upholstery silhouettes belong to the solid set. Pulls, crockery and long
    # service wires can be removed at close range without changing walkable space.
    for label,k in [('solid',18),('detail',17)]:
        if (key,label) in p.cache:
            p.put((key,label),family if k==18 else 'interior_detail',pose,kind=k,solid=k==18,origin=centre)

def neighbourhood(p,f,count):
    # The sunniest corner gets the writing desk. Top-floor owners retain a longer
    # dining room in the other flat. Smaller live/work units sit above retail.
    name=p.names[f.door-1]
    top=count==f.level
    result=[]
    for s in (-1,1):
        if f.programme=='flat':
            delta=f.world((s,0,0))-f.world((0,0,0))
            sunny=delta[1]<0 if abs(delta[1])>.001 else delta[0]>0
            gallery=top or any(w in name for w in ('工作室','书店','公馆','旅馆','望海阁'))
            plan=tenancy.dwelling(f,s,sunny,gallery,top)
            key=('apartment',plan)
            install(p,key,partial(unit,plan))
            attach(p,key,'residential_unit',f.affine(0,0,flip=s),f.world((s*4.45,0,0)))
            result.append(('unit'+str(plan),4.45*s,0.,s))
        else:
            label=tenancy.wing(f,s,count)
            key=('stair_bay',label,s)
            install(p,key,partial(small_suite,label,s))
            pose=f.affine(4.51*s,0)
            attach(p,key,'public_'+label,pose)
            workplaces.attach(p,f,key,label,pose)
            if f.office:
                form=organisations.suite_wall(f,label,s)
                panel=('back_office',s,form)
                install(p,panel,partial(organisations.room_line,s,form))
                attach(p,panel,'office_landing',pose)
                f.walls.append(('wing',s,label,form))
            result.append((label,4.51*s,0.,s))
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
    'cad':'pair','engineering':'pair','pods':'pair','files':'bookcase','printer':'boxroom',
    'briefing':'huddle','training':'huddle','session':'huddle','scale_model':'gallery',
    'project':'pair','server':'boxroom',
    'reception':'sofa','desk':'pair','suite':'dorm','hotel':'dorm','parlour':'sofa',
    'screened':'pair','conference':'huddle','library':'bookcase','kitchen':'vanity',
    'shop':'boxroom','gallery':'bookcase','lockers':'vanity','machine':'boxroom'
}

def spacious(p,f,grid,count,occurrence=0):
    result=[]
    occupied=[]
    layout,service,tenant=tenancy.design(f,count,corner[f.programme],occurrence)
    organisations.zones(f,layout,tenant,occurrence)
    departments.reserve(f,grid)
    def assign(label,x,y,theta=0,sweep=2.83,short=True,room=None):
        if not label:return False
        key=('suite',label)
        lo,hi=install(p,key,partial(suites.make,label))
        c,s=np.cos(theta),np.sin(theta)
        mat=np.array([[c,-s],[s,c]])
        wrap=interior_bays.wraps.get(label)
        if f.block in ('villa','nave') or f.programme in ('screens','vacant'):
            wrap=None
        # Try the room including all returns and floor finishes. Where it would
        # block a pier, try the same activity as an open group, then a smaller one.
        options=[]
        if wrap and not room:
            other=('room_enclosure',wrap)
            a,b=install(p,other,partial(interior_bays.make,wrap))
            options.append((np.minimum(lo,a),np.maximum(hi,b),other))
        options.append((lo,hi,None))
        for low,high,extra in options:
            u,v=mat@((high+low)[:2]*.5)
            dx,dy=abs(mat)@((high-low)[:2]*.5)
            pos=grid.choose(x+u,y+v,dx,dy,sweep,.92 if label not in ('bench','pew') else .822,room)
            if pos is None:continue
            a,b=pos[0]-u,pos[1]-v
            occupied.append((*pos,dx,dy))
            at=f.affine(a,b,theta)
            attach(p,key,'room_'+label,at)
            workplaces.attach(p,f,key,label,at)
            result.append((label,round(a,3),round(b,3),round(theta,5)))
            if extra is not None:
                attach(p,extra,'room_'+wrap,at)
                result.append((wrap,round(a,3),round(b,3),round(theta,5)))
            return True
        if short and label in compact:
            return assign(compact[label],x,y,theta,sweep,False)
        return False
    w,d=f.w,f.d
    programme=f.programme
    if programme=='screens':
        # In a long net café the desk backs share a wiring trunk. Keep the
        # central aisle open all the way through to the emergency exit.
        assign('reception',5.746,-8.324,0,1.88)
        for side in (-1,1):
            for y in (-8.54,-4.21,.08,4.392,8.679):
                if side>0 and y<-7:continue
                label='pods' if side>0 and y>8 else 'engineering' if y<.1 else 'desk'
                assign(label,side*5.36,y,-side*pi/2,1.65)
        return result
    for label,(side,back) in zip(layout,[(-1,-1),(1,-1),(-1,1),(1,1)]):
        if f.block=='villa':x,y=4.2,3.26
        elif f.block=='nave':x,y=4.731,6.626
        elif f.block=='hall':x,y=8.482,12.47
        else:x,y=max(w*.614,w-6.019),max(d*.61,d-6.471)
        if w<10:x=5.608
        if d<10:y=d-2.301
        # A visitor approaches the reception from the front. Sleeping and
        # meeting rooms always face the lift. Desk banks are paired across it.
        theta=pi if back<0 and label not in ('reception','desk') else 0
        theta=tenancy.direction(f,tenant,label,side,back,theta)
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
        if w>13.1 or (service and w>10.24):
            sideKit={'foyer':'parlour','conference':'sofa','high_flat':'kitchen',
                     'hotel':'sofa','books':'library','spa':'lockers','exhibit':'gallery',
                     'lounge':'cafe','studio':'desk','office':'desk','food':'cafe'}
            for a in (-1,1):
                label=service or sideKit.get(programme,'sofa')
                if service and a<0 and label in ('files','printer','bookcase','kitchen'):label='sofa'
                if f.office and f.block=='hall' and f.level>1:
                    # Stack material samples and working plans along the
                    # curtain wall in the two narrow upper-gallery rooms.
                    if a<0:assign('bookcase',a*(w-1.341),-1.211,-a*pi*.5,.86)
                    else:assign('boxroom',a*(w-1.341),2.128,-a*pi*.5,.86)
                else:assign(label,a*(w-3.23),.421,-a*pi*.5)
        if d>15:
            for a in (-1,1):
                k='cafe' if programme in ('foyer','lounge','food','high_flat') else 'desk'
                if programme in ('retail','exhibit'):k='shop' if programme=='retail' else 'gallery'
                if programme=='hotel':k='sofa'
                assign(k,a*(w*.52),d-2.668,0,2.)
        if programme=='high_flat' and w<=13.1:
            for a in (-1,1):assign('vanity',a*(w-1.55),-.23,-a*pi*.5)
    # On deep plates a perimeter strip can fit a second line of equipment
    # or a window workbench. Let the real slab, existing corners and public
    # aisles decide. Keep every stair and atrium independent of this layer.
    if f.block in ('tower','hall','civic','pavilion'):
        support={
            'foyer':('bench','bookcase'),'studio':('pair','files'),'office':('pair','printer'),
            'exhibit':('gallery','sofa'),'conference':('bookcase','sofa'),
            'retail':('shop','shop'),'hotel':('sofa','bookcase'),'books':('library','bookcase'),
            'high_flat':('library','sofa'),'spa':('bench','vanity'),'lounge':('sofa','cafe'),
            'lodge':('sofa','bookcase'),'workshop':('machine','crates'),'food':('cafe','cafe')}
        if programme in support:
            for side,label in zip((-1,1),support[programme]):
                assign(label,side*(w*.485),.493,-side*pi*.5,2.077,False)
                if w>=10 and d>11.35:
                    tag='bookcase' if programme in ('office','studio','books') else 'bench' if programme=='foyer' else 'sofa'
                    if programme in ('food','retail','workshop'):tag='boxroom' if programme!='food' else 'cafe'
                    if (side==1 and f.office and f.trade in ('architecture','engineering','publisher') and
                        (f.block=='tower' and programme=='studio' or f.block=='hall' and f.level>1)):
                        if assign('flatfile',side*(w-1.342),-d*.68,-side*pi/2,1.32,False):continue
                    assign(tag,side*(w-1.134),-d*.681,-side*pi/2,1.489,False)
    circulation.divide(p,f,grid,occupied,result,tenant,install,attach)
    if f.office:
        import returns
        def spot(tag,x,y,a,sweep,limits):
            return assign(tag,x,y,a,sweep,False,limits)
        returns.locate(f,spot)
    return result

def prepare(p):
    """Return the exact loose-furniture instances to suppress during the old joinery pass."""
    units=floors(p)
    p.room_posts={}
    organisations.catalogue(p,units)
    integral.overheads(p)
    integral.relay(p,units)
    groups=contents(p,units)
    assert set(f.door for f in units)==set(range(1,len(p.names)-4))
    p.extents={}
    omit={(a,s) for li in groups.values() for a,s,*_ in li}
    records=owner_records(p,units,omit)
    import roofline
    roofline.add(p,units,omit)
    changes=[]
    report=Counter()
    counts=Counter(f.door for f in units)
    tenants=Counter()
    with (p.out/'rooms.tsv').open('w',encoding='utf-8-sig') as fp:
        writer=csv.writer(fp,delimiter='\t')
        writer.writerow(('door','name','level','shell','use','x','y','z','replaced_records','placement_count','modules','tenancy'))
        for j,f in enumerate(units):
            count=counts[f.door]
            if f.block=='core':
                result=neighbourhood(p,f,count)
                label='/'.join(m[0] for m in result)
            else:
                grid=FloorGrid(p,f,records[j])
                label=tenancy.tenancy(f,count)
                key=(f.door,label)
                result=spacious(p,f,grid,count,tenants[key])
                tenants[key]+=1
            report[f.block]+=bool(result)
            if not result:
                print('retaining bespoke set',f.door,f.level,f.programme)
            prior=groups[j] if result else ()
            for page,slot,i,m,loc in prior:changes.append((page,slot,i))
            writer.writerow((f.door,p.names[f.door-1],f.level,f.block,f.programme,
                             *np.round(f.world((0,0,0)),4),len(prior),len(result),repr(result),label))
    workplaces.write(p,units)
    import tenements
    tenements.snapshot(p,units)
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
