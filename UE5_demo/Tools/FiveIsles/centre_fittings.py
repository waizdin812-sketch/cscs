"""New joinery for original streets. Kept separate from the four coasts' catalogues."""
from forms import *

OAK=srgb('965f38')
PEWTER=srgb('475760')
SEAL=srgb('1a242b')
CLOUD=srgb('c0cbc7')
GLASS=srgb('5eacb8')
AUBURN=srgb('ac5d3a')
COVER=[ASH,TEAL,DENIM,PLUM,WHITE,NUT,BRONZE,DARK,AUBURN,GREY]
FACINGS=[
    (NUT,TEAL,BRASS),         # quiet client rooms
    (ASH,DENIM,BLACK),        # model rooms
    (CEDAR,PLUM,BRONZE),      # books, waiting rooms
    (OAK,LEAF,BLACK),         # baths, family room
    (srgb('534235'),GLASS,BRASS),
    (WHITE,GREY,DENIM),
]
# Grids and the terrain bank share the same pivot. X is frontage, -Y the entry.
SIZES={
    'hands':(2.08,1.98),'returns':(2.86,2.42),'bank':(3.35,1.06),
    'pod':(2.16,2.15),'studio':(3.15,2.26),'console':(2.65,1.58),
    'bench':(2.08,1.18),'plot':(2.62,1.44),'weave':(2.38,.56),
    'crates':(1.86,.72),'radio':(1.59,.8),'phone':(1.27,1.32),
    'drums':(1.61,1.24),'stack':(1.77,.49),'winter':(2.03,.67),
    'landing':(1.37,.38),'salon':(2.96,2.68),'gallery':(2.72,.35),
    'chaise':(2.28,.93),'alcove':(3.28,1.45),'pantry':(2.38,.86),
    'coffee':(1.32,.84),'glass':(2.82,.25),'fold':(2.6,1.63),
    'locker':(1.27,.56),'loom':(1.75,.63),'pots':(.64,.64),
    'screen':(1.68,.22),'lens':(.79,.79),'station':(1.52,.84)
}

def monitor(a,x,y,z,turn,wide=.67):
    small=Shape()
    small.block(-91,DARK,0,0,.018,.25,.183,.032)
    small.block(-91,DARK,0,.014,.176,.068,.066,.314)
    small.block(-91,SEAL,0,0,.361,wide,.064,.394)
    small.block(-118,DENIM,0,-.034,.363,wide-.052,.006,.35)
    for k in range(4):
        n=(.32,.42,.21,.37)[k]*wide
        small.block(-118,MIST,.048-.42*wide+n*.5,-.039,.478-k*.043,n,.006,.009)
        small.block(-118,AUBURN,.254*wide,-.039,.485-k*.068,.147,.006,.027)
    small.block(-89,DARK,0,-.189,.024,.41,.125,.033)
    for k in range(4):
        small.block(-89,GREY,0,-.224+k*.026,.042,.371,.019,.007)
    a.extend(small,(x,y,z),turn)

def sheets(a,x,y,z):
    for k in range(4):
        a.block(-117,tone(CREAM,.89+.042*k),x-.012*k,y,z+.007+.011*k,.253,.336,.016,-.19+.08*k)
    for k in range(8):
        a.block(-117,GREY,x-.03,y-.12+.028*k,z+.049,.135+.015*(k%4),.003,.002)
    a.pole(-90,DENIM,(x+.167,y-.066,z+.013),(x+.197,y+.119,z+.013),.006,n=6)

def folio(a,x,y,z,w,h,seed):
    rng=np.random.default_rng(seed)
    u=0.
    for _ in range(22):
        t=rng.uniform(.05,.142)
        if u+t>w:break
        height=rng.uniform(h*.69,h)
        c=COVER[rng.integers(len(COVER))]
        a.block(-113,c,x+u+t/2,y,z+height*.5,t-.003,.223,height)
        a.block(-117,WHITE,x+u+t/2,y-.115,z+.093,t*.73,.012,.062)
        if t>.092:a.block(-90,BRASS,x+u+t/2,y-.114,z+height-.082,t*.95,.012,.016)
        u+=t

