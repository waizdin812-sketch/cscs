"""The old county town and farms on the far side of South Cape Pass."""
from interchange import *
from porttown import trace
from functools import lru_cache
from southpass import TOWN,HAMLET,PINES,CAMP,OLD,PLANT
import yards,aerials,produce,freight,porttown,shopfit,wirework
from math import degrees

SAGE=(.266,.309,.177)
BRICK=(.394,.16,.087)
PLATE=(.259,.311,.293)
PLUMWOOD=(.211,.131,.074)
BLUEGREY=(.231,.287,.304)
FAWN=(.563,.488,.353)
RUSSET=(.331,.184,.116)
PAPAYA=(.76,.35,.117)
RIVER=(.067,.223,.197)
EGG=(.809,.746,.573)
PINE=(.079,.147,.087)
CODE='#384d37'

def alley(s,length,width=7.72,z=.036,ends=(),sidewalk=True,marked=True):
    yards.lane(s,length,width,z,edges=marked,arrows=marked,cutouts=[(v,5.891)for v in ends])
    if sidewalk:
        for a in (-1,1):
            t=s.sub(.0,a*(width*.5+1.118))
            yards.surface(t,0,0,length,2.236,52,yards.PAVEMENT,z+.072)
    for j,x in enumerate(np.arange(-length*.5+8.551,length*.5-3.,22.137)):
        if any(abs(u-x)<6.1 for u in ends):continue
        j=(-1)**j
        lamp(s.sub(x,(width*.5+.723)*j,z+.084,pi if j<0 else 0.),1,1.124)
        if marked and x+6.31<length*.5 and all(abs(u-x-4.)>6.34 for u in ends):
            pit(s.sub(x+3.14,(width*.5+.913)*j,z+.087),int(abs(x))%3,7.48+sin(x))

@lru_cache(maxsize=24)
def roof(w,d,z,pitch,colour,material=55):
    """Half round end caps, overlapping pitched sheets and a visible soffit."""
    g,b=Mesh(),Mesh()
    half=d*.5
    for a in (-1,1):
        y=half*(1+a)
        eave=y+.593*a
        high=z+pitch*half
        low=z-pitch*.593
        edge=w*.5+.611
        pts=[(-edge,half,high),(-edge,eave,low),(edge,eave,low),(edge,half,high)]
        g.face(material,colour,pts,normal=(.0,a*pitch,1.))
        g.face(4,WOOD,[np.array(pt)-[.0,.0,.128]for pt in reversed(pts)],normal=(.0,-a*pitch,-1.))
        box(g,4,PLUMWOOD,.0,eave,low-.083,edge*2.,.137,.207)
        box(b,68,BRUSH,.0,eave+.084*a,low-.093,edge*2.+.061,.139,.142)
        for x in np.linspace(-edge+.078,edge-.078,max(4,round(w*1.27))):
            b.beam(68,colour,(x,half,high+.019),(x,eave,low+.019),.041,.051,(1,0,0))
            box(b,4,TEAK,x,eave-.166*a,low-.131,.092,.374,.173)
        for side in (-1,1):
            x=side*(w*.5+.019)
            g.beam(4,TEAK,(x,half,high-.092),(x,eave,low-.092),.153,.14,(1,0,0))
            g.beam(4,TEAK,(side*edge,half,high-.07),(side*edge,eave,low-.07),.173,.151,(1,0,0))
            b.face(4,WOOD,[(x,y,z-.24),(x,half,z-.24),(x,half,high-.035)],normal=(side,0,0))
            x=side*(w*.5-.131)
            tube(b,68,BRUSH,(x,y+a*.197,.02),(x,y+a*.197,low-.469),.053,7)
            tube(b,68,BRUSH,(x,y+a*.197,low-.469),(x,eave+a*.096,low-.107),.053,7)
            for i in range(3):box(b,68,IRON,x,y+a*.162,.416+.872*i,.154,.191,.069)
    tube(g,68,colour,(-w*.5-.743,half,z+pitch*half),(w*.5+.743,half,z+pitch*half),.135,10)
    return g,b

