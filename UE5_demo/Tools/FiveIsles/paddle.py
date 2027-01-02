"""Pearl nursery and the open lanes of the short-oar bazaar."""
import sys
from waterside import *
from lagoonware import goods_counter

BLUSH=srgb('c68163')

CORNFLOWER=srgb('456a89')
LAGOON=srgb('39816f')


def awning(v):
    a=Shape()
    tint=(TEAL,BLUSH,CORNFLOWER,EMBER,LAGOON,BLUE)[v%6]
    for s in (-1.,1.):
        for x in (-2.51,2.51):
            a.drum(88,NUT,x,s*1.775,-.13,.081,3.125,8)
            a.drum(96,HEMP,x,s*1.775,2.551,.098,.189,9)
            a.strut(87,ASH,(x*.715,s*1.772,2.868),(x,s*1.775,2.217),.084)
        a.block(88,TOBACCO,0,s*1.775,2.913,5.621,.143,.127)
    for j in range(13):
        x=(j-6)*.437
        left=x-.219;right=x+.219
        colour=CREAM if j%3==1 else tint
        for s in (-1.,1.):
            for i in range(4):
                l=i/4.;r=(i+1)/4.
                def cover(x0,k):return (x0,2.235*k*s,3.704-.893*k-.084*sin(k*pi))
                pts=[cover(left,l),cover(right,l),cover(right,r),cover(left,r)]
                a.face(-96,colour,pts)
                a.face(-96,colour,pts[::-1])
            a.block(-96,colour,x,2.232*s,2.672,.437,.072,.305)
            a.block(-96,colour,x,2.232*s,2.514,.357,.077,.108)
        if j%3==0:
            a.pole(-96,HEMP,(x,-1.788,2.966),(x,-1.781,2.298),.014,n=5)
            a.lathe(-97,tone(tint,1.51),(x,-1.781,2.149),[(.081,0.),(.174,.181),(.131,.317),(.031,.387)],9)
            a.drum(-123,LAMP,x,-1.781,2.13,.081,.033)
    a.block(87,ASH,0,0,3.656,5.914,.144,.153)
    return a

def artisan(p,v,key):
    goods=('珍珠','贝苗','鱼干','香料','椰子','海味','编织','面包','旧书','海钓','藤篮','杂货')[v]
    p.model(('tarp',v%6),lambda:awning(v),k=10)
    p.parcel(0.,0.,5.612,4.62,1)
    goods_counter(p,v)
    make(p,'stool',-.641,.728,pi,var=v%5)
    p.site(key,'market','短桨'+goods+'摊',0.,-2.419,.066,90,extra='集市 海货 采购 '+goods,opens=5,closes=19)
    p.site(700000+key,'desk','短桨'+goods+'摊',0.,-1.967,.059,90,extra=str(key))
    p.site(900000+key,'shifts','摊主',.487,.503,.061,-90,extra=str(key))
    p.test('stall'+str(v),0.,-1.954)
    p.test('mark'+str(v),.487,.503,.036)
    p.shot('stall'+str(v),.973 if v==0 else -.267,-2.52 if v==0 else -3.823,.033,91,-16,hour=8.47)
    p.shot('outer'+str(v),-3.711,-5.48,.039,59,-5,hour=11.521)

def nursery(q):
    # Above-ground raceways, supply valves, feed trays, and two rows of
    # shell collectors hung below floating buoys. Both working decks meet
    # the wash house and the public sampling counter without crossing water.
    for i in range(3):
        p=q.shift(33.,-34.+i*12.41)
        a=Shape()
        a.block(81,MIST,0,0,.173,24.45,8.11,.433)
        for s in (-1.,1.):
            a.block(81,MIST,0.,s*3.909,.651,24.44,.305,.941)
            a.block(81,MIST,s*12.1,.0,.651,.29,7.667,.931)
        a.block(-111,LAGOON,0.,0.,.826,23.981,7.691,.027)
        for j in range(7):
            x=-10.41+j*3.44
            a.pole(91,BRONZE,(x,-4.041,1.126),(x,4.087,1.126),.042,n=6)
            for k in range(7):
                y=(k-3)*1.067
                a.pole(-96,BRAID,(x,y,1.125),(x,y,.389),.013,n=5)
                a.globe(-114,ORANGE if (i+j)%2 else WHITE,(x,y,.827),.172,n=7,rows=4)
                for n in range(3):a.globe(-94,STRAW,(x,y,.457+n*.081),.102,n=5,rows=3)
        a.pole(91,BLUE,(-12.497,-4.143,.371),(-12.497,4.133,.371),.153)
        a.pole(91,BLUE,(-12.497,.0,.365),(-12.497,.0,1.349),.159)
        a.pole(91,BLUE,(-12.497,.0,1.343),(-11.62,.0,1.343),.159)
        p.put(a)
        p.parcel(0.,0.,25.111,8.37)
        p.checkpath('culture'+str(i),[(-11.36,5.985,.0),(11.47,5.985,.0)])
    q.site(4292,'industry','南珠贝苗场',18.905,-29.269,.021,0,extra='珍珠 养殖 贝苗')
    q.shot('raceways',19.123,-41.32,.0,46,-6,hour=16.114)

