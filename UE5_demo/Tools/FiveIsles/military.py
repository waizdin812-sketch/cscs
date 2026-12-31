"""Falcon Sound 65. A paved island air station, supply landing, barracks,
apron and open workshops. Airside surfaces use metre-accurate stations."""
import sys
from parcels import *
from joinery import make,dining,light
from airplanes import navigator,transport,PLATE,DEEP,SKY,DRAB,OLEO,GOLD,VERMILION,TIRE,GLASS
from northarc import airxy,AXIS

RUN=srgb('404548')
EDGE=srgb('757b79')
APRON=srgb('9a9990')
SHED=srgb('626e64')
POST=srgb('d99439')
HAZARD=srgb('dba942')

def numeral(sheet,n,x,y,angle,scale=1.):
    # The view from a pilot on approach is along +X in this frame.
    keys={'0':'abcdef','8':'abcdefg','2':'abdeg','6':'acdefg'}
    a=Shape()
    for letter,h in zip('adg',(7.82,-7.82,0.)):
        if letter in keys[n]:a.block(-120,PAPER,h,0,.017,1.46,6.85,.014)
    for letter,px,py in zip('bcef',(3.91,-3.91,-3.91,3.91),(3.,3.,-3.,-3.)):
        if letter in keys[n]:a.block(-120,PAPER,px,py,.018,7.03,1.41,.015)
    sheet.extend(a,(x,y,0),angle,(scale,scale,1.))

def edge_light(hue):
    a=Shape()
    a.drum(-91,BLACK,0,0,.0,.24,.049,9)
    a.drum(-114,HAZARD,0,0,.043,.096,.163,9,.062)
    a.drum(-123,hue,0,0,.206,.116,.13,10,.081)
    a.drum(-90,OLEO,0,0,.336,.067,.015,8)
    return a

