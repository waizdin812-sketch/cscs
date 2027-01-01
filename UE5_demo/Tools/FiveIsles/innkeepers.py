"""Arrival rooms. The room keys and bookings are owned by stays.py.

The entry plane faces -Y. The owner has a 1.8 m working zone behind
the desk; the rear service corridor and the stair have a separate route.
Building-specific arrangements keep the original, saved room numbers.
"""
from civic import *
from tradecraft import bell,lectern,instrument
from specialties import arc,circle,signature
from joinery import book,drink
from parlours import grouping,welcome,entrance_side,conversation

WINE=srgb('642e36')
HONEY=srgb('bc8b52')
DEEP=srgb('22343c')
BRICK=srgb('9e5649')
MOSS=srgb('556140')
ALLOY=srgb('768188')
CLOTH=srgb('edd8bf')
TARNISH=srgb('568282')
INDIGO=srgb('2c465a')
SHADOW=srgb('302f30')
ICEWATER=srgb('90c6bf')
EBONY=srgb('402b25')
LILAC=srgb('79596d')
OLIVE=srgb('88874e')
STEEL=srgb('778389')

# x and y are survey dimensions. A short hostel with 10.36 m of lobby
# cannot support the procession used in a city hotel with 18 m of frontage.
# Desk, backdrop, lounge and ceiling are varied independently.
REGISTRY={
    'laundry':(-4.916,4.624,'cage','pigeon','washing',ALLOY,SKY),
    'boots':(5.667,5.157,'timber','peg','reading',NUT,COPPER),
    'conference':(-6.481,6.713,'angle','plan','meeting',TEAL,BRONZE),
    'executive':(8.077,6.907,'low','clock','business',INDIGO,BRASS),
    'atrium':(-8.331,8.716,'round','bronze','gallery',EBONY,BRASS),
    'resort':(7.896,5.447,'woven','sea','lagoon',TEAL,CLOTH),
    'family':(-4.626,4.14,'hearth','pigeon','tea',BRICK,ASH),
    'hostel':(6.16,4.136,'angle','plan','players',DENIM,AMBER),
    'capsule':(-5.227,5.746,'cabinet','letters','sleep',DARK,SKY),
    'refuge':(4.151,4.229,'field','peg','relief',STEEL,ORANGE),
    'ski':(-4.887,5.893,'timber','ski','reading',NUT,PLUM),
    'springs':(6.121,6.976,'stone','slats','onsen',GREY,BRONZE),
    'boat':(4.814,5.131,'woven','boat','coast',DEEP,ASH),
    'watch':(-4.28,4.779,'field','weather','tide',INDIGO,CREAM),
    'thermal':(-6.321,6.773,'round','slats','steam',TARNISH,MARBLE),
    'seafarer':(5.21,5.782,'cage','letters','cargo',MOSS,CREAM),
    'pilot':(-5.051,4.526,'low','weather','aviation',DEEP,BRASS)}
STACK={
    'round':(1.952,.984),'low':(1.888,.917),'woven':(1.713,1.022),'stone':(1.847,1.071),
    'cabinet':(1.561,.999),'field':(1.407,.944),'hearth':(1.236,.821),
    'cage':(1.277,.991),'timber':(1.667,1.019),'angle':(1.685,.978)}

