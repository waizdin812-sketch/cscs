"""Household entrance fittings behind the wing doors.

On the narrowest floors only hanging pieces fit. The bench, slat heaters
and shoe trays occupy at most 50 cm next to the wall. A glass partition
can support a freestanding bench but cannot take hooks or pictures.
"""
from joinery import PAINT,WOOD,FABRIC,loft
from forms import Shape,tone,srgb,CREAM,BRASS,NUT,BRONZE,MIST,ASH,DARK,pi,np,sin,cos
from districts import DIST

HARD=srgb('33332e')
LINEN=srgb('e0c9ad')
STEEL=srgb('878e90')
CANE=srgb('976537')
HIDE=srgb('71362b')
TAR=srgb('202123')

def inlay(c,v):
    # Inlaid silhouettes follow a meandering shoreline, ridgeline or
    # arch bridge. Individual veneer strips share the rear wood frame.
    a=Shape()
    w=1.164 if v%2==0 else .859
    bottom=1.293
    h=.753 if v%2==0 else .912
    z=bottom+h*.5
    hot=c in 'SW'
    board=(srgb('e0b98b'),srgb('c2d1c5'),srgb('cb9a78'),srgb('90969c'))[v%4]
    colours=(srgb('a17658'),srgb('5f5a46'),srgb('3a4b3b')) if hot else (
             srgb('778a8b'),srgb('545e61'),srgb('33414c'))
    a.block(-87,WOOD[(v+3)%8],0,-.091,z,w+.117,.068,h+.118)
    a.block(-90,BRASS,0,-.127,z,w+.061,.011,h+.061)
    a.block(-96,LINEN,0,-.137,z,w+.034,.013,h+.034)
    a.block(-96,board,0,-.146,z,w,.009,h)
    a.pole(-96,CREAM,(w*(.157 if v%3 else -.184),-.149,z+.172),
        (w*(.157 if v%3 else -.184),-.155,z+.172),.088+.014*(v%3),n=18)
    rng=np.random.default_rng(4104+v*351+ord(c))
    n=13
    for j in range(3):
        mountain=c=='N'
        points=rng.uniform(-.093 if mountain else -.043,.108 if mountain else .062,n+1)
        xs=np.linspace(-w*.5,w*.5,n+1)
        ys=np.sin(np.linspace(.748*v,4.387+.748*v,n+1))*.051+points+.44-.113*j
        if mountain:ys+=.184*np.maximum(.0,1.-abs(np.arange(n+1)-4-j*1.7)*.471)
        if c=='E':
            for i in range(0,n+1,2):
                ys[i:i+2]=max(.161,ys[i]+np.sin(i+j*2+v)*.143)
        y=-.16-j*.009
        for k in range(n):
            x,x1=xs[k:k+2];z0,z1=bottom+h*ys[k:k+2]
            a.face(-96,colours[j],[(x,y,bottom),(x1,y,bottom),(x1,y,z1),(x,y,z0)],normal=(0,-1,0))
    if c=='S':
        for j in range(2):
            x=w*(.137-.346*j)
            a.face(-96,LINEN,[(x,-.195,bottom+.058),(x+.131,-.195,bottom+.058),
                   (x+.116,-.195,bottom+.289-.082*j)],normal=(0,-1,0))
    elif c=='W':
        for i in range(5):
            x=(i-2)*w*.144
            a.strut(-96,LINEN,(x,-.196,bottom+.043),(x,-.196,bottom+.133+.034*sin(i+v)),.008)
    return a

def cast_iron(v):
    a=Shape()
    patina=(STEEL,DARK,PAINT[0])[v%3]
    for j in range(12):
        x=(j-5.5)*.078
        a.block(91,patina,x,-.217,.482,.058,.142,.529)
        a.pole(-91,tone(patina,1.216),(x,-.272,.216),(x,-.272,.749),.023,n=6)
    for i in (0,1):
        a.pole(91,patina,(-.517,-.206,.265+i*.428),(.517,-.206,.265+i*.428),.037,n=8)
    for s in (-1,1):
        a.block(91,STEEL,s*.316,-.141,.513,.051,.187,.347)
        a.pole(90,BRONZE,(s*.521,-.204,.277),(s*.521,-.204,.006),.021,n=7)
        a.pole(90,BRASS,(s*.46,-.204,.266),(s*.536,-.204,.266),.043,n=7)
    a.drum(-89,CREAM,.513,-.206,.279,.042,.109,8)
    a.block(87,WOOD[(v+1)%8],0,-.216,.839,1.273,.339,.045)
    for i in range(3):
        a.block(-97,FABRIC[(i+v)%8],.284,-.217,.88+i*.051,.43,.269,.046)
    return a

def drying(a,shelf,v):
    # Split boot treads and shanks, with a visible cuff above the heel.
    for pair in range(2):
        colour=HIDE if (pair+v)%2 else DARK
        for half in (-1,1):
            x=(pair-.5)*.522+half*.106
            heel=-.193
            h=.182 if pair==0 else .253
            a.block(-91,TAR,x,-.257,shelf+.027,.146,.287,.043)
            a.block(-97,colour,x,-.218,shelf+.069,.138,.181,.103)
            a.globe(-97,colour,(x,-.339,shelf+.062),.072,8,.77,4)
            a.drum(-97,colour,x,heel,shelf+.081,.077,h-.076,9,.069)
            a.drum(-97,LINEN,x,heel,shelf+h-.012,.074,.029,n=9)
            a.drum(-91,TAR,x,heel,shelf+h+.017,.058,.005,n=9)
            for j in range(3):
                a.block(-97,MIST,x,-.264,shelf+.096+j*.017,.074,.013,.008)

