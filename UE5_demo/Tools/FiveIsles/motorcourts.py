"""Passenger access to the ferry drop-offs and local dead ends.

The return starts on the local street, beyond its last vehicle entrance.
Trunk roads, bridge ends and the pedestrian pier have no such connection.
The apron and centre of the turning circle use the very same grade.
"""
from pathlib import Path
from math import pi,cos,sin
import sys
import numpy as np
from forms import Shape,tone,srgb,BRONZE,CREAM,WHITE,DARK
from motorgraph import axis,chain,heading,cross,unit,eased,check
from roadbook import arms
from roads import ROADSTONE,ASPHALT,STEEL
from parcels import Plot,Plans
from hairpins import returning

# Ward, distance remaining to the pedestrian centre, steering radius,
# turn-in length. Existing level pier squares have their own paved head.
OPEN={
 'coconut':(41,16.6,4.15,9.42),'lights':(35,16.6,4.15,10.82),
 'repair':(38,16.6,4.15,10.82),'grit':(62,16.6,4.15,8.71),
 'ridge':(25,10.4,4.15,10.82),'silver':(36,10.4,3.71,10.82),
 'logyard':(18,10.4,4.15,8.71)}
APRONS={
 'adit':(20,46.5,4.07,10.64),'arches':(40,25.4,4.18,10.73),
 'exchange':(31,25.56,4.22,10.66),'ice':(39,38.4,4.24,11.04),
 'salt':(30,37.2,4.16,10.94),'tideline':(43,26.3,4.08,10.64),
 'paddle':(42,96.1,4.08,10.51),'reef':(46,31.5,4.16,10.8)}
CIRCLES={**OPEN,**APRONS}

def shift(s):
    # Taper from below the wearing course and across the 78 mm kerb.
    f=np.minimum(eased((s+.62)/5.24),eased((22.57-s)/5.42))
    return -.012+.126*f

def table(road):
    ward,gap,radius,length=CIRCLES[road.name]
    return road.run-gap,ward,radius,length

def arc(lanes,name):
    _,gap,radius,length=CIRCLES[name]
    p=lanes[name+'+']
    q=lanes[name+'-']
    route=returning(p,q,radius,length,0.)
    if name in APRONS:
        start=(p.xyz[-1]+q.xyz[0])*.5
        s=(route[:,:2]-start[:2])@unit((p.last-q.first)[:2])
        route[:,2]=start[2]+p.last[2]*s+np.maximum(shift(s),.0)
        route[0]=p.xyz[-1]
        route[-1]=q.xyz[0]
    return route

def bay_width(road,center,offset,t,length,fan):
    s=t-center
    # Allow the tail of a long van to sweep across the edge of the inlay.
    # A narrower outer pavement connects back to the road at both ends.
    entry=eased((s+17.8)/10.38)
    exit=eased((15.413-s)/9.34)
    reach=road.edge-.126+(offset+5.14-road.edge)*entry*exit
    if fan and t>0.:
        # Keep the guard outside the full sweep of the turning circle.
        # Draw it back towards the plain pier only beyond the rear axle.
        outer=7.374
        reach=max(reach,outer+(road.edge-.126-outer)*eased((t-length-.87)/4.89))
    return reach

def swept_width(t,r0,radius,length):
    outer=radius+2.39
    if t<=length:return r0+(outer-r0)*eased((t+1.8)/(length+.08))
    w=np.sqrt(max(.0,outer**2-(t-length)**2))
    return max(r0+.362,w)-eased((t-length-outer)*.147)*.41

# Stone inlays on the small turning heads. The fire lane through the
# middle remains flush and has no collision decoration. Inlays share
# the grade of the asphalt, even on the curved approach to the market.
PAVERS={
    'adit':'844e38', 'arches':'766856', 'exchange':'73485a', 'ice':'40596b',
    'salt':'697362', 'tideline':'236463', 'paddle':'975234', 'reef':'3c666e',
}

