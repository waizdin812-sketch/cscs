"""The western river basin, from the hill pastures to the working ponds.
Each yard includes a public footway and a worker side. Reference marks on
the salt tables, mills and freight scale are separate from interactive props.
"""
from civic import *
from summits import basket,trading,telescope,dinghy
from longshore import loom

MEADOW=srgb('657b44')
PERRY=srgb('d4ac44')
CASK=srgb('8c592c')
CHALK=srgb('e6e3dc')
OLIVE=srgb('677044')
ORANGE=srgb('cf5931')
POOL=srgb('548f8d')
REED=srgb('a18f58')
MUD=srgb('695646')

def windrose():
    a=Shape()
    for t in np.arange(16)*pi/8:
        r=np.array([0.,cos(t),sin(t)])
        tangent=np.array([.0,-sin(t),cos(t)])
        a.strut(91,BASE,[0,0,0],r*3.527,.045)
        for j in range(3):
            b=1.277+j*.752
            u=b+.379
            a.strut(91,(GALV,MARBLE,RED)[j],r*b+[-.155,0.,0.],r*(b+.748)+[-.121,0.,0.],u*.294,.049,
                np.array([-.983,0.,0.])+.239*tangent)
        for radius in (1.303,3.447):a.strut(91,BASE,r*radius,[0.,cos(t+pi/8)*radius,sin(t+pi/8)*radius],.052)
    a.pole(91,RED,(-.502,0.,0.),(.142,0.,0.),.178,.338,20)
    return a

def windpump(p,x,y,theta):
    q=p.shift(x,y,theta=theta)
    a=Shape()
    for sx in (-1.,1.):
        for sy in (-1.,1.):
            a.block(81,GREY,sx*1.95,sy*1.95,-.551,.667,.665,1.621)
            a.strut(86,NUT,(sx*1.95,sy*1.95,0.),(sx*.384,sy*.384,13.431),.174)
            for k in range(5):
                z=2.586*k;r=1.95-z*.1166;t=r-.302
                a.strut(91,GALV,(r*sx,r*sy,z+.572),(t*sx,-t*sy,z+2.924),.054)
                a.strut(91,GALV,(r*sx,r*sy,z+.572),(-t*sx,t*sy,z+2.924),.054)
                if sx>0:a.strut(91,BASE,(r,r*sy,z+.571),(-r,r*sy,z+.571),.078)
    for i in range(39):a.block(91,BASE,-1.992+i*.0388,-.328,.284+i*.329,.138,.548,.047)
    a.block(86,CEDAR,.0,.0,13.328,2.198,2.26,.129)
    a.drum(91,RED,0,0,13.3,.45,1.08,16)
    a.pole(91,BASE,(-1.42,0.,14.079),(4.211,.0,14.079),.123,n=12)
    a.block(91,CHALK,3.711,.0,14.724,1.837,.101,1.522)
    for h in (14.642,15.14):a.block(91,ORANGE,3.711,.0,h,1.838,.122,.17)
    a.drum(91,BASE,.0,.0,.0,.124,13.5,10)
    q.put(a);q.parcel(.0,.0,4.471,4.471)
    motion(q,3040,windrose,-1.446,0.,14.079,v=34.,mode=1,reach=479.)
    q.shot('windrose',-17.,2.992,1.844,-10,24,hour=9.375)

def dairy(f):
    b=hall(f,23,'orchard',22.24,18.842,2,'farm','风电 · 高地牧场',u=34.61,inner=112,
        note='风力抽水机 牧场 牛奶 乳酪 熟成室')
    p=b.front
    helpdesk(b,'风电牧场接待','food')
    for s in (-1.,1.):
        divide(p,1.992*s,7.956,10.966*s,7.956,[(3.942,1.669)],FELT,ASH,mat=85,leaf=1)
        for j in range(2):
            x=s*(3.933+4.623*j)
            if s<0:
                make(p,'dine',x,10.564,var=j)
                make(p,'kitchen',x,18.206,var=j)
                detail(p,'ice',x-.991,17.865,v=j)
                dining(p,x,14.422,var=j,seat='bent')
            else:
                for t in range(3):
                    def vat():
                        a=Shape()
                        a.lathe(91,GALV,(0,0,.02),[(.68,0),(.813,.22),(.813,1.669),(.531,2.089),(.211,2.12)],28)
                        a.drum(91,BASE,.0,.0,2.12,.259,.115,16)
                        for z in (.242,1.474,1.618):a.drum(91,CHALK,.0,.0,z,.832,.043,28)
                        a.pole(91,BASE,(0.,-.43,.526),(0.,-1.029,.526),.067,n=9)
                        a.drum(91,ORANGE,0.,-.926,.544,.104,.171,9)
                        return a
                    p.model('dairy-vat',vat,x+(j*2-1)*.423,9.914+t*3.423,k=13,dry=True)
            light(p,x,11.623,3.045,'tube')
    loop(b)
    r=b.floor(1)
    deskwork(r.shift(-6.357,.466),8.137,8.257,32,'drawing')
    route_map(r,6.284,.33,4,13,pi)
    for j in range(3):dining(r,6.626,3.557+4.486*j,seat='school',var=j)
    for s in (-1,1):supplies(r,s*10.211,12.18,3,1,s*pi*.5,('archive','locker','bookcase'))
    loop(b,1)
    q=b.node
    windpump(q,23.17,11.441,pi*.669)
    path(q,17.831,5.161,2.981,30.,c=ASH,m=84)
    q.checkpath('pasture',[(17.831,-9.4,0.),(17.831,12.343,0.),(19.84,12.343,0.)])
    station(q,2310,'风泵气象表',19.76,12.133,0.,'weather',1)
    a=Shape()
    for t in range(3):
        a.block(87,ASH,24.,.0,.457+t*.352,48.19,.086,.139)
    for j in range(21):a.block(86,NUT,j*2.4,.0,.614,.169,.167,1.568)
    for y in (3.484,32.145):q.put(a,29.334,y)
    q.put(plank(81,BASE,8.74,2.186,.752),42.,6.2,.219)
    q.put(plank(-108,POOL,8.277,1.662,.031),42.,6.2,.599)
    for j in range(9):q.model('milk',lambda:basket(2),5.491+j*1.227,24.38,k=13)

