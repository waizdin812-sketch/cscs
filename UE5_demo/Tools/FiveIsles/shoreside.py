"""Public wharves and the watch walk. Dimensions are in metres.
The handrails follow a surveyed centreline. Boat fittings are local to the
waterline, quay fittings to the deck. Moving ferries keep their own lanes.
"""
from bight import *
from beacons import camera_rig,knapsack,marker
from strand import Survey,footbridge,stagepad
from flights import ramp

DAMP=srgb('605c54')
FLOAT=srgb('ce784f')
ENAMEL=srgb('1e696b')
SUN=srgb('edb461')
SEAFOAM=srgb('add2bb')
OXIDE=srgb('854a35')
TAR=srgb('31302c')
DUSK=srgb('604863')
KELP=srgb('4c6757')

def canopy_pegs(g,w,d,h,c):
    # Hardwood braces and metal pin plates. Keep the post centres on deck.
    for s in (-1,1):
        for u in (-1,1):
            x=s*(w*.5-.181);y=u*(d*.5-.181)
            g.block(86,NUT,x,y,h*.5,.153,.154,h)
            g.block(91,GALV,x,y,.23,.184,.189,.472)
            g.block(91,SEAL,x,y,h-.41,.172,.181,.116)
            for axis in (0,1):
                g.strut(87,ASH,(x,y,h-.731),(x-s*.634*axis,y-u*.634*(1-axis),h-.131),.104)
        g.block(86,c,.0,s*(d*.5-.18),h-.137,w,.136,.252)
        g.block(86,c,s*(w*.5-.18),.0,h-.169,.136,d,.251)

def wind_shelter(w,d,c,reed=False):
    g=Shape()
    canopy_pegs(g,w,d,2.921,c)
    if reed:
        for i in range(13):
            x=(i-6)*(w/12.67)
            g.block(87,ASH,x,0.,2.941,.149,d+1.017,.154)
    else:
        for i in range(6):
            y=(i-2.5)*d/5.27
            g.block(91,GALV,.0,y,2.985,w-.066,.087,.109)
    for s in (-1,1):
        for i in range(7):
            t=i/7.;u=(i+1)/7.
            x=s*(w*.5+.421)
            g.strut(93 if reed else 97,tone(c,.916+.154*sin(i*8)),
                    (x*t,.0,3.679-t*.664),(x*u,.0,3.679-u*.664),d+.845,.102)
            if reed:
                for j in range(17):
                    y=(d+.805)*(j/16.-.5)
                    g.strut(-93,REED,(x*t,y,3.738-t*.66),(x*u+s*.113,y,3.679-u*.66),.047,.045)
        g.strut(87,NUT,(.0,-d*.5+.086,3.588),(s*w*.5,-d*.5+.086,2.917),.117)
    g.block(87,NUT,.0,.0,3.69,.161,d+1.044,.172)
    g.drum(91,ALLEY,0.,0.,2.528,.027,.371,7)
    g.drum(-123,LAMP,0.,0.,2.318,.19,.263,11)
    g.drum(91,TAR,0.,0.,2.563,.27,.061,11)
    return g

def rounds(a,x,y,z,rx,ry,h,mat,c,r=.032):
    for j in range(26):
        def where(j):
            u=j*pi/13.
            return (x+rx*sin(u),y+ry*cos(u),z+h*sin(u))
        a.pole(mat,c,where(j),where(j+1),r,n=7)

def mooring(q,x,y,attachment,variant=0):
    q.model('bollard',bollard,x,y,k=10)
    if variant:rope(q,x+.491,y-.711,variant%2,z=.01)
    a=Shape()
    h=q.p[2]
    u,v,z=attachment
    def point(i):
        t=i/9
        return (x+t*(u-x),y+t*(v-y),.361+t*(z-h-.361)-.392*sin(t*pi))
    for j in range(9):
        a.pole(-93,FIBRE,point(j),point(j+1),.026,n=6)
    q.put(a,hard=False)

