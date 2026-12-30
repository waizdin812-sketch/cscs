"""Songyuan open-air teaching pool on the old, enclosed swimming court.

The changing building retains its address, doors, stairs and apartment.
The water occupies an actual excavated basin between the old terraces.
The continuous paved route runs round either side, from the east fence
through the reopened court and the door of the changing building.
"""
from wildpaths import *
import headlands,marine
from region import Local

LAPIS=(.032,.159,.258)
PORCELAIN=(.711,.758,.727)
TILE=(.239,.497,.582)
SIGNAL=(.831,.138,.035)
SKY=(.149,.441,.548)
CEMENT=(.403,.429,.398)
PLUM=(.245,.066,.052)
SUN=(.825,.516,.067)
GAUZE=(.62,.63,.567)

def reclaim(p,s):
    def discard(page,j,kind,model,finish):
        k,_,_,rs=p.pages[page]
        r=rs[j]
        idx,m=r[:2].view('<i4')
        assert k==kind and idx==model and m==finish and 0<=idx<p.base,(page,j,k,idx,m)
        assert np.linalg.norm(s.local(r[[9,17]]))<18.91
        for variant in (1,2,4):p.revisions[variant].append((page,j,idx,m))
        return r
    discard(8822,0,10,3728,7)
    discard(8822,12,10,3734,22)
    r=discard(8822,11,10,3733,0)
    # The two end walls and all ten seating tiers share a concrete mesh.
    # Keep the original tier faces, remove the walls across both entrances.
    v,f=p.models[3733][:2]
    pieces=v[f,:3].reshape(12,36,3)
    keep=np.repeat(np.ptp(pieces[:,:,2],axis=1)>25.9,12)
    assert len(f)==144 and keep.sum()==120
    p.add(v,f[keep],0,r[6:22],10,True)
    # Former end-wall lettering and raised metal tags would hang in space.
    for page,begin,count,kind in ((8877,5,2,1),(8892,0,1,3),(8893,0,3,3),
                                  (8894,0,2,1),(8895,0,1,3),(8896,0,3,3)):
        for i in range(count):
            first=2922 if page==8877 or (page in (8893,8896) and i!=1) else 2915
            for j,mat in enumerate((3,9,23)):discard(page,begin+3*i+j,kind,first+j,mat)
    h,world,x,y=window(s,(-17.,17.,-15.,15.))
    depth=np.maximum(abs(x)-10.74,abs(y)-6.938)
    h-=(1.-smooth(depth/2.35))*1.717

def ringdeck(g,mat,c,w,d,a,b,h,z):
    for i in (-1,1):
        box(g,mat,c,.0,i*(b+d)*.5,z-h*.5,w*2.,d-b,h)
        box(g,mat,c,i*(a+w)*.5,.0,z-h*.5,w-a,2.*b,h)

