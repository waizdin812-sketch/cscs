"""Mingwan's shared dining and laundry rooms, arcade and public water garden."""
from publicworks import *
from marine import ring
IVORY=(.779,.776,.683)
SUNFLOWER=(.888,.492,.083)
FIR=(.043,.179,.164)
TURQUOISE=(.032,.273,.297)
ROSEWOOD=(.245,.083,.048)
BLADE=(.207,.236,.234)
MOCHA=(.317,.204,.119)

@lru_cache(maxsize=8)
def washer(k):
    # Front loader with an inset steel drum, rubber seal, glass blister and
    # real depth to its enclosure. Upper rows are heat pump dryers.
    d,g=Mesh(),Mesh()
    c=IVORY if k<3 else BRUSH
    shade=(TURQUOISE,NAVAL,STEELWORK,BLACK)[k%4]
    cap(g,68,BLACK,.0,.0,.0,1.075,1.064,.132)
    cap(g,69,c,.0,.0,.096,1.18,1.113,1.114)
    box(d,68,SLATE,.0,-.563,1.039,1.149,.037,.279)
    for j in (0,1):
        x=-.416+.197*j
        box(d,69,BRUSH,x,-.596,1.044,.18,.042,.189)
        box(d,8,BLACK,x,-.623,1.064,.12,.024,.027)
    box(d,68,BLACK,.31,-.597,1.081,.261,.024,.123)
    for j in range(3):
        x=.228+.067*j
        for off in (-1,1):box(d,67,LAMP,x+.011*off,-.616,1.08,.009,.008,.063)
        box(d,67,LAMP,x,-.616,1.067,.037,.008,.009)
    for j in range(5):box(d,69,(CORAL,GOLD,IVORY,AQUA,JADE)[j],.131+.074*j,-.617,.952,.047,.021,.027)
    tube(d,68,ZINC,(.0,-.551,.547),(.0,-.639,.547),.369,20)
    tube(d,8,BLACK,(.0,-.638,.547),(.0,-.65,.547),.319,20)
    ring(d,.0,-.651,.547,.352,.041,shade)
    for j in range(9):
        x=.127*cos(j*2.76)
        z=.469+.126*sin(j*1.809)
        tube(d,34,(IVORY,shade,MOCHA)[(k+j)%3],(x,-.661,z),(x+.082,-.685,z+.012),.077,7,.065)
    tube(d,70,GLASS,(.0,-.684,.547),(.0,-.726,.547),.296,16,.241)
    box(d,68,BRUSH,.376,-.663,.549,.121,.097,.212)
    for j in range(13):
        box(d,8,BLACK,-.489+.022*j,-.565,.176,.012,.014,.048)
    return g,d

@lru_cache(maxsize=6)
def basket(k):
    g=Mesh()
    cap(g,69,(IVORY,MOSS,SUNFLOWER)[k%3],.0,.0,.0,.706,.499,.308)
    for i in range(17):
        x=(i-8)*.037
        for a in (-1,1):
            box(g,8,SLATE,x,a*.251,.154,.017,.009,.184)
    c=(IVORY,(.463,.518,.623),(.613,.361,.266))
    for j in range(3):
        for i in range(3):
            x,y=.218*(i-1),.132*(j-1)
            tube(g,34,c[(k+j+i)%3],(x-.119,y,.312),(x+.104,y,.342),.079,7,.058)
    return g

