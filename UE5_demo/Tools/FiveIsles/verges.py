"""Access ramps, pilework, road drainage and the surfaces of roadside yards.
All geometry shares the lot datum. +Y leads from the road into the yard.
The contact edge is sampled ON the main deck, not on the ground beneath it.
"""
from pathlib import Path
from math import atan2,hypot,pi,ceil
from collections import Counter
import sys
import numpy as np
from parcels import Plot,Plans,Shape,srgb,tone,CREAM,WHITE,CEDAR,BRONZE,DARK,ASH,BLACK,MIST,GREY,NUT,BRASS
from types import SimpleNamespace
from roadbook import arms
from land import sample_world
from laybys import read_sites,character
from embankments import mouth

IRON=srgb('415259')
GRIT=srgb('9d907d')
QUARTZ=srgb('afa695')
MUD=srgb('815743')
PLATE=srgb('5d625c')
LANE=srgb('e1c589')
BEAM=srgb('77573d')
GRANITE=srgb('737274')
CLAY=srgb('93684b')
RIVER=srgb('66746a')
SALT=srgb('b7aa98')
DRIFT=srgb('806956')
PLANK=srgb('9d7659')
MORTAR=srgb('797161')

def parcel_frame(book,lot):
    return Plot(book,lot.ward,(*lot.xy(0.,lot.start),lot.doorbase),lot.yaw)

def bearing(a,b):
    return atan2(b[1]-a[1],b[0]-a[0])

def surface(lot,link):
    if lot.elevated:
        if link.coast=='E':return (82,QUARTZ) if lot.serial%2 else (81,GRANITE)
        if lot.pad-lot.z>.76 and link.coast=='N':return (84,GRIT)
        return (87,[PLANK,BEAM,DRIFT][lot.serial%3])
    ports=[(81,GREY),(82,SALT),(84,QUARTZ),(83,CLAY),(81,MORTAR)]
    if link.coast=='E':
        return ports[(lot.serial+lot.ward)%len(ports)] if lot.use not in ('works','barn') else (106,PLATE)
    if lot.use in ('barn','works','field','hut','fold'):
        tiles=[(103,GRIT),(84,GRIT),(103,DRIFT),(84,GRANITE),(103,QUARTZ)]
    elif link.coast=='S':
        tiles=[(84,QUARTZ),(103,SALT),(82,QUARTZ),(83,CLAY),(84,SALT)]
    else:tiles=[(103,DRIFT),(84,GRIT),(82,QUARTZ),(83,CLAY),(84,GREY)]
    return tiles[(lot.ward+lot.serial*7)%len(tiles)]

def curb_stone(a,m,c,start,end,b,h):
    # A narrow kerb with a rebated top lip and dark weep courses.
    x=np.array(start);y=np.array(end)
    a.strut(m,c,x+[0.,0.,h*.037],y+[0.,0.,h*.037],b,h)
    a.strut(-m,tone(c,1.37),x+[.0,.0,h*.47],y+[.0,.0,h*.47],b+.049,.045)

def latch(c,bright):
    a=Shape()
    a.drum(91,c,.0,.0,-.24,.084,1.073,8,.072)
    a.drum(91,IRON,.0,.0,-.216,.165,.38,10,.141)
    for j in range(2):a.drum(-120,bright,.0,.0,.478+.16*j,.087,.093,8)
    a.drum(-91,GREY,.0,.0,.812,.092,.058,8,.066)
    return a

