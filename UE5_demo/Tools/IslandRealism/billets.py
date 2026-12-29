"""Gatehouse reception, duty rooms, officers' mess and living quarters."""
from functools import lru_cache
from interchange import *
from wirework import OLIVE,MOSS,ZINC_GRAY,SIGNAL
from porttown import trace
import yards,aerials

CAMEL=(.495,.438,.331)
KELP=(.231,.285,.209)
COTTON=(.643,.592,.413)
SUEDE=(.178,.128,.072)
PLASTER=(.654,.666,.567)
BASALT=(.122,.136,.128)

@lru_cache(maxsize=3)
def sleeper(colour):
    frame,linen=Mesh(),Mesh()
    for side in (-1,1):
        for u in (-.51,.51):
            tube(frame,68,MOSS,(u,side*.974,.0),(u,side*.974,1.991),.033,7)
            box(frame,68,IRON,u,side*.974,.048,.097,.096,.084)
        for zz in (.42,1.42):
            box(frame,68,OLIVE,.0,side*.974,zz+.233,1.044,.041,.048)
        for y in (.451,.817):
            box(frame,68,OLIVE,side*.516,y,.899,.042,.044,1.798)
    for i in range(5):
        box(frame,68,OLIVE,.518,.634,.183+.289*i,.053,.407,.047)
    for z in (.33,1.33):
        box(frame,68,ZINC_GRAY,.0,.0,z,.986,1.921,.076)
        box(frame,51,COTTON,.0,.0,z+.103,.989,1.905,.151)
        box(linen,51,(MOSS,KELP,CAMEL)[colour],.0,-.244,z+.199,1.004,1.417,.075)
        box(linen,51,PLASTER,.0,.713,z+.202,.619,.341,.108)
        for j in range(3):
            box(linen,51,OLIVE,.0,-.694,z+.256+.066*j,.747,.411,.059)
        box(linen,51,MOSS,.0,-.694,z+.43,.744,.408,.023)
        for y in (.096,.423):box(linen,51,CREAM,.0,y,z+.238,1.007,.046,.006)
    box(frame,69,OLIVE,.0,.139,.151,.857,1.289,.289)
    box(linen,68,BRUSH,.0,-.512,.17,.248,.025,.057)
    return frame,linen

@lru_cache(maxsize=4)
def locker(colour):
    g,b=Mesh(),Mesh()
    c=(OLIVE,MOSS,KELP,ZINC_GRAY)[colour]
    box(g,68,IRON,.0,.0,.123,1.073,.505,.222)
    box(g,69,c,.0,.0,1.062,1.122,.581,1.816)
    box(b,68,IRON,.0,-.294,1.079,.014,.027,1.735)
    for a in (-1,1):
        box(b,68,BRUSH,a*.067,-.33,1.057,.035,.041,.183)
        box(b,69,CREAM,a*.259,-.296,1.713,.192,.027,.078)
        for z in (.38,.475,1.562):
            box(b,68,IRON,a*.269,-.299,z,.321,.026,.026)
    return g,b

def sleeping(s,j,occupied=True):
    for i,x in enumerate((-3.164,-1.478,1.478,3.164)):
        for y in (1.691,6.293):
            t=s.sub(x,y)
            g,d=sleeper((j+i)%3)
            t.put(g,10,True);t.put(d,3)
        t=s.sub(x,8.681)
        g,d=locker((j+i)%4)
        t.put(g,10,True);t.put(d,3)
    g=Mesh()
    for a in (-1,1):
        cap(g,4,TEAK,a*2.297,4.119,.463,2.854,.411,.073)
        for x in (1.142,3.457):cap(g,68,OLIVE,a*x,4.119,.0,.127,.262,.471)
    s.put(g,10,True)
    if occupied:
        spot(s,2.117,4.328,92.,12 if not j%2 else 11,.017,(6,22),SEATED)
        spot(s,-2.804,4.862,-75.,11 if not j%2 else 12,.02,(6,21),TALK)
    s.scene.stats['bunks']+=16

