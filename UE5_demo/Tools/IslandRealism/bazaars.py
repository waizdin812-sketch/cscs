"""Rongshi, the arcaded street from the neighbourhood to the wet market."""
from citywork import *
from produce import spindle,table,crate,basket
from shopfit import fixtures,shelves,stools,till,indoor
from harbour import airbox
import visitors
from region import Local

SHOP=[
 ('同 和 茶 行','TEA HOUSE',BOTTLE,'#164137'),('榕 记 点 心','DIM SUM',RED,'#702c26'),
 ('明 远 眼 镜','OPTICIAN',INDIGO,'#24394e'),('桥 南 药 房','PHARMACY',JADE,'#205245'),
 ('阿 诚 面 馆','NOODLES',UMBER,'#6b3424'),('琥 珀 书 店','BOOKS',BLUE,'#163549'),
 ('海 棠 糖 水','DESSERTS',PLUM,'#602834'),('水 巷 花 店','FLOWERS',GREEN,'#215645'),
 ('大 有 粮 油','GROCER',TEAK,'#63442e'),('永 福 饼 家','BAKERY',UMBER,'#794636'),
 ('顺 兴 五 金','HARDWARE',IRON,'#334249'),('双 溪 咖 啡','ROASTER',BOTTLE,'#184735')]
PLASTERS=[(.641,.536,.404),(.446,.513,.481),(.591,.413,.278),(.655,.604,.481),
          (.365,.43,.401),(.562,.512,.426),(.564,.384,.327)]

@lru_cache(maxsize=3)
def lantern(k):
    g=Mesh()
    tone=(RED,UMBER,JADE)[k%3]
    zones=[(-1.,.521),(-.864,.751),(-.565,.927),(-.118,1.),(.42,.962),(.823,.767),(1.,.49)]
    spindle(g,71,tone,0,0,0,.227,.292,zones,16)
    for a in (-1,1):tube(g,20,GOLD,(0,0,a*.28),(0,0,a*.321),.128,10)
    tube(g,59,RED,(0,0,-.32),(0,0,-.534),.032,6,.063)
    for f in np.linspace(0,2*pi,12,endpoint=False):
        pts=[(r*.226*cos(f),r*.226*sin(f),z*.293) for z,r in zones]
        for v,w in zip(pts,pts[1:]):g.beam(59,GOLD,v,w,.009,.011)
    return g

def pendant(s,k,d):
    g=Mesh()
    tube(g,9,IRON,(0,0,.244),(0,0,d),.016,6)
    tube(g,66,(.981,.493,.182),(0,0,-.296),(0,0,-.331),.091,9)
    s.put(g,kind=3);s.put(lantern(k%3),kind=3)

def moon_arch(g,b,x,y,z,w,spring,thick,tone):
    # Voussoirs and impost blocks. The curved client face is visible from
    # the pavement, with a continuous plaster soffit below the demi-arch.
    r=w*.5
    for i in range(16):
        u=i*pi/16;v=(i+1)*pi/16
        def point(a,t=0.,k=0.):
            return (x+(r+t)*cos(a),y+k,z+spring+(r+t)*sin(a)*.434)
        a=point(u,0.,-thick*.5);c=point(v,0.,-thick*.5)
        for sign in (-1,1):
            p=point(u,0.,sign*thick*.5);q=point(v,0.,sign*thick*.5)
            g.face(51,tone,[p,q,(q[0],q[1],z+H),(p[0],p[1],z+H)],normal=(0,sign,0))
        g.face(51,CREAM,[a,c,point(v,0.,thick*.5),point(u,0.,thick*.5)],normal=(0,0,-1))
        b.beam(0,LINEN,a,c,.158,.127,(0,1,0))
    box(b,0,STONE,x,y-thick*.5-.026,z+spring+r*.434,.233,.208,.313)

