"""The opera house and the upper galleries of the old maritime college.

Working units are metres. The scenery has stacked cutouts, a backcloth and
a carved arch. No generated images, light cards over camera, or outside art.
"""
from forms import *

CLARET=srgb('5e192a')
STAIN=srgb('492b32')
PLUSH=srgb('962b41')
GOLD=srgb('c2914a')
TRIM=srgb('e5c388')
TIN=srgb('32454f')
SOFT=srgb('fecc87')
AQUA=srgb('4b827e')
CHINA=srgb('e6e6d6')
INK=srgb('132033')
ROPE=srgb('b0a28a')

def panel(g,y,c,*points,m=-96):
    # Convex cut-outs. The painted side of each faces the auditorium.
    g.face(m,c,[(x,y,z) for x,z in points],normal=(0.,-1.,0.))

def chord(g,x,z,w,h,c,y,m=-96):
    panel(g,y,c,(x-.5*w,z-.5*h),(x+.5*w,z-.5*h),(x+.5*w,z+.5*h),(x-.5*w,z+.5*h),m=m)

def arc(g,m,c,cx,cz,y,r,start,end,n,width):
    def point(angle):return (cx+r*cos(angle),y,cz+r*sin(angle))
    for j in range(n):
        a=start+(end-start)*j/n
        b=start+(end-start)*(j+1)/n
        g.strut(m,c,point(a),point(b),width,width*.77)

def cloud(g,x,z,w,y):
    # Brushed brass edges on the three-layer cloud cutouts.
    for i in range(3):
        dx=x+(.102*i-.103)*w
        t=w*(.57+.217*(i==1)-i*.078)
        left=dx-t*.5;right=dx+t*.5
        maxz=z+i*.101
        panel(g,y-.008*i,tone(TRIM,.61+.136*i),(left,maxz),(right,maxz),
              (right-.167,maxz+.054),(left+.346,maxz+.054))
        chord(g,y=y-.017-i*.008,x=dx,z=maxz,w=t,h=.014,c=TRIM)

def mountain(g,y,coords,low,shade,shine):
    for i,((x,z),(u,v)) in enumerate(zip(coords,coords[1:])):
        panel(g,y,tone(shade,.884+.082*(i%4)),(x,low),(u,low),(u,v),(x,z))
        if z>v:
            panel(g,y-.008,shine,(x,z-.071),(x,z),(u,v),(u-.644*(u-x),v+.644*(z-v)-.116))
        else:
            panel(g,y-.008,shine,(u,v),(x,z),(u,v-.243))

def boat(g):
    # The near silhouette is framed against reflected light on the water.
    y=.591
    panel(g,y,INK,(-3.84,2.074),(-.239,2.026),(-.587,1.811),(-3.45,1.81))
    panel(g,y-.004,GOLD,(-3.728,2.086),(-.187,2.046),(-.203,2.005),(-3.733,2.038))
    panel(g,y-.011,CHINA,(-3.539,2.171),(-2.294,3.997),(-2.39,2.168))
    panel(g,y-.016,TRIM,(-2.332,2.149),(-2.226,4.352),(-1.082,2.411))
    panel(g,y-.022,SOFT,(-1.68,3.552),(-.38,2.182),(-1.043,2.352))
    for i in range(3):
        z=2.426+i*.367
        a=-2.329+.017*i
        b=-1.127-.219*i
        panel(g,y-.031,GOLD,(a,z),(b,z+.209),(b-.016,z+.234),(a,z+.032))
    g.strut(-87,NUT,(-2.302,y-.046,1.937),(-2.219,y-.046,4.535),.042)
    for j in range(2):
        g.strut(-87,NUT,(-2.219,y-.044,4.459),((-3.968,-.116)[j],y-.044,2.032),.016)
    g.strut(-87,ASH,(-2.342,y-.051,2.117),(-1.063,y-.051,2.367),.038)
    panel(g,y-.057,PLUSH,(-2.217,4.489),(-2.957,4.297),(-2.217,4.261))
    for i in range(9):chord(g,-3.489+i*.347,1.954,.098,.046,SOFT,y-.014,m=-123)
    for i in range(13):
        t=i*.077
        chord(g,-2.162+.18*sin(i*2.635),1.764-.811*t,2.767*(1.-.736*t),.036,INK,y)

