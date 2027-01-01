"""Interior carpentry, household fittings and accessible residential floor plans.
Rooms use a clear aisle. Furniture belongs to a wall or an island, never to
a circulation cell. All fixture positions and tests use a common floor frame.
"""
from masonry import *
from joinery import PAINT,WOOD,FABRIC,drink,book,loft,make,dining,light
from hearth import bread,icebox,jar,pitcher,return_bar

def kit(what,k):
    a=Shape()
    colour=PAINT[k%9];timber=WOOD[k%8];cloth=FABRIC[(k+2)%8]
    if what in ('larder','range','sink'):
        a.block(112,timber,0,0,.428,1.312,.596,.838)
        a.block(85,CREAM,0,-.018,.86,1.38,.673,.052)
        a.block(-91,BRONZE,0,-.285,.051,1.284,.028,.074)
        for x in (-.318,.318):
            a.block(-112,tone(timber,.83),x,-.31,.451,.609,.048,.709)
            a.block(-90,BRASS,x,-.372,.721,.216,.039,.024)
        if what=='sink':
            a.block(91,MIST,0,0,.89,.778,.444,.055)
            a.block(-91,tone(GREY,.68),0,0,.918,.691,.361,.004)
            a.drum(-91,DARK,0,0,.922,.035,.004,8)
            a.pole(-91,MIST,(0,.243,.89),(0,.243,1.19),.023)
            a.pole(-91,MIST,(0,.243,1.19),(0,.021,1.19),.023)
            a.drum(-91,MIST,0,.021,1.112,.026,.082,10)
            a.block(-96,cloth,.494,-.26,.843,.19,.267,.102)
        if what=='range':
            a.block(91,DARK,0,0,.901,1.016,.586,.053)
            a.block(91,BLACK,0,-.348,.449,.819,.088,.548)
            a.block(-111,GLAZE,0,-.399,.385,.69,.044,.306)
            a.block(-91,GREY,0,-.432,.611,.852,.052,.04)
            for i in (-.356,-.19,.19,.356):
                a.pole(-91,CREAM,(i,-.393,.702),(i,-.427,.702),.026,n=10)
            for x in (-.283,.283):
                for y in (-.122,.122):
                    a.drum(91,RUBBER,x,y,.929,.096,.009,13)
                    a.drum(-91,GREY,x,y,.938,.073,.004,12)
            a.lathe(91,colour,(-.283,.082,.94),[(0,0),(.096,0),(.132,.111),(.139,.117),(.128,.12),(.111,.04),(.0,.016)],14)
            a.block(-91,RUBBER,-.45,.082,1.019,.201,.042,.049)
            # Downdraft intake between the two pairs of burners.
            a.block(-91,GREY,.0,.0,.933,.187,.418,.013)
            for j in range(9):a.block(-91,BLACK,.0,(j-4)*.045,.942,.159,.022,.009)
        if what=='larder':
            if k%2:bread(a,-.297,-.072,.889,k)
            else:pitcher(a,-.303,-.062,.889,colour)
            for i in range(3):jar(a,.137+i*.173,.052,.889,(i+k)%5,i==1)
    elif what=='breakfast':
        return_bar(a,timber,colour,k)
    elif what=='chiller':
        icebox(a,colour)
        if k%3==1:bread(a,.0,-.021,.889,k)
        elif k%3==2:
            a.block(-87,ASH,.0,-.016,.907,.449,.38,.043)
            drink(a,-.104,-.033,.93,0)
            drink(a,.108,-.047,.93,3)
    elif what=='ice':
        a.block(91,CREAM,0,0,.973,.722,.663,1.94)
        for z,h in ((.327,.583),(1.285,1.241)):
            a.block(91,WHITE,0,-.36,z,.709,.082,h)
            a.block(-91,BRONZE,-.26,-.421,z,.042,.043,h*.65)
        for i in range(3):
            a.block(-96,tone(colour,1.32),.102-i*.066,-.407,1.147+.225*i,.194,.01,.182)
            a.pole(-114,PLUM,(.102-i*.066,-.413,1.234+.225*i),(.102-i*.066,-.439,1.234+.225*i),.023,n=8)
    elif what=='vanity':
        a.block(112,timber,0,0,.357,1.056,.581,.71)
        a.block(85,WHITE,0,0,.743,1.164,.62,.075)
        for x in (-.232,.232):
            a.block(-112,tone(timber,1.233),x,-.302,.377,.442,.047,.583)
            a.block(-91,BRONZE,x,-.343,.599,.192,.034,.022)
        a.lathe(89,WHITE,(0,-.04,.779),[(0,0),(.161,.0),(.219,.116),(.218,.141),(.201,.139),(.144,.043),(0,.022)],16)
        a.pole(-91,MIST,(0,.203,.786),(0,.203,1.013),.022)
        a.pole(-91,MIST,(0,.203,1.013),(0,.052,1.013),.022)
        a.block(90,BRASS,0,.272,1.518,.921,.053,.932)
        a.block(-111,GLAZE,0,.239,1.518,.862,.015,.879)
        a.block(-123,LAMP,0,.101,2.048,.71,.226,.064)
        drink(a,-.397,0,.783,2)
    elif what=='wc':
        a.block(89,WHITE,0,.289,.514,.418,.212,.784)
        a.block(89,CREAM,0,.289,.923,.452,.237,.048)
        a.drum(-90,BRASS,0,.299,.949,.044,.018,12)
        a.lathe(89,WHITE,(0,-.071,0),[(0,0),(.148,0),(.111,.13),(.204,.28),(.216,.364),(.168,.364),(.12,.171),(.0,.119)],16)
        a.lathe(114,CREAM,(0,-.071,.365),[(.182,0),(.228,.012),(.228,.042),(.152,.052),(.142,.027),(.182,0)],16)
    elif what=='tub':
        # Full ceramic surround with recessed feet, sloping backrest and tap.
        a.block(89,WHITE,0,0,.137,1.866,.875,.254)
        for sign in (-1.,1.):
            a.block(89,WHITE,0,sign*.406,.346,1.879,.092,.41)
            a.strut(89,WHITE,(sign*.763,0,.192),(sign*.908,0,.52),.795,.106)
        a.block(-108,GLAZE,0,0,.36,1.581,.722,.032)
        a.pole(-91,MIST,(-.656,.402,.554),(-.656,.402,.711),.024)
        a.pole(-91,MIST,(-.656,.402,.711),(-.656,.199,.711),.024)
        a.block(-97,cloth,.42,-.404,.534,.325,.153,.116)
    elif what=='shower':
        a.block(89,WHITE,0,0,.041,1.041,.994,.082)
        a.drum(-91,GREY,0,0,.082,.047,.008,9)
        for x in (-.5,.5):
            a.block(111,GLAZE,x,0,1.124,.041,.981,2.154)
            for y in (-.475,.475):a.block(91,BRONZE,x,y,1.118,.061,.057,2.2)
        a.pole(91,MIST,(-.426,.146,.868),(-.426,.146,2.181),.019)
        a.pole(91,MIST,(-.426,.146,2.17),(0,.146,2.17),.019)
        a.drum(-91,DARK,0,.146,2.108,.133,.041,12)
        for i in (-.058,.058):a.drum(-91,BRASS,-.431,.146+i,1.058,.037,.081,8)
    elif what=='washer':
        a.block(91,MIST,0,0,.457,.656,.63,.886)
        a.pole(91,GREY,(0,-.314,.394),(0,-.366,.394),.254,n=16)
        a.pole(-111,DENIM,(0,-.367,.394),(0,-.393,.394),.197,n=16)
        a.pole(-114,BLACK,(.208,-.31,.81),(.208,-.354,.81),.054,n=10)
        for i in range(3):loft(a,97,FABRIC[(k+i)%8],.07,0,.902+i*.053,.411,.344,.051,.02)
    elif what=='rug':
        for i,col in enumerate((timber,cloth,CREAM,cloth)):
            a.block(-97,col,0,0,.009+.002*i,2.486-.136*i,1.634-.136*i,.008)
        for i in range(-3,4):
            a.block(-97,tone(colour,1.332),i*.245,0,.016,.164,.164,.009,pi*.25)
        for j in (-1,1):
            for i in range(17):a.block(-97,CREAM,j*1.272,.093*(i-8),.012,.107,.022,.009)
    elif what in ('nightstand','tea'):
        w=.539 if what=='nightstand' else 1.113
        for i in (-1,1):
            for j in (-1,1):a.block(112,timber,i*(w*.5-.04),j*.186,.202,.047,.053,.346)
        a.block(112,timber,0,0,.383,w,.486,.063)
        if what=='nightstand':
            a.block(112,colour,0,0,.261,w-.067,.405,.193)
            a.block(-90,BRASS,0,-.213,.273,.149,.03,.022)
            a.drum(90,BRONZE,0,0,.415,.143,.037)
            a.drum(90,BRONZE,0,0,.448,.02,.312,7)
            a.drum(-123,LAMP,0,0,.714,.151,.177,12,.089)
        else:
            for i in range(2):book(a,.282,.017,.421+i*.044,.259,.041,colour,False)
            drink(a,-.268,0,.417,2)
    elif what=='hearth':
        a.block(103,GREY,0,.228,1.529,1.461,.494,3.061)
        a.block(81,GREY,0,-.135,.129,1.863,.747,.201)
        for i in (-1,1):a.block(80,colour,i*.591,-.085,.666,.302,.681,.906)
        a.block(80,colour,0,-.085,1.177,1.476,.683,.268)
        a.block(87,timber,0,-.132,1.369,1.864,.793,.126)
        a.block(91,BLACK,0,-.077,.66,1.053,.483,.872)
        for i in range(4):
            a.pole(-87,NUT,(-.341,-.368,.263+i*.082),(.346,-.365,.309+i*.053),.071,n=8)
        for i in (-.436,-.216,.051,.312):a.drum(-123,LAMP,i,-.383,.305,.034,.119,5,.001)
        a.block(-90,BRASS,0,-.098,2.091,1.12,.072,.936)
        a.block(-96,cloth,0,-.149,2.091,1.018,.044,.83)
    elif what=='screen':
        a.block(112,timber,0,0,.263,1.724,.485,.524)
        for x in (-.543,0,.543):
            a.block(112,tone(timber,1.237),x,-.267,.266,.499,.048,.377)
            a.block(-90,BRASS,x,-.301,.324,.112,.038,.026)
        a.block(91,DARK,0,.031,1.132,1.477,.084,.823)
        a.block(-111,tone(DENIM,.36),0,-.014,1.132,1.398,.018,.748)
        for sign in (-1,1):
            a.block(91,DARK,sign*.46,.02,.624,.056,.158,.191)
            a.block(91,RUBBER,sign*.639,0.,.584,.119,.257,.128)
    elif what=='mirror':
        a.block(87,timber,0,.0,1.36,.835,.062,1.91)
        a.block(-111,MIST,0,-.039,1.36,.756,.021,1.814)
    elif what=='clock':
        a.pole(87,timber,(0,.0,2.1),(0,-.087,2.1),.247,n=24)
        a.pole(-85,PAPER,(0,-.088,2.1),(0,-.093,2.1),.212,n=24)
        for j in range(12):
            t=j*pi/6
            a.block(-91,DARK,.18*sin(t),-.099,2.1+.18*cos(t),.017,.012,.043,t)
        for t in (.61+k*.51,3.5+k*.26):
            a.pole(-91,DARK,(0,-.105,2.1),(.144*sin(t),-.105,2.1+.144*cos(t)),.006,n=5)
    else:raise ValueError(what)
    return a

