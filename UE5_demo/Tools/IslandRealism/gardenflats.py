"""Shared residential forecourts at the eight surveyed tower addresses.

The tower foundations and doorways stay put. All additions use the actual
entrance axis shared by the three street layouts, including mirrored pairs.
The open slots in the fence align with entrances and public through paths.
"""
from publicworks import *
from region import Local,height,sample
from visitors import TALK
from functools import lru_cache

# Threshold at the tower with the display. Units are metres. Entries describe
# a terrace, a pair of towers, or the mirrored pair east of the university.
SQUARES=(
    ('海湾路南庭',1764.361,178.274,'terrace'),
    ('锦杉里',1943.038,398.55,'corner'),
    ('玉湾东苑',2378.917,563.484,'bend'),
    ('明湾晴庭',2213.972,1225.451,'garden'),
    ('海湾路北庭',1816.328,45.16,'terrace'),
    ('林荫里',2128.972,658.451,'lane'),
    ('四季花苑',2097.55,926.62,'garden'),
    ('栖霞公寓',2458.917,704.516,'mirror'))
PORCELAIN=(.661,.64,.577)
VERDANT=(.043,.158,.139)
FIR=(.088,.126,.103)
PAPRIKA=(.324,.112,.062)
CORN=(.741,.487,.182)

def origins(p):
    # The media centre is 2.063 m outward from the true ground-floor wall.
    for title,x,y,form in SQUARES:
        for mask,u,v,z,heading,w in p.displays:
            if mask!=7 or hypot(u*.01-x,v*.01-y)>2.4:continue
            s=Local(p,(u*.01,v*.01,z*.01),radians(heading-90.)).sub(.0,2.063,-5.07-w*.01*9./32.)
            if hypot(s.origin[0]-x,s.origin[1]-y)<.01:
                yield s,title,form
                break
        else:raise ValueError('resurvey apartment entrance '+title)

@lru_cache(maxsize=4)
def letterboxes(k):
    g=Mesh();d=Mesh();b=Mesh()
    ink=(PAPRIKA,VERDANT,RAIL,FIR)[k%4]
    for a in (-1,1):
        cap(g,68,RAIL,a*.908,0.,-.184,.147,.147,2.446)
        box(g,0,GRANITE,a*.908,0.,.109,.272,.32,.419)
        box(g,68,ink,a*.796,0.,2.176,.078,.698,.071)
    box(g,68,ink,.0,.0,2.252,2.45,1.02,.093)
    box(g,69,PORCELAIN,.0,.0,1.17,2.067,.336,1.397)
    box(d,68,ink,.0,-.18,1.17,2.07,.079,1.407)
    for row in range(6):
        for j in range(5):
            x=(j-2)*.396;z=.634+row*.217
            face=PORCELAIN if (j+row+k)%5 else (.424,.451,.429)
            box(d,69,face,x,-.223,z,.381,.017,.205)
            box(d,68,RAIL,x,-.235,z+.057,.302,.011,.022)
            box(b,69,ink,x-.096,-.238,z-.034,.117,.013,.066)
            box(b,69,PORCELAIN,x-.106,-.249,z-.035,.062,.006,.021)
            tube(b,68,BRUSH,(x+.122,-.229,z-.041),(x+.122,-.256,z-.041),.022,7)
            if (j*135+row*37+k)%11==0:
                box(b,69,(.81,.776,.675),x-.021,-.262,z+.087,.201,.037,.048)
    return g,d,b

