"""Infill the long gaps between occupied squares, from installed road chainage.

One turnout serves the buildings in a small court. Choose a low earthwork
site, grade it on the actual 4 m landscape, and carry the roadway camber
through the first few metres. All distances are metres, directions radians.
"""
import math,sys,csv,json
from pathlib import Path
from dataclasses import dataclass,asdict
from collections import defaultdict,Counter

import numpy as np
import cv2
from scipy.spatial import cKDTree
from roadbook import Survey,read_rows,open_verge,footprints,longest,spans
from clearings import gardens
from land import EDGE,PITCH,ORIGIN,pixel
from districts import DIST
from routes import HAMLETS,DOCKS

# Clear width and depth behind the apron centre. A back lane or secondary
# yard has its own reservation. These are exteriors, not building templates.
TYPES={
    'hut':(14.,15.),'fold':(21.,20.),'edge':(31.,19.),
    'pair':(39.,24.),'high':(34.,27.),'barn':(40.,34.),
    'spur':(48.,23.),'fish':(52.,28.),'works':(56.,37.),
    'court':(59.,34.),'field':(66.,45.),'avenue':(74.,38.),
    'block':(86.,46.),'lodge':(44.,31.),'market':(52.,39.),
    'ledge':(16.,12.),'gallery':(28.,15.),'shelf':(44.,16.)
}
# An urban approach has ribbons of shops and service yards. Leave larger
# intervals on the upland tracks, and clear views on the outside of bends.
CHARACTER={
 'snow':(130.,['lodge','edge','fold','hut','pair','barn','high','spur']),
 'farm':(111.,['field','barn','fold','market','spur','pair','court','fish','edge']),
 'built':(72.,['avenue','block','high','court','pair','market','spur','fish']),
 'port':(85.,['works','block','market','barn','avenue','court','high','spur']),
 'sand':(115.,['pair','fish','edge','market','hut','high','court','lodge','spur']),
 'small':(129.,['fold','hut','fish','spur','pair','lodge','edge']),
 'strand':(134.,['hut','fold','edge','pair','fish']),
 'track':(158.,['hut','fold','edge']),
}
CITY={'31_32','32_33','33_34','31_35','35_36','36_32','32_40','40_34','viaduct'}
WHARF={'36_37','37_33','31_38','38_39','34_39','40_39','grit','ice','arches','repair'}
FISH={'41_42','41_44','44_43','42_43','42_45','43_45','43_46','46_44','45_47','46_47',
      '42_48','48_49','50_51','48_51','baygate','52_53','52_55','oyster','basalt'}
def character(road):
    if road.kind=='trail':return 'track'
    if road.name in CITY:return 'built'
    if road.name in WHARF:return 'port'
    if road.kind in ('span','spur','pier'):return 'small'
    if road.coast=='N':return 'snow'
    if road.coast=='W':return 'farm'
    if road.coast=='E':return 'port'
    return 'sand' if road.name in FISH else 'strand'

@dataclass
class Site:
    link:str
    chain:float
    side:int
    ward:int
    use:str
    start:float
    pad:float
    x:float
    y:float
    z:float
    yaw:float
    edge:float
    relief:float
    fitness:float
    serial:int=0
    @property
    def size(self):return TYPES[self.use]
    @property
    def axes(self):
        u,v=math.cos(self.yaw),math.sin(self.yaw)
        return np.array([[u,v],[-v,u]])
    def xy(self,x,y):
        return np.asarray([x,y])@self.axes+[self.x,self.y]
    def corners(self,pad=0.):
        w,d=self.size
        return np.array([self.xy(x,y) for x,y in ((-w*.5-pad,self.start-pad),(w*.5+pad,self.start-pad),
                        (w*.5+pad,self.start+d+pad),(-w*.5-pad,self.start+d+pad))])
    @property
    def centre(self):return self.xy(0.,self.start+self.size[1]*.5)
    @property
    def slug(self):return self.link+'_'+str(self.serial)
    @property
    def elevated(self):return self.use in ('ledge','gallery','shelf')
    @property
    def lane(self):return 1.235 if self.link=='whaletip' else (2.37 if self.elevated or self.use in ('hut','fold') else 3.563)
    @property
    def doorbase(self):return self.pad+.077

def read_sites(f):
    return [Site(**r) for r in json.loads(f.read_text())]

