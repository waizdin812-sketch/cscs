"""Public side of the lane ateliers, facing a person walking in from
the arcade. Risers, vitrines, packing stations and visitors' seats are
kept clear of the centre aisle and the approach to each main tool.
"""
from streettools import *

INSTRUMENTS=('bench','optic','jewels')
FABRICS=('stitch','sail')
RECORDS=('keys','camera','sound')
BINDERY=('reader','press','map')
MACHINES=('motor','mill','dispatch')
BLOSSOM=(srgb('edbaba'),srgb('e5d8a1'),srgb('c96868'),srgb('cfadb7'))

def stand(a,role,t):
    heavy=role in MACHINES
    wood=(ASH,NUT)[t]
    body=INK if heavy else wood
    mm=91 if heavy else 87
    for side in (-1.,1.):
        for sign in (-1.,1.):
            x=side*.734;y=.307*sign
            if heavy:
                a.block(91,NICKEL,x,y,.141,.084,.084,.131)
                a.pole(91,RUBBER,(x,y-.056,.087),(x,y+.056,.087),.093,n=11)
                a.pole(-91,NICKEL,(x,y-.064,.087),(x,y+.064,.087),.032,n=8)
            else:a.block(90,BRONZE,x,y,.061,.116,.109,.119)
            a.block(mm,body,x,y,.467,.089,.093,.756)
    enclosed=role in INSTRUMENTS or role in ('reader','camera')
    if enclosed:
        a.block(mm,body,.0,.0,.454,1.442,.594,.657)
        for face in (-1.,1.):
            for j in range(3):
                u=(j-1)*.468
                a.block(-112,tone(wood,1.19),u,.316*face,.463,.448,.031,.581)
                a.block(-90,BRASS,u,.354*face,.611,.181,.033,.038)
    else:
        a.block(mm,body,.0,.0,.202,1.571,.679,.082)
        for i in range(3):
            x=.462*(i-1);h=.223+.068*((i+t)%3)
            a.block(96,(CARD,ASH,ZEPHYR)[i],x,.0,.243+.5*h,.418,.577,h)
            a.block(-96,BONE,x,-.289,.243+.5*h,.194,.006,.108)
            for s in (-1.,1.):a.block(-97,INK,x+.165*s,.0,.243+.5*h,.029,.583,h+.007)
            if role in FABRICS:
                a.drum(-97,(MULBERRY,BONE,NAVY)[i],x,.0,.243+h,.105,.131,9)
    a.block(mm,body,.0,.0,.796,1.618,.739,.122)
    a.block(91 if heavy else 87,JADE if heavy else tone(wood,1.15),.0,.0,.872,1.684,.792,.055)
    a.block(-90,BRONZE,.0,-.387,.836,1.627,.023,.021)