def tyre(a,x,y,z,r,w):
    for i in range(3):
        a.pole(91,(RUBBER,WHITE,AMBER)[i],(x-w*.5-i*.018,y,z),(x+w*.5+i*.018,y,z),r*(1.,.592,.34)[i],n=20)
    for t in np.arange(18)*pi/9:
        v=cos(t)*r+y;h=sin(t)*r+z
        a.strut(-91,RUBBER,(x-w*.495,v-.027,h-.034),(x+w*.495,v+.027,h+.034),.12*r)

def tractor(style):
    a=Shape()
    tint=(MEADOW,ORANGE,PERRY)[style]
    for s in (-1.,1.):
        tyre(a,s*.94,.613,.821,.811,.471)
        tyre(a,s*.85,-1.665,.512,.493,.267)
        a.block(91,tint,.924*s,.545,1.701,.576,1.881,.099)
        for j in (1.13,-.63):
            a.block(91,BASE,s*.646,j,1.947,.09,.087,1.727)
        a.block(-91,CHALK,.456*s,-2.368,1.119,.231,.149,.223)
    a.block(91,BASE,.0,.0,.627,1.154,2.961,.687)
    a.block(91,tint,.0,-1.514,1.186,1.173,1.767,.602)
    a.block(91,BASE,.0,-2.429,1.144,.775,.111,.471)
    for j in range(7):a.block(-91,GALV,j*.102-.313,-2.496,1.144,.041,.042,.438)
    a.block(91,RUBBER,.0,.615,1.378,.685,.503,.234)
    a.block(91,RUBBER,.0,.932,1.768,.682,.147,.819)
    a.block(91,tint,.0,.222,2.878,1.662,2.118,.183)
    a.drum(91,BASE,-.422,-1.39,1.4,.082,1.136)
    a.drum(91,GREY,-.422,-1.39,2.426,.132,.162)
    a.strut(91,BLACK,(0,-.48,1.369),(0,.0,1.826),.101)
    for i in range(10):
        t=i*pi*.2;v=t+pi*.2
        a.strut(91,RUBBER,(.262*cos(t),.182*sin(t),1.825-.182*sin(t)),(.262*cos(v),.182*sin(v),1.825-.182*sin(v)),.03)
    if style:
        for s in (-1.,1.):
            a.strut(91,tint,(1.24*s,-.48,1.338),(1.24*s,-3.363,.551),.184)
        a.block(91,BASE,.0,-3.526,.597,3.123,.215,.961)
        a.block(91,tint,.0,-3.932,.132,3.18,1.04,.142)
    return a

def factory(f):
    b=hall(f,24,'station',31.161,26.326,1,'repair','农机 · 机库',u=43.125,
        note='农机 修配 耕地 播种 拖拉机 旋耕机')
    p=b.front
    helpdesk(b,'农具出租与养护','repair',1)
    for s in (-1.,1.):
        for j in range(3):
            x=s*(4.922+4.299*j)
            p.model(('tractor',j),lambda:tractor(j),x,12.386,k=10)
            make(p,'repair',x,17.714,var=j)
            make(p,'locker',x-1.375,17.663,var=j)
            light(p,x,11.927,3.085,'tube')
            t=p.shift(x,13.7)
            t.put(plank(-96,AMBER,3.82,.109,.009),.0,0.,.012,k=13,dry=True)
            for d in (-1.,1.):t.put(plank(-96,AMBER,.086,6.599,.011),1.876*d,-3.33,.012,k=13,dry=True)
        safety(p,14.671*s,6.496,s*pi*.5)
    divide(p,-15.398,19.778,15.398,19.778,[(15.398,2.119)],BASE,AMBER,mat=92,leaf=1)
    for x in (-12.655,-7.142,4.827,9.544):
        for j in (0,1):make(p,'supply',x+1.987*j,24.65,var=j)
        make(p,'box',x,21.669,var=1)
    loop(b)
    p.shot('furrow',.0,7.351,0.,31,-9,hour=16.)
    q=b.node
    path(q,33.541,17.463,29.37,39.21)
    for j in range(4):
        x=22.371+7.472*j
        q.model(('tractor',j%3),lambda:tractor(j%3),x,9.667,.049,-.331,k=10)
        q.model('harrow',harrow,x,24.488,.049,k=10)
        q.test('rent'+str(j),x+2.926,10.,.047)
    q.shot('machines',31.41,-4.338,2.166,92,-4,hour=9.46)