def runway(f):
    top=.069
    # Twenty-eight sections with independent collision and distant mesh.
    for j in range(28):
        x=-810.+60*j
        a=Shape();b=Shape()
        for s in (a,b):
            s.block(106,RUN,0,0,top-.196,60.003,46.,.392)
            for sign in (-1.,1.):
                s.block(106,EDGE,0,sign*25.58,top-.254,60.003,5.161,.504)
                s.block(-120,WHITE,0,sign*21.758,top+.012,60.008,.45,.019)
            if 1<j<26:
                s.block(-120,WHITE,0,0,top+.011,31.5,.822,.019)
        for side in (-1.,1.):
            for idx in range(6):
                a.block(-106,tone(RUN,.76+.1*((idx+j)%3)),idx*9.87-24.5,side*5.21,top+.002,9.8,.116,.003)
            if j%2==0:
                l=HAZARD if abs(x)>560 else PAPER
                f.model(('edge',l),lambda:edge_light(l),x,side*25.41,top,k=10,hard=False)
        f.pair(a,b,x)
    f.parcel(0,0,1675,45,2)
    for direction in (-1.,1.):
        t=0. if direction<0 else pi
        end=f.shift(direction*840.,0.,top,t)
        a=Shape()
        for i in range(-6,7):
            if i:a.block(-120,PAPER,22.,i*3.146, .016,29.8,1.81,.017)
            if i%2==0:
                end.model('threshold',lambda:edge_light(srgb('48c48a')),1.5,i*3.18,.0,k=10,hard=False)
        numeral(a,'0' if direction<0 else '2',66.,-5.,0.)
        numeral(a,'8' if direction<0 else '6',66.,5.,0.)
        for side in (-1.,1.):
            for i in range(3):
                a.block(-120,PAPER,127.,side*(9.72+i*2.44),.019,19.8,1.02,.025)
        a.block(-120,PAPER,95.,0.,.017,21.,.842,.021)
        end.put(a,center=end.at(59,0))
        for step in (240.,399.,550.):
            a=Shape()
            for i in (-1.,1.):
                size=4.9 if step==240 else 1.42
                a.block(-120,PAPER,0.,i*10.1,.018,38.8 if step==240 else 22.3,size,.018)
                if step==399:a.block(-120,WHITE,0.,i*13.38,.018,22.3,1.422,.018)
            end.put(a,step)
        # Wheel traces follow the touchdown zone while leaving markings clear.
        for j in range(7):
            r=np.random.default_rng(1825+j+int(direction)*23)
            a=Shape()
            for i in range(14):
                a.block(-106,tone(RUN,r.uniform(.43,.72)),r.uniform(-5,5),r.choice([-1,1])*r.uniform(2.1,5.02),.006+i*.00021,r.uniform(19,44),r.uniform(.03,.279),.0039,r.uniform(-.009,.009))
            end.put(a,168.+j*46.,k=1,hard=False)
        a=Shape()
        for j in range(3):
            for i in (-1.,1.):a.strut(-120,HAZARD,(-10.-20*j,0.,.017),(-21.-20*j,i*18.,.017),.96,.026)
        a.block(106,EDGE,-32.,0,-.246,63.95,45.,.48)
        end.put(a)
    f.site(9650,'airport','隼湾军用机场',0.,27.3,top,extra='军事基地 军用跑道 08 26 滑行道')
    for k in range(-839,840,19):
        for side in (-20,0,20):f.test('runway',k,side,top)
    f.shot('08_approach',-889.,-9.,14.22,1.,-12.)
    f.shot('26_threshold',812.,7.,1.,180.,-2.,hour=5.78)
    f.shot('falcon_main',146.,-248.,292.,104.,-34.)
    # Parallel taxiway. Edge lamps do not block a turn at any exit.
    for u in np.arange(-785.,816.,60.):
        length=min(60.,815.-u+30.)
        p=Shape()
        p.block(106,tone(RUN,1.35),0,0,-.242,length+.005,17.,.583)
        for y in (-7.8,.0,7.8):
            p.block(-120,HAZARD,0,y,.062,length,.216 if y==0 else .11,.015)
        f.pair(p,p,u+length*.5-30.,88.)
        for y in (78.,98.):
            if min(abs(u-r) for r in (-812.,-450.,0.,430.,812.))>12 and (y<90 or u>396 or u<-552):
                f.model('taxi',lambda:edge_light(srgb('4493e2')),u,y,.0,k=10,hard=False)
    for u in (-812.,-450.,0.,430.,812.):
        p=Shape()
        p.block(106,EDGE,0,0,-.212,17.,65.,.5)
        for x in (-7.68,.0,7.68):
            p.block(-120,HAZARD,x,0,.059,.139,65.,.017)
        for k in range(3):
            for j in (-1,1):
                p.block(-120,HAZARD,j*3.985,-7.11+k*1.04,.06,7.47,.31,.015)
        f.pair(p,p,u,55.)
    f.parcel(0,88,1626,15,2)
    f.site(9651,'apron','海风停机坪',0.,128.,.048,extra='隼湾机场 军用飞机 运输机 战机 机库')
    f.parcel(-78,207,946,223,2)
    for col in range(19):
        x=-528.+50.*col
        for row in range(5):
            y=120.+48.*row
            a=Shape();b=Shape()
            for s in (a,b):s.block(81,APRON,0.,0.,-.227,50.001,48.001,.547)
            for j in range(10):a.block(-120,EDGE,-24.97+j*5,0,.052,.032,47.99,.008)
            for j in range(8):a.block(-120,EDGE,0,-23.97+j*6,.053,49.98,.042,.009)
            if row in (0,2,4):
                a.block(-120,HAZARD,0,0,.068,49.99,.244,.017)
            if col%2==0 and row<=2:
                a.block(-120,HAZARD,0,0,.067,.185,47.99,.017)
                if row==1:a.block(-120,WHITE,0.,-3.,.069,9.1,.36,.015)
            f.pair(a,b,x,y)
    for j in range(2):
        x=-454.+166*j
        apron_plane(f,x,158.,-pi*.45-.15*j,True)
    for j in range(7):
        x=-115.+58.*j
        apron_plane(f,x,161.+(j%2)*5.,pi*(-.33-.03*(j%3)),False)
    f.shot('transport_line',-413,117,.17,138.3,4.)
    f.shot('naval_jets',-16.,134.,.23,117.,2.)
    f.shot('hangar_row',-10.,177.,26.,118.,-14.)
    f.checkpath('ramp_route',[(308.,305.,.05),(286.,236.,.05),(272.,120.,.05),(0.,120.,.05)],3.)

def apron_plane(f,x,y,t,heavy=False):
    cut=transport if heavy else navigator
    family='carrier' if heavy else 'fighter'
    f.model(family,cut,x,y,.049,t,10)
    f.model(family+'visual',lambda:cut(True),x,y,.049,t,11,hard=False,flag=1)
    f.shift(x,y,.0,t).parcel(-1.1,0.,32 if heavy else 16.6,10.2 if heavy else 7.2)


