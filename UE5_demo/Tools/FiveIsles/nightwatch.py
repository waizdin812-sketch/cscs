"""Outdoor instruments and field stations on the two northern coasts."""
from forecourts import *
from uplands import skistand,clinker,stretcher,rail_run,rail_truck,paddles

def ring(a,m,c,at,r,w,n=32,alpha=.0,axis=None,angle=2*pi):
    a.lathe(m,c,at,[(r-.5*w,-.48*w),(r+.5*w,-.48*w),(r+.5*w,.48*w),(r-.5*w,.48*w),
                    (r-.5*w,-.48*w)],n,angle,alpha,orient=axis)

def refractor(q,x,y,yaw,style=0,scale=1.):
    # Pier-mounted, with finder and counterweight on opposite sides of
    # the axle. Lens hoods follow the true elevation of each instrument.
    def instrument():
        a=Shape()
        c=(CREAM,POST,TEAL,OCHRE)[style]
        th=(.728,.25,.456,1.119)[style]
        a.drum(81,SLATE,.0,.0,.0,.521,.158,16)
        a.drum(91,CHAR,.0,.0,.151,.332,.183,14,top=.225)
        a.drum(92,POST,.0,.0,.324,.216,1.273,14,top=.129)
        for h in (1.327,1.396,1.417,1.48):
            a.drum(-91,BRONZE,.0,.0,h,.167,.029,16)
        a.drum(91,DARK,.0,.0,1.522,.241,.147,14)
        a.lathe(91,ZINC,(.0,.0,1.579),[(.242,.0),(.265,.0),(.258,.049),(.228,.053)],16)
        for side in (-1.,1.):
            a.strut(91,SHINGLE,(side*.182,.0,1.584),(side*.295,.056,2.069),.142,.107)
            a.pole(91,BRONZE,(side*.192,.056,2.069),(side*.437,.056,2.069),.114,n=12)
            if side<0:
                a.pole(91,ZINC,(-.323,.056,2.069),(-.656,.056,2.069),.046,n=10)
                a.pole(91,CHAR,(-.603,.056,2.069),(-.777,.056,2.069),.199,n=12)
        center=np.array([.0,.056,2.069])
        u=np.array([.0,cos(th),sin(th)])
        v=np.array([.0,-sin(th),cos(th)])
        def tube(l,d,r,col,m=92,delta=.0,top=None):
            p=center+v*delta
            a.pole(m,col,p+l*u,p+(l+d)*u,r,top,n=15)
        tube(-.939,1.933,.189,c)
        for h in (-.871,-.324,.327,.912):tube(h,.093,.207,DARK,91)
        tube(.956,.426,.225,SHINGLE,91)
        tube(1.379,.016,.199,GLAZE,111)
        tube(1.382,.009,.143,DENIM)
        tube(-1.222,.303,.078,BRONZE,90,top=.178)
        tube(-1.368,.197,.066,BLACK,91)
        tube(-1.375,.017,.049,GLAZE,111)
        tube(-.937,.894,.049,DARK,91,.307)
        for f in (-.659,-.31):
            a.strut(-91,BRASS,center+f*u+.164*v,center+f*u+.32*v,.078,.064)
        for j in range(6):
            t=j*pi/3
            a.drum(-91,ZINC,.397*cos(t),.397*sin(t),.148,.036,.052,6)
        return a
    solid(q,('refract',style),instrument,x,y,.0,yaw,(scale,)*3)

