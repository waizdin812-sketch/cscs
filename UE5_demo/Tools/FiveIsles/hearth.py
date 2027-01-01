"""Low counters, movable service furniture and storage, measured in metres.
The window-side kitchen has no continuous upper cupboards. Appliances,
extractor slot and refrigerator all fit below the worktop.
"""
from forms import *

CELADON=srgb('689e95')
IVORY=srgb('fbf3db')
CLOVE=srgb('885735')
CELERY=srgb('72933e')
TOMATO=srgb('b83a24')
TURMERIC=srgb('e4ac34')
IRON=srgb('343b40')
OAT=srgb('d9c093')
FLOUR=srgb('dac7aa')
ALLOY=srgb('8a9696')
GASKET=srgb('24212a')
CORK=srgb('866347')
SPICE=(CLOVE,TOMATO,TURMERIC,CELERY,PAPER)
BOWL=(CELADON,IVORY,TOMATO,DENIM,OAT)

def china(a,x,y,z,style,n,deep):
    c=BOWL[style%5]
    r=.109 if deep else .137
    for i in range(n):
        p=z+i*(.027 if deep else .018)
        if deep:
            profile=[(.0,.0),(.048,.0),(.086,.035),(r,.079),(r-.008,.082),(.079,.043),(.042,.016),(.0,.016)]
        else:
            profile=[(.0,.0),(.082,.0),(r,.029),(r-.006,.033),(.093,.014),(.0,.014)]
        a.lathe(-89,IVORY if i%3 else c,(x,y,p),profile,13)
        if i==n-1:
            zz=.08 if deep else .03
            a.lathe(-89,IRON if c==IVORY else CLOVE,(x,y,p+zz),[(r-.007,.002),(r+.001,.003),(r+.002,-.004)],14)

def jar(a,x,y,z,style,large=False):
    r=.076 if large else .052
    h=(.198 if large else .111)+.021*(style%3)
    a.lathe(-89,SPICE[style%5],(x,y,z),[(r-.01,.0),(r,.012),(r,h-.027),(.79*r,h-.012),(.79*r,h)],9)
    a.drum(-96,IVORY,x,y,z+.036,r+.001,h*.388,9)
    a.block(-96,CLOVE,x,y-r-.002,z+.047+h*.138,r*.881,.006,.013)
    a.drum(-87,CORK,x,y,z+h-.004,r*.94,.033,10)

def pitcher(a,x,y,z,c):
    a.lathe(-89,c,(x,y,z),[(.051,.0),(.096,.018),(.112,.141),(.073,.227),
            (.064,.273),(.072,.292),(.062,.298),(.052,.267),(.062,.227),(.094,.134)],13)
    pts=[(x+.072+.092*cos(t),y,z+.164+.096*sin(t)) for t in np.linspace(-1.23,1.653,10)]
    for p,q in zip(pts,pts[1:]):a.pole(-89,c,p,q,.016,n=6,cap=False)
    a.pole(-89,c,(x-.092,y,z+.135),(x-.178,y,z+.26),.043,.024,n=10)

def bread(a,x,y,z,style):
    a.block(-87,ASH,x,y,z+.017,.451,.267,.034)
    a.block(-87,ASH,x+.242,y,z+.018,.119,.071,.031)
    a.globe(-117,tone(OAT,.847+.076*(style%3)),(x-.07,y,z+.104),.108,10,high=.702,rows=6)
    for s in (-1.,1.):a.block(-117,FLOUR,x-.066+.036*s,y,z+.176,.018,.056,.006,.275)
    for i in range(3):
        u=x+.087+.037*i
        a.block(-117,CLOVE,u,y,z+.092,.024,.133,.117)
        a.block(-117,FLOUR,u+.002,y,z+.097,.025,.122,.112)