def basin(s):
    # A continuous waterproof shell. Traffic on the public pavement
    # cannot see beneath the deck or fall between a wall and its lining.
    g,b,d=Mesh(),Mesh(),Mesh()
    ringdeck(g,7,CEMENT,37.,36.,12.,8.51,.157,-.054)
    ringdeck(g,22,PORCELAIN,12.,8.51,8.379,4.274,.314,-.018)
    ringdeck(g,38,TILE,8.38,4.275,8.,3.92,1.46,.016)
    box(g,38,TILE,.0,.0,-1.366,16.74,8.472,.264)
    box(d,73,(.066,.353,.448),.0,.0,-.134,16.005,7.841,.049)
    # Drain ridges, individually tiled coping and lap markings.
    for a in (-1,1):
        y=a*4.093
        for j in range(40):
            q=-7.8+j*.4
            box(b,22,tint(PORCELAIN,.883+.097*cos(j*2.71)),q,y,.018,.395,.338,.032)
            box(b,68,PEWTER,q,y+a*.302,-.012,.396,.134,.027)
            for k in range(4):
                box(b,68,DARKSEA,q-.15+.10*k,y+a*.302,.006,.028,.103,.013)
        for j in range(21):
            box(b,22,PORCELAIN,a*8.182,-4.+.4*j,.019,.361,.394,.033)
        for z in (-.089,-.964):
            box(b,69,LAPIS,.0,a*3.915,z,16.,.015,.118)
        for y0 in (-2.94,-.98,.98,2.94):
            box(b,69,LAPIS,a*7.997,y0,-.784,.024,.158,.949)
    for lane in range(1,4):
        y=-3.92+1.96*lane
        tube(b,68,STEELWORK,(-8.292,y,-.071),(8.292,y,-.071),.019,7)
        for j in range(74):
            x=-8.+16.*(j+.5)/74.
            col=PORCELAIN if j%4 in (0,3) else SIGNAL if abs(x)>5.64 else LAPIS if lane!=2 else SUN
            tube(b,69,col,(x-.095,y,-.064),(x+.095,y,-.064),.068,8)
    # A wide set of shallow submerged teaching steps with a continuous
    # collision run. The slope reaches the floor at the same projection.
    g.face(38,TILE,[(-8.,2.176,.011),(-5.281,2.176,-1.23),(-5.281,3.87,-1.23),(-8.,3.87,.011)],
           normal=(1.241,.0,2.719))
    for j in range(8):
        x=-7.831+j*.34
        box(b,22,PORCELAIN,x,3.017,-.602-j*.077,.343,1.707,1.218-.154*j)
    for a in (-1,1):
        x=5.632*a
        side=-a
        y=side*3.75
        for i in (-1,1):
            u=x+.308*i
            line=[(u,y,-1.221),(u,y,.453)]
            for t in np.linspace(.0,pi,10)[1:]:
                line.append((u,y+side*(1.-cos(t))*.288,.453+sin(t)*.309))
            line.append((u,y+side*.576,.015))
            for p,q in zip(line,line[1:]):tube(b,68,BRUSH,p,q,.037,9)
        for z in (-.184,-.474,-.764,-1.054):
            box(b,68,PEWTER,x,y,z,.624,.124,.047)
    for lane in range(4):
        y=-2.94+1.96*lane
        x=8.231
        box(b,68,BRUSH,x,y,.113,.27,.22,.191)
        box(b,69,LAPIS,x,y,.232,.476,.479,.087)
        box(b,60,PORCELAIN,x,y,.28,.444,.45,.021)
        box(b,69,LAPIS,.0,y,-1.228,14.47,.106,.013)
    s.put(g,10,True);s.put(d,11);s.put(b,1)
    footprint(s,.0,.0,27.42,26.771,0,0,1)
    for a in (-1,1):
        footprint(s,10.729*a,.0,3.636,15.324,2,0,1)
        footprint(s,.0,6.24*a,21.79,3.463,2,0,1)
    measured_path(s,'guild_pool_water',[(-9.,3.018,.023),(-8.,3.018,.034),
            (-5.285,3.018,-1.192),(-4.76,3.018,-1.21)],True)

def pennants(s,g,b):
    def droop(y):
        return 2.58+.375*(y/7.965)**2
    for sign in (-1,1):
        x=5.733*sign
        for side in (-1,1):
            y=side*7.963
            tube(g,68,BRUSH,(x,y,-.049),(x,y,3.064),.047,9)
            tube(b,68,PEWTER,(x,y,-.01),(x,y,.193),.105,8)
        for j in range(24):
            y,z=-7.963+j*.6636,-7.963+(j+1)*.6636
            tube(b,68,PEWTER,(x,y,droop(y)),(x,z,droop(z)),.009,5)
            col=(LAPIS,PORCELAIN,SIGNAL,PORCELAIN)[j%4]
            a=(x,y+.142,droop(y+.142))
            d=(x,z-.142,droop(z-.142))
            low=(x+.101+.059*cos(j*.631),.5*(y+z)+.02,droop(.5*(y+z))-.352)
            b.face(78,col,[a,d,low,(x+.106+.059*cos(j*.631),.5*(y+z)+.009,low[2]+.008)])
            b.face(78,col,[d,a,(x+.106+.059*cos(j*.631),.5*(y+z)+.009,low[2]+.008),low])

