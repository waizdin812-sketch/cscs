"""Lanwan Metro architecture. Street pavilion, deep platforms and twin tubes."""
import numpy as np
from math import atan2,pi,sin,cos
from region import Local,writeint,hashlib,Mesh,height,transform
from citywork import *
from coast_line import Loop,STOPS,TRACK,HALF,LEVEL,CARS,unit
from waybill import posters,print_at

SEA=(.014,.212,.237)
JAFFA=(.776,.229,.048)
SUN=(.98,.621,.071)
OYSTER=(.61,.58,.503)
BRUSH=(.387,.422,.437)
PAPER=(.833,.873,.879)
ENAMEL=(.382,.429,.438)
GLOW=(.737,.832,.901)
PIT=(.079,.09,.094)
INK=(.016,.028,.041)

def unit_mesh(p,g,kind=1):
    # Upload a shared shape once. In particular each rail segment must not
    # duplicate the semicircular lining nor the geometry of the cable tray.
    parts=[]
    for mat,v,f in g.arrays():
        data=writeint(len(v),f.size)+v.tobytes()+f.tobytes()
        sig=hashlib.sha256(data).digest()
        if sig not in p.index:p.index[sig]=len(p.pool);p.pool.append(data)
        parts.append((p.index[sig],mat))
    def at(pos,angle,scale,shade=(1,1,1)):
        tr=transform(pos,angle,scale)
        for i,m in parts:p.record(i,m,tr,kind,False,shade,False)
    return at

def twin_tubes(p):
    # 1435 mm between rail gauge faces. The tangent of each offset curve
    # determines rail length. Short head laps cover rail-end joints.
    line=p.line
    samples=line.points[:,:2]
    axis=unit(np.roll(samples[:-1],-1,axis=0)-np.roll(samples[:-1],1,axis=0))
    across=np.concatenate((axis,axis[0:1]))[:,::-1]*[-1,1]
    unitrail=Mesh()
    for h,w,z,c in ((.12,.092,-1.131,IRON),(.065,.072,-1.041,ALLOY)):
        box(unitrail,9,c,0,0,z,1.,w,h,omit=(-1,1,-3))
    rail=unit_mesh(p,unitrail)
    sleepers=Mesh()
    for x in (-.4,-.2,0.,.2,.4):
        box(sleepers,0,STONE,x,0,-1.243,.071,2.333,.137,omit=(-3,))
        for sign in (-1,1):
            box(sleepers,9,IRON,x,sign*.7535,-1.163,.043,.308,.055,omit=(-3,))
    ties=unit_mesh(p,sleepers,3)
    g,r,b=Mesh(),Mesh(),Mesh()
    # Circular lining with a lower flat invert, cable galleries and walkboards.
    section=[(3.118*cos(t),1.152+3.118*sin(t)) for t in np.linspace(-.93,pi+.93,21)]
    for i,((y,z),(v,h)) in enumerate(zip(section,section[1:])):
        g.face(53,(.193,.202,.204),[(-.5,y,z),(.5,y,z),(.5,v,h),(-.5,v,h)],
               [(0,i*.779),(1,i*.779),(1,(i+1)*.779),(0,(i+1)*.779)],normal=(0,-y,1.15-z))
        r.beam(9,IRON,(0,y*.987,z-.022),(0,v*.987,h-.022),.084,.103,(1,0,0))
    cap(g,56,PIT,0,0,-1.619,1.,5.105,.325)
    for s in (-1,1):
        box(g,0,STONE,0,s*2.12,-.781,1.,.462,.924,omit=(-1,1,-3))
        box(g,9,ASH,0,s*2.671,.359,1.,.204,.11,omit=(-1,1,-3))
        for i in range(3):box(g,9,[BLACK,BLACK,PLUM][i],0,s*(2.831+i*.033),.688+i*.156,1.,.09,.085,omit=(-1,1,-3))
        box(r,9,IRON,0,s*2.756,.719,.136,.152,1.027)
        box(r,9,BRUSH,0,s*2.587,2.266,.63,.227,.445)
        box(r,12,GLOW,0,s*2.459,2.267,.56,.055,.328)
        box(b,12,SEA if s<0 else JAFFA,0,s*2.775,.206,.354,.137,.145)
    box(g,9,BRUSH,0,0,3.501,1.,.118,.101,omit=(-1,1,3))
    box(r,9,IRON,0,0,3.978,.152,.141,.91)
    tube_at=unit_mesh(p,g,1);rim_at=unit_mesh(p,r,3);light_at=unit_mesh(p,b,1)
    station_segments=np.zeros(len(samples)-1,bool)
    for start in line.stops:
        station_segments[np.arange(start-8,start+8)]=True
    # The station invert is part of the station box. Only the rails and
    # support run through the platform, absolutely no overlap with the tubes.
    for d in (-1,1):
        centres=samples+across*TRACK*d
        for k,(a,b) in enumerate(zip(centres,centres[1:])):
            x,y=(a+b)*.5
            u,v=b-a;turn=atan2(v,u);span=np.hypot(u,v)
            pos=(x,y,LEVEL)
            if not station_segments[k]:
                tube_at(pos,turn,(span+.216,1,1),(.936+.081*cos(k*.37),)*3)
                if not k%4:rim_at(pos,turn,[1]*3)
                if not k%2:light_at(pos,turn,[1]*3)
            ties(pos,turn,(span,1,1))
        for offset in (-.7535,.7535):
            line_rail=centres+across*offset
            for a,b in zip(line_rail,line_rail[1:]):
                x,y=(a+b)*.5
                u,v=b-a
                rail((x,y,LEVEL),atan2(v,u),(np.hypot(u,v)+.014,1,1))
    p.stats['tube_spans']=2*(len(samples)-1-int(station_segments.sum()))

