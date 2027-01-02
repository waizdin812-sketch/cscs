"""Living space at rural stops, keeper's quarters and flats over the shop.

All furnishings use the actual inside dimensions, including the stair and
closet clearances. Positions are measured relative to the front sill of
each floor. Door openings and paths are sampled from those same positions.
"""
from dataclasses import dataclass
import math
import numpy as np
from rooms import pieces,detail,divide,light,dining,make,bedding,washroom,galley,deskwork
from forms import Shape,srgb,pi,NUT,ASH,BRASS,CREAM,GREY,BRONZE,DARK,CEDAR,MIST,WHITE,TEAL,PLUM,tone
from joinery import PAINT,FABRIC,WOOD
from postmarks import DEPARTMENTS,HOME
from heirlooms import on_wall,transverse,side_table

TILES=[srgb(v) for v in ('c7b693','aba17d','c6bbaa','9eaca7','83a098','bf977a')]
LOOM=[srgb(v) for v in ('4a5f61','9c603e','c49e6a','525651','714334','2b4f60')]
PAPER=[srgb(v) for v in ('e0cdaf','dbd3bc','cac6b8','ced6c4','d6c4b9','cbcbbe')]

def path(p,word,points):
    p.checkpath(word,[(u,v,.0) for u,v in points],step=.568)

def woven(v):
    a=Shape()
    c=LOOM[v%6];edge=tone(ASH,.78)
    a.block(-97,c,.0,.0,.011,1.92,1.31,.018)
    for sign in (-1,1):
        for j in range(2):
            a.block(-97,edge,.0,sign*(.569-.051*j),.022,1.814,.028,.006)
            a.block(-97,edge,sign*(.891-.061*j),.0,.022,.03,1.081,.006)
        for j in range(18):
            a.block(-97,edge,sign*.981,(j-8.5)*.067,.012,.049,.027,.01)
    for j in range(3):
        for sign in (-1,1):
            a.block(-97,tone(edge,1.22),.48*(j-1),sign*.101,.023,.294,.034,.005,pi*.25)
            a.block(-97,tone(edge,.74),.48*(j-1),-sign*.101,.023,.294,.034,.004,-pi*.25)
    return a

def rug(p,x,y,yaw,v,w=1.92,d=1.31):
    p.model(('runner',v%6),lambda:woven(v),x,y,.0,yaw,13,dry=True,hard=False,
            size=(w/1.92,d/1.31,1.))

def rack(p,x,y,yaw,v):
    def make_rack():
        a=Shape()
        a.block(87,WOOD[v%5],.0,.0,1.862,1.66,.141,.241)
        a.block(87,NUT,.0,-.081,2.,1.736,.369,.063)
        for j in range(6):
            x0=(j-2.5)*.25
            a.strut(-90,BRASS,(x0,.0,1.856),(x0,-.161,1.906),.028)
            if (v+j)%3:continue
            for s in [-1,1]:
                a.strut(-97,FABRIC[(v+j)%8],(x0,-.167,1.87),(x0+s*.163,-.167,1.704),.113)
            a.block(-97,FABRIC[(v+j)%8],x0,-.161,1.373,.325,.166,.73)
        a.block(87,ASH,.0,.0,.241,1.662,.493,.074)
        for s in [-1,1]:
            a.block(87,NUT,s*.726,.0,.11,.096,.41,.222)
            for t in [-1,1]:
                a.block(-97,DARK,s*.536+t*.091,-.038,.327,.143,.286,.109)
        return a
    p.model(('hookrack',v%5),make_rack,x,y,.0,yaw,13,dry=True)