def laundry(t):
    gardenbuilding(t,'明湾里  自助洗衣房','LAUNDROMAT    /    24 H',15.714,11.76,0,TURQUOISE,'#175654')
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        for j in range(6):
            for i in range(2):
                s=t.sub(a*6.931,2.139+j*1.271,i*1.234,-a*.5*pi)
                v,d=washer((j%3)+3*i)
                s.put(v,10,True);s.put(d,1)
                s.scene.stats['laundry_drums']+=1
            if j in (1,3,5):
                tube(b,68,STEELWORK,(a*7.543,2.147+j*1.271,2.461),(a*7.543,2.147+j*1.271,4.347),.113,7)
        footprint(t,6.931*a,5.316,1.571,7.737,0)
        x=a*2.327
        for y in (3.468,6.58):
            for side in (-1,1):cap(g,68,BRUSH,x+.422*side,y,.0,.067,.075,.926)
        cap(g,6,MOCHA,x,5.067,.884,1.029,3.633,.089)
        for j in range(5):
            y=3.727+j*.703
            if j%3==1:t.sub(x,y,.974,1.566+.211*sin(j)).put(basket(j+int(a)),1)
            elif j!=2:
                for i in range(1+(j+2)%4):
                    box(b,34,(IVORY,TEAL,LIMESTONE,STEELWORK)[(i+j)%4],x+.039*sin(i),y,.997+.07*i,.693,.476,.068)
        footprint(t,x,5.067,1.,3.687,0)
    lockers(t.sub(-4.22,11.246),9,1)
    bench(t.sub(3.76,10.968),2,1)
    bench(t.sub(1.28,10.968),2,0)
    named(t.sub(1.421,11.445,2.423),'洗 涤   ·   烘 干   ·   熨 烫',4.681,.527,'#264850',style='transit')
    for j in range(5):
        x=4.797+.391*j
        box(g,69,SLATE,x,1.553,1.03,.389,.89,2.031)
        for i in range(5):
            box(b,69,(CORAL,MOSS,LIMESTONE,SHELL)[(j+i)%4],x,1.091,.494+.292*i,.293,.094,.251)
    t.put(g,10,True);t.put(b,1)
    named(t.sub(5.593,1.054,2.211),'洗衣液',1.659,.331,'#184e61',style='plain')
    for x,y in ((5.633,3.518),(-5.587,7.67),(-1.278,4.436)):
        spot(t,x,y,.0 if x>0 else 180.,-1,.011,(7,22))
    sound(t,'Washday',-5.847,5.241,.904,17.,.341,4.,(0,24))
    sound(t,'Chiller',6.689,7.219,2.314,11.,.186,pitch=1.223)
    landmark(t,'明湾里洗衣房',.0,-1.829,-.017)
    measured_path(t,'launderette',[(.0,-3.542,-.047),(.0,.061,.039),(.0,8.592,.014),
                  (-4.432,8.846,.026),(-4.434,1.621,.023)],True)

@lru_cache(maxsize=5)
def table(k):
    g,d=Mesh(),Mesh()
    for x in (-.67,.67):
        for a in (-1,1):
            cap(g,68,BRUSH,x,.289*a,.0,.071,.071,.711)
            tube(d,68,BLADE,(x,.31*a,.248),(x,.876*a,.331),.038,6)
            tube(g,68,SLATE,(x,.814*a,.304),(x,.814*a,.461),.071,7)
    cap(g,6,BEIGE,.0,.0,.713,1.927,.926,.067)
    for a in (-1,1):
        cap(g,6,ROSEWOOD,.0,.814*a,.454,1.974,.372,.064)
        if (int(a)+k)%3:
            x=.357*a
            box(d,68,SLATE,x,.231*a,.791,.651,.388,.023)
            for j,c in enumerate((IVORY,GOLD,JADE)):
                y=.223*a
                u=x-.206+j*.207
                tube(d,22,IVORY,(u,y,.806),(u,y,.854),.064,9,.099)
                tube(d,59,c,(u,y,.851),(u,y,.869),.083,9,.066)
            for j in range(2):box(d,6,REDWOOD,x,.089*a+.022*j,.819,.251,.013,.014)
    shopfit.condiments(d,.0,.0,.783)
    return g,d