def plank_edge(kind,length,full):
    # Shared castings outside the safety rail. Centres of the end posts
    # line up on adjacent pieces, leaving the approach opening unguarded.
    s=Shape()
    wood=kind<2
    m,c=(87,NUT if kind==0 else DRIFT) if wood else (91,IRON)
    accent=[BRASS,MIST,CREAM][kind]
    n=ceil(length/(2.41 if full else 3.21))
    y=.0
    for i in range(n+1):
        x=length*i/n
        s.block(m,c,x,y,.376,.136,.148,1.34)
        s.block(-91,IRON,x,y,.076,.169,.192,.176)
        s.block(-m,accent,x,y,1.067,.166,.172,.069)
    s.block(m,c,length*.5,y,.994,length,.124,.114)
    s.block(m,c,length*.5,y,.384,length,.089,.091)
    s.block(-m,tone(c,1.29),length*.5,y,.702,length,.06,.073)
    if full:
        s.block(81 if not wood else 87,c,length*.5,y,.027,length,.15,.119)
        if kind==1:
            for i in range(n):
                x=i*length/n;u=(i+1)*length/n
                s.strut(-87,c,(x,.069,.313),(u,.069,.944),.063)
                s.strut(-87,c,(x,.069,.944),(u,.069,.313),.063)
        elif not wood:
            for i in range(1,n*5):
                s.block(-91,c,i*length/(n*5.),y,.521,.046,.051,.94)
    return s

def railing(p,kind,x0,y0,x1,y1,full=True):
    length=round(hypot(x1-x0,y1-y0),5)
    assert length>0
    p.model(('trestle.edge',kind,length,full),lambda:plank_edge(kind,length,full),
            x0,y0,.0,atan2(y1-y0,x1-x0),10)

def support(kind,tie):
    a=Shape()
    steel=kind==2
    if steel:
        a.block(91,IRON,.0,.0,-.5,.186,.378,1.)
        for sign in (-1,1):a.block(91,PLATE,.0,.197*sign,-.5,.419,.063,1.)
    elif kind==1:
        a.drum(87,BEAM,.0,.0,-1.,.263,1.,10,.217)
    else:
        a.block(81,GREY,.0,.0,-.5,.711,.717,1.)
        for sign in (-1,1):a.block(-81,GRANITE,.334*sign,.0,-.5,.074,.384,1.)
    return a

def sole(kind):
    a=Shape()
    a.block(81,GRANITE,0,0,-.47,1.094,1.029,1.591)
    a.block(81,QUARTZ,0,0,.32,.958,.934,.197)
    a.block(91,IRON,0,0,.42,.886,.814,.097)
    for x in (-.346,.346):
        for y in (-.33,.33):
            a.drum(-91,MIST,x,y,.452,.048,.076,6)
    return a