def reserve(info):
    # Only land outside the old 4 km survey may change. Guard every prior
    # plot (including service entrances), sight line at the runway, named
    # feature, orchard, drive, original walk and turn at the branch roads.
    b=(~info.active|(info.lots!=255)|(info.raw[:,:,2]==0)).astype('u1')
    def disc(xy,r):
        cv2.circle(b,tuple(pixel(xy)),math.ceil(r/4.),1,-1)
    for _,x,y,z in HAMLETS.values():disc((x,y),54.)
    for x,y,*_ in DOCKS.values():disc((x,y),52.)
    for row in read_rows(info.world/'Directory.tsv'):
        if row[0]=='site':disc(tuple(map(float,row[5:7])),12.)
        if row[0]=='step':disc(tuple(map(float,row[2:4])),12.)
    for row in read_rows(info.world/'Promenade.tsv'):
        disc(tuple(map(float,row[4:6])),4.)
    for _,x,y,*_ in gardens(info.world):disc((x,y),2.)
    from northarc import AXIS,ORIGIN as O
    c,s=math.cos(AXIS),math.sin(AXIS)
    q=np.array([[-1698.,-211.],[1698.,-211.],[1698.,331.],[-1698.,331.]])@np.array([[c,s],[-s,c]])+O[:2]
    cv2.fillConvexPoly(b,pixel(q),1)
    # Keep the surveyed centre of each district clear of feeders from
    # outside it. A separate town plan governs these existing entries.
    for w in DIST.values():
        x,y=w.point[:2]
        cv2.rectangle(b,tuple(pixel([x-123,y-123])),tuple(pixel([x+123,y+123])),1,-1)
    return b

def road_margin(info):
    # Signed distance to the OUTER kerb, including the taper of the
    # arterial. All points which might support a deck triangle are locked.
    a=np.full((EDGE,EDGE),512.,'f')
    for r in info.links.values():
        for k in range(0,len(r.coords),30):
            p=r.coords[k:k+31,:2]
            if len(p)<2:continue
            i,j=np.maximum(0,pixel(p.min(0)-78))
            endx,endy=np.minimum(EDGE,pixel(p.max(0)+82))
            u,v=np.meshgrid(np.arange(i,endx),np.arange(j,endy))
            xy=np.stack((u*4+ORIGIN,v*4+ORIGIN),axis=2)
            v0=r.s[k]
            v1=r.s[min(len(r.s)-1,k+30)]
            probe=r.at(np.linspace(v0,v1,math.ceil(v1-v0)+1))
            gaps=cKDTree(probe[:,:2]).query(xy)[0]-r.edge-.115
            np.minimum(a[j:endy,i:endx],gaps,out=a[j:endy,i:endx])
    return a

def region(site,pad=14.):
    c=site.corners(pad)
    lo=np.minimum(c.min(0),site.xy(0.,site.edge)-9.)
    hi=np.maximum(c.max(0),site.xy(0.,site.edge)+9.)
    i,j=np.maximum(0,pixel(lo-3))
    endx,endy=np.minimum(EDGE,pixel(hi+7))
    v,u=np.mgrid[j:endy,i:endx]
    xy=np.stack((u*PITCH+ORIGIN-site.x,v*PITCH+ORIGIN-site.y),axis=2)@site.axes.T
    return np.s_[j:endy,i:endx],xy[:,:,0],xy[:,:,1]

