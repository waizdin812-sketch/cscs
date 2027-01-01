"""Work areas for the larger plots on the inter-district routes.

The whole unit owns its service aisle and working space. Planting coordinates
are in the same local frame as the irrigation line or tree grating. Near
objects and their distant silhouettes share a single measured reservation.
"""
from math import pi,sin,cos
from forms import Shape,BRASS,BRONZE,COPPER,DARK,CREAM,TEAL,ASH,CEDAR,NUT,GREY,MIST,RUBBER,LAMP,WHITE,srgb,tone
from parks import STONE,SLATE,CHAR,BRICK,STRAW,RIVER,SCORIA,IVY,PINE,ZINC,RUST,bench_mesh
from forecourts import SHED_RED,LOAM,OCHRE,ENAMEL

SOLAR=srgb('de9f30')
BAY=srgb('4e8583')
FERN=srgb('688033')
WINE=srgb('914f3d')
NAVY=srgb('284a5c')

def beds(v):
    d=[7.7,6.4,8.72][v]
    for i in range(3+int(v==1)):
        yield (i-1.-.5*int(v==1))*2.958,d

def trellis(v,lite=False):
    # Clear the picking path between rows. Caps, drip lines, the filled
    # header tank and galvanized tie wires are separate from the crops.
    a=Shape()
    wood=[CEDAR,ASH,NUT][v]
    paths=list(beds(v))
    for x,d in paths:
        a.block(105,LOAM,x,.0,.182,1.216,d,.388)
        for side in (-1,1):
            a.block(87,wood,x+side*.628,.0,.209,.107,d,.448)
            a.block(87,wood,x,side*(d*.5-.011),.209,1.292,.129,.445)
        height=[1.847,1.514,2.153][v]
        for j in (-1,0,1):
            y=j*(.5*d-.193)
            a.block(87,wood,x,y,height*.51,.104,.103,height*1.027)
            a.block(87,wood,x,y,height-.091,1.219,.102,.075)
            if not lite:
                a.block(-91,CHAR,x,y,.475,.144,.142,.184)
                for s in (-1,1):
                    a.strut(-87,wood,(x,y,height-.611),(x+s*.472,y,height-.103),.051)
        if not lite:
            for s in (-1,1):
                a.block(-91,ZINC,x+.495*s,.0,height-.039,.026,d-.268,.022)
                a.block(-91,CHAR,x+.459*s,.0,.419,.049,d-.277,.053)
                for j in range(6):
                    y=(j-2.5)*((d-.923)/5.)
                    a.strut(-96,STRAW,(x+s*.478,y,height-.061),(x+s*.317,y,.428),.021)
            a.strut(87,NUT,(x-.057,-.5*d-.25,.0),(x-.057,-.5*d-.296,.853),.063)
            a.block(-91,(BAY,WINE,PINE)[v],x,-.5*d-.313,.749,.581,.051,.227)
            for j in range(2):
                a.block(-91,CREAM,x-.032*j,-.5*d-.348,.782-.081*j,.396-.062*j,.027,.032)
    y=d*.5+.57
    first,last=paths[0][0],paths[-1][0]
    a.block(91,IVY,(first+last)*.5,y,.34,last-first+.214,.086,.098)
    for x,_ in paths:
        a.block(91,CHAR,x,y,.22,.177,.187,.447)
        a.block(91,IVY,x,y-.277,.346,.091,.607,.094)
        if not lite:
            a.drum(-91,RUST,x,y,.44,.049,.117,7)
            a.drum(-91,BRICK,x,y,.547,.124,.028,10)
    a.drum(81,STONE,last,y,-.01,.564,.555,12)
    a.drum(92,(BAY,RUST,NAVY)[v],last,y,.54,.509,1.388,16)
    for z in (.58,1.22,1.863):a.drum(91,DARK,last,y,z,.524,.087,16)
    return a