def side_wall(q,length,y,sign,tint=GOLD):
    a=Shape()
    for i in range(round(length/3.183)):
        x=i*3.183-length*.5+1.589
        a.block(91,ALLEY,x,y,.131,3.177,.367,.226)
        a.block(-91,tint,x+.228,y,.252,1.316,.323,.029)
        if i%3==1:
            a.drum(91,ALLEY,x,y,.216,.092,1.082)
            a.drum(-123,AMBER,x,y,1.272,.132,.171)
            a.drum(91,SEAL,x,y,1.44,.161,.042)
        for s in (-1,1):
            a.strut(-91,BASE,(x+s*.394,y,.241),(x+s*.245,y+sign*.481,-.863),.031)
        for j in range(19):
            def loc(t):return (x+.452*cos(t),y+sign*.403,-1.016+.454*sin(t))
            a.pole(91,TAR,loc(2.*pi*j/19),loc(2.*pi*(j+1)/19),.121,n=8)
    q.put(a)

def below(q,hit,hull):
    points=np.asarray([q.at(x,y)[:2] for x,y in hull])
    surface=q.plans.cove.at(points)
    print('hull',q.key,hit,round(surface.min(),2),round(surface.max(),2),points.mean(0).round(1))
    return surface.max()

def sidewalk(q,x,y,n,path_width,grade=0.):
    a=Shape()
    ramp(a,88,ASH,path_width,0,.0,n,grade,.278)
    for s in (-1.,1.):
        a.baluster(91,BASE,(s*path_width*.484,.0,.0),(s*path_width*.484,n,grade),1.07,2.315)
    q.put(a,x,y)
    q.checkpath('shoregrade',[(x,y,.0),(x,y+n,grade)])

def binoculars(q,x,y,orientation,v):
    p=q.shift(x,y,theta=orientation)
    a=Shape()
    a.drum(81,SLATE,.0,.0,.0,.31,.092,18)
    a.drum(91,ENAMEL,.0,.0,.09,.114,1.338,15)
    a.drum(91,BRASS,.0,.0,1.251,.137,.061,14)
    a.drum(91,SEAL,.0,.0,1.406,.174,.131,14)
    a.block(91,(SUN,SKY,CHALK)[v%3],.0,.051,1.578,.413,.624,.288)
    for s in (-1,1):
        a.pole(91,BASE,(s*.099,-.39,1.612),(s*.116,.481,1.612),.077,.09,n=13)
        a.pole(111,SKY,(s*.116,.48,1.612),(s*.116,.493,1.612),.069,n=13)
        a.strut(91,BASE,(s*.196,.0,1.519),(s*.308,-.272,1.433),.064)
    p.model(('scope',v%3),lambda:a,.0,.0,k=10)

def walk_reef(f):
    end=footbridge(f,50,[(-7.,0.),(-94.,1.15),(-152.,.0),(-217.,-5.5),(-259.,-1.7),(-301.,3.6)],
                   deck=1.574,grade=.174,width=4.681,finish=87,colour=CEDAR,zone='atoll',light_spacing=5)
    q=stagepad(end,24.762,12.761,cut=4.72)
    q.site(5012,'pier','环螺潟湖栈桥',.0,-3.178,.0,90.,extra='内海 观测 海洋 潟湖')
    for s in (-1,1):
        x=s*8.541
        q.model(('roof',s),lambda:wind_shelter(5.121,6.333,NUT if s>0 else ASH,True),x,.367,k=10)
        for t in (-1,1):
            make(q,'bench',x+1.869*t,.731,t*pi*.5,var=s+1,k=10)
            q.model(('coralbill',s,t),lambda:panel(91,SEAL,1.437,1.113,t+s),x+t*1.681,-2.583,1.932,0.,10)
            q.put(plank(91,BRONZE,1.836,.052,.081),x+t*1.681,-2.513,1.932)
        q.model('linebuoy',life_ring,s*3.716,6.243,.534,k=10)
        q.model(('divetank',s),lambda:cylinder(int(s>0)),s*10.161,-1.51,k=10)
        q.checkpath('lagoonwalk',[(0.,-3.55,.0),(s*8.541,-3.55,.0),(x,4.413,.0)])
        binoculars(q,x,5.261,.0,s+1)
        for j in range(2):
            k=(int(s>0)*2+j)
            px=s*7.884-2.733+j*5.913
            q.model(('canoe',k),lambda:canoe(k),px,9.438,-q.p[2]-.174,.468+1.122*j,10)
            mooring(q,px,5.894,(px,9.438,.293),j)
    station(q,5012,'潮线与珊瑚记录',8.561,3.894,90.,'survey')
    q.shot('lagoon',-4.764,-4.453,.0,129,1,hour=13.486)
    q.shot('canoes',.0,3.826,.0,41,-14,hour=16.483)
    below(q,'lagoons',[(x,y) for x in (-10.,10.) for y in (7.,12.)])


