"""Trades at the hard bends, beside the high roads and on the strait.

Local +Y faces away from the road. Each of the seven pitches is an open
pavilion. Customers walk from the real break in the railing to a counter,
and can continue around the equipment to the outer promenade.
"""
from math import sin,cos,pi
import numpy as np
from forms import (Shape,srgb,tone,ASH,BRONZE,NUT,MIST,DARK,GREY,PLUM,BRASS,
                   TEAL,CEDAR,DENIM,LAMP,CREAM,PAPER,WHITE,COPPER,RUBBER)
from parks import sit,SCORIA,STONE,SLATE,CHAR,BRICK
from headlands import Stop,vending,WAVE,BONE,RED,OCHRE,BLUE,INK,FAWN
from roadsigns import typeface
from postmarks import DEPARTMENTS

FOREST=srgb('255c57')
MILK=srgb('f8e7c8')
APRICOT=srgb('dd7540')
PETROL=srgb('153a4b')
CORAL=srgb('c8443e')
SEA=srgb('419b9b')
MOSS=srgb('8a9b62')
STEEL=srgb('7a8484')
IVORY=srgb('dddad0')
PITCHES=(
    Stop('50_51',519,1,18410,'螺湾贝扣行',50,17.125,10.815,.106,2.828,True),
    Stop('63_20',345,-1,18411,'凫湾崖茶铺',63,18.337,10.494,.156,2.931,True),
    Stop('52_55',747,-1,18412,'流灯染坊',55,17.691,11.287,.096,2.856,True),
    Stop('59_60',489,1,18413,'石砧铅印社',59,16.287,10.814,.087,2.674,True),
    Stop('18_22',153,-1,18414,'云杉雪具行',18,17.312,10.741,.268,3.346,True),
    Stop('41_42',345,1,18415,'椰渡鲜汤棚',41,18.249,10.387,.086,2.714,True),
    Stop('53_54',2187,-1,18416,'曜石窑场',54,18.775,11.119,.136,2.841,True)
)

def fit(deck,desk,product,service,tags,m=87,c=ASH):
    p=deck.base(m,c).shift(.0,deck.mid)
    # Opening hours and advertised stock follow the same service codes as
    # indoor traders. The clerk faces the road and walks behind the counter.
    q=deck.stop
    _,kind,_,opens,closes=DEPARTMENTS[product]
    shop=p.shift(*desk)
    vending(shop,q,kind,tags,service,product,None,(opens,closes),lettering=(None,q.title))
    y=-q.depth*.5+1.21
    p.checkpath(deck.tag+'trade',[(0.,y,0.),(0.,desk[1]-1.67,0.),(desk[0],desk[1]-1.67,0.),
                                  (desk[0],desk[1]-1.24,0.)],.29)
    p.checkpath(deck.tag+'return',[(0.,y,0.),(.0,q.depth*.5-.984,.0)],.28)
    p.shot(deck.tag+'making',.173,-2.657,.0,39.,-12.,hour=13.02)
    p.shot(deck.tag+'back',-.41,q.depth*.5-.918,.0,-70.,-4.,hour=16.31)
    a=Shape()
    underside={'pearl':4.039,'tea':3.978,'sew':4.743,'design':4.659,
               'climb':3.541,'soup':3.529,'kiln':3.572}[product]
    # The fixture and connecting conduit rest on a steel mounting shoe.
    x,y=desk
    if service in ('craft','artist'):
        a.block(-91,INK,x,y,3.089,.23,.23,.072)
        a.block(-91,BRASS,x,y,(3.09+underside)*.5,.029,.029,underside-3.086)
    else:
        a.block(-91,INK,x-.18,y,3.096,1.076,.166,.073)
        for span in (-.458,.458):
            a.block(-91,STEEL,x-.18+span,y,(3.09+underside)*.5,.024,.027,underside-3.086)
    return p,a,Shape()

def column(a,low,x,y,h,c=CEDAR):
    a.block(87,c,x,y,h*.51,.214,.223,h*.985)
    a.block(81,STONE,x,y,.141,.325,.357,.298)
    a.block(-91,STEEL,x,y,.319,.238,.252,.104)
    low.block(87,c,x,y,h*.5,.228,.233,h)