def canteen(t):
    gardenbuilding(t,'明湾里  公共食堂','NEIGHBOURHOOD CANTEEN',22.618,15.316,1,ROSEWOOD,'#71332b',True,outer=1)
    g,b=Mesh(),Mesh()
    for i in range(5):
        x=-7.646+3.75*i
        c=(MOSS,HARBOR,CORAL,SLATE,ROSEWOOD)[i]
        cap(g,1,c,x,10.473,.0,3.68,.786,.979)
        cap(g,68,ALLOY,x,10.473,.976,3.687,1.18,.119)
        for n in range(4):
            a=x-1.486+.656*n
            col=(GOLD,JADE,CIDER,IVORY,ROSEWOOD)[(n+2*i)%5]
            box(b,68,BRUSH,a,10.368,1.133,.621,.771,.091)
            box(b,69,col,a,10.368,1.197,.579,.734,.061)
            for q in range(17):
                x1=a+.247*sin(q*9.811+i)
                y=10.311+.309*cos(q*3.437)
                box(b,59,tint(col,.61+.469*cos(q)),x1,y,1.246,.064,.073,.027)
            tube(b,68,BRUSH,(a,10.441,1.223),(a+.117,10.716,1.511),.016,6)
        shopfit.till(b,x+1.177,10.149,1.101)
        for a in (-1,1):
            cap(g,68,c,x+a*1.733,10.028,1.078,.057,.081,1.882)
            tube(b,68,BLADE,(x+a*1.471,10.123,2.932),(x+a*1.471,10.123,4.291),.029,6)
        box(b,70,GLASS,x,9.971,1.877,3.429,.031,.639)
        box(g,68,c,x,10.023,2.291,3.638,.611,.131)
        box(b,67,LAMP,x,10.117,2.203,2.071,.341,.047)
        named(t.sub(x,9.942,2.761),('江南小炒','面食','家常热菜','时令蔬菜','汤与甜点')[i],3.37,.619,
            ('#335238','#154769','#773921','#2c4738','#5f3737')[i],second='07:00   /   20:00')
        spot(t,x+.85,11.481,-91.,6 if i%2 else 18,.024,(6,21))
        if i in (1,3,4):spot(t,x+.271,9.124,87.,-1,.011,(10,15),TALK)
        cap(g,68,BRUSH,x,14.176,.0,3.445,1.306,.913)
        box(g,68,ALLOY,x,14.176,3.131,3.461,1.779,.584)
        tube(g,68,SLATE,(x,14.176,3.385),(x,14.176,4.416),.327,9)
        for a in (-1,1):
            tube(b,68,BLACK,(x+.841*a,14.138,.919),(x+.841*a,14.138,1.049),.279,11,.431)
            tube(b,68,ALLOY,(x+.841*a,14.138,1.05),(x+.841*a,14.138,1.079),.452,11,.061)
    footprint(t,.0,10.48,18.69,1.341,0)
    for j in range(4):
        x=(-7.621,-3.429,3.451,7.632)[j]
        for i in range(2):
            n=3*i+j
            spot_t=t.sub(x,2.452+3.789*i)
            one,two=table(n%5)
            spot_t.put(one,10,True);spot_t.put(two,3)
            footprint(spot_t,.0,.0,2.067,2.092,0)
            for side in (-1,1):
                if (n+side)%5:
                    spot(spot_t,.427*side,.798*side,-side*90,-1,.034,(6,20) if j%2 else (11,15),CHAT)
            if n%3==1:spot(spot_t,-.458,-.795,94.,-1,.019,(10,20),SEATED)
    cap(g,68,TEAL,10.154,4.031,.0,1.418,4.712,.962)
    for i in range(9):
        for q in range(2):
            tube(b,22,IVORY,(9.861+.431*q,2.186+.431*i,.967),(9.861+.431*q,2.186+.431*i,1.076+.036*(i%4)),.127,9,.166)
    named(t.sub(10.114,4.22,2.232,-pi*.5),'餐具回收',2.471,.496,'#316358')
    for yy in (3.275,5.091):cap(b,68,FIR,10.114,yy,1.071,.056,.056,1.227)
    t.put(g,10,True);t.put(b,1)
    for h in ((6,10),(10,14),(16,20)):
        walk(t,-7.61,8.274,7.022,8.211,.018,-1,h)
    sound(t,'Trays',.0,7.18,1.14,21.,.311,7.,(6,21))
    sound(t,'Chiller',-6.14,14.027,2.361,17.,.183,3.,(5,22),pitch=1.373)
    landmark(t,'明湾里公共食堂',.0,-1.716,-.017)
    measured_path(t,'community_meal',[(.0,-3.961,-.063),(.0,.27,.04),(.0,8.201,.017),
                                      (-8.722,8.165,.017),(-9.989,9.071,.038),(-9.985,12.061,.017)],True)
    t.scene.stats['community_dining_seats']=32