@indoor
def furnishing(s,w,index):
    # End the occupied shop before the rear stairs. The side door of the
    # adjoining stair hall remains reachable at both ends.
    b,g=Mesh(),Mesh()
    color=SHOP[index][2]
    fixtures(s,w,8.)
    if index in (1,4,6,11,0):
        for k in range(3):
            x=-w*.239;y=1.477+k*2.254
            tube(g,4,TEAK,(x,y,.718),(x,y,.802),.59,12)
            tube(g,9,IRON,(x,y,.02),(x,y,.718),.067,7)
            tube(b,9,IRON,(x,y,.014),(x,y,.047),.338,9)
            for j in range(3):
                u=j*pi*2/3+pi*.5+k*.52
                a=x+.807*cos(u);v=y+.807*sin(u)
                tube(b,4,WOOD,(a,v,.397),(a,v,.462),.2,9)
                for i in (-1,1):
                    for j0 in (-1,1):cap(b,4,TEAK,a+i*.117,v+j0*.117,0,.046,.046,.434)
                m=x+.357*cos(u);n=y+.357*sin(u)
                tube(b,22,CREAM,(m,n,.802),(m,n,.881),.075,10,.131)
            spindle(b,22,TILE,x,y,.957,.091,.143,[(-1.,.76),(-.7,1.),(.28,.94),(.61,.54),(1.,.72)])
        x=w*.302
        cap(g,4,TEAK,x,4.52,0,.794,5.486,1.018)
        cap(g,0,CURB,x,4.52,1.018,.988,5.637,.056)
        till(b,x,2.317,1.074)
        for k in range(4):
            tube(b,20,ZINC,(x,3.453+k*.848,1.072),(x,3.453+k*.848,1.374),.294,13)
            tube(b,20,IRON,(x,3.453+k*.848,1.375),(x,3.453+k*.848,1.436),.29,13,.088)
    elif index==7:
        for a in (-1,1):
            x=a*w*.313
            for k in range(7):
                y=1.139+k*.965
                u=.32+.22*sin(k*1.23+a)
                tube(g,22,PORPHYRY,(x,y,0),(x,y,u+.151),.208,10,.31)
                s.plant((26,2,13,12,4,3,15)[k],x,y,u+.074,.73+(k%3)*.361,k*3.521)
                tube(b,4,TEAK,(x,y,3.16),(x,y,3.33),.093,6,.14)
                s.plant(k%4,x,y,3.277,.31,k*2.897)
    else:
        shelves(b,0,7.241,max(2,int((w-.363)/1.56)))
        for a in (-1,1):
            x=a*w*.241
            cap(g,4,WOOD,x,4.99,0,2.624,.46,.22)
            shelves(b,x,4.99,2)
        cap(g,4,color,w*.221,2.05,0,2.4,.741,.911)
        cap(g,4,WOOD,w*.221,2.05,.911,2.483,.806,.048)
        till(b,w*.194,2.041,.963)
    box(g,1,PORPHYRY,0,7.738,1.742,w-.209,.186,3.438)
    named(s.sub(0,7.496,2.449),SHOP[index][0],2.992,.528,SHOP[index][-1],style='plain')
    s.put(b,3);s.put(g,10,True)

