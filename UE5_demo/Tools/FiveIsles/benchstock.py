"""Workshop machines, stock and fittings used on the roads between towns.
Bases and work faces have collision. Handles, lettering, cables and tools
are separate non-blocking detail. Model datum is floor level at the centre.
"""
from math import sin,cos,pi
from functools import lru_cache
import numpy as np
from forms import (Shape,srgb,tone,BLACK,DARK,BRASS,BRONZE,CEDAR,ASH,NUT,WHITE,MIST,GLAZE,CREAM,
                   PLUM,TEAL,COPPER,LEAF,PAPER,GREY,DENIM,RUBBER,LAMP)
from joinery import fitting,loft,drink,book,FABRIC,PAINT,WOOD
from rooms import kit
from counterstock import samples
from shopware import suite,STOCK,MEALS,CRATES,GROCER,WORKGEAR
from guilds import exhibit

IRON=srgb('434747')
GALV=srgb('8e9898')
SLATE=srgb('3a4548')
OXIDE=srgb('933e2a')
JADE=srgb('31655e')
NAVY=srgb('243949')
PALE=srgb('d5cbb8')
CEDAR_LIGHT=srgb('b68e6e')
SAGE=srgb('839176')
CLAY=srgb('ae623e')
SAFETY=srgb('e6b642')
STEEL=srgb('667778')

def gearbox(a,c,x,y,z):
    # Cast motor with ventilated fan cover and an individual terminal box.
    for s in (-1,1):
        a.block(91,SLATE,x+s*.226,y,z-.201,.12,.532,.093)
    a.pole(91,c,(x-.314,y,z),(x+.317,y,z),.219,n=12)
    for i in range(10):
        u=x+(i-4.5)*.059
        a.pole(-91,tone(c,1.284),(u,y,z),(u+.017,y,z),.237,n=12)
    a.pole(91,IRON,(x-.418,y,z),(x-.291,y,z),.221,.214,n=12)
    for j in range(5):
        a.strut(-91,GREY,(x-.421,y-.118,z+.047*(j-2)),(x-.421,y+.117,z+.047*(j-2)),.012)
    a.block(91,c,x+.061,y-.211,z+.112,.233,.161,.131)
    a.block(-96,PAPER,x+.057,y-.302,z+.112,.133,.012,.053)

def pump(a,v):
    c=[JADE,DENIM,COPPER][v%3]
    a.block(81,GREY,.0,.0,.118,2.118,1.124,.236)
    a.block(91,SLATE,.0,.0,.309,1.867,.77,.146)
    gearbox(a,c,-.434,-.031,.627)
    a.pole(91,STEEL,(-.176,-.031,.627),(.333,-.031,.627),.107)
    a.pole(91,c,(.281,-.031,.627),(.632,-.031,.627),.283,n=14)
    a.pole(91,SLATE,(.548,-.031,.627),(1.046,-.031,.627),.117,n=10)
    a.drum(91,IRON,.476,-.031,.796,.113,1.137)
    for j in range(3):
        a.drum(91,c,.476,-.031,1.045+j*.375,.173,.073)
    a.pole(91,GALV,(.478,-.031,1.919),(-.971,-.031,1.919),.114,n=10)
    for s in (-1,1):
        a.drum(91,DARK,-.798,s*.331,.379,.048,1.635,7)
        a.block(-91,IRON,-.798,s*.306,1.782,.112,.241,.092)
    a.block(91,SLATE,-.798,.0,2.019,.117,.752,.076)
    for jj in range(2):
        x=.154-.395*jj
        a.pole(-91,BLACK,(x,-.097,1.933),(x,-.253,1.933),.12,n=12)
        a.pole(-89,WHITE,(x,-.254,1.933),(x,-.267,1.933),.096,n=12)
        a.strut(-91,OXIDE,(x,-.275,1.934),(x-.033+jj*.071,-.275,1.993),.015)
    a.pole(-91,BRONZE,(.46,.0,1.306),(.46,-.368,1.306),.032)
    for j in range(10):
        t=j*pi/5
        s=(j+1)*pi/5
        a.strut(-91,OXIDE,(.46+.16*cos(t),-.364,1.306+.16*sin(t)),(.46+.16*cos(s),-.364,1.306+.16*sin(s)),.024)
        if j%2==0:a.strut(-91,OXIDE,(.46,-.364,1.306),(.46+.16*cos(t),-.364,1.306+.16*sin(t)),.021)