def rescue(s):
    """Raised poolside observation chair and parasol facing the basin."""
    g,d=Mesh(),Mesh()
    for side in (-1,1):
        x=side*.34
        for y in (-.46,.46):
            tube(g,68,BRUSH,(x,y,.0),(x,y*.455,1.692),.043,8)
            tube(d,68,PEWTER,(x,y,-.037),(x,y,.063),.103,8)
        tube(g,68,BRUSH,(x,.186,1.61),(x,.276,2.121),.037,8)
        tube(d,68,BRUSH,(x,-.308,1.77),(x,.222,1.77),.031,8)
    for j in range(5):
        y=-.524+.054*j
        tube(g,68,BRUSH,(-.344,y,.24+.249*j),(.344,y,.24+.249*j),.034,8)
    for j in range(3):
        box(g,69,PORCELAIN,.0,-.114+.137*j,1.58,.643,.121,.069)
        box(g,69,SIGNAL,.0,.26,1.79+.133*j,.645,.053,.114)
    tube(g,68,BRUSH,(.0,.4,-.027),(.0,.4,3.637),.041,9)
    for j in range(16):
        def polar(t,h):
            return np.array((h*cos(t*pi/8.),.37+h*sin(t*pi/8.),3.62-.389*h-.044*h*h))
        a,b,c,d0=polar(j,.082),polar(j,1.224),polar(j+1,1.224),polar(j+1,.082)
        col=(SIGNAL if j%4<2 else PORCELAIN)
        d.face(78,col,[a,b,c,d0],normal=(.0,.0,1.))
        d.face(78,col,[a,d0,c,b],normal=(.0,.0,-1.))
        d.face(78,col,[b,c,c-(0.,.0,.121),b-(0.,.0,.121)])
        tube(d,68,BRUSH,a-(.0,.0,.042),b-(.0,.0,.042),.017,5)
    marine.ring(d,.451,-.491,.733,.308,.072,SIGNAL,True)
    s.put(g,10,True);s.put(d,1)
    footprint(s,.0,.0,1.174,1.321,0)
    spot(s,.0,-.117,-88.,14,1.187,(8,19),SEATED)

