"""Airfield historic park, community terrace, workshops and static exhibits."""
from oldair import *
import propcraft,aeroplanes,shopfit,citywork,marine
from visitors import ALL
from functools import lru_cache

MAUVE=(.452,.187,.159)
ULTRA=(.072,.137,.2)
LIVERIES=(JADE,MAUVE,ULTRA)
TICKET='#174154'
MUSTARD=(.711,.352,.04)

def counters(s,title,sub,theme):
    # Stand-alone metal-sided pavilion. Local -Y is the public side.
    g,b,d=Mesh(),Mesh(),Mesh()
    c=LIVERIES[theme%3]
    box(g,7,PEBBLE,.0,.0,.022,6.182,3.87,.128)
    box(g,0,SHELL,.0,1.804,1.546,6.104,.186,2.943)
    box(g,55,c,2.977,.0,1.563,.163,3.742,2.994)
    box(g,55,c,-2.977,1.038,1.564,.163,1.683,2.994)
    box(g,70,ICE,-2.977,-.872,1.563,.062,2.124,2.949)
    for x in (-2.953,2.953):
        for y in (-1.872,.224,1.842):
            box(b,68,COVER,x,y,1.61,.163,.169,3.123)
    box(g,68,CHAR,.0,-.528,3.172,6.859,5.284,.23)
    box(g,55,c,.0,-.521,3.306,6.842,5.251,.137)
    for x in np.arange(-3.3,3.42,.297):
        box(d,68,ALLOY,x,-.506,3.382,.031,5.214,.041)
    for y in (.953,-2.376):
        for x in (-2.2,.0,2.2):
            box(d,67,CLOUD,x,y,3.022,1.251,.119,.069)
    for x in (-2.86,2.86):
        tube(b,68,ALLOY,(x,-1.83,1.964),(x,-3.089,3.087),.038,8)
        tube(b,68,c,(x,2.006,3.256),(x,2.006,.122),.058,7)
    box(g,4,DRIFT,.357,-1.596,.518,4.757,.606,.965)
    box(g,22,SKIN,.357,-1.616,1.032,4.889,.741,.081)
    for x in np.arange(-1.972,2.763,.16):
        box(d,4,CEDAR,x,-1.933,.57,.087,.12,.878)
    shopfit.till(d,1.38,-1.52,1.082)
    if theme==1:
        box(g,6,DRIFT,.0,1.167,.497,5.761,1.031,.917)
        s.sub(.281,1.071,.971).put(shopfit.espresso(),3)
        shopfit.condiments(d,-1.069,-1.772,1.079)
    else:
        for i in (-1,1):
            x=i*1.357
            box(b,68,c,x,1.656,1.886,2.231,.112,1.631)
            for k in range(8):
                box(b,68,SKIN,x,1.591,1.451+.118*k,2.064,.042,.014)
        for k in range(7):
            box(b,69,(SKIN,MUSTARD,c)[k%3],k*.011,-1.704,1.076+.029*k,.342,.163,.03)
        named(s.sub(-1.338,1.563,2.32),'开 放   08:00 – 18:00',2.031,.322,TICKET,style='plain',material=68)
        named(s.sub(1.354,1.563,2.32),'展区导览   /   问讯',2.031,.322,TICKET,style='plain',material=68)
    s.put(g,10,True);s.put(b,11);s.put(d,3)
    named(s.sub(.0,-3.245,2.927),title,5.658,.874,(TICKET,'#632f22','#25445a')[theme%3],
          second=sub,style='plain',material=68,kind=11)
    outline(s,.0,.0,6.333,4.082,3.29)
    spot(s,.482,-.609,-83.,3,.086,(8,18),TALK)
    spot(s,.094,-2.561,93.,4,.018,(9,17))
    if theme!=1:
        for a in (-1,1):interchange.barrier(s.sub(1.732*a,-4.58,.0,pi*.5),3.378)
        spot(s,-.132,-4.191,84.,19,.02,(8,12))
        terminal.suitcase(s.sub(.312,-4.223,.017),3)
    sound(s,'Counting' if not theme else 'Trays',.0,-1.9,1.486,12.72,.27,2.132,hours=(8,18),pitch=.922)