def sea_wall(g):
    rng=np.random.default_rng(3510)
    # Moon over the eastern shipping lanes. Quiet near the lit reflection,
    # dense serrated shoreline beyond. The audience views local +X at left.
    g.block(97,INK,0.,1.682,4.872,22.471,.328,8.412)
    g.block(-96,srgb('1a3258'),0.,1.473,4.456,13.918,.063,7.116)
    top,base=srgb('10203f'),srgb('558ead')
    for j in range(46):
        t=j/45
        c=tuple(a+(b-a)*(1.-t)**1.215 for a,b in zip(top,base))
        chord(g,.0,2.227+j*.123,13.377,.126,c,1.429-j*.00088)
    sun=(2.291,5.273)
    for i in range(92):
        x=rng.uniform(-6.197,6.197);z=rng.uniform(4.149,7.537)
        if hypot(x-sun[0],z-sun[1])<1.483:continue
        r=rng.uniform(.011,.038)
        chord(g,x,z,r*1.157,r*1.563,SOFT,1.369,m=-123)
        if i%6==0:
            chord(g,x,z,.146,.014,CHINA,1.367)
            chord(g,x,z,.017,.179,CHINA,1.367)
    x,z=sun
    g.pole(-123,SOFT,(x,1.315,z),(x,1.346,z),1.074,n=52)
    arc(g,-90,TRIM,x,z,1.297,1.153,0.,2*pi,68,.037)
    arc(g,-90,GOLD,x,z,1.291,1.238,-.28,pi-.141,39,.014)
    for j in range(31):
        a=j*pi/30
        u=cos(a);v=sin(a)
        r=1.333+.106*(j%3)
        g.strut(-90,TRIM,(x+1.287*u,1.276,z+1.287*v),(x+r*u,1.276,z+r*v),.019)
    for i,(a,b,w) in enumerate(((-3.647,5.362,4.66),(-.86,6.217,2.57),(3.437,4.513,3.165),(.54,4.168,2.194))):
        cloud(g,a,b,w,1.238-i*.02)
    mountain(g,1.111,[(-6.63,4.476),(-6.,5.015),(-4.778,4.019),(-4.074,4.864),
        (-3.562,4.223),(-2.401,3.774),(-1.829,4.213),(-.387,3.038),(.196,3.636),
        (1.561,2.773),(2.885,3.334),(3.24,3.067),(4.344,3.865),(4.813,3.589),
        (5.374,4.266),(6.63,3.647)],2.292,srgb('2b5677'),srgb('78a29f'))
    mountain(g,1.033,[(-6.63,3.86),(-5.861,4.34),(-3.185,3.046),(-1.63,3.711),
        (.318,2.601),(2.433,2.825),(3.538,3.329),(4.937,3.091),(6.63,4.17)],
        2.232,srgb('173454'),srgb('38658a'))
    chord(g,.0,1.612,13.31,1.644,srgb('234869'),.997)
    for j in range(152):
        x=rng.uniform(-6.01,6.01)
        z=rng.uniform(.913,2.392)
        chord(g,x,z,rng.uniform(.091,.857),rng.uniform(.012,.051),
              (AQUA,srgb('3e7899'),srgb('102c4a'))[j%3],.961-.0007*j)
    for j in range(30):
        r=rng.uniform(.229,1.054)
        x=2.337+.26*sin(j*4.53)
        z=2.358-j*.049
        chord(g,x,z,r+.174,.034,tone(TRIM,.621+r*.379),.846)
    for s in (-1,1):
        for i in range(16):
            x=(5.946-i*.281)*s
            w=rng.uniform(.246,.373)
            z=2.435+rng.uniform(.307,.527)+.619*((x/6.)**2)
            y=.801-i*.009
            chord(g,x,(z+2.411)*.5,w,z-2.411,INK,y)
            panel(g,y-.003,INK,(x-w*.634,z-.036),(x+w*.634,z-.036),(x,z+.157))
            for j in (-1,1):
                chord(g,x+j*.063,z-.146,.052,.106,GOLD if i%3==0 else SOFT,y-.006,m=-123)
                if i%2:chord(g,x+j*.063,2.305,.037,.136,GOLD,y-.006)
    # A lighthouse, gallery, lit lantern and two narrow beam masks.
    chord(g,4.932,3.576,.533,1.537,INK,.626)
    panel(g,.589,CHINA,(4.61,3.109),(5.025,3.109),(4.941,4.509),(4.788,4.509))
    chord(g,4.932,4.458,.662,.109,GOLD,.556)
    chord(g,4.932,4.71,.431,.397,SOFT,.541,m=-123)
    panel(g,.532,INK,(4.551,4.941),(5.31,4.941),(4.932,5.227))
    for x in (4.711,4.932,5.147):chord(g,x,4.71,.029,.431,INK,.512)
    for j in range(4):
        chord(g,4.944,3.326+j*.243,.059,.111,INK,.537)
    for i in range(4):
        u=-1.21+.481*i
        h=5.634+.411*sin(i-.629)
        for s in (-1,1):
            panel(g,.633,INK,(u,h),(u+s*.251,h+.152),(u+s*.091,h+.115))
    boat(g)
    for side in (-1,1):
        for k in range(7):
            x=side*(4.661+.264*k)
            h=1.221+.257*k+.53*sin(k*1.241+side)
            y=.396-.027*k
            for j in range(3):
                top=.941+h*(1.-.173*j)
                low=top-.644*h
                r=.314+j*.067
                panel(g,y-j*.007,INK,(x-r,low),(x+r,low),(x,top))
    for s in (-1,1):
        g.block(87,STAIN,0.,.994,4.531+3.57*s,13.271,.212,.239)
        g.block(87,NUT,6.63*s,.994,4.531,.276,.212,7.331)
    return g