def fruit_rows(v,lite=False):
    # Six individually planted dwarf fruit trees, with an uninterrupted
    # passage down the centre and a lined trough below each drip loop.
    a=Shape()
    for s in (-1,1):
        x=2.19*s
        a.block(105,LOAM,x,.0,.181,2.211,11.782,.391)
        for t in (-1,1):
            a.block(80,SCORIA,x+1.12*t,.0,.214,.227,11.824,.45)
            a.block(80,SCORIA,x,5.829*t,.214,2.249,.196,.45)
        for j in (-1,0,1):
            y=3.843*j
            a.block(87,CEDAR,x+.476*s,y,.984,.094,.126,1.904)
            if lite:continue
            a.block(-96,(DARK,BRONZE,STRAW)[v],x+.253*s,y,1.656,.524,.054,.127)
            a.block(-91,CHAR,x+.916*s,y,.408,.04,3.883,.04)
            for t in (-1,1):a.block(-91,IVY,x+s*.813,y+t*.644,.417,.236,.031,.054)
        if not lite:
            a.block(87,NUT,x,.0,.43,2.414,.174,.115)
            for j in (-1,1):
                a.block(87,ASH,x+1.131*s,j*2.62,.471,.421,1.786,.105)
    return a

def planting(group,n,tag,v,coast):
    if tag=='vines':
        for x,d in beds(v):
            for s in (-1,1):
                for j in range(6):
                    y=(j-2.5)*(d-.928)/5.
                    n.pins(group,x+.302*s,y,17,.662+.123*(j%2),.372,.847+v*.092)
    elif tag=='fruit':
        trees=('Pear','Holm','Pear') if coast=='W' else ('Banana','Bay','Palm') if coast=='S' else ('Holm','Plane','Copper')
        for s in (-1,1):
            for j in (-1,0,1):
                n.pins(group,2.19*s,3.843*j,trees[v],.526,.37,.586+(j+1)*.045)
                n.ground(group,group.key,2.19*s,3.843*j,1.692,3.134,3,.372,v)

def sawbuck(v,lite=False):
    # Sloping timber store. Logs cross two raised sleepers at different
    # lengths, the pegs carry the lateral load. Unsplit ends stay exposed.
    a=Shape()
    w=[4.81,5.16,4.24][v]
    c=[PINE,RUST,SLATE][v]
    for sx in (-1,1):
        for sy in (-1,1):
            x=sx*(w-.414)
            y=sy*1.578
            h=3.512-sy*.361
            a.block(81,STONE,x,y,.172,.566,.483,.366)
            a.block(87,CEDAR,x,y,h*.5,.234,.233,h)
            a.strut(87,NUT,(x,y,h-.783),(x-sx*.948,y,h-.111),.17)
            a.strut(87,NUT,(x,y,h-.776),(x,y-sy*.789,h-.231+sy*.185),.137)
        a.strut(87,NUT,(x,-1.938,3.949),(x,1.938,3.066),.184)
        for j in (-1,1):
            a.block(87,NUT,sx*w*.387,j*.831,.132,w*.558,.225,.22)
    for sy in (-1,1):
        a.block(87,ASH,.0,sy*1.578,3.421-sy*.361,2*w-.121,.188,.222)
    a.strut(95,c,(.0,-2.051,4.109),(.0,2.051,3.175),2*w,.138)
    if not lite:
        for j in range(16):
            x=w*(j-7.5)*.1295
            a.strut(-91,ZINC,(x,-2.049,4.183),(x,2.049,3.248),.032,.042)
    for k in range(3):
        x=(k-1)*w*.566
        width=w*.534
        a.block(87,NUT,x,.0,.263,width,2.685,.201)
        for s in (-1,1):a.block(91,DARK,x+s*.489*width,.0,.977,.101,2.568,1.467)
        if lite:
            a.block(87,ASH,x,.07,1.129,width-.107,2.43,1.537)
            continue
        for j in range(4+(k+v)%3):
            for i in range(5-j%2):
                r=(width-.14)/10.
                u=x+(i-2.+.5*(j%2))*2.*r
                z=.362+r*(1.+1.749*j)
                p=-1.443+.083*((i+2*j+k+v)%4)
                a.pole(87,(NUT,BRONZE,CEDAR)[(j+k)%3],(u,p,z),(u,1.355,z),r*.991,n=9)
                a.pole(-87,ASH,(u,p-.023,z),(u,p+.046,z),r*.838,n=10)
                if not (i+j)%2:
                    a.pole(-87,CEDAR,(u,p-.029,z),(u,p-.018,z),r*.442,n=9)
    return a

