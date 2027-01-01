"""Handling equipment and stock for the open stalls at Short Oar.

The first stalls predate the roofed shopping streets. Public address,
vendor mark and customer mark all stay in their original local positions.
Large stock shows with the counter. Seed, hooks and pearls have a shorter
view distance than the basket or instrument carrying them.
"""
from chandler import *
from retail import display,goods

PEWTER=srgb('7e9994')
SHELL=srgb('d1927b')
SILK=srgb('eee9d7')
NACRE=srgb('d5d7d9')
SHALLOWS=srgb('3a8780')
CINNAMON=srgb('914932')
TURMERIC=srgb('f6af27')
BRAID=srgb('a0784c')
HULL=srgb('803d34')

def oyster(v,angle):
    a=Shape()
    # Two joined, hollow valves with a lobed outline. The rib height
    # falls to zero at the smooth central cup. The hinge stays at +Y.
    count=30
    colour=(SHELL,STRAW,PEWTER,PLUM)[v%4]
    for upper in (False,True):
        c=cos(angle) if upper else 1.
        s=sin(angle) if upper else .0
        def ring(r,h,raised=0.):
            pts=[]
            for j in range(count):
                t=2*pi*j/count
                wave=cos(t*10+v*.21)
                bulge=r*(1.+.06*sin(t*3+.469*v)+r*.029*wave)
                x=.095*cos(t)*bulge*(1.-.199*sin(t))
                y=-.086+.085*sin(t)*bulge
                z=h+.0026*wave*raised
                if upper:z=-z+.0019
                pts.append((x,c*y+s*z,.048-s*y+c*z))
            return pts
        raw=a.start(-94)
        shine=a.start(-89)
        boundary=ring(.999,.0,1.)
        for outer in (False,True):
            surface=-94 if outer else -89
            rings=[ring(.073,-.048 if outer else -.039),ring(.287,-.046 if outer else -.036),
                   ring(.634,-.038 if outer else -.026,.63),ring(.906,-.017 if outer else -.007,1.),boundary]
            for i,(current,nxt) in enumerate(zip(rings,rings[1:])):
                for j in range(count):
                    k=(j+1)%count
                    pts=[current[j],nxt[j],nxt[k],current[k]]
                    co=tone(colour,.764+.118*(j%3)) if outer else tone((SILK,NACRE,CREAM,SHELL)[i],1.03)
                    a.face(surface,co,pts[::-1] if upper!=outer else pts)
            a.face(surface,colour if outer else SILK,rings[0][::-1] if upper!=outer else rings[0])
        a.curve(-94,raw,.59)
        a.curve(-89,shine,.499)
    a.pole(-89,ASH,(-.031,.0,.048),(.031,.0,.048),.011,n=9)
    if angle>.64:
        a.globe(-89,SILK,(.004,-.087,.032),.024,n=15,rows=8)
        a.globe(-90,PAPER,(.008,-.104,.047),.004,n=8,rows=4)
    return a

def velvet_case(q,x,y):
    # Pull-out tray, stepped lining and a jewellery stand.
    def tray():
        a=Shape()
        a.block(87,NUT,.0,.0,.529,1.763,.977,1.013)
        for i in range(11):
            a.block(88,tone(CEDAR,.79+.074*(i%4)),(i-5)*.156,-.496,.521,.146,.028,.938)
        for s in (-1.,1.):
            a.block(90,BRASS,s*.87,-.49,.52,.044,.062,.957)
            a.block(87,NUT,.0,s*.477,1.078,1.881,.054,.139)
            a.block(87,NUT,s*.913,.0,1.078,.046,.904,.139)
        a.block(86,POST,.0,.0,1.046,1.79,.955,.066)
        for i in range(3):
            a.block(86,tone(TEAL,.43+.077*i),.0,(i-1)*.275,1.057+.036*i,1.706,.26,.071)
            a.block(-90,BRASS,.0,(i-1)*.275-.128,1.093+.036*i,1.707,.018,.027)
        return a
    solid(q,'pearl_box',tray,x,y,dry=True)
    for j in range(3):
        for i in range(6):
            opened=i%3!=j%2
            choice=(i+j)%3
            style=choice if opened else 3
            angle=1.266-.137*choice if opened else .0
            v=1.15 if i%3==2 else .973
            close(q,('oyster',style),lambda:oyster(choice if opened else 2,angle),
                    x+(i-2.5)*.284,y+(j-1)*.275+.075,1.093+.036*j,.319*sin(i-j),(v,)*3,dry=True)