def tug(col):
    a=Shape()
    for i in (-1.,1.):
        for j in (-1.,1.):
            u=1.125*i;v=.966*j
            a.pole(91,TIRE,(u,v-.19,.397),(u,v+.19,.397),.397,n=16)
            for c,r,h in [(GREY,.294,.057),(col,.221,.081),(DARK,.114,.109)]:
                a.pole(-91,c,(u,v,.397),(u,v+j*(.17+h),.397),r,n=14)
    a.block(91,DARK,0,0,.496,3.98,1.61,.528)
    a.block(89,col,.0,.0,.97,3.89,2.134,.474)
    for sign in (-1.,1.):
        a.block(91,BLACK,1.981*sign,.0,.672,.16,2.05,.238)
        a.block(-91,STEEL,-1.972,.684*sign,1.,.086,.45,.28)
        a.block(-123,LAMP,1.963,.682*sign,1.,.056,.436,.234)
        for j in range(7):
            a.block(-91,DARK,1.018+j*.099,sign*1.081,1.056,.044,.049,.215)
        a.block(89,col,1.346*sign,0,1.289,1.171,2.04,.191)
        a.block(97,BLACK,-.383,sign*.463,1.492,.165,.647,.702)
        a.strut(91,PLATE,(.29,sign,1.22),(-.07,sign,2.349),.071)
        a.strut(91,PLATE,(-.764,sign,1.24),(-.736,sign,2.36),.079)
        a.strut(-120,BLACK,(-1.994,.37*sign,.742),(-1.994,.65*sign,1.148),.08)
    a.block(-111,GLASS,.227,0,1.763,.046,1.885,.746)
    a.block(89,col,-.232,0,2.388,1.53,2.16,.107)
    a.drum(-123,POST,-.55,.689,2.467,.108,.177)
    return a

STEEL=srgb('646c69')

def wheeled_cargo():
    a=Shape()
    a.block(91,DEEP,0.,0.,.572,3.066,1.77,.185)
    for i in (-1.,1.):
        a.pole(91,GREY,(1.13*i,-.85,.261),(1.13*i,.85,.261),.073)
        for j in (-1.,1.):
            a.pole(91,TIRE,(1.13*i,.63*j,.261),(1.13*i,.863*j,.261),.261,n=12)
            a.pole(-91,MIST,(1.13*i,.831*j,.261),(1.13*i,.892*j,.261),.159,n=10)
        a.strut(-91,PLATE,(-1.533,i*.666,.477),(-2.272,0,.45),.081)
        a.block(91,GREY,i*1.483,0,1.12,.06,1.726,.99)
    for k in range(3):
        a.block(86,tone(DRAB,1.+(k*.15)),k*.96-.96,0,1.16,.92,1.654,.992)
        for y in (-.566,.566):
            a.block(-96,HAZARD,k*.96-.96,y,1.163,.945,.043,1.018)
    for j in (-1.,1.):
        a.block(-96,DRAB,0,j*.855,1.164,2.924,.037,.568)
        for k in range(9):
            u=k*.33-1.44
            a.strut(-96,ASH,(u,j*.89,.63),(u+.33,j*.83,1.684),.033)
            a.strut(-96,ASH,(u,j*.84,1.67),(u+.33,j*.89,.637),.033)
    return a

