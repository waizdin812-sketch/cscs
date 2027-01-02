"""A paved service pocket and a staffed destination on each side street.

The forecourt is cut around the signed parking manoeuvre. Only the small
items originally standing inside these cut-ins move. Existing road pages,
turning radii and the walk on the other side remain in place.
"""
from pathlib import Path
from math import pi,ceil
import sys,struct
import numpy as np
from scipy.spatial import cKDTree
from parcels import Plans,Plot
from forms import Shape,GREY,CREAM,BRASS,CEDAR,BLACK,MIST,DARK,WHITE,tone,srgb
from roads import ROADSTONE,ASPHALT,STEEL,SAFETY
from motorgraph import eased,check,chain,unit,heading,axis,joined
from depotlanes import CALLS,DESK_X,DESK_Y,depots

from motorcourts import bay_width,CIRCLES,swept_width

def footprint(slot,t):
    return bay_width(slot.road,slot.center,slot.offset,t,slot.length,slot.fan)


def deck(p,slot):
    s=slot.side
    road=slot.road
    x=slot.center
    y=slot.offset
    length=slot.length
    data=Shape()
    low=Shape()
    half=road.half
    color=tone(ASPHALT,.84+(slot.number%7)*.023)
    finish=slot.length+5.76 if slot.fan else min(x+15.413,slot.length+.34)
    grid=np.unique(np.r_[np.linspace(x-17.8,x-4.,16),x+np.linspace(-4.,4.,5),
                         np.linspace(x+4.,finish,1+ceil((finish-x-4.)/.858))])
    def pt(a,d,h=.0):
        at=a-x
        dz=slot.lane_height(a,d)
        # Keep the first row, the far end and the overlap with the
        # turning head just below the adjoining wearing course.
        cut=min(eased((at+17.8)/3.85),eased((finish-a)/3.46))
        natural=road.at(slot.end+a)[2]-slot.origin[2]
        edge=natural+(.068 if d>half else .0)-.015
        z=dz*cut+edge*(1.-cut)
        z-=.012*(1.-eased((d-half+1.2)/.49))
        if slot.route=='paddle' and at< -5.44:
            # The upper entrance is on a bend. Transition from the
            # measured street normal to the flat loading bay. Extruding
            # the parking tangent over the full approach misses the road.
            u=slot.end+a
            p=road.at(u)[:2]+road.cross(u)*(d*s)-slot.origin[:2]
            blend=eased((-at-5.44)/10.08)
            station=a+blend*(p@slot.forward[:2]-a)
            lateral=d*s+blend*(p@slot.right[:2]-d*s)
            return (station,lateral,z+h)
        return (a,d*s,z+h)
    def face(a,b,band,shade,mat):
        l,r,u,v=band
        data.face(mat,shade,[pt(a,l),pt(b,r),pt(b,v),pt(a,u)],normal=(0.,.0,1.))
    def at_end(a,b,l,r,shade,mat,bottom):
        data.face(mat,shade,[pt(a,l),pt(b,r),pt(b,r,bottom),pt(a,l,bottom)],
                  normal=(.0,float(s),.0))
    def rail(t,dist):
        return pt(t,dist-.184,.0)
    rail_line=[]
    for a,b in zip(grid,grid[1:]):
        l=footprint(slot,a)
        r=footprint(slot,b)
        # The sidewalk follows the outer kerb. Its transition and paint
        # are flush, so passengers can still walk the whole approach.
        m,n=min(y+1.589,l-.35),min(y+1.589,r-.35)
        k=half-1.19
        for i,j in ((k,k+.589),(k+.589,half+.041)):
            face(a,b,(i,i,j,j),color,106)
        if slot.pier:
            u=min(y-1.754,m-.08)
            v=min(y-1.754,n-.08)
            face(a,b,(half+.041,half+.041,u,v),color,106)
            face(a,b,(u,v,m,n),color,106)
        else:
            face(a,b,(half+.041,half+.041,m,n),color,106)
        face(a,b,(m,n,l,r),CREAM if road.coast=='S' else MIST,82)
        at_end(a,b,l,r,ROADSTONE,81,-1.29 if slot.pier else -2.113)
        low.face(106,color,[pt(a,k),pt(b,k),pt(b,r),pt(a,l)],normal=(.0,.0,1.))
        low.face(81,ROADSTONE,[pt(a,l),pt(b,r),pt(b,r,-1.291),pt(a,l,-1.291)],
                 normal=(.0,float(s),.0))
        # A dropped lip and the solid white line where the berth ends.
        def within_head(t,d):
            return slot.apron and t>0. and d<swept_width(t,half,CIRCLES[slot.route][2],length)+.014
        inside=within_head(a,m) or within_head(b,n)
        if not inside:
            data.face(-81,ROADSTONE,[pt(a,m+.074,.009),pt(b,n+.074,.009),
                      pt(b,n+.251,.009),pt(a,m+.251,.009)],normal=(0.,.0,1.))
        if not inside and min(l,r)>y+1.27:
            data.face(-120,WHITE,[pt(a,m-.071,.011),pt(b,n-.071,.011),
                      pt(b,n+.021,.011),pt(a,m+.021,.011)],normal=(0.,.0,1.))
        if slot.pier:
            low_z=-.763
            data.face(81,GREY,[pt(a,road.edge-.29,low_z),pt(b,road.edge-.29,low_z),
                      pt(b,r,low_z),pt(a,l,low_z)],normal=(.0,.0,-1.))
        rail_line.append(rail(a,l))
    rail_line.append(rail(finish,footprint(slot,finish)))
    # Guard the drop down to the beach and retain the narrow shoulder in
    # the hills. Make continuous rails on piles only on the elevated piers.
    if slot.pier:
        for t in np.arange(-12.,finish-x-1.,5.28):
            along=t+x
            d=footprint(slot,along)
            centre=(d+road.edge-.41)*.5
            top=pt(along,centre)[2]
            data.block(81,GREY,along,s*centre,top-.914,1.122,max(.56,d-road.edge+.57),.476)
            data.drum(81,GREY,along,s*(d-.91),top-6.1,.472,5.186,8)
        p_line=np.asarray(rail_line)
        length=chain(p_line)
        for j,(start,end) in enumerate(zip(p_line,p_line[1:])):
            for height,w,mat,c in ((.966,.089,87 if road.coast=='S' else 91,CEDAR if road.coast=='S' else STEEL),
                                   (.557,.051,91,STEEL)):
                up=np.array([0.,0.,height])
                data.strut(mat,c,start+up,end+up,w)
        from motorgraph import sample
        for x0,y0,z in sample(p_line,length,np.linspace(0.,length[-1],1+ceil(length[-1]/2.357))):
            data.block(91,DARK,x0,y0,z+.498,.093,.092,1.12)
    else:
        # A low wheel stop goes behind the footway. Leave the end open
        # on streets leading directly to a shop walk or a house entrance.
        for left,right in ((-6.7,-4.6),(4.6,6.7)):
            for t in (left,right):
                a=t+x
                u,v,z=pt(a,footprint(slot,a)-.161)
                data.drum(81,ROADSTONE,u,v,z-.224,.101,.86,8,.088)
                data.drum(-120,SAFETY,u,v,z+.503,.106,.068,8)
    p.pair(data,low)
    from courtends import finish as end_of_street
    end_of_street(p,slot)
    # The stopping markers and the grating stay on the level centre.
    inner=p.shift(x,y*s,slot.platform,.0 if s>0 else pi)
    inner.put(inner.b.family(('loading colours',road.coast),lambda:marks(road.coast)))
    # Disallow new planting over the driver's side, rear crossing or desk.
    p.parcel(x,s*(half+y+5.)*.5,16.18,y+5.13-half,1)
    return inner