def vitrine(a,role,t):
    # Frame and top glass are supported at four corners. Neck forms
    # carry chains on the jewellery tray. Eyewear rests on small stands.
    for s in (-1.,1.):
        for u in (-1.,1.):
            a.block(90,BRASS,.792*s,.361*u,1.18,.034,.031,.582)
        a.block(111,GLAZE,s*.795,.0,1.177,.016,.687,.529)
        a.block(111,GLAZE,.0,.364*s,1.177,1.561,.016,.529)
        a.block(-90,BRONZE,.0,.367*s,1.466,1.612,.035,.033)
    a.block(111,GLAZE,.0,.0,1.466,1.606,.718,.021)
    a.block(-110,LAMP,.0,.319,1.443,1.491,.038,.017)
    for j in range(3):
        x=(j-1)*.496
        c=(NAVY,JADE,MULBERRY)[(j+t)%3]
        a.block(-97,c,x,.0,.916,.476,.656,.032)
        if role=='jewels':
            a.lathe(-115,tone(c,.654),(x,.102,.936),[(.175,.0),(.193,.113),(.127,.286),(.078,.314),(.093,.391),(.01,.396)],12)
            for k in range(12):
                def point(i):
                    theta=(i-6)*.221
                    return (x+.152*sin(theta),.067-.156*cos(theta),1.274-.163*cos(theta))
                a.pole(-90,BRASS,point(k),point(k+1),.008,n=5)
            a.globe(-114,SAFFRON,(x,-.108,1.081),.044,7,1.19,4)
            for k in (-1.,1.):
                ring(a,-90,BRASS,(x+k*.098,-.238,.959),.058,.017,11)
                a.globe(-114,BONE,(x+k*.098,-.188,.983),.02,6,1.,4)
        elif role=='optic':
            for i in range(3):
                y=(i-1)*.208
                h=.986+.126*i
                a.block(-91,NICKEL,x,y+.044,.5*(h+.91),.27,.044,h-.91)
                a.block(-91,INK,x,y,h,.36,.113,.023)
                for s in (-1.,1.):
                    p=(x+s*.084,y-.027,h+.069)
                    ring(a,-90,(BRASS,INK,NICKEL)[i],p,.062,.013,11,axis=FRONT)
                    a.pole(-111,GLAZE,p,(p[0],y-.02,p[2]),.055,n=10)
                a.block(-90,NICKEL,x,y-.023,h+.085,.043,.011,.011)
        else:
            a.block(-97,BONE,x,.0,.973,.421,.577,.073)
            for u in (-1.,1.):
                x1=x+.112*u
                a.block(-115,INK if u>0 else c,x1,.0,1.021,.083,.503,.023)
                a.drum(-90,BRASS,x1,.0,1.034,.086,.031,15)
                a.drum(-96,PAPER,x1,.0,1.065,.071,.009,13)
                for theta in (j*.97,.0):
                    a.pole(-91,INK,(x1,.0,1.078),(x1+.051*cos(theta),.051*sin(theta),1.078),.004,n=5)
                a.block(-90,NICKEL,x1,.192,1.038,.091,.013,.019)

def cartography(a,x,t):
    # A small relief globe. Subdivide the interior of each polygon as
    # well as the coastline so no long chord sinks through the shell.
    middle=np.array([x,.0,1.372])
    a.globe(89,RIVER_GLASS,middle,.269,28,1.,17)
    def sphere(q):
        u,v=q
        u+=t*2.069
        return np.array([sin(u)*cos(v),-cos(u)*cos(v),sin(v)])
    def tile(c,p,q,r):
        if max(np.linalg.norm(u-v) for u,v in ((p,q),(q,r),(r,p)))>.218:
            f=(p+q)*.5;g=(q+r)*.5;h=(r+p)*.5
            for tri in ((p,f,h),(f,q,g),(h,g,r),(h,f,g)):tile(c,*tri)
            return
        outward=sphere((p+q+r)/3.)
        a.face(-89,c,[middle+sphere(pt)*.2732 for pt in (p,q,r)],normal=outward)
    slate=srgb('9b9f57')
    gold=srgb('dcb569')
    for i,(u,v,dx,dy) in enumerate((
        (-.08,.06,.234,.273),(-.051,.579,.225,.434),(.431,.021,.204,.301),
        (-.595,.035,.295,.238),(-.216,-.463,.187,.219),(.157,-.479,.183,.147),
        (.489,-.581,.101,.187),(.32,.491,.055,.082),(-.615,.455,.096,.114),
        (-.517,-.487,.116,.123),(-.682,-.373,.073,.085),(.676,-.385,.133,.046),
        (1.446,.456,.46,.528),(1.268,-.298,.129,.373),(1.85,-.723,.186,.226),
        (2.279,-.138,.406,.529),(2.372,.616,.242,.195),(3.615,.482,.637,.439),
        (3.851,-.39,.571,.398),(4.466,-.728,.25,.326),(4.847,.31,.342,.45))):
        shore=[]
        for j in range(17):
            b=j*2*pi/17
            w=1.+.208*sin(3*b+i*.523)+.173*cos(7*b-.421*i)
            shore.append(np.array([u+dx*w*cos(b),v+dy*w*sin(b)]))
        for p,q in zip(shore,shore[1:]+shore[:1]):
            tile((gold,slate,ECRU,slate)[i%4],np.array([u,v]),p,q)
    for j in range(5):
        b=(j-2)*.445
        ring(a,-90,BRASS,(x,.0,1.372+.275*sin(b)),.275*cos(b),.0035,32)
    for j in range(4):
        b=j*pi/4
        ring(a,-90,BRASS,middle,.275,.0035,32,axis=((cos(b),sin(b),.0),(.0,.0,1.),(sin(b),-cos(b),.0)))
    a.pole(-90,BRASS,(x,0,1.05),(x,0,1.692),.013,n=7)