def coarse(info,road,obstacles,margin):
    # Anchor between markers. The marker pitch is 36 m and lamps are
    # placed at 48 m intervals, measured on the road's exact polyline.
    name=road.name
    if road.kind in ('tube','s8') or name=='falcon':return []
    chain=np.arange(21.,road.run-19.,6.)
    if road.kind!='trail':
        mask=np.abs((chain+18.)%36.-18.)>6.
        if road.coast=='E' or road.kind in ('bridge','pier'):mask&=np.abs((chain+24.)%48.-24.)>6.
        chain=chain[mask]
    if not len(chain):return []
    centre=road.at(chain)
    flank=road.cross(chain)
    active=open_verge(info,road,chain)
    corner=np.sum(road.cross(chain+7)*road.cross(chain-7),axis=1)
    asphalt=(centre[:,2]-info.ground(centre)<1.123)&(centre[:,2]>.84)
    # Some narrow embankments have a rail just beyond the attach point.
    for ds in (-9.,-3.,3.):
        side=road.at(chain+ds)
        asphalt&=(side[:,2]-info.ground(side)<1.111)
    safe=asphalt&(corner>.954)
    group=character(road)
    best=[]
    for direction,sign in enumerate((-1,1)):
        use=active[:,direction]&safe
        if not use.any():continue
        axis=flank[use]*sign
        anchor=centre[use]
        at=chain[use]
        def samples(x,y):
            a,b=axis[:,0,None],axis[:,1,None]
            xy=anchor[:,None,:2]+np.stack((x*b+y*a,-x*a+y*b),axis=-1)
            u,v=np.moveaxis(pixel(xy),-1,0)
            return v,u
        y=road.edge+np.arange(.85,18.,2.86)
        entry=samples(0.,y)
        exit_ok=~obstacles[entry].any(1)
        entry_height=info.h[entry]-anchor[:,2,None]
        exit_ok&=(np.max(np.abs(entry_height[:,:5]),axis=1)<6.56)
        sizes=set(CHARACTER[group][1])|{'fold','hut','edge','ledge','gallery','shelf'}
        if group=='port':sizes|={'pair'}
        for kind in sorted(sizes):
            w,d=TYPES[kind]
            # A curved highway recedes sharply at the ends of a building.
            # Let a large yard set back behind the road. Never grade the
            # carriageway in order to rescue an unsuitable building plot.
            run=np.abs(np.sin(at*.1913+sign*2.81+w*.781))
            deck=kind in ('ledge','gallery','shelf')
            apron=road.edge+11.595+run*(.876 if deck else 3.352)+.063*(w-20.)
            x,y=np.meshgrid(np.linspace(-w*.5-3.91,w*.5+3.91,math.ceil(w/3)+4),
                            np.linspace(-3.91,d+3.91,math.ceil(d/3)+4))
            ij=samples(x.ravel(),apron[:,None]+y.ravel())
            open_ground=~obstacles[ij].any(1)
            roadgap=margin[ij].min(1)
            keep=exit_ok&open_ground&(roadgap>5.29)
            if not keep.any():continue
            h=info.h[ij]
            rise=anchor[:,2]
            max_climb=(apron-road.edge-1.62)*.112
            z=np.clip(np.median(h,axis=1)+.074,rise-max_climb,rise+max_climb)
            z=np.round(z*50.)*.02
            highest=h.max(1)
            lowest=h.min(1)
            diff=np.abs(h-z[:,None])
            spread=np.sqrt(np.square(diff).mean(1))
            delta=highest-lowest
            keep&=(z>1.03)&(lowest>.556)
            if deck:
                # Cut only the uphill abutment. On the low side build
                # tied trestles down to rock, leaving the bank intact.
                keep&=(highest-z<11.57)&(z-lowest<21.9)&(spread<12.968)&(delta<24.346)
                keep&=(spread>2.673)|(delta>8.374)
            else:
                keep&=(highest-z<8.78)&(z-lowest<7.38)&(spread<4.457)&(delta<12.51)
            # Use the fallback scales only if the brief does not fit.
            for i in np.flatnonzero(keep):
                px,py,pz=anchor[i]
                a,b=axis[i]
                k=int(info.ward[tuple(pixel([px,py]+axis[i]*(apron[i]+d*.413))[::-1])])
                if k not in DIST or k==65:continue
                build=kind in CHARACTER[group][1]
                fitness=1.796*(not build)+(.379 if deck else .489)*spread[i]+.231*abs(rise[i]-z[i])-.081*min(10.,roadgap[i])
                best.append(Site(name,float(at[i]),sign,k,kind,float(apron[i]),float(z[i]),
                         float(px),float(py),float(pz),math.atan2(-a,b),road.edge,float(delta[i]),float(fitness)))
    return best

def controls(site,x,y):
    w,d=site.size
    r=np.hypot(np.maximum(0.,abs(x)-.5*w),np.maximum(0.,np.maximum(site.start-y,y-site.start-d)))
    entry=np.hypot(np.maximum(0.,abs(x)-site.lane-.837),np.maximum(0.,np.maximum(site.edge-y,y-site.start)))
    return r,entry

def clear(site,info,protection,margin):
    cut,x,y=region(site)
    r,e=controls(site,x,y)
    garden=(r<5.647)
    drive=(e<3.973)&(y>=site.edge-1.36)
    if np.any((protection[cut]>0)&(garden|drive)):return False
    if np.any((margin[cut]<5.779)&garden):return False
    earthwork=info.h[cut]-site.pad
    if np.any(((earthwork>(12.3 if site.elevated else 9.2))|
               (earthwork<(-22.3 if site.elevated else -7.9)))&garden):return False
    if np.any((info.road[cut]>0)&garden):return False
    # The first eight metres on either side of the driveway are enough
    # room for a vehicle to turn without clipping a neighbouring approach.
    return True

def reserve_site(site,protected):
    cut,x,y=region(site)
    r,e=controls(site,x,y)
    protected[cut][(r<10.923)|(e<6.421)]=2

