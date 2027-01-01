"""Furnish the actual spaces left by the houses at inter-district lay-bys.

No interior, parked car, wall or piece of stock can be selected before the
approach, front stair, return aisle, gallery and door landings are reserved.
Projected mesh bounds drive the solve, with a different work programme on
each route. The results sit on roadfront's exact slab datum.
"""
from collections import Counter,defaultdict,deque
from functools import lru_cache
from pathlib import Path
import math,random,sys,time
import cv2
import numpy as np

from forms import Shape,pi,frame,CREAM,MIST,WHITE,DARK,GREY,srgb,BRONZE
from gardens import Nursery
from parcels import Plans
from gatepost import sign,plaque,walkway
from roadfront import stats,numbers
from caravan import lots
from verges import parcel_frame,app_width
from postmarks import assign,DEPARTMENTS,HOME
from backlots import furnish,bounds
from yardcraft import planting
from roadmotors import parked,TYPES

# Each trade supplies a run of equipment. A shared yard can host the
# practices of two or three trades, or let the garden claim the remainder.
WORK={
 'nets':'fish hire chart loom stock canoe landing','boats':'canoe hire landing mill mast',
 'timber':'mill logs alpine picnic salt','tanks':'tower pipe cargo bed','grain':'silos tower crates barrow glass',
 'garden':'glass orchard trees flower bed barrow','packer':'barrow cargo crates orchard',
 'forge':'metal pipe tyre cargo crates','cargo':'cargo crates coach pipe chart','radio':'tower chart alpine seat',
 'watch':'chart alpine pot seat mast','store':'crates cargo pipe news','music':'coach news cafe pot',
 'office':'trees news seat coach orchard','archive':'chart seat news trees pot','artist':'cafe loom stock bed picnic',
 'sleep':'loom seat mail bed logs','family':'orchard trees mail picnic seat','home':'picnic loom trees seat mail',
 'villa':'orchard cafe pot trees','loft':'coach seat news orchard pot','cottage':'loom picnic mail pot logs'
}
SERVICE={
 'coffee':'cafe cafe seat pot news','baker':'cafe picnic orchard barrow','cook':'barrow cafe picnic bed',
 'grill':'picnic cafe seat pot logs','book':'news seat chart trees','climb':'alpine chart salt seat',
 'aid':'seat coach chart trees pot','plant':'glass orchard flower bed','milk':'barrow glass crates',
 'fresh':'barrow orchard flower glass crates','fish':'fish barrow landing canoe','grocer':'barrow crates news',
 'studio':'cafe chart trees stock','loom':'loom stock seat bed','basket':'stock picnic loom barrow',
 'iron':'metal mill pipe crates','parts':'metal tyre pipe crates','wheel':'metal tyre pipe',
 'camera':'chart seat news trees','toy':'coach news seat pot','jewel':'news trees pot seat',
 'music':'cafe news seat coach','kiln':'barrow pot seat trees','tackle':'hire fish chart landing',
 'boat':'canoe hire landing metal','dive':'hire landing pipe seat','post':'mail news crates cargo'
}
# Each property has one dominant activity. Large yards can repeat a
# work station for a full row of produce or a repair line, never the
# whole catalogue. Small sites inherit the same vocabulary on foot.
PROGRAMMES={
    # local use: anchor forms, supporting equipment, boundary and seating
    'forestry':('woodpile mill tower','logs woodpile mill crates picnic','logs salt seat bed mast'),
    'ascent':('alpine tower arbor','chart picnic logs salt seat','logs bed salt pot mast'),
    'emergency':('coach alpine arbor','chart trees news seat','mail seat pot bed mast'),
    'dispatch':('coach arbor orchard','crates news chart trees','mail seat pot bed mast'),
    'dining':('arbor cafe orchard','cafe picnic trees cafe','pot seat news flower picnic'),
    'reading':('artpool arbor orchard coach','chart news trees seat cafe','pot flower seat news bed'),
    'garden':('vines glass fruit arbor','fruit glass vines flower trees','bed pot flower mail orchard'),
    'farming':('silos vines tower fruit','crates fruit barrow vines glass','flower crates seat bed pot'),
    'produce':('vines fruit arbor','barrow crates fruit orchard barrow','flower pot picnic bed'),
    'dairy':('silos tower arbor','barrow tower crates lift','bed mail trees seat pipe'),
    'orchard':('fruit arbor vines','fruit crates barrow orchard','flower trees pot picnic'),
    'seedlings':('glass vines arbor','flower glass vines trees','bed flower trees seat'),
    'quayside':('landing canoe arbor','fish canoe hire chart loom','mast stock seat mail pot'),
    'sailcloth':('loom arbor landing','stock loom chart canoe seat','bed stock pot mail seat'),
    'haulage':('cargo lift tower','lift crates cargo pipe','tyre pipe crates mast news'),
    'repairs':('metal lift mill','tyre crates metal pipe','tyre mast seat news pipe'),
    'water':('tower arbor glass','pipe chart trees crates','pipe mast mail bed seat'),
    'pastime':('artpool arbor coach orchard','cafe picnic news trees seat','flower seat pot bed mast'),
    'terrace':('arbor fruit orchard','trees picnic orchard loom','pot bed mail seat flower'),
}
TRADES={
    'ascent':'climb watch radio','emergency':'aid','dining':'coffee cook baker grill',
    'forestry':'timber','reading':'book camera archive office','produce':'grocer fresh','dairy':'milk','dispatch':'post',
    'garden':'garden plant','farming':'grain packer','quayside':'boats boat fish dive hire tackle nets',
    'sailcloth':'basket loom','haulage':'cargo store','repairs':'wheel parts forge iron',
    'water':'tanks','pastime':'artist music studio toy jewel kiln','terrace':'villa loft cottage home family sleep'
}
PROGRAMME_OF={tag:key for key,terms in TRADES.items() for tag in terms.split()}
assert all(x[2] in PROGRAMME_OF for x in DEPARTMENTS.values())
assert set(WORK)<=set(PROGRAMME_OF)
ORCHARD={'orchard','pot','trees','glass','bed'}
SIGNAL={'mast','news','mail'}
QUAY={'canoe','hire','fish','landing'}
HEAVY={'tower','glass','silos','mill','coach','metal','woodpile','lift','fruit','vines',
       'cargo','orchard','trees','artpool','arbor'}