def inlay(g,street,centre,point):
    ground=srgb(PAVERS[street])
    sand=srgb('d5b784')
    chalk=srgb('e1ddd0')
    sea=srgb('809fa5')
    def cut(shade,vertices,z=.024,material=-120):
        g.face(material,shade,[point(centre+x,y,z) for x,y in vertices],normal=(0.,0.,1.))
    def ray(a,r):
        return (r*cos(a),r*sin(a))
    for j in range(48):
        a=j*pi/24
        b=(j+1)*pi/24
        cut(tone(ground,.91+.025*(j%7)),[(0.,0.),ray(a,1.62),ray(b,1.62)],.016,-81)
        for r,s,c in ((1.62,1.81,sand if j%4==0 else ground),(1.81,1.88,DARK),(1.88,2.,WHITE)):
            cut(c,[ray(a,r),ray(a,s),ray(b,s),ray(b,r)],.016)
    def star(n,outer,inner,colour,other,spin=.0):
        for i in range(n):
            a=spin+i*2*pi/n
            cut(colour,[(0.,0.),ray(a-pi/n,inner),ray(a,outer)])
            cut(other,[(0.,0.),ray(a,outer),ray(a+pi/n,inner)])
    def bars(x,span,levels,shade):
        for y in levels:cut(shade,[(x-.071,y-span),(x+.071,y-span),(x+.071,y+span),(x-.071,y+span)])
    if street=='ice':
        # Frost star with a separate fork at each branch.
        star(6,1.46,.236,chalk,sea)
        for i in range(6):
            a=i*pi/3
            for k in (-1.,1.):
                cut(chalk,[ray(a+k*.076,.68),ray(a+k*.414,1.188),
                           ray(a+k*.306,1.21),ray(a+k*.041,.866)],.028)
    elif street=='exchange':
        # Eight-piece brass and limestone parquet under the glass walk.
        star(8,1.46,.722,sand,chalk,pi/8.)
    elif street=='reef':
        star(5,1.49,.419,sand,srgb('ca8062'),pi/12.)
    elif street=='arches':
        for k in range(14):
            a=pi*k/14.-pi/2.
            b=pi*(k+1)/14.-pi/2.
            cut(chalk if k!=7 else sand,[(x-.281,y) for x,y in
                (ray(a,.986),ray(a,1.29),ray(b,1.29),ray(b,.986))])
        bars(-.49,.283,[-1.137,1.137],sand)
        bars(-.645,.77,[.0],sea)
        bars(-.981,.528,[.0],sea)
    elif street=='salt':
        # The three salt pans slope into a common drainage trough.
        for y,r in ((-.862,.413),(.0,.635),(.862,.413)):
            cut(chalk,[(-.419,y-.39),(-.419,y+.39),(r,y)])
            cut(sand,[(-.419,y),(-.419,y+.39),(r,y)],.028)
        bars(-.742,1.099,[.0],chalk)
    elif street=='paddle':
        for k in (-1.,1.):
            cut(sand,[(k*.037,-.56),(k*.134,-.56),(k*.817,1.008),(k*.686,1.09)])
            cut(chalk,[(k*.036,-.61),(k*.324,-1.238),(k*.722,-1.12),(k*.17,-.61)])
    elif street=='adit':
        # Old mine headframe, pit cage and the inclined side struts.
        for k in (-1.,1.):
            cut(chalk,[(-.87,k*.97),(.982,k*.39),(.982,k*.148),(-.87,k*.681)])
        bars(-1.021,.974,[.0],sand)
        bars(1.124,.62,[.0],sand)
        cut(sand,[(-.467,-.321),(-.467,.321),(.223,.321),(.223,-.321)])
    elif street=='tideline':
        for k,stroke in enumerate((sea,chalk,sand)):
            def wave(t):return (k*.617-.617+.13*sin(3.9*t),t)
            for left,right in zip(np.linspace(-1.18,1.18,18),np.linspace(-1.18,1.18,18)[1:]):
                x,y=wave(left)
                u,v=wave(right)
                cut(stroke,[(x-.126,y),(x+.126,y),(u+.126,v),(u-.126,v)])