def grandstand(s,side):
    rng=np.random.default_rng(37+side)
    g,d=Mesh(),Mesh()
    for j in range(5):
        z=.364*(j+1)
        y=side*(9.+.87*j)
        for i in range(29):
            x=(i-14)*.866
            if i%10 in (2,3) or i==27:continue
            c=(LAPIS if i//4%4==0 else PORCELAIN if j==1 else SKY)
            box(d,69,c,x,y-side*.217,z+.04,.479,.418,.072)
            box(d,68,PEWTER,x,y-side*.057,z+.036,.518,.068,.07)
            box(d,69,tint(c,.79),x,y-side*.021,z+.112,.473,.054,.188)
            if rng.random()<.094:
                spot(s,x,y-side*.54,-side*90.+rng.uniform(-9.,9.),-1,z-.34,(9,18),SEATED)
        for x in (-9.97,-1.29,7.36):
            for h in (0.,.182):
                box(g,7,CEMENT,x,y-side*(.248 if h==.0 else -.186),z+h-.363,.92,.438,.726)
            box(d,59,SUN,x,y-side*.394,z+.014,.924,.095,.026)
            box(d,59,SUN,x,y+.04*side,z+.198,.924,.064,.026)
    # A sloping canvas shade over the upper tiers, closing only the
    # back rail. Leave a clear view over the pool from all lower rows.
    for x in (-12.54,-6.27,.0,6.27,12.54):
        y=side*13.38
        tube(g,68,BRUSH,(x,y,-.086),(x,y,5.412),.116,10,.092)
        g.beam(68,PEWTER,(x,y,4.53),(x,side*8.451,5.4),.16,.202,(1.,.0,.0))
        tube(d,68,BRUSH,(x,y,3.514),(x,side*10.24,5.08),.056,8)
        tube(d,68,PEWTER,(x,y,5.38),(x,side*8.451,5.39),.034,8)
        box(d,67,PORCELAIN,x,side*8.46,5.27,1.074,.193,.116)
    for j in range(24):
        x=(j-12)*1.045
        edge=[(x,side*13.51,4.711),(x,side*8.31,5.57),
              (x+1.045,side*8.31,5.57),(x+1.045,side*13.51,4.711)]
        col=GAUZE if j%2 else SKY
        for k in (-1,1):d.face(78,col,edge,normal=(.0,.0,k))
        tube(d,68,BRUSH,edge[0],edge[1],.037,7)
        box(d,78,col,x+.5225,side*8.311,5.433,1.05,.064,.274)
    guard(g,d,(-12.87,side*12.873,1.817),(12.87,side*12.873,1.817),1.197,LAPIS,True)
    s.put(g,10,True);s.put(d,1)

def court(s):
    g,d=Mesh(),Mesh()
    pennants(s,g,d)
    for x,k in ((-11.911,-1),(12.583,1)):
        for sign in (-1,1):
            # The wide opening between jambs aligns with the entry fence.
            y=5.39*sign
            box(g,0,CEMENT,x,y,.451,.313,5.614,1.009)
            box(g,69,LAPIS,x,y,.96,.37,5.66,.119)
            guard(g,d,(x,y-2.71,.991),(x,y+2.71,.991),.784,SKY,True)
        for i in (-1,1):
            y=i*2.497
            box(g,68,LAPIS,x,y,1.65,.209,.218,3.38)
            box(d,67,PORCELAIN,x,y,2.721,.291,.291,.129)
        box(g,68,LAPIS,x,.0,3.112,.363,5.342,.782)
        named(s.sub(x+.212*k,.0,3.137,k*pi*.5),'松 原    /    游 泳 场',4.856,.694,'#194b61',
              second='SONGYUAN   AQUATICS    07:00  –  19:00',back=True,material=68)
        named(s.sub(x-.19*k,.0,3.138,-k*pi*.5),'出口    /    EAST GATE' if k==1 else '更衣室   /   淋浴',
              4.439,.564,'#326574',material=68)
        footprint(s,x,5.517,.763,6.58,0)
        footprint(s,x,-5.517,.763,6.58,0)
    named(s.sub(.0,-8.024,1.792,pi),'浅水教学池    水深 1.1 m    禁止跳水',4.874,.429,'#972e23',material=68)
    for x in (-2.206,2.206):
        tube(g,68,BRUSH,(x,-8.047,.0),(x,-8.047,1.841),.047,7)
    marine.ring(d,-4.92,-8.012,1.098,.337,.067,SIGNAL,True)
    box(g,68,BRUSH,-4.92,-8.089,.702,.109,.072,1.448)
    s.put(g,10,True);s.put(d,1)
    for side in (-1,1):grandstand(s,side)
    rescue(s.sub(2.74,7.581,-.018))
    lockers(s.sub(13.043,5.741,-.054,pi*.5),8,0)
    lockers(s.sub(13.043,-5.741,-.054,pi*.5),8,1)
    for i,sign in enumerate((-1,1)):
        spot(s,-3.761+7.36*i,2.941*sign,33.-i*215.,13+i,-1.226,(10,17),TALK)
        spot(s,-3.152+5.622*i,.967*sign,102.-i*165.,14-i,-1.226,(7,16))
        walk(s,-6.419,5.46*sign,6.437,5.46*sign,-.013,14-i,(8,17))
    sound(s,'Pool',.0,.0,.367,34.,.673,7.3,hours=(7,19),pitch=1.043)
    sound(s,'Spray',-7.,3.,-.118,15.2,.29,2.3,hours=(7,19),gap=(4.,15.),pitch=1.24)
    sound(s,'Chiller',-11.512,-7.,.237,16.,.209,2.54,pitch=1.061)

def baths(p):
    s=Local(p,(60.,227.,17.61247),-.12)
    reclaim(p,s)
    basin(s)
    court(s)
    footprint(s,25.18,.0,29.33,3.487,2,0,1)
    footprint(s,-12.293,.0,2.674,3.261,2,0,1)
    # The grid cell just north of the hinge clears its masonry reveal.
    # The closer one overlaps the jamb when the actor has a 34 cm radius.
    keepoff(p,46.5,229.5,.48)
    headlands.landing(s.sub(-14.,.74,.0,pi),'lap',-3.715,1.96,-.054)
    for sign in (-1,1):
        measured_path(s,'guild_terrace_'+str(1+sign),
            [(39.566,.0,-.031),(37.,.0,-.02),(16.,.0,-.031),(12.57,.0,-.032),
             (10.261,.0,.002),(10.194,5.846*sign,.002),(6.335,6.117*sign,.002),
             (-6.39,6.117*sign,.002),(-10.292,5.846*sign,.002),(-10.294,.0,.002),
             (-12.883,.0,-.025)],True)
    p.stats['outdoor_training_lanes']=4
