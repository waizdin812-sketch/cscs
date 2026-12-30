"""The town side of North Bay airport. Keep the terminals, runway, vehicle
movement, train approaches and bridge grade at their surveyed positions.
Y decreases towards the cliffs. Extra frontage is all on the public side.
"""
from publicworks import *
from region import height,sample
from mesh import transform
import harbour,porttown,windbreak,yards
from math import sin,cos,pi,floor
from functools import lru_cache
import numpy as np

PAVING=(.395,.349,.287)
LIME=(.606,.614,.576)
DARK=(.117,.126,.114)
RUSTIC=(.395,.193,.062)
GOLD=(.722,.539,.169)
MILK=(.758,.718,.605)
TEAL=(.027,.142,.132)
TREES=(-1,-2,-4)

def boulevards(s):
    # Join the coach stand to the service street, with a separate traffic
    # lane past the rental offices and a turnaround for overnight guests.
    terrace(s,-172.,-69.,-125.,-7.51,fade=8.2,drop=.138)
    terrace(s,-67.,58.,-134.76,-122.,fade=5.7,drop=.16)
    terrace(s,-143.,-60.,-137.72,-116.,fade=7.31,drop=.179)
    for x,w,y,z in ((-132.,8.284,-88.776,.032),(-167.,7.763,-68.474,.043)):
        near=-41.61 if x==-132. else -34.717
        far=y-4.55
        yards.lane(s.sub(x,.5*(near+far),.0,.5*pi),near-far,w,z,
            cutouts=[(i-.5*(near+far),7.041)for i in (-48.494,y)],arrows=x>-140.)
    # Extend both transverse roads to the hotel and the taxi rank.
    yards.lane(s.sub(-159.411,-48.494),16.954,13.096,.035,arrows=False,cutouts=[(-7.588,4.252)])
    yards.lane(s.sub(-149.592,-68.271),34.841,9.447,.036,paint=None,
               cutouts=[(-16.991,4.178),(17.48,4.391)])
    yards.lane(s.sub(-141.747,-89.03),19.009,8.551,.033,arrows=False,
               cutouts=[(-7.24,4.21),(9.781,4.216)])
    yards.lane(s.sub(-147.114,-108.378,.0,pi*.5),38.737,8.272,.028,paint=None,cutouts=[(17.97,4.754),(-15.,4.183)])
    yards.lane(s.sub(-109.363,-123.384),75.785,8.261,.034,paint=None,cutouts=[(37.,6.25),(-37.,4.31)])
    yards.lane(s.sub(-72.,-116.681,.0,pi*.5),21.758,11.991,.036,
               cutouts=[(-5.61,4.72)],arrows=False)
    # The existing airport bridge approaches x=+72. Do not bury its
    # rising kerb. Between the old buses and the runway all access remains
    # through the signed gate rather than through the new streets.
    for x in (-132.,-72.):
        yards.crossing(s.sub(x,-82.451,.0,.5*pi),8.236 if x==-132. else 11.877,3.093,.061)
    yards.crossing(s.sub(-140.25,-48.488),13.01,3.088,.069)
    yards.crossing(s.sub(-81.32,-89.032),8.33,2.883,.066)
    yards.crossing(s.sub(-108.712,-123.38),8.18,3.672,.059)
    # Taxi lay-by at the blind end, screened from the runway fence.
    yards.surface(s,-151.054,-23.284,37.716,36.776,60,yards.CONCRETE,.014,1)
    yards.parking(s.sub(-149.157,-31.984),8,5.267,2.815,742,.7,.048)
    yards.parking(s.sub(-150.893,-10.132,.0,pi),11,5.198,2.757,668,.863,.051)
    yards.shelter(s.sub(-147.,-39.078,.039,pi),'北湾 T1  /  出租车','TAXI   ·   STAND',mask=6)
    yards.post(s.sub(-157.777,-40.575,.03,pi),'出租车上客点','T1    /    TAXIS')
    border(s.sub(-168.728,-18.5,.0,pi*.5),24.399,1.28,827,glow=False)
    for k,x in enumerate((-161.271,-142.56)):
        lamp(s.sub(x,-37.041,.033,pi),1,1.317)
    for x in (-138.361,-161.67):pit(s.sub(x,-24.183,.026),1,5.64)
    # A larger planting island closes the old straight seaward stub.
    yards.surface(s,-149.256,-59.323,26.186,8.522,52,PAVING,.081)
    yards.parking(s.sub(-149.251,-59.28,.0,pi),8,5.134,2.734,22,.82,.096)
    for x in (-161.43,-137.58):lamp(s.sub(x,-59.23,.096),0,.98)
    yards.post(s.sub(-161.216,-56.234,.096,pi),'观景步道   ←','CLIFF WALK')
    yards.surface(s,-149.861,-77.715,26.843,9.29,52,PAVING,.092)
    border(s.sub(-149.816,-79.368,.091),19.211,2.344,824,glow=True)
    for k,x in enumerate((-158.117,-149.671,-141.113)):
        bench(s.sub(x,-76.969,.097),2)
        pit(s.sub(x,-81.349,.092),1+k,5.146+.81*k)
    yards.surface(s,-138.847,-83.927,12.298,1.649,60,PAVING,.021)
    yards.surface(s,-154.204,-83.927,18.462,1.649,60,PAVING,.02)
    # Walkway around the drop-off, stays behind the shelter's queue.
    walk(s,-154.871,-34.994,-139.014,-35.013,.046,4,(6,23))
    walk(s,-148.336,-75.883,-157.638,-75.74,.109,19,(8,19))
    spot(s,-158.019,-76.916,-94.,4,.179,(7,18),SEATED)
    sound(s,'Regional',-152.71,-42.381,1.176,27.,.216,3.573,(5,23),(28.,67.),.872)

