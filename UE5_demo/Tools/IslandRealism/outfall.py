"""South Wharf municipal water reclamation works and surface drain.

The outfall is a separate graded rainwater channel, crossed by a
pedestrian bridge. The reclaimed-water tank feeds back into town.
"""
from filterhouse import *
import brine,beacon,steam
from causeways import coast_noise

ALGAE=(.106,.112,.048)
SILTSTONE=(.224,.193,.132)
SLUDGE=(.063,.076,.049)
WASH=(.385,.438,.396)

@lru_cache(maxsize=2)
def motor(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,68,PEWTER,.0,.0,.226,1.341,.676,.136)
    for j in (-1,1):
        x=j*.554
        cap(g,68,BLUEGREY,x,.0,.014,.195,.617,.237)
    cap(g,68,PEWTER,.0,.0,.291,.956,.638,.167)
    for x,u,r,c in ((-.651,-.556,.281,STRIPE),(-.553,.338,.31,PIPE),
                    (.341,.626,.367,STRIPE),(.625,.784,.163,BRUSH)):
        tube(g,68,c,(x,.0,.664),(u,.0,.664),r,14)
    for j in range(12):
        a=j*pi/6
        y,z=.303*cos(a),.664+.303*sin(a)
        tube(b,68,BLUEGREY,(-.531,y,z),(.286,y,z),.026,6)
    box(b,68,DUSKPIPE,-.142,.0,.957,.446,.317,.183)
    tube(b,68,BRUSH,(.74,.0,.664),(1.168,.0,.664),.074,8)
    box(g,69,WARNING,1.176,.0,.631,.424,.412,.511)
    tube(g,68,RIVET,(1.176,.0,-1.311),(1.176,.0,.431),.061,8)
    tube(b,68,PEWTER,(1.176,.0,-.861),(1.176,.0,-.784),.581,12)
    return g,b,d

STRIPE=(.051,.232,.179)
DUSKPIPE=(.061,.109,.122)
def process(t):
    # Aeration and settling lanes with overhead transverse drive bridges.
    flume(t,21.72,16.678,1.473,ALGAE,3)
    for i in (-1,1):
        side=t.sub(.0,3.641*i,1.731)
        g,b=Mesh(),Mesh()
        box(g,68,PEWTER,.0,.0,.018,22.659,1.713,.239)
        for a in (-1,1):
            guard(g,b,(-11.19,.766*a,.153),(11.19,.766*a,.153),.957,WARNING,True)
            box(b,68,SLATE,.0,.811*a,.091,22.612,.117,.356)
        place(side,(g,b),11)
        for j in range(3):
            u=side.sub((j-1)*7.216-1.176,.0,.144)
            place(u,motor(j%2))
            for n in (-1,1):
                steam.froth(u.sub(1.176,n*1.029,-.701,n*pi*.47),3.268,2.423,.451,.712)
    # Slotted foam drains along the separation wall.
    v=t.sub(.0,-10.36,.0)
    g,b=Mesh(),Mesh()
    for k in range(17):
        x=(k-8)*1.289
        box(g,68,IRON,x,.0,.027,1.274,.373,.068)
        for h in range(6):box(b,68,BRUSH,x+(h-2.5)*.207,.0,.071,.074,.368,.043)
    v.put(g,11);v.put(b,1)
    sound(t,'Aerator',.0,3.13,1.576,41.,.419,8.,pitch=.792)
    sound(t,'Mill',-6.193,-3.65,2.267,17.,.201,4.,pitch=1.122)
    t.scene.stats['aeration_drives']+=6