def elevator(s,inside):
    g,f=Mesh(),Mesh()
    cap(g,20,BRUSH,0,1.37,.0,3.16,2.74,2.964)
    cap(f,9,INK,0,-.028,0,2.376,.052,2.544)
    cap(f,20,ALLOY,0,-.06,.034,2.15,.031,2.411)
    for a in (-1,1):
        cap(f,20,BRUSH,a*.467,-.086,.03,.925,.027,2.295)
        cap(f,9,IRON,a*1.189,-.056,0,.122,.211,2.663)
    cap(f,9,INK,0,-.087,2.362,.45,.03,.214)
    cap(f,12,SEA,0,-.107,2.403,.069,.033,.123)
    cap(f,9,INK,1.381,-.028,.82,.201,.061,.61)
    for h in (1.03,1.21):
        tube(f,9,ALLOY,(1.381,-.079,h),(1.381,-.105,h),.062,12)
        tube(f,12,SEA,(1.381,-.105,h),(1.381,-.112,h),.036,12)
    named(s.sub(0,-.127,2.763),'地面出口   ↑    EXIT' if inside else '↓   站台   PLATFORMS',2.593,.368,
          '#1c4b42' if inside else '#182a3b',style='plain')
    s.put(g,10,True);s.put(f,3)

def street(s,key,name,deck):
    if not deck:
        terrace(s,-4.4,4.4,-4.31,4.73,fade=4.4,drop=.125)
        x,y=STOPS[key][-2:]
        distance=float(np.linalg.norm(s.origin[:2]-[x,y]))
        entry=s.sub(0,-4.487,0.,pi)
        grade_strip(entry,max(3.6,distance-4.387),3.662,52,CURB)
        footprint(entry,0,distance*.5,8.9,distance,None,None,1)
        if distance>13.:
            lamp(entry.sub(2.291,2.73,-.074,pi/2),0,.867)
    shade=[SEA,PLUM,BOTTLE,INDIGO][key%4]
    title=name if name.endswith('站') else name+'站'
    white='#fdedcb'
    base=['#0b5662','#692f38','#185446','#193958'][key%4]
    footprint(s,0,0,11,10,4,0,1)
    g,f,e=Mesh(),Mesh(),Mesh()
    cap(g,0,STONE,0,0,-(.124 if deck else .856),9.68,9.43,.101 if deck else .833)
    cap(g,52,OYSTER,0,0,-.023,9.61,9.365,.023)
    # Two glazed wind screens leave a sightline into the ticket hall.
    for a in (-1,1):
        for y in (-2.655,-.376,1.902,3.55):
            box(g,20,BRUSH,a*3.824,y,1.675,.171,.156,3.35)
            cap(f,9,IRON,a*3.824,y,0,.279,.268,.327)
        cap(g,19,GLASS,a*3.832,.534,.278,.034,6.163,2.813)
        for z in (.18,1.17,2.978):
            box(e,20,BRUSH,a*3.824,.501,z,.138,6.241,.079)
        box(g,51,ENAMEL,a*2.712,3.444,1.565,2.249,.251,3.13)
        box(g,0,STONE,a*3.84,.548,.113,.278,6.298,.226)
        for i in range(6):box(e,9,shade,a*(1.826+i*.346),3.22,1.47,.112,.21,2.94)
        # Fare gates, with an extra-wide accessible lane between them.
        for x in (1.015,2.798):
            cap(g,20,BRUSH,a*x,-1.527,0,.39,1.381,.94)
            cap(f,9,INK,a*x,-1.527,.94,.401,1.415,.099)
            cap(f,12,(.147,.713,.46),a*x,-2.243,.62,.251,.037,.107)
            cap(f,20,ALLOY,a*x,-1.929,1.04,.287,.403,.066)
            cap(f,11,SEA,a*x,-1.971,1.109,.209,.27,.019)
            footprint(s,a*x,-1.527,.52,1.4,0)
        cap(f,9,IRON,a*3.311,1.945,0,.851,.648,1.864)
        box(f,12,SEA,a*3.311,1.608,1.332,.588,.059,.411)
        box(f,9,ZINC,a*3.311,1.624,.843,.475,.099,.083)
    cap(g,9,shade,0,.244,3.198,8.346,7.553,.571)
    cap(e,20,ZINC,0,.244,3.735,8.598,7.766,.135)
    for x in np.linspace(-3.8,3.8,21):box(e,9,ASH,x,.218,3.132,.092,7.292,.129)
    for x in (-2.163,0,2.163):box(e,67,GLOW,x,.207,3.082,.151,6.836,.119)
    named(s.sub(0,-3.596,3.401),f'M1   {title}',6.938,.805,base,white,
          'LANWAN   •   ISLAND LOOP      /      A 入口',style='transit')
    named(s.sub(0,4.084,3.453),f'M1   {title}',6.938,.805,base,white,
          'LANWAN   •   ISLAND LOOP      /      A 入口',style='transit',back=True)
    for x in (-4.168,4.168):
        for z in (1.516,2.768):
            box(f,9,ZINC,x,-2.39,z,.171,.661,.123)
        named(s.sub(x,-2.342,2.83,pi/2),'M1  环岛线',2.374,.615,'#103c4a',style='ribbon',back=True)
    elevator(s.sub(0,.84),False)
    # The open-backed bays show a local services poster even from the pier.
    box(e,68,IRON,0,3.662,1.664,2.987,.129,2.028)
    print_at(e,0,(0,3.741,1.662),2.87,(0,1,0))
    for a in (-1,1):
        box(e,68,INK,a*2.728,3.603,1.586,1.996,.127,1.382)
        print_at(e,1+(key+(a+1)//2)%3,(a*2.728,3.682,1.585),1.919,(0,1,0))
    if key in (0,3,4,5,7,10,11,18):
        for a in (-1,1):
            for y in (-4.369,4.36):
                tube(e,20,ALLOY,(a*4.25,y,.0),(a*3.653,y*.67,3.593),.098,10)
            box(e,9,shade,a*3.955,0,3.86,.171,9.494,.325)
        for v in (-1,1):
            cap(e,19,GLASS,0,v*4.174,3.886,8.423,1.149,.054)
            box(e,20,BRUSH,0,v*4.718,3.869,8.577,.115,.119)
            for x in np.linspace(-3.5,3.5,8):box(e,20,ALLOY,x,v*4.208,3.863,.089,1.111,.067)
    elif key%2:
        for x in np.linspace(-3.871,3.871,9):
            e.beam(4,TEAK,(x,-3.866,3.801),(x,.214,4.73),.153,.186,(1,0,0))
            e.beam(4,TEAK,(x,4.443,3.8),(x,.214,4.73),.153,.186,(1,0,0))
        for v in (-1,1):
            e.beam(55,shade,(0,.235,4.794),(0,.235+v*4.434,3.873),8.905,.12,(1,0,0))
    else:
        for i in range(24):
            box(e,4,TEAK,-4.003+.348*i,.144,3.952,.147,8.346,.172)
        for a in (-1,1):box(e,59,shade,a*4.038,0,3.919,.146,8.281,.283)
    footprint(s,0,1.973,3.35,3.257,0,1)
    footprint(s,0,.241,7.291,6.792,None,1)
    for a in (-1,1):
        footprint(s,a*3.821,.454,.54,6.26,0,1)
        for x in (1.955,3.489):bollard(s.sub(x*a,-4.041))
    s.put(g,10,True);s.put(e,1);s.put(f,3)
    s.scene.destination('地铁 M1 · '+title,s,0,-3.019)


def bench(s,c,clearance=.418):
    g,f=Mesh(),Mesh()
    for a in (-1,1):
        cap(g,9,IRON,a*1.083,0,0,.096,.475,.428)
        for z in (.021,.41):box(f,9,ZINC,a*1.083,0,z,.38,.816,.042)
        for i in range(5):
            x=(i-2)*.554
            tone=c if i!=4 else YELLOW
            cap(g,59,tone,x,a*.317,clearance,.537,.509,.081)
            g.beam(59,tone,(x,a*.121,.467),(x,a*.061,.996),.54,.068,(1,0,0))
            if i in (0,2,4):
                u=x-.253
                tube(f,20,BRUSH,(u,a*.158,.666),(u,a*.531,.666),.025,7)
                tube(f,20,BRUSH,(u,a*.535,.67),(u,a*.534,.461),.025,7)
        box(f,20,BRUSH,0,a*.543,.392,2.824,.054,.067)
    s.put(g,10,True);s.put(f,3)

def platform(s,key,name):
    # Track 1 at +Y is the inner loop, travelling clockwise. The shafts
    # occupy the last three metres at either end of the centre platform.
    g,f,b=Mesh(),Mesh(),Mesh()
    color=[SEA,PLUM,BOTTLE,INDIGO][key%4]
    wallpaint=[(.396,.411,.362),(.449,.431,.371),(.546,.527,.463),(.548,.519,.462)][key%4]
    cap(g,0,STONE,0,0,-1.48,57.8,7.284,1.4)
    cap(g,38,(.459,.499,.482),0,0,-.08,57.83,7.299,.08)
    cap(f,56,PIT,0,0,-1.671,64,17.034,.369)
    cap(f,0,ASH,0,0,4.351,64,17.788,.32)
    for a in (-1,1):
        cap(f,22,wallpaint,0,a*8.468,-1.304,64,.365,5.708)
        cap(f,59,color,0,a*8.229,.743,64,.136,.164)
        cap(f,20,BRUSH,0,a*8.234,-1.343,64,.127,1.382)
        cap(f,59,color,0,a*8.234,2.394,64,.128,.643)
        cap(f,9,IRON,0,a*5.2,3.63,64,.11,.118)
        # Portals connect both bores without filling their mouths.
        cap(g,0,STONE,a*31.805,0,-1.38,.45,3.893,5.74)
        cap(g,9,INK,a*28.728,0,0,.101,7.268,3.08)
        elevator(s.sub(a*25.85,0,0,-a*pi/2),True)
        if key in (8,12):
            other='中央车站' if key==8 else '明湾站厅'
            named(s.sub(a*25.61,0,3.217,-a*pi/2),('B   '+other) if a<0 else ('A   '+name),
                  3.156,.404,'#154738',style='plain')
        cap(f,9,BRUSH,0,a*3.81,3.047,60,.227,1.339)
        cap(f,59,color,0,a*3.61,2.964,60,.481,.274)
        cap(f,20,PAPER,0,a*3.47,3.281,59.922,.316,.13)
        for x in (-21.196,-7.71,7.71,21.196):
            named(s.sub(x,a*8.154,1.744,0 if a>0 else pi),f'{key+1:02}   {name}',5.196,1.084,
                  '#192f3a',style='transit',second='M1   LANWAN   /   ISLAND LOOP')
        for j,x in enumerate((-15.,0.,15.)):
            box(f,9,INK,x,a*8.112,1.546,3.685,.194,2.524)
            print_at(f,(key+j)%3+1,(x,a*7.998,1.548),3.58,(0,-a,0))
        # Track doors are staggered every 7.32 m, exactly at the car doors.
        centers=[j*CARS+CARS*.25*q for j in (-1,0,1) for q in (-1,1)]
        barriers=[(-28.721,centers[0]-.893)]+[(x+.893,u-.893) for x,u in zip(centers,centers[1:])]+[(centers[-1]+.893,28.721)]
        for x0,x1 in barriers:
            m=(x0+x1)/2
            cap(g,20,ZINC,m,a*3.521,0,x1-x0,.115,.192)
            cap(g,19,GLASS,m,a*3.521,.192,x1-x0,.043,1.34)
            cap(b,20,BRUSH,m,a*3.521,1.517,x1-x0,.094,.066)
            for z in (.352,.439,1.127):box(b,59,color,m,a*3.521,z,x1-x0,.06,.025)
            for x in (x0,m,x1):
                box(g,20,BRUSH,x,a*3.52,.801,.119,.173,1.607)
                cap(b,20,IRON,x,a*3.521,1.597,.126,.186,.077)
        for j,x in enumerate(centers):
            box(b,9,INK,x,a*3.54,2.764,1.707,.18,.413)
            cap(b,12,SEA,x,a*3.416,2.629,1.33,.074,.053)
            for u in (-.79,.79):
                box(b,9,ALLOY,x+u,a*3.51,2.01,.094,.096,1.292)
                box(b,12,JAFFA,x+u,a*3.391,1.893,.053,.066,.329)
            for side in (-1,1):
                box(b,59,WHITE,x+side*.87,a*2.891,.01,.103,.544,.01)
            cap(b,9,YELLOW,x,a*3.472,.006,1.51,.323,.004)
            # Raised tactile hazard plates.
            for n in range(10):
                for off in (-.06,.06):
                    box(b,59,SUN,x+(n-4.5)*.142,a*(3.455+off),.018,.062,.062,.015)
        for z,y,w,t,m,c in ((.006,3.09,.116,.008,59,SUN),(.005,2.411,.308,.008,59,GOLD),
                       (.012,2.313,.038,.009,59,YELLOW),(.012,2.509,.038,.009,59,YELLOW),
                       (3.317,1.822,.31,.089,12,GLOW),(3.392,1.822,.348,.121,9,ZINC)):
            box(f,m,c,0,a*y,z,56.419,w,t)
        for j in range(-4,5):
            x=j*6.8
            box(f,20,BRUSH,x,a*7.371,3.316,.224,.161,2.14)
            box(f,20,ZINC,x,a*5.634,3.885,.162,5.549,.179)
            box(b,12,GLOW,x,a*7.011,3.729,4.41,.286,.078)
            tube(b,9,IRON,(x,a*5.2,3.67),(x,a*5.2,3.978),.078,7)
            box(b,9,IRON,x,a*8.186,1.551,.109,.094,3.167)
    # Baffles, concealed utility ducts, fluted enamel columns, route boards.
    for y in np.linspace(-3.362,3.362,31):
        box(b,20,BRUSH if key%2 else OYSTER,0,y,3.582,58.14,.061,.211)
    for k in range(-5,6):
        x=k*5.614
        box(f,0,ENAMEL,x,0,4.188,.441,8.547,.414)
        for y in (-3.352,-1.,1.,3.352):
            box(b,9,ASH,x,y,3.856,.057,.062,1.05)
    for x in (-21.67,-11.226,0.,11.226,21.67):
        for a in (-1,1):
            box(b,20,color,x+a*.371,0,1.82,.032,.681,3.64)
            box(b,22,LINEN,x,a*.336,1.844,.709,.033,3.628)
        box(g,20,BRUSH,x,0,1.831,.72,.644,3.662)
        cap(b,20,IRON,x,0,.006,.774,.716,.383)
        cap(b,59,color,x,0,1.001,.763,.718,.118)
        cap(b,20,BRUSH,x,0,3.171,1.121,1.047,.349)
        for u in (-1,1):
            q=s.sub(x+u*.401,0,1.84,u*pi/2)
            named(q,'出口  EXIT',.58,.141,'#22553a',style='plain',kind=3)
    for x in (-15.187,-7.321,7.321,15.187):bench(s.sub(x,0),color)
    for a in (-1,1):
        for x in (-16.31,0,16.31):
            named(s.sub(x,a*2.886,2.617,0 if a==1 else pi),
                ('1   内环   /   顺时针' if a==1 else '2   外环   /   逆时针'),4.372,.613,
                '#113e4c' if a==1 else '#7e361a',second='CLOCKWISE   /   INNER LOOP' if a==1 else 'COUNTERCLOCKWISE   /   OUTER LOOP',
                style='transit',back=True)
            for u in (-1.588,1.588):box(b,9,ASH,x+u,a*2.887,3.158,.039,.046,.627)
        for x in (-19.682,19.682):
            named(s.sub(x,a*1.41,2.672,pi/2),'↑   出口    EXIT',2.17,.489,'#155333',style='plain',back=True)
            for u in (-.841,.841):box(b,9,IRON,x,a*1.41+u,3.172,.042,.039,.649)
        for x in (-27,27):box(b,9,PLUM,x,a*2.357,.797,.459,.417,1.61)
    for x in (-4.93,4.93):
        cap(g,20,IRON,x,0,0,.158,1.971,2.21)
        for sign in (-1,1):
            print_at(f,0,(x+.089*sign,0,1.461),1.843,(sign,0,0))
    s.put(g,10,True);s.put(f,1);s.put(b,3)

def metro(p):
    p.line=Loop(p)
    posters(p.atlas)
    p.transit_finish=True
    for j,(s,b) in enumerate(zip(p.line.shaft,p.line.concourse)):
        title=STOPS[j][0]
        street(s,j,title,STOPS[j][3] is not None)
        platform(b,j,title)
    p.transit_finish=False
    twin_tubes(p)
    from rolling import vehicles
    p.transit_finish=True
    vehicles(p)
    p.transit_finish=False

