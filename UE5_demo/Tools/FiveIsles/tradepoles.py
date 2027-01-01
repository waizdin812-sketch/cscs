"""Street-facing trade symbols for the longer approaches.

Products are cut or forged in relief. A driver sees one silhouette much
earlier than the small text faces at the yard itself. Colour and supports
belong to the coast, the emblem always belongs to a staffed address.
"""
from math import pi,sin,cos
import numpy as np
from forms import (Shape,srgb,tone,BRASS,BRONZE,CREAM,MIST,NUT,ASH,CEDAR,DARK,
                   PAPER,WHITE,TEAL,PLUM,LAMP,COPPER)
from parks import STONE,SCORIA,PINE,CHAR,PORCELAIN

EMBLEMS={
    'brew':'coffee tea','roll':'bake','bowl':'noodle soup meal grill',
    'lemon':'fresh preserve','fish':'fish smoke tackle','bottle':'dairy',
    'basket':'supplies provision basket','wheel':'repair tyre salvage tool',
    'sprig':'floral seed','page':'book','vinyl':'record','pigment':'design',
    'spool':'sew sail','letter':'post','cross':'pharma medical',
    'kite':'toy','lens':'camera','summit':'climb','anchor':'oars dive',
    'shell':'pearl','urn':'kiln'
}
TRADE={k:t for t,words in EMBLEMS.items() for k in words.split()}
MOSS=srgb('346b4c')
NAVY=srgb('243e57')
RED=srgb('a04231')
GOLD=srgb('efb23d')
LEAF=srgb('87af5a')
ROSE=srgb('db6351')
LAGOON=srgb('509999')
BISCUIT=srgb('ebba73')
ECRU=srgb('f0dcba')
HONEY=srgb('d88333')
PALE=srgb('dcebf1')
FLAX=srgb('9e7a54')
COATS={'N':(PINE,RED,NAVY),'W':(MOSS,PLUM,SCORIA),'E':(PLUM,TEAL,NAVY),'S':(TEAL,RED,NAVY)}