def fern(a,x,y,z,scale=1.):
    pot=Shape()
    pot.lathe(85,CREAM,(0.,0.,0.),[(0.,0.),(.124,0.),(.171,.3),(.194,.32),(.19,.344),(.167,.342),(.166,.312)],n=12)
    pot.drum(-105,NUT,0.,0.,.309,.169,.008)
    for k in range(11):
        t=2.4*k
        u=np.array((cos(t),sin(t),0))
        v=np.array((-sin(t),cos(t),0))
        start=np.array([0.,0.,.314])
        h=.19+.115*(k%5)
        mid=start+u*.093+[0.,0.,h*.74]
        apex=start+u*.167+[0.,0.,h+.073]
        tip=start+u*(.31-.019*(k%4))+[0.,0.,h]
        pot.pole(-109,LEAF,start,mid,.007,n=4,cap=False,soft=False)
        c=tone(LEAF,.61+.15*(k%6))
        for sign in (-1,1):
            blade=apex+v*.047*sign-[0,0,.044]
            pot.face(-109,c,[mid,blade,apex],normal=[0,0,1])
            pot.face(-109,c,[apex,blade,tip],normal=[0,0,1])
    a.extend(pot,(x,y,z),scale=(scale,scale,scale))

def seating(a,x,y,turn,cloth,wood):
    b=Shape()
    for sx in (-1,1):
        for sy in (-1,1):
            b.strut(87,wood,(sx*.205,sy*.197,0.),(sx*.169,sy*.159,.42),.041)
    b.block(115,cloth,0.,0.,.45,.459,.448,.105)
    b.block(87,wood,0,.202,.66,.45,.059,.425)
    b.block(115,cloth,0,.184,.76,.425,.066,.21)
    a.extend(b,(x,y,0.),turn)

