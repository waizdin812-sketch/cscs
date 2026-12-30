"""Jian-kou trades school. Students, mechanics and suppliers share a
street. The shop and classroom floors have separate entry paths."""
from workshed import *
import hangars,fleet

CELADON=(.114,.238,.192)
OLDBLUE=(.092,.192,.234)
MINT=(.433,.569,.496)
WHITEWASH=(.731,.706,.598)
PAPER=(.699,.653,.482)
CLAMP=(.487,.068,.041)
SOOT=(.069,.071,.06)
RESIN=(.348,.137,.043)
YELLOWOAK=(.623,.396,.153)
TOMATO=(.57,.133,.053)
CHERRY=(.323,.095,.036)
SAWDUST=(.433,.307,.166)
SMOKE=(.114,.139,.152)

@lru_cache(maxsize=4)
def machine(k):
    g,d,b=Mesh(),Mesh(),Mesh()
    c=(CELADON,OLDBLUE,RESCUE,OXIDE)[k]
    # Cabinet and bench share the same machine bed height.
    for a in (-1,1):
        x=.941*a
        cap(g,68,c,x,.0,.032,.537,.767,.821)
        box(g,68,SOOT,x,.0,.052,.626,.803,.104)
        for j in range(4):
            box(d,69,tint(c,1.17),x,-.391,.19+.167*j,.487,.046,.153)
            box(b,68,BRUSH,x,-.428,.241+.167*j,.231,.051,.023)
        for i in (-1,1):box(d,68,ALLOY,x+.182*i,-.394,.739,.051,.026,.032)
    box(g,68,RIVET,.0,.0,.856,2.737,1.016,.115)
    if k<2:
        # Guarded drive, spindle, scroll chuck, tool slide and tailstock.
        box(g,69,c,-.981,.0,1.294,.723,.883,.831)
        box(g,69,c,.91,.0,1.078,.402,.671,.391)
        tube(g,69,c,(.697,.0,1.381),(1.197,.0,1.381),.248,11,.214)
        tube(d,68,BRUSH,(-.671,.0,1.381),(-.396,.0,1.381),.307,15)
        tube(d,68,FELT,(-.427,.0,1.381),(-.354,.0,1.381),.171,14)
        tube(d,68,ALLOY,(-.388,.0,1.381),(.923,.0,1.381),.082,10)
        for j in range(3):
            a=j*2.0944
            x=-.337
            b.beam(68,ALLOY,(x,.071*cos(a),1.381+.071*sin(a)),(x,.241*cos(a),1.381+.241*sin(a)),.083,.089,(1.,0.,0.))
        for a in (-1,1):tube(d,68,BRUSH,(-.66,.236*a,.994),(1.265,.236*a,.994),.083,8)
        box(d,69,c,.241,.0,1.079,.496,.792,.213)
        box(d,68,RIVET,.232,-.239,1.258,.321,.293,.192)
        box(d,68,BRUSH,.225,-.16,1.369,.137,.292,.036)
        for x,z in ((.241,1.068),(-1.137,1.223),(-.831,1.424)):
            tube(b,68,IRON,(x,-.393,z),(x,-.591,z),.043,7)
            tube(b,68,BRUSH,(x,-.559,z),(x,-.609,z),.117,11)
            tube(b,68,COAL,(x,-.605,z),(x,-.656,z),.077,8)
            tube(b,68,IRON,(x+.085,-.582,z),(x+.085,-.72,z),.02,6)
        box(d,68,FELT,-.986,-.464,1.594,.596,.041,.164)
        for i in range(5):
            tube(b,69,(LAMP,CIDER,RESCUE,OLIVE,CELADON)[i],(-1.19+i*.106,-.483,1.593),
                 (-1.19+i*.106,-.511,1.593),.037,7)
    else:
        # Column drill and a slotted vise on a wooden tool bench.
        box(g,4,YELLOWOAK,.0,.0,.949,2.854,1.083,.111)
        box(g,68,RIVET,-.803,.019,1.078,.607,.671,.101)
        tube(g,68,ALLOY,(-.804,.241,1.114),(-.804,.241,1.991),.076,10)
        box(g,69,c,-.816,.071,1.962,.419,.816,.297)
        box(d,68,FELT,-.82,.13,2.147,.439,.933,.114)
        tube(d,68,BRUSH,(-.821,-.214,1.839),(-.821,-.214,1.662),.092,9,.046)
        tube(b,68,ALLOY,(-.821,-.214,1.661),(-.821,-.214,1.461),.013,6)
        box(d,68,RIVET,-.802,-.083,1.323,.489,.512,.064)
        for i in range(3):
            a=i*2.094
            tube(b,68,ALLOY,(-.544,-.137,1.927),(-.491,-.137+.273*cos(a),1.927+.273*sin(a)),.016,6)
            tube(b,69,FELT,(-.491,-.137+.242*cos(a),1.927+.242*sin(a)),(-.466,-.137+.336*cos(a),1.927+.336*sin(a)),.031,7)
        box(d,68,RIVET,.467,-.133,1.069,.719,.429,.111)
        for a in (-1,1):
            x=.443+.194*a
            box(d,69,c,x,-.133,1.191,.148,.306,.236)
            box(b,68,ALLOY,x,-.136,1.33,.176,.331,.033)
        tube(b,68,BRUSH,(.34,-.142,1.173),(1.046,-.142,1.173),.031,8)
        tube(b,68,BRUSH,(1.048,-.146,1.07),(1.048,-.146,1.384),.021,6)
    return g,d,b

