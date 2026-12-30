"""Crescent Road market on the west headland.

Numbered doors are 49 m from the centre of the historic fountain. Each
of the four arcs has its own trade; carts, balconies, lanterns and stands
are independent of the domestic furniture inside the former tenements.
"""
from shopjoinery import *
from visitors import spot,walk,TALK,CHAT,SEATED
import curbgarden,yards,shopwares
from region import Local
from math import sin,cos,pi

# Ground-floor trade, counter types, hood profile, enamel, nearby sound
SHOPS=(
 ('望海阁鱼馆','望 海 阁','渔 港 鲜 味    /    11:00 – 21:00','fish','tea',1,2,'Trays'),
 ('阿禾烘焙坊','阿 禾 烘 焙','BAKERY    /   每日两炉','bread','honey',2,3,'Trays'),
 ('山径果蔬铺','山 径 果 蔬','榕河农事社   /   直送','fruit','fruit',0,9,'Grocer'),
 ('七号手冲咖啡','七 号 手 冲','COFFEE    ·    ROASTERY','roast','bar',5,0,'Counting'),
 ('迟日花房','迟 日 花 房','鲜 花   /   花 器','pot','florist',3,4,'Rustle'),
 ('西岭裁缝铺','西 岭 裁 缝 铺','制 衣     ·     修 补','sewing','linen',4,1,'Counting'),
 ('月窑陶艺社','月 窑','陶 艺 工 坊   /   POTTERY','pot','pot',5,6,'Porcelain'),
 ('青灯旧书','青 灯 旧 书','OLD  BOOKS   /   收书 · 寄售','book','post',2,7,'Counting'),
 ('海邮明信片','海 邮','邮票  /  信笺  /  风景明信片','post','chart',1,10,'Counting'),
 ('引水人海图社','引 水 人','CHARTS    &    FIELD  GUIDES','chart','book',3,11,'Rustle'),
 ('汀口钓具行','汀 口 钓 具','海 钓   /   线 轮 维 修','reel','repair',4,5,'Workshop'),
 ('双桅五金行','双 桅 五 金 行','TOOLS   /   SHIP CHANDLER','tools','reel',0,6,'Workshop'),
 ('山谷蜂房','山 谷 蜂 房','南 岬 山 蜜     /     HONEY','honey','grocery',2,9,'Grocer'),
 ('栗枝茶庄','栗 枝 茶 庄','春 茶     ·     茶 器','tea','pot',5,1,'Porcelain'),
 ('晚潮小酒馆','晚 潮','BISTRO   /    16:00 – 24:00','bar','bar',3,10,'Trays'),
 ('渡口食杂店','渡 口 食 杂 店','GROCERY    /    07:00 – 21:00','grocery','fruit',0,7,'Grocer'))

