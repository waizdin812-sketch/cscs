"""Interchange concourses inside the original railway halls.

The interface to each historic arrival hall is its old front door. The
continuous through-way along either platform edge remains open to walkers.
"""
from citywork import *
from shopfit import indoor
from platforms import elevator,bench,SEA,INK,GLOW
from coast_line import STOPS
from waybill import print_at
from visitors import spot,walk,TALK,SEATED,ALL
from math import hypot

OXIDE=(.259,.079,.047)
SAND=(.665,.573,.414)
JAFFA=(.739,.242,.045)

def dial(s,r):
    # Stepped cast bezel, ceramic clock face, inlaid minute ring.
    g,b=Mesh(),Mesh()
    for m,c,a,h,d in ((9,BOTTLE,0.,.255,1.),(20,GOLD,.246,.057,.971),
                       (9,IRON,.303,.027,.933),(59,SHELL,.329,.013,.894)):
        tube(g,m,c,(0,-a*r,0),(0,-(a+h)*r,0),d*r,48)
    for i in range(60):
        major=i%5==0
        a=i*pi/30
        length=.166 if major else .061
        b.beam(9,IRON,(-sin(a)*.84*r,-.352*r,cos(a)*.84*r),
               (-sin(a)*(.84-length)*r,-.352*r,cos(a)*(.84-length)*r),
               .028*r,r*(.056 if major else .017),(0.,1.,0.))
    for i,t,span,w in ((0,2.37,.556,.086),(1,10.,.78,.045)):
        a=t*pi/6
        g.beam(9,BLACK,(sin(a)*r*.162,(-.373-i*.03)*r,-cos(a)*r*.162),
               (-sin(a)*r*span,(-.373-i*.03)*r,cos(a)*r*span),
               .027*r,r*w,(0.,1.,0.))
    tube(g,20,GOLD,(0,-.388*r,0),(0,-.447*r,0),.084*r,12)
    s.put(g,kind=1);s.put(b,kind=3)

def central(s):
    # Travertine ring over a fanlight. Individual stones have radial joints.
    g,f,b=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        for j,x in enumerate([4.03,8.116,11.847]):
            y=-21.377
            w=.927 if j==0 else .747
            cap(g,51,OXIDE,x*a,y,-.063,w,.746,9.57)
            for z,h,d in ((-.064,.415,.39),(.351,.845,.155),(1.196,.123,.267),(1.319,.096,.156),
                          (4.573,.167,.112),(5.004,.246,.187),(8.141,.611,.173),(8.752,.15,.393),(8.902,.232,.265)):
                cap(f,0,SAND,x*a,y,z,w+d,.741+d,h)
            for side in (-.27,.27):
                cap(b,9,BOTTLE,x*a+side*w,y-.381,1.435,.061,.083,3.135)
        cap(g,51,OXIDE,7.951*a,-21.197,-.056,8.184,.353,1.293)
        cap(g,51,OXIDE,7.951*a,-21.197,6.853,8.184,.353,2.566)
        for z,h in ((1.167,.16),(6.784,.155),(7.114,.098),(8.696,.133),(9.312,.197)):
            cap(f,0,SAND,7.926*a,-21.347,z,8.461,.508,h)
        for x in np.arange(4.726,11.84,.345):
            box(b,0,CREAM,x*a,-21.555,9.177,.142,.243,.284)
        for x in (6.084,9.981):
            for z in (2.013,5.13,6.313):
                box(f,9,BOTTLE,x*a,-21.241,z,3.565,.16,.108)
            for j in range(-2,3):
                cap(f,9,BOTTLE,(x+.536*j)*a,-21.244,1.321,.065,.119,5.463)
        cap(g,9,BOTTLE,a*7.91,-21.448,9.508,8.577,.93,.164)
        for x in (3.116,):
            cap(g,9,BOTTLE,x*a,-24.711,-.063,.244,.244,3.899)
            for z,d,w in ((-.054,.251,.521),(.183,.41,.341),(.594,.084,.372),(3.44,.157,.313),(3.597,.135,.514)):
                cap(f,20,BRUSH,x*a,-24.711,z,w,w,d)
            for q in (-1,1):
                f.beam(9,BOTTLE,(x*a,-24.71,2.667),((x+1.009*q)*a,-24.71,3.729),.123,.094,(0,1,0))
                f.beam(9,BOTTLE,(x*a,-24.71,2.881),(x*a,-24.71+q*.912,3.788),.123,.111,(1,0,0))
            footprint(s,x*a,-24.711,.6,.6,0)
    def arch(t,r,y):return (-r*cos(t),y,5.057+r*sin(t))
    for j in range(29):
        t0,t1=(j+.015)*pi/29,(j+.985)*pi/29
        a=.29 if j==14 else 0.
        c=tuple(v*(.951+.072*cos(153*j)) for v in SAND)
        f.beam(0,c,arch(t0,4.045,-21.561),arch(t1,4.045,-21.561),.714+a,.749+a,(0,1,0))
        f.beam(9,BOTTLE,arch(t0,3.623,-21.396),arch(t1,3.623,-21.396),.264,.113,(0,1,0))
        f.beam(9,BOTTLE,arch(t0,4.478,-21.399),arch(t1,4.478,-21.399),.561,.156,(0,1,0))
    for t in np.linspace(0.,pi,17):
        f.beam(9,BOTTLE,arch(t,.723,-21.28),arch(t,3.803,-21.28),.144,.085,(0,1,0))
    dial(s.sub(0,-21.66,5.787),1.377)
    for z,h,c in ((3.633,.218,BOTTLE),(3.851,.054,GOLD),(3.905,.176,JADE)):
        cap(g,9,c,0,-23.364,z,9.56,4.936,h)
    for x in np.arange(-4.45,4.6,.281):cap(b,4,TEAK,x,-23.406,3.571,.123,4.799,.068)
    for x in (-3.,0.,3.):cap(f,66,LAMP,x,-23.777,3.506,1.871,.203,.069)
    named(s.sub(0,-25.886,3.956),'澜湾中央车站',6.78,.973,'#12342e','#ffdd88','LANWAN   /   CENTRAL   STATION',kind=10)
    named(s.sub(-6.052,-21.804,4.961),'城市铁路',3.246,.523,'#20453b',second='CITY    RAIL')
    named(s.sub(6.052,-21.804,4.961),'M1    环岛线   B',3.238,.528,'#144853',style='transit')
    s.put(g,10,True);s.put(f,11);s.put(b,3)