def headland(f):
    e=footbridge(f,53,[(0.,6.),(.0,92.),(2.,146.),(5.,173.),(14.,205.)],deck=41.527,
                 grade=.108,width=3.441,colour=ASH,zone='watch',rail=SEAL,light_spacing=4)
    # A lattice ledge on the exposed south face of the long ridge. The
    # anchors extend back to rock. No isolated 60 metre poles in the surf.
    q=stagepad(e,18.846,9.754,mat=91,c=SEAL,cut=3.415)
    q.site(5312,'watch','鲸脊临崖海鸟廊',.0,.0,.0,90.,extra='迎风山脊 海鸟 观景 悬崖')
    a=Shape()
    for s in (-1,1):
        x=s*8.512
        a.strut(91,SEAL,(x,3.531,-.373),(s*1.673,-25.,-13.522),.435,.555)
        a.strut(91,ALLEY,(x,3.191,-.671),(s*1.53,-42.713,-3.912),.29)
        for y in (-3.318,3.535):
            a.strut(91,BASE,(x,y,-.614),(s*1.417,-11.348,-5.537),.336)
        a.strut(91,SHUT,(x,3.731,-.583),(x,3.731,-11.991),.389)
        a.strut(91,GALV,(x,3.731,-11.991),(-x,3.731,-1.472),.198)
        for j in range(3):
            x=s*(2.727+2.719*j)
            if j==1:q.model(('birdlens',s),lambda:camera_rig(SEAL,.176),x,3.482,.0,s*.172,10)
            else:binoculars(q,x,3.573,-s*(j+1)*.284,j)
        make(q,'bench',s*5.996,-3.683,pi,var=3,k=10)
        q.model('reed shelter',lambda:wind_shelter(6.573,4.773,ASH,True),s*5.972,-2.05,k=10)
        for j in range(6):
            x=s*(9.47+.511*sin(j*1.887))
            q.model(('roost',j%2),lambda:nest(1+j%2),x,-3.449+j*1.361,-1.872,1.202*j,k=10)
            if j%3!=1:q.model('bird',egret,x,-3.449+j*1.361,-1.719,.381*j,k=10,hard=False)
            a.strut(86,CEDAR,(s*8.469,-3.449+j*1.361,-1.976),(s*10.326,-3.449+j*1.361,-1.976),.259,.203)
    for y in (-4.427,4.211):
        for t in range(5):
            x=t*3.242-6.484
            for rr in (-1,1):
                a.strut(91,GALV,(x-1.597,y,-1.522+rr*.691),(x+1.597,y,-1.522-rr*.691),.108)
        a.strut(91,BASE,(-8.487,y,-2.259),(8.487,y,-2.259),.21)
    q.put(a)
    q.checkpath('ledge',[(.0,-5.924,.0),(.0,1.344,.0),(-8.464,1.344,.0),(8.464,1.344,.0)])
    station(q,5312,'繁殖季观测手记',2.723,2.378,90.,'survey')
    q.shot('crest',7.931,-.981,.04,129,-7,hour=8.756)
    q.shot('roost',-8.61,.953,.0,172,-62,hour=14.966)
    q.shot('windwalk',44.,17.645,-26.292,-147,21,hour=15.284)