def job(t,k):
    place(t,machine(k))
    footprint(t,.0,.0,2.817,1.281,0)

def school(t):
    gardenbuilding(t,'涧口职业培训中心','TECHNICAL COLLEGE    •    WORKSHOP  1',27.443,17.448,1,CELADON,'#194436',True,True,1,5.236)
    g,b=Mesh(),Mesh()
    # A glass wall separates the practical bays from the demonstration area.
    for a in (-1,1):
        x=7.722*a
        box(g,1,BEIGE,x,8.323,.532,11.416,.226,1.112)
        box(g,70,GLASS,x,8.323,2.377,11.414,.081,2.615)
        for i in range(5):cap(g,68,CELADON,x+(i-2)*2.811,8.314,.951,.101,.163,3.997)
        box(b,68,CELADON,x,8.314,3.661,11.521,.196,.112)
        box(b,68,CELADON,x,8.311,1.077,11.512,.196,.091)
        footprint(t,x,8.321,11.415,.377,0)
        for j in range(3):
            for k in range(2):
                x1=(4.616+3.156*j)*a
                y=2.355+k*3.375
                u=t.sub(x1,y,.0,pi)
                billets.desk(u,(j+k)%3)
                footprint(t,x1,y-.466,2.282,1.776,0)
                if (j+k+a)%3:spot(u,.0,.901,-91.,(18,3,4,19,20)[k*2+j],.017,(8,17),SEATED)
            job(t.sub(a*(4.737+j*3.364),13.746),int((j+a)%4))
        lockers(t.sub(12.942*a,12.033,.0,-a*pi/2),8,(int(a)+2)%4)
        bench(t.sub(12.577*a,4.453,.0,-a*pi/2),2,1 if a==-1 else 0)
    for k in range(2):
        x=-7.197+k*14.39
        box(g,6,OAK,x,8.027,2.453,5.714,.174,2.221)
        box(b,69,FELT,x,7.907,2.451,5.416,.107,1.957)
        named(t.sub(x,7.785,3.047),'机械制图    /    A-02' if not k else '电工基础    /    B-04',3.241,.497,'#214035',style='plain')
        for j in range(6):
            xx=x-2.223+j*.839
            h=.473+.277*sin(j*.86)
            box(b,59,CHALKLOCAL,xx,7.831,2.196,.64,.017,.016)
            box(b,59,CHALKLOCAL,xx-.161,7.832,2.196,.014,.014,h)
            b.beam(59,CHALKLOCAL,(xx-.233,7.829,1.881),(xx+.292,7.829,2.48+.17*cos(j)),.016,.016)
            tube(b,59,CHALKLOCAL,(xx+.142,7.836,2.367),(xx+.142,7.817,2.367),.061,8)
        spot(t,x,6.845,-93.,3+k,.012,(8,17),TALK)
    t.put(g,10,True);t.put(b,3)
    named(t.sub(.0,8.317,3.258),'实训车间   01',3.589,.697,'#1e5045',back=True)
    spot(t,-4.637,12.436,97.,5,.02,(8,18))
    spot(t,8.344,12.799,113.,6,.021,(8,17))
    walk(t,-10.663,10.571,10.563,10.581,.017,4,OFFICE)
    landmark(t,'涧口职业培训中心',.0,-2.533,-.032)
    sound(t,'Classbell',.0,-.273,3.611,45.,.259,6.,(8,17),(99.,160.),.961)
    sound(t,'Joiner',-3.416,13.132,1.537,17.,.137,2.,(8,17))
    sound(t,'Village',3.63,4.442,1.407,16.,.172,3.,(8,17))
    measured_path(t,'guild_class',[(.0,-4.143,-.046),(.0,.863,.027),(.0,10.441,.027),(-10.811,10.443,.027)],True)
    t.scene.stats['college_seats']+=12
    t.scene.stats['training_machines']+=6

