"""Walks on the western escarpment, in surveyed metres.

No alterations to the lodge, mortuary, fences or headstones. Stone stairs
rest on alternating footings where a direct drive over the rock face would
be too steep. A pair of level turnouts reverses the direction of ascent.
"""
from wildpaths import *
import stonecut,headlands,publicworks,yards
from region import Local

MICA=(.406,.388,.324)
GREYWACKE=(.252,.294,.263)
RAIN=(.153,.22,.197)
PAPER=(.689,.632,.493)
VERDIGRIS=(.149,.285,.244)
INDIGO=(.052,.083,.101)

def platform(p,left,right,facing,title,number):
    # right is the eastern end of this landing. Set back the long guard
    # rails outside the stair trimmer. The platform extends away from the
    # open ends of the staircases.
    assert right[0]>left[0] and left[1:]==right[1:]
    n=(right[0]-left[0])*.5
    s=Local(p,(left[0]+n,*left[1:]),.0)
    g,b=Mesh(),Mesh()
    h,xy,x,y=window(s,(-9.,9.,-9.,9.))
    cut=np.maximum(abs(x)-n-2.46,abs(y-1.76*facing)-2.74)
    h-=np.maximum(.0,h-s.origin[2]+.471)*(1.-smooth(cut/2.289))
    box(g,0,GREYWACKE,.0,1.79*facing,-.234,n*2+3.883,5.053,.464)
    for k in range(13):
        dx=(2*n+3.778)/13
        for j in range(2):
            box(b,7,tint(MICA,.87+.15*sin(k*3.116+j)),(k-6)*dx,(.569+2.45*j)*facing,-.014,dx-.01,2.438,.065)
    outer=n+1.792
    guard(g,b,(-outer,facing*4.164,.0),(outer,facing*4.164,.0),1.22,RAIN)
    for i in (-1,1):
        x=i*outer
        guard(g,b,(x,facing*4.164,.0),(x,-facing*.044,.0),1.22,RAIN)
        for u in (.124,3.696):
            y=facing*u
            x0=i*(n+1.185)
            heel=min(-1.55,survey(p,*s.xy(x0,y))-s.origin[2]-1.669)
            tube(g,0,GREYWACKE,(x0,y,heel),(x0,y,-.438),.433,9,.385)
            box(b,0,MICA,x0,y,-.637,1.123,1.087,.441)
            for z in np.arange(-1.071,heel,-1.732):
                tube(b,68,BRUSH,(x0,y,z),(x0,y,z+.075),.449,9)
        stonecut.post(s.sub(x*.829,3.772*facing),0)
    guard(g,b,(-n+1.581,-facing*.35,.0),(n-1.581,-facing*.35,.0),1.194,RAIN)
    s.put(g,10,True);s.put(b,1)
    footprint(s,.0,facing*1.786,2.*n+3.619,5.361,0,0,1)
    footprint(s,.0,facing*1.949,2.*n+1.956,2.478,2,0,1)
    for i in (-1,1):footprint(s,n*i,facing*.788,2.08,3.879,2,0,1)
    turn=pi if facing<0 else .0
    publicworks.bench(s.sub(-1.68,3.43*facing,.022,turn),1,number%2)
    yards.post(s.sub(1.352,3.667*facing,.0,turn),title,'ALT.  %d m    /    %02d'%(round(s.origin[2]),number),'#304839')
    measured_path(s,'guild_lodge_bend'+str(number),[(n,.0,.017),(n,1.669*facing,.017),
               (n-.304,facing*2.012,.017),(-n+.38,2.012*facing,.017),(-n,1.67*facing,.017),(-n,.0,.017)],True)
    sound(s,'Rustle',-1.,4.*facing,-1.,31.,.194,pitch=.947+.07*number)

LODGE_TOP=(-304.836,1459.217,156.437)

