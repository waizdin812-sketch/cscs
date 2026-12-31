"""Longtide retail fixtures. The counter, racks and shelving have collision.
Small products are separate near meshes with their own colours and labels,
so an entire store never streams a shelf of tiny props at street distance.
"""
from rooms import *

SAFFRON=srgb('efae3f')
CORAL=srgb('c85b46')
GLACIER=srgb('69aead')
NAVY=srgb('25435b')
ORANGE=srgb('dd752e')
MINT=srgb('77a375')
PEACH=srgb('da9a80')
ICE=srgb('a7d4de')
GOLD=srgb('edc570')
ASSORT=(CORAL,SAFFRON,GLACIER,NAVY,PEACH,MINT,PLUM,ICE,WHITE,ORANGE)
def swatch(i):return ASSORT[int(i)%len(ASSORT)]

def till(tint):
    a=Shape()
    a.block(112,tint,0,0,.457,2.314,.823,.912)
    a.block(89,WHITE,0,-.029,.938,2.437,.975,.062)
    a.block(91,DARK,0,.021,.989,.456,.641,.047)
    for x in (-1.,1.):
        a.block(-90,BRASS,x*1.104,-.421,.533,.02,.021,.718)
        a.block(-91,DARK,x*.694,-.392,.534,.621,.049,.483)
    a.block(-90,BRASS,0,-.429,.098,2.264,.029,.081)
    for i in range(13):
        a.block(-112,tone(tint,.77),-1.021+i*.17,-.424,.541,.062,.028,.672)
    a.drum(91,DARK,.411,.174,.963,.041,.389)
    a.block(91,RUBBER,.411,.214,1.352,.452,.066,.291)
    a.block(-123,ICE,.411,.252,1.352,.411,.015,.237)
    a.block(-91,GREY,-.458,.187,1.033,.163,.249,.135)
    a.block(-91,BLACK,-.458,.089,1.104,.132,.119,.008)
    a.drum(-91,CREAM,-.934,.31,.966,.107,.057)
    for j in range(3):
        a.block(-96,PAPER,-.911,.32,1.021+j*.007,.141,.109,.006,.1*j)
    return a

def checkout(p,x,y,theta=0.,v=0,staff=True):
    q=p.shift(x,y,0.,theta)
    tint=PAINT[v%9]
    q.model(('paydesk',tint),lambda:till(tint),0.,0.,dry=True)
    if staff:make(q,'stool',.36,1.,pi)
    light(q,-.1,0.,3.069,'tube')

def produce_box(a,x,y,z,i,count=4):
    c=ASSORT[i%len(ASSORT)]
    for sign in (-1.,1.):
        a.block(-87,ASH,x+sign*.283,y,z+.099,.024,.602,.199)
        a.block(-87,ASH,x,y+.298*sign,z+.098,.555,.025,.186)
    a.block(-87,ASH,x,y,z+.013,.588,.594,.026)
    for k in range(count):
        for j in range(count):
            q=x+(j-(count-1)*.5)*.133+.015*sin(k*7.+j)
            r=y+(k-(count-1)*.5)*.133+.012*cos(k+j*5.)
            h=z+.161+.041*cos(j*i-k)
            a.globe(-117,tone(c,.91+.09*((k+j)%3)),(q,r,h),.073,7,.84+.18*(i%3),3)
            if i%3==0:a.strut(-105,LEAF,(q,r,h+.052),(q+.028,r+.047,h+.089),.025,.009)

def teddy(a,x,y,z,tint):
    def sphere(c,u,v,w,r,s=1.):
        a.globe(-97,c,(x+u,y+v,z+w),r,8,s,4)
    sphere(tint,0,0,.113,.083,1.14)
    sphere(PAPER,0,-.066,.119,.048,1.18)
    sphere(tint,0,0,.226,.102)
    for j in (-1,1):
        sphere(tint,j*.074,0,.307,.039)
        sphere(tone(tint,.7),j*.077,-.023,.31,.019)
        sphere(tint,j*.073,-.056,.061,.047,.9)
        sphere(tint,j*.091,0.,.162,.036,1.29)
        sphere(DARK,j*.041,-.094,.249,.012)
    sphere(CREAM,0,-.089,.204,.047,.702)
    sphere(BLACK,0,-.134,.211,.014)
    a.block(-96,CORAL,x,y-.076,z+.151,.103,.03,.036)

