"""Addresses of the four local crews. Street residents and club employees
are separate roles. Private parking is authored in the same approach frame
as the pedestrian way across the yards. No garage replaces a house entrance.
"""
import sys
from houses import create,frontage,porch
from homelife import upright,wardrobe,workroom
from restricted import *

CREWS=('','银湾家族','九街车会','灰脊机车帮','黑松寨')
MOTORS=('银帆礼宾轿车','涛线旅行跑车','寒汐越野车','九街低底盘车','烈鸥双门跑车',
        '灰脊巡航摩托','栎木豪华皮卡','沙原肌肉车','山猫运材皮卡','老岭越野车')
MOSS=srgb('506357')
VINE=srgb('43553e')
BONE=srgb('d9cbaf')
INK=srgb('19262d')
SHRIMP=srgb('df542e')
CARPET=srgb('7d3536')
LIME=srgb('c2cb7a')

def seal(g,j,x,y,z,r,rot=0.):
    a=Shape()
    tint=(None,BRASS,SHRIMP,CREAM,SULFUR)[j]
    back=(None,INK,NAVY,CARPET,MOSS)[j]
    a.pole(-91,tint,(0,-.021,0),(0,.066,0),r,n=32)
    a.pole(-91,back,(0,-.039,0),(0,-.018,0),r*.917,n=32)
    def stroke(u,v,s,t,d=.087):
        a.strut(-90,tint,(u*r,-.058,v*r),(s*r,-.058,t*r),r*d,.026)
    if j==1:
        for i in range(5):
            stroke(-.51+i*.23,-.18,-.51+i*.23,.668-i*.183)
        stroke(-.682,-.234,.591,-.234)
        stroke(-.371,-.463,.381,-.463)
    elif j==2:
        for a0,b0 in zip([(-.453,.546),(.293,.546),(.293,.006),(-.453,.006),(-.453,.546)],
                         [(.293,.546),(.293,.006),(-.453,.006),(-.453,.546),(-.453,.546)]):
            if a0!=b0:stroke(*a0,*b0,.153)
        stroke(.322,.15,.183,-.437,.15)
        stroke(.183,-.437,-.36,-.54,.152)
    elif j==3:
        for s in (-1.,1.):
            stroke(s*.658,.312,0,.012,.12)
            stroke(s*.55,.055,0.,-.26,.12)
            stroke(s*.323,-.303,0.,-.481,.12)
    else:
        stroke(0.,.73,0.,-.618)
        for s in (-1.,1.):
            for i in range(3):stroke(0.,.626-.301*i,s*(.265+i*.134),.133-.299*i)
    g.extend(a,(x,y,z),rot)

def parking(node,crew,number,model,bay=True,garaged=False):
    # Node faces along local +X, with the driver on the left. Both the
    # moving door and the pavement are tested at the actual alighting point.
    idx=crew*100+number
    n=850000+idx if bay else 860000+idx
    node.site(n,'park' if bay else 'vehicle',MOTORS[model],0.,0.,.067,0,extra=str(model))
    node.parcel(0,0,6.85,4.29,1)
    node.test('motor'+str(n),-.1,-1.891)
    node.test('hood'+str(n),3.167,0.)
    s=Shape()
    s.block(81,STAIN if crew!=1 else BONE,0,0,-.103,6.87,4.352,.325)
    for j in (-1,1):s.block(-96,CREAM,0,2.041*j,.063,6.174,.064,.007)
    s.block(81,INK,-2.837,0.,.149,.253,1.99,.182)
    if garaged:
        timber=87 if crew>2 else 91
        c=(None,INK,NAVY,OXIDE,NUT)[crew]
        for j in (-1.,1.):
            for x in (-3.25,3.145):
                s.block(timber,c,x,2.053*j,1.769,.178,.178,3.478)
                s.strut(timber,c,(x,2.053*j,2.813),(x*.761,2.053*j,3.422),.145)
            s.block(91,c,0,2.12*j,3.29,6.947,.133,.191)
        s.block(92 if crew>1 else 91,c,0,0,3.526,7.041,4.442,.228)
        s.block(-123,LAMP,0.,0.,3.405,1.287,.211,.03)
        s.block(92 if crew>1 else 85,c,-3.244,.0,1.741,.203,4.283,3.381)
        seal(s,crew,-3.125,0.,2.438,.621,pi*.5)
    node.put(s)
    if bay:node.shot('bay'+str(idx),4.99,-2.11,0.,157,-7,hour=6.61)

