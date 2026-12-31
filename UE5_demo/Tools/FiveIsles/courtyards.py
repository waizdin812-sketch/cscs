"""Two dense, inhabited neighbourhoods. The industrial viaduct, shared
laundry and rooftop header tanks are distinct from the drainage channel,
boat landings and salt-eaten timber floors of the southern quarter.
"""
import sys
from waterside import *
from retail import dispenser

SLAG=srgb('746763')
RUST=srgb('935034')
GALV=srgb('717b79')
DIRTY=srgb('b1ac92')
GRAYBLUE=srgb('486074')

def header(v):
    tank=Shape()
    c=(BLUE,GALV,CREAM,GRAYBLUE)[v%4]
    for s in (-1,1):
        for t in (-1,1):
            x=s*.491;y=t*.49
            tank.block(91,SLAG,x,y,-.36,.117,.117,1.393)
            tank.strut(91,SLAG,(x,-y,-.966),(x,y,.16),.049)
    tank.block(91,RUST,.0,.0,.264,1.37,1.376,.103)
    tank.drum(92,c,0,0,.315,.641,1.14,18)
    for j in range(7):
        tank.drum(-91,tone(c,.813),0.,.0,.397+j*.158,.661,.052,18)
    tank.drum(92,c,0.,.0,1.455,.64,.216,18,.305)
    tank.drum(91,BLACK,0.,.0,1.67,.318,.065,14)
    tank.drum(91,GALV,.711,.0,-.921,.034,1.738,8)
    tank.pole(91,GALV,(.44,0,.795),(.722,0,.795),.038,n=8)
    return tank

def washing(v):
    a=Shape()
    def r(t):return (-3.+6*t,0.,2.76-.271*sin(t*pi))
    for j in (-3,3):
        a.drum(91,RUST,j,0.,-.266,.037,3.118,8)
        a.drum(-91,GREY,j,0.,-.226,.093,.432,8)
    for j in range(10):a.strut(-91,GRAYBLUE,r(j*.1),r((j+1)*.1),.013)
    for i in range(8):
        t=(i+.53)/8.
        x,y,z=r(t)
        shirt=i%3==0
        h=.833 if shirt else .971+.24*cos(2*i)
        colour=FABRIC[(i+v)%8]
        for j in range(7):
            def row(k,low=False):
                p=k/7.
                return (x-.31+p*.62,.047*sin(15*p+i)+(.097*cos(4*i) if low else .0),z-(h-.094*sin(5*p+i) if low else .0))
            a.face(-96,tone(colour,1.+.05*sin(i+j)),[row(j),row(j+1),row(j+1,True),row(j,True)])
        for sign in (-1,1):
            a.block(-87,ASH,x+.261*sign,0.,z+.017,.016,.037,.114)
            if shirt:a.block(-96,colour,x+.339*sign,.013,z-.209,.133,.02,.289,.396*sign)
    return a

