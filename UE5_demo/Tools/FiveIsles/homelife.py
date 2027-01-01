"""Outer island homes, household-specific layouts and collections.

Coordinates are local to one room, facing the door. A sitting room can be a
pair of reading corners, a card table, a piano room or a lounge with a view.
The front cross aisle, side doors, rear landings and casement glass stay free.
"""
from rooms import *

NICKEL=srgb('b9b0a1')
GARNET=srgb('8d3437')
ORCHID=srgb('99889e')
GRASS=srgb('467258')
BROWN=srgb('49352b')

def upright(v):
    a=Shape()
    key=WOOD[(v+2)%8] if v else BLACK
    a.block(112,key,0,.148,.694,1.697,.393,1.21)
    for x in (-.815,.815):
        a.block(112,key,x,-.026,.867,.106,.733,.222)
        a.pole(112,key,(x,-.294,.029),(x,-.294,.795),.052,.068,n=8)
        a.drum(-90,BRASS,x,-.294,.016,.076,.03)
    a.block(112,key,0,.138,1.329,1.766,.467,.081)
    a.block(112,key,0,-.104,.832,1.634,.511,.127)
    a.block(112,key,0,-.291,.897,1.638,.25,.098)
    # Fifty-two naturals, thirty-six accidentals and the felt rail.
    for j in range(52):
        x=(j-25.5)*.029
        a.block(-89,CREAM,x,-.241,.962,.0281,.192,.04)
        if (j+5)%7 not in (2,6) and j<51:
            a.block(-114,BLACK,x+.014,-.193,.999,.016,.124,.039)
    a.block(-96,GARNET,0,-.111,.979,1.537,.02,.031)
    a.block(-112,key,0,-.097,1.149,.759,.093,.313)
    for x in (-.158,.158):
        a.block(-96,PAPER,x,-.149,1.159,.304,.014,.264)
        for k in range(6):a.block(-96,DARK,x,-.16,1.063+k*.034,.261,.003,.004)
    for x in (-.12,0.,.12):a.block(-90,BRASS,x,-.129,.094,.059,.214,.021)
    return a

def lampstand(v):
    a=Shape()
    a.lathe(90,BRASS,(0,0,0),[(0,0),(.227,0),(.227,.032),(.173,.046),(.051,.108),(.019,.217),(.014,1.147)],12)
    a.pole(-90,BRASS,(0,0,1.117),(.081,.0,1.593),.017)
    a.pole(-90,BRASS,(.081,.0,1.593),(-.205,.0,1.593),.018)
    a.lathe(-96,CREAM if v%2 else ASH,(-.205,.0,1.275),[(.204,.011),(.211,0.),(.166,.314),(.152,.307),(.201,.009)],15)
    a.globe(-123,LAMP,(-.205,.0,1.417),.079)
    return a

def runner(v):
    a=Shape()
    fiber=(TEAL,PLUM,BROWN,GRASS,DENIM,GARNET)[v%6]
    a.block(-96,tone(fiber,.74),0.,0.,.008,.949,.997,.013)
    a.block(-96,ASH,0.,0.,.014,.863,.968,.005)
    a.block(-96,fiber,0.,0.,.018,.796,.94,.005)
    if v==0:
        for i in range(11):
            y=-.4+.08*i
            a.block(-96,ASH if i%2 else CREAM,0.,y,.023,.093,.023,.004,pi*.21)
            for s in (-1,1):
                a.block(-96,tone(ASH,.89),.307*s,y,.023,.031,.019,.004,pi*.44)
    elif v==1:
        for i in range(-4,5):
            for s in (-1.,1.):
                a.block(-96,tone(fiber,1.44),.173*s,i*.097,.023,.282,.041,.004,-s*.183)
                a.block(-96,ASH,.173*s,i*.097+.014,.025,.282,.006,.002,-s*.183)
    elif v==2:
        for s in (-1.,1.):
            a.block(-96,tone(ASH,.79),.326*s,.0,.023,.018,.925,.003)
            for i in range(14):a.block(-96,CREAM,.209*s,-.414+i*.063,.023,.176,.008,.004)
    elif v==3:
        for i in range(-2,3):
            y=i*.171
            # Approximate the outline of a leaf in the stretched floor frame.
            for j in range(-3,4):
                a.block(-96,tone(ASH,1.-.05*j),.0,y+.017*j,.024,.096+.152*(3-abs(j)),.014,.003)
            a.block(-96,GRASS,.0,y,.026,.034,.13,.003)
    elif v==4:
        for i in range(-4,5):
            for j in range(-2,3):
                if (i+j)%3==0:
                    a.block(-96,tone(ASH,.866),j*.141,i*.096,.023,.089,.045,.004)
                    a.block(-96,DENIM,j*.141,i*.096,.026,.059,.025,.003)
    else:
        for side in (-1.,1.):
            for j in range(4):
                a.block(-96,(ASH,NUT,NUT,CREAM)[j],.0,side*(.379+j*.026),.023,.73,.011,.004)
    if v in (0,2,5):
        for j in range(17):
            for sign in (-1.,1.):a.block(-96,CREAM,(j-8)*.054,sign*.505,.009,.016,.021,.008)
    return a

