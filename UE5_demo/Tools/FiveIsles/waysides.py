"""Wayside buildings for snow, fog, sea spray and trade winds.
Open approach faces local -Y.
"""
from parks import *

def snow_porch(v):
    a=Shape()
    roof=(PINE,BRICK,SLATE)[v]
    # Fieldstone stem wall, interrupted at the entrance and the side exit.
    a.block(81,STONE,.0,1.379,.457,7.48,.442,.926)
    a.block(81,STONE,-3.506,.09,.467,.437,2.423,.934)
    for i in range(7):
        a.block(87,tone(CEDAR,.884+.046*(i%4)),.0,1.417,1.039+.214*i,7.24,.214,.207)
        a.block(87,tone(NUT,1.07+.054*(i%3)),-3.527,.13,1.039+.214*i,.181,2.642,.207)
    for side in (-1.,1.):
        for x in (-3.363,3.363):
            y=side*1.198
            a.block(81,SLATE,x,y,.288,.568,.552,.594)
            a.block(87,NUT,x,y,1.568,.274,.257,2.124)
            for z in (.693,2.341):
                a.block(-91,CHAR,x,y,z,.32,.305,.097)
                a.pole(-91,BRASS,(x,y-.186,z),(x,y+.181,z),.024,n=6)
            a.strut(87,NUT,(x,y,1.784),(.743*x,y,2.664),.174,.19)
        a.block(87,NUT,.0,1.231*side,2.621,8.411,.236,.247)
        a.strut(92,roof,(-.031*side,.0,4.586),(side*4.177,.0,2.758),3.85,.173)
        for j in range(12):
            y=-1.842+.333*j
            a.strut(-91,tone(roof,1.41),(.0,y,4.704),(4.179*side,y,2.865),.043,.063)
        for j,y in enumerate((-1.83,-.54,.61,1.79)):
            a.strut(87,NUT,(.0,y,4.381),(side*4.201,y,2.558),.162,.174)
    a.block(92,roof,.0,.0,4.674,.283,3.996,.154)
    for y in (-1.461,1.41):
        for side in (-1,1):a.strut(87,CEDAR,(side*1.666,y,2.681),(.0,y,4.364),.132,.17)
        a.block(87,NUT,0.,y,3.458,.141,.162,1.912)
    for x in (-1.812,1.812):
        a.drum(-91,CHAR,x,-.171,2.96,.027,.514,8)
        a.drum(-91,CHAR,x,-.171,2.936,.299,.143,12,top=.107)
        a.globe(-123,LAMP,(x,-.171,2.892),.135,9,.76,5)
    return a

def snow_kit(v):
    a=Shape()
    # Split oak with end grain, steel retaining bows and a roofed salt bin.
    for i in (-1.,1.):
        a.strut(91,CHAR,(-2.36+.664*i,-.27,.163),(-2.36+.664*i,-.27,1.216),.032,.058)
        a.strut(91,CHAR,(-2.36+.664*i,.34,.163),(-2.36+.664*i,.34,1.216),.032,.064)
    a.block(87,NUT,-2.36,.04,.1,1.476,.679,.191)
    for j in range(4):
        for k in range(6-j%2):
            x=-2.91+.226*k+.112*(j%2)
            z=.299+j*.193
            a.pole(-87,tone(NUT,.72+.093*((k+j)%4)),(x,-.282-.055*((j+k)%3),z),(x,.353,z),.113,n=7)
            a.pole(-88,tone(ASH,.816+.132*(k%3)),(x,-.285-.055*((j+k)%3),z),(x,-.273-.055*((j+k)%3),z),.098,n=7)
    for x in (1.952,2.354,2.779):
        a.block(91,CHAR,x,-.07,.538,.029,.61,1.062)
    for j,(c,s) in enumerate(((DENIM,.0),(BRICK,.132),(PINE,.39),(STRAW,.531))):
        x=2.089+s
        a.strut(88,c,(x,-.134,.013),(x,.083,1.795),.051,.114)
        a.strut(-88,c,(x,.083,1.779),(x,.167,1.941),.039,.114)
        for y in (.0,.231):a.block(-91,DARK,x,-.078+y*.19,.573+y,.099,.134,.126)
    for z in (.145,.887):
        a.block(91,MOSS,2.371,-.23,z,1.129,.083,.111)
        a.block(91,MOSS,2.371,.063,z,1.129,.074,.116)
    # A real snow pole. Red and white graduations alternate every 10 cm.
    a.drum(91,POST,3.624,-1.29,.0,.081,2.197,9)
    for j in range(20):
        a.block(-91,(BRICK,PAPER)[j%2],3.625,-1.38,.087+j*.1,.144,.039,.098)
        if j%5==4:a.block(-91,DARK,3.625,-1.404,.087+j*.1,.127,.014,.027)
    return a

