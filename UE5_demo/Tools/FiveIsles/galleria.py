"""Tidecourt, four independently entered stores, a covered loop above the
avenue and a separate, public two-level market under the eastern square.
Facing the road is local -Y throughout. Service coordinates are on the floor.
"""
import sys
from math import radians
from retail import *
from houses import walk,shade
from routes import HAMLETS

# Floor label, two front-window exhibits, rear sales islands / service tables.
# Each wall bay uses its own orientation. Clear aisles join both bridges even
# at the top of a stair where people walk out in the opposite direction.
DEPARTMENTS=(
 ('拾光玩具百货','terra',(
  ('钟楼与礼物','clock','plush','plush','gift','games','gift'),
  ('木玩与拼搭城','bricks','railway','puzzle','bricks','office','games'),
  ('模型车与铁路','models','railway','railway','models','models','repair'),
  ('桌游与拼图','games','books','meal','puzzle','meal','games'),
  ('科学工坊','optic','lab','optic','lab','books','drawing'),
  ('旧玩具修理铺','models','plush','repair','railway','drawing','repair'))),
 ('潮线家具生活馆','modern',(
  ('小户型整屋','lounge','office','dine','lounge','kitchen','single'),
  ('厨卫与灯具','sink','tub','tub','range','office','sink'),
  ('客卧书房与庭院','queen','green','office','single','green','lounge'),
  ('软装定制','grand','drawing','books','lounge','drawing','grand'))),
 ('湾底大型超市','hall',(
  ('花市果园','green','fruit','fruit','bread','fruit','fish'),
  ('日用与冷鲜','milk','fish','milk','bread','flask','groceries'),
  ('仓储会员店','flask','gift','groceries','milk','gift','spirits'))),
 ('金汇综合百货','tower',(
  ('香氛与珠宝','jewel','watch','flask','jewel','watch','flask'),
  ('成衣与试衣间','garment','garment','garment','shoes','garment','uniform'),
  ('球场与运动装备','ball','shoes','uniform','ball','shoes','uniform'),
  ('数码与影像','camera','radio','laptop','optic','camera','laptop'),
  ('夜航食集','dine','bent','dine','chair','meal','range'),
  ('星幕展演厅','camera','clock','dine','lounge','green','green'))))

def windmill(a,x,y,z,r,colour,teeth):
    # Decorative brass toothed clock train mounted in an open display.
    a.pole(90,BRONZE,(x,y-.091,z),(x,y+.11,z),r*.22,n=14)
    for i in range(teeth):
        u=i*2*pi/teeth
        v=(i+1)*2*pi/teeth
        p=(x+r*cos(u),y,z+r*sin(u))
        q=(x+r*cos(v),y,z+r*sin(v))
        a.strut(90,colour,p,q,.095,.11)
        a.strut(90,colour,p,(x+1.12*r*cos(u),y,z+1.12*r*sin(u)),.076,.083)
        if i%4==0:a.strut(90,BRASS,(x,y,z),p,.067,.071)

def whale():
    # Axis at the tip of the nose, dark polished ribs with a pale belly.
    a=Shape()
    shapes=[(-2.48,.073,.05),(-2.32,.57,.03),(-1.78,.93,.03),(-1.16,1.,0.),(-.46,.902,-.03),
            (.15,.773,-.06),(.893,.556,.015),(1.591,.31,.16),(2.121,.164,.37),(2.289,.141,.393)]
    def ring(index,i):
        x,r,delta=shapes[index]
        return np.array([x,r*cos(i*pi/9),delta+.921*r*sin(i*pi/9)])
    for k in range(len(shapes)-1):
        for j in range(18):
            c=GLACIER if j<9 else ICE if j in (9,17) else CREAM
            p=ring(k,j)
            a.face(91 if j<9 else 121,tone(c,1.-.024*(k%2)),[p,ring(k,j+1),ring(k+1,j+1),ring(k+1,j)])
            if j%3==0:a.pole(-90,BRASS,p,ring(k+1,j),.019,n=6)
            if k in (2,5,7):a.pole(-90,BRONZE,p,ring(k,j+1),.031,n=7)
    a.face(91,TEAL,[ring(0,j) for j in reversed(range(18))])
    a.face(91,TEAL,[ring(-1,j) for j in range(18)])
    for s in (-1.,1.):
        a.globe(-90,BRASS,(-1.818,s*.892,.126),.143,12)
        a.globe(-91,BLACK,(-1.829,s*.955,.151),.091,10)
        a.globe(-123,WHITE,(-1.86,s*1.019,.182),.025,8)
        a.strut(91,TEAL,(-.49,s*.646,-.27),(.116,s*1.568,-.71),.514,.119)
        a.strut(90,GOLD,(.104,s*1.561,-.692),(.436,s*1.871,-.819),.27,.085)
        for j in range(9):
            a.pole(-90,BRASS,(-2.31+j*.067,s*(.543+j*.04),-.096),
                   (-2.27+j*.067,s*(.486+j*.04),-.301),.018,n=6)
    return a