def laundry(p,x,y,yaw,v):
    q=p.shift(x,y,.0,yaw)
    detail(q,'washer',.0,.0,v=v)
    make(q,'basket',.713,-.101,var=v%3)
    # A wire shelf, folded linen, hanging towel, and two detergent jugs.
    def build():
        a=Shape()
        a.block(87,ASH,.0,.117,1.722,1.066,.376,.06)
        for j in (-1,1):
            a.strut(-91,BRONZE,(j*.394,.244,1.443),(j*.394,.046,1.728),.036)
        for j in range(3):
            a.block(-97,FABRIC[(v+j)%8],-.201,.101,1.783+j*.061,.443,.276,.057)
            a.drum(-91,(MIST,WHITE,CREAM)[j],.079+j*.137,.051,1.754,.05,.202,9)
            a.drum(-91,DARK,.079+j*.137,.051,1.958,.039,.052,8)
        return a
    q.model(('side.laundry',v%4),build,k=13,dry=True)

class Aisles:
    """One set of dimensions for fixture placement and residents on foot."""
    def __init__(self,home,level=0,door=None):
        self.w,self.d=home.w,home.d
        self.id=(home.plan+level*5)%24
        self.stair=home.floors>1
        self.door=home.entry if door is None else door
        self.side=1. if self.door<0 else -1. if self.door>0 else (1. if self.id%2 else -1.)
        self.small=home.module in 'SHM'
        if self.stair:
            self.lane=self.d-8.158
            self.rear=self.d-7.074
        elif self.small:
            self.lane=self.d-1.563
            self.rear=self.d
        else:
            self.rear=self.d-[5.484,5.93,6.511,6.846][self.id%4]
            self.lane=self.rear-1.146
        self.limit=self.lane-.935

@dataclass
class Space(Aisles):
    shell:object
    unit:object
    level:int
    def __post_init__(self):
        home=self.unit
        # The balcony lies over the actual sill, including offset entries.
        super().__init__(home,self.level,home.entry if self.level==0 or self.level in self.shell.gallery else .0)
        self.well=self.shell.well
        self.p=self.shell.floor(self.level)
        self.v=(home.theme+self.level*7)%8
        self.tag='y'+str(home.key)+'z'+str(self.level)
        self.upper=self.level>0
        self.tint=PAPER[(home.theme+self.level)%6]
        self.trim=WOOD[(home.theme+self.level)%5]
        lining={'N':(86,116,88,116),'S':(121,116,86,94),
                'W':(116,94,99,88),'E':(116,121,80,116)}
        self.partition=lining[home.coast][(self.id+self.level+home.key)%4]
        if self.partition==80:self.tint=(srgb('935d47'),srgb('a67861'),srgb('987f70'))[self.v%3]
        self.width=self.w-5.451 if self.stair else self.w
        self.offset=-math.copysign(2.7255,self.well) if self.stair else 0.
    def corridor(self):
        # Clear from the front sill to the stair, and across the rear hall.
        p=self.p
        if self.stair:
            path(p,self.tag+'.hall',[(self.door,1.663),(self.door,self.lane),(self.well,self.lane)])
        elif not self.small:
            path(p,self.tag+'.line',[(self.door,1.63),(self.door,self.lane)])
        if not self.small:
            # The hall and stairs get a separate circuit so their route
            # remains visible after the adjacent apartment has gone dark.
            access=p.lit((.0,24.))
            if self.unit.job in HOME or self.unit.sign and self.level>0:
                light(access,self.door,min(2.29,self.lane*.462),3.061,'lamp')
            light(access,self.offset,self.lane,3.05,'tube' if self.v%3==1 else 'lamp')
            if self.stair:
                light(access,self.well,self.lane,3.061,'lamp')
            x0,x1=self.offset-self.width*.5+1.258,self.offset+self.width*.5-1.258
            path(p,self.tag+'.cross',[(min(self.door,x0),self.lane),(max(self.door,x1),self.lane)])
    def rooms(self,units,fit):
        """Place full-size walls with individually hinged openings.
        Each rear room is assigned frontage, a clear entry and a purpose.
        """
        p=self.p
        x=self.offset-self.width*.5
        h=self.d-self.rear
        rooms=[]
        doors=[]
        for i,(use,width) in enumerate(units):
            w=width if width else self.width-sum(b for _,b in units)
            mid=x+w*.5
            if i>0 or (self.stair and self.well<0):
                divide(p,x,self.rear,x,self.d-.118,colour=self.tint,trim=self.trim,mat=self.partition)
            local=self.rear
            doors.append((mid-self.offset+self.width*.5,1.639))
            rooms.append((p.shift(mid,local),use,w,h))
            path(p,self.tag+'.room'+str(i),[(mid,self.lane),(mid,local+.843)])
            x+=w
        if self.stair and self.well>0:
            divide(p,x,self.rear,x,self.d-.118,colour=self.tint,trim=self.trim,mat=self.partition)
        assert abs(x-self.offset-self.width*.5)<1.e-3,units
        divide(p,self.offset-self.width*.5,self.rear,x,self.rear,doors,self.tint,self.trim,
               mat=self.partition,leaf=1)
        start=self.offset-self.width*.5
        gaps=[(start,.0)]+[(start+u,d) for u,d in doors]+[(x,.0)]
        for j,((a,d),(b,e)) in enumerate(zip(gaps,gaps[1:])):
            left,right=a+d*.5+.12,b-e*.5-.12
            if right-left>1.342 and (j+self.id)%3:
                on_wall(p,(left+right)*.5,self.v+j*2,self.rear,right-left)
        for j,(a,role,w,d) in enumerate(rooms):
            fit(a,role,w,d,(self.v+j)%5)
            if not j:
                a.shot(self.tag+'_back',.0,.955,.0,76.,-13.,hour=14.21)