def canopy(v,lite=False):
    # A public loggia, open to the street on all four sides. Seats face
    # the two long aisles. The fabric is draped between the outer rafters.
    a=Shape()
    c=[NAVY,PINE,TEAL][v]
    deck=[ASH,CREAM,CEDAR][v]
    width=3.922 if v==0 else 4.533
    reach=2.442
    for sx in (-1,1):
        x=width*sx
        for sy in (-1,1):
            y=reach*sy
            a.block(81,STONE,x,y,.195,.454,.436,.403)
            a.block(91,c,x,y,1.935,.18,.17,3.235)
            for z in (.492,3.18):a.block(-91,BRASS,x,y,z,.264,.269,.094)
            a.strut(91,c,(x,y,2.659),(x-.793*sx,y,3.434),.102)
            a.strut(91,c,(x,y,2.659),(x,y-.745*sy,3.434),.102)
        a.block(87,deck,x,.0,3.481,.263,2*reach+.897,.211)
        if not lite:
            a.extend(bench_mesh(v),(x-sx*.855,.0,.0),-sx*pi*.5)
            a.drum(-91,CHAR,x-sx*.724,.0,3.091,.034,.42,8)
            a.drum(-91,c,x-sx*.724,.0,3.016,.282,.181,14,.094)
            a.globe(-123,LAMP,(x-sx*.724,.0,3.014),.167,n=9,rows=4,high=.746)
    for sy in (-1,1):
        a.block(87,deck,.0,reach*sy,3.536,2*width+.805,.225,.22)
    for j in range(15 if not lite else 7):
        x=(j-(7 if not lite else 3))*width/(7 if not lite else 3)
        a.block(87,deck,x,.0,3.707,.12 if not lite else .257,2*reach+.872,.138)
    if v!=1:
        for i in range(4):
            x=(i-1.5)*width*.5
            if i==2 and v==0:continue
            for j in range(6):
                y0=(j-3)*reach*.366
                y1=(j-2)*reach*.366
                z0=3.731-.381*sin(j*pi/6.)
                z1=3.731-.381*sin((j+1)*pi/6.)
                a.strut(96,(CREAM,c,STRAW,c)[i],(x,y0,z0),(x,y1,z1),.478*width,.044)
    else:
        a.block(95,PINE,.0,.0,3.881,2*width+.479,2*reach+.721,.227)
        if not lite:
            for s in (-1,1):
                a.block(91,ZINC,.0,s*(reach+.373),3.956,2*width+.62,.128,.204)
                a.block(87,c,.0,s*(reach+.381),3.676,2*width+.62,.094,.242)
    return a

def basin(v,lite=False):
    # A shallow stone pool. The sculpture differs with the district.
    a=Shape()
    wall=(SCORIA,STONE,SLATE)[v]
    n=14 if lite else 28
    a.drum(81,wall,.0,.0,-.009,3.452,.138,n)
    a.drum(83,(RIVER,TEAL,NAVY)[v],.0,.0,.126,3.217,.136,n)
    a.drum(-108,BAY,.0,.0,.247,3.084,.191,n)
    for j in range(n):
        t=j*2*pi/n
        w=2*sin(pi/n)*3.336
        a.block(81,wall,3.172*cos(t),3.172*sin(t),.364,.384,w,.471,t)
        if lite:continue
        a.block(81,tone(CREAM,.874+.051*((j+v)%3)),3.218*cos(t),3.218*sin(t),.562,.538,w,.161,t)
        if j%7==0:
            a.block(91,DARK,3.371*cos(t),3.371*sin(t),.341,.076,.786,.118,t)
            a.block(-123,LAMP,3.411*cos(t),3.411*sin(t),.351,.026,.635,.041,t)
    a.drum(81,wall,.0,.0,.179,.733,.918,n,.643)
    a.drum(90,BRONZE,.0,.0,1.086,.737,.147,n)
    # Three interlocked rings, a helical fan, or two bronze sails.
    if v==0:
        for j in range(3):
            u=j*2.094
            def loop(t):
                r=.528+1.088*cos(t)
                return (cos(u)*r,sin(u)*r,2.36+1.197*sin(t))
            for i in range(n):
                a.strut(90,BRASS if j==1 else BRONZE,loop(i*2*pi/n),loop((i+1)*2*pi/n),.163,.218)
    elif v==1:
        a.drum(91,DARK,.0,.0,1.176,.123,3.356,12)
        for j in range(21):
            k=j*.356
            z=1.452+j*.145
            length=.487+1.278*sin((j+1)*pi/22)
            a.block(90,(BRONZE,COPPER,BRASS)[j%3],cos(k)*length*.5,sin(k)*length*.5,z,
                    length+.056,.174,.152,k)
    else:
        for s in (-1,1):
            pts=[(.066*s,.0,1.184),(.236*s,.0,4.759-.516*s),(1.81*s,.0,1.686)]
            a.face(-90,BRASS,pts)
            a.face(-90,COPPER,pts[::-1])
            for p,q in zip(pts,pts[1:]+pts[:1]):a.strut(90,BRONZE,p,q,.187,.136)
    return a

