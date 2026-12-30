"""Two neighbourhoods between the west ridge and the old centre.

The sculpture square has three-bay arcades on one side, restaurants
opposite and a fountain at the bend. Across the hill, the belfry faces
a walled garden and a line of small printing and instrument workshops.
"""
from stonework import *
import steeple

# The passage behind the last five workshops doubles as a driveway.
# Their shutters, blade signs and hoods stay above the delivery van.
TRADE=(
 ('赤陶工场','赤 陶 工 场','TERRACOTTA  •  工作室','pot',1,'Porcelain'),
 ('矾石刻印社','矾 石 刻 印','修 印    /    订 制','tools',8,'Workshop'),
 ('青金画材社','青 金 画 材','ART   SUPPLIES','post',2,'Counting'),
 ('和风织毯','和 风 织 毯','手工织物    08:00 – 17:00','linen',6,'Rustle'),
 ('藤蔓花艺','藤 蔓 花 艺','花束   /   枝材','florist',10,'Rustle'),
 ('露台意菜馆','露 台 意 菜','TRATTORIA    DAL  1958','bar',0,'Trays'),
 ('拱门冰室','拱 门 冰 室','果 汁   ·   冰 饮','fruit',11,'Trays'),
 ('无花果面包房','无 花 果','BREAD    /    PASTRY','bread',6,'Trays'),
 ('小酒窖','小 酒 窖','WINE   BAR   •   16:00 – 24:00','bar',10,'Trays'),
 ('泉庭食材行','泉 庭 食 材','OIL  &  VINEGAR    /    SPICES','grocery',9,'Grocer'),
 ('听钟茶院','听 钟 茶 院','西 岭 春 茶   /   TEA','tea',1,'Porcelain'),
 ('铜叶钟表行','铜 叶 钟 表','WATCHES      SALES  &  REPAIR','repair',8,'Workshop'),
 ('一页手工纸','一 页 纸 坊','PAPER    +    PRINT','linen',3,'Rustle'),
 ('重印书局','重 印 书 局','装 订    •    旧 书','book',10,'Counting'),
 ('钟楼香草铺','钟 楼 香 草','山 谷    /    HERBS','honey',9,'Rustle'),
 ('圣桥布店','圣 桥 布 店','FINE  CLOTH   &   TAILORS','sewing',7,'Counting'),
 ('高地咖啡室','高 地 咖 啡','单 品    /    烘 焙','roast',3,'Trays'),
 ('石榴书店','石 榴 书 店','BOOKS   &   PERIODICALS','book',0,'Rustle'),
 ('秋日玻璃坊','秋 日 玻 璃','GLASS   ATELIER     /    教 室','pot',11,'Porcelain'),
 ('风箱琴维修行','风 箱 维 修','调 律    ·    乐 器 维 修','tools',5,'Workshop'))

def trader(q,j,k):
    name,title,caption,goods,hue,noise=TRADE[j]
    s=q[k]
    q.call(k,name)
    assert q.remove(k) in (1,2)
    gallery=j<5
    drive=j>=15
    if not drive:
        d=4.094 if gallery else 3.273
        yards.jointed(s,.0,-d*.5,14.16,d,52,LIME if gallery else STONE,.038,.937)
        yards.surface(s,.0,-d-.216,14.141,.444,7,STONE,.008)
        for end in (-1,1):
            if j%5==(0 if end==1 else 4):continue
            yards.surface(s,end*7.287,-d*.5,.542,d,52,SHELL,.031)
    if gallery:loggia(s,j,hue,title,caption,int(j>2))
    else:
        style=(3,0,2,5,4,4,1,0,3,2,2,5,1,0,4)[j-5]
        depth=(1.37 if drive else 2.142)+.082*(j%4)
        facade(s,11.962-.601*(j%3),style,hue,k,2.911 if not drive else 3.119,depth)
        shopboard(s,hue,title,style,caption,depth,k,(-1,0,1,0)[j%4],4.983)
    woodwork(s,12.546,hue,k,not gallery)
    windows(s,j+5,2)
    hours=(16,24) if j==8 else ((7,18),(9,18),(8,20),(9,19))[j%4]
    if not drive:
        hand=-1 if j%2 else 1
        x=4.463*hand
        shopwares.show(s.sub(x,-1.996,.048),goods,j)
        spot(s,x-.139,-.864,-84.,-1,.049,hours,TALK if j%4 else 0)
        if j%2==0:spot(s,x+.167,-2.923,91.,-1,.049,(max(10,hours[0]),hours[1]))
        if j in (0,2,6,7,9,10,12,13):
            other={0:'pot',2:'book',6:'tea',7:'roast',9:'fruit',10:'honey',12:'chart',13:'post'}[j]
            shopwares.show(s.sub(-x,-1.826,.048),other,1+j)
        if j in (1,4,5,8,11,14):
            curbgarden.bed(s.sub(-x,-1.988,.047),3.328,1.451,223*j,.38,0,j%4)
    if j in (1,3,6,8,10,12,14):
        walk(s,-5.481,-5.23,6.164,-5.449,-.044,-1,hours)
    gap=(6.6,16.9) if noise in ('Counting','Porcelain','Workshop') else (.0,.0)
    sound(s,noise,-2.147,-1.147,1.318,12.721,.174,2.7,hours=hours,gap=gap,pitch=.949+.047*(k%5))
    headlands.landing(s.sub(.74,.0,.0,pi*.5),'court%d'%k,-5.613,1.926)
    q.p.stats['court_shops']+=1