def foundation(p,lot,road,dem,log):
    w,d=lot.size
    m,c=surface(lot,road)
    length=.43 if lot.elevated else .77
    def course():
        a=Shape()
        base=NUT if m==87 else GRANITE
        a.block(87 if m==87 else 81,base,.0,d*.5,-length*.5-.063,w-.012,d-.012,length)
        a.block(m,c,.0,d*.5,-.047,w,d,.094)
        return a
    p.model(('apron.course',m,c,w,d,length),course,.0,.0,.0,.0,10)
    # The guard extends below the back roof verge to exclude jittered trunks.
    p.parcel(.0,.5*d,w,d,4,2.36)
    if not lot.elevated:return
    kind=2 if road.coast=='E' else (1 if m==87 and lot.serial%3 else 0)
    rail=2 if road.coast=='E' else (1 if road.coast=='S' else 0)
    # Retain the dry toe of the cut. Only the piles that stand above
    # slope get exposed pile caps, bracing or plinths.
    cols=np.linspace(-w*.5+1.04,w*.5-1.04,1+ceil((w-2.)/6.07))
    rows=np.linspace(.962,d-.962,4)
    def ground(x,y):
        u,v,_=p.at(x,y)
        return float(sample_world(dem,u,v))-lot.doorbase
    levels=np.array([[ground(x,y) for x in cols] for y in rows])
    print(lot.slug,kind,round(float(-levels.min()),3),round(float(-levels.max()),3),file=log,sep='\t')
    def ribs():
        a=Shape()
        mat,tint=(87,BEAM) if kind==1 else (91,IRON)
        for y in rows:
            a.block(mat,tint,.0,y,-.963,w-.24,.4,.531)
            a.block(mat,tone(tint,.72),.0,y,-1.235,w-.18,.55,.128)
        for x in cols:
            a.block(mat,tint,x,d*.5,-.556,.32,d-.18,.324)
            for y in rows:
                a.block(mat,tint,x,y,-1.311,.877,.821,.138)
        for side in (-1,1):
            a.block(-mat,tint,side*(w*.5-.243),d*.5,-.429,.276,d-.02,.351)
            a.block(-mat,tint,0,d*.5+side*(d*.5-.217),-.452,w,.284,.38)
        return a
    p.model(('trestle.ribs',kind,w,d),ribs,k=10)
    for iy,y in enumerate(rows):
        for ix,x in enumerate(cols):
            h=-levels[iy,ix]
            if h<1.22:continue
            p.model(('trestle.foot',kind),lambda:sole(kind),x,y,-h,.0,10)
            if h<1.62:continue
            p.model(('trestle.post',kind),lambda:support(kind,False),x,y,-1.125,.0,10,
                    size=(1.,1.,max(.541,h-1.162)))
    # Braces are fixed to the outer bents at known heights. Pairs stop at
    # the uphill post if a diagonal would terminate below grade.
    for span in (0,-1):
        for axis in (0,1):
            h=-levels[:,span] if axis else -levels[span,:]
            for j in range(len(h)-1):
                low=min(h[j],h[j+1])-1.064
                if low<4.7:continue
                dz=min(3.,float(int((low-1.25)*2.)*.5))
                run=(rows if axis else cols)[j+1]-(rows if axis else cols)[j]
                iron=kind==2
                def pair():
                    a=Shape()
                    for sign in (-1,1):
                        a.strut(91 if iron else 87,IRON if iron else NUT,(0.,sign*.081,-1.354-dz*(sign<0)),
                            (run,sign*.081,-1.354-dz*(sign>0)),.131 if iron else .184)
                    return a
                p.model(('trestle.tie',kind,round(run,6),dz),pair,cols[span] if axis else cols[j],
                        rows[j] if axis else rows[span],.0,axis*pi*.5,10)
    x=w*.5-.16;y=d-.16
    for side in (-1,1):
        railing(p,rail,side*x,.15,side*x,y)
        railing(p,rail,side*(lot.lane+.449),.15,side*x,.15,False)
    railing(p,rail,-x,y,x,y)

def lip(lot):
    if lot.link=='viaduct':
        # The large market and avenue ramp can use the full space between
        # the two end posts. A narrow neck here fouled the outer foot lanes.
        return 2.984 if lot.lane>3. else 2.511
    return lot.lane+(.278 if lot.link=='whaletip' else .713 if lot.elevated else 1.191)

def app_width(lot):
    return lot.lane+(.219 if lot.elevated else .588)