def moorings(f):
    from boatyard import Hull
    q=footbridge(f,45,[(-13.721,13.1),(-103.,13.),(-167.,22.),(-298.,62.),(-450.,147.),(-528.,187.),(-592.,216.)],
                 width=5.332,deck=1.688,grade=.152,zone='marina',finish=88,colour=ASH)
    f.cove.approaches(q,'White Sail basin',46.,10.,39.,3.2,44.)
    f.cove.approaches(q,'White Sail access',53.,39.,108.,3.2,34.)
    p=stagepad(q,80.814,9.878,88,ASH,rails=False)
    lineup=iter((5,1,2,-1,3,7,4,6,0,-1))
    p.site(4511,'marina','白帆游艇泊位',.0,.0,.0,90.,extra='码头 泊位 船主 游艇 接驳 船艇')
    for s in (-1,1):
        for j in range(3):
            x=s*(6.391+15.339*j)
            jet=p.shift(x,4.93)
            t=stagepad(jet,2.693,20.47,87,ASH,rails=False)
            side=s if j==0 else -s
            # A slip either side of a finger pier, secured with spring lines.
            for sign in (-1.,1.):
                if j==0 and sign==-s:continue
                k=next(lineup)
                x0=sign*4.621
                size=(.987,1.036,.938,1.013,.964,1.046,.964,1.051)[k]
                if k<0:
                    for idx in range(2):
                        d=idx*8.511-4.383
                        t.model(('boat',idx),lambda:cutter(idx+1),sign*3.391,d,-t.p[2]-.193,-pi*.5,10)
                        mooring(t,sign*1.017,d+1.347,(sign*3.459,d+.743,.56))
                else:
                    t.model(('hull',k),lambda:yacht(k),x0,.0,-t.p[2]+.11,pi*.5,10,size=(size,size,size))
                    t.model(('hull_lo',k),lambda:yacht(k,True),x0,.0,-t.p[2]+.11,pi*.5,11,
                            size=(size,size,size),flag=1,hard=False)
                    hull=Hull(k,False)
                    for flank in (-1,1):
                        ratio=.168 if flank<0 else .739
                        eye=hull.at(ratio,sign,.086,.973)*size
                        if k==4:eye[1]+=1.712*sign*size
                        mooring(t,sign*1.06,flank*6.11,(x0-eye[1],eye[0],eye[2]+.11))
                    t.shot('hull'+str(k),-sign*1.038,-8.926,.318,90.-sign*35.,-4,hour=14.582)
                    if sign==side:rope(t,sign*.932,2.791,1,.76)
                below(t,'yacht',[(x0+u,v) for u in (-1.7,1.7) for v in (-6.81,6.81)])
                kx=sign*1.052
                pole=Shape()
                pole.drum(91,WHITE,.0,.0,.0,.135,1.262,11)
                pole.drum(-123,LAMP,0.,0.,1.182,.142,.172,11)
                pole.drum(91,BRASS,0.,0.,1.35,.172,.073,11)
                pole.block(91,ENAMEL,0.,.0,.792,.457,.392,.356)
                t.model('shore connection',lambda:pole,kx,9.318,k=10)
            station(t,4511,('泊位登记','艇务用电','风力与浪高')[j],.0,8.631,90.,
                    ('info','repair','weather')[j],j+(3 if s>0 else 0))
            t.checkpath('moveline',[(.0,-13.,.0),(.0,9.444,.0)])
            t.shot('slip'+str(j)+('l' if s<0 else 'r'),0.,-9.734,.0,65,-5,hour=9.714+1.149*j)
        for j in range(2):
            x=s*(13.411+15.117*j)
            p.model(('sails',j),lambda:wind_shelter(7.527,4.12,DENIM if j else TEAL),x,-2.46,k=10)
            for sign in (-1,1):make(p,'bench',x+sign*1.759,-3.88,pi,var=3,k=10)
            p.model('ring',life_ring,x+2.118,3.418,1.218,k=10)
            p.put(plank(91,BASE,.147,.183,1.57),x+2.118,3.59,.793)
        p.checkpath('clubwalk',[(0.,-5.784,.0),(.0,1.357,.0),(s*37.958,1.357,.0)])
    p.shot('fleet',-20.526,-21.61,13.621,51,-21,hour=16.414)