@shopfit.indoor
def curbside(s):
    # Two-sided lodging on the apron road. Hotel housekeeping and the
    # baker share a narrow way behind the storefronts, clear of the bins.
    yards.jointed(s,-110.176,-106.326,64.549,25.895,52,PAVING,.107,2.477)
    # The kerb and service road met over a 73 mm open joint. Carry
    # the road up to the sidewalk on a sloped gutter across the frontage.
    g,b=Mesh(),Mesh()
    for i in range(24):
        a=-142.45+2.691*i
        f=a+2.691
        c=(.313,.316,.293) if i%4 else (.276,.28,.257)
        g.face(60,c,[(a,-92.537,.037),(a,-93.499,.115),(f,-93.499,.115),(f,-92.537,.037)],
               normal=(0,.081,1.))
        if i in (1,7,12,18,21):
            box(b,68,DARK,a+.422,-92.86,.069,.752,.214,.019)
            for j in range(9):box(b,68,BRUSH,a+.13+j*.074,-92.86,.081,.029,.194,.019)
        else:
            box(b,68,DARK,a,-93.062,.081,.012,.255,.009)
    s.put(g,10,True);s.put(b,1)
    footprint(s,-110.176,-93.134,64.549,.88,2,0,1)
    for j,(x,y,w,desc) in enumerate(((-87.57,-99.203,16.722,('蓝尾航空   /   票务中心','lobby',3,2,4)),
                                (-105.798,-98.405,16.711,('起航早点铺','diner',2,1,1)),
                                (-131.094,-99.949,19.773,('岬角宾馆','lobby',5,4,5)))):
        t=s.sub(x,y,.129,pi)
        harbour.building(t,w,desc,81+j)
        footprint(t,.0,.191,1.717,4.947,2,1,1)
        measured_path(t,'lobby_aerodrome'+str(j),[(.0,-6.428,-.091),(.0,-1.993,-.017),(.0,.417,.039),(.0,2.244,.056)],True)
        if j!=2:binbox(t.sub(w*.368,16.298,-.037,pi),True)
        s.scene.stats['airport_frontage']+=1
    for u in (-91.873,-100.974,-111.732):
        yards.patio(s.sub(u,-96.829,.127,pi),int(abs(u))%4,1)
    for j,x in enumerate((-81.492,-96.779,-114.851,-123.483,-139.674)):
        pit(s.sub(x,-94.912,.122),1+j%3,5.512+.691*cos(j))
        if j%2:lamp(s.sub(x-.963,-94.785,.131,pi),1,1.047)
    yards.post(s.sub(-116.737,-97.423,.126,pi),'旅客服务    /    T1','客房  ·  早餐  ·  票务')
    walk(s,-139.781,-95.814,-117.46,-95.912,.119,3,(7,21))
    walk(s,-112.933,-95.133,-82.33,-95.091,.126,20,(7,19))
    walk(s,-84.541,-117.41,-113.337,-117.932,.127,6,(8,18))
    sound(s,'Trays',-105.41,-105.149,1.745,17.,.247,4.356,(5,13),(9.,26.),1.086)
    sound(s,'Regional',-130.313,-99.31,2.146,19.,.178,3.298,(7,22),(13.,33.),1.093)
    # Tie the fuel station and P3 to the western connector. Leave the
    # original filling hoses and every stop in both parking rows clear.
    yards.lane(s.sub(132.012,-71.591,.0,.5*pi),33.153,9.186,.028,paint=None,arrows=False)
    yards.surface(s,122.884,-89.124,28.388,8.372,8,ASPHALT,.036,1)
    yards.crossing(s.sub(114.31,-89.146),8.336,2.792,.054)
    yards.post(s.sub(138.69,-56.371,.046,pi),'P3    长时停车','长停区出口   /   EXIT')
    for j in range(3):
        u=-58.981-11.749*j
        border(s.sub(140.312,u,.0,pi*.5),8.378,1.974,814+j,glow=False)
        pit(s.sub(143.015,u,.02),j+1,6.231)
    # Visible stop bars at both ends of the fuel station. The outside
    # sidewalk follows the road rather than closing off the entrance.
    yards.jointed(s,138.227,-72.018,2.774,33.872,52,LIME,.107,2.75)
    walk(s,138.131,-59.781,138.143,-85.412,.128,5,(6,21))
    measured_path(s,'lobby_p3',[(132.,-49.742,.061),(132.,-73.055,.05),(132.,-89.124,.048),(83.,-89.124,.05)],True)
    measured_path(s,'lobby_coach', [(-131.76,-17.678,.052),(-131.91,-48.496,.063),
                  (-132.,-89.013,.048),(-72.062,-89.026,.053),(-72.062,-123.345,.056),
                  (-147.214,-123.337,.047),(-147.118,-89.,.052)],True)