def patchwork(b,value):
    yard=b.front
    left=-.5*b.width;right=-left
    color=swatch(value)
    a=Shape()
    e=2.711
    side=-1 if value%2 else 1
    c=FABRIC[(value+3)%8]
    for n in range(8):
        a.block(-92,tone(c,1.-.144*(n%2)),(n-3.5)*.524,-.993,e+.114*sin(.7*n),.564,1.856,.059)
    for sign in (-1,1):
        x=sign*2.049
        a.pole(91,GALV,(x,-1.817,-b.elevation-.184),(x,-1.817,e+.111),.039,n=7)
        a.strut(91,RUST,(x,-.081,e+.012),(x,-1.826,e+.012),.072,.067)
        a.strut(91,GALV,(x,-1.803,2.145),(x,-1.219,e-.011),.038)
    for n in range(15):
        y=.492+n*.379
        if y>b.depth-.587:continue
        a.block(-92,tone(SLAG,.821+.211*cos(n)),side*(right+.19),y,.566,.048,.408,.92+.317*cos(n))
        a.block(-91,RUST,side*(right+.227),y,.813,.031,.031,1.367)
    if value%3:
        a.block(91,GRAYBLUE,side*(right-.496),-.215,1.987,.633,.188,.758)
        a.block(-91,CREAM,side*(right-.496),-.314,2.021,.42,.017,.297)
        for n in range(7):a.block(-91,BLACK,side*(right-.496),-.314,1.673+.026*n,.492,.017,.017)
        a.drum(91,GREY,side*(right-.491),-.273,.031,.034,1.693,6)
    if b.jacket=='rust':
        for j in range(10):
            x=left+.274+j*.241
            h=2.784+.23*sin(j*1.618)
            a.block(-92,tone(RUST,1.+.282*sin(j)),x,b.depth+.252,h*.5,.235,.064,h)
    yard.put(a)
    if value%3!=2:
        top=b.s.pitch*.5*min(b.depth,b.width)
        yard.model(('header',value%4),lambda:header(value%4),side*1.589,b.depth*.451,b.levels*RISE+top-.319,.0,10)
    if value%2==1:
        make(yard,'crate',left+.737,1.233,.0,var=value%4)
    else:make(yard,'basket',left+.871,1.321,-.193,var=value%5)

def life(b,v):
    p=b.front
    l=-b.width*.5;r=-l;d=b.depth
    # Four floor plans rotate jobs within the home while keeping the
    # shared entrance and route to the rear room clear.
    t=v%4
    if t==0:
        divide(p,l,d-3.266,r,d-3.266,[(r,1.692)],colour=DIRTY,trim=ASH,leaf=1)
        pieces(p,[('cot',l+1.183,d-1.639),('cot',r-1.219,d-1.619),('.sink',l+.594,3.291,-1),
                  ('bench',r-.619,3.44,1),('shelf',r-.493,1.609,1),('stool',l+1.644,3.56)])
        p.checkpath('yardbed'+str(b.code),[(.0,1.31,.0),(.0,d-1.971,.0)])
    elif t==1:
        pieces(p,[('bunks',l+1.124,d-1.971),('case',r-.497,d-1.598,1),('cot',1.144,d-1.519),
            ('.range',r-.579,1.413,1),('.sink',r-.589,2.84,1),('bench',l+.773,3.137,-1),('.rug',.033,3.812,1,v%5)])
    elif t==2:
        divide(p,l+2.927,3.044,l+2.927,d,[(2.186,1.626)],colour=DIRTY,trim=CHAR,leaf=-1)
        pieces(p,[('single',l+1.536,d-1.858),('coat',l+.532,3.91,-1),
            ('meal',r-1.62,4.526),('stool',r-1.61,5.289),('stool',r-1.618,3.63,2),
            ('.larder',r-1.114,d-.588),('.sink',r-2.523,d-.588)])
    else:
        pieces(p,[('repair',l+.697,d-2.628,-1),('stool',l+1.408,d-2.182),('cot',r-1.726,d-1.764),
            ('locker',l+1.51,d-.571),('bench',r-.694,2.552,1),('.sink',l+.623,3.166,-1)])
    if d>8.46:
        light(p,1.437,d-1.731,3.021,'tube')
    light(p,-.3,2.78,3.057,'lamp' if v%2 else 'tube')
    p.checkpath('yard'+str(b.code),[(0,1.426,0),(0,3.02,0)])
    if v%7==1:p.shot('shack'+str(b.code),0.,1.414,.0,96,-9,hour=11.+v%6)