def apartment_wing(q,role,w,d,v):
    if role=='bath':
        washroom(q,w,min(3.539,d))
        return
    if role=='utility':
        # Laundry on the near wall, bath at the back, clear between them.
        washroom(q,w,d)
        if d>6.246:laundry(q,-w*.5+.621,2.031,pi*.5,v)
        detail(q,'mirror',w*.5-.223,1.942,-pi*.5,v)
        light(q,.0,1.404,3.039,'lamp')
    elif role=='galley':
        galley(q,w,d,v,d>=6.35)
    elif role in ('drawing','study'):
        deskwork(q,w,d,v,'desk' if role=='study' else 'drawing')
        if w>=5.614 and d>=5.726:
            pieces(q,[('shelf',.116,d-.574,0,v),('planter',w*.5-.767,d-.821,0,v)])
    else:
        double=role in ('queen','grand')
        if double and w<4.327:role='single'
        if w<4.01:
            # A narrow tail next to a return stair. Give the entry its
            # full turning circle and put the desk alongside the daybed.
            pieces(q,[('bunks' if role in ('twin','bunks') else 'single',-.463,d-1.339,0,v),
                      ('.nightstand',.643,d-.64,0,v),
                      ('desk',-w*.5+.634,2.832,1,v),('stool',-w*.5+1.441,2.743,0,v),
                      ('case',w*.5-.607,2.819,-1,v+1)])
            rug(q,.0,d-2.759,.0,v,1.711,.884)
            light(q,.0,d*.531,3.064,'lamp')
            return
        if role in ('single','queen','grand') and w>=4.711 and d>5.516 and (v+q.unit.plan)%3==1:
            transverse(q,w,d,role,v+q.unit.plan%2)
            rug(q,.0,d*.421,.0,v)
            return
        bedding(q,w,d,role,v,private=role not in ('bunks','twin'))
        if d>=6.621 and w>=5.31:
            rack(q,w*.5-.352,d*.496,-pi*.5,v)