def shelter(f,index,wide=False):
    w=64. if wide else 38.
    d=52. if wide else 31.
    h=15.3 if wide else 8.1
    margin=7.42 if wide else 5.186
    h0=d/2.
    e=w*.5
    name=('山鸫重修库','远程运输队','北一机棚','北二机棚','北三机棚','雷达维修库')[index]
    a=Shape()
    b=Shape()
    for part in (a,b):
        part.block(81,GREY,0,0,.009,w,d,.096)
        part.block(92,SHED,0,h0,h*.5,w,.366,h)
        for s in (-1.,1.):
            part.block(92,SHED,s*e,0,h*.5,.376,d,h)
            part.block(91,PLATE,s*(e-margin*.5),-h0,h*.5,margin,.42,h)
            part.block(89,SKY,s*(e-margin*.5),-h0-.246,h*.71,margin,.06,h*.146)
            part.strut(92,DEEP,(s*(e+.776),0.,h+.073),(0.,0.,h+3.697),d+1.8,.433,up=(0,0,1))
            for end in (-h0,h0):
                cap=[(0,end,h+3.676),(s*(e+.07),end,h-.18),(0.,end,h-.18)]
                part.face(92,SHED,cap if end*s>0 else cap[::-1])
        part.block(91,DEEP,0,-h0,h-.234,w+.484,.824,1.113)
    for s in (-1.,1.):
        for n in range(7):
            y=(n-3)*(d-.82)/6
            a.block(91,DEEP,s*(e-.224),y,h*.5,.427,.378,h)
            a.strut(-91,DEEP,(s*(e-.178),y,h-.2),(0,y,h+3.377),.27,.296)
            a.strut(-91,PLATE,(s*(e-.203),y,h-2.81),(s*(e-3.6),y,h-.46),.136)
            for t in range(7):
                a.strut(-91,PLATE,(s*e*t/7,y,h-.36),(s*e*(t+1)/7,y,h-.247+3.426*(6-t)/7),.088)
                a.strut(-91,PLATE,(s*e*t/7,y,h-.35),(s*e*t/7,y,h-.08+3.426*(7-t)/7),.097)
            a.block(-91,DEEP,e*.5*s,y,h-.424,e,.227,.184)
            a.block(-110,PAPER,e*.563*s,y,h-.638,4.3,.29,.112)
        a.block(81,EDGE,s*(e+.19),0,1.1,.262,d+.17,2.23)
        for l in range(int(d*.7)):
            a.block(-91,DEEP,s*(e+.22),-h0+l*1.425,h*.5,.067,.082,h)
        for j in range(6):
            a.block(-91,PLATE,s*(e-.317),0.,.56+j*.38,.11,d,.12)
        # Folding apron doors parked at the wall, with separate lower rollers.
        for j in range(5):
            x=s*(e-.55-margin*j*.185)
            a.block(-92,DEEP,x,-h0-.196,h*.5,.067,.19,h-.86)
            a.block(-91,TIRE,x,-h0-.318,.183,.285,.16,.29)
        a.block(91,EDGE,s*(e-margin),-h0-.167,h*.5,.308,.57,h-.34)
        for j in range(7):
            a.block(-120,HAZARD,s*(e-margin),-h0-.49,.58+j*.588,.32,.039,.271)
        a.block(-123,VERMILION,s*e,-h0,h+.47,.322,.3,.281)
    f.pair(a,b)
    f.parcel(0,0,w+.62,d+.62,0)
    f.site(9652+index,'hangar',name,0,-h0-3.7,.05,-90,extra='隼湾军用机场 机库 飞机维修')
    f.sign(473+index,name,'FALCON   •   HANGAR '+str(11+index),0,-h0-.512,h+.37,10.32,1.294,0,bg='354845',motif=index)
    for side in (-1.,1.):
        for k in range(6):
            y=-h0+4.55+k*(d-9.1)*.2
            make(f,('locker','supply','repair','case','shelf','crate')[(k+index+(2 if side>0 else 0))%6],
                 side*(e-1.419),y,-side*pi/2,.059,11+k)
        for k in range(4):
            make(f,'crate',side*(e-5.17),h0-5.58-k*1.239,z=.058,var=k+5)
            if k<2:make(f,'box',side*(e-5.17),h0-5.58-k*1.239,z=.88,var=k)
    if index in (0,2,3,5):
        apron_plane(f,0,0,-pi*.5,wide)
    if index in (1,4):
        f.model('tug',lambda:tug(POST),.0,1.2,.056,pi*.35,k=10)
    f.model('cargo',wheeled_cargo,-e+6.,-h0+5.3,.056,pi*.5,10)
    f.checkpath('hangar'+str(index),[(0.,-h0-5.,.051),(0.,-h0+2.,.064),
           (e-3.,-h0+2.,.061),(e-3.,h0-3.,.061),(.0,h0-3.,.061)],.98)
    if index in (0,3):
        f.shot('maintenance_'+str(index),e-3.9,-h0+1.,.12,136.,14.)
    if index==5:f.shot('unit_'+str(index),-10.,-h0-18.,.14,68.,7.,hour=18.)


