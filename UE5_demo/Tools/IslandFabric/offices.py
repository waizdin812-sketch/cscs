"""Rooms assembled around the actual working clearances of their contents.
The public face of each enclosure is -Y. All doors are clear openings.
"""
from workrooms import *
from ergonomics import computer,worktop,task_seat,Alloy,Graphite,Powder,Denim,Black,tube,chassis,island_table
from apartments import opening,partition

def jambs(r,length,depth,hand=1,wall=True):
    # Transom and sliding pocket on the aisle side, corner with a full-height window.
    x=length/2
    y=depth/2
    left=(length-1.466)*.5
    g,d=r.fixed,r.close
    line=r.at(flip=hand)
    glassline(line.at(-x+left/2,-y),left,3.021)
    glassline(line.at(x-left/2,-y),left,3.021)
    line.fixed.box(20,Graphite,(0,-y,2.395),(1.484,.131,.113))
    line.fixed.face(18,Glass,[(-.733,-y,2.442),(.733,-y,2.442),(.733,-y,2.978),(-.733,-y,2.978)],normal=(0,-1,0))
    line.fixed.box(20,Graphite,(0,-y,2.986),(1.506,.119,.079))
    line.close.box(9,Alloy,(.721,-y+.108,2.407),(2.96,.091,.055))
    # The retracted panel parks on the solid end. Its pull remains outside the opening.
    line.fixed.face(18,Glass,[(.756,-y+.087,.04),(2.16,-y+.087,.04),(2.16,-y+.087,2.375),(.756,-y+.087,2.375)],normal=(0,-1,0))
    line.close.box(20,Graphite,(.764,-y+.092,1.209),(.044,.044,2.337))
    tube(line.close,9,Steel,(.818,-y+.053,.781),(.818,-y+.053,1.398),.014)
    for z in (.817,1.357):line.close.box(9,Alloy,(.818,-y+.075,z),(.045,.056,.022))
    for side in (-1,1):
        if wall and side==hand:
            line.fixed.box(3,Bone,(x*side,0,1.506),(.136,depth,3.012))
            line.close.box(4,Oak,((x-.078)*side,0,.06),(.024,depth,.12))
        else:glassline(line.at(x*side,0,pi/2),depth,3.021)
    if wall:
        g.box(3,Paper,(0,y,1.504),(length,.144,3.008))
        d.box(4,Oak,(0,y-.08,.064),(length,.021,.128))
    else:glassline(r.at(0,y),length,3.021)
    # A perimeter header takes the blinds, return-air grilles and light fittings.
    for s in (-1,1):
        g.box(20,Powder,(x*s,0,3.046),(.167,depth+.15,.107))
        g.box(20,Powder,(0,y*s,3.046),(length-.17,.167,.107))
    g.box(41,Paper,(0,0,3.116),(length+.137,depth+.137,.082),omit=(3,))
    ceiling(d,3.127,0,-.21)

def guest_seat(r):
    # Continuous bent steel frame, suspended toe rather than a four-leg seat.
    g,d=r.fixed,r.close
    for s in (-1,1):
        x=.232*s
        path=[(x,-.225,.02),(x,.193,.02),(x,.231,.046),(x,.225,.341),
              (x,.198,.381),(x,-.151,.397),(x,-.208,.458),(x,-.246,.846)]
        g.rail(20,Alloy,path,[(.017*cos(a),.017*sin(a)) for a in np.linspace(0,2*pi,7)],(1,0,0))
        d.box(26,Black,(x,.143,.018),(.043,.079,.034))
        d.box(26,Black,(x,-.182,.018),(.043,.079,.034))
    tube(g,20,Alloy,(-.232,-.225,.021),(.232,-.225,.021),.017)
    padded(g,Denim,(0,.017,.433),(.475,.447,.095),.016)
    padded(g,Felt,(0,-.222,.712),(.486,.099,.296),.018,.12)

def training(r):
    """Orientation room. Two rows face a board and the instructor can stand at its side."""
    g,b=r.fixed,r.close
    jambs(r,5.48,5.26)
    g.box(20,Graphite,(-.449,2.47,1.689),(3.351,.114,1.821))
    screen_insert(r.at(-.449,2.405),1.692,3.21,1.697,8)
    for k in [-1,1]:
        for j in range(2):
            x=k*1.443;y=.967-j*1.476
            table(r.at(x,y),1.952,.574,.743,Ash)
            for s in [-1,1]:
                seat=r.at(x+.47*s,y-.622)
                if (s==k and not j) or (k<0 and j and s>0):seat.post('listen',j)
                guest_seat(seat)
            book(b,x-.467,y,.746,Clay,.229,.249,.019)
            if j:mug(b,x+.41,y,.746,Teal)
    # Sloping lectern with open storage; don't obstruct the presentation.
    for s in [-1,1]:
        g.box(6,Oak,(1.916+.287*s,2.044,.514),(.059,.513,1.02))
        b.box(4,Ash,(1.916,2.044,.502+s*.328),(.569,.446,.038))
    g.box(6,Oak,(1.916,1.789,.552),(.607,.053,1.036))
    g.box(6,Ash,(1.916,2.044,1.037),(.738,.638,.055),[(1,0,0),(0,.981,-.194),(0,.194,.981)])
    r.at(1.079,1.943,pi-.326).post('present')