def shared(b,kind,v):
    p=b.front;d=b.depth
    r=b.width*.5
    left=-r+.769;right=r-.769
    if kind=='wash':
        for j in range(4):
            for s in (-1.,1.):
                detail(p,'washer',s*right,2.343+1.687*j,s*pi*.5,v%4)
        for x in (-2.,-.684,.684,2.):detail(p,'sink',x,d-.53)
        pieces(p,[('bench',-1.954,4.311,1),('basket',-2.178,6.341),('basket',1.791,4.738)])
    elif kind=='kitchen':
        galley(p.shift(0,d-4.261),b.width-.278,4.261,v)
        for sign in (-1.,1.):
            dining(p,sign*2.897,3.471,var=v%4,people=4)
            make(p,'shelf',sign*right,6.041,sign*pi*.5)
    elif kind=='cobbler':
        rack(p,'shoes',left,2.645,-pi*.5,v)
        rack(p,'shoes',left,5.212,-pi*.5,v+1)
        make(p,'repair',2.11,5.637,pi*.5,var=v)
        pieces(p,[('stool',1.526,5.577),('bench',right,2.621,1),('desk',1.214,d-.714),('chair',2.512,d-1.337)])
    elif kind=='medic':
        divide(p,-r,6.532,r,6.532,[(r,1.671)],colour=ICE,trim=TEAL,leaf=1)
        for j in (-1,1):
            make(p,'cot',2.36*j,d-2.21,0.,var=2)
            make(p,'curtain',1.219*j,d-2.214,pi*.5,var=3)
        rack(p,'medicine',right,2.53,pi*.5,v)
        pieces(p,[('desk',2.074,4.745),('bent',2.147,5.461,2),('bench',left,3.342,-1),('.sink',left,5.738,-1)])
        p.checkpath('clinic'+str(b.code),[(0.,2.4,0),(.0,8.54,0)])
    elif kind=='market':
        checkout(p,2.717,4.138,v=v)
        for i in range(3):
            rack(p,('fruit','bread','fish')[i],left,2.374+2.623*i,-pi*.5,v)
        pieces(p,[('.ice',3.177,d-.651),('crate',1.611,d-1.415),('basket',3.454,6.511)])
    elif kind=='tap':
        for j in range(4):
            g=header(j)
            p.put(g,(j-1.5)*2.12,d-2.683,.937,k=13,dry=True)
            t=Shape()
            t.pole(91,TEAL,(.0,-.429,1.146),(.0,-2.428,1.146),.093,n=10)
            t.globe(91,CORAL,(.0,-2.371,1.21),.162,9)
            p.put(t,(j-1.5)*2.12,d-2.683,k=13,dry=True)
        pieces(p,[('repair',left,3.048,-1),('supply',right,3.483,1)])
    for j in (-1,1):light(p,j*2.372,4.13,3.079,'tube')
    light(p,0.,d-2.17,3.042,'lamp')
    p.checkpath('neighbours'+str(b.code),[(0.,1.428,0),(.0,4.673,0)])
    p.shot('common'+str(b.code),0.,1.047,.0,77,-7,hour=14.4)


def drain(p):
    for side in (-1,1):
        c=p.shift(29.*side)
        f=p.plans
        f.record('basement',43,*c.p[:2],5.21,46.185,c.p[2]-1.583)
        a=Shape()
        a.block(-108,srgb('487065'),0.,0.,-.429,11.486,93.76,.034)
        for s in (-1,1):
            a.block(98,SLAG,s*6.18,0.,-1.173,.544,95.,2.16)
            for j in range(12):
                t=j*7.817-42.58
                a.block(103,GREY,s*6.08,t,-.421,.617,.459,1.267)
                a.block(-81,DIRTY,s*6.08,t,.277,.78,.496,.146)
        c.put(a)
        board(c.shift(7.99),3.614,96.)
        board(c.shift(-7.99),3.614,96.)
        for j in range(5):
            y=(j-2)*20.785
            board(c.shift(y=y,theta=pi*.5),3.421,15.641)
            for u in (-1,1):
                rail=Shape()
                rail.baluster(87,CEDAR,(-6.36,1.458*u,.032),(6.36,1.458*u,.032),.87,1.446)
                c.put(rail,0.,y)
            p.checkpath('cross'+str(side)+'_'+str(j),[(side*21.,y,.04),(side*37.,y,.04)])
        c.model(('boat',side),lambda:canoe(2 if side<0 else 1),4.376,-31.,-.664,.067,10)
        for j in range(2):compass(c.shift(-5.589,8.31+j*19.423),2)
        for i in range(5):
            a=Shape()
            a.pole(91,GRAYBLUE,(-6.119,0.,-.263),(-4.89,.0,-.316),.31,n=13,cap=False)
            a.pole(-91,BLACK,(-5.593,.0,-.276),(-5.529,.0,-.28),.287,n=13)
            c.put(a,y=-37.112+i*16.678)
    p.shot('retainingwall',31.638,21.51,.0,-80,-5,hour=8.7)
    p.shot('channel',-31.54,-.344,.0,88,-7,hour=16.67)