def apron(q,crew):
    # Continuous rolling surface. Grazing a corner of a slab with one
    # wheel must not put the axle back onto the original steep hillside.
    g=Shape()
    mat,c,paint=((106,INK,CREAM),(106,STAIN,SHRIMP),(106,STAIN,CREAM),(84,COAL,SULFUR))[crew-1]
    def panel(x,y,w,d,z):
        g.block(mat,c,x,y,z-.933,w,d,1.866)
        q.parcel(x,y,w,d,1)
    if crew==1:
        panel(0.,-1.391,9.547,111.7,.049)
        for i in range(-11,12):
            g.block(-120,BRASS,.0,i*4.321,.055,.079,1.618,.008)
            for m in (-1,1):
                g.block(-91,BONE,m*4.5,i*4.321,.055,.227,4.312,.007)
    elif crew==2:
        panel(-92.234,-58.41,18.67,57.19,.038)
        for i in range(5):
            for j in range(3):
                g.block(-120,paint,-96.+j*.611,-30.871-i*11.16,.043,.328,1.438,.009)
        for i in range(11):g.block(-120,BONE,-96.+i*1.727,-82.23,.043,1.128,.293,.008)
    elif crew==3:
        panel(5.364,-1.553,21.162,100.136,.046)
        for i in range(-10,11):
            for m in (-1,1):
                g.block(-120,paint,m*3.772,i*4.255,.054,.111,2.621,.009)
    else:
        # Right-angle hammerhead behind the stacking yard. Keep the
        # footpath to the mill and the loading strip clear of barriers.
        panel(13.96,-2.727,34.957,18.43,.051)
        # The approach road arrives from the forest just below the old
        # slab. Feather its exposed edge across both marked wheel tracks.
        from flights import ramp
        ramp(g,mat,c,6.74,-14.481,-.007,-11.942,.051)
        q.parcel(0.,-13.2115,6.74,2.539,1)
        panel(2.531,20.87,12.871,30.333,.05)
        panel(-15.211,36.164,48.92,21.54,.048)
        for i in range(-5,5):
            g.block(-120,paint,-15.32+i*4.633,44.491,.056,2.947,.134,.008)
    q.put(g)

def garage(q,crew,j,model,x,y,home=True,cover=False):
    p=q.shift(x,y,theta=pi if x>0 else 0.)
    parking(p,crew,j,model,home,cover)
    a=Shape()
    reach=abs(x)-3.44
    a.block(81,STAIN,reach*.5,.0,-.194,reach,4.062,.51)
    p.put(a)
    p.parcel(reach*.5,0,reach,4.063,1)

def reception_hall(p,w,d,seed,crew):
    side=1 if seed%2 else -1
    desk_x=side*(w*.5-3.34)
    checkout(p,desk_x,4.663,v=seed%5)
    pieces(p,[('shelf',desk_x,7.427,0,seed),('coat',side*(w*.5-.719),1.514,side,seed),
              ('bench',-desk_x,2.052,2,seed),('flowers',-desk_x+side*1.832,1.927,2,seed)])
    a=Shape()
    seal(a,crew,desk_x,8.414,2.12,.794)
    p.put(a,k=13,dry=True)
    divide(p,-w*.5+.157,8.534,w*.5-.157,8.534,[(w*.5-.157,2.14)],INK,BRASS,mat=87,leaf=1)
    p.checkpath('foyer'+str(seed),[(0,1.46,0.),(0,3.263,0.),(desk_x,3.263,0.)])
    p.checkpath('foyerback'+str(seed),[(0,3.41,0.),(0,10.31,0.)])
    light(p,0.,5.74,3.078,'pendant')
    return desk_x

