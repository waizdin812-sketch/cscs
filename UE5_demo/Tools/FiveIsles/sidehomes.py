"""Rooms along the new residential and shopping lanes.

A visitor enters through the centre lobby. Side entrances for households
are set before the stair foot. Crossing one flat is never required to
reach another. Depth and access paths are measured from the actual sill.
"""
from dwellings import glen,retreat,hallmat,doorsill,letter
from homelife import workroom,runner,wardrobe
from rooms import *
from hearth import jar,pitcher,china
from streettools import workshop,tenants
from tradeplates import lobby
from bootroom import furnish

def layout_note(log,b,j,role,variant,side,w,d,y,seed):
    print(b.code,j,side,role,variant,round(w,3),round(d,3),round(y,3),seed,sep='\t',file=log)

def side_light(p,side,w,y,style=0):
    x=-side*(w*.5-.29)
    p.model('switch',lambda:plank(-92,WHITE,.048,.124,.18),x,y,1.335,k=13,dry=True)
    p.model(('button',style),lambda:plank(-91,BRASS if style else GREY,.052,.077,.099),
            x+.027*side,y,1.341,k=13,dry=True)

def kitchen_along(r,w,d,side,v):
    # The wall kitchen keeps both the bathroom door and the cross path
    # from the building entrance clear. Split sink and oven in larger rooms.
    bay=min(5.991,d-.363)
    y=d-.171-bay*.5
    u=r.shift(-side*(w*.5-.073),y,theta=-side*pi*.5)
    galley(u,bay,w-.137,v,False)
    x=-side*(w*.5-.681)
    # Reserve the whole centre line for the bathroom. The dining shelf
    # faces the inside wall after the entry, opposite the cooking run.
    h=d-1.657 if d<6.361 else 3.732
    if d>=6.361:make(r,'kitchen',x,d-.873,side*pi*.5,var=v%5)
    detail(r,'breakfast',x,h,side*pi*.5,v=v)
    pieces(r,[('stool',x+side*.702,h-.224,-side,v)])
    if w>4.547:make(r,'stool',x+side*.702,h+.362,-side*pi*.5,var=v%5)

def snug(r,w,d,side,v):
    # Keep the approach open below y=2.46 and the route to the bedroom
    # through x=0, including the shorter houses on the western farms.
    q=side*(w*.5-.788)
    y=(d+1.89)*.5
    mode=v%5
    if mode in (1,4):
        # Narrow wings use a writing shelf with a tuck-in chair.
        # The chair back must stay clear of the household's passage.
        tx=side*(w*.5-(.543 if w<4.75 else .703))
        reach=.601 if w<4.75 else .831
        pieces(r,[('desk' if mode==1 else 'drawing',tx,y,-side,v),('chair',tx-reach*side,y,side,v)])
    elif mode==0:
        pieces(r,[('club',q,y-.721,-side*.83,v),('club',q,y+.751,-side*1.171,v+2)])
    else:
        pieces(r,[('sofa',q,y,-side,v)])
    if mode<2 or d<5.43:
        pieces(r,[('bookcase',-q,y+.369,side,v)])
    elif mode==2:
        pieces(r,[('.hearth',-q,y,side,v)])
    else:
        pieces(r,[('.screen',-q,y,side,v)])
    if w>4.717:
        p=r.shift(.0,y)
        p.model(('wool',v%6),lambda:runner(v%6),.0,.0,.0,pi*.5,13,size=(1.632,1.955,1.),dry=True)
    if d>6.296:make(r,'flowers',q,.61,var=v%3)
    light(r,0,y,3.081,'lamp' if mode<3 else 'pendant')