def radio(a,v):
    a.extend(fitting('desk',2),(.0,.061,0.))
    # Radios and reel receivers sit on a second bridge, leaving a writing shelf.
    for s in (-1,1):a.block(87,NUT,s*.784,.279,1.038,.057,.289,.496)
    a.block(87,ASH,0,.231,1.292,1.638,.436,.054)
    for s in (-1,1):
        x=.365*s
        a.block(91,[IRON,TEAL,DENIM][v%3],x,.181,1.489,.682,.354,.336)
        a.block(-91,DARK,x,-.012,1.486,.624,.066,.251)
        for j in range(3):
            u=x-.091+j*.16
            a.block(-123,LAMP,u,-.048,1.517,.121,.017,.064)
            a.pole(-91,STEEL,(u,-.046,1.422),(u,-.073,1.422),.039,n=8)
        a.pole(-91,GALV,(x-.212,-.041,1.504),(x-.212,-.073,1.504),.086,n=12)
        for j in range(6):
            a.block(-91,IRON,x,.028+j*.051,1.661,.538,.014,.013)
    for k in range(2):
        a.pole(-91,GREY,(.542+k*.127,.26,1.635),(.454+k*.312,.291,2.374+k*.375),.014,.007)
    a.extend(fitting('bent',v),(.113,-.739,.0),pi)

def bins(a,v):
    a.block(91,IRON,.0,.0,.098,1.459,1.367,.186)
    a.lathe(92,tone(GALV,1.-.082*v),(.0,.0,.0),[(.139,.463),(.657,.933),(.663,2.21),(.432,2.533),(.237,2.548)],14)
    for z in (.957,1.349,1.714,2.121):
        a.drum(-91,STEEL,.0,.0,z,.684,.044,14)
    for x in (-.506,.506):
        for y in (-.476,.476):a.block(91,STEEL,x,y,.637,.077,.081,1.014)
    a.drum(91,SLATE,.0,.0,2.515,.273,.123)
    a.block(91,DARK,.0,.0,.401,.293,.374,.212)
    a.block(91,IRON,.0,-.266,.321,.291,.467,.047)
    a.block(-91,SAFETY,.0,-.48,.44,.349,.062,.063)
    a.block(-96,CREAM,.0,-.664,1.569,.354,.024,.258)

def trestle(a,v):
    for i in (-1,1):
        for j in (-1,1):
            a.strut(87,NUT,(i*.739,j*.437,.0),(i*.739,j*.143,.791),.082,.114)
        a.block(87,CEDAR,i*.739,.0,.296,.061,.724,.091)
    a.block(87,ASH,.0,.0,.818,2.089,.872,.094)
    a.block(87,CEDAR,.0,.0,.284,1.584,.068,.069)
    for j in range(3):
        a.block(-87,tone(WOOD[v],.762+.114*j),-.284,.232,.891+j*.05,1.349-.167*j,.168,.046)
    for x in (.157,.266,.375):a.block(-91,IRON,x,.073,.888,.049,.317,.041)
    a.block(-91,TEAL,.587,-.193,.944,.563,.231,.148)
    a.block(-87,NUT,.674,-.193,1.111,.211,.116,.187)
    a.block(-91,GREY,.65,-.194,1.219,.367,.119,.062)
    a.block(-87,NUT,-.469,-.198,.895,.656,.078,.045,.073)
    a.block(-91,DARK,-.773,-.206,.901,.082,.213,.073,.073)

