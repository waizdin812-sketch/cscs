"""Site the next addresses around measured pedestrian frontage.

Persist the selected lots separately from their buildings. Adding an object
to a shop must not reseed the rest of its street or renumber a resident.
"""
from dataclasses import dataclass,asdict
from pathlib import Path
import json,math,random,sys
import cv2
import numpy as np
from districts import DIST
from neighbourhoods import QUARTERS
from streetplan import Block,RADIUS,SCALE,SIZE
from floorcheck import records

@dataclass
class Deed:
    key:int
    code:int
    person:int
    sign:int
    title:str
    skin:str
    plan:str
    width:float
    depth:float
    floors:int
    lean:int
    bias:int
    x:float=0.
    y:float=0.
    axis:int=0
    reach:float=0.
    lane:int=0
    garden:float=0.
    verge:float=0.
    raised:bool=False

@dataclass
class Lane:
    key:int
    number:int
    x:float
    y:float
    axis:int
    size:float
    length:float

@dataclass
class Curb:
    x:float
    y:float
    axis:int
    lo:float
    hi:float
    lane:int=0
    popularity:int=0
    @property
    def along(self):
        return ((1,0),(0,1),(-1,0),(0,-1))[self.axis]
    def point(self,u,b=0.):
        i,j=self.along
        return self.x+i*u-j*b,self.y+j*u+i*b
    def outline(self,lo,hi,cut,end):
        return np.array([self.point(u,b) for u,b in [(lo,cut),(hi,cut),(hi,end),(lo,end)]])

def integral(block,*,level=False):
    # Roads that cross a district cut their gravel shoulder up to a metre
    # below the pavement. Fronts on those shoulders receive a retaining
    # wall and filled garden. Do not flatten the drivable road or its slope.
    limit=-.073 if level else -1.094
    blocked=(block.z<limit)|(block.z>.073)|(block.land!=0)
    return cv2.integral(blocked.astype('u1'),sdepth=cv2.CV_32S)

def clear(a,c,lo,hi,cut,end):
    x,y=c.point(lo,cut)
    u,v=c.point(hi,end)
    l=np.floor((RADIUS+np.minimum(x,u))*SCALE).astype('i')
    r=np.ceil((RADIUS+np.maximum(x,u))*SCALE).astype('i')+1
    b=np.floor((RADIUS+np.minimum(y,v))*SCALE).astype('i')
    t=np.ceil((RADIUS+np.maximum(y,v))*SCALE).astype('i')+1
    valid=(l>=0)&(r<=SIZE)&(b>=0)&(t<=SIZE)
    l,r,b,t=[np.clip(i,0,SIZE) for i in (l,r,b,t)]
    return valid&((a[t,r]+a[b,l]-a[b,r]-a[t,l])==0)

def occupy(block,c,lo,hi,cut,end,kind):
    rect=c.outline(lo,hi,cut,end)
    block.draw(rect+block.origin[:2],kind)
    return np.rint((rect+RADIUS)*SCALE).astype('i')