def lobster_pot(q,x,y,z=.031,yaw=.0,colour=0):
    # Split-cane ribs, concentric lacing, eye and float.
    def body():
        a=Shape()
        c=(ASH,BRAID,CEDAR)[colour]
        for i in range(16):
            t=pi*i/8
            vec=(cos(t),sin(t))
            a.pole(87,c,(.374*vec[0],.374*vec[1],.0),(.34*vec[0],.34*vec[1],.42),.015,n=5,soft=False)
            a.pole(87,c,(.34*vec[0],.34*vec[1],.42),(.16*vec[0],.16*vec[1],.584),.016,n=5,soft=False)
        for r,h in ((.373,.046),(.367,.142),(.356,.234),(.35,.333),(.345,.422),(.264,.498),(.176,.579)):
            a.lathe(87,NUT,(.0,.0,h),[(r,-.012),(r+.012,-.009),(r+.012,.008),(r,.011)],16)
        a.lathe(87,STRAW,(.0,.0,.0),[(.177,.593),(.146,.59),(.114,.429),(.11,.354)],16)
        a.globe(-92,(OCHRE,SAFETY,RIVER)[colour],(.26,-.266,.48),.088,n=9,rows=4)
        return a
    solid(q,('creel',colour),body,x,y,z,yaw,dry=True)

def fishing(q):
    def rods():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,ASH,.941*s,.0,.731,.104,.297,1.435)
            a.block(87,NUT,.941*s,.0,.093,.179,.791,.128)
        a.block(88,NUT,.0,.0,.183,2.173,.37,.297)
        a.block(88,CEDAR,.0,.0,1.316,2.141,.118,.184)
        for i in range(7):
            x=(i-3)*.261
            c=(RUST,PINE,SLATE,RIVER)[i%4]
            h=1.938+.084*((2*i+1)%5)
            a.pole(87,NUT,(x,-.157,.29),(x,-.137,.779),.046,n=9)
            a.pole(91,c,(x,-.137,.752),(x,-.063,h),.026,.008,8)
            a.pole(91,BRONZE,(x-.042,-.186,.671),(x+.044,-.186,.671),.085,n=11)
            a.pole(91,ZINC,(x+.041,-.186,.671),(x+.092,-.186,.671),.027,n=7)
            for t in (.0,.427,.793):
                z=.784+t*(h-.784)
                a.strut(-91,ZINC,(x,-.148+t*.081,z),(x,-.215+t*.081,z+.035),.013)
            a.pole(-91,SALT,(x,-.222,.74),(x,-.108,h),.004,n=4,cap=False)
        return a
    solid(q,'reels',rods,1.34,-.683,dry=True)
    for j in range(2):lobster_pot(q,-1.715+.813*j,-.737,colour=j)
    lobster_pot(q,-1.339,-.736,.651,colour=2)
    hamper(q,-.062,-.835,.041)

def spice(q):
    table(q,-.498,-.738,style=0,dry=True)
    def dish(colour,gauge):
        a=Shape()
        a.lathe(89,BRICK,(.0,.0,.0),[(.116,.0),(.172,.06),(.2,.179),(.215,.181),(.214,.209),
                        (.19,.212),(.162,.162),(.146,.106)],13)
        a.lathe(-86,colour,(.0,.0,.0),[(.179,.172),(.151,.216),(.076,.282+gauge),(.001,.291+gauge)],12)
        a.pole(-87,ASH,(.058,.031,.22),(.165,.155,.474),.023,n=7)
        return a
    colors=(SAFETY,TURMERIC,CREAM,IVY,CINNAMON,BLACK,PLUM,BRONZE)
    for i in range(6):
        for j in range(2):
            c=(4*j+i)%len(colors)
            solid(q,('spice',c),lambda:dish(colors[c],.014*(c%4)),-.5+(i-2.5)*.488,-.738+(j-.5)*.523,
                .861,.358*(i+j),dry=True)
    for i in range(2):barrel(q,1.642,-.994+i*.792,i,.0,.027,dry=True)
    balance(q,1.681,-.978,.98)

