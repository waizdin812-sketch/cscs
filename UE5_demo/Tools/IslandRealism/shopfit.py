"""Fitting-out families. Positions are at the centre of the shop threshold."""
from citywork import *
from functools import wraps

def indoor(function):
    """Use brushed fittings, enamel and clear tempered glass away from salt air."""
    @wraps(function)
    def room(site,*args,**kwargs):
        p=site.scene
        saved=p.transit_finish
        p.transit_finish=True
        try:return function(site,*args,**kwargs)
        finally:p.transit_finish=saved
    return room

def fixtures(s,span,depth,high=3.66):
    g=Mesh()
    for y in np.arange(1.71,depth-.95,3.49):
        for x in (-.24*span,.24*span):
            box(g,9,IRON,x,y,high-.264,1.37,.312,.089)
            box(g,67,LAMP,x,y,high-.315,1.26,.25,.031)
    s.put(g,kind=3)

def handset(g,x,y,z,j):
    # Inclined working display and a locking puck on the security plinth.
    accent=(BLACK,ASH,ALLOY,INDIGO,UMBER)[j%5]
    q=np.array([x,y,z])
    axis=np.array([[1.,0,0],[0,.405,.9143],[0,-.9143,.405]])
    cap(g,9,ALLOY,x,y,z,.094,.106,.016)
    box(g,20,IRON,x,y+.012,z+.063,.031,.03,.101)
    q=q+[0,-.016,.106]
    g.box(20,accent,q,(.086,.178,.014),axis)
    g.box(12,(BLUE,AQUA,GREEN,INDIGO,PLUM)[j%5],q+axis[2]*.0076,(.079,.165,.002),axis)
    for i in range(3):
        for n in range(2):
            g.box(59,(MILK,GOLD,AQUA,RED)[(i+j+n)%4],q+axis[2]*.0091+axis[0]*(i-1)*.021+axis[1]*(n-1.97)*.022,(.012,.012,.0014),axis)
    g.box(20,BLACK,q+axis[2]*.0091+axis[1]*.069,(.029,.006,.0013),axis)
    q=q+[.081,-.049,-.082]
    g.box(22,WHITE,q,(.052,.074,.006))
    g.box(20,IRON,q+[0.,0.,.004],(.041,.014,.003))

def till(b,x,y,z):
    box(b,20,BLACK,x,y,z+.052,.371,.321,.095)
    box(b,20,ZINC,x,y+.079,z+.174,.066,.067,.214)
    box(b,20,IRON,x,y+.056,z+.308,.426,.066,.257)
    box(b,12,(.111,.23,.271),x,y+.021,z+.308,.393,.013,.223)
    for k in range(4):
        box(b,59,WHITE,x-.041,y+.011,z+.386-k*.028,.237-.024*k,.009,.009)
    box(b,20,BLACK,x+.31,y,z+.114,.112,.193,.131)

