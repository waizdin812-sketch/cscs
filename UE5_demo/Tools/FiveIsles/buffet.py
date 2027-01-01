"""Front-room fixtures for the bays occupied by independent food shops."""
from hearth import *
from joinery import fitting,PAINT,WOOD,FABRIC,loft

MEALS={'tea','grill','bake','soup','noodle','coffee','cellar','preserve'}
RED=srgb('914135')
PINE=srgb('37504c')
CHOC=srgb('46322a')
OCHRE=srgb('ad6e42')
GLASS=srgb('b4d4d8')
RICE=srgb('f1ddb5')
BLUE=srgb('356892')
LINEN=srgb('ebe3d7')
CANARY=srgb('e4ac4e')
WALNUT=srgb('6b4736')
PEPPER=srgb('46332e')

def cake(g,x,y,z,kind):
    # Porcelain stand and a glazed fruit or ganache layer.
    colour=(RED,CHOC,OCHRE)[kind%3]
    g.lathe(-89,LINEN,(x,y,z),[(.076,.001),(.038,.031),(.028,.062),(.183,.078),
         (.184,.086),(.155,.091),(.0,.091)],14)
    g.drum(-117,OAT,x,y,z+.09,.149,.121,14)
    for q in (.109,.168,.201):
        g.drum(-117,colour if q>.19 else LINEN,x,y,z+q,.15,.013,14)
    for i in range(8):
        a=i*pi*.25
        g.globe(-117,IVORY if i%2 else TOMATO,(x+.108*cos(a),y+.108*sin(a),z+.227),.024,6,1.,3)

def bottles(g,x,y,z,kind):
    col=(PINE,PEPPER,BLUE,CELADON)[kind%4]
    g.lathe(-89,col,(x,y,z),[(.04,0),(.053,.017),(.053,.203),(.047,.23),
            (.024,.241),(.016,.265),(.016,.34),(.0,.34)],9)
    g.drum(-96,LINEN if kind%2 else CEDAR,x,y,z+.048,.055,.122,9)
    g.drum(-96,CLOVE if kind%3 else PINE,x,y,z+.134,.056,.011,9)
    g.drum(-90,BRASS,x,y,z+.297,.019,.055,8)

def samovar(g,x,y,z,variant=0):
    c=BRASS if variant else ALLOY
    g.lathe(-90,c,(x,y,z),[(.103,0),(.135,.026),(.096,.073),(.096,.157),(.161,.173),
         (.197,.251),(.185,.501),(.153,.531),(.17,.552),(.13,.574),(.045,.625),(.0,.629)],14)
    g.drum(-87,NUT,x,y,z+.624,.033,.048,9)
    for s in (-1,1):
        for h in (.307,.443):
            g.pole(-90,BRONZE,(x+s*.16,y,z+h),(x+s*.266,y,z+h),.016,n=7)
        g.pole(-87,NUT,(x+s*.266,y,z+.284),(x+s*.266,y,z+.472),.029,n=7)
    for h in (.26,.399,.517):
        g.drum(-90,tone(c,.583),x,y,z+h,.195 if h<.5 else .175,.013,13)
    g.pole(-90,BRONZE,(x,y-.161,z+.267),(x,y-.291,z+.267),.023,n=7)
    g.drum(-91,IRON,x,y-.28,z+.227,.018,.117,7)
    g.block(-87,WALNUT,x,y-.272,z+.356,.109,.041,.032,.17)

def sideboard(style):
    g=Shape()
    c=[WALNUT,RED,CELADON,ASH,PEPPER][style%5]
    g.block(87,CHOC,.0,.0,.089,1.773,.764,.157)
    g.block(112,c,.0,.0,.463,1.846,.794,.617)
    g.block(85,LINEN,.0,.0,.808,1.99,.891,.098)
    g.block(-90,BRASS,.0,.0,.759,1.887,.811,.021)
    for s in (-1.,1.):
        for j in (-1,0,1):
            x=j*.598
            g.block(-87,tone(c,.745+(j+1)*.086),x,.409*s,.456,.575,.042,.531)
            g.block(-87,tone(c,1.109),x,.431*s,.433,.456,.017,.381)
            g.block(-90,BRASS,x,.461*s,.651,.151,.038,.025)
    return g

