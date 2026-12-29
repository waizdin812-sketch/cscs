"""Fishermen's wharf. A timber catwalk links the boats at the outside
of each working port to an ice and auction hall on the concrete apron."""
from marine import *
from porttown import trace
from visitors import PRODUCE
import freight,wirework

SALMON=(.756,.232,.132)
SILVER=(.49,.542,.526)
TUSK=(.703,.666,.53)
WINE=(.443,.076,.031)
SEAFOAM=(.212,.399,.365)
SHADOW=(.046,.089,.093)
FILLET=(.801,.449,.331)

@lru_cache(maxsize=4)
def catch(k):
    g=Mesh()
    # A small fish, laid on its side, silver belly, darker back, a
    # pair of gill markings and separate tail, dorsal and pectoral fins.
    top=(OCEAN,GRIP,WAVE,SALMON)[k]
    a=.96 if k%2 else 1.16
    b=1. if k!=2 else .819
    rows=[(-.174,.013,.014),(-.151,.037,.023),(-.109,.061,.031),(-.031,.065,.037),(.057,.052,.033),(.122,.02,.019),(.147,.012,.011)]
    start=g.start(68)
    def p(i,j):
        x,r,q=rows[i]
        return (x*a,r*b*cos(j*pi/4),q*sin(j*pi/4))
    for i in range(6):
        for j in range(8):
            c=top if j<=1 or j>=6 else SALT if 3<=j<=4 else SILVER
            g.face(68,c,[p(i,j),p(i,j+1),p(i+1,j+1),p(i+1,j)])
    g.curve(68,start,.412)
    for sign in (-1,1):
        g.face(69,top,[(.121*a,.0,.001),(.219*a,.051*sign,.0),(.19*a,.0,.003)],normal=(0,0,1))
    g.face(69,top,[(-.07*a,.043*b,.009),(.034*a,.114*b,.003),(.014*a,.038*b,.011)],normal=(0,0,1))
    g.face(69,top,[(-.06*a,.011,.037),(-.021*a,.04,.054),(.019*a,.012,.033)],normal=(0,0,1))
    tube(g,22,BLACK,(-.128*a,.019,.019),(-.128*a,.019,.031),.011,7)
    tube(g,68,TUSK,(-.129*a,.021,.031),(-.129*a,.021,.036),.004,6)
    tube(g,69,TAR,(-.076*a,-.028,.03),(-.082*a,.028,.031),.005,5)
    return g

