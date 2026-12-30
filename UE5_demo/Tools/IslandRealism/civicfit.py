"""Neighbourhood services on the retained borough plots.

All offsets are measured from the original front-door pivot. The centre
lane remains clear between the public approach and both roster positions.
"""
from workshed import *
from civic import CLINICS,HALLS
from medical import stretcher
from fleet import response
from visitors import SEATED,CHAT,ALL
from math import radians

BLUEGREEN=(.025,.179,.201)
MINT=(.264,.538,.477)
WAX=(.783,.734,.604)
INK=(.024,.034,.031)
CORDOVAN=(.286,.051,.026)
PLASTER=(.683,.634,.507)
TEAKOIL=(.264,.113,.051)
PAPER=(.776,.756,.664)
MARBLE=(.56,.578,.5)
COTTAGE=(.247,.338,.284)
DUSK=(.152,.204,.258)
ORANGE=(.836,.308,.096)
COBALT=(.022,.075,.184)
LINER=(.156,.182,.168)
ALERT='#953020'
SKY='#1a3845'
BAY='#175853'
BROWN='#653221'

@lru_cache(maxsize=5)
def welcome(k):
    # Water stains break up the ribbed rubber and canvas on the coir mats.
    d=Mesh()
    box(d,69,INK,.0,.0,.008,2.527,1.309,.016)
    fabric=(BLUEGREEN,LINER,TEAKOIL,COTTAGE,DUSK)[k]
    for j in range(51):
        u=(j-25)*.048
        c=tint(fabric,.91+.083*cos(j*4.371)-.134*sin(.239*j))
        box(d,78,c,u,.0,.022,.039,1.216,.017)
        if (k+7*j)%31<12:
            box(d,78,tint(c,.734),u,-.307+.347*sin(.21*j),.031,.04,.213+.14*cos(j*1.46),.006)
    return d

@lru_cache(maxsize=8)
def slipfiles(k):
    g,d=Mesh(),Mesh()
    for j in range(4):
        n=k+j*11
        tone=(TEAKOIL,BLUEGREEN,PAPER,INK)[n%4]
        box(g,69,tone,.0,.0,.017+.029*j,.397,.263,.029)
        box(d,69,PAPER,-.02,.0,.017+.029*j,.386,.267,.018)
        box(d,69,INK,-.201,.0,.017+.029*j,.026,.242,.031)
    for j in range(9):
        box(d,69,INK,-.091+.027*j,.022+.037*cos(j),.121,.004,.118+.034*sin(k+j),.002)
    return g,d

@lru_cache(maxsize=4)
def registration(k):
    g,d=Mesh(),Mesh()
    colour=(BLUEGREEN,COBALT,LINER,TEAKOIL)[k]
    # Floor-standing number dispenser and protruding return slot.
    cap(g,68,RAIL,.0,.0,.0,.624,.51,.098)
    cap(g,69,PLASTER,.0,.0,.082,.536,.42,1.109)
    box(g,69,colour,.0,-.218,.602,.499,.024,.787)
    box(d,68,RAIL,.0,-.247,.887,.264,.086,.087)
    box(d,69,WAX,.0,-.291,.862,.194,.027,.114)
    box(g,69,colour,.0,-.044,1.326,.547,.438,.509)
    box(d,68,INK,.0,-.284,1.327,.481,.052,.39)
    box(d,67,(.234,.447,.411),.0,-.318,1.329,.438,.021,.32)
    for j in range(4):
        box(d,69,INK,-.068,-.334,1.38-.045*j,.181+.071*cos(j),.009,.016)
    for j in range(3):
        box(d,67,WAX,.149,-.335,1.396-j*.069,.096,.011,.046)
    return g,d