def detail(plot,what,x,y,a=0.,v=None,z=0.,size=(1.,1.,1.)):
    k=(plot.key if v is None else v)%5
    plot.model(('kit',what,k),lambda:kit(what,k),x,y,z,a,13,size=size,dry=True)

def divide(plot,x1,y1,x2,y2,gaps=(),colour=CREAM,trim=CEDAR,glass=False,top=3.089,short=False,mat=99,leaf=0):
    # Distances are along the segment, measured from the first endpoint.
    length=hypot(x2-x1,y2-y1)
    theta=atan2(y2-y1,x2-x1)
    q=plot.shift(x1,y1,0.,theta)
    def plaster(left,right):
        w=right-left
        if w<.002:return
        c=(left+right)*.5
        def compose():
            a=Shape()
            if glass:
                a.block(91,trim,0,0,.133,1.,.17,.266)
                a.block(111,GLAZE,0,0,top*.5,1.,.039,top-.141)
                a.block(91,trim,0,0,top-.044,1.,.163,.109)
                a.block(-96,colour,0,0,1.319,1.,.05,.178)
            else:
                a.block(mat,colour,0,0,top*.5,1.,.121,top)
                a.block(87,trim,0,0,.075,1.,.151,.15)
                a.block(-87,trim,0,0,top-.059,1.,.149,.119)
                if not short:a.block(-87,tone(trim,.78),0,0,.912,1.,.132,.066)
            return a
        q.model(('wall',colour,trim,glass,top,short,mat),compose,c,0.,0.,0.,13,size=(w,1.,1.),dry=True)
        if glass:
            n=max(1,round(w/1.81))
            for u in np.linspace(left,right,n+1):
                q.model(('mull',trim,top),lambda:plank(91,trim,.061,.112,top),u,0,top*.5,k=13,dry=True)
    start=0.
    for delta,width in gaps:
        # A door has a fixed clear reveal and swing, even in a wider opening.
        # Positive leaf opens to the left of a directed wall in plan (+Y).
        if leaf:width=1.639
        assert delta-width*.5>=start and delta+width*.5<=length and top>2.39,(delta,width,length,top)
        plaster(start,delta-width*.5)
        head=2.538 if leaf else 2.35
        assert top>head
        def trimout():
            a=Shape();a.block(mat,colour,0,0,(top+head)*.5,width,.123,top-head)
            a.block(87,trim,0,0,head+.025,width+.151,.191,.103)
            for i in (-1.,1.):a.block(87,trim,i*width*.5,0,head*.5,.104,.19,head+.02)
            return a
        q.model(('lintel',width,colour,trim,top,mat,head),trimout,delta,0,k=13,dry=True)
        if leaf:
            direction=1 if leaf>0 else -1
            colourway=plot.key%2
            q.door(('room',trim,colourway),delta+direction*.744,0.,0.,direction*pi*.5,
                   lambda:entrance(87,trim,style=colourway),inside=True)
        start=delta+width*.5
    plaster(start,length)