def coaster(f,quay,beam=7.259):
    from boats import planking, guard, lifesaver
    z=3.817
    base=quay.shift(.0,beam+6.371,-quay.p[2])
    g=Shape()
    chines=[(-1.,.751,-.035),(-.941,.91,-.072),(-.786,1.,.176),(-.5,1.,0.),
            (-.1,1.,0.),(.41,1.,.01),(.643,.991,.024),(.792,.81,.732),(.927,.472,2.342),(.978,.193,3.162),(1.,.014,3.761)]
    planking(g,38.62,33.451,beam,z,SEAL,CHALK,chines)
    for x0,x1 in [(-26.,-1.712),(1.712,23.481)]:guard(g,x0,x1,-beam,z)
    guard(g,-26.,23.48,beam,z)
    for s in (-1.,1.):
        for j in (0,1,5,6,7,8,9):
            (l,w,_),(r,v,_)=chines[j:j+2]
            scale=33.451 if j<2 else 38.62
            g.baluster(91,CHALK,(l*scale,w*s*beam,z),(r*scale,v*s*beam,z),1.026)
        for x in (-22.,-2.184,23.173):
            lifesaver(g,(x,s*(beam-.105),z+.63),pi if s<0 else 0)
        # Hull lettering, trimmed steel plates and offset scuppers
        for x in np.arange(-24.,17.,5.44):
            g.block(-91,TAR,x,beam*1.007*s,z-.869,.758,.113,.103)
        g.block(91,TAR,-23.53,s*4.539,z+2.891,2.357,2.061,5.673)
        g.block(91,CHALK,-23.5,s*4.539,z+5.464,2.518,2.229,.227)
        g.drum(91,ALLEY,-23.571,s*4.471,z+5.501,.861,2.237,21)
        g.drum(-91,ORANGE,-23.571,s*4.471,z+6.284,.866,.593,21)
        g.drum(91,BLACK,-23.571,s*4.471,z+7.711,.913,.082,21)
        for j in range(4):g.drum(-91,SLATE,-23.571,s*4.471,z+5.571+.528*j,.884,.069,21)
    g.baluster(91,CHALK,(-33.411,-beam*.751,z),(-33.411,beam*.751,z),1.031)
    g.drum(91,BASE,34.,0.,z,.217,6.423,11)
    g.block(91,CHALK,34.,0.,z+5.623,.134,3.066,.096)
    for s in (-1,1):
        g.strut(91,ALLEY,(34.,0.,z+5.57),(29.832,s*3.483,z),.052)
        g.drum(-123,RED if s<0 else MINT,34.,1.386*s,z+5.63,.119,.216)
    base.pair(g,g)
    t=base.shift(z=z)
    t.site(5212,'freighter','绛潮号甲板',.0,-4.188,.0,90.,extra='船舶 航运 货单 装卸 水手')
    # Short transfer bridge finishes in the break between the two guard rails.
    a=Shape()
    ramp(a,91,BASE,3.311,-.219,.002,6.622,z-quay.p[2]+.021,.137)
    for s in (-1,1):
        a.baluster(91,SEAL,(1.559*s,.0,.0),(1.559*s,6.391,z-quay.p[2]),1.087)
    quay.put(a)
    quay.checkpath('onboard',[(.0,-1.,.0),(.0,.0,.0),(.0,6.531,z-quay.p[2]),(.0,9.561,z-quay.p[2])])
    # Two loading holds, separate ledges and a protected aisle each side.
    for i in range(2):
        for j in range(4):
            for r in range((i+j)%2+1):
                k=(i*3+j+r)%6
                t.model(('freight',k),lambda:freight(k),7.512+i*12.319,(j-1.5)*2.59,r*2.64,k=10)
    for s in (-1.,1.):
        t.checkpath('deckhand',[(0.,-5.986,.0),(.0,6.012,.0),(s*1.342,6.012,.0)])
        t.checkpath('gunwale',[(.0,6.175*s,.0),(26.654,6.175*s,.0),(28.214,.0,.0)])
        for x in (-31.,30.441):
            t.model('bollard',bollard,x,3.567*s,k=10)
            rope(t,x+1.121,3.735*s,int(s>0),1.29)
    # Keep the wheelhouse and mess traversable. The same base is bolted
    # down to the steel deck instead of using a foundation through the hull.
    cabin=t.shift(-13.729,-4.628)
    b=Shell(cabin,5213,'station',15.124,9.267,1,elevation=.085,base=False,inner=91,deck_entry=True)
    b.build('cabin','绛潮号海图室',extra='工作船 船员 航海图 室内 查验单')
    c=b.front
    c.put(plank(91,SLATE,15.371,9.42,.088),0.,4.639,-.044,k=10)
    for s in (-1.,1.):
        make(c,'locker',s*6.71,2.313,s*pi*.5,var=1)
        make(c,'case',s*6.681,7.244,s*pi*.5,var=1)
        light(c,s*3.472,4.747,3.051,'tube')
    from beacons import plotters
    plotters(c.shift(-3.646,4.512),2.641,1.911)
    writing(c,3.447,3.153,2)
    dining(c,3.662,6.989,var=4,people=2)
    c.checkpath('logbook',[(.0,1.382,.0),(.0,7.315,.0),(-3.854,7.315,.0)])
    t.checkpath('bridge',[(.0,-6.058,.0),(-13.729,-6.058,.0),(-13.729,-3.231,.085)])
    station(c,5213,'水手续签单',-3.641,6.194,-90.,'report')
    t.shot('mariner',1.431,5.686,.189,201.,7,hour=11.76)
    t.shot('loading',30.366,-2.097,.157,168.,4,hour=8.16)
    below(t,'carrier',[(x,y) for x in (-29.,-7.,7.,29.) for y in (-6.,6.)])

