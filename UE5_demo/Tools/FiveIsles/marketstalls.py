"""Active storefronts on new side streets.

Every shop has an actual clerk post, serving side, passage to the next
room and, when applicable, a separate through route to the upper flats.
All front and rear fixtures are built in this building's frame.
"""
from civic import *
from specialties import signature,SERVE,MAKERS,WORK,SELL
from tradecraft import service_counter
from joinery import book
from wardplots import SPANS

# Name used on the chart, counter equipment, display family, stock room.
# The service also carries the exact craft back to the inventory catalogue.
MARKETS={
 'bake':('面包与糕点','food','bread flour bread milk','bakery'),
 'post':('信件与包裹','post','parcel books paper','sorting'),
 'climb':('雪线装备','alpine','garment shoes optic flask','repair'),
 'noodle':('面食与汤碗','food','milk food bread','kitchen'),
 'preserve':('果酱铺','fruit','fruit flask spirits','kitchen'),
 'tea':('茶座与茶具','food','spirits boxes flask','kitchen'),
 'tool':('五金工具','machine','tools parts tools','repair'),
 'grill':('炭烤餐厅','grill','spirits food milk','kitchen'),
 'camera':('相机冲印','trade','camera optic laptop','dark'),
 'coffee':('咖啡与甜点','cafe','bread books milk','bakery'),
 'salvage':('旧件修复','repair','radio camera parts','repair'),
 'book':('图书与杂志','books','books games books','reading'),
 'provision':('粮油杂货','supplies','milk fruit flour flask','stock'),
 'soup':('汤品与餐点','food','milk bread flask','kitchen'),
 'dairy':('牧场乳品','dairy','milk milk bread','dairy'),
 'sew':('裁缝与布料','sewing','garment shoes uniform','cutting'),
 'seed':('种子与苗木','seed','fruit seeds tools','potting'),
 'cellar':('酒窖与品鉴','trade','spirits spirits bread','store'),
 'scale':('称重货栈','freight','parcel bulk crates','sorting'),
 'pharma':('药房','pharmacy','aid flask medicine','dispense'),
 'floral':('花艺与盆栽','craft','fruit boxes flask','potting'),
 'basket':('藤编与篮具','weave','gift flask boxes','cutting'),
 'fresh':('生鲜超市','supplies','fruit fish milk bread','dairy'),
 'design':('家居与软装','trade','books laptop gift','drawing'),
 'toy':('玩具百货','trade','plush models bricks puzzle ball','games'),
 'record':('黑胶与试听','trade','radio games laptop','listen'),
 'kiln':('陶器与制坯','craft','boxes gift flask','potting'),
 'tyre':('轮胎与检修','motor','tools parts tools','repair'),
 'fish':('鲜鱼与冰鲜','food','fish fish flask','dairy'),
 'pearl':('珠宝首饰','trade','jewel watch jewel','studio'),
 'tackle':('钓具与线轮','supplies','optic shoes flask','repair'),
 'sail':('船帆与缝补','sail','uniform garment tools','cutting'),
 'dive':('潜水装备','dive','uniform camera optic','repair'),
 'smoke':('海味干货','food','fish bread spices','kitchen')}
assert set(MARKETS)==set(SPANS)==SERVE|MAKERS|WORK|SELL

def pinned(p,label,x,y,inward=.828):
    p.checkpath(label,[(x,y-inward,.0),(x,y+inward,.0)])

def records(p,x,y,w,v):
    # Alphabetical return pigeonholes with handwritten card slots.
    a=Shape()
    a.block(87,ASH,0.,.211,1.29,2.146,.093,2.153)
    a.block(87,CEDAR,0.,0.,.376,2.213,.558,.716)
    for i in range(6):
        x0=(i-2.5)*.427
        a.block(87,CEDAR,x0,.0,1.556,.052,.524,1.633)
    for j in range(5):
        z=.717+.407*j
        a.block(87,CEDAR,0.,0.,z,2.19,.528,.037)
        if j==4:continue
        for i in range(5):
            x0=(i-2)*.426
            a.block(-96,BONEWHITE,x0,-.278,z,.234,.019,.051)
            for k in range((i+2*j+v)%4):
                a.block(-96,(PAPER,CREAM,DAWN)[k%3],x0,-.047,z+.046+.043*k,.324,.376,.041,.033*k)
    p.put(a,x,y,0.,.0,13,dry=True,size=(w/2.238,1.,1.))