@lru_cache(maxsize=9)
def singlebed(k):
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        cap(g,4,TEAK,.0,side*1.006,.011,1.443,.088,.883 if side==1 else .522)
        box(g,4,WOOD,side*.682,.0,.323,.083,2.111,.317)
        box(b,51,CREAM,side*.318,.692,.647,.617,.449,.13)
    box(g,51,LINEN,0,0,.477,1.318,1.967,.205)
    box(g,51,(SAGE,BLUEGREY,RUSSET)[k%3],0,-.184,.59,1.37,1.583,.089)
    for i in range(6):
        box(b,51,LINEN,0,-.883+.051*i,.642,1.367,.026,.019)
    return g,b

def bed(s,k):
    g,b=singlebed(k)
    s.put(g,10,True);s.put(b,1)

def hearth(s):
    # Local whitewashed masonry bench stove with a black kettle and open flue.
    g,b=Mesh(),Mesh()
    cap(g,1,RUSSET,-.041,.0,.0,2.315,.931,.813)
    cap(g,22,LINEN,-.041,.0,.813,2.431,1.02,.097)
    cap(g,0,TILE,.782,.229,.91,.513,.523,4.871)
    for x in (-.716,.018):
        tube(g,68,IRON,(x,.04,.876),(x,.04,.962),.282,12)
        tube(b,68,BRUSH,(x,.04,.936),(x,.04,1.113),.217,12,.228)
        tube(b,68,IRON,(x,.04,1.111),(x,.04,1.174),.251,12,.062)
        box(b,68,IRON,x,-.473,.417,.464,.062,.368)
        for a in (-1,1):box(b,68,IRON,x+a*.258,.073,1.07,.077,.029,.06)
    for h in (5.334,5.783):box(b,1,BRICK,.782,.229,h,.754,.714,.117)
    tube(b,68,IRON,(.782,.229,5.841),(.782,.229,6.272),.182,10)
    s.put(g,10,True);s.put(b,1)

def board_gate(s,width,side,style):
    g,b=Mesh(),Mesh()
    length=width-1.516
    for j in range(3):
        x=side*(1.516+j*length*.5)
        cap(g,0,STONE,x,0,-.298,.337,.389,1.515)
        cap(g,4,WOOD,x,0,1.217,.368,.421,.097)
    box(g,0,TILE,side*(1.516+length*.5),.0,.121,length,.227,.426)
    for h in (.483,.921):box(b,4,TEAK,side*(1.516+length*.5),.0,h,length,.083,.087)
    for j in range(int(length/.19)):
        x=side*(1.516+(j+.5)*.19)
        cap(b,4,(PLUMWOOD,WOOD,ASH)[style%3],x,-.096,.291,.144,.061,.837+.021*sin(j))
    s.put(g,10,True);s.put(b,1)
    footprint(s,side*(1.516+length*.5),0.,length+.221,.483,0)