def watch(f):
    from flights import frame_deck,steps,RISE
    height=9*RISE
    a=Shape();b=Shape()
    for s in (-1.,1.):
        a.block(81,APRON,s*2.366,0.,height*.5,.49,7.82,height)
        a.block(91,DEEP,s*2.221,-3.812,height*.5,.522,.346,height)
        a.block(92,DRAB,s*2.594,-.168,height*.5,.119,1.38,height)
        a.block(91,STEEL,s*1.898,-3.72,height*.5,.067,.123,height)
        for j in range(9):
            a.block(-114,POST,s*2.699,-.082,1.38+j*RISE,.048,.938,.11)
            a.block(91,DEEP,s*2.611,0.,j*RISE+.06,.139,7.87,.169)
    a.block(81,APRON,.0,3.697,height*.5,4.42,.43,height)
    a.block(92,SHED,.0,-3.654,height*.5+1.53,4.46,.411,height-3.06)
    a.block(81,MIST,0,-4.23,3.04,7.12,2.9,.224)
    b.block(81,APRON,0.,0,height*.5,5.25,7.89,height)
    frame_deck(a,81,EDGE,15.04,15.04,0.,0.,0.,0.,height,.46)
    for s in (-1,1):
        for y in (-1.,1.):
            a.strut(91,DEEP,(s*2.21,y*3.409,height-4.822),(s*6.55,y*6.75,height-.38),.37,.44)
    for j in range(4):
        q=Shape()
        q.block(91,DEEP,0,-6.458,height+.495,13.,.348,1.074)
        # Inclined mullions frame a clear sightline over the parked aircraft.
        for i in range(8):
            u=(i-3.5)*1.807
            q.strut(91,STEEL,(u*.998,-6.36,height+1.),(u*1.102,-6.99,height+3.931),.142)
            if i<7:
                left=(u*.998,-6.36,height+1.)
                right=((u+1.807)*.998,-6.36,height+1.)
                lt=(u*1.102,-6.99,height+3.94)
                rt=((u+1.807)*1.102,-6.99,height+3.94)
                q.face(111,GLASS,[left,right,rt,lt])
        q.baluster(91,STEEL,(-7.37,-7.38,height),(7.37,-7.38,height),1.16,1.41)
        for y in (height-.34,height-.77):
            q.block(-120,POST,0,-7.489,y,15.11,.09,.28)
        a.extend(q,angle=j*pi/2)
    for item in (a,b):
        if item is b:item.block(91,DEEP,0.,0.,height-.828,14.79,14.79,.331)
        else:frame_deck(item,91,DEEP,14.79,14.79,0,0,0,0,height-.663,.331)
        item.block(89,MIST,0.,0.,height+4.08,15.44,15.44,.354)
        item.block(91,DEEP,0.,0.,height+4.349,15.569,15.569,.32)
        item.block(92,SKY,.0,.0,height+4.84,9.7,6.4,.981)
        item.drum(91,PLATE,-1.,1.,height+5.,.829,1.73,11)
        item.globe(89,PAPER,(-1.,1.,height+7.136),1.687,14,.91,8)
        for x in (-4.,4.):
            item.drum(-91,GREY,x,-1.,height+4.96,.107,5.33,9,.059)
            item.drum(-123,VERMILION,x,-1.,height+10.29,.141,.256,9)
        item.drum(91,PLATE,.0,-.7,height+5.,.236,3.652)
        item.block(91,SKY,0,-.7,height+9.112,5.13,.39,.718)
    b.block(111,GLASS,0,0,height+1.514,13.467,13.467,4.976)
    # The distant silhouette spans the shaft. In the near mesh leave a
    # full stairwell through the fascia below the deck.
    f.pair(a,b)
    f.sign(479,'航行管制塔','FALCON   /   TOWER',0.,-3.999,4.462,4.048,.968,.0)
    f.site(9658,'tower','隼湾管制塔',.0,-6.68,.0,-90,extra='军事基地 塔台 观察层 航空管制')
    f.parcel(0.,0.,5.3,7.87)
    steps(f,9,top=True,qa='tower',metal=PLATE)
    for j in range(9):
        light(f.shift(0,0,j*RISE),.0,-2.516,3.036,style='tube')
    office=f.shift(0,0,height)
    for i in (-1,1):
        for j in range(3):
            make(office,'desk',(1.2+j*1.774)*i,-5.38,pi,var=j+13)
            make(office,'school',(1.2+j*1.774)*i,-4.61,var=13)
        for j in (-1.,1.):
            make(office,'archive',4.96*i,1.723*j,-i*pi*.5,var=3)
            light(office,4.63*i,2.382*j,3.82,style='tube')
        make(office,'repair',3.21*i,4.818,pi,var=22)
    office.checkpath('tower-view',[(1.,-2.4,0),(.0,-3.3,0),(.0,-5.36,0)])
    office.shot('control_cabin',.0,-3.353,.04,-107.,-10.)
    f.shot('watchtower',-21.,-45.,.1,62.,27.)