def foundry(q,theme,j,grade):
    dx,cy,shape,wall,waiting,c,accent=REGISTRY[theme]
    s=1 if dx>0 else -1
    x,z=STACK[shape]
    a=Shape()
    wood=shape in ('timber','woven','hearth','angle')
    modern=shape in ('cabinet','low','cage','round')
    mat=87 if wood else 91 if modern or shape=='field' else 103
    casing=CREAM if shape=='stone' else GALV if modern else CEDAR if wood else GREY
    if shape=='round':
        # A curved joinery return, bevelled stone surface and inset brass
        # reveal. The accessible portion is lower than the concierge side.
        a.block(85,MARBLE,0.,.026,z-.057,2*x-.884,.967,.114)
        a.block(112,c,0.,.033,z*.49,2*x-.917,.894,z-.067)
        for k in (-1,1):
            tip=k*(x-.465)
            a.drum(112,c,tip,.033,.032,.444,z-.115,20)
            a.drum(85,MARBLE,tip,.026,z-.109,.48,.11,20)
            a.drum(-90,accent,tip,.033,.066,.458,.072,20)
            a.drum(-90,accent,tip,.033,z-.156,.46,.071,20)
            for n in range(9):
                t=n*pi/9.-pi*.5
                a.drum(-90,accent,tip+k*.449*cos(t),.033+.449*sin(t),.094,.012,z-.237,6)
        a.block(-90,accent,0.,-.414,.119,x*2.-.877,.051,.089)
        a.block(-123,tone(LAMP,.791),0.,-.422,z-.133,x*2.-.941,.024,.029)
    else:
        a.block(mat,c,0.,0.,z*.46,2*x-.122,.879,z*.907)
        a.block(91,accent,0.,-.016,z-.124,2*x,.919,.079)
        a.block(85 if not wood else 87,casing,0.,0.,z-.05,2*x+.016,.988,.099)
        a.block(mat,SHADOW,0.,-.412,.096,2*x-.08,.137,.106)
        if shape in ('timber','woven','stone'):
            if shape=='woven':
                for m in range(9):
                    a.block(-88,ASH if m%2 else HONEY,0.,-.463,.177+m*.084,2*x-.12,.043,.059)
                for m in range(15):
                    u=(m/14-.5)*(2*x-.16)
                    for k in range(4):
                        a.strut(-88,c,(u,-.468,.132+k*.177),(u,-.506,.207+k*.177),.046,.026)
            elif shape=='timber':
                for m in range(18):
                    a.block(-87,tone(c,.737+.147*(m%4)),(m/17-.5)*(2*x-.294),-.473,z*.5,.135,.094,z-.307)
                for k in (-1,1):
                    for h in (.24,.746):
                        a.pole(-90,BRASS,(k*(x-.17),-.509,h),(k*(x-.17),-.541,h),.038,n=7)
            else:
                for m in range(5):
                    for i in range(2):
                        a.block(-103,tone(c,.78+.11*((i+2*m)%4)),(m-2)*.689,-.469,.304+i*.331,.672,.066,.316)
        elif shape=='cage':
            # A real opening at standing height, no glass across the bell.
            for u in (-x+.086,x-.086):
                a.block(91,accent,u,-.297,1.798,.105,.104,1.736)
                a.block(91,c,u*.963,.124,1.685,.117,.797,1.408)
            a.block(91,accent,0.,-.247,2.62,2*x+.024,.277,.179)
            for k in range(14):
                u=(k-6.5)*(2*x-.24)/14
                bottom=1.976 if abs(u)<.83 else z
                a.drum(91,ALLOY,u,-.247,bottom,.019,2.57-bottom,6)
        elif shape=='cabinet':
            for i in range(9):
                a.block(91,ALLOY,(i-4)*.326,-.465,.477,.303,.073,.674)
                a.block(-123,SKY,(i-4)*.326,-.507,.646,.113,.022,.017)
        elif shape in ('low','field'):
            for k in (-1,1):
                a.block(91,accent,k*(x-.115),-.323,z*.508,.088,.356,z-.129)
            a.block(-91,DEEP,.0,-.453,.437,x*1.659,.031,.417)
            for k in range(7):a.block(-91,c,(k-3)*x*.204,-.477,.441,.034,.012,.382)
        if shape=='angle':
            # Side return on the outer end. Clerk enters via the centre.
            a.block(87,c,s*(x-.214),1.147,z*.461,.594,1.521,z*.909)
            a.block(85,MARBLE,s*(x-.214),1.164,z-.053,.699,1.64,.091)
            a.block(-91,accent,s*(x-.214),1.14,.144,.616,1.558,.071)
            a.block(-96,PAPER,s*(x-.214),1.113,z+.055,.344,.39,.103)
    # Contemporary registration or a handwritten docket and brass key.
    bell(a,.71,-.176,z)
    lectern(a,accent,z,j)
    if shape in ('low','round','cabinet','angle'):
        xx=-.813
        a.block(91,SHADOW,xx,.019,z+.047,.345,.31,.089)
        a.block(91,STEEL,xx,.018,z+.214,.08,.097,.34)
        a.block(91,SHADOW,xx,.0,z+.469,.583,.096,.365)
        a.block(-123,tone(SKY,.63),xx,.054,z+.468,.536,.013,.295)
        a.block(-91,STEEL,xx,.264,z+.043,.478,.147,.089)
        a.block(-91,SHADOW,xx,-.064,z+.433,.412,.032,.117)
        for n in range(3):a.block(-91,accent,xx-.08+n*.08,-.085,z+.431,.049,.019,.072)
    elif shape in ('field','cage'):instrument(a,-.597,.034,z,j)
    else:
        for i in range(3):book(a,-.689,.124,z+.037*i,.314,.036,PAINT[(j+i)%8],False)
        a.drum(-85,MARBLE,-.946,-.132,z,.062,.219,10,top=.075)
        for i in range(4):
            tip=(-.946+.116*cos(i*1.64),-.132+.117*sin(i*1.66),z+.392+.089*sin(i*4))
            a.pole(-113,FERN0,(-.946,-.132,z+.184),tip,.007,n=5)
            a.globe(-117,FABRIC[(i+j)%8],tip,.047,n=6,rows=3)
    q.put(a,k=13,dry=True)
    if shape in ('woven','timber','stone'):y=-.599
    elif shape=='round':y=-.518
    else:y=-.576
    title='客房登记' if grade<4 else '礼宾接待'
    # A small, local emblem. None of these signs consumes a district name.
    q.sign(50+j,title,{'family':'家庭旅馆','boat':'渔家住宿','pilot':'引航员旅社',
                       'seafarer':'船员轮休','refuge':'入山登记','watch':'观测员住宿',
                       'capsule':'领取舱卡','hostel':'床位查询','ski':'寄存雪具'}.get(theme,'入住与退房'),
              .0,y,z*.54,1.378,.176,.0,bg=('193a45' if j%2 else '522f25'),fg='f3dcba',motif=j,indoor=True)
    light(q,0.,0.,3.083,'pendant' if shape in ('timber','stone','woven','hearth') else 'tube')

FERN0=srgb('577758')

def timepiece(a,x,y,z,scale,minute,v=0):
    # Hands and hour ticks are one solid faceplate. These are display
    # clocks on the reception feature wall, separate from the town clock.
    for sy,r,metal,tint in ((.0,.373,90,BRASS),(-.036,.34,92,DEEP),(-.056,.313,85,CREAM)):
        a.pole(-metal,tint,(x,y,z),(x,y+scale*(sy-.016),z),scale*r,n=22)
    front=y-.089*scale
    for i in range(12):
        angle=i*pi/6
        a.strut(-92,DARK,(x+.243*scale*sin(angle),front,z+.243*scale*cos(angle)),
                 (x+.282*scale*sin(angle),front,z+.282*scale*cos(angle)),.018,.013)
    for hands,j in ((minute/60,.247),((v+minute/60)/12,.166)):
        a.strut(-92,DEEP,(x,front,z),(x+j*scale*sin(hands*2*pi),front,z+j*scale*cos(hands*2*pi)),.029,.025)
    a.pole(-90,BRONZE,(x,front,z),(x,front-.042,z),.023*scale,n=8)