def side_streets(zone,rng):
    k=zone.key
    rad=zone.radius+3.07
    main=[]
    for axis in range(4):
        c=Curb(0.,0.,axis,0.,0.)
        x,y=c.point(0.,rad)
        main.extend([Curb(x,y,axis,rad+1.7,116.4),Curb(x,y,axis,-116.4,-rad-1.7)])
    spec=QUARTERS[k]
    dense=spec.numbers>=10
    broad=spec.gardens=='freight'
    target=4 if spec.numbers>=13 else 3 if dense else 2 if spec.numbers>=7 else 1 if spec.numbers>=4 or k in (47,57,63) else 0
    streets=[]
    face=list(range(4))
    rng.shuffle(face)
    for j in range(4):
        if len(streets)>=target:break
        table=integral(zone)
        axis=face[j]
        edges=main[axis*2:axis*2+2]
        rng.shuffle(edges)
        width=7.25 if broad and j==0 else (6.1 if dense else (3.72 if spec.numbers<7 else 4.65))
        half=width*.5
        for c in edges:
            centres=np.arange(max(c.lo+12,-94.),min(c.hi-12.,94.),1.)
            centres=centres[(abs(centres)>42)&(abs(centres)<89)]
            dist=rng.choice((61.,68.5,73.,80.)) if not dense else rng.choice((78.5,82.,87.25,94.))
            while dist>=36.:
                possible=clear(table,c,centres-half-.891,centres+half+.891,.8,dist+3.43)
                possible&=np.abs(centres[:,None]-np.array([20.,68.,100.])).min(1)>half+.746
                if possible.any():break
                dist-=9.5
            if dist<36.:continue
            u=float(rng.choice(centres[possible]))
            idx=len(streets)+1
            x,y=c.point(u)
            streets.append(Lane(k,idx,x,y,axis,width,dist))
            occupy(zone,c,u-half-.46,u+half+.46,.555,dist+1.34,11)
            # x-axis on the curb always points to the viewer's right.
            # For the positive side of an alley it points back to the junction.
            for sign in (-1,1):
                sx,sy=c.point(u+sign*half)
                minimum=9.45 if dense else 8.5
                lo,hi=((-dist+.3,-minimum) if sign==1 else (minimum,dist-.3))
                main.append(Curb(sx,sy,(axis-sign)%4,lo,hi,idx))
            break
    return main,streets

# Structural spans are selected for the craft; a truck bay is not a cafe.
SPANS={
    'bake':(16.38,17.7),'post':(15.62,17.5),'climb':(18.36,17.9),
    'noodle':(18.43,19.81),'preserve':(13.63,14.72),'tea':(17.85,16.9),
    'tool':(19.77,18.28),'grill':(18.46,20.1),'camera':(14.83,16.75),
    'coffee':(15.94,17.36),'salvage':(19.94,18.17),'book':(18.87,20.43),
    'provision':(15.57,14.44),'soup':(16.24,17.43),'dairy':(17.36,18.73),
    'sew':(15.29,16.61),'seed':(18.31,18.75),'cellar':(17.27,20.32),
    'scale':(15.42,15.2),'pharma':(16.77,16.41),'floral':(16.42,18.31),
    'basket':(14.16,15.98),'fresh':(22.45,21.47),'design':(22.92,21.72),
    'toy':(23.21,21.98),'record':(15.13,16.72),'kiln':(18.53,18.87),
    'tyre':(21.32,17.79),'fish':(17.91,14.81),'pearl':(15.85,17.6),
    'tackle':(14.32,16.14),'sail':(21.52,18.17),'dive':(17.64,16.48),
    'smoke':(16.83,15.41),
}
HOME={
    'glen':[(9.11,9.7),(10.75,8.94),(9.88,11.53),(11.5,9.66)],
    'mill':[(12.76,15.24),(13.12,16.66),(13.5,14.67),(13.54,16.38)],
    'farm':[(16.65,15.16),(15.38,17.37),(16.98,16.11)],
    'yard':[(12.77,17.62),(14.13,16.18),(13.69,19.14)],
    'pine':[(15.15,16.5),(14.66,17.24),(15.28,15.37),(16.45,18.47)],
    'loft':[(12.61,18.02),(13.62,17.48),(13.12,15.16)],
    'studio':[(15.32,16.47),(15.85,18.62),(16.38,17.67),(16.63,19.29)],
    'terrace':[(17.04,18.62),(17.68,17.52),(18.35,19.02),(16.86,16.99)],
    'pair':[(21.94,16.33),(20.64,17.38),(23.18,18.52),(22.41,19.18)],
    'lantern':[(19.25,20.16),(21.74,18.19),(20.7,20.52)],
}