def low_bench(c,v):
    a=Shape()
    wood=WOOD[(2*v+1)%8]
    for side in (-1.,1.):
        a.block(87,wood,.617*side,-.276,.242,.066,.378,.473)
        a.block(-90,BRASS,.618*side,-.276,.033,.077,.396,.062)
    a.block(87,wood,.0,-.276,.101,1.223,.363,.051)
    a.block(87,wood,.0,-.276,.465,1.375,.425,.061)
    loft(a,97,FABRIC[(v+1)%8],.0,-.278,.495,1.257,.397,.071)
    if c in 'NW':drying(a,.126,v)
    elif c=='E':
        for j in (-1.,1.):
            x=.326*j
            a.block(-96,PAINT[(v+int(j))%9],x,-.293,.241,.514,.31,.231)
            a.block(-96,LINEN,x,-.293,.369,.543,.323,.052)
            a.block(-96,LINEN,x,-.455,.261,.167,.01,.073)
    else:
        for j in (-1.,1.):
            x=.313*j
            a.drum(-87,CANE,x,-.287,.126,.124,.25,n=11,top=.167)
            for i in range(5):a.drum(-87,ASH,x,-.287,.147+.049*i,.132+.009*i,.015,11)
    return a

def assigned(c,v):
    a=Shape()
    grain=WOOD[2+v%4]
    if c=='S':
        # Two hand paddles hang from copper hoops.
        a.block(-87,grain,0,-.101,1.618,.941,.083,.107)
        for s in (-1,1):
            x=.223*s
            a.pole(-90,BRONZE,(x,-.08,1.62),(x,-.236,1.62),.057,n=8)
            a.pole(-87,ASH,(x,-.226,1.147),(x,-.226,1.834),.022,n=8)
            a.pole(-87,NUT,(x-.071,-.226,1.834),(x+.071,-.226,1.834),.025,n=8)
            a.block(-87,grain,x,-.227,.935,.203,.059,.489)
            for j in (0.,.192,.257):
                a.block(-97,PAINT[(v+3)%9],x,-.227,.749+j,.209,.067,.044)
    elif c=='W':
        x=.0
        a.block(-87,grain,x,-.118,1.537,.517,.117,1.147)
        a.block(-91,DARK,x,-.184,1.327,.382,.037,.652)
        a.block(-90,BRASS,x,-.213,1.382,.023,.022,.549)
        a.pole(-90,BRASS,(x,-.206,1.162),(x,-.247,1.162),.091,n=13)
        a.pole(-90,BRASS,(x,-.153,1.837),(x,-.277,1.837),.298,n=20)
        a.pole(-89,CREAM,(x,-.276,1.837),(x,-.283,1.837),.25,n=20)
        def d(t,r):return (x+sin(t)*r,-.29,1.837+cos(t)*r)
        for i in range(12):
            t=i*pi/6
            a.strut(-91,DARK,d(t,.193),d(t,.231),.014)
        for k,angle in enumerate((v*.81,.232+v*1.223)):
            a.strut(-91,HARD,d(angle,.0),d(angle,.119+.074*k),.024-.008*k)
    elif c=='N':
        # Skis with tips kicked out over a melt tray.
        a.block(-91,DARK,.0,-.261,.048,.988,.387,.066)
        a.block(-87,grain,.0,-.131,1.398,.894,.143,.091)
        for j in range(4):
            x=.177*(j-1.5)
            colour=PAINT[(v+3*(j//2))%9]
            h=1.726+.222*(j//2)
            a.block(-92,colour,x,-.209,(.083+h)*.5,.109,.026,h-.083)
            a.strut(-92,colour,(x,-.209,h),(x,-.294,h+.147),.109,.023,up=(.0,1.,.0))
            a.block(-97,LINEN,x,-.227,h-.148,.11,.016,.093)
            for z in (.629,.987):a.block(-91,STEEL,x,-.259,z,.079,.08,.103)
    else:
        # Enclosed mailbox wall with key barrels, ledges and a leaflet rack.
        a.block(-87,grain,.0,-.178,1.418,1.043,.245,.723)
        for j in range(6):
            x=(j%3-1)*.33;z=1.259+(j//3)*.319
            a.block(-91,PAINT[(v+1+j//3)%9],x,-.307,z,.311,.028,.301)
            a.block(-91,BLACK_POST,x,-.326,z+.069,.24,.013,.035)
            a.block(-96,LINEN,x-.054,-.326,z-.021,.116,.012,.046)
            a.pole(-90,BRASS,(x+.079,-.322,z-.027),(x+.079,-.349,z-.027),.022,n=8)
    return a
BLACK_POST=srgb('2a2829')

def furnish(p,v,wall,y,length,glass=False):
    if length<.67:return
    s=1 if wall>0 else -1
    coast=DIST[p.key].coast
    variant=v%6
    xx=min(1.,(length-.021)/1.421)
    def hang(kind,factory):
        p.model(('entrance',kind,coast,variant),factory,wall,y,.0,-s*pi*.5,13,
            size=(xx,1.,1.),dry=True)
    if glass:
        if length>1.218:hang('seating',lambda:low_bench(coast,variant))
        return
    if (v//3)%4==1:
        hang('hooks',lambda:assigned(coast,variant))
    else:
        if coast=='N' and v%2:hang('radiator',lambda:cast_iron(variant))
        else:hang('seating',lambda:low_bench(coast,variant))
        hang('inlay',lambda:inlay(coast,variant))