def keywall(q,w,z,v,tag,accent):
    a=Shape()
    a.block(87,NUT,0.,0.,z,w,.197,1.509)
    a.block(87,EBONY,0.,-.108,z,w-.14,.076,1.39)
    width=(w-.201)/8
    for j in range(4):
        h=z-.604+j*.32
        a.block(87,CEDAR,.0,-.193,h,w-.133,.231,.029)
        for i in range(8):
            x=width*(i-3.5)
            a.block(87,ASH,x-.5*width,-.184,h+.159,.026,.197,.325)
            if tag=='pigeon':
                a.pole(-90,BRONZE,(x,-.203,h+.21),(x,-.241,h+.24),.012,n=6)
                if (j+i*3+v)%5!=0:
                    circle(a,-90,GOLD,x,-.245,h+.201,.042,.006,t=7)
                    a.block(-90,BRASS,x,-.254,h+.125,.022,.025,.088)
                    a.block(-97,accent,x+.034,-.251,h+.124,.067,.017,.081,.063*i)
            elif tag=='letters':
                a.block(-91,accent,x,-.281,h+.156,width-.028,.051,.265)
                a.block(-91,DARK,x,-.317,h+.199,width-.121,.026,.047)
                a.pole(-90,BRONZE,(x-width*.31,-.301,h+.09),(x-width*.31,-.347,h+.09),.021,n=7)
            else:
                for k in range((j*2+i+v)%4):
                    a.block(-96,PAPER,x,-.197,h+.038+.032*k,width-.063,.249,.031)
            a.block(-90,BRONZE,x,-.313,h,.117,.019,.047)
    q.put(a,k=13,dry=True)

def paddlewall(q,wall,stain):
    a=Shape()
    if wall=='ski':
        for i in range(7):
            x=(i-3)*.344
            a.block(87,FABRIC[i],x,.0,1.119,.151,.084,1.998)
            a.strut(87,FABRIC[i],(x,0.,2.111),(x,-.087,2.386),.147,.083)
            for z in (.64,1.141,1.893):
                a.block(-91,WHITE,x,-.047,z,.151,.016,.109)
            for z in (.84,1.192):
                a.block(91,SLATE,x,-.095,z,.108,.166,.238)
        for j in (.217,1.517):
            a.block(87,NUT,.0,.0,j,2.823,.255,.11)
    elif wall=='boat':
        for side in (1.,-1.):
            a.pole(87,ASH,(-1.342,side*.064,1.127+side*.708),(1.39,side*.064,1.127-side*.708),.044,n=8)
            a.strut(87,stain,(-.921,side*.064,1.127+side*.499),(-1.478,side*.064,1.127+side*.789),.244,.069,up=(0,1,0))
        circle(a,96,CORAL,0,-.243,1.61,.413,.093)
        for n in range(4):
            t=n*pi*.5
            arc(a,-96,WHITE,(0.,-.243,1.61),(1,0,0),(0,0,1),.413,t-.224,t+.224,.098,4)
    elif wall=='peg':
        a.block(87,ASH,0.,0.,1.932,3.067,.149,.115)
        for j in range(8):
            x=.39*(j-3.5)
            a.pole(91,BRASS,(x,-.034,1.862),(x,-.207,2.012),.026,n=6)
            if j%3==1:continue
            a.block(-97,FABRIC[j],x,-.207,1.521,.287,.097,.916)
            a.block(-97,tone(FABRIC[j],.721),x,-.276,1.012,.263,.064,.171)
            for i in (-1,1):
                a.strut(-97,FABRIC[j],(x+i*.167,-.206,1.891),(x+i*.196,-.239,1.234),.106,.067)
            for k in (1.45,1.719):a.drum(-90,BRASS,x,-.262,k,.018,.021,7)
        a.block(87,NUT,0.,-.114,.322,3.044,.349,.123)
        for x in (-1.349,1.349):a.block(87,CEDAR,x,-.106,.159,.141,.321,.323)
    else:
        # Five nested hoops around a pressure dial.
        for i in (-1,0,1):timepiece(a,i*.883,-.057,1.88,1.042,23,i*4+6)
        for i in range(7):
            a.block(-90,BRASS,(i-3)*.354,-.066,.848,.069,.043,.419+.341*cos(i))
    q.put(a,k=13,dry=True)

def backdrop(b,theme,j):
    dx,y,shape,wall,waiting,c,accent=REGISTRY[theme]
    p=b.front
    span=min(5.276,2.*(b.width*.5-abs(dx)-.61))
    yy=y+(2.931 if wall in ('peg','ski','boat','pigeon','letters') else 2.382)
    assert yy<b.depth-8.752,(theme,yy,b.depth)
    q=p.shift(dx,yy)
    a=Shape()
    if wall in ('bronze','sea','slats'):
        # Freestanding screens behind the owner. Vertical fins stop just
        # below the raised cornice. Each one attaches to the stone base.
        a.block(85,MARBLE,0.,.0,.147,span,.571,.291)
        a.block(85,MARBLE,0.,.0,2.947,span,.597,.171)
        m=90 if wall=='bronze' else 87
        for i in range(17):
            u=(i/16.-.5)*(span-.32)
            phi=.062+.277*cos(i*.417)
            a.block(m,c,u,.0,1.568,.124,.291,2.746,phi)
            a.block(-m,accent,u,-.184,1.517,.039,.067,2.545,phi)
        if wall=='sea':
            for j0 in range(5):
                for i in range(8):
                    u=(i/8.-.50)*(span-1.37)
                    v=((i+1)/8.-.50)*(span-1.37)
                    z=1.046+.208*j0
                    a.strut(-87,CREAM,(u,-.236,z+.124*sin(i*.893)),(v,-.236,z+.124*sin((i+1)*.893)),.066,.029)
        elif wall=='bronze':
            # A folded metal sunburst, centred on the arrival axis.
            for j0 in range(24):
                t=j0*pi/12
                r=1.16 if j0%3==0 else .861
                a.strut(-90,BRASS,(.374*sin(t),-.268,1.517+.374*cos(t)),
                      (r*sin(t),-.283,1.517+r*cos(t)),.065,.044)
            timepiece(a,0.,-.287,1.517,1.34,24,9)
        else:
            for i in range(3):
                x=(i-1)*.991
                a.pole(-91,BRASS,(x,-.265,1.943),(x,-.283,1.237),.017,n=6)
                a.globe(-123,tone(LAMP,.693),(x,-.278,1.29),.168,n=12,high=1.58)
    else:
        m=87 if wall in ('peg','ski','boat') else 99
        a.block(m,CREAM if wall!='pigeon' else ASH,0.,.057,1.43,span,.114,2.86)
        a.block(87,c,0.,-.016,2.842,span+.097,.234,.156)
        for side in (-1,1):
            a.block(87,c,side*span*.496,.0,1.407,.157,.192,2.864)
        if wall in ('letters','pigeon'):
            keywall(q.shift(0,-.116),min(2.99,span-.61),1.667,j,wall,accent)
        elif wall in ('boat','weather','peg','ski'):
            paddlewall(q.shift(0,-.082),wall,accent)
        elif wall=='plan':
            route_map(q,0.,-.134,j,k=13)
        else:
            for t in (-1.,0.,1.):
                timepiece(a,t*1.257,-.073,1.731,1.1,41,7+int(5*t))
                a.block(-91,c,t*1.257,-.085,1.072,.643,.056,.126)
                for k in (-1,0,1):a.block(-90,BRASS,t*1.257+.146*k,-.122,1.078,.073,.02,.068)
    q.put(a,k=13,dry=True)
    # Back wall is a screen, not a full partition. Keep access to both
    # rear rooms round the two ends.
    if abs(dx)>5.774:
        q.test(b.label+'flank',(-1 if dx>0 else 1)*(span*.5+.746),-.341)