@lru_cache(maxsize=10)
def notices(k):
    # Stagger each paper on a pinboard and leave curled corners free.
    g,d=Mesh(),Mesh()
    box(g,4,TEAKOIL,.0,.0,.0,2.611,.116,1.146)
    box(g,78,(.299,.182,.083),.0,-.059,.0,2.517,.039,1.057)
    for side in (-1,1):
        box(g,68,BRUSH,side*1.281,-.093,.0,.05,.037,1.164)
        box(g,68,BRUSH,.0,-.094,side*.559,2.607,.037,.049)
    for j in range(6):
        a=k*.819+j*1.771
        x=(j-2.5)*.392+.021*sin(a)
        z=.092*sin(2*a)
        colour=(PAPER,WAX,MINT,MARBLE)[(j+k)%4]
        box(d,69,colour,x,-.091,z,.357,.012,.651)
        box(d,69,CORDOVAN if j%3 else COBALT,x,-.103,z+.25,.24,.014,.041)
        for i in range(11):
            box(d,69,INK,x-.038*(i%3==0),-.103,z+.168-i*.037,
                .142+.087*sin(i+a) if i%3==0 else .267,.009,.009)
        tube(d,69,ORANGE if j%2 else BLUEGREEN,(x,-.104,z+.301),(x,-.139,z+.301),.016,6)
        if j%3==1:
            d.face(69,PAPER,[(x+.179,-.11,z-.189),(x+.183,-.17,z-.302),(x+.103,-.108,z-.323)])
    return g,d