BONEWHITE=srgb('e2decf')
def rear(p,w,d,v,craft,detail_name,label,number):
    """Back-facing work room. The door is centred on the near wall."""
    edge=w*.5-.724;rear=d-.769
    u=1 if v%2 else -1
    t=detail_name
    if t in ('bakery','kitchen','dairy'):
        count=min(6,int((w-.587)/1.393))
        assert count>=2
        stations=['.range','.sink','.range','.larder','.sink','.ice'] if t=='kitchen' else (
            ['.ice','.sink','.ice','.larder','.ice','.ice'] if t=='dairy' else
            ['.range','.larder','.sink','.range','.larder','.ice'])
        for j in range(count):
            x=(j-.5*(count-1))*1.403
            pieces(p,[(stations[j],x,d-.662,0,v+j)])
        if d>4.18:
            pieces(p,[('.ice',u*edge,1.127,-u,v+1),('supply',-u*edge,1.789,u,v)])
        if d>6.01 and w>5.078:pieces(p,[('wash',.131,3.53,0,v)])
        light(p,.0,d-1.554,3.058,'tube')
    elif t in ('sorting','dispense','stock','store'):
        n=min(4,max(1,int((w-.55)/2.22)))
        step=min((w-.647)/n,2.53)
        for i in range(n):
            x=(i-.5*(n-1))*step
            if t=='sorting':records(p,x,d-.642,step-.08,i+v)
            elif t=='store':signature(p,'cellar',x,d-.831,.0,scale=min(.969,step/2.31))
            elif t=='dispense':rack(p,'medicine',x,d-.62,.0,i+v,size=(min(1.,step/2.472),1.,1.))
            else:pieces(p,[('supply',x,d-.752,0,v+i)])
        if d>4.08:
            pieces(p,[('locker',u*edge,1.863,-u,v),('case',-u*edge,1.641,u,v+1)])
            if w>6.54:pieces(p,[('crate',-u*(edge-1.61),1.278,0,v+2)])
        light(p,0.,d*.436,3.092,'tube')
    elif t in ('repair','studio','cutting','potting','dark','drawing'):
        if t=='repair':work='repair'
        elif t=='potting':work='wash'
        else:work='drawing'
        if w>=6.432:
            pieces(p,[(work,-w*.203,rear,0,v),('supply',w*.231,rear,0,v+1),
                      ('bent',-w*.196,rear-1.04,2,v+2)])
        else:
            pieces(p,[(work,0.,rear,0,v),('stool',.706,rear-1.066,2,v+1)])
        if d>4.47:
            pieces(p,[('flowers' if t=='potting' else 'crate',-u*(edge-.296),1.314,u,v+1),
                      ('shelf',u*edge,1.773,-u,v+2)])
        if d>5.57 and t in ('studio','repair','cutting','potting') and w>5.331:
            signature(p,'sew' if t=='cutting' else 'seed' if t=='potting' else 'tool',
                      u*(edge-.323),d*.497,-u*pi*.5,scale=.839)
        if t=='dark':
            a=Shape()
            # Film clips hang under a ruby safelight.
            a.block(91,SMOKE0,.0,d-1.328,2.511,w-.57,.051,.086)
            for j in range(8):
                x=w*.097*(j-3.5)
                a.block(-91,SILVER0,x,d-1.328,2.463,.037,.061,.154)
                a.block(-96,PAPER,x,d-1.328,2.282,.214,.016,.268)
                a.block(-96,FABRIC[j],x,d-1.344,2.283,.199,.012,.226)
            a.drum(-123,RED,.0,2.129,2.91,.19,.142,10)
            p.put(a,k=13,dry=True)
        else:light(p,0,d-1.37,3.071,'tube')
    elif t in ('reading','listen','games'):
        if t=='reading':
            n=max(1,int((w-.73)/2.39))
            for j in range(n):
                rack(p,'books',2.449*(j-(n-1)*.5),d-.647,.0,j+v)
        elif t=='listen':
            pieces(p,[('sofa',0.,d-.893,0,v),('.tea',0.,d-2.011,0,v+2)])
        else:
            showtable(p,'railway',.0,d-1.622,.0,v)
        if d>4.96:
            for s in (-1,1):
                pieces(p,[('club',s*(w*.5-.992),1.634,-s,v+1)])
        light(p,.0,d*.514,3.097,'pendant')
    else:raise ValueError(t)
    vantage=min(d-1.91,1.268)
    p.test(label,.0,vantage)
    view=round(90.+math.degrees(atan2(w*.149,d-vantage-.842)),3) if w>6.432 and t in (
        'repair','studio','cutting','potting','dark','drawing') else 90.
    p.shot(str(number)+'_work',.0,vantage,.0,view,-9,hour=11.376)

