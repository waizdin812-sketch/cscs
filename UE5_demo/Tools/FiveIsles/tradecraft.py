"""Worktops in the public buildings. Staff stand at +Y and customers
approach from -Y. The two sides do not share a till, keyboard or chair.
The space occupied by one counter stays within the original fitting bay.
"""
from retail import *
from joinery import book

LACQUER=srgb('642f28')
MEDICAL=srgb('b9dcd0')
STEEL=srgb('7c8485')
RUSK=srgb('cb954f')
TAN=srgb('b08e63')
PALE=srgb('d8d2c1')
OXBLOOD=srgb('682e36')
GILT=srgb('bd9c58')
ROYAL=srgb('254258')
SHADE=srgb('1e2324')
FOIL=srgb('c0c2b2')
ZINC=srgb('63737a')

TRADE=[
    ('导览处','咨询与问讯','254258','f3ecd4'),
    ('海况观测','天气简报','2c575f','f0ead9'),
    ('山地站','向导与装备','564633','f8ead6'),
    ('售票处','场次与票务','652f2d','f3de99'),
    ('工务间','收件与维修','383f44','ffbc52'),
    ('问诊台','医疗服务','176659','f7f8ec'),
    ('档案室','登记与借阅','4d3b32','f9e2bd'),
    ('货运处','运单与寄递','304653','b6e2ee'),
    ('鲜食铺','柜台取餐','a04a34','fff0c6'),
    ('物资店','日常补给','3c5246','efd1a0'),
    ('听潮会','水上活动','215865','d9ede8'),
    ('会客厅','登记服务','372636','dfc27e'),
    ('值班台','紧急联络','243d51','ebdeca'),
    ('工艺馆','作坊体验','80442a','f3e5ce'),
    ('园艺所','农事与种植','47563f','ffedbc'),
    ('存取处','服务窗口','263e51','f0d8b0')]
def trade_id(function,ward):
    if function=='weather':return 1
    if function in ('crag','climb','alpine','hike','ski','guide'):return 2
    if function in ('ticket','show','concert','event','music','theatre'):return 3
    if function in ('repair','machine','forge','weld','motor'):return 4
    if function in ('medical','triage','clinic','aid','rescue','doctor','pharmacy'):return 5
    if function in ('study','books','read','stars','history','survey','lecture','library','exhibit'):return 6
    if function in ('report','parcel','freight','delivery','post','supply'):return 7
    if function in ('food','dine','taste','grill','cafe','breakfast'):return 8
    if function in ('supplies','trade','stock','shop','market'):return 9
    if function in ('oars','sail','tide','dive','club','boat','waves','yacht','swim'):return 10
    if function in ('spa','steam','spring','guest','lounge','hotel'):return 11
    if function in ('police','responder','ranger','call','sos'):return 12
    if function in ('weave','craft','workshop','loom','sewing','artist','fabric'):return 13
    if function in ('farm','mill','press','harvest','field','grain','fruit','seed','dairy','orchard'):return 14
    if function in ('finance','bank','safe','money','deposit'):return 15
    return 0

def lectern(g,c,z,tone_id):
    # Perspex stand, handwritten ticket pad, desk stamp, pen cup.
    g.block(91,c,.193,.149,z+.021,.497,.371,.036,.12)
    for j in range(3):
        g.block(-96,PAPER,.202,.128,z+.045+j*.007,.412,.332,.009,.124+j*.028)
    for j in range(2):
        g.strut(-91,OXBLOOD,(.286,.011+j*.031,z+.072),(.359,.037+j*.031,z+.072),.007)
    g.block(-91,LACQUER,.043,.24,z+.092,.111,.079,.058,.126)
    g.drum(-90,GILT,.043,.24,z+.117,.029,.036,11)
    g.globe(-87,NUT,(.043,.24,z+.169),.043,n=12)
    g.drum(91,STEEL,.58,.219,z,.063,.119,13)
    for j in range(5):
        t=j*2.394
        g.pole(-91,PAINT[(tone_id+j)%8],(.58,.218,z+.012),(.58+.074*sin(t),.219+.067*cos(t),z+.18+.05*sin(t)),.009,n=6)

def instrument(g,x,y,z,v):
    # A coast-radio receiver with speaker grilles and an analog band.
    g.block(91,SHADE,x,y,z+.139,.713,.266,.278)
    g.block(91,ZINC,x,y-.141,z+.145,.68,.029,.227)
    g.block(-123,tone(AMBER_UI,.321),x-.068,y-.159,z+.2,.458,.013,.082)
    for j in range(19):
        g.block(-91,SHADE,x-.254+j*.021,y-.171,z+.212,.003,.011,.018 if j%3 else .047)
    for j in range(7):
        g.block(-91,SHADE,x-.28+j*.058,y-.166,z+.089,.017,.009,.069)
    g.block(-91,OXBLOOD,x-.081+.174*sin(v),y-.18,z+.203,.009,.009,.079)
    for dx in (.15,.26):
        g.pole(91,ALLEY_UI,(x+dx,y-.163,z+.127),(x+dx,y-.204,z+.127),.043,n=14)
    g.pole(91,ZINC,(x-.276,y+.043,z+.211),(x-.351,y+.042,z+.681),.018,.012,n=9)
    g.globe(91,BLACK,(x-.351,y+.042,z+.68),.017,n=8)