def decorate(book,road,lanes,vehicles):
    name=road.name
    first,ward,radius,length=table(road)
    outside=name in OPEN
    a=lanes[name+'+']
    b=lanes[name+'-']
    base=(a.xyz[-1]+b.xyz[0])*.5
    forward=unit((a.last-b.first)[:2])
    opening=np.arctan2(forward[1],forward[0])
    p=Plot(book,ward,base,opening)
    path=arc(lanes,name)
    check(vehicles,name+'Turn',path,.236)
    if outside:
        p.shot(name+'head',length-.3,.0,20.,.0,-89.,hour=14.14)
        return

    # Drop-off street, approach to circle, full swept width, then taper
    # onto the original sidewalk at the far end. The outside arc covers
    # the front overhang of a long vehicle.
    model=Shape()
    far=Shape()
    r0=road.half
    from depotlanes import CALLS
    _,centre,flank,distance,*_=CALLS[name]

    def level(t):
        # Tangent through the turn. Beyond it bring both verges down
        # onto the original road elevation.
        pitch=a.last[2]*t
        z=float(road.at(first+t)[2]+.018-base[2])
        blend=eased((t-14.9)/6.4)
        return (pitch*(1.-blend)+z*blend)-.018+shift(t)

    def at(t,y,dz=.0):
        # On the curved market approach the footway sweeps back under the
        # far side of the apron. Blend the last metre of swept envelope
        # out into the original street, without cutting across the path.
        blend=eased((t-10.51)/10.73) if name=='paddle' else .0
        if blend>0.:
            point=road.at(first+t)[:2]+road.cross(first+t)*y-base[:2]
            y+=blend*(point@cross(forward)-y)
            t+=blend*(point@forward-t)
        return (t,y,level(t)+dz)

    def flat(t0,t1,y0,y1):
        return [at(t0,y0,.017),at(t1,y0,.017),at(t1,y1,.017),at(t0,y1,.017)]

    grid=np.linspace(-.62,22.57,56)
    grey=tone(ASPHALT,.897+ward%5*.034)
    for i,(s,t) in enumerate(zip(grid,grid[1:])):
        u=swept_width(s,r0,radius,length)
        v=swept_width(t,r0,radius,length)
        corners=[at(s,-u),at(t,-v),at(t,v),at(s,u)]
        model.face(106,grey,corners)
        far.face(106,grey,corners)
        for sign in (-1,1):
            x,y=u*sign,v*sign
            for sheet in (model,far):
                sheet.face(81,ROADSTONE,[at(s,x),at(t,y),at(t,y,-1.473),at(s,x,-1.473)],normal=(.0,sign,.0))
            if s<3.4 or t>17.:continue
            # Both pieces meet the same walk. Stop the edge paint at
            # their intersection, including the flare at the long pier.
            if sign==flank:
                def inside(station,envelope):
                    edge=bay_width(road,centre,distance,station,length,name=='reef')
                    return (name=='reef' or station<centre+15.413) and envelope<edge+.205
                if inside(s,u) or inside(t,v):continue
            # Edge paint and a stone margin. Neither rises into a kerb
            # across the existing footway or pedestrian route.
            for left,right,mat,c in ((.017,.257,-81,ROADSTONE),(.416,.523,-120,CREAM)):
                j,k=sign*left,sign*right
                model.face(mat,c,[at(s,x-j,.012),at(t,y-j,.012),at(t,y-k,.012),at(s,x-k,.012)],
                           normal=(0.,0.,1.))
    inlay(model,name,length,at)
    def mark(t,r,h):
        return at(length+r*cos(t),r*sin(t),h)

    for sign in (-1.,1.):
        x=length+sign*1.42
        y=sign*radius
        model.face(-120,CREAM,flat(x-.74,x+.74,y-.069,y+.069))
        for side in (-1.,1.):
            model.strut(-120,CREAM,at(x+.714*sign,y,.017),at(x+.231*sign,y+.294*side,.017),.114,.012)
    for k in range(4):
        y=.2+(r0-.44)*(k+.5)*.25
        model.face(-120,WHITE,[at(2.67,y-.163,.011),at(2.67,y+.163,.011),at(3.042,y,.011)],
                   normal=(0.,0.,1.))

    p.pair(model,far)
    p.parcel(length,.0,15.69,2*swept_width(length,r0,radius,length)+.26,1)
    for k in range(24):
        t=2*pi*k/24.
        point=mark(t,2.62,.0)
        p.test(name+'rim'+str(k),*point)
    p.shot(name+'head',length,-.1,21.4,.0,-89.,hour=14.71)
    p.shot(name+'ride',-11.9,r0*.46,1.732,.0,-7.81,hour=13.18)
    for sign in (-1.,1.):
        along=np.linspace(.462,23.62,46)
        q=road.at(first+along)
        q[:,:2]+=road.cross(first+along)*sign*a.offset
        q[:,2]+=np.maximum(shift(along),.0)+.018
        local=np.vstack((a.xyz[-28:],q)) if sign>0 else np.vstack((q[::-1],b.xyz[:28]))
        check(vehicles,name+('Go' if sign>0 else 'Back'),local,.385)
    print(name,'head',round(first,2),*base.round(2),'grade',round(a.last[2],5),
          'toe',*np.round(road.at(road.run)-base,2),flush=True)