def flukes():
    a=Shape()
    a.pole(91,GLACIER,(0,0,0),(.801,0,.167),.149,.12,12)
    for direction in (-1,1):
        points=[(.363,0.,.131),(.293,.615*direction,.173),(.33,1.302*direction,.376),
               (.896,.832*direction,.271),(1.079,.368*direction,.211),(.824,0.,.14)]
        for i in range(1,5):
            face=[points[0],points[i],points[i+1]]
            a.face(91,TEAL,face)
            a.face(91,GLACIER,face[::-1])
        for x,y in zip(points,points[1:]):a.pole(90,BRASS,x,y,.036,n=7)
    return a

def toy_clock(b):
    top=b.front.shift(0,11.2,8.614)
    a=whale()
    for xx in (-1.51,1.236):
        for yy in (-.36,.36):
            a.pole(-90,BRASS,(xx,yy,.046),(xx,yy,b.levels*RISE-8.779),.017,n=6)
    for z,r,x,j in [(1.502,.745,-1.046,28),(1.661,.64,.431,20),(2.532,.473,1.286,16)]:
        windmill(a,x,0.,z,r,BRASS if j==20 else BRONZE,j)
    top.put(a,dry=True,hard=False)
    b.node.b.put(flukes(),kind=20,flag=670,solid=False,exposure=0.)
    top.site(3169,'clockwork','潮声机械鲸',2.28,0,.39,heading=0.,extra='整点摆尾 玩具钟',floor=3)
    # Glass guard around the drum, below a suspended model in the lightwell.
    p=b.front.shift(0,11.2)
    foot=Shape()
    foot.drum(85,CREAM,0.,0.,.0,1.924,.157,32)
    foot.drum(90,BRASS,0.,0.,.129,1.715,.191,32)
    for t in np.linspace(0,2*pi,7,endpoint=False):
        x,y=1.285*cos(t),1.285*sin(t)
        foot.pole(90,BRASS,(x,y,.304),(x,y,3.449),.038,n=9)
        foot.globe(-97,swatch(round(t)),(x,y,.993+.162*cos(4*t)),.254,11,1.21)
        foot.globe(-97,swatch(round(t)+4),(x,y,1.362+.162*cos(4*t)),.164,9)
    foot.lathe(91,CORAL,(0,0,3.112),[(0,0),(1.886,.016),(2.111,.242),(1.494,.321),(.19,1.183),(.0,1.241)],28)
    foot.globe(-90,BRASS,(0.,0.,4.48),.188,12)
    p.put(foot,dry=True)
    p.shot('toys_mobiles',-.406,-5.873,0.,85,32,hour=14.11)
    b.floor(2).shot('toys_whale',-5.587,8.717,0.,23,7,hour=11.56)