def wing(sp,keep_bath=True):
    v=sp.v;w=sp.width
    dorm=sp.unit.job=='sleep'
    guest=sp.unit.job in DEPARTMENTS
    bunks='bunks' if dorm and w>4.263 else 'twin'
    bed=bunks if dorm else 'grand' if sp.unit.job=='villa' else 'queen'
    if not keep_bath:
        tags=[('study',w*.537),('drawing',0.)] if w>8.942 else [('study',w)]
    elif w<8.11:
        tags=[('utility',2.681),(bed,0.)]
    elif w<10.712:
        tags=[('utility',2.976),(bed,0.)]
    elif w<14.95:
        tags=[('utility',2.866),(bed,4.73),
              ('study' if sp.id%3==2 else bunks if not guest else 'drawing',0.)]
    else:
        tags=[('utility',3.071),(bed,4.851),
              ('single' if not dorm else 'bunks',3.779),('study' if sp.id%2 else 'galley',0.)]
    if sp.id%3 and len(tags)>2:tags.append(tags.pop(0))
    if sp.v%2:tags.reverse()
    sp.rooms(tags,apartment_wing)


def cabin(sp):
    """A single-storey home. Keep the washroom door away from the bed,
    table and the operating arc of the main entrance."""
    p=sp.p;w=sp.w;d=sp.d;v=sp.v
    series=sp.id
    side=sp.side
    bed=sp.unit.job
    wash={ 'S':2.56, 'H':2.769, 'M':2.991 }[sp.unit.module]
    first={'S':3.632,'H':3.966+.16*(series%3),'M':4.753+.129*(series%4)}[sp.unit.module]
    # For some plans the doorway opens onto a living room with a
    # corner kitchen. For others the kitchen has its own high table.
    sign=side if series%4<2 else -side
    centre=(w-wash)*.5*sign
    divider=(w*.5-wash)*sign
    room=-sign*wash*.5
    sleeping=w-wash
    private=sp.unit.module!='S'
    divide(p,divider,first,divider,d-.132,colour=sp.tint,trim=sp.trim,mat=sp.partition)
    x=sign*w*.5
    divide(p,min(x,divider),first,max(x,divider),first,[(.5*wash,1.639)],sp.tint,sp.trim,mat=sp.partition,leaf=1)
    gap=.0
    if not private:
        # Sliding textile panel to one side of the short bed bay.
        gap=.607*sign
    divide(p,min(-x,divider),first,max(-x,divider),first,
           [(sleeping*.5+gap,1.639 if private else 2.677)],sp.tint,sp.trim,mat=sp.partition,leaf=1 if private else 0)
    span=(sleeping-(1.639 if private else 2.677))*.5+abs(gap)
    print_x=room-sign*(sleeping-span)*.5
    on_wall(p,print_x,v+series,first,span-.242,1.808)
    if private and w>9.4 and series%3==1:
        on_wall(p,room+sign*(sleeping-span)*.5,v+2,first,span-.238,1.569)
    a=p.shift(centre,first)
    washroom(a,wash,d-first)
    p.test(sp.tag+'.wc',centre,first+.692)
    p.test(sp.tag+'.wash',centre,first-.791)
    r=p.shift(room,first)
    long=d-first
    if private:
        typ='twin' if bed=='sleep' else ('queen','single','twin','grand')[series%4]
        if long<4.8 and typ=='twin':typ='bunks' if bed=='sleep' else 'single'
        if long<4.8:
            pieces(r,[(typ,.0,long-1.366,0,v),('.nightstand',-sign*1.437,long-.641,0,v+2),
                      ('case',sign*(sleeping*.5-.496),long-1.288,-sign,v)])
            rack(r,-sign*(sleeping*.5-.426),1.33,sign*pi*.5,(v+2)%4)
            if sleeping>=5.472:
                pieces(r,[('club',sign*(sleeping*.5-.857),1.042,-sign*1.119,v)])
            light(r,.0,1.681,3.061,'lamp')
        elif sleeping>6.724 and typ in ('queen','grand','single') and series%3:
            transverse(r,sleeping,long,typ,v+int(sp.side<0))
            rug(r,.0,long*.521,.0,v)
        else:
            bedding(r,sleeping,long,typ,v)
            if sleeping>7.4:
                make(r,'bookcase',sign*2.55,long-.574,var=(v+2)%3)
        r.test(sp.tag+'.bed',.0,.776)
    else:
        # Below the ridge and along the boardwalk there is no swing
        # clearance for a door at the foot of the crosswise berth.
        mode='cot' if bed=='sleep' else 'queen' if series%2 else 'single'
        pieces(r,[(mode,-sign*(sleeping*.5-1.33),long*.54,sign,v),
                  ('coat',sign*(sleeping*.5-.63),long-.691,0,v),
                  ('.nightstand',sign*.323,long-.51,0,v)])
        rug(r,sign*.63,1.001,.0,v,1.82,1.021)
        light(r,.0,1.617,3.048,'lamp')
        r.test(sp.tag+'.bed',gap,.733)
    s=side
    wing=s*(.5*w-.616)
    # Roughly twice the depth of a standard worktop is left to pass
    # behind the diner. Even in the short cabin the hinges stay free.
    if sp.unit.module=='S':
        # The two counter units are on the same wall as the wide half
        # of the vestibule, perpendicular to the outer door.
        # Two 1.09 m galley units leave the full width of the washroom approach.
        for j,fixture in enumerate(('sink','range')):
            detail(p,fixture,wing,.789+1.127*j,-s*pi*.5,v+j,size=(.79,1.,1.))
        pieces(p,[('bench',-wing,1.506,s,v),('.clock',-s*(w*.5-.191),1.613,s,v)])
        if abs(sp.door)<.2:
            pieces(p,[('.tea',-s*(w*.5-1.526),1.33,s,v)])
        else:
            pieces(p,[('stool',s*1.947,1.231,0,v)])
    else:
        if first>=4.292:
            pieces(p,[('.chiller',s*(w*.5-.682),.675,-s,v),
                      ('.sink',wing,1.868,-s,v),('.range',wing,3.273,-s,v)])
        else:
            for j,fixture in enumerate(('sink','range')):
                detail(p,fixture,wing,.856+1.232*j,-s*pi*.5,v+j,size=(.877,1.,1.))
        ext=w*.5-abs(sp.door)
        if ext>=3.275:
            if series%3==0:
                pieces(p,[('settee',-s*(w*.5-.813),1.489,s,v),('.tea',-s*(w*.5-1.742),1.492,s,v)])
            else:
                pieces(p,[('desk',-wing,1.478,s,v),('bent',-s*(w*.5-1.529),1.546,-s,v)])
            rug(p,-s*(w*.5-1.627),1.531,s*pi*.5,v,1.986,1.38)
        else:rack(p,-s*(w*.5-.371),1.346,pi*.5*s,v)
        if w>9.9:
            pieces(p,[('meal',s*2.097,1.76,-s,v),('chair',s*2.785,1.298,-s,v),
                      ('stool',s*2.792,2.221,0,v)])
    light(p.lit((.0,24.)),sp.door,first*.483,3.061,'lamp' if series%2 else 'pendant')
    if w>8.57:light(p,s*(w*.5-1.333),first*.496,3.051,'tube')
    path(p,sp.tag+'.centre',[(sp.door,1.467),(sp.door,first-.841)])
    p.test(sp.tag+'.kitchen',s*(w*.5-1.546),first-.794)
    turn=first-.613
    path(p,sp.tag+'.bathwalk',[(sp.door,first-.841),(sp.door,turn),(centre,turn),(centre,first+.692)])
    path(p,sp.tag+'.bedwalk',[(sp.door,turn),(room+gap,turn),(room+gap,first+.733)])
    p.shot(sp.tag+'_room',sp.door,1.129,.0,87.+side*24.,-9,hour=14.51)

