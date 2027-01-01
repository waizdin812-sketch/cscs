"""Working apparatus for the independently owned shops.

Measured to fit a 2.38 m counter or its own equipment plinth. Aiming down
the aisles reveals a different silhouette, working surface and product in
each craft. Near-only ceramics, prints, lines and bolts use negative slots.
"""
from civic import *
from joinery import drink,book

CORD=srgb('e1b364')
DEN=srgb('4d6171')
HUNTER=srgb('284840')
OXIDE=srgb('923d30')
SILVER=srgb('b1b3b1')
GRAPH=srgb('32333a')
SMOKE=srgb('636361')
JUNIPER=srgb('406f61')
BAKED=srgb('c28b52')
BONE=srgb('efe7d6')
PEACH=srgb('b87b6c')
SUGAR=srgb('efe0ca')
VIOLET=srgb('885776')
RUBY=srgb('b23233')
BLUE=srgb('234478')

def arc(g,m,c,center,axis1,axis2,r,s,t,thick,n=16,rod=7):
    p=np.asarray(center);a=r*np.asarray(axis1);b=r*np.asarray(axis2)
    last=None
    for k in range(n+1):
        angle=s+(t-s)*k/n
        pt=p+cos(angle)*a+sin(angle)*b
        if last is not None:g.pole(m,c,last,pt,thick,n=rod,cap=False)
        last=pt

def circle(g,m,c,u,y,z,r,thick,along=False,t=16):
    arc(g,m,c,(u,y,z),(1,0,0),(0,1,0) if along else (0,0,1),r,0.,2*pi,thick,n=t)

def stem(g,x,y,z,h,col,b=0):
    # Apothecary jar, preserving crock or narrow glass bottle.
    radius=(.091,.117,.081)[b]
    foot=.009
    rim=.046 if b==2 else radius*.906
    g.lathe(-114,col,(x,y,z),[(0,0),(.79*radius,0),(radius,foot*3),(radius,h*.69),
        (rim,h*.81),(rim,h*.96),(radius*.41,h),(0,h)],10)
    g.drum(-96,CREAM,x,y,z+h*.156,radius+.002,h*.35,10)
    g.drum(-91,BRASS if b==1 else SILVER,x,y,z+h*.915,rim+.008,h*.13,10)
    g.block(-96,tone(col,.56),x,y-radius-.004,z+.35*h,radius*.836,.01,.073*h)
    g.block(-96,tone(col,.72),x,y-radius-.004,z+.256*h,radius*.59,.01,.025*h)

def bench(a,material,shade,open_under=False):
    a.block(85 if material!=87 else 87,shade,0.,.0,.856,2.349,1.076,.084)
    for i in (-1,1):
        a.block(91,tone(shade,.629),0,i*.523,.795,2.283,.031,.072)
    if open_under:
        for x in (-1.051,1.051):
            for y in (-.42,.42):
                a.block(material,shade,x,y,.415,.107,.121,.83)
            a.block(material,tone(shade,.8),x,.0,.276,.087,.926,.067)
        a.block(material,shade,0,.188,.291,2.163,.078,.072)
    else:
        a.block(material,tone(shade,.648),0,0,.436,2.176,.951,.764)
        for x in (-.771,0.,.771):
            for y in (-.471,.471):
                a.block(material,tone(shade,.845),x,y,.427,.709,.059,.716)
                a.block(-91,BRASS,x,y*1.082,.663,.214,.061,.029)
    return .898

def ovens(a,x,z):
    a.block(91,GRAPH,x,.103,z+.481,.944,.782,.962)
    for i in range(3):
        y=z+.184+i*.296
        a.block(91,SILVER,x,-.306,y,.878,.063,.272)
        a.block(-91,BLACK,x-.043,-.346,y,.721,.026,.207)
        a.block(-123,tone(AMBER,.52),x-.044,-.363,y-.025,.641,.011,.123)
        a.block(-91,GALV,x-.041,-.389,y+.073,.608,.033,.036)
        for j in (-1.,1.):
            a.pole(-91,RUBBER,(x+.361,-.332,y+.051*j),(x+.361,-.399,y+.051*j),.027,n=8)
    for y in (.143,.253):a.block(-91,BLACK,x,y,z+.971,.747,.044,.021)