def shophouse(s,w,idx):
    title,sub,accent,bg=SHOP[idx]
    tone=PLASTERS[(idx*5+1)%len(PLASTERS)]
    h=w*.5
    g,b,f=Mesh(),Mesh(),Mesh()
    nf=(3,2,3,4,2,3,2,3,3,2,4,3)[idx]
    s.block(0,5.24,w,15.71,H*nf+.85)
    footprint(s,0,-1.51,w,3.12,4,1,1)
    footprint(s,0,3.44,1.818,7.41,4)
    # A continuous public gallery, including the return round the block ends.
    cap(g,52,CURB,0,5.216,-.103,w,15.821,.114)
    for a in (-1,1):
        x=a*(h-.24)
        cap(g,0,STONE,x,-2.392,.001,.473,.576,.552)
        cap(g,51,tone,x,-2.392,.551,.399,.471,2.164)
        for z in (.538,2.352,2.456):cap(f,0,CREAM,x,-2.392,z,.469,.535,.071)
        cap(g,51,tone,a*(h-.121),6.531,0,.242,13.158,H)
        u=a*(h-.386)
        box(f,4,TEAK,u,.028,1.532,.263,.327,3.145)
        for z in (.422,2.257):cap(b,9,ALLOY,u,-.08,z,.291,.221,.118)
        box(f,4,TEAK,a*1.572,.136,1.439,.128,.193,2.911)
        for j in range(3):
            box(b,4,WOOD,a*(h-.637-j*.098),.157,1.344,.084,.231,2.562)
        p=1.61 if a>0 else -h+.344
        window(g,f,1,PORPHYRY,p,p+h-2.012,.1,0,.574,2.49,lead=accent,blind=0)
    cap(g,4,TEAK,0,0,2.502,w,.31,1.15)
    box(b,4,WOOD,0,-.237,2.515,3.879,.156,.107)
    for j in range(4):box(b,4,WOOD,0,-.221,2.502+j*.253,w,.189,.103)
    named(s.sub(0,-.374,2.992),title,min(4.927,w-.609),.722,bg,second=sub)
    if idx%3!=1:
        for a in (-1,1):
            moon_arch(g,f,a*(w*.245),-2.392,0.,w*.5-.419,2.438,.372,tone)
        cap(g,51,tone,0,-2.41,0,.422,.471,2.5)
        cap(f,0,STONE,0,-2.41,.012,.498,.542,.566)
        cap(f,0,CREAM,0,-2.41,2.314,.494,.557,.157)
    else:
        cap(g,51,tone,0,-2.412,2.931,w,.353,H-2.931)
        for k in range(11):box(f,4,TEAK,(k-5)*w*.086,-2.586,2.837,.082,.485,.191)
    for a in (-1,1):pendant(s.sub(w*.303*a,-1.98,2.487),int(idx%5==0),1.105)
    # Walk-through hall from the service lane. The shop is open from the public gallery.
    wall(g,51,tone,-h,-1.,12.997);wall(g,51,tone,1.,h,12.997)
    door(g,b,51,tone,0.,12.997,0,2.)
    footprint(s,0,10.72,1.7,5.49,4)
    for level in range(1,nf):
        z=H*level
        stair(g,b,h-1.92,7.88,z-H)
        slot=w-3.56
        cap(g,22,TILE,-1.78,5.256,z-.192,slot,15.75,.192)
        cap(g,22,TILE,h-1.78,2.603,z-.192,3.56,10.484,.192)
        for a in (-1,1):cap(g,51,tone,a*(h-.124),5.231,z,.248,15.726,H)
        for y,sign in [(-2.516,-1),(12.997,1)]:
            cut=np.linspace(-h,h,4)
            for j,(x1,x2) in enumerate(zip(cut,cut[1:])):
                c=.621 if level<3 else .768
                wall(g,51,tone,x1,x1+c,y,z);wall(g,51,tone,x2-c,x2,y,z)
                if sign==1 and j==2:wall(g,51,tone,x1+c,x2-c,y,z)
                else:window(g,f,51,tone,x1+c,x2-c,y,z,.847,2.916,sign,accent,False,(idx+j*5+level)%3)
                if sign<0:
                    for a in (-1,1):
                        x=(x1+c-.219 if a<0 else x2-c+.219)
                        cap(f,4,accent,x,y-.178,z+.841,.328,.103,2.134)
                        for k in range(9):box(b,4,accent,x,y-.247,z+1.014+.219*k,.303,.054,.041)
                    box(f,0,CREAM,(x1+x2)*.5,y-.142,z+3.036,x2-x1-.384,.352,.124)
        if level==1 and idx%4:
            cap(g,0,TILE,0,-3.015,z-.167,w-1.101,1.134,.178)
            for zz in (.11,1.11):cap(f,9,accent,0,-3.534,z+zz,w-1.074,.067,.062)
            for x in np.arange(-h+.57,h-.486,.226):
                box(f,9,accent,x,-3.531,z+.567,.041,.043,1.115)
            for a in (-1,1):
                box(f,9,accent,a*(h-.558),-3.084,z+1.119,.091,1.011,.091)
                box(f,9,accent,a*(h-.558),-3.089,z+.553,.074,.069,1.057)
        if level==1 or (level+idx)%2:
            airbox(s.sub(-h+.836,-2.923,z+.556))
        cap(f,0,CREAM,0,-2.566,z-.218,w,.537,.186)
        # A furnished upstairs, avoiding the rear stairwell and its approach.
        cap(g,4,WOOD,-h+.773,3.133,z+.523,.846,4.994,.089)
        for k in range(3):
            a=-h+1.619;v=2.04+1.271*k
            tube(b,4,WOOD,(a,v,z+.361),(a,v,z+.42),.218,9)
            tube(b,9,IRON,(a,v,z),(a,v,z+.362),.065,7,.032)
        box(g,4,TEAK,-h+.46,1.477,z+.621,.64,.811,1.242)
    z=H*nf
    cap(g,51,tone,0,5.238,z-.23,w,15.786,.237)
    for x in (-h+.198,h-.182):drain(f,x,-2.768,0,z+.223,-1)
    if idx%3:
        pitched(g,f,0,5.221,z+.152,w+.021,16.583,1.71,tone,c=(.261,.106,.054) if idx%2 else (.122,.121,.118),across=False)
        for a in (-1,1):tube(f,5,ASH,(a*h,-3.16,z+.154),(a*h,13.505,z+.154),.114,8)
    else:
        parapet(g,tone,0,5.226,z,w,15.781,.536)
        cap(g,51,tone,0,-2.572,z+.516,w*.51,.191,.689)
        cap(f,0,LINEN,0,-2.576,z+1.16,w*.55,.293,.113)
        for k in range(3):airbox(s.sub((k-1)*2.371,5.81,z+.096),1.59)
    s.put(g,10,True);s.put(b,3);s.put(f,1)
    furnishing(s,w,idx)
    visitors.shopkeepers(s,w,idx)
    s.scene.stats['shophouses']+=1