def fit(item,palette):
    a=Shape()
    wood,cloth,metal=FACINGS[palette]
    w,d=SIZES[item]
    def legs(x,y,length,depth,h= .75):
        for s in (-1,1):
            a.block(91,metal,x+s*(length*.5-.097),y,.05,.074,depth-.05,.063)
            a.block(91,metal,x+s*(length*.5-.097),y,h*.5,.092,.123,h)
        a.block(87,wood,x,y,h-.031,length,depth,.074)
        a.block(-90,metal,x,y-depth*.5,h-.048,length,.012,.02)
    def back(x,y,length,h,rotate=0.,mesh='simple'):
        framepiece=Shape()
        for dz in (.058,h-.034):framepiece.block(91,metal,0,0,dz,length,.102,.075)
        for xx in (-length*.5+.043,0.,length*.5-.043):
            framepiece.block(91,metal,xx,0,h*.5,.072,.115,h)
        if mesh=='slats':
            for tx in np.linspace(-length*.5+.105,length*.5-.105,round(length/.108)):
                framepiece.block(87,wood,tx,0,h*.5,.056,.134,h-.084,.23)
        elif mesh=='window':
            framepiece.block(111,GLASS,0.,0.,h/2,length-.078,.029,h-.084)
            for dz in (.79,1.14,1.21):framepiece.block(-89,WHITE,0.,0.,dz,length,.038,.027)
            framepiece.block(115,cloth,0,0,.36,length-.086,.092,.686)
        else:
            framepiece.block(115,cloth,0,0,h/2,length-.075,.08,h-.11)
            for tx in np.linspace(-length*.5+.167,length*.5-.167,6):
                framepiece.block(-112,wood,tx,.037,h*.5,.038,.019,h-.09)
        a.extend(framepiece,(x,y,0.),rotate)
    if item in ('glass','screen','weave'):
        back(0,0,w-.08,2.84 if item=='glass' else 2.38,0.,dict(glass='window',screen='simple',weave='slats')[item])
        for s in (-1,1):
            a.block(90,metal,s*w*.33,0,.054,.24,d-.022,.106)
        if item=='weave':
            for z in (.42,.66,1.66,1.89):
                a.block(-90,metal,0.,-.068,z,w-.02,.049,.039)
            for s in (-1,1):a.block(-110,LAMP,s*w*.424,-.107,1.25,.026,.035,1.97)
    elif item in ('hands','returns','studio','pod'):
        # Protected side rooms, a counter with returns, and an open drawing bench.
        h=.769
        if item=='returns':
            legs(0,.24,w-.26,.81,h)
            legs(-1.063,-.36,.57,1.42,h-.06)
            a.block(85,CREAM,0.,.51,.496,w-.12,.26,.97)
            a.block(87,wood,0.,.51,1.01,w-.07,.412,.08)
            a.block(-110,LAMP,0.,.64,.91,w-.23,.014,.016)
            for i in range(16):a.block(-90,metal,-1.21+i*.161,.652,.462,.02,.02,.83)
            seating(a,0.,-.69,pi,cloth,wood)
            monitor(a,0.,.14,h,.0)
            sheets(a,.79,.13,h)
            fern(a,-.87,.521,1.045,.51)
        elif item=='hands':
            a.drum(91,metal,0.,0.,.009,.22,.72)
            a.drum(87,wood,0.,0.,.72,.595,.082,22)
            for j in range(3):
                theta=2*pi*j/3
                seating(a,-.727*sin(theta),.727*cos(theta),theta,cloth,wood)
                a.drum(-85,CREAM,-.37*sin(theta),.37*cos(theta),.805,.043,.086,8)
            sheets(a,0,0,.807)
        elif item=='pod':
            back(0.,.897,2.08,2.54,0.,'slats')
            back(-.967,-.02,1.82,2.54,pi/2,'window')
            a.block(87,wood,0.,0.,2.54,2.08,2.01,.094)
            a.block(-110,LAMP,0.,-.03,2.478,.76,.092,.03)
            legs(-.03,.277,1.79,.77,h)
            monitor(a,-.37,.343,h,.13)
            sheets(a,.38,.285,h)
            seating(a,-.22,-.438,pi,cloth,wood)
            a.block(-115,cloth,0.,0.,.016,1.891,1.89,.018)
        else:
            legs(0.,.085,2.69,1.005,h)
            for s in (-1,1):
                seating(a,.62*s,-.77,pi,cloth,wood)
                monitor(a,.64*s,.117,h,.22*s*-1.)
                a.block(-90,metal,s*1.331,.362,1.28,.024,.033,1.046)
            sheets(a,0.,-.09,h)
            a.block(-91,metal,0.,.35,1.8,2.69,.146,.096)
            a.block(-110,PAPER,0.,.35,1.74,2.39,.084,.029)
            back(0.,.908,2.91,1.42,0.,'window')
    elif item in ('bank','plot','console','bench','station'):
        legs(0.,0.,w-.07,d-.09,.79)
        if item=='plot':
            a.block(-117,PAPER,0.,0.,.83,w-.26,d-.21,.039)
            for i in range(5):
                x=-.95+i*.476
                for j in range(3):
                    h=.075+.069*((i*7+j*3+palette)%8)
                    y=(j-1)*.353
                    a.block(-116,WHITE,x,y,.849+h/2,.314,.213,h)
                    a.block(-117,OAK,x,y,.849+h,.35,.242,.024)
                    for k in range(int(h/.104)):
                        a.block(-89,TEAL,x,y-.11,.896+k*.104,.275,.016,.023)
                a.drum(-109,LEAF,x-.19,-.468,.852,.045,.114,6,.08)
        elif item=='console':
            # Bent wings allow a sitting operator to see both districts.
            for k in range(4):
                x=(k-1.5)*.562;y=.37-x*x*.22
                monitor(a,x,y,.79,-.29*x,.514)
            for k in range(18):
                a.block(-89,SEAL,-.88+k*.104,-.511,.827,.071,.2,.064)
                a.block(-118,(TEAL,CREAM,COPPER)[k%3],-.88+k*.104,-.523+(k%4)*.03,.866,.059,.056,.019)
        elif item=='bank':
            a.block(85,WHITE,0.,-.39,.498,w-.08,.21,.994)
            a.block(87,wood,0.,-.38,1.045,w-.015,.28,.09)
            a.block(-110,LAMP,0.,-.508,.95,w-.42,.013,.019)
            a.block(-90,metal,0.,-.506,.167,w-.18,.035,.033)
            for j in (-1,1):monitor(a,j*.766,.03,.795,pi)
        elif item=='bench':
            for k in range(4):
                x=-.75+k*.489
                a.block(-89,(GLASS,WHITE,PLUM,LEAF)[k],x,.147,1.036,.401,.43,.47)
                for j in range(3):
                    a.drum(-91,metal,x-.121+j*.116,.08,1.25,.031,.14)
                a.block(-90,BRASS,x,-.067,1.087,.141,.044,.035)
                a.drum(-117,PAPER,x,-.32,.791,.063,.12,9)
        else:
            monitor(a,-.312,.117,.791,.125)
            sheets(a,.341,.04,.794)
            a.block(87,wood,.468,0,.358,.388,.59,.699)
            for j in range(3):a.block(-90,metal,.467,-.3,.16+j*.22,.175,.034,.024)
    elif item in ('stack','locker','radio','crates','loom','landing'):
        h={'stack':2.29,'locker':1.83,'radio':2.,'crates':1.288,'loom':1.975,'landing':.86}[item]
        for s in (-1,1):a.block(87,wood,(w*.5-.03)*s,0,h/2,.056,d-.05,h)
        a.block(87,tone(wood,.57),0,d*.5-.045,h/2,w-.05,.038,h-.088)
        count={'stack':5,'locker':2,'radio':5,'crates':3,'loom':4,'landing':2}[item]
        dz=(h-.061)/count
        for k in range(count+1):
            a.block(87,wood,0.,0.,dz*k+.031,w-.036,d-.031,.057)
            if k==count:break
            z=dz*k+.056
            if item in ('stack','landing'):
                folio(a,-w*.5+.073,-.023,z,w-.165,dz-.077,31*k+palette+8)
            if item=='loom':
                for j in range(5):
                    x=(j-2)*.308
                    a.pole(-97,COVER[(3*j+k+palette)%10],(x,.244,z+.147),(x,-.236,z+.147),.143,n=10)
                    a.pole(-112,ASH,(x,-.28,z+.147),(x,-.204,z+.147),.044,n=8)
            if item=='crates':
                for j in (-1,1):
                    x=j*.432
                    a.block(-87,ASH,x,0.,z+.141,.78,.54,.28)
                    for n in range(3):a.block(-87,CEDAR,x,-.274,z+.05+n*.091,.764,.036,.068)
                    a.block(-117,PAPER,x+.186,-.303,z+.125,.178,.012,.129)
            if item=='locker':
                for j in (-1,1):
                    x=j*.286
                    a.block(91,tone(cloth,.88+.08*j),x,-.236,z+.42,.558,.035,.832)
                    a.block(-90,BRASS,x-.195,-.266,z+.39,.048,.036,.128)
                    for n in range(4):a.block(-91,BLACK,x,-.261,z+.68+.028*n,.278,.016,.012)
            if item=='radio':
                a.block(91,BLACK,0,0,z+.142,1.35,.624,.296)
                for j in range(13):
                    a.block(-91,PEWTER,-.591+j*.097,-.317,z+.144,.084,.025,.234)
                    a.block(-118,(TEAL,GLASS,AUBURN)[(j+k)%3],-.591+j*.097,-.338,z+.068,.029,.02,.017)
        if item=='landing':
            fern(a,-.34,0,h,.648)
            a.drum(-85,WHITE,.398,0,h,.118,.193)
    elif item in ('chaise','alcove','salon'):
        half=w/2
        off=d*.5-.487
        a.block(87,tone(wood,.51),0,off,.18,w-.13,.774,.234)
        for k in range(3):
            x=(k-1)*(w-.27)/3
            a.block(115,cloth,x,off-.081,.394,(w-.33)/3,.703,.225)
            a.block(115,tone(cloth,.81),x,off+.238,.682,(w-.336)/3,.26,.679)
            if k%2==0:
                a.block(-97,CREAM if k==0 else BRONZE,x,off+.043,.689,.363,.16,.354,.13-.12*k)
        for s in (-1,1):
            a.block(115,tone(cloth,.78),s*(half-.112),off,.468,.178,.813,.573)
        if item=='alcove':
            for s in (-1,1):back(s*(half-.066),0,1.338,2.34,pi/2,'slats')
            a.block(87,wood,0.,0.,2.38,w,1.39,.095)
            a.block(-110,LAMP,0.,-.133,2.31,1.994,.056,.04)
        if item=='salon':
            legs(0,-.188,1.374,.63,.414)
            a.block(-115,tone(cloth,.57),0.,.18,.018,w-.07,d-.513,.023)
            for k in (-1,1):seating(a,k*.565,-1.039,pi,cloth,wood)
            sheets(a,.292,-.129,.421)
            fern(a,-.471,-.208,.421,.394)
    elif item=='pantry':
        a.block(87,wood,0,0,.45,w-.03,d-.09,.884)
        a.block(85,WHITE,0.,0.,.911,w,d-.011,.07)
        for j in range(5):
            x=.448*(j-2)
            a.block(-88,wood,x,-.391,.49,.43,.056,.779)
            a.block(-90,metal,x,-.425,.773,.263,.053,.027)
        a.block(91,DARK,-.733,0.,1.242,.608,.54,.581)
        a.block(-89,GREY,-.73,-.266,1.21,.517,.084,.423)
        a.drum(-91,SEAL,-.745,0.,1.512,.235,.16)
        for j in (-1,1):
            a.drum(-85,WHITE,-.73+.114*j,-.225,.945,.079,.125,9)
            a.pole(-90,BRASS,(-.73+.123*j,-.311,1.19),(-.73+.123*j,-.311,1.37),.035)
        for j in range(3):
            a.drum(-85,CREAM,.238+j*.177,-.211,.937,.079,.15)
        fern(a,.841,.094,.943,.865)
    elif item=='gallery':
        back(0.,.059,w-.056,2.06)
        for j in (-1,0,1):
            x=j*.831
            a.block(-90,metal,x,-.017,1.149,.721,.055,1.24)
            a.block(-117,PAPER,x,-.052,1.149,.653,.03,1.164)
            a.block(-97,cloth,x,-.077,1.187,.514,.025,.831)
            for k in range(7):
                hh=.108+.36*(sin(j*5.+k*.425+palette))**2
                a.block(-117,ASH if k%3 else CREAM,x+(k-3)*.062,-.1,.83+hh*.5,.043,.025,hh)
        for j in (-1,1):a.block(91,metal,j*.984,0.,.039,.154,.33,.078)
    elif item=='phone':
        for side in (-1,1):back(side*.545,0.,d-.12,2.347,pi/2)
        a.block(115,cloth,0.,.559,1.13,1.152,.099,2.26)
        a.block(87,wood,0.,0.,2.364,1.229,1.243,.096)
        a.block(-110,WHITE,0.,-.214,2.306,.41,.15,.027)
        a.block(87,wood,0.,.287,.998,1.015,.532,.086)
        a.block(111,GLASS,-.333,-.57,1.14,.397,.049,2.28)
        a.block(-90,BRASS,-.214,-.619,1.113,.028,.039,.376)
    elif item=='fold':
        back(0.,.697,w-.078,2.51,0.,'window')
        back(-1.209,0.,1.518,2.51,pi/2,'slats')
        legs(-.032,.069,w-.465,.733,.798)
        monitor(a,-.566,.176,.798,-.18)
        sheets(a,.383,.043,.804)
        a.block(-115,cloth,.441,.343,1.357,.845,.084,.738)
    elif item in ('winter','pots'):
        if item=='winter':
            a.block(84,cloth,0.,0.,.262,w-.05,d-.029,.511)
            a.block(-105,NUT,0.,0.,.521,w-.17,d-.082,.032)
            for j in (-1,0,1):fern(a,j*.665,0.,.52,.98+.12*j)
        else:fern(a,0.,0.,0.,.98)
    elif item in ('lens','drums','coffee'):
        a.drum(90,metal,0.,0.,.015,.364,.099,12)
        a.drum(87,wood,0.,0.,.115,.12,.568,10)
        if item=='lens':
            a.drum(85,CREAM,0.,0.,.64,.279,.614,12,.318)
            a.drum(-110,LAMP,0.,0.,1.241,.317,.045)
            a.globe(-111,GLASS,(0.,0.,1.555),.298,16,rows=7)
            for t in (0.,1.1,2.2):
                a.strut(-90,BRASS,(.12*cos(t),.12*sin(t),1.26),(-.182*cos(t),-.182*sin(t),1.65),.041)
        else:
            a.drum(87,wood,0.,0.,.66,.4 if item=='coffee' else .56,.08,20)
            fern(a,.136,.026,.748,.55)
            a.drum(-85,WHITE,-.234,-.14,.743,.061,.119,9)
            if item=='drums':
                for s in (-1,1):
                    a.drum(91,SEAL,.604*s,0.,0.,.133,.415,9)
                    a.drum(115,cloth,.604*s,0.,.413,.179,.069)
    else:raise KeyError(item)
    return a