def viaduct(p):
    # Disused elevated goods track, continuing into the former foundry wall.
    # Its underside shelters the shared laundry and repair stands.
    bed=Shape()
    bed.block(81,SLAG,0.,0.,9.284,127.83,8.871,.735)
    for sign in (-1.,1.):
        bed.block(91,RUST,0.,sign*3.301,8.644,127.52,.58,.961)
        for s in (-1,1):
            bed.block(91,SLAG,0.,sign*3.301,8.607+.426*s,127.53,1.26,.107)
            bed.block(91,SLAG,0.,sign*2.132+.747*s,9.836,127.85,.15,.212)
        for j in range(120):
            bed.block(-87,TOBACCO,j*1.048-62.42,sign*2.132,9.72,.256,2.422,.129)
        bed.baluster(91,GALV,(-63.914,sign*4.259,9.65),(63.914,sign*4.259,9.65),1.271,3.191)
        bed.baluster(91,RUST,(sign*63.63,-4.347,9.67),(sign*63.63,4.347,9.67),1.69)
        for x in (8.687,31.783,54.91):
            bed.block(81,DIRTY,sign*x,.0,4.211,1.573,3.414,8.541)
            bed.block(81,SLAG,sign*x,.0,8.039,2.224,8.142,.687)
            bed.block(81,SLAG,sign*x,.0,.163,2.017,3.773,.46)
            for y in (-1.,1.):
                bed.strut(81,DIRTY,(sign*x,y*1.16,5.824),(sign*x,y*3.466,7.864),1.462)
                for j in range(5):
                    bed.block(-96,BLACK if j%2==0 else SAFFRON,sign*x,1.72*y,.44+j*.216,1.541,.048,.197)
    p.put(bed)
    for s in (-1,1):
        for y in (-1.,1.):
            b=Shape()
            b.block(80,SLAG,.0,.0,2.697,.553,47.1,5.696)
            for i in range(11):
                b.block(80,tone(RUST,.846),.0,i*4.534-22.555,2.739,.94,.627,5.858)
                b.block(-81,GREY,0.,i*4.534-22.555,5.713,1.074,.769,.193)
            for i in range(49):
                b.block(-80,tone(DIRTY,.654+.16*sin(i*2.16)),.284*s,i*.923-22.156,1.16+.536*sin(i),.032,.979,1.321+.829*cos(i*.8))
            p.put(b,58.92*s,y*26.432)
    p.shot('underbridge',3.792,22.,.0,-54,8,hour=16.41)
    p.shot('railworks',-24.458,-.213,.0,-17,9,hour=13.6)
    p.shot('bridges',14.416,55.96,21.11,-98,-17,hour=11.45)