def turnout(t,n,slope=.032):
    # The rail has open sightlines and low heel plates, with short gaps
    # between each length to follow the changing tangent of the cliff.
    g,b=Mesh(),Mesh()
    span=n*2.144
    cap(g,0,LIME,span*.5,.0,-.72,span,.324,.953)
    for j in range(n+1):
        x=j*2.144
        cap(g,68,RAIL,x,.0,.205,.098,.107,1.073)
        cap(b,68,BRUSH,x,.0,.228,.179,.191,.042)
        if j%3==0:box(b,69,GOLD,x,.064,.96,.084,.032,.095)
    for j,z in enumerate((.514,.794,1.061,1.249)):
        tube(g if j==3 else b,68,BRUSH if j==3 else RAIL,(.0,.0,z),(span,.0,z),.05 if j==3 else .019,7)
    t.put(g,10,True);t.put(b,1)
    footprint(t,span*.5,.0,span,.538,0,0,1)

def overlook(q,k):
    g,b=Mesh(),Mesh()
    # A timber deck on square cut piers. Butt joints alternate above
    # the double bearer. Railing on the three exposed sides only.
    for i in range(5):
        x=(i-2)*2.136
        for j in (-2.131,2.131):
            cap(g,0,PAVING,x,j,-2.181,.418,.416,2.07)
            box(g,68,DARK,x,j,-.161,.512,.471,.137)
        box(g,4,TEAK,x,.0,-.117,.156,5.499,.205)
    for j in range(30):
        y=(j-14.5)*.181
        pivot=(j%2-.5)*2.128
        for start,end in ((-4.38,pivot-.009),(pivot+.009,4.38)):
            x=.5*(start+end)
            c=tint(TEAK,1.019+.163*sin(j*2.381+k+x))
            box(g,4,c,x,y,.037,end-start,.175,.093)
            for a in (-1,1):
                tube(b,68,BRUSH,(x+a*(end-start-.12)*.5,y,.081),(x+a*(end-start-.12)*.5,y,.091),.013,5)
    q.put(g,10,True);q.put(b,3)
    footprint(q,.0,.0,8.71,5.44,2,0,1)
    turnout(q.sub(-4.29,-2.636),4)
    for a in (-1,1):
        turnout(q.sub(a*4.291,-2.643,.0,pi*.5),2)
    bench(q.sub(.0,.126,.084),k%3)
    spot(q,-.476,-.035,-91.,4 if k else 20,.148,(10,18),SEATED)
    spot(q,2.648,-1.597,-105.,19 if k else 3,.089,(7,17),TALK)
    sound(q,'Quay',-.33,-3.036,.053,38.,.237,7.117,pitch=.879+.121*k)