def brick_arcade(v):
    # Thick imposts and elliptical brick voussoirs, open on all sides.
    # Each arch has its own intrados. No flat wall behind the arches.
    a=Shape()
    c=(BRICK,SCORIA,STRAW)[v]
    for side in (-1.,1.):
        y=side*1.081
        for x in (-4.23,-1.41,1.41,4.23):
            a.block(81,STONE,x,y,.217,.563,.618,.434)
            a.block(80,c,x,y,1.407,.397,.443,1.946)
            a.block(81,PORCELAIN,x,y,2.273,.593,.604,.274)
            for j in range(11):a.block(-81,SCORIA,x,y,.488+.152*j,.406,.456,.015)
        for x in (-2.82,0.,2.82):
            for j in range(19):
                a1,a2=j*pi/19+.002,(j+1)*pi/19-.002
                def span(t,r):return (x+(1.175+r)*cos(t),y,2.371+(.762+r)*sin(t))
                a.strut(80,tone(c,.866+.112*(j%3)),span(a1,.117),span(a2,.117),.462,.251)
            a.block(-81,PORCELAIN,x,y,3.245,.232,.538,.43)
        a.block(87,NUT,.0,y,3.48,9.083,.366,.23)
        a.strut(93,c,(.0,.0,4.168),(.0,1.812*side,3.498),9.27,.217)
        for j in range(33):
            x=-4.576+j*.286
            a.pole(-93,tone(c,.953+.08*(j%4)),(x,.0,4.252),(x,1.831*side,3.578),.077,n=7)
    for j in range(8):
        a.block(87,NUT,-3.677+j*1.05,.0,3.299,.096,3.447,.147)
    a.pole(93,c,(-4.658,.0,4.206),(4.658,.0,4.206),.154,n=10)
    return a

def goods_corner(v):
    # Oiled harvest crates under one of the side arches. On the other
    # side a fold-up scale, two crates with produce and stacked baskets.
    a=Shape()
    wood=(CEDAR,ASH,NUT)[v]
    for sign in (-1.,1.):
        for s in (-1.,1.):
            for y in (-.336,.336):
                a.block(87,wood,sign*2.824+s*.911,y,.43,.103,.114,.856)
        a.block(87,wood,sign*2.824,.0,.414,1.974,.814,.081)
        a.block(88,ASH,sign*2.824,.0,.874,2.137,.962,.125)
        a.block(-91,MOSS,sign*2.824,-.464,.788,1.948,.086,.176)
        for i in (-1.,1.):
            x=sign*2.824+i*.49
            for s in (-1,1):
                for z in (1.004,1.119,1.234):
                    a.block(-88,tone(wood,.836),x,s*.339,z,.892,.048,.099)
                a.block(-87,wood,x+s*.424,.0,1.096,.05,.673,.31)
            for m in range(5):
                for n in range(4):
                    c=(srgb('aa4029'),srgb('a3ae56'),srgb('df933d'),srgb('ba6427'))[(v+int(sign+i>0)+int(i>0))%4]
                    a.globe(-104,tone(c,1.-.072*((m+2*n)%4)),(x+(m-2)*.157,(n-1.5)*.149,1.215+.026*(n%2)),.087,7,.99,4)
    # Woven carriers nest, with a bent ash handle above the last rim.
    for j in range(3):
        x=1.941+.778*j
        for k in range(1+(v+j)%3):
            z=.045+.218*k
            a.lathe(88,STRAW,(x,.966,z),[(.01,.0),(.202,.0),(.31,.452),(.289,.452),(.177,.058),(.01,.037)],12)
            for u in (.08,.173,.266,.359,.421):
                a.lathe(-87,NUT,(x,.966,z+u),[(.212+u*.23,.0),(.219+u*.23,.018)],12)
    return a