def espresso(a,x,z):
    a.block(91,BRONZE,x,.0,z+.091,1.027,.689,.177)
    a.block(91,OXIDE,x,.216,z+.371,.95,.259,.565)
    a.block(91,OXIDE,x,.006,z+.547,1.027,.484,.239)
    a.block(91,SILVER,x,-.247,z+.564,.982,.04,.176)
    for j in range(13):
        a.block(-91,GRAPH,x-.422+j*.072,-.13,z+.181,.016,.354,.014)
    for j in (-1.,1.):
        u=x+.233*j
        a.drum(-91,SMOKE,u,-.098,z+.367,.103,.091,10)
        a.pole(-91,RUBBER,(u,-.098,z+.401),(u+.08*j,-.398,z+.411),.025,n=7)
        a.pole(-91,SUGAR,(u,-.269,z+.559),(u,-.302,z+.559),.06,n=12)
        a.strut(-91,RUBY,(u,-.306,z+.559),(u+.035*j,-.306,z+.587),.01,.01)
        for r in (-.097,.097):a.block(-91,BLACK,u+r,-.27,z+.547,.061,.05,.094)
        a.drum(-85,BONE,u,-.148,z+.185,.071,.111,10,top=.092)
        a.drum(-92,NUT,u,-.148,z+.29,.075,.008,10)
    for i in range(5):
        a.drum(-85,PAPER,x-.34+i*.17,.003,z+.67,.07,.109,10,top=.051)
    a.strut(-91,SILVER,(x+.438,.09,z+.523),(x+.592,-.18,z+.192),.022,.027)

def tureen(a,x,y,z,col,kind):
    # Wide stockpot with two riveted loop handles, enamel rim and lid.
    a.lathe(-91,col,(x,y,z),[(0,.0),(.226,0),(.256,.046),(.256,.329),(.268,.331),(.268,.352),
          (.238,.356),(.228,.078),(0,.078)],16)
    for i in (-1.,1.):
        a.strut(-91,GALV,(x+i*.231,y,z+.211),(x+i*.342,y,z+.237),.087,.039)
        a.block(-91,BLACK,x+i*.347,y,z+.231,.074,.24,.046)
    if kind:
        a.drum(-91,BRASS,x,y,z+.352,.273,.045,16,top=.068)
        a.drum(-92,GRAPH,x,y,z+.393,.048,.049,10)
    else:
        a.drum(-117,PEACH,x,y,z+.261,.223,.032,16)
        for v in range(5):
            a.globe(-117,GOLD if v%2 else LEAF,(x+.138*sin(v*1.27),y+.138*cos(v*1.27),z+.306),.046,n=6,high=.464,rows=3)
        a.pole(-91,SILVER,(x+.117,y-.117,z+.265),(x+.199,y-.224,z+.554),.017,n=6)