def modest(b,s,j,book):
    w=b.width;d=b.depth
    p=b.floor(j)
    tag=b.label+str(j)+'s'
    k=s.bias+17*j
    if s.plan=='terrace':
        assert b.levels==1
        glen(b,s)
        layout_note(book,b,j,'terrace','single',0,w,d,d-4.555,k)
        return
    # One set of rooms per floor. Two domestic wings sit either side
    # of the stair, or face one another at the garden end of the hall.
    walk=2.341+min(.258,(w-12.77)*.077)*(k%4)/3.
    wide=w*.5-walk
    assert wide>4.01,(wide,w)
    end=d-8.081
    assert end>=2.03
    doorsill(p,b,k,tag,end)
    if not j:letter(p,1.495*s.lean,.249,1.547,k%4)
    if b.levels==1 and d>=10.88:
        # A ground-floor utility room uses the volume under a pitched roof.
        divide(p,-walk,d-4.32,walk,d-4.32,[(walk,1.663)],colour=WHITE,trim=b.s.trim,leaf=1)
        pieces(p,[('locker',walk-.693,d-2.847,-1,k),('wash',.0,d-.674,0,k),
                  ('basket',-walk+.666,d-1.145),('coat',-walk+.566,d-2.767,1,k)])
        light(p,.0,d-2.39,3.069,'tube')
        p.checkpath(tag+'scullery',[(.0,end,.0),(.0,d-1.818,.0)])
    elif b.levels==1:
        pieces(p,[('bench',.0,d-.801,0,k),('bookcase',walk-.626,d-3.244,-1,k)])
        make(p,'planter',-walk+.77,d-.821,var=k%6)
        light(p,.0,d-2.49,3.042)
        p.checkpath(tag+'study',[(.0,end,.0),(.0,d-2.234,.0)])
    for side in (-1,1):
        v=k+7*side
        entry=1.366+(v%3)*.152
        x=walk*side
        mid=(walk+.5*wide)*side
        rear=4.528+.161*(v%4)
        y=d-rear
        assert y>5.194
        room=p.shift(mid)
        wet=side==s.lean*(-1 if j%2 else 1)
        divider=FABRIC[(v+1)%8]
        divide(p,x,.036,x,d,[(entry-.036,1.678)],trim=b.s.trim,colour=WHITE,
               glass=v%4==0 and not wet)
        near=entry+1.217
        far=min(d-7.624,near+1.528)
        furnish(p,v+j*11,x,(near+far)*.5,far-near,v%4==0 and not wet)
        # A second door closes the bedroom or bath. Its return wall
        # conceals the wet zone from both the stairs and the front window.
        divide(room,-wide*.5,y,wide*.5,y,[(wide*.5,1.677)],trim=divider,colour=CREAM,leaf=side)
        side_light(room,side,wide,entry+1.042,v%2)
        if wet:
            washroom(room.shift(y=y),wide,rear,v%4==1)
            kitchen_along(room,wide,y,side,v)
            role='kitchen'
        else:
            bed=('twin','queen','single','bunks','single','queen','cot')[v%7]
            if wide<4.63 and bed=='queen':bed='single'
            bedding(room.shift(y=y),wide,rear,bed,v)
            snug(room,wide,y,side,v)
            role=bed
        p.checkpath(tag+role,[(0.,entry,.0),(mid,entry,.0),(mid,y+.916,.0)])
        layout_note(book,b,j,role,v%7,side,wide,d,y,v)
        if j==0 and s.number<13:room.shot(tag+role,-side*(wide*.5-1.127),entry,.0,44 if side>0 else 136,-7,hour=13.74)


def double_front(b,s,j,book):
    p=b.floor(j)
    k=s.bias+j*17
    w=b.width;d=b.depth
    tag=b.label+'pair'+str(j)
    foyer=2.368+.126*(k%3)
    space=w*.5-foyer
    assert space>=7.872 and d>13.58
    entry=d-8.727-.217*(k%3)
    p.checkpath(tag+'walk',[(.0,.844,.0),(.0,d-8.113,.0)])
    light(p,0,d-8.211,3.076,'tube')
    light(p,0,2.073,3.078,'lamp')
    if b.terrace!=j and j not in b.gallery:
        if k%3:
            pieces(p,[('bench',1.419,.623,2,k),('flowers',-1.5,.663,1,k)])
        else:
            pieces(p,[('bookcase',-1.296,.507,2,k),('club',1.429,.983,1.47,k)])
    for side in (-1,1):
        v=k+2*side+int(side>0)
        near=side*foyer
        x=near+side*space*.5
        y=entry+.191*(v%3)
        leaf=side if v%4 else -side
        name=tag+str(side)
        divide(p,near,.0,near,d,[(y,1.677)],colour=FABRIC[v%8],trim=WOOD[(v+1)%8],leaf=leaf)
        low=1.942
        high=min(y-1.259,3.556)
        furnish(p,v+2*j,near,(low+high)*.5,high-low)
        p.checkpath(name+'gate',[(.0,y,.0),(x,y,.0)])
        r=p.shift(x)
        rear=d-5.667-.307*(v%4)
        assert rear-y>=1.672
        retreat(r.shift(y=rear),space,d-rear,v,side if v%2 else -side,name)
        r.checkpath(name+'aisle',[(.0,y,.0),(.0,rear-.897,.0)])
        # A table or reading bench at the back of the day room. The door
        # to the stair lies on the other side of the full-width cross aisle.
        daylight=y-1.154
        kitchen_width=min(5.593,max(3.812,space*(.43+.013*(v%4))))
        salon=space-kitchen_width
        assert daylight>=3.88 and salon>=4.02
        service=side if v%4<2 else -side
        front=r.shift(.0,daylight,.0,pi)
        galley(front.shift(service*.5*salon),kitchen_width,daylight,v,full=daylight>4.91)
        l=front.shift(-service*.5*kitchen_width)
        if daylight>=4.659 and salon>=4.12 and v%4 in (0,3):
            lounge(l,salon,daylight,v,'screen' if v%4==0 else 'bookcase',True)
        else:
            pieces(l,[('club',-.927,daylight-1.133,-.294,v),('club',.927,daylight-1.133,.294,v+3),
                      ('.tea',.0,daylight-2.346,0,v),('.rug',.0,daylight-1.817,0,v)])
            light(l,.0,daylight*.631,3.091,'pendant')
        border=service*(salon-kitchen_width)*.5
        if v%3 and daylight>4.36:
            divide(front,border,daylight*.675,border,daylight,colour=WHITE,trim=WOOD[v%8],glass=v%2==0)
        if space>10.21 and rear-y>3.48:
            make(r,'bench',side*(space*.5-.629),y+2.028,-side*pi*.5,var=v%5)
        if v%2:
            hallmat(r,-side*(space*.5-.894),y,v,1.199)
        layout_note(book,b,j,'flat',v%7,side,space,d,y,v)
        # Enter along the open side of the media unit. Cross behind
        # neither a screen nor the bookcase backing onto the lobby.
        access=service*(kitchen_width*.5+min(salon*.5-.746,1.527))
        r.checkpath(name+'living',[(.0,y,.0),(access,y,.0),(access,daylight-1.244,.0)])
        if j==1 and side<0:r.shot(name+'corner',side*(space*.5-1.267),y,.0,-51.,-5.,hour=15.43)