def keyboard(a,role,t):
    # Five octaves and a final C. Recess the bass and treble key blocks
    # into the wooden cheeks. The return panel carries voice controls.
    wood=NUT if t else MULBERRY
    a.block(91,INK,0,-.034,.943,1.494,.537,.09)
    a.block(91,NAVY if t else INK,0,.116,1.026,1.47,.226,.092)
    for s in (-1.,1.):
        a.block(87,wood,s*.736,-.04,.996,.073,.552,.194)
        for j in range(4):
            a.drum(-91,NICKEL,.59*s+.044*(j-1.5),.165,1.072,.015,.026,8)
    for i in range(36):
        x=(i-17.5)*.036
        a.block(-89,PAPER,x,-.152,1.008,.034,.309,.042)
        if i%7 in (0,1,3,4,5) and i<35:
            a.block(-91,INK,x+.018,-.084,1.044,.022,.195,.039)
    a.block(-91,MULBERRY,.0,.006,1.039,1.327,.015,.022)
    a.block(-91,JADE,.0,.132,1.076,.246,.107,.015)
    for j in range(8):
        x=.185+.044*j
        a.block(-91,RUBBER,-x,.117,1.076,.012,.14,.016)
        a.block(-91,NICKEL,-x,.082+.019*((j*5+t)%5),1.092,.03,.024,.016)
        for r in (0,1):
            a.block(-91,(FIRE,SAFFRON,BONE,JADE)[(r*3+j//2+t)%4],x,.084+r*.058,1.083,.036,.044,.022)
    for x in (-.263,.263):
        a.pole(-91,NICKEL,(x,.198,1.064),(x,.297,1.444),.012,n=7)
    a.strut(87,wood,(-.421,.226,1.162),(.421,.226,1.162),.092,.038)
    for side in (-1,1):
        x=side*.18
        a.strut(-96,BONE,(x,.213,1.166),(x,.309,1.58),.352,.016,up=(.0,1.,.0))
        for j in range(4):
            a.block(-96,tone(INK,2.),x,.216+.01855*j,1.225+.08*j,.263,.011,.01)

def projector(a,role,t):
    # Portable two-reel projector facing along the counter. One side is
    # left open to expose the feed rollers and the return loop.
    x=-.262
    casing=NAVY if t else JADE
    a.block(91,INK,x,.013,.943,.747,.535,.091)
    a.block(91,casing,x,.054,1.207,.634,.372,.437)
    a.block(-91,NICKEL,x,-.147,1.204,.617,.041,.383)
    for j in range(6):
        a.block(-91,INK,x-.196,-.172,1.142+.031*j,.15,.014,.015)
    for i,s in enumerate((-1.,1.)):
        u=x+.284*s
        a.strut(-91,INK,(x+.191*s,-.107,1.313),(u,-.107,1.666),.044,.05)
        a.pole(-91,INK,(u,-.142,1.666),(u,-.212,1.666),.197-.053*i,n=24)
        for y in (-.133,-.221):
            centre=(u,y,1.666)
            ring(a,-91,NICKEL,centre,.236,.021,26,axis=FRONT)
            for k in range(5):
                b=1.257*k+.446*i
                a.strut(-91,NICKEL,centre,(u+.235*cos(b),y,1.666+.235*sin(b)),.039,.016,up=(.0,1.,.0))
        a.pole(-90,BRASS,(u,-.107,1.666),(u,-.256,1.666),.045,n=9)
    for j,(start,end,r,c) in enumerate(((.284,.46,.098,INK),(.449,.507,.088,NICKEL),(.505,.549,.074,INK))):
        a.pole(91,c,(x+start,-.007,1.251),(x+end,-.007,1.251),r,n=16)
    a.pole(-89,RIVER_GLASS,(x+.547,-.007,1.251),(x+.552,-.007,1.251),.057,n=14)
    chain=[(x-.09,1.67),(x+.029,1.337),(x+.201,1.297),(x+.196,1.124),(x+.09,1.102),(x+.144,1.665)]
    for u,h in chain[1:-1]:
        a.pole(-91,INK,(u,-.148,h),(u,-.228,h),.031,n=8)
        a.pole(-90,BRASS,(u,-.227,h),(u,-.244,h),.019,n=8)
    for p,q in zip(chain,chain[1:]):
        a.strut(-91,RUBBER,(p[0],-.197,p[1]),(q[0],-.197,q[1]),.006,.027,up=(.0,1.,.0))
    for i in range(3+t):
        z=.899+.083*i
        a.drum(-91,(NICKEL,INK,JADE)[(t+i)%3],.528,.0,z,.227,.076,16)
        a.drum(-91,BRASS,.528,.0,z+.063,.231,.02,16)
        a.block(-96,ECRU,.528,-.227,z+.034,.134,.006,.034)

def tooling(a,t):
    # Machinist's press with an adjustable table and a rack of cutters.
    x=-.291
    c=NAVY if t else JADE
    a.block(91,INK,x,.0,.948,.615,.647,.1)
    a.drum(91,c,x,.177,.996,.116,.128,14)
    a.drum(91,NICKEL,x,.177,1.113,.069,.827,14)
    a.block(91,c,x,.012,1.812,.351,.623,.205)
    a.block(-91,INK,x,.012,1.897,.362,.634,.073)
    a.block(-91,FIRE,x,-.026,1.792,.365,.097,.102)
    a.drum(-91,NICKEL,x,-.152,1.586,.064,.137,11)
    a.drum(-91,INK,x,-.152,1.512,.037,.092,n=10,top=.061)
    a.drum(-91,NICKEL,x,-.152,1.367,.012,.149,7)
    a.block(91,c,x,-.011,1.218,.474,.574,.092)
    a.block(-91,NICKEL,x,-.124,1.275,.479,.363,.04)
    for i in (-1,0,1):
        a.block(-91,INK,x,-.138+.086*i,1.296,.438,.015,.006)
        b=.302+i*2.094
        p=(x+.247,.04,1.791)
        q=(x+.267,.04+.232*cos(b),1.791+.232*sin(b))
        a.pole(-91,NICKEL,p,q,.013,n=6)
        a.globe(-91,INK,q,.041,8,1.,5)
    a.pole(-91,INK,(x+.136,.04,1.791),(x+.262,.04,1.791),.056,n=9)
    for j in range(3):
        y=-.202+.195*j
        h=.069+.091*j
        a.block(87,NUT,.412,y,.899+h*.5,.589,.195,h)
        for i in range(6):
            xx=.177+i*.092
            z=.899+h
            a.drum(-91,INK,xx,y,z-.006,.041,.024,10)
            a.drum(-91,NICKEL,xx,y,z,.02,.087,9)
            a.drum(-90,BRONZE,xx,y,z+.084,.017+.003*i,.074+.023*i,6+j*2)

def pamphlets(a,role,t):
    if role=='map':
        # Half-size navigational globe and a tilted plotting board.
        x=-.419
        a.drum(90,BRONZE,x,.0,.9,.204,.052,14)
        a.drum(90,BRASS,x,.0,.945,.031,.146,9)
        ring(a,90,BRASS,(x,.0,1.372),.311,.019,21,axis=FRONT)
        cartography(a,x,t)
        for j in range(5):book(a,.34,.099,.906+.053*j,.41,.051,PAINT[(t+j*3)%9],False)
        a.pole(-96,PAPER,(.068,-.174,.972),(.714,-.174,.972),.073,n=11)
        return
    for j in range(3):
        x=(j-1)*.489
        for i in range(7):
            h=.237+.033*((i+2*j+t)%4)
            book(a,x-.191+.063*i,.184,.899,h,.06,PAINT[(j*3+i*5+t)%9])
        for i in range(2+(j+t)%4):
            book(a,x,-.174,.905+.046*i,.331,.043,PAINT[(j+i*4+t)%9],False)
        a.block(-91,INK,x-.221,.165,1.012,.011,.221,.215)
        a.block(-91,INK,x+.221,.165,1.012,.011,.221,.215)
    if role=='press':
        for s in (-1.,1.):a.block(87,ASH,.766*s,.337,1.414,.074,.068,1.044)
        a.block(87,NUT,.0,.329,1.708,1.524,.041,.508)
        for j in range(4):
            x=(j-1.5)*.374
            a.block(-96,PAPER,x,.296,1.671,.262,.015,.383)
            a.block(-96,PAINT[(j+t)%9],x,.283,1.713,.219,.016,.142)
            a.block(-90,BRASS,x,.266,1.865,.062,.023,.054)
            for i in range(3):a.block(-96,INK,x,.281,1.579-.029*i,.172,.019,.008)

RIVER_GLASS=srgb('538c96')

def cloth_bolts(a,role,t):
    for j in range(6):
        x=(j-2.5)*.256
        z=1.04+.035*(j%2)
        c=FABRIC[(2*j+t)%8] if role=='stitch' else (NAVY,BONE,RIVER_GLASS,JADE,ECRU,FIRE)[j]
        a.pole(-97,c,(x,-.279,z),(x,.317,z),.125,n=12)
        a.pole(-88,CARD,(x,-.302,z),(x,.339,z),.042,n=8)
        a.pole(-96,BONE,(x,.216,z),(x,.263,z),.129,n=12)
    for s in (-1.,1.):
        a.drum(91,INK,.794*s,.204,.895,.027,1.052,8)
    a.pole(91,NICKEL,(-.803,.204,1.894),(.803,.204,1.894),.033,n=9)
    # Leafing through a swatch rail. The wrapped ends and fringe use
    # the actual width of the pieces hanging behind the rolled stock.
    for j in range(7):
        x=.209*(j-3)
        low=1.284+.057*((2*j+t)%3)
        c=PAINT[(j*5+t)%9]
        a.block(-97,c,x,.204,.5*(low+1.931),.204,.084,1.931-low)
        a.block(-96,ECRU,x,.201,low+.061,.204,.095,.034)
        a.block(-97,BONE,x,.171,low+.151,.204,.041,.014)
        for u in range(5):
            xx=x+(u-2)*.037
            a.drum(-97,c,xx,.169,low-.04,.007,.059,4)

def soundboard(a,role,t):
    if role=='camera':return projector(a,role,t)
    if role=='keys':return keyboard(a,role,t)
    for s in (-1.,1.):
        x=.585*s
        a.block(112,NAVY if t else NUT,x,.038,1.252,.391,.536,.707)
        a.block(91,INK,x,-.23,1.258,.364,.031,.691)
        for z,r in ((1.119,.147),(1.446,.087)):
            a.pole(-91,INK,(x,-.244,z),(x,-.28,z),r,n=14)
            ring(a,-91,NICKEL,(x,-.268,z),r,.014,15,axis=FRONT)
            a.pole(-91,AIR,(x,-.28,z),(x,-.301,z),.68*r,.27*r,11)
    # Turntable with tone arm and speed selector.
    a.block(91,INK,.0,.0,.951,.669,.663,.089)
    a.drum(91,RUBBER,-.057,.0,.983,.256,.052,19)
    a.drum(-91,INK,-.057,.0,1.034,.24,.013,24)
    a.drum(-96,FIRE,-.057,.0,1.049,.083,.009,12)
    a.drum(-91,NICKEL,-.057,.0,1.058,.011,.029,7)
    a.drum(-91,NICKEL,.237,.229,.992,.044,.091,9)
    a.pole(-90,BRASS,(.237,.229,1.074),(.166,-.067,1.07),.013,n=6)
    a.block(-91,PAPER,.165,-.086,1.058,.045,.053,.021)
    a.block(-91,JADE,.237,-.257,1.008,.12,.061,.022)

def parts_truck(a,role,t):
    for end in (-1.,1.):
        a.drum(91,NICKEL,-.762,.324*end,.773,.027,.477,8)
        a.strut(91,NICKEL,(-.762,.324*end,1.221),(-.864,.324*end,1.295),.044)
    a.pole(91,INK,(-.864,-.352,1.295),(-.864,.352,1.295),.042,n=8)
    if role=='mill':
        tooling(a,t)
    elif role=='dispatch':
        for j,(x,y,w,d,h,z) in enumerate(((-.398,.0,.512,.677,.563,.0),
             (.171,.149,.566,.312,.391,.0),(.316,-.196,.811,.312,.192,.0),
             (.59,.154,.224,.321,.533,.0),(-.354,.0,.34,.411,.153,.563))):
            a.block(96,tone(CARD,.76+.134*((j+t)%4)),x,y,.899+z+h*.5,w,d,h)
            a.block(-96,INK,x,y,.899+z+h*.5,.037,d+.009,h+.012)
            a.block(-96,PAPER,x+.064,y-d*.5-.007,.889+z+h*.66,.083,.009,.052)
    else:
        for j in range(3):
            x=(j-1)*.467
            if (j+t)%3==0:
                for i in range(3):
                    a.drum(91,INK,x,.0,.91+.077*i,.204,.067,12)
                    a.drum(-91,NICKEL,x,.0,.91+.077*i,.207,.022,12)
                a.drum(-91,BRASS,x,.0,1.141,.081,.088,9)
            elif (j+t)%3==1:
                a.block(91,FIRE,x,.0,1.021,.418,.543,.227)
                for y in (-.196,.196):
                    a.block(-91,INK,x,-.278,1.044,.271,.045,.052)
                    a.block(91,FIRE,x,y,1.168,.412,.152,.101)
                a.pole(91,CHARCOAL_TOOL,(x,-.191,1.212),(x,.191,1.212),.027,n=8)
            else:
                for i in range(5):
                    y=.119*(i-2)
                    a.pole(-91,NICKEL,(x-.191,y,.963),(x+.196,y,.963),.041,n=7)
                    a.pole(-91,BRONZE,(x-.161,y,.963),(x-.093,y,.963),.059,n=6)
                a.block(-87,CARD,x,.0,.918,.406,.599,.047)
CHARCOAL_TOOL=srgb('393335')

def table_plants(a,role,t):
    for j in range(5):
        x=(j-2)*.312
        yy=(-.127 if j%2==0 else .123)
        h=.165+((j+t)%3)*.042
        if role=='clay':
            pitcher(a,x,yy,.901,PAINT[(j*5+2*t)%9])
            if j%2==0:jar(a,x,.18,.903,(j+t)%5,True)
            continue
        a.drum(89,CARD,x,yy,.901,.094,h,12,.156)
        a.drum(-89,srgb('ad5938'),x,yy,.884+h,.159,.037,13)
        a.drum(-98,INK,x,yy,.897+h,.142,.013,12)
        for i in range(4):
            u=i*1.571+j*.367
            lx=x+.107*cos(u);ly=yy+.117*sin(u)
            z=h+1.156+.077*((i+j)%4)
            a.pole(-104,JADE,(x,yy,.901+h),(lx,ly,z),.008,n=5)
            a.strut(-104,tone(JADE,1.917),(x,yy,1.003+h),(lx,ly,z-.134),.058,.012)
            for m in range(5):
                a.globe(-97,BLOSSOM[(i+j+t)%4],(lx+.035*cos(m*1.257),ly+.034*sin(m*1.257),z),.032,6,.587,3)
            a.globe(-97,SAFFRON,(lx,ly,z+.023),.024,6,.93,3)

def half_model(a,role,t):
    # Scale models on a continuous keel support. Planking follows the
    # rake of the bow and the narrower stern instead of a box hull.
    a.block(87,WOOD[3],.0,.0,.935,1.497,.547,.071)
    for x in (-.357,.357):
        a.block(-90,BRASS,x,.0,1.029,.075,.242,.17)
    keel=JADE if t else NAVY
    ribs=[(-.684,.035,1.143),(-.529,.166,1.109),(-.211,.226,1.087),
          (.221,.227,1.087),(.547,.208,1.09),(.682,.153,1.108)]
    for i,((x,r,z),(x1,r1,z1)) in enumerate(zip(ribs,ribs[1:])):
        for s in (-1.,1.):
            def corner(xx,radius,level,j):
                return (xx*(.932+.036*j),s*radius*(.171+.446*j),level+.071*j)
            for j in range(2):
                p=corner(x,r,z,j);q=corner(x1,r1,z1,j)
                p1=corner(x,r,z,j+1);q1=corner(x1,r1,z1,j+1)
                a.strut(-92,keel if j else MULBERRY,np.add(p,p1)*.5,np.add(q,q1)*.5,.071,.093)
            a.pole(-90,BRONZE,p1,q1,.016,n=6)
        a.strut(-87,CARD,(x,.0,z+.129),(x1,.0,z1+.129),r+r1,.023)
    a.block(-90,BRASS,.0,-.283,.937,.353,.018,.064)
    if t:
        a.block(92,CREAM,.208,.0,1.305,.45,.282,.172)
        a.block(-92,INK,.209,.0,1.339,.464,.299,.045)
        a.block(-91,FIRE,.211,.0,1.403,.501,.34,.017)
        for x in (.21,.478):
            a.drum(-91,INK,x,.0,1.232,.048,.268,n=8)
            a.drum(-92,ECRU,x,.0,1.428,.05,.042,n=8)
        a.pole(-91,BRASS,(-.391,0,1.206),(-.391,0,1.666),.019,n=6)
        a.pole(-91,INK,(-.39,0,1.614),(.12,0,1.495),.006,n=5)
    else:
        a.pole(-87,WOOD[3],(.049,0,1.206),(.049,0,1.976),.017,n=7)
        for side in (-1.,1.):
            peak=1.927 if side<0 else 1.817
            for j in range(9):
                width=.53*(1.-(j+.5)/9.)
                a.block(-97,CREAM if j!=3 else FIRE,.049+side*(.014+width*.5),.0,
                        1.277+(peak-1.277)*(j+.5)/9.,width,.012,(peak-1.277)/9.+.001)
            a.pole(-91,INK,(.049,0,peak),(.049+.527*side,0,1.253),.005,n=5)

def exhibit(role,t):
    a=Shape()
    stand(a,role,t)
    goods=vitrine if role in INSTRUMENTS else cloth_bolts if role in FABRICS else (
        parts_truck if role in MACHINES else pamphlets if role in BINDERY else (
        soundboard if role in RECORDS else table_plants))
    if role=='chart':goods=half_model
    goods(a,role,t)
    return a


def sales_floor(p,role,side,w,d,entry,at,v,tag):
    """Fit the room from the doorway, keeping both centre lines open.
    Local x=0 is the way into the back rooms. The return to the main
    bench at y=at has its own cross aisle right through the larger shops.
    """
    def counter(x,y,yaw,c):
        t=c%2
        p.model(('casework',role,t),lambda:exhibit(role,t),x,y,.0,yaw,13,dry=True)
    def island(x,y,variant):
        pose=-side*pi*.5
        names=('shelf','archive','case','supply') if role not in BINDERY else ('shelf','bookcase','case','bookcase')
        if variant==0:
            make(p,names[v%4],x,y,pose,var=v%5)
        elif variant==1:
            pieces(p,[('club',x,y-.802,1.856,v+4),('club',x,y+.816,.194,v),
                      ('.tea',x,y,.0,v),('.rug',x,y,1,v+2)])
        elif variant==2:
            pieces(p,[('drawing' if role in BINDERY else 'desk',x,y,side,v),
                      ('bent',x+.756*side,y+.108,-side,v+1)])
        elif variant==3:
            if role in MACHINES:
                for i in range(2):make(p,'crate' if i else 'box',x,y-.502+i*.998,pose,var=(v+i)%5)
            else:
                # Two aisles open onto the same low shoe bench.
                pieces(p,[('bench',x,y,-side,v),('flowers',x,y+.984,.0,v+1)])
        else:counter(x,y,pose,v)
    decent=w>7.86
    spacious=w>=9.89
    # Low window displays. A visitor can pass along the inner return
    # of the glass wall without walking through the display case.
    front=min(at,entry)
    if front>2.316 and w>4.977 and (not decent or at>5.189):
        if not decent or v%4==0:counter(.0,.908,pi,v+1)
        elif v%4!=1:
            pieces(p,[('bench',-.003,.854,2,v),('flowers',-1.246,.735,.0,v)])
    # The larger street bays are stepped into sections without obstructing
    # long views from the door. Leave a separate aisle into each exhibit.
    if decent:
        x=side*max(1.51,(w*.5-1.541)*.5)
        rearlo=at+1.491
        if w>=9.:rearlo=at+1.364
        served=0
        for i,lo,hi in ((0,.422,at-1.238),(1,rearlo,d-.398)):
            length=hi-lo
            if length<1.978:continue
            count=2 if length>5.862 else 1
            for j in range(count):
                # The rear door is usable from either side. Keep both
                # the display approach and the visitor group clear of the
                # returning 1.49 m leaf, including a capsule and its handle.
                y=min(d-2.246,lo+length*((j+.5)/count))
                if i:assert y-at>=1.48,(tag,w,d,at,entry,y)
                if served==0:
                    counter(x,y,-side*pi*.5,v)
                else:
                    code=(v+i+3*j)%5
                    if not spacious and code==2:code=0
                    if length/count<3.431 and code in (1,3):code=0 if code==1 else 4
                    island(x,y,code)
                if length/count>3.771 or served==0:
                    light(p,x,y,3.077,'tube' if role in MACHINES else 'lamp')
                p.checkpath(tag+'display'+str(served),[(.0,y,.0),(x-side*.967,y,.0)])
                served+=1
        assert served,(tag,w,d,entry,at)
        # Shelf ends on the inner side are deliberately staggered. Hang a
        # pair of task lights over short visitor groups as well as desks.
        if spacious and entry>3.01:
            light(p,-side*1.346,.999,3.061,'lamp')
    # A timber lighting track above the stockroom doorway.
    if w>9.2 and v%2 and d>8.4:
        # The upper frieze stops at the outlets in both side walls.
        z=2.731
        a=Shape()
        a.block(87,WOOD[v%8],.0,.0,z,w-1.127,.146,.229)
        for j in range(5):
            x=(j-2)*(w-.791)/6.
            a.block(-90,BRASS,x,-.077,z,.344,.019,.054)
            a.drum(-91,INK,x,-.19,z-.091,.073,.129,9)
            a.drum(-123,LAMP,x,-.19,z-.107,.059,.022,9)
        p.model(('frieze',w,v%8),lambda:a,.0,d-.182,.0,.0,13,dry=True)