@lru_cache(maxsize=6)
def tray(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(WAVE,OXIDE,PILOT,SALT,GRIP,OCEAN)[k]
    box(g,69,c,0.,.0,.038,.975,.703,.076)
    for a in (-1,1):
        box(g,69,c,.0,a*.331,.136,.976,.043,.202)
        box(g,69,c,a*.463,.0,.136,.046,.703,.202)
        box(b,69,c,.0,a*.34,.231,1.011,.068,.057)
        box(b,69,c,a*.468,.0,.231,.077,.693,.058)
        box(b,68,SHADOW,.0,a*.353,.166,.194,.019,.061)
        for j in range(7):box(b,69,c,-.418+.138*j,a*.361,.107,.023,.024,.176)
    if k<4:
        box(b,22,SALT,.0,.0,.127,.875,.613,.098)
        rng=np.random.default_rng(k+104)
        for _ in range(44):
            x,y=rng.uniform([-.419,-.288],[.419,.288])
            box(d,22,tint(FOAM,float(rng.uniform(.767,1.11))),x,y,.172,*rng.uniform(.021,.063,3))
    return g,b,d

def crate(t,k):
    g,b,d=tray(k)
    t.put(g,10,True);t.put(b,1);t.put(d,3)
    if k<4:
        for i in range(2):
            for j in range(4):
                turn=(k+3*j+i*5)*pi+.102*sin(j*5.61+k)
                t.sub(-.201+.403*i,-.215+.144*j,.215+.017*cos(4.*j+k),turn).put(catch(k),3)

@lru_cache(maxsize=3)
def basket(colour):
    g,b=Mesh(),Mesh()
    tube(g,69,colour,(0.,0.,.0),(.0,.0,.475),.288,12,.352)
    for i in range(12):
        a=i*pi/6
        tube(b,69,SALT,(.279*cos(a),.279*sin(a),.062),(.358*cos(a),.358*sin(a),.462),.011,6)
    ring(b,.0,.0,.483,.355,.026,HEMP,flat=True)
    tube(b,68,WAVE,(0.,0.,.477),(0.,0.,.489),.328,12)
    return g,b

@lru_cache(maxsize=3)
def lobstercage(k):
    g,b=Mesh(),Mesh()
    c=(TAR,HEMP,GRIP)[k]
    for x in (-.661,-.31,.0,.31,.661):
        for j in range(8):
            def top(i):return (x,.411*cos(i*pi/8),.074+.438*sin(i*pi/8))
            tube(g,68,GRIP,top(j),top(j+1),.019,5)
        box(g,68,GRIP,x,.0,.055,.029,.783,.044)
    for j in range(14):
        a=j*pi/13
        y=.411*cos(a);z=.074+.438*sin(a)
        tube(b,68,c,(-.666,y,z),(.655,y,z),.007,5)
    box(g,4,WOOD,.0,.0,.025,1.38,.86,.042)
    for side in (-1,1):
        for inn in (1.,-1.):
            tube(g,68,c,(.672*side,.31*inn,.0),(.349*side,.0,.228),.023,6)
    return g,b

def pots(s,k,high=2):
    for i in range(high):
        a,b=lobstercage((k+i)%3)
        t=s.sub(0.,0.,i*.491,.032*i)
        t.put(a,10,True);t.put(b,3)
    footprint(s,.0,.0,1.226,.742,0)

def sales(t,k):
    g,b,d=Mesh(),Mesh(),Mesh()
    for sign in (-1,1):
        box(g,68,BRUSH,1.631*sign,.0,.376,.172,.666,.732)
        for a in (-1,1):
            box(b,68,SILVER,1.667*sign,a*.379,.373,.043,.058,.717)
            tube(b,68,TAR,(1.531*sign,a*.294,.035),(1.531*sign,a*.294,.143),.079,8)
        box(b,4,GRIP,.0,sign*.292,.147,3.311,.051,.112)
        box(b,4,GRIP,.0,sign*.336,.551,3.327,.044,.081)
    box(g,68,SILVER,.0,.0,.759,4.012,.915,.114)
    box(g,69,SHADOW,.0,-.383,.419,3.991,.079,.551)
    box(g,68,SILVER,.0,2.827,.895,3.748,.742,.146)
    for sign in (-1,1):box(g,68,BRUSH,sign*1.664,2.817,.446,.145,.618,.892)
    # Scale with digital readout, knife block and chopping board behind.
    box(g,69,SALT,1.631,.0,.952,.612,.53,.242)
    box(b,68,BRUSH,1.631,.0,1.079,.586,.487,.082)
    box(b,69,TAR,1.631,-.273,.936,.441,.023,.098)
    for i in range(9):
        box(d,66,(.039,.771,.236),1.474+i*.037,-.29,.94,.018,.016,.063 if i%2 else .045)
    for i in range(2):
        tube(b,4,WOOD,(.519+i*1.031,2.819,.964),(.519+i*1.031,2.819,1.094),.293,11)
        box(b,69,BLACK,.645+i*1.031,2.821,1.168,.208,.058,.072)
        box(b,68,BRUSH,.428+i*1.031,2.821,1.163,.227,.04,.115)
    for j in range(3):
        x=-1.427+j*1.063
        crate(t.sub(x,.0,.827,.021*sin(j+k)),(k+j)%4)
    t.put(g,10,True);t.put(b,1);t.put(d,3)
    named(t.sub(.0,-.431,.436),['鲜 鲈   ·   活 鱼','当 日 船 货','冰 鲜 水 产',
              '阿 莲 鱼 档','直 捕 海 货','渔 家 海 产'][k%6],3.096,.463,'#163a41'if k%2 else '#7d2f1d',material=68,style='plain')
    if k%2:
        crate(t.sub(-1.181,2.838,.977),5)
    else:
        a,b=basket(WAVE)
        t.sub(-1.371,2.883,.977).put(a,10,True);t.sub(-1.371,2.883,.977).put(b,3)
    spot(t,-.249,1.076,-91.,(16,18,6,20)[k%4],.01,PRODUCE,TALK)
    spot(t,1.031,-1.329,119.,-1,.018,PRODUCE)
    if k%3:spot(t,-.246,-.927,91.,-1,.016,PRODUCE,TALK)
    footprint(t,.0,.0,3.875,.879,0)
    t.scene.stats['fish_stands']+=1

def shed(t,n,east):
    # Open-sided fish market with a raised light strip, timber rafters
    # and gutters discharging on the dock side. Sales face the centre.
    w=5.876
    half=n*w*.5
    g,b,d=Mesh(),Mesh(),Mesh()
    metal=WAVE if east else WINE
    for a in (-1,1):
        # Weathered gutters with laps and daylight under the monitor.
        for y0,y1,z0,z1,m,c in ((.0,1.516,7.526,6.796,55,metal),
                                    (1.169,1.169,6.797,5.767,70,GLASS),
                                    (1.169,8.029,5.767,4.197,55,metal)):
            sign=1 if a>0 else -1
            pts=[(-half-.674,a*y0,z0),(half+.674,a*y0,z0),(half+.674,a*y1,z1),(-half-.674,a*y1,z1)]
            g.face(m,c,pts[::sign])
            g.face(m,tint(SALT,.821)if m!=70 else GLASS,[(x,y,z-.076)for x,y,z in pts[::-sign]])
            box(g,68,SALT,.0,a*y1,z1-.094,half*2+1.438,.174,.243)
            for v in [0.266,.583,.804]:
                box(b,4,WOOD,.0,a*(y0*(1.-v)+y1*v),z0*(1.-v)+z1*v-.146,half*2+1.196,.116,.136)
        box(g,68,GRIP,.0,a*8.034,4.083,2*half+1.471,.276,.314)
        for x in (-half,half):
            tube(g,68,GRIP,(x,7.981*a,4.122),(x,7.981*a,.261),.092,8)
            for z in (.531,2.352,3.899):tube(d,68,TAR,(x,a*7.981,z),(x,a*7.981,z+.083),.122,8)
        for i in range(n+1):
            x=(i-n*.5)*w
            cap(g,0,STONE,x,6.821*a,.0,.596,.548,.818)
            box(g,4,TEAK,x,6.821*a,2.612,.228,.257,3.752)
            box(g,4,WOOD,x,.0,4.211,.288,14.681,.261)
            g.beam(4,WOOD,(x,8.172*a,4.031),(x,1.102*a,5.647),.226,.318,(1,0,0))
            box(g,4,WOOD,x,a*1.146,5.631,.187,.231,2.643)
            for v in (3.672,6.643):
                b.beam(4,WOOD,(x,a*1.16,4.263),(x,a*v,5.936-.228*v),.132,.167,(1,0,0))
            b.beam(4,TEAK,(x,a*6.821,2.541),(x,a*4.982,4.12),.207,.179,(1,0,0))
            for z in (1.019,1.264,2.616,3.82):
                box(d,68,TAR,x,6.821*a,z,.259,.291,.069)
        for j in range(n):
            x=(j-.5*n+.5)*w
            if n>4 and j==2:continue
            v=t.sub(x,2.46*a,.0,.0 if a>0 else pi)
            sales(v,j+int(a>0)*3+east)
            lightwell(t.sub(x,2.296*a,3.263),3.474,2.164)
            for u in (-1,1):
                box(b,68,SALT,x+u*2.413,a*2.463,2.134,.089,.083,4.237)
            if (j+a)%2==0:pots(t.sub(x+1.391,6.652*a,.0,.076),j)
            if j==1:
                crate(t.sub(x-.835,a*6.298,.0,.123),4)
                crate(t.sub(x-.831,a*6.295,.241,.134),5)
    for sign in (-1,1):
        label='潮 汐 水 产   /   FISH   MARKET' if east else '西 南 鱼 市    ·    早 市'
        named(t.sub(half*sign,.0,4.985,pi*.5*sign),label,8.416,1.339,
              '#0f3e4c' if east else '#743323',style='transit',material=68,kind=11)
        for j in range(3):
            u=t.sub(sign*(half+1.132+j*.823),4.176*sign,.0,.071)
            a,c=basket(WAVE if not j%2 else WINE)
            u.put(a,10,True);u.put(c,3)
    t.put(g,10,True);t.put(b,11);t.put(d,3)
    walk(t,-half+.16,.468,half+.143,.472,.011,16,PRODUCE)
    walk(t,-half+1.587,-.677,half-.344,-.673,.015,-1,PRODUCE)
    trace(t,'market'+str(int(east)),[(-half-1.327,.0,.0),(half+1.34,.0,.0)])

def timber(s,side):
    g,b,d=Mesh(),Mesh(),Mesh()
    # A narrow tongue protrudes past the old pier face. The primary
    # beams and pile bents continue to the seawall under the planks.
    x=128.*side
    t=s.sub(x,-5.113,.0)
    cap(g,4,TEAK,.0,.0,-.659,46.173,38.338,.727)
    cap(g,9,TAR,.0,18.946,-3.842,46.173,.399,3.71)
    for i in range(9):
        u=-21.936+i*5.489
        for j in range(7):
            v=-18.872+j*5.991
            tube(g,9,TEAK,(u,v,-6.35),(u,v,-.24),.371,9,.323)
            tube(g,9,IRON,(u,v,-1.332),(u,v,-1.136),.363,9)
            if j<6:
                g.beam(4,WOOD,(u,v,-3.683),(u,v+5.981,-.589),.278,.242,(1,0,0))
        box(g,4,TEAK,u,.0,-.777,.441,38.289,.428)
    for v in (-18.78,-6.371,6.82,18.816):
        box(g,4,WOOD,.0,v,-.753,46.371,.404,.393)
    for j in range(7):
        for i in range(114):
            u=(j-3)*6.594
            v=-19.+i*.336
            c=tint(WOOD,.715+.229*cos(j*37.3+i*2.763)+.238*sin(i*.063))
            patchtop(b,4,c,u,v,.076,6.575,.324)
            if i%3==0:
                for sign in (-1,1):
                    patchtop(d,9,TAR,u+sign*3.173,v,.081,.039,.038)
    for j in range(8):
        u=-20.668+j*5.921
        v=-19.029
        tube(g,4,TEAK,(u,v,-4.628),(u,v,1.103),.204,9,.178)
        tube(b,69,SALT,(u,v,.873),(u,v,1.123),.19,9)
        ring(b,u,v-.311,-1.611,.642,.181,TAR)
        rope(b,(u,v-.271,-.921),(u,v,.76),.069,.03)
        if j%2: bollards(t.sub(u+.863,v+1.024,.09))
    rail(g,(side*22.773,-18.87),(side*22.773,18.671),.087)
    t.put(g,10,True);t.put(b,11);t.put(d,1)
    footprint(s,x,-5.113,46.139,38.287,2,0,1)
    for j in range(2):
        boatx=side*(117.393+j*20.437)
        q=s.sub(boatx,-27.964,-3.668,0. if (j==0)==(side==1) else pi)
        vessel(q,(j+(0 if side<0 else 2))%4)
        m=Mesh()
        for a in (-1,1):
            rope(m,(a*5.18,1.64,1.582),(a*8.033,5.437,4.031),.619,.047,7)
        s.sub(boatx,-27.964,-3.668).put(m,1)
    vessel(s.sub(side*83.341,-22.631,-3.664,.024 if side<0 else pi+.034),0 if side<0 else 3)
    for j in range(6):
        pots(s.sub(side*(111.197+j*4.269),-18.463,.076,j*.097),j,1+j%3)
        if j%2==0:
            crate(s.sub(side*(110.208+j*4.268),-18.134,.079,.078),j%4)
            a,q=basket(WAVE)
            v=s.sub(side*(110.811+j*4.269),-16.718,.075)
            v.put(a,10,True);v.put(q,3)
    for j in range(3):
        x=side*(110.323+9.654*j)
        spot(s,x,-21.845,-91.,6 if j%2 else 16,.092,PRODUCE)
        spot(s,x+.468,-20.899,-119.,17,.094,PRODUCE,TALK)
    for x in (109.721,133.617,146.713):
        lamp(s.sub(x*side,-13.227,.085),1,1.119)
    trace(s,'wharf'+str(int(side>0)),[(side*90.,-10.474,.044),(side*144.,-10.474,.081)])

def fishery(p):
    for j in (4,5):
        east=j==5
        d=1 if east else -1
        s=p.sites[j][1]
        timber(s,d)
        n=5 if east else 6
        yards.jointed(s,82.*d,3.21,n*5.876+2.44,17.553,60,(.412,.391,.341),.079,2.161)
        shed(s.sub(82.*d,3.217,.09),n,east)
        # Ice house and chandlery, market vans face a through service lane.
        from junction import snack
        yards.surface(s,127.994*d,18.443,46.093,9.088,60,STONE,.063)
        for x,txt,kind in ((112.893,'港口补给','mart'),(123.633,'码头饭堂','diner')):
            v=s.sub(x*d,8.612,.098,pi)
            snack(v,txt,'OPEN  05 : 00    /    20 : 00',kind,9.164,9.261,1 if kind=='diner' else 2)
        for i in range(3):
            freight.pallet(s.sub((126.101+3.919*i)*d,-6.168,.091,i*.1),i)
            pots(s.sub((111.729+3.121*i)*d,-5.253,.076,i*-.262),i)
        freight.forklift(s.sub(136.27*d,-2.845,.08,.697),1,1)
        for i in range(3):
            park(s,d*(102.316+i*7.432),17.339,3.33*i,4+i,.093)
        for i in range(6):
            x=d*(63.941+i*7.322)
            park(s,x,16.347,85.+5.371*cos(i),1+i,.082)
        yards.lane(s.sub(d*98.273,21.109),83.291,4.677,.069,arrows=False,paint=None)
        for x in (61.,76.,90.,108.,134.):
            lamp(s.sub(x*d,12.757,.081),1)
        for x in (64.127,92.468):
            walk(s,d*x,-12.782,d*(x+9.727),-12.784,.044,6,PRODUCE)
            spot(s,d*x,-7.428,-116.,19,.051,PRODUCE)
            spot(s,d*x-.503,-8.438,61.,16,.05,PRODUCE,TALK)
        walk(s,d*57.318,-8.362,d*42.574,-8.361,.054,-1)
        trace(s,'fish'+str(j),[(d*36.777,-9.672,.042),(d*58.983,-9.672,.047),(d*58.992,3.217,.042),(d*82.,3.217,.113)])