def freight_basin(f):
    e=footbridge(f,52,[(-13.,102.),(-96.,112.),(-152.,139.),(-196.,215.),(-246.,293.),(-303.,342.)],
            deck=3.491,width=7.976,grade=.237,zone='terminal',finish=106,colour=GREY,rail=AMBER,light_spacing=5)
    f.cove.approaches(e,'Cape wharf',39.,43.,59.,2.6,24.)
    q=stagepad(e,92.779,37.386,81,GREY,rails=False)
    q.site(5211,'pier','岬门一号深水泊位',-.0,-10.981,.0,90.,extra='吊机 集装箱 口岸 码头')
    centre=q.shift(y=18.665)
    for s in (-1,1):
        crane(q,s*29.362,9.441,28.491,3+int(s>0))
        t=centre.shift(x=s*23.624)
        side_wall(t,42.912,.0,1)
        for j in range(3):
            for i in range(2):
                k=(j+i*2)%6
                x=s*(16.176+16.286*i);y=-14.366+j*3.11
                for u in range(1+(i+j)%3):
                    v=(k+u)%6
                    q.model(('freight',v),lambda:freight(v),x,y,u*2.644,k=10)
        for x in (5.726,8.213):
            q.put(plank(-120,CHALK,.092,28.133,.014),s*x,-3.,.011,hard=False)
        q.checkpath('transfer',[(.0,-17.,.0),(.0,.0,.0),(s*42.181,.0,.0),(s*42.181,14.14,.0)])
        mooring(centre,31.411*s,-1.112,(27.914*s,9.923,4.097),1)
    station(q,5211,'核对入港货柜',11.491,-3.247,-90.,'freight')
    coaster(f,centre)
    q.shot('harbor',43.552,-12.478,13.844,145,-12,hour=8.37)
    q.shot('convoy',-26.187,-1.512,.057,39,12,hour=15.513)

def ferry_stall(i):
    from boats import planking
    c=(CORAL,SAFFRON,TEAL,MOSS,DENIM)[i%5]
    g=Shape()
    planking(g,4.331,4.331,1.784,1.041,c,CHALK,
          [(-1.,.524,.071),(-.832,.933,.014),(-.526,1.,.0),(.472,1.,.0),(.721,.936,.0),(.93,.541,.534),(1.,.08,.955)])
    g.extend(wind_shelter(5.817,2.738,c),(.0,.0,1.018))
    g.block(86,NUT,.0,-.783,1.484,4.611,.835,.817)
    g.block(86,ASH,.0,-.776,1.928,4.67,.882,.095)
    for j in range(9):
        g.block(-87,tone(CEDAR,.87+.194*sin(j)),(j-4)*.484,-1.209,1.504,.397,.034,.644)
    if i%3==0:
        for j in range(4):produce_box(g,(j-1.5)*1.079,-.784,1.991,j+i,3)
    elif i%3==1:
        for j in range(3):
            g.block(91,WHITE,(j-1)*1.424,-.787,2.,1.247,.713,.057)
            for t in range(3):
                g.extend(croaker((j+t)%5),((j-1)*1.424+(t-1)*.378,-.791,2.127),.32+.193*t)
    else:
        for j in range(6):
            k=(j+i)%5
            g.extend(paperball(k),((j-2.5)*.756,-.881,2.33))
    for j in range(5):
        g.extend(paperball((i+j)%5),((j-2)*1.116,-1.318,3.51))
        g.strut(-91,BLACK,((j-2)*1.116,-1.318,3.73),((j-2)*1.116,-1.318,4.128),.013)
    return g