def bell(g,x,y,z):
    g.drum(-87,NUT,x,y,z,.132,.047,22)
    g.lathe(-90,GILT,(x,y,z+.047),[(.122,.0),(.113,.036),(.084,.071),(.022,.089),(.012,.09)],23)
    g.drum(-90,GILT,x,y,z+.117,.011,.048,9)
    g.drum(-90,BRASS,x,y,z+.159,.033,.014,11)

def crate_display(g,v,z):
    g.block(87,ASH,-.641,-.023,z+.041,.711,.581,.073)
    for j in range(4):
        x=-.867+j*.151
        c=(RUSK,ASH,tone(TAN,.743),PAPER)[(j+v)%4]
        loft(g,-117,c,x,-.062,z+.074,.112,.307,.115,.054)
        for h in (-.124,.0,.117):
            g.block(-117,PAPER,x,-.063+h,z+.187,.075,.013,.006,.47)
    for s in (-1,1):
        g.block(-111,GLAZE,-.641,-.023+s*.317,z+.244,.739,.022,.423)
        g.block(-111,GLAZE,-.641+s*.365,-.023,z+.244,.021,.639,.423)
        for t in (-1,1):g.block(90,GILT,-.641+s*.365,-.023+t*.311,z+.244,.022,.022,.436)
    g.block(-111,GLAZE,-.641,-.023,z+.456,.74,.662,.021)
    g.block(-90,GILT,-.641,-.341,z+.45,.764,.027,.037)

AMBER_UI=srgb('deab58')
ALLEY_UI=srgb('363333')

def build_counter(t,v,salt,craft=None):
    a=Shape();trim=WOOD[(v+salt)%8];colour=PAINT[(3*v+salt)%8]
    # Every variant retains a clear gate to the staff side of the counter.
    z=1.032 if t in (3,6,7,11,12,15) else .946 if t!=4 else .892
    if t in (4,7,13):
        # Industrial worktop with a welded angle frame and stock shelf.
        for s in (-1,1):
            for y in (-.334,.334):
                a.block(91,SHADE,s*1.027,y,z*.5,.082,.086,z)
                a.block(91,STEEL,s*1.027,y,.036,.154,.142,.057)
            a.strut(91,ZINC,(-1.,s*.357,.116),(1.044,s*.357,z-.146),.043)
        a.block(91,ZINC,.0,.0,.159,2.052,.69,.068)
        for j in range(4):
            x=(j-1.5)*.466
            a.block(86,(trim,TAN,ZINC,OXBLOOD)[(v+j)%4],x,.0,.344,.417,.616,.291)
            a.block(-96,PALE,x,-.311,.401,.176,.007,.069)
            a.block(-91,BLACK,x,-.313,.289,.171,.011,.022)
        a.block(91,STEEL,0.,0.,z-.051,2.349,.872,.102)
        a.block(87,trim,.0,-.394,.632,2.168,.11,.319)
    elif t in (5,12,15):
        # A screened counter. The document opening stops below eye level.
        a.block(89,MEDICAL if t==5 else ROYAL,.0,.0,z*.5,2.274,.862,z)
        a.block(85,WHITE,.0,.0,z-.036,2.409,.966,.084)
        for s in (-1,1):
            a.block(91,ZINC,s*1.135,-.083,z+.473,.061,.061,.968)
            a.block(-111,GLAZE,s*.783,-.083,z+.442,.691,.027,.861)
            a.block(91,PALE,s*.403,-.079,z+.417,.034,.047,.833)
            if t==5:
                for x,h in ((.241,.087),(.078,.257)):
                    a.block(-96,OXBLOOD,s*.811,-.103,z+.513,x,.018,h)
        a.block(91,ZINC,0.,-.084,z+.922,2.33,.062,.078)
        a.block(-91,WHITE,.0,-.421,.303,2.372,.021,.097)
    elif t in (3,11):
        # Rounded stone returns, gilt strips and a discreet foot light.
        loft(a,85,trim,0.,.0,.021,2.371,.872,z-.026,.129)
        loft(a,85,PALE if t==11 else LACQUER,.0,.0,z-.071,2.449,.993,.075,.033)
        for j in range(17):
            a.block(-90,GILT,(j-8)*.124,-.437,z*.5,.021,.019,z-.144)
        for h in (.123,z-.135):a.block(-90,BRASS,.0,-.434,h,2.113,.041,.039)
        a.block(-123,LAMP,.0,-.45,.111,1.91,.019,.022)
        a.block(91,trim,.0,-.452,.596,1.718,.046,.328)
    else:
        a.block(86,trim,0.,0.,z*.5,2.221,.793,z)
        a.block(89,ASH if t in (6,2,14) else PALE,0.,.0,z-.027,2.392,.929,.054)
        for j in range(-4,5):
            a.block(88,tone(colour,.94+.09*cos(j)),j*.228,-.414,.461,.214,.053,.75)
        for s in (-1,1):
            a.block(-87,trim,s*1.078,-.409,.434,.102,.081,.848)
            a.block(-90,BRONZE,.0,-.437,.459+s*.359,2.092,.022,.04)
            a.block(-87,tone(trim,.69),s*.562,.41,.693,1.021,.062,.32)
            a.block(-90,GILT,s*.562,.465,.66,.24,.053,.031)
    if t not in (5,12,15):lectern(a,colour,z,v)
    else:bell(a,.0,.011,z)
    if craft:
        from counterstock import samples
        samples(a,craft,-.623,.012,z+.007,v)
    elif t in (0,1,2,10,12):instrument(a,-.638,.112,z,v)
    elif t in (6,13):
        for j in range(4):
            book(a,-.682,-.198,z+j*.039,.287,.039,PAINT[(salt+2*j)%8],False)
            a.block(87,trim,-.689+j*.145,.211,z+.224,.096,.238,.44)
    elif t in (4,7):
        a.block(91,OXBLOOD,-.69,.04,z+.101,.651,.39,.212)
        a.block(91,LACQUER,-.69,.04,z+.221,.665,.411,.054)
        a.block(-91,STEEL,-.69,.04,z+.307,.296,.046,.052)
        for s in (-1,1):
            a.block(-91,STEEL,-.69+s*.12,.04,z+.276,.039,.039,.058)
            a.block(-91,STEEL,-.69+s*.218,-.174,z+.185,.051,.041,.126)
    elif t in (8,14):crate_display(a,v,z)
    elif t in (3,11):bell(a,-.453,-.227,z)
    elif t in (5,15):
        for i in range(3):
            x=-.872+.164*i
            a.drum(-114,WHITE,x,.226,z,.061,.194,12)
            a.drum(-91,(SKY_UI,TEAL,OXBLOOD)[i],x,.226,z+.172,.066,.043,12)
    else:
        for j in range(4):drink(a,-.914+j*.156,-.17,z,2+j*3)
    if t in (0,3,5,6,9,11,12,15):
        a.drum(91,SHADE,.917,.154,z,.037,.288)
        a.block(91,BLACK,.892,.163,z+.35,.467,.053,.293)
        a.block(-118,ICE,.892,.196,z+.35,.427,.013,.243)
        for j in range(3):a.block(-91,DARK,.903,.206,z+.32+j*.066,.32,.009,.018)
    return a