def throat(s):
    p=s.scene
    # Slope the spill apron and trough to the sea. Eight metre-wide
    # service tops close the sides over both cut ground and open water.
    h,xy,x,y=window(s,(-8.,8.,8.,58.),5.)
    bottom=lambda v:-1.348-np.clip(v-11.,.0,42.)*.119
    d=pad(x,y,-3.876,3.876,10.192,57.781,.91)
    h-=np.maximum(h-s.origin[2]-bottom(y)+.492,.0)*(1.-smooth(d/1.957))
    g,b,f=Mesh(),Mesh(),Mesh()
    box(g,0,COBBLE,.0,9.527,-1.373,13.396,4.823,2.779)
    box(g,0,GRANITE,.0,11.027,-.264,7.14,1.072,.771)
    for i in (-1,1):
        x=i*1.476
        tube(b,8,SLUDGE,(x,11.934,-.616),(x,12.107,-.616),.631,18)
        tube(b,68,PEWTER,(x,11.779,-.616),(x,12.078,-.616),.723,18)
        for v in range(-3,4):
            u=v*.149
            z=np.sqrt(.62**2-u*u)
            tube(b,68,IRON,(x+u,12.117,-.616-z),(x+u,12.117,-.616+z),.027,6)
        box(g,0,GRANITE,i*3.232,10.224,.443,.523,1.573,1.137)
    guard(g,b,(-3.279,10.471,.121),(3.281,10.47,.121),1.239,RESCUE)
    footprint(s,.0,32.181,13.064,48.221,0,0,1)
    for j in range(10):
        v=11.+4.2*j
        a,b1=bottom(v),bottom(v+4.2)
        g.face(60,GRANITE,[(-3.764,v,a),(3.764,v,a),(3.764,v+4.22,b1),(-3.764,v+4.22,b1)],normal=(.0,.1124,1.))
        b.face(73,(.089,.121,.088),[(-3.13,v,a+.441),(3.13,v,a+.441),(3.13,v+4.22,b1+.441),(-3.13,v+4.22,b1+.441)],normal=(0,.117,1.))
        for i in (-1,1):
            x=i*3.812
            # Level wall heads until the sea gate. The last three
            # bays drop to the datum of the outlet armour units.
            z0=-max(.0,v-32.)*.177
            z1=-max(.0,v+4.2-32.)*.177
            for u in (-1,1):
                x1=x+.724*u
                g.face(0,GRANITE if j%3==0 else COBBLE,[(x1,v,a-.371),(x1,v+4.2,b1-.371),
                    (x1,v+4.2,z1),(x1,v,z0)],normal=(u,0.,0.))
            g.beam(60,CEMENT,(x,v,z0-.23),(x,v+4.2,z1-.237),1.876,.527,(1.,.0,.0))
            if j<5:
                box(g,0,WASH,4.983*i,v+2.073,-.147,3.517,4.287,.388)
                box(g,60,GRANITE,6.517*i,v+2.073,-2.918,.591,4.319,5.761)
                if j!=2:guard(g,b,(3.423*i,v,.083),(3.423*i,v+4.198,.083),1.121,BRUSH)
                guard(g,b,(6.519*i,v,.067),(6.519*i,v+4.2,.067),1.1,BRUSH)
            else:
                cap(g,0,GRANITE,4.493*i,v+2.071,b1-.526,1.123,1.067,z1-b1+.537)
                for k in range(3):
                    u=s.sub(i*(5.716+1.363*k),v+.527+.747*k,z1-1.716-.784*k)
                    u.sub(.0,.0,.0,v+k).put(beacon.tetrapod((k+j)%4),11)
            if j%2==1:
                x0=3.063*i
                box(b,68,RIVET,x0,v+1.172,z0-.667,.096,.673,1.417)
                for k in range(6):
                    box(f,69,WARNING if k%2 else MILKY,x0-i*.071,v+1.168,z0-.196-.195*k,.057,.586,.133)
    for i in (-1,1):
        x=i*4.871
        guard(g,b,(i*3.413,31.632,.012),(i*6.79,31.632,.012),1.166,WARNING)
        footprint(s,x,20.351,2.684,23.137,2,0,1)
        lamp(s.sub(x+i*.936,13.811,.09,i*pi*.5))
        marine.ring(b,6.233*i,25.216,.813,.327,.062,life=True)
        cap(g,0,COBBLE,4.867*i,8.611,-1.684,3.745,3.771,1.742)
    # Independent bridge slabs keep the service walkway continuous.
    box(g,68,PEWTER,.0,21.569,-.072,8.741,3.957,.347)
    for i in (-1,1):
        guard(g,b,(-3.57,21.569+1.829*i,.116),(3.566,21.569+1.829*i,.116),1.041,WARNING)
        box(b,68,RIVET,.0,21.569+1.964*i,-.124,8.994,.131,.481)
    for i in range(41):box(f,68,BRUSH,(i-20)*.176,21.569,.101,.031,3.868,.019)
    place(s,(g,b,f),11)
    footprint(s,.0,21.569,10.413,2.843,2,0,1)
    yards.post(s.sub(-5.912,11.315,.065),'排水渠','TIDAL OUTFALL','#9c4517')
    landmark(s,'南埠雨水排水渠',.0,21.569,.138)
    measured_path(s,'storm_drain',[(.0,4.632,.062),(-4.817,5.972,.064),(-4.817,21.569,.076),
       (.0,21.569,.119),(4.858,21.569,.069),(4.858,29.637,.071)],True)
    sound(s,'Seep',.0,13.421,-.811,23.,.328,4.)
    sound(s,'Forebay',.0,30.047,-2.561,51.,.31,7.,pitch=1.173)
    sound(s,'Quay',1.223,51.776,-4.991,71.,.232,11.)
    p.stats['storm_canal_m']=42