LANDMARKS=HEAVY|{'alpine','landing','canoe','loom'}
REPEAT={'pot','bed','trees','crates','seat','cafe','picnic','barrow','cargo','orchard','flower','logs','fish'}
def suits(tag,plot):
    if plot.lot.elevated and tag in HEAVY:return False
    if tag in QUAY:return plot.coast=='S' or plot.ward in (23,29,30,31,37,38,39,40) or plot.ward>=56
    if tag in ('logs','mill','woodpile','salt','alpine'):
        return plot.coast=='N' or tag in ('mill','logs','woodpile') and plot.coast=='W'
    if tag in ('silos','vines','glass','fruit'):
        return (plot.coast=='W' or tag=='glass' and plot.coast=='E' or
                tag in ('fruit','vines') and plot.ward in (41,43,45,48,51,52,55))
    if tag=='artpool':return plot.ward in (31,32,33,34,35,36,40,41,44,52)
    if tag=='coach':return plot.coast=='E'
    if tag=='loom':return plot.coast!='N'
    if tag in ('cafe','arbor'):return plot.ward not in (18,19,21,22)
    if tag=='cargo':return plot.coast in 'ES'
    return True

def commission(plot,rng,history):
    briefs=[]
    for h in plot.doors:
        role=DEPARTMENTS[h.job][2] if h.sign else h.job
        use=PROGRAMME_OF[role]
        # Let the forecourt belong to a shop or an actual workshop first.
        score=(4. if h.sign else 2.5 if h.job not in HOME else 1.25)
        if use in history:score*=.39
        if use=='quayside' and not suits('landing',plot):
            use='sailcloth' if plot.coast!='N' else 'ascent'
        if plot.lot.use=='field' and use in ('farming','garden','produce'):score*=2.5
        briefs.append((score*rng.uniform(.68,1.48),use,role,h))
    _,scene,role,owner=max(briefs,key=lambda t:t[0])
    if scene=='terrace' and rng.random()<.331:
        # A family garden can be an orchard or a shaded reading court.
        scene=rng.choice({'N':['ascent','terrace'],'W':['garden','terrace'],
                          'S':['terrace','sailcloth'],'E':['pastime','terrace']}[plot.coast])
    if plot.coast=='W' and scene in ('garden','produce','farming') and plot.lot.use=='field':
        if role=='grain':scene='farming'
        elif role in ('garden','plant'):scene=rng.choice(('seedlings','orchard'))
        else:scene=rng.choice(('produce','orchard','seedlings'))
    anchors,work,finish=[s.split() for s in PROGRAMMES[scene]]
    details=(SERVICE[role] if owner.sign else WORK[role]).split()
    if scene=='dairy':details=['crates','barrow','trees']
    if scene=='orchard':details=['barrow','orchard','trees','crates']
    for seq in [anchors,work,finish,details]:
        rng.shuffle(seq)
    anchors.sort(key=lambda term:(term in history,term not in HEAVY,term not in details))
    if plot.lot.use=='field':
        focus={'seedlings':'glass','orchard':'fruit','dairy':'tower','farming':'silos','produce':'vines'}.get(scene)
        if focus:anchors.sort(key=lambda term:term!=focus)
    return scene,role,anchors,work,finish,details

