"""Rooms in the smaller streets.

Dimensions measure the inside of the envelope in metres. A room and the
approach to its opening use the same basis. The rear stair has a 4.8 metre
protected strip; no private dwelling may use the stair to get to its bath.
"""
from rooms import *
import foyers
from homelife import wardrobe,workroom,corner,hearthside
from neighbourhoods import QUARTERS

def approach(p,x,y,name,dist=.859):
    p.checkpath(name,[(x,y-dist,0.),(x,y+dist,0.)])

def letter(p,x,y,z,v):
    # Small timber address rack. One compartment per family, with recessed
    # key plates and a pile of letters inside only a few doors.
    def box():
        s=Shape()
        s.block(87,NUT,0.,.0,.0,1.137,.234,.894)
        for j in range(3):
            for i in range(2):
                t=(i-.5)*.535
                u=(j-1)*.277
                s.block(91,PAINT[(3*j+i+v)%9],t,-.141,u,.51,.045,.249)
                s.block(-92,BLACK,t,-.18,u+.062,.314,.027,.033)
                s.pole(-90,BRASS,(t+.17,-.184,u-.043),(t+.17,-.21,u-.043),.022,n=7)
                if j+2*i==v:s.block(-89,PAPER,t,-.209,u+.052,.216,.102,.021)
        return s
    p.model(('address',v),box,x,y,z,pi,13,dry=True)

def hallmat(p,x,y,k,w=1.65):
    def mat():
        a=Shape()
        cloth=FABRIC[k%8]
        a.block(96,cloth,0,0,.008,1.,1.,.018)
        for s in (-1.,1.):
            a.block(-96,tone(CREAM,.8),s*.45,0,.019,.022,.931,.003)
            a.block(-96,tone(CREAM,.8),0,s*.455,.019,.914,.019,.003)
        return a
    p.model(('mat',k%8),mat,x,y,.0,0.,size=(w,1.11,1.),dry=True,hard=False)

def doorsill(a,shell,v,label,y):
    x=shell.entry
    hallmat(a,x,.769,v)
    a.checkpath(label+'front',[(x,.593,0.),(x,1.902,0.),(.0,min(y,3.11),0.),(0.,y,0.)])
    light(a,0,y*.513,3.068,'lamp')

def retreat(p,w,d,v,side,tag):
    # A wet room and a bedroom back on the outer wall, sharing a plumbing
    # wall. Their two doors look into the same short passage.
    bath=min(w-4.236,3.17+.187*(v%4))
    rest=w-bath
    assert bath>=2.69 and rest>=4.18 and d>=4.193,(tag,w,d,v,bath)
    bx=side*(w-bath)*.5
    mx=-side*bath*.5
    divide(p,side*(w*.5-bath),.0,side*(w*.5-bath),d,colour=CREAM,trim=WOOD[v%8])
    cuts=sorted([(w*.5+bx,1.639),(w*.5+mx,1.639)])
    divide(p,-w*.5,.0,w*.5,.0,cuts,colour=WHITE,trim=WOOD[v%8],leaf=1)
    washroom(p.shift(bx),bath,d,v%5==3 and bath>3.436)
    bed=('queen','single','twin','queen','bunks','single','twin')[v%7]
    if rest<4.68 or d<4.844:bed='single' if v%2 else 'twin'
    bedding(p.shift(mx),rest,d,bed,v)
    approach(p,bx,.0,tag+'bath',.781)
    approach(p,mx,.0,tag+'sleep',.917)
    if bed=='bunks' and d>6.7:light(p,mx,d*.211,3.03,'lamp')

def glen(b,plan):
    p=b.front;v=plan.bias;side=plan.lean;d=b.depth;w=b.width
    y=d-min(4.93,max(4.342,.461*d))
    # An entry with a bench and dry shelf rather than a full hallway.
    h=y-1.62
    retreat(p.shift(y=y),w,d-y,v,side,b.label)
    x=side*(w*.5-.681)
    pieces(p,[('.range',x,1.28,-side,v),('.sink',x,2.716,-side,v)])
    if h>4.391:pieces(p,[('.ice',x,4.03,-side,v)])
    if h>=4.71:
        dining(p,-side*(w*.5-2.),2.681,pi*.5,people=4,var=v%5)
        pieces(p,[('basket',side*(w*.5-1.801),.714,2,v)])
    else:
        pieces(p,[('meal',-side*(w*.5-1.59),1.723,0,v),('bent',-side*(w*.5-1.61),2.692,0,v),
                  ('chair',-side*(w*.5-1.41),.771,2,v+1),('coat',-side*(w*.5-.432),3.27,side,v)])
    if y>=5.41:pieces(p,[('.hearth',-side*2.44,.693,2,v)])
    light(p,x*.841,2.453,3.068,'tube')
    doorsill(p,b,v,b.label,y-.99)
    p.checkpath(b.label+'cross',[(-w*.278,y-.943,0.),(w*.278,y-.943,0.)])