def pieces(p,line):
    # Explicit colourways keep the cut list small without enforcing a
    # floor plan. Turn counts are in quarter revolutions around the foot.
    for row in line:
        name,x,y,*rest=row
        theta=rest[0]*pi*.5 if rest else 0.
        k=(rest[1] if len(rest)>1 else p.key)%5
        if name.startswith('.'):detail(p,name[1:],x,y,theta,k)
        else:make(p,name,x,y,theta,var=k)

def bedding(p,w,d,style,seed,private=True,side_entry=0.):
    # Unit faces -Y, access in the centre of the front third.
    assert w>=4.01 and d>=4.16,(style,w,d)
    v=seed%5
    cloth=FABRIC[(seed+1)%8]
    left,right=-w*.5+.58,w*.5-.58
    if style=='twin' and side_entry and d<7.05:
        # Short bedrooms have no clear aisle past a bed across the sill.
        # Put both headboards on the exterior flank, with one shared lamp.
        flank=-side_entry*(w*.5-1.333)
        for i,t in enumerate((.234,.766)):
            pieces(p,[('single',flank,d*t,side_entry,v+i)])
        pieces(p,[('.nightstand',-side_entry*(w*.5-.648),d*.5,side_entry,v)])
        pieces(p,[('coat',side_entry*.416,.547,2,v)])
        p.checkpath('twin'+str(seed),[(side_entry*(w*.5-1.21),d*.5,0.),(flank,d*.5,0.)])
    elif style in ('bunks','twin','cot','studio'):
        alternative='single' if style=='twin' else 'cot' if style=='studio' else style
        gap=min(w*.28,w*.5-.873)
        pieces(p,[(alternative,-gap,d-1.357,0,v),(alternative,gap,d-1.357,0,v+1),('.nightstand',0,d-.627)])
        if style=='bunks':
            for sign in (-1,1):
                pieces(p,[('locker',sign*(w*.5-.461),1.111,-sign,v)])
        elif style=='studio':
            pieces(p,[('drawing',left,1.464,1,v),('stool',left+1.,1.446,-1),('shelf',right,1.367,-1)])
        elif side_entry:
            # This room has a side entrance on the corridor wall.
            # Keep the full arc of the leaf and the two approach points clear.
            pieces(p,[('coat',-side_entry*right,1.186,side_entry,v),
                      ('bench',.0,.626,2,v)])
        else:
            pieces(p,[('coat',left,1.371,1,v),('bench',right,1.509,1)])
    else:
        offset=.28*(-1 if seed%2 else 1) if w>=4.61 else 0.
        wide=style in ('grand','queen')
        pieces(p,[(style,offset,d-1.398,0,v)])
        for side in (-1.,1.):
            pieces(p,[('.nightstand',offset+side*(1.392 if wide else .951),d-.654,0,v)])
        if d>5.31:
            if style=='grand':
                pieces(p,[('bench',offset,d-2.983,0,v),('.rug',offset,d-2.923,0,v)])
            else:pieces(p,[('.rug',offset,d-3.174,0,v)])
        if side_entry:
            # Put the dressing glass on the perpendicular wall. Glass
            # faces the room and never covers the door handle or latch.
            pieces(p,[('coat',-side_entry*right,1.166,side_entry,v),
                      ('.mirror',-side_entry*.368,.186,2,v)])
            if d>=6.28:
                pieces(p,[('club',-side_entry*(right-.231),2.699,side_entry*1.31,v)])
        elif seed%3==0 and d>5.1:
            pieces(p,[('desk',left,1.554,1,v),('chair',left+.845,1.554,-1,v),('case',right,1.408,-1)])
        elif seed%3==1 or not private:
            pieces(p,[('club',right-.126,1.256,-1.345,v),('coat',left,1.355,1,v),('.mirror',right+.344,1.956,-1)])
        else:
            pieces(p,[('coat',right,1.45,-1,v),('wash',left,1.519,1,v)])
        if private and w>5.14:
            pieces(p,[('planter',left,d-.833,0,v)])
    if d>5.1:
        p.model(('hanging',v),lambda:plank(97,cloth,1.604,.044,.42),0,d-.282,1.502,k=13,dry=True)
    light(p,0,d*.51,3.079,'tube' if style in ('bunks','cot') else 'lamp')