def oven(a,v):
    a.block(91,IRON,.0,.0,.123,1.396,.941,.239)
    a.block(89,[CREAM,PALE,STEEL][v],.0,.0,1.129,1.506,.997,1.869)
    for j in range(3):
        z=.691+.461*j
        a.block(91,SLATE,.0,-.504,z,1.411,.061,.419)
        a.block(-111,DARK,.0,-.545,z,1.198,.033,.264)
        a.block(-90,GALV,.0,-.622,z+.166,1.122,.061,.042)
        for s in (-1,1):a.block(-91,GALV,s*.52,-.573,z+.166,.042,.127,.053)
    for j in range(8):
        x=(j-3.5)*.167
        a.pole(-91,IRON,(x,-.489,1.918),(x,-.561,1.918),.066,n=10)
        a.block(-123,LAMP,x,-.551,1.813,.056,.021,.022)
    a.block(91,GREY,.0,.0,2.094,1.569,1.064,.112)
    a.drum(91,STEEL,.336,.176,2.106,.151,.977)

def worktable(a,v):
    a.extend(fitting('repair',v))
    a.extend(fitting('stool',v),(-.24,-.782,.0))
    # Folded tool silhouettes on a peg board at standing height.
    a.block(91,SLATE,.0,.336,1.454,1.684,.037,1.248)
    for j in range(5):
        x=(j-2)*.263
        a.strut(-91,GALV,(x,.297,1.124),(x+.051,.297,1.733),.033)
        a.pole(-91,[OXIDE,JADE,SAFETY][j%3],(x,.296,1.105),(x+.019,.296,1.313),.036,n=7)
        if j%2:
            a.block(-91,STEEL,x+.065,.294,1.706,.231,.094,.047)
        else:
            a.pole(-91,GALV,(x+.061,.268,1.742),(x+.061,.294,1.742),.076,n=9)

def tyres(a,v):
    for s in (-1,1):
        a.block(91,SLATE,s*.759,.0,.892,.061,.699,1.783)
    for level in (.164,1.027):
        a.block(91,IRON,.0,.0,level,1.586,.687,.076)
        for k in range(4):
            x=(k-1.5)*.341
            for j in range(4):
                u=x+(j-1.5)*.066
                a.pole(91,RUBBER,(u-.029,0,level+.387),(u+.037,.0,level+.387),
                       .341 if j in (1,2) else .316,n=16)
            for i in (-1,1):
                a.pole(-91,IRON,(x+i*.14,.0,level+.387),(x+i*.149,.0,level+.387),.21,n=14)
            a.block(-96,PALE,x,-.344,level+.46,.163,.013,.132)
    a.block(91,PAINT[v],.0,.0,1.819,1.648,.717,.086)

def pipebench(a,v):
    # Portable compressor and differently sized gas receivers with taps.
    a.block(91,IRON,.0,.0,.097,1.721,.724,.194)
    for i in range(4):
        x=(i-1.5)*.42
        h=1.371+(i%2)*.369
        c=[JADE,STEEL,OXIDE,TEAL][(v+i)%4]
        a.lathe(91,c,(x,.0,.189),[(.134,.0),(.182,.111),(.182,h-.114),(.135,h),(.04,h+.049)],10)
        a.drum(90,BRASS,x,0,h+.226,.044,.107,7)
        a.pole(-90,DARK,(x-.112,.0,h+.302),(x+.101,.0,h+.302),.021,n=6)
        for z in (.54,1.09):a.drum(-91,STEEL,x,0,z,.193,.038,10)
        a.block(-96,PALE,x,-.186,1.36,.123,.012,.169)
    for s in (-1,1):a.block(91,GALV,s*.851,.131,.864,.064,.078,1.408)
    a.block(91,SLATE,.0,.123,1.418,1.747,.084,.073)

def ledger(a,v):
    a.extend(fitting('desk',v))
    a.extend(fitting('chair',v),(.116,-.814,.0),pi)
    a.extend(fitting('box',v),(-.616,-.146,.0),0.,(.518,.751,1.))
    a.block(-96,FABRIC[v],-.437,.0,.831,.286,.209,.056,-.24)