def motif(key):
    a=Shape()
    def disk(x,z,r,c=ECRU,y=-.026):
        a.pole(-92,c,(x,y+.017,z),(x,y-.034,z),r,n=23)
    def bar(points,c=ECRU,d=.066,y=-.074):
        for (x,z),(u,v) in zip(points,points[1:]):
            a.pole(-92,c,(x,y,z),(u,y,v),d*.5,n=7)
    def ring(x,z,r,c=ECRU,w=.067,left=.0,right=pi*2,y=-.074):
        bar([(x+r*cos(t),z+r*sin(t)) for t in np.linspace(left,right,21)],c,w,y)
    def area(points,c=ECRU,y=-.041):
        # Edge-on sheet of enamel, backed by a second relief on the other face.
        a.face(-92,c,[(x,y,z) for x,z in points],normal=(0.,-1.,0.))
    if key=='brew':
        area([(-.513,.094),(.244,.094),(.179,-.32),(.081,-.411),(-.334,-.411),(-.442,-.32)])
        ring(.281,-.089,.18,GOLD,.094,-1.68,1.828)
        bar([(-.502,-.504),(.433,-.504)],GOLD,.093)
        for x in (-.321,-.108,.105):
            bar([(x-.054*sin(t*5.73),.201+t*.413) for t in np.linspace(.0,1.,9)],PALE,.055)
    elif key=='roll':
        disk(-.324,-.043,.264,BISCUIT)
        disk(.324,-.043,.264,BISCUIT)
        a.block(-92,BISCUIT,.0,-.033,-.043,.649,.056,.529)
        for i in (-1,0,1):
            bar([(-.093+i*.274,.105),(.058+i*.274,-.138)],RED,.079,-.081)
        bar([(-.481,-.431),(.481,-.431)],GOLD,.076)
    elif key=='bowl':
        area([(-.586,.0),(.56,.0),(.319,-.396),(-.344,-.396)])
        bar([(-.64,.02),(.594,.02)],ROSE,.104)
        bar([(-.256,-.461),(.223,-.461)],GOLD,.083)
        for i in (-1,1):
            bar([(.076+i*.08,.012),(.427+i*.067,.56)],GOLD,.059)
            bar([(-.311+i*.087-.046*sin(t),.127+t*.063) for t in np.linspace(.0,6.13,11)],PALE,.057)
    elif key in ('lemon','sprig'):
        if key=='lemon':
            disk(.0,-.149,.417,GOLD)
            ring(.0,-.149,.32,ECRU,.036)
            for t in np.arange(7)*pi*2/7:bar([(.0,-.149),(.292*cos(t),-.149+.292*sin(t))],ECRU,.032)
        else:bar([(.0,-.534),(.0,.337)],PALE,.082)
        for i in (-1,1):
            for z in ((.31,-.108) if key=='sprig' else (.31,)):
                area([(.0,z),(.153*i,z+.214),(.493*i,z+.232),(.364*i,z+.034)],
                     LEAF if i>0 else BISCUIT)
    elif key=='fish':
        area([(-.348,.0),(-.127,.267),(.214,.277),(.582,.0),(.262,-.257),(-.139,-.223)])
        area([(-.639,.274),(-.31,.0),(-.639,-.262)],GOLD)
        disk(.287,.053,.051,TEAL,-.088)
        bar([(-.526,-.437),(-.263,-.368),(.0,-.437),(.268,-.368),(.524,-.437)],LAGOON,.072)
        area([(.13,.26),(-.206,.473),(-.122,.24)],GOLD)
    elif key in ('bottle','urn'):
        if key=='urn':
            outline=[(-.247,-.51),(-.416,-.148),(-.312,.194),(-.123,.318),(-.21,.527)]
        else:outline=[(-.278,-.556),(-.271,.084),(-.134,.268),(-.132,.526)]
        for side in (-1,1):
            for (x,z),(u,v) in zip(outline,outline[1:]):
                area([(.0,z),(side*x,z),(side*u,v),(.0,v)],ECRU if key=='bottle' else BISCUIT)
        a.block(-92,ROSE,.0,-.06,.529,.433,.038,.116)
        a.block(-92,LAGOON,.0,-.06,-.143,.573,.042,.171)
    elif key=='basket':
        area([(-.524,.061),(.524,.061),(.357,-.474),(-.357,-.474)],GOLD)
        for s in (-1.,1.):bar([(.081*s,.473),(.418*s,-.006)],ECRU,.086)
        for i in (-1,0,1):
            bar([(i*.221,-.018),(i*.169,-.361)],NAVY,.055)
        a.block(-91,BISCUIT,.0,-.087,.067,1.196,.068,.087)
    elif key in ('wheel','vinyl','lens'):
        if key=='lens':
            a.block(-91,ECRU,.0,-.067,-.063,1.112,.073,.735)
            a.block(-91,ECRU,.0,-.05,.312,.426,.073,.207)
            disk(.0,-.059,.327,NAVY,-.141)
            ring(.0,-.061,.204,GOLD,.073,y=-.195)
            disk(.376,.161,.052,ROSE,-.152)
        else:
            ring(.0,.0,.473,GOLD,.102)
            if key=='wheel':
                for i in range(6):
                    t=i*pi/3
                    bar([(.0,.0),(.434*cos(t),.434*sin(t))],ECRU,.068)
                disk(.0,.0,.129,RED,-.128)
            else:
                ring(.0,.0,.359,ECRU,.032)
                ring(.0,.0,.277,BISCUIT,.024)
                disk(.0,.0,.192,ROSE)
                disk(.0,.0,.059,WHITE,-.102)
    elif key=='page':
        for i in (-1.,1.):
            area([(.026*i,.256),(.207*i,.387),(.514*i,.402),(.514*i,-.282),(.209*i,-.302),(.026*i,-.398)])
            for j in range(3):
                bar([(.134*i,.164-j*.132),(.398*i,.227-j*.132)],NAVY,.031)
    elif key=='pigment':
        disk(-.095,.016,.462,FAWN_GLAZE)
        for i,c in enumerate((BLUE_INK,RED,GOLD,MOSS)):
            t=1.071+.927*i
            disk(-.095+.296*cos(t),.016+.296*sin(t),.084,c,-.104)
        bar([(.106,-.451),(.511,.342)],HONEY,.09,-.091)
        area([(.413,.322),(.515,.292),(.574,.582)],CREAM,-.102)
    elif key=='spool':
        a.block(-92,ROSE,.0,-.054,.0,.569,.047,.739)
        for s in (-1,1):a.block(-92,FAWN_GLAZE,.0,-.057,s*.427,.806,.064,.127)
        for j in range(5):bar([(-.303,-.341+j*.128),(.283,-.239+j*.128)],GOLD,.051,-.11)
    elif key=='letter':
        a.block(-92,ECRU,.0,-.038,.0,1.105,.042,.769)
        bar([(-.564,.366),(.0,-.142),(.564,.366)],RED,.091)
        disk(.0,-.128,.101,GOLD,-.113)
    elif key=='cross':
        for w,h in ((.39,1.08),(1.08,.39)):a.block(-92,LEAF,.0,-.043,.0,w,.042,h)
        bar([(-.47,.016),(-.176,.016),(-.052,.244),(.043,-.235),(.133,.016),(.47,.016)],WHITE,.071,-.107)
    elif key=='kite':
        area([(.0,.594),(.391,.246),(.0,-.281),(-.391,.246)],GOLD)
        area([(.0,.594),(.391,.246),(.0,.246)],ROSE,-.065)
        area([(.0,-.281),(-.391,.246),(.0,.246)],LAGOON,-.065)
        bar([(.0,-.261),(-.13,-.411),(-.286,-.375),(-.423,-.53)],PALE,.037)
    elif key=='summit':
        area([(-.605,-.347),(-.076,.481),(.432,-.347)],ECRU)
        area([(.0,-.347),(.303,.216),(.611,-.347)],LAGOON,-.06)
        disk(.337,.388,.11,GOLD)
    elif key=='anchor':
        ring(.0,.402,.118,GOLD,.074)
        bar([(.0,.334),(.0,-.464)],ECRU,.098)
        bar([(-.31,.193),(.306,.193)],ECRU,.081)
        ring(.0,.017,.474,ECRU,.098,pi+.116,2*pi-.116)
        for j in (-1,1):area([(.605*j,-.142),(.481*j,.113),(.31*j,-.142)],GOLD)
    elif key=='shell':
        for j in range(7):
            t=.788+.264*j
            bar([(.0,-.362),(.655*cos(t),-.294+.655*sin(t))],BISCUIT,.13)
        disk(.0,-.278,.183,PALE,-.143)
    else:raise ValueError(key)
    return a