@indoor
def cottage(s,key,seed,tag):
    rng=np.random.default_rng(seed)
    m,tone,trim,capcolour=[
        (3,(.676,.583,.431),TEAK,RUSSET),(1,BRICK,CREAM,BLUEGREY),
        (4,(.402,.299,.181),TEAK,ASH),(51,(.637,.681,.603),BLUEGREY,RUSSET),
        (3,(.517,.489,.356),PLUMWOOD,PLATE),(1,FAWN,ASH,IRON)][key%6]
    w=10.874+[.0,1.,-.719][key%3]
    d=8.418+[.0,.631][(key//2)%2]
    e=w*.5
    g,b=Mesh(),Mesh()
    cap(g,0,STONE,.0,d*.5,-.69,w+.343,d+.293,.648)
    cap(g,4,WOOD,.0,d*.5,-.078,w+.136,d+.133,.084)
    for a in (-1,1):
        cap(g,m,tone,a*e,d*.5,.0,.218,d,H)
        box(g,4,trim,a*(e+.023),d*.5,H-.131,.268,d+.22,.271)
        for y in (-.038,d+.038):
            cap(g,0,STONE,a*e,y,-.148,.397,.397,.631)
            cap(g,4,trim,a*e,y,.483,.314,.311,H-.472)
        # Window shutters, stone sills and individually shaded curtains.
        for y,side in ((0,-1),(d,1)):
            l,r=sorted([a*1.032,a*e])
            priv=(side>0 and a>0)
            wall(g,m,tone,l,l+.761,y)
            wall(g,m,tone,r-.761,r,y)
            window(g,b,m,tone,l+.761,r-.761,y,.0,1.287 if priv else .952,2.773,side,trim,False,(key+int(a)+side)%4)
            for x in (l+.52,r-.52):
                box(b,4,trim,x,y+.16*side,1.886,.439,.094,1.936)
                for j in range(16):
                    box(b,4,WOOD,x,y+.218*side,1.019+.113*j,.417,.071,.048)
            box(b,0,TILE,(l+r)*.5,y+.076*side,.263,r-l,.288,.496)
        for y,length in ((1.314,2.621),(d*.5+2.192,d-4.384)):
            box(g,3,tone,1.076*a,y,1.833,.144,length,H)
        box(g,4,trim,1.076*a,3.502,3.151,.163,1.764,1.018)
    wall(g,m,tone,-1.032,1.032,d)
    wall(g,m,tone,-1.032,1.032,0,2.637,H-2.637)
    for x in (-1.,1.):
        box(g,4,trim,x,0.,1.363,.103,.318,2.718)
    box(g,4,trim,.0,-.127,2.641,2.123,.266,.177)
    # Openings to the kitchen and the bedroom along the spine.
    # Side rooms are kept usable by leaving their doors open into the hall.
    cap(g,4,TEAK,.893,1.02,.034,.13,1.951,2.421)
    box(b,68,BRUSH,.813,1.817,1.038,.139,.132,.129)
    for a in (-1,1):
        x=a*(e-.45)
        cap(g,4,TEAK,x,-1.671,-.092,.146,.139,2.929)
        cap(g,0,STONE,x,-1.671,-.168,.289,.283,.554)
        g.beam(4,TEAK,(x,-1.645,2.161),(x,-.949,2.851),.121,.114,(1,0,0))
        g.beam(4,TEAK,(x,-1.645,2.249),(x-a*.741,-1.645,2.834),.115,.11)
    box(g,4,PLUMWOOD,0.,-1.673,2.823,w+.289,.211,.192)
    g.beam(55,capcolour,(.0,-2.072,2.814),(.0,.0,3.271),w+.924,.168,(1,0,0))
    cap(b,67,GLINT,.0,-1.083,2.81,.393,.383,.149)
    s.put(g,10,True);s.put(b,1)
    rg,rb=roof(w,d,H,.38+.043*(key%3),capcolour)
    s.put(rg,10,True);s.put(rb,1)
    if key%3:
        aerials.equipment(s.sub(-e+.851,d*.5,H+(.38+.043*(key%3))*d*.5+.122),key%4,0)
    bed(s.sub(-e+1.173,d-1.412,.011),key)
    hearth(s.sub(e-1.726,d-.797,.011))
    q=Mesh()
    for x in (-e+2.083,2.843):
        for a in (-1,1):
            for y in (2.852,3.453):cap(q,4,TEAK,x+.613*a,y,.0,.058,.058,.743)
        box(q,4,WOOD,x,3.153,.746,1.554,.814,.081)
        tube(q,22,WHITE,(x,.0+3.152,.789),(x,3.152,.861),.061,8,.151)
    for i in range(3):
        x=-e+.771+i*.892
        box(q,4,TEAK,x,1.351,1.111,.873,.754,2.212)
        box(q,4,WOOD,x,.959,1.111,.752,.054,2.021)
        box(q,68,BRUSH,x+.289,.928,1.04,.077,.076,.16)
    s.put(q,10,True)
    s.block(0.,d*.5,w+.237,d+.273,H+1.796)
    footprint(s,.0,d*.42,1.328,d*.85+.294,2,1,1)
    yards.surface(s,0.,-2.384,w+1.123,4.573,52,yards.PAVEMENT,-.023)
    yards.surface(s,0.,-5.713,2.741,3.791,7,STONE,-.037)
    for a in (-1,1):
        board_gate(s.sub(0.,-4.752,.0),e+.527,a,key)
        if a<0:
            for i in range(3):s.plant(2+i,a*(e-1.187)+rng.uniform(-1.,1.),-3.354,.0,.61+.143*i,float(i))
        else:
            s.sub(2.578,-.948).put(produce.batch((key+seed)%8),1)
            binbox(s.sub(e-.391,-3.361))
    if seed%3==1:walk(s,-1.218,-2.716,1.367,-2.716,-.021,16 if key%2 else 19,DAILY)
    if seed%2:spot(s,.0,4.264,-93.,18 if key%3 else 17,.012,(6,22))
    trace(s,tag,[(0.,-6.131,.008),(0.,-1.144,.01),(0.,.744,.011),(0.,5.443,.011)])
    s.scene.stats['valley_houses']+=1


def garden(t,i):
    c=t.scene
    # Rows follow the plot edges, with fruit trees interleaved with vegetables.
    for a in range(5):
        v=t.sub(-6.37+a*3.133,.0)
        g=Mesh()
        for y in (-6.57,6.57):
            cap(g,4,TEAK,.0,y,-.139,.124,.114,1.788)
        box(g,36,(.169,.122,.091),.0,0.,-.124,1.663,13.437,.232)
        if a%2:
            for y in (-4.271,0.,4.683):
                v.plant(11+i%2,0.,y,.0,3.611+.362*cos(y+2*i),i+y,11)
        else:
            for j in range(17):
                for side in (-1,1):
                    v.plant(2+(j+i)%3,.304*side,-6.041+j*.723,.012,.34+.043*sin(4*a+j+i),j*2.641,3)
            for z in (.63,1.547):
                g.beam(68,ASH,(0.,-6.586,z),(0.,6.586,z),.021,.029,(0,0,1))
        v.put(g,1)
    for j in range(3):t.sub(.765*j-1.132,-7.51,.0).put(produce.batch((i+j+2)%8),3)
    c.stats['produce_gardens']+=1

def street(p):
    s=Local(p,TOWN,0.)
    # Work and lodging are interleaved. The clock square and grocery arcade
    # face the main road. The northern street looks out towards the orchards.
    for y in (-69.,.0,42.,77.):
        end=101. if y==42. else 99. if y==0. else 85.
        alley(s.sub(0.,y),2*end,9.871 if y==0 else 7.061,.038 if y==0 else .028,
            (-81.,.0,81.),True,y!=77.)
    for x in (-81.,.0,81.):
        alley(s.sub(x,4.314,.0,pi*.5),169.287 if not x else 149.,8.82 if not x else 7.364,.051,
              (-73.314,-4.314,37.684,72.686),True,True)
    for x in (-71.671,-9.323,9.313,71.243):yards.crossing(s.sub(x,0.),9.781,3.763,.069)
    for a in (-1,1):
        for b in (-1,1):
            yards.jointed(s,40.463*a,b*17.981,63.146,22.807,52,yards.PAVEMENT,.056,2.318)
            walk(s,a*14.332,b*8.24,a*69.972,b*8.24,.102,-1,RETAIL)
            spot(s,a*31.913,b*7.692,162.,-1,.112,DAILY)
            binbox(s.sub(69.319*a,10.346*b,.062))
            high=(a!=b)
            for k,x in enumerate((12.23,29.367,69.56) if high else (11.29,35.245,60.869)):
                u=x*a
                pit(s.sub(u,10.752*b,.062),k,7.43+.817*abs(cos(k+u)))
            yards.planter(s.sub(a*(49.38 if high else 48.),b*10.257,.062),4.736,1)
            seats(s.sub(a*(24.37 if high else 22.46),b*10.323,.075,0 if b>0 else pi),4,1,3)
    porttown.tall(s.sub(0.,0.,.067),[
        (-59.033,13.91,18.87,('群 山 饭 店','diner',3,2,0)),
        (-39.344,13.91,18.632,('岬 角 邮 局','lobby',2,4,4)),
        (-19.738,13.91,18.726,('山 口 百 货','mart',3,0,3))],70)
    porttown.tall(s.sub(0.,.0,.067,pi),[
        (-60.293,13.54,18.764,('南 岬 宾 馆','lobby',5,1,6)),
        (-39.27,13.54,20.614,('山 民 书 店','book',3,2,3)),
        (-19.518,13.54,17.662,('青 岬 诊 所','lobby',2,4,2))],71)
    porttown.low(s.sub(.0,0.,.067),[(15.92,13.727,6,1),(28.59,13.636,21,5),
        (41.73,13.166,1,4),(54.41,13.923,17,2),(67.136,13.48,19,7)],72)
    porttown.low(s.sub(.0,0.,.067,pi),[(16.283,13.71,12,2),(29.172,13.617,7,0),
        (41.623,13.978,5,3),(54.769,13.346,0,4),(67.115,13.45,15,6)],73)
    for i,x in enumerate((-65.,-49.,-32.,-16.,16.,33.,49.,65.)):
        t=s.sub(x,-54.347+.521*sin(i),.038)
        cottage(t,1+i%6,91+i,'town_%02d'%i)
        pit(t.sub((-1)**i*5.336,11.279),i%3,6.45+1.13*sin(i))
        if i%2:park(s,x+2.341,-39.057,.0,i+2,.027)
    yards.surface(s,0.,-35.28,145.121,7.011,56,(.364,.348,.266),.013,4)
    alley(s.sub(.0,-35.28),144.23,4.133,.026,(-81.,.0,81.),False,False)
    # A local neighbourhood market, a shaded rest stop and rows of terraced homes.
    for i,x in enumerate((-65.,-49.,-31.,-15.)):
        cottage(s.sub(x,54.76+1.437*sin(i*3.),.024),i+2,176+i,'stables_%02d'%i)
    yards.jointed(s,40.18,60.241,66.644,23.279,7,(.558,.489,.373),.049,2.164)
    for i in range(6):
        t=s.sub(14.248+i*9.582,66.669,.057)
        produce.table(t,i,produce.FRUIT[(3*i+2)%8][0],'南岬镇农贸集')
        spot(t,.442,1.352,-101.,16 if i%2 else 18,.003,(5,20))
        spot(t,-1.152,-1.353,101.,4 if i%2 else 20,.003,(6,18),TALK)
        roofline=Mesh()
        for a in (-1,1):
            x=4.053*a
            for y in (-2.705,1.959):cap(roofline,68,BLUEGREY,x,y,.0,.146,.144,4.347)
            roofline.beam(68,BLUEGREY,(x,-2.833,4.314),(x,2.135,4.314),.157,.136,(1,0,0))
            box(roofline,68,BRUSH,.0,a*2.33-.35,4.337,9.581,.135,.14)
            roofline.beam(55,SAGE if i%2 else BLUEGREY,(.0,-.36,5.321),(.0,a*3.251-.36,4.311),9.58,.152,(1,0,0))
        t.put(roofline,10,True)
        yards.patio(t.sub(.0,-12.473),i%4,2)
    walk(s,16.267,59.431,68.363,59.431,.069,18,DAILY)
    trace(s,'town_drymarket',[(12.,59.623,.071),(70.,59.623,.071)])
    for j in range(4):
        u=(1 if j%2 else -1)*(25.2 if j>=2 else 56.)
        yards.parking(s.sub(u,-82.131,.022,pi),9,5.483,2.711,2031+j,.54,.043)
    yards.post(s.sub(-89.188,-7.556,.074,-pi*.5),'南岬镇    /    镇中心','SOUTH CAPE',CODE)
    yards.post(s.sub(89.532,-7.377,.087,-pi*.5),'核电站    ↑   白松坪    ↑','HARBOUR ROAD',CODE)
    yards.post(s.sub(65.89,48.845,.06,-pi*.5),'驻训营地   →    岭泉村    ↓','FARM ROAD',CODE)
    trace(s,'south_main',[(-98.,0.,.062),(99.,0.,.082)])
    trace(s,'south_side',[(.0,-74.,.078),(.0,89.442,.085)])
    trace(s,'south_camproad',[(.0,42.,.082),(99.12,42.,.104)])
    trace(s,'south_west',[(-81.,-67.,.095),(-81.,77.,.087)])
    trace(s,'south_shops',[(-69.,8.,.077),(-8.3,8.,.078)])
    p.destination('南岬镇 · 中心街',s,-11.331,8.25,.119)
    p.destination('南岬镇 · 农贸集',s,41.919,59.59,.077)
    p.stats['south_town_shops']+=16

def village(p):
    for j,datum in enumerate((HAMLET,PINES)):
        s=Local(p,datum,0. if j==0 else pi)
        w=(69.,53.)[j]
        alley(s.sub(.0,-5.),w*2.+2.481,6.877,.032,(.0,),False)
        alley(s.sub(.0,-4.,.0,pi*.5),117.122 if not j else 111.386,6.807,.051,(-1.,),False)
        for a in (-1,1):
            alley(s.sub(.0,-5.+37.13*a),w*2.,4.517,.026,(.0,),False,False)
        for k in range(2):
            n=(4 if not j else 3)
            for i in range(n):
                x=(-1)**k*(13.313+15.411*i)
                seed=132+j*70+k*18+i
                for side in (-1,1):
                    t=s.sub(x,-5+side*(11.491+.843*sin(seed+side*2)),.013,
                            (.0 if side>0 else pi)+.042*sin(side+seed))
                    if i==0 and side==(1 if k==j else -1):
                        porttown.low(t,[(0.,0.,(16,12,7,15)[j*2+k],(i*2+j*3+k)%8)],150+j*2+k)
                        yards.surface(t,0.,-5.7,4.617,10.261,52,yards.PAVEMENT,-.014)
                    elif i==n-1 and side>0 and k==1:
                        # Seed store with a tractor-side unloading area.
                        import hangars
                        hangars.depot(t,'果 品 收 储' if j==0 else '林 场 工 具 房',('A','B'),3,15.69,6.913,(),(1,))
                        yards.surface(t,0.,-4.187,14.,7.683,60,yards.CONCRETE,.011)
                        for l in range(4):freight.pallet(t.sub(4.853-l*1.52,-1.991,.034),l)
                        spot(t,-1.816,-3.363,103.,17,.051,DAILY)
                    else:cottage(t,seed%6,seed+(side==1)*21,'rural_%d_%d_%d_%d'%(j,k,i,side))
                    if i<n-1:
                        pit(t.sub(7.642*(-1)**k*side,6.328,.0),seed%3,7.711+.76*cos(seed))
                if i:
                    garden(s.sub(x+1.12,48.114,.0),seed)
                    garden(s.sub(x,-53.861 if not j else -51.962,.0),seed+1)
                for side in (-1,1):
                    if not i:j0=11.+side*.5
                    else:j0=14.1*(i+1)
                    for z in range(3):
                        xx=(-1)**k*(j0+1.656*z)
                        s.plant(10+(i+z+k)%3,xx,side*26.,-.273,4.073+1.71*z,z+i*.432,11)
        for a in (-1,1):
            walk(s,8.53*a,-5.987,32.311*a,-5.987,.052,16 if a<0 else 17,DAILY)
            yards.planter(s.sub(a*13.63,46.73,.015),9.33,1)
            seats(s.sub(a*13.143,42.623,.012),5,0,2)
            if not j:park(s,a*14.369,-53.512,0.,7 if a>0 else 1,.004)
        title,latin=(('岭 泉 村','LINGQUAN'),('白 松 坪 村','WHITE PINE'))[j]
        yards.post(s.sub(5.776,-51.712,.017),title,latin,CODE)
        p.destination(title.replace(' ','')+' · 村口',s,1.784,-47.647,.074)
        trace(s,'village%d'%j,[(.0,-55.,.074),(.0,30.,.079)])
        trace(s,'farmway%d'%j,[(-w+.79,-5.,.078),(w-.79,-5.,.078)])
        p.stats['cape_villages']+=1

def towns(p):
    street(p)
    village(p)