def city_cantilever(v):
    a=Shape()
    steel=(POST,TEAL,DARK)[v]
    # Raised steel rear beam and laminated glass panels. The glass has
    # a clear portion at eye level and two opaque safety markings.
    for x in (-3.637,-1.814,.0,1.814,3.637):
        a.block(91,steel,x,1.227,1.652,.157,.172,3.304)
        a.block(91,ZINC,x,1.227,.194,.266,.286,.388)
        a.strut(91,steel,(x,1.221,2.793),(x,-1.593,3.256),.178,.204)
        a.strut(-91,STEEL_COAT,(x,1.223,3.263),(x,-1.214,3.084),.034,.053)
        a.strut(91,steel,(x,1.187,1.852),(x,.438,2.896),.124,.127)
        for s in (-1,1):
            for v1 in (-1,1):a.drum(-91,BRASS,x+.086*s,1.222+.081*v1,.386,.017,.016,6)
    for j in range(4):
        x=(j-1.5)*1.821
        a.block(111,GLAZE,x,1.248,1.347,1.704,.03,2.342)
        a.strut(111,GLAZE,(x,1.458,2.862),(x,-1.77,3.399),1.814,.048)
        for z in (.73,1.464):
            a.block(-96,PAPER,x,1.223,z,1.666,.01,.047)
            a.block(-96,steel,x,1.275,z-.042,1.666,.01,.034)
        a.block(-123,LAMP,x,-.636,2.926,1.534,.086,.048)
        a.strut(-91,steel,(x-.572,-.641,2.945),(x-.572,-.641,3.209),.025)
        a.strut(-91,steel,(x+.572,-.641,2.945),(x+.572,-.641,3.209),.025)
    a.block(91,steel,.0,-1.729,3.377,8.131,.181,.183)
    a.block(-90,BRASS,.0,-1.839,3.329,8.074,.079,.051)
    a.block(91,steel,.0,1.389,2.816,7.927,.313,.172)
    # Suspended black enamel address box.
    a.block(91,DARK,.0,-1.602,2.971,3.441,.22,.581)
    return a

STEEL_COAT=srgb('cdd3d2')

def newsbox(v):
    a=Shape()
    a.block(91,POST,0.,0.,.107,.828,.692,.218)
    a.block(91,SLATE,.0,.0,1.011,.703,.48,1.849)
    a.block(91,CHAR,.0,-.244,1.173,.606,.093,1.346)
    a.block(111,GLAZE,.0,-.297,1.352,.531,.021,.9)
    for j in range(4):
        c=(SKY_PAINT,PORCELAIN,PINE,BRICK)[(j+v)%4]
        a.block(-96,c,.0,-.313,1.073+j*.181,.442,.014,.157)
        a.block(-96,PAPER,.061,-.328,1.106+j*.181,.249,.011,.044)
        for k in range(3):a.block(-91,SLATE,.027,-.328,1.009+j*.181+k*.026,.336,.01,.012)
    a.block(-91,DRAB,.0,-.298,.702,.437,.059,.126)
    a.block(-91,DARK,.0,-.334,.696,.332,.027,.054)
    a.block(-123,LAMP,.0,-.259,1.856,.527,.094,.027)
    return a

SKY_PAINT=srgb('497e9e')