def harrow():
    a=Shape()
    for s in (-1.,1.):
        tyre(a,s*2.364,.0,.527,.513,.282)
        a.strut(91,ORANGE,(.0,-2.017,.739),(s*2.427,.0,.545),.118)
    for t in (0,1,2):
        y=t*.889
        a.block(91,ORANGE,.0,y,.676,4.437,.126,.191)
        for j in range(13):
            x=(j-6)*.348
            a.strut(91,BASE,(x,y,.614),(x+.157,y+.191,.137),.071)
            a.pole(91,GALV,(x-.108,y+.162,.159),(x+.133,y+.24,.159),.142,n=13)
    return a
def barrel(cap=False,cider=False):
    a=Shape()
    a.lathe(87,CASK,(0.,0.,.004),[(.413,0),(.456,.144),(.501,.493),(.482,.822),(.438,1.051),(.422,1.08)],22)
    for z,r in ((.089,.456),(.348,.496),(.75,.5),(1.009,.456)):
        a.drum(91,BRONZE if cider else BASE,0,0,z,r,.05,22)
    a.drum(87,ASH,0,0,1.06,.429,.025,22)
    if cap:
        a.drum(-87,NUT,-.079,.063,1.08,.074,.035,10)
    elif cider:
        for j in range(13):
            x=.294*sin(j*2.4);y=.287*cos(j*2.4)
            a.lathe(97,(PERRY,RED,MEADOW)[j%3],(x,y,1.081+.037*(j//6)),[(.027,0),(.079,.049),(.071,.113),(.03,.165)],8)
    return a

def greenpress():
    a=Shape()
    for s in (-1.,1.):
        a.block(86,CASK,s*.831,0.,1.21,.264,.275,2.489)
        a.block(86,ASH,s*.833,0.,.113,.253,1.747,.222)
        a.block(91,BASE,s*.842,0.,1.96,.283,.297,.123)
    a.block(86,NUT,.0,.0,2.274,2.25,.351,.253)
    a.block(91,MIST,.0,.0,.486,1.492,1.531,.132)
    a.strut(91,GALV,(0.,-.519,.381),(0.,-1.293,.337),.198,.111)
    a.drum(91,BASE,.0,.0,1.1,.125,1.829,18)
    for j in range(17):
        t=j*pi/8.5
        a.block(86,CEDAR,.6*cos(t),.6*sin(t),1.008,.092,.177,.93,t)
    for z in (.611,1.32):a.drum(91,BASE,.0,.0,z,.674,.104,20)
    for z in range(8):a.drum(-91,GALV,.0,.0,1.681+z*.061,.144,.029,14)
    a.drum(87,ASH,.0,.0,1.441,.572,.137,21)
    a.pole(87,ASH,(-1.566,0.,2.698),(1.433,0.,2.698),.061,n=9)
    return a

def pear(f):
    b=hall(f,25,'winery',28.147,24.913,3,'farm','山庄 · 梨酒',u=33.81,setback=25.741,
        inner=112,note='采梨 花架 果酒 发酵 梨花宴',hours=(8,22))
    p=b.front
    helpdesk(b,'梨丘酒窖会客处','food')
    divide(p,-13.9,8.079,13.9,8.079,[(5.077,1.871),(13.9,2.31),(22.723,1.871)],NUT,BRASS,mat=87)
    for s in (-1,1):
        for j in range(3):
            x=(4.811+3.41*j)*s
            for i in range(2):dining(p,x,11.72+4.443*i,var=5+j,seat='bent')
            for i in range(2):
                p.model('cider',lambda:barrel(False,True),x-.66+i*1.17,22.841,k=13,dry=True)
            light(p,x,13.7,3.104,'pendant')
        make(p,'store',10.71*s,19.848,var=int(s+2))
    loop(b)
    p.shot('pearDinner',.0,9.843,0.,38,-8,hour=21.25)
    r=b.floor(1)
    for s in (-1,1):
        divide(r,s*2.161,10.02,s*13.9,10.02,[(4.731,1.928)],CREAM,NUT,leaf=s)
        lounge(r.shift(s*7.65,.358),11.161,9.292,13+s,'screen' if s==1 else 'hearth')
        for j in range(4):
            x=(4.156+2.577*j)*s
            make(r,'bent',x,12.164,pi,var=j)
        pieces(r,[('meal',7.974*s,13.667,1,3),('club',8.33*s,15.7,0,1),('case',5.271*s,19.652,0,2)])
        supplies(r,s*12.865,17.479,3,3,pi*.5*s,('bookcase','shelf'))
    loop(b,1)
    r=b.floor(2)
    for s in (-1,1):
        divide(r,s*2.197,1.,s*2.197,24.764,[(4.363,1.657),(13.141,1.734)],CHALK,ASH,leaf=-s)
        divide(r,2.197*s,10.1,13.962*s,10.1,[],CHALK,ASH)
        bedding(r.shift(7.991*s,.37),10.965,9.665,'grand' if s<0 else 'queen',14+s)
        lounge(r.shift(s*7.991,10.394),10.815,9.187,14+s)
        make(r,'locker',9.439*s,23.82,var=3)
        r.checkpath('winery'+str(s),[(.0,5.371,0.),(4.371*s,5.371,0.)])
    loop(b,2)
    q=b.node
    winery=annex(q.shift(42.143,4.799),2511,'石梨榨坊','brick',19.838,16.41,'factory','榨梨 发酵').front
    walk(winery.shift(z=-.097),16.)
    signal(winery,2511,'尝新酒与榨汁',-4.693,3.37,'food')
    for s in (-1,1):
        for j in range(2):
            winery.model('greenpress',greenpress,(3.299+4.246*j)*s,8.45,k=10)
            light(winery,(3.299+4.246*j)*s,7.449,3.042,'tube')
        for i in range(5):
            for j in range(2):winery.model('cask',lambda:barrel(True,True),s*(2.113+i*1.234),12.872+j*1.176)
    winery.checkpath('crushing',[(.0,1.562,0.),(.0,10.883,0.),(7.516,10.883,0.)])
    winery.shot('crush',.0,5.964,.0,31,-7,hour=12.714)
    # Two shaped rows of young espalier, below the trellis wires.
    crop=q.shift(22.85,35.068)
    for j in range(4):
        for i in range(9):
            crop.model(('pear',i%3),lambda:sapling(i%3),3.412*i,4.67*j,0.,k=10)
        crop.put(plank(84,MUD,30.44,1.19,.37),13.65,4.67*j,-.091)
        crop.parcel(13.65,4.67*j,30.45,1.194,1)
    crop.checkpath('orchard',[(.0,2.311,0.),(29.,2.311,0.)])
    crop.shot('pear',11.11,2.443,0.,-15,6,hour=9.5)

def sapling(v):
    a=Shape()
    a.pole(86,NUT,(.0,.0,-.217),(.063,.0,2.81),.067,.024,8)
    for s in (-1,1):
        for j in range(3):
            z=1.061+.625*j
            a.pole(-86,CASK,(.0,.0,z),(s*1.436,0.,z+.307),.034,.016,n=7)
            for i in range(5):
                x=(i*.226+.262)*s;u=.277*cos(i*7+j+v);h=z+.16+.346*sin(i*3.572+v)
                a.pole(-86,CASK,(x,.0,z+.139),(x,u,h),.019,n=5)
                a.lathe(-97,MEADOW if (v+j)%2 else GRASS,(x,u,h),[(.063,.0),(.272,.101),(.23,.231),(.052,.473)],6)
                if i%2==0:a.lathe(-97,PERRY,(x,u,h-.112),[(.049,0),(.107,.048),(.076,.118),(.032,.21)],7)
    return a

def weights():
    a=Shape()
    a.block(91,GALV,0.,0.,.128,1.211,1.097,.256)
    a.block(91,BASE,0.,.457,.743,.185,.231,1.218)
    a.pole(91,BASE,(0.,.416,1.427),(0.,.671,1.427),.397,n=25)
    a.pole(-96,CHALK,(0.,.397,1.427),(0.,.419,1.427),.341,n=25)
    for j in range(17):
        t=j*.281-.643
        a.strut(-91,BASE,(.265*cos(t),.382,1.427+.265*sin(t)),(.321*cos(t),.382,1.427+.321*sin(t)),.019)
    a.strut(-91,RED,(.0,.374,1.427),(-.114,.374,1.714),.021)
    return a

def market(f):
    b=hall(f,26,'row',20.773,13.976,1,'market','河埠 · 秤铺',u=25.64,setback=21.052,
        note='河货 斗门 秤铺 集市 河鲜')
    p=b.front
    signal(p,2610,'代秤河鲜',5.27,5.647,'trade')
    p.model('scale',weights,-5.237,3.296,k=10)
    for j in range(4):
        make(p,'store',-8.373+j*2.153,11.115,var=j)
        make(p,'basket',6.12+.661*j,8.785,var=j)
    light(p,.0,6.94,3.07,'pendant')
    loop(b)
    q=b.node.shift(43.27,11.837)
    path(q,0.,.0,47.9,36.677,c=MIST,m=82)
    # Gabion wall, orange-sailed produce rows and an open fish monger.
    for i in range(4):
        row=q.shift(-16.622+i*10.52,-13.631,.044)
        for j in range(5):
            trading(row,.0,6.258*j,3*i+j,pi*.5)
            if j==2:
                station(row,2610,'斗门街河货摊',2.281,6.258*j,180.,'food',i+1,(-1.347,6.258*j))
            if j%2==1:make(row,'basket',1.253,6.258*j+2.479,var=j,k=10)
        row.checkpath('stalls'+str(i),[(2.281,.0,.0),(2.281,26.,.0)])
    wall(q,-.0,17.596,47.9,.824,1.138,BASE,103)
    q.shot('canopies',19.77,-10.779,4.438,146,-11,hour=8.83)
    q.shot('fish',-2.442,4.633,.04,148,-10,hour=10.36)
def silo(detail=True):
    a=Shape()
    n=36 if detail else 13
    a.drum(81,BASE,.0,.0,-.469,4.672,1.26,n)
    a.drum(92,GALV,.0,.0,.494,4.507,18.18,n)
    a.pole(91,CHALK,(.0,.0,18.648),(.0,.0,21.441),4.63,.562,n)
    a.drum(91,RED,.0,.0,21.317,.721,.575,n)
    if detail:
        for t in np.arange(22)*pi/11:
            a.drum(-91,BASE,4.507*cos(t),4.507*sin(t),.672,.066,18.064,6)
        for j in range(11):a.drum(-91,WHITE,.0,.0,1.456+j*1.673,4.553,.123,32)
        for s in (-1.,1.):a.block(91,RED,.365*s,-4.867,10.024,.063,.063,19.875)
        for j in range(59):a.block(91,AMBER,.0,-4.867,.141+j*.337,.713,.065,.047)
    return a

def grain(f):
    b=hall(f,27,'brick',26.445,22.064,2,'depot','收粮 · 货场',u=33.74,shop=True,
        note='粮食 仓场 筒仓 转运站 冷库',hours=(5,20))
    p=b.front
    helpdesk(b,'收粮与运单','freight')
    for side in (-1,1):
        for j in range(3):
            x=side*(4.043+3.278*j)
            for k in range(2):
                for l in range(2):
                    make(p,'crate',x,9.663+4.59*k+1.265*l,var=k+j+1)
                light(p,x,10.+5.92*k,3.057,'tube')
            make(p,'supply',x,20.,var=j)
        safety(p,12.288*side,6.312,side*pi*.5)
    loop(b)
    r=b.floor(1)
    divide(r,-13.061,9.167,13.061,9.167,[(13.061,2.181)],MINT,BASE,glass=True)
    for s in (-1,1):
        for j in range(3):
            x=(3.597+3.631*j)*s
            writing(r,x,2.824,j)
            pieces(r,[('case',x,6.711,0,j),('archive',x,11.833,2,j)])
        make(r,'meal',7.417*s,15.846,pi*.5,var=3)
        for j in range(3):make(r,'chair',(5.991+j*1.389)*s,17.099,var=3)
        make(r,'bookcase',10.83*s,20.988,var=3)
    loop(b,1)
    q=b.node.shift(38.667,26.12)
    path(q,0.,0.,36.76,53.392)
    for j in range(3):
        for side in (-1,1):
            q.pair(silo(),silo(False),7.281*side,(j-1)*12.633,.046)
            q.parcel(7.281*side,(j-1)*12.633,9.851,10.32)
        c=Shape()
        c.block(91,BASE,0.,0.,21.682,14.651,1.481,.372)
        c.block(92,ASH,0.,0.,22.322,14.83,1.229,1.17)
        c.block(91,BASE,.0,.0,8.172,4.138,.297,.226)
        q.put(c,y=(j-1)*12.633)
    q.put(plank(92,GALV,1.23,31.998,1.326),.0,.0,23.421)
    for i in (-1,1):q.put(plank(91,BASE,.382,.392,21.693),1.729*i,-12.673,10.733)
    q.checkpath('silo',[(.0,-25.,.044),(.0,25.1,.044)])
    q.shot('granary',.0,-23.221,.11,87,26,hour=17.04)

def yard(f):
    b=hall(f,28,'school',38.281,25.923,2,'school','河谷乡校',u=40.335,
        inner=112,note='乡校 阅览室 体育场 校医室')
    p=b.front
    helpdesk(b,'访校与借阅证','study')
    for i in (0,1):
        p=b.floor(i)
        for s in (-1.,1.):
            x=s*10.481
            if i==0:
                divide(p,2.174*s,8.274,s*18.936,8.274,[(8.302,1.728)],CHALK,FOREST,leaf=s)
                q=p.shift(x,24.894,.0,pi)
                lecture(q,0.,0.,15.72,16.381,283+int(s))
                for dx in (-1,1):supplies(p,x+dx*7.618,12.443,4,int(s),dx*pi*.5,('shelf','case'))
                p.checkpath('course'+str(s),[(0.,6.882,0.),(x,6.882,0.),(x,11.922,0.)])
            else:
                divide(p,s*2.252,.131,s*2.252,25.747,[(7.336,1.744),(15.14,1.758)],CHALK,FOREST,leaf=-s)
                for j in range(4):
                    x=s*(4.824+j*3.951)
                    for k in range(3):
                        if s<0:dining(p,x,4.017+k*5.323,var=5+j,seat='school',people=2)
                        else:writing(p,x,3.424+5.417*k,j)
                    for n in range(2):make(p,'bookcase',x,19.229+n*4.453,var=j)
                for t in (7.467,15.271):
                    p.checkpath('library'+str(s),[(0.,t,0.),(4.316*s,t,0.)])
        loop(b,i)
    q=b.node.shift(44.894,13.558)
    path(q,0.,0.,36.615,44.228,c=MEADOW,m=96)
    for i in range(6):q.put(plank(-96,CHALK,.125,41.541,.01),8.643+i*1.426,.0,.056)
    for j in range(2):
        q.put(plank(-96,CHALK,7.479,.104,.012),12.239,j*32.322-16.552,.055)
        for i in range(5):
            a=Shape()
            for s in (-1.,1.):a.block(91,GALV,s*.594,.0,.423,.063,.331,.801)
            a.block(91,RED,0.,.0,.863,1.231,.065,.083)
            q.model('hurdle',lambda:a,9.367+i*1.425,-7.68+j*15.29,.042,k=10)
    room=annex(q.shift(-7.623,29.118),2811,'柳岸校医室','row',14.954,12.364,'clinic','乡校 伤病值班')
    t=room.front
    signal(t,2811,'河堤急救',-3.781,3.854,'health')
    safety(t,4.322,.448,pi)
    for i in range(3):
        x=1.303+i*2.29
        make(t,'cot',x,10.067,var=i)
        make(t,'stool',x,7.998,var=i)
        make(t,'locker',x,11.76,var=2)
    make(t,'wash',-5.621,9.358,pi*.5,var=3)
    t.checkpath('clinic',[(.0,1.226,0.),(.0,6.323,0.),(5.8,6.323,0.)])
    q.shot('relay',11.522,-18.772,.22,114,-2,hour=14.585)

def egret(folded=True):
    a=Shape()
    if folded:
        for s in (-1,1):
            a.strut(-91,NUT,(.027*s,-.192,.0),(.033*s,-.071,.279),.015)
            a.strut(-91,NUT,(.033*s,-.071,.279),(.051*s,.021,.518),.017)
            for j in range(3):
                a.strut(-91,MEADOW,(.027*s,-.192,.0),(.029*s+.027*(j-1),-.263,.0),.007)
    z=.557
    a.pole(-97,CHALK,(0.,-.129,z),(0.,.241,z+.082),.107,.04,n=12)
    a.pole(-97,CHALK,(0.,-.115,z),(0.,-.24,z+.242),.059,.046,n=10)
    a.pole(-97,CHALK,(0.,-.24,z+.242),(0.,-.192,z+.437),.047,.034,n=10)
    a.pole(-97,CHALK,(0.,-.192,z+.437),(0.,-.283,z+.481),.037,.061,n=10)
    a.pole(-91,AMBER,(0.,-.272,z+.478),(0.,-.446,z+.47),.031,.005,n=7)
    for s in (-1.,1.):
        a.pole(-97,BLACK,(.052*s,-.268,z+.498),(.065*s,-.268,z+.498),.011,n=7)
        if folded:a.pole(-97,CHALK,(.072*s,-.047,z+.04),(.061*s,.311,z+.094),.079,.015,n=9)
        else:
            a.pole(-97,WHITE,(.067*s,.0,z+.03),(.427*s,.022,z+.281),.077,.074,n=8)
            for i in range(9):
                a.strut(-97,CHALK,(.317*s,.022*i,z+.212),((.895-.033*i)*s,.194+.033*i,z+.351-.012*i),.067,.017)
    return a

def reedbank(v):
    a=Shape()
    for i in range(16):
        x=sin(i*8.175+v)*.694;y=cos(i*3.22)*.741
        u=x+.087*cos(i*5.834)
        z=.586+.237*(i%4)
        a.strut(-86,OLIVE,(x,y,-.159),(u,y+.061,z),.014)
        if (i+v)%3==0:
            a.pole(-88,CASK,(u,y+.061,z),(u+.016,y+.07,z+.174),.028,.021,n=6)
        for t in (-1,1):
            a.strut(-97,MEADOW,(x,y,.085),(u+t*.233,y+.141,z*.696),.05,.013)
    return a

def watch(f):
    b=hall(f,29,'stilt',17.636,15.824,3,'wildlife','野鸟 · 湿地站',u=28.616,
        roof=True,elevation=1.028,inner=112,note='白鹭 观鸟 迁徙 水文 苇编 测量')
    p=b.front
    helpdesk(b,'领取环志记录','survey',1)
    for s in (-1,1):
        make(p,'locker',6.519*s,13.164,var=3)
        make(p,'repair',5.232*s,9.44,var=4)
        p.model('egret',egret,s*5.21,9.44,1.047,dry=True)
    loop(b)
    for i in (1,2):
        r=b.floor(i)
        for s in (-1,1):
            x=5.182*s
            if i==1:
                writing(r,x,4.186,14+s)
                makeshift=[('bookcase',x-1.214,10.591,2,1),('shelf',x+1.338,10.571,2,2),('drawing',x,14.763,0,3)]
                pieces(r,makeshift)
            else:
                make(r,'bench',x,5.623,var=2)
                for j in range(3):
                    make(r,'case',x-1.721+j*1.73,10.451,var=j)
                    r.model('egret',egret,x-1.734+j*1.73,10.451,1.051,.337+j*1.41)
                light(r,x,11.824,3.067,'tube')
        loop(b,i)
    roof=b.floor(3)
    for s in (-1,1):
        make(roof,'bench',5.52*s,4.987,pi*.5,var=3,k=10)
        telephoto(roof,6.858*s,2.148,-.67*s)
    station(roof,b.code,'记录迁徙编队',4.336,2.18,-7.,'survey',1)
    roof.shot('flyway',.0,2.962,.0,24,-6,hour=7.)
    q=b.node.shift(40.581,16.17)
    pond(q,47.491,37.618)
    for j in (-1.,1.):path(q,j*16.83,0.,2.727,41.861,c=ASH,m=87,h=.194)
    for j in range(14):
        for i in range(4):
            x=-12.78+i*8.344+sin(j+2.5*i)*2.
            y=-14.722+2.16*j
            q.model(('reed',j%3),lambda:reedbank(j%3),x,y,.111,(i-j)*1.136,k=10)
            if (i+j*3)%5==0:q.model('egret',egret,x+1.284,y-.72,.164,3.4*j+.34,k=13)
    q.checkpath('reeds',[(16.83,-20.,.194),(16.83,20.,.194)])
    q.shot('reed',16.83,-9.728,.237,148,-11,hour=8.257)

def pond(q,w,d,salt=False):
    q.parcel(0.,.0,w,d,1)
    q.put(plank(81,SOIL,w,d,.312),z=-.112)
    q.put(plank(-108,ICE if salt else POOL,w-.276,d-.215,.017),z=.152)
    for side in (-1,1):
        q.put(plank(87,REED,.217,d,.27),side*(w*.5-.105),0.,.073)
        q.put(plank(87,REED,w,.217,.27),0.,side*(d*.5-.104),.073)

def telephoto(q,x,y,angle):
    def scope():
        a=Shape()
        for s in range(3):
            t=s*pi*2./3.
            a.strut(91,BRASS,(.622*sin(t),.622*cos(t),0.),(0.,0.,1.328),.051)
        a.block(91,BLACK,.0,.0,1.402,.167,.215,.138)
        for s in (-1.,1.):
            x0=s*.105
            a.pole(91,FELT,(x0,-.426,1.561),(x0,.324,1.561),.089,.076,n=10)
            a.pole(91,RED,(x0,-.414,1.561),(x0,-.367,1.561),.097,n=12)
            a.pole(111,SKY,(x0,-.431,1.561),(x0,-.394,1.561),.083,n=10)
        return a
    q.model('scope',scope,x,y,0.,angle,k=10)
def salts(f):
    b=hall(f,30,'pier',19.429,18.093,1,'works','蒸发池 · 盐场',u=27.38,inner=112,
        note='晒盐 海盐 凝结池 结晶池 斗车')
    p=b.front
    helpdesk(b,'认领盐工班次','trade')
    for s in (-1,1):
        x=s*5.427
        make(p,'repair',x,9.441,var=3)
        make(p,'locker',x,16.231,var=2)
        p.model('scales',weights,x,12.829,k=10)
        safety(p,8.907*s,9.247,s*pi*.5,2)
        light(p,x,11.226,3.068,'tube')
    loop(b)
    q=b.node.shift(39.771,24.833)
    path(q,.0,.0,53.456,61.637,c=CHALK,m=84,h=.034)
    for s in (-1,1):
        for j in range(3):
            t=q.shift(s*12.813,(j-1)*18.183,.057)
            pond(t,21.836,14.14,j!=0)
            # Dry ridges are solid ice-coloured crystals. Break the
            # regular evaporation tables with windrows of different ages.
            if j>0:
                for i in range(j*3):
                    x=-8.58+3.339*i+.438*s;y=2.278*sin(i*1.76+s)
                    a=Shape()
                    a.lathe(84,CHALK,(x,y,.093),[(1.67,0),(.814,.847),(.212,1.34)],11)
                    t.put(a)
            if s<0 and j==1:
                t.put(plank(86,CEDAR,7.832,.38,.253),5.,-3.496,.259)
    q.checkpath('saltponds',[(.0,-30.,.034),(.0,30.,.034)])
    q.shot('salt',19.636,28.892,4.66,-130,-12,hour=15.528)
    q.shot('crystals',.0,8.433,.1,37,-11,hour=13.418)
    station(q,3010,'结晶池取样',.123,12.367,.0,'survey',1)
    windpump(q,28.671,10.713,pi)
    t=b.node.shift(-.0,34.727)
    for x in (-.0,5.462,-5.462):
        for j in range(4):
            q0=t.shift(x,(j-1.5)*2.313)
            q0.put(plank(86,NUT,3.43,1.733,.289),z=.051)
            for i in range(3):q0.model('saltbarrel',lambda:barrel(True),-1.123+i*1.125,0.,.205,k=10)

def canvas(f):
    b=hall(f,56,'rust',27.673,25.58,2,'works','裁帆 · 缝纫',note='旧帆布篷 剪裁桅帆 防水帆布 纺织')
    p=b.front
    helpdesk(b,'帆篷色卡与订单','trade',1)
    for s in (-1,1):
        for j in range(3):
            for i in range(2):
                x=s*(5.091+6.419*i);y=9.444+j*5.651
                p.model(('sailcloth',i),lambda:loom(i),x,y,k=13,dry=True)
                make(p,'stool',x,y-1.443,pi,var=1)
                light(p,x,y,3.046,'tube')
        make(p,'supply',7.324*s,23.939,var=3)
    loop(b)
    r=b.floor(1)
    for s in (-1,1):
        for i in range(3):
            x=s*(3.774+i*3.671)
            writing(r,x,4.566,i)
            make(r,'drawing',x,9.83,var=i)
            light(r,x,9.54,3.077,'tube')
            for k in range(2):
                a=Shape()
                a.block(91,BASE,0,0,.088,2.267,2.61,.176)
                for j in range(6):
                    x0=j*.324-.823
                    a.block(91,BRASS,x0,.0,1.012,.04,.046,1.87)
                    a.drum(96,(RED,TEAL,WHITE,MINT,SKY,SAND)[(j+k+i)%6],x0,.0,.271,.156,1.392,11)
                r.model(('roll',i,k),lambda:a,x,15.11+k*5.619,k=13,dry=True)
    loop(b,1)
    q=b.node.shift(35.197,12.71)
    path(q,0.,0.,26.245,35.64,c=ASH,m=88)
    for z in range(3):
        p0=q.shift(-8.733+8.761*z,0.,.0,.137*z)
        for sy in (-12.,12.):
            p0.put(plank(86,CASK,.249,.274,6.6),0.,sy,2.981)
        for j in range(7):
            c=(RED,CHALK,FELT,SKY)[(z+j)%4]
            g=Shape()
            for i in range(7):
                x0=.463*cos(i*.714+z)
                x1=.463*cos((i+1)*.714+z)
                g.strut(96,c,(x0,.0,5.813-i*.63),(x1,.0,5.183-i*.63),3.046,.04)
            p0.put(g,y=-9.765+3.246*j)
        g=Shape()
        g.pole(91,BASE,(.0,-12.,5.788),(.0,12.,5.788),.048,n=6)
        p0.put(g)
    q.shot('dyers',19.288,-11.892,.0,145,8,hour=13.38)

def watchface(q,size=1.):
    g=Shape()
    for depth,r,c in ((.0,1.,BASE),(-.151,.923,BRASS),(-.213,.847,CHALK)):
        g.pole(91,c,(0.,depth-.071,0.),(0.,depth+.091,0.),r,n=48)
    for j in range(60):
        t=pi*2.*j/60.
        def tick(r):return (r*sin(t),-.3,r*cos(t))
        g.strut(-91,SEAL,tick(.668 if j%5==0 else .748),tick(.801),.043 if j%5==0 else .017,.019)
    g.pole(91,RED,(0.,-.442,0.),(0.,-.263,0.),.064,n=12)
    q.put(g,size=(size,)*3)
    # The hour and minute hands both use island time; their hubs are
    # physically spaced between the face and the central screw.
    for i in range(2):
        def hand():
            a=Shape()
            length=(.527,.716)[i]*size
            c=(SEAL,RED)[i]
            a.block(91,c,0.,0.,length*.412,(.067,.039)[i]*size,.032*size,1.178*length)
            a.pole(91,c,(0.,-.011*size,.0),(0.,.014*size,.0),(.093-i*.03)*size,n=9)
            return a
        motion(q,3050+round(size*10)*2+i,hand,.0,-size*(.331+i*.04),.0,mode=7+i,reach=311.)

def tidetime(f):
    b=hall(f,57,'loft',15.823,15.926,4,'tower','潮时与采贝',u=30.51,roof=True,
        note='潮汐钟 观潮台 海产 贝壳教室 潮差 灯塔')
    t=b.front
    helpdesk(b,'赶海潮刻表','ferry',1)
    for s in (-1.,1.):
        for j in range(3):t.model('basket',lambda:basket(1),s*5.313,8.343+j*1.617)
    loop(b)
    for i in range(1,4):
        r=b.floor(i)
        for s in (-1,1):
            x=s*4.838
            if i==1:
                route_map(r,x,.291,s+2,13,pi)
                make(r,'bench',x,3.941,var=1)
                for t0 in range(3):make(r,'case',x,7.683+t0*2.339,var=t0)
            elif i==2:
                writing(r,x,4.15,4)
                supplies(r,s*7.,6.26,4,i,s*pi*.5,('bookcase','archive'))
            else:
                make(r,'dine',x,6.31,var=i)
                make(r,'locker',x,12.143,var=i)
                light(r,x,6.324,3.11,'pendant')
        loop(b,i)
    roof=b.floor(4)
    for i in (-1,1):
        telephoto(roof,6.622*i,2.921,-i*.609)
        telephoto(roof,6.622*i,12.921,-i*2.305)
    t.put(plank(81,GREY,6.236,.386,6.236),.0,-.116,9.351)
    watchface(t.shift(0.,-.354,9.351),2.83)
    t.shot('tideclock',-5.891,-19.,.0,74,18,hour=10.677)
    station(roof,b.code,'查看滩涂与蚝排',-4.572,2.96,-172.,'survey',1)
    q=b.node.shift(32.615,22.483)
    pond(q,37.25,47.141)
    for i in range(-3,4):
        x=i*4.8
        if i%2==0:
            path(q,x,.0,2.659,49.977,c=ASH,m=87,h=.174)
            q.checkpath('oyster'+str(i),[(x,-24.063,.174),(x,24.1,.174)])
        else:
            for k in range(7):
                a=Shape()
                for s in (-1,1):
                    a.drum(86,NUT,.76*s,.0,-.24,.099,1.341)
                    a.drum(-96,CHALK,.76*s,.0,1.076,.111,.134)
                a.block(88,CASK,.0,.0,.931,2.697,.217,.138)
                for j in range(6):
                    v=j*.45-1.131
                    a.pole(86,REED,(v,.0,.0),(v,.0,.872),.021,n=6)
                    for h in (.134,.342,.641):a.drum(-103,BASE if j%2 else GREY,v,.0,h,.154,.116,7)
                q.model('oyster',lambda:a,x,k*6.384-19.189,k=10)
    q.shot('shellfarm',-9.6,-12.91,.203,59,-12,hour=18.121)

def main(f):
    dairy(f);factory(f);pear(f);market(f)
    f.pack('Fruit')
    grain(f);yard(f);watch(f);salts(f)
    f.pack('Fields')
    canvas(f);tidetime(f)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Polders'))