def cloth(q):
    def loom():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,CEDAR,1.657*s,.0,1.21,.134,.142,2.428)
            a.block(87,NUT,1.657*s,.0,.11,.214,.919,.161)
        a.block(87,ASH,.0,.0,2.272,3.699,.156,.159)
        for j in range(5):
            x=(j-2)*.636;z=.355+.126*((j+2)%3)
            c=(RIVER,STRAW,HULL,TEAL,PLUM)[j]
            a.strut(96,c,(x,-.116,2.31),(x,-.177,z),.598,.042,up=(0.,1.,.0))
            a.block(96,c,x,.0,2.34,.596,.253,.048)
            a.strut(96,c,(x,.11,2.31),(x,.062,z+.319),.594,.042,up=(0.,1.,.0))
            for i in (0,1,2,3):
                a.block(-96,PAPER if i%2 else BRASS,x,-.207,z+.104+i*.129,.59,.03,.052 if i!=2 else .095)
            for i in range(8):
                u=x+(i-3.5)*.069
                a.strut(-96,ASH,(u,-.185,z),(u+.013*sin(i),-.205,z-.123-.014*(i%3)),.024)
        return a
    solid(q,'shawls',loom,-.251,-.684,dry=True)
    hamper(q,1.982,-.902,.035)
    hamper(q,-1.303,-1.348,.035,1)

def shellfish(q,seed):
    def tank():
        a=Shape()
        a.block(87,TEAL,.0,.0,.434,2.823,.976,.846)
        a.block(91,CHAR,.0,.0,.902,2.938,1.079,.147)
        for side in (-1.,1.):
            a.block(111,GLAZE,.0,side*.5,1.259,2.86,.023,.547)
            a.block(111,GLAZE,1.441*side,.0,1.26,.027,1.046,.539)
            a.block(91,ZINC,.0,side*.5,1.552,2.941,.045,.042)
            for s in (-1,1):a.block(91,ZINC,1.435*side,s*.504,1.245,.035,.039,.604)
        a.block(-108,SHALLOWS,.0,.0,1.399,2.836,.967,.029)
        for j in range(6):
            a.drum(91,HULL,(j-2.5)*.421,.13,.971,.155,.061)
            a.lathe(-87,ASH,((j-2.5)*.421,.13,1.041),[(.147,.0),(.168,.0),(.177,.209),(.166,.211),(.143,.023)],12)
            for i in range(3):
                a.globe(-89,(SLATE,STONE,SILK)[(i+j)%3],((j-2.5)*.421+.074*cos(i*2),.13+.044*sin(i*2),
                        1.179+.051*(i%2)),.071,7,.863,4)
        a.pole(91,ZINC,(1.331,.343,.921),(1.331,.343,1.775),.034)
        a.pole(91,ZINC,(1.331,.343,1.747),(.646,.353,1.748),.036)
        a.pole(91,ZINC,(.646,.353,1.777),(.646,.353,1.614),.036)
        return a
    solid(q,'nursery_tank',tank,-.669,-.756,dry=True)
    lobster_pot(q,1.442,-.904,colour=seed)
    # Keep the old vendor turn from the end post to the selling position
    # clear of the rim of the basket, even at its widest point.
    hamper(q,2.186,-.672,.039)


def coconut(q):
    table(q,-.576,-.74,style=1,dry=True)
    def crate():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,CEDAR,.0,s*.467,.092,1.411,.057,.176)
            a.block(87,NUT,.683*s,.0,.092,.068,.94,.176)
        for i in range(4):
            for j in range(3):
                v=(i+j*3)%4
                c=(IVY,STRAW,LEAF,BRAID)[v]
                x=(i-1.5)*.301;y=(j-1)*.29
                a.globe(-86,c,(x,y,.148),.144,10,1.103,6)
                a.drum(-87,NUT,x-.035,y-.022,.284,.021,.033,6)
        for i in range(2):
            x=(i-.5)*.432
            a.globe(-87,BRAID,(x,.118,.41),.161,11,1.09)
            a.drum(-89,SILK,x,.118,.557,.097,.014,11)
            a.strut(-91,HULL,(x,.117,.573),(x+.103,.062,.864),.016)
        return a
    for j in range(2):solid(q,'coconut',crate,-.574+.762*(j*2-1),-.741,.864,.0 if j else pi,dry=True)
    for j in range(2):hamper(q,1.746,-1.124+j*.839,.041,j+1)

