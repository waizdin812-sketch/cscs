"""Small analogue gauges on the LC-16. Needle origins have to match
the dial centres in ShowFlight. X is along the sight line in metres.
"""
from interchange import *

BAKELITE=(.021,.031,.036)
RUBBER=(.012,.017,.021)
EDGE=(.096,.119,.137)
TICK=(.766,.828,.798)
STEM=(.93,.296,.066)
GROUND=(.268,.105,.037)
CYAN=(.083,.649,.818)
STENCIL='#d9d8c7'

def legend(g,p,text,y,z,w,h=.018,x=4.531,tone=STENCIL):
    p.atlas.label(g,text,(x,y,z),w,h,'#121b20',tone,(-1.,.0,.0),'plain')

def dial(g,p,y,altitude):
    z=1.891
    for x,a,b,c,m in ((4.553,.076,.075,EDGE,68),(4.536,.074,.072,RUBBER,69),(4.531,.069,.068,BAKELITE,69)):
        tube(g,m,c,(x,y,z),(x-.017,y,z),a,32,b)
    def point(a,r,x=4.512):
        return x,y+r*sin(a),z+r*cos(a)
    intervals=30 if altitude else 40
    for i in range(intervals+1):
        a=-.75*pi+i*1.5*pi/intervals
        c=TICK if i<intervals-2 else STEM
        if i%5==0:
            g.beam(69,c,point(a,.048),point(a,.065),.0031,.0015,(.0,cos(a),-sin(a)))
            label=str(i*(10 if altitude else 5))
            legend(g,p,label,y+.037*sin(a),z+.037*cos(a),.023 if len(label)>=2 else .011,.011,4.511)
        else:g.beam(69,c,point(a,.058),point(a,.065),.0013,.0011,(.0,cos(a),-sin(a)))
    legend(g,p,'m'if altitude else 'km/h',y,z-.024,.024,.011,4.511)
    legend(g,p,'ALT'if altitude else 'SPEED',y,z-.054,.041,.013,4.511)
    tube(g,68,RUBBER,(4.516,y,z),(4.499,y,z),.008,12)

def station(g,p,sign):
    y=sign*.525
    left=y-.21;right=y+.21
    for v in (left,right):
        box(g,68,EDGE,4.613,v,1.851,.094,.394,.296)
        box(g,69,BAKELITE,4.559,v,1.853,.022,.375,.277)
        for a in (-1,1):
            for b in (-1,1):
                y0=v+.178*a;z0=1.853+.129*b
                tube(g,68,BRUSH,(4.555,y0,z0),(4.542,y0,z0),.0056,8)
                box(g,69,RUBBER,4.541,y0,z0,.002,.008,.0014)
            for i in range(5):
                y0=v+a*.173;z0=1.774+.038*i
                box(g,68,EDGE,4.538,y0,z0,.022,.021,.025)
                box(g,69,TICK,4.523,y0,z0,.008,.011,.002)
        for i in range(5):
            u=v+(i-2)*.066
            box(g,68,EDGE,4.582,u,1.665,.078,.048,.046)
            tube(g,69,RUBBER,(4.543,u,1.666),(4.522,u,1.666),.018,12)
            color=(.137,.68,.205) if i<3 else STEM if i==3 else TICK
            box(g,69,color,4.521,u+.004,1.673,.003,.004,.009)
            legend(g,p,('NAV','FUEL','ALT','COM','V/S')[i],u,1.697,.041,.014)
    # Circular bank display. Details on the case stay level with the airframe.
    tube(g,68,EDGE,(4.555,left,1.858),(4.529,left,1.858),.122,32)
    tube(g,69,RUBBER,(4.534,left,1.858),(4.522,left,1.858),.118,32)
    for i in range(-6,7):
        a=i*pi/18
        def tick(r):return (4.52,left+sin(a)*r,1.858+cos(a)*r)
        g.beam(69,TICK,tick(.101 if i%3==0 else .106),tick(.114),.0028,.0024,(0.,cos(a),-sin(a)))
    for a in (-1,1):
        box(g,69,STEM,4.491,left+a*.053,1.858,.007,.059,.005)
        box(g,69,STEM,4.491,left+a*.026,1.852,.007,.006,.016)
        for j in range(9):
            box(g,69,TICK,4.541,left+a*.139,1.766+.023*j,.006,.015 if j%2 else .009,.002)
    tube(g,69,STEM,(4.491,left,1.858),(4.488,left,1.858),.005,10)
    for a in (-1,1):
        v=right+.079*a
        dial(g,p,v,a>0)
        legend(g,p,'STATIC'if a>0 else 'PITOT',v,1.79,.079,.019)
        tube(g,68,EDGE,(4.545,v,1.75),(4.517,v,1.75),.023,16)
        tube(g,69,RUBBER,(4.524,v,1.75),(4.511,v,1.75),.016,16)
        box(g,69,TICK,4.509,v,1.751,.003,.022,.002)
        for b in (-1,1):
            tube(g,69,STEM if a*b<0 else CYAN,(4.54,v+b*.042,1.747),(4.529,v+b*.042,1.747),.005,8)
    if sign<0:return
    # Center stack of comms and nav radio. Fixed channel plate and key caps.
    box(g,68,EDGE,4.573,.0,1.854,.117,.216,.316)
    for j,label in enumerate(('LC  16    /   NAV','A 5    •    W 1','COM    122.80')):
        z=1.959-j*.071
        box(g,69,BAKELITE,4.506,.0,z,.03,.193,.062)
        legend(g,p,label,.0,z,.147,.034,4.487,'#a4ebcf')
        for a in (-1,1):
            tube(g,68,RUBBER,(4.503,.085*a,z),(4.481,.085*a,z),.013,10)
            box(g,69,TICK,4.479,.085*a,z,.002,.004,.014)
    for j in range(4):
        u=(j-1.5)*.048
        box(g,69,STEM if j==1 else BAKELITE,4.494,u,1.753,.069,.042,.043)
        box(g,69,TICK,4.456,u,1.761,.004,.023,.004)

def animated(t):
    g=Mesh()
    g.face(69,TICK,[(.0,-.0038,-.014),(.0,.0038,-.014),(.0,.0014,.054),(.0,-.0014,.054)],normal=(-1,0,0))
    tube(g,69,STEM,(.002,.0,.0),(-.003,.0,.0),.005,12)
    t.put(g,95)
    g=Mesh()
    for j in range(32):
        c=(.031,.227,.395) if j<16 else GROUND
        def rim(i):return (.0,.096*cos(i*pi/16),.096*sin(i*pi/16))
        g.face(69,c,[(.0,.0,.0),rim(j),rim(j+1)],normal=(-1.,.0,.0))
    for i in range(-4,5):
        box(g,69,TICK,-.003,.0,.016*i,.002,.191 if not i else .033 if i%2 else .073,.0017)
    t.put(g,96)
    t.scene.stats['flight_instruments']=6