def quarter(f,south):
    area='潮脚棚户区' if south else '桥荫里贫民窟'
    q=hamlet(f,'潮脚棚户区' if south else '桥荫里')
    if south:drain(q)
    else:viaduct(q)
    # Leave the entire inner boardwalk continuous behind the houses.
    near=15.247 if not south else 9.123
    uses=[('medic','潮脚流动诊所' if south else '桥下卫生站'),
          ('wash','潮脚公用洗衣房' if south else '桥荫里公用洗衣房'),
          ('market' if south else 'cobbler','早潮鱼摊' if south else '桥下修鞋铺'),
          ('kitchen','桩脚大灶' if south else '夜工社区厨房'),
          ('tap','排涝泵房' if south else '桥荫里供水房')]
    for j,(kind,name) in enumerate(uses):
        s=1 if j%2 else -1
        y=(-17.,-17.,16.,16.,36.)[j]
        p=q.shift(near*s,y,theta=-s*pi*.5)
        height=.541 if south else .132
        w=11.461 if j!=4 else 10.849
        b=Shell(p,q.key*100+70+j,'pier' if south and j%2 else 'rust' if j else 'kiosk',
            w,10.69 if kind!='medic' or south else 11.692,shop=j==2,elevation=height).build(
            {'wash':'laundry','kitchen':'meal','medic':'clinic','cobbler':'repair','market':'market','tap':'utility'}[kind],
            name,252+int(south)*5+j,area,extra=area+' 邻里')
        shared(b,kind,j)
        walk(p,near-4.541,2.413,surface=88 if south else 81,c=CEDAR if south else SLAG)
        if j in (1,4):patchwork(b,3+j)
    n=0
    for s in (-1,1):
        for j in range(10):
            y=j*9.57-43.02+.134*sin(j*4.)
            x=(43.58 if south else 39.45)+.634*cos(j*4.)
            p=q.shift(s*x,y,theta=-s*pi*.5+.025*sin(j))
            n+=1
            w=7.267+.47*cos(j*1.9)
            d=8.463+.66*sin(.715*n)
            code=110000+q.key*100+n
            style=('rust','pier','kiosk','stilt') if south else ('precast','rust','brick','rust','kiosk')
            b=Shell(p,code,style[n%len(style)],w,d,elevation=.817+.175*sin(n) if south else .123+.021*(n%5)).build('home',
                ('潮脚后街' if south else '桥荫里')+str(n)+' 号',extra=area+' 家庭住址')
            life(b,n);patchwork(b,n)
            if south:board(p.shift(0.,-3.272),2.746,7.119)
            else:walk(p,9.142,2.24,81,GREY)
            if j%2==1:
                p.model(('washing',n%4),lambda:washing(n%4),.27,-5.476,.0,.034,k=10,hard=False)
    for j in (0,1,2):
        s=1 if j<2 else -1
        x=(11.024 if south else 17.211)*s
        y=(33.711,44.135,-37.521)[j]
        p=q.shift(x,y,theta=-s*pi*.5)
        b=Shell(p,110000+q.key*100+21+j,'rust' if not j else 'kiosk',7.285,8.623,elevation=.732 if south else .141).build(
            'home',('潮脚里巷' if south else '桥北里弄')+str(j+1)+' 号',extra=area+' 家庭住址')
        life(b,j+24);patchwork(b,j+23)
        walk(p,abs(x)-4.1,w=2.52,surface=88 if south else 81)
    for j in range(4):
        s=1 if j%2 else -1
        p=q.shift(s*9.532,(-27.7 if j<2 else 26.014))
        dispenser(p,.0,.0,-s*pi*.5,v=j)
        make(p,'bench',1.467*s,.0,s*pi*.5,k=10,var=j)
    q.shot('lane'+str(q.key),-5.1,-30.416,.0,87,-2,hour=10.453)
    q.shot('water'+str(q.key),-5.1,37.887,.0,187,12,hour=12.453)
    q.shot('laundry'+str(q.key),36.945,-26.22,.0,68,5,hour=16.4)
    f.pack('Tide' if south else 'Foundry')
def main(f):
    quarter(f,False);quarter(f,True)
    f.end()
if __name__=='__main__':main(Plans(*sys.argv[1:3],'Neighbours'))