def gutter(p,lot,road):
    # The old street has a continuous raised kerb. Retain it between
    # entrances. At a turnout fit a shallow upstand on the road side,
    # including a slope across the white edge line. The main wheel
    # tracks and all centre-line heights remain exactly as surveyed.
    trail=road.kind=='trail'
    span=lip(lot)
    cuts=(road.s-lot.chain)*lot.side
    levels=sorted([-span,.0,span,*[float(v) for v in cuts if abs(v)<span-.019 and abs(v)>.026]])
    s=lot.chain+lot.side*np.array(levels)
    normals=np.stack([np.interp(s,road.s,a) for a in road.axes.T],axis=-1)*lot.side
    anchors=road.at(s)
    def line(offset,h):
        pts=anchors+normals*offset
        local=(pts[:,:2]-p.p[:2])@lot.axes.T
        return np.column_stack((local,pts[:,2]+h-lot.doorbase))
    back=line(road.half-(.474 if trail else .946),.006)
    nose=line(road.half-.087,.046 if trail else .094)
    meet=line(lot.edge-(.119 if trail else .262),.047 if trail else .091)
    a=Shape()
    for row,other,m,c in ((back,nose,84 if trail else 106,GRIT if trail else PLATE),
                          (nose,meet,87 if trail else 82,BEAM if trail else GRIT)):
        for j in range(len(row)-1):
            face(a,m,c,[row[j],row[j+1],other[j+1],other[j]])
        for j,side in ((0,-1),(-1,1)):
            l,r=row[j],other[j]
            a.face(-81,GRANITE,[l,r,r-[.0,.0,.142],l-[.0,.0,.142]],normal=(side,0.,0.))
    p.put(a)
    if road.kind=='bridge':
        # Close both ends of the surviving handrail at the new opening.
        for angle in (-3.,3.):
            chain=lot.chain+angle
            j=max(0,int(np.searchsorted(road.s,chain,side='right'))-1)
            k=road.at(chain)+road.axes[j]*(road.edge-.12)*lot.side+[.0,.0,.071]
            terminal=Shape()
            terminal.block(91,IRON,.0,.0,.49,.182,.244,1.437)
            terminal.block(-120,LANE,.0,.0,1.116,.199,.251,.114)
            terminal.block(-91,IRON,.0,.0,1.222,.203,.261,.069)
            p.b.put(terminal,k,lot.yaw)
    # Probe longitudinally in both directions; the sides check the
    # entire approach up to where the apron starts to flare.
    for i,x in enumerate((-.763,.763)):
        path=[]
        for strip in (back,nose,meet):
            path.append((x,*[float(np.interp(x,strip[:,0],strip[:,d])) for d in (1,2)]))
        p.checkpath('flank.'+lot.slug+('R' if i else 'L'),path,step=.276)

def landing_section(lot,road):
    # A flaring mouth sampled at deck joints as well as mid width. The
    # first triangle lies inside the kerb. Rain cannot show a gap here.
    span=lip(lot)
    xx=(road.s-lot.chain)*lot.side
    m=sorted({-span,.0,span,*[float(v) for v in xx if abs(v)<span-.163 and abs(v)>.136]})
    x=np.array(m)
    first=mouth(lot,road,x)
    a=first.copy()
    a[:,:2]-=[0.,lot.start]
    a[:,2]-=lot.doorbase
    b=np.zeros_like(a)
    b[:,0]=x*app_width(lot)/span
    b[:,1]=.112
    b[:,2]=.018
    mid=0.78*a+0.22*b
    mid[:,0]=.5*(a[:,0]+b[:,0])
    return a,mid,b

def face(sheet,m,c,points):
    # Preserve the two true triangle normals on a twisted run-in.
    a,b,x,y=np.array(points)
    for q in ([a,b,x],[a,x,y]):
        sheet.face(m,c,q,normal=(0.,0.,1.))

def bearings(p,lot,dem,rows):
    """Exact extrema of terrain minus ramp over all clipped triangles.

    The landscape is linear within each half-cell. An extremum lies on
    a ramp corner, a lattice vertex, or an intersection of edges. Check
    all three families of edges, including the x+y=constant diagonal.
    Also return the weight of the intermediate cross section for fitting.
    """
    frame=np.array([[*lot.axes[0],.0],[*lot.axes[1],.0],[0.,0.,1.]])
    values=[]
    for segment,(a,b) in enumerate(zip(rows,rows[1:])):
        base=a@frame+p.p
        end=b@frame+p.p
        for k in range(len(a)-1):
            for group in ((0,1,2),(0,2,3)):
                mat=np.array((base[k],base[k+1],end[k+1],end[k]))[list(group)]
                weight=np.array([segment,segment,1-segment,1-segment])[list(group)]
                xy=mat[:,:2]
                low=np.ceil(xy.min(0)/4.).astype(int)*4
                high=np.floor(xy.max(0)/4.).astype(int)*4
                points=list(xy)
                for i in range(low[0],high[0]+1,4):
                    for j in range(low[1],high[1]+1,4):points.append((i,j))
                for head,tail in zip(xy,xy[[1,2,0]]):
                    v=tail-head
                    for c,d in zip((*head,sum(head)),(*tail,sum(tail))):
                        if abs(c-d)<1.e-8:continue
                        for line in range(ceil(min(c,d)/4.)*4,int(np.floor(max(c,d)/4.))*4+1,4):
                            points.append(head+v*((line-c)/(d-c)))
                affine=np.ones((len(points),3))
                affine[:,:2]=points
                coeff=affine@np.linalg.inv(np.column_stack((xy,np.ones(3))))
                inside=np.min(coeff,axis=1)>-1.e-7
                actual=coeff[inside]@mat
                gap=sample_world(dem,actual[:,0],actual[:,1])-actual[:,2]
                values.extend(zip(gap,coeff[inside]@weight))
    return np.array(values).T