@lru_cache(maxsize=3)
def cycle(k):
    """Two different frames with a chain, mudguards, cranks and cable."""
    g=Mesh();b=Mesh()
    paint=(PAPRIKA,VERDANT,(.25,.311,.379))[k]
    for end in (-1,1):
        x=.546*end
        for j in range(24):
            def rim(i,r,y=.0):
                a=i*pi/12.
                return (x+r*cos(a),y,.348+r*sin(a))
            tube(g,59,(.038,.036,.031),rim(j,.326),rim(j+1,.326),.026,6)
            tube(b,68,BRUSH,rim(j,.30),rim(j+1,.30),.012,5)
            tube(b,68,BRUSH,rim(j,.302),rim(j+2,.046,.032*((j%2)*2-1)),.0031,4)
            if 1<j<11:tube(b,68,paint,rim(j,.365),rim(j+1,.365),.017,5)
        tube(g,68,RAIL,(x,-.09,.348),(x,.09,.348),.049,7)
    axle=(-.098,.0,.318);head=(.387,.0,.803);seat=(-.211,.0,.819)
    for a,b0 in ((axle,head),(axle,seat),(head,seat if k!=1 else (-.135,.0,.507)),
                  ((-.17,.0,.694),(-.244,.0,.95)),((.438,.0,.669),(.341,.0,1.028))):
        tube(g,69,paint,a,b0,.026,7)
    tube(g,68,BRUSH,(.341,-.27,1.028),(.341,.27,1.028),.018,6)
    for a in (-1,1):
        tube(g,69,paint,(.546,.062*a,.348),(.438,.052*a,.673),.018,6)
        for to in (axle,seat):tube(g,69,paint,(-.546,.064*a,.348),to,.015,6)
        tube(b,68,RAIL,(.341,.247*a,1.028),(.264,.332*a,1.037),.023,6)
        tube(b,68,BRUSH,(-.098,.067*a,.318),(-.098+.109*a,.096*a,.318-.142*a),.012,5)
        box(b,68,RAIL,-.098+.109*a,.129*a,.318-.142*a,.091,.114,.022)
        tube(b,68,RAIL,(-.53,-.079,.348+.062*a),(-.098,-.079,.318+.108*a),.006,4)
    tube(g,68,RAIL,(-.098,-.079,.318),(-.098,-.056,.318),.114,12)
    tube(g,34,RAIL,(-.317,.0,.951),(-.124,.0,.944),.065,7,.027)
    for z in (.579,.746):
        tube(b,68,BRUSH,(.423,.0,z),(.331,-.197,1.022),.006,4)
    return g,b

def cycleport(t,k):
    yards.jointed(t,.0,0.,5.334,2.593,7,CEMENT,.047,1.416)
    g=Mesh();b=Mesh()
    for j in range(6):
        x=-2.04+j*.816
        for a in (-1,1):
            u=x+.124*a
            tube(g,68,BRUSH,(u,.578,.06),(u,.792,.652),.022,6)
            tube(g,68,BRUSH,(u,.799,.651),(u,1.173,.061),.022,6)
        tube(g,68,BRUSH,(x-.127,.792,.654),(x+.127,.792,.654),.023,7)
        if j==(k+2)%6 or j==4:continue
        q=t.sub(x,.041+.104*sin(j),.051,pi*.5+.064*sin(j+k))
        a,d=cycle((j+k)%3)
        q.put(a,1);q.put(d,3)
    for side in (-1,1):
        x=side*2.513
        cap(g,68,FIR,x,.973,.024,.097,.117,2.312)
        tube(g,68,FIR,(x,.968,1.598),(x,-.529,2.212),.053,7)
        box(g,68,FIR,x,.0,2.289,.114,2.685,.119)
    for j in range(5):
        box(g,68,FIR,.0,(j-2)*.679,2.356,5.233,.064,.069)
        if j<4:box(b,70,VERDANT,.0,(j-1.5)*.679,2.375,5.137,.642,.023)
    t.put(g,10,True);t.put(b,1)
    footprint(t,.0,.0,5.324,2.547,0)
    named(t.sub(.0,-1.386,2.319),'非机动车停放处',2.013,.332,'#233835',material=68)
    t.scene.stats['cycle_parking']+=6