def public_deck(q):
    # The road ditch crosses the pearl stalls. Keep their old addresses,
    # the till positions and the awnings. The floor is supported to the
    # bottom of the swale, with crossings to the road and the pearl shop.
    from walklinks import top
    start,end=-30.61,-8.52
    a,b=-43.61,35.88
    level=.036
    panel=Shape()
    panel.block(88,CEDAR,0.,0.,level-.102,(end-start)/4.,(b-a)/16.,.204)
    for j in range(5):
        x=(j-2)*1.105
        panel.block(87,NUT,x,.0,-.252,.182,4.973,.22)
    letters=Shape()
    for j in range(24):
        y=(j-11.5)*.207
        letters.block(-88,tone(ASH,.601+.053*((j*7)%5)),.0,y,level+.006,5.519,.201,.012)
        for s in (-1.,1.):
            letters.drum(-91,BRONZE,s*2.647,y,level+.012,.014,.007,6)
    deck=q.b.family('pearl.walk',lambda:panel)
    boards=q.b.family('pearl.trim',lambda:letters)
    for i in range(4):
        x=start+(i+.5)*(end-start)/4.
        for j in range(16):
            y=a+(j+.5)*(b-a)/16.
            q.put(deck,x,y)
            q.put(boards,x,y,k=13,hard=False,tint=(.93+.055*((j+i)%3),)*3)
            q.put(deck,x,y,k=11,flag=1,hard=False)
    q.parcel((start+end)*.5,(a+b)*.5,end-start,b-a,4)
    post=Shape()
    post.drum(87,NUT,.0,.0,-1.37,.156,1.347,9)
    post.drum(-91,BRONZE,.0,.0,-.413,.177,.152,9)
    pile=q.b.family('pearl.pier',lambda:post)
    for i in np.linspace(start+.28,end-.28,5):
        for j in np.linspace(a+.2,b-.2,17):q.put(pile,i,j,k=10,hard=False)
    # Each opening meets a different tangent on the curved high street.
    # Keep the end posts off the kerb even at the westmost approach.
    for i,(y,reach) in enumerate(((-37.43,5.77),(-18.56,6.184),(1.92,5.51),(25.83,3.166))):
        u=q.shift(end,y,0.,-pi*.5)
        u.put(top(87,ASH,3.681,[(-.12,.043),(.62,.047),(reach,.071)]))
        u.parcel(.0,reach*.5,3.68,reach+.12,1)
        u.checkpath('paddle'+str(i),[(.0,-1.,level),(.0,reach+.441,.078)],step=.292)
        for sign in (-1.,1.):
            x=1.766*sign
            stick=Shape()
            outer=reach-.482
            for v in np.linspace(.09,outer,1+math.ceil(outer/1.526)):
                stick.drum(87,NUT,x,v,-.959,.074,1.994+v*.004,9)
                stick.drum(-96,HEMP,x,v,.816+v*.004,.086,.167,9)
            for z in (.451,.929):
                stick.strut(88,CEDAR,(x,.061,z),(x,outer,z+.024),.093,.083)
            u.put(stick)
    # A rope guard along the open edge stops short of each approach.
    for left,right in ((a+.13,-39.391),(-35.455,-20.511),(-16.63,-.036),(3.931,23.846),(27.81,b-.14)):
        m=Shape()
        n=max(2,math.ceil((right-left)/2.213))
        for v in np.linspace(left,right,n+1):
            m.drum(87,NUT,end-.245,v,-.431,.101,1.479,9)
            m.drum(-91,BLUE,end-.245,v,1.027,.112,.056,9)
        for z in (.484,.934):m.pole(87,HEMP,(end-.245,left,z),(end-.245,right,z),.036,n=7)
        q.put(m)
    q.shot('market_entrance',-3.749,-36.498,.097,183.,-8,hour=9.22)
    q.shot('market_bay',-20.41,-37.518,.061,61.,-7,hour=9.26)