def promenade(s):
    # The main pedestrian line is on the landward side of the railing.
    # Leave the last 11 m of the bridge approach untouched.
    yards.jointed(s,-44.82,-133.974,204.847,4.893,52,PAVING,.071,2.913)
    for j,x in enumerate((-127.206,-71.452,-8.364,54.03)):
        end=-127.551 if x<-68. else -123.486
        n=-end
        yards.jointed(s,x,.5*(end-131.612),4.311,131.612-n,52,PAVING,.061,1.71)
        for a in (-1,1):
            y=end+(131.612-n)*-.5
            tube_stone(s.sub(x+2.815*a,y,.033))
    yards.surface(s,-140.383,-106.178,4.498,26.996,60,yards.CONCRETE,.089)
    stops=[-147.088,-122.44,-113.832,-30.372,-21.786,57.504]
    for i in range(0,5,2):
        turnout(s.sub(stops[i],-136.232),round((stops[i+1]-stops[i])/2.144))
    for j,x in enumerate((-118.146,-26.089)):
        terrace(s,x-4.934,x+4.934,-142.31,-134.211,fade=3.87,drop=.21)
        overlook(s.sub(x,-139.101),j)
    for j,x in enumerate(np.arange(-141.38,55.,11.679)):
        if min(abs(x+118.146),abs(x+26.089))<5.251:continue
        lamp(s.sub(x,-135.281,.083,pi),2 if j%2 else 0,.938)
        if j%3==1:
            bench(s.sub(x+2.516,-132.33,.076),2)
            if j%2:
                spot(s,x+2.245,-132.49,-81.,18,.148,(9,18),SEATED)
        if j%5==1:binbox(s.sub(x-1.303,-135.636,.076))
    for j,(a,u) in enumerate(((-140.,-115.),(-106.,-77.),(-89.,-99.),
              (-47.,-11.),(-42.,-65.),(-34.,-15.),(-3.,47.),(18.,-18.),(39.,2.))):
        y=-133.41-.231*(j%4)
        walk(s,a,y,u,y-.132,.089,(-1,3,4,20,19)[j%5],(6+j%3,20-j%4))
    for j,(x,span) in enumerate(((-137.512,14.283),(-99.112,48.278),
                  (-57.645,19.917),(-32.642,24.33),(14.059,32.172),(41.268,15.627))):
        y=-129.557 if x<-68. else -125.124
        border(s.sub(x,y,.0),span,1.628,876+j,glow=False)
    yards.post(s.sub(-67.221,-130.131),'北湾临海步道','崖岸观景台   →')
    measured_path(s,'lobby_cliffwalk',[(-71.391,-123.472,.049),(-71.391,-134.038,.072),
                  (-118.144,-134.019,.08),(-118.127,-137.999,.089)],True)
    measured_path(s,'lobby_coastwalk',[(-120.22,-133.977,.084),(54.16,-134.025,.081),(54.16,-122.173,.073)],True)
    sound(s,'Rustle',19.64,-127.107,2.157,27.,.207,pitch=.928)

