"""The lodging register. Beds, wake-up points and reception all use the
same physical address as their room; the price band isn't the geometry.
"""
import sys
from retail import *
from houses import frontage,walk,porch,spa,sunbed,shade
from routes import HAMLETS

# District / grade / name / fabric / floors / width / depth / room mix / lobby use.
# The independent roadside motel and tent camp are at the end of this file.
INNS=[
 (39,1,'轨道一星旅店','precast',3,19.,20.,('single','cot','single','twin'),'laundry'),
 (15,2,'雾津二星站前酒店','slate',3,22.,20.4,('single','twin','queen','single'),'boots'),
 (26,3,'芦浦河畔三星酒店','ochre',4,26.,21.,('twin','queen','twin','studio'),'conference'),
 (36,4,'帆港四星会展酒店','tower',6,33.,23.,('queen','twin','grand','queen'),'executive'),
 (32,5,'金汇云台五星酒店','modern',10,36.,27.,('grand','queen','grand','studio'),'atrium'),
 (44,5,'月沙五星度假酒店','villa',4,32.,25.,('grand','twin','queen','grand'),'resort'),
 (20,0,'断轨镇家庭旅馆','row',2,19.,19.,('cot','twin','single'),'family'),
 (33,0,'书院青年旅舍','school',3,24.,21.,('bunks','bunks','cot','bunks'),'hostel'),
 (31,0,'潮门胶囊旅店','loft',4,21.,19.5,('pod','pod','pod','bunks'),'capsule'),
 (22,0,'风口避难屋','weather',2,18.,19.,('bunks','cot','bunks'),'refuge'),
 (21,3,'观星岭木屋酒店','lodge',3,25.,21.,('queen','twin','studio','grand'),'ski'),
 (19,4,'镜湖温泉旅舍','alpine',3,27.,23.,('grand','queen','grand','twin'),'springs'),
 (41,0,'椰渡渔家民宿','pier',2,19.,20.,('twin','single','bunks'),'boat'),
 (47,0,'望潮观测站客舍','slate',2,18.,19.4,('single','single','twin'),'watch'),
 (54,3,'曜石温泉山庄','modern',3,26.,22.,('queen','twin','grand','single'),'thermal'),
 (62,1,'砾港海员招待所','harbor',2,21.,20.,('bunks','single','twin'),'seafarer'),
 (58,2,'暮角引航员旅社','pine',2,20.,20.,('single','twin','queen'),'pilot')]
ROOM_NAMES={'cot':'经济房','bunks':'多人间','single':'单人房','twin':'双床房','queen':'大床房',
            'grand':'套房','studio':'家庭房','pod':'睡眠舱'}

def capsules():
    m=Shape()
    for j in range(2):
        z=j*1.213
        loft(m,91,CREAM,0.,.0,z+.026,1.371,2.412,.151,.067)
        loft(m,-97,MIST,.0,-.016,z+.163,1.17,2.273,.119,.037)
        loft(m,-97,PAPER,0,.768,z+.291,.731,.429,.144,.056)
        loft(m,-97,GLACIER,.0,-.348,z+.286,1.082,1.054,.114,.049)
        m.block(91,WHITE,0.,1.151,z+.677,1.356,.12,1.135)
        for side in (-1.,1.):
            m.block(91,WHITE,.627*side,0.,z+.699,.119,2.427,1.067)
            m.block(-123,LAMP,.518*side,.859,z+1.113,.106,.29,.054)
        m.block(-91,DARK,0.,1.081,z+.817,.648,.02,.361)
        m.block(-123,GLAZE,0.,1.056,z+.823,.589,.008,.311)
        for i in range(5):
            m.drum(-96,TEAL,-.528+.062*i,-1.217+.018*sin(i*2.),z+.17,.049,.996,7)
    loft(m,91,WHITE,0.,0.,2.415,1.377,2.416,.103,.031)
    for x in (.18,.56):m.pole(91,GREY,(x,-1.329,.023),(x,-1.216,1.534),.017)
    for j in range(5):m.block(91,GREY,.366,-1.288+.019*j,.219+j*.258,.385,.081,.038)
    return m

