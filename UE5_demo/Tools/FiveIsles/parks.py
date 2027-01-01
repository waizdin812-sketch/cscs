"""Shared stonemasonry, storm drains and street furniture.

All local coordinates are metres. The accessible edge of a court is y=0,
and the path heads down the verge to meet the sidewalk at y=-gap.
"""
from parcels import *
from walklinks import top
from lanes import lampstand
from gardens import Nursery

SLATE=srgb('536068')
PAVERS=srgb('b2a695')
SCORIA=srgb('7c675e')
BLOCK=srgb('998f80')
CHAR=srgb('373332')
MOSS=srgb('536452')
PORCELAIN=srgb('ded5bd')
MORTAR=srgb('716e67')
STRAW=srgb('c7a069')
PINE=srgb('34554b')
WIRE=srgb('666762')
BRICK=srgb('9f5038')
STONE=srgb('7a827e')
IVY=srgb('738553')
GRAIN=srgb('766964')
RIVER=srgb('427781')
SALT=srgb('e6d4ac')
ZINC=srgb('828d92')
RUST=srgb('7e4534')
DRAB=srgb('4e4e45')
POST=srgb('334154')
COAST={'W':(80,SCORIA),'E':(82,PAVERS),'N':(81,STONE),'S':(86,SALT)}

def solid(p,key,fn,x=.0,y=.0,z=.0,angle=.0,scale=(1.,1.,1.),reuse=False,dry=False):
    parts=p.b.family(('shared',key),fn)
    p.put(parts,x,y,z,angle,size=scale,k=10,dry=dry)
    if reuse:p.put(parts,x,y,z,angle,k=11,flag=1,hard=False,size=scale,dry=dry)

def close(p,key,fn,x=.0,y=.0,z=.0,angle=.0,scale=(1.,1.,1.),dry=False):
    p.model(('detail',key),fn,x,y,z,angle,size=scale,k=13,hard=False,dry=dry)

def outside_light(p,x,y,mode=1):
    solid(p,('walklight',mode),lambda:lampstand(POST if mode else DARK,mode),x,y)

def paving(p,width,depth,coast,course=0):
    # A thin supported deck. Inset bands and custom joint spacing at
    # the threshold avoid the look of a single scaled floor texture.
    mat,c=COAST[coast]
    if course==1:mat,c=88,CEDAR
    if course==2:mat,c=106,SLATE
    if course==3:mat,c=82,MIST
    if course==4:mat,c=82,BRICK
    key=(width,depth,mat,c)
    def kerb():
        a=Shape()
        a.block(mat,c,.0,depth*.5,-.124,width,depth,.248)
        for s in (-1.,1.):
            x=(width*.5-.122)*s
            a.block(-81,tone(c,.766),x,depth*.5,.007,.243,depth,.014)
        if mat==106:return a
        if mat!=88:
            for v in (.122,depth-.122):a.block(-81,tone(c,.719),0.,v,.008,width-.501,.211,.012)
            for sign in (-1.,1.):
                a.block(-81,tone(c,.771),1.563*sign,depth*.5,.009,.101,depth-.54,.013)
                a.block(-90,BRONZE,1.612*sign,depth*.5,.012,.013,depth-.54,.012)
        return a
    def between():
        a=Shape()
        if mat==88:
            for j in range(int(depth/.223)):
                a.block(-87,tone(c,.46),.0,.183+.223*j,.002,width-.489,.012,.005)
            for sign in (-1.,1.):
                for v in np.arange(.34,depth,.446):
                    a.block(-91,ZINC,sign*(width*.5-.317),v,.004,.021,.021,.006)
        else:
            for x in np.arange(2.7,width*.5-.47,2.498):
                for sign in (-1.,1.):
                    a.block(-81,tone(c,.61),sign*x,depth*.5,.003,.023,depth-.55,.006)
            for y in np.arange(1.,depth-.3,1.284):
                a.block(-81,tone(c,.71),0.,y,.004,width-.538,.016,.007)
        return a
    solid(p,('walk',key),kerb,reuse=True)
    if mat!=106:close(p,('walk',key),between)
    p.parcel(.0,depth*.5,width,depth,2)