def select(info,protected,margin,candidates,floors,progress):
    rng=np.random.default_rng(183014)
    buildings=cKDTree(footprints(floors))
    chosen=[]
    summary=[]
    for key,road in info.links.items():
        step,types=CHARACTER[character(road)]
        s=np.arange(0.,road.run,1.)
        centre=road.at(s)
        active=open_verge(info,road,s).any(1)
        old=buildings.query(centre[:,:2])[0]
        pending=candidates[key]
        if not pending:
            summary.append((key,character(road),0,0,0,longest((old>90.)&active),longest((old>90.)&active)))
            continue
        used=[]
        received=[]
        # Fill the weakest part of the frontage first. The utility of
        # another stop falls off once both neighbours are within a glance.
        chain=np.array([t.chain for t in pending])
        radius=np.array([t.size[0]*.46 for t in pending])
        quality=np.array([t.fitness for t in pending])
        can=np.ones(len(pending),bool)
        pos=chain.astype(int)
        distance=old.copy()
        for t in chosen:
            if np.min(np.linalg.norm(t.centre-centre[:,:2],axis=1))<147:
                distance=np.minimum(distance,np.linalg.norm(centre[:,:2]-t.centre,axis=1))
        value=rng.uniform(0.,.87,len(pending))
        level=np.array([TYPES[t.use][0] for t in pending])
        gap=step*.473+(1.-np.sin(chain*.0791+len(chosen)))*step*.081
        preferred=np.array([t.use in types for t in pending])
        while np.any(can):
            # At each pass try a distinct type, with an alternating mix
            # of modest stops, larger yards, and flanking dwellings.
            want=rng.choice(types)
            match=np.array([t.use==want for t in pending])
            back=np.array([t.use in used[-2:] for t in pending])
            score=np.minimum(distance[pos]/step,3.91)*3.58+value-.527*quality+.048*level+1.83*match-2.61*back
            score+=1.13*preferred
            if received:
                sep=np.abs(chain-received[-1].chain)
                same=np.array([t.side==received[-1].side for t in pending])
                score-=.679*same*(sep<step*1.5)
            score[~can]=-1.e4
            taken=False
            for idx in np.argsort(-score):
                if not can[idx]:break
                p=pending[idx]
                if clear(p,info,protected,margin):
                    reserve_site(p,protected)
                    chosen.append(p);received.append(p);used.append(p.use)
                    edges=np.maximum(.0,np.abs(s-p.chain)-p.size[0]*.445)
                    distance=np.minimum(distance,np.hypot(edges,p.start+6.5))
                    same=np.array([t.side==p.side for t in pending])
                    can&=np.abs(chain-p.chain)>np.maximum(gap,(radius+p.size[0]*.457+9.)*same)
                    taken=True
                    break
                can[idx]=False
            if not taken:break
            can&=distance[pos]>(gap-18.)
        for j,t in enumerate(sorted(received,key=lambda p:p.chain)):t.serial=j+1
        summary.append((key,character(road),len(received),len(pending),round(sum(t.size[0] for t in received)),
                        longest((old>90.)&active),longest((distance>90.)&active)))
        print(*summary[-1],file=progress,sep='\t',flush=True)
    return chosen,summary

def plan(src,fields,floors,out):
    cv2.setNumThreads(2)
    info=Survey(src,fields)
    guard=reserve(info)
    margin=road_margin(info)
    print('reserved',int(guard.sum()),'road',int(np.sum(margin<=0)),flush=True)
    subs={k:coarse(info,r,guard,margin) for k,r in info.links.items()}
    print('candidates',sum(map(len,subs.values())),flush=True)
    with (out/'sites.tsv').open('w') as f:
        chosen,report=select(info,guard.copy(),margin,subs,floors,f)
    rec=sorted(chosen,key=lambda t:(list(info.links).index(t.link),t.serial))
    with (out/'by_road.tsv').open('w') as stream:
        for row in report:print(*row,sep='\t',file=stream)
    (out/'turnouts.json').write_text(json.dumps([asdict(t) for t in rec],indent=1))
    print('total',len(chosen),Counter(t.use for t in chosen),flush=True)
    print('remaining',sorted(report,key=lambda r:-r[-1])[:12])
    with (out/'picked.tsv').open('w') as stream:
        for t in rec:
            print(t.link,t.serial,t.ward,t.use,t.chain,t.side,*np.round([t.x,t.y,t.z,t.pad,t.start,t.yaw,t.relief],3),sep='\t',file=stream)

if __name__=='__main__':plan(*map(Path,sys.argv[1:]))