def knee(p):
    # Use measured landings at the old hill edge and the actual G2 feeder.
    # Going 0.30-0.40 m, risers 0.15-0.18 m. Each of the 23 shorter
    # flights has a further flat intermediate rest.
    a=LODGE_TOP
    b=(-318.441,1412.02,135.485)
    c=(-325.267,1412.02,135.485)
    d=(-330.022,1470.561,110.464)
    e=(-336.931,1470.561,110.464)
    f=(-343.441,1438.504,100.431)
    stonecut.stair(Local(p,a,.0),'lodge_top',b,8,15,1.468,None,1)
    stonecut.stair(Local(p,c,.0),'lodge_turn',d,10,15,1.437,None,-1)
    stonecut.stair(Local(p,e,.0),'lodge_foot',f,5,12,1.745,(-350.349,1442.244),1)
    platform(p,c,b,-1,'北  岩  台',2)
    platform(p,e,d,1,'望  海  台',1)
    toe=Local(p,(-343.748,1436.58,100.342),pi*.5)
    yards.post(toe,'原 木 旅 舍','330 STEPS    /    HIGH TRAIL','#49382d')
    p.stats['lodge_stair_risers']=330
    return a

def ledgewalk(p):
    retired_paths(p,[(7967,7,4155,-280.4,1413.76),(10414,0,4154,-291.51,1445.96)])
    s=Local(p,(-271.,1438.,159.24355),-.37)
    # A circuit across the flat ground, beyond the existing timber deck
    # and flower beds. The ascent stops short of the old rear garden.
    a=LODGE_TOP
    steps=[a,(-302.56,1461.893,157.007),(-298.328,1461.314,158.079),
           (-294.721,1458.274,158.912),(-292.499,1451.088,159.232),(-291.51,1445.96,159.252)]
    pave(p,'lodge_trail',steps,2.82,7,881)
    # Cut the sloping verge last to avoid burying the first treads.
    knee(p)
    posts(p,steps,'登山道',-1)
    local=[(-22.,.0),(-21.873,-6.472),(-20.21,-14.656),(-14.64,-20.533),
           (-4.28,-22.221),(3.418,-22.08),(11.643,-20.034),(16.477,-14.241),
           (17.38,-6.245),(15.452,-1.046),(12.817,-.023),(10.234,.0)]
    garden=[(*s.xy(u,v),159.25-.048*sin(j*.286))for j,(u,v)in enumerate(local)]
    pave(p,'lodge_garden',garden,2.382,56,993,fit=False)
    posts(p,garden,'原木旅舍',1)
    pave(p,'lodge_vista',[(*s.xy(u,v),159.211)for u,v in ((16.08,-2.153),(18.574,-4.54),(23.41,-5.107))],
         2.272,7,733,fit=False)
    # The roofed terrace faces the eastern slope. Leave a low guard in
    # front of the seats so the valley is visible to a seated visitor.
    t=s.sub(24.522,-5.19,-.028,-pi*.5)
    g,d=Mesh(),Mesh()
    box(g,0,GREYWACKE,.0,.0,-.721,11.676,6.165,1.46)
    for k in range(31):
        box(d,6,tint(CEDAR,.787+.265*sin(7.467*k)),.0,-2.964+k*.197,.017,11.696,.19,.061)
    guard(g,d,(-5.737,2.918,.034),(5.737,2.918,.034),1.039,RAIN)
    for sign in (-1,1):
        guard(g,d,(5.739*sign,2.918,.034),(5.739*sign,-2.951,.034),1.039,RAIN)
        publicworks.bench(t.sub(3.286*sign,.231,.031,pi),2,int(sign==1))
        for k in (-1,1):
            x,y=sign*5.356,k*2.64
            box(g,4,CREOSOTE,x,y,1.713,.229,.23,3.473)
            box(d,68,FERRULE,x,y,.317,.265,.265,.567)
            box(d,68,BRUSH,x,y,3.06,.267,.269,.176)
    for y in (-2.64,2.64):
        box(g,4,DRIFT,.0,y,3.199,12.317,.328,.236)
    for x in np.arange(-5.943,6.02,.989):
        for sign in (-1,1):
            d.beam(4,CEDAR,(x,3.47*sign,3.18),(x,.0,4.122),.186,.241,(1.,.0,.0))
    for sign in (-1,1):
        a,b=(0.,.0,4.251),(.0,3.697*sign,3.263)
        g.beam(55,RAIN,a,b,12.663,.143,(1.,.0,.0))
        box(d,68,INDIGO,.0,3.69*sign,3.172,12.762,.167,.167)
        for x in np.arange(-6.331,6.35,.434):
            tube(d,68,BRUSH,(x,.0,4.332),(x,3.704*sign,3.343),.025,6)
    t.put(g,10,True);t.put(d,1)
    footprint(t,.0,.0,12.,6.442,0,0,1)
    footprint(t,.0,.0,4.227,4.659,2,1,1)
    footprint(t,.0,-2.078,2.092,3.268,2,1,1)
    measured_path(t,'guild_lodge_court',[(.0,-3.899,.012),(.0,.0,.04),(.0,1.976,.04)],True)
    spot(t,-4.477,2.124,82.,3,.051,(10,17))
    named(t.sub(.0,-3.728,3.071),'西 岭   /   观 景 亭',4.33,.574,'#354c3c',material=6)
    sound(t,'Rustle',2.61,2.53,1.713,47.,.387,pitch=.862)
    sound(s,'Village',8.51,-1.482,1.525,26.,.214,hours=(7,20),gap=(17.,31.),pitch=.892)
    spot(s,9.163,1.72,11.,19,.016,(8,16),TALK)
    rail=Mesh();rivets=Mesh()
    for a,b in (((25.51,2.61),(25.51,20.611)),((25.51,20.611),(16.113,24.981)),
                ((-25.816,12.292),(-24.976,23.194)),((-24.976,23.194),(-6.456,25.301))):
        guard(rail,rivets,(*a,-.178),(*b,-.178),1.291,RAIN)
        x0,y0=s.xy(*a)
        x1,y1=s.xy(*b)
        for x,y in np.linspace((x0,y0),(x1,y1),44):keepoff(p,x,y,.588)
    s.put(rail,10,True);s.put(rivets,1)
    # Additional mixed shelter belt, keeping sightlines clear along the
    # porch axis and the lower half of the descent.
    for i,(x,y)in enumerate(((-17,15),(-12,19.3),(19,14),(-4,22),(13,22),(22.21,-18.78),
              (-26.1,-8.671),(1.13,23.93),(22.73,8.119),(-22.824,18.919),(-10.383,-26.25))):
        root=survey(p,*s.xy(x,y))-s.origin[2]
        s.plant(10+i%3,x,y,root-.146,6.24+3.48*sin(i*5.12)**2,i*1.741,10)
        keepoff(p,*s.xy(x,y),.707)
        for j in range(7):
            u=x+1.19*cos(j*1.91);v=y+1.461*sin(j*1.908)
            s.plant((2,3,4)[j%3],u,v,survey(p,*s.xy(u,v))-s.origin[2]-.092,.412+.561*cos(j*2.67)**2,j*.36)