def alleys(f):
    # The bowling lanes are solid maple strips with dark gutters, return
    # troughs, masking units and individual, slightly crowned pin decks.
    p=frontage(f,36,2,70.,24.89)
    b=Shell(p,3620,'loft',34.68,37.21,shop=True,inner=85).build(
        'club','老帆港保龄球馆',71,'银湾 · 十二分会',extra='银湾家族 帆港 老球馆 会所',hours=(10,24))
    walk(b.node,18.82,4.872)
    r=b.front
    reception_hall(r,b.width,b.depth,7,1)
    def pair():
        a=Shape()
        a.block(112,ASH,0.,0.,.031,1.42,19.3,.102)
        for j in range(17):
            a.block(-87,tone(CEDAR,.97),j*.064-.512,0,.083,.005,19.151,.005)
        for dx in (-.613,.613):
            a.block(91,INK,dx,0,.094,.14,19.3,.051)
        for i in range(4):
            for j in range(i+1):
                x=(j-i*.5)*.237;y=8.109+i*.216
                a.lathe(89,WHITE,(x,y,.084),[(.035,0),(.069,.057),(.051,.154),(.025,.229),(.025,.271),(.04,.319),(.023,.36),(.0,.368)],11)
                a.drum(-96,CARPET,x,y,.303,.029,.031)
        a.block(91,INK,0.,9.45,1.376,1.43,.326,2.77)
        a.block(87,NUT,0.,9.05,1.731,1.423,1.043,1.32)
        a.block(-123,LAMP,0,8.528,1.29,1.139,.031,.075)
        for i in range(7):
            a.block(-91,INK,(i-3)*.131,-7.186+abs(i-3)*.171,.092,.057,.057,.009,pi*.25)
        return a
    for side in (-1.,1.):
        for j in range(4):
            x=(j*1.706+1.572)*side
            r.model('lane',pair,x,25.634)
            if j%2:
                r.model('scoreboard',lambda:plank(91,INK,1.551,.167,.869),x-.811*side,15.513,2.481)
        for j in range(3):
            for n in range(4):
                a=Shape()
                a.globe(114,(PLUM,TEAL,DENIM,OXIDE)[n],(0.,0.,.213),.132,12)
                for k in range(3):a.globe(-114,BLACK,(.039*cos(k*2.1),.039*sin(k*2.1),.336),.016,n=7,rows=3)
                r.put(a,(1.86+j*1.982)*side,14.11+n*.317,k=13,dry=True)
            r.put(plank(91,DARK,.379,1.382,.136),(1.86+j*1.982)*side,14.541,.089,k=13)
        for j in range(2):make(r,'sofa',side*(2.231+3.054*j),10.91,pi,var=3)
        for j in range(4):make(r,'tube',side*3.576,17.+4.633*j)
        divide(r,8.1*side,8.54,8.1*side,37.011,[(3.63,1.93),(21.48,1.99)],NUT,BRASS,leaf=1,mat=87)
        if side<0:
            for j in range(4):dining(r,-12.153,13.71+j*5.175,seat='dine',var=3)
            r.model('clubkeys',lambda:upright(0),-12.551,35.98,k=13)
        else:
            lounge(r.shift(12.454,9.763),8.812,8.21,1,'bookcase')
            divide(r,8.1,18.1,17.161,18.1,[(4.728,1.95)],NUT,BRASS,leaf=1)
            for i in range(4):make(r,'archive',16.418,21.588+i*2.156,pi*.5,var=i+1)
            make(r,'desk',12.139,24.151,var=3)
            make(r,'club',12.143,25.18,pi,var=4)
            r.site(870101,'activity','银湾旧账本',12.137,22.85,0.,90,extra='ledger')
            r.test('ledger',12.137,22.85)
    r.shot('lanes',.58,12.641,0.,91,-1,hour=18.34)
    p.shot('oldalley',18.71,-22.662,.0,121,3,hour=11.2)
    for j,model in enumerate((0,1,2,0,1)):
        node=lot(island_plots(f,36),2,(48.,55.,62.,78.,85.)[j],14.69).shift(theta=-pi*.5)
        parking(node,1,j,model,False)


def gazebo(q,d,hue,small=False):
    a=Shape()
    n=6 if small else 10
    for s in (-1.,1.):
        for x in (-1.,1.):
            a.block(90,hue,x*2.171,s*d*.413,1.521,.162,.222,3.133)
    for j in range(n):
        y=d*((j+.5)/n-.5)
        a.block(87,hue,0,y,3.123,5.376,.157,.227)
    for x in (-1.,1.):a.block(87,hue,x*2.172,0.,2.965,.226,d+.331,.19)
    q.put(a)
    q.parcel(0.,0.,5.261,d+.311,1)
    make(q,'sofa',0.,d*.5-.831,var=3,k=10)
    detail(q,'tea',0.,d*.5-1.973,0,2)
    for s in (-1.,1.):
        make(q,'club',s*1.611,-d*.5+.974,s*pi*.79,var=1,k=10)
        make(q,'palm',s*1.816,d*.5-1.633,var=1,k=10)