def gallery(p,w,d,height,color):
    # A bridge's long axis is local +Y. Ends are open and meet a hinged
    # entrance on either side. Trusses stay outside the glazing.
    a=Shape();f=Shape()
    for frame,mat in ((a,85),(f,-85)):
        frame.block(mat,WHITE,0.,0.,-.123,w,d,.246)
        frame.block(91 if mat>0 else -91,color,0.,0.,height,w+.361,d,.195)
        for side in (-1.,1.):
            u=side*w*.5
            frame.block(111,GLAZE,u,0,height*.5,.042,d,height)
            frame.block(91,color,u,0,.188,.239,d,.376)
            frame.block(91,color,u,0,height-.143,.234,d,.216)
            frame.block(90,BRASS,u,0,1.062,.204,d,.068)
    n=round(d/2.514)
    for side in (-1.,1.):
        u=side*w*.5
        for j in range(n+1):
            y=-d*.5+j*d/n
            a.block(91,color,u,y,height*.5,.162,.101,height)
            if j<n:
                h=height-.249 if j%2==0 else .29
                a.strut(91,tone(color,.86),(u+.196*side,y,h),
                        (u+.196*side,y+d/n,height-h),.153,.186)
                a.block(-123,LAMP,u-.116*side,y+d/n*.5,height-.212,.046,d/n-.147,.019)
        for k in (1.383,1.427):
            a.block(-96,CREAM,u,0.,k,.049,d,.017)
    p.pair(a,f,dry=True)
    for x in (-1.,1.):
        for y in (-d*.292,d*.292):make(p,'planter',x*(w*.5-.764),y,0.,k=10)
    p.checkpath('arcade',[(0,-d*.5-1.034,0),(0,d*.5+1.034,0)])


def floor_inlay(p,b,k,color):
    # Marble bands, a fascia at eye level on the atrium side of the railing,
    # and a brass keel in the paving, split on both sides of the opening.
    a=Shape()
    for sign in (-1.,1.):
        for u,col,size in [(5.315,color,.163),(5.472,BRASS,.034),(12.39,color,.16)]:
            a.block(-85,col,u*sign,13.831,.004,size,26.832,.007)
        for x in (-12.12,-5.04,5.04,12.12):
            a.block(85 if k==0 else 91,CREAM,x,11.2+sign*3.71,1.549,.328,.421,3.09)
            for z in (.22,2.811):a.block(-90,BRASS,x,11.2+sign*3.71,z,.375,.456,.112)
        if k:
            a.block(-91,color,0.,11.2+2.724*sign,.545,7.647,.087,.34)
            a.block(-123,LAMP,0.,11.2+2.724*sign,.361,7.643,.093,.028)
    for y in (6.222,16.283,22.039):
        for x,w in [(0,23.887),(-14.,3.108),(14.,3.108)]:
            a.block(-90,BRASS,x,y,.004,w,.031,.007)
    p.put(a,k=13,dry=True)

def theater(p):
    q=p.shift(9.851,18.376)
    a=Shape()
    a.block(112,DARK,0,7.086,.211,9.28,3.442,.422)
    a.block(87,ASH,0,5.192,.112,7.166,.431,.224)
    a.block(112,PLUM,0,8.393,1.698,9.36,.207,2.69)
    a.block(91,DARK,0,8.092,1.816,6.854,.115,2.321)
    a.block(-123,tone(ICE,.43),0,8.022,1.811,6.703,.022,2.19)
    for s in (-1.,1.):
        for i in range(7):
            a.drum(-96,PLUM,(3.457+i*.197)*s,7.919+sin(i*2.18)*.09,.429,.131,2.621,9)
        a.block(91,RUBBER,4.352*s,5.884,.865,.46,.418,.856)
        for u in (.702,1.038):
            a.pole(91,GREY,(4.352*s,5.673,u),(4.352*s,5.648,u),.143,n=13)
    a.pole(91,BRONZE,(-1.58,6.26,.427),(-1.58,6.26,1.716),.027,n=7)
    a.pole(91,DARK,(-1.58,6.251,1.716),(-1.58,6.429,1.728),.046,n=8)
    q.put(a,k=13,dry=True)
    for j in range(4):
        for i in (-3,-2,-1,1,2,3):
            make(q,'dine',i*.908,.16+j*1.147,pi,var=6)
    q.test('cinema',0,3.88)
    q.shot('cinema',-.148,-1.24,0,89,4,hour=19.6)

