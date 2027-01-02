"""Measured wall, foundation and roof sections for the archipelago.
All facades have returns, deep sills and an interior face. Heights are
measured above the finished floor. Local building front is along -Y.
"""
from dataclasses import dataclass
import math
from parcels import *

@dataclass(frozen=True)
class Fabric:
    wall:int
    field:tuple
    trim:tuple
    rail:int
    roof:int
    tile:tuple
    pitch:float
    style:str
    gap:float=2.76
    low:float=.844
    clear:float=1.479

def fabric(m,c,t,rail,roof,tile,pitch,style,gap=2.76,low=.844,clear=1.479):
    def dye(v):return srgb(v) if isinstance(v,str) else v
    return Fabric(m,dye(c),dye(t),rail,roof,dye(tile),pitch,style,gap,low,clear)

COATS={
    'pine':fabric(86,'95613e','503a2f',87,92,'385056',.63,'snow',2.57,.98,1.421),
    'alpine':fabric(103,'a49682','484944',87,84,'434751',.49,'snow',3.03,.81,1.486),
    'lodge':fabric(88,'baa082','5b3623',87,92,'873f32',.52,'gallery',3.58,.54,1.827),
    'slate':fabric(81,'91867b','354652',91,95,'44505c',.43,'historic',2.366,.91,1.38),
    'brick':fabric(80,'a65a3e','ded2b6',81,95,'62443a',.26,'lintel',2.78,.82,1.52),
    'row':fabric(80,'807c75','494a46',81,92,'414747',.21,'historic',2.26,.69,1.75),
    'ochre':fabric(94,'d2af75','67412f',87,95,'955d41',.32,'shutter',2.718,.93,1.501),
    'timber':fabric(86,'79513a','353635',87,92,'526758',.31,'work',2.877,.96,1.26),
    'canvas':fabric(96,'93825e','705638',87,96,'c5ac79',.42,'open',2.15,1.14,.946),
    'orchard':fabric(99,'d8c9a5','576858',87,95,'a45336',.364,'shutter',2.879,.67,1.745),
    'loft':fabric(80,'7b4c3e','30393b',91,92,'525957',0.,'loft',4.26,.35,2.327),
    'precast':fabric(81,'aaaba3','5b6269',91,92,'626e77',0.,'work',3.238,.87,1.52),
    'hall':fabric(89,'d0cdc0','4a4543',91,92,'575663',0.,'civic',3.37,.46,2.108),
    'school':fabric(99,'d6bf94','587371',87,95,'724d36',.17,'historic',3.68,.8,1.63),
    'tower':fabric(91,'647280','273745',91,91,'425560',0.,'glass',2.662,.107,2.781),
    'terra':fabric(89,'c68d68','794931',90,91,'594740',0.,'civic',4.1,.3,2.414),
    'pier':fabric(88,'567d78','ddc8a0',87,95,'64514f',.17,'gallery',2.3,.673,1.675),
    'tropic':fabric(121,'d9d4bb','346967',87,95,'9c5444',.291,'shutter',3.102,.55,1.918),
    'shell':fabric(98,'c2ae8a','543e33',87,93,'afa368',.52,'breeze',2.791,.94,1.32),
    'palapa':fabric(88,'aa8451','684331',87,93,'97753f',.616,'open',2.037,.713,1.502),
    'stilt':fabric(86,'7f5541','5b4737',87,93,'a98253',.348,'breeze',2.229,.81,1.197),
    'villa':fabric(85,'ece4cc','4e453a',90,92,'524d47',0.,'glass',4.331,.117,2.674),
    'modern':fabric(121,'c5c5bf','2c4146',91,91,'364247',0.,'screen',3.654,.254,2.362),
    'harbor':fabric(92,'51636c','c7af76',91,92,'35464b',.165,'work',3.337,1.05,1.036),
    'reef':fabric(98,'c3aba0','34434e',91,84,'513f37',0.,'lintel',2.82,.88,1.229),
    'rust':fabric(92,'8e694f','47483e',91,92,'745748',.119,'patched',2.867,.8,1.235),
    'kiosk':fabric(86,'bc8563','4c4941',87,95,'575749',.192,'hatch',2.871,1.06,1.269),
    'winery':fabric(99,'d1b595','884730',87,95,'893b28',.274,'gallery',2.759,.619,1.811),
    'station':fabric(92,'8d9da2','374b5b',91,92,'5d6971',.181,'loft',3.749,.779,1.98),
    'hut':fabric(88,'91623a','533f2a',87,93,'a98e63',.71,'open',2.379,.653,1.4),
    'weather':fabric(116,'afbbbd','b85236',91,92,'44464e',.16,'snow',2.084,1.12,1.08),
    'shop':fabric(121,'d5ccb9','294343',91,95,'496262',.144,'screen',3.915,.28,2.336)}