def marks(coast):
    a=Shape()
    paint=SAFETY if coast in ('S','W') else srgb('80aec5')
    for sign in (-1.,1.):
        x=sign*3.05
        for side in (-1.,1.):
            a.block(-120,WHITE,x,side*.967,.009,.112,.719,.016)
            a.block(-120,paint,x-.426*sign,side*1.279,.009,.773,.102,.016)
    for i in range(3):
        a.block(-120,WHITE,(i-1)*1.447,-1.284,.009,.741,.091,.016)
    # Chevron at the exit end and a continuous trench drain.
    for d in (-1.,1.):
        a.strut(-120,paint,(3.82,.0,.011),(3.295,.385*d,.011),.122,.017)
    a.block(-91,BLACK,1.574,1.947,.009,1.235,.356,.015)
    for i in range(11):
        a.block(-91,STEEL,1.0+i*.115,1.947,.021,.041,.346,.012)
    return a

def sites(world):
    from roadbook import arms
    from feeders import extension
    roads=arms(world)
    lanes={k:v for key in CALLS for k,v in extension(roads,key).items()}
    return depots(roads,lanes)

def lower_kerb(records,model,mat,slot,point,rows,i):
    # A pier slopes towards the sea. Lower only the section of the old
    # sidewalk which now runs *under* a new level stand. The long edge of
    # the opposite footway, the beams below and all traffic lanes stay put.
    if mat not in (81,82,103) or not (slot.pier or slot.route=='paddle'):return
    if not np.allclose(rows[i,6:18].reshape(3,4)[:,:3],np.eye(3)):return
    vertices=records[model]
    if not 4<=len(vertices)<=144:return
    xyz=vertices[:,[0,2,1]]+point
    t,y=slot.point(xyz)
    if slot.route=='paddle':
        # A curved pavement cannot be selected with a straight rectangle.
        # Its band UV records the original station. Verify both ends
        # against the surveyed edge before lowering the buried kerb.
        station=vertices[:,9].astype(float)
        road=slot.road
        if station.min()<-.01 or station.max()>road.run+.01:return
        vector=xyz-road.at(station)
        axes=road.cross(station)
        y=np.sum(vector[:,:2]*axes,axis=1)*slot.side
        if np.max(np.linalg.norm(vector[:,:2]-axes*(y*slot.side)[:,None],axis=1))>.09:return
        t=station-slot.end
    along=t-slot.center
    selected=(along>=-12.2)&(along<=10.36)&(y>=slot.road.half-.04)&(y<=slot.road.edge+.04)
    if not selected.any():return
    # Match the two band edges by both station and lateral position,
    # including the lowered faces beside them. Exclude plinths and props.
    if np.any(np.minimum(np.abs(np.abs(y)-slot.road.half),np.abs(np.abs(y)-slot.road.edge))>.064):return
    if np.ptp(t)<11.:return
    z=slot.road.at(slot.end+t)[:,2]
    relative=xyz[:,2]-z
    if not np.any(selected&(np.abs(relative-.078)<.021)):return
    drop=np.maximum(.134,z+.078-slot.origin[2]-slot.level(t)+.106)
    # Retain full thickness at the outside edge, and don't invert the lip.
    selected&=relative>-.22
    vertices[selected,1]-=drop[selected]
    return int(selected.sum())