def flowers(s,key):
    g,d=Mesh(),Mesh()
    tube(g,0,MICA,(.0,.0,-.038),(.0,.0,.361),.148,9,.193)
    tube(d,68,VERDIGRIS,(.0,.0,.329),(.0,.0,.391),.202,9)
    tube(d,36,CREOSOTE,(.0,.0,.369),(.0,.0,.385),.167,9)
    rng=np.random.default_rng(2811+key)
    for i in range(16):
        a=rng.uniform(.0,6.284)
        radius=rng.uniform(.029,.258)
        head=np.array([radius*cos(a),radius*sin(a),rng.uniform(.546,.838)])
        tube(d,59,RAIN,(.0,.0,.354),head,.008,4)
        colour=(PAPER,(.717,.568,.106),(.599,.58,.484),(.544,.282,.159))[key%4]
        for j in range(4):
            phi=a+.5*pi*j
            p=head+(.078*cos(phi),.078*sin(phi),.019)
            d.beam(78,colour,head,p,.045,.022,(-sin(phi),cos(phi),.0))
    for j in (-1,1):
        he=.132+.078*(j+1)
        tube(d,22,PAPER,(.268,j*.083,.0),(.268,j*.083,he),.051,7)
        tube(d,67,(1.,.573,.038),(.268,j*.083,he),(.268,j*.083,he+.061),.023,5,.002)
    s.put(g,1);s.put(d,3)