def vestibule(s,owner,x,h):
    # Door between fixed jambs, with transom and a separate movable leaf.
    a=Shape();b=Shape()
    dark=tone(s.trim,.69)
    for j in (-1.,1.):
        a.block(s.rail,s.trim,j*.881,.0,1.249,.198,.378,2.526)
        a.block(-s.rail,dark,j*.827,-.202,1.256,.079,.042,2.512)
        a.block(81,dark,j*.891,.0,.133,.221,.423,.266)
    a.block(s.rail,s.trim,.0,.0,2.554,1.956,.381,.146)
    if h>2.931:
        a.block(111,GLAZE,.0,.0,2.749,1.946,.051,.255)
        a.block(s.wall,s.field,0.,0.,(h+2.87)*.5,1.968,.277,h-2.836)
    else:a.block(s.wall,s.field,.0,.0,(h+2.624)*.5,1.966,.277,h-2.582)
    a.block(-91,BRONZE,1.007,-.214,1.372,.108,.073,.254)
    a.block(-123,LAMP,1.007,-.253,1.417,.062,.009,.082)
    a.block(-90,BRASS,0.,-.218,.015,1.556,.176,.029)
    b.block(s.rail,dark,0,0,h*.5,1.993,.276,h)
    b.block(-111,GLAZE,0,-.147,1.54,1.59,.03,1.533)
    owner.pair(a,b,x)
    owner.door(('entry',s),x-.748,0,.0,-pi*.5,lambda:entrance(91 if s.rail==91 else 87,s.trim,
        BRASS if s.rail!=91 else MIST,screen=s.style in ('breeze','open','hatch'),style=int(s.style in ('snow','screen','historic','work'))))