def path(p,strip,material=None,width=2.99):
    length=strip.gap
    if length==0.:return
    edge=.122 if strip.axis%2 else .116
    coast=DIST[p.key].coast
    m,c=material or COAST[coast]
    variant=(p.key*5+int(strip.width)+strip.axis+int(p.key/4))%3
    style={'N':('truss','stone','rope'),'W':('wood','truss','stone'),
           'S':('rope','wood','rope'),'E':('flush','planter','lamp')}[coast][variant]
    if material is None:
        if style in ('wood','rope'):m,c=88,(ASH,CEDAR,NUT)[variant]
        if style=='truss' and coast=='N':m,c=87,tone(NUT,1.283)
        if style in ('stone','lamp'):m,c=81,STONE
    grades=((-length-.137,edge+.003),(-length+.072,edge+.003),(-.09,.027),(.021,.027))
    def body():
        t=top(m,c,width,grades,False)
        def z_at(s):return .027+(edge-.027)*s/length
        if m in (87,88):
            for y in np.arange(.198,length-.033,.254):
                t.block(-87,tone(c,.436),.0,-y,z_at(y)+.005,width-.22,.013,.006)
        for side in (-1.,1.):
            x=side*(width*.5-.09)
            t.strut(-81,STONE,(x,-length+.081,edge+.008),(x,-.083,.031),.172,.031)
            if length<3.:continue
            n=max(2,round(length/1.926))
            samples=np.linspace(.388,length-.424,n+1)
            if style in ('rope','stone','wood','truss','planter','flush'):
                for i,y in enumerate(samples):
                    z=z_at(y)
                    if style in ('rope','wood','truss'):
                        t.drum(87,CEDAR if style=='rope' else NUT,x,-y,z-.077,.09,1.116,8,.074)
                        if style=='rope':
                            for j in range(4):t.drum(-88,STRAW,x,-y,z+.863+.031*j,.095,.025,8)
                        else:t.block(91,CHAR,x,-y,z+.998,.187,.18,.103)
                    elif style=='stone':
                        t.block(81,SCORIA,x,-y,z+.353,.248,.306,.749)
                        t.block(81,tone(BLOCK,1.327),x,-y,z+.747,.298,.327,.084)
                    elif i%2==0:
                        t.block(91,POST,x,-y,z+.232,.134,.164,.491)
                        t.block(-123,LAMP,x,-y,z+.51,.139,.169,.097)
                        t.block(91,TEAL,x,-y,z+.59,.151,.176,.068)
                    if i==0:continue
                    u=samples[i-1]
                    if style=='rope':
                        for height in (.398,.916):
                            def rope(b):
                                pos=u+(y-u)*b
                                return x,-pos,z_at(pos)+height-.161*sin(b*pi)
                            for j in range(6):t.pole(88,STRAW,rope(j/6.),rope((j+1)/6.),.033,n=6)
                    elif style in ('wood','truss'):
                        for h in (.267,.89):
                            t.strut(87,ASH,(x,-u,z_at(u)+h),(x,-y,z+h),.082,.112)
                        if style=='truss':
                            for j in range(2):
                                t.strut(87,NUT,(x-.027*j,-u,z_at(u)+.321+.51*j),
                                        (x-.027*j,-y,z+.831-.51*j),.041,.076)
                    elif style=='stone':
                        t.strut(81,STONE,(x,-u,z_at(u)+.199),(x,-y,z+.199),.188,.401)
                        t.strut(81,BLOCK,(x,-u,z_at(u)+.42),(x,-y,z+.42),.228,.076)
                    elif style=='planter' and i%2:
                        t.strut(81,MORTAR,(x,-u-.353,z_at(u)+.116),(x,-y+.353,z+.116),.264,.258)
                        for j in range(5):
                            b=u+.371+(y-u-.741)*j/4
                            t.globe(-104,tone(MOSS,.91+.163*(j%2)),(x,-b,z+.274),.151,6,1.447,3)
                continue
            # Low retaining sides carry a handrail across the deeper
            # drainage channels. Keep a rest at each end of the rail.
            for i in range(n+1):
                v=.388+(length-.817)*i/n
                z=edge*v/length
                t.drum(91,POST,x,-v,z-.192,.044,1.051,8)
                t.drum(-90,BRONZE,x,-v,z+.793,.058,.05,8)
            for h in (.364,.847):
                t.pole(91,BRASS if h>.8 else POST,(x,-.38,h),(x,-length+.397,h+edge),.044,n=8)
        return t
    solid(p,('footpath',round(length,3),width,m,c,edge,style),body)
    p.parcel(.0,-length*.5,width,length,1)
    p.checkpath('verge'+str(p.key),[(.0,-length-.421,edge),(.0,-.12,0),(.0,.69,0)],step=.389)

