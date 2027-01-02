"""Counters for the occupied inter-district shops, in local metres.

+Y is the clerk's aisle. All solid parts stay inside the swept rectangle
of the till. The sign, display and use of the work surface follow the
business. Staff and visitors still have a clear line of sight through
the middle of the worktop.
"""
from math import sin,cos,pi
from functools import lru_cache
from forms import (Shape,WHITE,BLACK,TEAL,NUT,CEDAR,ASH,GREY,BRASS,BRONZE,
                   PAPER,MIST,GLAZE,PLUM,CREAM,DENIM,LAMP,LEAF,DARK,srgb,tone)
from counterstock import samples,arc,circle,stem,teapot,cup
from joinery import light
from placards import type_line
from tradecraft import bell,lectern,loft

RED=srgb('a64328')
BLUE=srgb('304c62')
STEEL=srgb('8b979a')
ALLOY=srgb('555c5c')
OILED=srgb('51362d')
OAK=srgb('ae7847')
GOLD=srgb('e6ac51')
LIGHT=srgb('edf1e3')
TOMATO=srgb('b43a29')
RUST=srgb('8d3b22')
PINE=srgb('274637')
MILK=srgb('80a3ae')
JADE=srgb('438574')
CRUMB=srgb('e3b46d')
CLOTH=(RED,BLUE,JADE,OAK,PLUM,CREAM)
GRAIN=(OILED,NUT,CEDAR,OAK)

# Unit form, backing, trim, location of shop lettering.
FAMILIES={
    'bake':('oven',OAK,BRASS,'beam'),
    'coffee':('pump',OILED,BRASS,'front'),
    'tea':('salon',PLUM,CEDAR,'plaque'),
    'noodle':('pass',RED,OAK,'valance'),
    'soup':('pass',PINE,BRONZE,'valance'),
    'grill':('pass',OILED,RED,'valance'),
    'meal':('pass',BLUE,STEEL,'valance'),
    'fresh':('fruit',LEAF,NUT,'bar'),
    'fish':('ice',BLUE,MILK,'bar'),
    'smoke':('smoke',RUST,BRONZE,'beam'),
    'dairy':('bottle',MILK,WHITE,'beam'),
    'preserve':('jar',TOMATO,ASH,'bar'),
    'provision':('fruit',PINE,ASH,'bar'),
    'supplies':('goods',BLUE,OAK,'beam'),
    'repair':('bench',DARK,RED,'plate'),
    'salvage':('bench',OILED,OAK,'plate'),
    'tool':('bench',BLUE,STEEL,'plate'),
    'tyre':('bench',RUST,DARK,'plate'),
    'seed':('flower',LEAF,CRUMB,'bar'),
    'floral':('flower',JADE,CREAM,'beam'),
    'book':('pages',OILED,OAK,'plaque'),
    'record':('music',PLUM,GOLD,'beam'),
    'design':('pages',TEAL,STEEL,'bar'),
    'sew':('bolts',RED,CREAM,'bar'),
    'sail':('bolts',DENIM,ASH,'valance'),
    'basket':('weave',CEDAR,NUT,'bar'),
    'post':('mail',PINE,OAK,'beam'),
    'medical':('clinic',TEAL,LIGHT,'front'),
    'pharma':('clinic',BLUE,JADE,'front'),
    'toy':('toys',TOMATO,GOLD,'beam'),
    'camera':('lens',BLACK,STEEL,'beam'),
    'climb':('outfit',RED,ALLOY,'plate'),
    'tackle':('rope',PINE,OAK,'plate'),
    'oars':('rope',BLUE,CREAM,'plate'),
    'dive':('outfit',TEAL,STEEL,'plate'),
    'pearl':('case',PLUM,BRASS,'beam'),
    'kiln':('glaze',RUST,BRONZE,'bar'),
}
EQUIVALENT={'medical':'pharma','repair':'tool','meal':'soup','oars':'tackle','supplies':'provision'}