def compound(b,plan,index=0):
    # Two flats with separate doors on the stair landing. The position of
    # the internal wet wall changes with the household's bed type.
    p=b.floor(index);w=b.width;d=b.depth
    assert w>20.2 and d>=16.1,(b.code,w,d)
    tag=b.label+'apart'+str(index)
    v=plan.bias+index*13
    middle=min(2.495,w*.5-7.964)
    span=w*.5-middle
    aisle=d-8.779
    edge=min(6.342,max(4.94,aisle-1.346))
    if not index:
        doorsill(p,b,v,tag,d-8.127)
        letter(p,plan.lean*1.598,.243,1.461,v%4)
    else:
        pieces(p,[('bench',.4,.681,2,v),('planter',-1.731,1.063,2,v)])
        light(p,0.,2.63,3.037,'lamp')
        p.checkpath(tag+'landing',[(.0,2.17,0.),(.0,d-8.08,0.)])
    light(p,0.,d-8.11,3.094,'tube')
    style=foyers.style(DIST[plan.key].coast,v)
    wayins=[]
    for side in (-1,1):
        seed=v+side*7
        near=side*middle
        mid=(middle+span*.5)*side
        y=edge+.873
        door=y+.274*(seed%3)
        # Each family can go from bed to kitchen without entering the hall.
        wayins.append(door)
        foyers.dividing(p,style,seed,near,.048,near,d-.048,[(door-.048,1.639)],leaf=side)
        p.checkpath(tag+'in'+str(side),[(.0,door,0.),(near+side*1.128,door,0.)])
        rear=d-(5.48+.292*((v+side)%4))
        home=p.shift(mid)
        retreat(home.shift(y=rear),span,d-rear,seed,side,tag+str(side))
        lounge_width=max(4.23,span*.535)
        kitchen_width=span-lounge_width
        if kitchen_width<3.8:kitchen_width=3.8;lounge_width=span-kitchen_width
        assert lounge_width>=4.12
        cookside=side if seed%4<2 else -side
        wet=cookside*lounge_width*.5
        sofa=-cookside*kitchen_width*.5
        q=home.shift(0,edge,0,pi)
        galley(q.shift(wet),kitchen_width,edge,seed,full=seed%3!=1 and edge>5.284)
        lounge(q.shift(sofa),lounge_width,edge,seed,'screen' if seed%3 else 'bookcase',True)
        # A partial wall carries the reading side's books and keeps the
        # front of the flat open to the kitchen.
        divider=-cookside*(span*.5-kitchen_width)
        divide(home,divider,.058,divider,edge*.693,trim=WOOD[seed%8],short=seed%2==0)
        if rear-edge>=4.07:
            lux=side*(span*.5-1.37)
            if seed%3==1:
                pieces(home,[('meal',lux,edge+1.014,0,seed),('chair',lux,edge+1.91,0,seed)])
            else:
                pieces(home,[('desk',side*(span*.5-.672),edge+1.73,-side,seed),
                             ('bent',side*(span*.5-1.562),edge+1.86,side,seed)])
        home.checkpath(tag+'cross'+str(side),[(-side*(span*.5-1.021),door,0.),(.0,door,0.),(.0,rear-.852,0.)])
        light(home,0.,(edge+rear)*.5,3.074,'lamp')
        if side==plan.lean:
            home.shot(str(b.code)+'room'+str(index),0.,rear-.852,.0,
                      -90.+(11 if seed%2 else -13),-11.,hour=12.361)
    foyers.common(p,style,v,middle,d-7.939,wayins,index)