def settle(p,lot,dem,rows):
    offset,influence=bearings(p,lot,dem,rows)
    boost=max(.0,np.max((offset+.061)/np.maximum(1.e-5,influence)))
    # Occasionally a high point lies immediately next to a cambered
    # kerb. Keep the longitudinal grade shallow by ramping sooner.
    if boost>.476:
        a,mid,b=rows
        change=np.clip(.45*boost,.265,.665)
        mid[:]=a*(1.-change)+b*change
        offset,influence=bearings(p,lot,dem,rows)
        boost=max(.0,np.max((offset+.061)/np.maximum(1.e-5,influence)))
    if boost>0.:
        rows[1][:,2]+=min(.76,boost)
    return float((offset-min(.76,boost)*influence).max())

def drain():
    # Two drainage channels cast into the outer cheeks. No lip crosses
    # the wheel path. Grates align with the direction of water flow.
    s=Shape()
    # The solid apron carries the occupant. The grate is flush hardware,
    # with no second collision rim at the corner of the transverse walk.
    s.block(-91,DARK,.0,.0,.0,.243,.921,.016)
    for j in range(2):
        s.block(-91,GREY,(2*j-1)*.128,.0,.0,.029,.954,.022)
    for j in range(15):
        s.block(-91,PLATE,.0,(j-7)*.059,.009,.244,.031,.008)
    return s