def drum_leg(a,x,y,h,wood):
    a.lathe(87,wood,(x,y,.0),[(0,0),(.069,0),(.075,.061),(.055,.091),(.054,h*.42),
            (.079,h*.52),(.054,h*.59),(.053,h-.119),(.083,h-.08),(.081,h),(0,h)],10)
    a.drum(-90,BRONZE,x,y,.064,.071,.015,10)

def fixed(a,h,c,f):
    # Recessed plinth with a standing toe kick and two working drawers.
    a.block(91,DARK,0.,.0,.073,2.156,.647,.146)
    a.block(89,c,0.,0.,h*.5+.045,2.291,.809,h-.135)
    a.block(85,f,0.,0.,h-.039,2.416,.937,.078)
    for s in (-1,1):
        a.block(-87,tone(c,.81),s*.561,.411,h-.212,1.08,.023,.248)
        a.block(-90,BRONZE,s*.561,.439,h-.21,.219,.043,.032)

def open_shelf(a,h,c,f,plank=True):
    # Sight lines continue through the ends of the free-standing display.
    for s in (-1,1):
        for y in (-.363,.357):
            if plank:drum_leg(a,s*1.106,y,h-.066,c)
            else:a.block(91,f,s*1.115,y,h*.5,.082,.082,h)
        a.block(87 if plank else 91,c,1.111*s,.0,.194,.066,.752,.179)
    a.block(87 if plank else 91,c,.0,-.004,.127,2.27,.761,.079)
    a.block(87 if plank else 91,f,.0,.0,h-.036,2.408,.934,.072)
    a.block(86,c,.0,.325,h*.5,2.161,.038,h-.096)

def register(a,z,c,v):
    # A drawer, angled touch screen and receipt printer facing the cashier.
    x=.837 if v%2 else .777
    a.block(-91,c,x,.075,z+.065,.493,.391,.129)
    a.block(-91,DARK,x,.274,z+.068,.431,.022,.078)
    a.block(-90,STEEL,x,.289,z+.074,.091,.014,.011)
    a.pole(-91,ALLOY,(x,-.02,z+.119),(x,-.068,z+.32),.054,.037)
    a.block(-91,BLACK,x,-.062,z+.343,.404,.071,.263)
    a.block(-118,MIST,x,-.023,z+.349,.378,.011,.221)
    for j in range(3):
        a.block(-91,TEAL,x-.05,-.016,z+.412-.044*j,.192+.037*j,.006,.019)
    if v%2:
        a.block(-91,DARK,x-.371,.182,z+.081,.181,.198,.163)
        a.block(-96,PAPER,x-.372,.192,z+.17,.114,.013,.055)

def ribbons(a,model,v,c,f):
    """Mount signs on the fixture that carries them."""
    if model=='front':
        return .0,-.417,.561,.218
    if model=='plaque':
        # One board under the counter lip. Inlaid border and corner roses.
        a.block(-87,c,.0,-.435,.635,1.927,.063,.377)
        for s in (-1,1):
            a.block(-87,OILED,s*.562,-.362,.635,.066,.114,.336)
            a.block(-90,f,0.,-.473,.635+.162*s,1.849,.023,.019)
            a.drum(-90,BRASS,.867*s,-.469,.599,.033,.073,9)
        return .0,-.484,.635,.229
    if model=='plate':
        a.block(-91,c,-.04,-.432,.541,1.452,.083,.288)
        for s in (-1,1):
            for z in (.452,.637):
                x=-.04+s*.672
                a.pole(-90,STEEL,(x,-.476,z),(x,-.491,z),.017,n=6)
        return -.04,-.483,.541,.198
    z=2.247+.054*(v%3)
    y=-.383
    if model=='valance':
        a.pole(-90,f,(-1.204,y,z+.236),(1.204,y,z+.236),.026,n=9)
        for j in range(6):
            x=(j-2.5)*.376
            a.block(-88,tone(c,.8+.1*(j%3)),x,y,z-.12,.368,.029,.228)
            a.block(-88,CREAM,x,y-.018,z-.194,.367,.011,.016)
        a.block(-88,c,.0,y,z+.061,2.247,.032,.359)
        y-=.019
    elif model=='beam':
        loft(a,-91,f,.0,y,z-.201,2.166,.16,.401,.063)
        a.block(-91,c,.0,y-.084,z,2.053,.027,.339)
        for s in (-1,1):a.block(-123,LAMP,s*.949,y-.098,z,.018,.01,.211)
        y-=.101
    else:
        a.block(-87,c,.0,y,z,1.796,.083,.327)
        for s in (-1,1):
            a.block(-87,f,s*.878,y,z,.069,.116,.405)
            a.pole(-91,STEEL,(.834*s,y,z-.008),(.834*s,y-.071,z-.009),.022,n=7)
        y-=.045
    for s in (-1,1):
        x=s*(.769 if model=='bar' else .93)
        a.pole(-90,ALLOY,(x,-.382,z+.142),(x,-.382,3.069),.014,n=6)
        a.drum(-91,BRONZE,x,-.382,3.02,.061,.055,9)
    return .0,y-.012,z,.226 if model=='bar' else .251