def gate(s,x,k,title):
    t=s.sub(x,-11.613)
    ink=('#153c37','#3c4938','#653624','#203038')[k%4]
    g=Mesh();b=Mesh()
    for a in (-1,1):
        q=a*2.141
        box(g,1,GRANITE,q,.0,.987,.753,.734,2.36)
        box(g,0,SANDSTONE,q,.0,.173,.872,.878,.423)
        box(g,0,SANDSTONE,q,.0,2.176,.868,.83,.142)
        box(g,66,HONEY,q,.0,2.394,.448,.423,.303)
        for j in (-1,1):
            box(b,68,RAIL,q+j*.224,-.227,2.393,.039,.035,.35)
            box(b,68,RAIL,q+j*.224,.227,2.393,.039,.035,.35)
        box(g,68,RAIL,q,.0,2.577,.558,.558,.087)
        for level in (.58,.93,1.28,1.63,1.98):
            box(b,0,CEMENT,q,-.37,level,.757,.013,.027)
        footprint(t,q,.0,.776,.845,0,0,1)
    box(b,68,RAIL,2.139,-.4,1.432,.247,.083,.437)
    box(b,69,BRUSH,2.138,-.45,1.473,.198,.023,.209)
    for j in range(3):
        for r in range(4):box(b,69,RAIL,2.079+j*.061,-.467,1.534-r*.051,.037,.013,.022)
    box(b,66,LEAF,2.138,-.457,1.291,.156,.022,.051)
    t.put(g,10,True);t.put(b,1)
    named(t.sub(-2.145,-.398,1.375),title,.673,.754,ink,style='plain',material=68)
    s.scene.stats['garden_gates']+=1

def path(s,x,y,w,d,level=.061):
    promenade(s,x,y,w,d,level)

def mail(t,k):
    g,d,b=letterboxes(k%4)
    t.put(g,10,True);t.put(d,1);t.put(b,3)
    footprint(t,.0,.0,2.21,.541,0)
    t.scene.stats['residential_mailboxes']+=30


def front(t,k,title,short=False,angled=False):
    # A paved approach meets the entrance threshold at the top of three
    # shallow bands. No centre bollards interrupt the walking line.
    path(t,.0,-7.562,3.816,14.96,.062)
    for i in range(3):
        yards.surface(t,.0,-.869+i*.367,4.283,.398,7,GRANITE,.076+.016*i)
    if k==2:
        # The Classic pavement has a raised kerbstone crossing this
        # oblique gate. Cap it across the entire pedestrian opening.
        yards.surface(t,.0,-12.974,3.371,1.279,7,GRANITE,.186)
        for y in (-13.831,-12.117):
            yards.surface(t,.0,y,3.371,.445,52,SANDSTONE,.125)
    gate(t,.0,k,title)
    if not angled:
        for a in (-1,1):
            fence(t,[(2.457*a,-11.613),(7.625*a,-11.613)],k%2)
            border(t.sub(5.111*a,-10.114,.016),4.937,1.968,k%5)
    else:
        fence(t,[(-2.457,-11.613),(-8.386,-11.613)],k%2)
        border(t.sub(-5.36,-10.081,.017),5.084,1.978,k%5)
    for a in (-1,1):
        if angled and a>0:continue
        border(t.sub(4.967*a,-2.825,.024),4.575,1.953,(k+2)%5)
    mail(t.sub(-3.764,-8.576,.032,pi),k)
    # Original benches on this survey stand at the outer corners. Keep
    # their old path clear and give them a short continuous promenade.
    path(t,.0,-4.887,16.847,1.872,.049)
    walk(t,.41,-11.962,.41,-1.842,.068,mesh=(3,19,4,16)[k%4],hours=(7+k%3,20))
    # Both sweeps start away from the swing of the hinged glass leaf.
    # Each crosses it and ends inside the existing lobby or on the street.
    measured_path(t,'garden_door'+str(k)+'_in',[(.0,-14.044,.062),(.0,-4.89,.077),(.0,-.854,.108),(.0,2.427,.139)],True)
    if not short:
        for side in (-1,1):
            if angled and side>0:continue
            tree(t,6.047*side,-10.345,k+int(side),5.425,False,.263)