FAWN_GLAZE=srgb('f6dbaa')
BLUE_INK=srgb('426582')


def upright(coast,version):
    a=Shape()
    c=COATS[coast][version%3]
    inland=coast in ('W','N')
    yard=87 if inland else 91
    support=(NUT,ASH,CEDAR)[version%3] if inland else (BRONZE,CHAR,DARK)[version%3]
    height=(3.868,3.188,3.557)[version]
    def post(x,y,z,w,d,h):
        a.block(yard,support,x,y,z,w,d,h)
    if version==0:
        a.block(81,STONE,1.038,.0,.04,.544,.598,1.23)
        post(1.038,.0,2.816,.197,.19,4.691)
        for z in (.654,1.516,4.654):a.block(-90,BRASS,1.038,.0,z,.259,.228,.088)
        a.strut(yard,support,(1.038,.0,height-.172),(.422,.0,height+1.104),.131)
        post(.264,.0,height+1.043,2.521,.219,.146)
        for x in (-.467,.467):
            a.strut(91,CHAR,(x,.0,height+.412),(x,.0,height+.989),.046)
        a.block(91,c,.0,.0,height,1.697,.183,1.433)
        a.block(-91,CHAR,.0,.0,height,1.589,.227,1.306)
        a.block(-91,c,.0,.0,height,1.524,.249,1.237)
        for side in (-1.,1.):
            for x in (-.734,.734):
                for z in (-.584,.584):
                    a.pole(-90,BRASS,(x,side*.12,height+z),(x,side*.151,height+z),.033,n=8)
                a.strut(91,CHAR,(x,.0,height+.963),(x,side*.387,height+.806),.055)
            a.block(-110,LAMP,.0,side*.364,height+.787,1.536,.096,.069)
    elif version==1:
        for side in (-1.,1.):
            x=.614*side
            a.block(81,STONE,x,.0,.017,.361,.388,1.015)
            post(x,.0,1.903,.146,.169,3.291)
            if side>0:post(.0,.0,height+.417,1.729,.147,.176)
            a.block(91,c,x,.0,1.843,.17,.184,.242)
        a.pole(91,support,(.0,-.11,height),(.0,.11,height),.889,n=12)
        a.pole(-91,BRASS,(.0,-.125,height),(.0,.125,height),.811,n=12)
        a.pole(-92,c,(.0,-.149,height),(.0,.149,height),.763,n=12)
        for side in (-1,1):
            for x in (-.441,.441):
                a.strut(91,CHAR,(x,.0,height+.696),(x,.395*side,height+.988),.051)
            a.block(-110,LAMP,.0,.377*side,height+.963,1.034,.101,.061)
            a.block(91,CHAR,.0,.377*side,height+1.018,1.181,.131,.063)
    else:
        a.drum(81,STONE,.0,.0,-.639,.498,1.241,8,.377)
        a.drum(91,support,.0,.0,.503,.177,2.953,11,.141)
        for z in (.664,1.798,2.431):a.drum(-90,BRASS,.0,.0,z,.198,.094,11)
        a.pole(91,support,(.0,-.18,height),(.0,.18,height),.967,n=25)
        a.pole(-123,LAMP,(.0,-.197,height),(.0,.197,height),.895,n=25)
        a.pole(-92,c,(.0,-.219,height),(.0,.219,height),.824,n=25)
        for side in (-1.,1.):
            a.strut(-91,DARK,(.0,.0,height+.864),(.0,side*.561,height+1.202),.069)
            a.block(-91,support,.0,side*.563,height+1.185,1.145,.203,.127)
            a.block(-110,LAMP,.0,side*.563,height+1.108,.987,.183,.052)
    return a