def living(p,w,d,seed,style,side):
    """A room off one side of a straight or dog-leg stair hall.
    Local Y points from the aisle to the outside wall."""
    assert d>2.43 and w>4.
    j=seed%5
    def set_at(x,y,rows):
        pieces(p.shift(x,y),rows)
    u=-w*.5
    long=w>6.97
    if style=='kitchen':
        if w>=5.496 and d>=3.443:
            galley(p,w,d,j,d>=5.123 and w<7.48)
            if w>=7.48:
                dining(p,-1.328,1.834,seat='chair',var=j)
                pieces(p,[('kitchen',w*.5-.574,1.683,-1,j),('basket',w*.5-1.277,.686,0,j)])
            return
        x=1.386 if w>=4.537 else .0
        pieces(p,[('.sink',-.692-x*.24,d-.622,0,j),('.range',.692-x*.24,d-.622,0,j)])
        if w>=4.537:pieces(p,[('.chiller',1.596,d-.72,0,j)])
        if d>3.48:
            if j>=3:
                p.model(('side.table',j),lambda:side_table(j),-.1,.737,.0,.0,13,dry=True)
            else:
                pieces(p,[('.breakfast',-.1,.737,0,j)])
    elif style=='reading':
        pieces(p,[('bookcase',-1.23,d-.593,0,j),('desk',.466,d-.706,0,j+1),
                  ('bent',.417,d-1.538,2,j),('flowers',1.618,d-.649,0,j)])
        if w>5.213:rack(p,u+.354,1.226,pi*.5,j)
        if d>4.164:
            pieces(p,[('club',-1.201,1.021,2.49,j),('.tea',-1.081,2.014,1,j)])
            if w>5.79:pieces(p,[('settee',1.591,1.049,2,j+1)])
        if long:pieces(p,[('archive',2.927,d-.63,0,j),('planter',u+.816,d-.79,0,j)])
    else:
        x=-min(.684,max(.0,(w-5.)*.228)) if style=='hearth' else .0
        pieces(p,[('sofa',x,d-.828,0,j),('.tea',x,d-2.032,0,j),
                  ('planter',w*.5-.69,d-.737,0,j)])
        if w>4.591:pieces(p,[('shelf',u+.578,d-1.082,1,j+2)])
        if w>5.297:pieces(p,[('club',w*.5-.924,d-2.224,-1.348,j)])
        rug(p,x,d-2.031,0.,j,2.372 if w>5.46 else 1.931,1.527)
        if d>4.331:
            pieces(p,[('.hearth' if style=='hearth' else '.screen',x,.706,2,j)])
        if long and d>4.783:
            pieces(p,[('drawing',u+.671,1.59,1,j),('chair',u+1.535,1.577,-1,j),
                      ('case',w*.5-.614,1.176,-1,j)])
    light(p,.0,d*.537,3.062,'tube' if style=='kitchen' else 'pendant' if j%2 else 'lamp')

