"""Small walk-in shops, working yards and lodgings for the gaps in town.

The front door is the origin. Depth is positive, the kerb lies to -Y. A
house sits on its own bench and its path follows the grade of its own lane.
"""
from citywork import *
from region import crc,smooth
import visitors,shopfit,aerials
from harbour import airbox
from math import degrees
from collections import Counter

W=9.4
D=8.84
# Name, fascia lettering and fit-out. Each type has a different window
# spacing, sill, awning or veranda. A group uses a common local palette.
USES=[
 ('丰穗粮油','PANTRY','mart'),('海角便利','DAILY','mart'),('诚记百货','GENERAL STORE','mart'),
 ('南岸旧书','SECONDHAND BOOKS','book'),('街角书房','BOOKS','book'),('邮政便民点','POST OFFICE','lobby'),
 ('巷里早餐','BREAKFAST','diner'),('二十四巷茶座','TEA ROOM','diner'),('渔火咖啡','COFFEE','diner'),
 ('百川小吃','NOODLES','diner'),('林间花屋','FLOWERS','florist'),('晴日苗圃','NURSERY','florist'),
 ('青石客栈','GUEST HOUSE','guest'),('自由行旅舍','ROOMS','guest'),('归巷民宿','INN','guest'),
 ('速达修车行','TYRE SERVICE','workshop'),('丰年农机','FARM SERVICE','workshop'),('山泉药房','PHARMACY','mart'),
 ('海风照相馆','PHOTO STUDIO','lobby'),('电讯服务站','MOBILE','phone'),('岸上旅服','VISITOR DESK','lobby'),
 ('桥西五金','HARDWARE','mart'),('社区书屋','READING ROOM','book'),('随行小铺','TRAVEL SUPPLY','mart')]
STYLES=[
 (1,(.48,.181,.086),CREAM,INDIGO,'#263d55'),(51,(.732,.664,.55),WHITE,BOTTLE,'#174936'),
 (4,(.385,.238,.114),(.922,.831,.623),PLUM,'#763a30'),(1,(.575,.475,.365),STONE,IRON,'#483c33'),
 (3,(.641,.627,.518),TEAK,(.273,.061,.04),'#712e20'),(51,(.677,.698,.626),WHITE,(.035,.212,.237),'#09525b'),
 (1,(.426,.324,.245),LINEN,JADE,'#284a41'),(4,(.338,.176,.068),WOOD,INDIGO,'#2a3643')]
# Match signs to use, independent of the building's masonry.
INKS=['#464530','#284a41','#733522','#243846','#5b3422','#1d5842','#753c1a','#553b27']