SMOKE0=srgb('393735')
SILVER0=srgb('979d9f')

def service_rooms(b,plan):
    p=b.front
    w=b.width;d=b.depth;v=plan.bias;side=plan.lean;key=plan.plan
    purpose=MARKETS[key][3]
    rearzone=b.levels>1
    back=d-7.245 if rearzone else d-min(6.48,max(4.593,d*.297+.254*(v%3)))
    # Cross passage connects the employee gate, stockroom, public washroom
    # and stair entrance. On shorter shops the side stacks form a long L.
    half=w*.5
    trim=WOOD[v%len(WOOD)]
    if rearzone:
        inner=2.427
        for s in (-1,1):
            divide(p,s*inner,back,s*inner,d-.127,trim=trim)
        span=half-inner
        cx=side*(half+inner)*.5
        # Wet bay on one side, lockers at the rear and a bench on the wall.
        h=3.331
        q=p.shift(-cx,back)
        divide(q,-span*.5,0.,span*.5,.0,[(span*.5,1.639)],leaf=1,trim=trim)
        divide(q,-span*.5,h,span*.5,h,[(span*.5,1.639)],leaf=1,trim=trim)
        pieces(q,[('bench',span*.5-.68,1.632,-1,v),('locker',-span*.5+.64,1.656,1,v)])
        light(q,0.,1.793,3.087,'lamp')
        washroom(q.shift(y=h),span,d-back-h-.209)
        pinned(q,b.label+'wash-outer',0.,0.)
        pinned(q,b.label+'wash-inner',0.,h)
        p.checkpath(b.label+'stair',[(.0,back-1.647,.0),(.0,d-8.131,.0)])
        workshop=p.shift(cx,back)
        gap=1.825
        divide(workshop,-span*.5,.0,span*.5,.0,[(span*.5,gap)],
               glass=key in ('post','climb','dairy','toy','book'),trim=trim,leaf=1 if key=='pharma' else 0)
        rear(workshop,span,d-back,v,key,purpose,b.label+'work',b.code)
        pinned(workshop,b.label+'stock',.0,.0)
        farthest=abs(cx)
    else:
        # Single-story buildings have no enclosed, unused central stair.
        wet=3.134+.173*(v%3)
        length=d-back
        split=half-wet
        mid=side*wet*.5
        bathx=-side*(half-wet*.5)
        divide(p,-side*split,back,-side*split,d-.131,trim=trim)
        wc=p.shift(bathx,back)
        divide(wc,-wet*.5,.0,wet*.5,.0,[(wet*.5,1.639)],leaf=1,trim=trim)
        washroom(wc,wet,length-.132)
        pinned(wc,b.label+'wc',.0,.0)
        wide=w-wet
        x1=side*(wide*.202)
        workshop=p.shift(mid,back)
        glazed=key in SERVE or key in ('camera','book','kiln','toy','sew')
        parts=[(wide*.5+x1,1.927)]
        if wide>11.7 and v%2:parts.append((wide*.5-x1,1.937));parts.sort()
        divide(workshop,-wide*.5,0,wide*.5,0,parts,glass=glazed,trim=trim,leaf=0 if glazed or key=='tyre' else 1)
        for j,(u,_) in enumerate(parts):
            pinned(workshop,b.label+'lab'+str(j),u-wide*.5,0.)
        rear(workshop,wide,length,v,key,purpose,b.label+'work',b.code)
        farthest=abs(bathx)
    p.checkpath(b.label+'rearwalk',[(-farthest,back-.938,0.),(farthest,back-.938,0.)])
    return back