def belvedere(b,v):
    # Offset glass-sided bays, copper fins, travertine and pergolas. Keep
    # the principal entrance and the garage driveway distinct.
    p=b.node
    w=b.width;d=b.depth
    s=-1 if v%2 else 1
    c=(INK,NUT,MOSS,BRONZE,STAIN)[v]
    if v in (0,1,3):
        for n in range(1,b.levels):
            a=Shape()
            length=(.396+.075*(n%3))*w
            x=s*(w*.5-length*.5)
            out=1.559+n%2*.672
            a.block(85,BONE,x,-out*.5,-.143,length,out,.221)
            for j in (-1.,1.):
                end=x+j*(length*.5-.093)
                a.block(91,c,end,-out+.153,.512,.094,.157,1.027)
                a.block(111,GLAZE,end,-out*.5,.512,.034,out-.143,.914)
                a.block(-90,BRASS,end,-out*.5,1.026,.069,out,.071)
            a.block(111,GLAZE,x,-out+.184,.532,length-.164,.034,.926)
            a.block(91,c,x,-out+.184,1.028,length,.079,.081)
            a.block(-123,LAMP,x,-out+.047,-.151,length-.146,.041,.038)
            # These shallow balconies are planters. The rooftop pool and
            # leisure deck have their own doors and a full return stair.
            a.block(85,STAIN,x,-out*.52,.194,length-.672,.795,.427)
            a.block(-100,NUT,x,-out*.52,.416,length-.746,.713,.047)
            b.floor(n).put(a)
            for j in range(8):
                make(b.floor(n),'flowers',x+(j-3.5)*(length-.822)/8,-out*.521,z=.447,var=j%5,k=10)
    if v in (2,4):
        a=Shape()
        for x in np.linspace(-w*.5-.17,w*.5+.17,8):
            if abs(x)<2.121:continue
            a.block(81,BONE,x,-.978,1.546,.294,1.724,3.121)
            a.block(-91,c,x,-1.85,1.572,.246,.065,2.651)
        a.block(85,BONE,0.,-1.18,3.112,w+1.787,2.638,.271)
        p.put(a)
    f=Shape()
    for j in range(9):
        y=3.59+.454*j
        f.block(90,c,-s*(w*.5+.286),y,b.levels*RISE*.5,.522,.143,b.levels*RISE+.703)
    for side in (-1.,1.):
        x=side*(w*.5-.841)
        f.pole(85,b.s.field,(x,-6.737,.0),(x,-6.737,1.632),.383,n=9)
        f.globe(-123,LAMP,(x,-6.737,1.834),.246)
        f.block(85,BONE,(x+side*1.813)*.5,-6.737,.439,abs(x)-2.155,.318,.903)
        f.block(91,c,(x+side*1.813)*.5,-6.737,.922,abs(x)-2.071,.343,.083)
    p.put(f)
    if v==1:
        sealwall=Shape()
        seal(sealwall,1,4.272,-6.957,.623,.322)
        p.put(sealwall)
    # Long hedges and stone coping stop short of the upper terraces.
    p.parcel(0,-4.,w,7.944,1)
    for side in (-1.,1.):
        for j in range(6):
            make(p,'flowers',side*(2.668+j*(w*.5-3.798)*.181),-6.162,var=(j+v)%4,k=10)
    p.test('gate'+str(b.code),b.entry,-6.731)
    if d>=18.:
        gazebo(p.shift(-3.742,d+4.982),6.52,c)
        for j in (-1.,1.):make(p,'palm',3.53+j*1.16,d+5.43,var=1,k=10)

def silver(f):
    q=hamlet(f,'银湾台',pi*.5)
    apron(q,1)
    f.sites(3679,36,'district','银湾台',q.at(0.,1.4,.045),0.,'银湾家族 豪宅区 山坡别墅 车库')
    # Four hillslope residences and the main house. Roads front both
    # rows, with a drive on the corner of each lot.
    layouts=[
        (-20.5,-35.,'villa',3,22.,18.6,'spa','品蓝台'),
        (21.43,-24.,'terra',2,28.,19.89,'spa','灯叶馆'),
        (-19.48,-2.6,'modern',3,24.7,18.04,'','银湾别苑'),
        (20.92,23.81,'reef',4,27.2,20.62,'spa','帆影宅'),
        (-19.565,32.396,'villa',2,21.83,17.64,'balcony','红铜小筑')]
    for j,(x,y,skin,level,w,d,perk,title) in enumerate(layouts):
        s=1 if x>0 else -1
        p=q.shift(x,y,theta=-s*pi*.5)
        use=(skin,level,w,d,('salon','quiet','work','studio','salon')[j],
             ('desk','library','grand','screen','drawing')[j],'bath',perk)
        b=create(f,36,3670+j,p,use,title,278+j,61+j,'manor','银湾台',abs(x)-5.6,False)
        belvedere(b,j)
        p.shot('villa'+str(j),3.026,-15.141,.0,97,11,hour=16.828)
        g=(0,1,2,0,1)[j]
        garage(q,1,j,g,s*(23.81+(j%3)*1.66),y+(w*.5+3.556)*(-1 if j==1 else 1),cover=True)
    q.shot('silver',0.,-49.73,12.392,93,-12,hour=14.1)
    alleys(f)
    f.pack('Heights')