def choose_use(id,j,seed,seen):
    options=(
        [17,11,5,8,1,20,22] if id in ('181','site19','site7','site17','site23')else
        [22,6,2,7,1,4,3,0,5] if id in ('site18','site15','site6','site12')else
        [0,16,10,2,6,13,21,5] if id.startswith('v')else
        [15,20,8,1,23,14] if id in ('143','243','240','145','146','184')else
        [19,3,18,8,11,9,20,13,21] if id in ('23','147','141','142','148','16','17','2','3','179','180')else
        [1,9,10,4,14,0,5,11,17,7,12,18,20,8,13,3])
    pick=[k for k in options if k not in seen]or options
    k=pick[(seed//313+j*7)%len(pick)]
    if not j and id.startswith('site') and id in ('site7','site19','site23'):k=17
    if id=='v212'and not j:k=16
    if id in ('17','181')and not j:k=20
    if id=='137' and not j:k=3
    seen.add(k)
    return k

def path(s,setback,shade):
    # Shape only the interior bench. Do not modify road crest samples, even
    # when the access path is oblique to the survey cells.
    h=W*.5
    p=s.scene
    terrace(s,-h-.21,h+.21,-.52,D+.26,fade=1.35,drop=.155)
    y0=D*.5-setback
    xx=np.array([-1.454,-1.315,-.65,0.,.65,1.315,1.454])
    yy=np.linspace(y0-1.22,.08,round(-y0/.68)+3)
    uv=np.stack(np.meshgrid(xx,yy),axis=-1)
    xy=uv@s.rot+s.origin[:2]
    z=height(p.h,xy)-s.origin[2]
    t=np.clip((yy-y0)/(0.-y0-.542),0.,1.)[:,None]
    # The central slab has a level threshold, the two shoulders are pitched
    # to drain. Ease through the first tread without a floating final panel.
    high=z[0]+.021
    line=high[None,:]*(1.-t)
    pad=.018+z
    # The inset sill spans the whole existing footway. Its heel may
    # project two metres behind the road edge on curves, so a single
    # peaked ramp can expose a second 18 cm step behind the kerb.
    crown=high+.196
    overlap=yy[:,None]-y0
    lip=crown[None,:]-.184*np.maximum(-.232-overlap,overlap-1.954).clip(min=0.)
    # End the kerb profile early on the shortest downhill connections.
    # Otherwise the raised edge can leave a drop onto the shop threshold.
    lip=np.minimum(lip,.006+.361*np.maximum(.013-yy[:,None],0.))
    zz=np.maximum(np.maximum(line,pad),lip)
    zz[-1]=.009
    zz[:,[0,-1]]+=.021
    g,b=Mesh(),Mesh()
    for i in range(len(yy)-1):
        for j in range(len(xx)-1):
            curb=j in (0,len(xx)-2)
            poly=[(xx[u],yy[v],zz[v,u])for u,v in [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]]
            for sel in ((0,1,2),(0,2,3)):
                g.face(0 if curb else 7,STONE if curb else shade,[poly[k]for k in sel],normal=(0,0,1))
            if curb:
                a=poly[0 if not j else 1];c=poly[3 if not j else 2]
                g.face(0,STONE,[a,c,(c[0],c[1],c[2]-.37),(a[0],a[1],a[2]-.37)],normal=(-1 if j==0 else 1,0,0))
            elif i%3==1:
                a,c=poly[:2]
                b.beam(68,ASH,np.array(a)+[0,0,.004],np.array(c)+[0,0,.004],.009,.006,(0.,0.,1.))
    s.put(g,10,True);s.put(b,3)
    footprint(s,0,y0*.5-.604,3.66,-y0+1.36,None,None,1)
    return [(0.,y,z)for y,z in zip(yy,zz[:,3])]

@lru_cache(maxsize=None)
def walls(style,kind,loft):
    m,c,trim,ink,bg=STYLES[style]
    g,b,small=Mesh(),Mesh(),Mesh()
    h=W*.5
    cap(g,0,STONE,0,D*.5,-1.142,W+.047,D+.06,1.083)
    cap(g,22 if kind in ('diner','lobby')else 4 if kind in ('book','guest')else 7,
        MILK if kind in ('diner','lobby')else (.559,.417,.322),0,D*.5,-.081,W,D,.087)
    wide=2.049 if kind not in ('workshop','florist') else 4.326
    door(g,b,m,c,0.,.098,0.,wide,ink,2.733)
    for a in (-1,1):
        start,end=wide*.5,h
        xlo,xhi=sorted([a*start,a*end])
        # Full-height display shopfronts and shorter shelves in the workshops.
        frame=.399 if kind not in ('lobby','guest')else .644
        for x in (xlo,xhi-frame):wall(g,m,c,x,x+frame,.098)
        sill=.311 if kind not in ('guest','workshop','lobby')else .868
        window(g,b,m,c,xlo+frame,xhi-frame,.098,0.,sill,2.772,-1,ink,False,1 if kind=='guest'else 0)
        if kind in ('workshop','florist'):
            for j in range(12):box(small,68,BRUSH,a*(wide*.5+.126),-.058,.284+j*.207,.203,.147,.184)
        cap(g,m,c,a*(h-.119),D*.5,0.,.242,D-.167,H)
        cap(g,0,STONE,a*(h-.104),D*.5,-.018,.344,D,.481)
        cap(b,68,ink,a*(h-.331),-.079,.004,.196,.221,3.52)
        drain(b,a*(h+.073),.368,0.,H*(2 if loft else 1)-.16)
        # Solid walls have an attached service conduit and weatherproof meter.
        box(b,69,ZINC,a*(h+.119),2.741,1.328,.237,.823,.631)
        for y in (2.537,2.945):
            tube(small,68,IRON,(a*(h+.108),y,.153),(a*(h+.108),y,2.956),.025,6)
            tube(small,68,BRUSH,(a*(h+.232),y,1.39),(a*(h+.276),y,1.39),.123,7)
        box(b,68,ink,a*(h+.073),4.941,2.956,.171,5.72,.093)
        # Entrance lighting and protected sills.
        box(b,68,ink,a*1.372,-.289,2.757,.246,.619,.148)
        box(b,67,LAMP,a*1.372,-.478,2.673,.217,.227,.075)
    cap(g,m,c,0,D-.121,0.,W-.32,.24,H)
    box(b,0,trim,0,-.093,H-.107,W+.364,.459,.206)
    if not loft:cap(g,0,trim,0,D*.5,H-.178,W,D,.178)
    # Alternate shopfront depths, rigid awnings, glazing bars and valances.
    if style%3==0:
        for i in (-1,1):
            cap(g,51,trim,i*4.297,-1.171,-.301,.176,.176,3.231)
            cap(g,0,STONE,i*4.297,-1.171,-.353,.357,.357,.81)
            b.beam(68,ink,(i*4.296,-1.171,2.257),(i*3.668,-1.171,2.834),.092,.092,(0,1,0))
        box(g,4,ink,0,-.743,2.912,W+.283,1.612,.156)
    elif style%3==1:
        for a in (-1,1):
            for i in range(11):
                x=a*(1.411+i*.273)
                tone=ink if i%2 else CREAM
                b.beam(59,tone,(x,-.081,2.784),(x,-1.143,2.423),.276,.053,(1,0,0))
                box(b,59,tone,x,-1.154,2.343,.272,.058,.162)
                if i%5==0:small.beam(68,BRUSH,(x,-.052,2.183),(x,-1.112,2.444),.044,.033,(1,0,0))
    else:
        box(g,70,GLASS,0,-.705,2.836,W-.205,1.226,.044)
        for i in range(-3,4):
            x=i*1.458
            box(b,68,ink,x,-.727,2.834,.074,1.334,.098)
            tube(b,68,BRUSH,(x,-.084,3.398),(x,-1.339,2.841),.022,6)
        box(b,68,ink,0,-1.339,2.841,W-.18,.085,.144)
    return g,b,small

@lru_cache(maxsize=None)
def guest_house(style):
    # Full stair and sleeping loft for the inns, with a gallery overlooking
    # the stairwell and a window facing the courtyard above the entrance.
    m,c,trim,ink,bg=STYLES[style];h=W*.5
    g,b,small=Mesh(),Mesh(),Mesh()
    z=H
    cap(g,4,WOOD,0.,1.56,z-.167,W,3.12,.167)
    cap(g,4,WOOD,-2.083,(3.12+D)*.5,z-.167,W*.5+.534,D-3.12,.167)
    cap(g,4,WOOD,(W*.5+3.698)*.5,(3.12+D)*.5,z-.167,h-3.698,D-3.12,.167)
    cap(g,4,WOOD,2.116,8.489,z-.167,3.164,.702,.167)
    stair(g,b,2.117,3.12,0.,22,ink)
    for x in (.438,3.76):
        box(g,68,ink,x,5.629,z+1.017,.078,5.16,.081)
        for y in np.linspace(3.14,8.11,9):
            cap(b,68,ink,x,y,z,.045,.045,1.016)
        cap(g,70,GLASS,x,5.626,z+.07,.049,4.98,.886)
    box(g,68,ink,2.101,8.132,z+1.011,3.33,.089,.089)
    cap(g,70,GLASS,2.101,8.132,z+.074,3.296,.071,.879)
    for x in (-h+.096,h-.096):cap(g,m,c,x,D*.5,H,.202,D,H)
    for y,a in ((.094,-1),(D-.094,1)):
        for i in range(-1,2):
            x=i*2.977
            window(g,b,m,c,x-.982,x+.982,y,H,.811,2.66,a,ink,False,1 if i else 0)
        for l,r in [(-h,-3.959),(-1.995,-.982),(.982,1.995),(3.959,h)]:
            wall(g,m,c,l,r,y,H,H,.24)
    cap(g,0,trim,0,D*.5,2*H-.151,W+.18,D+.18,.151)
    # Real beds, bedside tables, reading lamps, counter and a bench.
    for j in range(2):
        y=7.081-3.1*j
        cap(g,4,TEAK,-3.997,y,H,.317,1.894,1.13)
        cap(g,4,WOOD,-2.988,y,H,2.039,1.764,.393)
        cap(g,59,WHITE,-2.984,y,H+.388,2.083,1.744,.197)
        cap(g,59,LINEN if j else CREAM,-2.643,y,H+.589,1.432,1.731,.134)
        for sign in (-1,1):
            box(b,59,SHELL,-3.698,y+.389*sign,H+.682,.451,.707,.206)
            box(b,59,ink,-2.612,y+.844*sign,H+.562,1.517,.094,.299)
        cap(g,4,TEAK,-3.716,y-1.182,H,.726,.586,.542)
        tube(b,68,ZINC,(-3.722,y-1.183,H+.544),(-3.722,y-1.183,H+.94),.032,6)
        tube(b,67,LAMP,(-3.722,y-1.183,H+.84),(-3.722,y-1.183,H+1.114),.18,11,.139)
        light(small,-1.47,y,H*2-.265,1.687)
    cap(g,4,TEAK,-2.477,2.826,0.,3.285,.788,1.04)
    cap(g,0,MILK,-2.477,2.826,1.04,3.39,.821,.084)
    shopfit.till(small,-2.116,2.871,1.127)
    cap(g,4,TEAK,-2.416,6.151,0.,3.243,.655,.76)
    cap(g,4,WOOD,-2.523,8.042,.0,3.508,.546,2.222)
    for j in range(4):
        x=-3.804+j*.861
        box(b,4,TEAK,x,7.749,1.094,.826,.079,2.112)
        tube(b,68,GOLD,(x+.29,7.689,1.113),(x+.29,7.689,1.262),.02,5)
        shopfit.stock(small,x,6.151,.757,.771,.132,j)
    return g,b,small

@lru_cache(maxsize=None)
def roof(style,level):
    m,c,trim,ink,bg=STYLES[style]
    g,b=Mesh(),Mesh()
    z=level*H
    if style in (0,4,6):
        parapet(g,trim,0,D*.5,z,W,D,.51)
        for a in (-1,1):
            box(g,68,ink,a*2.917,4.332,z+.211,1.515,1.602,.426)
            for j in range(-4,5):box(b,68,BRUSH,a*2.917+j*.158,4.332,z+.436,.058,1.527,.062)
        for j in range(3):tube(b,68,BRUSH,(-.792,6.554+.17*j,z+.139),(3.837,6.554+.17*j,z+.139),.053,6)
        cap(g,59,ink,-1.247,D-1.521,z,2.11,1.581,1.072)
    else:
        h=1.721 if style in (2,5,7)else 1.134
        color=(.306,.132,.077)if style in (2,3,7)else (.172,.198,.212)
        pitched(g,b,0,D*.5,z+.112,W+.982,D+.947,h,trim,5,color,
                2.041 if style in (1,3)else 0.,style not in (2,7))
        tube(b,68,ZINC,(-5.07,-.44,z+.053),(5.07,-.44,z+.053),.076,7)
        if style==2 or style==7:
            for j in range(-5,6):
                x=j*.656
                box(b,4,TEAK,x,-.151,z+.574-.091*abs(j),.096,.274,1.176-.18*abs(j))
            box(b,4,TEAK,0.,-.142,z+.087,W,.222,.193)
            for a in (-1,1):
                b.beam(4,TEAK,(a*5.16,-.326,z+.091),(0.,-.326,z+1.808),.127,.126)
    return g,b

def garden_room(s,style):
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        for j in range(3):
            y=2.13+j*2.332
            cap(g,4,TEAK,a*2.853,y,.061,2.286,.869,.736)
            cap(b,4,WOOD,a*2.853,y,.789,2.398,.934,.091)
            for i in range(4):
                x=a*2.853+(i-1.5)*.572
                hue=[PLUM,TEAK,ASH,UMBER][(i+j)%4]
                tube(b,59,hue,(x,y,.883),(x,y,1.179),.116,8,.164)
                tube(b,51,TEAK,(x,y,1.173),(x,y,1.189),.146,8)
                s.plant((2,26,6,7,4)[(i*j+i+style)%5],x,y,1.184,.335+.092*((j*3+i)%4),j*.65+i)
    cap(g,4,TEAK,0.,7.557,0.,2.338,.633,.866)
    shopfit.till(b,.718,7.557,.874)
    s.put(g,10,True);s.put(b,3)
    visitors.spot(s,0,8.142,-89.,19,.012,(7,20))
    visitors.spot(s,-1.089,4.358,172.,-1,.012,(9,16))

def workshop(s,style):
    g,b=Mesh(),Mesh()
    cap(g,68,BRUSH,.0,8.127,.0,7.761,.91,.87)
    cap(g,4,WOOD,0.,8.119,.861,7.823,.994,.097)
    for j in range(3):
        x=j*2.485-2.49
        box(b,69,IRON,x,8.545,1.599,2.413,.138,1.101)
        for a in range(9):
            t=x-1.014+a*.245
            tube(b,68,ALLOY,(t,8.455,1.374+.12*(a%3)),(t,8.455,1.984),.025,6)
            tube(b,68,BRUSH,(t,8.43,1.971),(t,8.481,1.971),.059,7)
        for a in (-1,1):box(b,59,RED,x+a*.537,8.116,1.101,.689,.464,.269)
    for sign in (-1,1):
        cap(g,68,IRON,sign*3.247,5.028,.0,.463,.552,2.693)
        cap(g,69,RED,sign*3.247,5.028,.278,.486,.573,1.976)
        for j in (-1,1):
            b.beam(68,GOLD,(sign*3.247,5.028,.279),(sign*2.312,5.028+j*1.198,.184),.112,.113,(0.,0.,1.))
            for k in range(3):
                a=(sign*3.522,1.525+.921*(j+1)*.5,.316*k)
                tube(g,69,BLACK,a,np.array(a)+(0.,0.,.289),.383,13)
                for dz in (.045,.162,.214):
                    tube(b,69,IRON,np.array(a)+(0.,0.,dz),np.array(a)+(0.,0.,dz+.03),.39,13)
                tube(b,68,ZINC,np.array(a)+(0.,0.,.284),np.array(a)+(0.,0.,.3),.237,9)
    s.put(g,10,True);s.put(b,3)
    visitors.spot(s,-2.03,7.127,93.,16,.014,(8,19))
    visitors.walk(s,1.417,6.996,1.417,1.686,.018,-1,(11,18))


def access(s,variant,shop,loft,sp):
    m,c,trim,ink,bg=STYLES[variant]
    centre=D*.5
    footprint(s,0.,centre,W+2.605,D+2.927,None,None,1)
    footprint(s,0.,centre,W,D,0,1,1)
    footprint(s,0.,1.814,1.974,4.643,4,1,1)
    s.block(0.,centre,W,D,(H*2 if loft else H)+1.116)
    g,b,detail=walls(variant,shop,loft)
    s.put(g,10,True);s.put(b,1);s.put(detail,3)
    if loft:
        g,b,detail=guest_house(variant)
        s.put(g,10,True);s.put(b,1);s.put(detail,3)
        shopfit.fixtures(s,7.6,7.2)
        visitors.spot(s,-1.458,3.633,-77,4,.02,(6,23))
        visitors.spot(s,-1.413,2.023,97.,-1,.015,(9,17),visitors.TALK)
        visitors.spot(s,-.82,6.345,161.,-1,H+.014,(14,21))
    elif shop=='workshop':
        shopfit.fixtures(s,7.622,8.264)
        workshop(s,variant)
    elif shop=='florist':
        shopfit.fixtures(s,7.622,8.264)
        garden_room(s,variant)
    else:
        shopfit.fit(s,shop,8.172,8.466,ink)
        visitors.shop(s,shop,8.172+3.824,sp)
    g,b=roof(variant,2 if loft else 1)
    s.put(g,10,True);s.put(b,1)
    top=H*(2 if loft else 1)
    if variant in (0,4,6):
        a=s.sub(-2.544,2.212,top)
        aerials.equipment(Local(s.scene,a.origin,aerials.bearing(a)),sp%4,0)
    if variant%2 or loft:
        airbox(s.sub(1.872,D+.327,2.132,pi))
    if sp%3:
        sign=1 if (sp%5) else -1
        a=s.sub(sign*(W*.5+.671),6.62,.0,-sign*pi/2)
        g,b=Mesh(),Mesh()
        cap(g,0,STONE,0,0,-.83,1.763,1.201,.897)
        cap(g,4,WOOD,0,0,.067,1.636,1.009,1.618)
        for i in (-1,1):
            box(b,4,TEAK,.401*i,-.548,.906,.787,.064,1.431)
            box(b,68,ALLOY,.087*i,-.608,.884,.085,.043,.192)
            for j in range(4):box(b,68,IRON,.401*i,-.584,1.347+.05*j,.542,.021,.021)
        a.put(g,10,True);a.put(b,3)
        footprint(a,0,0,1.932,1.32,0,None,1)

def frontage(s,k,style,seed):
    name,english,use=USES[k]
    named(s.sub(0,-.249,3.254),name,4.487,.674,INKS[k%8],second=english,style='plain')
    if style in (1,3,5,7):
        # Clamped projecting street number and a downward-facing lamp.
        g=Mesh()
        box(g,68,IRON,-4.192,-.851,3.52,.091,1.779,.082)
        for y in (-.793,-1.463):tube(g,68,BRUSH,(-4.192,y,3.515),(-4.192,y,3.335),.017,5)
        s.put(g,1)
        named(s.sub(-4.192,-1.126,3.02,pi/2),name[:2],.933,.61,INKS[k%8],style='frame',back=True)
    sign=1 if seed%2 else -1
    if use not in ('workshop',):
        # Damp masonry plinths, planters, stools and a delivery crate stack.
        for a in (-1,1):
            t=s.sub(a*3.586,-.757,.0)
            g,b=Mesh(),Mesh()
            cap(g,0,STONE,0,0,-.437,.687,.695,.501)
            if sign==a:
                for j in range(seed%3+1):
                    box(b,4,WOOD,.016*j,0,.21+j*.297,.583,.456,.266)
                    for x in (-.238,.238):box(b,4,TEAK,x+.016*j,-.242,.21+.297*j,.038,.04,.266)
                    for y in (-.086,.089):
                        box(b,4,TEAK,.016*j,-.236,.21+.297*j+y,.53,.028,.021)
            else:
                tube(g,0,TILE,(0.,0.,.063),(0.,0.,.468),.221,8,.299)
                tube(b,4,TEAK,(0.,0.,.46),(0.,0.,.473),.263,9)
                t.plant((2,16,26,6)[seed%4],0,0,.468,.734+.165*(seed%3),seed%9)
            t.put(g,10,True);t.put(b,3)
    if style%2==0:
        g=Mesh()
        for x in (-2.493,2.493):
            box(g,68,IRON,x,-.344,3.543,.245,.579,.076)
            box(g,67,LAMP,x,-.569,3.491,.197,.168,.041)
        s.put(g,1)

def develop(p,rows):
    counts=Counter()
    used={};houses=[]
    with (p.out.parent/'ShopRoutes.tsv').open('w')as stream:
        for j,(tag,i,x,y,z,c,si,setback,segment,offset,relief,street,slack)in enumerate(rows):
            seed=crc(np.rint([x*3,y*3]).astype('<i4'))
            k=choose_use(tag,i,seed,used.setdefault(tag,set()))
            name,english,use=USES[k]
            style=(crc(tag.encode())+i*3)%len(STYLES)
            loft=use=='guest'
            site=Local(p,(x,y,z),atan2(si,c))
            s=site.sub(0,-D*.5)
            route=path(s,setback,(.471,.427,.387)if seed%2 else (.628,.572,.431))
            access(s,style,use,loft,seed)
            frontage(s,k,style,seed)
            # Keep the walkable shop axis and the front step for the engine
            # acceptance sweep. The row also provides before/after cameras.
            route+=[(0.,.462,.017),(0.,1.021,.012),(0.,2.036,.012)]
            points=[t for xyz in route for t in s.sub(*xyz).origin]
            print('front'+str(j),tag,k,style,round(degrees(s.angle),3),*np.round(points,4),sep='\t',file=stream)
            counts[use]+=1
            houses.append((s,tag,k,style,setback))
    print('shops',counts)
    for use,n in counts.items():p.stats['infill.'+use]=n
    p.stats['new_frontages']=len(houses)
    p.stats['neighbour_groups']=len(used)
    return houses