SKY_UI=srgb('487e9f')
def service_counter(p,service,v,house,fascia=None,craft=None,lettering=None):
    k=trade_id(service,p.key)
    variety=(house//100*3+house%13+v)%6
    group=('visitor desk',k,v%4,variety)+(('trade',craft) if craft else ())
    p.model(group,lambda:build_counter(k,v%4,variety,craft),k=13,dry=True)
    title,line,bg,fg=TRADE[k]
    y=-.496 if k!=4 else -.481
    if lettering is not None:
        # A small shop has its own identity on the counter. Its type
        # case is shared with the blade at the entrance and the fascia.
        from placards import type_line
        cases,name=lettering
        def badge():
            a=Shape()
            a.block(91,srgb(bg),.0,.0,.0,1.793,.106,.383)
            a.block(-91,srgb('182026'),.0,-.059,.0,1.694,.028,.303)
            for s in (-1.,1.):
                a.block(-90,BRASS,.806*s,-.083,.0,.037,.025,.241)
                a.block(-90,BRASS,.0,-.076,.139*s,1.612,.022,.014)
            return a
        p.model(('visitor.title',bg),badge,.0,y,.598,k=13,dry=True)
        if cases is None:
            from roadsigns import typeface
            typeface(p,name,.0,y-.094,.598,min(.215,1.493/len(name)),(1.,.838,.601))
        else:
            type_line(p,cases,name,min(.258,1.538/len(name)),.0,y-.094,.598,inside=True)
    elif fascia is None:
        p.sign(488+k,title,line,.0,y,.598,1.638,.202,0.,bg=bg,fg=fg,motif=k,indoor=True)
    else:
        # Reuse the exact painted board registered by this shop, without
        # adding a second, unrelated sign to the finite atlas.
        panel=Shape()
        panel.sign(fascia,.0,y,.598,1.638,.252)
        p.put(panel,k=13,dry=True)
    if k in (3,6,11,13,14):
        light(p,.0,.0,3.057,'pendant')
    else:light(p,-.18,.0,3.067,'tube')