def auditorium(q):
    p=q.shift(-65.,-61.)
    # The old drive-in has an exposed lattice structure and a sloped
    # projection hood. Physical supports allow walking around the screen.
    g=Shape();far=Shape()
    for detail_level,lod in enumerate((far,g)):
        lod.block(91,INK,0.,-28.,10.64,30.24,.581,13.06)
        lod.block(96,BONE,0.,-27.635,10.68,29.271,.113,12.167)
        for x in (-13.36,-4.53,4.53,13.36):
            lod.block(91,OXIDE,x,-28.476,8.325,.384,.566,16.66)
            lod.strut(91,OXIDE,(x,-33.71,0.),(x,-28.545,13.226),.344)
            if detail_level:
                for j in range(4):
                    z=.445+j*2.66
                    lod.strut(-91,OXIDE,(x,-33.62+z*.383,z),(x,-28.5,z+2.62),.111)
    for j in range(3):
        size=3.48+j*1.43
        g.pole(-96,(CARPET,SHRIMP,INK)[j],(0,-27.51+j*.024,10.68),(0,-27.509+j*.024,10.68),size*.5,n=32)
    seal(g,2,0.,-27.441,10.68,2.542,pi)
    g.block(92,OXIDE,0,-28.255,17.391,31.273,1.65,.26)
    p.pair(g,far)
    p.parcel(0,-2.45,54.,69.,1)
    s=Shape()
    s.block(81,STAIN,0.,0.,-.161,52.11,54.068,.413)
    for j in range(4):
        for i in range(8):
            x=(i-3.5)*5.719;y=(j-1.5)*12.427
            s.block(-96,BONE,x+2.672,y,.051,.091,6.55,.009)
            s.block(91,INK,x+2.084,y-2.227,.65,.131,.14,1.224)
            s.block(91,OXIDE,x+2.084,y-2.21,1.292,.347,.246,.338)
            for k in range(4):s.block(-91,INK,x+2.084,y-2.073,1.193+k*.064,.236,.037,.022)
    p.put(s)
    for j,m in enumerate((3,4,1,3)):
        node=p.shift((j-1.5)*5.719,-6.2135,0.,-pi*.5)
        parking(node,2,j,m,False)
    p.shot('motorscreen',0.,22.441,.0,-90,9,hour=18.56)
    p.test('film',0,-12.72)

def basketball(p):
    s=Shape()
    s.block(81,TEAL,0.,0.,-.164,16.73,29.112,.439)
    for sign in (-1.,1.):
        s.block(-96,BONE,7.502*sign,0.,.06,.071,28.057,.013)
        s.block(-96,BONE,0.,14.*sign,.06,15.087,.078,.013)
        s.block(-96,OXIDE,0.,11.21*sign,.067,4.766,5.564,.018)
        s.pole(91,STAIN,(0.,14.321*sign,.0),(0.,14.321*sign,3.793),.085)
        s.block(91,BONE,0.,12.816*sign,3.532,1.832,.082,1.041)
        s.strut(91,COAL,(0.,12.812*sign,3.549),(0.,14.321*sign,2.14),.123)
        center=np.array([0.,12.441*sign,3.05])
        for j in range(18):
            a1=j*pi/9;a2=a1+pi/9
            uv=lambda a,r:np.array([cos(a)*r,sin(a)*r,0])
            s.pole(-91,SHRIMP,center+uv(a1,.228),center+uv(a2,.228),.021,n=5)
            s.pole(-96,PAPER,center+uv(a1,.227),center+uv(a2+.319,.17)-[0.,0.,.381],.007,n=4)
            if j<9:
                s.strut(-96,BONE,uv(a1,.0)+[-6.241*cos(a1),sign*(12.22-6.24*sin(a1)),.076],
                    [-6.241*cos(a2),sign*(12.22-6.24*sin(a2)),.076],.063,.008)
    s.block(-96,BONE,0,0,.078,15.036,.074,.014)
    s.globe(114,SHRIMP,(3.986,-7.153,.207),.138,12)
    p.put(s)
    p.parcel(0,0,17.,30.,1)
    p.site(4013,'court','炉湾露天球场',0.,0.,.084,90,extra='九街 篮球场')
    p.shot('basketball',-6.361,9.318,0,-64,5,hour=14.2)


def bodyshop(b,crew):
    p=b.front
    pieces(p,[('repair',-4.622,2.618,1),('stool',-3.454,2.78),('supply',-4.763,6.153,1),
        ('desk',3.255,8.675),('box',4.418,1.876),('lamp',.165,4.37),('bench',2.61,1.233)])
    def bench():
        a=Shape()
        for s in (-1.,1.):
            a.block(91,NAVY,s*1.61,.0,1.36,.312,.302,2.669)
            a.block(-91,SHRIMP,s*1.61,.0,1.39,.344,.332,.161)
            for j in (-1.,1.):
                a.strut(91,SULFUR,(s*1.61,0.0,.131),(s*.717,j*1.347,.131),.103,.084)
                a.drum(91,INK,s*.717,j*1.347,.133,.126,.089)
        a.block(91,OXIDE,0.,0.,2.56,3.434,.298,.133)
        return a
    p.model('jack',bench,0.,5.714,0.,0.,13,dry=True)
    p.test('carjack'+str(b.code),0,5.628)
    a=Shape()
    for i in range(3):
        a.lathe(114,INK,(0.,0.,.241*i),[(.214,.0),(.333,.0),(.379,.04),(.379,.205),(.35,.24),(.221,.24),(.214,.0)],19)
        for j in range(15):
            angle=j*pi*2/15
            a.block(-114,COAL,.373*cos(angle),.373*sin(angle),.241*i+.114,.023,.1,.156,angle)
    p.model('tires',lambda:a,2.8,4.501)
    p.model('tires',lambda:a,-3.101,8.513)
    badge=Shape();seal(badge,crew,0.,b.depth-.241,1.635,.956)
    p.put(badge,k=13,dry=True)
    p.shot('service'+str(b.code),1.346,1.514,0.,105,-8,hour=15.22)