def business_floor(b,s,j,book):
    # The lobby gives separate public access to each studio. The second
    # bank of rooms is private, on the far side of the principal workroom.
    p=b.floor(j)
    k=s.bias+37*j
    w=b.width;d=b.depth
    tag=b.label+'trade'+str(j)+'t'
    core=2.342+.135*(k%3)
    span=w*.5-core
    assert span>=4.136 and d>=11.25
    corridor=d-8.251
    lift=b.levels>1
    stop=corridor if lift else d-4.721
    doorsill(p,b,k,tag,stop)
    if not lift:
        divide(p,-core,d-3.851,core,d-3.851,[(core,1.641)],colour=CREAM,trim=BRONZE,leaf=1)
        washroom(p.shift(.0,d-3.851),2*core,3.851)
        p.checkpath(tag+'wash',[(.0,stop,.0),(.0,d-2.674,.0)])
    if stop>6.2:
        pieces(p,[('bench',core-.632,1.913,-1,k),('flowers',-core+.701,1.064,2,k)])
        light(p,.0,stop-.613,3.029,'tube')
    for side in (-1,1):
        v=k+side*19+int(side>0)
        role=tenants(b.code,s.key,j)[int(side>0)]
        back=4.417+.291*(v%5)
        y=d-back
        entry=min(corridor-.381,y*.619) if lift else y*.481
        entry-=.156*(v%3)
        assert entry>=2.181,(s.code,side,entry)
        center=(core+span*.5)*side
        wide=1.866 if s.job=='court' else 2.572
        x=side*core
        divide(p,x,.0,x,d,[(entry,wide)],colour=FABRIC[v%8],trim=b.s.trim,glass=s.job=='court')
        lobby(p,s,side,j,core,entry)
        r=p.shift(center)
        divide(r,-span*.5,y,span*.5,y,[(span*.5,1.672)],colour=CREAM,trim=WOOD[v%8],leaf=side)
        wing=tag+str(side)
        p.checkpath(wing+'visit',[(0.,entry,.0),(center,entry,.0)])
        r.checkpath(wing+'door',[(.0,entry,.0),(.0,y+.991,.0)])
        workshop(r,role,side,span,y,entry,v,wing)
        rear=r.shift(y=y)
        if side==s.lean and (lift or v%3==1):
            washroom(rear,span,back,v%4==2)
        elif v%3==2:
            galley(rear,span,back,v,full=back>=5.371)
        else:
            deskwork(rear,span,back,v,'repair' if s.job=='works' else 'desk')
        layout_note(book,b,j,role,v%11,side,span,d,y,v)
        if j==0 and s.number<13:r.shot(wing+'show',-.5*side*span+1.154*side,entry,.0,
             (14. if side>0 else 166.),-7.,hour=14.621)

def occupy(b,s,book):
    for j in range(b.levels):
        if s.job=='home':modest(b,s,j,book)
        elif j==0 or (s.job=='court' and j<3 and (b.code+j)%4 in (0,1)) or (
            s.job=='works' and j==1 and b.levels>=3):
            business_floor(b,s,j,book)
        elif b.width>=20.21:double_front(b,s,j,book)
        elif b.width>=14.1 and b.depth>=13.131:
            seed=s.bias+j*17
            side=('queen','twin','drawing','screen','library','desk','studio','cot')[seed%8]
            plan=('salon','studio','work','quiet','trade','share','rent')[seed%7]
            back=(side,'bath') if j%2 else ('bath',side)
            apartment(b,j,seed,back,face=plan,luxe=s.key in (32,36))
            layout_note(book,b,j,plan,side,0,b.width,b.depth,0.,seed)
        else:modest(b,s,j,book)