def modelcar(a,x,y,z,c,v):
    a.block(-91,c,x,y,z+.062,.343,.154,.081)
    a.block(-91,tone(c,.89),x+.011,y,z+.113,.216,.14,.061)
    a.block(-91,GLAZE,x+.011,y,z+.116,.219,.144,.036)
    for side in (-1,1):
        a.block(-123,CREAM,x-.172,y+.051*side,z+.067,.007,.029,.019)
        for u in (-.113,.112):
            a.pole(-91,BLACK,(x+u,y+.068*side,z+.038),(x+u,y+.085*side,z+.038),.039,n=9)
            a.pole(-91,BRASS,(x+u,y+.084*side,z+.038),(x+u,y+.086*side,z+.038),.019,n=8)
    if v%2:
        a.block(-91,DARK,x+.154,y,z+.121,.043,.202,.014)
        for s in (-1.,1.):a.block(-91,DARK,x+.154,y+.051*s,z+.106,.011,.01,.032)

def goods(category,v):
    # Merchandise is fitted to the actual height of its corresponding stand.
    a=Shape()
    if category=='fruit':
        for j in range(4):produce_box(a,(j-1.5)*.627,0,.805,(j+v*3)%6)
    elif category in ('fish','bread'):
        for j in range(8):
            x=(j-3.5)*.279
            if category=='bread':
                for k in (-1,1):
                    a.lathe(-117,(BRONZE,ASH)[j%2],(x,.174*k,.925),
                        [(0,-.116),(.082,-.094),(.101,0),(.082,.094),(0,.116)],8,
                        orient=((1,0,0),(0,0,1),(0,-1,0)))
                    for u in (-1.,0,1.):a.block(-117,CREAM,x,u*.054+.174*k,1.02,.107,.008,.009,.249)
            else:
                c=(ICE,MIST,GREY)[j%3]
                a.lathe(-114,c,(x,.024,.926),[(.0,-.267),(.059,-.193),(.092,-.101),
                        (.081,.053),(.033,.155),(.012,.183),(.073,.264)],9,orient=((1,0,0),(0,0,.62),(0,1,0)))
                a.globe(-91,DARK,(x-.023,-.159,.963),.012,7)
                a.block(-114,GLACIER,x,.007,.971,.018,.129,.042)
    elif category in ('laptop','camera','jewel','radio','optic','watch'):
        for j in range(4):
            x=(j-1.5)*.577;z=.887
            c=swatch(v+j)
            if category in ('laptop','radio'):
                a.block(-91,DARK,x,0,z+.017,.424,.297,.032)
                a.block(-91,GREY,x,.141,z+.143,.427,.026,.263)
                a.block(-123,tone(c,.83),x,.126,z+.143,.398,.009,.233)
                for h in range(4):a.block(-91,MIST,x,h*.042-.038,z+.036,.329,.027,.009)
            elif category in ('camera','optic'):
                a.block(-91,BLACK,x,.039,z+.113,.264,.145,.199)
                a.block(-91,GREY,x,.039,z+.229,.109,.128,.033)
                for k in range(3):
                    r=.083+.023*(k%2)
                    a.pole(-91,DARK if k!=1 else c,(x,-.023-.07*k,z+.113),(x,-.094-.07*k,z+.113),r,n=12)
                a.pole(-111,GLAZE,(x,-.207,z+.113),(x,-.245,z+.113),.066)
            else:
                a.block(-97,PLUM,x,0,z+.083,.32,.38,.166)
                if category=='watch':
                    a.block(-90,BRASS,x,0,z+.179,.072,.316,.023)
                    a.drum(-90,GOLD,x,0,z+.182,.068,.027,14)
                    a.drum(-91,CREAM,x,0,z+.211,.057,.01,14)
                    a.block(-91,DARK,x+.012,.012,z+.222,.054,.008,.005,.73)
                else:
                    for k in range(15):
                        phi=2*pi*k/15
                        a.globe(-90,GOLD,(x+.098*cos(phi),.124*sin(phi),z+.198),.023,7,1.,3)
                    a.globe(-114,c,(x,-.132,z+.204),.037,8,.68,4)
    elif category in ('garment','uniform'):
        for j in range(13):
            x=(j-6)*.172;y=.0
            c=swatch(v+j//2)
            for s in (-1.,1.):
                a.strut(-90,BRASS,(x,0,1.728),(x,.248*s,1.603),.018)
                a.strut(-96,c,(x,.186*s,1.564),(x+.019,.382*s,1.321),.126,.094)
            a.block(-96,c,x,.0,1.189,.096,.456,.809)
            a.block(-96,tone(c,.76),x,0,.799,.099,.472,.059)
            a.block(-96,PAPER,x,-.231,1.501,.083,.009,.056)
    else:
        for i in range(4):
            z=.211+i*.458
            count={'plush':6,'models':5,'ball':6,'shoes':5,'books':17,'milk':11,'flask':12,'spirits':11,'games':8}.get(category,7)
            for j in range(count):
                x=(j-(count-1)*.5)*2.237/count
                idx=i*7+j+v*13
                c=swatch(idx)
                if category=='plush':teddy(a,x,-.081,z,c)
                elif category=='models':
                    modelcar(a,x,-.107,z,c,idx)
                    a.block(-91,c,x,.089,z+.093,.35,.129,.182)
                    a.block(-96,PAPER,x,.023,z+.114,.181,.011,.056)
                elif category in ('milk','flask','spirits'):
                    a.lathe(-114,c,(x,-.054,z),[(0,0),(.067,0),(.068,.23),(.037,.272),(.031,.324),(.0,.324)],9)
                    a.drum(-96,PAPER,x,-.054,z+.041,.07,.113,9)
                    a.drum(-91,DARK,x,-.054,z+.302,.038,.031,9)
                elif category=='ball':
                    a.globe(-97,c,(x,-.017,z+.143),.142,10,1.,6)
                    a.drum(-97,tone(c,.44),x,-.017,z+.137,.144,.013,10)
                elif category=='books':
                    book(a,x,-.081,z,.214+.05*(idx%3),.076+.016*(j%3),c)
                elif category=='shoes':
                    for sign in (-1.,1.):
                        loft(a,-97,PAPER,x+.077*sign,-.061,z,.123,.292,.041,.014)
                        loft(a,-97,c,x+.077*sign,-.017,z+.039,.124,.219,.101,.023)
                        for u in range(3):a.block(-96,WHITE,x+.077*sign,-.087+.023*u,z+.141,.094,.009,.01)
                elif category in ('bricks','puzzle'):
                    for u in range(4):
                        a.block(-114,swatch(idx+u),x+.039*(u%2),-.043,z+.039+.079*u,.218,.211,.077)
                    for k in range(3):a.drum(-114,c,x-.043+.072*k,-.051,z+.308,.021,.031,6)
                else:
                    w=1.846/count;h=.216+.048*(idx%4)
                    a.block(-96,c,x,-.052,z+h*.5,w,.223,h)
                    a.block(-96,PAPER,x,-.166,z+h*.63,w*.77,.01,h*.296)
                    a.block(-96,tone(c,.56),x,-.174,z+h*.67,w*.51,.006,.011)
                    a.block(-96,tone(c,.56),x,-.174,z+h*.589,w*.363,.006,.011)
    return a


def display(category,var):
    a=Shape()
    trim=PAINT[var%9];metal=BRASS if var%2 else MIST
    a.block(91,DARK,0,0,.056,2.34,.62,.112)
    if category in ('garment','uniform'):
        for j in (-1,1):
            a.block(91,metal,j*1.182,0,.916,.052,.053,1.766)
            a.block(91,metal,j*1.182,0,.092,.145,.69,.091)
        a.pole(91,metal,(-1.211,0,1.73),(1.211,0,1.73),.032)
    elif category in ('laptop','radio','camera','optic','jewel','watch','fish','bread','fruit'):
        tint=WHITE if category in ('fish','bread') else ASH if category=='fruit' else trim
        a.block(112,tint,0,0,.455,2.428,.782,.694)
        for j in range(12):
            a.block(-87,tone(tint,.82),(j-5.5)*.198,-.399,.431,.027,.021,.618)
        if category!='fruit':
            a.block(85,PAPER,0,0,.837,2.47,.833,.098)
        if category in ('jewel','watch','fish','bread'):
            for j in (-1,1):
                for s in (-1,1):
                    a.block(90,metal,j*1.199,s*.392,1.144,.028,.027,.529)
                a.block(111,GLAZE,0,.38*j,1.156,2.379,.018,.51)
                a.block(111,GLAZE,1.188*j,0,1.156,.018,.757,.51)
                a.block(-123,LAMP,0,.386*j,1.391,2.366,.027,.016)
            a.block(111,GLAZE,0,0,1.409,2.474,.858,.028)
    else:
        for j in (-1,1):
            a.block(91,metal,j*1.143,.028,1.043,.046,.573,1.97)
        a.block(112,tone(trim,.88),0,.253,1.043,2.329,.096,1.97)
        for j in range(5):
            z=.19+.458*j
            a.block(112,WHITE,0,0,z,2.317,.592,.042)
            a.block(-91,trim,0,-.302,z,2.329,.036,.068)
            if j<4:
                for i in range(4):a.block(-96,CREAM,(i-1.5)*.56,-.323,z,.139,.009,.043)
            if j:a.block(-123,tone(LAMP,.79),0,-.252,z-.037,2.19,.023,.012)
    return a

def rack(p,kind,x,y,theta=0.,v=0,z=0.,size=(1.,1.,1.)):
    counter=kind in ('laptop','radio','camera','optic','jewel','watch','fish','bread','fruit')
    mode=kind if counter else ('garment' if kind in ('garment','uniform') else 'racks')
    p.model(('stock',mode,v%4),lambda:display(mode,v%4),x,y,z,theta,k=13,size=size,dry=True)
    # One immutable model per item family. Repeat transforms, not mesh data.
    p.model(('items',kind),lambda:goods(kind,sum(map(ord,kind))%4),x,y,z,theta,k=17,hard=False,dry=True,size=size)

def vending(theme):
    a=Shape()
    c=PAINT[theme%9]
    loft(a,91,c,0,0,0,1.36,.832,2.031,.09)
    a.block(91,DARK,-.122,-.429,1.271,.963,.033,1.271)
    for i in range(3):
        for j in range(5):
            x=(j-2)*.173-.122
            a.drum(-91,swatch(j+i*3+theme),x,-.434,.899+.352*i,.062,.215,9)
            a.drum(-91,PAPER,x,-.434,.967+.352*i,.063,.054,9)
        a.block(-123,ICE,-.122,-.473,.868+i*.352,.87,.081,.027)
    a.block(111,GLAZE,-.122,-.51,1.28,.971,.013,1.263)
    a.block(-91,RUBBER,-.093,-.429,.344,.81,.022,.248)
    a.block(-91,MIST,-.093,-.445,.203,.82,.131,.036)
    a.block(-91,DARK,.507,-.429,1.245,.197,.031,.545)
    for i in range(3):
        for j in range(3):a.block(-123,WHITE,.454+j*.053,-.448,1.092+.072*i,.038,.012,.039)
    a.block(-123,GLAZE,.507,-.451,1.395,.134,.011,.121)
    return a

def dispenser(p,x,y,theta=0.,v=0,k=13):
    p.model(('coldcase',v%5),lambda:vending(v%5),x,y,0.,theta,k=k,dry=k==13)

def neon_clock(v):
    a=Shape()
    a.drum(90,BRASS,0,0,.0,.448,.113,15)
    a.drum(90,BRONZE,0,0,.09,.123,1.67)
    for z in (.224,.356,1.519,1.605):a.drum(90,BRASS,0,0,z,.167,.079,12)
    a.pole(90,BRASS,(0,-.176,2.096),(0,.179,2.096),.656,n=24)
    for side in (-1.,1.):
        a.pole(91,WHITE,(0,.169*side,2.096),(0,.201*side,2.096),.604,n=24)
        for j in range(12):
            u=j*pi/6.
            a.strut(-91,DARK,(.541*sin(u),side*.205,2.096+.541*cos(u)),(.472*sin(u),.205*side,2.096+.472*cos(u)),.031,.019)
        for angle,r in ((v*pi/6.,.319),(v*.47,.451)):
            a.strut(-91,PLUM,(0,.217*side,2.096),(side*r*sin(angle),side*.227,2.096+r*cos(angle)),.039,.04)
        a.pole(-90,GOLD,(0,.202*side,2.096),(0,.263*side,2.096),.057)
    return a

def railtable(v):
    a=Shape()
    a.block(87,NUT,0,0,.393,3.321,1.847,.773)
    a.block(105,LEAF,0,0,.788,3.394,1.866,.026)
    for sign in (-1.,1.):
        a.block(87,ASH,0,sign*.916,.854,3.382,.054,.103)
        a.block(87,ASH,sign*1.678,0,.854,.054,1.877,.103)
    for radius in (.871,.953):
        for j in range(44):
            def tip(h):return (1.504*radius*cos(h*pi/22.),.748*radius*sin(h*pi/22.),.816)
            a.strut(-91,DARK,tip(j),tip(j+1),.023,.027)
    for j in range(48):
        b=j*pi/24.
        a.block(-87,NUT,1.379*cos(b),.679*sin(b),.807,.148,.021,.016,b)
    for j in range(5):
        t=j*pi/11.
        c=swatch(j+v)
        x=1.379*cos(t);y=.679*sin(t)
        a.block(-91,c,x,y,.911,.143,.196,.127,t)
        a.block(-91,DARK,x,y,.968,.148,.199,.039,t)
    for j in range(6):
        x=(j%3-1)*.528;y=(j//3-.5)*.367
        a.block(-99,swatch(v+j),x,y,.957,.283,.222,.296)
        for t in (-1.,1.):
            a.strut(-95,CORAL,(x,y+t*.153,1.092),(x,y,1.203),.388,.033)
            a.block(-91,ICE,x,y+t*.112,1.012,.161,.015,.084)
    return a

def showtable(p,what,x,y,a=0.,v=0):
    if what=='railway':
        p.model(('railway',v),lambda:railtable(v),x,y,0.,a,dry=True)
    elif what=='clock':
        p.model(('clockpost',v),lambda:neon_clock(v),x,y,0.,a,dry=True)
    elif what=='lounge':
        q=p.shift(x,y,0.,a)
        pieces(q,[('sofa',0,1.37),('.tea',0,.088),('club',1.471,-.671,.617),('planter',-1.491,1.317),('.rug',0,.15)])
    elif what in ('range','sink','tub','ice'):
        q=p.shift(x,y,0.,a)
        if what=='tub':pieces(q,[('.tub',0,.7),('.vanity',-1.461,.331,-1),('.mirror',-1.84,.338,-1)])
        else:pieces(q,[('.range',-1.302,.83),('.sink',.091,.83),('.ice',1.299,.83),('meal',.058,-.458),('chair',-.182,-1.398,2)])
    elif what in ('single','queen','grand','bunks'):
        q=p.shift(x,y,0.,a)
        pieces(q,[(what,0,.311),('.nightstand',-1.382,1.094),('planter',1.597,.875),('.rug',0,-.537)])
    elif what in ('office','repair','drawing','lab'):
        q=p.shift(x,y,0.,a)
        pieces(q,[('drawing' if what=='lab' else 'desk' if what=='office' else what,.264,.564),('bent',.38,-.371,2),('bookcase' if what=='office' else 'supply',-1.556,.24,-1)])
    elif what in ('dine','meal','chair','bent'):dining(p,x,y,a,seat=what if what!='meal' else 'chair',var=v,people=6)
    elif what=='green':
        q=p.shift(x,y,0.,a)
        pieces(q,[('palm',0,1.),('planter',-1.044,.841),('planter',1.311,.773),('bench',0,-.246),('basket',1.47,-.641)])
    else:rack(p,what,x,y,a,v)