def drawers(a,x,y,width,low,high,count,c):
    h=(high-low)/count
    for j in range(count):
        z=low+(j+.5)*h
        a.block(-91,tone(c,.948+.051*(j%3)),x,y,z,width,.069,h-.018)
        a.block(-91,STEEL,x,y-.039,z+.213*h,width*.78,.024,.021)
        a.block(-96,PAPER,x+.289*width,y-.039,z-.166*h,.156*width,.014,h*.241)

def vice(a,x,y,z,col):
    # Base, fixed and sliding jaw, screw barrel and sliding tommy bar.
    a.drum(-91,ALLOY,x,y,z,.118,.046,13)
    a.block(-91,col,x-.023,y,z+.102,.302,.146,.133)
    a.pole(-91,STEEL,(x-.187,y,z+.134),(x+.309,y,z+.134),.034,n=11)
    for i in (-.074,.148):
        a.block(-91,col,x+i,y,z+.21,.082,.142,.151)
        a.block(-91,ALLOY,x+i,y,z+.277,.089,.227,.059)
        for side in (-1,1):
            a.pole(-91,STEEL,(x+i,y-.096*side,z+.278),(x+i,y-.118*side,z+.278),.011,n=7)
    a.pole(-90,STEEL,(x+.285,y-.062,z+.013),(x+.285,y+.067,z+.273),.012,n=8)
    for s in (-1,1):a.globe(-90,DARK,(x+.285,y+.064*s,z+.143+s*.129),.024,7)

def workshop(a,kind,v,c,f):
    h=.893+.037*(v%2)
    for x in (-.859,.801):
        for y in (-.288,.288):
            a.block(91,ALLOY,x,y,.117,.101,.112,.216)
            a.block(91,STEEL,x,y,.029,.18,.164,.047)
    a.block(91,c,.0,.0,.504,2.238,.747,.661)
    a.block(91,STEEL,.0,.0,.183,2.304,.782,.068)
    a.block(87 if kind=='rope' else 91,f,.0,.0,h-.051,2.441,.914,.102)
    for s in (-1,1):
        drawers(a,s*.941,-.36,.32,.224,.809,4,f)
        a.block(-91,STEEL,s*1.098,-.4,.547,.023,.026,.665)
    for j in range(10):a.block(-91,BLACK,-.534+.116*j,-.387,.253,.061,.041,.076)
    if kind=='bench':
        vice(a,.753,.047,h,tone(c,1.36) if v%2 else RED)
        a.block(-91,BLACK,.745,-.243,h+.014,.821,.105,.031)
        for j in range(8):
            a.drum(-90,STEEL,.422+.09*j,-.243,h+.026,.019+.0027*j,.088-.005*j,n=8)
    elif kind=='outfit':
        # Two reels with a swivelling bail and coloured carrier straps.
        for j in range(2):
            x=.538+.401*j
            for y in (-.237,.236):
                a.block(-91,DARK,x,y,h+.029,.326,.085,.057)
                a.pole(-91,STEEL,(x-.096,y,h+.036),(x,y,h+.19),.018,n=7)
            a.pole(-91,f,(x,-.204,h+.196),(x,.208,h+.196),.127,n=13)
            for y in (-.21,.21):
                a.pole(-91,RED if j else BLUE,(x,y-.014,h+.196),(x,y+.014,h+.196),.158,n=14)
            a.pole(-91,BRASS,(x,-.277,h+.196),(x,.284,h+.196),.027,n=7)
    else:
        for j in range(6):
            circle(a,-88,CREAM if j<4 else GOLD,.773,.013,h+.023+j*.035,.266-.004*j,.023,True,17)
        for s in (-1,1):
            a.block(-88,c,.782+s*.253,.0,h+.119,.053,.103,.23)
    return h