def deeds(k,claimed,signs,rng):
    ward=DIST[k];plan=QUARTERS[k]
    free=[k*100+x for x in (30,50,*range(51,100),*range(31,40)) if k*100+x not in claimed]
    assert len(free)>=plan.numbers+2
    deeds=[]
    for i in range(2+plan.numbers):
        code=free[i]
        lean=-1 if rng.random()<.5 else 1
        tone=rng.randrange(20363)
        if i<2:
            offer=[plan.main,plan.other][i]
            name=offer.title;skin=offer.jacket;style=offer.craft;levels=offer.levels
            w,d=SPANS[style]
            if levels>1:w=max(14.51,w);d=max(15.21,d)
            sign=150+50*i+(k-15)
            assert sign not in signs,(k,sign)
        else:
            name=ward.street+' '+str((i-2)*2+3+((13*k)%55))+'号'
            skin,style,levels=plan.homes[(i-2)%len(plan.homes)]
            if i-2>=len(plan.homes):levels=max(1,levels-rng.choice((1,1,2)))
            if style in ('lantern','pair','studio','terrace'):levels=max(2,levels)
            w,d=rng.choice(HOME[style])
            if style=='yard':name=ward.name+('修配院' if i%2 else '转运库')+str(i-1)+'号'
            sign=-1
        deeds.append(Deed(k,code,i,sign,name,skin,style,w,d,levels,lean,tone))
    return deeds