def armillary(q,x,y,scale=1.):
    def make():
        a=Shape()
        for i in range(3):a.drum(81,(SLATE,STONE,MIST)[i],.0,.0,.212*i,2.233-.498*i,.224,28)
        a.lathe(81,SLATE,(.0,.0,.562),[(1.14,.0),(1.13,.284),(.695,.37),(.553,1.256),
                            (.821,1.427),(.774,1.509),(.003,1.509)],18)
        a.drum(90,BRASS,.0,.0,1.676,.687,.083,20)
        vertical=((1.,0.,.0),(.0,.0,1.),(.0,-1.,.0))
        north=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
        center=np.array([.0,.0,4.493])
        a.globe(90,BRASS,center,.47,n=18,rows=10)
        for r,c,w,angle in ((2.576,BRONZE,.147,vertical),(2.47,BRASS,.132,north),(1.844,COPPER,.129,None)):
            ring(a,90,c,center,r,w,48,axis=angle)
        for i in range(3):
            u=(i+1)*.529
            tilted=((cos(u),.0,sin(u)),(.0,1.,.0),(-sin(u),.0,cos(u)))
            ring(a,90,BRASS if i%2==0 else COPPER,center,2.301-i*.337,.091,44,axis=tilted)
        a.pole(90,BRONZE,center+(-2.09,.0,-1.937),center+(2.09,.0,1.937),.074,n=12)
        a.globe(-90,BRASS,center+(2.046,.0,1.886),.131,n=10)
        for j in range(24):
            t=j*pi/12
            a.strut(90,BRASS,center+(1.731*cos(t),1.731*sin(t),.0),center+(2.097*cos(t),2.097*sin(t),.0),.042,.119)
        return a
    solid(q,'equatorial',make,x,y,.0,.0,(scale,)*3,reuse=True)

def star_walk(q,site,n,number):
    floor_patch(q,.0,12.994,18.919,25.988,81,SLATE)
    for s in (-1.,1.):
        floor_patch(q,12.167*s,15.857,5.415,17.827,81,STONE)
        for i in range(3):
            refractor(q,s*11.58,9.872+i*5.961,-s*(1.76+.412*i),int(i+(s>0)),1.09)
        for j in range(2):thicket(q,n,s*(10.72+3.983*j),3.239,1.868,'Heath',4)
        for j in range(2):sit(q,s*7.483,12.471+j*4.769,-s*pi*.5,2)
    armillary(q,.0,14.487)
    def dial():
        a=Shape()
        for r,colour in ((3.23,BRASS),(4.432,COPPER),(5.38,BRASS),(5.856,COPPER)):
            ring(a,-90,colour,(.0,.0,.031),r,.032,64)
        for j in range(60):
            t=j*pi/30
            d=.468 if j%5 else 1.39
            a.strut(-90,BRASS if j%5 else WHITE,((5.811-d)*cos(t),(5.811-d)*sin(t),.039),
                    (5.811*cos(t),5.811*sin(t),.039),.043 if j%5 else .127,.012)
        return a
    solid(q,'sky_clock',dial,.0,14.487)
    for j in range(4):
        for s in (-1.,1.):
            # Low amber fixtures keep the viewing platforms dark.
            u=s*(5.428+.166*(j%2))
            y=3.912+6.733*j
            a=Shape()
            a.drum(81,STONE,.0,.0,.0,.364,.492,12)
            a.drum(-110,COPPER,.0,.0,.491,.226,.102,12)
            a.drum(91,POST,.0,.0,.576,.322,.069,12)
            q.put(a,u,y)
    notice(q,number,'星图路观测坪','赤道环 · 小口径镜列',-3.714,1.803,.118,2)
    route(q,'stars',[(0.,0.),(.0,8.746),(-3.11,11.296),(-4.25,14.525),(-3.,17.618),
                              (.0,18.735),(3.096,17.517),(4.24,14.5),(3.052,11.755),(.0,8.746)])
    route(q,'pier',[(.0,5.351),(6.863,6.219),(9.843,8.296),(9.83,18.711),(13.92,18.721),
                             (13.945,23.567),(9.029,22.326),(3.684,22.219),(.0,23.224)])
    yard_shots(q,site,'stars',(-4.71,9.411,52.,17.),(9.622,13.515,38.,9.),16.55)
    q.shot('twilight21',2.41,7.62,.032,106.,12.,hour=19.71)


