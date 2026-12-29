"""Wet-market equipment, packed crates and individual produce.

Repeat the tray, not an entire stall. Soft fruit is sold in rows, spiky
greens stand upright, and larger melons and pumpkins have their own bins.
"""
from citywork import *
from shopfit import till

APPLE=(.633,.054,.016)
FRUIT=[
 ('番 茄',APPLE,(.054,.051,.048),5.8),
 ('沙糖橘',(.951,.291,.016),(.049,.047,.045),7.5),
 ('青 菜',(.153,.331,.056),(.049,.052,.117),3.6),
 ('鲜 茄',(.087,.022,.084),(.042,.083,.039),4.2),
 ('南 瓜',(.741,.286,.041),(.108,.103,.093),2.5),
 ('紫 甘 蓝',(.29,.061,.208),(.089,.081,.076),5.4),
 ('香 梨',(.674,.537,.072),(.046,.054,.069),6.2),
 ('西 瓜',(.056,.209,.021),(.111,.132,.116),3.9),
 ('红萝卜',(.72,.122,.014),(.039,.094,.036),3.5),
 ('白 菜',(.536,.716,.239),(.067,.107,.063),2.8),
 ('土 豆',(.527,.281,.117),(.055,.064,.046),3.5),
 ('柠 檬',(.845,.626,.042),(.054,.041,.042),9.8),
]

def spindle(g,m,c,x,y,z,r,h,profile,n=9,flutes=0,scale=1.,shear=0.,mark=0):
    # Curves have nonzero end radii, closed at the stem and blossom.
    def pts(t,u):
        return [(x+r*u*cos(a)*(1.-flutes*cos(8*a)),y+scale*r*u*sin(a)*(1.-flutes*cos(8*a))+t*shear,
                 z+t*h) for a in np.arange(n)*(2*pi/n)]
    start=g.start(m)
    prev=None
    for t,u in profile:
        row=pts(t,u)
        if prev is not None:
            for j in range(n):
                col=c if not mark or (j%2==0) else tuple(k*.518 for k in c)
                g.face(m,col,[prev[j-1],prev[j],row[j],row[j-1]])
        else:g.face(m,c,row[::-1])
        prev=row
    g.face(m,c,prev)
    g.curve(m,start)
    return z+profile[-1][0]*h

def crate(b,plastic):
    c=(GREEN,UMBER,BLUE,IRON)[plastic%4] if plastic else WOOD
    m=59 if plastic else 4
    cap(b,m,c,0,0,0,.697,.527,.032)
    for sign in (-1,1):
        for j in range(3):
            z=.044+.055*j
            box(b,m,c,0,sign*.251,z,.688,.023,.049)
            box(b,m,c,sign*.333,0,z,.024,.514,.047)
        for a in (-1,1):box(b,m,c,a*.319,sign*.228,.105,.042,.044,.203)
        box(b,m,c,sign*.335,0,.191,.043,.546,.028)
        box(b,m,c,0,sign*.257,.19,.706,.034,.026)
        if plastic:
            for t in range(-3,4):box(b,m,c,t*.084,sign*.263,.097,.011,.017,.159)
            for t in range(-2,3):box(b,m,c,sign*.351,t*.091,.097,.015,.011,.159)
            box(b,9,IRON,sign*.358,0,.148,.008,.134,.041)

@lru_cache(maxsize=16)
def batch(k):
    g=Mesh()
    crate(g,(3*k)%5)
    _,c,(w,d,h),_=FRUIT[k]
    n=max(2,int(.337/w));m=max(1,int(.25/d))
    # The lower layer is mostly hidden. Keep a coloured bedding of leaves
    # and model the full visible top layer and a few pieces piled above it.
    box(g,36,tuple(a*.63 for a in c),0,0,.083,.623,.456,.101)
    rng=np.random.default_rng(5014+k)
    for i in range(n):
        for j in range(m):
            x=.621*((i+.5)/n-.5);y=.459*((j+.5)/m-.5)
            radius=min(w,.316/n)*rng.uniform(.84,1.)
            length=min(d,.23/m)*rng.uniform(.893,1.)
            rise=h*rng.uniform(.92,1.06)
            col=tuple(q*rng.uniform(.803,1.09) for q in c)
            z=.121+rise*rng.uniform(.65,1.17)
            if k==2:
                for leaf in range(7):
                    a=leaf*2.4+i
                    start=np.array([x,y,.131])
                    offset=radius*np.array([cos(a),sin(a),0.])
                    broad=radius*.56*np.array([-sin(a),cos(a),0.])
                    end=start+offset+rng.uniform(1.41,2.67)*np.array([0.,0.,rise])
                    mid=start*.29+end*.71
                    g.face(59,col,[start,mid+broad,end,mid-broad])
                    g.beam(59,(.491,.663,.223),start,mid,.008,.008)
                continue
            shape=[(-1.,.18),(-.58,.78),(0.,1.),(.64,.84),(.95,.31)]
            if k==6:shape=[(-1.,.21),(-.64,.89),(-.21,1.),(.31,.74),(.95,.32)]
            seg=16 if k in (4,7) else (10 if k in (5,9) else 7)
            spindle(g,59,col,x,y,z,radius,rise,shape,n=seg,scale=length/radius,
                    flutes=.072 if k==4 else 0.,mark=k in (7,9))
            if k in (0,1,3,4,6):
                a=rng.uniform(0,2*pi)
                box(g,59,JADE,x,y,z+rise,.011,.011,.026 if k!=4 else .059)
                for o in (a,a+pi*.61,a-pi*.78):
                    g.face(59,GREEN,[(x,y,z+rise*1.04),(x+radius*.56*cos(o),y+length*.62*sin(o),z+rise*.866),
                                     (x+.016*cos(o+.89),y+.016*sin(o+.89),z+rise)])
    return g