def expansion_joints(book,links,proof):
    """Seat each skew cut on the end of the square's 240 m road slab.

    The original street ends 100 mm past the centre of the cut. At an
    oblique end one wheel track can still land in a triangular opening.
    Extend just the exposed wedge, below both wearing courses. This leaves
    the signs, kerbs, road survey and existing lane positions unchanged.
    """
    from motorgraph import ward_axis,BLOCK
    from districts import DIST
    with (proof/'seams.tsv').open('w') as log:
        for road in links.values():
            if road.kind=='trail':continue
            for last in (False,True):
                end=road.coords[-1 if last else 0]
                ward=next((i for i,w in DIST.items()
                           if abs(max(abs(end[:2]-w.point[:2]))-119.9)<.008
                           and min(abs(end[:2]-w.point[:2]))<.008),None)
                if ward is None:continue
                pin,t=ward_axis(road,ward,last)
                u=t[:2]
                side=road.cross(road.run if last else .0)
                direction=1. if side@u>=.0 else -1.
                tip=side*direction
                sine=tip@u
                dx=(end[:2]-pin[:2])@u-120.
                half=min(road.half,BLOCK[DIST[ward].coast])
                gap=dx+half*sine
                if gap<=.002:continue
                # Positive X points away from town. Across the skew end
                # use the true transverse vector, including its sign.
                outward=tip@cross(u)
                top=min(.0,end[2]-pin[2])-.008
                p=Plot(book,ward,pin+t*120.,np.arctan2(u[1],u[0]))
                start=max(.0,-dx/sine-.291)
                finish=half+.019
                def span(at):
                    y=outward*at
                    return [(-.096,y,top),(max(.036,dx+sine*at+.079),y,top)]
                a,b=span(start)
                c,d=span(finish)
                part=Shape()
                part.face(106,ASPHALT,[a,b,d,c],normal=(.0,.0,1.))
                p.put(part)
                print(road.name,ward,round(gap,5),round(top,5),file=log,sep='\t')

def install(data,dest,proof):
    from feeders import extension
    book=Plans(dest,proof,'ZZMotorcourts')
    links=arms(data)
    with (proof/'turns.views').open('w') as vehicles:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=vehicles)
        for key,row in CIRCLES.items():
            lanes=extension(links,key,row[1])
            decorate(book,links[key],lanes,vehicles)
    expansion_joints(book,links,proof)
    book.end()

if __name__=='__main__':install(*map(Path,sys.argv[1:]))