def display(s,title,extra,k):
    g,d=Mesh(),Mesh()
    for x in (-.782,.782):
        box(g,0,SHELL,x,.0,.08,.48,.361,.193)
        box(g,68,COVER,x,.0,.756,.129,.193,1.343)
        box(d,68,ALLOY,x,.0,1.423,.147,.225,.184)
    box(g,68,CHAR,.0,.0,1.316,2.736,.157,1.027)
    box(d,69,LASER,.0,-.093,.896,2.579,.026,.089)
    s.put(g,10,True);s.put(d,1)
    named(s.sub(.0,-.131,1.397),title,2.601,.737,TICKET if k%2 else '#4e352e',
          second=extra,material=68,style='transit')
    footprint(s,.0,.0,2.859,.816,0)

def terrace(s):
    # This slab replaced its old centre point in the map overlay. Keep
    # the community centre itself visible at the original outline.
    outline(s,-6.,.0,26.07,32.,9.355)
    named(s.sub(8.681,.0,3.237,pi*.5),'南场航空公园    /    邻里中心',8.76,.778,NAVAL,
           second='FORMER AIRFIELD    ·    SOUTH DISTRICT',material=68,style='transit',kind=11)
    for sign in (-1,1):
        for y in (6.118,14.682,24.24):
            yards.planter(s.sub(26.66,y*sign,.02,pi*.5),5.576,1 if sign<0 else 0,.439)
            publicworks.bench(s.sub(25.363,y*sign,.014,-pi*.5),2 if sign<0 else 0,int(y>12.))
        for x in (-22.327,-11.92,-4.868):
            yards.planter(s.sub(x,27.698*sign,.022),4.79,int(sign+1),.572)
        citywork.lamp(s.sub(-24.037,13.18*sign,.0,pi*.5),1,.898)
    counters(s.sub(22.441,-14.936,.0,pi),'飞行史展览   /   讲解预约','09:00      11:00      14:00      16:00',0)
    counters(s.sub(11.777,26.483,.0),'翼 下 咖 啡   /   BAY ROAST','一层展园    ·    二层露台',1)
    for j in range(4):
        x=20.63+3.07*(j%2);y=16.72+4.513*(j//2)
        yards.patio(s.sub(x,y,.017,.314),j,1+j%3)
    for y in (-19.864,-23.126,-26.577):
        porttown.rack(s.sub(20.491,y,.017,-pi*.5),5)
    for k in (-1,1):
        x=5.941 if k==1 else -16.471
        yards.post(s.sub(x-2.51,29.54,.0),'露天展坪    ↓','LOWER FIELD     /    33  STEPS',TICKET)
        yards.post(s.sub(x-2.561,47.491,-5.391,pi),'邻里中心    ↑','VISITOR SERVICES',TICKET)
        walk(s,13.627,k*4.37,13.627,k*17.918,.018,-1,(7,21))
        spot(s,9.03,2.76*k,28.*k,3 if k>0 else 4,.028,(8,18),TALK)
    # Period object in the lobby window. The open door and staircase
    # remain on the clear path between both sides of the entrance.
    wall=Mesh()
    for sign in (-1,1):
        box(wall,68,JADE,9.678,5.381*sign,1.569,.208,.168,3.186)
        box(wall,68,JADE,9.13,5.381*sign,3.11,1.341,.224,.329)
    s.put(wall,10,True)
    propcraft.power(s.sub(10.434,-6.479,.0,pi*.5))
    display(s.sub(10.783,-8.576,.0,pi*.5),'星型活塞发动机','九缸    /    风冷',0)
    walk(s,-21.413,-13.,-21.341,13.,.024,19,(10,17))
    spot(s,-4.86,-21.741,-68.,4,.018,(8,18))
    spot(s,-4.212,-22.448,133.,20,.018,(8,18),TALK)
    sound(s,'Courtyard',11.8,3.,1.4,38.,.316,6.4,hours=(7,20))
    sound(s,'Tarmac',25.,-3.,-4.417,49.,.188,6.317,hours=(6,20),pitch=.767)

def retire(p,s,slot,j):
    # Old station model numbers increase south-to-north. Keep one complete
    # weathered exhibit. Never change a numbered door or road page.
    y=104.-26.*slot
    page=9451+slot if slot<=3 else 9450+slot
    item=j+(4 if slot==4 else 0)
    k,_,_,rows=p.pages[page]
    r=rows[item]
    idx,m=r[:2].view('<i4')
    assert k==10 and 0<=idx<p.base and idx==3994+4*slot+j and m==(3,11,9,8)[j]
    assert np.linalg.norm(r[[9,17]]-s.xy(-39.,y))<.01
    for variant in (1,2,4):p.revisions[variant].append((page,item,idx,m))

def static_line(s):
    p=s.scene
    for slot in range(9):
        if slot==2:continue
        for j in range(4):retire(p,s,slot,j)
    # Opening up the former parking boxes clears the old collision
    # footprints. The street still runs along the eastern access lane.
    footprint(s,-39.961,1.629,33.3,239.447,2,0,1)
    footprint(s,-39.,52.,21.295,5.917,0,0,1)
    footprint(s,-39.,52.,8.891,22.71,0,0,1)
    propcraft.vintage(s.sub(-39.961,-90.612,.031,.997))
    propcraft.floats(s.sub(-39.64,-64.427,.036,1.181))
    propcraft.rotor(s.sub(-39.418,-36.214,.03,.733))
    propcraft.sailplane(s.sub(-39.118,-13.047,.036,-.316))
    # Locate the modern jet well beyond the southern end of the hangar
    # line. Its full-span wings and tail clear the historic terminal.
    jet=s.sub(-34.541,97.086,.034,-.172)
    aeroplanes.jet(jet,0)
    d=Mesh()
    for key,(x,y,width,title,extra)in enumerate((
            (-40.,-90.,9.58,'01    /    双翼教练机','布蒙皮    ·    双座'),
            (-40.,-64.,12.637,'02    /    水上邮机','双浮筒    ·    沿海邮航'),
            (-40.,-36.,8.63,'03    /    旋翼救援机','海岸搜救    ·    医疗转运'),
            (-40.,-13.,8.224,'04    /    木制滑翔机','无动力    ·    山地滑翔'),
            (-40.,17.,13.77,'05    /    飞行修复工场','机身与动力    ·    修缮开放日'),
            (-40.,52.,11.989,'06    /    老航站客机','旧机位保留    ·    南场末班'),
            (-34.,97.,21.553,'07    /    海岬支线客机','喷气动力    ·    海岛航线'))):
        u=-27.492 if key!=6 else -12.056
        display(s.sub(u,y-3.711,.045,pi*.5),title,extra,key)
        for sign in (-1,1):
            v=y+sign*.63*width
            if key not in (4,6):interchange.barrier(s.sub(u-1.,v,.049,pi*.5),width*.631)
        for side in (-1,1):
            y1=y+side*width
            if key==6:continue
            for off in (-1,1):
                x1=x+off*11.581
                box(d,59,SKIN,x1,y1,.061,.086,3.01,.017)
                box(d,59,SKIN,x1-off*1.52,y1,.061,3.062,.086,.017)
        spot(s,u+1.391,y-3.481,177.,-1,.051,(8+key%3,17+key%2))
        if key%2:
            spot(s,u+1.516,y-4.126,132.,-1,.049,(11,16),TALK)
        if key<6:
            citywork.lamp(s.sub(-52.8,y+3.768,.047,pi*.5),1,1.311)
            if key!=5:
                publicworks.bench(s.sub(-24.489,y+4.161,.038,pi*.5),1,int(key in (0,2,4)))
    for j in range(77):
        y=-101.927+j*2.281
        box(d,59,MUSTARD,-26.249,y,.057,.093,1.317,.016)
    # Weathered wooden chocks at the retained stand.
    for x in (-40.,-32.518):
        for y in (-.348,.369):
            box(d,6,TRIM,x,52.+y,.146,.523,.272,.239)
    s.put(d,1)
    measured_path(s,'guild_field_row',[(-26.146,-89.91,.047),(-26.143,-18.614,.047),
                 (-26.156,63.081,.041),(-24.636,70.382,.039),(-11.657,74.51,.051)],True)
    walk(s,-25.752,17.167,-25.721,46.428,.04,4,(8,17))
    walk(s,-26.498,-73.438,-26.932,-33.442,.04,18,(8,17))
    p.stats['old_apron_aircraft_retired']=8
    p.stats['old_apron_stands']=7

def workshop(t):
    """Sectioned aluminium fuselage in a working timber and steel shed.
    The public aisle and side door to the shop are kept clear of jacks."""
    s=t.sub(-40.46,17.452,.044,pi*.5)
    g,a,b=Mesh(),Mesh(),Mesh()
    half=10.926
    for x in (-half,half):
        box(g,0,PEBBLE,x,.0,.604,.297,19.8,1.282)
        box(g,55,JADE,x,.0,4.012,.176,19.8,1.717)
        box(g,70,ICE,x,.0,2.12,.059,19.698,2.154)
        for k in range(18):box(b,68,COVER,x,-9.891+k*1.16,2.169,.287,.094,1.994)
    box(g,55,COVER,.0,9.711,2.582,21.852,.183,5.394)
    def xy(q,y):
        a=q*pi*.5
        return np.array([11.196*sin(a),y,4.686+4.457*cos(a)])
    for j,y in enumerate(np.linspace(-9.837,9.634,6)):
        for x in (-10.852,10.852):
            box(g,68,DARK,x,y,2.419,.243,.268,4.91)
            box(b,69,LASER,x,y,.598,.275,.296,1.19)
            for z in (.378,.751):
                box(b,68,CHAR,x,y,z,.278,.298,.172)
        tube(a,68,DARK,(-10.916,y,4.72),(10.916,y,4.72),.093,7)
        for k in range(20):
            q=(k-10)/10.
            a0,a1=xy(q,y),xy(q+.1,y)
            tube(a,68,COVER,a0,a1,.123,7)
            b0,b1=(a0-(0.,.0,.551)),(a1-(0.,.0,.551))
            if k and k<19:
                tube(b,68,ALLOY,b0,b1,.046,5)
                tube(b,68,ALLOY,b0 if k%2 else a0,a1 if k%2 else b1,.046,5)
            if j==5 and k and k<19:
                g.face(55,COVER,[a0,a1,(a1[0],y,4.639),(a0[0],y,4.639)],normal=(0,1,0))
            if j==0 and k and k<19:
                a.face(70,ICE,[a0,a1,(a1[0],y,4.652),(a0[0],y,4.652)],normal=(0,-1,0))
                tube(b,68,ALLOY,a0,(a0[0],y,4.637),.037,6)
        for x in (-6.18,.0,6.18):
            box(b,68,CHAR,x,y,4.62,1.671,.206,.132)
            box(b,67,CLOUD,x,y,4.528,1.503,.124,.064)
    for k in range(20):
        q=(k-10)*.1
        a0,a1=xy(q,-10.13),xy(q+.1,-10.13)
        r0,r1=xy(q,9.999),xy(q+.1,9.999)
        for sign in (-1,1):
            a.face(55,tint(COVER,.923+.102*cos(k*.911)),[a0,a1,r1,r0],normal=(.0,.0,sign))
        tube(b,68,BRUSH,a0+(0.,0.,.082),r0+(0.,0.,.082),.039,6)
    for sign in (-1,1):
        box(g,55,DARK,sign*9.119,-9.909,2.408,3.428,.213,4.862)
        for j in range(5):
            box(a,68,COVER,sign*(7.34+.813*j),-10.032,2.41,.129,.222,4.807)
    named(s.sub(.0,-10.21,4.641),'南  场    /    飞行修复工场',10.916,1.456,NAVAL,
          second='HANGAR   05    ·    RESTORATION SHED',kind=11,material=68)
    s.put(g,10,True);s.put(a,11);s.put(b,1)
    outline(s,.0,.0,22.169,19.817,9.139)
    footprint(s,.0,-8.199,14.461,5.427,2,1,1)
    footprint(s,.119,1.514,3.716,15.618,2,1,1)
    for sign in (-1,1):
        footprint(s,sign*4.142,-5.779,7.394,2.17,2,1,1)
    # One vintage fuselage in restoration. Aluminium hoops, cabin ribs
    # and longitudinal stringers lead into the partially clad tail.
    g,b=Mesh(),Mesh()
    x,y,z=4.471,-2.617,2.049
    for i in range(9):
        h=y+.634*i
        marine.ring(b,x,h,z,1.121,.042,ALLOY)
        if i%4==0:
            for sign in (-1,1):
                box(g,68,JADE,x+sign*1.096,h,.568,.155,.189,1.106)
                g.beam(68,JADE,(x+sign*.133,h,.706),(x+sign*1.143,h,1.202),.121,.138)
                box(b,68,PEBBLE,x+sign*1.096,h,.077,.721,.556,.136)
            box(g,68,DARK,x,h,.679,2.554,.184,.139)
    for a in np.linspace(.0,pi*2.,13)[:-1]:
        x1=x+1.086*cos(a);h=z+1.086*sin(a)
        tube(b,68,ALLOY,(x1,y,h),(x1,y+5.14,h),.028,7)
    aeroplanes.shell(g,69,SKIN,[(v,x,h,r,r) for v,h,r in ((2.475,2.037,1.147),(3.287,2.061,1.041),
            (4.67,2.138,.817),(6.863,2.636,.364),(7.381,2.771,.151))],15,False)
    propcraft.rudder(b,[(4.618,2.8),(6.841,4.251),(7.348,4.224),(7.457,2.692)],.0,JADE)
    # The tail fin is set aside in a separate support on the centre bench.
    for a in (1.,-1.):
        box(g,68,COVER,.48*a,6.572,1.446,.146,.743,2.91)
        box(g,68,ALLOY,.48*a,6.572,.062,.664,1.896,.144)
    box(g,68,COVER,.0,6.572,2.736,1.377,.598,.194)
    for i in range(4):
        u=-7.864
        v=-.263+i*2.018
        box(g,68,ULTRA,u,v,.419,1.167,1.946,.872)
        box(b,4,SHELL,u,v,.921,1.24,1.996,.138)
        for k in range(5):
            tube(b,68,ALLOY,(u-.032,v-.686+.309*k,.991),(u-.032,v-.686+.309*k,1.187),.113,8)
        for k in range(3):
            box(b,69,JACK,u+.588,v,.223+.204*k,.029,1.911,.173)
            box(b,68,BRUSH,u+.631,v,.224+.204*k,.068,.241,.026)
    s.put(g,10,True);s.put(b,1)
    footprint(s,.0,6.524,2.293,3.244,0)
    for j in range(3):
        propcraft.power(s.sub(-4.164,-2.656+j*3.842,.025,pi*.5))
    display(s.sub(-4.764,-4.412,.0),'动力系统    /    风冷星型','分解检修    动力陈列',1)
    spot(s,2.823,-1.472,4.,6,.023,(9,17))
    spot(s,-6.669,-.359,171.,5,.027,(8,16),TALK)
    walk(s,-.668,-10.711,-.312,3.882,.014,3,(8,17))
    sound(s,'Welding',-8.,3.485,1.317,22.,.236,3.681,hours=(8,17),gap=(9.,18.),pitch=.924)
    sound(s,'Workshop',5.,-.187,1.257,18.,.237,3.8,hours=(8,18))
    measured_path(s,'guild_airpark_shop',[(.0,-15.44,.034),(.0,-8.422,.018),(.0,3.694,.01)],True)

def rotunda(t):
    # The old tower was a visual-only column. Keep the original tapered
    # shaft and add an enclosed base, outward balcony and window frames.
    s=t.sub(-6.,-69.,.0)
    g,b=Mesh(),Mesh()
    tube(g,0,SHELL,(.0,.0,-.272),(.0,.0,3.147),4.413,24,4.079)
    tube(g,0,PEBBLE,(.0,.0,2.381),(.0,.0,29.813),2.467,20,1.687)
    for i in range(24):
        a=i*pi/12
        def at(r,h,v=a):return (r*cos(v),r*sin(v),h)
        tube(b,68,COVER,at(6.996,31.42),at(7.277,35.826),.097,7)
        tube(b,68,SKIN,at(7.148,29.612),at(7.148,30.664),.048,6)
        tube(b,68,DARK,at(7.148,30.664),at(7.148,30.664,a+pi/12),.061,8)
        tube(b,68,ALLOY,at(7.148,30.242),at(7.148,30.242,a+pi/12),.035,7)
        if i%3==0:
            tube(b,68,CHAR,at(2.223,3.166),at(2.114,29.294),.133,9)
            tube(b,68,BRUSH,at(1.601,25.628),at(7.126,29.453),.16,9)
        if i%6==0:
            tube(b,68,ALLOY,at(4.778,36.187),at(4.778,38.964),.055,6)
            tube(b,66,JACK,at(4.778,38.964),at(4.778,39.168),.114,8)
    tube(b,0,PEBBLE,(.0,.0,25.146),(.0,.0,25.858),2.294,24,2.346)
    tube(b,68,DARK,(.0,.0,25.134),(.0,.0,25.244),2.307,24)
    tube(b,68,CHAR,(.0,.0,29.374),(.0,.0,29.678),7.231,24)
    tube(b,68,DARK,(.0,.0,35.912),(.0,.0,36.432),7.396,24)
    tube(b,68,BRUSH,(.0,.0,36.114),(.0,.0,42.843),.133,10,.091)
    for y in (-1.127,1.127):
        box(b,68,COVER,4.432,y,1.218,.133,.167,2.571)
        box(b,70,ICE,4.416,y*.466,1.212,.088,1.081,2.37)
    s.put(g,10,True);s.put(b,0)
    footprint(s,.0,.0,8.697,8.776,0,1,1)
    named(s.sub(4.477,.0,2.921,pi*.5),'原南场塔台',4.51,.724,'#294654',second='TOWER  03   /   1958',material=68)
    ring=Mesh()
    for j in range(32):
        a=j*2*pi/32
        def xy(v):return [6.636*cos(v),6.636*sin(v),.246]
        ring.beam(0,SHELL,xy(a),xy(a+pi/16),.739,.468,(cos(a+.098),sin(a+.098),.0))
        if abs(sin(a))>.283:
            s.plant(3+j%2,6.596*cos(a),6.596*sin(a),.442,.817,a)
    s.put(ring,10,True)
    footprint(s,.0,.0,14.013,14.013,0)
    sound(s,'Tarmac',4.978,-.061,2.918,34.31,.28,hours=(8,18),gap=(13.,36.),pitch=.788)

def club(t):
    # A continuous paved walk bridges the hairline gap at the joint
    # between the two old apron meshes. The road and its kerb stay clear.
    yards.jointed(t,13.447,-5.937,3.167,129.416,52,SHELL,.143,1.271)
    g,d=Mesh(),Mesh()
    for k,(y,title,second) in enumerate(((-37.,'海 岛 航 空 史 馆','01    /    ORAL HISTORIES'),
             (.0,'飞 行 俱 乐 部','02    /    FLYING CLUB'),(37.,'航 模 研 学 中 心','03    /    MODEL LAB'))):
        main=(JADE,MAUVE,ULTRA)[k]
        for a in (-1,1):
            off=y+14.687*a
            box(g,68,main,7.851,off,4.447,.683,.539,8.978)
            box(g,68,main,10.916,off,2.377,.279,.277,4.756)
            box(d,68,ALLOY,10.913,off,.459,.351,.357,.972)
            box(g,55,main,8.63,y+9.744*a,4.767,5.713,13.264,.216)
            for j in range(4):
                box(d,67,SKIN,10.871,y+4.331*a+j*2.941*a,4.634,.147,1.733,.082)
            yards.planter(t.sub(9.087,y+15.513*a,.009),5.421,k)
            publicworks.bench(t.sub(7.893,y+5.711*a,.032,pi*.5),k,int(k!=0))
            spot(t,9.714,y+2.56*a,11. if a==1 else 168.,3 if a==1 else -1,.026,(8,18))
        box(g,68,main,9.068,y,4.782,6.517,6.439,.261)
        box(g,68,main,6.378,y,6.462,.738,9.955,1.352)
        named(t.sub(6.823,y,6.478,pi*.5),title,9.339,1.196,(TICKET,'#652826','#264257')[k],
              second=second,style='plain',material=68,kind=11)
        named(t.sub(11.986,y,4.443,pi*.5),'入口   %02d    /    ENTRANCE'%(k+1),5.538,.65,NAVAL,material=68)
        for j in range(7):
            box(d,59,SKIN,18.826+1.381*j,y,.063,.462,4.113,.014)
        walk(t,13.647,y-12.68,13.522,y+12.682,.155,-1,(7,18))
        spot(t,8.814,y+4.176,157.,4,.026,(9,15),TALK)
        spot(t,9.171,y-8.684,-23.,19,.014,(10,17))
        headlands.landing(t.sub(6.,y+.74,.054,pi),'club%d'%k,-4.98,2.016)
        sound(t,'Courtyard',11.486,y,2.524,23.64,.271,5.3,hours=(7,19),pitch=.81+.079*k)
    t.put(g,10,True);t.put(d,1)
    measured_path(t,'guild_avenue',[(13.332,-68.276,.16),(13.246,-10.,.16),(13.561,56.,.16)],True)

def visit(p):
    s,t=frames(p)
    terrace(s)
    static_line(t)
    workshop(t)
    rotunda(t)
    club(t)
    # Test the two stair egresses all the way across the apron. These
    # walks use the coordinate transforms of both retained foundations.
    west=t.local(s.xy(-16.471,49.251))
    east=t.local(s.xy(5.941,49.251))
    measured_path(t,'guild_apron_historic',[(*west,.05),(-24.551,-96.742,.045),
                  (-26.146,-89.91,.047)],True)
    measured_path(t,'guild_apron_modern',[(*east,.05),(7.716,-81.697,.034),
                  (13.332,-68.276,.072)],True)
    measured_path(t,'guild_park_circuit',[(13.33,56.,.043),(12.24,61.712,.03),
                   (-12.413,63.532,.037),(-26.156,63.081,.041)],True)
    print('air museum forecourt',np.round(west,2),np.round(east,2),'old stands',p.stats['old_apron_stands'])