def display(a,kind,v,c,f):
    # A split fixture with a tall checkout and a lower, lit display.
    wide=kind in ('oven','case','lens')
    h=(1.071 if wide else .971)+v%2*.043
    a.block(87,c,.0,.024,.162,2.276,.752,.324)
    a.block(91,DARK,.0,.0,.303,2.313,.839,.047)
    a.block(89,c,.819,.0,h*.5,.713,.823,h-.061)
    a.block(85,f,.819,.0,h-.032,.82,.931,.064)
    a.block(-91,f,.819,-.421,.263,.63,.038,.041)
    if v%2:register(a,h,c,v)
    else:
        bell(a,.761,.0,h)
        a.block(-91,BLACK,.88,.24,h+.011,.51,.189,.021)
        for j in range(3):a.block(-96,PAPER,.855,.244,h+.026+j*.006,.427,.151,.009,.04*j)
    a.block(86,c,-.331,.335,h*.5,1.552,.063,h-.142)
    for s in (-1,1):
        x=-.342+s*.767
        for y in (-.39,.374):a.block(91,f,x,y,(h+.31)*.5,.041,.042,h-.26)
        a.block(-111,GLAZE,x,0.,(h+.29)*.5,.018,.758,h-.36)
    a.block(91,f,-.342,-.389,h-.031,1.604,.061,.067)
    a.block(-123,LAMP,-.342,-.389,h-.068,1.486,.025,.019)
    a.block(-111,GLAZE,-.342,-.019,h-.016,1.52,.767,.032)
    a.block(85,f,-.341,-.013,h+.006,1.577,.589,.035)
    for level in range(2):
        table=.324+level*(h-.33)*.478
        a.block(87 if kind=='oven' else 91,f,-.342,-.021,table,1.514,.742,.032)
        a.block(-91,c,-.34,-.39,table+.03,1.517,.041,.06)
        for j in range(5):
            x=-.956+j*.306
            a.block(-96,PAPER,x,-.419,table+.034,.109,.015,.044)
            if kind=='lens':
                height=.177+((j*5+level*3+v)%4)*.033
                a.drum(-91,BLACK,x,-.12,table+.019,.098,height,12)
                for z in (.031,.064,height-.008):
                    a.drum(-91,STEEL if z<.05 else ALLOY,x,-.12,table+z,.102,.014,12)
                a.drum(-85,BLUE,x,-.12,table+.02+height,.073,.009,13)
            elif kind=='case':
                a.block(-88,PLUM,x,-.044,table+.061,.239,.391,.082)
                for k in range(9):
                    t=2*pi*k/9
                    a.globe(-85,WHITE if level else BRASS,(x+.079*cos(t),-.071+.131*sin(t),table+.126),.024,6,rows=3)
            elif kind=='oven':
                if level:
                    a.drum(-85,WHITE,x,-.092,table+.025,.122,.16,11)
                    a.drum(-85,CRUMB,x,-.092,table+.163,.131,.043,11)
                    for k in range(3):
                        t=k*pi*.666
                        a.globe(-85,TOMATO,(x+.051*cos(t),-.092+.051*sin(t),table+.229),.034,7,rows=3)
                else:
                    for y in (-.178,.134):
                        a.globe(-86,tone(CRUMB,.912+.061*(j%3)),(x,y,table+.121),.133,9,high=.767,rows=4)
                        a.block(-86,CREAM,x,y,table+.218,.103,.025,.011,.255)
            elif kind=='toys':
                # Wheels, coach bodies, lamps and a boiler.
                for sx in (-1.,1.):
                    for sy in (-1.,1.):
                        y=-.013+sy*.082
                        a.pole(-91,DARK,(x+.074*sx,y-.017,table+.084),(x+.074*sx,y+.017,table+.084),.061,n=9)
                a.block(-91,CLOTH[(j+v+level)%6],x,-.013,table+.146,.259,.158,.092)
                a.block(-91,GOLD,x+.04,-.013,table+.221,.127,.149,.079)
                a.block(-91,BLUE,x+.04,-.013,table+.274,.16,.176,.027)
            else:
                a.drum(-85,CLOTH[(j+v+level)%6],x,-.078,table+.016,.108,.207,12,top=.084)
                arc(a,-85,BRASS,(x+.092,-.078,table+.141),(1,0,0),(0,0,1),.047,-1.97,1.9,.01,7,5)
    return h+.024