def works(p):
    s=parcel(p,'treatment',width=8.43,fenced=False)
    for i in (-1,1):
        fence(s,[(4.852*i,-28.516),(33.491*i,-28.516),(33.491*i,28.517),(6.837*i,28.517)])
    yards.lane(s.sub(.0,-10.937,.0,pi*.5),36.093,8.427,.048,True,True,GOLD,
            [(-10.926,5.043),(13.481,4.173)])
    yards.jointed(s,-17.639,-21.719,27.243,11.114,60,GRANITE,.043)
    yards.jointed(s,18.114,-11.248,28.441,28.591,60,CEMENT,.063)
    yards.jointed(s,-18.163,14.291,28.819,25.446,60,CEMENT,.064)
    yards.jointed(s,18.624,15.041,26.818,23.318,60,CEMENT,.052)
    yards.jointed(s,0.,6.369,21.648,6.979,60,COBBLE,.069)
    t=s.sub(-17.716,-17.177,.069)
    brine.barrelhall(t,'南 埠 污 水 处 理 厂','SOUTH WHARF    /    RECLAMATION',21.615,19.744,TILEBLUE)
    for a in (-1,1):
        u=t.sub(a*5.996,10.712,.078)
        pumps(u,2,3)
        cabinets(t.sub(5.617*a,17.832,.037),5,1)
        named(t.sub(5.431*a,18.176,3.374),'回用水' if a<0 else '鼓风机房',3.582,.619,'#22546a',style='plain')
        g,b=Mesh(),Mesh()
        x=a*6.773
        for k in range(3):
            h=3.111+.714*k
            channel(g,b,x,12.923,h,10.977*a,12.923,h,.266,JADEPIPE)
            channel(g,b,x,12.923,h,x,6.832,h,.227,BLUEPIPE)
            u=x-a*(3.211+k*.557)
            channel(g,b,x,6.832,h,u,6.832,h,.227,BLUEPIPE)
            channel(g,b,u,6.832,h,u,6.832,.0,.215,JADEPIPE)
            tube(b,68,BLUEPIPE,(u,6.832,h-.096),(u,6.832,h+.074),.249,12)
            tube(b,68,RIVET,(u,6.832,1.255),(u,6.832,1.368),.263,13)
        for y in (8.064,11.924):
            box(g,68,PEWTER,x+a*.396,y,2.634,.123,.129,5.417)
            for z in (2.827,3.524,4.23):
                box(b,68,BRUSH,x,y,z,.99,.146,.103)
        place(t,(g,b),11)
        footprint(t,2.973*a,6.832,1.763,1.222,0)
        for y in (8.064,11.924):footprint(t,7.168*a,y,.396,.394,0)
    landmark(t,'南埠污水处理厂',.0,-1.967,.044)
    measured_path(t,'outfall_pump',[(17.716,-5.717,.0),(.0,-5.717,.0),(.0,2.173,.047),
                                    (.0,16.243,.067)],True)
    spot(t,-4.377,15.417,108.,5,.07,OFFICE)
    walk(t,-.929,3.078,-.83,12.332,.061,6,OFFICE)
    sound(t,'Duct',.0,14.637,4.659,24.,.297,5.,pitch=.81)
    process(s.sub(18.223,-11.732,.081))
    clarifier(s.sub(-19.083,15.309,.079),9.176,1,True)
    flume(s.sub(20.713,17.816,.076),16.929,12.643,1.617,POND,2)
    yards.post(s.sub(12.343,9.219,.084),'中水池','NON POTABLE','#843328')
    throat(s)
    for a in (-1,1):
        for y in (-25.172,-2.184,6.724):lamp(s.sub(a*5.414,y,.041,a*pi*.5),1)
        for y in (-17.26,-9.777,6.137,18.26):tree(s,a*31.84,y,2 if y<0 else 4,5.872)
    walk(s,7.735,5.413,27.733,5.549,.091,6,(7,19))
    spot(s,22.718,-23.361,86.,5,.077,OFFICE)
    measured_path(s,'aerator',[(.0,-26.122,.056),(.0,-23.418,.062),(18.091,-23.418,.064)],True)
    sound(s,'Relay',-13.741,4.824,1.213,17.,.124,3.,pitch=.938)
    p.stats['water_reuse_sites']+=1