CHALKLOCAL=(.797,.79,.666)


@lru_cache(maxsize=6)
def lift(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    z=(1.71,.143,1.15)[k]
    for a in (-1,1):
        x=a*1.452
        cap(g,68,SLATE,x,.0,.0,.646,.78,.133)
        cap(g,69,OLDBLUE,x,.0,.124,.303,.494,4.014)
        cap(b,68,FELT,x-a*.129,.0,.156,.117,.26,3.973)
        cap(b,68,BRUSH,x-a*.217,.0,.15,.074,.103,3.916)
        box(g,69,CIDER,x-a*.191,.0,z+.101,.333,.461,.41)
        for i in (-1,1):
            box(g,68,CIDER,a*.788,1.192*i,z+.181,.36,.316,.087)
            g.beam(69,CIDER,(a*1.372,.0,z+.109),(a*.81,i*1.127,z+.111),.218,.143,(.0,.0,1.))
        for j in range(4):
            box(b,69,COAL,x,-.259,.207+j*.176,.321,.036,.081)
            box(b,69,YELLOW,x,-.257,.296+j*.176,.316,.032,.079)
        box(b,68,CHALKLOCAL,x,-.263,1.402,.294,.081,.449)
        for j in range(3):
            tube(d,69,(CIDER,MOSS,CLAMP)[j],(x,-.319,1.316+.109*j),(x,-.369,1.316+.109*j),.046,8)
    box(g,68,OLDBLUE,.0,.0,4.092,3.211,.491,.27)
    box(d,67,LAMP,.0,-.166,3.948,1.728,.127,.042)
    return g,b,d

@lru_cache(maxsize=4)
def touring(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(CHERRY,OLDBLUE,WHITEWASH,CELADON)[k]
    # The wagon has a glazed rear door. The second vehicle is opened
    # over the engine bay. Their original ground level is zero.
    wagon=k==0
    aft=1.872 if wagon else 1.083
    fleet.mould(g,c,[(.217,.808,-2.143,2.141),(.431,.971,-2.283,2.314),
        (.81,.979,-2.286,2.281),(.961,.926,-1.523,2.219)],69,.221)
    fleet.mould(g,FELT,[(.952,.92,-1.418,2.116),(1.41,.853,-.757,aft),(1.538,.774,-.608,aft-.164)],20,.157)
    fleet.mould(g,c,[(1.482,.842,-.727,aft),(1.591,.817,-.646,aft-.052),(1.624,.691,-.354,aft-.136)],69,.128)
    for side in (-1,1):
        for j,y in enumerate((-1.429,1.438)):
            if k!=2 or j:fleet.tyre(b,side,.928,y,.329)
            else:
                tube(b,68,ALLOY,(side*.891,y,.334),(side*1.01,y,.334),.183,12)
                tube(b,68,GRANITE,(side*.996,y,.334),(side*1.087,y,.334),.076,9)
        for i,(a,y) in enumerate(((-1.397,-.683),(.263,.234),(1.405,min(1.311,aft-.073)),(2.036,aft-.081))):
            b.beam(69,c if i!=1 else SOOT,(side*.915,a,.969),(side*.821,y,1.552),.093,.08)
        box(b,68,FELT,.976*side,.0,.724,.027,.029,.517)
        for y in (.046,1.178):
            box(b,68,BRUSH,.963*side,y,.807,.047,.237,.051)
        box(g,69,c,side*1.016,-.93,1.098,.33,.197,.151)
        box(b,68,THERMAL,side*1.039,-.824,1.106,.231,.014,.093)
        for i in range(2):
            x=side*(.673+.136*i)
            tube(b,68,ALLOY,(x,-2.29,.621),(x,-2.339,.621),.111,11)
            tube(d,69,WHITEWASH,(x,-2.339,.621),(x,-2.351,.621),.089,10)
        box(b,69,RESCUE,side*.648,2.311,.722,.42,.041,.155)
        box(b,69,CIDER,side*.79,2.337,.772,.151,.033,.057)
        tube(d,68,SOOT,(side*.566,2.128,.233),(side*.566,2.449,.233),.056,9)
        if wagon:box(b,68,SOOT,.597*side,.466,1.689,.061,2.334,.092)
    box(b,68,SOOT,.0,-2.299,.574,1.069,.052,.411)
    for j in range(6):box(d,68,BRUSH,.0,-2.339,.432+.058*j,1.041,.021,.019)
    box(b,69,MARINE,.0,-2.361,.406,.48,.044,.161)
    if k==1:
        g.beam(69,c,(.0,-1.41,.979),(.0,-1.982,1.991),1.746,.106,(1.,0.,0.))
        b.beam(68,RIVET,(.0,-1.513,1.073),(.0,-2.054,1.932),1.387,.076,(1.,0.,0.))
        box(g,68,FELT,.0,-1.913,.889,1.693,.813,.078)
        for j in range(4):
            x=-.364+.232*j
            box(b,68,BRUSH,x,-1.857,.979,.174,.433,.154)
            tube(d,69,COAL,(x,-1.711,1.136),(x,-2.064,1.063),.027,6)
        for a in (-1,1):box(b,69,SOOT,.623*a,-1.912,.997,.322,.344,.192)
    return g,b,d

@lru_cache(maxsize=2)
def wheelstack():
    g,b=Mesh(),Mesh()
    for j in range(5):
        z=j*.237
        tube(g,59,FELT,(.0,.0,z),(.0,.0,z+.234),.341,15)
        tube(b,68,SOOT,(.0,.0,z+.207),(.0,.0,z+.244),.301,14)
        for k in range(4):
            h=z+.049*k+.033
            tube(b,59,BLACK,(.0,.0,h),(.0,.0,h+.02),.349,16)
    tube(b,59,COAL,(.0,.0,1.172),(.0,.0,1.201),.204,14)
    return g,b

def garage(t):
    shed(t,'涧 口 汽 车 维 修 厂','AUTOMOTIVE     /    LIFT  01 – 03',32.48,19.933,6.692,
         OLDBLUE,'#0d4364',17.88,False,55,SLATE)
    for i in range(3):
        x=-6.734+6.734*i
        q=t.sub(x,7.539)
        place(q,lift(i),11)
        place(q.sub(.0,.0,(1.71,.143,1.15)[i]),touring(i),11)
        footprint(q,.0,.0,3.338,4.652,0)
        named(q.sub(.0,-.30,4.183),'0%d    %s'%(i+1,('底盘检测','发动机检修','轮胎更换')[i]),2.21,.434,'#16405b',style='plain')
        hangars.tools(q.sub(-2.071,-1.726,.0,.361),TOMATO if i==1 else OLDBLUE)
        spot(q,1.627,-1.468,175.,5+i%2,.011,(8,19))
        if i==1:spot(q,.361,-2.929,91.,6,.014,OFFICE)
        job(t.sub(x,16.462),i)
    for a in (-1,1):
        lockers(t.sub(15.407*a,6.311,.0,-a*pi/2),10,3)
        cabinets(t.sub(15.269*a,13.572,.0,-a*pi/2),5)
        for j in range(5):place(t.sub(12.339*a,4.03+.876*j),wheelstack(),3)
        for j in range(3):freight.pallet(t.sub(a*12.349,11.331+j*1.367),1)
    walk(t,-11.831,12.534,10.413,12.568,.016,5,OFFICE)
    sound(t,'Welding',-.041,5.714,1.114,29.,.254,3.,(8,19))
    sound(t,'Grinder',7.321,14.467,1.261,22.,.238,4.,(8,18))
    landmark(t,'涧口汽修厂',.0,-2.761,-.032)
    measured_path(t,'guild_garage',[(.0,-4.821,-.046),(.0,2.302,.042),(3.241,2.319,.013),
                    (3.261,12.296,.022),(-10.634,12.311,.026)],True)
    t.scene.stats['vehicle_lifts']+=3


@lru_cache(maxsize=6)
def lumber(k):
    g,d=Mesh(),Mesh()
    # Stapled packs of boards and heavier roundwood from the island sawmill.
    if k<2:
        for i in range(6+k*3):
            z=.157+i*.096
            for j in range(6):
                l=5.821+.271*sin(2.34*i+5.417*j)
                y=(j-2.5)*.212
                box(g,6,tint(YELLOWOAK,.66+.287*sin(i*1.573+j*2.61)),.041*sin(i+j),y,z,l,.203,.088)
        for j in (-1,0,1):
            x=j*2.347
            box(g,4,RESIN,x,.0,.059,.186,1.438,.127)
            box(d,68,FELT,x,.0,.416+k*.145,.032,1.288,.78+k*.286)
    else:
        for i in range(4):
            for j in range(5-i):
                y=(j-(4-i)*.5)*.432
                z=.217+i*.381
                a=-2.939+.123*sin(i*2.35+j+k)
                b=3.141+.136*cos(i+j*2.78)
                tube(g,4,CHERRY,(a,y,z),(b,y,z),.213,9,.198)
                for x in (a,b):
                    sign=1. if x>.0 else -1.
                    tube(d,6,BEIGE,(x,y,z),(x+sign*.012,y,z),.178,10)
                    tube(d,6,OAK,(x+.01*sign,y,z),(x+.015*sign,y,z),.119,9)
        for a in (-1,1):
            for c in (-1,1):cap(g,68,OXIDE,a*2.11,c*1.129,.0,.111,.136,1.017)
    return g,d

@lru_cache(maxsize=2)
def ripbench(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        for j in (-1,1):cap(g,68,RIVET,1.746*a,.522*j,.0,.139,.139,.867)
    box(g,68,SOOT,.0,.0,.621,1.056,1.203,.473)
    box(g,68,ALLOY,.0,.0,.861,4.237,1.487,.112)
    box(g,68,CELADON,.0,.537,1.006,4.217,.119,.174)
    box(b,68,BLACK,.0,.0,.936,.717,.101,.051)
    tube(b,68,BRUSH,(.0,-.017,.907),(.0,.017,.907),.329,28)
    tube(b,68,CIDER,(.0,-.051,.907),(.0,.051,.907),.094,13)
    for j in range(22):
        a=j*pi/22.
        d.beam(68,BRUSH,(.295*cos(a),.0,.907+.295*sin(a)),(.356*cos(a+.073),.0,.907+.356*sin(a+.073)),.023,.032)
    for i in range(9):
        x=.641+i*.168
        tube(b,68,FELT,(x,-.466,.937),(x,.393,.937),.063,8)
    for i in range(2):box(b,6,BEIGE,-1.731,.161+.198*i,.973,2.874,.184,.113)
    cap(g,69,CIDER,-.322,.027,1.301,1.067,.282,.132)
    cap(g,68,OLDBLUE,-.716,.0,.911,.121,.256,.416)
    return g,b,d

def woodshop(t):
    shed(t,'山 桐 木 工 坊','JOINERY   •   LUMBER   /   FURNITURE',30.294,20.411,6.649,OXIDE,'#74371c',8.574,False,4,OAK)
    for a in (-1,1):
        for i in range(3):
            q=t.sub(a*10.93,4.019+5.727*i)
            place(q,lumber((i+a)%3))
            footprint(q,.0,.0,6.321,2.231,0)
        for i in range(2):
            q=t.sub(4.863*a,6.341+7.736*i)
            place(q,ripbench(i))
            footprint(q,.0,.0,5.494,1.523,0)
        job(t.sub(a*4.978,18.911),2)
    # Chip collector with flexible ductwork and woodcutting offcuts.
    g,b=Mesh(),Mesh()
    for j in range(2):
        x=-1.111+j*2.148
        cap(g,68,FELT,x,18.938,.0,1.561,1.821,.147)
        tube(g,68,THERMAL,(x,18.938,.138),(x,18.938,1.424),.613,13)
        tube(g,68,OLDBLUE,(x,18.938,1.367),(x,18.938,2.174),.202,13,.846)
        tube(g,68,OLDBLUE,(x,18.938,2.171),(x,18.938,3.291),.846,13)
        tube(g,68,BRUSH,(x,18.938,3.274),(x,18.938,3.603),.846,13,.266)
        tube(g,68,ALLOY,(x,18.938,3.519),(x,18.938,4.913),.197,10)
        u=-4.864+j*9.727
        elbow=[(x,18.938,4.896),(u,17.319,4.94),(u,6.41,4.88),(u-.719,6.41,4.214),(u-.72,6.41,1.326)]
        for p,q in zip(elbow,elbow[1:]):tube(b,68,THERMAL,p,q,.177,9)
        for i in range(22):
            z=1.354+i*.129
            tube(b,68,RIVET,(u-.714,6.409,z),(u-.714,6.409,z+.022),.192,8)
        for n in range(28):
            a=n*2.399
            px=u-1.6+.919*cos(a)*sin(1.23*n);py=8.013+.431*sin(a)
            b.beam(6,tint(BEIGE,.883+.196*cos(n)),(px,py,.021),(px+.411*cos(a),py+.316*sin(a),.037),.042,.037,(0,0,1))
    t.put(g,10,True);t.put(b,3)
    spot(t,-4.561,5.279,93.,17,.018,OFFICE)
    spot(t,5.72,12.724,66.,16,.021,(7,19))
    walk(t,-10.832,11.378,9.837,11.329,.013,5,OFFICE)
    landmark(t,'山桐木工坊',.0,-2.584,-.042)
    sound(t,'Joiner',-3.863,5.741,1.098,31.,.384,3.,(7,19))
    sound(t,'Duct',.0,18.888,2.674,21.,.214,5.,(7,19))
    measured_path(t,'guild_sawmill',[(.0,-5.426,-.048),(.0,16.73,.032),(.0,11.33,.022),(10.71,11.327,.021)])
    t.scene.stats['carpentry_stations']+=6


@lru_cache(maxsize=12)
def binplant(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(OLDBLUE,TOMATO,CELADON,OXIDE)[k]
    for a in (-1,1):
        for j in (-1,1):
            x,y=a*1.276,j*1.276
            cap(g,60,GRANITE,x,y,-.288,.981,.919,.732)
            cap(g,68,c,x,y,.421,.292,.31,5.966)
            for i in range(2):
                b.beam(68,RIVET,(x,y,.846+i*2.121),(x,-y,2.911+i*2.121),.116,.138,(1.,0.,0.))
                b.beam(68,RIVET,(x,y,.846+i*2.121),(-x,y,2.911+i*2.121),.116,.138)
    tube(g,68,BRUSH,(.0,.0,1.687),(.0,.0,2.941),.331,12)
    tube(g,68,THERMAL,(.0,.0,2.773),(.0,.0,5.961),.411,20,2.178)
    tube(g,68,THERMAL,(.0,.0,5.948),(.0,.0,15.317),2.178,20)
    tube(g,68,c,(.0,.0,15.304),(.0,.0,16.109),2.232,20,.692)
    for j in range(8):
        z=6.+1.298*j
        tube(b,68,c if j in (0,1,5,6,7)else BRUSH,(.0,.0,z),(0.,.0,z+.078),2.223,20)
    tube(b,69,c,(.0,.0,11.477),(.0,.0,12.773),2.2,20)
    for a in (-1,1):
        tube(b,68,RIVET,(a*.321,2.219,.623),(a*.321,2.219,16.969),.045,7)
        tube(b,68,BRUSH,(a*1.974,.0,.157),(a*1.974,.0,5.874),.117,8)
    for i in range(46):
        z=.832+i*.343
        tube(d,68,ALLOY,(-.317,2.241,z),(.317,2.241,z),.033,6)
    for n in range(16):
        a=n*pi/8.;c0=cos(a);s0=sin(a)
        tube(b,68,YELLOW,(2.094*c0,2.094*s0,15.082),(2.094*c0,2.094*s0,16.679),.052,7)
        for z in (16.079,16.664):
            tube(b,68,YELLOW,(2.094*c0,2.094*s0,z),(2.094*cos(a+pi/8),2.094*sin(a+pi/8),z),.042,6)
    return g,b,d

@lru_cache(maxsize=3)
def rotormixer(k):
    g,b=Mesh(),Mesh()
    box(g,60,COBBLE,.0,.0,.197,3.421,5.644,.497)
    for a in (-1,1):
        for j in (-1,1):cap(g,68,RIVET,a*1.07,j*1.611,.373,.413,.586,1.117)
        g.beam(68,OXIDE,(1.051*a,-2.312,1.363),(1.051*a,2.301,1.16),.237,.261,(1.,0.,0.))
    color=(RESCUE,OLDBLUE,OLIVE)[k]
    for i,((y,r),(v,q))in enumerate(zip(((-2.571,.761),(-1.233,1.469),(.691,1.469),(2.109,.761)),
                    ((-1.233,1.469),(.691,1.469),(2.109,.761),(2.711,.641)))):
        tube(g,69,color if i%2 else THERMAL,(.0,y,2.606-y*.174),(.0,v,2.606-v*.174),r,18,q)
    for j in range(6):
        y=-1.083+j*.341
        tube(b,68,RIVET,(.0,y,2.606-y*.174),(.0,y+.071,2.598-y*.174),1.517,18)
    tube(b,68,FELT,(.0,-2.562,3.041),(.0,-2.631,3.052),.643,16)
    g.beam(68,BRUSH,(.0,-2.493,2.374),(.0,-3.798,1.651),1.114,.247,(1.,0.,0.))
    for a in (-1,1):b.beam(68,THERMAL,(a*.519,-2.451,2.563),(a*.519,-3.821,1.743),.067,.331,(1.,0.,0.))
    return g,b

def casting(t):
    shed(t,'涧 口 建 材 厂','PRECAST    /    MATERIALS  WORKS',21.342,17.67,6.918,SLATE,'#61301b',7.472,False,55,OXIDE)
    for a in (-1,1):
        x=a*5.893
        place(t.sub(x,6.582),rotormixer(int(a)+1),11)
        footprint(t,x,6.179,3.331,6.48,0)
        for j in range(3):freight.pallet(t.sub(x+1.411*(j-1),14.119),3)
        cabinets(t.sub(x+1.434,16.891),3)
    for j in range(3):
        u=t.sub(-14.897,2.413+j*6.823)
        place(u,binplant(j%2),11)
        footprint(u,.0,.0,4.527,4.531,0,0,1)
        named(u.sub(.0,-2.207,9.784),('水 泥','粉 煤 灰','细 砂')[j],2.388,.758,'#164256',style='plain',kind=11)
        g=Mesh()
        tube(g,68,BRUSH,(.0,.0,1.737),(3.921,.0,.567),.174,9)
        u.put(g,10,True)
        spot(u,2.737,-.771,139.,5+j%2,.018,OFFICE)
    for j in range(4):
        g,b=Mesh(),Mesh()
        for n in range(3):
            y=.94*n-.943
            box(g,60,CEMENT,.0,y,.448,4.344,.847,.872)
            for a in (-1,1):
                for k in range(4):
                    z=1.36+.341*sin(k*1.49+j)
                    tube(b,9,OXIDE,(1.862*a,y-.273+.175*k,.817),(1.862*a,y-.273+.175*k,z),.027,6)
        q=t.sub(14.399,1.833+j*4.501)
        q.put(g,10,True);q.put(b,1)
        footprint(q,.0,.0,4.403,2.943,0)
    freight.forklift(t.sub(6.387,1.311,.0,.051),1,2)
    walk(t,-6.257,10.741,8.577,10.746,.021,5,OFFICE)
    sound(t,'Mill',-6.231,5.929,1.614,37.,.381,6.,(6,21),pitch=.947)
    sound(t,'Grinder',13.847,8.716,1.582,21.,.241,3.,(7,17))
    landmark(t,'涧口建材厂',.0,-2.323,-.036)
    measured_path(t,'guild_casting',[(.0,-4.71,-.051),(.0,.231,.031),(.0,10.689,.026),(-7.921,10.697,.037)])
    t.scene.stats['batch_plant_bins']+=3

def trades(p):
    s=parcel(p,'trade',True,12.222)
    yards.lane(s.sub(.0,-1.96,.0,.5*pi),79.12,11.23,.056,True,True,GOLD,
               ((-28.02,7.591),(8.031,7.119)))
    for a in (-1,1):
        x=25.724*a
        yards.surface(s,x,-29.997,40.49,18.996,8,ASPHALT,.05,1)
        yards.jointed(s,x,5.354,40.416,14.416,60,CEMENT,.068,4.637)
        promenade(s,6.739*a,.0,2.435,78.543,.089)
        for i in range(6):
            y=-36.27+i*14.131
            lamp(s.sub(a*7.653,y,.101))
            tree(s,45.881*a,y,i+int(a),6.79,False,.042)
        avenues(s,x,38.511,34.814,int(a)+2,.014)
    for y in (-28.834,7.341):yards.crossing(s.sub(.0,y,.0,pi*.5),13.116,3.468,.084)
    yards.jointed(s,-25.391,-23.049,32.136,6.331,52,SANDSTONE,.075,3.211)
    yards.parking(s.sub(-28.742,-35.854,.0,pi),10,5.268,2.819,592,.676,.082)
    yards.parking(s.sub(37.139,-35.675,.0,pi),5,5.303,2.81,559,.569,.079)
    for a in (-1,1):
        border(s.sub(-25.44+10.937*a,-23.728,.086),5.736,1.656,3)
        bench(s.sub(-25.44+5.421*a,-22.736,.079),0,int(a>0))
    school(s.sub(-25.441,-21.617,.143))
    garage(s.sub(25.796,-22.841,.128))
    woodshop(s.sub(25.611,12.206,.129))
    casting(s.sub(-25.321,12.03,.126))
    for x in (13.27,39.427):
        freight.truck(s.sub(x,5.849,.081,pi),2)
    freight.truck(s.sub(-34.926,5.493,.084,-1.37),2)
    for i in range(4):freight.pallet(s.sub(-14.421+i*1.412,10.083,.081),2)
    yards.post(s.sub(-10.924,-32.12,.081),'实训楼    ↑','WORKSHOPS','#174732')
    binbox(s.sub(-17.426,-24.134,.088))
    spot(s,-10.34,-32.753,-60.,10,.078,OFFICE)
    walk(s,-35.119,-26.771,-8.341,-26.782,.085,18,OFFICE)
    walk(s,6.769,-35.132,6.774,22.716,.111,4)
    sound(s,'Rubber',2.441,-25.421,1.783,43.,.171)
    measured_path(s,'guild_drive',[(.0,-41.476,.084),(.0,31.472,.081)],True)
    measured_path(s,'guild_approach',[(-25.44,-20.981,.167),(-25.441,-28.537,.071),(.0,-28.581,.066),
                    (25.792,-28.575,.079),(25.795,-21.918,.159)])
    measured_path(s,'guild_walk',[(-25.321,13.047,.161),(-25.321,2.424,.082),(.0,2.443,.084),
                    (.0,.288,.086),(25.614,.28,.087),(25.611,13.039,.147)])

