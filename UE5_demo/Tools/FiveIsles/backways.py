"""Second and third streets behind the quay, rural houses and town blocks.

Each section is drawn from a measured landing list. Coordinates along
the cross street are in metres. Branches are pedestrian lanes, with a
level service apron at each door and a ramp over the outlying ditch.
"""
from dataclasses import dataclass
from pathlib import Path
from math import ceil
import csv,sys
from urbanlots import sections
from masonry import Shell,COATS,RISE
from parks import *
from walklinks import top
from joinery import make,WOOD
import streetdress
import tradeplates
import skyrooms
from streettools import tenants,NAMES

LANES={
    15:'杉木邮巷',16:'雪窖弄',17:'鳟溪道',18:'机锯巷',19:'芦艇巷',20:'磐石里',
    21:'望星径',22:'背风坡',23:'牧栏路',24:'麦芽巷',25:'梨花弄',26:'水闸街',
    27:'谷仓里',28:'小柳弄',29:'问津巷',30:'盐井巷',
    31:('霞堤商街','榄树巷','票房街','车站横街','水门曲','花房巷'),
    32:('钟廊街','金石通廊','冠庭路','星座街','缎铺里','湖滨巷'),
    33:('课本巷','墨荷径','初版街','学院西巷','纸坊弄','老校巷'),
    34:('石荫街','五月里','柑橘巷','药房路','榕溪巷','竹编里'),
    35:('幕间街','南光巷','琴房街','霓虹巷','午夜巷','银影路'),
    36:('桅影街','风帆廊','浪沫路','水手里','帆布巷','棱镜道'),
    37:('陶泥里','釉色街','深窑巷','窑前街','砖厂里'),
    38:('船栈巷','海工街','铜螺巷','板台里','东闸巷'),
    39:('信标坊','铁箱巷','铆工里','领航路','镰港里'),
    40:('火砖街','机泵巷','小炉街','焦灰巷','陶石巷'),
    41:'青椰巷',42:'白贝廊',43:'树根巷',44:'月影里',45:'索具道',46:'水镜径',47:'礁声里',
    48:'鱼盐巷',49:'迎风里',50:'鹿角礁径',51:'线轴巷',52:'锚地里',53:'海雀径',54:'烟泉巷',
    55:'灯芯里',56:'缆桥巷',57:'贝篓径',58:'星轨巷',59:'铜线里',60:'浪花角',
    61:'浮标里',62:('栈板巷','航机街','绷帆道','北砾街','露台巷'),63:'西堤弄',64:'向天径'
}
HOUSES={
    'N':('pine','alpine','brick','slate','lodge','timber'),
    'W':('ochre','brick','orchard','row','school','timber'),
    'E':('brick','terra','loft','row','modern','precast'),
    'S':('pier','tropic','shell','stilt','ochre','orchard')
}
BUSINESS={
    31:('terra','loft','tower','hall','row','modern'),
    32:('modern','tower','terra','hall','loft','villa'),
    33:('school','hall','brick','loft','row','precast'),
    34:('terra','modern','hall','tropic','ochre','villa'),
    35:('tower','loft','modern','hall','terra','row'),
    36:('hall','villa','tower','pier','modern','brick')
}
WORKSHOP=('loft','precast','brick','hall','row','timber')
LIPSTICK=srgb('8f403c')
STONEWARE=srgb('73787a')
PLOUGH=srgb('81573c')
SHADOW=srgb('484140')
PITCHSTONE=srgb('36383b')
FOAM=srgb('b2c3bb')
HAZEL=srgb('90643a')

@dataclass
class Premise:
    key:int
    street:int
    number:int
    code:int
    bias:int
    lean:int
    plan:str
    skin:str
    floors:int
    setback:float
    width:float
    depth:float
    name:str
    job:str
    reach:float=.0

