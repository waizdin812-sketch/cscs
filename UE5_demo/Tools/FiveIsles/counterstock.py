"""Merchandise for the near side of occupied counters, in metres.

The area between the sales sample and the register belongs to the clerk.
Nothing on this tray should reach the serving opening or block a customer.
"""
from specialties import (Shape,arc,circle,stem,scales,book,cos,sin,pi,srgb,tone,
    BLACK,BRASS,BRONZE,DARK,WHITE,NUT,ASH,SLATE,OXIDE,SMOKE,BONE,PEACH,RUBY,
    SILVER,SUGAR,HUNTER,BLUE,GALV,BAKED,GRAPH,DEN,JUNIPER,CORD,PAPER)
from math import sqrt

ORCHID=srgb('ce7b8a')
PETAL=srgb('e5bbb3')
OAK=srgb('9b623d')
AZURE=srgb('4190b5')
PALE=srgb('ece1b9')
LIME=srgb('77883d')
RUSSET=srgb('872b20')
TEA=srgb('af6034')
MINT=srgb('8eccaa')
VARNISH=srgb('bb361f')
VINYL=srgb('1b1918')
METAL=srgb('666260')
SHINE=srgb('ddc49a')
PAINT=(DEN,JUNIPER,VARNISH,BLUE,BAKED,ORCHID,PEACH,SMOKE)

def teapot(a,x,y,z,c):
    a.lathe(-85,c,(x,y,z),[(0,0),(.076,0),(.08,.012),(.132,.053),(.144,.104),
        (.131,.151),(.099,.177),(.083,.184),(.085,.192),(0,.192)],18)
    a.drum(-90,BRASS,x,y,z+.19,.088,.008,16)
    a.drum(-85,c,x,y,z+.198,.083,.027,16,top=.04)
    a.globe(-85,c,(x,y,z+.237),.021)
    arc(a,-85,c,(x+.126,y,z+.107),(1,0,0),(0,0,1),.081,-1.96,2.,.014,11)
    a.pole(-85,c,(x-.101,y,z+.081),(x-.196,y,z+.128),.046,.024,10)
    a.pole(-85,c,(x-.193,y,z+.125),(x-.237,y,z+.214),.025,.018,10)
    a.drum(-91,BLACK,x-.237,y,z+.213,.012,.003,8)
    a.drum(-90,BRASS,x,y,z+.029,.102,.006,16)

def cup(a,x,y,z,c,coffee):
    a.drum(-85,c,x,y,z,.119,.012,14,top=.132)
    a.drum(-85,c,x,y,z+.01,.055,.097,12,top=.081)
    a.drum(-85,BONE,x,y,z+.102,.082,.009,12)
    a.drum(-85,NUT if coffee else TEA,x,y,z+.106,.073,.006,14)
    if coffee:
        for j in (-1,1):
            a.globe(-85,SUGAR,(x+.018*j,y,z+.111),.022,10,.128)
        a.globe(-85,SUGAR,(x,y-.015,z+.111),.019,10,.161)
        arc(a,-85,c,(x+.077,y,z+.067),(1,0,0),(0,0,1),.032,-1.93,1.97,.008,9)
    else:a.drum(-90,BRASS,x,y,z+.093,.081,.005,12)

def tray(a,c=OAK):
    a.block(-88,c,0.,0.,.016,.847,.553,.029)
    for i in (-1,1):
        a.block(-87,c,i*.418,0.,.044,.023,.565,.051)
        a.block(-87,c,.0,i*.27,.042,.825,.023,.027)