def floating_market(f):
    end=footbridge(f,55,[(0.,8.),(.0,82.),(16.,112.),(84.,126.),(169.,139.),(259.,158.)],
                 width=5.524,colour=NUT,finish=88,deck=1.114,grade=.171,zone='evening',rail=BASE,light_spacing=3)
    f.cove.approaches(end,'Lantern market',11.,.0,65.,2.22,24.)
    q=stagepad(end,14.522,65.719,87,CEDAR,rails=False)
    q.site(5511,'market','流灯船市 · 南栈',.0,-26.,.0,90.,extra='夜市 海鲜 鲜果 灯船 海上 栈桥',opens=14,closes=24)
    g=Shape()
    for s in (-1,1):
        for j in range(5):
            y=(j-2)*12.988+s*1.728
            dock=q.shift(s*9.245,y,-q.p[2]+.021,-pi*.5*s)
            k=j+int(s>0)*5
            dock.model(('tender',k),lambda:ferry_stall(k),k=10)
            for sign in (-1,1):
                mooring(q,s*6.944,y+sign*3.81,(s*8.223,y+sign*3.226,1.166))
            title=['船头鲜果','炭烤小鱼','巧手灯船'][k%3]
            station(q,5511,title,s*6.139,y,.0 if s>0 else 180.,'trade' if k%3==2 else 'food',k,
                    (s*9.82,y,1.062-q.p[2]))
            # Five small seating clusters are staggered to clear both lanes.
            if j%2==(s>0):
                dining(q,s*2.863,y,seat='bent',var=j)
                for x in (-.541,.541):
                    drink(g,s*2.863+x,y,.799,(k+1)%3)
            below(dock,'lantern boat',[(-3.,0.),(.0,.0),(3.,0.)])
        for j in range(6):
            y=(j-2.5)*11.36
            q.model('ropebuoy',life_ring,s*6.727,y,.871,s*pi*.5,10)
            g.block(91,ALLEY,s*6.838,y,.762,.126,.125,1.57)
            g.block(91,BASE,s*6.819,y,1.476,.537,.531,.165)
            g.strut(91,BASE,(s*6.862,y,1.289),(s*6.13,y,1.395),.062)
        q.checkpath('stalls',[(s*4.723,-31.,.0),(s*4.723,31.,.0)])
    q.put(g)
    for j in range(7):festoon(q,.0,(j-3)*10.527,11.371,4.658,j)
    q.checkpath('dusk',[(.0,-35.,.0),(.0,31.78,.0)])
    q.shot('dusk',1.266,-27.394,.044,76,0,hour=18.72)
    q.shot('evening',-4.115,2.947,.067,-39,-4,hour=19.02)
    q.shot('floats',18.97,-22.61,9.857,124,-19,hour=18.78)
    q.site(5512,'watch','夜市南巡岗',.0,30.77,.0,180.,extra='巡夜 海警 水手')
    station(q,5512,'夜巡水手',.0,30.77,180.,'weather')

def main(f):
    walk_reef(f);headland(f)
    f.pack('Cliffs')
    moorings(f);freight_basin(f)
    f.pack('Berths')
    floating_market(f)
    f.end()

if __name__=='__main__':
    job=Plans(*sys.argv[1:3],'Shore')
    job.cove=Survey(sys.argv[3])
    main(job)