@lru_cache(maxsize=4)
def workstation(k):
    g,b=Mesh(),Mesh()
    if k==3:
        cap(g,0,PLASTER,0.,.0,.0,2.581,.862,1.078)
        box(g,4,SUEDE,.0,.0,1.102,2.687,.974,.079)
        box(b,4,CAMEL,0.,-.439,.51,2.456,.049,.818)
        till(b,.161,.16,1.141)
        for i in range(4):
            box(b,69,CREAM,-.781,-.042,1.152+i*.029,.393,.213,.031)
        return g,b
    cap(g,4,TEAK,0.,.0,.727,2.254,.885,.066)
    for a in (-1,1):
        cap(g,68,IRON,a*.947,.0,.0,.214,.729,.728)
    cap(g,69,ZINC_GRAY,-.679,.094,.043,.532,.699,.674)
    for i in range(3):box(b,68,IRON,-.679,.458,.209+.211*i,.24,.038,.036)
    # Screen, keyboard, files and a revolving task chair.
    box(g,69,BLACK,.117,-.183,.822,.441,.246,.036)
    box(g,68,IRON,.117,-.181,1.003,.078,.122,.374)
    box(g,69,IRON,.117,-.117,1.197,.681,.117,.417)
    box(b,69,(.036,.114,.12),.117,-.051,1.197,.623,.016,.379)
    box(b,69,BLACK,.114,.19,.827,.533,.169,.047)
    for i in range(6):
        box(b,69,CREAM,-.048,.0,1.279-.036*i,.224+.057*cos(i),.011,.008)
    for i in range(4):
        box(b,69,(MOSS,SIGNAL,NAVAL,CAMEL)[(i+k)%4],-.931+i*.083,-.183,.983,.071,.284,.38)
    for x in (-.198,.198):
        for y in (.728,1.119):
            cap(g,68,IRON,x,y,.0,.036,.035,.466)
    cap(g,51,KELP,.0,.919,.426,.518,.491,.067)
    box(g,51,BASALT,.0,1.147,.761,.511,.067,.514)
    return g,b

def desk(s,k):
    g,d=workstation(k)
    s.put(g,10,True);s.put(d,3)

def staffroom(s,k):
    for i in range(3):
        for a in (-1,1):
            x=a*2.258
            desk(s.sub(x,1.29+2.176*i),(i+k)%3)
            if (i+k+a)%3==0:
                spot(s,x,2.211+2.176*i,-90.,12 if a<0 else 11,.011,DAILY,SEATED)
        u=s.sub((i-1)*1.239,8.653)
        g,d=locker((k+i)%4)
        u.put(g,10,True);u.put(d,3)
    s.scene.stats['duty_desks']+=6

@lru_cache(maxsize=3)
def dining(n):
    g,b=Mesh(),Mesh()
    box(g,4,WOOD,0.,0.,.783,2.676,.976,.079)
    for a in (-1,1):
        for x in (-1.11,1.11):
            cap(g,68,IRON,x,a*.362,0,.096,.086,.757)
            cap(g,68,MOSS,x,a*.928,0,.13,.291,.481)
        cap(g,4,TEAK,0.,a*.928,.426,2.674,.411,.072)
        for i in range(3):
            x=(i-1)*.827
            if (i+n+a)%3:
                tube(b,22,PLASTER,(x,a*.249,.819),(x,a*.249,.875),.116,9,.148)
                tube(b,69,(.319,.23,.093),(x,a*.249,.871),(x,a*.249,.889),.118,9)
                tube(b,68,BRUSH,(x+.263,a*.224,.826),(x+.263,a*.224,.932),.049,8,.056)
                box(b,4,TEAK,x-.223,a*.222,.837,.043,.293,.027)
    return g,b

def messroom(s,n):
    for j in range(3):
        for a in (-1,1):
            y=1.734+2.701*j
            t=s.sub(2.059*a,y)
            g,d=dining((n+j)%3)
            t.put(g,10,True);t.put(d,3)
            for i in (0,1):
                if (i+j+n*a)%3==0:continue
                for interval in ((6,9),(11,14),(17,20)):
                    spot(t,(i-.5)*.83,.927*a,-90.*a,12 if j%2 else 11,.01,interval,CHAT if i else SEATED)
    s.scene.stats['mess_places']+=36

