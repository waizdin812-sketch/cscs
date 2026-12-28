"""Existing bridge decks, consolidation of narrow approaches and neighbourhood access.

Horizontal controls are surveyed on the source road and parcel rasters. The
vertical envelope is fitted to the actual 2 m terrain, not a fixed island-wide
height. The same cross sections drive the drawable, collision and service data.
"""
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict,Counter
import math,csv
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from roadway import unit,perp,field,read
from sites import height

@dataclass
class Formation:
    name:str
    family:str
    # Centre, right normal, available width each side, deck height and base.
    rows:np.ndarray

def profile(points,step):
    p=np.array(points,float)
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    arc=np.linspace(0.,s[-1],1+math.ceil(s[-1]/step))
    ctr=CubicSpline(s,p,bc_type="natural")(arc)
    tangent=unit(np.gradient(ctr,axis=0))
    return ctr,tangent,arc

def slope_limit(z,d,max_slope):
    # Upper Lipschitz envelope. The fill under a ramp may grow thicker,
    # but a finished slab must never cut into existing ground.
    a=d*max_slope
    z=np.maximum.accumulate(z+a)-a
    return np.maximum.accumulate((z-a)[::-1])[::-1]+a

def build_crossings(r):
    r.works=[]
    r.extra=np.zeros_like(r.grid)
    r.profile=np.zeros_like(r.grid,dtype='i2')
    r.kerb_extra=[]
    r.exempt=[]
    r.grade_log=[]
    r.roads_before=r.original_roads
    def build(name,family,points,half,maximum=.125,special=None,force=False):
        line,d,a=profile(points,1.62 if family=='service' else 2.11)
        n=perp(d)
        samples=np.linspace(-half,half,11)
        pts=line[:,None]+samples[None,:,None]*n[:,None]
        ground=height(r.raw,pts)
        floor=ground[:,5]
        stamps=pts.reshape(-1,2)
        fringe=read(r.roof,stamps).astype(bool)
        # Never route a vehicle through an occupied plot or a historical ruin.
        if (family!='old' and fringe.any()) or (not force and not read(r.open,stamps).all()):return False
        if not force and np.max(np.ptp(ground,axis=1))>.84:return False
        if not force and np.min(ground)<1.36:return False
        if not force and np.max(abs(np.diff(ground,axis=0)))>1.11:return False
        weight=np.clip((a if family=='ramp' else np.minimum(a,a[-1]-a))/5.74,0.,1.)
        high=np.max(ground+np.abs(samples)*.011,axis=1)
        base=high+.041
        if special is not None:base=special(base,a,line)
        lip=slope_limit(base,a,maximum)
        curve=np.maximum(base,gaussian_filter1d(lip,.931,mode='nearest'))
        curve=slope_limit(curve,a,maximum)
        width=np.full(len(line),half)
        if family=='service':
            # The end of a local lane eases into the wider main road.
            width+=np.clip(1.-(a[-1]-a)/5.,0.,1.)*.542
        up=curve+.025
        if not force and np.max(up-floor)>1.21:return False
        if not force and max(up[0]-floor[0],up[-1]-floor[-1])>.37:return False
        # Lateral blend at tie-ins. Plate edges follow the measured source
        # while mid-span lanes use a crowned road section draining outwards.
        levels=np.column_stack([up-width*.011,up,up-width*.011])
        if family!='old':
            existing=ground[:,[0,5,-1]].astype(float)
            actual=field(r.z,pts[:,[0,5,-1]].reshape(-1,2)).reshape(len(line),3)
            existing=np.maximum(existing,actual)
            if family=='service':
                existing[0]=ground[0,[0,5,-1]]+[.071,.109,.071]
            if family=='ramp':
                # Only the land end ties into soil. The other end lands
                # flush on the real suspended deck above the high-tide line.
                levels[-1]=4.27
            levels=levels*weight[:,None]+(existing+.018)*(1.-weight[:,None])
            levels=np.maximum(levels,ground[:,[0,5,-1]]+.018)
            if np.max(abs(np.diff(levels,axis=0))/np.diff(a)[:,None])>maximum+.09 and not force:return False
        if family=='old':levels[:]=4.27
        if family in ('retained','ramp','causeway','portal'):
            levels[:,1]=slope_limit(levels[:,1],a,maximum)
            for k in (0,2):
                side=np.minimum(np.maximum(levels[:,k],levels[:,1]-.384),levels[:,1]+.188)
                levels[:,k]=slope_limit(side,a,maximum+.022)
        if family=='ramp':levels[-1]=4.27
        if np.max(abs(np.diff(levels[:,1]))/np.diff(a))>.193 or np.max(np.ptp(levels,axis=1))/half>.162:
            if force:raise ValueError(('non-drivable cross section',name,levels.round(2)))
            return False
        rows=np.c_[line,n,width,levels,floor,ground[:,0],ground[:,-1],a]
        r.works.append(Formation(name,family,rows))
        r.grade_log.append([name,family,round(a[-1],2),round(2*half,2),round(np.max(abs(np.diff(levels[:,1]))/np.diff(a)),3),
                            round(np.ptp(levels,axis=1).max()/half,3),round((levels[:,1]-floor).max(),2)])
        place(r,rows,family)
        return True
    # Preserve the hanging bridge and all its collision. Only the two tie-ins
    # and the small approach footprints receive additional geometry.
    def required(name,*args,**kw):
        if not build(name,*args,**kw):
            raise ValueError(('road reserved by another asset',name))
    required('桥西悬索桥','old',[(982.,-69.),(1166.,-69.)],4.08,force=True)
    def head(z,a,p):
        return np.maximum(z,np.interp(a/a[-1],[0.,.41,.67,1.],[z[0],4.22,4.415,4.245]))
    for key,chain in (
        ('桥西上桥',[(922.,-18.8),(933.,-24.9),(942.,-32.7),(954.,-52.2),(966.,-65.),(974.,-68.45),(982.,-69.)]),
        ('涧口上桥',[(1227.,-23.5),(1213.,-32.1),(1200.,-43.1),(1186.,-60.),(1177.,-66.9),(1171.,-68.6),(1166.,-69.)])):
        required(key,'ramp',chain,4.15,.096,head,True)
    # The south route is an existing sloping causeway. The north shoulder
    # drops into tidal water. Cap the fill, retaining the old service track.
    def dyke(z,a,p):
        return np.maximum(z,np.interp(p[:,0],[835,867,896,916,944,1022,1038,1048],[6.18,5.54,5.18,5.33,5.58,4.47,4.02,3.48]))
    required('南埠外堤','causeway',[(835.,2101.),(847.,2104.),(863.,2107.1),(879.,2109.2),(894.,2110.1),
        (906.5,2110.25),(915.,2110.4),(942.,2110.),(983.,2109.8),
        (1007.,2108.4),(1021.,2104.4),(1038.,2098.1),(1048.,2094.2)],3.95,.103,dyke,True)
    required('康宁路坡道','retained',[(2031.5,1212.5),(2014.5,1221.),(2003.5,1231.),(1992.,1246.),(1986.,1253.),
        (1976.,1267.),(1964.5,1280.),(1953.5,1294.)],4.07,.129,force=True)
    # Recess the market bend away from the wall of the old building.
    # The extra 3 m go on the unbuilt side of the shoulder.
    required('纪念路菜市口','lane',[(-271.,1964.1),(-256.,1960.5),(-243.,1958.9),
          (-230.,1958.8),(-221.,1959.),(-211.,1960.9)],3.57,.091,force=True)
    # The exit ramp crosses a 1 m no-drive seam at the mountain highway.
    # The surveyed asphalt and the two tapers actually meet here.
    build('山脊西匝道','portal',[(1484.,-92.),(1492.,-99.),(1499.8,-105.5),
         (1506.,-110.),(1514.,-112.15),(1528.,-112.4)],3.48,.125,force=True)
    # Bring the northern branch into the centre of the fork. Its former
    # inside edge left the uphill wheel over a non-driveable shoulder.
    required('山脊北匝道','portal',[(1510.,-111.),(1517.,-112.8),(1525.,-117.),
         (1533.,-124.3),(1543.,-132.)],4.05,.125,force=True)
    build('纪念路西口','lane',[(-162.,1980.),(-151.,1979.),(-139.,1976.),(-127.,1977.),
                      (-112.,1983.),(-101.,1992.),(-93.,1999.)],3.22,.106,force=True)
    # A narrow access is not automatically increased in width. Construct
    # only where a full-width connection clears buildings and their doors.
    for label,start,finish,width in (
        ('纪念路东口',(-95.,1997.),(-99.5,2013.5),3.26),
        ('安平街西口',(1999.5,202.5),(2011.5,190.5),3.26),
        ('山谷路西口',(-448.,145.6),(-417.,141.),3.15),
        ('渔灯村集市',(-675.,8.55),(-705.,8.55),2.92)):
        build(label,'lane',[start,finish],width,.119)
    find_access(r,build)
    # These three rear streets abut narrow service lanes. They have no
    # intersection classified as an arterial by the width-based search.
    for key,sign,coords in [
        (1,1,[(-112.64,222.44),(-126.,222.44),(-145.5,222.5)]),
        (1,-1,[(-66.36,222.44),(-57.,223.1),(-48.5,225.),(-37.5,226.5)]),
        (8,1,[(2503.36,2470.44),(2492.,2470.5),(2483.5,2470.5)])]:
        row=next(x for x in r.access if x[0]==key and x[1]==sign)
        if row[2]!='pedestrian':continue
        if build('警务街%02d%s'%(key,'西' if sign<0 else '东'),'portal',coords,2.99,.121,force=True):
            row[2:]=['drive',round(np.linalg.norm(np.subtract(coords[0],coords[-1])),2),*coords[0],*coords[-1]]
    r.bays=np.concatenate([np.stack([s.rows[:-1],s.rows[1:]],axis=1) for s in r.works])
    print('streetworks',len(r.works),Counter(x.family for x in r.works),'paved',int(np.count_nonzero(r.extra)))
    print('tie ins',r.grade_log[:9],flush=True)