TREES={
    'W':'Pear Poplar Holm Pear Copper','S':'Bay Banana Palm Palm Bay',
    'E':'Plane Poplar Copper Holm','N':'Birch Spruce Pine Larch'
}
def plant(group,n,tag,v,rng,coast):
    if tag=='glass':
        for s in (-1,1):
            for i in range(8):
                n.pins(group,s*1.543,(-3.204+i*.898),17,.612,.571,.781)
        return
    count=8 if tag=='orchard' else 3 if tag=='pot' else 5 if tag=='bed' else 7
    w,d,z={'pot':(1.037,1.031,.56),'trees':(4.939,1.46,.56),
           'bed':(2.911,.886,.56),'orchard':(2.361,2.376,.439)}[tag]
    n.ground(group,group.key,.0,.0,w,d,count,z,(group.key+v)%4)
    if tag=='bed':return
    tree=rng.choice(TREES[coast].split())
    if tag=='trees':
        for s in (-1,1):
            n.pins(group,s*1.471,.0,tree,rng.uniform(.371,.562),z,rng.uniform(.494,.746))
    elif tag=='orchard':
        n.pins(group,.0,.0,tree,rng.uniform(.598,.793),z,rng.uniform(.732,.986))
    else:
        # A small container plant is not a full-size trunk.
        n.pins(group,.0,.0,'Heath' if coast!='S' else 'Banana',.393,z,.466)

@lru_cache(None)
def garage(what,v):
    # The parking bay includes white returns and the stop. The front of
    # the car points out of the bay. Preserve the forward sight triangle.
    near,far=[parked(what,v,lite) for lite in (False,True)]
    cloud=np.vstack([np.array(verts)[:,[0,2,1]] for shape in (near,far)
            for verts,tri in shape.parts.values() if verts])
    low,high=cloud.min(0),cloud.max(0)
    assert low[2]>-.2 and low[2]<.2 and high[2]<3.,(what,v,low,high)
    w,d=2*max(abs(low[1]),high[1])+.739,2*max(abs(low[0]),high[0])+.837
    return w,d,max(-low[2],.0)

def bay(q,what,v):
    w,d,level=garage(what,v)
    for mode in (0,1):
        q.model(('standby',what,v,mode),lambda:parked(what,v,bool(mode)),
                .0,.0,level,-pi*.5,10+mode,hard=not mode,flag=mode)
    def mark():
        a=Shape()
        for s in (-1,1):
            a.block(-120,CREAM,s*(w*.5-.067),.0,.01,.113,d,.021)
            a.block(81,GREY,s*w*.249,d*.5-.217,.082,.19*w,.299,.171)
            a.block(-120,MIST,s*w*.249,d*.5-.217,.173,.19*w,.254,.029)
        a.block(-120,CREAM,.0,d*.5-.065,.016,w,.109,.02)
        return a
    q.model(('parking',w,d),mark,k=10)