def fountain(s,r=4.287):
    from capepower import profile
    import steam
    g,d=Mesh(),Mesh()
    profile(g,0,GRANITE,[(r-.11,-.076),(r,.118),(r,.194),(r-.116,.24),(r-.117,.49),(r-.171,.516),
        (r-.427,.516),(r-.464,.474),(r-.494,.034)],52)
    profile(d,68,COPPER,[(r-.103,.313),(r-.103,.366)],52)
    for j in range(46):
        a=j*2*pi/46
        strip(d,68,IRON,(r-.443)*cos(a),(r-.443)*sin(a),(r-.16)*cos(a),(r-.16)*sin(a),.019,.521)
    tube(g,38,TURQUOISE,(.0,.0,-.127),(.0,.0,.03),r-.397,48)
    tube(d,73,(.113,.242,.196),(.0,.0,.31),(.0,.0,.389),r-.431,48)
    profile(g,68,FIR,[(.79,.0),(.78,.43),(.421,.746),(.263,1.277),(.764,1.586),(.874,1.719),
                        (.889,1.83),(.841,1.85),(.662,1.641),(.217,1.481)],27)
    tube(d,73,GLASS,(.0,.0,1.627),(.0,.0,1.807),.811,32)
    for j in range(12):
        a=j*pi/6
        x,y=cos(a),sin(a)
        tube(d,68,COPPER,(x*(r-.79),y*(r-.79),.367),(x*(r-.917),y*(r-.917),.613),.071,8,.035)
        for i in range(12):
            def arc(k):
                u=k/12.
                side=.029*sin(2.14*i+j)
                v=r-.917-u*(r-1.671)
                return (x*v-side*y,y*v+side*x,.617+1.29*u*(1.-u)*3.815+u*1.12)
            tube(d,70,(.552,.751,.767),arc(i),arc(i+1),.026+.013*sin(i*3.14+j),5,.019)
        if not j%2:steam.jet(s.sub(x*.754,y*.754,1.639,a),.63,.861,.123,.03,.1,.941,3)
        tube(d,66,(.418,.623,.454),(x*(r-.163),y*(r-.163),.453),(x*(r+.023),y*(r+.023),.453),.064,8)
    s.put(g,10,True);s.put(d,1)
    # Rasterise a circle so the four diagonal paths remain usable.
    cx,cy=np.rint((s.origin[:2]+1023.5)*16.).astype(int)
    cv2.circle(s.scene.nav,(cx,cy),round((r+.147)*16),0,-1,shift=4)
    sound(s,'Spray',.0,.0,1.816,26.,.479,5.)

def gazebo(s):
    # A shallow octagonal tiled roof and raised pavilion, sheltered on
    # three sides and open to the long axis of the garden.
    g,d=Mesh(),Mesh()
    tube(g,52,BEIGE,(.0,.0,-.241),(.0,.0,.127),4.994,8)
    tube(g,6,MOCHA,(.0,.0,.133),(.0,.0,.214),4.421,8)
    for j in range(8):
        a=j*pi*.25+.393
        c=a+.7854
        x,y=3.918*cos(a),3.918*sin(a)
        tube(g,4,ROSEWOOD,(x,y,.01),(x,y,3.179),.129,9)
        tube(d,0,GRANITE,(x,y,.134),(x,y,.683),.274,8,.158)
        tube(d,68,COPPER,(x,y,2.741),(x,y,2.864),.167,8)
        d.beam(4,MOCHA,(x,y,3.147),(3.918*cos(c),3.918*sin(c),3.147),.177,.213,(0,0,1))
        d.beam(4,ROSEWOOD,(x,y,2.341),(x*.746,y*.746,3.603),.087,.144,(0,0,1))
        if j in (0,1,2,3):
            tube(d,68,IRON,(x,y,2.587),(x*.837,y*.837,2.587),.031,6)
            tube(d,66,HONEY,(x*.837,y*.837,2.151),(x*.837,y*.837,2.537),.147,8,.183)
        if j in (0,1,2):
            angle=a+.392699
            bench(s.sub(3.064*cos(angle),3.064*sin(angle),.218,angle-pi*.5),j,1 if j%2 else 0)
        def at(phi,r,z):return (r*cos(phi),r*sin(phi),z)
        for j1 in range(2):
            r0,r1=(5.148,3.447) if not j1 else (3.447,.526)
            z0,z1=(3.071,3.471) if not j1 else (3.471,5.173)
            d.face(55,SLATE,[at(a,r0,z0),at(c,r0,z0),at(c,r1,z1),at(a,r1,z1)],normal=(.0,.0,1.))
            d.face(4,MOCHA,[at(a,r0,z0-.092),at(c,r0,z0-.092),at(c,r1,z1-.092),at(a,r1,z1-.092)],normal=(.0,.0,-1.))
            tube(d,68,SLATE,at(a,r0,z0),at(a,r1,z1),.083,7)
        for i in range(4):
            alpha=a+.19635*i
            d.beam(6,ROSEWOOD,at(alpha,4.733,2.942),at(alpha,2.711,3.524),.098,.081,(0,0,1))
    tube(d,68,COPPER,(.0,.0,5.147),(.0,.0,5.674),.631,8,.014)
    s.put(g,10,True);s.put(d,11)
    footprint(s,.0,.0,7.941,8.054,2,1,1)
    measured_path(s,'laurel_pavilion',[(.0,-5.947,.02),(.0,-4.824,.071),(.0,-3.873,.242),(.0,.0,.251)])