def wings(q):
    # Top and bottom rails with splayed brackets, foot lamps, scalloped
    # backdrop valance, scallop stitching and carved tassel finials.
    a=Shape()
    for x in (-5.983,5.983):
        a.block(87,STAIN,x,-2.748,5.061,.281,.362,8.48)
        a.block(90,GOLD,x,-2.954,5.053,.126,.054,8.51)
        for j in range(4):
            a.block(-90,TRIM,x,-2.951,.958+j*.088,.354,.081,.052)
    for j in range(5):
        z=8.127+.213*j
        a.block(87,(CLARET,STAIN,STAIN,STAIN,CLARET)[j],.0,-2.673,z,22.918-.344*j,.677,.222)
        a.block(-90,GOLD,.0,-3.027,z-.048,22.932-.344*j,.026,.045)
    for bay in range(6):
        cx=3.628*(bay-2.5)
        for j in range(23):
            u=(j-11)/11.
            x=cx+u*1.744
            drop=.377+(.655 if bay in (1,4) else .506)*(1.-u*u)
            y=-2.92-.046*sin(j*1.12)
            a.drum(-97,tone(PLUSH,.829+.235*cos(j*2.839)),x,y,8.102-drop,.111,drop,7,.078)
            a.drum(-90,GOLD,x,y,8.088-drop,.116,.082,8)
        x=cx-1.806
        for j in range(6):
            a.drum(-90,GOLD,x+(j-2.5)*.043,-3.114,7.018+.031*(j%2),.031,.631,6,.011)
        a.globe(-90,TRIM,(x,-3.092,7.673),.146,8,1.29,4)
    a.block(90,GOLD,.0,-2.727,.657,22.14,.046,.08)
    for j in range(29):
        x=(j-14)*.733
        a.block(87,STAIN,x,-2.719,.336,.629,.069,.483)
        a.block(-90,BRONZE,x,-2.76,.351,.477,.014,.332)
        a.block(-87,CLARET,x,-2.776,.351,.434,.022,.281)
        if abs(j-14)<8:
            a.drum(91,TIN,x,-2.574,.782,.124,.083,8)
            a.pole(-91,STAIN,(x,-2.638,.872),(x,-2.463,.943),.114,.146,n=10)
            a.pole(-123,SOFT,(x,-2.463,.943),(x,-2.452,.949),.114,n=9)
    q.put(a,dry=True)
    # A lantern truss is suspended from two transverse roof girders.
    a=Shape()
    for s in (-1,1):
        a.block(91,TIN,s*10.536,-.849,9.273,.183,5.616,.459)
        for u in (-2.751,-.914,.923):
            a.block(91,TIN,.0,u,9.217,21.571,.137,.163)
            for j in range(5):
                x=s*(1.023+2.184*j)
                a.block(-91,BLACK,x,u,9.036,.41,.174,.163)
                for sign in (-1,1):
                    a.block(-91,TIN,x+sign*.219,u,8.803,.089,.069,.533)
                a.pole(-91,BLACK,(x,u-.146,8.886),(x,u+.165,8.27),.189,.294,n=12)
                a.pole(-90,TIN,(x,u+.143,8.311),(x,u+.186,8.232),.319,n=12)
                a.pole(-123,(SOFT,CHINA)[j%2],(x,u+.186,8.232),(x,u+.192,8.221),.253,n=12)
    q.put(a,dry=True)

def box_moulding():
    # Front lies at x=0 toward -X. Between two dividing screens.
    a=Shape()
    a.block(87,STAIN,.0,.0,.146,.27,4.197,1.403)
    for z in (-.56,-.317,.822,1.061):
        a.block(87,NUT,-.013,.0,z,.356,4.21,.146)
        a.block(-90,GOLD,-.197,.0,z,.033,4.229,.041)
    a.block(-97,CLARET,-.155,.0,.28,.052,4.147,.911)
    for j in range(5):
        y=(j-2)*.766
        for t in (-.35,.35):
            a.block(-90,BRONZE,-.189,y+t,.284,.033,.028,.892)
        for r in (.253,.172):
            arc_ornament(a,-.196,y,.28,r)
        for m in (-1,1):
            a.strut(-90,GOLD,(-.213,y+m*.322,.628),(-.213,y+m*.084,.479),.029,.032)
            a.strut(-90,GOLD,(-.215,y+m*.322,-.062),(-.215,y+m*.084,.083),.029,.032)
    for y in (-1.973,1.973):
        a.strut(87,STAIN,(-.147,y,-.501),(.346,y,-1.314),.231,.269)
        a.strut(90,GOLD,(-.158,y,-.617),(.273,y,-1.311),.249,.023)
        a.block(87,NUT,.0,y,.389,.427,.164,1.36)
        a.globe(-90,GOLD,(.0,y,1.157),.137,9,.914,4)
    a.block(-123,SOFT,-.178,.0,-.182,.043,3.842,.041)
    return a

