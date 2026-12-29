"""Beizhu intermodal hall. B1 and M1 use their own live time tables.
Local +X faces the coach bays and -Y the transfer square.
"""
from citywork import *
from coach import parked
from visitors import walk,park,spot,SEATED,TALK,CHAT,DAILY,ALL
from shopfit import till,indoor
from waybill import print_at

TEAL=(.021,.147,.157)
CLAY=(.62,.214,.051)
FLAX=(.686,.635,.482)
INK='#0b414a'
NAVY='#142936'
PANEL=(.741,.723,.665)
TIME='#ffd15b'

def pane(s,w,h,plinth=.26):
    g,b=Mesh(),Mesh()
    parts=max(1,round(w/1.816))
    if plinth:cap(g,0,TILE,0,0,0,w,.26,plinth)
    box(g,19,GLASS,0,0,(plinth+h)*.5,w,.046,h-plinth)
    for x in np.linspace(-w*.5,w*.5,parts+1):
        cap(g,20,TEAL,x,0,0,.111,.218,h)
        for z in (.117,h*.493):
            box(b,20,ALLOY,x,-.117,z,.112,.04,.057)
    for z in (.92,1.125,2.868,h-.134):
        if z<h:box(b,20,TEAL,0,0,z,w,.168,.083)
    for z in (1.447,1.511):
        box(b,59,SHELL,0,-.041,z,w,.014,.032)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0,0,w,.441,0)

def suitcase(s,index):
    s.put(baggage(index%5),3)

@lru_cache(maxsize=5)
def baggage(k):
    b=Mesh()
    h=.51+.048*(k%4)
    c=(INDIGO,ALLOY,PLUM,BLACK,AQUA)[k]
    box(b,59,c,0,0,h*.5+.073,.416,.272,h)
    for i in range(-3,4):
        box(b,59,c,i*.049,-.139,h*.52+.062,.027,.044,h*.87)
    for a in (-1,1):
        tube(b,20,BLACK,(a*.151,-.129,.066),(a*.151,-.067,.066),.061,7)
        box(b,20,BRUSH,a*.103,.098,h+.266,.021,.022,.398)
        box(b,20,BLACK,a*.188,0,.13,.051,.278,.068)
    box(b,20,BLACK,0,.097,h+.461,.259,.044,.049)
    box(b,22,CREAM,.166,-.15,h+.002,.093,.028,.128)
    return b

@lru_cache(maxsize=4)
def row(n,variant):
    g,b=Mesh(),Mesh()
    color=(TEAL,CLAY,BLUE,SHELL)[variant]
    for j in range(n):
        x=(j-(n-1)*.5)*.597
        box(g,59,color,x,-.019,.433,.541,.497,.118)
        b.beam(59,color,(x,.163,.363),(x,.284,.972),.55,.079,(1,0,0))
        for a in (-1,1):
            b.beam(20,BRUSH,(x+a*.235,.2,.317),(x+a*.235,.341,.966),.038,.044,(1,0,0))
        if j==0 or j==n-1:
            cap(g,20,BRUSH,x,0,.02,.091,.148,.391)
            cap(b,20,ALLOY,x,0,.016,.112,.561,.051)
    box(g,20,IRON,0,0,.33,n*.597,.176,.11)
    for x in np.arange(n+1)*.597-n*.2985:
        box(b,20,BRUSH,x,.154,.482,.036,.049,.366)
        box(b,20,BLACK,x,-.016,.68,.048,.412,.057)
    return g,b

def seats(s,n=5,variant=0,mask=5,hours=DAILY):
    g,b=row(n,variant%4)
    s.put(g,10,True);s.put(b,3)
    footprint(s,0,0,n*.597,.773,0)
    for j in range(n):
        if (mask>>j)&1:
            spot(s,(j-(n-1)*.5)*.597,-.053,-90.,z=.037,clip=SEATED if not j%2 else CHAT,hours=hours)
    if mask%3!=1:suitcase(s.sub(n*.2985+.375,.107,.019,-.194),mask)