def taproom(a,kind,v,c,f):
    h=.94+.021*(v%2)
    loft(a,87,c,0.,0.,.025,2.264,.788,h-.034,.109)
    loft(a,85,CREAM,.0,.0,h-.061,2.464,.921,.079,.081)
    if kind=='salon':
        for j in range(23):
            a.block(-87,tone(f,.79+.17*(j%3)),(j-11)*.092,-.408,h*.5,.037,.037,h-.106)
        for s in (-1.,1.):
            a.block(-87,NUT,-.011,-.407,.492+.343*s,2.217,.048,.047)
        a.block(-87,OAK,.714,-.016,h+.047,.677,.548,.057)
        for j in range(2):cup(a,.538+j*.329,-.059,h+.076,MIST,False)
    else:
        # Steam boiler, circular gauge, two groups and a wand.
        for s in (-1.,1.):
            a.block(-90,f,.0,-.397,.547+.219*s,2.012,.038,.037)
            a.block(-90,f,.956*s,-.399,.526,.032,.04,.517)
        a.pole(-90,BRASS,(-1.08,-.468,.167),(1.08,-.468,.167),.032,n=10)
        x=.656;z=h+.021
        a.block(-91,STEEL,x,.067,z+.049,.802,.516,.089)
        a.block(-91,c,x,.214,z+.263,.783,.183,.388)
        loft(a,-91,RED if v%2 else JADE,x,.074,z+.394,.828,.503,.279,.074)
        a.block(-90,STEEL,x,-.187,z+.435,.692,.036,.059)
        a.pole(-91,ALLOY,(x,-.173,z+.57),(x,-.206,z+.57),.079,n=14)
        a.pole(-91,PAPER,(x,-.21,z+.57),(x,-.221,z+.57),.063,n=14)
        a.strut(-91,RED,(x,-.226,z+.57),(x+.027,-.226,z+.609),.009)
        for s in (-1.,1.):
            xx=x+.219*s
            a.drum(-90,STEEL,xx,-.034,z+.343,.068,.068)
            a.pole(-90,BLACK,(xx,-.074,z+.365),(xx+s*.043,-.267,z+.365),.019,n=7)
            cup(a,xx,-.02,z+.092,WHITE,True)
        a.pole(-90,STEEL,(x+.353,-.074,z+.484),(x+.448,-.046,z+.158),.019,n=8)
    return h+.02