def project(r):
    """Two CAD stations and a pinned review wall in one glazed room."""
    jambs(r,5.124,4.809,-1)
    g,d=r.fixed,r.close
    for j in (-1,1):
        x=j*.894
        desk=r.at(x,1.449)
        h=worktop(desk,1.748)
        computer(desk,h,8 if j<0 else 1,True)
        task_seat(desk.at(-.012,-.663).post('drawing' if j<0 else 'type',int(j>0)),
                  Teal if j<0 else Denim,True)
        chassis(desk)
        cupboard(r.at(2.149*j,-.417,-j*pi/2),1.424,.539,.749,2,Oak,True)
    g.box(23,Canvas,(-2.466,.332,1.715),(.056,2.126,1.247))
    for i in range(3):
        side=r.at(-2.417,-.239+i*.614,pi/2)
        side.close.box(22,Paper,(0,0,1.609),(.54,.02,.721))
        from interior_bays import drawing
        drawing(side.at(0,-.014),.452,.295,[1,8,19][i],1.583)

def records(r):
    """Open records aisle with half-height filing banks and a high work counter."""
    g,b=r.fixed,r.close
    for sign in [-1,1]:
        shelf(r.at(sign*1.223,1.93),2.263,2.433,'archive')
        cupboard(r.at(sign*2.056,.213,-sign*pi/2),2.717,.541,1.327,5,Sea,True)
    g.box(3,Bone,(0,2.238,1.505),(4.863,.133,3.012))
    height=worktop(r.at(-.159,-.43),1.648,False)
    book(b,-.423,-.47,height,Teal)
    book(b,.106,-.377,height,Clay)
    r.at(-.231,-1.01).post('file')
    tasklight(b,-.751,-.263,height,iron)
    ceiling(b,3.557)

def copier(r):
    """A print room with feeder, paper cassettes, output gap and work bench."""
    g,d=r.fixed,r.close
    partition(r,0,1.035,3.916,2.786)
    cupboard(r.at(.287,.58),2.779,.728,.876,4,Ash,True)
    shelf(r.at(1.322,.529,z=.896),1.021,1.527,'store')
    for x in [-.782,-.175]:
        for j in range(4):book(d,x,.519,.903+.049*j,Paper,.464,.342,.049)
    g.box(20,Graphite,(-1.557,.419,.079),(.73,.809,.127))
    g.box(26,Bone,(-1.557,.419,.469),(.734,.849,.697))
    for j in range(3):
        z=.249+j*.216
        g.box(26,Paper,(-1.557,-.016,z),(.716,.072,.209))
        d.box(26,Graphite,(-1.557,-.058,z+.057),(.209,.021,.036))
    g.box(20,Graphite,(-1.557,.721,.948),(.693,.216,.262))
    g.box(26,Ink,(-1.27,.401,.954),(.154,.717,.277))
    g.box(26,Bone,(-1.554,.419,1.122),(.764,.843,.103))
    g.box(26,Ink,(-1.694,.438,1.236),(.388,.739,.119))
    d.box(26,Graphite,(-1.358,-.056,1.16),(.333,.138,.195))
    screen_insert(r.at(-1.358,-.132),1.166,.296,.149,5)
    r.at(-1.443,-.627,.089).post('copy',1)
    book(d,-1.654,.211,.821,Paper,.319,.399,.023)
    d.box(20,Alloy,(-.083,.936,1.572),(1.643,.074,.066))
    for i in range(4):
        x=-.832+i*.267
        tube(d,22,Paper,(x,.887,1.557),(x+.144,.105,1.091),.068)
    ceiling(d,3.56,0,.27)