def ming(s):
    # Copper-edged ribbons follow the crown of the old glass shed.
    g,f,b=Mesh(),Mesh(),Mesh()
    for k in range(45):
        x=(k-22)*.548
        h=7.306+2.581*cos(x*.128)
        cap(f,9,SEA,x,-21.53,h-1.426,.527,.411,1.499)
        cap(f,20,ALLOY,x,-21.624,h-.095,.542,.443,.18)
        cap(f,20,SEA,x,-21.827,h-1.416,.123,.239,1.564)
        if abs(x)>3.03:
            cap(f,20,SEA,x,-21.574,.043,.092,.417,h-1.241)
            cap(b,9,BRUSH,x,-21.481,.06,.066,.909,1.25)
        if k%3==1:
            cap(f,12,AQUA,x,-21.761,h-1.404,.39,.125,.079)
    for a in (-1,1):
        cap(g,0,STONE,a*7.652,-21.341,-.056,9.284,.697,.371)
        for x in (4.449,8.816):
            tube(g,20,ALLOY,(a*x,-22.576,-.068),(a*x,-22.845,2.39),.136,12)
            for j in (-1,1):
                tube(g,20,ALLOY,(a*x,-22.824,2.083),(a*(x+j*1.57),-23.423,4.732),.129,12,.073)
            footprint(s,a*x,-22.75,.5,.63,0)
    for z,c,w in ((4.671,SEA,.117),(4.893,ALLOY,.147)):
        cap(g,20,c,0,-22.953,z,22.086,4.232,w)
    cap(f,19,GLASS,0,-22.842,4.815,22.,4.131,.061)
    for x in np.arange(-10.48,10.61,.684):
        cap(f,9,IRON,x,-22.938,4.723,.106,4.25,.184)
    for x in (-7.,-2.513,2.513,7.):cap(f,66,GLOW,x,-22.936,4.601,1.923,.241,.078)
    for x in (-2.717,2.717):
        cap(g,20,BRUSH,x,-24.944,4.91,.113,.145,1.255)
    named(s.sub(0,-25.131,5.838),'M1     明   湾    /    B',7.012,1.081,'#10495e',second='MING   BAY   •   METRO',style='transit',kind=10)
    s.put(g,10,True);s.put(f,11);s.put(b,3)