def threshold(index,treatment,lighted):
    # A 2.08 by 2.72 inset in the common hall leading to the vertical core.
    # Decorative components stay below the door's clearance or above 2.7 m.
    wood,wool,nosing=FACINGS[index]
    a=Shape()
    if treatment==0: # acoustic ribs and a braided, edge-bound carpet
        a.block(-115,wool,0,0,.011,2.04,2.61,.019)
        for side in (-1,1):
            a.block(-97,nosing,.90*side,0,.022,.039,2.61,.006)
            a.block(-97,CREAM,.838*side,0,.022,.016,2.61,.006)
            for i in range(12):
                a.block(-97,wood,.783*side,-1.22+.221*i,.023,.12,.12,.007,pi*.25)
        if lighted:
            for i in range(13):
                a.block(-87,wood,0,-1.15+i*.19,3.103,2.04,.071,.214)
            for x in (-.61,.61):
                a.block(-91,BLACK,x,0,2.981,.078,2.52,.06)
                a.block(-110,LAMP,x,0,2.947,.045,2.47,.01)
    elif treatment==1: # concentric stone medallion with a ring luminaire
        for r,z,c in ((1.02,.006,nosing),(.986,.008,wood),(.883,.009,wool),(.531,.011,nosing),(.49,.013,CREAM)):
            a.drum(-85,c,0,0,z,r,.01,32)
        for i in range(16):
            t=pi/8*i
            a.block(-90,nosing,.704*cos(t),.704*sin(t),.023,.192,.036,.009,t+.23)
        if lighted:
            a.drum(-90,nosing,0,0,3.14,.24,.34,20)
            for i in range(4):
                a.strut(-91,nosing,(0,0,3.215),(.666*cos(i*pi/2),.666*sin(i*pi/2),2.78),.017)
            a.lathe(-90,nosing,(0,0,2.739),[(.616,.0),(.616,.126),(.717,.126),(.717,.0)],32)
            a.lathe(-110,LAMP,(0,0,2.739),[(.717,.0),(.666,-.017),(.616,.0)],32)
    elif treatment==2: # dovetailed oak parquet and paired square pendants
        for k in range(6):
            for j in range(8):
                x=(k-2.5)*.32;y=(j-3.5)*.32
                a.block(-112,tone(wood,.73+.07*((j+7*k)%7)),x,y,.011,.317,.317,.02,pi/2*((k+j)%2))
                if j%2==0 and k in (0,5):
                    a.block(-90,nosing,x,y,.022,.117,.117,.004,pi*.25)
        if lighted:
            for y in (-.76,.76):
                for dx in (-.31,.31):
                    a.block(-91,DARK,dx,y,3.12,.022,.022,.64)
                a.block(-87,wood,0,y,2.86,1.32,.32,.11)
                a.block(-110,LAMP,0,y,2.81,1.18,.238,.03)
    else: # split entrance aisle, roof-integrated strip
        for side in (-1,1):
            a.block(-85,wool,.57*side,0,.008,.79,2.64,.015)
            for i in range(6):
                a.block(-90,nosing,.57*side,-1.1+.44*i,.017,.72,.018,.005,side*pi*.143)
        if lighted:
            a.block(-89,BLACK,.03,0,3.113,.20,2.64,.19)
            a.block(-118,MIST,.03,0,3.009,.121,2.595,.028)
            for i in range(6):
                a.block(-89,wood,.437,(-1.032+i*.411),3.186,.51,.28,.28)
    if lighted:
        a.block(-89,wood,0,0,3.293,2.08,2.69,.235)
        for x in (-.91,.91):
            a.block(-91,DARK,x,0,3.403,.081,2.6,.55)
    return a