def table_for_two(p,x,y,theta,v):
    a=Shape()
    col=(TEAL,FOAM,DENIM,RED)[v%4]
    a.drum(91,GRAPHITE,0.,0.,.0,.309,.057,12)
    a.drum(91,SMOKE0,0.,0.,.042,.058,.663,10)
    a.drum(85,MARBLE,0.,0.,.705,.512,.071,16)
    a.drum(-91,BRASS,0.,0.,.693,.52,.021,16)
    for side in (-1,1):
        a.drum(-85,PAPER,0.,.237*side,.777,.168,.021,13,top=.179)
        a.drum(-85,col,0.,.258*side,.798,.082,.104,11,top=.14)
        a.drum(-117,AMBER,0.,.258*side,.891,.119,.012,11)
        a.block(-90,SILVER0,.227*side,.232*side,.788,.031,.258,.019)
        a.drum(-111,GLAZE,-.296*side,.096*side,.783,.058,.181,10)
    a.drum(-85,OXB,.328,-.114,.787,.061,.128,8,top=.037)
    for j in range(3):
        t=(.324+.072*cos(2*j),-.137+.069*sin(2*j),1.122+.074*sin(j*9))
        a.pole(-113,LEAF,(.328,-.114,.884),t,.007,n=6)
        a.globe(-117,CORAL,t,.05,n=6,rows=3)
    q=p.shift(x,y,theta=theta)
    q.put(a,k=13,dry=True)
    for side in (-1,1):
        make(q,'bent' if v%2 else 'dine',0.,.862*side,0. if side==1 else pi,var=v%7)
    light(q,0.,.0,3.083,'pendant')

FOAM=srgb('588472')
GRAPHITE=srgb('2d3032')
OXB=srgb('67503a')