def refreshments(a,key,v):
    if key in ('tea','coffee','kiln'):
        c=[BONE,JUNIPER,DEN,MINT][v%4]
        tray(a,BRONZE if key=='tea' else NUT)
        if key=='coffee':
            cup(a,-.169,.036,.032,c,True)
            stem(a,.2,.066,.032,.269,BONE,2)
            for j in range(3):
                a.drum(-86,BAKED,.146,-.125,.033+.027*j,.089,.029,8)
        else:
            teapot(a,.058,.076,.032,c)
            for j in (-1,1):cup(a,.244*j,-.118,.032,c,False)
        return
    if key=='bake':
        tray(a)
        for j in (-1,0,1):
            x=.237*j
            a.globe(-86,tone(BAKED,1.-.16*j),(x,.0,.117),.119,12,.767)
            for p in range(3):
                y=(p-1)*.042
                a.strut(-85,PALE,(x-.046,y-.017,.197),(x+.042,y+.014,.197),.016,.012)
        return
    if key in ('noodle','soup','grill'):
        tray(a,NUT)
        if key=='grill':
            a.block(-91,SILVER,.0,.0,.041,.716,.383,.022)
            for i in (-1,0,1):
                a.strut(-87,ASH,(-.383,i*.116,.081),(.322,i*.116,.081),.009)
                for j,c in enumerate((OXIDE,BAKED,RUSSET,LIME,OXIDE,TEA)):
                    a.block(-86,c,-.18+.087*j,i*.116,.091,.084,.09,.091,.243*sin(i+j))
        else:
            c=DEN if key=='noodle' else JUNIPER
            for x in (-.183,.183):
                a.lathe(-85,c,(x,.041,.032),[(0,0),(.067,0),(.083,.038),
                    (.139,.087),(.166,.149),(.17,.159),(.154,.159),(.123,.091),(0,.052)],16)
                a.drum(-85,TEA,x,.041,.153,.151,.022,16)
                for k in range(7):
                    if key=='noodle':
                        circle(a,-85,PALE,x+.053*sin(k),.043+.047*cos(k),.179+.003*k,.059,.006,True,9)
                    a.globe(-86,[LIME,PEACH,HUNTER][k%3],(x+.099*sin(k*4),.04+.072*cos(k*4),.179),.019,6,.66,3)
            for k in range(2):
                a.pole(-87,ASH,(-.202,-.178,.049+k*.01),(.269,-.183+k*.029,.049),.009,n=6)
        return
    if key in ('preserve','dairy','cellar'):
        tray(a,ASH)
        for j in (-1,0,1):
            c=[RUSSET,BAKED,RUBY][j] if key=='preserve' else PAPER if key=='dairy' else [HUNTER,TEA,VINYL][j]
            t={'dairy':.317,'preserve':.21,'cellar':.377}[key]+.025*(j==0)
            stem(a,j*.261,.021*sin(j),.033,t,c,1 if key=='preserve' else 2)
            a.drum(-96,PAINT[(v+j)%8],j*.261,.021*sin(j),.033+t,.066 if key!='preserve' else .101,.018,10)
        return
    tray(a,SILVER if key=='fish' else ASH)
    if key in ('smoke','fish'):
        for j in (-1,1):
            c=BAKED if key=='smoke' else SILVER
            y=j*.11
            shape=Shape()
            shape.globe(-91,c,(.0,.0,.0),.1,10,.768)
            a.extend(shape,(.066,y,.109),scale=(2.56,.921,1.))
            a.pole(-91,c,(-.13,y,.107),(-.32,y,.109),.021,.068,7)
            a.globe(-91,VINYL,(.23,y-.055,.145),.015,7)
            a.strut(-91,tone(c,.615),(-.129,y,.151),(.19,y,.169),.021,.012)
    else:
        for i in range(5):
            for j in (-1,0,1):
                c=(LIME,BAKED,RUBY)[(v+i)%3]
                a.globe(-86,c,((i-2)*.153,j*.153,.102),.077,8,.919,4)
                a.drum(-87,HUNTER,(i-2)*.153,j*.153,.166,.008,.022,5)