@lru_cache(None)
def rectangle(tag,v,k):
    if tag in TYPES:
        w,d,_=garage(tag,v)
        return (d,w,.0,.0) if k%2 else (w,d,.0,.0)
    if tag=='board':return (1.29,4.361,.0,.0) if k%2 else (4.361,1.29,.0,.0)
    if tag=='compact':return (.61,1.996,.0,.0) if k%2 else (1.996,.61,.0,.0)
    if tag=='gate':return (1.544,.821,.0,.0)
    small,big=bounds(tag,v)
    middle=(big+small)*.5
    dx,dy,dz=middle@frame(k*pi*.5)
    w,d=big[:2]-small[:2]
    return (d,w,dx,dy) if k%2 else (w,d,dx,dy)

UNIT=.158
class Yard:
    """Measure projected footprints in local metres. Conservative cell
    rounding keeps some space even for tiny standalone appointments."""
    def __init__(self,place,base,nursery,cases):
        self.b=place;self.p=base
        self.n=nursery
        self.cases=cases
        self.rng=random.Random(place.seed+93163)
        self.w=place.width
        self.d=place.depth
        self.left=-self.w*.5
        self.nx=math.floor(self.w/UNIT)
        self.ny=math.floor(self.d/UNIT)
        self.busy=np.zeros((self.ny,self.nx),np.uint8)
        self.summed=None
        self.edge=.324 if place.lot.elevated else .244
        self.items=[]
        self.shops=[h for h in place.doors if h.sign]
        self.sizes=Counter()
        self.baywidth=app_width(place.lot)
        self.main=max(2.733 if self.w>27. else 1.678,min(3.197,self.baywidth-.354))
        self.reserve()
        self.spare=np.count_nonzero(self.busy==0)*UNIT*UNIT
        self.used=.0
        self.side=self.rng.choice((-1,1))
        self.traffic=None
        self.purpose=None
        self.owner=None
    def pixel(self,points):
        return np.rint((np.asarray(points)-(self.left,.0))/UNIT).astype('i')
    def block(self,x,y,w,d):
        a,b=self.pixel([(x-w*.5,y-d*.5),(x+w*.5,y+d*.5)])
        cv2.rectangle(self.busy,tuple(a),tuple(b),1,-1)
        self.summed=None
    def polygon(self,points):
        cv2.fillConvexPoly(self.busy,self.pixel(points),1)
        self.summed=None
    def reserve(self):
        b=self.b
        # Transverse access, handrails, edge guards, downpipes, jambs.
        for u in [-1.,1.]:
            self.block(u*self.w*.5,self.d*.5,self.edge*2,self.d)
            self.block(self.baywidth*u,.448,1.623,1.661)
        self.block(.0,.0,self.w,2.*self.edge)
        self.block(.0,self.d,self.w,self.edge*2)
        self.block(.0,1.21,self.baywidth*2+.43,3.321)
        self.block(.0,.5*max(3.811,b.lane),self.main*2,max(3.811,b.lane))
        if b.lane>4.:
            self.block(.0,b.lane*.5,6.211,b.lane)
        for h in b.doors:
            self.polygon(h.box(1.059))
            # Extend the path right up to the actual door. A house can
            # have a projecting stair or a low lip on a raised deck.
            points=[*b.approach(h),h.at(h.entry,.0)]
            for p,q in zip(points,points[1:]):
                u,z=(np.asarray(p)+q)*.5
                dx,dy=np.abs(np.asarray(p)-q)
                self.block(u,z,dx+1.823,dy+1.823)
            hood=2.878 if h.floors>1 and h.job in HOME else 1.959
            screen=[h.at(h.entry+x,y) for x,y in ((-hood,-2.945),(hood,-2.945),(hood,.0),(-hood,.0))]
            self.polygon(screen)
    def free(self,w,d,step=4):
        cols=1+math.ceil(w/UNIT);rows=1+math.ceil(d/UNIT)
        if rows>=self.ny or cols>=self.nx:return None
        if self.summed is None:self.summed=cv2.integral(self.busy)
        t=self.summed
        spots=(t[rows::step,cols::step]+t[:-rows:step,:-cols:step]
               -t[rows::step,:-cols:step]-t[:-rows:step,cols::step])
        y,x=np.nonzero(spots==0)
        if not len(x):return None
        return (x*step+cols*.5)*UNIT+self.left,(y*step+rows*.5)*UNIT

    def offer(self,tag,zone='end'):
        # The public face should look inward from the wing, or out
        # towards approaching cars. A bay must return onto the drive.
        if not suits(tag,self.b):return False
        limit=1
        if tag in REPEAT:limit=2+(self.spare>781. and tag in ('trees','bed','cafe','crates','flower','pot'))
        if tag in ('fruit','woodpile','vines','glass') and self.spare>912.:limit=2
        if self.sizes[tag]>=limit:return False
        rng=self.rng
        v=rng.randrange(3)
        if tag=='barrow':
            v=2 if self.owner=='fish' else 1 if self.owner=='milk' else 0
        spin=self.side
        if tag in TYPES:turns=[-spin,spin]
        elif tag in ('board','compact'):turns=[-spin,spin,0] if self.b.rank%3 else [0,-spin,spin]
        elif tag=='gate':turns=[0]
        elif zone=='centre':turns=[-spin,spin,0]
        else:turns=[0,-spin,spin] if rng.random()<.686 else [-spin,spin,0]
        best=None
        for order,k in enumerate(turns):
            w,d,dx,dy=rectangle(tag,v,k)
            gap=.176 if tag in SIGNAL or tag in ('gate','compact') else .464 if tag in TYPES else .359
            if tag in HEAVY or tag in ('cafe','barrow'):gap=1.066
            loc=self.free(w+gap,d+gap,1 if tag=='compact' else 2 if tag in ('board','gate','mast','mail') else 4)
            if loc is None:continue
            x,y=loc
            flank=self.w*.5-w*.5-np.abs(x)
            face=y-d*.5
            tail=self.d-y-d*.5
            u=np.abs(x)-w*.5
            along=np.abs(y-self.b.lane*.5)
            if zone=='post':
                # Locate on the short return beside the throat, as
                # close to the road as the edge rail and posts allow.
                score=face*4.24+.373*np.abs(u-self.baywidth)+.21*flank
                score[face>4.897]=1.e6
                if k==0 and tag=='board':score+=.537
            elif zone=='park':
                score=2.187*np.abs(u-3.79)+.173*along
                score[(u<3.417)|(u>4.911)|(face<.827)|(y+d*.5>self.b.lane-.736)]=1.e6
            elif zone=='dais':
                score=.834*face+.131*flank+.421*np.abs(u-5.43)
            elif zone=='verge':
                score=.413*flank+1.312*face
                score[face>5.03]=1.e6
            elif zone=='centre':
                score=.914*np.abs(u-3.927)+.254*along+.169*face
                score[(u<3.027)|(face>self.b.lane+2.)]=1.e6
            elif zone=='open':
                # Find an island for the second work area off the drive.
                # Prefer the middle of the larger of the two vacant bays.
                score=.75*np.abs(np.abs(x)-self.w*.294)+np.abs(y-self.b.lane*.489)
                score[(face<1.456)|(u<3.644)|(y+d*.5>self.b.lane-.871)]=1.e6
            elif zone=='private':
                score=.91*flank+.737*tail
            else:
                score=.254*flank+.382*np.minimum(face,tail)+.43*along
            if k:score[x*k>0.]=1.e6
            score+=self.noise(.0,1.12 if zone=='post' else .98 if zone=='park' else 2.43,len(score))
            i=int(np.argmin(score))
            value=score[i]+order*.422
            if value>1.e5 or best is not None and value>=best[0]:continue
            best=value,float(x[i]),float(y[i]),w,d,float(dx),float(dy),k
        if best is None:return False
        _,x,y,w,d,dx,dy,k=best
        # Accept a solid's full extent, including protective rails and
        # fine-detail meshes. Rising objects need another half step around.
        self.block(x,y,w+gap,d+gap)
        q=self.p.shift(x-dx,y-dy,theta=k*pi*.5)
        if tag in TYPES:
            bay(q,tag,v)
            # Reserve an unobstructed rectangular return lane as wide
            # as the parking slot. Shelves and planters cannot claim it.
            self.traffic=(x,y,w,d)
            self.block(x*.5,y,abs(x),d)
        elif tag=='board':
            sign(self.b,q,self.cases,self.shops,v if self.b.coast!='E' else 2+(v%2))
        elif tag=='compact':
            sign(self.b,q,self.cases,self.shops,4)
        elif tag=='gate':
            plaque(q,self.cases,self.b.doors[0].key,v)
        else:
            furnish(q,tag,v)
            if tag in ORCHARD:plant(q,self.n,tag,v,rng,self.b.coast)
            elif tag in ('vines','fruit'):planting(q,self.n,tag,v,self.b.coast)
        self.items.append((tag,v,round(x,3),round(y,3),round(w,3),round(d,3),k))
        self.sizes[tag]+=1
        self.used+=w*d
        self.side=-1 if x>0 else 1
        return True
    def vehicle(self):
        b=self.b
        if b.lot.elevated or b.lane<6.071 or self.rng.random()>.759:return
        jobs={h.job for h in b.doors}
        if jobs&{'post','record','coffee','book'}:tags=['courier','linevan','wagon']
        elif jobs&{'tanks','forge','tackle','repair','tyre','parts','cargo'}:tags=['linevan','coop','lumber']
        elif jobs&{'timber','grain','packer'}:tags=['coop','lumber']
        elif 'medical' in jobs:tags=['rescue']
        elif 'villa' in jobs or b.ward in (32,36):tags=['classic','tour']
        else:tags={'N':['lumber','wagon','linevan'],'W':['coop','courier','wagon'],'S':['courier','wagon','linevan'],
                   'E':['linevan','classic','tour','courier','wagon']}[b.coast]
        tags=list(tags);self.rng.shuffle(tags)
        for tag in tags+['courier']:
            if self.offer(tag,'park'):return
    def fill(self,history):
        b=self.b
        self.noise=np.random.default_rng(b.seed+18).uniform
        rng=self.rng
        walkway(self.p,b,rng)
        # One landmark towards the nearest opening. Avoid repeating the
        # previous court's programme just because the verge shape repeats.
        if self.shops:
            if not self.offer('board','post'):self.offer('compact','post')
        elif b.rank%3!=2:self.offer('gate','post')
        self.vehicle()
        self.purpose,self.owner,anchors,work,finish,details=commission(b,rng,history)
        # The first choice faces the passing driver. Two distinct large
        # work zones fit only on the biggest plots. Keep the cross aisle,
        # parking return and the view of the door clear throughout.
        def place(tag,zone):
            return self.offer(tag,zone) or zone!='end' and self.offer(tag,'end')
        quota=round(min(31.,max(3.,3.3+self.spare*.024)))
        target=max(6.,self.spare*rng.uniform(.237,.352))
        primary=anchors+[t for t in details if t in LANDMARKS]
        if b.lane>4.75 or self.w>=28.:
            for tag in primary:
                if self.offer(tag,'dais'):break
        allowance=1+(self.spare>365.)+(self.spare>813.)+(self.spare>1283.)
        if self.spare>912.:
            if self.purpose in ('orchard','seedlings','forestry','produce','garden','farming'):
                inner={'orchard':'fruit','seedlings':'glass','forestry':'woodpile',
                       'produce':'vines','garden':'glass','farming':'vines'}[self.purpose]
                self.offer(inner,'open')
            elif self.purpose in ('pastime','reading','dining','terrace','dispatch','emergency'):
                if not self.offer('artpool','open'):self.offer('arbor','open')
            elif self.purpose in ('haulage','repairs','water','dairy'):
                if not self.offer('cargo','open'):self.offer('lift','open')
        if self.spare>375.:
            for tag in work+primary:
                if self.used>target*.778:break
                if sum(self.sizes[k] for k in LANDMARKS)>=allowance:break
                if tag in LANDMARKS and not self.sizes[tag]:
                    place(tag,'open' if self.w>=55 else 'end')
        local=list(dict.fromkeys(details+work))
        for tag in local:
            if self.used>=target or len(self.items)>=quota:break
            if self.sizes[tag]:continue
            if tag in LANDMARKS and sum(self.sizes[k] for k in LANDMARKS)>=allowance:continue
            zone='centre' if tag in ('trees','cafe','picnic','cargo','barrow','seat') else 'end'
            place(tag,zone)
        if b.lane>6.52:
            for tag in ('mast','trees','bed'):
                if tag!='mast' and self.used>=target:continue
                self.offer(tag,'verge')
        # A second pass can expand a single activity across a wide square.
        # A fruit market gets several stands, a port more than one load.
        if self.spare>477.:
            for tag in work+['trees','orchard']+details:
                if self.used>target or len(self.items)>=quota:break
                if tag in REPEAT:place(tag,'end')
        for tag in finish+['bed','pot','flower','mail','seat']:
            if len(self.items)>=quota or self.used>=target:break
            if not self.offer(tag,'verge'):self.offer(tag,'private')
        if not self.sizes['mast'] and self.w>28. and rng.random()<.611:self.offer('mast','post')
        if not sum(self.sizes[t] for t in ORCHARD):self.offer('pot','verge')
        if not self.items:self.offer('mail','private')
        for tag,*_ in self.items:
            if tag in LANDMARKS or tag in QUAY:history.append(tag)
        history.append(self.purpose)
    def views(self):
        base=self.p
        lot=self.b.lot
        label='yard'+str(self.b.rank)
        base.shot(label+'entry',.0,-lot.start+1.232,lot.z-lot.doorbase+.213,89.,-1.5,hour=14.675)
        base.shot(label+'above',.476*self.w,-lot.start-7.,lot.z-lot.doorbase+.247*self.w+7.194,114.,-24.,hour=15.185)
        base.shot(label+'court',.0,.9,.0,89.18,-6.3,hour=12.112)
        base.shot(label+'evening',-.84,-lot.start,lot.z-lot.doorbase+.245,90.,-1.36,hour=19.361)
        if self.traffic:
            x,y,w,d=self.traffic
            base.checkpath(label+'bay',[(.0,1.162,.0),(.0,y,.0),(x-math.copysign(w*.5+.643,x),y,.0)])
        if self.b.lane>4.:
            for s in (-1,1):
                base.checkpath(label+'walk'+str(s),[(s*2.357,1.311,.0),(s*2.357,self.b.lane,.0)],step=.617)