def run_in(p,lot,road,dem,log):
    gutter(p,lot,road)
    timber=lot.link=='whaletip' or (lot.elevated and road.coast in ('N','S','W') and lot.serial%3)
    w,d=lot.size
    pos=landing_section(lot,road)
    yard=surface(lot,road)
    lane=(87,BEAM) if timber else (106,PLATE) if w>=38. and road.coast=='E' else (84,GRIT) if w<31. else (82,MORTAR)
    if character(road)=='farm':
        lane=(84,GRIT) if lot.serial%2 else (103,QUARTZ)
    a=Shape()
    worst=settle(p,lot,dem,pos)
    high=.0
    at=lot.lane
    for part,(start,end) in enumerate(zip(pos,pos[1:])):
        for j in range(len(start)-1):
            # Camber comes from both points at the road edge. Divide
            # again longitudinally where the asphalt flares into the bend.
            corners=[start[j],start[j+1],end[j+1],end[j]]
            face(a,*lane,corners)
        for s in [-1,1]:
            k=-1 if s==1 else 0
            x,y=start[k],end[k]
            sign=np.array([s,.0,.0])
            deep=[]
            for pt in (x,y):
                gx,gy,_=p.at(*pt)
                foot=float(sample_world(dem,gx,gy))-lot.doorbase
                drop=max(.453,pt[2]-foot+.42)
                deep.append(pt-[.0,.0,drop])
                high=max(high,drop)
            a.face(87 if timber else 81,BEAM if timber else GREY,[x,y,deep[1],deep[0]],normal=sign)
            b=sign*.084
            a.strut(87 if timber else 81,NUT if timber else QUARTZ,x+b,y+b,.194,.203)
            if timber or lot.elevated:
                g0=x+.035*(y-x)
                g1=y+.0
                if part==0:g0=x+.31*(y-x)
                length=np.linalg.norm(g1-g0)
                for t0 in np.linspace(.0,.938,1+ceil(length/2.61)):
                    pivot=(1.-t0)*g0+t0*g1+b
                    a.block(87 if timber else 91,NUT if timber else IRON,*pivot[:2],pivot[2]+.396,.122,.127,1.172)
                for z in (.424,.925):
                    stick=b+[.0,.0,z]
                    a.strut(87 if timber else 91,BEAM if timber else IRON,g0+stick,g1+stick,.089,.103)
            else:
                stripe=sign*.243
                a.strut(-120,LANE if yard[0]!=83 else WHITE,x-stripe+[.0,.0,.021],y-stripe+[.0,.0,.021],.073,.012)
    cols=np.where(abs(pos[0][:,0])<.048)[0]
    assert len(cols)==1,(lot.slug,cols)
    mid=int(cols[0])
    steep=max(abs(row[2]-nextrow[2])/np.linalg.norm(row[:2]-nextrow[:2])
              for first,second in zip(pos,pos[1:]) for row,nextrow in zip(first,second))
    print(lot.slug,round(steep,4),round(worst,4),round(high,3),int(bool(timber)),file=log,sep='\t')
    p.put(a)
    p.plans.street([p.at(*point) for point in (pos[0][0],pos[0][-1],pos[-1][-1],pos[-1][0])],1)
    p.parcel(.0,(lot.edge-lot.start)*.5,lip(lot)*2+1.52,lot.start-lot.edge+1.46,4)
    if not timber and not lot.elevated:
        bright=(LANE,WHITE)[lot.serial%2]
        for sign in (-1,1):
            x=app_width(lot)*sign
            p.model(('entry.drain',),drain,x-sign*.21,.639,.0,.0,10,hard=False)
            if w>20.:
                p.model(('entry.marker',bright),lambda:latch(IRON,bright),x+sign*.357,.424,.0,.0,10)
    label='mouth.'+lot.slug
    axis=[(.0,-lot.start,lot.z-lot.doorbase),*list(row[mid] for row in pos),(.0,1.06,.0)]
    p.checkpath(label,axis,step=.376)
    for side in (-1,1):
        x=side*(1.107 if lot.lane>2. else .541)
        p.checkpath(label+('L' if side<0 else 'R'),[(row[mid][0]+x,*row[mid][1:]) for row in pos],step=.578)
    eye=1.823 if lot.link!='whaletip' else .52
    p.shot('gate_'+lot.slug,eye,-lot.start,lot.z-lot.doorbase+.124,95.721,
           float(np.clip(-2.5+3.*(lot.doorbase-lot.z),-8.,4.)),hour=14.425)

def place(book,info,lot,slip,supports):
    p=parcel_frame(book,lot)
    road=info.links[lot.link]
    foundation(p,lot,road,info.h,supports)
    run_in(p,lot,road,info.h,slip)

def pave(world,selection,dest,qa):
    from scree import packed
    h=np.frombuffer(packed(world/'Isles'/'Terrain.rdg'),'<i2').reshape(3073,3073,4)[:,:,0]*.02
    info=SimpleNamespace(links=arms(world/'Isles'),h=h)
    book=Plans(dest,qa,'ZZAprons')
    allsites=read_sites(selection/'turnouts.json')
    with (qa/'rise.tsv').open('w') as slips,(qa/'trestles.tsv').open('w') as supports:
        for i,t in enumerate(allsites):
            place(book,info,t,slips,supports)
            if i%100==99:print('courts',i+1,flush=True)
    book.end()

if __name__=='__main__':pave(*map(Path,sys.argv[1:]))