def market(s):
    # Twin-pitch monitor roof. The clear centre aisle links the entry canopy
    # through to the delivery yard, leaving 1.5 m behind the traders.
    g,f,b=Mesh(),Mesh(),Mesh()
    width=35.64;depth=23.38
    cap(g,38,(.445,.424,.38),0,depth*.5,-.085,width,depth,.131)
    footprint(s,0,depth*.5,width,depth,4,1,1)
    s.block(0,depth*.5,width,depth,6.47)
    footprint(s,0,depth*.5,width-.716,depth-1.2,4)
    footprint(s,0,depth*.5,5.279,depth+1.865,4)
    footprint(s,0,depth*.5,width+1.014,3.572,4)
    for j in (-1,0,1):
        x=j*11.794
        # Wide purlins and a glazed east-facing clerestory above each bay.
        a=x-5.903;v=x+5.903
        for y in (-.73,depth+.796):
            g.face(1,PORPHYRY,[(a,y,4.597),(v,y,4.597),(v,y,6.237),(a,y,4.748)],normal=(0,1 if y>0 else -1,0))
            f.beam(9,GREEN,(a,y,4.638),(v,y,6.226),.254,.208,(0,1,0))
            box(f,20,ASH,x,y,4.535,11.827,.189,.294)
        p=[(a,-.774,4.704),(v,-.774,6.288),(v,depth+.774,6.288),(a,depth+.774,4.704)]
        g.face(55,AQUA,p,normal=(0,0,1))
        g.face(20,CREAM,[np.array(e)-[0,0,.077] for e in p[::-1]],normal=(0,0,-1))
        for k in range(24):
            y=-.713+k*(depth+1.425)/23
            b.beam(9,IRON,(a,y,4.728),(v,y,6.302),.046,.043,(0,1,0))
        cap(g,19,GLASS,v,depth*.5,4.604,.041,depth+1.525,1.632)
        for z in (4.59,5.837,6.241):box(f,9,GREEN,v,depth*.5,z,.164,depth+1.535,.145)
        for y in np.linspace(-.711,depth+.711,17):cap(f,9,IRON,v, y,4.579,.112,.092,1.692)
        for y in np.linspace(.221,depth-.221,5):
            box(f,9,GREEN,x,y,4.308,11.817,.154,.166)
            f.beam(9,GREEN,(a,y,4.598),(v,y,6.139),.148,.139,(0,1,0))
            for k in range(10):
                u=a+k*1.181;t=u+1.175
                if k%2:t,u=u,t
                b.beam(9,GREEN,(u,y,4.308),(t,y,4.6+(t-a)*.13),.067,.078,(0,1,0))
        for k in (-1,1):
            for y in (2.8,6.711,10.571,14.431,18.291,21.997):
                box(f,9,GREEN,x+k*2.302,y,4.289,3.111,.195,.128)
                box(f,67,LAMP,x+k*2.302,y,4.197,3.,.163,.082)
    for x in (-17.71,-5.89,5.89,17.71):
        for y in np.linspace(.221,depth-.221,5):
            cap(g,0,STONE,x,y,.037,.452,.451,.666)
            cap(g,20,GREEN,x,y,.699,.306,.314,3.944)
            box(f,9,IRON,x,y,.731,.51,.486,.081)
            for a in (-1,1):
                b.beam(9,GREEN,(x,y,3.221),(x+a*1.32,y,4.33),.081,.104,(0,1,0))
    for a in (-1,1):
        for y in (0.,depth):
            cap(g,1,PORPHYRY,a*11.294,y,.04,12.796,.244,1.02)
            box(b,20,BRUSH,a*11.294,y,1.071,12.975,.293,.085)
            for j in range(13):
                t=a*(5.18+j*1.013)
                cap(f,20,GREEN,t,y,1.056,.066,.117,3.358)
            cap(f,19,GLASS,a*11.295,y,1.06,12.766,.039,3.356)
        for y in (4.118,depth-4.118):
            cap(g,1,PORPHYRY,a*17.697,y,.04,.214,8.138,1.254)
            for j in range(8):cap(f,9,GREEN,a*17.697,y-3.461+j,1.287,.094,.087,3.161)
            box(f,19,GLASS,a*17.715,y,2.81,.043,8.071,3.112)
        drain(f,a*17.611,-.39,0,4.547,-1)
        box(f,9,GREEN,a*4.12,-.867,4.324,.363,1.025,.297)
    box(f,9,GREEN,0,-1.234,4.126,8.738,.359,1.31)
    named(s.sub(0,-1.47,4.135),'榕 市 农 贸 市 场',8.361,1.162,'#19463d',second='RONGSHI   •   FRESH MARKET    05:00 – 20:00')
    for y in (0.,depth):named(s.sub(0,y,2.92,pi),'出口    /    EXIT',2.114,.337,'#215448',style='plain')
    s.put(g,solid=True);s.put(f,1);s.put(b,3)
    for x in (-12.274,-3.141,3.141,12.274):
        for y in (5.991,17.374):
            grate(s.sub(x,y,.052))
    sellers=('王姐果业','老何蔬菜','北湾农场','小陈果蔬','田家瓜园','春荣菜铺','西岭生鲜','阿明瓜果',
             '桥西蔬菜','黎家菜园','鑫旺果行','南埠鲜果','双溪果园','四季农场','老杨蔬果','云山鲜蔬')
    for j,(y,turn) in enumerate(((3.621,0.),(8.378,pi),(15.041,0.),(19.797,pi))):
        for i,x in enumerate((-13.92,-8.712,8.712,13.92)):
            table(s.sub(x,y,.048,turn),j*4+i,sellers[j*4+i])
    for j,x in enumerate((-11.194,-7.193,9.576,13.41)):
        q=s.sub(x,depth+.756,.019)
        for k in range(1+(j*7)%4):
            cr=Mesh();crate(cr,k%3);q.sub(0,0,k*.208,k*.059).put(cr,3)
    p=s.scene
    p.destination('榕市农贸市场',s,0.,-1.727,.133)
    visitors.customers(s)