def boatyard(q):
    # A repair bench and the drying racks share a wing of the market deck.
    # The promenade down the middle remains clear to the last row of shops.
    yard=q.shift(-35.13,29.681)
    base=Shape()
    base.block(88,NUT,.0,.0,-.176,9.044,12.398,.394)
    for j in range(49):
        base.block(-87,tone(CEDAR,.861+.061*((3*j)%6)),.0,(j-24)*.253,.023,9.031,.246,.033)
    for x in (-4.319,-2.15,.0,2.136,4.287):
        for y in (-5.986,.0,5.986):
            base.drum(87,TOBACCO,x,y,-2.35,.139,2.172,8)
        base.block(88,ASH,x,0.,-.434,.172,12.357,.218)
    yard.put(base)
    yard.parcel(0.,0.,9.04,12.39,4)
    roof=Shape()
    for sign in (-1.,1.):
        for x in (-3.43,3.43):
            z=3.448-.107*x
            y=4.698*sign
            roof.block(87,NUT,x,y,z*.5,.183,.183,z)
            roof.strut(88,CEDAR,(x,y,z-.813),(x,y-sign*.776,z-.149),.129,.133)
            roof.strut(88,ASH,(x,y,z-.931),(x*.764,y,z-.107*x*(-.236)-.052),.105,.116)
            roof.block(91,BRONZE,x,y,.129,.197,.198,.258)
            for i in range(3):roof.block(-96,HEMP,x,y,2.193+i*.038,.205,.202,.031)
        roof.strut(87,NUT,(-3.739,sign*4.698,3.848),(3.739,sign*4.698,3.048),.181,.163)
        roof.block(88,TOBACCO,sign*3.43,.0,3.577-.367*sign,.134,10.49,.153)
    for j in range(9):
        y=(j-4)*1.172
        roof.strut(88,NUT,(-3.967,y,4.137),(3.967,y,3.289),.107,.128)
    for j in range(31):
        y=(j-15)*.349
        roof.strut(98,tone(LAGOON,.94+.079*(j%3)),(-4.075,y,4.221),(4.075,y,3.349),.35,.046)
        roof.strut(-91,BRONZE,(-4.075,y+.168,4.249),(4.075,y+.168,3.377),.028,.061)
    yard.put(roof)

    def cradle(p,variant,rise):
        hull=Shape()
        long=variant<2
        w=.508 if long else .731
        # Feet and rubber-lined V blocks touch the keel where the two
        # bunks cross it, not at the higher bow and stern.
        yoke=1.478 if long else 1.119
        bottom=rise+(.027 if long else .029)
        for y in (-yoke,yoke):
            hull.block(87,TOBACCO,.0,y,bottom-.078,2.*w+.45,.211,.16)
            for side in (-1.,1.):
                x=side*w
                hull.strut(87,ASH,(x*.699,y,bottom-.039),(x*1.138,y,.042),.136,.139)
                hull.strut(86,CHAR,(x*.364,y,bottom-.013),(x*.947,y,bottom+.148),.124,.052)
                hull.block(91,BRONZE,x*1.135,y,.024,.214,.285,.048)
        hull.block(87,CEDAR,0,0,bottom-.103,.102,2*yoke,.102)
        p.put(hull)
        p.model(('canoestand',variant),lambda:canoe(variant),z=rise,k=10)
        p.parcel(0,0,2.*w+.48,7.12 if long else 5.706)

    cradle(yard.shift(.471,.0,.042),1,.628)
    cradle(q.shift(-13.689,31.613,.052,-.167),2,.467)
    cradle(q.shift(-26.477,31.038,.052,.23),0,.316)
    trim=Shape()
    # Spare blades, heel rests, striped hafts and a shallow tool shelf.
    for z in (.216,1.881):
        trim.block(87,NUT,-3.443,-.041,z,.107,9.41,.141)
    for j in range(10):
        y=-3.351+j*.719
        length=1.952+.094*(j%4)
        tint=(LAGOON,ASH,BLUSH,CORNFLOWER,HEMP)[j%5]
        trim.pole(-87,tone(ASH,.94),(-3.252,y,.551),(-3.291,y,length+.164),.039,n=8)
        trim.strut(88,tint,(-3.235,y,.184),(-3.25,y,.782),.218,.068)
        trim.strut(-88,CREAM,(-3.235,y,.331),(-3.24,y,.392),.22,.074)
        trim.pole(-87,NUT,(-3.291,y-.099,length+.16),(-3.291,y+.099,length+.16),.042,n=8)
        for v in (y-.099,y+.099):
            trim.pole(-91,BRONZE,(-3.434,v,1.907),(-3.162,v,1.907),.021,n=6)
    trim.block(87,ASH,-2.689,.0,.822,.811,4.163,.131)
    for side in (-1.,1.):
        for a in (-1.,1.):
            trim.block(87,NUT,-2.689+a*.307,side*1.764,.443,.107,.121,.87)
        trim.block(88,CEDAR,-2.677,side*1.774,.291,.66,.084,.089)
    for j,tint in enumerate((BLUE,HEMP,LACQUER)):
        y=-1.56+j*.374
        trim.drum(-91,BRONZE,-2.659,y,.889,.154,.287,n=15)
        trim.drum(-97,tint,-2.659,y,.917,.161,.185,n=15)
        trim.drum(-97,tint,-2.659,y,1.176,.134,.002,n=15)
        trim.pole(-87,ASH,(-2.659,y,1.17),(-2.673,y+.135,1.408),.019,n=7)
    for j in range(5):
        trim.lathe(-96,HEMP,(-2.731,.923,.888+.028*j),
                   [(.24,0.),(.273,.016),(.25,.035),(.221,.019),(.24,.0)],14)
    yard.put(trim,k=13)
    q.checkpath('craft',[(-19.137,25.915,.045),(-17.394,28.536,.045),(-19.139,35.114,.045)])
    q.checkpath('finish',[(-19.134,25.904,.05),(-32.895,25.904,.05),
                          (-32.895,33.576,.05),(-36.41,33.576,.05),(-36.41,29.399,.05)])
    q.shot('boater',-12.178,25.57,.043,111,-6,hour=11.36)
    yard.shot('bench',2.281,-3.894,.046,123,-9,hour=15.242)
    q.shot('cut',-3.749,28.463,.076,175,-7,hour=12.4)