def ninth(f):
    q=island_plots(f,40)
    apron(q,2)
    auditorium(q)
    basketball(q.shift(-23.7,-73.391))
    b=Shell(q.shift(-66.,-15.837,theta=pi),4010,'loft',24.238,12.32,shop=True,inner=81).build(
        'theatre','炉湾汽车影院',25,'九街 · 露天放映',extra='老车厂 汽车影院 九街车会 车展',hours=(10,24))
    walk(b.node,8.62)
    reception_hall(b.front,b.width,b.depth,4,2)
    for s in (-1.,1.):
        for j in range(2):
            x=s*(3.267+j*4.123)
            showtable(b.front,'lounge',x,10.343,v=j)
    a=Shape();seal(a,2,-5.,-.327,1.329,.731)
    b.front.put(a)
    b.front.site(870201,'activity','车会日程牌',-5.,-1.742,0.,90,extra='roadshow')
    for s in (-1.,1.):
        for j in range(2):make(b.front,'club',-4.617+s*1.281,5.317+1.223*j,pi*.5*s,var=j+1)
    b=Shell(q.shift(-40.151,-15.836,theta=pi),4011,'rust',14.623,11.161,inner=81).build(
        'repair','九街修车铺',283,'钣金 · 喷涂',extra='证人 旧车厂',hours=(7,21))
    walk(b.node,8.84)
    bodyshop(b,2)
    create(f,40,4012,q.shift(-21.64,-16.418,theta=pi),('brick',3,16.,16.2,'trade','desk','bath','balcony'),
           '旧车厂公寓',284,56,'home','九街',8.844)
    a=Shape()
    # Separate corrugated garage wing behind the repair shop with painted
    # chevrons, oversize window lights and an illuminated pedestrian entrance.
    b=Shell(q.shift(-23.136,-39.18,theta=pi),4014,'precast',14.1,9.371,inner=81).build(
        'club','九街车会',285,'旧车厂 · 北库',extra='九街车会 台球 篮球 车展')
    walk(b.node,6.45)
    for i in range(7):
        a.block(91,INK,4.16,0,.254+i*.317,4.647,.513,.321)
        a.block(-96,SHRIMP,2.526+i*.178,-.266,.244+i*.317,.897,.034,.319)
        a.block(-96,BONE,4.254+i*.178,-.266,.244+i*.317,.334,.034,.319)
    b.front.put(a)
    lounge(b.front.shift(-3.56,.379),6.405,8.049,7,'screen')
    dining(b.front,3.471,4.211,seat='bent',people=4,var=2)
    for j,m in enumerate((3,4,1,3)):
        node=q.shift(-98.43,-36.43-11.16*j)
        parking(node,2,j,m,True,True)
    q.shot('cinema',-32.,-11.521,17.781,-118.,-16,hour=16.77)
    f.pack('Ninth')

def forecourt(q):
    p=q.shift(19.1,1.64)
    a=Shape()
    for j in (-1.,1.):
        a.block(91,STAIN,0.,5.413*j,2.302,.437,.52,4.809)
        a.block(91,OXIDE,0.,5.413*j,1.725,.491,.58,1.934)
        a.block(91,INK,0.,5.413*j,4.27,7.671,.302,.255)
        for s in (-1.,1.):
            a.block(-123,LAMP,s*2.679,5.41*j,4.373,.326,2.641,.054)
    a.block(92,CREAM,0.,0.,4.611,12.461,19.47,.382)
    a.block(91,CARPET,0.,0.,4.624,12.633,19.619,.298)
    a.block(-91,SULFUR,0.,0.,4.519,12.691,19.698,.05)
    a.block(81,STAIN,0,0,-.286,15.816,22.74,.722)
    p.put(a)
    p.parcel(0.,0.,16.,24.,1)
    def pump():
        a=Shape()
        a.block(81,STAIN,0.,0.,.094,1.211,2.191,.233)
        a.block(91,CARPET,0.,0.,.636,.603,.782,.915)
        a.block(91,BONE,0.,0.,1.484,.561,.714,1.0)
        a.block(91,CARPET,0.,0.,1.926,.682,.798,.264)
        for side in (-1.,1.):
            a.block(-91,INK,.278*side,0.,1.518,.028,.617,.294)
            for j in range(4):a.block(-123,LAMP,.311*side,j*.099-.147,1.527,.014,.066,.167)
            a.pole(-91,NAVY,(.22*side,-.46,1.73),(.249*side,-.693,1.29),.036)
            for j in range(10):
                v1=j*pi*.1
                loop=lambda v:(side*(.199+.478*sin(v)),-.43-.155*cos(v),1.163-.686*sin(v))
                a.pole(-114,INK,loop(v1),loop(v1+pi*.1),.028,n=6)
        return a
    for i in (-1.,1.):
        p.model('pump',pump,0,3.072*i,.074,k=10)
        p.checkpath('pumps',[(3.38*i,-9.26,.036),(3.38*i,9.334,.036)])
    p.sign(286,'灰脊驿站','旧公路 · 燃油',-6.38,0.,4.589,5.73,.84,-pi*.5,bg='782f24')
    p.shot('filling',-8.63,12.13,.0,-51,5,hour=17.19)