def traveller(coast,v):
    g=Shape()
    timber=WOOD[(v+3)%8]
    if coast=='N':
        # Slats, skis with turned tips, a pair of bindings and snow poles.
        for s in (-1.,1.):
            g.block(87,timber,s*.433,.104,.613,.09,.207,1.21)
            g.block(87,timber,0.,.083,.689+s*.412,1.19,.084,.14)
        for j in range(4):
            x=(j-1.5)*.181
            paint=(DENIM,GARNET,GRASS,PLUM)[(v+j//2)%4]
            g.block(96,paint,x,-.016,1.016,.137,.059,1.992)
            g.strut(-96,paint,(x,-.016,1.953),(x,-.106,2.14),.121,.052)
            g.block(-96,CREAM,x,-.052,1.441,.043,.019,.623)
            for z in (.72,1.082):g.block(-91,BLACK,x,-.094,z,.098,.135,.103)
        for x in (.429,.532):
            g.pole(-91,NICKEL,(x,-.192,.04),(x,-.162,1.346),.014)
            g.drum(-91,BLACK,x,-.179,1.208,.028,.148)
            g.drum(-91,BLACK,x,-.187,.192,.066,.022)
    elif coast=='W':
        g.block(112,timber,0,0,.531,1.328,.446,1.062)
        for j in range(3):
            g.block(-87,tone(timber,1.18),.427*(j-1),-.238,.549,.401,.07,.875)
            g.pole(-90,BRASS,(.427*(j-1)+.126,-.256,.833),(.427*(j-1)+.126,-.345,.833),.021)
        for i in range(5):
            x=(i-2)*.232
            drink(g,x,.027,1.067,(i+v)%5)
        for i in range(7):
            x=(i-3)*.146
            g.pole(-86,NUT,(x,0,1.627),(x,.041,1.952),.009,n=6)
            for j in range(3):g.globe(-97,ASH,(x,.007,1.621-.073*j),.054,n=6,rows=3)
        g.block(-112,ASH,0.,.04,1.974,1.431,.062,.077)
    elif coast=='S':
        # Two outriggers' paddles and a loose coil of rope.
        for j in range(2):
            x=(j-.5)*.586
            g.pole(88,timber,(x,0,.037),(x,.068,2.061),.028)
            g.pole(88,ASH,(x-.118,.063,2.028),(x+.118,.063,2.028),.026)
            for k in range(10):
                z=.06+k*.074
                r=.223*(.09+sin((k+.61)*pi*.1)**.78)
                g.block(88,timber if k%4 else TEAL,x,0,z,r,.071,.08)
        for i in range(9):
            g.lathe(-96,ASH,(.159,-.172,.013+.03*i),[(.17,0.),(.21,.009),(.202,.034),(.17,.027)],13)
        g.block(112,timber,0.,.117,.951,1.341,.14,.078)
    else:
        # Entry bench, key tray, parcel and pigeonholes.
        g.block(112,timber,0.,0.,.254,1.482,.46,.461)
        for j in range(3):
            g.block(97,ORCHID if v%2 else DENIM,(j-1)*.475,-.008,.513,.451,.441,.101)
            g.block(-112,tone(timber,.61),(j-1)*.475,-.242,.262,.432,.026,.247)
            g.block(-91,BRASS,(j-1)*.475,-.257,.352,.155,.045,.022)
            g.block(-90,BRASS,(j-1)*.453,.054,1.731,.063,.146,.09)
        g.block(-112,timber,0.,.159,1.664,1.341,.131,.279)
        g.block(-96,tone(ASH,.784),-.479,-.036,.666,.391,.259,.211)
        g.block(-96,PAPER,-.479,-.036,.775,.134,.112,.013)
    return g

def wardrobe(p,coast,v,x,y,a):
    p.model(('livedin',coast,v%3),lambda:traveller(coast,v%3),x,y,0,a,13,dry=True)

def corner(p,w,d,k,focus,coast,luxe):
    # Use the long axis where possible. Side walls have a separate
    # approach zone from the back corridor, regardless of furniture angle.
    v=k%5
    left=-w*.5+.684
    right=w*.5-.684
    mode=(k*19+int(round(w*53))+v)%6
    c=1 if k%2 else -1
    if d<5.21 or w<5.23:mode=2 if focus=='bookcase' else 0
    if focus=='bookcase' and mode in (0,3):mode=2
    if mode==0:
        lounge(p,w,d,k,focus)
        if d>6.45:wardrobe(p,coast,k,left+.01,1.51,pi*.5)
    elif mode==1:
        # The media cabinet is placed against a long side, with a bay of
        # two armchairs behind the sofa looking out through the windows.
        y=min(d*.47,3.678)
        p0=p.shift(-w*.5+.056,y,0.,-pi*.5)
        lounge(p0,2.*y-.366,w-.112,k,focus,True)
        if d>6.82:
            for s in (-1.,1.):make(p,'club',s*1.11,d-.973,-s*.43,var=v)
            detail(p,'tea',0.,d-1.552,pi*.5,v,size=(.58,.76,1.))
    elif mode==2:
        for s in (-1.,1.):
            make(p,'bookcase',s*(w*.5-.537),d-1.531,-s*pi*.5,var=v)
            if d>6.28:make(p,'case',s*(w*.5-.62),d-3.631,-s*pi*.5,var=v+1)
        pieces(p,[('club',-.851,d-1.705,.23,k+1),('club',.851,d-1.787,-.39,k),
                  ('.tea',0,d-3.14,0,k),('.rug',0,d-2.512,0,k)])
        if d>6.86:make(p,'bench',0.,1.391,pi,var=v)
    elif mode==3:
        dining(p,-w*.099,d-2.551,seat='dine',people=4,var=v)
        make(p,'bookcase',right,d-1.716,-pi*.5,var=v)
        make(p,'shelf',left,d-1.263,pi*.5,var=(v+3)%5)
        if d>5.95:
            make(p,'settee',.39,1.22,pi,var=v)
            detail(p,'tea',0.,2.28,.11,v)
    elif mode==4:
        p.model(('upright',v),lambda:upright(v),right,d-1.762,0,-pi*.5,13,dry=True)
        make(p,'bench',right-1.062,d-1.862,pi*.5,var=v)
        make(p,'sofa',left+.242,d-2.386,pi*.5,var=v)
        make(p,'shelf',left,1.159,pi*.5,var=v)
        detail(p,'rug',0,d-2.472,.322,v,size=(.857,.857,1.))
        if d>6.67:make(p,'club',right-.814,1.896,-pi*.763,var=v+1)
    else:
        # Two sofas at right angles around a stepped central coffee table.
        pieces(p,[('sofa',-.311,d-.873,0,k),('settee',c*(w*.5-.827),d-2.651,-c,k+1),
                  ('.rug',.025,d-2.429,0,k),('.tea',.019,d-2.268,0,k)])
        if d>5.53:pieces(p,[('.hearth' if coast=='N' else '.screen',-.28,1.013,2,k)])
        make(p,'palm' if coast=='S' else 'planter',-c*(w*.5-.832),d-1.933,var=v)
    if mode:light(p,.238,d-2.686,3.072,'pendant' if luxe or mode==3 else 'lamp')
    if w>6.7 and d>7.59:
        p.model(('floorlamp',v%2),lambda:lampstand(v%2),-c*(w*.5-1.13),d-4.835,0.,pi*.5,13,dry=True)
    if d>=9.23 and mode in (0,1,4,5):
        # Reading nook or card room fills deep plans.
        s=-1 if mode in (1,4) else 1
        if mode in (0,5):make(p,'archive',s*(w*.5-.697),2.55,-pi*.5*s,var=v)
        if mode==4:make(p,'desk',left+.029,d-5.478,pi*.5,var=3)
    return mode


def hearthside(p,w,d,seed,coast,rich):
    v=seed%5
    mode=(seed//2+int(d*8))%4
    if w<5.85 or d<6.31:mode=0
    if mode==0:
        galley(p,w,d,seed)
        if d>7.58:
            wardrobe(p,coast,seed,-w*.5+.47,1.747,pi*.5)
            make(p,'store',w*.5-.527,1.362,-pi*.5,var=v)
        return
    if mode==1:
        # Two adjacent walls of cabinetry, with a free-standing return.
        galley(p,w,d,seed,False)
        for i in range(2):make(p,'kitchen',-w*.5+.542,d-2.245-1.663*i,pi*.5,var=(v+2*i)%5)
        dining(p,.641,d-3.73,pi*.5,'dine',v,4)
        if d>8.32:pieces(p,[('case',w*.5-.614,1.381,-1,v),('basket',-w*.5+.796,1.481,0,v)])
    elif mode==2:
        # A breakfast bar separates the stove and dining booth.
        galley(p,w,d,seed,False)
        for s in (-1.,1.):
            detail(p,'breakfast',s*.604,d-2.629,v=(v+int(s>0))%5)
            make(p,'stool',s*.618,d-3.382,pi,var=v)
        if d>7.424:
            # The first metre at the centre is the doorway into this
            # room. Set the booth against the window and let both ends
            # open towards the aisle and the breakfast bar.
            center=w*.5-1.371
            for side in (-1.,1.):
                make(p,'bench',center+side*.893,1.813,side*pi*.5,var=v)
            make(p,'meal',center,1.813,pi*.5,var=v)
    else:
        length=min(6.2,d-.47)
        q=p.shift(w*.5-.081,d-length*.5-.176,0.,pi*.5)
        galley(q,length,w-.154,seed,False)
        dining(p,.41,d-2.231,.05,'bent',v,4)
        if d>7.153:pieces(p,[('club',.557,1.793,2,v),('shelf',w*.5-.58,1.564,-1,v)])
    light(p,.317,d-3.18,3.04,'pendant' if rich else 'lamp')

def workroom(p,w,d,k,role,coast):
    v=k%5
    if w<5.84 or d<5.73:
        deskwork(p,w,d,k,role)
        return
    if k%3==0:
        # Allow the full width of the entry recess before turning the
        # layout. The short cabinet at the left of the drafting table
        # would otherwise end up on the doorway centre line.
        setback=1.559
        deskwork(p.shift(w*.5,(d+setback)*.5,0,pi*.5),d-setback,w,k,role)
        if w>7.323:
            q=p.shift(.711,d-1.372)
            pieces(q,[('bench',0.,0.,0,v),('flowers',1.624,-.182,0,v)])
    elif k%3==1:
        # A pair of opposed tables with a shared supplies wall.
        for s in (-1.,1.):
            make(p,role,s*.329,d*.582+s*.495,0 if s<0 else pi,var=(v+int(s>0))%5)
            make(p,'chair',s*.374,d*.582+s*1.578,pi if s<0 else 0,var=v)
            make(p,'supply' if role=='repair' else 'bookcase',s*(w*.5-.582),d-1.891,-s*pi*.5,var=v)
        light(p,.062,d*.582,3.05,'tube')
        wardrobe(p,coast,k,w*.5-.497,1.239,-pi*.5)
    else:
        deskwork(p,w,d,k,role,corner=d<=7.04)
        if d>7.04:
            pieces(p,[('repair' if role=='repair' else 'drawing',.181,d*.433,0,v),('stool',.231,d*.433-.936,2,v)])
            wardrobe(p,coast,k,-w*.5+.544,d*.54,pi*.5)
    if d>8.44:light(p,.118,2.199,3.052,'lamp')

def livingfloor(shell,level,node,w,d,seed):
    coast=DIST[node.key].coast
    if d>6.14:
        floorstyle=(seed+shell.code+level*5)%6
        run=(shell.code*3+seed+level)%7
        if run<3:
            node.model(('runner',floorstyle),lambda:runner(floorstyle),0.,d*.518,0.,0.,13,
                       size=(1.32 if level else 1.671,d-2.355,1.),dry=True)
        elif run<6:
            node.model(('runner',floorstyle),lambda:runner(floorstyle),0.,1.372 if not level else d-.93,.0,pi*.5,13,
                       size=(1.031,1.876,1.),dry=True)
    for side in (-1,1):
        # A stair lobby can carry a bench or trade goods in the thickness
        # of the rear wall. Keep more than two metres clear along the run.
        if level and (level+int(side))%2==1 and d>7.81:
            make(node,'planter',side*1.281,.931,var=seed%5)