def basin(q,kind,base,accent):
    # Recessed stone rim and bands below the waterline. Centre sculptures
    # are fixed to an island. The low baths have a timber seat and spout.
    a=Shape()
    if kind in ('steam','onsen'):
        dark=kind=='steam'
        stone=DEEP if dark else GREY
        a.block(103,stone,.0,0.,.118,3.096,1.453,.237)
        a.block(-111,ICEWATER,0.,.0,.296,2.842,1.216,.021)
        for side in (-1,1):
            a.block(103,stone,side*1.464,.0,.202,.181,1.45,.393)
            a.block(103,stone,.0,side*.683,.216,2.816,.149,.412)
            for j in range(6):
                a.block(85,tone(base,.8+.064*(j%3)),(j-2.5)*.511,side*.682,.409,.503,.221,.044)
        for k in (-1,1):
            x=k*1.459
            a.block(87,ASH,x,.0,.394,.197,1.121,.066)
            for j in range(3):
                a.block(87,NUT,k*.991,.955,.316,.113,.346,.531)
                a.block(87,WOOD[3+j],.0,.804+.125*j,.545,3.052,.117,.075)
        for j in range(4):
            loft(a,97,CREAM if j%2 else MIST,-.931,1.,.582+.081*j,.446,.297,.082,.029)
        side=1 if dark else -1
        a.drum(90,accent,side*1.455,.044,.399,.057,.531)
        a.pole(90,accent,(side*1.455,.044,.915),(side*.861,.044,.877),.058)
        a.pole(-111,ICE,(side*.862,.044,.872),(side*.855,.044,.292),.015)
        for j in range(3):circle(a,-111,CREAM,side*.855,.044,.309,.087+.081*j,.008,True)
    else:
        formal=kind=='gallery'
        r=1.495 if formal else 1.251
        stone=MARBLE if formal else SAND
        a.lathe(85 if formal else 103,stone,(.0,.0,0.),[(0.,.006),(.91*r,.006),(.91*r,.14),
            (r,.389),(r,.483),(r-.118,.483),(r-.138,.297),(.0,.297)],32)
        a.drum(-111,ICEWATER if formal else GLACIER,0.,0.,.321,r-.116,.062,32)
        circle(a,-90,accent,0.,.0,.479,r-.022,.018,True,32)
        if formal:
            a.drum(85,DEEP,0.,0.,.293,.384,.351,16,.313)
            # Three interlocking cast bronze orbits and suspension pins.
            for j in range(3):
                t=j*pi/3
                arc(a,90,tone(BRONZE,.83+.26*j),(.0,.0,1.431+.082*j),(cos(t),sin(t),0.),
                    (-.41*sin(t),.41*cos(t),.912),.883-.097*j,0.,2*pi,.049,22)
            a.globe(90,BRASS,(.0,.0,1.382),.239,18,rows=11)
            a.drum(90,BRASS,.0,.0,.602,.02,.81,9)
            for j in range(8):
                x,y=.414*cos(j*pi*.25),.414*sin(j*pi*.25)
                a.drum(-90,BRASS,x,y,.358,.044,.082)
                last=(x,y,.431)
                for i in range(1,8):
                    t=i/7
                    pt=(x*(1.+1.615*t),y*(1.+1.615*t),.428+1.82*t*(1-t)-.051*t)
                    a.pole(-111,ICE,last,pt,.013,n=6,cap=False)
                    last=pt
                circle(a,-111,MIST,pt[0],pt[1],.389,.109,.008,True,10)
        else:
            a.drum(103,SLATE,0.,0.,.261,.571,.344,12,.479)
            a.drum(-103,SOIL,.0,.0,.6,.452,.037,13)
            make(q,'palm',.0,.0,z=.621,var=3)
            for j in range(8):
                t=2*pi*j/8
                u,v=.853*cos(t),.853*sin(t)
                a.drum(-113,FERN0,u,v,.379,.139,.013,8)
                if j%3==1:a.globe(-117,PAPER,(u,v,.41),.078,n=8,rows=4,high=.626)
    q.put(a,k=13,dry=True)