def fit(plan,roads,block,rng,flex=False):
    spec=QUARTERS[plan.key]
    urban=spec.numbers>=10
    farm=spec.gardens in ('grain','field','fruit','woodlot')
    commercial=plan.person<2
    tall=plan.floors>=4
    loading=plan.plan in ('tyre','yard','tool','sail','salvage')
    # Leave a shared gutter between neighbouring eaves. Reserve the rear
    # access BEFORE fitting the next house, including any wall or washline.
    outer=1.32 if urban else rng.choice((1.62,1.94,2.26,2.66))
    if plan.skin in ('palapa','pine','shell','lodge','hut'):outer=max(1.92,outer)
    if tall:outer=max(1.81,outer)
    if flex:outer=1.55
    edge=plan.width*.5+outer
    back=2.5 if commercial else rng.choice((2.7,4.4,6.9) if not farm else (6.,8.,12.))
    if flex:back=1.8
    depth=plan.depth+back
    if loading:ideal=10.3 if plan.plan in ('tyre','yard') else 7.5
    elif commercial:ideal=5.7 if urban else 6.9
    elif farm:ideal=13.1
    elif spec.gardens=='garden':ideal=10.3
    else:ideal=6.7 if urban else 9.53
    table=integral(block)
    # Cluster businesses along alternate approaches in each settlement.
    prefect=plan.key
    focus=((prefect*7+prefect//3)%4)
    bias=rng.random()
    if bias<.45:focus=(focus+(plan.person//3))%4
    choices=[]
    for road in roads:
        v=ideal if not road.lane else (6. if loading else 4.81)
        v=round(v+rng.uniform(-.54,1.25),2)
        values=(v,max(4.72,v-2.87),5.31) if flex else (v,)
        u=np.arange(road.lo+edge+.04,road.hi-edge-.04,.77)
        if len(u)==0:continue
        desire=rng.uniform(28.,67.) if commercial else rng.uniform(34.,107.)
        for s in values:
            mask=clear(table,road,u-edge,u+edge,.94 if road.lane else .841,s+depth)
            options=u[mask]
            if not len(options):continue
            if not road.lane:
                # A lamp at every long approach. Never aim a front gate at it.
                lamps=np.array((20.,68.,100.))
                options=options[np.abs(options[:,None]-lamps).min(axis=1)>2.661]
                if not len(options):continue
            pref=(7.5 if road.axis==focus else 0.)+rng.random()*6.
            if road.lane:
                pref+=(-56. if plan.person==0 else -22. if commercial or tall else
                       11. if plan.plan in ('yard','glen','mill','farm','studio') or plan.person%3==1 else -3.)
            elif urban and tall:pref+=6.
            # Revolve the leading front through the streets. Fill in a second
            # unit before opening a new court in settlements of fewer homes.
            pref+=road.popularity*(2.25 if not urban else -2.4)
            ranks=abs(abs(options)-desire)
            q=int(np.argmin(ranks))
            choices.append((pref-ranks[q]*.185-abs(s-v),road,float(options[q]),s))
    if not choices:
        if flex:raise ValueError(('no site',plan))
        return fit(plan,roads,block,rng,True)
    _,street,u,s=max(choices,key=lambda item:item[0])
    street.popularity+=1
    plan.x,plan.y=[round(n,4) for n in street.point(u,s)]
    plan.axis=street.axis;plan.lane=street.lane;plan.reach=round(s,4)
    plan.garden=back;plan.verge=outer
    plan.raised=not bool(clear(integral(block,level=True),street,u-edge,u+edge,.94,s+depth))
    occupy(block,street,u-edge,u+edge,.61,s+depth,4)
    occupy(block,street,u-plan.width*.5,u+plan.width*.5,s,s+plan.depth,
           10 if commercial else 12 if tall else 14)
    occupy(block,street,u-1.23,u+1.23,.37,s,13)
    block.nearby[plan.code]=block.origin[:2]+[plan.x,plan.y]
    return plan

def survey(site,paths,out,proof):
    out.mkdir(parents=True,exist_ok=True)
    proof.mkdir(parents=True,exist_ok=True)
    claimed={int(r[1]) for pack,r in records(paths,'Blocks') if r[0]=='site'}
    signs={int(r[0]) for pack,r in records(paths,'Signs')}
    numbers=levels=commerce=allroads=0
    sheets=[]
    with (proof/'fronts.tsv').open('w') as record,(proof/'gaps.tsv').open('w') as notes:
        for k,spec in QUARTERS.items():
            block=Block.open(site,k)
            print('height',k,'percentiles',np.round(np.percentile(block.z[block.land==0],[0.,1.,5.,80.,99.]),3))
            rng=random.Random(k*31271+77199)
            frontages,alley=side_streets(block,rng)
            order=deeds(k,claimed,signs,rng)
            sizes=[]
            for plan in sorted(order,key=lambda v:(v.person>=2,v.person if v.person<2 else -v.width*v.depth)):
                try:fit(plan,frontages,block,rng)
                except ValueError:
                    print(k,plan.code,plan.title,plan.plan,file=notes,sep='\t')
                    continue
                sizes.append(plan)
            sizes.sort(key=lambda v:v.person)
            for a in sizes:
                print(*asdict(a).values(),file=record,sep='\t')
            levels+=sum(a.floors for a in sizes)
            numbers+=len(sizes)
            commerce+=sum(a.person<2 for a in sizes)
            allroads+=len(alley)
            combined=dict(lots=list(map(asdict,sizes)),streets=list(map(asdict,alley)))
            (out/f'w{k}.json').write_text(json.dumps(combined,ensure_ascii=False,indent=1))
            cv2.imwrite(str(out/f'plot{k}.png'),block.image())
            block.store(out)
            tile=block.image()
            sheets.append(cv2.resize(tile,(480,480),interpolation=cv2.INTER_AREA))
            if k in (15,16,19,24,26,31,32,37,43,55):cv2.imwrite(str(proof/f'plot{k}.png'),tile)
            print(k,spec.skyline,len(sizes),'of',len(order),'clear',round(block.active().sum()/SCALE**2),'streets',len(alley))
    for i in range(0,len(sheets),6):
        group=sheets[i:i+6]
        group.extend([np.zeros_like(sheets[0])]*(6-len(group)))
        c=np.vstack([np.hstack(group[:3]),np.hstack(group[3:])])
        cv2.imwrite(str(proof/f'wards{i//6}.png'),c)
    print('buildings',numbers,'shops',commerce,'floors',levels,'lanes',allroads)
    assert commerce==100
    assert numbers==sum(2+q.numbers for q in QUARTERS.values())

def loadplan(site,k):
    data=json.loads((Path(site)/f'w{k}.json').read_text())
    return [Deed(**v) for v in data['lots']],[Lane(**v) for v in data['streets']]

if __name__=='__main__':
    survey(Path(sys.argv[1]),list(map(Path,sys.argv[4:])),Path(sys.argv[2]),Path(sys.argv[3]))