def phones(s,span=8.6,depth=8.75):
    g,b=Mesh(),Mesh()
    back=depth-.29
    box(g,59,INDIGO,0,back,1.662,span-.13,.194,3.296)
    for a in (-1,1):
        x=a*(span*.5-.258)
        box(g,51,CREAM,x,depth*.5+.111,1.621,.269,depth-.36,3.248)
        for z in (.73,1.124,1.519,1.914,2.309):
            box(b,20,WHITE,x-a*.216,depth*.5,z,.416,depth-.94,.054)
            for j in range(15):
                y=.87+j*(depth-1.58)/15
                k=(j*11+j//3+int(z*10))%7
                t=(MILK,ALLOY,SHELL,INDIGO,ASH,CREAM,WHITE)[k]
                box(b,22,t,x-a*.194,y,z+.149,.172,.148,.241)
                box(b,59,(INDIGO,AQUA,RED)[k%3],x-a*.282,y,z+.173,.016,.093,.143)
    for i in range(2):
        for a in (-1,1):
            x=a*span*.227
            y=1.962+i*2.384
            box(g,4,WOOD,x,y,.443,2.139,.836,.881)
            cap(g,0,WHITE,x,y,.881,2.314,.967,.063)
            box(b,9,ALLOY,x,y-.424,.127,2.114,.022,.114)
            for j in range(5):
                handset(b,x+(j-2)*.423,y-.196,.944,j+i+a)
                if j%2:
                    box(b,20,BLACK,x+.417*(j-2),y+.264,1.04,.269,.046,.177)
                    box(b,12,AQUA,x+.417*(j-2),y+.237,1.04,.239,.009,.144)
    cap(g,4,TEAK,0,depth-1.644,0,4.31,.749,.929)
    cap(g,0,LINEN,0,depth-1.644,.929,4.421,.88,.08)
    for x in (-1.29,1.29):till(b,x,depth-1.644,1.01)
    named(s.sub(0,back-.167,2.386),'澜湾通讯',4.792,1.021,'#172c42','#d6f5fa','LANWAN   MOBILE     /     SERVICE','plain')
    for x in (-2.23,2.23):
        named(s.sub(x,back-.168,1.319),'手机  ·  配件' if x<0 else '维修  ·  换新',1.769,.38,'#116469',style='plain')
    s.put(g,solid=True);s.put(b,kind=3)

def stools(b,x,y,c=RED):
    tube(b,9,IRON,(x,y,0),(x,y,.082),.195,10,.113)
    tube(b,9,ZINC,(x,y,.052),(x,y,.73),.039,8)
    tube(b,9,ZINC,(x,y,.681),(x,y,.738),.196,12)
    tube(b,59,c,(x,y,.738),(x,y,.831),.208,12,.193)

@lru_cache(maxsize=1)
def espresso():
    g=Mesh()
    box(g,20,IRON,0,0,.041,1.196,.542,.082)
    box(g,9,ALLOY,0,.167,.305,1.071,.184,.482)
    box(g,59,BOTTLE,0,0,.47,1.17,.54,.165)
    box(g,20,BRUSH,0,-.265,.498,1.099,.027,.093)
    for sign in (-1,1):
        x=sign*.246
        box(g,59,BLACK,x,-.285,.497,.18,.026,.067)
        for j in range(3):
            box(g,12,AQUA,x+(j-1)*.052,-.301,.497,.031,.009,.035)
        tube(g,20,BRUSH,(x,-.137,.303),(x,-.137,.396),.078,10,.099)
        tube(g,20,BLACK,(x,-.166,.339),(x+sign*.08,-.381,.339),.019,6,.024)
        for j in range(3):
            u=x-.122+j*.123
            tube(g,22,MILK,(u,-.041,.553),(u,-.041,.636),.054,8,.038)
        tube(g,22,WHITE,(x,-.151,.082),(x,-.151,.177),.042,9,.061)
    for j in range(2):
        x=.831+.297*j
        box(g,59,BLACK,x,0,.144,.226,.36,.288)
        tube(g,20,BRUSH,(x,.041,.263),(x,.041,.478),.074,8,.127)
        tube(g,59,TEAK,(x,.041,.477),(x,.041,.602),.127,9)
        tube(g,20,BLACK,(x,.041,.602),(x,.041,.628),.137,9)
    return g

def condiments(b,x,y,z):
    box(b,9,BRUSH,x,y,z+.026,.353,.154,.052)
    for j,c in enumerate([RED,GOLD,LINEN]):
        a=x+(j-1)*.099
        tube(b,59,c,(a,y,z+.05),(a,y,z+.177),.042,8,.036)
        tube(b,59,c,(a,y,z+.177),(a,y,z+.228),.036,8,.015)
        tube(b,22,MILK,(a,y,z+.228),(a,y,z+.248),.019,8)

def bistro(s,span,depth,accent=PLUM):
    g,b=Mesh(),Mesh()
    x=-span*.272
    # High counter with lower skirting, fluted face and metal foot rail.
    cap(g,59,accent,x,4.415,0,.77,5.541,1.078)
    cap(g,0,WHITE,x,4.415,1.078,.976,5.76,.084)
    for j in range(22):box(b,9,ALLOY,x+.39,1.87+.242*j,.515,.042,.069,.852)
    tube(b,9,ZINC,(x+.539,1.714,.236),(x+.539,7.091,.236),.034,7)
    for j in range(6):
        y=2.104+.902*j
        stools(b,x+.984,y,accent)
        tube(b,22,WHITE,(x+.132,y,1.16),(x+.132,y,1.192),.146,9,.166)
        if j%2:
            condiments(b,x-.162,y-.34,1.162)
            tube(b,9,IRON,(x,y,3.461),(x,y,2.578),.018,5)
            tube(b,59,accent,(x,y,2.501),(x,y,2.625),.186,11,.071)
            tube(b,12,CREAM,(x,y,2.474),(x,y,2.504),.142,11)
    till(b,x,6.887,1.162)
    for j in range(3):
        x1=span*.309;y=1.979+j*2.194
        cap(g,4,WOOD,x1,y,.707,1.74,.809,.081)
        condiments(b,x1+.616,y-.21,.788)
        for a in (-1,1):
            yy=y+a*.766
            cap(g,59,accent,x1,yy,.09,1.822,.534,.414)
            box(b,59,accent,x1,yy+a*.238,.704,1.841,.14,.668)
            box(b,9,ZINC,x1+a*.668,y,.384,.075,.369,.689)
            tube(b,22,LINEN,(x1+a*.387,y,.788),(x1+a*.387,y,.893),.058,9)
            tube(b,22,MILK,(x1+a*.387,y+.18,.788),(x1+a*.387,y+.18,.81),.128,9,.149)
    box(g,1,(.426,.173,.082),0,depth-.16,1.682,span-.38,.212,3.36)
    cap(g,9,ZINC,0,depth-.572,0,span-.72,.713,.912)
    s.sub(-span*.269,depth-.612,.912).put(espresso(),kind=3)
    for k in range(2):
        w=span*.282
        box(b,4,TEAK,w,depth-.446,1.169+k*.561,1.682,.338,.064)
        for j in range(8):
            a=w+(j-3.5)*.178
            x=1.201+k*.561
            c=(BOTTLE,PLUM,UMBER,LINEN)[(j+k)%4]
            tube(b,59,c,(a,depth-.496,x),(a,depth-.496,x+.252),.059,8)
            tube(b,59,c,(a,depth-.496,x+.252),(a,depth-.496,x+.341),.059,8,.024)
            tube(b,22,SHELL,(a,depth-.496,x+.108),(a,depth-.496,x+.185),.061,8)
    named(s.sub(0,depth-.35,2.26),'COFFEE   •   BREAKFAST',4.183,.958,'#202f28','#efdfb9','ESPRESSO   12      TOAST   16      TEA   8','chalk')
    s.put(g,solid=True);s.put(b,kind=3)

def stock(b,x,y,z,l,step,custom=0):
    for i in range(int(l/step)):
        u=x-l*.5+(i+.52)*step
        j=(i*11+custom*7)%13
        h=.088+(j%5)*.038
        shade=(CREAM,PLUM,ASH,BLUE,WHITE,AQUA,OCHRE_LOCAL)[j%7]
        box(b,59,shade,u,y,z+h*.5,step*.915,.243,h)
        box(b,22,SHELL,u,y-.126,z+h*.59,step*.612,.018,.041)
OCHRE_LOCAL=(.537,.25,.047)

def shelves(b,x,y,n,h=4):
    for j in range(n):
        u=x+(j-(n-1)*.5)*1.53
        for a in (-1,1):box(b,9,IRON,u+a*.719,y,.956,.062,.423,1.898)
        for k in range(h):
            z=.269+.397*k
            box(b,4,WOOD,u,y,z,1.47,.396,.047)
            stock(b,u,y,z+.024,1.337,.162,k+j)
def goods(s,span,depth,theme=0):
    g,b=Mesh(),Mesh()
    shelves(b,0,depth-.471,max(2,int((span-.583)/1.53)))
    for j in (-1,1):
        shelves(b,span*.301*j,5.461,2)
        if j<0:shelves(b,span*.301*j,3.147,2,3)
    x=span*.271
    cap(g,4,TEAK,x,2.261,0,2.739,.781,.941)
    cap(g,0,TILE,x,2.261,.94,2.84,.854,.067)
    till(b,x+.48,2.26,1.008)
    b.box(59,GREEN,(x-.485,2.071,1.129),(.692,.426,.227))
    for j in (-1,1):
        box(g,4,WOOD,span*.30*j,5.47,.126,2.904,.359,.25)
    s.put(g,solid=True);s.put(b,kind=3)

def simple_lobby(s,span,depth,shade=JADE):
    g,b=Mesh(),Mesh()
    x=-.192*span
    cap(g,4,TEAK,x,5.363,0,3.868,.833,1.047)
    cap(g,0,WHITE,x,5.363,1.041,3.907,.963,.069)
    box(b,59,shade,x,4.927,.682,3.462,.034,.544)
    till(b,x-1.04,5.361,1.113)
    for a in (-1,1):
        q=span*.373*a
        cap(g,59,shade,q,3.221,.097,.773,2.689,.389)
        box(b,59,shade,q+a*.31,3.221,.731,.18,2.776,.815)
        for i in (-1,1):box(b,4,TEAK,q,3.221+i*1.293,.481,.79,.092,.674)
        tube(b,9,IRON,(q,5.793,0),(q,5.793,.548),.181,9,.311)
        s.plant(26,q,5.793,.493,.432,a)
    s.put(g,solid=True);s.put(b,kind=3)

@indoor
def fit(s,kind,width,depth,accent):
    fixtures(s,width,depth)
    if kind=='diner':bistro(s,width,depth,accent)
    elif kind=='phone':phones(s,width,depth)
    elif kind in ('mart','book'):goods(s,width,depth)
    else:simple_lobby(s,width,depth,accent)