def price(s,k):
    b=Mesh()
    box(b,9,IRON,0,0,.119,.022,.026,.252)
    box(b,9,IRON,0,0,.207,.363,.021,.144)
    name,_,_,amount=FRUIT[k]
    s.scene.atlas.label(b,name+'   %.1f'%amount,(0.,-.014,.207),.346,.133,'#28362d','#ffedc1',style='chalk',second='元 / 公斤')
    s.put(b,kind=2)

def basket(s,k,color):
    g=Mesh()
    tube(g,59,color,(0,0,0),(0,0,.253),.161,12,.242)
    for a in np.arange(0.,2*pi,pi/8):
        g.beam(59,color,(.156*cos(a),.156*sin(a),.013),(.246*cos(a),.246*sin(a),.243),.022,.023)
    for z in (.011,.239):tube(g,59,color,(0,0,z),(0,0,z+.023),.179+.339*z,12)
    for y in (-.14,.14):
        for x in (-.129,.129):g.beam(59,color,(x,y,.24),(x,y,.331),.019,.021)
        box(g,59,color,0,y,.331,.284,.021,.023)
    s.put(g,kind=3)

def scales(b,x,y):
    box(b,59,CREAM,x,y,.84,.459,.279,.126)
    box(b,20,ZINC,x,y,.925,.496,.347,.034)
    box(b,20,IRON,x+.166,y+.146,1.099,.036,.036,.611)
    box(b,59,ASH,x+.166,y+.143,1.405,.348,.067,.155)
    box(b,9,BLACK,x+.166,y+.107,1.408,.295,.015,.111)
    for k in range(3):box(b,12,(.149,.554,.317),x+.21+k*.024,y+.099,1.408,.012,.011,.039)

def table(s,key,name,market='榕市农贸市场'):
    g,b=Mesh(),Mesh()
    # Stainless cap, rusted feet, tiled apron with a drained gap at the ground.
    cap(g,38,(.414,.46,.404),0,0,.087,4.246,1.145,.654)
    cap(g,20,ALLOY,0,0,.738,4.31,1.164,.058)
    for x in (-1.943,1.943):
        for y in (-.447,.447):cap(b,9,IRON,x,y,0,.097,.079,.125)
    for x in (-2.122,1.396,2.119):
        box(b,9,IRON,x,0,.838,.034,1.163,.139)
    for y in (-.574,.574):box(b,9,BRUSH,-.359,y,.821,3.56,.031,.063)
    for i in range(5):
        for j in range(2):
            x=.704*(i-2.5);y=.545*(j-.5)
            k=(key*3+(1 if key%3 else 7)*i+j*5)%len(FRUIT)
            place=s.sub(x,y,.797)
            place.put(batch(k),2)
            if j==0 and i%2==0:price(s.sub(x,-.581,.878),k)
    scales(b,1.731,.084)
    basket(s.sub(-1.665,.977,0.,key*.47),key,GREEN if key%2 else RED)
    named(s.sub(0,.716,2.339),name,2.771,.516,'#235546' if key%3 else '#812e20',second=market+'    •    %02d  号摊位'%(key+1),back=True)
    for x in (-1.354,1.354):
        tube(b,9,IRON,(x,.711,2.521),(x,.711,4.289),.021,6)
        tube(b,9,IRON,(x+.031,.144,2.452),(x+.031,.144,4.289),.013,5)
        tone=RED if key%2 else GREEN
        tube(b,59,tone,(x+.031,.144,2.294),(x+.031,.144,2.551),.24,12,.077)
        tube(b,67,LAMP,(x+.031,.144,2.28),(x+.031,.144,2.301),.212,10)
    s.put(g,solid=True);s.put(b,kind=3)
    footprint(s,0,0,4.36,1.083,0)
    s.scene.stats['produce_stalls']+=1