def tube_stone(s):
    g=Mesh()
    tube(g,0,LIME,(.0,.0,-.324),(.0,.0,.711),.128,10,.106)
    tube(g,68,RAIL,(.0,.0,.577),(.0,.0,.653),.119,10)
    s.put(g,10,True)

def shelterbelt(s):
    # Salt-pruned stands occur in patches. Avoid the railway, apron and
    # approach lights. Use the final bank height for every root.
    p=s.scene
    rng=np.random.default_rng(584445)
    sites=rng.uniform([-226.,-182.],[154.,-6.],(9539,2))
    x,y=sites.T
    coast=((-y>143.)&(x<51.))|((x<-177.)&(y<-7.))|((x<-154.)&(y<-86.))
    coast|=(x>87.)&(y<-124.)&(x<144.)
    coast|=(x<49.)&(x>-61.)&(y<-127.34)&(y>-129.825)&(abs(x+8.4)>5.212)
    world=sites@s.rot+s.origin[:2]
    elev=height(p.h,world)
    gradient=np.hypot(*np.gradient(p.h,2.))
    grade=height(gradient,world)
    dist1=np.hypot(x+118.,y+139.)
    dist2=np.hypot(x+26.,y+139.)
    ok=coast&(elev>2.35)&(grade<.747)&(dist1>8.37)&(dist2>8.17)
    ok&=(sample(p.roof,world)==0)&(sample(p.roofs,world)!=1)&(sample(p.road,world)<42)
    ok&=~np.isin(sample(p.nav,world),[0,1,2,3])
    coverage=.51+.217*np.sin(x*.233+y*.142)+.242*np.cos(.139*x-.098*y)
    selected=[]
    shadows=[p.intern(*windbreak.crown(k))for k in range(3)]
    for j in np.flatnonzero(ok):
        if rng.random()>.226+coverage[j]:continue
        span=3.128+1.025*cos(.073*x[j]+.117*y[j])
        if selected and np.min(np.square(sites[selected]-sites[j]).sum(1))<span*span:continue
        selected.append(j)
        k=int(rng.integers(0,3))
        angle=rng.uniform(.0,pi*2.)
        size=rng.uniform(4.472,8.248)*(.876+.289*coverage[j])
        q=elev[j]-.147-.218*grade[j]
        p.instance(10+k,(*world[j],q),angle,size,10)
        scale=size/(2.*windbreak.CENTRES[k,2])
        p.record(shadows[k],76,transform((*world[j],q),angle,(scale,)*3),22,False,(.781,.811,.667),False)
    for j in np.flatnonzero(ok&(rng.random(len(sites))<coverage*.91)):
        p.instance(int(rng.choice([2,3,4,16])),(*world[j],elev[j]-.045),j*2.223,rng.uniform(.278,.899),1)
    p.stats['coastal_windbreak']=len(selected)

def complete(p):
    s=p.sites[2][1]
    boulevards(s)
    curbside(s)
    promenade(s)
    shelterbelt(s)
    print('airport frontage',p.stats['airport_frontage'],'coastal windbreak',p.stats['coastal_windbreak'])