def classroom(s):
    g,b=Mesh(),Mesh()
    box(g,68,OLIVE,.0,8.828,1.84,6.019,.158,2.063)
    box(b,69,CREAM,.0,8.731,1.84,5.873,.061,1.936)
    for i in range(5):
        for j in range(4):
            x=1.64*(j-1.5);y=1.136+i*1.099
            cap(g,4,TEAK,x,y,.692,1.337,.588,.065)
            cap(g,68,BASALT,x,y,.011,.227,.452,.699)
            box(g,51,CAMEL,x,y-.471,.441,.446,.428,.078)
            cap(g,68,IRON,x,y-.476,.0,.121,.282,.431)
            cap(g,69,OLIVE,x,y-.674,.439,.441,.062,.436)
            if i%2:box(b,69,LINEN,x+.212,y,.768,.328,.274,.016)
            if (i*7+j)%5<2:spot(s,x,y-.454,90.,11+i%2,.013,(9,16),SEATED)
    for x in (-1.024,1.181):
        cap(g,68,IRON,x,7.188,.0,.13,.573,1.045)
    box(g,4,TEAK,.0,7.188,1.043,2.983,.746,.079)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(0.,8.668,1.989),'海 上 搜 救   /   业务学习',4.031,.774,'#f6f3df','#294636',style='plain',material=68)
    spot(s,.193,7.922,-90.,12,.031,(9,16),TALK)
    s.scene.stats['briefing_places']+=20