def stain(p,x,y,w,d,v,finish,key):
    # Smooth wet tile, herringbone border in timber shops or rubber strip
    # at a workbench. No additional blocking plane above the finish floor.
    shade=(DARK,TEAL,PLUM,DENIM,FOREST)[v%5]
    c=(WHITE,CREAM,MARBLE,BUFF0,GREY)[v%5] if finish==85 else tone(ASH,.682) if finish==112 else GRAPHITE
    a=Shape()
    # Broad seams and a shallow brass cove under the pattern. The fitted
    # surface never adds a second collision plane over the existing floor.
    tile=key in ('tea','grill','pharma','floral','milk','fish','fresh','noodle','soup','bake','dairy')
    grain=key in ('coffee','book','sew','record','basket','toy','design','cellar','preserve','pearl')
    if tile:
        finish=85
        c={'tea':srgb('a5b39b'),'grill':srgb('a76b50'),'pharma':srgb('ced5ca'),
           'floral':srgb('aca895'),'noodle':srgb('986b50'),'soup':srgb('b2a28a'),
           'dairy':srgb('b9c3bd'),'fish':srgb('95afb1'),'bake':srgb('b67e56')}.get(key,srgb('bebab2'))
    if grain:
        finish=112
        c=(srgb('9a745a'),srgb('936b4c'),srgb('956443'),srgb('745645'))[(v//2)%4]
    a.block(-finish,c,0.,0.,.006,w,d,.019)
    for j in (-1,1):
        a.block(-finish,shade,j*(w*.5-.105),.0,.022,.116,d-.087,.015)
        a.block(-finish,shade,.0,j*(d*.5-.108),.022,w-.089,.114,.015)
        a.block(-90,BRASS,j*(w*.5-.224),.0,.021,.014,d-.411,.017)
        a.block(-90,BRASS,0.,j*(d*.5-.221),.021,w-.419,.014,.017)
    if grain:
        # Staggered joints prevent long unbroken strips across the shop.
        n=math.ceil((w-.48)/.291)
        depth=d-.493
        for j in range(n):
            u=(w-.48)*((j+.5)/n-.5);pitch=(w-.48)/n
            span=2.046+.203*((v+j)%4)
            edges=[-.5*depth]+list(np.arange(-.5*depth+.577+(j*307%109)*.012,depth*.5-.23,span))+[depth*.5]
            for i,(l,r) in enumerate(zip(edges,edges[1:])):
                a.block(-112,tone(c,.84+.046*((j*13+i*73+v)%7)),u,.5*(l+r),.017,
                    pitch-.006,r-l-.008,.006)
    elif finish==85:
        span=(.583 if v%3==0 else .761) if tile else 1.037
        n=math.ceil(w/span);rows=math.ceil(d/span)
        for i in range(1,n):
            a.block(-85,tone(c,.715),w*(i/n-.5),0,.017,.011,d-.263,.009)
        for j in range(1,rows):a.block(-85,tone(c,.715),0.,d*(j/rows-.5),.017,w-.31,.012,.009)
        if tile:
            for i in range(1,n,2):
                for j in range(1,rows,2):
                    a.block(-85,shade,w*(i/n-.5),d*(j/rows-.5),.022,.131,.131,.005,pi*.25)
    elif finish==92:
        # Rubber runners and twin safety lines by the work cells.
        for lean in (-1,1):
            u=lean*w*.35
            a.block(-92,srgb('403d38'),u,.0,.017,w*.188,d-.749,.011)
            for i in range(2):
                a.block(-96,srgb('cda051'),u+lean*(.087*w-i*.056),.0,.023,.025,d-.839,.005)
    p.put(a,x,y,k=13,hard=False,dry=True)

BUFF0=srgb('d7c9ba')
def window(p,mode,x,y,v):
    if mode=='green':
        for sign in (-1,0,1):make(p,'planter',x+.79*sign,y,pi,var=(v+sign)%5)
    else:rack(p,mode,x,y,0.,v)

def fitter(p,x,y,angle,v):
    # Full-height mirror between dressing rails, step, ceiling rail and folds.
    q=p.shift(x,y,theta=angle)
    a=Shape()
    a.block(81,MARBLE,0.,0.,.041,2.57,1.767,.082)
    a.block(91,GALV,.0,.77,1.211,1.416,.085,2.313)
    a.block(-111,MIST,.0,.71,1.214,1.227,.02,2.239)
    for side in (-1,1):
        a.block(91,BRASS,.689*side,.529,1.211,.059,.271,2.274)
        a.block(-123,LAMP,.684*side,.388,1.211,.037,.017,2.211)
        for j in range(11):
            a.block(96,tone(FABRIC[v%5],.829 if j%2 else .67),1.171*side,(-.777+j*.154),1.291,.053,.219,2.341,.642*(1 if j%2 else -1))
    a.block(91,SMOKE0,0.,-.833,2.491,2.521,.076,.073)
    q.put(a,k=13,dry=True)
    light(q,0.,.0,3.073,'lamp')

def readers(p,x,y,v,theta):
    q=p.shift(x,y,theta=theta)
    pieces(q,[('club',-.891,.3,1,v),('club',.891,.3,-1,v+1),('stool',0,.293,0,v+2)])
    a=Shape()
    for j in range(3):
        book(a,0,.29,.494+.043*j,.29,.034,PAINT[(j+v+3)%8],False)
    q.put(a,k=17,dry=True)
    light(q,.0,.0,3.068,'lamp')

def walkups(b,plan,back):
    """A place to eat or wait, across the central passage from the till."""
    p=b.front
    w=b.width;v=plan.bias;s=-plan.lean;mode=plan.plan
    stock=MARKETS[mode][2].split(' ')
    count=2 if back<11.99 else 3
    stop=back-1.966
    wallx=s*(w*.5-.69)
    table_x=s*(w*.25+.209)
    warm=mode in ('coffee','soup','grill','noodle','tea','bake','cellar','preserve')
    bright=mode in ('design','toy','camera','book','pearl','record')
    if warm:
        # A banquette at the long wall has its own aisle. The centre can
        # serve drinks without entering the kitchen's service circulation.
        count=max(1,int((stop-.957)/3.086))
        yfield=np.linspace(2.346,stop-1.316,count) if count>1 else [stop*.561]
        for j,y in enumerate(yfield):
            if mode in ('tea','coffee') and j==0 and v%3==2 and w>=15.7:
                readers(p,table_x,y,v,-s*pi*.5)
            else:table_for_two(p,table_x,y,.051*sin(j+v),v+3*j)
            if j%2 or mode=='tea':
                make(p,'bench',wallx,y,-s*pi*.5,var=v%3)
            elif mode in ('bake','cellar','preserve'):
                rack(p,stock[j%len(stock)],wallx,y,-s*pi*.5,v+j)
            else:make(p,'planter',wallx,y,-s*pi*.5,var=v%4)
        return
    if mode=='design':
        # The show room is a walkable, partial apartment.
        q=p.shift(table_x,1.413)
        pieces(q,[('sofa',.0,.41,2,v),('.tea',0.,1.466,0,v+1),('club',s*1.913,1.156,-s,v),
                  ('palm',-s*2.06,1.949,-s,v)])
        make(p,'shelf',wallx,2.985,-s*pi*.5,var=v%6)
        light(q,.0,1.126,3.087,'pendant')
        if stop>9.4:
            showtable(p,'queen',table_x,stop-1.512,pi,v%3)
            make(p,'case',wallx,stop-1.894,-s*pi*.5,var=v%4)
            dining(p,table_x,5.349,0.,var=v%4)
        return
    if mode in ('tyre','sail','tool','salvage','dive','tackle','climb'):
        others=('repair','wash','locker','case')
        for j,y in enumerate(np.linspace(2.14,stop-1.334,count)):
            if j==0 or mode=='dive':
                rack(p,stock[j%len(stock)],wallx,y,-s*pi*.5,v+j)
            else:
                make(p,others[(j+v)%4],wallx,y,-s*pi*.5,var=v%4)
            light(p,s*(w*.5-2.042),y,3.058,'tube')
        if stop>=7.894:
            # Distinct work bays, articulated apparatus and walk-around room.
            x=table_x
            if mode in ('sail','tyre','climb'):
                signature(p,mode,x,stop*.596,-s*pi*.5)
            else:
                make(p,'repair',x,stop*.652,-s*pi*.5,var=(v+1)%5)
                make(p,'stool',x-s*1.08,stop*.632,var=v%5)
        if stop>9.88:
            rack(p,stock[(v+2)%len(stock)],table_x,2.354,pi,v)
        return
    if mode in ('post','scale'):
        n=max(2,int((stop-.327)/2.386))
        for j in range(n):
            y=1.936+(stop-3.419)*j/(n-1)
            make(p,'locker',wallx,y,-s*pi*.5,var=(v+j)%4)
            if j%2==0:light(p,table_x,y,3.044,'tube')
        make(p,'bench',table_x,2.64,-s*pi*.5,var=v%5)
        if stop>7.49:
            make(p,'desk',table_x,stop-1.581,-s*pi*.5,var=v%4)
            make(p,'bent',table_x-s*.951,stop-1.682,s*pi*.5,var=v%4)
        return
    bays=max(1,int((stop-.793)/2.694))
    points=np.linspace(2.11,stop-1.291,bays) if bays>=2 else [.523*stop]
    for j,y in enumerate(points):
        subject=stock[(v+2*j)%len(stock)]
        if mode in ('floral','seed') and j%2==0:signature(p,mode,wallx,y,-s*pi*.5,.881)
        elif mode=='kiln' and j%2==0:signature(p,'kiln',wallx,y,-s*pi*.5,.902)
        elif mode=='pearl':rack(p,'jewel' if j%2 else 'watch',wallx,y,-s*pi*.5,v+j)
        else:rack(p,subject,wallx,y,-s*pi*.5,v+j)
        light(p,s*(w*.5-2.044),y,3.068,'tube' if not bright else 'lamp')
    if mode=='book':
        readers(p,table_x,1.831,v,pi)
        for j,y in enumerate(points[1:]):
            if y<4.713:continue
            for i in (-1.,1.):rack(p,'books',table_x+i*.341,y,i*pi*.5,v+j)
        return
    if mode=='sew':
        fitter(p,table_x,stop-1.284,-s*pi*.5,v)
        rack(p,'garment',table_x,2.367,-s*pi*.5,v)
        return
    if mode=='record':
        readers(p,table_x,2.353,v,pi)
        if stop>7.262:rack(p,'radio',table_x,stop-1.435,0.,v)
        return
    if mode=='toy':
        showtable(p,'railway',table_x,2.687,0,v%3)
    # A double row in larger groceries, a run of stepped counters on the
    # narrower units. Leave a gap for the passage to the rear service room.
    cases=mode in ('pearl','camera','fresh','fish')
    for j,y in enumerate(points):
        if j==0 and mode=='toy':continue
        if w<15.73 and j%2:continue
        x=table_x
        if cases or w<16.3:
            rack(p,stock[j%len(stock)],x,y,-s*pi*.5,j+v)
        else:
            for face in (-1,1):
                key=stock[(v+j+(1 if face>0 else 2))%len(stock)]
                display=key in ('fruit','fish','bread','watch','camera','radio','jewel','optic','laptop')
                gap=.47 if display else .369
                rack(p,key,x+face*gap,y,face*pi*.5,v+j)
        if bright:light(p,x,y,3.057,'lamp')


def fit_shop(b,plan):
    p=b.front
    v=plan.bias;key=plan.plan;side=plan.lean
    w=b.width;h=w*.5
    label,desk,stock_text,work=MARKETS[key]
    stock=stock_text.split()
    back=service_rooms(b,plan)
    assert back>=7.783,(plan,back)
    turn=key in ('post','toy','pharma','fresh','record','tea','camera','salvage','climb') or v%4==2
    tone0=85 if key in SERVE or key in ('pearl','pharma','floral','camera') else 92 if key in WORK else 112
    stain(p,0.,back*.5,w-.526,back-.541,v,tone0,key)
    # Never make the arrival marker double as the sales position. Keep
    # a walk-through for tenants beside the queue, even at a corner till.
    xdesk=side*(h*.557+.341)
    ydesk=min(back-3.164,5.244+(v%5)*.414)
    angle=-side*pi*.5 if turn else 0.
    q=p.shift(xdesk,ydesk,theta=angle)
    service_counter(q,desk,v,b.code,plan.sign,key)
    station(q,b.code,plan.title+' · '+('接件' if key=='post' else '柜台'),0.,-1.24,
            90.,key,alt=(0.,1.075))
    handy=xdesk-1.24*side if turn else xdesk
    cue=ydesk if turn else ydesk-1.24
    p.checkpath(b.label+'order',[(0.,1.193,0.),(0.,cue,0.),(handy,cue,0.)])
    p.checkpath(b.label+'through',[(0.,cue,0.),(.0,back-1.008,0.)])
    if turn:
        # Side till. The checkout and employee face the open aisle across
        # the short dimension. A workshop at the window stays visible.
        signature(p,key,side*(h*.558+.566),1.674,pi if v%2==0 else .0)
        light(p,xdesk,1.663,3.061,'tube' if key in WORK else 'lamp')
        for y in np.arange(ydesk+2.478,back-2.583,2.841):
            rack(p,stock[int(y)%len(stock)],side*(h-.717),y,angle,v+3)
        if back>10.808:
            make(p,'flowers' if key in SERVE else 'crate',side*(h-.828),ydesk-1.437,
                 -side*pi*.5,var=v%4)
    else:
        # Front till with a view towards the entrance and enough space to
        # feed stock from behind. Put a fitting against the long side.
        x=side*(h-.869)
        signature(p,key,x,ydesk-.719,-side*pi*.5)
        if ydesk>4.52:
            window(p,'green' if key in ('floral','seed') else stock[0],xdesk,.964,v)
        if back-ydesk>4.474:
            rack(p,stock[-1],x,ydesk+2.331,-side*pi*.5,v+1)
        light(p,side*(h-1.754),1.955,3.074,'tube')
    walkups(b,plan,back)
    # Lamps follow the central clear route. Queues remain readable at night.
    for y in np.arange(1.391,back-.396,3.729):
        light(p,0.,y,3.051,'tube' if key in WORK else 'lamp')
    a=Shape()
    a.block(-97,(SLATE,PLUM,DENIM,FOREST)[v%4],0.,.973,.019,2.711,1.402,.025)
    for x in (-1,1):a.block(-96,GREY,x*1.267,.973,.037,.043,1.333,.023)
    p.put(a,k=13,dry=True,hard=False)
    q.shot(str(b.code)+'_trade',.357,-2.969,.0,94,-10,hour=12.514)
    p.shot(str(b.code)+'_racks',0.,1.433,.0,90+side*41,-12,hour=14.771)
    # The rear view uses the verified point behind the stockroom door.