def place(r,rows,family):
    p=rows[:,:2]
    n=rows[:,2:4]
    w=rows[:,4:5]
    left=p-w*n;right=p+w*n
    offset=sum(len(s.rows)-1 for s in r.works[:-1])
    # Rasterize each bay of the deck. Retain an unaltered collision-free
    # border for the railing. Interpolate height at the road-cell centre.
    for j in range(len(p)-1):
        end=j+1
        xy=np.asarray([left[j],right[j],right[end],left[end]])
        lo=np.floor(xy.min(0)).astype(int)
        hi=np.ceil(xy.max(0)).astype(int)
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
        samples=np.stack([x.ravel(),y.ravel()],axis=1)+.5
        delta=p[end]-p[j]
        pct=(samples-p[j])@delta/(delta@delta)
        v=np.clip(pct,0.,1.)[:,None]
        off=samples-p[j]-v*delta
        u=np.sum(off*(n[j]+v*(n[end]-n[j])),axis=1)
        width=w[j,0]+v[:,0]*(w[end,0]-w[j,0])
        mask=(abs(u)<width-.088)&(pct>=-.211)&(pct<=1.211)
        if not mask.any():continue
        levels=rows[j,5:8]+v*(rows[end,5:8]-rows[j,5:8])
        height=levels[:,1]+(np.where(u>0,levels[:,2],levels[:,0])-levels[:,1])*abs(u)/width
        ix,iy=(np.asarray(samples[mask]+1024,'i4')).T
        r.struct[iy,ix]=4 if family!='service' else 5
        r.tarmac[iy,ix]=True
        r.grid[iy,ix]=1
        r.z[iy,ix]=height[mask]
        if family=='old':
            # The raster includes the transverse braces of the two towers
            # high above the traffic lanes. Restrict the aperture to the
            # surveyed clear width between the splayed pier legs.
            r.open[iy,ix]=True
        else:r.open[iy,ix]=r.roof[iy,ix]==0
        r.extra[iy,ix]=1
        r.reserve[iy,ix]=1
        r.profile[iy,ix]=offset+j+1