def hutch(a,level,z,theme):
    # Each shelf has a purpose. Depth .57, inner width 1.094, rise .402.
    kind=(level+(theme*3)%5)%6
    if kind==0:
        china(a,-.358,-.037,z,theme,4,True)
        china(a,-.044,.052,z,theme+1,6,False)
        china(a,.314,-.051,z,theme,3,False)
    elif kind==1:
        for j in range(3):jar(a,-.389+.191*j,-.068,z,theme+j,True)
        for j in range(2):
            for i in range(2):jar(a,.199+.127*j,.069-.164*i,z,theme+j+i*2)
    elif kind==2:
        pitcher(a,-.276,-.047,z,CELADON)
        a.drum(-87,ASH,.238,.013,z,.211,.034,14)
        for i in range(3):
            u=.238+.116*cos(2.094*i);v=.013+.116*sin(2.094*i)
            c=BOWL[(theme+i)%5]
            a.lathe(-89,c,(u,v,z+.033),[(.039,.0),(.062,.113),(.054,.117),(.032,.009),(.0,.008)],9)
    elif kind==3:
        for i in range(4):
            a.block(-96,(CELADON,OAT,IVORY,DENIM)[(theme+i)%4],
                -.248+.012*cos(i),-.059,z+.031+i*.06,.471,.313,.059,.031*sin(i))
        a.drum(-91,ALLOY,.271,-.018,z,.172,.178,13)
        a.drum(-91,IRON,.271,-.018,z+.177,.182,.021,13)
        a.drum(-91,GASKET,.271,-.018,z+.19,.029,.037,9)
        a.drum(-91,IRON,.271,-.018,z+.22,.055,.016,9)
        for i in (-1.,1.):a.block(-91,GASKET,.271+.191*i,-.018,z+.148,.109,.067,.037)
    elif kind==4:
        for j in range(2):
            u=.258*(-1 if j==0 else 1)
            a.block(-87,tone(CORK,1.+.18*j),u,-.0,z+.131,.458,.407,.261)
            for i in range(5):
                a.block(-87,ASH,u,-.209,z+.03+i*.048,.462,.017,.014)
            a.block(-87,IRON,u,-.22,z+.19,.133,.009,.061)
    else:
        china(a,-.329,-.048,z,theme,5,False)
        for i in range(6):
            a.block(-96,BOWL[(theme+i)%5],-.106+i*.102,-.018,z+.139,.083,.271,.279)
            a.block(-96,IVORY,-.106+i*.102,-.155,z+.19,.061,.008,.012)
            a.block(-96,FLOUR,-.106+i*.102,-.155,z+.096,.049,.008,.052)

def icebox(a,hue):
    a.block(91,ALLOY,.0,.0,.441,.795,.626,.864)
    a.block(85,IVORY,.0,-.018,.861,.842,.674,.051)
    for j in range(2):
        z=.285+j*.363
        a.block(91,IVORY if j else ALLOY,.0,-.345,z,.776,.052,.338)
        a.block(-91,IRON,.0,-.392,z+.108,.557,.036,.031)
        for s in (-1.,1.):a.block(-91,ALLOY,.251*s,-.376,z+.108,.042,.041,.037)
    a.block(-91,GASKET,.0,-.321,.062,.724,.036,.083)
    for i in range(11):a.block(-91,ALLOY,-.314+.062*i,-.341,.062,.017,.01,.066)
    a.block(-91,hue,.271,-.377,.598,.161,.012,.049)

def return_bar(a,grain,colour,style):
    a.block(112,grain,.0,.077,.472,1.051,.412,.921)
    a.block(85,IVORY,.0,-.041,.952,1.203,.724,.063)
    for v in (-1.,1.):
        a.block(112,grain,v*.561,-.042,.471,.067,.685,.926)
        a.block(-112,tone(grain,.771),v*.254,.291,.472,.489,.034,.787)
        a.block(-90,BRASS,v*.254,.322,.774,.168,.024,.023)
    a.block(-112,colour,.0,-.141,.498,1.039,.035,.694)
    for j in range(9):a.block(-112,tone(grain,.77),-.448+.112*j,-.163,.49,.024,.033,.733)
    a.pole(91,ALLOY,(-.587,-.318,.196),(.591,-.318,.196),.026,n=8)
    if style%2:
        bread(a,-.228,-.086,.985,style)
        jar(a,.294,.058,.985,1)
        jar(a,.432,.016,.985,2)
    else:
        pitcher(a,.213,.041,.985,colour)
        china(a,-.294,.024,.985,style,2,False)