def awake(b,plan,index,home=True):
    # The stair-side wall is freestanding under a single-storey roof.
    # On taller buildings it carries the wet service stack to every floor.
    p=b.floor(index);v=plan.bias+index*29
    hand=plan.lean
    d=b.depth;w=b.width
    tag=b.label+'live'+str(index)
    coast=DIST[plan.key].coast
    mode=plan.plan
    finish=foyers.style(coast,v)
    def partition(*points,**details):
        foyers.dividing(p,finish,v,*points,**details)
    hassteps=b.levels>1 or b.roof
    pent=mode in ('lantern','terrace') and index==b.levels-1
    crafts=mode in ('studio','mill','loft') and not index and home
    shared=mode in ('pine','mill') and (index%3==1 or v%5==1)
    loft=mode=='loft' and bool(index)
    backs=d-7.227-(v%5)*.145
    middle=min(2.354+.107*(v%4),w*.5-4.036)
    assert middle>=2.26,(plan,middle)
    space=w*.5-middle
    jacket=WOOD[v%8]
    if not index or b.terrace==index:doorsill(p,b,v,tag,backs-.938)
    else:
        modewall=('case','coat','shelf','bookcase','bench','settee','wash')[v%7]
        pieces(p,[(modewall,0.,.646,2,v)])
        light(p,0.,2.491,3.07,'lamp')
        p.checkpath(tag+'hall',[(0.,1.792,0.),(0.,backs-.96,0.)])
    if hassteps:
        p.checkpath(tag+'stair',[(0.,backs-1.028,0.),(0.,d-8.129,0.)])
        light(p,0.,d-8.127,3.021,'lamp')
    else:
        mid=middle
        if mode=='farm':
            galley(p.shift(0,backs),2*middle,d-backs,v,True)
        else:
            s=1 if v%2 else -1
            pieces(p,[('supply',-s*(mid-.516),d-1.682,s,v),
                      ('.washer',s*(mid-.461),d-2.337,-s,v),('.sink',0.,d-.594,0,v),
                      ('basket',s*(mid-.763),backs+1.969,s,v)])
            light(p,0,d-2.126,3.077,'lamp')
            partition(-mid,backs,mid,backs,[(mid,1.751)],leaf=1,trim=jacket)
        approach(p,0.,backs,tag+'rear')
    for i,s in enumerate((hand,-hand)):
        x=middle*s
        chamber=(middle+space*.5)*s
        q=p.shift(chamber,backs)
        partition(x,backs,x,d-.157,trim=jacket)
        if not i:
            # The basin is set back, leaving an actual dressing alcove.
            a=d-backs
            gap=a-(4.47+.123*(v%5))
            partition(x,backs,w*.5*s,backs,[(space*.5,1.744)],trim=jacket)
            divide(p,x,backs+gap,w*.5*s,backs+gap,[(space*.5,1.639)],leaf=s,colour=WHITE,trim=jacket)
            wet=min(space,5.83)
            washroom(q.shift(y=gap),wet,a-gap,pent)
            if space>6.07:
                pieces(q,[('basket',-s*(space*.5-.59),gap+1.246,s,v)])
            wardrobe(q,coast,v,s*(space*.5-.462),gap*.5,-s*pi*.5)
            if space>4.77:pieces(q,[('coat',-s*(space*.5-.461),gap*.535,s,v)])
            elif space>4.41:pieces(q,[('.mirror',-s*(space*.5-.162),gap*.535,s,v)])
            q.checkpath(tag+'wet',[(0.,-.847,0.),(0.,gap+.918,0.)])
        else:
            partition(x,backs,w*.5*s,backs,[(space*.5,1.639)],leaf=s,trim=jacket)
            if crafts and b.levels>1:
                workroom(q,space,d-backs,v+3,'repair' if mode=='mill' else 'drawing',coast)
            else:
                kind='grand' if pent and space>=5.45 else 'twin' if shared else 'single' if space<4.8 else 'queen'
                if v%6==1 and not pent and space>=5.079:kind='bunks'
                bedding(q,space,d-backs,kind,v)
            approach(q,0.,0.,tag+'quarters')
    p.checkpath(tag+'hallcross',[((middle+space*.5)*s,backs-.938,0.) for s in (-1,1)])
    margin=min(1.421+.132*((v//7)%5),w*.5-4.34)
    sidewidth=w*.5-margin
    length=backs-1.95
    assert length>=4.762 and sidewidth>=4.26,(b.code,w,d,sidewidth,length)
    foyers.canopy(p,finish,v,margin,length)
    foyers.aisle(p,finish,v,margin,length,1.)
    if crafts:uses=('repair' if mode=='mill' else 'drawing','galley')
    elif shared:uses=('bed','salon')
    elif loft:uses=('library','desk' if index+1<b.levels else 'galley')
    elif mode=='farm' and not hassteps:uses=('salon','desk' if v%2 else 'bed')
    elif pent:uses=('studio','salon')
    elif mode=='studio' and index%3==1:uses=('drawing','salon')
    elif v%7==5 and index:uses=('bed','galley')
    else:uses=('galley','salon')
    for i,s in enumerate((hand,-hand) if (v//2)%2 else (-hand,hand)):
        role=uses[i]
        border=margin*s
        x=(margin+sidewidth*.5)*s
        q=p.shift(x,length,0.,pi)
        # A full wall and a leaf only at private or noisy rooms. An
        # occasional low sideboard marks the end of an open meal room.
        enclosed=role in ('bed','repair','drawing','desk') or (role=='galley' and v%4==2)
        glass=enclosed and role not in ('bed','repair')
        low=False
        stop=0.
        if enclosed:
            partition(border,.086,border,length-.046,trim=jacket,glass=glass)
            partition(border,length,s*w*.5,length,[(sidewidth*.5,1.639)],trim=jacket,
                      leaf=-s if role in ('bed','repair') else 0)
            approach(p,x,length,tag+role,.824)
        elif (v+s)%4:
            stop=min(length-1.76,length*(.356+.063*((v+2*i)%5)))
            low=role!='library' and (v+i)%3!=1
            partition(border,.105,border,stop,short=low,trim=jacket)
        foyers.entry(p,finish,v,s,border,length,enclosed,glass,low,stop,index)
        if role=='bed':bedding(q,sidewidth,length,'single' if v%2 else 'twin',v)
        elif role in ('galley','repair','drawing','desk') and length>6.372 and sidewidth>=4.81:
            foyers.deepwing(q,finish,role,v,sidewidth,length,coast)
        elif role=='galley':galley(q,sidewidth,length,v,full=length>=5.442)
        elif role in ('repair','drawing','desk'):deskwork(q,sidewidth,length,v,role)
        elif role=='studio':workroom(q,sidewidth,length,v,'drawing',coast)
        else:corner(q,sidewidth,length,v,'bookcase' if role=='library' else
                    'hearth' if coast=='N' else 'screen',coast,pent)
        if length>9.8 and role in ('salon','library','galley','repair'):
            light(q,.131,1.624,3.07,'pendant')
        if index<=2:
            view='room' if not i else 'den'
            q.shot(str(b.code)+view+str(index),.075,.747,.0,
                   90.+s*(8. if sidewidth>=6. else 4.),-9.,hour=8.03+v%9)
    if mode in ('loft','studio','pine') and not index and hassteps:
        letter(p,-hand*(margin+.763),.239,1.606,v%4)

def storeyard(b,plan):
    p=b.front
    v=plan.bias;w=b.width;d=b.depth;side=plan.lean
    x=w*.5-1.1
    fence=d*.652
    aisle=w*.231
    divide(p,-w*.5,fence,w*.5,fence,[(w*.5,2.42)],colour=MIST,glass=plan.skin=='precast')
    office=p.shift(-side*w*.251,fence)
    deskwork(office,w*.453,d-fence,v,'repair' if v%2 else 'desk')
    other=p.shift(side*w*.248,fence)
    pieces(other,[('locker',side*(w*.25-.631),d-fence-1.738,-side,v),
                  ('shelf',0.,d-fence-.738,0,v),('supply',-.151,1.436,1,v)])
    light(other,0.,2.446,3.07,'tube')
    for a in (-1,1):
        for n in range(4):
            y=1.558+n*(fence-3.447)/3
            k=('supply','repair','shelf','crate','locker','case')[(v+n+2*a)%6]
            pieces(p,[(k,a*x,y,-a,v+n)])
            if n==1 or n==3:light(p,aisle*a,y,3.07,'tube')
        pieces(p,[('crate',a*aisle,1.701+.517*(v%2),a,v)])
        if a!=side:
            pieces(p,[('repair',a*aisle,.606*fence,a,v+1),('stool',a*(aisle+1.014),.62*fence,-a,v+1)])
        else:
            pieces(p,[('supply',a*aisle,.701*fence,a,v),('crate',a*aisle,.533*fence,a,v+1)])
    doorsill(p,b,v,b.label,d-1.321)

def furnish(b,spec):
    if spec.plan=='glen':glen(b,spec)
    elif spec.plan=='yard':storeyard(b,spec)
    elif spec.plan=='pair':
        for j in range(b.levels):compound(b,spec,j)
    else:
        for j in range(b.levels):awake(b,spec,j)