def family(sp):
    p=sp.p
    if sp.small:
        cabin(sp);return
    wing(sp)
    # Offset doors leave different widths on the two sides. Fit a real
    # kitchen in the broader bay and turn the sitting group accordingly.
    for sign in (-1,1):
        left=sp.door+sign*1.146
        depth=sp.w*.5-sign*left
        axis=sp.limit*.5
        style='kitchen' if sign==sp.side else ('hearth' if sp.unit.coast=='N' else 'salon')
        if sp.level>0 and sp.unit.job not in DEPARTMENTS and style=='kitchen':
            style='reading'
        if sp.level and sp.unit.job in DEPARTMENTS and sp.level>1:
            style='reading' if sign==sp.side else 'hearth'
        q=p.shift(left,axis,.0,-pi*.5*sign)
        # An occasional understair recess has only the depth of a coat
        # cupboard and a bench. Keep the short return open to the hall.
        if depth<2.584:
            rack(q,.0,depth-.457,.0,sp.v)
            pieces(q,[('bench',.0,.617,2,sp.v)])
            light(q,.0,1.221,3.051,'lamp')
        else:
            living(q,sp.limit,depth,sp.v+sign+1,style,sign)
        p.test(sp.tag+'.front'+str(sign),left-sign*.116,sp.limit*.52)
    sp.corridor()
    p.shot(sp.tag+'_living',sp.door,1.487,.0,89.-37.*sp.side,-8.,hour=16.19)