def wall_fan():
    m=Shape()
    m.block(91,MIST,0,0,0,.17,.16,.39)
    m.strut(91,CREAM,(0.,0.,0.),(0.,-.207,.19),.068)
    m.pole(91,NAVY,(0,-.086,.186),(0,-.385,.186),.091,n=12)
    for i in range(4):
        a=pi*.5*i
        m.strut(-91,ICE,(0,-.266,.186),(.261*cos(a),-.266,.186+.261*sin(a)),.086,.022,up=(0.,1.,0.))
    for i in range(18):
        def q(r,j):return (r*cos(j*pi/9.),-.377,.186+r*sin(j*pi/9.))
        m.strut(-91,MIST,q(.083,i),q(.307,i),.008)
        for r in (.18,.308):m.strut(-91,MIST,q(r,i),q(r,i+1),.009)
    return m

def tagroom(number):
    # Routed brass numerals on a horizontal plaque. Placed outside the swing.
    a=Shape()
    a.block(-112,NAVY,0.,0.,0.,.465,.041,.21)
    a.block(-90,GOLD,0.,-.026,-.089,.427,.012,.011)
    value=str(number)
    for j,c in enumerate(value):
        code=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')[int(c)]
        x=(j-((len(value)-1)*.5))*.095
        for key,z in zip('adg',(.066,-.066,0.)):
            if key in code:a.block(-90,GOLD,x,-.028,z,.067,.011,.01)
        for key,u,v in zip('bcef',(.031,.031,-.031,-.031),(.033,-.033,-.033,.033)):
            if key in code:a.block(-90,GOLD,x+u,-.028,v,.009,.011,.061)
    return a