def food_hatch(a,kind,v,c,f,job):
    h=.912+.045*(v%2)
    fixed(a,h,c,STEEL)
    # Tile front with a tiled skirting and a wide pass above the indicated
    # opening. The warming strip stops short of the overhead valance.
    for i in range(-6,7):
        for j in range(4):
            a.block(-85,tone(c,.787+.067*((i*i+7*j+v)%5)),i*.173,-.415,.222+j*.17,.169,.048,.166)
    for s in (-1.,1.):
        a.pole(-90,STEEL,(s*1.137,.241,h),(s*1.137,.241,1.965),.026,n=8)
        a.block(-91,f,s*1.135,.063,1.945,.053,.543,.055)
    a.block(-91,ALLOY,.0,.071,2.004,2.368,.559,.075)
    a.block(-91,STEEL,.0,-.207,2.048,2.408,.038,.119)
    for x in (-.672,.672):a.block(-123,LAMP,x,-.107,1.952,.598,.119,.03)
    for j in range(6):
        x=.633 if j<4 else .931
        y=.099 if j<4 else -.173
        k=j if j<4 else j-4
        a.drum(-85,CREAM,x,y,h+.027*k,.118,.053,14,top=.148)
        if j in (3,5):a.drum(-85,WHITE,x,y,h+.052+.027*k,.117,.003,12)
    a.drum(-87,f,.234,.134,h,.064,.19,11)
    for j in range(9):
        t=j*2.398
        a.pole(-87,OAK if j%2==0 else CEDAR,(.234,.134,h+.017),
               (.234+.081*sin(t),.134+.071*cos(t),h+.293+.03*sin(t)),.008,n=5)
    if job=='grill':
        for j in (0,1):
            a.drum(-91,RED if j else GOLD,.318,-.136-.139*j,h,.053,.189,10)
            a.drum(-91,PAPER,.318,-.136-.139*j,h+.184,.043,.063,10,top=.008)
    return h