def describe(k,lane,serial,index,row):
    coast=DIST[k].coast
    streets=LANES[k]
    name=streets[lane] if isinstance(streets,tuple) else streets
    if lane and isinstance(streets,str):name+=('','','北','南','外','内')[lane+1]+'段'
    key=610000+k*100+serial
    n=11+index*2+int(row.face>0)
    gen=np.random.default_rng(key*17+lane*101+row.face)
    bias=int(gen.integers(97,9999999))
    lean=1 if bias%4<2 else -1
    front=HOUSES[coast]
    job='home'
    maximum=2 if coast!='E' else 3
    minlevel=1
    if row.kind in ('hall','loft','bay'):
        front=WORKSHOP
        job='works'
        maximum=3 if row.kind=='loft' else 2
    if k in BUSINESS:
        front=BUSINESS[k]
        job='court'
        maximum={31:7,32:11,33:5,34:6,35:8,36:6}[k]
        minlevel={'row':2,'corner':4,'court':3,'arcade':3}[row.kind]
        if row.kind=='row':maximum=min(maximum,4)
    choice=(serial*5+k+lane*2+int(bias//13%3))%len(front)
    skin=front[choice]
    floors=int(gen.integers(minlevel,maximum+1))
    if row.kind=='terrace':floors=1
    if COATS[skin].pitch and floors>4:
        skin=('terra','loft','hall','modern','precast')[bias%5]
    setback=.967+(.243 if bias%3==0 else .0)
    # Fix a few common structural spans. Decorative fittings and floor
    # arrangements can then vary without another copy of every wall.
    width=row.span-(.97 if coast=='E' else 1.23)
    depth=row.depth-(1.723 if row.kind not in ('arcade','corner','court') else 1.684)
    assert depth+setback<row.depth-.46
    return Premise(k,lane,n,key,bias,lean,row.kind,skin,floors,setback,width,depth,
                   name+str(n)+'号',job)

def section(q,lane,j):
    k=q.key
    coast=DIST[k].coast
    city=coast=='E'
    edge=.122 if lane.axis%2 else .116
    span=lane.half*2
    y=lane.gap;v=lane.reach
    floor=.023
    assert .8<y<v-5.
    material,colour={'N':(81,SLATE),'S':(88,ASH),'W':(82,PAVERS),'E':(82,STONEWARE)}[coast]
    if city and k%2:colour=SCORIA
    if city and k in (37,38,39,40,62):material=106;colour=SHADOW
    ramp=((-.128,edge+.004),(.137,edge+.004),(y,floor),(v,floor))
    q.put(top(material,colour,span,ramp,False))
    q.parcel(.0,.5*v,span,v,2)
    for s in (-1.,1.):
        a=Shape()
        x=(lane.half-.218)*s
        for (a0,h0),(a1,h1) in zip(ramp,ramp[1:]):
            a.strut(-81,MORTAR,(x,a0,h0-.032),(x,a1,h1-.032),.206,.078)
            a.strut(-90,BRONZE if city else GREY,(x-.119*s,a0,h0+.004),(x-.119*s,a1,h1+.004),.031,.013)
        count=int((v-y)/1.751)
        for i in range(count):
            z=y+1.751*i
            a.block(-81,tone(colour,.756),x,z,.035,.193,.051,.012)
        if y>2.45:
            xx=s*(lane.half-.098)
            count=ceil((y-.218)/1.918)
            for i in range(count+1):
                h=edge+(floor-edge)*(i/count)
                a.drum(91,SHADOW,xx,.134+(y-.218)*i/count,h-.077,.054,1.109,8)
            for h in (.21,.56,1.034):
                a.pole(91,NUT if not city else ZINC,(xx,.134,h+edge),(xx,y-.084,h+floor),.042,n=7)
        q.put(a)
    # Place lights and drains in a strip along the curb. Keep the entire
    # mouth of each approach open, including beside the end property.
    for s in (-1.,1.):
        rows=[r for r in lane.addresses if r.face==s]
        for i,r in enumerate(rows):
            dy=r.front-r.span*.5+1.068
            x=(lane.half-.267)*s
            if (i+j+k+int(s>0))%2==0 or len(rows)==1:
                outside_light(q,x,dy,int(city))
            if city and r.depth>15.:
                drainage(q,x,r.front+r.span*.5-2.037,pi*.5,1.766)
    q.checkpath('link'+str(k)+'s'+str(j),[(.0,d,h) for d,h in ramp],step=.393)
    q.shot('cross'+str(k)+'s'+str(j),.364,-2.836,.124,91.,5.14,hour=12.271)
    q.shot('lane'+str(k)+'s'+str(j),-.437,min(v*.68,y+16.732),floor,86.32,6.283,hour=16.219)
    q.shot('return'+str(k)+'s'+str(j),.2,v-.74,floor,268.476,7.24,hour=20.667)


def arcade(q,skin,width,design):
    # Street-end covered promenades. Twin beam construction, undercroft
    # lights and uplights are continued across every bay in this building.
    def make_beams():
        a=Shape()
        count=int(width/4.867)//2*2+1
        run=width-1.151
        stone=design in (0,3)
        c=skin.field if stone else skin.trim
        a.block(81 if stone else 92,c,.0,-1.168,3.044,width+.087,2.361,.267)
        a.block(90,BRONZE,.0,-2.371,2.966,width+.187,.157,.221)
        if design==2:
            for i in range(3):
                a.block(-90,BRASS,.0,-2.476,3.007+i*.073,width+.239,.038,.033)
        for i in range(count+1):
            xx=(i/count-.5)*run
            a.block(81,SLATE,xx,-2.077,.118,.492,.518,.582)
            if stone:
                a.drum(81,c,xx,-2.077,.34,.231,2.404,12,top=.169)
                for h in (.344,2.746):
                    a.block(81,c,xx,-2.077,h,.533,.527,.193)
                    a.drum(81,tone(c,.837),xx,-2.077,h+.104,.263,.112,10)
            else:
                a.block(91,c,xx,-2.077,1.573,.209,.245,2.619)
                for s in (-1.,1.):
                    a.strut(91,c,(xx,-2.077,2.183),(xx+.798*s,-2.077,2.961),.122,.123)
            if i==count:continue
            u=xx+run/count*.5
            a.block(91,SHADOW,u,-1.115,2.859,.948,.257,.107)
            a.block(-110,LAMP,u,-1.115,2.792,.926,.249,.033)
            if design==3:
                for side in (-1.,1.):
                    for j in range(7):
                        def node(ii):
                            theta=ii/7*pi*.5
                            return (u+side*(.5*run/count-.1)*cos(theta),-2.077,2.041+.92*sin(theta))
                        a.strut(81,tone(c,1.-.051*(j%2)),node(j),node(j+1),.311,.212)
        return a
    solid(q,('arccap',skin,width,design),make_beams,.0,.0,.0,.0,reuse=True)

def dry_boxes(q,x,y,lean,design):
    # Parcels and postboxes built on a single concrete plinth. The red
    # marker, folded lid and key slot are read from the branch road.
    def item():
        a=Shape()
        a.block(81,STONE,.0,.0,.017,1.531,.656,.187)
        for s in (-1.,1.):
            a.block(91,SHADOW,.526*s,.0,.409,.092,.18,.623)
        a.block(91,SHADOW,.0,.0,.729,1.479,.472,.078)
        c=(PINE,BRICK,SLATE,DRAB)[design]
        count=2+design%2
        for j in range(count):
            u=1.36*((j+.5)/count-.5)
            w=1.307/count
            a.block(91,c,u,.0,.99,w,.397,.473)
            a.block(-92,tone(c,1.374),u,-.202,.962,w-.037,.054,.354)
            a.block(-91,PITCHSTONE,u,-.235,1.118,w*.717,.017,.039)
            a.block(-90,BRASS,u+.098,-.237,.922,.039,.018,.047)
            a.block(-89,PAPER,u-.051,-.241,1.023,.148,.009,.046)
        a.block(92,SHADOW,.0,.0,1.237,1.518,.488,.072)
        a.block(-92,LIPSTICK,.59,.047,1.386,.087,.056,.237)
        return a
    solid(q,('mailstop',design),item,x,y,.0,lean*.059)

def face(t,lane,row,spec):
    h=spec.floors
    shellcoat=COATS[spec.skin]
    setback=spec.setback
    recess=lane.verge+setback
    outside=row.frame(t,lane).shift(y=setback)
    block=spec.job=='court'
    studio=spec.job=='works'
    lane_house=spec.job=='home'
    elevated=bool(shellcoat.pitch and spec.bias%4==1 and spec.width<18.)
    # The cap stops below the soffit. Keep the upper balconies independent
    # of the entrance canopy and retain the inside access door.
    balcony=h-1 if h>=3 and block and spec.bias%4==0 and spec.width>16. else -1
    b=Shell(outside,spec.code,spec.skin,spec.width,spec.depth,h,
            elevation=.085,shop=block,inner=81 if studio else 85 if block else 112,
            terrace=balcony,gable=elevated,awnings=False,
            gallery=skyrooms.CROSSINGS if spec.code in skyrooms.FLIGHTS else ())
    landuse='home' if lane_house else 'workshop' if studio else 'office'
    title=spec.name
    wing=('住家' if h<2 else '复式住宅') if lane_house else ('工坊' if studio else '临街商住楼')
    if not lane_house:wing+=' · '+' / '.join(NAMES[t] for t in tenants(spec.code,spec.key))
    b.build(landuse,title,extra=wing+' '+str(h)+'层 '+DIST[spec.key].name+
            (' 空中楼阁入口 6至8层' if b.gallery else ''))
    spec.reach=recess
    streetdress.cartouche(b.front,b,spec,spec.number)
    if block and spec.plan!='row':
        arcade(b.front,b.s,b.width,spec.bias%4)
    else:
        streetdress.canopy(b.front,b,spec)
    if block or studio:tradeplates.front(b,spec)
    streetdress.elevations(b,spec)
    streetdress.roofline(b,spec)
    coast=DIST[t.key].coast
    mat,colour={'N':(81,SCORIA),'W':(82,PAVERS),'E':(82,STONE),'S':(88,ASH)}[coast]
    side=spec.lean
    if block or studio or spec.bias%3:
        # Along the street this stone strip joins adjacent doorsteps.
        apron=row.span-.023
        off=-recess
        a=Shape()
        a.block(mat,colour,.0,off*.5-.047,-.084,apron,recess+.094,.241)
        for s in (-1.,1.):a.block(-mat,SLATE,s*(apron*.5-.148),off*.5,.04,.106,recess,.012)
        length=apron/ceil(apron/2.771)
        for i in range(1,ceil(apron/2.771)):
            a.block(-91,tone(colour,.687),i*length-apron*.5,off*.5,.04,.018,recess,.009)
        outside.put(a)
        outside.parcel(.0,off*.5,apron,recess,2)
    else:
        a=Shape()
        a.block(mat,colour,.0,-recess*.5-.047,-.058,3.459,recess+.094,.195)
        outside.put(a)
        outside.parcel(.0,-recess*.5,3.459,recess,2)
    if block:
        if spec.plan=='arcade':
            for s in (-1.,1.):
                sit(outside,s*b.width*.336,-.814,.0,(spec.bias+int(s>0))%4)
                make(outside,'planter',s*b.width*.254,-.778,var=spec.bias%6,k=10)
        else:
            for s in (-1.,1.):make(outside,'planter',s*(b.width*.5-1.27),-.802,var=(spec.bias+int(s>0))%6,k=10)
    elif studio:
        for j in range(2+int(b.width>18.)):
            make(outside,'box',side*(3.848+j*.911),-1.078,var=(spec.bias+j)%5,k=10)
    else:
        if spec.bias%3:dry_boxes(outside,side*3.573,-1.567,side,spec.bias%4)
        else:make(outside,'bench',side*3.32,-1.071,var=spec.bias%5,k=10)
        if b.width>11.16 and spec.bias%2:
            make(outside,'planter',-3.761*side,-.917,var=spec.bias%6,k=10)
    outside.checkpath(b.label+'lane',[(.0,-recess-lane.half,.023),(.0,-recess,.024),(.0,-2.46,.043),
                                      (.0,-2.03,.085),(.0,-.51,.085)])
    return b


def construct(survey,output,proof,layout=False,first=15,last=64):
    streets=sections(survey)
    drawing=Plans(output,proof,'ZStreets')
    towers={}
    if not layout:
        from sidehomes import occupy
    with (proof/'fronts.tsv').open('w') as f,(proof/'rooms.tsv').open('w') as rooms:
        print('ward','road','name','code','front','coat','floors','width','depth','east','south','ground','yaw',
              'mode','seed',sep='\t',file=f)
        for k in range(first,last+1):
            town=island_plots(drawing,k)
            serial=0
            names=set()
            for i,block in enumerate(streets[k]):
                t=block.base().frame(town)
                section(t,block,i)
                count={1:0,-1:0}
                for row in block.addresses:
                    spec=describe(k,i,serial,count[row.face],row)
                    skyrooms.prepare(spec)
                    serial+=1
                    count[row.face]+=1
                    assert spec.name not in names,(spec.name,k)
                    names.add(spec.name)
                    b=face(t,block,row,spec)
                    if b.gallery:towers[b.code]=b
                    p=b.front
                    print(k,i,spec.name,spec.code,spec.plan,b.jacket,b.levels,b.width,b.depth,
                          *np.round(b.node.at(),4),round(b.node.a*180/pi,2),spec.job,spec.bias,sep='\t',file=f)
                    if not layout:occupy(b,spec,rooms)
                    if count[row.face]==1 or serial%4==0:
                        key=str(spec.code)
                        p.shot('step'+key,.0,-spec.reach-block.half,.0,91.22,8.,hour=12.113)
                        p.shot('door'+key,.0,1.071,.0,87.,-5.272,hour=13.317)
                        if spec.floors>1:
                            b.floor(b.levels-1).shot('home'+key,.0,1.794,.0,90.632,-5.,hour=11.687)
            print(k,len(streets[k]),serial,len(drawing.b.meshes),
                  sum(len(m) for m in drawing.b.meshes),sum(drawing.b.items.values()),flush=True)
            f.flush();rooms.flush()
        if not layout:
            skyrooms.join(towers)
            drawing.end()
        else:
            print('Preview of the measured envelope only. No geometry bank written.')
            assert not list(output.glob('*.rdg'))
    print('entrances',len(drawing.ids),'leaf pages',drawing.leaves,'tests',len(drawing.tests))

if __name__=='__main__':
    src,out,qc=map(Path,sys.argv[1:4])
    construct(src,out,qc,sys.argv[4]=='survey',*map(int,sys.argv[5:]))