def roofline(s):
    """Two shallow barrel vaults separated by a monitor over the aisle."""
    g,e=Mesh(),Mesh()
    def canopy(x):
        if abs(x)<1.552:return 7.919-.044*x*x
        return 5.612+1.344*(1.-((abs(x)-9.03)/7.51)**2)
    rows=[-1.38,4.124,10.12,16.14,21.877]
    for v in (0,-1,1):
        if v==0:curve=np.linspace(-1.532,1.532,5)
        else:curve=v*np.linspace(1.579,16.514,15)
        for a,c in zip(curve,curve[1:]):
            zh,zt=canopy(a),canopy(c)
            for p,q in zip(rows,rows[1:]):
                # Daylight strips face the north sky, with reachable
                # opaque gutters at the feet of each vault.
                glass=(v==0 or (7.34<abs(a)<8.68)) and p>0.
                m,col=(19,GLASS) if glass else (55,PANEL)
                deck=np.array([(a,p,zh),(a,q,zh),(c,q,zt),(c,p,zt)])
                g.face(m,col,deck,normal=(0,0,1))
                g.face(m if glass else 51,GLASS if glass else PANEL,deck-[0.,0.,.147],normal=(0,0,-1))
                e.beam(20,BRUSH,(a,p,zh+.019),(a,q,zh+.019),.052,.081,(1,0,0))
            for y in rows:
                e.beam(20,TEAL,(a,y,zh-.182),(c,y,zt-.182),.174,.224)
                e.beam(20,TEAL,(a,y,zh-.634),(c,y,zt-.634),.134,.181)
                e.beam(20,BRUSH,(a,y,zh-.207),(c,y,zt-.627),.064,.067)
            for y in (.114,20.571):
                g.face(19,GLASS,[(a,y,5.394),(a,y,zh-.122),(c,y,zt-.122),(c,y,5.394)],
                       normal=(0,1 if y>10 else -1,0))
                cap(e,20,TEAL,a,y,5.294,.101,.188,zh-5.347)
    for a in (-1,1):
        cap(g,19,GLASS,a*1.567,10.322,5.594,.037,23.126,2.17)
        box(e,20,TEAL,a*1.537,10.22,7.637,.19,23.468,.267)
        box(g,20,TEAL,a*15.898,10.22,5.252,.412,23.373,.491)
        for y in rows:
            box(e,20,BRUSH,a*1.558,y,6.495,.091,.163,2.382)
            tube(e,20,TEAL,(a*15.422,y,4.411),(a*12.714,y,6.012),.084,9)
        for y in (1.249,6.957,13.937,19.848):
            for x in (4.032,10.537):
                zz=canopy(x)
                box(e,67,LAMP,a*x,y,zz-1.319,3.061,.327,.091)
                for b in (-1,1):cap(e,20,IRON,a*x+b*1.21,y,zz-1.292,.028,.028,1.167)
    s.put(g,10,True);s.put(e,1)

def ticketing(s):
    g,b=Mesh(),Mesh()
    cap(g,51,TEAL,0,20.297,0,31.479,.518,5.38)
    for a in (-1,1):
        q=s.sub(a*12.706,18.889)
        cap(g,51,PANEL,a*12.744,18.955,0,5.894,2.402,5.329)
        for i in range(10):box(b,4,WOOD,a*(10.23+.57*i),17.727,2.47,.118,.163,4.947)
    cap(g,51,PANEL,0,16.372,.01,18.274,.918,.991)
    cap(g,0,WHITE,0,16.364,1.001,18.365,1.038,.079)
    cap(g,9,IRON,0,16.371,.006,18.276,.944,.164)
    for j in range(6):
        x=(j-2.5)*3.013
        cap(g,9,BRUSH,x-1.446,16.491,1.013,.074,.15,1.437)
        box(g,19,GLASS,x,16.641,1.947,2.947,.019,1.1)
        box(b,20,BRUSH,x,16.369,1.244,.115,.117,.296)
        till(b,x+.592,16.406,1.08)
        label='综合服务' if j==0 else '退票改签' if j==1 else '售票'
        named(s.sub(x,16.373,2.663),f'0{6-j}     {label}',2.936,.493,INK if j>1 else NAVY)
        if j!=1:spot(s,x,17.433,-90,3+j%2,.022,(5,22),TALK if j%2 else 0)
        if j%3!=2:
            spot(s,x+.093,15.133,83.,z=.022,hours=(7,20))
            suitcase(s.sub(x-.372,14.836,.011,-1.),j)
    for j in range(7):
        x=(j-3.)*3.008
        for y in (13.687,15.234):
            tube(b,20,BRUSH,(x,y,0),(x,y,.067),.209,9)
            tube(b,20,BRUSH,(x,y,.055),(x,y,.973),.035,7)
        box(b,59,CLAY,x,14.454,.878,.023,1.523,.082)
    box(g,20,TEAL,0,16.508,2.69,18.374,.144,.631)
    s.put(g,10,True);s.put(b,3)
    named(s.sub(0,19.966,4.462),'北 铸 客 运 中 心',9.667,1.427,INK,style='plain',second='BEIZHU     •     COACH TERMINAL')
    for a in (-1,1):
        named(s.sub(a*12.81,17.591,3.186),'行李寄存' if a<0 else '候车厅',4.311,.867,NAVY,
              second='BAGGAGE   STORAGE' if a<0 else 'WAITING   HALL')
    footprint(s,0,18.187,31.449,4.554,0)