def marks(f):
    # Chevron and segment rings on a short landing pad, service vehicles
    # and a framed wind sleeve with alternating gores.
    for p,(x,y) in enumerate(((329.,164.),(340.,260.))):
        a=Shape()
        a.drum(106,DEEP,0,0,.046,23.33,.024,64)
        for j in range(44):
            t=(j+.5)*pi/22
            a.block(-120,PAPER,17.64*cos(t),17.64*sin(t),.087,.71,2.57,.02,t)
        a.block(-120,HAZARD,0,0,.089,10.65,1.973,.019)
        for side in (-1,1):a.block(-120,HAZARD,5.64*side,0,.091,1.89,16.2,.021)
        for j in range(12):
            t=j*pi/6.
            a.drum(-123,OLEO,21.5*cos(t),21.5*sin(t),.074,.128,.108)
        f.pair(a,a,x,y)
    f.site(9659,'heliport','隼湾直升机坪',298.,170.,.048,extra='航空救援 直升机停机区')
    for i,(x,y,angle) in enumerate([(-462.,224.,.20),(-112.,218.,-.1),(-144.,221.,pi-.22),
          (187.,219.,-.88),(316.,192.,-pi*.5),(32.,277.,1.18),(219.,235.,.187)]):
        sub=f.shift(x,y,.056,angle)
        hue=POST if i%2 else DRAB
        sub.model(('tug',hue),lambda:tug(hue),k=10)
        sub.parcel(.0,.0,4.,2.34)
        for j in range(i%3):
            sub.model('cargo',wheeled_cargo,-4.44-j*3.884,0.,.0,.0,10)
            sub.parcel(-4.44-j*3.884,0,3.2,1.9)
    for x in (-760.,693.):
        a=Shape()
        a.drum(81,EDGE,0,0,-.376,.625,.72,12)
        a.drum(91,STEEL,0,0,.27,.129,8.86,12,.074)
        for j in range(7):
            a.drum(-120,VERMILION,0,0,1.+j*1.11,.141-j*.006,.414)
        for j in range(6):
            a.pole(-96,VERMILION if j%2==0 else PAPER,(.61*j,0,8.44-.023*j*j),
                (.61*(j+1),0,8.44-.023*(j+1)**2),.54-j*.047,.54-(j+1)*.047,n=14,cap=False)
        a.drum(-123,VERMILION,0.,0.,9.16,.139,.18)
        f.put(a,x,53.)
    for x in (-520.,-343.,-190.,35.,218.,372.):
        a=Shape()
        a.drum(81,GREY,0,0,-.387,.641,1.119)
        a.drum(91,PLATE,0,0,.71,.21,18.38,10,.121)
        a.block(91,DRAB,0.,0.,18.61,4.46,.429,1.366)
        for j in range(6):
            a.block(-110,PAPER,j*.701-1.76,-.235,18.59,.62,.19,1.168)
        a.drum(-123,VERMILION,.0,.0,19.45,.136,.18)
        f.put(a,x,309.)
        f.put(a,x,309.,k=11,flag=1,hard=False)