def ceiling(q,formal,r):
    a=Shape()
    if formal:
        for k in range(3):
            h=2.431+.21*k
            radius=r*(.438+.265*k)
            circle(a,90,BRASS,.0,.0,h,radius,.033,True,29)
            circle(a,-123,LAMP,.0,.0,h+.029,radius,.022,True,29)
            for j in range(6*(k+1)):
                t=2*pi*j/(6*(k+1));x=radius*cos(t);y=radius*sin(t)
                if j%(k+1)==0:a.drum(91,BRONZE,x,y,h,.011,3.104-h,5)
                a.drum(-111,ICE,x,y,h-.122-.041*cos(t*4),.048,.135+.041*cos(t*4),7,.023)
    else:
        for i in range(12):
            x=2*r*(i-5.5)/12
            a.block(87,NUT if i%3 else CEDAR,x,0.,2.907,r*.112,2*r,.169)
        for j in (-1,1):
            a.block(87,ASH,.0,r*.769*j,3.039,2*r,.125,.097)
        for i,j in ((-.594,-.408),(.513,.467),(-.043,.445)):
            x,y=r*i,r*j
            a.drum(90,BRASS,x,y,2.34,.01,.629,7)
            a.globe(-123,LAMP,(x,y,2.388),.119,n=10)
            for t in range(6):circle(a,-88,HONEY,x,y,2.259+t*.067,.318-.031*t,.019,True,14)
            for t in range(8):
                th=t*pi/4
                a.pole(-88,ASH,(x+.318*cos(th),y+.318*sin(th),2.258),
                    (x+.143*cos(th),y+.143*sin(th),2.623),.011,n=5)
    q.put(a,k=13,dry=True,hard=False)

def pastime(q,kind,v):
    # Everyday objects visible from the door. Height and place settings
    # are measured from this table rather than stacked on a meal model.
    a=Shape()
    w,d=2.32,1.234
    for x in (-.976,.976):
        for y in (-.436,.436):
            a.block(87,NUT,x,y,.364,.12,.12,.724)
            a.block(-90,BRASS,x,y,.054,.136,.136,.093)
    a.block(87,CEDAR,.0,.0,.717,w,d,.117)
    if kind=='players':
        # Half-finished match. Rails, pockets, balls
        # and tapered cues along the long sides.
        a.block(97,FOREST,.0,.0,.789,2.221,1.156,.052)
        for sign in (-1,1):
            a.block(87,NUT,.0,.586*sign,.854,w,.114,.144)
            a.block(87,NUT,1.111*sign,.0,.853,.117,1.158,.145)
            for x in (-1.016,.0,1.016):a.drum(-92,SHADOW,x,.477*sign,.813,.069,.009,10)
        for j in range(8):
            u=-.721+.188*j
            t=.379*sin(j*5.)
            a.globe(-89,PAINT[j],(u,t,.859),.046,n=9,rows=5)
            a.globe(-96,PAPER,(u,t,.891),.02,n=6,rows=3)
        a.pole(-87,ASH,(-1.04,-.566,.939),(.427,-.569,.939),.022,.011)
        a.pole(-87,CEDAR,(-.401,.539,.939),(.981,.611,.939),.021,.011)
        a.globe(-89,WHITE,(.736,.271,.858),.045,n=9)
    elif kind=='aviation':
        # The pilot house belongs to harbour pilots. A scale approach
        # channel with paired buoys and a pilot cutter sits under glass.
        a.block(91,INDIGO,.0,.0,.817,2.181,1.131,.078)
        for j in range(10):
            u=(j-4.5)*.194
            for side in (-1,1):
                y=.299*side+.081*sin(j*.726)
                a.drum(-91,RED if side<0 else LEAF,u,y,.856,.027,.089,7,.014)
        a.block(91,WINE,-.213,.0,.918,.895,.272,.121)
        a.block(91,CREAM,-.203,.0,1.008,.871,.298,.077)
        a.block(91,AMBER,-.252,.0,1.111,.436,.222,.138)
        a.block(-111,SLATE,-.224,.0,1.147,.425,.229,.06)
        a.drum(-91,STEEL,-.27,.0,1.16,.009,.231,6)
        a.block(-91,PAPER,-.23,0.,1.368,.106,.031,.063)
        for side in (-1,1):
            a.strut(91,CREAM,(.225,.129*side,.972),(.445,.0,.976),.035,.113)
            a.block(-111,ICE,.0,.53*side,1.171,2.149,.012,.663)
            for x in (-1.081,1.081):a.drum(90,BRASS,x,.531*side,.805,.012,.703,6)
        a.block(-111,GLAZE,.0,.0,1.512,2.183,1.092,.02)
    else:
        a.block(-96,PAPER,-.148,.0,.796,1.657,.914,.024)
        for i in range(5):
            y=(i-2)*.142
            a.block(-96,MIST,-.133,y,.812,1.572,.012,.005)
            a.block(-96,MIST,(i-2)*.267,0.,.812,.01,.823,.005)
        for i in range(4):
            y=sin(i*2.644)*.196
            a.drum(-96,MOSS,-.695+.401*i,y,.817,.144,.006,9,.127)
            a.drum(-91,RED,-.69+.401*i,y,.823,.019,.04,5)
        for k in range(2):book(a,.89,-.273,.776+k*.049,.304,.046,NUT if k else TEAL,False)
        drink(a,.792,.3,.776,0)
    q.put(a,k=13,dry=True)


def kiosk(q,v):
    a=Shape()
    a.block(91,INDIGO,0.,0.,.166,.68,.49,.316)
    a.block(91,MIST,.0,.045,.911,.514,.327,1.566)
    a.block(91,SHUT,0.,-.154,1.311,.641,.128,.825)
    a.block(-123,TEAL,.0,-.221,1.378,.552,.021,.593)
    for i in range(4):
        a.block(-123,ICE,.0,-.236,1.233+.086*i,.413,.011,.024)
    a.block(-91,DEEP,0.,-.223,1.006,.271,.065,.044)
    a.block(-96,PAPER,.006,-.257,.988,.16,.071,.03)
    a.block(91,STEEL,.0,-.159,.883,.567,.246,.053)
    for i in range(4):
        for j in range(3):
            a.block(-92,SHADOW if i<3 else ORANGE,(j-1)*.063,-.228+.032*i,.921,.054,.025,.025)
    q.put(a,k=13,dry=True)