@lru_cache(maxsize=3)
def barrel(hue):
    g,b=Mesh(),Mesh()
    col=(WOOD,OAK,TUFA)[hue]
    tube(g,4,col,(.0,.0,-.013),(.0,.0,.211),.311,14,.36)
    tube(g,4,col,(.0,.0,.206),(.0,.0,.712),.361,14)
    tube(g,4,col,(.0,.0,.707),(.0,.0,.927),.36,14,.311)
    tube(b,4,tint(col,1.375),(.0,.0,.927),(.0,.0,.94),.311,14)
    for z in (.091,.291,.619,.831):
        r=.377 if .2<z<.72 else .352
        tube(b,68,INK,(.0,.0,z-.022),(.0,.0,z+.022),r,14)
    for j in range(14):
        a=j*pi/7
        x,y=cos(a)*.353,sin(a)*.353
        b.beam(68,PITCH,(x,y,.179),(x,y,.753),.016,.021)
    return g,b

def crates(s):
    for j,(x,y,z) in enumerate(((1.581,.0,.0),(.662,.291,.0),(-.131,.266,.0),
                                 (-.809,.638,.0),(-1.638,.417,.0),(-1.217,.161,.932))):
        t=s.sub(x,y,z,j*.433)
        g,d=barrel(j%3)
        t.put(g,10,True);t.put(d,1)
        footprint(t,.0,.0,.736,.736,0)
    sound(s,'Timber',-.31,.0,.442,12.112,.143,1.711,(7,18),(16.,29.),1.192)

def planters(s,k):
    # Keep the left side of the gate clear for the original vehicle
    # path up to the resident garage. Neither square is a through road.
    if k==155:
        for i,y in enumerate((9.731,20.491,31.869)):
            t=s.sub(-14.537,y,-.046,pi*.5)
            curbgarden.bed(t,7.837,1.867,416+i,.366,0,1)
            if i!=1:publicworks.bench(t.sub(.0,-1.616),i,1)
            if i==1:crates(t.sub(.0,-1.964))
        for i in range(3):
            t=s.sub(14.647,5.991+11.561*i,-.05,pi*.5)
            curbgarden.bed(t,6.237,1.834,914+i,.446,0,2)
            publicworks.bench(t.sub(1.279,1.661,.0,pi),i,int(i==2))
        for i in range(2):
            for j in range(2):
                t=s.sub(-14.426+i*4.251,-10.291+j*4.213,-.049,.071*i-.16*j)
                yards.patio(t,i*2+j,(i+j*2)%4)
        curbgarden.bed(s.sub(23.481,-28.77,-.031,pi*.5),10.238,3.181,1671,.413,2,1)
        curbgarden.shade(s.sub(29.317,-28.62,-.019,pi*.5),3,3)
        publicworks.bench(s.sub(28.433,-26.364,-.016,pi*.5),2,2)
        publicworks.bench(s.sub(28.433,-30.743,-.016,pi*.5),2,1)
        for j in (1,2,3):
            walk(s,17.341+(j-1)*.631,-6.882,17.416+(j-1)*.631,-17.155,-.036,-1,(7+j,19))
        # The old fountain stands 16 m from the nave and 9 m east of
        # its axis. It stays visible from the parking exit on either side.
        sound(s,'Spray',8.999,-15.978,1.79,43.,.391,7.97,pitch=.827)
        sound(s,'Trays',-12.72,-9.469,1.429,23.171,.226,4.36,(9,22),pitch=.916)
    else:
        # The north aisle leads to the workshops' rear loading alley.
        for i in range(3):
            x=14.497
            t=s.sub(x,7.68+11.621*i,-.049,pi*.5)
            curbgarden.bed(t,6.868,1.817,777+i,.41,0,3)
            if i==2:crates(t.sub(1.71,-1.847))
            elif i==0:publicworks.bench(t.sub(.0,-1.644),i,1)
        for i,side in enumerate((-1,1)):
            for j in range(2):
                alley=side==1 and j==1
                t=s.sub(14.848 if alley else 8.739+10.714*j,-17.312+side*5.006,-.031)
                curbgarden.bed(t,3.317 if alley else 7.831,2.663,1421+j*5+i,.388,int(i==0),2)
                if not j:
                    publicworks.bench(t.sub(-1.801,-side*2.112,.0,pi if side<0 else .0),i+1,i)
        curbgarden.shade(s.sub(15.126,-26.597,-.048),5,1)
        curbgarden.drink(s.sub(15.034,-29.848,-.033))
        for i in range(3):
            curbgarden.bed(s.sub(6.283+i*8.754,-33.281,-.041),7.841,3.727,i+556,.48,1,1)
        walk(s,8.684,-26.754,23.798,-26.786,-.037,-1,(6,20))
        for j in (1,2):spot(s,12.112+.97*j,-16.895,191.*(j-1),-1,-.026,(7,20),TALK)
        sound(s,'Basin',15.23,-29.78,.952,21.66,.216,3.221,hours=(7,19),gap=(12.,29.),pitch=1.164)
        sound(s,'Rustle',16.59,-28.474,2.13,32.11,.263,7.166,pitch=.931)
    sound(s,'Courtyard',.0,-6.612,2.345,24.36,.19,4.558,hours=(8,19),pitch=.852 if k==166 else 1.073)