def frontage(q,k):
    i=k-117
    name,title,sub,left,right,style,hue,acoustic=SHOPS[i]
    q.call(k,name)
    assert q.remove(k)==2
    s=q[k]
    w=(11.967,12.361,10.811,11.584)[i%4]
    depth=(2.177,2.207,1.947,2.371)[(3*i+i//4)%4]
    if style==2:w=11.274
    facade(s,w,style,hue,k,2.896,depth)
    woodwork(s,12.439,hue,k)
    windows(s,i,2)
    shopboard(s,hue,title,style,sub,depth,k,(1,-1,0,1)[i%4])
    hours=(16,24) if i==14 else ((6,18),(8,21),(7,20),(9,22))[i%4]
    # The original hinges and sills are level with the finished interior.
    # Lay raised, cut stone against the older shop aprons and stop short
    # of the service drive. Taper the last two bands to the old cobbles.
    yards.jointed(s,.0,-1.661,13.368,2.692,52,(SHELL,STONE,IVORY,TIN)[i%4],.054,.847)
    yards.surface(s,.0,-3.227,13.397,.477,7,STONE,.023)
    yards.surface(s,.0,-3.614,13.367,.317,52,SHELL,-.012)
    for side,kind in ((-1,left),(1,right)):
        # Leave a 1 m niche for a stallholder between the window and
        # the rear of the case, with customers on the outer pavement.
        x=side*4.297
        shopwares.show(s.sub(x,-1.953,.067),kind,k+2*side)
        if side==(1 if i%2 else -1):
            spot(s,x+.209,-.854,-92.+3.*side,(3,18,4,19,20,17,16,0)[i%8],.066,hours,TALK)
            if i%4!=0:spot(s,x-.326,-2.959,83.,-1,.064,(max(9,hours[0]),hours[1]))
        elif i%3==1:spot(s,x+.173,-3.219,110.,-1,.042,(max(11,hours[0]),hours[1]))
    if i%3!=2:
        walk(s,-5.571,-4.742,5.647,-4.634,-.042,-1,hours)
    gap=(8.,17.) if acoustic in ('Porcelain','Workshop','Counting') else (.0,.0)
    sound(s,acoustic,3.421,-1.341,1.127,13.51,.194,2.6,hours=hours,gap=gap,pitch=.891+.047*(i%5))
    headlands.landing(s.sub(.74,.0,.0,pi*.5),'crescent%d'%k,-5.31,1.958)
    q.p.stats['crescent_shops']+=1


@lru_cache(maxsize=2)
def mosaic(version):
    # Five-sided blocks around the brass compass. Texture coordinates are
    # derived from the actual curved paving, not stretched across a disc.
    g,d=Mesh(),Mesh()
    def pt(rad,j,z=.021):
        a=j*pi/64.
        return (rad*cos(a),rad*sin(a),z)
    for i in range(16):
        for a,b,c in ((8.039,8.524,STONE),(8.534,8.622,BRONZE),
                    (8.641,9.449,IVORY),(9.449,12.951,SHELL),
                    (12.954,13.079,MARINE),(13.087,13.846,IVORY),(13.86,14.088,TIN)):
            g.face(52 if c not in (BRONZE,MARINE) else 68,tint(c,.864+.139*cos(i*.997+a+version)),
                [pt(a,i+.009),pt(b,i+.011),pt(b,i+.986),pt(a,i+.988)],normal=(0.,0.,1.))
        a=pt(8.752,i,.027);b=pt(9.361,i+.5,.027);c=pt(8.752,i+1,.027)
        d.face(22,MARINE if i%2 else CARMINE,[a,b,c],normal=(0.,0.,1.))
    for j in range(2):
        i=j*8
        a=pt(9.6,i+1,.032);u=pt(9.58,i+4,.032)
        b=pt(12.797-.97*j,i+4,.032);c=pt(9.6,i+7,.032)
        g.face(22,CARMINE if not version else VINE,[a,b,u],normal=(.0,.0,1.))
        g.face(22,MARINE,[u,b,c],normal=(.0,.0,1.))
    return g,d

def compass(s):
    for k in range(8):
        t=s.sub(.0,.0,.0,(k-.25)*pi/4)
        g,d=mosaic(k%2)
        t.put(g,11);t.put(d,1)
        q=s.sub(.0,.0,.0,k*pi/4+.13).sub(.0,16.167,.0)
        if k in (0,7):continue
        if k%2:
            publicworks.bench(q.sub(-1.356,.0),k,1 if k==1 else 0)
            publicworks.bench(q.sub(1.332,.0),k+1,(k//2)%2)
        else:
            curbgarden.bed(q,6.681,1.978,251+k,.466,0,k//2)
        if k==3 or k==7:
            spot(q,.741,-1.474,-60.,-1,.024,(11,20))
            spot(q,1.301,-2.482,124.,-1,.021,(10,19),TALK)
    sound(s,'Spray',.0,.0,1.67,34.61,.519,7.3,pitch=.719)
    sound(s,'Courtyard',.0,-13.,1.74,28.51,.246,4.1,hours=(8,20),pitch=1.153)
    rows=[(11.291*cos(i*pi/20),11.291*sin(i*pi/20),.042) for i in range(41)]
    measured_path(s,'guild_compass',rows,True)

@lru_cache(maxsize=2)
def lamps(k):
    g,d=Mesh(),Mesh()
    def cord(t):
        return np.array([(t-.5)*12.861,.17*sin(pi*t),5.882-1.104*4.*t*(1.-t)])
    for j in range(20):
        a=cord(j*.05);b=cord((j+1)*.05)
        g.beam(68,INK,a,b,.037,.037)
        if j in (0,19):continue
        u=cord((j+.5)*.05)
        if j%3==0:
            for direction in (-1.,1.):
                edge=[a,b,u+(.116,.017,-.583-.081*cos(j*2.317))]
                g.face(78,(MARINE,IVORY,GOLD,VINE,CARMINE)[(k+j)%5],edge,normal=(.0,direction,.0))
        else:
            tube(d,68,PITCH,u,u-(.0,.0,.176),.026,7)
            tube(g,67,BULB,u-(.0,.0,.139),u-(.0,.0,.237),.052,8,.089)
            tube(g,67,BULB,u-(.0,.0,.237),u-(.0,.0,.321),.089,8,.029)
    return g,d

def garland(s,i):
    # The pole on the clockwise edge serves two shop bays. Each group
    # terminates at a gateway instead of crossing a vehicle opening.
    t=s.sub(.0,-8.397,-.058)
    g,d=lamps(i%2)
    t.put(g,11);t.put(d,1)
    for j in (-1,1):
        if j==-1 and i%4 and i!=11:continue
        q=t.sub(6.431*j,.0)
        g,b=Mesh(),Mesh()
        tube(g,0,STONE,(.0,.0,-.061),(.0,.0,.412),.357,8,.291)
        tube(g,68,INK,(.0,.0,.367),(.0,.0,6.039),.094,9,.047)
        for h in (.486,.658,3.077,5.679,5.927):
            tube(b,68,BRONZE,(.0,.0,h),(.0,.0,h+.057),.114,8)
        tube(b,67,BULB,(.0,.0,6.018),(.0,.0,6.238),.107,8)
        q.put(g,10,True);q.put(b,1)
        footprint(q,.0,.0,.916,.916,0)


@lru_cache(maxsize=6)
def stall(hue):
    # Handcart, two rubber-shod spoked wheels, parking leg, brass handle
    # and a split canopy. Park with the customer side facing outward.
    a,b,d=Mesh(),Mesh(),Mesh()
    c=SHADES[hue][1]
    for x in (-1.454,1.454):
        for y in (-.512,.512):
            box(a,4,WOOD,x,y,1.612,.083,.091,2.512)
            box(b,68,BRONZE,x,y,1.091,.091,.113,.143)
        b.beam(4,INK,(x,-1.026,2.243),(x,.0,2.741),.081,.092,(1.,.0,.0))
        b.beam(4,INK,(x,.0,2.741),(x,1.031,2.241),.081,.089,(1.,.0,.0))
    box(a,6,OAK,.0,.0,.449,3.186,1.189,.117)
    box(b,4,WOOD,.0,.0,.364,3.016,.981,.111)
    for y in (-.446,.446):
        box(b,68,INK,1.336,y,.193,.083,.083,.388)
        tube(b,68,BRONZE,(1.324,y,.781),(2.054,y,.786),.039,8)
        y*=1.714
        hub=np.array([-.873,y,.423])
        for j in range(14):
            def pt(theta):
                a=theta*pi/7
                return hub+(.387*cos(a),.0,.387*sin(a))
            a0,a1=pt(j),pt(j+1)
            b.beam(68,PITCH,a0,a1,.083,.076)
            d.beam(68,BRONZE,hub,a0,.031,.029)
        tube(a,68,BRONZE,hub-(.0,.087,.0),hub+(.0,.087,.0),.091,8)
    tube(b,68,INK,(-.873,-.741,.423),(-.873,.741,.423),.062,9)
    for j in range(12):
        x=.298*(j-5.5)
        col=c if j%4<3 else IVORY
        for side in (-1,1):
            a.beam(78,col,(x,.0,2.804),(x,side*1.12,2.317),.297,.049,(1.,.0,.0))
            box(b,78,col,x,side*1.115,2.223,.296,.046,.219)
            box(d,78,IVORY,x,side*1.115,2.166,.296,.055,.023)
    return a,b,d

def pitch(s,i,hue,kind):
    a,b,d=stall(hue)
    s.put(a,10,True);s.put(b,1);s.put(d,3)
    shopwares.show(s.sub(.0,.0,.12),kind,911+i)
    footprint(s,.0,.0,3.722,1.924,0)
    spot(s,.54,1.202,-111.,-1,.011,(8,18),TALK)
    spot(s,-.201,-1.297,83.,-1,.027,(10,18))
    s.scene.stats['market_carts']+=1

def promenade(q):
    s=Local(q.p,(-621.,2638.,8.412),.0)
    compass(s)
    for i in range(16):
        t=q[i+117]
        # The old southern vehicle court serves ten residents' bays.
        # Keep the swept turning area and a full bay depth clear of
        # furniture, including deliveries approaching from behind.
        if 6<=i<=10:continue
        garland(t,i)
        if i in (0,3,14,13):
            for side in (-1,1):
                yards.patio(t.sub(2.796*side,-11.559,-.049,(i%5)*.227),i%4,(i+side)%4)
                if i==3 or (i==13 and side==1):
                    yards.patio(t.sub(2.64*side,-8.172,-.049,(i%3)*.581),1,(i+side+1)%4)
        elif i in (1,2,4,11,12,15):
            hue,goods={1:(6,'bread'),2:(2,'fruit'),4:(4,'florist'),11:(5,'tools'),
                       12:(0,'honey'),15:(7,'grocery')}[i]
            pitch(t.sub((1.964 if i%2 else -2.362),-11.796,-.054,pi-.123*i%1.),i,hue,goods)
            x=3.273*(-1 if i%2 else 1)
            curbgarden.bed(t.sub(x,-12.012,-.054),4.232,2.117,i+731,.372,1 if i%3 else 0,i%4)
            publicworks.bench(t.sub(x,-10.483,-.052,pi),i,1 if i%2 else 0)
        else:
            curbgarden.bed(t.sub(.0,-11.514,-.054),9.536,2.383,i+617,.462,2,i%4)
            for x in (-3.,3.):publicworks.bench(t.sub(x,-9.718,-.053,pi),0,int(x>0))
        if i%2:walk(t,-5.615,-6.379,5.632,-6.183,-.042,-1,(8,22))
        if i in (1,5,12,15):
            sound(t,'Market',.0,-11.736,1.39,25.13,.224,5.3,hours=(7,18),pitch=.916+.012*i)
    # Flower beds and seats on the fountain side of the existing row of
    # lanterns. Leave the four radial passages and the car entrance open.
    for i in (0,1,2,3,4,5,11,12,13,14,15):
        t=q[117+i]
        if i in (1,5,12,14):
            for j in (-1,1):
                publicworks.bench(t.sub(j*1.64,-22.671,-.052,pi),1,int(j==1))
        else:
            curbgarden.bed(t.sub(.0,-21.874,-.054,pi),6.231,2.147,i*11,.387,0,2)
            if i%3==0:
                publicworks.bench(t.sub(.0,-20.201,-.053,pi),1,1)
    # The service road at the pottery has two bevelled kerb returns at
    # the same level. Bridge their sharp corner with an inset crossing.
    t=q[123]
    yards.jointed(t,-5.836,-5.671,3.184,3.937,52,STONE,.068,.739)
    for side in (-1,1):
        yards.surface(t,-5.836+side*1.921,-5.671,.671,3.912,7,SHELL,.027)
    measured_path(t,'guild_pottery_crossing',[(-9.173,-5.618,.009),
        (-5.894,-5.483,.07),(-3.023,-5.357,.0)],True)
    # The older diagonal through the forecourt crosses the rounded
    # shoulder twice. Lay two level returns to the walk above the gutter.
    for y in (-12.53,-20.55):
        yards.jointed(s,9.538,y,2.712,2.938,52,STONE,.129,.678)
    # The classic layout has a second pair of bevels across the south
    # arcade. Span both lips with one continuous stone landing.
    yards.jointed(s,-2.086,43.853,4.68,2.52,52,STONE,.147,.78)
    # Sample the complete walking circle at the inner edge of the shops.
    # The inspection line stays outside the original car parking stops.
    pts=[(43.918*cos(i*pi/68.),43.918*sin(i*pi/68.),.042)for i in range(137)]
    measured_path(s,'guild_arcades',pts,True)
    for i in (0,2,3):
        q0=s.sub(.0,.0,.0,pi*.5*i-.04)
        measured_path(q0,'guild_bow'+str(i),[(.0,49.29,.018),(.0,34.66,.019),
                      (2.569,32.991,.018),(1.194,27.279,.024)],True)

def square(p):
    q=fronts(p)
    for k in range(117,133):frontage(q,k)
    promenade(q)
    q.write()