def place(edge):
    court=edge.yard
    options=[unit for unit in court.doors if unit.sign and unit.job in TRADE]
    if not options or court.lot.elevated:return None
    # Look ahead and behind, off the shared sight triangle at a junction.
    # Reject the inside bank on curves tighter than a 65 m radius.
    from random import Random
    rng=Random(court.seed+13755)
    if rng.random()>.742:return None
    link=edge.old.links[court.lot.link]
    s=court.lot.chain
    if s<29. or s>link.run-29.:return None
    axis=link.cross(s)
    turn=link.at(s+19.)[:2]+link.at(s-19.)[:2]-2.*link.at(s)[:2]
    if float(turn@axis)*court.lot.side>5.5:return None
    shop=rng.choice(options)
    ver=rng.choice({'N':(0,1,0),'W':(0,1,1),'S':(1,2,0),'E':(2,2,1)}[edge.c])
    key=TRADE[shop.job]
    a=rng.choice((-1,1))
    if edge.d<7.81:return None
    p=edge.plot
    for sign,run in ((a,3.876),(-a,4.017),(a,5.197),(-a,5.585)):
        for away in (1.579,3.775,5.979):
            x=sign*(edge.inset+away)
            y=-edge.d+run
            if y>-2.484:continue
            if any(abs(x-u)<w+.843 and abs(y-v)<d+1.355 for u,v,w,d in edge.boxes):continue
            z=edge.sample(x,y,1.138)
            if z is None:continue
            rel=z+court.lot.doorbase-court.lot.z
            if not -1.973<rel<1.186:continue
            # The lateral foundation of the timber yard sign is outboard.
            # In the other variants, test both sockets of the iron arch.
            valid=True
            for t in ((1.043,) if ver==0 else (-.617,.617) if ver==1 else (.0,)):
                for j in (-.273,.273):
                    g=edge.sample(x+j,y+t)
                    if g is None or abs(g-z)>.367:valid=False
            if not valid:continue
            yaw=pi*.5
            pole=p.shift(x,y,z,yaw)
            pole.model(('trade.pole',edge.c,ver),lambda:upright(edge.c,ver),k=10)
            height=(3.868,3.188,3.557)[ver]
            dist=(.142,.168,.241)[ver]
            for side in (-1.,1.):
                pole.model(('trade.icon',key),lambda:motif(key),.0,dist*side,height,pi if side>0 else .0,10)
            edge.boxes.append((x,y,1.197,1.986))
            edge.record['trade.'+key]+=1
            p.parcel(x,y,2.426,3.317,4)
            for j in (-1,1):
                offset=25.*j
                pos=link.at(s+offset)
                vector=p.at(x,y,z+height)-pos
                facing=np.degrees(np.arctan2(vector[1],vector[0]))
                name='icon'+str(shop.key)+('in' if j>0 else 'back')
                p.plans.stamp(name,pos+[.0,.0,.117],facing,2.18,hour=14.363 if j>0 else 18.94)
            pole.shot('tile'+str(shop.key),-2.396,-7.072,.0,72.,12.283,hour=12.685)
            return shop
    return None