def promenade(s,k):
    # Flush walking surface across each old raised return. The two
    # gallery aisles still share the historic delivery cut-through.
    if k==155:
        for x,y,w,d in ((-17.639,4.276,2.583,10.094),(-17.748,17.021,2.313,7.497),
                        (17.711,-10.886,2.133,3.926),(17.711,27.447,2.371,11.918),
                        (12.478,-10.442,3.352,2.003),(-6.837,-7.712,2.313,3.018),
                        (25.929,-23.184,1.624,4.191),
                        (29.677,-28.382,2.119,14.913),(17.754,-17.311,2.064,4.797)):
            yards.jointed(s,x,y,w,d,52,SHELL,.071,.641)
    else:
        yards.jointed(s,.0,-9.737,3.374,4.357,52,STONE,.069,.737)
        yards.jointed(s,28.346,-26.944,4.881,4.326,52,TUFA,.068,.764)
        yards.jointed(s,17.694,-9.231,2.223,3.725,52,TUFA,.071,.789)
        yards.jointed(s,15.317,-5.579,2.149,3.468,52,LIME,.069,.634)
    # Leave space under the planted bases of the two tower wings.
    for sign in (-1,1):
        t=s.sub(sign*4.73,-1.113,-.033)
        curbgarden.bed(t,2.977,1.343,k*6+sign,.312,0,int(k==155))
    for x in (-17.749,17.711):
        measured_path(s,'guild_court%d_%s'%(k,'west' if x<0 else 'east'),
            [(x,-12.34,-.016),(x,35.847,.0)],True)
    measured_path(s,'guild_court%d_axis'%k,[(.0,-31.036,.018),(.0,-5.416,.018),(.0,-1.276,.018)],True)
    if k==166:
        measured_path(s,'guild_bell_garden',[(1.91,-26.51,.0),(14.102,-26.604,.0),
            (23.53,-26.591,.0),(31.49,-26.358,.0)],True)
        measured_path(s,'guild_bell_walk',[(7.257,-17.159,.0),(19.58,-17.217,.0),
            (21.468,-19.96,.0),(25.412,-20.094,.0)],True)
    else:
        measured_path(s,'guild_terrace',[(18.274,-4.067,.0),(18.312,-19.747,.0),
            (23.866,-21.243,.0),(29.661,-21.39,.0),(29.661,-34.918,.046)],True)

def refurbish(p):
    q=fronts(p)
    for j in range(20):trader(q,j,156+j+(j>=10))
    for k in (155,166):
        if k==166:q.remove(k)
        s=q[k]
        steeple.mantle(s,k)
        steeple.rose(s,k)
        planters(s,k)
        promenade(s,k)
    q.write()