def margins(world,data,proof):
    """Relocate only a verified kerb fixture, never an arbitrary road mesh.

    Rebuild the original lamps, buffers and bollards to get reference
    model bytes. The local stands are supplied with a separate railing
    wherever a whole guard segment must be displaced.
    """
    from roads import bollard,streetlight,buffer
    from atlas import Batch
    allsites=sites(world)
    grid=cKDTree([v.park for v in allsites])
    source={}
    for coast in 'NWSE':
        for label,item in [('post',bollard(coast)),('lamp',streetlight(coast)),('rail',buffer(coast,False))]:
            bake=Batch()
            keys=bake.define(item)
            for model,mat in keys:source[bake.meshes[model],abs(mat)]=label
    changed=bytearray(data)
    moves=[]
    fixtures={}
    reserved={}
    start=8
    models,pages=struct.unpack_from('<2i',data)
    library={}
    records=[]
    lowered={}
    seen=np.zeros(models,int)
    for j in range(models):
        nv,ni=struct.unpack_from('<2i',data,start)
        end=start+8+44*nv+4*ni
        if nv<820:library[j]=data[start:end]
        records.append(np.frombuffer(changed,'<f4',nv*11,start+8).reshape(nv,11))
        start=end
    view=memoryview(changed)
    for j in range(pages):
        k,x,y,flags,count=struct.unpack_from('<5i',data,start)
        if k==10:
            rows=np.frombuffer(view,'<f4',22*count,start+20).reshape(count,22)
            ids=rows.view('<i4')
            coords=rows[:,[9,17,13]].astype(float)
            np.add.at(seen,ids[:,0],1)
            distances,nearest=grid.query(coords,distance_upper_bound=53.)
            for i in np.flatnonzero((nearest<len(allsites))&np.isin(ids[:,1],(81,82,103))):
                mid,mat=ids[i,:2]
                slot=allsites[nearest[i]]
                amount=lower_kerb(records,mid,mat,slot,coords[i],rows,i)
                if amount:lowered[mid]=(slot.route,mat,amount)
            _,target=grid.query(coords,distance_upper_bound=23.)
            for i in np.flatnonzero(target<len(allsites)):
                slot=allsites[target[i]]
                label=source.get((library.get(ids[i,0]),int(ids[i,1])))
                if not label:continue
                point=coords[i]
                a,d=slot.point(point)
                along=a-slot.center
                if d<.0 or abs(d-slot.road.edge)>.864:continue
                if not -17.1<along<14.73:continue
                if label=='rail':
                    raise ValueError(('review guard span at loading bay',slot.route,point))
                # A lamp has a broad plinth. Keep a different station for
                # the post, even when both used to have the same origin.
                key=(slot.route,label,*point)
                if key not in fixtures:
                    station=5.21 if label=='lamp' else 7.35
                    side=np.copysign(1.,along)
                    used=reserved.setdefault(slot.route,[])
                    while any(abs(side*station-u)<1.12 for u in used):
                        station+=1.18
                    if station>9.8:raise ValueError(('occupied margin',slot.route))
                    fixtures[key]=side*station
                    used.append(fixtures[key])
                along=fixtures[key]
                a=slot.center+along
                edge=footprint(slot,a)-(.514 if label=='lamp' else .364)
                next_point=slot.at(a,edge,.0)
                rows[i,[9,17,13]]=next_point
                moves.append((slot.route,label,ids[i,1],*point.round(3),*next_point.round(3)))
        start+=20+88*count
    assert start==len(data)
    assert all(seen[m]==1 for m in lowered)
    print('dropped kerb bands',len(lowered),sum(k[-1] for k in lowered.values()))
    print('kerb fixture sections',len(moves))
    if proof:
        with (proof/'dropped.tsv').open('w') as file:
            for mid,note in lowered.items():print(mid,*note,file=file,sep='\t')
        with (proof/'kerbs.tsv').open('w') as file:
            for step in moves:print(*step,file=file,sep='\t')
    return changed