def decorate(b,idc,k,row,slot):
    p=b.floor(k);code=b.code
    title,*wares=row
    theme=(CORAL,TEAL,MINT,NAVY)[idc]
    floor_inlay(p,b,k,theme)
    sign=slot
    p.sign(sign,title,str(k+1)+' 层',-2.359,20.571,2.445,4.04,.501,0.,bg=('894332','2f5953','477044','173551')[idc],fg='ffe6ba',indoor=True)
    p.sign(sign,title,str(k+1)+' 层',2.412,1.143,2.593,4.04,.501,pi,bg=('894332','2f5953','477044','173551')[idc],fg='ffe6ba',indoor=True)
    back=code==3163 and k==5
    for j,side in enumerate((-1.,1.)):
        cue=j+k+idc
        first=wares[j];second=wares[2+j];last=wares[4+j]
        # Display windows, island stands and peripheral stalls form three
        # different routes. Cross aisles at 6.25 m and 17.2 m stay vacant.
        for i,(x,y,cat) in enumerate(((8.618,2.942,first),(9.085,11.143,second),(8.942,21.63,last))):
            if cat=='kitchen':cat='range'
            if back and i==2 and side>0:continue
            angle=(0.,pi,-.5*pi*side,0.,0.,pi*.5*side)[(cue+i*2)%6]
            if i==0 and cat in ('plush','models','gift','fruit','green','games'):angle=0.
            if i==1 and (idc==2 or cat in ('bricks','models','milk','garment','gift','ball','flask')):
                for v in (-1,1):
                    rack(p,cat,side*x,y+v*1.411,pi if v>0 else 0,cue)
            else:showtable(p,cat,x*side,y,angle,cue)
            light(p,x*side,y,3.062,'tube' if idc==2 else 'lamp')
        # Dressing-room doors open away from the circulation aisle.
        if back and side>0:continue
        if idc==3 and k==1:
            wing=p.shift(9.622*side,24.573)
            divide(wing,-4.476,0.,4.476,0.,[(2.236,1.636),(6.716,1.636)],trim=NAVY,leaf=1)
            for x in (-4.476,0,4.476):divide(wing,x,0.,x,6.31,trim=NAVY)
            for u in (-2.236,2.236):
                pieces(wing,[('bench',u,5.031),('.mirror',u,5.993),('coat',u-1.617,3.452,-1)])
                wing.checkpath('fitting',[(u,-.81,0),(u,2.124,0)])
        else:
            if idc==2:
                for x in (5.652,9.252,12.852):
                    rack(p,'groceries' if k>0 else 'milk',side*x,26.627,0,cue)
                if side==1:
                    divide(p,2.749,24.323,15.902,24.323,[(4.593,1.639),(10.351,1.639)],glass=k!=2,trim=TEAL,leaf=1)
            elif idc==1:
                showtable(p,'green' if k==2 else 'lounge',side*10.932,27.63,pi*.5*side,cue)
                showtable(p,'drawing' if k==3 else 'chair',side*5.972,27.53,0.,cue)
            else:
                rack(p,'plush' if idc==0 and k==0 else 'games' if idc==0 else 'garment' if k==2 else 'gift',
                     side*11.453,29.779,0.,cue)
                make(p,'bench',side*7.399,28.981,0.,var=cue)
                make(p,'palm',side*4.821,29.126,0.,var=cue)
            light(p,side*7.01,26.912,3.064,'lamp')
        if k!=5 or idc!=3:
            for y in (10.185,13.083,20.426):
                cat=(['plush','bricks','models','games','optic','gift'][k] if idc==0 else
                     ['books','flask','gift','books'][k] if idc==1 else
                     ['fruit','milk','groceries'][k] if idc==2 else ['flask','garment','ball','camera','bread','gift'][k])
                rack(p,cat,14.79*side,y,.5*pi*side,cue)
        make(p,'palm',side*14.308,2.173,0.,var=cue)
        make(p,'planter',side*12.921,17.381,0.,var=cue)
    if back:theater(p)
    def cashier(x,y,v,n=0):
        from civic import station
        anchor=31100+idc*10+k if k else 3160+idc
        checkout(p,x,y,v=v,staff=False)
        station(p,anchor,title+' · '+('礼品柜台' if idc==0 and k==0 and n else '收银'),
                x,y-1.246,90.,('toys','furniture','grocer','fashion')[idc],n,alt=(x,y+1.071))
    if idc==0 and k==0:
        toy_clock(b)
        cashier(-3.586,3.092,1)
        cashier(3.599,3.518,2,1)
    elif idc==2 and k==0:
        for no,x in enumerate((-4.039,4.039)):cashier(x,3.326,4,no)
    elif idc==1 and k==0:cashier(3.553,3.323,0)
    elif k<=3:cashier(-3.446,3.446,3+k)
    elif idc==0 and k==5:cashier(-3.446,3.446,6)
    if k==0:dispenser(p,13.942,4.08,pi*.5,v=idc)
    for x in (-2.276,2.276):
        light(p,x,6.346,3.06,'lamp')
        light(p,x,18.586,3.06,'lamp')
    p.model(('guidepost',theme),lambda:plank(91,theme,.085,.099,2.316),-2.939,20.53,1.156,dry=True)
    p.model(('guidepost',theme),lambda:plank(91,theme,.085,.099,2.316),-1.781,20.53,1.156,dry=True)
    name='mall'+str(idc)+str(k)
    for side in (-1.,1.):
        p.checkpath(name+'aisle',[(0,1.526,0),(0,6.264,0),(side*6.038,6.264,0),
                                (side*6.038,17.103,0),(0,17.103,0),(0,19.55,0)])
    if k==2:
        p.checkpath(name+'bridge',[(0.,6.25,0.),(b.side_access*17.11,6.25,0.)])
    p.shot(name,-.165,1.866,0.,65 if k%2 else 121,-6,hour=13.8)
    p.shot(name+'detail',12.863 if k%2 else 4.537,6.352,0.,134 if k%2 else 54,-14,hour=15.4)
    if k:
        p.site(31100+idc*10+k,'retail',title,.0,18.24,0.,heading=-90,extra=DEPARTMENTS[idc][0]+' '+str(k+1)+'层',floor=k+1)

