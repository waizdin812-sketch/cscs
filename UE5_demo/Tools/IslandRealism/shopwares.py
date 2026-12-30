"""Streetside display cases, benches and goods for the old town.
Displays occupy at most 2.66 × 0.98 m and face the local negative Y axis.
"""
from highstreet import *
from functools import lru_cache
from math import sin,cos,pi
import publicworks
from visitors import RETAIL

BEAN=(.178,.075,.044)
TERRA=(.58,.183,.079)
PALETTE=(MARINE,CARMINE,PAPER,VINE,BRONZE,OAK,TIN,GOLD)
BREAD=(.627,.318,.086)
RIND=(.446,.209,.051)

def loaf(d,x,y,z,k):
    """Lightly tapered scored loaves with crossed cuts in their crust."""
    c=tint(BREAD,.87+.201*cos(k*1.477))
    def at(i,j):
        a=j*pi/6.
        q=i*.25-1.
        r=(1.-q*q*.927)**.5
        return (x+q*.199+.021*sin(a)*r,y+sin(a)*r*.072,z+.049+cos(a)*r*.07)
    m=d.start(59)
    for i in range(8):
        for j in range(12):
            d.face(59,c,[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)])
    d.curve(59,m)
    for j in range(-1,2):
        x0=x+j*.086
        tube(d,59,IVORY,(x0-.015,y-.034,z+.099),(x0+.021,y+.032,z+.108),.008,6)

def vessel(g,x,y,z,r,h,k,c):
    profiles=(
       ((0.,.71),(.067,.743),(.35,1.),(.633,.809),(.813,.362),(.942,.298),(1.,.371)),
       ((.0,.792),(.078,.814),(.23,.951),(.663,.996),(.949,.967),(1.,1.023)),
       ((.0,.731),(.053,.731),(.652,1.),(.91,.981),(.944,.992),(1.,.95)),
       ((.0,.684),(.034,.696),(.214,.706),(.789,.741),(.878,.452),(.983,.33),(1.,.503)))
    a=profiles[k%4]
    for (u,v),(q,t) in zip(a,a[1:]):
        tube(g,38 if k%2 else 69,c,(x,y,z+u*h),(x,y,z+q*h),r*v,11,r*t)
    tube(g,38,PITCH,(x,y,z+h-.004),(x,y,z+h+.002),r*a[-1][1]*.82,11)

def dais(g,b,k):
    c=(WOOD,INK,VINE)[k%3]
    for x in (-1.199,1.199):
        for y in (-.336,.336):
            box(g,4,c,x,y,.41,.097,.113,.818)
            box(b,68,TIN,x,y,.046,.114,.139,.109)
    box(g,4,OAK,.0,.0,.204,2.517,.733,.086)
    box(g,4,c,.0,-.349,.622,2.428,.076,.306)
    for x in np.arange(-1.044,1.16,.196):
        box(b,6,tint(OAK,1.126+.21*cos(x*4.4)),x,-.392,.621,.181,.037,.314)
    box(g,4,OAK,.0,.0,.823,2.627,.934,.109)

def glass(g,d):
    for x in (-1.246,1.246):
        for y in (-.397,.397):box(d,68,BRONZE,x,y,1.181,.043,.041,.611)
        box(d,70,GLASS,x,.0,1.171,.023,.779,.574)
    box(g,70,GLASS,.0,-.393,1.174,2.484,.031,.586)
    box(d,70,GLASS,.0,.0,1.496,2.507,.821,.036)
    box(d,68,BRONZE,.0,-.406,1.487,2.537,.04,.046)
    box(d,67,BULB,.0,.391,1.446,2.464,.038,.023)

def bins(g,d):
    for j in range(3):
        x=-.851+j*.851
        box(d,4,OAK,x,-.012,.923,.788,.713,.094)
        for side in (-1,1):
            box(d,4,WOOD,x+.38*side,-.012,1.001,.047,.709,.146)
            box(d,4,WOOD,x,side*.349,1.001,.803,.042,.139)