def waiting(b,grade,theme,serial):
    dx,dy,shape,wall,kind,col,accent=REGISTRY[theme]
    s=-1 if dx>0 else 1
    half=(b.width*.5-2.22)*.5
    cx=s*(half+2.22)
    q=b.front.shift(cx)
    v=serial%5
    edge=s*(half-.772)
    hi=b.depth-8.642
    # Front furniture stops two metres short of the cross-passage. Keep a
    # clear view from the vestibule and a direct line to the two rear doors.
    if kind=='washing':
        for i in range(3):detail(q,'washer',edge,1.351+i*.814,-s*pi*.5,i)
        pieces(q,[('wash',edge,4.436,-s),('basket',edge*.469,5.09,2),('bench',-.623,2.434,-1),
                  ('supply',edge,6.331,-s),('.rug',.016,5.792,1)])
        dispenser(q,-1.378,7.638,.0,2)
        light(q,1.419,2.639,3.076,'tube')
    elif kind=='reading':
        cold=theme=='ski'
        if cold:
            # Window seat with drying pegs at one end, rock-climbing
            # equipment at the other. Timber ends carry the fire surround.
            signature(q,'climb',edge,6.921,-s*pi*.5,.944)
            pieces(q,[('bookcase',edge,2.379,-s,v),('bench',-1.351*s,6.368,-s),
                      ('coat',edge,8.885,-s),('basket',edge*.771,4.267)])
        else:
            pieces(q,[('bookcase',-.993,1.038,2,3),('bookcase',.278,1.038,2,2),
                      ('club',1.413,2.443,1.678,2),('bench',edge,7.491,-s),('basket',1.687,7.941)])
        detail(q,'hearth',edge,4.967,-s*pi*.5,v)
        pieces(q,[('settee',-s*1.065,4.9,s,v),('.tea',.244*s,4.91,1),('.rug',0,4.956,1)])
    elif kind in ('meeting','business'):
        signature(q,'coffee',edge,2.713,-s*pi*.5,.913)
        if kind=='meeting':
            dining(q,.0,3.311,.0,seat='bent',var=v,people=6)
            for j in (-1,1):showtable(q,'office',j*2.117,7.754,.0,v)
        else:
            for j in (-1,1):showtable(q,'lounge',j*2.907,3.461,-j*pi*.5,v)
            for j in (-1,0,1):
                x=j*3.691
                showtable(q,'office',x,9.251,0.,v)
                if j!=-1:divide(q,x-2.412,7.521,x-2.412,10.316,glass=True,top=2.216)
            ceiling(q.shift(0,5.429),True,1.72)
        make(q,'palm',-edge,1.274,var=v)
    elif kind in ('gallery','lagoon'):
        city=kind=='gallery'
        center=6.689 if city else 5.461
        basin(q.shift(.0,center),kind,col,accent)
        ceiling(q.shift(.0,center),city,2.536)
        for side in (-1,1):
            grouping(q,side*(half-2.162),center,-side*pi*.5,kind,serial+side)
            make(q,'palm' if city else 'planter',side*(half-1.279),1.771,var=v)
            if city:grouping(q,side*3.411,hi-4.883,pi,kind,serial)
            elif side<0:grouping(q,-2.847,hi-4.883,.0,kind,serial+3)
            else:
                # Two cane chairs looking back into the courtyard.
                q.model(('cane',1),lambda:conversation('cane',2),2.533,hi-4.611,.0,.311,dry=True)
                q.model(('cane',1),lambda:conversation('cane',2),4.378,hi-4.188,.0,-.572,dry=True)
                signature(q,'coffee',3.926,hi-6.331,pi,.737)
            light(q,side*3.519,hi-4.123,3.056,'pendant')
        if city:
            # Piano, visitor book and music stand in the corner of the
            # gallery, kept separate from the rear suite doors.
            piano(q.shift(.0,1.972,theta=.097))
            grouping(b.front,dx,hi-4.645,0.,kind,v)
            make(b.front,'palm',-s*(b.width*.5-1.529),hi-6.961,var=3)
        else:
            make(q,'bench',.0,1.349,pi,var=v)
            signature(b.front,'floral',dx-3.633,hi-3.96,.0,.899)
            showtable(b.front,'green',dx+2.086,hi-4.426,-pi*.5,v)
    elif kind=='tea':
        pieces(q,[('.ice',edge,1.346,-s),('.sink',edge,2.636,-s),('kitchen',edge,4.069,-s),
                  ('settee',-.78,7.241,0,v),('.tea',-.83,5.967,0,v),('planter',1.014,7.454)])
        dining(q,-.919,2.849,pi*.5,seat='bent',var=v)
    elif kind in ('players','aviation','tide','coast'):
        y=4.685 if kind!='players' else 5.093
        pastime(q.shift(.0,y,theta=.0 if kind=='players' else .18*s),kind,v)
        if kind=='players':
            pieces(q,[('sofa',-.927,1.328,2),('club',1.275,1.644,1.599),('bookcase',edge,4.731,-s),
                      ('bench',1.792,8.174,0),('settee',-1.198,8.196),('planter',edge,8.457)])
            dispenser(q,edge,6.938,-s*pi*.5,v)
        elif kind=='aviation':
            pieces(q,[('settee',.0,1.282,2,v),('club',1.886,2.149,1.596),('bookcase',edge,6.839,-s)])
            route_map(q,-.71,8.281,v,k=13)
        elif kind=='coast':
            signature(q,'tackle',edge,2.338,-s*pi*.5,.846)
            pieces(q,[('bench',-.311,3.261,2),('bent',.423,5.674),('basket',edge,5.188),
                      ('supply',edge,7.366,-s),('settee',.535,8.18,0,v)])
        else:
            pieces(q,[('bookcase',edge,1.637,-s),('bench',-.611,2.033,2),
                      ('bent',.457,5.729,0),('desk',-.799,7.597),('bent',-.747,6.622,2)])
            signature(q,'camera',edge,6.821,-s*pi*.5,.855)
        light(q,0.,y,3.079,'tube' if kind=='players' else 'pendant')
    elif kind=='sleep':
        for i in range(4):make(q,'locker',edge,1.382+i*1.389,-s*pi*.5,var=i)
        for i in range(2):kiosk(q.shift(-.874+1.122*i,1.007,theta=pi),i)
        pieces(q,[('bench',.718,4.068,1),('basket',1.884,5.697),('bench',-.869,6.661),('case',edge,7.34,-s)])
        dispenser(q,.384,8.118,.0,v)
    elif kind=='relief':
        pieces(q,[('bunks',edge*.876,2.043,0),('supply',edge,4.685,-s),('box',edge*.543,4.561),
                  ('locker',edge,6.627,-s),('repair',.383,7.29),('chair',.249,6.489,2),('bench',1.49,2.286,1)])
        signature(q,'pharma',.584,1.026,pi,.713)
    elif kind in ('onsen','steam'):
        y=4.662 if kind=='steam' else 5.206
        basin(q.shift(s*.634,y),kind,col,accent)
        ceiling(q.shift(.0,y),False,1.882)
        pieces(q,[('locker',edge,1.685,-s),('supply',edge,3.117,-s),('planter',edge,5.883),
                  ('bench',s*.752,y-1.621,2),('settee',-s*2.72,y,s),('.tea',-s*1.483,y,1)])
        showtable(q,'green' if kind=='steam' else 'lounge',.52,hi-4.069,pi if kind=='steam' else .0,v)
    elif kind=='cargo':
        for i in range(3):
            make(q,'locker',edge,1.276+i*1.377,-s*pi*.5,var=i)
        pieces(q,[('crate',edge,5.426),('basket',edge*.673,6.468),('bench',.962,2.898,1),
                  ('bench',.949,5.124,1),('archive',edge,8.194,-s)])
        signature(q,'sail',.208,8.135,.0,.946)
    else:raise ValueError((kind,theme))
    if kind not in ('gallery','lagoon','steam','onsen','players','aviation','coast','tide'):
        light(q,.0,4.353,3.076,'pendant' if grade>1 else 'lamp')
    yaw=math.degrees(atan2(3.807,cx))
    b.front.shot(b.label[:-1]+'_lounge',0.,1.293,.0,yaw,-9,hour=13.63)