def bay(s,w,h,shop,shade,far):
    m,c,n,t=s.wall,s.field,s.rail,s.trim
    a=Shape()
    low=.274 if shop else s.low
    clear=min(h-low-.296,2.233 if shop else s.clear)
    high=low+clear
    index=s.style
    full=shop or index in ('glass','loft','screen')
    expose=index in ('open','breeze','hatch')
    margin=min(.823,w*(.062 if full else .134 if index=='gallery' else .213 if index=='snow' else .156))
    opening=w-2.*margin
    if far:
        if full:
            a.block(-111,GLAZE,0,0,h*.5,w,.166,h)
            a.block(-m,c,0,-.125,.09,w,.158,.316)
        else:
            a.block(-m,c,0,0,h*.5,w,.17,h)
            a.block(-111,tone(GLAZE,.73),0,-.103,low+clear*.5,opening,.04,clear)
        return a
    # Reveal set back from the rain lip. Continuous sill, matching return
    # face and an interior stool below each pane.
    a.block(m,c,0,0,low*.5,w,.268,low)
    a.block(m,c,0,0,(h+high)*.5,w,.27,h-high)
    for side in (-1.,1.):
        x=(w-margin)*.5*side
        a.block(m,c,x,0,low+clear*.5,margin,.27,clear)
        a.block(n,t,opening*.5*side,0,low+clear*.5,.106,.33,clear+.096)
        if index in ('historic','lintel','snow'):
            a.block(-n,tone(t,1.13),(opening*.5+.087)*side,-.163,low+clear*.5,.103,.088,clear+.247)
        if index in ('shutter','breeze','patched') and w>2.:
            # Paired split shutters with hinge straps and stepped boards.
            x=(opening*.5+margin*.49)*side
            a.block(n,t,x,-.221,low+clear*.5,margin*.786,.122,clear-.052)
            for j in range(9):
                a.block(-88,tone(t,.8+.1*(j%2)),x,-.293,low+.19+j*(clear-.32)/8.,
                        margin*.682,.074,(clear-.36)/9.)
            for z in (low+.089,high-.104):
                a.block(-91,DARK,x,-.301,z,margin*.844,.052,.053)
    col=ASH if n==87 else t
    a.block(n,col,0,.0,low,opening+.22,.461,.103)
    a.block(-n,tone(col,.79),0,-.244,low-.042,opening+.27,.05,.084)
    a.block(n,t,0,.0,high,opening+.239,.423,.129)
    if not expose:
        a.block(111,GLAZE,0,.025,low+clear*.5,opening,.03,clear)
        inset=max(1,int(round(opening/(1.444 if full else .88))))
        for u in range(1,inset):
            a.block(n,t,(u/inset-.5)*opening,0.,low+clear*.5,.059,.13,clear)
        if index not in ('glass','screen','civic') or shop:
            a.block(-n,t,0.,.0,high-clear*.282,opening,.104,.055)
        if index in ('loft','work','historic'):
            for k in range(inset):
                a.block(-n,t,((k+.5)/inset-.5)*opening,.0,high-clear*.14,.037,.117,clear*.27)
    else:
        a.block(n,t,0,.018,low+.294,opening,.096,.065)
        for x in np.arange(-opening*.5+.35,opening*.5-.05,.56):a.drum(n,t,x,.032,low,.024,.311,6)
        if index=='hatch':
            a.block(n,t,0,-.211,low,opening+.124,.665,.122)
            a.strut(n,t,(0,-.139,high+.041),(0,-1.128,high-.461),opening+.192,.136,up=(0,0,1))
    if index=='historic':
        for i in range(9):
            x=opening*((i+.5)/9.-.5)
            a.block(-81,tone(t,.81+.083*(i%3)),x,-.186,high+.111,opening*.104,.198,.201)
    if shade:
        a.strut(96,t,(0,-.195,high+.218),(0,-1.155,high-.256),opening+.292,.046,up=(0,0,1))
        a.block(-96,t,0,-1.152,high-.333,opening+.297,.063,.163)
        for i in (-1.,1.):
            a.strut(-91,BRONZE,(i*opening*.453,-.16,high-.72),(i*opening*.453,-1.15,high-.26),.037)
    if index=='snow':
        a.block(92,s.tile,0,-.348,high+.21,opening+.65,.537,.11)
        for i in (-1.,1.):
            a.strut(-87,t,(opening*.5*i,-.16,high-.165),(opening*.5*i,-.46,high+.17),.081)
    return a


from flights import steps,frame_deck,ramp,RISE

def length_of_wall(plot,s,w,h,doors=(),shop=False,shade=False):
    # Dimension the masonry piers against the full wall. Catalogue by glass
    # pitch and stretch the repeated members only along the bay axis.
    def panel(left,right):
        span=right-left
        if span<.002:return
        if span<1.493:
            p=plank(s.wall,s.field,span,.27,h)
            plot.pair(p,p,(left+right)*.5,0,h*.5)
            return
        n=max(1,round(span/s.gap))
        b=span/n
        for far in (True,False):
            lib=plot.b.family(('window',s,h,shop,shade,far),lambda:bay(s,s.gap,h,shop,shade,far))
            for u in range(n):
                plot.put(lib,left+(u+.5)*b,0.,0,k=11 if far else 10,size=(b/s.gap,1.,1.),
                         hard=not far,flag=1 if far else 0)
    begin=-w*.5
    for dx in sorted(doors):
        assert begin<=dx-.98<=w*.5-1.96
        panel(begin,dx-.98)
        vestibule(s,plot,dx,h)
        begin=dx+.98
    panel(begin,w*.5)
    # Separate trim on the floor line, not stretched around the corners.
    def banding():
        b=Shape()
        b.block(s.rail,s.trim,0,-.092,h-.082,1.,.258,.182)
        b.block(-s.rail,tone(s.trim,1.231),0,-.152,h-.147,1.,.221,.054)
        return b
    plot.model(('cornice',s,h),banding,0,0,k=10,size=(w+.31,1,1))