def sidegarden(t,k,reverse):
    # 9.1 m deep recreation court behind the pair of towers. Two exits
    # line up with the front-to-back passage and the service lane.
    path(t,9.94,7.194,2.647,34.811,.067)
    path(t,9.998,17.223,42.02,2.511,.056)
    for a in (-1,1):
        x=10.+10.*a
        path(t,x,15.3,2.946,2.646,.038)
        if (k+int(a))%3==0:
            cycleport(t.sub(x-2.16,20.238),k)
            border(t.sub(x+3.639,20.871,.027),4.314,2.784,k)
        else:
            border(t.sub(x,21.998,.0),15.597,2.271,1+(k+int(a))%4)
            for j in (-1,1):
                q=x+j*4.987
                bench(t.sub(q,20.17,.063),(k+j)%3,1 if j==1 else 0)
                tree(t,q+1.086,22.,k+j,6.32,False,.199)
                yards.surface(t,q,19.627,3.244,2.311,52,CEMENT,.05)
        fence(t,[(x-8.246,24.153),(x+8.176,24.153)],k%2)
    for a in (-1,1):
        x=10.+22.165*a
        fence(t,[(x,-11.613),(x,4.138)],1 if reverse else 0)
        fence(t,[(x,8.386),(x,24.153),(10.+18.109*a,24.153)],k%2)
        fence(t,[(x,-11.613),(10.+17.593*a,-11.613)],k%2)
        path(t,x-1.989*a,6.221,5.03,2.377,.043)
        path(t,x-3.066*a,6.078,1.873,23.442,.047)
        for i,y in enumerate((-1.137,12.192)):
            u=x-1.493*a
            border(t.sub(u,y,.0,pi*.5),6.581,1.347,(k+i)%5)
            tree(t,u,y+.668,k+i,6.017,False,.186)
    measured_path(t,'garden_cross'+str(k),[(9.94,-13.153,.016),(9.94,16.994,.082),(9.94,25.362,.007)],True)
    measured_path(t,'garden_rear'+str(k),[(-9.621,17.324,.076),(29.214,17.324,.082)],True)
    walk(t,-8.3,17.266,28.237,17.278,.062,18,(8,21))
    sound(t,'Rustle',-3.016,21.44,2.43,24.,.108,pitch=.894)
    t.scene.stats['residential_gardens']+=1

def terrace(t,k,title):
    # Party walls and diagonal traffic lanes prevent a back enclosure.
    # Plant a shallow interrupted border at the front of the row.
    front(t,k,title,True)
    x=-9.157 if k==0 else 9.221
    tree(t,x,-5.427,k,6.113,True,.022)
    border(t.sub(x,-1.067),2.915,1.477,k%5)
    bench(t.sub(x,-3.193,.057),k,1)
    yards.surface(t,x,-3.477,3.432,1.651,7,CEMENT,.042)

def terraces(p):
    for k,(s,title,form) in enumerate(origins(p)):
        floor=s.origin[2]-.117
        t=Local(p,(*s.origin[:2],floor),s.angle)
        if form=='mirror':t=t.sub(-20.,.0)
        if form=='terrace':
            terrace(t,k,title)
        else:
            front(t,k,title,False,form in ('lane','bend'))
            if form in ('garden','mirror'):
                front(t.sub(20.,.0),k+8,title+'二门')
                path(t,10.,-4.901,8.606,1.759,.052)
                sidegarden(t,k,form=='mirror')
                landmark(t,title+' · 小区花园',.071,-12.824,.075)
            else:
                # Leave a long unobstructed quadrant on the road side.
                fence(t,[(-8.252,-11.613),(-11.847,-11.613),(-11.847,2.529)],k%2)
                fence(t,[(-11.847,6.915),(-11.847,19.111),(-1.824,19.111)],k%2)
                path(t,-9.874,6.192,2.144,24.532,.048)
                path(t,-4.761,16.543,11.731,2.282,.057)
                path(t,.0,15.153,2.623,2.464,.042)
                for i,y in enumerate((-6.34,10.344,16.481)):
                    tree(t,-10.777,y,i+k,5.862,False,.0)
                border(t.sub(-6.348,18.292),7.836,1.036,k%5)
                if form=='corner':cycleport(t.sub(-13.713,-2.136,.0,-pi*.5),k)
                if form=='bend':cycleport(t.sub(.0,21.125,.0,pi),k)
        sound(t,'Courtyard',.132,-8.64,3.784,32.,.099,5.,(6,19),pitch=.915+.022*k)
        p.stats['residential_fronts']+=1