def bench_mesh(style):
    a=Shape()
    wood=(CEDAR,ASH,NUT,STRAW)[style]
    steel=(CHAR,POST,DARK,PINE)[style]
    if style==2:
        a.block(81,STONE,.0,.0,.189,2.179,.563,.397)
        a.block(81,SLATE,.0,.0,.366,2.327,.69,.085)
    else:
        for side in (-1.,1.):
            x=.825*side
            if style==1:
                a.block(81,MORTAR,x,0.,.211,.228,.619,.447)
            else:
                for s in (-1.,1.):
                    y=.209*s
                    a.block(-91,steel,x,y,.025,.176,.136,.04)
                    a.strut(91,steel,(x,y,.021),(x,.151*s,.408),.072,.086)
                a.block(91,steel,x,.0,.4,.118,.659,.086)
            a.strut(91,steel,(x,.197,.416),(x,.383,.947),.059,.065)
            a.strut(-91,steel,(x,.198,.43),(x,.23,.227),.064,.082)
            for sign in (-1.,1.):
                a.drum(-91,ZINC,x+.041*sign,-.211,.045,.017,.019,6)
        for j in range(4):
            z=.542+.125*j
            y=.182+.041*j
            a.block(87,tone(wood,.886+.076*(j%3)),0.,y,z,2.166,.052,.106)
            for x in (-.83,.83):a.pole(-91,ZINC,(x,y-.036,z),(x,y-.024,z),.012,n=6)
        if style in (0,3):
            for sign in (-1,1):
                x=1.021*sign
                a.pole(91,steel,(x,.255,.678),(x,-.277,.678),.029)
                a.pole(91,steel,(x,-.259,.652),(x,-.259,.47),.029)
    for j in range(5):
        a.block(88,tone(wood,.886+.046*(j%4)),0.,-.266+j*.109,.453,2.201,.099,.073)
        for side in (-1.,1.):a.drum(-91,ZINC,side*.824,-.266+j*.109,.488,.009,.006,6)
    return a

def sit(p,x,y,yaw=.0,k=None,dry=False):
    s='NWES'.index(DIST[p.key].coast) if k is None else k
    solid(p,('seat',s),lambda:bench_mesh(s),x,y,.0,yaw,dry=dry)

def refuse(p,x,y,style):
    def build():
        a=Shape()
        a.drum(91,POST,.0,.0,.0,.277,.773,14,top=.323)
        a.drum(-91,DARK,.0,.0,.763,.305,.019,14)
        c=[PINE,NUT,DENIM,TEAL][style]
        for i in range(18):
            u=2*pi*i/18
            a.strut(-91 if style==2 else -87,c,(.282*cos(u),.282*sin(u),.06),
                    (.326*cos(u),.326*sin(u),.759),.076,.032)
        a.lathe(91,CHAR,(.0,.0,.713),[(.331,.0),(.351,.0),(.337,.086),(.244,.123),(.171,.104),(.171,.086)],16)
        return a
    solid(p,('trash',style),build,x,y)

def drainage(p,x,y,yaw=0.,w=1.153):
    def slats():
        a=Shape()
        a.block(-91,BLACK,0.,0.,.007,w,.26,.011)
        for i in (-1,1):a.block(-91,WIRE,0.,.128*i,.014,w,.027,.023)
        for u in np.arange(-w*.5+.021,w*.5,.056):a.block(-91,WIRE,u,.0,.021,.024,.229,.015)
        return a
    close(p,('drain',w),slats,x,y,0.,yaw)