def wind_indicator(q,x,y,style=0,h=6.32,yaw=.0):
    def build():
        a=Shape()
        a.drum(81,MORTAR,.0,.0,-.071,.548,.387,12)
        a.drum(91,CHAR,.0,.0,.26,.216,.49,12,top=.144)
        a.drum(91,ZINC,.0,.0,.691,.111,h-.613,10,top=.061)
        a.drum(91,DARK,.0,.0,h-.23,.152,.311,10)
        a.pole(91,SHINGLE,(.0,.0,h),(1.285,.0,h+.201),.053,n=8)
        side=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
        ring(a,91,BRONZE,(1.256,.0,h-.254),.435,.043,18,axis=side)
        for s in (-1,1):
            a.pole(-91,WIRE,(.0,.0,h-.195),(1.256,.39*s,h-.428),.019,n=6)
        colour=(SAFETY,RIVER,OCHRE,SHED_RED)[style]
        for i in range(7):
            x0=1.273+.437*i;x1=x0+.441
            z0=h-.256-.054*i-.017*i*i;z1=h-.256-.054*(i+1)-.017*(i+1)**2
            r=.421-i*.035
            c=colour if i%2==0 else WHITE
            a.pole(-96,c,(x0,.049*sin(i*.826),z0),(x1,.049*sin((i+1)*.826),z1),r,r-.033,n=12,cap=False)
        a.globe(-110,SAFETY,(.0,.0,h+.164),.136,n=8)
        return a
    solid(q,('windbag',style,h),build,x,y,.0,yaw,reuse=True)

def fence_line(q,x,y,length,yaw=.0,style=0):
    # Snow barriers have a wind gap below the slats to prevent burial.
    # In summer the red caps and offset struts remain visible in silhouette.
    def barrier():
        a=Shape()
        n=round(length/2.821)
        for i in range(n+1):
            u=length*(i/n-.5)
            a.block(81,STONE,u,.0,.147,.398,.444,.36)
            a.strut(87,NUT,(u,.0,.18),(u,.248,2.449),.174,.171)
            a.strut(87,CEDAR,(u,.234,1.991),(u,1.347,.012),.122,.146)
            a.block(-91,SAFETY,u,.24,2.483,.21,.211,.093)
        for i in range(9):
            c=(CEDAR,ASH,SHED_RED)[style]
            a.block(88,tone(c,.84+.085*(i%3)),.0,-.123+.025*i,.371+.237*i,length+.122,.078,.132)
        return a
    solid(q,('snow_fence',length,style),barrier,x,y,.0,yaw)

def shelter_tent(q,x,y,yaw,style=0,scale=1.):
    # Open both ends of a low arched shelter. Arcs terminate in proper
    # fastening plates. Use wider outer battens to show the curved section.
    def canopy():
        a=Shape()
        c=(OCHRE,POST,SAFETY,PINE)[style]
        for i in range(14):
            def arc(j,r,v):
                return (r*cos(pi*j/14),v,.039+(r+.426)*sin(pi*j/14))
            u=arc(i,2.488,.0)
            v=arc(i+1,2.488,.0)
            a.strut(96,c if i not in (4,9) else WHITE,u,v,5.448,.055,up=(u[0]+v[0],.0,u[2]+v[2]))
            for j in range(5):
                y=(j-2)*1.353
                a.strut(91,CHAR,arc(i,2.527,y),arc(i+1,2.527,y),.09,.099)
        for s in (-1,1):
            for j in range(5):a.block(91,ZINC,s*2.511,(j-2)*1.353,.066,.324,.248,.164)
            for j in (-1,1):
                a.strut(91,ZINC,(2.049*s,2.69*j,1.797),(2.674*s,2.96*j,.013),.033)
                a.drum(91,BRONZE,2.674*s,2.96*j,.0,.059,.164,8)
        a.block(91,CHAR,.0,.0,2.756,.078,5.408,.091)
        a.block(91,DARK,.0,.0,2.67,1.187,.192,.138)
        a.block(-110,LAMP,.0,.0,2.574,1.052,.146,.08)
        return a
    solid(q,('storm_tent',style),canopy,x,y,.0,yaw,(scale,)*3,reuse=True)