def washroom(p,w,d,upmarket=False):
    assert w>=2.384 and d>=2.64
    marble=plank(85,MIST,w-.1,d-.139,.031)
    p.put(marble,0,d*.5,-.002,k=13,dry=True)
    x=w*.5-.676
    pieces(p,[('.vanity',-x,d-.584),('.wc',x,d-.651)])
    if d>3.72:
        pieces(p,[('.tub' if upmarket else '.shower',-x,d-2.334,1)])
        if w>=3.67:pieces(p,[('.washer',x+.135,1.514,-1)])
    light(p,.0,d*.54,3.075,'tube')

def galley(p,w,d,seed,full=True):
    assert w>=3.79 and d>=3.22
    names=['.range','.sink','.chiller']
    if w>4.949:
        names.insert((seed//3)%3,'.larder')
        if seed%3==1:names[0],names[1]=names[1],names[0]
    if seed%2:names.reverse()
    total=1.386*(len(names)-1)+.843
    offset=(((seed*7+p.key)%3)-1)*min(.611,max(.0,(w-total)*.5-.26))
    # Just the wall return at worktop height. No opaque board, wall cabinet
    # or extractor may span the bedroom-wing or kitchen glazing.
    backing=plank(89,tone(CREAM,.87),total,.218,.094)
    p.put(backing,offset,d-.258,.871,k=13,dry=True)
    u=-total*.5+offset
    for j,n in enumerate(names):
        size=.843 if n=='.chiller' else 1.386
        pieces(p,[(n,u+size*.5,d-.681,0,seed)])
        u+=size
    if d>=4.674 and full:
        if w>=5.41:
            dining(p,0,d-3.172,seat=('dine','chair','bent')[seed%3],people=4,var=seed%5)
            pieces(p,[('kitchen',w*.5-.516,d-3.642,-1,seed),('basket',-w*.5+.822,d-2.288,1)])
        else:
            pieces(p,[('meal',-w*.5+1.212,d-2.965,1),('chair',-w*.5+1.981,d-3.46,-1),
                      ('chair',-w*.5+1.981,d-2.51,-1),('kitchen',w*.5-.516,d-2.988,-1,seed)])
    light(p,0,d-1.66,3.079,'tube')

def lounge(p,w,d,seed,focus='screen',open_side=False):
    assert w>=4.12 and d>=3.92
    pieces(p,[('sofa',0,d-.819,0,seed),('.rug',0,d-2.042,0,seed),
              ('.tea',0,d-2.071,0,seed)])
    side=(-1.,1.)[(seed//2)%2]
    if d>4.55:
        pieces(p,[('.'+focus if focus in ('hearth','screen') else focus,0,.784 if focus=='hearth' else .567,2,seed)])
    if not open_side and w>5.17:
        pieces(p,[('club',side*(w*.5-.901),d-2.342,-side*1.24,seed+2)])
    if w>4.54:pieces(p,[('planter',-side*(w*.5-.762),d-.792,0,seed)])
    light(p,0,d-1.938,3.07,'pendant' if seed%2 else 'lamp')

def deskwork(p,w,d,k,craft='desk',corner=True):
    assert w>=3.54 and d>=3.811
    v=k%5
    mode=(p.key*3+k*7+int(w*3.77))%5
    if corner and mode<3 and d>=5.732 and w>=4.235:
        side=-1. if mode==1 else 1.
        y=(.504 if mode!=1 else .539)*d
        x=(w*.5-.746)*side
        pieces(p,[(craft,x,y,-side,v),('chair' if mode==0 else 'bent',x-side*1.013,y+.116,side,v)])
        if mode==2:
            pieces(p,[('bench',.309,d-.798,0,v),('bookcase',-w*.5+.517,d-1.091,1,v),
                      ('locker',-w*.5+.616,1.492,1,v),('flowers',w*.5-.816,1.119,0,v)])
        else:
            r=-side*(w*.5-.534)
            pieces(p,[('case' if mode==0 else 'archive',r,d-1.275,side,v),
                      ('shelf' if craft=='desk' else 'supply',r,1.262,side,v),
                      ('drawing' if mode==0 else 'desk',.0,d-.775,0,v),('stool',.0,d-1.657,0,v)])
        light(p,x-side*.811,y,3.076,'tube' if mode else 'lamp')
        return
    pieces(p,[(craft,-.306,d-.693,0,v),('bent',-.071,d-1.528,2,v),
              ('bookcase' if craft=='desk' else 'supply',w*.5-.557,d-2.966,-1,v),
              ('case',-w*.5+.593,d-2.624,1,v)])
    if d>5.72:pieces(p,[('bench',-w*.5+.66,1.296,-1),('planter',w*.5-.826,1.601,0,v)])
    light(p,0,d-1.61,3.076,'tube')

def bedwing(p,mid,w,d,side,k,purpose,tag,tiled=False):
    # Each wing is entered from the cross hall. The bathroom is a room
    # with a clear floor, tap, vanity and sanitary fittings.
    x=mid+w*side*.5
    room=p.shift(x)
    if purpose in ('cot','queen','grand','single','studio','bunks','twin','mattress'):
        bedding(room,w,d,purpose,k)
    elif purpose in ('drawing','desk','repair'):deskwork(room,w,d,k,purpose)
    elif purpose in ('library','screen','hearth'):
        lounge(room.shift(w*.5,d*.5+.399,0.,pi*.5),d-.798,w,k,'bookcase' if purpose=='library' else purpose,True)
    elif purpose=='kitchen':galley(room,w,d,k)
    elif purpose=='bath':
        # Private wet room behind a dressing lobby.
        divide(room,-w*.5,2.413,w*.5,2.413,[(w*.5,1.639)],colour=MIST,leaf=1)
        washroom(room.shift(0,2.413),w,d-2.413,tiled)
        pieces(room,[('locker',-w*.5+.53,1.217,-1,k),('coat',w*.5-.53,1.217,1,k)])
        room.checkpath(tag+'bath',[(0,.921,0),(0,3.56,0)])
    else:raise ValueError(purpose)
    room.test(tag+purpose,0,1.06)

def apartment(shell,level,seed,purposes,face='salon',office=False,luxe=False):
    # Straight front-to-back aisle across the stair approach, two side
    # wings, independent wet room. Width and depth depend on the household.
    a=shell.floor(level)
    w=shell.width;d=shell.depth
    assert 13.91<=w<=30. and d>=13.11 and not shell.flight_y
    label=shell.label+'l'+str(level)+'.'
    from homelife import livingfloor,corner,hearthside,workroom
    coast=DIST[a.key].coast
    mid=min(w*.5-4.64,2.211+(.0,.351,.195,.836,.483,.012)[(shell.code+level*3)%6])
    wide=w*.5-mid
    recess=min(max(0.,d-14.188),(.624,.0,1.261,.171,.49,1.022,.288)[(seed*5+1)%7])
    end=d-7.303-recess
    hue=FABRIC[(seed+2)%8]
    grounded=level==0
    core=shell.levels>1 or shell.roof
    for jj,side in enumerate((-1.,1.)):
        theme=purposes[jj]
        x=(mid+wide*.5)*side
        lane=mid*side
        openstay=theme in ('library','desk','screen','hearth') and seed%3>0
        if not openstay:
            divide(a,lane,end,w*.5*side,end,[(wide*.5,1.639)],colour=WHITE,trim=shell.s.trim,leaf=side)
        divide(a,lane,end,lane,d,colour=CREAM,trim=shell.s.trim)
        bedwing(a.shift(0,end),lane,wide,d-end,side,seed+jj*3+level,theme,label,luxe)
        a.checkpath(label+'room'+str(jj),[(x,end-1.,0),(x,end+1.13,0)])
    if not core:
        if shell.yard:
            pieces(a,[('basket',-1.511,d-.916),('coat',1.74,d-1.239,1),('bench',-1.735,d-3.956,-1)])
            a.checkpath(label+'garden',[(0,end-.6,0),(0,d-.8,0)])
        else:
            washroom(a.shift(0,end+2.67),mid*2,4.623,luxe)
            divide(a,-mid,end+2.67,mid,end+2.67,[(mid,1.639)],leaf=1)
            pieces(a,[('coat',mid-.534,end+1.331,1,seed),('basket',-mid+.668,end+1.475)])
            a.checkpath(label+'wet',[(0,end-.781,0),(0,end+3.942,0)])
    # Window wall gives each room a distinct long axis. Keep the middle of
    # the house clear even if the main entrance is offset.
    width=min(w*.5-4.965,(1.611,1.739,1.925,1.657,1.884,1.61)[(seed+level)%6])
    span=w*.5-width
    size=end-1.578
    assert size>=4.211 and span>=4.941
    mirror=(-1.,1.)[seed%2]
    for i,side in enumerate((mirror,-mirror)):
        x=side*(w*.5-span*.5)
        role=(('lounge','kitchen') if face=='salon' else
              ('drawing','kitchen') if face=='studio' else
              ('desk','lounge') if face=='work' else
              ('repair','kitchen') if face=='trade' else
              ('single','desk') if face=='share' else
              ('lounge','library') if face=='quiet' else
              ('twin','single') if face=='rent' else ('twin','kitchen'))[i]
        if role in ('kitchen','single','twin','drawing','repair','desk') or (seed+i)%4==0:
            divide(a,side*width,.02,side*width,size-.082,[(size*(.584 if seed%3 else .489),1.611+i*.124)],colour=CREAM,
                   trim=WOOD[seed%8],glass=role in ('drawing','desk','repair'),leaf=-side if role in ('single','twin') else 0)
        p=a.shift(x,size,0,pi)
        if role in ('lounge','library'):
            corner(p,span,size,seed,'bookcase' if role=='library' else
                   'hearth' if shell.s.style=='snow' else 'screen',coast,luxe)
        elif role in ('drawing','repair','desk'):workroom(p,span,size,seed,role,coast)
        elif role=='kitchen':hearthside(p,span,size,seed,coast,luxe)
        else:
            bedding(p,span,size,role,seed,side_entry=side)
            slot=.02+size*(.584 if seed%3 else .489)
            a.checkpath(label+'side'+str(i),[(0.,slot,0.),(side*(width+1.194),slot,0.)])
        if size>5.4 and role not in ('lounge','library'):
            pieces(a,[('.clock',x,.34,2,seed)])
        light(a,x,end-.844,3.07)
    livingfloor(shell,level,a,w,size,seed)
    light(a,0,end*.5,3.06,'pendant' if luxe else 'lamp')
    a.checkpath(label+'hall',[(shell.entry,1.26,0),(0,2.461,0),(0,end-.815,0)])
    a.checkpath(label+'side',[(-(mid+wide*.5),end-.792,0),(mid+wide*.5,end-.792,0)])
    if core:
        a.checkpath(label+'steps',[(0,end-.89,0),(0,end+.916,0)])
    if grounded:
        a.shot(str(shell.code)+'_entry',shell.entry,1.253,0,70 if mirror>0 else 115,-8,hour=13.8)
    if grounded or level==shell.levels-1:
        a.shot(str(shell.code)+'_room'+str(level),.089,end-.73,0,-42 if mirror>0 else -138,-12,hour=16.12)
    return shell