@lru_cache(maxsize=3)
def pharmacy(skin):
    # Labelled medicine drawers under the original counter-height shelves.
    g,d=Mesh(),Mesh()
    c=(BLUEGREEN,LINER,TEAKOIL)[skin]
    for j in range(4):
        x=-2.211+1.478*j
        cap(g,69,c,x,.0,.038,1.468,.478,.791)
        for a in (-1,1):
            for i in range(3):
                u=x+a*.361
                z=.205+.238*i
                box(d,69,PAPER,u,-.245,z,.711,.041,.22)
                box(d,68,BRUSH,u,-.277,z+.049,.269,.044,.031)
                box(d,69,c,u,-.27,z-.026,.11,.018,.046)
        # Alternate pharmacy lots so identical bands do not continue
        # all the way around the dispensary.
        for i in range(3):
            z=.867+i*.484
            box(g,69,MARBLE,x,-.017,z-.021,1.458,.42,.059)
            for n in range(7):
                u=x+.185*(n-3)
                v=sin((n//3+j*3+i*5+skin)*1.372)
                hue=(MINT,CORDOVAN,COBALT,ORANGE,COTTAGE)[(j*3+i*7+n//3)%5]
                h=.189+.051*(1.+v)
                if (i+j+n//4+skin)%4==0:
                    tube(d,69,WAX,(u,-.146,z),(u,-.146,z+h),.066,8)
                    tube(d,69,hue,(u,-.146,z+h),(u,-.146,z+h+.037),.052,8)
                else:
                    cap(d,69,PAPER,u,-.124,z,.162,.176,h)
                    box(d,69,hue,u,-.217,z+h*.69,.159,.019,h*.18)
                    box(d,69,INK,u,-.22,z+h*.312,.108,.011,.019)
    return g,d

@lru_cache(maxsize=4)
def curtain(k):
    g,b=Mesh(),Mesh()
    tube(g,68,BRUSH,(-1.547,.0,2.729),(1.547,.0,2.729),.031,8)
    for side in (-1,1):
        tube(g,68,BRUSH,(side*1.463,.0,2.718),(side*1.463,.0,3.425),.021,7)
        w=(.577,.296,.839,.422)[(k+side)%4]
        for j in range(11):
            x=side*(1.48-(j+.5)*w/11.)
            y=.035*cos(j*2.33)
            clr=tint((MINT,PLASTER,BLUEGREEN,LINER)[k],1.1+.265*sin(2.33*j))
            box(b,78,clr,x,y,1.573,w/10.,.087,2.121+.039*sin(j))
            box(b,78,PAPER,x,y,2.293,w/10.,.095,.141)
            tube(b,68,BRUSH,(x,y,2.564),(x,.0,2.732),.011,5)
    return g,b

def clinical(s,k):
    w,depth,tone,style=CLINICS[k]
    a=w*.5
    desk=depth*.685
    s.sub(.0,.938,.058).put(welcome(k%5),3)
    place(s.sub(.0,depth-1.134,.053),pharmacy(style%3))
    department='急诊分诊' if k==16 else '康养服务' if k==17 else '门诊服务'
    named(s.sub(.0,desk-.27,2.613),department+'    /    取号候诊',3.214,.488,ALERT if k==16 else BAY,material=68)
    g,b=Mesh(),Mesh()
    for i in (-1,1):
        u=1.327*i
        tube(g,68,BRUSH,(u,desk-.27,2.72),(u,desk-.27,3.512),.023,6)
        # Floor and wall protection, wear strip and recessed supply panels.
        v=.635*depth
        box(g,69,tone,3.367*i,v,.281,.124,depth*.678,.428)
        box(g,68,BRUSH,3.357*i,v,1.227,.064,depth*.679,.121)
        for z in (1.068,2.332):box(b,69,PAPER,3.37*i,v,z,.058,depth*.677,.067)
        for j in range(5):
            box(b,68,BRUSH,3.341*i,depth*.316+1.474*j,.989,.134,.064,.086)
        tube(b,68,BRUSH,(i*3.255,.311*depth,.989),(i*3.255,.96*depth,.989),.043,8)
        wing=s.sub((a+3.47)*.5*i,.0,.061)
        for j,y in enumerate((depth*.388,depth*.77)):
            bedside=wing.sub(.0,y)
            stretcher(bedside,(k+j+int(i))%3)
            box(g,69,MARBLE,(a+3.47)*.5*i-.877,y+.487,.51,.482,.605,.885)
            for z in (.461,.719):
                box(b,68,BRUSH,(a+3.47)*.5*i-.877,y+.15,z,.217,.117,.049)
            if j==0:
                place(wing.sub(.0,.581*depth),curtain((k+int(i))%4))
            if (k+j+int(i))%4==0:
                spot(bedside,.994,-.164,169.,(k+j)%2+1,.006,(10,16),TALK)
        near=wing.sub(.0,.124)
        if i<0:
            place(near.sub(-.343,1.233),registration(k%4))
        else:
            place(s.sub(a-.227,1.924,1.579,-pi*.5),notices(k%10))
        if k!=16:
            # The accessible route stays at x=0. Bollards sit outside the
            # transfer zone on opposite sides of the entrance.
            for j in range(2):
                x=i*(3.827+.764*j)
                tube(g,68,BRUSH,(x,-5.71,.0),(x,-5.71,.721),.082,9)
                tube(b,69,tone,(x,-5.71,.546),(x,-5.71,.659),.087,9)
    s.put(g,10,True);s.put(b,1)
    # A nurse and a doctor alternate behind the desk. Guests wait on the
    # two built-in benches. Keep the original duty paths at x=0 clear.
    spot(s,-1.046,desk+.728,-83.,1,.062,(6,14))
    spot(s,1.236,desk+.813,-101.,2,.062,(14,23),TALK)
    for i in (-1,1):
        if k%3==1 and i==-1:continue
        spot(s,i*2.679,3.642+.64*i,180. if i>0 else 0.,(18,4,20,3,19)[(k+i)%5],.134,(8,18),SEATED)
    if k==16:
        response(s.sub(5.953,-4.353,.017),True)
        named(s.sub(5.991,-.315,2.991),'120    救护车专用',3.562,.521,ALERT,material=68)
        spot(s,4.278,-3.247,-68.,2,.053,(7,21))
        walk(s,1.781,-6.994,1.81,-1.539,.064,1,(7,23))
    sound(s,'Chiller',-1.767,depth-.733,1.063,10.,.096,2.16,pitch=.916+.029*style)
    measured_path(s,'lobby_clinic'+str(2380+k),[(.0,-6.114,.032),(.0,-.214,.063),
                  (.0,1.559,.075),(.0,desk-1.163,.071)],True)
    # A wheelchair route through each clinic to the nearer ward.
    x=(a+3.47)*.5-1.356
    measured_path(s,'lobby_ward'+str(2380+k),[(.0,.862,.078),(x,.88,.061),(x,depth*.388-1.476,.079)],True)
    s.scene.stats['outpatient_departments']+=1

def civic_centre(s,k,mode,w,depth):
    g,b=Mesh(),Mesh()
    # The original public counter is occupied at its measured ends. Retain
    # the duty clerk's place in front of it and leave the middle lane clear.
    active=mode in ('town','market')
    desk,width=(7.62,9.812) if active else (depth-2.183,4.76)
    name={9:'市民服务大厅',10:'借阅服务',11:'展馆咨询',14:'社区服务',20:'合作社柜台',25:'民俗陈列',29:'文化活动'}[k]
    colour=SKY if k in (9,11) else BAY if k in (10,14) else BROWN
    tone=BLUEGREEN if k in (9,10,11,14)else TEAKOIL
    s.sub(.0,1.014,.058).put(welcome(k%5),3)
    named(s.sub(.0,desk-.536,.609),name,2.578,.431,colour,material=68)
    places={9:('户籍业务','社会保障','综合受理'),14:('社区登记','便民服务','物业维修'),20:('生产资料','农资登记','收购结算')}
    for side in (-1,1):
        t=1.869*side if active else 1.011*side
        u=3.417*side if active else 1.393*side
        place(s.sub(u*.565,desk+.001,1.116,side*.109),slipfiles((k+int(side))%8),3)
        spot(s,u,desk+.987,-84. if side<0 else -112.,(3,4,19,4,20,3,18)[(k+int(side))%7],
             .061,(8,17) if side==1 else (9,19),TALK if side==-1 else 0)
        if active:
            spot(s,u,desk-.973,94+4*side,20 if side==1 else 4,.063,(10,16))
            for j in range(2):
                v=1.782+j*1.591
                if (int(side)+k+j)%3:
                    spot(s,side*4.178,v+.114,91+5*side,(19,18,4,3)[(k+int(side)+j)%4],.143,(9+j,16+j),SEATED)
        elif mode=='reading':
            spot(s,side*1.146,desk-1.313,101. if side>0 else 81.,19 if side>0 else 4,.063,(12,17))
        else:
            spot(s,side*2.792,2.651,-5. if side>0 else 178.,19 if side>0 else 4,.063,(9,15),TALK if side>0 else 0)
        for y in (3.041,6.738,depth-1.063):
            box(g,68,RAIL,side*(w*.5-.183),y,2.934,.147,.094,.232)
            box(b,67,WAX,side*(w*.5-.275),y,2.934,.073,.336,.283)
        for z in (.152,.986):
            box(g,4,TEAKOIL,side*(w*.5-.168),depth*.5,z,.124,depth-.294,.169 if z<.3 else .076)
        # Floor-standing ballot and notice boards under the portico.
        if active:
            place(s.sub(side*(w*.5-.247),4.491,1.868,-side*.5*pi),notices((k+int(side))%10))
            place(s.sub(side*(w*.5-.995),1.441,.061,-.416*side),registration((k+int(side))%4))
        if mode in ('town','reading','market'):
            box(g,4,TEAKOIL,side*(w*.5-.155),depth*.5,.521,.093,depth-.27,.882)
            for x in range(16):
                box(b,68,RAIL,side*(w*.5-.221),.623+x*(depth-1.295)/15.,.557,.043,.041,.806)
    if active:
        for j,heading in enumerate(places[k]):
            u=(j-1)*3.316
            for a in (-1,1):
                tube(g,68,BRUSH,(u+a*.897,desk-.339,2.801),(u+a*.897,desk-.339,3.534),.021,7)
            named(s.sub(u,desk-.339,2.639),str(j+1)+'    '+heading,2.334,.481,colour,material=68)
            if j:
                x=u-1.658
                box(g,68,BRUSH,x,desk,1.448,.068,.89,.677)
                box(g,70,(.328,.514,.391),x,desk,1.918,.038,.876,.354)
        # Separate waiting and exit lanes. The pointer on each stanchion
        # stays below desk lettering even when viewed from the front door.
        for a in (-1,1):
            for y in (3.161,5.873):
                tube(g,68,RAIL,(a*2.117,y,.059),(a*2.117,y,.117),.161,10)
                tube(g,68,BRUSH,(a*2.117,y,.117),(a*2.117,y,1.017),.041,8)
            box(b,78,tone,a*2.117,4.517,.932,.023,2.71,.086)
    else:
        for y in (3.918,7.926):
            for a in (-1,1):
                box(g,68,RAIL,1.64*a,y,3.449,2.974,.113,.142)
                for j in range(3):
                    x=(.557+1.011*j)*a
                    tube(b,68,RAIL,(x,y,3.394),(x,y,3.188),.074,7,.117)
                    tube(b,67,WAX,(x,y,3.201),(x,y,3.171),.099,8)
    s.put(g,10,True);s.put(b,1)
    measured_path(s,'lobby_public'+str(2380+k),[(0.,-7.0,.018),(.0,.933,.063),(.0,desk-1.041,.069)],True)
    sound(s,'Counting' if active else 'Courtyard',-.69,desk+.191,1.877,12.2,.122,2.66,
          (8,19),(11.,37.),.962+.055*(k%4))
    s.scene.stats['civic_counters']+=1

def decorate(p):
    for k in CLINICS:clinical(p.sites[k][1],k)
    for k,(w,d,mode,style)in HALLS.items():civic_centre(p.sites[k][1],k,mode,w,d)
    print('public interiors',p.stats['outpatient_departments'],p.stats['civic_counters'])