def snow_range(q,site,n,number):
    # Leave the snow undisturbed between the two work trails. The interval
    # between wind screens remains well above a full capsule width.
    spur(q,22.847,3.63,88,CEDAR)
    floor_patch(q,-7.735,9.89,11.842,6.292,88,ASH)
    floor_patch(q,8.846,16.619,14.062,6.673,88,ASH)
    shelter_tent(q,-9.98,9.942,pi*.5,2)
    shelter_tent(q,11.791,16.613,-pi*.5,0)
    skistand(q,11.81,18.087,number=7,dry=True)
    stretcher(q,-10.,11.143,.0,1)
    sit(q,-9.862,8.617,pi,dry=True)
    sit(q,11.893,15.102,pi,dry=True)
    wind_indicator(q,5.766,4.569)
    for j in range(3):
        fence_line(q,-11.886+j*9.646,23.738-j*.482,7.21,-.109,j)
        for s in (-1.,1.):
            x=s*2.318
            y=4.607+j*7.696
            a=Shape()
            a.drum(91,POST,.0,.0,.0,.043,2.751,8)
            for i in range(12):
                a.drum(91,SAFETY if i%2 else WHITE,.0,.0,.321+.197*i,.049,.191,8)
            a.block(-91,CHAR,.0,.0,2.681,.294,.071,.189)
            a.block(-110,OCHRE,.0,-.041,2.68,.221,.026,.131)
            q.put(a,x,y)
    for j in range(2):
        fence_line(q,10.328+j*3.967,7.+.163*j,6.788,-pi*.5,j)
        fence_line(q,-8.329-j*4.735,17.555,5.971,pi*.5,2-j)
    notice(q,number,'风口测雪场','阅雪尺 · 防风障 · 暖棚',-4.737,2.02,.145)
    route(q,'blizzard',[(0.,0.),(0.,9.897),(-11.94,9.89),(.0,9.89),(.0,16.62),(13.82,16.58)])
    route(q,'drift',[(0.,16.62),(0.,21.093),(-5.822,21.078),(-5.582,14.041),(-3.987,11.533)])
    yard_shots(q,site,'range',(-4.027,7.831,151.,-7.),(2.426,16.422,1.,-4.),14.239)
    q.shot('poles22',-2.033,2.773,.051,31.,8.,hour=12.36)