def piano(q):
    # Upright. The hinge, board, legs and pedals face the pianist on +Y.
    a=Shape()
    a.block(87,EBONY,.0,.0,.686,1.816,.431,1.349)
    a.block(87,SHADOW,.0,.244,1.013,1.729,.124,.58)
    a.block(87,SHADOW,.0,.026,1.37,1.876,.52,.076)
    a.block(87,EBONY,.0,.414,.677,1.782,.483,.132)
    a.block(90,BRASS,.0,.309,.949,1.669,.021,.043)
    for sign in (-1,1):
        a.drum(87,SHADOW,.829*sign,.531,.006,.057,.642,10,.04)
        a.block(87,EBONY,.845*sign,.416,.776,.111,.481,.136)
        a.block(-90,BRASS,.071*sign,.326,.085,.036,.227,.023)
    for i in range(52):
        x=(i-25.5)*.03
        a.block(-85,CREAM,x,.481,.756,.028,.312,.038)
        if i%7 not in (1,4) and i<51:
            a.block(-92,SHADOW,x+.015,.408,.788,.017,.174,.044)
    for i in (-1,1):
        a.block(-96,PAPER,.129*i,.338,1.066,.247,.025,.305)
        for j in range(7):
            a.block(-96,SLATE,i*.129,.355,1.144-j*.033,.174,.008,.006)
        for j in (-1,1):a.block(87,EBONY,.314*i,1.114+j*.173,.22,.063,.063,.432)
    loft(a,97,SHADOW,.0,1.114,.419,.816,.433,.113)
    q.put(a,k=13,dry=True)

def arrival(b,grade,theme,serial,cart):
    dx,cy,shape,wall,kind,c,accent=REGISTRY[theme]
    p=b.front
    s=1 if dx>0 else -1
    welcome(b,theme,dx,cy,grade)
    foundry(p.shift(dx,cy),theme,serial,grade)
    backdrop(b,theme,serial)
    waiting(b,grade,theme,serial)
    # Baggage belongs in the side bay. Keep the service approach on
    # the centreline side open for staff returning from their rounds.
    outer=b.width*.5
    px=s*(outer-1.304)
    if grade>=3:
        for j in range(1+(grade>=4)):
            p.model(('luggage',j),lambda:cart(j),px,cy-.963+1.52*j,0.,s*1.157,dry=True)
        make(p,'palm',px,1.333,var=serial%5)
        entrance_side(p.shift(px,2.696,0.,-s*pi*.5),theme,serial)
        make(p,'settee',s*(outer-3.696),1.054,pi,var=grade%5)
        if grade>=4:
            light(p,dx,2.493,3.1,'pendant')
            make(p,'planter',s*(outer-5.738),1.069,var=1)
    else:
        # Small houses and hostels have a shelf or lockers by the desk.
        if outer-abs(dx)>4.22:make(p,'coat' if grade==2 else 'locker',px,cy,-s*pi*.5,var=grade)
        if kind in ('coast','relief','cargo','tide'):
            pieces(p,[('basket',px,1.084),('supply',px,2.867,-s,serial)])
        else:
            pieces(p,[('bench',s*(outer-2.768),.881,2,serial),('planter',px,1.484)])
    if theme=='boat':porch(b,2.136)
    hi=b.depth-8.642
    for end in (-1,1):
        p.checkpath(b.label+'rear'+str(end),[(.0,hi-1.283,0.),(end*(outer*.5+1.11),hi-1.283,0.)])
    return dx,cy


def club_table(q,wide):
    # Large board table with an inset cable trough, sockets and pitchers.
    a=Shape()
    for side in (-1,1):
        a.block(87,EBONY,side*(wide*.5-1.132),0.,.378,.387,1.073,.754)
        a.block(-90,BRASS,side*(wide*.5-1.132),0.,.079,.617,1.231,.138)
        for j in range(3):
            x=side*(j+.5)*(wide-1.307)/6.
            a.block(-91,SHADOW,x,.0,.812,.416,.203,.018)
            a.block(-90,BRONZE,x,.0,.824,.29,.057,.017)
    a.block(87,NUT,0.,0.,.757,wide,1.828,.101)
    for side in (-1,1):
        for i in range(6):
            x=(i-2.5)*(wide-.937)/6.
            make(q,'bent',x,1.15*side,.0 if side>0 else pi,var=1)
            a.block(-97,TEAL,x,.581*side,.815,.681,.42,.014)
            a.block(-96,PAPER,x,.582*side,.83,.224,.33,.023,.07*sin(2*i))
            a.block(-91,BRASS,x+.217,.569*side,.834,.021,.18,.014)
            drink(a,x-.243,.429*side,.826,2 if i%3==1 else 0)
        a.drum(85,CREAM,side*wide*.368,0.,.804,.082,.163,9)
        make(q,'flowers',side*wide*.368,.0,z=.943,var=1)
    q.put(a,k=13,dry=True)
    for x in (-wide*.281,.0,wide*.281):light(q,x,.0,3.074,'pendant')