def service_island(mode,v):
    g=sideboard(v)
    food=mode in ('bake','coffee')
    cupboard=mode in ('preserve','cellar')
    if food or cupboard:
        # Frameless glass cold case or a double-sided stone tasting shelf.
        mm=87 if cupboard else 91
        c=NUT if cupboard else BRONZE
        for side in (-1,1):
            for corner in (-1,1):
                g.block(mm,c,side*.94,corner*.398,1.302,.046,.046,.966)
            if food:
                g.block(-111,GLASS,side*.935,0.,1.307,.014,.777,.873)
                g.block(-111,GLASS,.0,side*.40,1.307,1.861,.014,.873)
            g.block(-123,LAMP,.0,.391*side,1.73,1.861,.024,.019)
        g.block(87 if cupboard else 91,c,.0,.0,1.787,1.963,.884,.092)
        g.block(87 if cupboard else -111,c if cupboard else GLASS,.0,.0,1.295,1.894,.791,.028)
        for j in range(2):
            z=.857 if not j else 1.309
            if food:
                for i in range(4):cake(g,(i-1.5)*.435,-.181,z,i+v+j)
                for i in range(3):bread(g,(i-1)*.566,.195,z,i+j)
            elif mode=='cellar':
                for i in range(9):
                    for s in (-1,1):
                        if j>0 and (i+v+s)%4==0:continue
                        bottles(g,(i-4)*.191,s*.206,z,i+j+v)
            else:
                for i in range(7):
                    for s in (-1,1):
                        jar(g,(i-3)*.263,s*.186,z,i+j+v,True)
    elif mode=='tea':
        samovar(g,-.531,.032,.857,1)
        pitcher(g,.225,.023,.857,CELADON)
        for j in (0,1):
            for i in range(3):
                x,y=.516+.164*j,-.212+i*.209
                g.lathe(-89,IVORY,(x,y,.857),[(.04,.0),(.066,.086),(.055,.086),(.041,.017),(.0,.017)],9)
                g.drum(-89,BLUE,x,y,.927,.063,.012,9)
    else:
        for x in (-.62,-.041):
            g.block(-91,IRON,x,0.,.909,.539,.612,.104)
            g.drum(-90,ALLOY,x,.0,.961,.202,.258,16,.236)
            g.drum(-90,BRASS,x,.0,1.21,.247,.035,16)
            g.lathe(-90,ALLOY,(x,.0,1.244),[(.232,0),(.199,.025),(.138,.049),(.0,.069)],16)
            g.block(-87,NUT,x,.0,1.323,.126,.058,.042)
            for s in (-1,1):g.block(-91,IRON,x,s*.244,1.139,.213,.115,.046)
        for j in range(2):
            china(g,.399,-.205+.413*j,.857,v+j,5,True)
            china(g,.739,-.205+.413*j,.857,v+j,6,False)
    return g

def place_setting(g,x,y,z,v,east):
    g.block(-97,(PINE,OCHRE,RED,PEPPER)[v%4],x,y,z+.004,.471,.329,.008)
    china(g,x,y,z+.009,v,1,False)
    if east:
        china(g,x,y,z+.038,v+1,1,True)
        g.drum(-117,(OCHRE,RED,CLOVE)[v%3],x,y,z+.101,.086,.004,10)
        for i in (-1,1):
            g.pole(-87,CHOC,(x+.146,y-.125+i*.013,z+.021),
                (x+.201,y+.119+i*.011,z+.019),.0065,.003,n=5)
    else:
        for j in range(3):
            g.globe(-117,(OAT,TOMATO,CELERY)[j],(x-.059+j*.057,y,z+.066),.055,7,.693,4)
        for s in (-1,1):
            g.block(-90,ALLOY,x+.168*s,y,z+.019,.023,.207,.014)

def alcove(v):
    g=Shape()
    colour=(RED,PINE,OCHRE,srgb('334b5c'),CLOVE)[v%5]
    flavour=(IVORY,WOOD[v%len(WOOD)],WALNUT)[v%3]
    for s in (-1,1):
        g.block(87,CHOC,.0,.947*s,.197,1.576,.548,.391)
        loft(g,97,colour,.0,.936*s,.433,1.596,.618,.139,.056,3)
        g.block(87,flavour,.0,1.224*s,.659,1.609,.111,1.17)
        for j in range(8):
            x=(j-3.5)*.193
            loft(g,-97,tone(colour,1.114+.036*(j%3)),x,1.124*s,.816,.19,.109,.619,.033,3)
            g.drum(-90,BRASS,x,1.224*s,1.231,.009,.022,6)
        g.block(-90,BRASS,.0,1.238*s,1.271,1.623,.139,.041)
        g.block(85,IRON,s*.396,.0,.044,.367,.51,.061)
        g.block(90,ALLOY,s*.396,.0,.401,.084,.084,.67)
    g.block(112,flavour,.0,.0,.762,1.448,.857,.087)
    for s in (-1,1):
        for i in (0,1):
            place_setting(g,.339*(-1 if not i else 1),s*.202,.806,v+i+(s>0),v%2)
    return g

def high_table(v):
    g=Shape()
    n=3
    g.drum(91,IRON,.0,.0,.0,.28,.061,n=14)
    g.drum(90,BRASS,.0,.0,.063,.054,.952,n=9)
    g.drum(87,NUT,.0,.0,1.006,.53,.084,n=18)
    g.drum(-90,BRASS,.0,.0,1.04,.532,.012,18)
    for i in range(n):
        a=i*2*pi/n+.61
        x,y=cos(a),sin(a)
        g.extend(fitting('stool',v+i),(x*.798,y*.798,0.),a-pi*.5,(.821,.833,1.584))
        bottles(g,x*.28,y*.28,1.091,v+i)
    return g