def market(a,kind,v,c,f):
    h=.979 if kind in ('bottle','smoke','jar') else .917
    plank=kind not in ('bottle','ice')
    open_shelf(a,h,c,f,plank)
    for j in (-1,0,1):
        x=.697*j
        if kind in ('bottle','jar','goods'):
            a.block(-87,c,x,.0,.529,.718,.697,.041)
            for k in (0,1):
                z=.169+.381*k
                for i in (-1,0,1):
                    xx=x+.204*i
                    if kind=='goods':
                        cc=CLOTH[(v+i+3*j+5*k)%6]
                        a.block(-96,cc,xx,-.099,z+.146,.179,.337,.274)
                        a.block(-96,PAPER,xx,-.273,z+.164,.141,.016,.107)
                        a.block(-91,f,xx,-.285,z+.186,.107,.011,.029)
                    elif kind=='jar':
                        a.drum(-85,(RUST,GOLD,PINE)[(i+j+2*k)%3],xx,-.183,z,.081,.205,11)
                        a.drum(-96,CREAM,xx,-.183,z+.06,.084,.083,11)
                        a.drum(-90,BRASS,xx,-.183,z+.198,.087,.034,11)
                    else:
                        a.lathe(-85,WHITE,(xx,-.163,z),[(0,0),(.082,0),(.082,.151),
                                  (.047,.245),(.047,.29),(0,.299)],9)
                        a.drum(-96,c,xx,-.163,z+.065,.083,.083,9)
                        a.drum(-91,RED if k else BLUE,xx,-.163,z+.287,.052,.031,9)
            continue
        if kind=='flower':
            a.drum(-85,OAK,x,-.039,.168,.134,.286,11,top=.217)
            a.drum(-85,CREAM,x,-.039,.407,.223,.042,11)
            a.drum(-92,OILED,x,-.039,.441,.21,.013,11)
            for k in range(5):
                t=k*2.398
                q=(x+.127*cos(t),-.07+.115*sin(t),.644+.073*sin(t))
                a.pole(-104,LEAF,(x,-.039,.403),q,.009,n=5)
                for i in range(3):
                    a.globe(-88,(LIGHT,TOMATO,GOLD)[(j+v)%3],(q[0]+.04*sin(i*2.1),q[1]+.04*cos(i*2.1),q[2]),.05,6,rows=3)
            continue
        # Slatted, divided produce crates. A galvanized, flaked-ice tray
        # takes their place at a fish stall.
        cold=kind in ('ice','smoke')
        paint=STEEL if cold else NUT
        for k in (0,1):
            z=.191+k*.336
            a.block(-91 if cold else -87,paint,x,-.028,z,.673,.579,.049)
            for s in (-1,1):
                a.block(-91 if cold else -87,paint,x+.317*s,-.024,z+.107,.038,.591,.194)
                a.block(-91 if cold else -87,paint,x,-.026+.279*s,z+.072,.678,.033,.081)
            a.block(-96,CREAM,x,-.332,z+.079,.152,.026,.078)
            if cold:
                a.block(-85,GLAZE if kind=='ice' else OAK,x,-.062,z+.086,.604,.429,.098)
                for i in (-1,0,1):
                    y=-.073+i*.147
                    a.pole(-91,ALLOY if kind=='ice' else RUST,(x-.241,y,z+.181),(x+.196,y,z+.181),
                           .065,.022,n=9)
                    a.pole(-91,MIST,(x+.183,y,z+.181),(x+.251,y,z+.182),.026,.063,n=5)
                    a.globe(-91,BLACK,(x-.193,y-.059,z+.202),.012,6,rows=3)
            else:
                for i in range(6):
                    a.globe(-85,(TOMATO,GOLD,LEAF)[(j+k+v)%3],(x+.183*(i%3-1),-.174+.19*(i//3),z+.157),.104,7,rows=4)
    register(a,h,c,v)
    return h

def library(a,kind,v,c,f):
    h=.927+.033*v
    open_shelf(a,h,c,f)
    a.block(87,c,0.,-.023,.526,2.253,.713,.051)
    for x in (-.552,.552):
        a.block(87,c,x,-.014,.501,.044,.685,.786)
    for k in (0,1):
        z=.172+.381*k
        for j in range(4):
            x=(j-1.5)*.536
            if kind=='music':
                for i in range(3):
                    y=.184-i*.136
                    a.block(-96,CLOTH[(v+j*5+i)%6],x,y,z+.155,.307,.049,.301)
                    a.pole(-96,OILED,(x,y-.024,z+.176),(x,y-.036,z+.176),.109,n=17)
                    a.pole(-96,CREAM,(x,y-.038,z+.176),(x,y-.048,z+.176),.031,n=9)
                a.block(-87,ASH,x,-.211,z+.057,.476,.035,.093)
            elif kind=='bolts':
                # Three rolls with hollow cores face the aisle.
                for i in range(3):
                    xx=x+(i-1)*.149
                    y=-.269+.091*i
                    r=.077 if i!=1 else .1
                    hh=z+(.216 if i==1 else .093)
                    a.pole(-88,CLOTH[(i+j+k)%6],(xx,.278,hh),(xx,y,hh),r,n=10)
                    a.pole(-88,PAPER,(xx,y,hh),(xx,y-.033,hh),r*.439,n=9)
                    a.pole(-88,BLACK,(xx,y-.031,hh),(xx,y-.037,hh),r*.321,n=9)
            elif kind=='weave':
                a.drum(-88,ASH,x,-.05,z,.123,.238,12,top=.19)
                for i in range(4):
                    a.drum(-87,NUT,x,-.05,z+.066*i+.032,.145+i*.017,.024,12)
            else:
                for i in range(7):
                    xx=x+(i-3)*.066
                    hh=.213+.031*((i+k+3*j+v)%4)
                    a.block(-88,CLOTH[(v+k+i+3*j)%6],xx,-.094,z+hh*.5,.061,.316,hh)
                    a.block(-96,PAPER,xx,-.256,z+hh-.074,.039,.009,.047)
                    a.block(-90,BRASS,xx,-.256,z+.026,.047,.013,.009)
    if kind=='bolts':
        a.block(-87,ASH,.561,-.313,h+.014,1.051,.129,.024)
        for i in range(23):
            a.block(-91,BLACK,.069+.045*i,-.334,h+.027,.006,.086 if i%5==0 else .039,.003)
        for j in range(4):
            x=.356+.171*j
            a.drum(-87,OAK,x,.067,h,.073,.217,10)
            a.drum(-88,CLOTH[(j+v)%6],x,.067,h+.026,.085,.171,10)
            a.drum(-87,ASH,x,.067,h+.19,.094,.028,11)
    else:lectern(a,f,h,v)
    return h

def dispatch(a,kind,v,c,f):
    h=.94+.026*(v%2)
    if kind=='clinic':
        fixed(a,h,c,WHITE)
        a.block(-85,WHITE,.0,-.423,.264,2.241,.052,.133)
        for s in (-1,1):
            x=s*.792
            for j in (-1,1):
                a.block(91,f,x+.326*j,.037,1.429,.044,.059,1.036)
                a.block(-91,STEEL,x+.326*j,.037,.991,.078,.078,.162)
            a.block(-111,GLAZE,x,.029,1.515,.621,.028,.804)
            for w,d in ((.259,.079),(.079,.259)):
                a.block(-96,RED,x,.002,1.622,w,.021,d)
            a.block(91,f,x,.036,1.932,.682,.059,.062)
            a.block(-87,WHITE,x,.038,1.212,.665,.068,.031)
        bell(a,.172,.007,h)
        a.block(-91,ALLOY,.754,-.103,h+.021,.567,.436,.039)
        for j in range(4):
            x=.563+.13*j
            a.drum(-85,WHITE,x,-.12,h+.041,.056,.16,10)
            a.drum(-96,MILK,x,-.12,h+.095,.058,.071,10)
            a.drum(-91,RED if j%3==0 else f,x,-.12,h+.194,.061,.036,10)
    else:
        a.block(87,c,.0,.181,h*.5,2.226,.441,h)
        a.block(87,f,.0,.0,h-.042,2.461,.926,.084)
        for j in range(-3,4):
            a.block(87,f,.356*j,-.179,h*.5,.037,.372,h-.053)
        for k in range(4):
            z=.115+k*.187
            a.block(87,f,0.,-.197,z,2.183,.354,.026)
            for j in range(6):
                x=.356*(j-2.5)
                a.block(-88,DENIM if (j+v+k)%3 else c,x,-.111,z+.088,.303,.223,.121)
                for i in range((j+k+v)%4):
                    a.block(-96,CREAM if i%2 else PAPER,x,-.205+i*.01,z+.032+i*.036,.257,.221,.033,.043*i)
            a.block(-90,BRASS,0.,-.381,z+.033,2.182,.032,.063)
        a.block(-91,ALLOY,.733,.009,h+.07,.576,.438,.147)
        a.block(-91,MIST,.733,.009,h+.158,.613,.449,.033)
        a.block(-118,TEAL,.733,-.219,h+.09,.191,.024,.071)
        a.block(-96,OAK,.733,.008,h+.291,.467,.331,.224,.039)
        a.block(-96,PAPER,.747,.008,h+.408,.103,.318,.011,.039)
    return h

@lru_cache(None)
def body(job,v):
    kind,base,trim,sign=FAMILIES[job]
    a=Shape()
    c=tone(base,(.864,1.034,.984,1.157)[v])
    f=tone(trim,(1.,.926,.787,1.07)[v])
    if kind in ('bench','outfit','rope'):h=workshop(a,kind,v,c,f)
    elif kind in ('oven','case','lens','glaze','toys'):h=display(a,kind,v,c,f)
    elif kind in ('salon','pump'):h=taproom(a,kind,v,c,f)
    elif kind in ('mail','clinic'):h=dispatch(a,kind,v,c,f)
    elif kind in ('pages','bolts','weave','music'):h=library(a,kind,v,c,f)
    elif kind=='pass':h=food_hatch(a,kind,v,c,f,job)
    else:h=market(a,kind,v,c,f)
    # Samples face the buying side. The scale is fixed by the room
    # standard, not by the number of letters in a shop's name.
    samples(a,EQUIVALENT.get(job,job),-.623,.003,h+.003,v)
    return a,ribbons(a,sign,v,c,f)

def install(q,job,name,cases,key):
    v=(key*73+key//19+key//7)%4
    model=('counter.line',job,v)
    kind,_,_,legend=FAMILIES[job]
    a,description=body(job,v)
    q.model(model,lambda:a,k=13,dry=True)
    x,y,z,size=description
    width=1.215 if legend=='plate' else 1.51 if legend in ('bar','front') else 1.684
    type_line(q,cases,name,min(size,width/len(name)),x,y,z,inside=True)
    if kind=='pass':
        light(q,.0,.196,3.072,'tube')
    elif kind in ('pump','salon','bolts','pages','glaze','weave','flower'):
        light(q,.413,.193,3.069,'pendant')
    else:
        light(q,-.147,.21,3.071,'tube')