def sky_dining(b,floor_no):
    from breakfast import circular,pass_line,sky_runner
    from parlours import grouping
    q=b.floor(floor_no)
    fine=floor_no==4
    w=b.width
    d=b.depth
    n=b.code+1
    x=w*.251
    # Do not reserve the fire stair or the landing for the bar.
    for side in (-1.,1.):
        divide(q,side*2.251,d-7.58,side*2.251,d,glass=True)
        for y in (3.095,d-9.06):make(q,'palm',side*(w*.5-1.436),y,var=3)
    if fine:
        # Three window-facing bays separated by timber fins, plus a
        # staffed island for plated dishes beside the open preparation line.
        for i in range(3):
            y=5.138+i*5.528
            for side in (-1,1):
                u=side*(w*.5-4.721)
                dining(q,u,y,.0,'dine',i+2,6)
                ceiling(q.shift(u,y),False,1.61)
                if i!=2:
                    t=Shape()
                    t.block(85,MARBLE,0.,0.,.254,5.064,.411,.486)
                    for j in range(14):t.block(87,EBONY,(j-6.5)*.36,0.,1.717,.097,.134,2.692)
                    q.put(t,u,y+2.765,k=13,dry=True)
        for i in range(2):
            for sign in (-1,1):
                dining(q,6.177*sign,5.544+i*5.973,pi*.5,'bent',i,4)
                light(q,6.177*sign,5.544+i*5.973,3.036,'pendant')
        for sign in (-1,1):
            circular(q,sign*5.792,15.368,4,.227*sign)
        sky_runner(q,d-9.94)
        # No stools in the two-metre service aisle. The guest can
        # approach the centre section and watch the kitchen behind it.
        star=q.shift(-x,d-7.966)
        checkout(star,.0,.0,.0,2,False)
        for sign,craft in ((-1,'grill'),(1,'noodle')):
            signature(star,craft,sign*2.536,0.)
            make(star,'supply',sign*4.521,2.446,-sign*pi*.5,var=1)
        for j,form in enumerate(('.ice','.larder','.range','.sink','.ice')):
            pieces(star,[(form,(j-2)*1.383,6.932,0,j)])
        for j in (-1.,1.):
            signature(star,'bake' if j<0 else 'fresh',1.376*j,4.158,pi)
            light(star,1.376*j,4.158,3.041,'tube')
        station(star,n,'云台开放餐台',.0,-1.448,90.,'meal',alt=(.0,1.279))
        # Private dining has a sliding glass screen and a continuous
        # central opening onto the observation aisle.
        divide(q,2.459,d-8.218,w*.5,d-8.218,[(x-2.459,2.348)],glass=True)
        club_table(q.shift(x,d-4.284),9.117)
        for s in (-1,1):
            make(q,'planter',x+5.591*s,d-2.729,var=3)
            make(q,'shelf',x+5.368*s,d-5.284,-s*pi*.5,var=2)
    else:
        # The harbour's executive club has two private booths and a
        # glazed boardroom, across the spine from an espresso counter.
        u=(w*.5+2.874)*.5
        span=w*.5-2.874
        divide(q,-2.874,.082,-2.874,10.056,[(4.859,2.094)],glass=True)
        divide(q,-w*.5,10.056,-2.874,10.056,glass=True)
        club_table(q.shift(-u,5.472),8.516)
        detail(q,'screen',-u,1.166,pi,3)
        for xx in (-u-4.051,-u+4.051):make(q,'bookcase',xx,1.054,pi,var=3)
        for i in (-1,1):
            x1=-u+i*span*.25
            y=d-6.793
            if i==1:divide(q,-u,y-3.113,-u,y+6.417,colour=CREAM)
            showtable(q,'lounge',x1,y,.0,i+3)
            showtable(q,'office',x1,y+4.61,.0,i+3)
            for py in (y,y+4.72):light(q,x1,py,3.08,'lamp')
        for k in range(2):
            y=5.156+5.226*k
            grouping(q,u-3.411,y,pi*.5,'club',k)
            grouping(q,u+2.648,y,-pi*.5,'lagoon',k+2)
            ceiling(q.shift(u,y),True,1.527)
        bar=q.shift(u,d-7.033)
        station(bar,n,'帆港酒廊吧台',.0,-1.37,90.,'coffee',alt=(.0,1.178))
        checkout(bar,0.,0.,.0,4,False)
        for sign,craft in ((-1,'coffee'),(1,'tea')):
            signature(bar,craft,sign*2.569,.0)
            make(bar,'planter',sign*4.822,.0,var=1)
        rack(bar,'spirits',-2.479,5.939,.0,0)
        for j,form in enumerate(('tea','grain')):
            pass_line(bar,j*2.479,5.939,form,3)
        light(bar,.0,3.962,3.078,'tube')
    q.checkpath('executive',[(.0,d-6.544,0.),(.0,2.,0.),(w*.289,2.,0.)])
    q.checkpath('order'+str(n),[(.0,d-9.395,0.),((-x if fine else u),d-9.395,0.),
                             ((-x if fine else u),d-(9.414 if fine else 8.403),0.)])
    q.shot('sky'+str(b.code),.0,d-9.351,.0,-42,-5,hour=16.825)
    q.shot('restaurant'+str(b.code),-.231,2.144,.0,144. if not fine else 123.,-9,hour=14.16)