def roof(b,t):
    q=b.floor(b.levels)
    p=q.shift(0.,13.48)
    for side in (-1.,1.):
        for j in range(3):
            x=9.614*side;y=8.454*j
            q.model(('canvas',j),lambda:shade(j),x+.541*side,y+4.729,0.,k=10)
            for d in (-1.,1.):
                dining(q,x+2.224*d,y+4.577,var=t,seat='bent')
            q.model(('petal',side,t),lambda:plank(85,WHITE,3.694,.972,.526),6.12*side,y+1.093,.263,k=10)
            for u in (-1,0,1):make(q,'planter',6.12*side+u*1.227,y+1.094,.0,z=.475,k=10,var=t)
    if t==3:
        a=Shape()
        a.drum(81,CREAM,0,-6.54,0.,1.259,.264,20)
        a.drum(91,NAVY,0,-6.54,.263,.214,1.18,12)
        a.pole(91,CREAM,(.0,-7.239,1.183),(0.,-5.569,2.149),.172,.297,n=18)
        a.pole(91,BRONZE,(.0,-5.57,2.146),(0,-5.483,2.197),.31,n=18)
        a.pole(111,GLAZE,(0,-5.496,2.194),(0,-5.45,2.219),.282,n=18)
        p.put(a)
        p.site(3167,'terrace','观河天文花园',1.93,-6.5,0.,heading=180,extra='屋顶餐园 夜航食集',floor=7)
    p.test('roof.table',3.411,3.416)
    q.shot('garden'+str(t),-.2,20.193,0.,-50,-7,hour=17.12)