@lru_cache(maxsize=18)
def counter(kind):
    g,b,d=Mesh(),Mesh(),Mesh()
    key=('fruit','bread','book','pot','roast','tea','linen','florist','bar','reel','tools',
        'post','sewing','chart','repair','fish','grocery','honey').index(kind)
    dais(g,b,key)
    if kind in ('fruit','fish'):
        bins(g,d)
    elif kind=='bread':
        glass(g,b)
        for layer in (0,1):
            z=.893+.273*layer
            box(b,4,SHELL,.0,.0,z,2.432,.738,.039)
            for i in range(5):
                for j in range(3):
                    loaf(d,(i-2)*.459,(j-1)*.201,z+.029,i+j+layer*7)
    elif kind in ('book','chart','post'):
        for x in (-1.246,1.246):
            box(g,4,WOOD,x,.241,1.417,.07,.232,1.152)
        for level in range(3):
            height0=1.141+level*.354
            box(b,6,OAK,.0,.281,height0,2.483,.284,.061)
            box(b,4,WOOD,.0,.392,height0+.166,2.482,.039,.327)
            for j in range(12 if kind!='book' else 26):
                w=.199 if kind!='book' else .09
                x=-1.194+(j+.502)*w
                h=.243+.051*sin(8.381*j+level)
                c=PALETTE[(j*3+level+key+j//3)%8]
                box(d,78 if kind=='book' else 69,c,x,.251,height0+.036+h*.5,w-.011,.191,h)
                box(d,22,IVORY,x,.152,height0+.112,w*.586,.009,.026 if kind=='book' else .079)
        for k in range(6):
            for i in range(3 if k%2 else 2):
                box(d,78,PALETTE[(k+i*3+key)%8],(k-2.5)*.386,-.194,.916+.073*i,.316,.364,.069)
    elif kind in ('pot','tea','honey'):
        for j in range(6):
            x=-.979+j*.393
            for k in range(2):
                h=(.13 if k==0 else .23)+.053*((j+key)%3)
                c=(GOLD,TERRA,IVORY,GLASS,SKY,BEAN)[(2*k+j+key)%6]
                vessel(d,x,(k-.5)*.381,.874,.116+.014*k,h,j+k if kind=='pot' else (1 if kind=='tea' else 3),c)
                if kind=='honey':
                    tube(d,68,BRONZE,(x,(k-.5)*.381,.87+h),(x,(k-.5)*.381,.91+h),.069,10)
                    box(d,22,PAPER,x,(k-.5)*.381-.088,.886+h*.47,.114,.012,.087)
        for i in range(4):
            vessel(b,(i-1.5)*.57,.0,.249,.222,.39+.123*sin(i),0,PALETTE[(i+4)%8])
    elif kind in ('bar','roast','grocery'):
        for dx in (-1.242,1.242):
            box(g,68,INK,dx,.342,1.291,.054,.061,.813)
        for level in range(2):
            z=1.12+level*.451
            box(b,4,OAK,.0,.29,z,2.512,.296,.062)
            for j in range(10):
                x=(j-4.5)*.226
                c=(VINE,BEAN,TERRA,GLASS,SKY)[(j//2+level)%5]
                if kind=='bar':
                    tube(d,69,c,(x,.28,z+.036),(x,.28,z+.283),.068,9)
                    tube(d,69,c,(x,.28,z+.283),(x,.28,z+.317),.068,9,.027)
                    tube(d,69,c,(x,.28,z+.316),(x,.28,z+.404),.025,9)
                    tube(d,68,BRONZE,(x,.28,z+.391),(x,.28,z+.417),.031,9)
                    box(d,22,IVORY,x,.213,z+.169,.098,.019,.076)
                else:
                    box(d,78,c,x,.274,z+.147,.217,.214,.218)
                    box(d,78,PAPER,x,.161,z+.149,.156,.024,.105)
                    box(d,78,SHELL,x,.261,z+.254,.217,.043,.029)
        if kind=='roast':
            shopfit.condiments(b,-.399,-.247,.886)
        else:
            shopfit.till(b,-.877,-.223,.884)
            shopfit.stock(d,.348,-.196,.892,1.291,.193,key)
    elif kind in ('linen','sewing'):
        for j in range(6):
            x=(j-2.5)*.398
            for i in range(2+j%3):
                z=.946+.127*i
                c=PALETTE[(i+j*3)%8]
                box(b,78,c,x,-.116,z,.365,.51,.127)
                box(d,78,IVORY,x,-.373,z+.022,.291,.012,.019)
            tube(d,78,PALETTE[(key+j)%8],(x,.262,.909),(x,.354,1.819+.094*sin(j*2.11)),.134,9)
            tube(d,4,OAK,(x,.276,.986),(x,.357,1.873+.094*sin(j*2.11)),.052,8)
    elif kind=='florist':
        for j in range(7):
            x=(j-3)*.353
            tube(b,68,(TIN,BRONZE)[j%2],(x,.133*cos(j),.88),(x,.133*cos(j),1.237),.092,9,.156)
            for i in range(4):
                u=x+.089*cos(i*1.561);v=.133*cos(j)+.082*sin(i*1.561)
                tube(d,4,VINE,(x,.133*cos(j),.99),(u,v,1.498),.009,5)
    elif kind in ('repair','reel','tools'):
        box(g,4,WOOD,.0,.362,1.441,2.518,.077,1.162)
        for i in range(7):
            x=(i-3)*.341
            if kind=='reel':
                for j in (-1,1):
                    tube(b,68,TIN,(x+j*.058,.074,.997),(x+j*.076,.074,.997),.123,11)
                tube(d,78,PALETTE[i],(x-.053,.074,.997),(x+.067,.074,.997),.091,14)
                tube(b,4,OAK,(x,.217,1.19),(x,.217,1.981),.023,6,.011)
                tube(d,69,CARMINE,(x,.217,1.373),(x,.217,1.582),.041,8,.024)
            else:
                h=1.312+.143*cos(i*1.731)
                tube(b,4,OAK,(x,.26,h),(x,.26,h+.491),.047,8)
                box(d,68,INK,x,.254,h+.471,.213,.1,.089)
                if i%2==0:box(d,68,BRUSH,x+.077,.254,h+.48,.089,.112,.132)
                box(b,68,PALETTE[i],x,-.114,1.012,.322,.468,.241)
                box(d,68,TIN,x,-.39,.992,.09,.113,.086)
    return g,b,d

def show(s,kind,key):
    g,b,d=counter(kind)
    s.put(g,10,True);s.put(b,1);s.put(d,3)
    if kind=='fruit':
        for j in range(3):
            k=(key+j*5)%12
            s.sub(-.851+j*.851,.0,.969).put(produce.batch(k),3)
    if kind=='florist':
        for j in range(7):
            x=(j-3)*.353
            s.sub(x,.133*cos(j),1.396,j*.417).put(publicworks.petal((key+j)%5),3)
    if kind=='roast':s.sub(.659,-.054,.877).put(shopfit.espresso(),3)
    if kind=='fish':
        for j in range(3):
            for i in range(5):
                f=Mesh()
                x=-.85+j*.851+(i%2)*.323-.143
                y=.116*(i-2)
                tube(f,69,IVORY,(x-.133,y,1.07),(x+.073,y,1.081),.021,7,.051)
                tube(f,69,SKY,(x+.073,y,1.081),(x+.152,y,1.071),.052,7,.017)
                tube(f,69,PITCH,(x+.111,y-.034,1.08),(x+.111,y-.041,1.08),.008,7)
                f.face(69,CARMINE,[(x-.121,y,1.061),(x-.177,y-.038,1.074),(x-.171,y+.047,1.077)])
                s.put(f,3)
    footprint(s,.0,.0,2.758,1.058,0)
    s.scene.stats['street_displays']+=1