def bridge_sign(s):
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        x=a*4.017
        cap(g,0,STONE,x,0,0,.712,.748,.748)
        cap(g,1,PORPHYRY,x,0,.748,.551,.491,4.136)
        cap(g,0,CREAM,x,0,4.859,.893,.856,.284)
        for z in (.603,3.577,4.742):box(b,0,STONE,x,0,z,.687,.63,.135)
        box(b,9,IRON,x,0,5.425,.158,.16,.682)
        box(b,66,LAMP,x,0,5.908,.376,.377,.61)
        tube(b,9,IRON,(x,0,6.211),(x,0,6.426),.377,8,.089)
        for y in (-.521,.521):
            g.beam(9,BOTTLE,(x,y,3.2),(x*.747,y,4.077),.152,.133)
            box(g,9,BOTTLE,0,y,4.211,9.89,.147,.296)
            box(g,4,TEAK,0,y,4.887,9.93,.163,.164)
        pendant(s.sub(a*2.94,-.398,3.491),0,.731)
    for x in np.arange(-4.944,5.092,.314):
        box(b,4,TEAK,x,0,4.992,.093,1.927,.113)
    named(s.sub(0,0,4.519),'榕 市 步 行 街',5.165,.878,'#6f211e','#f7d389',back=True)
    s.put(g,solid=True);s.put(b,1)