def basement(p):
    # Full platform across the trench, with two light wells and a separate
    # open stair. Its outer rim covers the banks of the 4 m ground mesh.
    # The feeder road sits outside the excavation.
    u=p.shift(28.,0.,.099)
    u.plans.record('basement',u.key,*u.p[:2],12.12,8.12,u.p[2]-2.*RISE-1.212)
    u.parcel(0.,0.,34.,20.41,1)
    q=u.shift(z=-2*RISE)
    shaft=q.shift(-6.25,.0)
    steps(shaft,2,surface=85,c=CREAM,metal=TEAL,top=True,qa='station')
    wall=Shape()
    wall.block(85,CREAM,0.,0.,-.141,23.88,15.81,.282)
    frame_deck(wall,85,WHITE,23.88,15.81,0.,0.,-6.25,.0,RISE,.199)
    for s in (-1.,1.):
        wall.block(121,CREAM,0.,s*7.853,RISE,23.952,.25,6.524)
        wall.block(89,TEAL,s*11.828,0.,RISE,.224,15.81,6.524)
        for level in (0,1):
            for z,h,c in ((.136,.264,MIST),(.318,.052,GOLD),(2.661,.061,BRASS),(2.744,.033,ICE)):
                wall.block(89,c,0.,s*7.677,level*RISE+z,23.81,.102,h)
    q.put(wall,dry=True)
    top=Shape()
    # Build the roof around the two daylight openings and stair,
    # using common partition coordinates to avoid T-shaped overlaps.
    holes=[(-8.35,-4.15,-3.4,3.4),(-1.22,1.22,-2.2,2.2),(6.13,8.57,-2.2,2.2)]
    for x0,x1,y0,y1 in holes[1:]:
        for s in (-1,1):
            x=x0 if s<0 else x1
            y=y0 if s<0 else y1
            top.block(121,TEAL,x,0.,.199,.158,y1-y0,.432)
            top.block(121,TEAL,(x0+x1)*.5,y,.199,x1-x0+.159,.158,.432)
            top.baluster(90,BRASS,(x,y0,0),(x,y1,0))
            top.baluster(90,BRASS,(x0,y,0),(x1,y,0))
        top.block(111,GLAZE,(x0+x1)*.5,0.,.364,x1-x0,y1-y0,.044)
        for j in (-1,0,1):
            top.block(91,TEAL,(x0+x1)*.5,1.123*j,.377,x1-x0,.053,.054)
    last=-17.067
    for lo,hi,y0,y1 in holes:
        top.block(85,WHITE,(last+lo)*.5,0.,-.117,lo-last,21.966,.234)
        for s in (-1,1):
            top.block(85,WHITE,(lo+hi)*.5,s*(10.983+y1)*.5,-.117,hi-lo,10.983-y1,.234)
        last=hi
    top.block(85,WHITE,(last+17.067)*.5,.0,-.117,17.067-last,21.966,.234)
    u.put(top)
    u.sign(354,'潮心湾地下商街','B1 · B2',-6.249,3.5,2.455,3.526,.44,0.)
    for s in (-1.,1.):
        u.model(('stationpost',),lambda:plank(91,NAVY,.14,.14,2.728),-6.249+s*1.896,3.497,1.363,k=10)
        for x in (-9.573,3.529,10.524):
            make(u,'palm',x,s*5.844,0.,var=2,k=10)
    for i in range(2):
        r=q.shift(z=RISE*i)
        for x in (-9.71,-2.014,3.722,9.62):
            for y in (-4.77,4.77):light(r,x,y,3.037,'tube')
        r.checkpath('undermall'+str(i),[(-6.25,-4.032,0),(-6.25,-5.212,0),(8.098,-5.212,0)])
        if i:
            r.site(3164,'retail','湾底生鲜与烘焙街',-4.113,-5.127,0.,heading=0.,extra='B1 超市 生鲜 花市 地下商街',floor=-1)
            for j,cat in enumerate(('bread','fruit','milk','fish','gift','flask')):
                rack(r,cat,(j%3)*4.122-.275,(j//3)*4.073-1.941,pi*(j//3),j)
            for j,cat in enumerate(('bread','fruit','fish','milk')):rack(r,cat,-1.119+3.243*j,6.61,0.,j)
            checkout(r,-2.437,.394,-pi*.5,2,False)
            from civic import station
            station(r,3164,'湾底烘焙柜台',-3.691,.394,0.,'bakery',alt=(-1.397,.394))
            for y in (1.36,5.29):make(r,'planter',-9.879,y)
            r.sign(355,'鲜果与烘焙','湾底超市',3.713,7.391,2.187,4.916,.59,0.,indoor=True)
            r.shot('market_below',-3.3,-5.566,0.,35,-4,hour=12.32)
        else:
            r.site(3165,'station','潮心湾换乘厅',-3.696,-5.058,0.,heading=0.,extra='B2 寄存 站厅 地下换乘',floor=-2)
            for j in range(9):make(r,'locker',-2.147+1.395*j,7.154,var=3)
            for j in range(4):
                make(r,'bench',-2.11+3.34*j,2.41,pi,var=4)
                make(r,'bench',-2.11+3.34*j,3.019,0.,var=4)
            for j in range(3):dispenser(r,10.941,-1.451+j*2.138,pi*.5,v=j)
            checkout(r,.189,-1.306,v=4)
            r.sign(356,'长汐客运','咨询 · 寄存',3.713,7.391,2.316,4.916,.59,0.,indoor=True)
            r.shot('interchange',-4.561,-5.914,0.,31,-3,hour=12.51)
        r.checkpath('connect'+str(i),[(-6.25,-2.716,0.),(-6.25,-4.354,0.)])
    u.shot('stationcourt',-6.25,-7.529,.0,88,-11,hour=13.112)

def sail(p):
    b=Shape()
    for s in (-1.,1.):
        for i in range(4):
            x=-37.788+i*5.617
            b.pole(91,WHITE,(x,5.715*s,0.),(x-1.019,5.715*s,5.84),.152,.084,n=12)
            b.drum(90,BRASS,x,5.715*s,.0,.316,.622,12,.276)
            b.strut(91,WHITE,(x-1.019,5.715*s,5.84),(x,.0,4.193),.131,.221)
            if i<3:
                v0=(x-1.019,5.715*s,5.84)
                v1=(x+.033,.0,4.221)
                v2=(x+4.59,5.715*s,5.84)
                v3=(x+5.654,.0,4.221)
                for tri in ([v0,v1,v2],[v1,v3,v2]):
                    b.face(96,CREAM if i%2 else GLACIER,tri)
                    b.face(96,WHITE if i%2 else ICE,tri[::-1])
        for i in range(3):
            make(p,'bench',-34.971+i*5.61,s*4.776,0 if s>0 else pi,var=1,k=10)
    b.block(89,TEAL,-29.514,0,.093,10.917,3.487,.26)
    b.block(85,WHITE,-29.514,0,.204,10.73,3.305,.14)
    b.block(-108,GLACIER,-29.514,0,.286,10.577,3.139,.033)
    for j in range(5):b.drum(90,BRASS,-33.32+j*1.874,0,.23,.211,.11,13)
    p.put(b)
    p.parcel(-29.514,0,11.012,3.741)
    p.site(3166,'plaza','风帆中央广场',-27.12,3.113,.0,heading=-45,extra='潮心湾 室外休息 步行街 水池')

def main(f):
    k,x,y,z=HAMLETS['潮心湾']
    root=Plot(f,k,(x,y,z))
    n=357
    for index,(sx,sy) in enumerate(((-1,-1),(-1,1),(1,1),(1,-1))):
        name,skin,sections=DEPARTMENTS[index]
        plot=root.shift(sx*14.,sy*27.,0.,-sx*pi*.5)
        b=Shell(plot,3160+index,skin,32.,31.,len(sections),elevation=.099,roof=index in (1,3),
                terrace=2,landing=2,side_access=sx*sy,balcony_y=6.25,shop=True,inner=85,
                mezzanine=() if index==2 else (0.,11.2,7.518,5.477))
        b.build('mall',name,330+index,'潮心湾',extra='商场 商圈 潮心湾 '+(' '.join(row[0] for row in sections)),
            hours=(7 if index==2 else 9,23))
        walk(plot,8.27,w=5.272,surface=85,c=WHITE)
        for floor,row in enumerate(sections):
            decorate(b,index,floor,row,n)
            n+=1
        if b.roof:roof(b,index)
        plot.shot('banner'+str(index),-8.14,-12.396,1.354,55,19)
    for sign in (-1.,1.):
        cross=root.shift(0.,sign*27.,.099+2*RISE,pi*.5)
        gallery(cross,4.391,28.,2.881,TEAL if sign>0 else NAVY)
        cross.shot('skywalk'+str(int(sign+1)),.0,-11.526,.0,86,-1)
        gallery(root.shift(sign*20.25,.0,.099+2*RISE),4.214,22.,2.881,CORAL if sign>0 else BRONZE)
    basement(root)
    sail(root)
    root.shot('multistore',-61.5,46.171,29.1,-35,-21,hour=15.106)
    root.shot('upperwalk',2.,52.311,0.,-75,16,hour=16.107)
    f.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Tidecourt'))