def room(p,width,depth,style,grade,store,number,public=True):
    # Local origin on the corridor wall, with the window on the far side.
    wet=width>=5.94 and depth>=8.57 and style not in ('bunks','pod') and grade>0
    dx=(1.346 if wet else .0)
    name=ROOM_NAMES[style]
    label='inn'+str(store)+'.'+str(number)
    seed=(number*53+store)%411
    hw=width*.5
    trim=WOOD[(number//100+store)%8] if grade<=3 else NAVY
    if public:
        divide(p,-hw,0.,hw,0.,[(hw+dx,1.639)],colour=WHITE if grade>=3 else CREAM,trim=trim,leaf=1)
    plaque=tagroom(number)
    p.model(('plaque',number),lambda:plaque,dx-1.251,-.122,1.56,0.,k=13 if public else 10,dry=True,hard=False)
    if wet:
        span=min(3.447,hw-.088)
        wall=-hw+span
        divide(p,wall,.0,wall,3.979,[(1.502,1.639)],colour=MIST,trim=trim,leaf=1)
        divide(p,-hw,3.979,wall,3.979,colour=MIST,trim=trim)
        q=p.shift(-hw+span*.5)
        # Put the shower against the inner wall, away from the door sweep.
        washroom(q,span,3.979,False)
        pieces(p,[('coat',hw-.534,1.972,1,seed),('.mirror',hw-.317,3.212,1)])
        p.test(label+'wash',wall-.633,1.356)
        light(p,dx,2.22,3.047,'tube')
    if grade<=1 and style!='pod':p.model(('wall_fan',),wall_fan,0,depth-.238,2.32,dry=True)
    if style=='pod':
        for j in range(max(2,int((width-.438)//1.474))):
            p.model(('capsules',),capsules,-hw+1.046+1.474*j,depth-1.542,dry=True)
        make(p,'locker',hw-.584,2.179,pi*.5,var=seed%4)
        make(p,'bench',-hw+.567,2.48,-pi*.5,var=seed%3)
        light(p,.0,depth-3.712,3.047,'tube')
    elif wet:
        # Sleeping part starts behind the bathroom. Protect walking space
        # along the entry so a wardrobe cannot block the guest's path.
        if style in ('single','queen','grand'):
            pieces(p,[(style,-.166,depth-1.424,0,seed),
                      ('.nightstand',-1.564,depth-.611),('.nightstand',1.197,depth-.614),
                      ('.rug',-.171,depth-2.566,0,seed)])
            if style=='grand' and width>=7.651:
                pieces(p,[('club',hw-1.171,depth-1.779,.433,seed),('.tea',hw-1.414,depth-3.083),
                          ('planter',-hw+.694,depth-1.146)])
            if width>=6.68 or depth>9.49:
                pieces(p,[('desk',-hw+.612,5.139,-1,seed),('bent',-hw+1.449,5.112,1)])
            if grade>=4:
                pieces(p,[('.screen',-hw+1.632,4.468,2),('.clock',hw-.271,4.744,1)])
        else:
            variant='single' if style=='twin' else 'queen'
            pieces(p,[(variant,-1.242,depth-1.443,0,seed),('single',1.232,depth-1.462,0,seed+1),
                      ('.nightstand',.073,depth-.667),('bench',-hw+.533,5.191,-1)])
        light(p,.0,depth-3.149,3.057,'lamp')
    else:
        bedding(p,width,depth,style,seed)
        if depth>=8.051:
            pieces(p,[('desk',-hw+.598,3.948,-1),('chair',-hw+1.361,4.065,1),('basket',hw-.679,4.123)])
    if grade>=3:
        for j in (-1,1):
            # Leave the rail inside the partition and the cloth clear of
            # the bedside lamp, including the narrow rooms over the lobby.
            make(p,'curtain',j*(hw-.644),depth-.224,0.,var=seed%5,size=(.478,1.,1.))
    p.checkpath(label+'entry',[(dx,-.834,0),(dx,1.526,0),(dx,3.18,0)])
    if style=='pod':
        n=max(2,int((width-.438)//1.474))
        foot=(-hw+1.046+1.474*((n-1)//2),depth-3.528)
    elif wet:
        foot=(-.166 if style in ('single','queen','grand') else 1.232,depth-3.102)
    elif style in ('cot','studio','twin','bunks'):
        foot=(min(width*.28,hw-.873),depth-3.061)
    else:
        foot=(.28*(-1 if seed%2 else 1) if width>=4.61 else .0,depth-3.064)
    p.test(label+'bed',*foot)
    # Unique service keys are separate from address pins. The guest's
    # exact wake point is a walkable position beside the bed.
    p.site(1000000+store*10000+number,'guest',str(number)+' '+name,*foot,0.,heading=90,
           extra=str(store),floor=number//100)
    if number in (201,202,301,501,901,1001):
        p.shot(label.replace('.','_'),dx,2.682,.0,104 if dx else 79,-8,hour=15.25)


def rooms(b,i,mix,grade,theme):
    p=b.floor(i)
    w,d=b.width,b.depth
    a=(d-2.6)*.5;c=a+2.6
    n=(int(w/(7.9 if grade>=4 else 5.866 if grade else 5.19)))
    left=-w*.5;span=w/n
    index=(i+1)*100
    for j in range(n):
        if j:
            divide(p,left+j*span,.01,left+j*span,a,colour=MIST if theme=='capsule' else CREAM)
        q=p.shift(left+(j+.5)*span,a,0.,pi)
        style=mix[(j+2*i)%len(mix)]
        if theme=='family' and j==n-1:
            # Old guest room remains accessible, with boarded window and dust sheets.
            divide(q,-span*.5,0.,span*.5,0.,[(span*.5,1.639)],colour=GREY,leaf=1)
            for s in (-1,1):
                q.model(('boards',s),lambda:plank(87,ASH,2.69,.075,.367),s*.626,a-.226,1.27+.413*s,dry=True)
            pieces(q,[('cot',.0,a-1.623),('crate',span*.5-.656,4.232),('box',-span*.5+.613,3.18)])
            q.shot('closedwing',.0,.921,0.,78,-7,hour=12.4)
            continue
        room(q,span,a,style,grade,b.code,index+j+1)
        if j%2==0:light(p,left+(j+.5)*span,a+1.35,3.019,'tube' if grade<2 else 'lamp')
    for side in (-1,1):
        count=max(1,int((w*.5-2.268)/(7.1 if grade>3 else 5.72)))
        wide=(w*.5-2.268)/count
        assert wide>=4.211
        for j in range(count):
            x=side*(2.268+j*wide)
            divide(p,x,c,x,d,colour=WHITE if grade>2 else CREAM)
            q=p.shift(x+wide*.5*side,c)
            if side==-1 and j==0 and grade<=1:
                divide(q,-wide*.5,0.,wide*.5,0.,[(wide*.5,1.639)],colour=MIST,leaf=1)
                washroom(q,wide,d-c)
                pieces(q,[('locker',-wide*.5+.591,2.34,-1),('.mirror',wide*.5-.371,1.728,1)])
                q.checkpath('communal',[(0,-.869,0),(0,2.96,0)])
                continue
            number=index+n+j+1+(count if side==1 else 0)
            room(q,wide,d-c,mix[(j+i+side+3)%len(mix)],grade,b.code,number)
    corridor='inn'+str(b.code)+'hall'+str(i)
    p.checkpath(corridor,[(-w*.5+.792,a+1.3,0.),(w*.5-.792,a+1.3,0.)])
    p.checkpath(corridor+'stair',[(0.,a+1.3,0.),(0.,d-6.627,0.)])
    if i==1:p.shot(corridor,-w*.5+.533,a+1.337,0.,-4,-5,hour=17.3)

def cart(v):
    a=Shape()
    a.block(91,BRONZE,0,0,.174,1.179,.734,.081)
    for side in (-1.,1.):
        for s in (-1.,1.):
            x=side*.511;y=s*.312
            a.pole(91,BLACK,(x,y-.04,.079),(x,y+.04,.079),.084,n=9)
        a.drum(90,BRASS,x,0,.205,.039,1.367,9)
        a.strut(90,BRASS,(x,0,1.57),(.26*side,.0,1.853),.071)
    a.pole(90,BRASS,(-.259,.0,1.853),(.261,0,1.853),.036,n=10)
    a.globe(90,BRASS,(0.,0.,1.922),.086,10)
    for j in range(3):
        h=.217+j*.279
        colour=PAINT[(v+j)%9]
        loft(a,97,colour,.033*j,.0,h,.981-.097*j,.594,.272,.044)
        for side in (-.287,.287):a.block(-96,ASH,side+.024*j,0.,h+.137,.049,.602,.276)
        a.block(-91,DARK,0.,-.34,h+.137,.198,.074,.036)
    return a

def canopy_at_drive(b):
    q=b.front
    a=Shape()
    for side in (-1.,1.):
        for y in (-1.52,-6.332):
            x=side*5.734
            a.drum(85,CREAM,x,y,-.451,.25,3.342,14,.174)
            a.drum(90,BRASS,x,y,.0,.313,.25,14)
            a.pole(90,BRONZE,(x,y,2.02),(x-.854*side,y,2.858),.067)
        a.block(91,NAVY,side*6.211,-3.563,2.96,.233,6.998,.327)
    a.block(91,NAVY,0,-3.563,2.931,12.382,7.054,.176)
    a.block(112,ASH,0,-3.613,2.842,12.088,6.981,.033)
    for j in range(14):
        a.block(-112,NUT,(j-6.5)*.846,-3.634,2.832,.018,6.892,.031)
    for j in range(3):
        for s in (-1.,1.):a.block(-123,LAMP,3.311*s,-1.755-1.911*j,2.802,1.477,.104,.047)
    q.put(a)
    q.parcel(0.,-3.44,12.652,7.01,1)
    q.model(('valet',b.code%3),lambda:cart(b.code%3),4.284,-4.77,.0,.17,k=10)

def meeting(p,w,d,grade,v):
    n=min(4,int(d/2.064))
    for j in range(n):
        y=d*.5+(j-(n-1)*.5)*1.966
        for sign in (-1.,1.):
            x=sign*1.992
            make(p,'meal',x,y,0.,var=(v+j)%2)
            for k in (-1.,1.):make(p,'dine' if grade>=4 else 'chair',x+k*.491,y-.809,pi,var=v%5)
    a=Shape()
    a.block(91,DARK,0,d-.285,1.765,4.933,.088,2.066)
    a.block(-123,tone(ICE,.47),0,d-.338,1.765,4.762,.044,1.943)
    for j in range(6):
        h=.158+.528*abs(sin(j*1.22+v))
        a.block(-91,swatch(j),-1.759+j*.623,d-.362,1.169+h*.5,.383,.012,h)
    p.put(a,k=13,dry=True)
    light(p,0,d*.5,3.067,'tube')
    p.test('meeting',0,d*.637)

def leisure(p,span,d,theme,v):
    if theme in ('ski','boots','watch','pilot','seafarer','boat'):
        for j in range(max(2,int((span-1.015)/1.684))):
            make(p,'locker',-span*.5+1.267+j*1.538,d-.736,var=j%3)
        for j in (-1.,1.):
            make(p,'bench',j*1.594,d-3.025,var=1)
            make(p,'supply',j*(span*.5-.766),1.744,pi*.5*j,var=v)
        if theme in ('boots','ski'):
            a=Shape()
            for j in range(6):
                x=-span*.5+.45+j*.199;y=3.616
                for t in (-1.,1.):
                    a.strut(91,swatch(j),(x+t*.037,y,.0),(x+t*.037,y+.349,1.932),.071,.039)
                    a.strut(-91,DARK,(x+t*.037,y+.123,.78),(x+t*.037,y+.251,1.077),.079,.135)
            p.put(a,k=13,dry=True)
        else:rack(p,'optic' if theme in ('watch','pilot') else 'uniform',0.,2.716,0.,3)
    elif theme in ('thermal','springs','resort'):
        washroom(p,span,d,True)
        for side in (-1.,1.):
            for j in range(3):make(p,'locker',side*(span*.5-.654),1.217+j*1.553,side*pi*.5,var=(j+2)%5)
            make(p,'bench',side*1.523,3.53,pi*.5,var=v)
            make(p,'palm',side*(span*.5-1.606),d-2.37,var=v)
    elif theme=='refuge':
        pieces(p,[('.hearth',0.,d-.77),('bench',.0,d-2.322,2),('bench',-1.988,d-3.625,-1),('basket',1.925,d-2.657)])
        make(p,'supply',span*.5-.724,1.635,pi*.5)
    elif theme=='atrium':
        for j in range(2):
            for s in (-1.,1.):showtable(p,'lounge',s*3.37,2.413+j*3.971,pi*s*.5,j)
    elif theme in ('conference','executive'):meeting(p,span,d,4 if theme=='executive' else 3,v)
    elif theme in ('capsule','hostel','family'):galley(p,span,d,v)
    else:
        for i in range(max(2,int(span/1.28)-1)):detail(p,'washer',-span*.5+1.212+1.289*i,d-.977)
        pieces(p,[('bench',.0,d-3.141),('supply',-span*.5+.623,2.661,-1),('wash',span*.5-.622,2.44,1)])
        dispenser(p,span*.5-.822,4.511,pi*.5,v)
    light(p,0.,d*.39,3.061,'lamp')


def lobby(b,grade,theme,serial):
    p=b.front;w,d=b.width,b.depth
    mid=2.22;wing=w*.5-mid;center=mid+wing*.5
    split=d-8.642
    c=b.s.trim;luxury=grade>3
    # Registration, baggage office and a bench for arriving guests.
    dx=4.413 if not luxury else 6.317
    from tradecraft import service_counter
    service_counter(p.shift(dx,4.954),'hotel',serial,b.code)
    reception(b,dx,4.954,grade)
    for i in range(1+(grade>=4)):
        p.model(('luggage',i),lambda:cart(i),dx+2.352+i*1.386,4.63,0.,.094,dry=True)
    if grade>2:
        p.sign(399,'入住登记','礼宾服务',dx,7.168,2.176,3.014,.37,0.,indoor=True)
        divide(p,dx-2.113,7.382,dx+2.113,7.382,colour=CREAM,trim=c)
    if luxury:
        canopy_at_drive(b)
        for i in (1,2,3):
            x=-w*.5+2.181+i*2.76
            make(p,'pendant',x,3.61,z=3.115)
        showtable(p,'lounge',-center,4.392,.0,serial)
        showtable(p,'green',-4.27,2.263,pi,serial+1)
        make(p,'palm',w*.5-1.35,1.363,var=2)
        make(p,'palm',-w*.5+1.275,1.196,var=3)
        if b.width>32:showtable(p,'lounge',-center,9.632,pi*.5,serial)
    else:
        dispenser(p,-w*.5+.901,2.213,-pi*.5,v=grade)
        pieces(p,[('bench',-4.677,2.176,2),('planter',-2.983,1.068),('supply',w*.5-.628,7.035,1)])
        if theme in ('refuge','watch'):detail(p,'hearth',-w*.5+.871,5.735,-pi*.5)
        if theme in ('laundry','seafarer'):rack(p,'flask',-w*.5+.846,5.922,-pi*.5,2)
        if theme=='boat':porch(b,2.136)
        dining(p,-4.688,6.241,var=serial%5)
    p.checkpath(b.label+'reception',[(.0,1.598,0),(.0,3.213,0),(dx,3.213,0)])
    p.checkpath(b.label+'access',[(.0,1.48,0),(.0,d-6.377,0.)])
    # Rear lounge or functional service wing. Both sides of the stairs
    # have an indoor destination, not identical locked utility doors.
    for sign in (-1,1):
        x=sign*mid
        divide(p,x,split,x,d,colour=MIST,trim=c)
        if sign<0:
            divide(p,x,split,w*.5*sign,split,[(wing*.5,1.69)],colour=WHITE,trim=c,leaf=-1)
            leisure(p.shift(-center,split),wing,8.642,theme,serial%5)
            p.test(b.label+'wing',-center,split+.726)
        else:
            lead=p.shift(center,split)
            if theme in ('laundry','capsule','refuge','hostel','watch','seafarer'):
                divide(p,x,split,w*.5*sign,split,[(wing*.5,1.69)],colour=MIST,trim=c,leaf=1)
                washroom(lead,wing,8.642)
                make(lead,'locker',wing*.5-.716,2.496,pi*.5,var=grade)
                make(lead,'supply',-wing*.5+.886,2.541,-pi*.5,var=2)
            else:
                if wing>10.:
                    for j in (-1.,1.):
                        dining(lead,j*2.719,2.993,seat='dine' if luxury else 'bent',var=serial%5,people=6)
                    for j in (-1,0,1):rack(lead,('bread','fruit','milk')[j+1],j*2.828,7.632,0,grade)
                else:
                    dining(lead,0,3.61,var=serial%5,people=6)
                    rack(lead,'bread',-.916,7.413,0,grade)
                    detail(lead,'ice',2.,7.442)
                light(lead,.0,3.676,3.056,'pendant' if luxury else 'lamp')
    light(p,0,5.474,3.067,'lamp')
    for sign in (-1.,1.):light(p,sign*3.977,split-1.536,3.061,'lamp')
    p.shot(b.label[:-1]+'_arrival',.219,1.244,0.,48,-6,hour=14.325)
    p.shot(b.label[:-1]+'_buffet',.443,split-1.304,0.,32,-6,hour=9.25)
    if luxury:p.shot(b.label[:-1]+'_drive',-w*.537,-15.427,1.558,49,14,hour=15.718)

def skybar(b,i):
    a=b.floor(i)
    for side in (-1.,1.):
        x=b.width*.304*side
        y=b.depth*.5
        for j in (5.136,11.109,17.365):
            showtable(a,'lounge' if j<6 else 'dine',x,j,pi*.5*side,i)
            for z in (-2.265,2.265):light(a,x+z,j,3.033,'pendant')
            make(a,'palm',side*(b.width*.5-.972),j-1.31,var=i%4)
        divide(a,side*2.251,b.depth-7.58,side*2.251,b.depth,glass=True)
        if side<0:galley(a.shift(x,b.depth-7.51),9.3,7.51,i)
        else:
            checkout(a,x,b.depth-5.32,v=3)
            for j in range(3):rack(a,'spirits',x+(j-1)*2.633,b.depth-.76,0.,j)
    a.site(b.code+1,'restaurant','云台空中大堂' if i==4 else '帆港行政酒廊',0.,b.depth-8.252,0.,-90,
        extra='酒廊 餐厅 商务 宴会 '+str(i+1)+'层',opens=7,closes=23,floor=i+1)
    a.checkpath('executive',[(.0,b.depth-6.544,0.),(0,2.,0),(b.width*.295,2.,0.)])
    a.shot('sky'+str(b.code),0.,b.depth-8.881,.0,-42,-5,hour=16.825)

def suite(b,grade,v):
    # The top apartment faces the roof stair, with a second wet room
    # behind the sitting room and an independent luggage closet.
    i=b.levels-1
    a=b.floor(i)
    d=b.depth;w=b.width
    for side in (-1,1):
        center=side*(w*.25+1.316)
        span=w*.5-2.632
        divide(a,side*2.632,0,side*2.632,d,[(d-9.165,1.64)],colour=CREAM,trim=NAVY,leaf=-side)
        q=a.shift(center,d,0.,pi)
        room(q.shift(0.,11.705),span,d-11.705,'grand',grade,b.code,(i+1)*100+(1 if side<0 else 2))
        showtable(q,'lounge',0.,5.662,0.,v)
        showtable(q,'tub',4.227,2.614,pi,v)
        divide(q,2.167,0,2.167,4.907,glass=True)
        make(q,'palm',-4.096,2.43,0.,var=v)
        q.checkpath('suite'+str(side),[(side*(span*.5+.66),9.165,0),(0.,9.165,0),(1.346,10.866,0.)])
    for x in (-1.,1.):
        make(a,'planter',x*1.571,2.182)
        make(a,'bench',x*1.883,5.376,x*pi*.5)
    a.shot('penthouse',2.111,1.631,.0,85,-7,hour=17.225)

def reception(b,x,y,grade):
    p=b.front
    p.site(700000+b.code,'desk','住宿登记',x,y-1.441,0.,heading=90,extra=str(grade))
    p.test('desk'+str(b.code),x,y-1.441)
    p.site(740000+b.code,'shifts','前台接待',x,y+1.093,0.,heading=-90.,extra=str(700000+b.code))
    p.test('host'+str(b.code),x,y+1.093)
    p.checkpath('p'+str(b.code)+'lobby',[(0.,1.568,0.),(.0,y-1.441,0.),(x,y-1.441,0.)])

def court_hotel(f,j,row):
    k,grade,name,style,levels,w,d,mix,theme=row
    code=k*100+40
    if theme=='family':
        _,x,y,z=HAMLETS['断轨镇']
        plot=Plot(f,k,(x-14.,y-25.,z),pi*.5)
        reach=10.1
    else:
        setback=17.624+(j%4)*1.842
        plot=frontage(f,k,0,81.-(j%3)*2.718,setback)
        reach=setback-(9.316 if DIST[k].coast=='E' else 6.191)
    roof_pool=theme in ('atrium','resort','springs','thermal')
    b=Shell(plot,code,style,w,d,levels,shop=True,inner=85 if grade>=3 else 112,roof=roof_pool)
    tags=('一星级酒店','二星级酒店','三星级酒店','四星级酒店','五星级酒店')[grade-1] if grade else '特色住宿'
    b.build('hotel',name,300+j,str(levels)+' 层 · 客房',extra=tags+' 住宿 旅馆 酒店 入住 行李 前台'+(' 屋顶泳池' if roof_pool else ''))
    walk(plot,reach,4.485 if grade>=3 else 3.283,c=CREAM)
    lobby(b,grade,theme,j)
    for floor in range(1,levels):
        if (theme=='atrium' and floor==4) or (theme=='executive' and floor==3):skybar(b,floor)
        elif grade==5 and floor==levels-1:suite(b,grade,j)
        else:rooms(b,floor,mix,grade,theme)
    if roof_pool:spa(b,theme in ('springs','thermal'))
    if theme=='resort':
        # Two garden rooms on the open side of the pool court.
        for u in (-1,1):
            g=plot.shift(u*8.311,37.418)
            home=Shell(g,code+2+(u+1)//2,'tropic',12.935,11.316,1,elevation=.097,entry=1.346)
            home.build('bungalow','月沙花园水屋'+('东' if u<0 else '西'),extra='月沙五星度假酒店 独栋客房')
            walk(g.shift(1.346),6.782,w=2.725,surface=88,c=ASH)
            room(home.front,12.925,11.316,'grand',5,b.code,451+(u+1)//2,False)
            porch(home,1.991)
    if j in (4,8):f.pack(str(j))


def motorcourt(f):
    k,x,y,z=HAMLETS['灰脊驿站']
    p=Plot(f,k,(x,y,z))
    office=p.shift(-36.,0.,0.,pi*.5)
    b=Shell(office,2540,'row',15.,12.4,shop=True,inner=85).build('hotel','灰脊公路汽车旅馆',318,'车辆 · 住宿',
        extra='公路旅馆 机车 住宿 旅店 一车一门')
    from tradecraft import service_counter
    service_counter(b.front.shift(3.663,4.351),'hotel',2,b.code)
    reception(b,3.663,4.351,2)
    pieces(b.front,[('desk',3.194,8.65),('chair',3.412,7.63,2),('locker',6.695,7.886,1),('supply',-6.51,8.12,-1)])
    dispenser(b.front,-6.536,2.14,-pi*.5,v=3)
    showtable(b.front,'lounge',-3.481,4.631)
    walk(office,31.589,w=3.258)
    light(b.front,.0,5.68,3.017,'tube')
    for side in (-1.,1.):
        for index in range(4):
            num=101+index+int(side>0)*4
            x=-14.66-index*9.874
            node=p.shift(x,side*17.42,0.,pi if side<0 else .0)
            wing=Shell(node,2542+num-101,'brick' if not index else 'row',9.114,9.783,entry=1.346)
            wing.build('bungalow','灰脊汽车旅馆 '+str(num)+' 室',extra='公路客房')
            room(wing.front,9.114,9.783,'queen' if index%2==0 else 'twin',2,2540,num,False)
            walk(node.shift(1.346),8.978,w=1.999)
            a=Shape()
            a.block(106,GREY,0.,-11.176,-.139,9.875,11.638,.283)
            for j in (-1.,1.):
                a.block(-120,WHITE,-2.344+j*1.75,-11.92,.009,.113,6.59,.015)
            a.block(81,WHITE,-2.345,-15.182,.073,2.517,.2,.146)
            a.block(91,DENIM,0.,-1.73,2.861,9.83,3.639,.153)
            a.block(-123,CORAL,0,-3.554,2.871,9.76,.05,.049)
            for j in (-1.,1.):a.block(91,MIST,j*4.544,-3.334,1.296,.117,.128,2.987)
            node.put(a)
            node.parcel(0,-11.176,9.875,11.638,2)
    p.shot('motel',-8.538,2.724,1.92,208,-6,hour=17.21)
    f.pack('Motor')

def camping(f):
    k=18
    node=frontage(f,k,0,78.,15.127)
    b=Shell(node,1840,'timber',14.,11.).build('hotel','云杉谷林地营地',319,'木棚 · 营位',extra='火塘 露营 房车 住宿')
    walk(node,8.723)
    from tradecraft import service_counter
    service_counter(b.front.shift(3.218,3.523),'hotel',0,b.code)
    reception(b,3.218,3.523,0)
    make(b.front,'supply',5.783,7.818,pi*.5)
    divide(b.front,-.967,0.,-.967,11.,[(3.51,1.639)],leaf=1)
    washroom(b.front.shift(-4.,1.337),5.923,9.64)
    light(b.front,1.138,5.591,3.06,'lamp')
    camp=node.shift(0,33.22)
    fire=Shape()
    fire.drum(103,GREY,0,0,-.05,1.743,.081,19)
    for i in range(13):
        a=2*pi*i/13.
        fire.globe(103,tone(GREY,1+.17*sin(a*4)),(.847*cos(a),.847*sin(a),.073),.247,8,.64,3)
        fire.pole(86,NUT,(.521*cos(a),.521*sin(a),.093),(.082*cos(a),.082*sin(a),.927),.098,.067,n=8)
    camp.put(fire)
    camp.parcel(0,0,3.12,3.12)
    for i in range(6):
        a=i*2*pi/6.
        p=camp.shift(cos(a)*13.884,sin(a)*12.873,0.,a-pi*.5)
        tent=Shell(p,1841+i,'canvas',6.464,7.426,1,elevation=.174)
        tent.build('bungalow','云杉林营位 '+str(i+1),extra='帐篷 徒步 营地')
        room(tent.front,6.464,7.426,'cot',0,1840,101+i,False)
        walk(p,6.461,w=1.968,surface=88,c=ASH)
        make(camp,'bench',4.292*cos(a+.425),4.292*sin(a+.425),a+.425-pi*.5,k=10,var=4)
    camp.shot('camp',2.286,-8.176,.0,106,-5,hour=16.4)

def main(f):
    for j,row in enumerate(INNS):court_hotel(f,j,row)
    motorcourt(f)
    camping(f)
    f.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Stays'))