def signal_mast(q,x,y,yaw=.0,height=12.067):
    def make():
        a=Shape()
        a.drum(81,STONE,.0,.0,-.049,.756,.471,14)
        a.drum(91,POST,.0,.0,.418,.298,1.386,12,top=.222)
        a.drum(92,WHITE,.0,.0,1.706,.194,height-1.622,12,top=.108)
        a.globe(91,BRASS,(.0,.0,height+.167),.136)
        for z,w in ((height-.746,4.491),(height-3.042,8.421)):
            a.pole(91,POST,(-w*.5,.0,z),(w*.5,.0,z),.081,n=8)
            for s in (-1.,1.):
                a.pole(91,ZINC,(s*w*.497,.0,z),(.0,.0,height),.015,n=5)
                a.strut(91,POST,(s*w*.224,.0,z),(s*.09,.0,z-1.083),.067)
        for j in range(6):
            u=(j-2.5)*1.481
            top=height-3.07
            a.pole(91,ZINC,(u,.0,top),(u,.0,1.083),.014,n=5)
            a.drum(81,SLATE,u,.0,-.031,.108,1.157,9)
            for i in range(3+(j+1)%2):
                z=top-.291-i*1.241
                for h in range(4):
                    for v in range(2):
                        def f(it,s):
                            return (u+.229*it,.158*sin(1.753*it+.973*j)*it*.25,z-.357*s-.016*it*it)
                        pts=[f(h,v),f(h+1,v),f(h+1,v+1),f(h,v+1)]
                        col=((IVY,WHITE),(POST,WHITE),(OCHRE,CHAR),(SHED_RED,WHITE),(SAFETY,TEAL))[(i+j*3)%5]
                        which=((v+h//2)%2,h//2,v,(h in (1,2)))[(i+j)%4]
                        a.face(-96,col[which],pts)
                        a.face(-96,col[which],pts[::-1])
        for s in (-1.,1.):
            for v in (-1.,1.):
                a.pole(91,WIRE,(.0,.0,height-1.724),(3.962*s,2.928*v,.249),.021,n=6)
                a.drum(81,SLATE,3.962*s,2.928*v,-.039,.294,.383,8)
        return a
    solid(q,('day_marks',height),make,x,y,.0,yaw,reuse=True)

def cape(q,site,n,number):
    spur(q,24.272,4.487,81,STONE)
    floor_patch(q,7.654,12.514,10.821,12.867,81,STONE)
    floor_patch(q,-8.681,18.163,12.876,8.474,88,ASH)
    signal_mast(q,7.503,12.367,.116)
    for j in range(3):
        refractor(q,-5.11-3.902*j,20.345,-.21+j*.26,1,.791)
        sit(q,-5.331-3.867*j,15.578,pi,0)
    for j in range(2):
        fence_line(q,-10.252,6.388+3.098*j,9.53,-.46-.108*j,2-j)
        thicket(q,n,13.151,3.818+18.57*j,2.536,'Pine')
    bollards(q,3.832,5.957,4,2.512,style=3)
    notice(q,number,'暮角引航旗场','昼标 · 潮口望远台',-4.216,2.089,.414)
    route(q,'signal',[(0.,0.),(0.,7.2),(1.928,7.122),(1.86,16.812),(1.943,17.878),(-14.,17.827)])
    route(q,'mooring',[(1.896,17.84),(12.947,17.981),(12.647,7.246),(2.088,7.35)])
    yard_shots(q,site,'mast',(-1.475,4.231,43.,23.),(-8.418,14.473,67.,-4.),16.817)

def alternator(q,x,y,yaw,variant=0):
    # Section of a salvaged generator on its original cast bed.
    def engine():
        a=Shape()
        c=(PINE,SHED_RED,POST)[variant]
        a.block(81,STONE,.0,.0,.243,4.859,3.072,.526)
        for s in (-1.,1.):
            a.block(91,SHINGLE,.0,s*.979,.564,4.677,.339,.193)
            for j in range(7):a.drum(-91,ZINC,(j-3)*.679,s*.981,.651,.077,.081,6)
            a.block(92,c,2.024*s,.0,1.03,.392,1.964,.841)
            a.strut(92,c,(s*2.022,-.794,1.228),(s*2.022,-.058,1.972),.257,.173)
            a.strut(92,c,(s*2.022,.794,1.228),(s*2.022,.058,1.972),.257,.173)
        z=1.908
        side=((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))
        a.pole(91,ZINC,(-2.51,.0,z),(2.51,.0,z),.242,n=18)
        a.pole(92,c,(-1.646,.0,z),(.237,.0,z),1.283,n=28)
        for j in range(10):ring(a,91,SHINGLE,(-1.613+j*.204,.0,z),1.297,.058,28,axis=side)
        for i in range(18):
            t=2*pi*i/18
            u=cos(t);v=sin(t)
            a.pole(90,BRONZE,(.274,u*.979,z+v*.979),(1.292,u*.979,z+v*.979),.129,n=8)
            a.pole(91,ZINC,(1.333,u*1.067,z+v*1.067),(1.683,u*1.067,z+v*1.067),.044,n=7)
        ring(a,91,CHAR,(1.499,.0,z),1.053,.249,26,axis=side)
        for j in range(4):
            u=.983*cos(j*pi/4);v=.983*sin(j*pi/4)
            a.strut(91,CHAR,(1.497,-u,z-v),(1.497,u,z+v),.141,.194)
        for s in (-1.,1.):
            a.pole(91,c,(s*1.87,.0,z),(s*2.216,.0,z),.394,n=14)
        return a
    solid(q,('field_coils',variant),engine,x,y,.0,yaw,reuse=True)

def relay(q,x,y,yaw=.0):
    def build():
        a=Shape()
        a.block(81,STONE,.0,.0,.19,3.218,2.811,.411)
        a.block(92,TEAL,.0,.0,1.693,2.287,1.773,2.584)
        for s in (-1.,1.):
            for i in range(15):
                xx=(i-7)*.141
                a.block(91,SHINGLE,xx,s*1.037,1.726,.073,.323,2.063)
            for z in (.716,2.679):a.block(91,POST,.0,1.17*s,z,2.227,.166,.135)
        for j in range(3):
            x=(j-1)*.722
            a.drum(91,BRONZE,x,.0,2.956,.089,1.313,10)
            for z in range(8):
                a.drum(89,CREAM,x,.0,3.103+z*.127,.204,.076,10,top=.108)
            a.pole(-91,CHAR,(x,.0,4.243),(x,.0,6.417),.029)
        for s in (-1.,1.):
            a.block(91,POST,1.443*s,.0,3.221,.133,.153,6.365)
            a.strut(91,ZINC,(1.443*s,.0,5.423),(s*.433,.0,6.394),.08)
        a.block(91,POST,.0,.0,6.409,3.926,.162,.147)
        return a
    solid(q,'oil_relay',build,x,y,.0,yaw,reuse=True)

def switchyard(q,site,n,number):
    floor_patch(q,1.65,12.843,24.156,25.686,81,SLATE)
    floor_patch(q,-13.102,15.793,5.347,15.364,86,BLOCK)
    for i in range(3):
        alternator(q,7.438,6.133+6.851*i,.178*i,i)
        relay(q,-6.064,10.838+5.791*i,pi*.5)
    a=Shape()
    a.baluster(91,POST,(-2.826,7.922,.033),(-2.826,24.167,.033),1.2,1.749)
    for i in range(3):
        for j in range(2):
            v=10.84+j*5.785
            for h in (.0,5.789):
                a.pole(-91,CHAR,(-6.064,v+h+(i-1)*.723,6.412),(-6.064,v+2.894+(i-1)*.723,5.942),.026,n=6)
    q.put(a)
    # Old fuel siding to the west. Only the physical exhibits are fenced.
    rail_run(q,-13.197,15.79,15.373)
    rail_truck(q,-13.197,14.73,2)
    for j in range(2):sit(q,12.386,8.522+j*8.413,-pi*.5,2)
    for j in range(2):outside_light(q,2.349,6.51+12.122*j)
    thicket(q,n,-13.183,3.978,2.496,'Larch',11)
    notice(q,number,'石砧老电厂机组','电枢 · 散热片 · 运煤车',-4.117,2.03,.243,2)
    route(q,'relay',[(.0,.0),(.0,23.689),(10.631,23.247),(11.285,10.442),(3.684,9.608),(3.544,3.599),(-2.211,3.493)])
    route(q,'coal',[(.0,5.22),(-9.541,6.732),(-9.332,20.971),(-11.03,21.327)])
    yard_shots(q,site,'coil',(2.965,2.122,51.,3.),(.968,10.5,167.,9.),13.893)


def basin(q,x,y,yaw=.0,rounds=24,diam=4.2,deep=1.127):
    def make():
        a=Shape()
        r=diam*.5
        a.drum(81,STONE,.0,.0,.0,r,.199,rounds)
        a.lathe(81,BLOCK,(.0,.0,.0),[(r,.131),(r,deep),(r-.19,deep),(r-.21,.18)],rounds)
        a.lathe(89,MIST,(.0,.0,deep),[(r+.031,-.087),(r+.038,.037),(r-.231,.037),(r-.227,-.074)],rounds)
        a.drum(-108,RIVER,.0,.0,deep-.273,r-.196,.114,rounds)
        a.drum(91,SHINGLE,r+.203,.0,.021,.107,deep+.328)
        a.pole(91,POST,(r+.199,.0,deep+.349),(r-.679,.0,deep+.349),.081)
        a.drum(91,SHINGLE,r-.679,.0,deep+.132,.084,.238,10)
        a.drum(91,ZINC,r-.679,.0,deep+.114,.106,.071,10)
        return a
    solid(q,('pond',rounds,diam,deep),make,x,y,.0,yaw)

def shelter_coast(q,site,n,number):
    # Seawater assessment pools with service gaps on all sides. No
    # stranded animals are baked into the empty treatment cradles.
    floor_patch(q,.0,12.982,26.536,25.964,81,STONE)
    for j in range(3):basin(q,6.391,5.608+7.154*j,.347*j,24,4.712 if j%2 else 5.71,1.119)
    shelter_tent(q,-6.842,19.563,pi*.5,3)
    stretcher(q,-6.589,20.78,.0,2)
    sit(q,-6.591,18.112,pi,dry=True)
    clinker(q,-9.928,9.681,.024,.18,1)
    paddles(q,-5.337,9.244,-pi*.5)
    for i in range(3):
        barrel(q,-6.113+i*.826,14.913,3+i,z=.028)
        drainage(q,2.45,5.933+7.114*i,pi*.5)
    for j in range(2):
        thicket(q,n,-15.274,4.416+14.581*j,1.583,'Pine')
        thicket(q,n,15.413,4.916+14.581*j,1.812,'Birch')
        sit(q,11.896,9.162+7.21*j,-pi*.5,0)
    notice(q,number,'海貂湾救护院','海水池 · 转运舟 · 检查棚',-4.033,2.711,.23,0)
    outside_light(q,-2.847,9.631,0)
    outside_light(q,11.91,21.543,0)
    route(q,'pools',[(0.,0.),(0.,9.249),(10.855,9.188),(10.754,16.283),(1.31,16.239),
                       (.719,19.58),(-11.312,19.506),(-12.092,13.47),(-6.723,12.581),(.0,12.937)])
    yard_shots(q,site,'pond',(.456,4.771,19.,-9.),(-2.228,13.69,145.,-6.),9.857)

def humidity(q,x,y,yaw=.0):
    def instrument():
        a=Shape()
        for s in (-1.,1.):
            for v in (-1.,1.):
                a.block(87,MIST,s*.649,v*.45,.818,.112,.113,1.687)
                a.block(81,MORTAR,s*.649,v*.45,.073,.187,.191,.182)
                a.block(87,CREAM,s*.733,v*.493,1.78,.129,.126,.896)
            a.strut(87,MIST,(s*.648,-.431,.351),(-s*.648,-.431,1.272),.061,.06)
            a.block(88,WHITE,.0,.0,1.817+.46*s,1.711,1.269,.126)
            for i in range(8):
                a.block(87,CREAM,.0,.538*s,1.467+i*.101,1.428,.201,.049)
                a.block(87,MIST,.754*s,.0,1.467+i*.101,.193,.873,.049)
        a.block(87,MIST,.0,.0,2.411,1.909,1.452,.107)
        a.drum(-91,CHAR,.163,-.664,1.83,.028,.266)
        return a
    solid(q,'screened_grid',instrument,x,y,.0,yaw)

def anemometer(q,x,y,height=5.984):
    def build():
        a=Shape()
        a.drum(81,STONE,.0,.0,.0,.524,.274)
        a.drum(91,POST,.0,.0,.191,.137,height-.198,10,top=.05)
        for i in range(3):
            t=i*2*pi/3
            xx=cos(t);yy=sin(t)
            a.pole(91,ZINC,(.0,.0,height-.793),(2.398*xx,2.398*yy,.147),.015,n=5)
            a.drum(81,STONE,2.398*xx,2.398*yy,-.079,.136,.293,8)
            a.pole(91,WHITE,(.0,.0,height),(.663*xx,.663*yy,height),.031,n=8)
            a.lathe(91,OCHRE,(.643*xx,.643*yy,height),
                [(.001,-.194),(.13,-.142),(.185,-.07),(.217,.0),(.189,.0),(.146,-.062),(.091,-.126),(.003,-.153)],
                12,orient=((xx,yy,.0),(.0,.0,1.),(yy,-xx,.0)))
        a.drum(91,DARK,.0,.0,height-.127,.111,.269,12)
        return a
    solid(q,('cups',height),build,x,y,reuse=True)

def observation(q,site,n,number):
    spur(q,23.719,3.442,81,STONE)
    floor_patch(q,-8.162,7.841,12.882,3.001,81,BLOCK)
    floor_patch(q,6.896,17.062,10.351,3.125,81,BLOCK)
    anemometer(q,10.142,7.838,10.671)
    wind_indicator(q,-13.653,18.873,1,h=8.29,yaw=-.28)
    for i in range(3):
        humidity(q,-4.917-i*4.314,11.784,.0)
        humidity(q,-4.917-i*4.314,4.487,pi)
        thicket(q,n,-4.13-i*4.242,21.54,1.948,'Heath',7)
    for i in range(2):
        fence_line(q,10.248,20.746+i*2.626,11.69,.076*i,1)
        anemometer(q,-5.917-i*4.319,16.319,4.28+i*.768)
    outside_light(q,-2.97,3.931,0)
    notice(q,number,'凫湾百叶箱场','雾滴采样 · 风向观测',3.943,2.017,-.123,2)
    route(q,'fog',[(0.,0.),(.0,7.788),(-13.742,7.841),(.0,7.824),(.0,17.162),(11.734,17.184)])
    yard_shots(q,site,'fog',(-3.244,6.827,135.,1.),(2.183,10.417,-20.,19.),7.411)

def aurora(q,site,n,number):
    spur(q,21.777,2.764,88,CEDAR)
    for i in range(3):
        side=-1 if i%2==0 else 1
        x=side*(9.084+i*.731)
        y=5.263+i*7.22
        floor_patch(q,x*.5+.691*side,y,abs(x)-1.382,2.651,88,ASH)
        floor_patch(q,x+side*2.964,y,5.928,6.243,88,ASH)
        shelter_tent(q,x+side*2.882,y,-pi*.5*side,(3,0,1)[i])
        sit(q,x+side*2.831,y+1.414,0.,0,dry=True)
        barrel(q,x+side*4.66,y-1.541,1,z=.024,dry=True)
        route(q,'camp'+str(i)+'_',[(0.,0.),(0.,y),(x+side*4.615,y)])
    for i in range(2):
        refractor(q,7.411+i*4.451,19.957,-.47+i*.713,3,.967)
        thicket(q,n,5.327+i*6.083,4.18,2.421,'Spruce',9)
        thicket(q,n,-6.62-i*6.018,12.282,2.552,'Larch',7)
    wind_indicator(q,4.5,9.873,3,h=4.677)
    fence_line(q,.0,23.509,29.631,.0,1)
    notice(q,number,'星塔极光野营坪','夜观 · 风障 · 避寒篷',-4.862,1.821,.206,0)
    route(q,'cold',[(0,12.281),(0,18.271),(6.,17.077),(12.141,17.322)])
    yard_shots(q,site,'polar',(1.968,10.841,13.,-2.),(-8.446,18.19,159.,-6.),17.08)
    q.shot('nightwatch64',-1.197,17.036,.013,36.,5.,hour=21.17)