def grey(f):
    q=hamlet(f,'灰脊驿站')
    apron(q,3)
    forecourt(q)
    b=Shell(q.shift(29.677,-.99,theta=-pi*.5),2570,'kiosk',16.1,11.184,shop=True).build(
        'shop','灰脊公路商店',287,'补给 · 旧公路',hours=(5,24))
    checkout(b.front,4.318,4.165,v=3)
    for i,kind in enumerate(('shoes','radio','shoes')):
        rack(b.front,kind,-5.941+i*1.785,4.199,pi*.5,v=i)
    dispenser(b.front,-6.79,9.34,v=2)
    walk(b.node,5.413)
    b=Shell(q.shift(19.676,-29.167,theta=-pi*.5),2571,'timber',22.4,18.486,inner=112).build(
        'club','灰脊骑手酒馆',288,'灰脊机车帮 · 旧公路',extra='灰脊机车帮 机车帮 驿站',hours=(11,24))
    p=b.front
    reception_hall(p,b.width,b.depth,3,3)
    for s in (-1.,1.):
        for j in range(2):
            dining(p,s*(2.181+j*5.821),12.106,seat='bent',var=j)
            make(p,'bench',s*(2.112+j*4.281),17.437,var=j)
    p.shot('riders',.0,9.856,0.,122,-3,hour=19.45)
    walk(b.node,11.32)
    b=Shell(q.shift(41.22,-28.12,theta=-pi*.5),2572,'rust',14.516,10.59,inner=81).build(
        'repair','灰脊旧车房',289,'机车 · 引擎')
    bodyshop(b,3)
    b=create(f,25,2573,q.shift(23.31,30.48,theta=-pi*.5),('winery',3,25.7,22.6,'quiet','library','bath','balcony'),
             '山脊庄园',290,133,'manor','梨丘庄园',16.281)
    for j,model in enumerate((5,6,7,5)):
        parking(q.shift(14.329,16.434+j*7.863,theta=pi),3,j,model,True,False)
        parking(q.shift(12.973,-21.46-j*7.47,theta=pi),3,j,model,False,False)
    q.shot('roadhouse',-7.274,-43.972,11.46,54.,-17,hour=13.551)
    f.pack('Ridge')


def boom(p):
    # Idle cable winch and the rail fed to the saw mouth.
    a=Shape()
    for sign in (-1.,1.):
        a.block(91,COAL,sign*1.37,2.737,1.127,.346,.741,2.267)
        a.block(91,SULFUR,sign*1.37,2.737,1.507,.377,.759,.371)
        wheel(a,sign*.819,2.737,1.436,1.126,91,OXIDE)
    a.pole(91,OXIDE,(-1.739,2.737,1.436),(1.739,2.737,1.436),.318)
    for j in range(17):a.pole(-91,INK,(j*.077-.684,2.737,1.436),(j*.077-.627,2.737,1.436),.613)
    for j in range(5):
        h=j*1.744
        for s in (-1.,1.):
            a.strut(91,OXIDE,(s*1.721,4.,h),(s*1.721,4.,h+1.763),.318)
            a.strut(-91,OXIDE,(s*1.721,4.,h),(-s*1.721,4.,h+1.744),.076)
            if not j:a.strut(91,OXIDE,(1.73*s,1.948,.0),(1.724*s,4.01,5.174),.163)
    a.block(91,COAL,0.,4.,8.419,5.141,.624,.317)
    wheel(a,0.,4.,8.818,.805,91,SULFUR)
    a.pole(-91,INK,(0,3.238,8.822),(0,2.013,1.475),.07)
    a.pole(-91,INK,(0,4.,9.627),(0,21.226,.312),.047)
    a.block(91,COAL,0.,21.241,.388,1.029,.871,.683)
    p.put(a)
    p.parcel(0,11.,4.623,23.,1)