def canopy(s,w,d,open_air,far=False):
    crest=Shape()
    m,c=s.roof,s.tile
    terr=s.style in ('breeze','open','shutter','gallery')
    eave=1.32 if terr else .884 if s.style=='snow' else .536
    # Sloping roofs have a real interior, edge boards, tapered ridge and
    # transverse seams. For broad halls the pitch tops out at 5.25 metres.
    if s.pitch and not open_air:
        pitch=min(s.pitch,10.5/d)
        peak=pitch*d*.5+.383
        low=.383-eave*pitch
        for side in (-1,1):
            x=w*side*.5
            caps=[(x,-d*.5,0),(x,d*.5,0),(x,d*.5,.385),(x,0,peak),(x,-d*.5,.385)]
            crest.face(s.wall,s.field,caps if side>0 else caps[::-1])
            if not far:
                crest.face(s.wall,s.field,caps[::-1] if side>0 else caps)
                for y in (-d*.5,d*.5):
                    crest.strut(s.rail,s.trim,(x+.044*side,y,.292),(x+.044*side,0,peak-.061),.204,.17)
                    crest.strut(s.rail,s.trim,(x+.044*side,y*.43,.163),(x+.044*side,0,peak-.116),.14,.139)
                crest.strut(s.rail,s.trim,(x+.044*side,0,.04),(x+.044*side,0,peak),.19,.182)
            y=side*(d*.5+eave)
            crest.block(s.wall,s.field,0,d*.5*side,.148,w,.243,.533)
            crest.strut(m,c,(0,0,peak),(0,y,low),w+2*eave,.168)
            if far:continue
            crest.block(s.rail,s.trim,0,y,low-.082,w+2*eave+.06,.089,.258)
            crest.pole(-92,s.trim,(-w*.5-eave,y+.066*side,low-.033),(w*.5+eave,y+.066*side,low-.033),.071,n=7)
            if m==93:
                rows=max(6,round(d*1.6))
                for i in range(1,rows+1):
                    t=i/rows
                    crest.strut(-93,tone(c,.79+.073*(i%5)),
                       (0,y*(t-.86/rows),peak+(low-peak)*(t-.86/rows)+.08),
                       (0,y*(t+.05/rows),peak+(low-peak)*(t+.05/rows)+.164),
                       w+2*eave+.059*sin(i),.04)
            else:
                for x in np.linspace(-w*.5-eave,w*.5+eave,max(4,round((w+2*eave)/(.82 if m==92 else 1.22)))):
                    crest.strut(-m,tone(c,.78),(x,0,peak+.085),(x,y,low+.09),.078 if m!=92 else .033,.037)
            for tip in (-1,1):
                x=(w*.5+eave)*tip
                crest.strut(-s.rail,s.trim,(x,0,peak),(x,y,low),.097,.289)
                crest.strut(-s.rail,s.trim,(x-.147*tip,0,peak),(x-.147*tip,y,low),.065,.292)
            if s.style in ('snow','gallery','breeze','open','shutter','work'):
                for x in np.linspace(-w*.5+.31,w*.5-.31,max(2,round(w/2.8))):
                    crest.strut(s.rail,s.trim,(x,d*.5*side,-.384),(x,y*.979,low-.10),.137,.127)
        if not far:
            crest.pole(m,tone(c,.78),(-w*.5-eave-.1,0,peak+.105),(w*.5+eave+.1,0,peak+.105),.152,n=10)
    else:
        h=1.12 if open_air else .632
        for a,size,across in ((0.,w,d),(pi*.5,d,w)):
            for side in (-1.,1.):
                x=-sin(a)*side*across*.5;y=cos(a)*side*across*.5
                crest.block(s.rail,s.trim,x,y,.184 if open_air else h*.5,size+.144,.21,.37 if open_air else h,a)
                if open_air and not far:
                    crest.block(111,GLAZE,x,y,.739,size+.144,.032,.761,a)
                    n=max(3,round(size/2.12))
                    for v in np.linspace(-size*.5,size*.5,n+1):
                        crest.block(s.rail,s.trim,x+v*cos(a),y+v*sin(a),.744,.049,.069,.756,a)
                if not far:crest.block(s.rail,s.field,x,y,h,size+.28,.246,.088,a)
    return crest