def square(p):
    s=parcel(p,'laurel',False,6.431)
    # Continuous brick paths around inset beds. Smooth outer apron, dark
    # basalt planting edges, planting clusters instead of a continuous slab.
    promenade(s,.0,-10.397,5.693,29.776)
    yards.jointed(s,.0,3.11,54.581,5.898,52,SANDSTONE,.066,2.341)
    yards.jointed(s,-11.844,-7.718,17.712,15.514,7,COBBLE,.059,2.361)
    yards.jointed(s,12.747,-6.976,15.398,14.127,52,BEIGE,.062,2.763)
    for a in (-1,1):
        promenade(s,a*4.284,-6.831,4.829,4.021,.065)
        promenade(s,a*11.819,-16.413,19.954,3.061,.068)
        promenade(s,a*21.743,-6.037,3.621,21.468,.07)
        for i in range(5):
            y=-15.714+3.951*i
            tree(s,25.367*a,y,7*i+2*a,7.1,False)
            if not i%2:lamp(s.sub(a*23.186,y,.056))
        avenues(s,a*15.938,-21.604,17.491,int(a)+2,.029)
        binbox(s.sub(a*19.742,1.187,.097))
        bollard(s.sub(a*1.736,-23.317,.087))
        bench(s.sub(a*8.604,-14.714,.075,pi),1,1 if a<0 else 0)
        bench(s.sub(a*17.749,-14.711,.071,pi),0,2 if a>0 else 1)
        border(s.sub(a*3.876,-11.754,.083,pi*.5),4.943,1.836,int(a)+3)
        border(s.sub(a*3.874,-2.237,.091,pi*.5),3.992,1.737,int(a)+1)
        walk(s,21.672*a,-15.346,21.637*a,.516,.082,16 if a>0 else 19)
    fountain(s.sub(-11.944,-7.713,.058))
    gazebo(s.sub(12.678,-7.673,.068))
    for i,(x,y) in enumerate([(-18.862,-12.046),(-18.871,-2.118),(-6.566,-2.073),(18.719,-1.647),(7.416,-1.564)]):
        tree(s,x,y,i+1,7.307)
    for i in range(4):
        a=1.571*i+.94
        spot(s,-11.944+5.321*cos(a),-7.713+5.321*sin(a),180.+degrees(a),-1,.078,(5,20))
    walk(s,-22.731,3.383,24.517,3.449,.093)
    walk(s,.271,-22.383,.184,2.446,.093)
    yards.jointed(s,-11.521,5.829,21.928,3.89,52,BEIGE,.083,2.436)
    yards.jointed(s,14.421,7.661,16.496,5.623,52,MAGNOLIA,.079,2.07)
    avenues(s.sub(3.322,16.018,.019,pi*.5),.0,.0,14.673,4)
    avenues(s,14.521,23.374,18.752,3)
    canteen(s.sub(-11.912,7.318,.129))
    laundry(s.sub(14.34,9.826,.132))
    landmark(s,'明湾里社区公园',.0,-20.219)
    landmark(s,'明湾喷泉广场',-11.794,-1.968)
    measured_path(s,'laurel_cross',[(.0,-25.453,.094),(.0,3.424,.091),(-11.912,3.424,.091),(-11.912,7.94,.151)])
    measured_path(s,'laurel_east',[(.0,3.424,.091),(14.34,3.424,.091),(14.34,10.414,.149)])
    measured_path(s,'laurel_orbit',[(-.573,-16.47,.096),(-21.563,-16.432,.095),(-21.237,2.93,.086),
                      (-11.92,3.167,.09),(-11.924,-2.146,.079)])
    measured_path(s,'laurel_trellis',[(.0,-16.467,.097),(12.671,-16.477,.107),(12.671,-13.613,.103)])
    sound(s,'Rustle',-21.413,-12.187,3.106,37.,.237)
    sound(s,'Village',13.942,-5.61,1.431,23.,.196,4.,(6,21))
    p.stats['community_parks']+=1