def depot(f,index):
    # The duty office, separate dorms, galley, briefing room, workshop.
    title=('海防值班室','机场勤务连','飞行员宿舍','海风食堂','航行简报室','海运物资库')[index]
    wall=(81,80,99,89,92,91)[index]
    color=(APRON,BRONZE,SKY,PAPER,SHED,DRAB)[index]
    trim=(DEEP,CREAM,DRAB,VERMILION,DEEP,POST)[index]
    width=(12.,20.,26.,23.,18.,31.)[index]
    depth=(10.,12.,14.,17.,16.,22.)[index]
    h=(3.8,4.25,3.96,4.52,4.28,7.11)[index]
    e=width*.5;d=depth*.5
    a=Shape();b=Shape()
    a.block(82,APRON,0,0,-.087,width+.63,depth+.59,.354)
    a.block(82,EDGE,0,-d-.642,-.061,4.71,1.289,.294)
    a.face(82,EDGE,[(-2.355,-d-2.813,-.006),(2.355,-d-2.813,-.006),
                    (2.355,-d-1.284,.086),(-2.355,-d-1.284,.086)])
    b.block(wall,color,0,0,h*.5,width,depth,h)
    for s in (-1.,1.):
        a.block(wall,color,e*s,0,h*.5,.395,depth+.3,h)
        for j in (-1.,1.):
            a.block(81,trim,e*s,d*j,h*.5,.628,.59,h+.05)
        a.block(91,trim,s*2.18,-d-1.44,1.422,.132,.131,2.866)
        a.block(89,trim,s*.989,-d,1.303,.45,.488,2.57)
        for sign in (-1.,1.):
            u=(e+1.174)*sign*.5
            a.block(wall,color,u,s*d,.537,e-1.145,.419,1.07)
            a.block(wall,color,u,s*d,(2.644+h)*.5,e-1.145,.419,h-2.643)
            a.block(111,GLASS,u,s*d,1.861,e-1.145,.062,1.59)
            a.block(91,trim,u,s*d,1.069,e-1.145,.691,.081)
            for k in np.linspace(1.19,e,max(3,int(e/1.5))):
                a.block(91,trim,k*sign,s*d,1.86,.137,.244,1.623)
            if index==5:
                a.block(92,SHED,u,s*d,1.86,e-2.491,.586,1.628)
    a.block(wall,color,0.,d,h*.5,2.476,.412,h)
    a.block(wall,color,0.,-d,(h+2.553)*.5,2.414,.468,h-2.553)
    for m in (a,b):
        m.block(91,trim,0.,-d-.787,2.834,5.006,2.04,.24)
        m.block(91,trim,0,0,h+.092,width+.716,depth+.71,.315)
        if index in (1,2,5):
            for s in (-1.,1.):
                m.strut(92,DEEP,(0.,s*(d+.54),h+.274),(0.,0.,h+2.154),width+.912,.266,up=(0,0,1))
                for j in (-1,1):
                    pts=[(s*e,0,h+2.124),(s*e,j*d,h+.2),(s*e,0,h+.2)]
                    m.face(wall,color,pts if j*s<0 else pts[::-1])
        else:
            m.block(91,DEEP,0.,1.2,h+.42,width*.72,depth*.55,.538)
            for k in range(index%3+1):
                x=-e+2.63+k*2.53
                m.block(89,MIST,x,d-2.47,h+1.174,1.92,1.49,1.3)
                m.drum(-91,BLACK,x,d-2.47,h+1.81,.524,.078)
                for j in range(8):m.block(-91,PLATE,x,d-2.47,h+1.898,1.06,.019,.021,j*pi/8)
    f.pair(a,b)
    f.door(('station',index),-.746,-d,.086,-pi*.5,lambda:entrance(91,trim,BRASS,style=index%2))
    f.parcel(0.,0.,width+.611,depth+.56)
    f.site(9660+index,('security','station','lodging','canteen','briefing','cargo')[index],title,0,-d-3.,0.,extra='隼湾岛 军事基地 机场')
    f.sign(480+index,title,'AIR STATION   /   '+str(21+index),.0,-d-.387,3.414,5.118,.847,.0,bg='394338',motif=6)
    lobby=f.shift(0.,0.,.09)
    if index==0:
        for x in (-3.4,3.4):
            make(lobby,'desk',x,.46,pi,var=3)
            make(lobby,'school',x,1.22,var=3)
        make(lobby,'supply',-4.984,2.91,-pi*.5)
        make(lobby,'bench',4.81,-2.71,pi*.5,var=1)
    if index in (1,2):
        for sign in (-1.,1.):
            for j in range(4 if index==1 else 5):
                x=(2.59+j*2.17)*sign
                make(lobby,'bunks' if index==1 else 'single',x,d-1.786,0,var=j+10)
                make(lobby,'locker',x,-d+1.,pi,var=index)
                make(lobby,'box',x+.673*sign,d-2.523,var=j)
            make(lobby,'bench',sign*4.02,-1.79,var=index)
            make(lobby,'wash',sign*(e-1.43),.84,-sign*pi*.5)
    if index==3:
        for i in range(4):
            for j in range(4):
                dining(lobby,(i-1.5)*4.721,-4.94+2.906*j,seat='school',people=6,var=i+j)
        for j in range(6):make(lobby,'kitchen',(j-2.5)*3.,d-.979,var=j)
    if index==4:
        for i in (-3,-2,-1,1,2,3):
            for j in range(5):
                make(lobby,'school',1.811*i,-4.827+j*1.4,pi,var=3)
        make(lobby,'drawing',3.726,5.698,pi,var=11)
        make(lobby,'archive',-6.388,d-1.,var=2)
        m=Shape()
        m.block(91,BLACK,0.,d-.323,2.03,7.21,.14,3.26)
        m.block(-118,TEAL,.0,d-.404,2.03,6.91,.052,3.131)
        for i in range(18):m.block(-118,GLAZE,(i-8.5)*.36,d-.435,2.03,.016,.013,3.04)
        for j in range(8):m.block(-118,GLAZE,0.,d-.435,2.02+(j-3.5)*.37,6.87,.013,.011)
        for i in range(3):m.strut(-118,PAPER,(-2.91,d-.458,1.21+.387*i),(2.16,d-.459,1.73+.387*i),.078)
        lobby.put(m,k=13,dry=True)
    if index==5:
        for i in (-3,-2,-1,1,2,3):
            for j in range(6):
                make(lobby,'supply',i*4.24,-8.372+j*3.19,pi*.5,var=i%4)
                make(lobby,'crate',i*4.24-1.1,-8.372+j*3.19,var=j)
                if j%2:make(lobby,'box',i*4.24-1.1,-8.372+j*3.19,z=.83,var=j)
    for x in (-e*.523,.0,e*.523):
        for y in (-d*.54,d*.54):light(f,x,y,h-.138,'tube')
    f.checkpath('depot'+str(index),[(0,-d-3.,0),(0,-d-1.,.073),(0,-d,.09),(0,0,.09),(0,d-1.9,.09)],.32)
    f.shot('room_'+str(index),0,-d+1.16,.11,68. if index!=4 else 90.,-6.)