def food(a,craft):
    z=bench(a,91 if craft in ('dairy','fish','grill','smoke') else 87,
            SILVER if craft in ('dairy','fish','grill','smoke') else CEDAR,craft in ('tea','coffee'))
    if craft=='bake':
        ovens(a,-.615,z)
        a.block(87,ASH,.529,-.087,z+.014,1.008,.768,.027)
        for i in range(4):
            x=.166+i*.237
            a.lathe(-117,BAKED,(x,-.081,z+.028),[(.0,0),(.109,.0),(.111,.077),(.064,.123),(.0,.126)],10)
            for j in range(2):
                a.strut(-117,CREAM,(x-.043,-.125+.083*j,z+.131),(x+.057,-.111+.081*j,z+.131),.017,.026)
        for i in range(3):
            a.drum(-91,GALV,.192+i*.348,.327,z+.026,.112,.287,8)
            a.drum(-87,CEDAR,.192+i*.348,.327,z+.309,.113,.032,8)
        a.pole(-87,ASH,(.19,-.317,z+.107),(.741,-.317,z+.107),.076,n=9)
        a.pole(-87,NUT,(.071,-.317,z+.107),(.909,-.317,z+.107),.033,n=8)
    elif craft=='coffee':
        espresso(a,-.449,z)
        a.block(91,GRAPH,.653,.051,z+.139,.55,.468,.266)
        a.drum(91,BLACK,.653,.051,z+.239,.191,.38,11)
        a.drum(-117,NUT,.653,.051,z+.604,.125,.224,12,top=.244)
        a.drum(-111,GLAZE,.653,.051,z+.604,.146,.318,12,top=.26)
        a.drum(91,GRAPH,.653,.051,z+.917,.257,.045,12)
        a.block(91,SILVER,.653,-.163,z+.454,.132,.149,.123)
        a.drum(-91,SILVER,.653,-.311,z+.025,.116,.269,11)
    elif craft in ('soup','noodle','grill','smoke'):
        a.block(91,GRAPH,-.082,.03,z+.05,1.985,.768,.106)
        for j,x in enumerate((-.719,.008,.726)):
            a.drum(91,SLATE,x,.028,z+.086,.297,.067,12)
            if craft in ('soup','noodle'):
                tureen(a,x,.028,z+.15,[OXIDE,SILVER,HUNTER][j],int(craft=='noodle')!=j)
            else:
                for i in range(8):a.block(-91,SILVER,x-.27+i*.077,.009,z+.155,.024,.649,.033)
                for i in range(3):
                    tone1=OXIDE if (j+i)%2==0 else CLAY_RED
                    a.pole(-117,tone1,(x-.168,-.213+i*.203,z+.228),(x+.194,-.17+i*.204,z+.228),.069,n=7)
                    for v in (-1,0,1):
                        a.strut(-117,NUT,(x+.079*v,-.268+i*.203,z+.279),(x+.079*v,-.186+i*.203,z+.288),.023,.02)
        a.block(91,SMOKE,0,.429,z+.551,2.236,.073,1.122)
        a.block(91,SLATE,0,.064,2.046,2.371,.936,.234)
        a.block(91,SILVER,0,.117,2.586,1.262,.677,.934)
        for j in range(13):a.block(-91,GALV,j*.159-.903,.051,1.931,.129,.692,.029)
        if craft=='smoke':
            for j in range(7):a.strut(-91,BRASS,(-.846+j*.278,.326,1.894),(-.827+j*.278,.332,1.479),.025,.033)
    elif craft=='dairy':
        for x in (-.787,.0,.787):
            a.lathe(91,SILVER,(x,0.,z),[(0.,0.),(.233,.0),(.306,.093),(.306,.681),(.198,.817),(.195,.936),(.06,.936)],16)
            for i in (0.,.66,.92):a.drum(-91,SMOKE,x,0.,z+i,.312 if i<.8 else .224,.047,16)
            for s in (-1,1):
                a.strut(-91,SILVER,(x+.237*s,0,z+.72),(x+.392*s,0,z+.699),.027,.051)
                a.strut(-91,SILVER,(x+.295*s,0,z+.619),(x+.39*s,0,z+.7),.029,.05)
    elif craft in ('fish','fresh'):
        a.block(91,GALV,-.308,0,z+.03,1.659,.893,.194)
        a.block(-114,ICE,-.308,.0,z+.134,1.527,.828,.064)
        for n in range(7):
            x=-.989+.223*n
            if craft=='fish':
                a.pole(-117,SKY,(x,.229,z+.238),(x,-.22,z+.238),.096,.049,9)
                a.pole(-117,SKY,(x,.229,z+.238),(x,.363,z+.238),.096,.02,9)
                a.face(-117,GRAY_FIN,[(x,-.17,z+.231),(x-.104,-.36,z+.205),(x+.08,-.365,z+.209)])
                a.globe(-91,DARK,(x-.049,.194,z+.318),.017,6,rows=3)
            else:
                for j in range(3):a.globe(-117,(LEAF,AMBER,RUBY)[(n+j)%3],(x,.236*(j-1),z+.227),.114,n=7,rows=4)
        scales(a,.79,.018,z,.81)
    elif craft=='tea':
        for i in range(3):
            x=i*.727-.71
            a.block(87,ASH,x,-.093,z+.027,.689,.641,.063)
            a.lathe(-85,(VIOLET,HUNTER,OXIDE)[i],(x,.017,z+.062),[(0,0),(.106,.0),(.165,.096),(.158,.162),(.091,.228),(.11,.25),(0,.271)],11)
            a.pole(-85,OXIDE,(x+.099,.018,z+.139),(x+.26,.018,z+.231),.064,.031,8)
            arc(a,-87,CEDAR,(x,.018,z+.303),(1.,0,0),(0,0,1),.15,0,pi,.013)
            for u in (-1.,1.):
                a.drum(-85,BONE,x+u*.164,-.231,z+.068,.045,.107,8,top=.069)
    elif craft=='preserve':
        tureen(a,-.604,.026,z,OXIDE,False)
        for i in range(4):
            for j in range(3):stem(a,.166+i*.258,-.271+.27*j,z,(.296,.331,.271)[j],(RUBY,OXIDE,AMBER)[(i+j)%3],1)
    else:raise ValueError(craft)

CLAY_RED=srgb('b75833')
GRAY_FIN=srgb('89a0a7')

def scales(a,u,y,z,r=1.):
    def pos(x0,y0,z0):return (u+x0*r,y+y0*r,z+z0*r)
    a.block(91,JUNIPER,*pos(0,.0,.097),.547*r,.41*r,.192*r)
    a.block(91,JUNIPER,*pos(0,.0,.382),.23*r,.293*r,.491*r)
    for tint,sy,rad in ((GRAPH,.012,.281),(SILVER,-.165,.264),(PAPER,-.184,.241)):
        a.pole(-91,tint,pos(0.,.124,.502),pos(0.,sy,.502),rad*r,n=24)
    for n in range(17):
        theta=pi*(.866*n/8.-.354)
        a.pole(-91,RUBY if n%4==0 else BLACK,pos(.208*cos(theta),-.188,.502+.208*sin(theta)),
               pos(.229*cos(theta),-.188,.502+.229*sin(theta)),.009*r,n=5)
    a.strut(-91,OXIDE,pos(.0,-.197,.502),pos(.106,-.197,.676),.018*r,.019*r)
    a.block(91,JUNIPER,*pos(0,.0,.733),.16*r,.236*r,.239*r)
    a.lathe(-91,SILVER,pos(.0,.0,.83),[(.0,.0),(.19*r,.0),(.38*r,.077*r),(.39*r,.101*r),(.211*r,.035*r),(.0,.024*r)],16)