def legend(p,a,text,x,y,z,bg,scale=.434):
    width=len(text)*scale*1.091+.446
    a.block(-87,NUT,x,y+.043,z,width+.088,.112,scale+.248)
    a.block(-91,bg,x,y-.018,z,width,.059,scale+.184)
    for i in (-1,1):
        a.block(-90,BRASS,x+i*(width*.5-.083),y-.053,z,.034,.024,scale+.095)
    typeface(p,text,x,y-.061,z,scale,(.99,.842,.573))

def bench(a,x,y,w,c=ASH,z=.89):
    for s in (-1,1):
        a.block(91,INK,x+s*(w*.5-.149),y,z*.5,.109,.668,z-.023)
        a.block(-91,STEEL,x+s*(w*.5-.149),y,.055,.139,.87,.103)
    a.block(87,c,x,y,z-.059,w,.848,.118)
    a.block(91,INK,x,y,.295,w-.206,.123,.156)

def shell_disk():
    a=Shape()
    a.lathe(-101,MILK,(.0,.0,.0),[(.15,-.095),(.57,-.082),(.62,-.041),
           (.62,.035),(.575,.082),(.475,.102),(.423,.074),(.156,.061),(.002,.061)],16)
    for i in range(4):
        q=pi/4+i*pi/2
        a.drum(-91,INK,cos(q)*.167,sin(q)*.167,.061,.059,.01,8)
    return a

def button_shop(deck):
    p,a,low=fit(deck,(-3.524,.156),'pearl','craft','环螺 贝壳 纽扣 首饰 雕刻',87,FAWN)
    # The shallow folds of the roof rise towards the water. The fascia
    # carries a turned mother-of-pearl button with four drilled holes.
    for i in range(10):
        x=-7.461+i*1.593
        h=4.037+.083*(i%2)+.412*cos((i-3)*.54)
        a.strut(87,tone(BONE,1.-.075*(i%2)),(x,-3.411,3.713),(x,3.283,h),1.599,.158)
        a.strut(-91,COPPER,(x-.791,-3.421,3.798),(x-.791,3.29,h+.091),.032,.059)
        a.block(87,FOREST if i%2 else TEAL,x,-3.412,3.52,1.585,.097,.397)
    low.block(87,BONE,-.292,.0,3.885,15.93,6.65,.491)
    for s in (-1,1):
        y=s*2.796
        a.block(87,NUT,-.66,y,3.439,15.88,.173,.243)
        for x in (-7.472,-1.419,6.078):
            column(a,low,x,y,3.581,FOREST)
            a.strut(87,FOREST,(x,y,2.681),(x,y-.707*s,3.574),.149)
            if s>0:
                a.block(87,NUT,x,y,3.9,.282,.211,1.044)
        if s>0:
            for x in (-6.537,-2.383,5.106):
                a.strut(87,NUT,(x,2.793,3.508),(x,-2.769,3.321),.146,.123)
    legend(p,a,deck.stop.title,-3.587,-3.513,3.276,FOREST)
    disk=shell_disk()
    # Orient the display button so that the recessed face points into the road.
    for points,_ in disk.parts.values():
        for j,(x,z,y,*extra) in enumerate(points):
            nx,nz,ny,*rest=extra
            points[j]=(x,y,-z,nx,ny,-nz,*rest)
    a.extend(disk,(2.968,-3.585,3.692))
    # Hand-fed pearl button drill with foot treadle, chuck, quill,
    # belt and a tray of shell blanks. A second bench sorts the sizes.
    bench(a,3.017,.713,2.508)
    a.block(91,FOREST,3.19,.71,.974,.58,.628,.168)
    a.drum(91,STEEL,3.194,.932,1.022,.069,.943,9)
    a.block(91,FOREST,3.192,.657,1.875,.376,.739,.282)
    a.drum(91,INK,3.19,.474,1.438,.078,.354,9,.101)
    a.drum(-90,BRASS,3.19,.474,1.061,.017,.388,8)
    a.pole(-91,BRASS,(3.369,.446,1.834),(3.652,.214,1.503),.025,n=7)
    for j in (0,1):
        a.drum(-91,INK,3.19,.456+.531*j,2.024,.163,.062,11)
    for s in (-1,1):
        a.block(-92,RUBBER,3.19+.16*s,.717,2.051,.024,.549,.039)
    a.strut(-91,STEEL,(3.521,.276,.499),(3.661,-.134,.219),.044)
    a.block(-91,STEEL,3.666,-.158,.181,.253,.215,.046)
    for x in (2.255,3.894):
        a.block(87,ASH,x,.689,.946,.414,.602,.112)
        for j in range(6):
            r=j*pi/3
            a.drum(-90,BONE,x+.103*cos(r),.644+.121*sin(r),1.003,.051,.029,7,.038)
    bench(a,4.079,2.393,3.856,CEDAR)
    for i in range(7):
        a.block(87,INK,2.527+i*.523,2.31,.982,.489,.468,.18)
        a.block(-90,(MILK,OCHRE,MIST,TEAL)[i%4],2.527+i*.523,2.31,1.079,.436,.418,.027)
    p.pair(a,low)
    sit(p,-6.491,1.296,pi*.5,2)