def build(selection,out,qa,limit=0):
    start=time.monotonic()
    limit=int(limit)
    districts=assign(lots(selection))
    cases=numbers(districts)
    book=Plans(out,qa,'ZZYards')
    n=Nursery(183713)
    activity=Counter()
    sizes=Counter()
    history=defaultdict(lambda:deque(maxlen=7))
    support=Counter()
    profile=[]
    with (qa/'yards.tsv').open('w',encoding='utf8') as info,(qa/'objects.tsv').open('w',encoding='utf8') as props:
        for b in districts:
            if limit and b.rank>=limit:break
            y=Yard(b,parcel_frame(book,b.lot),n,cases)
            y.fill(history[b.lot.link])
            y.views()
            print(b.rank,b.label,b.coast,b.lot.use,len(b.doors),len(y.shops),
                  int(y.spare),int(y.used),len(y.items),*(row[0] for row in y.items),sep='\t',file=info)
            for item in y.items:print(b.rank,b.label,*item,file=props,sep='\t')
            profile.append((b.rank,b.label,b.ward,b.lot.use,y.purpose,y.owner))
            activity.update(y.sizes);sizes[len(y.items)]+=1
            support['service']+=int(bool(y.shops))
            support['vehicle']+=int(bool(y.traffic))
            if b.rank%100==99:print('courts',b.rank+1,stats(book.b),len(n.planted),round(time.monotonic()-start,1),flush=True)
    with (out/'Plants_ZZYards.tsv').open('w',encoding='utf8') as data:
        for row in n.planted:print(*row,sep='\t',file=data)
    with (qa/'programme.tsv').open('w',encoding='utf8') as details:
        for row in profile:print(*row,file=details,sep='\t')
    print('programmes',Counter(row[4] for row in profile))
    print('sizes',sizes,'features',support)
    print('plantings',len(n.planted),'trunks',sum(r[0]<16 for r in n.planted))
    print('yard items',sum(activity.values()),activity)
    print('states',stats(book.b))
    book.end()

if __name__=='__main__':build(*map(Path,sys.argv[1:4]),*sys.argv[4:])