@indoor
def block(s,k,title,subtitle,levels=2):
    """44 x 17.5 m entry gallery. Open ground floor and return stair."""
    p=s.scene
    depth=17.49
    stair_y=11.339
    paint=(PLASTER,CAMEL,KELP,CREAM)[k]
    brick=(.39,.208,.131)
    s.block(0.,depth*.5,44.245,depth,levels*H+.832)
    footprint(s,0.,3.837,3.201,9.561,2,1,1)
    footprint(s,0.,5.314,39.069,2.193,2,1,1)
    footprint(s,0.,-.032,3.032,2.581,2,0,1)
    off=.078
    t=s.sub(0.,0.,off)
    for i in range(levels):
        f=t.sub(0.,0.,H*i)
        g,b=Mesh(),Mesh()
        for a in (-1,1):
            x=a*22.
            box(g,1,brick,x,depth*.5,H*.5,.282,depth,H)
            for u in np.linspace(.47,depth-.47,5):
                box(g,0,CAMEL,x+a*.123,u,H*.5,.244,.518,H)
            for y in (-.18,depth+.18):drain(b,21.72*a,y,.0,H,1 if y>0 else -1)
        # Horizontal concrete band, brick plinth, thermally broken windows.
        for j,y in enumerate((.0,depth)):
            sign=j*2-1
            for a in (-1,1):
                for bay in range(5):
                    x=a*(4.46+bay*3.83)
                    window(g,b,51,paint,x-1.356,x+1.356,y,.0,.943,2.811,sign,MOSS,True,((bay+i*2+k)*5)%4)
                    for side in (-1,1):
                        wall(g,1,brick,x+side*1.642-.295,x+side*1.642+.295,y)
                    cap(g,0,STONE,x,y+sign*.074,.0,3.883,.171,.439)
                    cap(b,9,KELP,x,y+sign*.147,3.429,3.829,.216,.178)
                u=a*2.346
                cap(g,0,CAMEL,u,y,.0,.619,.371,H)
            if not i and not j:door(g,b,1,brick,0.,y,.0,4.227,MOSS,3.146)
            else:window(g,b,51,paint,-2.151,2.151,y,.0,1.016,3.032,sign,OLIVE,False,1)
        def slab(x,y,w,d):
            cap(g,52,TILE,x,y,-.237,w,d,.237)
        if i==0:slab(.0,depth*.5,44.261,depth+.163)
        else:
            slab(.0,stair_y*.5,44.166,stair_y)
            for a in (-1,1):
                slab(a*11.864,(stair_y+depth)*.5,20.52,depth-stair_y)
                cap(g,68,MOSS,1.64*a,stair_y+2.487,.0,.107,4.971,1.16)
            slab(.0,16.85,3.243,1.482)
            cap(g,51,KELP,.0,stair_y+4.811,.0,3.329,.132,1.238)
        if i<levels-1:
            stair(g,b,.0,stair_y,.0,22,MOSS)
            for a in (-1,1):cap(g,51,paint,a*1.693,stair_y+2.533,.0,.203,5.448,H)
            trace(f,'b%dlevel%d'%(k,i),[(-.813,10.746,.012),(-.813,stair_y,.01),
                (-.813,stair_y+3.256,1.838),(-.813,stair_y+3.924,1.838),(.813,stair_y+3.924,1.838),
                (.813,stair_y+3.256,1.838),(.813,stair_y,3.671),(.813,10.902,3.671)])
        for a in (-1,1):
            # The front gallery remains open along the full length.
            for j in range(2):
                x=a*(7.391+9.416*j)
                for v in (-1,1):
                    cap(g,51,PLASTER,x+v*2.822,8.196,.0,3.82,.202,H)
                door(g,b,51,PLASTER,x,8.196,.0,1.913,MOSS)
                cap(g,51,PLASTER,x+a*4.713,12.762,.0,.189,9.137,H)
                room=f.sub(x,8.196)
                key=k*28+i*4+j+int(a>0)*2
                if k==0:
                    if i==1 and j==0 and a<0:classroom(room)
                    else:staffroom(room,key)
                    label='值班室' if not i else '事务室' if j else '学习室'
                elif k==3:
                    if i==0:messroom(room,key)
                    else:staffroom(room,key)
                    label='就餐区' if not i else '文体室'
                else:
                    sleeping(room,key,j==0 or i==0)
                    label='宿舍'
                named(room.sub(0.,-.168,2.724),label,1.156,.346,'#304137',material=68,style='plain')
                if i==0:footprint(room,0.,1.018,1.584,4.474,2,1,1)
            cap(g,51,PLASTER,a*2.648,12.814,.0,.227,9.297,H)
            for x in (4.612,10.236,17.193):
                box(b,67,GLINT,a*x,5.261,3.29,1.871,.442,.106)
                box(b,67,GLINT,a*x,12.41,3.29,1.916,.391,.102)
            if k==0 and i==0:
                for x in (5.912,8.531):desk(f.sub(x*a,2.951),3)
                spot(f,5.77*a,3.913,-90.,12 if a<0 else 11,.017,ALL,TALK)
                named(f.sub(7.278*a,2.917,2.611),'来访登记' if a<0 else '值勤服务',3.412,.611,'#264932',material=68)
            else:
                for j in range(5):
                    t1=f.sub((4.727+j*1.33)*a,1.331,.0,pi)
                    q,v=locker(j%4);t1.put(q,10,True);t1.put(v,3)
            seats(f.sub(16.375*a,2.019,.01,pi),6,0,0)
            spot(f,15.276*a,2.251,90.,12 if a<0 else 11,.03,DAILY,SEATED)
            walk(f,3.191*a,5.296,18.43*a,5.296,.015,12 if a>0 else 11,DAILY)
        f.put(g,10,True);f.put(b,1)
        trace(f,'b%dcorridor%d'%(k,i),[(-19.,5.401,.007),(19.,5.401,.008)])
    z=levels*H+off
    g,b=Mesh(),Mesh()
    cap(g,0,TILE,.0,depth*.5,z-.215,44.692,depth+.6,.241)
    parapet(g,CAMEL,.0,depth*.5,z,44.517,depth+.426,.558)
    if k in (1,2):
        pitched(g,b,.0,depth*.5,z+.611,45.937,depth+1.42,2.946,MOSS,55,OLIVE,3.246)
    else:
        for j in range(4):
            frame,tiny=aerials.antenna((j+k)%5)
            mast=s.sub(-16.713+j*11.631,depth-1.774,z+.061,.71*j)
            mast.put(frame,11);mast.put(tiny,1)
        for a in (-1,1):
            cap(g,55,KELP,a*9.412,depth*.5,z,4.25,4.619,1.581)
            for j in range(8):box(b,68,IRON,a*9.412,depth*.5-2.32,z+.215+j*.141,3.689,.041,.057)
    cap(g,0,CAMEL,0.,-2.087,3.32,11.561,4.483,.351)
    for a in (-1,1):
        cap(g,1,brick,a*5.074,-3.627,.0,.66,.684,3.383)
        cap(b,67,GLINT,a*2.374,-2.09,3.206,1.863,.473,.096)
    cap(g,68,OLIVE,.0,-4.291,3.314,11.689,.183,.425)
    named(s.sub(.0,-4.474,4.145),title,11.236,1.721,'#23392e',second=subtitle,material=68,kind=11)
    s.put(g,10,True);s.put(b,1)
    trace(s,'b%dentrance'%k,[(.0,-5.615,.073),(.0,.011,.091),(.0,10.827,.093)])
    p.stats['garrison_levels']+=levels