def round_table():
    a=Shape()
    a.drum(91,INK,.0,.0,.0,.274,.086,9,.22)
    a.drum(91,FOREST,.0,.0,.081,.092,.618,9,.073)
    a.drum(87,CEDAR,.0,.0,.69,.645,.093,14,.631)
    for i in range(2):
        x=-.386+.756*i
        a.drum(-90,CREAM,x,.02,.782,.114,.022,9)
        a.drum(-89,BONE,x,.02,.801,.054,.119,9,.079)
        a.drum(-85,BRONZE,x,.02,.922,.067,.007,9)
        a.drum(87,NUT,.935*(-1)**i,.156,.0,.141,.426,8,.19)
        a.drum(87,FOREST,.935*(-1)**i,.156,.423,.294,.072,9,.283)
    return a

def tea(deck):
    p,a,low=fit(deck,(-4.69,.213),'tea','food','凫湾 山茶 狭湾 热饮 崖景',82,SLATE)
    # Wind baffles across the cliff end. The descending steel roof stops
    # short of the crescent of tables in the lee of the glass.
    for x in (-7.807,-1.891):
        for s in (-1,1):
            y=s*2.643
            h=3.911-y*.161
            column(a,low,x,y,h,INK)
            a.strut(-91,STEEL,(x,y,2.616),(x,y-s*1.081,h+.181*s),.131,.096)
        a.strut(91,INK,(x,-3.756,4.446),(x,3.169,3.345),.184,.272)
    a.strut(91,FOREST,(-4.85,-3.917,4.656),(-4.85,3.417,3.473),7.769,.171)
    low.strut(91,FOREST,(-4.85,-3.917,4.62),(-4.85,3.417,3.499),7.769,.242)
    for x in np.linspace(-8.679,-1.021,12):
        a.strut(-91,STEEL,(x,-3.904,4.751),(x,3.469,3.557),.049,.058)
    for x in (-6.403,-3.0):a.block(91,INK,x,-3.611,4.209,.046,.062,.799)
    legend(p,a,deck.stop.title,-4.7,-3.673,3.91,CORAL,.526)
    a.block(87,NUT,-4.306,2.845,1.492,7.009,.191,2.989)
    a.block(87,NUT,-7.836,1.134,1.541,.179,3.605,3.08)
    for h in (.784,1.321,1.874,2.433):
        a.block(87,ASH,-4.5,2.544,h,5.703,.459,.057)
        for i in range(11):
            x=-7.093+.509*i
            a.block(87,(APRICOT,MILK,MOSS,DENIM)[(int(h*4)+i//2)%4],x,2.514,h+.21,.429,.348,.354)
            a.block(-87,FAWN,x,2.324,h+.211,.189,.049,.053)
    # Stout samovar, its upper flue and a pair of brass taps.
    bench(a,-1.515,1.868,1.248,NUT)
    a.lathe(90,COPPER,(-1.514,1.872,.884),
            [(.278,0.),(.297,.084),(.178,.195),(.31,.371),(.324,.717),(.301,.759),(.182,.836),(.072,.858),(.06,1.046)],12)
    for s in (-1,1):
        x=-1.515+s*.141
        a.pole(-90,BRASS,(x,1.651,1.227),(x,1.451,1.227),.036,n=6)
        a.drum(-90,BRASS,x,1.47,1.119,.027,.232,7)
        a.block(-87,NUT,x,1.463,1.352,.12,.037,.031)
    for i in range(4):
        x=2.025+i*1.953
        a.block(91,FOREST,x,3.499,1.211,.103,.109,2.42)
        if i:
            a.block(-85,MIST,x-.976,3.49,1.34,1.886,.031,1.973)
            a.block(87,CEDAR,x-.978,3.489,2.357,1.968,.154,.106)
            a.block(87,FOREST,x-.978,3.489,.291,1.97,.166,.445)
            a.block(-91,CREAM,x-.978,3.456,1.481,1.969,.023,.048)
    p.pair(a,low)
    for x,y,angle in ((3.07,1.885,.26),(6.364,1.73,-.21),(4.694,-1.266,1.48)):
        p.model('bluff.tea',round_table,x,y,.0,angle,10)

def silk():
    # Cut and hemmed lengths of fabric sag between successive tension rods.
    a=Shape()
    for j in range(5):
        x=-1.243+j*.622
        corner=[(x+.05*sin(i*2.4),-.137*cos(i*1.257),3.017-.412*i) for i in range(7)]
        body=(CORAL,OCHRE,DENIM,SEA,PLUM)[j]
        for i in range(6):
            strip=[]
            for h,d in ((i,-1),(i+1,-1),(i+1,1),(i,1)):
                u,v,z=corner[h]
                strip.append((u+d*.277,v,z))
            a.face(-97,body,strip)
            a.face(-97,tone(body,.79),[np.array(s)+[.0,.016,.0] for s in strip[::-1]])
        a.block(-97,CREAM,x+.044,-.033,.576,.551,.02,.071)
    return a

def dye(deck):
    p,a,low=fit(deck,(-4.129,-.128),'sew','weave','流灯 染布 裁缝 作坊',87,CEDAR)
    # Two sawtooth roof bays with northern clerestories and an external
    # drying frame leave the central promenade open to the sky.
    for centre in (-4.246,4.416):
        for x in (centre-2.893,centre+2.893):
            for y in (-2.918,2.973):column(a,low,x,y,3.678,NUT)
            a.block(87,NUT,x,.0,3.538,.237,6.487,.248)
        for j in (-1,1):
            y=j*1.787
            for mesh in (a,low):
                mesh.strut(91,SEA,(centre,y-1.787,3.779),(centre,y+1.787,5.017),6.872,.198)
            a.block(-85,WAVE,centre,y+1.755,4.331,6.82,.056,1.157)
            a.block(87,NUT,centre,y+1.76,4.954,6.91,.136,.13)
            for k in range(5):
                x=centre+(k-2)*1.651
                a.block(87,CEDAR,x,y+1.759,4.316,.091,.092,1.188)
                a.strut(87,NUT,(x,y-1.802,3.629),(x,y+1.781,4.883),.103,.176)
            a.block(87,CEDAR,centre,y+1.722,3.681,6.91,.188,.189)
        a.block(87,ASH,centre,-3.578,3.594,6.925,.149,.239)
    legend(p,a,deck.stop.title,-4.246,-3.698,3.413,PETROL,.48)
    for u in (-4.19,4.61):
        a.block(87,INK,u,2.136,3.159,4.413,.115,.129)
        for s in (-1,1):
            a.block(-91,STEEL,u+s*2.011,2.132,3.521,.05,.071,.835)
        p.model('loom.lengths',silk,u,2.163,.103,.0,10,hard=False)
    for j,(x,c) in enumerate(((2.411,CORAL),(4.101,TEAL),(5.9,DENIM))):
        a.drum(87,NUT,x,-.726,.0,.625,.965,12,.754)
        for h in (.21,.83):
            a.drum(-91,STEEL,x,-.726,h,.671+h*.13,.068,13)
        a.drum(-85,c,x,-.726,.965,.674,.018,13)
        a.strut(87,ASH,(x-.45,-.726,.941),(x+.761,-.671,2.085),.066,.134)
        a.strut(-97,(FAWN,MILK,MOSS)[j],(x-.163,-.863,.991),(x+.239,-1.501,1.068),.339,.105)
        a.block(-97,(FAWN,MILK,MOSS)[j],x+.239,-1.49,.734,.342,.08,.67)
    p.pair(a,low)
    sit(p,2.046,3.957,pi,1)


def flywheel():
    a=Shape()
    for t in np.linspace(.0,2*pi,17)[:-1]:
        def point(k):return (.706*cos(k),.0,.706*sin(k))
        a.pole(91,INK,point(t),point(t+pi/8),.065,n=6,cap=False)
    for k in range(4):a.strut(91,FOREST,point(k*pi/4),point(k*pi/4+pi),.063,.081)
    a.pole(91,BRASS,(.0,-.181,.0),(.0,.267,.0),.174,n=12)
    return a

def press(deck):
    p,a,low=fit(deck,(-4.015,.017),'design','artist','石砧 活字 票据 印刷 版画',81,SCORIA)
    # Local quarried stone end piers and steel tie rods support a folded
    # zinc roof. Leave the front and the two narrow ends open to the public.
    for x in (-7.102,-1.116,6.795):
        for y in (-2.953,2.787):
            a.block(81,STONE,x,y,1.644,.406,.502,3.304)
            low.block(81,SCORIA,x,y,1.697,.431,.509,3.401)
            for j in range(7):a.block(-81,SLATE,x,y,.182+.465*j,.419,.512,.073)
            a.block(91,INK,x,y,3.373,.612,.658,.205)
        a.block(91,PETROL,x,.0,3.526,.314,6.875,.21)
        a.block(91,PETROL,x,-.163,4.11,.147,.177,1.138)
        for s in (-1,1):a.strut(91,INK,(x,-.129,4.556),(x,3.192*s,3.585),.18)
    for s in (-1,1):
        for mesh in (a,low):
            mesh.strut(91,STEEL,(-.122,-.16,4.793),(-.122,3.553*s,3.649),15.17,.184)
        a.block(91,PETROL,-.141,3.479*s,3.477,15.134,.174,.267)
    for s in (-1,1):a.block(87,SLATE,-.09+s*3.984,2.907,1.508,5.917,.235,3.046)
    # A double rank of type cases backs the sales pitch. Leave the central
    # opening clear through to the rear promenade.
    legend(p,a,deck.stop.title,-4.103,-3.601,3.357,CORAL,.499)
    for row in range(5):
        for i in range(8):
            x=-6.471+.664*i
            z=.241+.403*row
            a.block(87,tone(CEDAR,1.-.08*((i+row)%3)),x,2.546,z,.635,.622,.386)
            a.block(-90,BRASS,x,2.222,z,.164,.063,.052)
    # Open frame platen press with paired flywheels, comb, inking
    # rollers, paper chute, foot bar and a stack of fresh folios.
    bench(a,3.326,.0,3.636,NUT,.705)
    for x in (2.013,4.22):
        a.strut(91,FOREST,(x,-.084,.689),(x+.788,-.078,2.273),.25,.279)
        a.strut(91,FOREST,(x+.691,.13,.722),(x+.061,.126,2.312),.203,.189)
        p.model('typewheel',flywheel,x+.303,-.426,1.577,.0,10)
    a.block(91,FOREST,3.451,.112,2.348,2.682,.598,.23)
    a.block(91,SLATE,3.477,-.007,1.321,1.518,.811,.139)
    a.block(91,INK,3.483,.008,1.762,1.615,.631,.119)
    for i in range(3):
        h=1.873+.106*i
        a.pole(-91,(BRASS,CORAL,INK)[i],(2.618,.058,h),(4.302,.058,h),.057,n=8)
    a.strut(91,STEEL,(3.384,.263,1.316),(3.384,1.014,1.595),1.19,.056)
    a.block(-87,PAPER,3.274,-.268,1.406,1.031,.843,.045)
    a.block(91,INK,3.244,-.26,.218,.844,.512,.093)
    a.strut(91,STEEL,(3.247,-.18,.212),(3.412,.22,.707),.109)
    bench(a,4.17,2.059,3.511,CEDAR)
    for j in range(5):
        a.block(-96,PAPER,2.781+.674*j,2.033,1.031,.572,.711,.28,(j-2)*.038)
        a.block(-96,RED,2.781+.674*j,2.044,1.178,.053,.696,.014)
    p.pair(a,low)

def ski_pair():
    a=Shape()
    for i in (-1,1):
        x=i*.092
        a.strut(87,APRICOT,(x,-.171,.184),(x,.0,2.146),.128,.046,up=(.0,1.,.0))
        a.strut(87,INK,(x,.0,2.13),(x,-.1,2.378),.126,.052,up=(.0,1.,.0))
        for h in (1.041,1.377):a.block(91,INK,x,-.137,h,.145,.151,.132)
        for h in (.385,1.817,1.926):a.block(-91,CREAM,x,-.194+.089*(h-.184),h,.131,.019,.057)
    return a

def snow_hut(deck):
    p,a,low=fit(deck,(-3.854,.34),'climb','ski','云杉 谷口 登山 雪橇 雪板 维修',87,NUT)
    # Steep split gable, avalanche-side gabion and steel snow fences.
    # The ridge is carried on laminated portals with separate king posts.
    for x in (-7.117,-.999,6.704):
        for s in (-1,1):
            column(a,low,x,s*3.18,3.659,CEDAR)
            a.strut(87,ASH,(x,.0,6.618),(x,s*3.191,3.514),.239,.261)
            a.strut(87,NUT,(x,s*1.731,3.511),(x,.0,5.563),.146,.142)
        a.block(87,NUT,x,.0,3.512,.244,6.907,.237)
        a.block(87,CEDAR,x,.0,5.084,.186,.171,3.151)
    a.block(87,INK,-.16,.0,6.628,15.708,.251,.211)
    for s in (-1,1):
        for m in (a,low):
            m.strut(91,INK,(-.149,.0,6.938),(-.149,3.997*s,3.129),15.618,.211)
        for x in np.linspace(-7.713,7.441,14):
            a.strut(-91,SLATE,(x,.0,7.067),(x,3.983*s,3.261),.081,.104)
            a.block(-91,RED,x,s*3.643,3.749,.068,.105,.469)
        for h in (3.806,3.929):a.block(-91,MIST,-.13,3.633*s,h,15.516,.051,.064)
        a.block(87,ASH,-.124,s*3.964,3.114,15.673,.184,.288)
    legend(p,a,deck.stop.title,-3.976,-4.101,3.196,CORAL,.428)
    for i in range(12):a.block(87,CEDAR,-4.354,3.328,.159+.28*i,6.624,.298,.268)
    a.block(81,STONE,-7.29,.0,.972,.427,6.111,1.947)
    a.block(91,INK,-7.29,.0,1.986,.493,6.138,.096)
    # Upright skis, separate bindings, a tuning cradle and a rescue sled.
    for s in (-1,1):a.block(87,ASH,4.005+s*2.349,2.534,.984,.141,.257,1.998)
    for h in (.185,1.665):a.block(87,NUT,4.02,2.479,h,4.912,.121,.11)
    for i in range(8):p.model('pine.skis',ski_pair,1.99+.562*i,2.348,.0,.0,10)
    bench(a,2.943,-.14,2.799,FAWN)
    for s in (-1,1):
        a.block(91,INK,2.929+s*.78,-.123,.982,.242,.677,.187)
        a.block(-87,RED,2.899,-.112+.128*s,1.09,2.109,.113,.04)
        a.strut(-87,RED,(3.918,-.112+.128*s,1.09),(4.161,-.112+.128*s,1.198),.115,.036)
    for x in (5.373,6.253):
        a.strut(91,STEEL,(x,-1.738,.069),(x,.733,.069),.118,.083)
        a.strut(91,STEEL,(x,.716,.068),(x,1.131,.38),.122,.085)
        for y in (-1.414,.413):a.block(91,STEEL,x,y,.211,.088,.111,.359)
    for j in range(9):a.block(87,APRICOT,5.812,-1.545+j*.269,.405,1.12,.221,.102)
    a.block(-97,OCHRE,5.833,-.582,.582,.824,1.797,.243)
    for j in (-1,1):a.block(-97,INK,5.812,-.542+j*.637,.725,1.015,.097,.052)
    p.pair(a,low)


def pot():
    a=Shape()
    a.drum(91,SLATE,.0,.0,.0,.434,.827,12,.382)
    a.drum(91,INK,.0,.0,.795,.455,.078,13)
    a.lathe(90,STEEL,(.0,.0,.814),[(.197,.0),(.329,.108),(.36,.447),(.39,.49),(.373,.518),(.331,.493),(.331,.42)],14)
    for s in (-1,1):
        a.pole(-91,RUBBER,(s*.328,.0,1.226),(s*.528,.0,1.245),.052,n=8)
    a.drum(-85,OCHRE,.0,.0,1.259,.329,.038,13)
    a.strut(-91,STEEL,(.182,-.115,1.291),(.438,-.24,1.777),.037)
    a.pole(-91,APRICOT,(.0,-.422,.584),(.0,-.49,.584),.071,n=9)
    return a

def broth(deck):
    p,a,low=fit(deck,(-3.822,.221),'soup','dine','椰渡 鲜汤 夜食 渔获',82,FAWN)
    # Round serving rotunda, scalloped awning and stainless exhaust hood.
    # The two sides of the low polygonal eave use contrasting canvas.
    x=-3.791
    for m in (a,low):
        m.drum(87,NUT,x,.0,3.464,4.261,.241,12,4.266)
        m.drum(97,RED,x,.0,3.682,4.24,1.721,12,.571)
        m.drum(91,INK,x,.0,5.376,.573,.522,12,.582)
        m.drum(91,RED,x,.0,5.866,.819,.466,12,.068)
    for j in range(12):
        u=j*pi/6;v=u+pi/6
        if j%2:
            face=[(x+r*cos(theta),r*sin(theta),z) for theta,r,z in
                  ((u,4.269,3.694),(v,4.269,3.694),(v,.576,5.425),(u,.576,5.425))]
            a.face(-97,MILK,face)
        a.strut(87,NUT,(x+cos(u)*4.258,sin(u)*4.258,3.683),(x+.536*cos(u),.536*sin(u),5.461),.071,.089)
        a.strut(97,FOREST,(x+4.201*cos(u),4.201*sin(u),3.36),(x+4.201*cos(v),4.201*sin(v),3.36),.133,.313)
    # The centre aisle runs between the rotunda and the dining canopy.
    # Bear the two aisle-side rafters on a short fork above the lintel
    # so neither the column nor its shoe projects into the through walk.
    for j in (1.5,3,5,7,10.5):
        u=j*pi/6
        foot=(x+cos(u)*3.971,sin(u)*3.971)
        column(a,low,*foot,3.561,RED)
        if j in (1.5,10.5):
            for d in (-1.,1.):
                v=u+d*pi/12
                a.strut(87,NUT,(*foot,2.683),(x+4.08*cos(v),4.08*sin(v),3.46),.107,.134)
            a.block(91,BRASS,*foot,2.67,.237,.237,.129)
    legend(p,a,deck.stop.title,x,-4.241,3.306,PETROL,.552)
    for j in range(2):p.model('stove.stock',pot,-5.196+j*1.397,2.414,.0,.0,10)
    a.block(91,STEEL,-4.494,2.311,2.558,2.749,1.138,.339)
    a.block(91,INK,-4.494,2.311,2.369,2.561,.985,.053)
    a.block(91,STEEL,-4.483,2.313,3.101,.816,.683,.932)
    bench(a,-6.324,.161,1.295,MOSS)
    for j in range(4):
        a.drum(-91,MILK,-6.56+j%2*.431,-.047+j//2*.402,.893,.121,.229,9,.181)
        a.drum(-91,RED,-6.56+j%2*.431,-.047+j//2*.402,1.117,.174,.019,9)
    for i in (1.389,4.817,8.019):
        column(a,low,i,2.846,3.149,FOREST)
        a.strut(87,NUT,(i,-1.163,2.666),(i,3.174,3.161),.168,.213)
        a.strut(87,ASH,(i,2.713,1.739),(i,.553,2.792),.165)
    for m in (a,low):
        m.strut(97,OCHRE,(4.74,-1.411,2.739),(4.74,3.351,3.293),7.331,.118)
    p.pair(a,low)
    for x in (2.94,6.396):
        p.model('bluff.tea',round_table,x,.951,.0,pi*.5,10,size=(1.036,1.036,1.))
    for s in (-1,1):
        sit(p,4.814+1.697*s,-2.746,.0,3)

def jar():
    a=Shape()
    a.lathe(81,MILK,(0.,0.,.0),[(.01,.0),(.153,.021),(.151,.064),(.19,.146),(.225,.358),
             (.198,.516),(.121,.58),(.115,.626),(.161,.673),(.142,.691),(.119,.674),
             (.081,.602),(.16,.483),(.164,.326),(.011,.287)],11)
    a.drum(-81,BLUE,.0,.0,.311,.228,.085,11)
    return a

def kiln(deck):
    p,a,low=fit(deck,(-4.395,-.135),'kiln','craft','曜石 窑炉 陶瓷 陶器 火山',81,SCORIA)
    # Stone arch, radiating brick rings and an open stack. The rear of
    # the hot chamber faces the open water, away from the sales alcove.
    x=4.287;y=.587
    for m in (a,low):
        m.drum(81,BRICK,x,y,.0,2.071,1.899,15,1.985)
        m.drum(81,SCORIA,x,y,1.881,2.016,1.894,15,.737)
        m.drum(81,BRICK,x,y,3.696,.742,4.737,11,.558)
    for h in (.359,1.091,1.731):
        a.drum(-91,INK,x,y,h,2.097-.042*h,.119,16)
    for h in (4.198,6.037,7.962,8.444):
        a.drum(81,tone(BRICK,.79),x,y,h,.752-(h-3.74)*.033,.151,12)
    a.drum(-91,INK,x,y,8.586,.482,.018,12)
    a.block(81,CHAR,x,-1.501,.666,1.398,.108,1.34)
    a.pole(81,CHAR,(x,-1.41,1.205),(x,-1.586,1.205),.687,n=14)
    for i in range(11):
        t=i*pi/11
        def foot(angle):return (x+.903*cos(angle),-1.578,1.111+.911*sin(angle))
        a.strut(81,tone(BRICK,1.02+.12*(i%2)),foot(t),foot(t+pi/11),.349,.388,up=(0.,1.,0.))
    for s in (-1,1):a.block(81,BRICK,x+s*.894,-1.574,.568,.368,.359,1.184)
    a.block(91,INK,x,-1.726,.676,1.469,.156,1.286)
    for h in (.274,.993):a.block(91,STEEL,x,-1.825,h,1.828,.084,.118)
    a.block(91,STEEL,x+.458,-1.92,.627,.098,.147,.471)
    a.block(81,SCORIA,x,-1.921,.084,2.693,.716,.172)
    for u in (-7.775,-1.409):
        for v in (-2.801,3.297):
            column(a,low,u,v,3.593,INK)
        a.block(87,NUT,u,.0,3.539,.28,7.159,.201)
    for mesh in (a,low):
        mesh.block(81,BONE,-4.559,.0,3.653,7.614,7.424,.237)
        mesh.block(91,FOREST,-4.559,.0,3.816,7.763,7.521,.113)
    for i in range(11):a.block(-87,CEDAR,-8.043+.687*i,.0,3.436,.171,7.651,.234)
    legend(p,a,deck.stop.title,-4.56,-3.781,3.537,FOREST,.451)
    # Made, glazed and boxed stock share the worktable, left aisle and
    # drying shelves. The right aisle has a covered fuel bin.
    for j in range(3):
        a.block(87,ASH,-4.504,2.92,.319+j*.826,5.572,.778,.11)
        for i in range(8-j):
            p.model('porcelain.vase',jar,-6.782+.641*i,2.849,.375+j*.826,.0,13,
                    size=(.852+j*.09,.852+j*.09,.781+.093*((i+j)%4)),dry=True)
    for u in (-7.293,-1.711):a.block(91,INK,u,2.991,1.237,.116,.746,2.474)
    a.block(91,SLATE,7.714,1.112,.505,1.443,3.122,1.022)
    for i in range(8):
        a.pole(87,NUT,(7.186,-.151+.342*i,1.097),(8.362,-.189+.342*i,1.117),.141,n=7)
    p.pair(a,low)
    sit(p,4.36,4.415,.0,1)

DESIGN=(button_shop,tea,dye,press,snow_hut,broth,kiln)