def net_shade(v):
    # Twisted fabric roof. Interior seams and the four tension cables
    # follow the same curved surface, so light and shadow agree.
    a=Shape()
    colour=(TEAL,SALT,BRICK)[v]
    def point(i,j):
        u=i/16; t=j/8
        x=(u-.5)*8.69;y=(t-.5)*3.94
        z=3.14+(2*u-1)*(2*t-1)*.677+.423*((u-.5)**2+(t-.5)**2)
        return x,y,z
    for i in range(16):
        for j in range(8):
            points=[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)]
            for order in (1,-1):
                a.face(97,colour if (i+v)%7 not in (0,1) else PORCELAIN,points[::order])
            if i%4==0:a.pole(-87,NUT,point(i,j),point(i,j+1),.025,n=5)
            if j in (0,7):
                y=8 if j else 0
                a.pole(-87,NUT,point(i,y),point(i+1,y),.042,n=6)
    for sign in (-1,1):
        for y in (0,8):
            x,b,z=point(0 if sign<0 else 16,y)
            a.pole(87,CEDAR,(x*.905,b*.86,.0),(x,b,z+.28),.111,.084,8)
            a.drum(81,SCORIA,x*.905,b*.86,-.04,.181,.441,8)
            for j in range(6):
                a.drum(-88,STRAW,x,b,z+.041*j,.105,.029,8)
    # Reed lattice that stops short of the roof for through ventilation.
    for sign in (-1.,1.):
        for h in (.577,1.209,1.871):
            a.strut(87,NUT,(sign*.711,1.424,h),(sign*3.999,1.766,h),.091,.108)
        a.drum(87,CEDAR,.754*sign,1.421,.0,.072,2.055)
        for j in range(23):
            x=.803+j*.141
            a.pole(-88,tone(ASH,.75+.055*(j%6)),(sign*x,1.344+.102*x,.22),(sign*x,1.344+.102*x,2.039),.034,n=5)
    return a


def reef_rack(v):
    a=Shape()
    # Slots hold the blades off the wet boards. The rear beam traps
    # the shaft at waist height and each paddle has a different tip.
    for x in (-.67,.67):
        a.drum(87,NUT,x,0.,-.04,.064,1.32,9)
        a.block(-91,ZINC,x,.0,.044,.267,.49,.088)
    for z,y in ((.019,.0),(.99,-.092),(.99,.079)):
        a.block(88,STRAW,.0,y,z+.037,1.555,.346 if z<.021 else .084,.082)
    for j in range(4):
        x=(j-1.5)*.321
        d=2.011+.085*((j+v)%4)
        a.block(88,ASH,x,.0,.383,.236,.047,.494)
        a.drum(87,NUT,x,.0,.083,.033,d,8)
        a.block(91,(BRICK,TEAL,DENIM,MOSS)[(j+v)%4],x,-.03,.266,.241,.046,.168)
        a.pole(-88,NUT,(x-.094,.0,d+.076),(x+.094,.0,d+.076),.044,n=7)
    return a