def base_parts(s,w,d,stilts,floor):
    a=Shape()
    if stilts:
        a.block(88,ASH,0,d*.5,-.121,w,d,.24)
        for x in np.linspace(-w*.5+.217,w*.5-.217,max(3,round(w/2.59)+1)):
            a.block(87,s.trim,x,d*.5,-.35,.226,d+.438,.263)
            for y in np.linspace(.24,d-.24,max(3,round(d/3.)+1)):
                a.drum(103,GREY,x,y,-3.1,.243,2.,9)
                a.drum(87,s.trim,x,y,-1.23,.166,1.06,8)
                for z in (-.49,-.604,-1.06):a.drum(-90,BRONZE,x,y,z,.184,.054,8)
    else:
        a.block(81,tone(s.field,.58),0,d*.5,-1.281,w+.06,d+.06,2.346)
    a.block(floor,ASH if floor==112 else CREAM,0,d*.5,-.076,w+.218,d+.218,.152)
    a.block(81,s.trim,0,d*.5,-.223,w+.357,d+.347,.142)
    return a

def stairs_at_door(plot,s,rise,label):
    t=Shape()
    count=max(1,int(math.ceil((rise+.06)/.16)))
    step=rise/count
    edge=-2.051
    t.block(81,s.field,0,-1.065,-.112,3.18,2.039,.214)
    for j in range(count):
        z=-(j+.5)*step
        t.block(-81,s.field,0,edge-.384*(j+.5),z-.175,3.18,.411,.35)
        t.block(-s.rail,s.trim,0,edge-.384*(j+1),z-.043,3.16,.049,.071)
        plot.test(label+'porch',0,edge-.384*(j+.5),z)
    ramp(t,81,s.field,3.18,edge,0.,edge-.384*count,-rise)
    # Stop below the lowest terrain cell. The sidewalk may be cambered.
    t.block(81,tone(s.field,.61),0,edge-.192*count,-rise-.576,3.11,.38*count+.11,.64)
    if rise>.49:
        for a in (-1,1):
            x=a*1.459
            t.baluster(s.rail,s.trim,(x,-.12,.0),(x,edge,.0))
            t.baluster(s.rail,s.trim,(x,edge,.0),(x,edge-.384*count,-rise-.06))
            t.block(87,s.trim,x,-1.21,-1.354,.21,.195,2.41)
    plot.put(t)