def install(world,dest,proof):
    from dispatchdesks import install as desk
    from motorcourts import arc
    from feeders import extension
    from roadbook import arms
    from driveclock import through
    from types import SimpleNamespace
    from motorgraph import sample
    book=Plans(dest,proof,'ZZZService')
    stands=sites(world)
    with (proof/'truck.views').open('w') as wheels,(proof/'foot.views').open('w') as feet,\
         (proof/'geometry.tsv').open('w') as report:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=wheels)
        print('qa183\tlots\t0\t0\t0\t0\t12\t0',file=feet)
        for slot in stands:
            key=slot.route
            plot=Plot(book,slot.l.ward,slot.origin,slot.yaw)
            anchor=deck(plot,slot)
            house=desk(anchor,slot)
            lettering(house,slot)
            book.sites(slot.door.key,slot.l.ward,'activity',slot.title,slot.station,
                       slot.facing+90.,'handover',*slot.hours)
            # Admit the driver to the counter via a walking survey. Normal
            # lot checks intentionally include the space behind the van.
            t=chain(slot.walk)
            for j,v in enumerate(sample(slot.walk,t,np.linspace(.0,t[-1],1+ceil(t[-1]/.113)))):
                print(key+'.cross'+str(j),*v.round(4),file=feet,sep='\t')
                if j%7==0:book.test(key+'.walk'+str(j),v)
            for y in (-1.683,-2.143):
                for x in np.linspace(-1.347,.514,13):
                    p=anchor.at(x,y,.017)
                    print(key+'.leaf'+str(round((x+y*10.)*100.)),*p.round(4),file=feet,sep='\t')
            # Every private branch plus the continuing public lanes on this
            # street. This includes the route of a hailed car passing a stand.
            lanes=extension({key:slot.road},key)
            loop=arc(lanes,key)
            a=lanes[key+'+'];b=lanes[key+'-']
            public=joined(a.slice(a.length-47.,a.length),loop,b.slice(.0,47.))
            check(wheels,key+'.pass',public,.178)
            for out,(_,edge) in enumerate(slot.edges_by_lane):
                pieces=edge.drive()
                curve=joined(*[r.p for r in pieces])
                arc0=chain(curve)
                if out:curve=curve[arc0>=arc0[-1]-91.]
                else:curve=curve[arc0<=91.]
                check(wheels,key+('.pull' if not out else '.dock'),curve,.124)
                i=-1 if not out else 0
                p=pieces[i].p
                ref=SimpleNamespace(facing=heading(axis(p)[i]))
                first,last=(ref,slot) if out else (slot,ref)
                trip=through(pieces,None,first,last,10,1.)
                print(key,out,edge.length,trip.bend,trip.kink,trip.steep,*slot.park,slot.facing,t[-1],sep='\t',file=report)
                if trip.bend>.343 or trip.kink>28. or trip.steep>.24:
                    print('bend',key,out,trip.bend,trip.kink,trip.steep)
            anchor.shot(key+'_wait',3.361,-5.,2.767,113.82,-9.36,hour=11.833)
            anchor.shot(key+'_counter',-1.351,-1.94,1.639,74.,-6.55,hour=13.431)
            anchor.shot(key+'_cross',.0,-.7,24.,90.,-89.72,hour=12.923)
            anchor.shot(key+'_dusk',-5.981,-4.892,2.48,55.469,-7.21,hour=18.267)
    book.end()

def lettering(p,slot):
    from placards import type_line,desk_type
    letters={g:i for i,g in enumerate(desk_type())}
    size=min(.365,2.623/len(slot.title))
    type_line(p,letters,slot.title,size,.0,-.987,2.445)

if __name__=='__main__':install(*map(Path,sys.argv[1:]))