def main(f):
    q=hamlet(f,'短桨市集',pi*.5)
    public_deck(q)
    for j in range(2):
        for i in range(6):
            p=q.shift(-12.64-13.81*j,-33.741+10.81*i,theta=(.5-j)*pi+.025*sin(i*5.344))
            artisan(p,j*6+i,4270+6*j+i)
    q.checkpath('fair',[(-19.132,-41.67,.0),(-19.132,34.26,.0)])
    a=Shape()
    for x in (-15.64,-22.811):
        a.drum(88,NUT,x,-40.,-.134,.199,4.37,9)
        a.drum(96,HEMP,x,-40.,3.044,.216,.35)
    a.block(87,CEDAR,-19.131,-40.,3.758,9.63,.331,.327)
    q.put(a)
    q.sign(296,'短桨市集','南珠 · 每日早集',-19.132,-40.349,3.72,5.689,.97,0,bg='235851')
    q.site(4282,'market','短桨市集',-19.135,-40.039,.011,90,extra='珍珠 贝苗 鱼干 赶集',opens=5,closes=19)
    nursery(q)
    b=Shell(q.shift(-34.88,-19.72,theta=pi*.5),4283,'pier',25.633,12.11,shop=True).build(
        'workshop','拾贝行',297,'海珠分级 · 串珠',extra='珍珠 首饰 鉴别',hours=(7,18))
    checkout(b.front,4.376,3.952,v=2)
    for j in range(3):
        for s in (-1.,1.):rack(b.front,'jewel',s*(2.311+j*3.412),8.416,v=j)
    for i in range(4):
        make(b.front,'repair',-9.416+2.283*i,2.59,var=i)
        make(b.front,'stool',-9.416+2.283*i,3.56,var=i)
    b=Shell(q.shift(19.457,20.86,theta=-pi*.5),4284,'stilt',20.379,16.32,inner=88,yard=True).build(
        'meal','桨尾排档',298,'潮灶 · 贝汤',extra='海鲜 海味 小吃',hours=(6,23))
    for side in (-1.,1.):
        for i in range(2):
            for j in range(3):dining(b.front,side*(2.384+i*4.692),3.361+j*4.544,.0,'chair',j,4)
    walk(b.node,18.388)
    b.node.checkpath('supper',[(0.,-18.94,.078),(0.,-.75,.053)])
    boatyard(q)
    q.shot('pearl',-18.616,-43.117,.0,90,2,hour=9.388)
    q.shot('oars',33.146,-47.13,19.791,118,-18,hour=14.22)
    f.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'ShortOar'))

