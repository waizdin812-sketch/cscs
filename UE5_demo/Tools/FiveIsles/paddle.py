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
    for i,y in enumerate((-37.43,-18.56,1.92,25.83)):
        u=q.shift(end,y,0.,-pi*.5)
        u.put(top(87,ASH,3.681,[(-.12,.04),(.62,.039),(4.731,.006)]))
        u.parcel(.0,2.311,3.68,4.827,1)
        u.checkpath('paddle'+str(i),[(.0,-1.,level),(.0,4.531,.01)],step=.292)
        for sign in (-1.,1.):
            x=1.766*sign
            stick=Shape()
            for j in range(4):
                v=.09+j*1.441
                stick.drum(87,NUT,x,v,-.959,.074,1.994-v*.008,9)
                stick.drum(-96,HEMP,x,v,.816,.086,.167,9)
            for z in (.451,.929):
                stick.strut(88,CEDAR,(x,.061,z),(x,4.479,z-.038),.093,.083)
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
    walk(b.node,14.211)
    for x in (-41.21,-11.132,41.238):
        p=q.shift(x,33.611,theta=.05*sin(x))
        p.model('longpaddle',lambda:canoe(0),k=10)
        p.parcel(0,0,2.,7.)
    q.shot('pearl',-18.616,-43.117,.0,90,2,hour=9.388)
    q.shot('oars',33.146,-47.13,19.791,118,-18,hour=14.22)
    f.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'ShortOar'))