@indoor
def hall(s):
    s.block(0,10.264,31.714,20.56,7.96)
    footprint(s,0,10.264,31.89,20.686,4,1,1)
    g,b=Mesh(),Mesh()
    cap(g,38,(.504,.457,.383),0,10.193,-.186,31.676,20.738,.186)
    # Swing-clear entrances, a bank of mullions between them, and a
    # continuous axial route from the east forecourt to the two gates.
    for j in (-1,1):
        pane(s.sub(j*9.731,0),11.78,5.406)
        for y,w in ((2.51,4.936),(10.276,4.664),(17.971,4.78)):
            pane(s.sub(j*15.669,y,0,j*pi/2),w,5.381)
        for y in (6.472,14.088):
            cap(g,9,TEAL,j*15.653,y,3.168,.287,3.171,2.241)
            for a in (-1,1):
                cap(g,20,BRUSH,j*15.67,y+a*1.461,0,.319,.147,3.151)
            flag='01    城际候车' if y<9 else '02    西岭客运'
            if j<0:flag='地铁    M1' if y<9 else '出租车   TAXI'
            named(s.sub(j*15.468,y,3.51,-j*pi/2),flag,2.937,.672,NAVY,back=True)
        for x in (j*.686,j*3.823):cap(g,20,TEAL,x,0,0,.211,.338,5.392)
        for i in range(6):box(b,20,ALLOY,j*.673,0,.172+i*.396,.232,.345,.063)
    cap(g,20,TEAL,0,0,3.188,7.801,.213,2.201)
    for j in range(2):
        h=3.927+j*.576
        named(s.sub(0,.225,h,pi),'B1    公交车站      ↑' if j else '←     地铁  M1      /      出租车',6.612,.523,INK,style='transit')
    box(g,59,CLAY,0,-.521,4.958,32.724,1.062,.86)
    box(g,55,PANEL,0,-2.096,4.445,33.027,5.736,.242)
    for x in (-14.191,-6.272,6.272,14.191):
        tube(g,20,BRUSH,(x,-3.071,0),(x,-3.071,4.36),.118,10)
        for j in (-1,1):
            tube(b,20,TEAL,(x,-3.071,2.833),(x+j*1.603,-3.071,4.364),.074,8)
        tube(g,0,STONE,(x,-3.071,0),(x,-3.071,.579),.322,10)
        box(b,66,LAMP,x,-2.733,4.286,2.817,.219,.089)
    box(g,20,TEAL,0,-4.76,4.786,33.243,.519,1.135)
    named(s.sub(0,-5.063,4.877),'北 铸 客 运 中 心     •     BEIZHU    TERMINAL',19.107,1.451,INK,style='plain')
    for x,t in ((-13.218,'M1    ←    地铁'),(13.218,'B1    公交    ↑')):
        named(s.sub(x,-5.067,4.77),t,4.633,.79,INK,style='transit')
    # Group the seats in islands so passengers can line up at the windows.
    for j,x in enumerate((-10.323,-5.491,5.491,10.323)):
        for k,(y,turn) in enumerate(((4.697,0.),(9.008,0.),(9.896,pi),(12.186,pi))):
            activity=(5,8,1,10,0,24,0,0,9,0,16,0,0,0,2,0)[j*4+k]
            seats(s.sub(x,y,.015,turn),5,(j//2+k//2)%2,activity)
    for a in (-1,1):
        cap(b,0,STONE,a*1.876,8.152,.008,.091,16.181,.009)
        for y in (6.581,14.051):cap(b,0,STONE,a*8.741,y,.008,13.576,.092,.009)
        for j in range(18):
            x=a*(3.888+j*.632)
            cap(b,4,WOOD,x,.388,3.863,.132,.193,1.241)
        for v in (1.71,8.26):
            binbox(s.sub(a*14.866,v,.013))
    for x in (-3.11,3.11):
        cap(b,20,IRON,x,8.546,4.467,.038,.041,1.629)
    box(g,9,INK_PANEL,0,8.566,3.936,7.16,.186,1.649)
    named(s.sub(0,8.441,4.32),'发车区     /     DEPARTURES',6.848,.526,NAVY,style='plain')
    named(s.sub(0,8.436,3.616),'K6    城际快线   01      |      K3    西岭客运   02',6.832,.657,NAVY,TIME,style='plain')
    named(s.sub(0,8.695,3.954,pi),'出口    /    EXIT',5.174,.893,INK,style='plain')
    s.put(g,10,True);s.put(b,1)
    ticketing(s)
    roofline(s)
    walk(s,-2.344,-3.416,-2.321,13.899,.019)
    walk(s,2.271,13.034,2.154,-3.61,.02)
    walk(s,15.074,6.443,-15.186,6.418,.016)
    walk(s,-15.189,14.426,12.731,14.206,.019)
    s.scene.stats['transfer_seats']+=80
    s.scene.stats['transfer_windows']+=6

INK_PANEL=(.019,.036,.048)
def bays(s):
    g,b=Mesh(),Mesh()
    for j,y in enumerate((4.6,13.637)):
        cap(g,52,CURB,24.47,y+2.817,-.134,16.991,2.487,.281)
        kerb(b,16.989,y+1.579,15.954,0)
        cap(g,20,TEAL,24.252,y+2.139,4.029,17.641,4.981,.224)
        for x in (18.367,25.363,31.064):
            cap(g,20,TEAL,x,y+3.418,.101,.207,.208,3.977)
            for a in (-1,1):
                b.beam(20,BRUSH,(x,y+3.418,2.638),(x+a*1.658,y+1.687,4.116),.085,.145)
            box(b,66,LAMP,x,y+2.231,3.981,2.849,.226,.096)
        for a in (-1,1):line(b,18.3,y+1.416*a,34.864,y+1.416*a,.12,.021,YELLOW)
        line(b,18.442,y-1.424,18.442,y+1.422,.19,.021,YELLOW)
        parked(s.sub(25.916,y,.019),1+j)
        named(s.sub(21.156,y+3.391,3.271,pi/2),'0%d   /   %s'%(j+1,'城际快线' if j==0 else '西岭客运'),3.105,.786,INK,back=True)
        walk(s,18.866,y+2.513,30.516,y+2.633,.165,(3,4)[j])
        spot(s,24.18,y+3.51,-83.,z=.166,hours=(5,22))
        suitcase(s.sub(23.68,y+3.534,.16),3+j)
        for i in range(5):cap(b,59,MILK,17.201,y+.193*i-1.524,.018,1.657,.121,.021)
        for x in (27.219,27.489,27.759):cap(b,59,GOLD,x,y+1.951,.151,.154,.349,.018)
    s.put(g,10,True);s.put(b,1)
    s.scene.stats['coach_bays']+=2

def guideway(s,points):
    g=Mesh()
    for (x,y),(v,w) in zip(points,points[1:]):
        dx,dy=v-x,w-y
        distance=np.hypot(dx,dy)
        for i in (-.131,-.045,.045,.131):
            a,b=i*dy/distance,-i*dx/distance
            g.beam(59,GOLD,(x+a,y+b,.026),(v+a,w+b,.026),.014,.054,(0.,0.,1.))
    for x,y in points:
        for dx in np.arange(-.152,.18,.076):
            for dy in np.arange(-.152,.18,.076):
                tube(g,59,YELLOW,(x+dx,y+dy,.029),(x+dx,y+dy,.044),.022,6)
    s.put(g,1)

def terminal(p):
    s=Local(p,(2101.,334.,8.284),pi)
    terrace(s,-33.31,35.527,-5.44,24.266,fade=2.6,drop=.388)
    footprint(s,1.,9.659,69.146,30.587,4,0,1)
    g,b=Mesh(),Mesh()
    cap(g,52,CURB,0,9.613,-1.771,34.716,30.516,1.783)
    cap(g,8,ASPHALT,26.377,9.623,-1.771,18.061,30.516,1.771)
    cap(g,52,CURB,-20.323,9.616,-1.771,5.926,30.516,1.771)
    cap(g,8,ASPHALT,-28.681,9.608,-1.771,10.816,30.516,1.771)
    for q in (s.sub(-16.987,-3.14,.025),s.sub(14.391,-3.413,.025)):
        binbox(q,False,TEAL)
    for x in [-23.293,-33.827]:
        kerb(b,x,-5.511,0,30.144,.02)
        line(b,x+(.477 if x<-30 else -.477),-5.331,x+(.477 if x<-30 else -.477),24.359,.12,.019)
    for i in range(3):
        y=1.662+7.91*i
        park(s,-25.118,y,90.,[3,0,3][i])
        line(b,-23.84,y-3.897,-26.392,y-3.897,.124)
        line(b,-26.42,y-3.874,-26.42,y+3.864,.119)
        lamp(s.sub(-22.742,y),1)
        pit(s.sub(-18.822,y+.298,.01),i,5.117)
    for x in (-25.018,25.018):
        for y in (-4.514,22.612):grate(s.sub(x,y,.014))
    # Direct, nearly level B1 to M1 transfer. Front and rear thresholds meet
    # the surveyed lift slabs. The taxi crossing has raised white bars.
    east=Local(p,(2124.,342.218,8.284),0.)
    terrace(east,-11.39,12.442,-2.261,2.569,fade=2.776,drop=.227)
    g2=Mesh()
    # Extend 7.5 cm into the bus plaza. The old 74 mm gap exposed a
    # 23 cm-deep strip of unpaved ground at the turn of the tactile band.
    cap(g2,52,CURB,2.269,0,-.823,28.627,5.626,.825)
    cap(g2,52,CURB,18.766,0,-.819,4.37,5.471,.821)
    for x in np.arange(-.156,10.342,.87):box(g2,59,MILK,x,-.307,.019,.424,3.612,.015)
    east.put(g2,10,True)
    guideway(s,[(0.,-1.24),(0.,-6.371),(-9.856,-6.371),(-12.466,-8.197),(-22.424,-8.197)])
    guideway(east,[(12.,-.021),(16.,-.021),(16.,-2.611)])
    footprint(east,4.633,0,33.629,6.073,4,0,1)
    for x in (-8.533,13.401):
        named(east.sub(x,.017,3.017,pi/2),'B1  公交    ←     /     →    M1  地铁',4.372,.758,INK,back=True)
        for y in (-2.108,2.108):
            t=Mesh();tube(t,20,BRUSH,(0,0,0),(0,0,3.466),.064,8)
            east.sub(x,y).put(t,1)
    walk(east,-10.926,-.23,17.172,-.386,.021)
    walk(east,17.744,1.447,-11.125,1.263,.021)
    for y in (-3.477,21.841):
        grade_strip(s.sub(35.321,y,0.,-pi/2),12.643,4.469,8,ASPHALT)
    for x in (30.951,19.081,-30.553,-20.45):
        lamp(s.sub(x,23.226),1)
        lamp(s.sub(x,-4.38),1)
    s.put(g,10,True);s.put(b,1)
    hall(s.sub(0.,0.,.036))
    bays(s)
    p.destination('北铸客运中心候车厅',s,0.,4.013,.097)
    p.stats['coach_halls']+=1