def garden(p):
    s=Local(p,(-529.,1505.,42.39509),-.12)
    start=(-566.,1468.5,42.35)
    toe=(-581.98,1445.63,30.728)
    road=(-578.94,1442.29)
    # Join the existing public walk at the top. Stay west of the private
    # headstones and use the existing gap in the east fence.
    path=[start,(-562.78,1469.98,42.36),(-559.744,1471.682,42.379),(-557.641,1473.855,42.395),
          (-555.854,1476.206,42.423)]
    pave(p,'rest_north',path,2.691,7,725)
    posts(p,path,'长 眠 径',1)
    yards.post(Local(p,(-582.053,1443.795,30.398),1.107),'长眠径    /    静园','70 STEPS    ·    06:00 – 18:00','#294137')
    # Beyond the trees the original path ended on the boundary of the
    # burial ground. Link that end to the east gate at the same elevation.
    gate=[(-555.672,1469.298,42.393),(-546.247,1469.781,42.414),
          (-532.689,1469.38,42.399),(-517.968,1468.747,42.374),(-511.358,1470.747,42.377),
          (-508.633,1476.268,42.36),(-508.493,1490.082,42.36),(-507.967,1498.47,42.364),
          (*s.xy(19.68,.0),42.359),(*s.xy(15.28,.0),42.359)]
    pave(p,'rest_path',gate,2.569,56,852,False)
    link=[(-557.557,1474.08,42.4),(-557.59,1471.06,42.413),gate[0]]
    pave(p,'rest_link',link,2.314,7,732,False)
    stonecut.stair(Local(p,start,.0),'cemetery',toe,5,14,1.42,road,-1)
    posts(p,gate,'静 园   /   东 门',-1)
    g,b=Mesh(),Mesh()
    for sign in (-1,1):
        x,y=16.041,sign*2.738
        box(g,0,GREYWACKE,x,y,.758,.684,.755,1.986)
        box(g,7,MICA,x,y,1.774,.755,.828,.142)
        box(g,0,GREYWACKE,x,y,1.906,.686,.741,.113)
        tube(b,68,BRUSH,(x,y,1.927),(x,y,2.309),.091,8)
        tube(b,67,(.763,.544,.302),(x,y,2.104),(x,y,2.491),.207,8,.243)
        tube(b,68,BRUSH,(x,y,2.481),(x,y,2.63),.319,8,.038)
        flowers(s.sub(16.474,y*.809,-.075),sign+1)
    named(s.sub(16.429,-2.756,1.126,pi*.5),'静    园',.609,.242,'#325047',material=68)
    s.put(g,10,True);s.put(b,1)
    # The memorial walk follows the space between the existing headstones.
    through=[(*s.xy(x,.0),42.337) for x in (16.474,11.641,6.832,1.461,-4.111,-7.866,-11.996)]
    pave(p,'rest_paving',through,1.843,7,2781,False,kerb=False)
    headlands.landing(s.sub(-13.,.74,.0,pi),'rest',-4.13,1.96,-.065)
    for j,(x,y) in enumerate([(-.347,-2.241),(-1.412,2.359),(9.524,1.681),(9.453,-1.986),
                              (4.49,-1.471),(-8.37,-2.267),(-8.611,1.94)]):
        flowers(s.sub(x,y,-.087,.351*j),j)
    publicworks.bench(s.sub(21.13,4.536,-.105,-pi*.583),1,1)
    publicworks.bench(s.sub(21.213,10.321,-.095,-pi*.5),2)
    for x,y in ((24.,4.),(23.476,9.),(20.946,16.223),(-27.,19.),(-32.562,4.736)):
        z=survey(p,*s.xy(x,y))-s.origin[2]
        s.plant(11,x,y,z-.19,10.+abs(1.713*sin(x)),y,10)
        keepoff(p,*s.xy(x,y))
    spot(s,5.346,-1.367,-85.,4,-.082,(8,12))
    walk(s,-6.57,.357,8.672,.343,-.043,19,(13,16))
    sound(s,'Rustle',3.,14.,2.163,58.,.207,5.182,pitch=.812)
    p.stats['rest_garden_steps']=70

def trails(p):
    ledgewalk(p)
    garden(p)