def arcade(p):
    # Keep the current M1 platform, 33 mm above the adjoining pedestrian way.
    s=Local(p,(1814,253,5.007),0.)
    terrace(s,-46.,55.,-26.7,28.9,fade=6.36,drop=.194)
    g,b=Mesh(),Mesh()
    cap(g,7,(.455,.395,.319),4.5,1.091,-1.071,101.7,56.268,1.071)
    footprint(s,4.5,1.091,102.351,57.11,4,0,1)
    footprint(s,32.,-13.,11.,10.,4,1,1)
    cap(g,52,(.609,.54,.445),-13.94,-.63,-.087,64.69,5.731,.098)
    for a in (-1,1):
        x=-14.11
        for y in (3.049,3.265,6.184):
            box(b,0,STONE,x,a*y-.63,.01,64.078,.134,.014)
        for u in np.arange(-45.66,18.,2.968):
            box(b,0,CURB,u,3.782*a-.63,.011,.72,.624,.011)
            box(b,5,ASH,u,3.782*a-.63,.018,.432,.351,.009)
    s.put(g,solid=True);s.put(b,1)
    # Inclined side streets stop clear of the walls of the existing town.
    grade_strip(s.sub(-46.194,3.455,0.,pi/2),28.438,6.517,7,CURB,ramp=.134)
    grade_strip(s.sub(36.83,29.121),33.406,5.561,7,CURB,ramp=.31)
    grade_strip(s.sub(55.26,-2.263,0.,-pi/2),27.654,5.061,7,CURB,ramp=.297)
    for k,(y,turn) in enumerate(((-10.412,pi),(10.081,0.))):
        bounds=[-43.336,-33.309,-23.796,-13.745,-3.516,6.421,16.392]
        for j,(l,r) in enumerate(zip(bounds,bounds[1:])):
            q=s.sub((l+r)*.5,y,.036,turn)
            shophouse(q,r-l-.066,j+k*6)
            if j%3==1:binbox(q.sub(.669,-3.343,.011),False,BOTTLE)
        for i,u in enumerate((-38.53,-28.67,-18.96,-9.02,1.24,11.7)):
            a=1 if k else -1
            if (i+k)%3!=1:
                plantbed(s.sub(u,a*5.711,.022),3.72,7.316+sin(i+4*k),2*k+i)
                bench(s.sub(u,a*4.433,.026,turn))
            else:
                lamp(s.sub(u-1.414,a*5.742,.02),0,1.117)
                kiosk(s.sub(u+1.634,a*5.711,.021,turn),'榕市日报',RED)
            grate(s.sub(u+2.22,a*6.04,.022))
    bridge_sign(s.sub(-44.111,-.567,.014,-pi*.5))
    for k,x in enumerate((-33.532,-15.387,4.62,14.663)):
        b=Mesh()
        def wire(y):return (x+.062*y,y,5.324+.018*y*y)
        n=np.linspace(-8.364,8.191,15)
        for i,(a,v) in enumerate(zip(n,n[1:])):
            b.beam(9,BLACK,wire(a),wire(v),.022,.02,(1,0,0))
            if 0<i<13 and i%2:pendant(s.sub(*wire(a)).sub(0,0,-.581),k%2,.601)
        s.put(b,1)
    market(s.sub(35.44,1.591,.023))
    for i in (-1,1):
        for x in (18.44,41.683):plantbed(s.sub(x,-5.861+i*3.041,.02),3.821,6.83,i+2)
    for u in (19.33,24.331,39.704,45.12):lamp(s.sub(u,-1.68,.013),0,1.24)
    p.destination('榕市骑楼',s,-24.11,-1.003,.071)
    p.destination('榕市步行街西口',s,-43.109,-.541,.071)
    visitors.arcade_street(s)