def arc_ornament(a,x,y,z,r):
    for i in range(10):
        t=i*pi/5;u=t+pi/5
        a.strut(-90,GOLD,(x,y+r*cos(t),z+r*sin(t)),(x,y+r*cos(u),z+r*sin(u)),.033)

def boxes(b):
    f=b.front
    for s in (-1,1):
        for j in range(6):
            x=12.241*s
            y=6.94+4.213*j
            if j in (0,5):
                g=Shape()
                g.block(87,STAIN,0.,.0,4.721,.467,.528,9.434)
                g.block(-90,GOLD,-.241,.0,4.721,.07,.211,9.422)
                for z in (.383,2.689,5.877,9.129):
                    for t in range(3):
                        g.block(87 if t!=1 else 90,NUT if t!=1 else GOLD,
                                .0,.0,z+.116*t,.611+.063*t,.681+.059*t,.114)
                # Back of the front proscenium stays clear of both public
                # stage stairs. Place the last support at the back only.
                f.put(g,x,y,.0,.0 if s==1 else pi,10,dry=True)
            if j==5:continue
            for n in (1,2):
                p=b.floor(n)
                p.model('opera.box',box_moulding,12.245*s,y+2.091,.0,
                        .0 if s==1 else pi,10,dry=True)
                p.model('opera.curtain',side_drape,17.965*s,y+2.082,.0,
                        .0 if s==1 else pi,10,dry=True)
    # Flush coffers, stepped ribs and the central rose are fixed to the
    # soffit. Keep well above both upper level balconies.
    for i,y in enumerate((6.228,10.182,14.136,18.09,22.044)):
        g=Shape()
        g.block(87,STAIN,0.,.0,9.478,24.011,.362,.237)
        g.block(-90,GOLD,0.,.0,9.352,24.019,.148,.033)
        for j in range(-4,5):
            x=2.751*j
            g.block(-87,STAIN,x,1.977,9.533,.134,3.866,.132)
            if i<4 and not (i in (1,2) and abs(j)<=1):
                g.drum(-91,GOLD,x,1.977,9.39,.436,.171,10)
                g.drum(-123,SOFT,x,1.977,9.353,.328,.06,10)
        f.put(g,.0,y,dry=True)
    g=Shape()
    for j in range(4):
        radius=3.776-.557*j;z=9.329-j*.098
        g.drum(87 if j%2==1 else 90,STAIN if j%2 else GOLD,.0,.0,z,radius,.082,48)
    g.drum(87,CLARET,0.,.0,8.976,1.857,.083,40)
    for j in range(24):
        a=j*pi/12
        x=cos(a);y=sin(a)
        g.strut(-90,GOLD,(.301*x,.301*y,8.917),(1.599*x,1.599*y,8.917),.061,.071)
        g.globe(-123,SOFT,(1.599*x,1.599*y,8.867),.138,9,1.36,4)
        if j%2==0:
            g.drum(-90,GOLD,1.088*x,1.088*y,8.484,.037,.442,7)
            g.globe(-123,SOFT,(1.088*x,1.088*y,8.418),.138,9,1.56,4)
    g.drum(90,GOLD,0.,.0,8.324,.088,.669,10)
    g.globe(-123,TRIM,(0.,.0,8.068),.481,17,.86,8)
    f.put(g,.0,14.136,dry=True)
    b.floor(2).shot('balcony35',-.172,2.926,.0,90.,-11.,hour=18.23)
    f.shot('house35',-.621,20.723,.303,-90.,12.,hour=20.166)

def side_drape():
    a=Shape()
    a.block(-87,STAIN,.0,.0,2.924,.333,4.218,.209)
    a.block(-90,TRIM,-.156,.0,2.834,.051,4.189,.076)
    for s in (-1,1):
        for j in range(9):
            y=s*(1.084+.117*j)
            x=-.019+.065*sin(j*2.577)
            a.strut(-97,tone(PLUSH,.647+j*.034),(x,y,2.89),
                    (x,s*(1.696+.033*j),1.039),.145,.157)
            a.strut(-97,CLARET,(x,s*(1.696+.033*j),1.039),(x,y,.074),.145,.157)
        a.block(-90,GOLD,.0,s*1.833,1.065,.36,.492,.121)
    return a