def kiosk(a,key,v):
    if key=='camera':
        a.block(-91,METAL,.0,.032,.144,.482,.21,.275)
        a.block(-91,VINYL,.0,.049,.299,.18,.116,.073)
        a.block(-91,VINYL,.176,.012,.148,.171,.249,.229)
        a.drum(-91,SILVER,-.165,.033,.282,.042,.047,12)
        for y,c,r in ((-.096,SILVER,.108),(-.173,VINYL,.095),(-.228,METAL,.111),(-.266,BLACK,.091)):
            a.pole(-91,c,(-.026,y+.039,.14),(-.026,y-.039,.14),r,n=18)
        a.pole(-91,AZURE,(-.026,-.302,.14),(-.026,-.309,.14),.067,n=16)
        a.globe(-85,WHITE,(-.045,-.311,.173),.012,7)
        for i in (0,1):a.drum(-91,BAKED,-.382+.126*i,.151,.0,.057,.141,10)
    elif key=='record':
        a.block(-88,NUT,.0,.0,.038,.816,.563,.072)
        for h,c,r in ((.074,METAL,.252),(.093,VINYL,.238),(.107,VARNISH,.083)):
            a.drum(-91,c,-.112,.0,h,r,.016,24)
        for j in range(3):
            circle(a,-91,GRAPH,-.112,0.,.113,.14+.037*j,.002,True,20)
        a.drum(-91,SILVER,-.112,.0,.12,.009,.017,7)
        a.drum(-91,METAL,.281,.167,.074,.057,.12,11)
        a.pole(-91,SILVER,(.281,.167,.181),(.059,-.092,.168),.014,n=7)
        a.block(-91,SUGAR,.056,-.094,.151,.065,.041,.057,.6)
        for j in (0,1):a.drum(-91,SILVER,.337,-.181+.079*j,.074,.023,.028,8)
    elif key=='pearl':
        tray(a,BRASS)
        a.block(-97,HUNTER,.0,.0,.035,.806,.505,.035)
        for j in range(36):
            t=2*pi*j/36
            a.globe(-85,SUGAR if j else BRASS,(.309*sin(t),.171*cos(t),.078),.026+.006*cos(t),8,1.,4)
        a.drum(-90,BRASS,0.,.0,.057,.061,.022,12)
        a.globe(-85,MINT,(0.,.0,.09),.046,9,.634)
    elif key in ('design','book'):
        for j in range(3):
            book(a,.0,.0,.059*j,.328,.059,PAINT[(j+v)%8],False)
        if key=='design':
            a.drum(-90,BRASS,-.306,.0,.0,.134,.036,14)
            a.drum(-90,BRASS,-.306,.0,.024,.021,.291,9)
            a.drum(-96,SHINE,-.306,.0,.312,.162,.204,14,top=.079)
        else:
            for j in range(3):
                a.block(-96,PAINT[(v+j)%8],-.354+.093*j,.161,.22,.079,.294,.435)
                a.block(-96,PAPER,-.354+.093*j,.007,.331,.056,.021,.078)
    elif key=='toy':
        # Short brass-rimmed wheels, a little boiler and a coal car.
        for i in range(2):
            x=.186*(1-2*i)
            c=[RUBY,BLUE][i]
            a.block(-89,c,x,.0,.101,.356,.241,.082)
            for j in (-1,1):
                for s in (-1,1):
                    u=x+j*.108
                    a.pole(-91,VINYL,(u,s*.086,.071),(u,s*.162,.071),.066,n=12)
                    a.pole(-90,BRASS,(u,s*.16,.071),(u,s*.171,.071),.04,n=9)
        a.block(-89,RUBY,.265,0.,.245,.157,.234,.241)
        a.block(-89,BLUE,.264,0.,.375,.184,.261,.049)
        a.pole(-89,DEN,(.022,.0,.216),(.197,.0,.216),.096,n=12)
        a.drum(-89,BLACK,.092,.0,.295,.044,.084,10,top=.056)
        for j in range(3):a.globe(-89,(BAKED,JUNIPER,ORCHID)[j],(-.291+j*.101,.0,.188),.083,8)
    elif key=='post':
        for i in range(2):
            x=.187*(1-2*i);h=.253-i*.094
            a.block(-96,(ASH,BAKED)[i],x,.0,h*.5,.349,.281,h)
            a.block(-96,WHITE,x+.042,.0,h+.004,.173,.144,.009)
            a.block(-87,NUT,x,.0,h*.5,.013,.293,h+.018)
            a.block(-87,NUT,x,.009,h*.5,.356,.011,h+.014)
            for k in range(3):a.block(-96,VINYL,x+.066,.038-.029*k,h+.009,.092,.008,.004)
    elif key=='pharma':
        # Behind the glass, at the handover tray.
        for i in (-1,0,1):
            stem(a,i*.178,.192,.0,.234-.043*i,BONE,2)
            a.drum(-91,[BLUE,HUNTER,OXIDE][i],i*.178,.192,.226-.043*i,.053,.042,10)
            a.block(-96,OXIDE,i*.178,.106,.098,.066,.006,.012)
            a.block(-96,OXIDE,i*.178,.106,.098,.012,.006,.066)
    else:raise ValueError(key)