def shelter(p,site,number=None):
    k=p.key
    coast=DIST[k].coast;v=(k*7+k//4)%3
    q=site.frame(p)
    path(q,site)
    paving(q,site.width,site.depth,coast,1 if coast=='S' else 0)
    u=q.shift(y=site.depth*.5)
    makeporch={'N':snow_porch,'W':brick_arcade,'E':city_cantilever,'S':net_shade}[coast]
    if k in (41,45):makeporch=turnboat
    if k in (42,50):makeporch=pandan
    if k in (49,53):makeporch=storm_blind;v=1 if k==49 else 2
    if k==22:makeporch=storm_blind;v=0
    solid(u,('porch',makeporch.__name__,v),lambda:makeporch(v))
    if k in (22,49,53):
        sit(u,-.482 if k==53 else .841,.47,.0,0,dry=True)
        solid(u,('barometer',k),lambda:tide_gear(49),2.124 if k==53 else -2.253,.221,dry=True)
        y=-1.376;z=3.051
        caption='山口气压站' if k==22 else '海岬避风所'
    elif coast=='N':
        sit(u,.0,.643,dry=True)
        solid(u,('salt',v),lambda:snow_kit(v),dry=True)
        y=-1.623;z=3.01
        caption='山道避风处'
    elif coast=='W':
        sit(u,.0,.687,dry=True)
        solid(u,('crate',v),lambda:goods_corner(v),dry=True)
        y=-1.454;z=3.374
        caption='农贸歇脚廊'
    elif coast=='E':
        for s in (-1.,1.):sit(u,s*1.57,.537,dry=True)
        solid(u,('press',v),lambda:newsbox(v),3.117,-.482,dry=True)
        y=-1.754;z=2.963
        caption='街心候车处'
    elif k in (41,42,45,50):
        mirror=1 if k in (42,45) else -1
        sit(u,mirror*1.222,.488,.12*mirror,3 if k in (41,50) else 0,dry=True)
        solid(u,('coastal',k),lambda:tide_gear(k),-1.874*mirror,.217,.0,-.212*mirror,dry=True)
        if k in (42,50):
            y=-1.344;z=2.622
            caption='葵叶篷'
        else:
            y=-1.483;z=2.477
            caption='船底候渡棚'
        cap=Shape()
        cap.block(87,NUT,.0,y+.117,z,3.292,.157,.485)
        u.put(cap)
    else:
        sit(u,1.301,.537,dry=True)
        solid(u,('rack',v),lambda:reef_rack(v),-2.443,.431,dry=True)
        y=1.521;z=2.219
        caption='海岸风雨亭'
        a=Shape()
        for s in (-1,1):a.drum(87,NUT,s*1.446,1.614,.0,.057,2.461,8)
        u.put(a)
    if number is not None:
        bg={'N':'383e39','W':'694235','E':'1f3440','S':'255e63'}[coast]
        u.sign(number,DIST[k].name+'  '+DIST[k].street,caption,.0,y,z,3.074,.39,.0,
            motif={'N':0,'W':3,'E':2,'S':6}[coast],bg=bg)
    refuse(q,-4.929,.798,'NWES'.index(coast))
    drainage(q,.0,.521)
    u.checkpath('shade'+str(k),[(0.,-site.depth*.5,.0),(0.,-.31,.0)])
    q.shot('porch'+str(k),-1.056,-site.gap-1.816,.143,82.1,-4,hour=10.18)
    q.shot('shelter'+str(k),.07,.343,.0,64. if coast in ('S','W') else 116.,-9,hour=12.2)


def turnboat(v):
    # A salvaged hull laid over two gantries. The ends rake out near
    # the keel and the ribs follow the changing chine, leaving room at
    # the sides for a through route. The inside remains visible from below.
    a=Shape()
    coat=(RIVER,BRICK,PINE)[v]
    for s in (-1.,1.):
        for u in (-1.,1.):
            x=3.287*s;y=1.338*u
            a.drum(81,SCORIA,x,y,-.07,.221,.578,9)
            a.drum(87,NUT,x,y,.494,.124,2.171,10)
            for j in range(4):a.drum(-88,STRAW,x,y,.594+.044*j,.147,.032,10)
            a.strut(87,NUT,(x,y,1.98),(x*.78,y,2.648),.147,.152)
        a.block(87,NUT,3.287*s,.0,2.638,.211,3.231,.207)
        a.block(87,ASH,.0,1.366*s,2.589,6.891,.166,.173)
    def board(j,h,s):
        t=j/8.-1.
        theta=1.518*h/7.
        b=1.-.576*t**4
        return 4.578*t,b*s*1.924*cos(theta),2.575+.451*t**4+sin(theta)*1.322*b
    for s in (-1.,1.):
        for j in range(16):
            for h in range(7):
                pts=[board(j,h,s),board(j+1,h,s),board(j+1,h+1,s),board(j,h+1,s)]
                a.face(87,tone(ASH,.86+.071*((j//3+h)%4)),pts)
                a.face(87,tone(ASH,.86+.071*((j//3+h)%4)),pts[::-1])
                a.strut(-92,(PORCELAIN if h==1 else coat),pts[0],pts[1],.068,.064)
                if j%2==0:
                    a.strut(87,NUT,pts[0],pts[3],.102,.104)
        for x in (-1.,1.):
            a.strut(87,NUT,(4.516*x,.0,3.64),(4.665*x,.0,2.791),.14,.172)
        a.block(87,ASH,.0,s*1.47,2.715,5.755,.127,.107)
    a.block(87,NUT,.0,.0,3.878,8.888,.262,.172)
    for h in (.446,.811,1.321):a.block(87,NUT,.0,1.341,h,6.761,.127,.111)
    for x in (-2.552,2.482):
        a.drum(-91,CHAR,x,.0,2.888,.021,.979,7)
        a.drum(-91,BRONZE,x,.0,2.817,.237,.141,13,top=.106)
        a.globe(-123,LAMP,(x,.0,2.798),.138)
    return a

def pandan(v):
    # Multiple overlapping courses of thatch and a split ridge cap.
    a=Shape()
    for sign in (-1.,1.):
        for x in (-3.227,3.227):
            y=1.173*sign
            a.drum(81,SCORIA,x,y,-.056,.244,.339,9)
            for j in range(3):
                u=x+.071*cos(j*2.094);b=y+.071*sin(j*2.094)
                a.drum(87,ASH,u,b,.273,.074,2.316,7,.059)
            for z in (.396,1.053,2.242,2.34):a.drum(-88,NUT,x,y,z,.162,.081,10)
            a.strut(87,CEDAR,(x,y,1.774),(x*.767,y,2.659),.121)
        a.block(87,ASH,.0,sign*1.195,2.621,7.441,.171,.177)
        for x in np.linspace(-3.675,3.675,11):
            a.pole(87,NUT,(x,sign*1.952,2.378),(x,.0,3.333),.079,n=6)
        for row in range(7):
            h=row/7.
            y1=sign*(2.074-2.093*h)
            y2=sign*(1.592-2.093*h)
            z=2.412+1.116*h
            width=8.616-.661*h
            for i in range(19):
                tr=(i+.5)/19.-.5
                off=.083*sin(i*2.12+row*1.711+sign+v)
                c=tone(STRAW,.64+.055*((i+v+3*row)%6))
                a.strut(88,c,(width*tr,y1+sign*off,z-.47*off),((width-.13)*tr,y2,z+.195),width*.053,.14)
                for s in (-1.,1.):
                    a.pole(-88,tone(c,.72),(width*tr+.107*s,y1+sign*(off+.016),z-.47*off+.008),
                           ((width-.13)*tr+.107*s,y2,z+.269),.012,.021,n=5)
    for x in (-3.227,.0,3.227):
        a.block(87,CEDAR,x,.0,2.552,.172,2.633,.162)
        a.drum(87,NUT,x,.0,2.55,.071,.782,8)
    a.pole(88,NUT,(-4.011,.0,3.556),(4.011,.0,3.556),.199,n=10)
    for i in range(12):
        x=-3.798+i*.696
        a.pole(-88,STRAW,(x,.0,3.558),(x+.067,.0,3.558),.219,n=10)
    for side in (-1.,1.):
        x=3.244*side
        for i in range(7):
            a.block(88,ASH,x,.0,.35+.124*i,.083,2.231,.087)
    return a

def storm_blind(v):
    # Wind-facing shelters at the two exposed ridges, with a sheltered
    # corner behind a battered fieldstone wall and portlights above it.
    a=Shape()
    c=(RUST,MOSS,POST)[v]
    s=1. if v!=1 else -1.
    for j in range(6):
        n=8+j%2
        w=7.895/n
        for i in range(n):
            a.block(81,tone(SCORIA,.725+.121*((i+j*2)%5)),(i-(n-1)*.5)*w,1.342,
                    .115+.223*j,w-.014,.557-.031*j,.214)
        for i in range(3):
            a.block(81,tone(BLOCK,.81+.106*((i+2*j)%4)),3.688*s,.714-.884*i,
                     .115+.223*j,.536-.031*j,.861,.213)
    for j in range(5):
        x=(j-2)*1.795
        a.block(91,POST,x,1.355,1.976,.111,.107,1.317)
        a.strut(91,POST,(x,1.707,2.463),(x,-1.797,3.336),.14,.157)
        if j:a.block(111,GLAZE,x-.887,1.336,1.939,1.776,.051,1.175)
    for side in (-1.,1.):
        x=side*3.602
        a.drum(91,POST,x,-1.222,.0,.11,3.126,9)
        a.strut(91,POST,(x,-1.222,2.457),(x,-.422,2.966),.133,.148)
    a.strut(92,c,(.0,1.948,2.552),(.0,-2.108,3.577),8.751,.171)
    for i in range(19):
        x=(i-9)*.477
        a.strut(-91,ZINC,(x,1.953,2.653),(x,-2.101,3.677),.035,.041)
    a.block(91,POST,.0,-1.238,3.103,8.034,.174,.139)
    a.block(-123,LAMP,.0,-1.244,3.016,1.977,.109,.047)
    a.block(91,c,.0,-2.074,3.482,8.817,.222,.241)
    a.block(91,c,.0,1.371,1.369,7.98,.484,.098)
    return a


def tide_gear(k):
    a=Shape()
    if k in (42,50):
        for j in range(3):
            x=-.816+j*.713
            h=.448+.107*((j+k)%3)
            a.lathe(88,CEDAR,(x,.0,.0),[(.011,.0),(.241,.0),(.338,h),(.313,h),(.219,.082),(.0,.067)],13)
            for t in (.128,.338,h-.064):
                r=.245+.084*t/h
                a.lathe(-88,STRAW,(x,.0,t),[(r,.0),(r+.01,.031)],13)
            if j==2:
                for i in range(6):
                    u=i*1.047
                    a.globe(-106,(SALT,ZINC,MOSS)[i%3],(x+.164*cos(u),.164*sin(u),h-.037),.09,7,.693,4)
            else:
                for i in range(11):
                    u=i*.571
                    a.pole(-88,STRAW,(x+.263*cos(u),.263*sin(u),h*.462),(x+.341*cos(u),.341*sin(u),h+.081),.015,n=6)
                a.drum(-97,(RIVER,BRICK)[j],x,.0,h-.173,.289,.194,15)
    elif k in (49,53):
        for j in range(2):
            x=-.471+j*.942;h=.357+.579*j
            a.block(91,SLATE,x,.0,h*.5,.871,.691,h)
            for y in (-.339,.339):
                for dx in (-.303,.303):a.block(-91,ZINC,x+dx,y,.5*h,.064,.054,h+.019)
            a.block(91,ZINC,x,.0,h,.894,.724,.07)
            if j==0:
                a.drum(91,PINE,x,.0,h+.062,.257,.411,14)
                a.block(-97,SALT,x,.0,h+.481,.588,.419,.098)
            else:
                # Barograph drum, ink arm and brass hood.
                a.drum(90,BRASS,x,.0,h+.032,.263,.092,15)
                a.drum(-96,PAPER,x,.0,h+.113,.199,.316,18)
                for i in range(5):a.drum(-96,RIVER,x,.0,h+.143+.051*i,.201,.006,18)
                a.drum(90,BRASS,x,.0,h+.435,.274,.082,15,.213)
                a.pole(-91,BRONZE,(x-.264,-.172,h+.108),(x+.093,-.211,h+.289),.013,n=6)
                for sign in (-1.,1.):
                    a.pole(90,BRASS,(x+.232*sign,.0,h+.093),(x+.232*sign,.0,h+.499),.019,n=7)
    else:
        for s in (-1.,1.):
            a.drum(87,NUT,.446*s,.0,.0,.073,1.816,9)
            a.block(91,POST,.446*s,.0,.041,.317,.386,.082)
        for z in (.751,1.451):a.block(87,CEDAR,.0,.0,z,1.436,.133,.139)
        for j in range(24):
            uv=np.arange(j,j+2)*pi/12.
            c=(PORCELAIN if j%6<2 else BRICK) if k==41 else (STRAW if j%6<2 else TEAL)
            p=[(.515*cos(t),-.213,1.094+.515*sin(t)) for t in uv]
            a.pole(97,c,*p,.125,n=8)
            a.pole(-88,ASH,*[(.727*cos(t),-.213,1.094+.727*sin(t)) for t in uv],.015,n=6)
            if j%6==0:a.pole(-88,NUT,p[0],(.731*cos(uv[0]),-.213,1.094+.731*sin(uv[0])),.026,n=6)
    return a