def pine(f):
    q=hamlet(f,'黑松寨',pi*.5)
    apron(q,4)
    def lumber(v):
        a=Shape()
        for j in range(v):
            for k in range(v-j):
                x=(k-(v-j-1)*.5)*.547;z=.241+j*.452
                c=(NUT,CEDAR,CHAR)[(v+j+k)%3]
                start=-2.483+.161*sin(j*1.73+k*2.214)
                a.pole(86,c,(x,start,z),(x,2.671,z),.271,.226,n=12)
                a.pole(-87,ASH,(x,start-.015,z),(x,start,z),.239,n=13)
                for t in range(3):
                    a.pole(-87,(NUT,CEDAR,ASH)[t],(x,start-.026-t*.006,z),(x,start-.019-t*.005,z),.173-t*.047,n=14)
                a.pole(-87,ASH,(x,2.671,z),(x,2.695,z),.2,n=11)
        return a
    b=Shell(q.shift(-17.3,9.,theta=pi*.5),1870,'timber',24.584,19.23,inner=81).build(
        'yard','黑松寨旧锯木场',291,'林线 · 机房',extra='云杉谷 黑松寨 山林强盗 林场 机房')
    p=b.front
    walk(b.node,13.422,c=STAIN)
    divide(p,-12.129,11.838,12.12,11.838,[(7.926,1.83),(16.296,1.93)],NUT,COAL,leaf=1,mat=86)
    for s in (-1.,1.):
        a=Shape()
        a.block(92,STAIN,.0,.0,.453,1.311,6.917,.906)
        a.block(91,SULFUR,.0,.0,.818,1.394,6.986,.117)
        for j in range(15):a.pole(-91,COAL,(-.688,j*.461-3.241,.939),(.688,j*.461-3.241,.939),.081,n=8)
        a.pole(91,STAIN,(-.044,.0,1.138),(.044,.0,1.138),.641,n=26)
        for j in range(31):
            t=2*pi*j/31
            a.strut(-91,CRUST,(.0,.583*cos(t),1.138+.583*sin(t)),(.0,.692*cos(t+.03),1.138+.692*sin(t+.03)),.082)
        p.put(a,s*5.119,5.437,k=13,dry=True)
        p.model('littlemill',lambda:lumber(3),s*9.692,4.854,k=13)
        make(p,'repair',s*9.534,15.63,var=2)
        make(p,'tube',s*4.272,7.32)
        make(p,'box',s*6.376,17.4,var=2)
        p.checkpath('sawmill',[(0.,1.725,0.),(0.,10.,0.),(4.2*s,10.,0.),(4.2*s,16.149,0.)])
    p.shot('mill',0.,2.278,0.,49,-4,hour=15.67)
    a=Shape();seal(a,4,-4.35,-.218,1.843,.887)
    p.put(a)
    b=Shell(q.shift(15.78,20.41,theta=-pi*.5),1871,'rust',15.773,10.671,inner=81).build(
        'utility','停运索道机房',292,'旧林班 · 绞车')
    bodyshop(b,4)
    boom(q.shift(33.136,5.16))
    b=create(f,18,1872,q.shift(18.988,-25.24,theta=-pi*.5),
        ('pine',2,20.6,17.431,'dorm','bunks','bath','log'),'黑松林场班舍',293,42,'home','林场宿舍',14.55)
    create(f,18,1873,q.shift(-19.13,-21.323,theta=pi*.5),
        ('timber',1,19.19,15.766,'trade','bunks','repair','porch'),'猎人木屋',294,52,'home','北坡',13.85)
    hut=Shell(q.shift(-11.716,-39.68,theta=pi*.5),1874,'kiosk',6.337,5.94).build('vacant','断电岗亭',295,'林线 · 北端')
    pieces(hut.front,[('desk',1.078,4.628),('stool',1.161,3.561,2),('coat',-2.493,4.436),('case',-1.762,1.859,1)])
    for j in range(5):
        q.model(('stock',j%2),lambda:lumber(4+j%2),-39.463,12.723+j*5.411,0.,pi*.5,10)
    for j,m in enumerate((8,9,8)):
        parking(q.shift(10.95+j*7.46,-8.461,theta=pi*.5),4,j,m)
        parking(q.shift(-14.87-j*8.45,28.669,theta=pi*.5),4,j,m,False)
    q.site(870401,'activity','失联护林员',-13.512,-40.2,.127,-67,extra='ranger')
    q.shot('base',3.153,-49.32,14.333,87,-16,hour=10.73)
    f.pack('Sawmill')

def main(f):
    silver(f)
    ninth(f)
    grey(f)
    pine(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Chapters'))