def pallet_truck(v,lite=False):
    # Low forks under a banded pallet. Local +X is the direction of travel.
    a=Shape()
    c=(SOLAR,WINE,ENAMEL)[v]
    a.block(91,DARK,-.138,.0,.457,2.284,1.056,.351)
    a.block(91,c,-.769,.0,.787,1.082,1.188,.503)
    a.block(91,c,-1.186,.0,.694,.312,1.074,.751)
    a.block(91,DARK,.015,.0,.792,.785,.976,.336)
    a.block(91,c,.589,.0,.636,.436,1.108,.337)
    a.block(91,c,-.112,.0,2.234,1.688,1.349,.076)
    a.block(-91,NAVY,-.128,.0,2.273,1.443,1.059,.045)
    a.drum(-91,CHAR,-.784,-.46,2.25,.124,.059,10)
    a.drum(-123,OCHRE,-.784,-.46,2.298,.1,.14,10,.082)
    for s in (-1,1):
        y=.554*s
        for j in (-1,1):
            r=.346 if j>0 else .293
            x=.828*j-.034
            a.pole(114,RUBBER,(x,.386*s,r),(x,.683*s,r),r,n=12)
            a.pole(91,c,(x,.677*s,r),(x,.703*s,r),r*.582,n=10)
            if lite:continue
            a.pole(-91,DARK,(x,.701*s,r),(x,.733*s,r),r*.294,n=8)
            for i in range(6):
                u=x+r*.423*cos(i*pi/3)
                z=r+r*.423*sin(i*pi/3)
                a.pole(-91,ZINC,(u,.699*s,z),(u,.718*s,z),.016,n=6)
        for x in (-.773,.654):
            a.strut(91,DARK,(x,y,.71),(x-.065,y,2.214),.092,.084)
        a.block(91,CHAR,.98,s*.395,1.377,.138,.179,2.317)
        a.block(91,CHAR,1.113,s*.393,1.214,.119,.106,2.094)
        a.block(91,DARK,1.242,s*.342,.441,.105,.091,.722)
        a.block(91,DARK,1.883,s*.342,.121,1.419,.164,.073)
        if not lite:
            a.drum(-91,ZINC,.988,s*.243,.243,.048,1.698,9)
            a.block(-91,DARK,-1.334,.371*s,.871,.056,.213,.176)
            a.block(-91,SHED_RED,-1.369,.371*s,.883,.031,.178,.112)
            a.block(-91,CREAM,.739,y,2.083,.123,.144,.121)
    a.block(91,CHAR,.986,.0,2.507,.14,1.0,.117)
    a.block(91,CHAR,1.219,.0,.704,.093,1.211,.179)
    if not lite:
        a.block(91,RUBBER,-.241,.0,1.028,.497,.661,.155)
        a.strut(91,RUBBER,(-.43,.0,1.049),(-.57,.0,1.542),.694,.134)
        a.strut(91,CHAR,(.548,.0,.669),(.292,.0,1.308),.079)
        a.pole(91,DARK,(.302,.0,1.307),(.286,.0,1.332),.212,n=13)
        for j in range(4):
            a.block(91,DARK,.946,.0,.537+j*.429,.111,.821,.078)
            a.strut(-91,CHAR,(.31,-.21+j*.119,.82),(.259,-.21+j*.119,1.113),.025)
    for i in (-1,0,1):a.block(87,NUT,1.977,i*.624,.103,1.272,.141,.174)
    a.block(87,ASH,1.977,.0,.206,1.314,1.394,.079)
    for i in (-1,1):
        for j in (-1,1):
            for k in range(2):
                a.block(87,(ASH,STRAW,CEDAR)[(k+v)%3],1.977+.313*i,.329*j,.474+k*.465,.613,.637,.451)
        a.block(-96,CHAR,1.977+.309*i,.0,.718,.048,1.353,.97)
    return a

WINGS={'vines':trellis,'fruit':fruit_rows,'arbor':canopy,'artpool':basin,'lift':pallet_truck,'woodpile':sawbuck}