def fishline(q):
    # Curved tail split into two lobes; the skin hangs head down from a
    # separate line above fine-mesh trays. Keep the seeds in the next bay.
    def fish():
        a=Shape()
        for s in (-1.,1.):
            a.block(87,NUT,s*1.684,.0,1.201,.091,.083,2.382)
            a.block(87,ASH,s*1.684,.0,.125,.181,.813,.192)
            a.block(88,CEDAR,.0,s*.321,1.014,3.61,.096,.152)
        a.block(87,NUT,.0,.0,2.322,3.716,.132,.156)
        a.block(87,CEDAR,.0,.0,.957,3.437,.58,.075)
        for i in range(15):
            x=(i-7)*.216
            h=2.146-.036*(i%3)
            col=tone((STRAW,BLOCK,CINNAMON)[i%3],.957+.117*(i%4))
            a.pole(-87,STRAW,(x,.0,2.333),(x,.0,h-.16),.008,n=5)
            a.lathe(-89,col,(x,.0,h),[(.0,-.728),(.065,-.621),(.083,-.361),(.024,-.116)],9)
            for s in (-1.,1.):
                a.strut(-91,PEWTER,(x,.0,h-.142),(x+.065*s,.0,h+.015),.032,.047,up=(0.,1.,0.))
                a.pole(-91,BLACK,(x+.011*s,-.051,h-.598),(x+.011*s,-.069,h-.598),.011,n=7)
        return a
    solid(q,'saltline',fish,.0,-.691,dry=True)
    for j in range(4):fruit_tray(q,(j-1.5)*.793,-.713,.997,6,dry=True)
    barrel(q,2.091,-.575,2,z=.037,dry=True)

def goods_counter(q,v):
    # Full support and a durable silhouette beyond the merchandise LOD.
    # Counter extents [-2.24,.24] / [.343,2.22] are disjoint.
    if v==1:shellfish(q,0);return
    if v==2:fishline(q);return
    if v==3:spice(q);return
    if v==4:coconut(q);return
    if v==6:cloth(q);return
    if v==9:fishing(q);return
    if v==10:
        table(q,.197,-.691,style=1,dry=True)
        for j in range(4):
            hamper(q,.199+(j-1.5)*.751,-.79,.865,j%3)
            if j%3:hamper(q,.199+(j-1.5)*.751,-.79,1.281,0)
        lobster_pot(q,-1.827,-.697,colour=2)
        return
    theme={0:'jewel',5:'fish',7:'bread',8:'books',11:'milk'}[v]
    mode=theme if v in (0,5,7) else 'racks'
    x=-.998;y=-.724
    solid(q,('outdoor_desk',mode,v%4),lambda:display(mode,v%4),x,y,.037,dry=True)
    # Outside, keep the goods visible from the opposite side of the fair.
    close(q,('outdoor_stock',theme),lambda:goods(theme,sum(map(ord,theme))%4),x,y,.037,dry=True)
    if v==0:velvet_case(q,1.285,-.649)
    elif v==5:
        lobster_pot(q,1.064,-.639,colour=2)
        lobster_pot(q,1.874,-.682,colour=1)
        lobster_pot(q,1.431,-.663,.629,colour=0)
    elif v==7:
        for i in range(2):barrel(q,1.016+.797*i,-.813,i,z=.028,dry=True)
        fruit_tray(q,1.109,-.813,.99,7,.21,True)
        hamper(q,1.778,-.807,.983)
    else:
        for j in range(2):fruit_tray(q,.954,-.971,.034+j*.306,4 if v==11 else 2,.054*j,True)
        hamper(q,1.854,-.642,.035,2)