def plane(r,points):
    # Bilinear sampling across the edge of an elevated deck mixes in
    # terrain or sea floor metres below it. Interpolate within the same
    # physical section as the driver's tyre, including its crown.
    z=field(r.z,points)
    i=read(r.profile,points)
    mask=i>0
    if not mask.any():return z
    s=r.bays[i[mask]-1]
    pos=points[mask]
    a,b=s[:,0],s[:,1]
    d=b[:,:2]-a[:,:2]
    t=np.sum((pos-a[:,:2])*d,axis=1)/np.sum(d*d,axis=1)
    q=a+(b-a)*np.clip(t,-.351,1.351)[:,None]
    off=np.sum((pos-q[:,:2])*q[:,2:4],axis=1)/q[:,4]
    z[mask]=q[:,6]+(np.where(off<0,q[:,5],q[:,7])-q[:,6])*abs(off)
    return z

def find_access(r,build):
    """Tie in both ends where a police shopping street meets a carriageway.

    Rule out parallel guesses across houses, response bays, and steep land.
    Split-stream response traffic retains its existing road and vehicle IDs.
    """
    from scipy.ndimage import distance_transform_edt
    from skeletons import medial
    src=r.open&r.roads_before
    depth=distance_transform_edt(src)
    slim=medial(depth>2.61)
    lane=np.column_stack(np.nonzero(slim))[:,::-1]-1023.5
    tree=cKDTree(lane)
    rows=defaultdict(list)
    for s in r.boroughs:
        a=np.deg2rad(float(s['yaw']))
        f=np.array([np.cos(a),np.sin(a)])
        p=np.array([float(s[k]) for k in 'xy'])
        axis=perp(f)
        rows[int(s['district'])].append((p@axis,p+9.94*f,axis))
    reports=[]
    for key,sets in sorted(rows.items()):
        used=[]
        x=sorted(sets,key=lambda t:t[0])
        for sign,(_,centre,along) in ((-1,x[0]),(1,x[-1])):
            d=along*sign
            base=centre+d*5.14
            # The existing road apron already reaches several arterials.
            points=base+np.arange(-8,7)[:,None]*d
            if np.max(field(depth,points))>2.56:
                reports.append([key,sign,'intersection',0.,*base,*base])
                continue
            options=tree.query_ball_point(base,97.)
            scored=[]
            for i in options:
                target=lane[i]
                delta=target-base
                k=np.linalg.norm(delta)
                reach=(delta@d)/max(.1,k)
                if k<5.1 or reach<.126:continue
                if used and np.linalg.norm(target-used[0])<23.:continue
                grade=abs(height(r.raw,np.asarray([base,target]))[0]-height(r.raw,np.asarray([base,target]))[1])
                if grade/max(k,1.)>.128:continue
                scored.append((k*(1.55-.57*reach)+grade*9.,i))
            done=False
            for _,i in sorted(scored)[:64]:
                end=lane[i]
                gap=np.linalg.norm(end-base)
                s=min(6.,gap*.26)
                if gap>20.:
                    via=[base,base+d*s,base+d*s+(end-base-d*s)*.64,end]
                else:via=[base,base+d*min(3.,gap*.268),end]
                ctr,t,_a=profile(via,1.)
                norm=perp(t)
                sample=np.vstack([ctr+norm*off for off in (-3.44,-1.75,0.,1.75,3.44)])
                if read(r.reserve,sample).sum()>14:continue
                if np.min(field(depth,ctr[-2:]))<1.12:continue
                if np.max(abs(np.gradient(np.unwrap(np.arctan2(t[:,1],t[:,0])),axis=0)))>.32:continue
                if build('警务街%02d%s'%(key,'西' if sign<0 else '东'),'service',via,3.19):
                    reports.append([key,sign,'drive',round(gap,2),*base,*end])
                    used.append(end)
                    done=True
                    break
            if not done:reports.append([key,sign,'pedestrian',0.,*base,*base])
    r.access=reports
    print('police streets ends',Counter(row[2] for row in reports),flush=True)

def save_crossings(r,out):
    with (out/'roadworks.tsv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow('name style metre width grade bank fill'.split())
        w.writerows(r.grade_log)
    with (out/'access.tsv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow('area end use length x y tx ty'.split())
        w.writerows(r.access)
    with (out/'sections.tsv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter='\t')
        w.writerow('name style x y nx ny width left crown right base base_left base_right distance'.split())
        for s in r.works:
            w.writerows([[s.name,s.family,*q] for q in s.rows])
    # Preserve legacy cost and relief files. Only these painted carriageway
    # pixels can be added to the local guidance surface at runtime.
    y,x=np.nonzero(r.extra)
    np.array(y*4096+x,'<i4').tofile(out/'deck.bin')