def desk_machine(a,craft):
    z=bench(a,87,WOOD[sum(map(ord,craft))%len(WOOD)],True)
    if craft in ('post','scale'):
        scales(a,-.525,.0,z)
        parcels=4 if craft=='post' else 2
        for j in range(parcels):
            w=.791-j*.079;d=.64-j*.051;y=.06+.024*j
            a.block(100,GOLD if j%2 else ASH,.621,y,z+.128+.242*j,w,d,.24)
            a.block(-96,CREAM,.621,y,z+.128+.242*j,.088,d+.011,.246)
            a.block(-96,PAPER,.77,y-d*.5,z+.129+.242*j,.197,.018,.081)
            for k in range(6):
                a.block(-96,BLACK,.689+.017*k,y-d*.5-.013,z+.128+.242*j,.009,.008,.053)
        if craft=='post':
            for j in range(2):
                for i in range(4):
                    a.block(-96,PAPER,.273+j*.379,-.331,z+.016+i*.023,.347,.22,.02)
    elif craft in ('sew','basket'):
        if craft=='sew':
            a.block(91,GRAPH,-.446,.0,z+.047,1.149,.548,.086)
            a.block(91,GRAPH,-.125,0.,z+.344,.293,.396,.583)
            a.block(91,GRAPH,-.486,0.,z+.624,.972,.32,.226)
            a.block(91,GRAPH,-.86,0.,z+.493,.18,.317,.493)
            a.drum(-91,SILVER,-.86,0.,z+.113,.016,.223,7)
            circle(a,-91,BRASS,-.157,-.211,z+.419,.148,.022)
            for j in range(6):
                a.strut(-91,GALV,(-.157,-.211,z+.419),(-.157+.143*cos(j*pi/3),-.211,z+.419+.143*sin(j*pi/3)),.014,.015)
            a.block(-96,VIOLET,-.834,-.126,z+.098,.563,.653,.016)
            a.strut(-96,VIOLET,(-.834,-.451,z+.101),(-.834,-.62,z-.33),.564,.016)
            for j in range(3):
                a.drum(-97,(BONE,TEAL,OXIDE)[j],-.731+.23*j,.073,z+.699,.051,.19,8)
        else:
            for j in range(3):
                x=-.793+.43*j
                a.drum(-87,ASH,x,0.,z,.161,.066,9)
                for i in range(10):
                    angle=i*.2*pi
                    a.pole(-87,tone(CEDAR,.7),(x+.123*cos(angle),.123*sin(angle),z+.03),
                       (x+.204*cos(angle),.204*sin(angle),z+.361),.02,n=5)
                for u in range(5):
                    circle(a,-87,ASH,x,0.,z+.067+.061*u,.159+.014*u,.021,True,10)
                arc(a,-87,CEDAR,(x,0.,z+.312),(1.,0.,0.),(0.,0.,1.),.197,0,pi,.02,8)
        for j in range(5):
            x=.479+.194*(j%3)
            y=-.141+.26*(j//3)
            h=.796+.238*cos(j*1.5)
            a.drum(96,FABRIC[j],x,y,z,.124,h,n=10)
            a.drum(-87,ASH,x,y,z+h,.041,.018,7)
            a.drum(-96,WHITE,x,y,z+.136,.126,.07,10)
    elif craft=='kiln':
        for j in range(3):
            x=-.74+j*.735
            a.drum(-87,ASH,x,.0,z,.308,.071,14)
            neck=.083+.051*(j%2)
            height=.444+.244*j
            body=[(.074,.0),(.119,.031),(.261,.426*height),(.211,.758*height),(neck,.84*height),
                    (neck,height),(.026+neck,height+.023),(.02+neck,height+.048),(neck-.024,height+.047),(.0,.617*height)]
            a.lathe(-85,(OXIDE,FERN,CLAY_RED)[j],(x,0,z+.067),body,16)
            for q in (-.017,.017):circle(a,-85,BONE,x,.0,z+.067+.426*height+q,.257,.01,True,16)
    elif craft=='record':
        a.block(91,GRAPH,.0,.041,z+.175,.988,.71,.35)
        for s in (-1,1):
            x=s*.826
            a.block(87,NUT,x,.0,z+.438,.489,.551,.876)
            a.block(91,GRAPH,x,-.278,z+.438,.423,.021,.792)
            for high,r in ((.329,.176),(.699,.086)):
                a.pole(-91,RUBBER,(x,-.284,z+high),(x,-.317,z+high),r,n=17)
                a.pole(-91,GALV,(x,-.322,z+high),(x,-.351,z+high),r*.41,n=14)
                circle(a,-91,BRASS,x,-.321,z+high,r,.009)
        a.drum(91,SILVER,-.115,.0,z+.351,.313,.047,21)
        a.drum(-91,BLACK,-.115,.0,z+.398,.303,.011,27)
        a.drum(-96,ORANGE,-.115,.0,z+.409,.063,.009,16)
        a.drum(-91,GALV,.263,.174,z+.344,.063,.126,10)
        a.pole(-91,SILVER,(.263,.174,z+.472),(.037,-.173,z+.463),.017,n=8)
        a.block(-91,GRAPH,.037,-.173,z+.447,.051,.067,.038)
        for i in range(4):
            x=.106*i-.327
            a.pole(-91,SILVER,(x,-.317,z+.178),(x,-.348,z+.178),.039,n=9)
    elif craft in ('camera','pearl','pharma'):
        for n in range(2):
            x=(-.33 if n==0 else .39)
            a.drum(91,SILVER,x,.081,z,.197,.086,10)
            a.drum(91,SMOKE,x,.227,z,.034,.715,9)
            if craft=='pearl':
                a.block(96,PLUM,x,-.068,z+.093,.514,.682,.042)
                circle(a,-91,BRASS,x,.0,z+.657,.185,.023,True)
                a.drum(-111,GLAZE,x,.0,z+.652,.169,.018,16)
                for j in range(19):
                    t=j*2*pi/19
                    a.globe(-85,CREAM,(x+.172*cos(t),-.128+.196*sin(t),z+.14),.032,n=7,rows=4)
            else:
                a.strut(91,SMOKE,(x,.227,z+.583),(x,.0,z+.593),.049,.054)
                a.block(91,BLACK,x,.013,z+.657,.457,.269,.273)
                a.pole(91,SLATE,(x,-.108,z+.658),(x,-.313,z+.658),.11,n=14)
                a.pole(-91,GLAZE,(x,-.311,z+.658),(x,-.337,z+.658),.089,n=16)
                a.pole(-91,GALV,(x,-.323,z+.668),(x,-.337,z+.668),.032,n=11)
                a.block(-91,SMOKE,x,.023,z+.816,.182,.201,.067)
        for s in (-1,1):
            x=s*.912
            if craft=='pharma':
                for j in range(4):stem(a,x,-.34+.236*j,z,.307,[WHITE,SILVER,TEAL,PLUM][j])
            elif craft=='camera':
                a.drum(91,BLACK,x,.0,z,.131,.52,12)
                for j in range(4):a.drum(-91,SLATE,x,.0,z+.135+j*.076,.14,.038,11)
            else:
                a.block(96,PLUM,x,.0,z+.168,.352,.291,.344)
                a.drum(85,BONE,x,.0,z+.351,.091,.381,10,top=.163)
                for j in range(13):
                    t=j*2*pi/13
                    a.globe(-85,WHITE,(x+.136*cos(t),.136*sin(t),z+.56+.106*sin(t)),.033,n=7,rows=3)
    else:raise ValueError(craft)

FERN=srgb('5c7950')

def equipment(a,craft):
    if craft=='tyre':
        # Tyre changer with a separate guide tower and bead-breaking arm.
        a.block(91,OXIDE,-.51,.02,.457,.894,.937,.913)
        a.block(91,SMOKE,-.51,.02,.876,.942,.992,.16)
        a.block(91,OXIDE,-.513,.413,1.254,.268,.176,1.734)
        a.block(91,OXIDE,-.513,.218,2.061,.244,.526,.178)
        a.drum(91,SMOKE,-.514,-.019,1.461,.085,.736,10)
        a.block(91,GALV,-.511,-.114,1.495,.124,.278,.066)
        for j in range(3):
            a.block(91,BLACK,-.669+.218*j,-.543,.138,.133,.269,.047,-.035)
        for i in range(4):
            x=.643 if i<3 else -.516
            y=.0 if i<3 else -.079
            z=.159+.307*i if i<3 else 1.149
            radius=.336+.041*(i%2)
            circle(a,92,RUBBER,x,y,z,radius,.128,True,19)
            for j in range(20):
                theta=pi*.1*j
                a.block(-91,tone(RUBBER,1.34),x+cos(theta)*(radius+.123),
                        y+sin(theta)*(radius+.123),z,.026,.098,.195,theta)
            if i<2:continue
            a.drum(91,SILVER,x,y,z-.123,radius-.1,.19,16)
            for t in range(6):
                for s in (-1,1):
                    b=t*pi/3
                    a.strut(-91,GALV,(x,y,z+s*.132),
                        (x+cos(b)*(radius-.074),y+sin(b)*(radius-.074),z+s*.132),.043,.039)
        return
    if craft=='dive':
        a.block(91,GRAPH,0.,0.,.087,2.289,.773,.174)
        a.block(91,SILVER,.0,.303,.752,2.265,.079,1.227)
        for h in (.552,1.173):
            a.block(91,BLACK,.0,-.254,h,2.215,.067,.078)
        for j in range(6):
            x=(j-2.5)*.352
            col=(GOLD,WHITE,SMOKE,ORANGE,SKY,SAFFRON)[j]
            a.lathe(91,col,(x,0.,.174),[(.0,0),(.109,.0),(.157,.052),(.157,1.119),
                     (.131,1.243),(.062,1.29),(.049,1.318),(.0,1.318)],12)
            for z in (.529,1.164):a.drum(-91,RUBBER,x,0.,z,.167,.093,12)
            a.drum(-91,SLATE,x,.0,1.476,.041,.152,10)
            a.pole(-91,SILVER,(x-.09,.0,1.552),(x+.09,.0,1.552),.034,n=7)
            a.drum(-91,BLACK,x+.083,.0,1.494,.051,.114,8)
            arc(a,-91,BLACK,(x,0,1.51),(1.,0.,0.),(0.,0.,1.),.132,.0,pi,.011,n=9)
        return
    if craft in ('salvage','tool'):
        z=bench(a,91,SMOKE,True)
        a.block(91,HUNTER if craft=='tool' else OXIDE,0,.464,z+.651,2.29,.076,1.321)
        for j in range(5):
            for i in range(11):
                a.drum(-91,GRAPH,-1.016+i*.203,.409,z+.22+j*.22,.019,.028,6)
        for j in range(7):
            x=(j-3)*.287;h=z+1.081
            if j%2==0:
                a.strut(-91,GALV,(x,.374,h-.536),(x,.374,h-.057),.065,.034)
                for n in (-1,1):
                    a.strut(-91,GALV,(x,.374,h-.116),(x+.091*n,.374,h-.021),.043,.032)
                circle(a,-91,SILVER,x,.374,h-.556,.059,.017,t=8)
            else:
                a.block(-91,SLATE,x,.383,h-.328,.211,.066,.09)
                a.block(-87,ASH,x,.383,h-.556,.041,.042,.421)
        if craft=='salvage':
            for j in range(2):
                x=.53*j-.781
                a.pole(91,SLATE,(x,-.287,z+.292),(x,.118,z+.292),.263,n=15)
                for s in range(12):
                    t=s*pi/6
                    a.block(-91,OXIDE,x+.259*cos(t),-.086,z+.292+.259*sin(t),.052,.425,.066,-.14)
                a.pole(-91,BRASS,(x,-.327,z+.292),(x,-.396,z+.292),.118,n=11)
        else:
            a.block(91,GRAPH,-.634,.0,z+.066,.743,.618,.137)
            a.drum(91,SLATE,-.673,.176,z+.071,.056,1.048,10)
            a.block(91,OXIDE,-.673,-.049,z+.957,.31,.643,.231)
            a.drum(91,GRAPH,-.673,-.212,z+.557,.087,.353,9)
            a.drum(-91,SILVER,-.673,-.212,z+.335,.016,.276,6)
            a.pole(-91,SILVER,(-.5,-.18,z+.891),(-.31,-.246,z+.537),.022,n=6)
        a.block(91,GRAPH,.56,-.008,z+.207,.79,.524,.414)
        for i in range(3):
            a.block(-91,OXIDE,.563,-.279,z+.081+.126*i,.738,.026,.115)
            a.block(-91,BRASS,.558,-.302,z+.1+.126*i,.371,.059,.029)
        return
    if craft in ('climb','tackle','sail'):
        a.block(87,ASH,0.,0.,.167,2.181,.872,.334)
        a.block(87,CEDAR,0.,.295,.943,2.174,.149,1.462)
        for x in (-1.,1.):
            a.block(87,ASH,x,.0,.926,.123,.144,1.696)
        if craft=='tackle':
            for n in range(7):
                x=.271*(n-3);h=1.935+.3*(n%3)
                a.pole(-91,SMOKE,(x,-.17,.327),(x-.052,.154,h),.021,.009,7)
                a.pole(-87,ASH,(x,-.171,.329),(x-.016,-.101,.78),.037,n=9)
                a.pole(-91,GALV,(x-.091,-.142,.83),(x+.023,-.142,.83),.079,n=11)
                a.pole(-91,BLACK,(x-.152,-.142,.83),(x-.09,-.142,.83),.02,n=6)
                for i in range(4):a.drum(-91,CORAL,x-.027-.006*i,-.047+i*.047,1.062+i*.203,.025,.029,7)
        elif craft=='climb':
            a.block(87,NUT,0,.0,1.723,2.19,.152,.133)
            for i in range(4):
                x=(i-1.5)*.49
                a.drum(-91,SMOKE,x,.087,1.727,.042,.177,7)
                for j in range(4):
                    r=.189-.03*j
                    col=(ORANGE,SKY,FERN,CORD)[i]
                    arc(a,-96,col,(x,-.131,1.326),(1,0,0),(0,0,2.061),r,0.,pi*2,.026,n=16,rod=5)
                a.block(-91,DARK,x,-.134,1.348,.411,.073,.113)
                a.pole(-91,GALV,(x,-.023,1.764),(x,-.241,1.764),.043,n=7)
                a.globe(-96,(SAFFRON,DENIM,CORAL,HUNTER)[i],(x,-.036,.501),.194,n=9,high=.831)
                a.block(-91,DARK,x,-.223,.496,.126,.034,.084)
        else:
            # Half-hull and two triangular canvas panels on a short spar.
            a.pole(87,NUT,(0.,.0,.46),(0.,.0,2.299),.028,n=8)
            a.strut(87,CEDAR,(-.972,0.,.714),(.993,.0,.741),.068,.077)
            for s in (-1,1):
                cloth=[(s*.067,.0,2.256 if s>0 else 2.037),(s*.856,0.,.787),(s*.062,-.177,.852)]
                a.face(-96,CREAM if s<0 else DENIM,cloth)
                a.face(-96,CREAM if s<0 else DENIM,cloth[::-1])
                a.pole(-87,SUGAR,(s*.913,.0,.753),(.0,.0,2.267),.007,n=5)
                a.strut(87,CEDAR,(s*.931,-.054,.566),(s*.171,-.092,.451),.33,.19)
        return
    raise ValueError(craft)

def merchants(a,craft):
    if craft=='book':
        # Staggered return trolley and a forward facing selection.
        for x in (-1.,1.):
            for y in (-.325,.325):
                a.pole(91,RUBBER,(x-.032,y,.092),(x+.032,y,.092),.094,n=9)
                a.block(91,SILVER,x,y,.639,.046,.044,1.059)
            a.pole(91,GALV,(x,-.343,1.147),(x,.343,1.147),.034,n=8)
        for t in range(3):
            z=.193+.407*t
            a.block(87,CEDAR,0.,0.,z,2.117,.74,.05)
            for i in range(14):
                c=PAINT[(t*7+i)%9];x=-.887+.137*i
                if t==1 and i in (4,5,12):continue
                book(a,x,.168,z+.027,.247+.042*(i%3),.098+.017*(i%3),c)
                if i%2==0:
                    a.strut(-96,FABRIC[i%8],(x,-.214,z+.032),(x,-.071,z+.333),.214,.045)
                    a.strut(-96,PAPER,(x,-.179,z+.157),(x,-.143,z+.223),.178,.02)
            a.block(87,ASH,0.,-.278,z+.051,2.082,.041,.074)
        return
    if craft=='cellar':
        # Cradle, seven tapered hoops, fount and drip tray.
        for ix in (-.584,.584):
            for x in (-.291,.291):
                a.block(87,NUT,x+ix,.0,.471,.107,.893,.944)
            for j in range(3):
                a.block(87,CEDAR,ix,.0,.27+.307*j,.687,.179,.11)
            a.pole(87,CEDAR,(ix,-.469,1.12),(ix,.456,1.12),.449,n=17)
            for y in (-.447,-.317,-.214,.0,.214,.317,.447):
                a.pole(-91,SMOKE,(ix,y-.025,1.12),(ix,y+.024,1.12),.461,n=17)
            a.pole(87,ASH,(ix,-.479,1.12),(ix,-.491,1.12),.39,n=17)
            a.pole(90,BRASS,(ix,-.491,.963),(ix,-.569,.963),.041,n=8)
            a.drum(90,BRASS,ix,-.56,.872,.024,.186,10)
            a.block(-87,NUT,ix,-.561,1.06,.131,.039,.035)
            a.block(91,SLATE,ix,-.457,.569,.514,.37,.079)
        return
    if craft in ('floral','seed'):
        a.block(87,CEDAR,.0,.0,.227,2.308,1.045,.438)
        for j in range(3):
            z=.442+.293*j
            y=(j-1)*.341
            a.block(87,ASH,.0,y,z-.076,2.296,.459,.151)
            for i in range(6):
                x=(i-2.5)*.37
                a.drum(85,tone(CLAYER,.614+.391*(i%2)),x,y,z,.089,.209,8,top=.154)
                a.drum(85,CLAYER,x,y,z+.187,.161,.046,8)
                a.drum(-100,SOIL,x,y,z+.224,.14,.022,9)
                for v in range(4):
                    t=1.57*v+.718*i
                    tip=x+.111*cos(t),y+.12*sin(t),z+.472+.037*((v+j)%3)
                    a.pole(-113,LEAF,(x,y,z+.237),tip,.009,.006,5)
                    a.face(-113,FERN,[(x,y,z+.241),(tip[0]-.055,tip[1],tip[2]-.071),tip])
                    if craft=='floral':
                        a.globe(-117,(VIOLET,BONE,SAFFRON,RUBY)[(v+i+j)%4],tip,.064,n=6,rows=3)
                    elif v%3==0:a.globe(-113,LEAF,tip,.049,n=6,high=1.679,rows=3)
        return
    if craft=='provision':
        # Sloped grain bins and numbered brass handles.
        for i in (-1.,0.,1.):
            x=i*.739
            a.block(87,ASH,x,.0,.495,.705,.942,.991)
            a.block(87,KHAKI,x,.394,1.169,.709,.142,.419)
            a.block(-100,(BAKED,CREAM,SUGAR)[int(i+1)],x,-.029,1.031,.641,.768,.128)
            for j in range(18):
                a.globe(-100,ASH,(x-.234+.096*(j%6),-.253+.143*(j//6),1.096),.033,n=5,high=.461,rows=3)
            a.drum(91,SILVER,x,.01,1.091,.113,.076,9)
            a.strut(-87,CEDAR,(x,.01,1.14),(x+.17,-.369,1.239),.041,.043)
            a.block(-96,SUGAR,x,-.483,.742,.281,.041,.161)
            for j in range(2):a.block(-91,DARK,x,-.505,.741-.048*j,.184,.012,.018)
        return
    if craft=='toy':
        z=bench(a,87,CEDAR,True)
        # Display ferry and gantry crane on the children's table.
        a.block(118,SKY,.0,.0,z+.021,2.106,.918,.041)
        for j in range(3):
            a.block(-91,WHITE,-.364+j*.485,-.316,z+.047,.293,.017,.018)
        a.block(87,CORAL,-.419,.019,z+.187,1.046,.38,.213)
        a.block(91,PAPER,-.453,.019,z+.324,.745,.329,.132)
        for j in range(7):a.block(-91,BLUE,-.731+.093*j,-.146,z+.34,.067,.029,.053)
        a.block(91,TEAL,-.503,.011,z+.449,.376,.261,.117)
        a.drum(91,BLACK,-.503,.0,z+.497,.052,.184,8)
        for x in (.673,.891):
            a.block(87,DENIM,x,.0,z+.452,.111,.332,.841)
        a.block(87,SAFFRON,.51,.0,z+.866,1.161,.278,.114)
        a.block(-91,GRAPH,.06,0.,z+.644,.031,.039,.342)
        a.block(-87,CORD,.134,.0,z+.463,.284,.196,.129)
        return
    if craft=='design':
        # Chair, upholstery samples, drawer mockups and finish swatches.
        z=bench(a,87,NUT,True)
        a.block(87,CEDAR,0.,.379,z+.469,2.281,.113,.939)
        for i in range(8):
            for j in range(3):
                a.block(-96,FABRIC[(i+j*3)%8],(i-3.5)*.268,.296,z+.237+.241*j,.234,.091,.228)
        for i in range(9):
            a.block(-87,WOOD[i%8],.48,-.1,z+.022+.042*i,.854,.418,.041,.076*i-.218)
        for x in (-.839,-.413):
            for y in (-.28,.119):
                a.block(87,ASH,x,y,z+.18,.059,.057,.364)
        a.block(96,PLUM,-.626,-.07,z+.39,.56,.454,.094)
        a.block(96,PLUM,-.626,.138,z+.609,.56,.08,.419)
        return
    raise ValueError(craft)

CLAYER=srgb('b57c53')
KHAKI=srgb('ad8f68')
SERVE={'coffee','bake','noodle','grill','soup','preserve','dairy','smoke','tea','fresh','fish'}
MAKERS={'post','scale','pharma','kiln','sew','pearl','camera','record','basket'}
WORK={'climb','tyre','salvage','tool','sail','dive','tackle'}
SELL={'book','cellar','toy','floral','seed','design','provision'}

def fitting_for(craft):
    body=Shape()
    if craft in SERVE:food(body,craft)
    elif craft in MAKERS:desk_machine(body,craft)
    elif craft in WORK:equipment(body,craft)
    elif craft in SELL:merchants(body,craft)
    else:raise KeyError(craft)
    return body

def signature(p,craft,x,y,a=.0,scale=1.):
    # Keep solid pieces at room range. Tiny detail can be streamed later.
    components=p.b.family(('signed craft',craft),lambda:fitting_for(craft))
    for close in (False,True):
        parts=[(idx,material) for idx,material in components if (material<0)==close]
        if parts:p.put(parts,x,y,0.,a,17 if close else 13,dry=True,hard=not close,size=(scale,scale,scale))