def acoustic(r):
    """A quiet wall-facing bank with side returns and its own power spine."""
    g,d=r.fixed,r.close
    for i in range(3):
        x=(i-1)*1.503
        place=r.at(x,.011)
        h=worktop(place)
        computer(place,h,[10,11,23][i])
        seat=place.at(-.012,-.663) if i!=1 else place.at(.012,-.807,.096)
        if i!=1:seat.post('type' if i==0 else 'mouse')
        task_seat(seat,Denim,True)
        if i==1:chassis(place)
    for j in range(4):
        x=1.503*(j-1.5)
        g.box(23,Felt,(x,-.281,.953),(.071,1.614,1.856))
        g.box(20,Alloy,(x,-.281,.051),(.125,1.653,.075))
    g.box(23,Denim,(0,.488,.928),(4.601,.109,1.856))
    d.box(9,Steel,(0,.432,.72),(4.5,.102,.134))
    ceiling(d,3.566)

def models(r):
    """Landscape model and the roll drawers underneath it."""
    g,d=r.fixed,r.close
    r.at(.786,-1.103,.147).post('review',1)
    for s in (-1,1):cupboard(r.at(s*.798,0),1.541,1.127,.901,2,Clay,True)
    g.box(6,Ash,(0,0,.953),(3.381,1.307,.095))
    g.box(0,Paper,(.113,.0,1.036),(2.939,1.147,.073))
    for sign in (-1,1):
        for i in range(6):
            x=(i-2.5)*.467+.116
            y=sign*.279
            h=[.227,.334,.146,.381,.294,.077][i if sign<0 else 5-i]
            d.box(22,Bone,(x,y,1.075+h/2),(.296,.29,h))
            d.box(22,Paper,(x+.069,y-.057,1.075+h),(.131,.183,h*.24))
    for i in [-1,1]:
        d.box(9,Steel,(i*1.597,0,1.215),(.029,1.316,.478))
    ceiling(d,3.558)

def session(r):
    """A curved collaboration table on twin pedestal bases."""
    g,b=r.fixed,r.close
    for sign in [-1,1]:
        x=sign*.805
        lathe(g,20,Graphite,(x,0,0),[(.381,.012),(.364,.053),(.176,.073),(.14,.566),(.218,.696),(.324,.704)],12)
    ring=[(1.678*cos(x),.819*sin(x)) for x in np.arange(20)*pi/10]
    from ergonomics import shell
    shell(g,6,Oak,[[(x,y,z) for x,y in ring] for z in (.704,.766)])
    for i,(x,y,a) in enumerate([(-.863,-.819,-.442),(.057,-1.12,.11),(.953,-.832,.639),(1.952,.04,1.57),(.864,.868,2.65),(-.31,1.093,3.376),(-1.349,.597,3.842)]):
        seat=r.at(x,y,a)
        if i in (1,3,5):
            # A clear gap for the knees at the edge of the ellipse.
            seat=r.at(x*1.065,y*1.081,a).post('discuss' if i==5 else 'listen',int(i==3))
        guest_seat(seat)
        if i%2:mug(b,.597*x,.54*y,.767)
    b.box(26,Graphite,(0,0,.781),(.373,.286,.033))
    for j in (-1,1):tube(b,20,Steel,(0.,j*.134,.782),(.012,j*.237,.837),.012,6)
    ceiling(b,3.534)
    b.box(23,Felt,(0.,0.,.008),(4.872,3.03,.015),omit=(-3,))

def server(r):
    jambs(r,5.08,4.516)
    g,b=r.fixed,r.close
    for i in (-1,1):
        shelf(r.at(2.098*i,.167,-i*pi/2),2.231,2.032,'archive')
        x=i*.738
        for s in [-1,1]:
            g.box(20,Alloy,(x+.327*s,1.524,1.014),(.047,.971,2.024))
        g.box(26,Black,(x,1.564,1.013),(.633,.866,1.96))
        for j in range(12):
            z=.206+j*.143
            g.box(20,Graphite,(x,1.108,z),(.577,.069,.125))
            for k in (-1,1):
                b.box(9,Steel,(x+.248*k,1.062,z),(.039,.042,.086))
            if j<10:b.box(12,Teal,(x-.179,1.064,z),(.049,.023,.015))
        work=r.at(x,-.351)
        computer(work,worktop(work),11)
        seat=work.at(-.012,-.663)
        if i<0:seat.post('mouse')
        task_seat(seat,Denim)
        
def bench(r):
    island_table(r,style=0)
    ceiling(r.close,3.51,span=2.433)

def engineering(r):
    island_table(r,style=2)
    ceiling(r.close,3.578,span=2.331)

from drawings import flatfile
from returns import folio,buffet,checkbench
special={'flatfile':flatfile,'cad':bench,'project':project,'files':records,'printer':copier,'pods':acoustic,'scale_model':models,
         'folio':folio,'buffet':buffet,'checkbench':checkbench,
         'training':training,'session':session,'engineering':engineering,'server':server}