def stockyard(a,key,v):
    if key in ('basket','floral','seed'):
        floral=key!='basket'
        base=.146 if floral else .205
        a.lathe(-88,ASH,(.0,.0,.0),[(.0,.0),(.118,.0),(base,.165),(base,.182),
            (base-.019,.182),(base-.024,.153),(.101,.018),(.0,.018)],15)
        for j in range(6):
            circle(a,-87,BAKED if j%2 else OAK,.0,.0,.023+j*.03,.12+(base-.114)*(j+1)*.158,.009,True,14)
        if not floral:
            arc(a,-87,BAKED,(.0,.0,.164),(1,0,0),(0,0,1),.207,0.,pi,.021,12)
            return
        a.drum(-92,NUT,0.,0.,.126,.136,.02,12)
        for j in range(9):
            x=.21*sin(j*2.4);y=.147*cos(j*2.4);h=.443+.099*sin(.343+j*1.73)
            a.pole(-104,HUNTER,(.094*x,.1*y,.135),(x,y,h),.006,n=5)
            a.strut(-104,LIME,(.663*x,.629*y,h*.711),(1.332*x,1.34*y,h*.875),.06,.014)
            if key=='floral':
                for i in range(5):
                    t=2*pi*i/5
                    a.globe(-104,(PETAL,ORCHID,SUGAR,RUBY)[(j+v)%4],(x+.026*cos(t),y+.021*sin(t),h+.014*sin(t)),.032,6,.605,3)
                a.globe(-104,BAKED,(x,y-.015,h+.014),.022,6,1.,3)
            else:
                a.strut(-104,JUNIPER,(x,y,h),(x-.081,y+.04,h+.101),.09,.018)
    elif key in ('sew','sail','tackle'):
        # Spools with varnished flanges. Fishing line has a separate reel
        # and crank. Sail lofts keep a heavier stone-coloured warp.
        for i in (-1,0,1):
            x=i*.231;c=PAINT[(v+i)%8] if key=='sew' else PALE if key=='sail' else MINT
            h=.132+(i+1)*.049
            a.drum(-87,OAK,x,.029,.0,.099,.03,11)
            a.drum(-97,c,x,.029,.026,.084,h,12)
            a.drum(-87,OAK,x,.029,h+.024,.099,.03,11)
            a.drum(-87,DARK,x,.029,h+.049,.027,.009,9)
            for j in range(6):a.drum(-97,tone(c,.79),x,.029,.042+j*h*.164,.087,.003,10)
        if key=='tackle':
            x=.231
            a.strut(-91,METAL,(x,.029,.284),(x+.129,.089,.315),.018,.023)
            a.drum(-91,BLACK,x+.129,.089,.314,.023,.066,8)
        elif key=='sew':
            for k in (-1,1):
                circle(a,-91,BLACK,-.21,-.197+k*.054,.017,.05,.01,True,9)
                a.strut(-91,SILVER,(-.167,-.197+k*.046,.017),(.183,-.197-k*.044,.019),.024,.01)
    elif key=='scale':scales(a,.0,.0,.0,.637)
    elif key in ('tyre','salvage','tool'):
        if key=='tyre':
            for j in range(2):
                circle(a,-92,VINYL,-.11,.0,.067+.121*j,.184,.068,True,21)
                a.drum(-91,SILVER,-.11,.0,.017+.124*j,.123,.107,15)
                for i in range(7):
                    t=2.*pi*i/7.
                    a.drum(-91,GRAPH,-.11+.082*cos(t),.082*sin(t),.119+j*.124,.014,.009,8)
            a.drum(-91,SILVER,.251,.021,.0,.064,.127,8)
            return
        if key=='tool':
            a.block(-91,VARNISH,.109,.0,.279,.379,.161,.155)
            a.pole(-91,GRAPH,(-.09,.0,.279),(-.184,.0,.279),.077,.048,12)
            a.pole(-91,METAL,(-.184,.0,.279),(-.348,.0,.279),.014,n=6)
            a.strut(-92,BLACK,(.06,.0,.241),(.122,.0,.023),.091,.114)
            a.block(-91,VARNISH,.12,.0,.048,.217,.161,.091)
            for j in range(4):a.block(-91,GRAPH,.162+j*.029,-.081,.298,.014,.009,.059)
            for j in range(5):a.drum(-91,SILVER,-.298+.086*j,-.201,.0,.036,.041+j*.016,8)
        else:
            a.block(-91,DEN,.0,.018,.154,.6,.199,.308)
            for j in range(10):a.block(-91,DARK,-.251+j*.028,-.086,.156,.014,.014,.239)
            a.block(-91,SHINE,.151,-.087,.223,.222,.011,.074)
            for j in (-1,1):a.pole(-91,SILVER,(.152+.066*j,-.081,.091),(.152+.066*j,-.116,.091),.045,n=12)
            a.pole(-91,SILVER,(-.18,.0,.275),(-.329,.0,.523),.008,n=7)
    elif key in ('climb','dive'):
        if key=='climb':
            a.drum(-87,METAL,.0,.0,.0,.192,.177,14)
            for j in range(5):circle(a,-97,BAKED,.0,.0,.026+j*.038,.21,.019,True,17)
            for x in (-.292,.292):
                for y,sign in ((-.112,1),(.112,-1)):
                    arc(a,-90,SILVER,(x,y,.023),(1,0,0),(0,-sign,0),.067,0.,pi,.015,9)
                for j in (-1,1):a.pole(-91,RUBY if j<0 else SILVER,(x+.067*j,-.114,.023),(x+.067*j,.117,.023),.014,n=7)
        else:
            for i in (-1,1):
                a.block(-92,GRAPH,i*.128,.0,.132,.243,.24,.233)
                a.pole(-92,BLACK,(i*.124,-.114,.144),(i*.124,-.143,.144),.122,n=13)
                a.pole(-85,AZURE,(i*.124,-.141,.144),(i*.124,-.154,.144),.098,n=13)
            a.pole(-92,DEN,(.263,.0,.147),(.313,.0,.463),.029,n=9)
            a.drum(-91,BAKED,.311,.0,.431,.033,.049,9)
    else:raise ValueError(key)

def samples(m,craft,x,y,z,v):
    a=Shape()
    if craft in ('bake','noodle','preserve','tea','grill','coffee','provision','soup','dairy',
                 'cellar','fresh','kiln','fish','smoke'):refreshments(a,craft,v)
    elif craft in ('camera','book','post','pharma','design','toy','record','pearl'):kiosk(a,craft,v)
    else:stockyard(a,craft,v)
    m.extend(a,(x,y,z))