@indoor
def connection(s,key,title):
    p=s.scene
    b=s.sub(0,-9.81,.005)
    if hasattr(p,'line'):p.line.halls[key]=b,title
    p.destination('M1 · '+STOPS[key][0]+' B 口 · '+title,b,0.,-3.22,.048)
    p.stats['interchanges']+=1
    elevator(b.sub(0,.84),False)
    footprint(b,0,2.149,3.206,2.969,0,1)
    g,f,v=Mesh(),Mesh(),Mesh()
    accent=BOTTLE if key==8 else SEA
    for a in (-1,1):
        x=1.04*a
        for cx in (x,a*2.641):
            cap(g,20,BRUSH,cx,-1.54,.0,.371,1.32,.927)
            cap(f,9,INK,cx,-1.54,.927,.396,1.351,.101)
            box(f,12,(.062,.6,.273),cx,-2.229,.739,.244,.039,.138)
            box(f,9,ALLOY,cx,-1.853,1.037,.273,.41,.088)
            box(f,11,SEA,cx,-1.853,1.085,.228,.328,.019)
            for j in (-1,1):
                cap(f,9,accent,cx+j*.19,-1.54,.21,.016,1.31,.118)
            footprint(b,cx,-1.54,.423,1.36,0)
        cap(g,20,accent,a*1.554,2.206,0.,.256,2.856,4.593)
        cap(g,9,accent,a*2.631,-1.531,.396,.156,.19,3.229)
        cap(g,20,ALLOY,a*2.631,-1.531,3.5,.107,.154,3.27)
        for y in (-4.106,3.921):
            cap(g,20,ALLOY,a*1.003,y,3.652,.063,.063,4.831)
        cap(g,9,accent,a*1.641,2.251,4.443,.26,2.817,.296)
        for j in range(7):cap(f,9,BRUSH,a*1.703,1.145+j*.361,.122,.047,.101,4.318)
        # Regularly spaced guards through the sides of the station.
        for y in (-9.,-4.,1.,6.,11.,16.,21.,26.):
            cap(g,20,BRUSH,a*3.78,y,0.,.081,.083,1.043)
            cap(f,9,accent,a*3.78,y,0.,.147,.139,.196)
        for z in (.151,.713,1.04):
            box(g,9,IRON,3.78*a,8.485,z,.097,35.041,.063)
        for j in range(7):
            cap(f,19,GLASS,3.78*a,-6.5+j*5,.12,.038,4.927,.841)
        for y in [-5.311,4.831,14.441]:
            cap(f,67,GLOW,a*2.156,y,4.68,.168,4.922,.119)
            cap(f,20,BRUSH,a*2.156,y,4.791,.234,4.963,.119)
            for q in (-1,1):cap(f,9,IRON,a*2.156,y+q*2.115,4.849,.048,.043,4.765)
        for x in (.622,):
            box(v,59,GOLD,x*a,-6.467,.008,.173,8.981,.008)
            for t in (-.042,.042):
                box(v,59,SHELL,x*a+t,-6.467,.014,.029,8.981,.008)
    cap(g,9,INK,0.,2.226,3.0,3.196,2.768,1.554)
    for i in range(14):cap(f,20,BRUSH,-1.435+.22*i,2.22,4.515,.086,2.752,.187)
    cap(g,9,accent,0.,-1.531,3.397,5.562,.251,.344)
    named(b.sub(0,-1.708,3.365),'M1    环岛线    ↓    B',5.476,.691,'#10445b',second='METRO   /   ISLAND   LOOP',style='transit',back=True)
    named(b.sub(0,-4.127,3.629),'地铁换乘    /    METRO',4.341,.627,'#0d382f',back=True,style='plain')
    named(b.sub(0,.781,3.723),STOPS[key][0]+'站',2.853,.794,'#182d3d',second='B  口    •    '+title,style='transit')
    named(b.sub(0,3.852,3.719,pi),'出口    ↑     WAY OUT',3.191,.519,'#154738',style='plain')
    box(g,9,accent,0,3.633,1.698,3.319,.124,3.393)
    print_at(f,0,(0,3.712,1.731),2.893,(0.,1.,0.))
    for j in range(3):
        y=10.+6*j
        bench(b.sub(0,y),accent)
        footprint(b,0,y,2.88,1.33,0)
        spot(b,-.549 if j%2 else .552,y-.443,-90,4 if j%2 else 20,.0,(7,18),SEATED)
    for a in (-1,1):
        walk(b,a*2.24,4.581,a*2.277,23.248)
        walk(b,3.206*a,-8.824,a*3.241,8.384)
    spot(b,-1.461,-3.17,77.,19,.0,(6,23))
    spot(b,.314,4.531,-86.,18,.0,(7,19))
    spot(b,2.181,-4.569,120.,1,.0,ALL)
    b.put(g,10,True);b.put(f,1);b.put(v,3)

CENTRE=(1919.,272.,4.557686)
BAY=(1940.,797.,3.1)

def exchanges(p):
    home=Local(p,CENTRE,pi/2-.11)
    harbour=Local(p,BAY,pi/2-.084)
    central(home)
    ming(harbour)
    connection(home,8,'中央车站')
    connection(harbour,12,'明湾站厅')