def paint_sign(plot,s,serial,name,caption,dx=0.,store=True):
    t=Shape()
    width=4.412 if store else 3.013
    h=width/8.15
    theme=[('2c4449','ffedbe'),('683b31','fff2c7'),('15354d','b2e4e8'),('f0e7d2','763832'),
           ('5b6651','f2e3cd'),('312c37','e8b765'),('60493b','ffd6ac'),('bd662f','f5efe1')]
    fg,bg=theme[(serial+plot.key*3+serial//31)%len(theme)]
    t.block(91,s.trim,0,-.41,2.913,width+.127,.572,h+.086)
    for side in (-1,1):
        t.block(-90,BRASS,side*width*.5,-.71,2.915,.053,.061,h+.087)
    t.block(-123,LAMP,0,-.705,2.915-h*.5,width,.056,.026)
    plot.put(t,dx)
    plot.sign(serial,name,caption,dx,-.742,2.914,width,h,0.,fg=bg,bg=fg,motif=serial)

@dataclass
class Shell:
    node:Plot
    code:int
    jacket:str
    width:float
    depth:float
    levels:int=1
    elevation:float=.097
    entry:float=0.
    well:float=0.
    roof:bool=False
    shop:bool=False
    yard:bool=False
    detached:bool=False
    inner:int=112
    flight_y:float=0.
    # Dedicated holes at upper floors for doors onto rest terraces.
    terrace:int=-1
    landing:int=-1
    side_access:int=0
    balcony_y:float=0.
    base:bool=True
    mezzanine:tuple=()
    deck_entry:bool=False
    gable:bool=False
    awnings:bool=True
    gallery:tuple=()
    service:tuple=None
    service_above:bool=False
    @property
    def s(self):return COATS[self.jacket]
    @property
    def wy(self):return self.flight_y or self.depth-3.85
    @property
    def label(self):return 'p'+str(self.code)+'.'
    @property
    def front(self):return self.node.shift(0,0,self.elevation).lit(self.service)
    def floor(self,n=0):
        p=self.front.shift(z=n*RISE)
        # Sleeping accommodation over a shop retains a residential circuit.
        return p if n==0 or self.service_above else p.lit(None)
    def build(self,kind,name,serial=None,caption='',extra='-',hours=(0,24),samples=True):
        if kind in ('shop','market','cafe','hotel','inn','restaurant','clinic','hospital',
                    'school','finance','station','stage','expo','library','museum','airport',
                    'terminal','gallery','mall','sport','store','police','range','factory'):
            self.service=hours
            self.service_above=kind not in ('shop','market','cafe','hotel','inn','store')
        p=self.front;w=self.width;d=self.depth;s=self.s;dx=self.entry
        label=self.label
        assert 6.1<=w<=78 and 5.8<=d<=64 and 1<=self.levels<=40,(self.code,w,d)
        p.site(self.code,kind,name,dx,.912,0.,90,extra=extra,opens=hours[0],closes=hours[1])
        p.parcel(0,d*.5,w,d,pad=.421)
        p.parcel(dx,-1.46,3.16,2.89+self.elevation*2,1)
        k=('base',s,w,d,self.elevation>.49,self.inner)
        if self.base:p.model(k,lambda:base_parts(s,w,d,self.elevation>.49,self.inner),k=10,dry=True)
        if self.deck_entry:
            # The wheelhouse sill meets an existing level steel deck.
            # A full-height shore porch would obstruct the port passage.
            lip=Shape()
            # Overlap the floor by 32 mm. A visual reveal on the outside
            # used to leave a narrow slot all the way down to the deck.
            ramp(lip,91,s.trim,1.906,-.745,-self.elevation,.032,-.002,.062)
            p.put(lip,dx)
            p.test(label+'porch',dx,-.413,-self.elevation*.53)
        else:stairs_at_door(p.shift(dx),s,self.elevation,label)
        if self.yard:stairs_at_door(p.shift(0,d,0,pi),s,self.elevation,label+'exit')
        if serial is not None:paint_sign(p,s,serial,name,caption,dx,self.shop)
        lift=self.levels-1+int(self.roof)
        if lift:
            assert abs(self.well)+2.251<w*.5 and self.wy>3.61 and self.wy<d-3.56
            steps(p.shift(self.well,self.wy),lift,surface=81 if s.rail==91 else 112,
                  c=CREAM if s.rail==91 else ASH,metal=s.trim,top=True,qa=label if samples else '')
        for j in range(self.levels):
            q=self.floor(j)
            back=self.yard and not j
            transom=self.terrace==j or j in self.gallery
            shop=self.shop and j==0
            front_doors=(dx,) if not j or transom else ()
            promo=self.awnings and shop and s.style in ('hatch','historic','shutter','loft','screen','lintel')
            length_of_wall(q,s,w,RISE,front_doors,shop,promo)
            length_of_wall(q.shift(0,d,0,pi),s,w,RISE,(0.,) if back else (),False)
            for side in (-1,1):
                passage=((self.balcony_y-d*.5)*side,) if j==self.landing and side==self.side_access else ()
                length_of_wall(q.shift(w*.5*side,d*.5,0,pi*.5*side),s,d-.243,RISE,passage,shop and s.style=='glass')
            m=Shape()
            if j<lift and self.mezzanine and j<self.levels-1:
                x,y,u,v=self.mezzanine
                # Transverse light well in front of the stair. Keep each
                # rim on the slab, including the corners beside the balustrade.
                assert y+v*.5<self.wy-3.4 and u*.5+abs(x)<w*.5-1.94
                for lo,hi,b,e in [(-w*.5,w*.5,0.,y-v*.5),(-w*.5,x-u*.5,y-v*.5,y+v*.5),
                    (x+u*.5,w*.5,y-v*.5,y+v*.5)]:
                    m.block(self.inner,CREAM,(lo+hi)*.5,(b+e)*.5,RISE-.09,hi-lo,e-b,.18)
                cut=y+v*.5
                frame_deck(m,self.inner,CREAM,w,d-cut,0.,(d+cut)*.5,self.well,self.wy,RISE)
                for direction in (-1.,1.):
                    m.baluster(s.rail,s.trim,(x-u*.5,y+v*.5*direction,RISE),(x+u*.5,y+v*.5*direction,RISE))
                    m.baluster(s.rail,s.trim,(x+u*.5*direction,y-v*.5,RISE),(x+u*.5*direction,y+v*.5,RISE))
            elif j<lift:frame_deck(m,self.inner,CREAM if self.inner!=112 else ASH,w,d,0.,d*.5,self.well,self.wy,RISE)
            else:m.block(81 if s.rail==91 else 88,CREAM,0,d*.5,RISE-.09,w,d,.18)
            q.put(m,dry=j<self.levels-1)
            # No floating posts. Downpipes run between the roof lip and base.
            posts=Shape()
            for x in (-w*.5,w*.5):
                for y in (0,d):
                    posts.block(s.rail,s.trim,x,y,RISE*.5,.242,.367,RISE+.005)
                    if s.style not in ('glass','screen','civic'):
                        posts.drum(92,tone(s.trim,.71),x+.19*np.sign(x),y,0,.058,RISE,7)
                    if s.style in ('loft','civic','gallery','lintel','historic'):
                        posts.block(81,s.field,x,y,RISE-.24,.449,.541,.352)
                        if j==0:posts.block(81,tone(s.field,.68),x,y,.24,.411,.541,.48)
            q.put(posts)
        roof=self.floor(self.levels)
        # A gable over the entry rotates the complete close and distant roof
        # together, including its ridge, barge boards and end panels.
        cw,cd=(d,w) if self.gable else (w,d)
        for far in (True,False):
            roof.model(('cap',s,cw,cd,self.roof,far),lambda:canopy(s,cw,cd,self.roof,far),
                0,d*.5,0,pi*.5 if self.gable else 0.,11 if far else 10,hard=not far,flag=1 if far else 0)
        p.checkpath(label+'in',[(dx,-1.64,.0),(dx,1.399,.0)])
        if self.yard:p.checkpath(label+'out',[(0,d-1.4,0.),(0,d+1.47,0.)])
        if samples and lift:
            for j in range(self.levels+int(self.roof)):
                stair=self.floor(j)
                stair.test(label+'core'+str(j),self.well,self.wy-4.28)
        return self