def headquarters(t):
    for j,(x,y,angle) in enumerate([(-29.,77.,math.pi/2),(41.,83.,-math.pi/2),
                 (74.,37.,-.104),(-58.,-49.,math.pi*.67),(53.,-33.,math.pi),(-84.,48.,.14)]):
        depot(t.shift(x,y,0.,angle),j)
    a=Shape()
    for i in (-1.,1.):
        a.block(81,EDGE,i*9.02,0.,2.57,1.536,1.619,5.86)
        a.block(91,DRAB,i*9.02,0.,3.0,1.778,1.77,3.156)
        a.block(91,STEEL,i*9.02,0.,5.638,2.843,2.415,.658)
        for j in range(3):
            a.block(-120,HAZARD,i*9.02,.89,.711+j*.244,1.628,.047,.11)
        a.block(-110,PAPER,i*6.38,0.,5.191,.97,.743,.147)
        a.drum(-123,VERMILION,i*9.12,0,6.118,.148,.254)
    a.block(92,SHED,.0,.0,6.05,22.37,2.16,1.53)
    a.block(91,DEEP,.0,.0,6.962,22.632,2.35,.176)
    t.pair(a,a,0,108.)
    t.sign(486,'隼湾军事基地','FALCON SOUND   /   AIR STATION',0.,109.22,6.021,10.76,1.37,pi,bg='313e36',motif=3)
    t.site(9666,'base','隼湾军事基地南门',0.,114.,.02,90,extra='机场 海防值班室 军港')
    t.shot('south_gate',-2.55,132.,.02,-88.,10.)
    t.shot('flight_quarters',-5.,-79.,.19,145.,4.)
    t.shot('south_bay',-24.,58.,174.,-104.,-31.)
    a=Shape()
    for i in (-1.,1.):
        a.drum(81,EDGE,0.,i*2.55,.04,.32,.48,8)
        a.drum(91,MIST,0.,i*2.55,.49,.07,3.74)
    a.block(91,SHED,0.,0.,2.62,.176,5.994,2.433)
    t.put(a,-15.,137.,.0)
    # A gradual road to the flight line meets the axis of the northern arm.
    p=Shape()
    p.block(106,RUN,0.,0.,-.18,9.62,21.2,.22)
    for x in (-4.,4.):p.block(-120,WHITE,x,.0,-.063,.13,21.,.012)
    t.put(p,0,-125.)
    t.parcel(0.,-126.,9.2,19.1,1)
    t.checkpath('quay-ramp',[(.0,105.,.025),(.0,0.,.025),(.0,-120.,.027),(.0,-139.,.052)],1.)
    # The visitors' boarding point is outside the district street grid.
    jetty=Plot(t.plans,65,(6068.,-3468.,3.55))
    jetty.sign(487,'隼湾军港','补给航线    •    砾港',-5.17,1.74,2.31,4.1,.78,.0,bg='253a44')
    posts=Shape()
    for x in (-6.932,-3.408):posts.drum(91,PLATE,x,1.74,-5.57,.09,8.33)
    jetty.put(posts)
    jetty.shot('naval_landing',-1.5,13.67,.0,-80.,8.)
    jetty.shot('supply_route',-4.,26.,52.,87.,-21.)
    for i in (-1.,1.):
        # Crossbars on the seaward side of the forecourt.
        for x in (22.,38.,54.,70.,86.,102.):
            b=Shape()
            b.block(91,STEEL,0,0,1.1,15.93,.052,.102)
            for u in np.linspace(-7.914,7.914,9):
                b.block(91,PLATE,u,0.,.68,.083,.08,1.88)
            for j in range(4):b.block(-91,PLATE,0,0,.124+j*.307,15.93,.033,.041)
            t.put(b,i*x,108.)

def main(plans):
    f=Plot(plans,65,(*airxy(0.,0.),11.),AXIS)
    runway(f)
    marks(f)
    for j,x in enumerate((-468.,-342.,-241.,-153.,-63.,36.)):
        shelter(f.shift(x,263.,0.),j,j<2)
    watch(f.shift(156.,256.,.049))
    headquarters(island_plots(plans,65))
    plans.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Falcon'))