def hallchair(a,v):
    a.extend(fitting('club',v),(-.297,.247,.0),.203)
    a.extend(kit('nightstand',v),(.511,-.058,.0))
    a.extend(fitting('flowers',v),(.538,-.061,.613),.0,(.78,.78,.78))

def table(a,v):
    a.extend(fitting('meal',v))
    for side in (-1,1):
        for x in (-.484,.484):
            a.extend(fitting('chair' if v%2 else 'dine',v),(x,side*.758,.0),pi if side==-1 else .0)

def bottles(a,v):
    # Glazed refrigerated case with a dark rear, louvers and an
    # independent half-height stock compartment below the display.
    a.block(92,PAINT[v],.0,.0,.224,1.444,.774,.446)
    a.block(91,STEEL,.0,.32,1.138,1.434,.073,1.456)
    for j in range(4):
        z=.426+.334*j
        a.block(91,GALV,.0,.0,z,1.451,.641,.042)
        for i in range(7):
            x=(i-3)*.184
            c=(WHITE,TEAL,OXIDE,LEAF,SAFETY)[(i//3+j+v)%5]
            a.drum(-114,c,x,-.107,z+.021,.067,.216,8,.052)
            a.drum(-89,PAPER,x,-.107,z+.113,.064,.079,8)
            a.drum(-91,IRON,x,-.107,z+.237,.038,.044,7)
    for s in (-1,1):
        a.block(91,STEEL,s*.707,.0,1.166,.066,.743,1.627)
        a.block(-111,GLAZE,s*.341,-.332,1.159,.669,.024,1.434)
        a.block(91,SLATE,s*.039,-.364,1.166,.072,.066,1.434)
    a.block(91,PAINT[v],.0,.0,1.989,1.471,.799,.204)
    a.block(-110,CREAM,.0,-.279,1.867,1.347,.092,.04)
    for j in range(3):a.block(-91,IRON,.0,-.391,.124+j*.074,.831,.018,.023)

def mapcase(a,v):
    a.extend(fitting('archive',v))
    a.block(87,WOOD[v],.0,.061,2.237,1.47,.623,.085)
    for j in range(4):
        a.pole(-96,(CREAM,PALE,PAPER)[j%3],(-.513+j*.026,.1,2.34+.091*j),
               (.468-j*.029,.1,2.34+.091*j),.049,n=9)
    a.extend(fitting('basket',v),(.0,-.192,.0))

def bolts(a,v):
    for side in (-1,1):
        a.block(87,NUT,side*.977,.0,1.027,.078,.661,2.041)
    for k in range(4):
        z=.169+.564*k
        a.block(87,ASH,.0,.0,z,1.989,.671,.067)
        for j in range(5):
            x=(j-2)*.358
            c=FABRIC[(k*3+j+v)%8]
            a.pole(-97,c,(x,-.331,z+.207),(x,.314,z+.207),.166,n=9)
            a.pole(-96,CEDAR_LIGHT,(x,-.368,z+.207),(x,-.323,z+.207),.059,n=8)
    a.block(87,WOOD[v],.0,.0,2.112,2.032,.691,.066)

def planter(a,v):
    # Transplanting table with seed pots, wiry fork and watering can.
    a.block(87,ASH,.0,.0,.641,1.933,.874,.091)
    for sign in (-1,1):
        for s in (-1,1):a.block(87,BEAMCOAT,sign*.817,s*.323,.319,.082,.082,.629)
    for j in range(3):
        a.extend(fitting('flowers',(j+v)%3),((j-1)*.562,.0,.681),.17*j,(.67,.67,.72+.138*j))
    a.drum(91,TEAL,.0,.0,.0,.182,.335)
    a.pole(-91,TEAL,(.106,.0,.077),(.361,.0,.384),.052,.043,n=7)

BEAMCOAT=srgb('704d3a')

def lumber(a,v):
    for side in (-1,1):
        a.block(91,DARK,side*.866,.0,.082,.142,.941,.162)
        for sign in (-1,1):a.block(91,STEEL,side*.866,sign*.457,.539,.114,.054,1.071)
    for j in range(8):
        for k in range(3):
            x=.043*sin(v*3+j*k*2+1)
            a.block(87,WOOD[(k+v+j)%5],x,(k-1)*.272,.224+j*.118,
                    2.155-.177*((k+j)%3),.257,.111)

def outfit(a,v):
    for side in (-1,1):
        u=.583*side
        a.block(91,DARK,u,.0,.053,.299,.642,.104)
        a.drum(91,STEEL,u,.0,.064,.038,1.718,7)
    a.pole(91,STEEL,(-.733,.0,1.74),(.737,.0,1.74),.024,n=8)
    for k in range(5):
        x=(k-2)*.212
        a.strut(-91,GALV,(x,.0,1.706),(x,.0,1.664),.032)
        c=FABRIC[(k+v)%8]
        a.block(97,c,x,.0,1.163,.176,.482,.889)
        for s in (-1,1):
            a.strut(-97,c,(x,s*.202,1.532),(x,s*.348,.921),.134,.133)
            a.block(-96,PAPER,x,s*.361,1.183,.046,.061,.097)
            a.strut(-91,BRONZE,(x,.0,1.69),(x,s*.271,1.531),.029)

def loom(a,v):
    for s in (-1,1):
        a.block(87,NUT,s*.94,.0,.061,.114,1.261,.124)
        a.block(87,CEDAR,s*.94,.383,.951,.114,.138,1.82)
        a.block(87,NUT,s*.94,-.364,.419,.104,.129,.777)
        a.strut(87,ASH,(s*.94,-.373,.764),(s*.94,.398,1.339),.097)
    for j in range(2):
        y=-.372+j*.749
        z=.778+j*1.04
        a.pole(87,ASH,(-1.09,y,z),(1.087,y,z),.106,n=9)
    a.strut(97,FABRIC[v],(.0,-.388,.804),(.0,.388,1.853),1.543,.044)
    for j in range(15):
        x=(j-7)*.096
        a.strut(-96,tone(ASH,.884),(x,-.406,.882),(x,.297,1.834),.014)
    a.block(87,NUT,.0,.0,1.372,1.977,.104,.063)
    a.extend(fitting('stool',v),(.0,-.891,.0))

def angling(a,v):
    # The short open-front freestanding rack puts reels and line guides
    # at eye level. Rack widths and the projecting handles are measured.
    timber=WOOD[v]
    a.block(87,timber,.0,.0,.105,1.74,.633,.214)
    for x in (-.805,.805):
        a.block(87,timber,x,.173,.747,.095,.172,1.37)
        a.strut(87,timber,(x,-.245,.16),(x,.133,.661),.083)
    for z in (.349,1.353):a.block(87,timber,.0,.128,z,1.628,.196,.083)
    for j in range(6):
        x=(j-2.5)*.258
        height=2.259+.136*((j+v)%4)
        ink=(OXIDE,TEAL,DARK,NAVY)[(j+v)%4]
        a.drum(91,IRON,x,.0,.199,.044,.181,9)
        a.drum(-87,ASH,x,.0,.323,.036,.439,8)
        a.drum(-91,ink,x,.0,.735,.024,height-.735,8,.009)
        a.block(-91,GALV,x,-.061,.775,.039,.174,.08)
        a.pole(-91,ink,(x-.063,-.137,.753),(x+.064,-.137,.753),.083,n=10)
        for s in (-1,1):
            a.pole(-91,BRASS,(x+s*.051,-.137,.753),(x+s*.069,-.137,.753),.087,n=11)
        a.pole(-91,GALV,(x+.071,-.137,.753),(x+.082,-.097,.857),.016,n=6)
        a.pole(-91,DARK,(x+.078,-.097,.857),(x+.119,-.097,.857),.022,n=7)
        for k in range(4):
            z=.841+(height-.913)*(.06+.309*k)
            a.drum(-91,BRONZE,x,.0,z,.027,.063,7)
            a.block(-91,GALV,x,-.027,z+.035,.018,.057,.022)
            a.drum(-91,GALV,x,-.059,z+.036,.017,.022,8)
        a.pole(-96,MIST,(x,-.059,.82),(x,-.059,height-.041),.004,n=4)

def oar_stand(a,v):
    deck=(CLAY,TEAL,OXIDE)[v]
    a.block(87,CEDAR,.0,.0,.068,2.05,.779,.141)
    for s in (-1,1):
        a.block(87,ASH,.908*s,.231,.932,.128,.161,1.834)
        a.strut(87,ASH,(.908*s,.201,.927),(.908*s,-.327,.137),.108)
    for z in (.613,1.582):
        a.block(87,DARK,.0,.174,z,1.874,.138,.131)
    for j in range(5):
        x=(j-2)*.343
        z=1.914+.083*((v+j)%3)
        c=(TEAL,CREAM,CEDAR,deck,NAVY)[j]
        a.drum(-87,ASH,x,.0,.533,.038,z-.531,10)
        a.pole(-87,NUT,(x-.076,.0,z),(x+.073,.0,z),.041,n=9)
        a.block(87,c,x,.0,.391,.247,.057,.528)
        for s in (-1,1):
            a.strut(87,c,(x+.105*s,.0,.633),(x,.0,.784),.046,.056)
        for k in (0,1):a.block(-89,deck if j!=3 else CREAM,x,-.031,.254+.11*k,.244,.019,.063)
        for y in (.615,1.587):
            a.block(-91,BRASS,x,.018,y,.135,.194,.071)

def air_rack(a,v):
    a.block(91,IRON,.0,.0,.081,1.811,.738,.15)
    for s in (-1,1):a.block(91,IRON,.853*s,.217,.573,.071,.104,1.147)
    a.block(91,IRON,.0,.187,1.073,1.752,.102,.127)
    for j in range(5):
        x=(j-2)*.322
        c=(SAFETY,OXIDE,GALV,TEAL)[(j+v)%4]
        a.drum(91,RUBBER,x,.0,.126,.134,.121,12)
        a.drum(91,c,x,.0,.227,.126,1.081,14)
        a.drum(-91,c,x,.0,1.296,.126,.115,14,.069)
        for z in (.48,1.069):a.drum(-91,DARK,x,.0,z,.132,.082,12)
        a.drum(-91,BRONZE,x,.0,1.396,.044,.123,9)
        a.block(-91,IRON,x,.0,1.496,.177,.061,.049)
        a.pole(-91,CREAM,(x,-.018,1.515),(x,-.082,1.515),.041,n=11)
        a.strut(-91,IRON,(x,-.086,1.502),(x+.024,-.086,1.538),.009)

MAKERS={'pump':pump,'receiver':radio,'bin':bins,'saw':trestle,'oven':oven,'tools':worktable,
        'tyres':tyres,'bottles':bottles,'gas':pipebench,'paper':ledger,'writing':ledger,
        'lounge':hallchair,'meal':table,'folded':bolts,'sprout':planter,'timber':lumber,
        'rods':angling,'oars':oar_stand,'air':air_rack,'outfit':outfit,'loom':loom}
@lru_cache(None)
def object_model(label,variant):
    t=variant
    if label in MAKERS:
        a=Shape()
        MAKERS[label](a,t)
        return a
    if label.startswith('kit:'):return kit(label[4:],t)
    if label.startswith('show:'):return exhibit(label[5:],t%2)
    if label.startswith('offer:'):
        _,kind,what=label.split(':')
        return suite(kind,what,t%3)
    return fitting(label,t)
@lru_cache(None)
def reach(label,variant):
    shape=object_model(label,variant)
    cloud=np.array([q for v,f in shape.parts.values() for q in v],float)[:,[0,2,1]]
    return cloud.min(0),cloud.max(0)

