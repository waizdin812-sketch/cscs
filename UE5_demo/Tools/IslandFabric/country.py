"""Domestic service equipment, upstairs living rooms, rural trades and public interiors."""
from public_rooms import *
from suites import passenger
from fitout import install,attach
import homelife
import community

def stove(r):
    g,d=r.fixed,r.close
    # Small iron stove over a refractory pad. Socketed flue returns into the masonry.
    g.box(38,stone,(0,0,.033),(.92,.889,.063))
    for x in (-.292,.292):
        for y in (-.195,.195):g.box(20,iron,(x,y,.149),(.091,.086,.206))
    g.box(20,iron,(0,.013,.453),(.719,.588,.453))
    g.box(9,zinc,(0,-.312,.442),(.481,.059,.318))
    d.box(26,Ink,(0,-.346,.46),(.383,.02,.236))
    d.box(9,iron,(-.137,-.382,.491),(.067,.081,.032))
    g.box(20,iron,(0,0,.706),(.781,.646,.067))
    lathe(g,9,zinc,(.18,.178,.733),[(.103,0),(.106,.065),(.079,.074),(.079,1.244),(.086,1.287)],10)
    d.beam(9,zinc,(.18,.178,1.951),(.18,.496,1.951),.16,.16,(1,0,0))
    lathe(g,22,Teal,(-.158,-.061,.74),[(.132,0),(.146,.118),(.136,.152),(.139,.184),(.052,.199),(.043,.226),(0,.226)],13)
    for s in (-1,1):d.box(20,iron,(-.158+s*.158,-.06,.861),(.103,.061,.026))

def domestic_room(plan):
    r=Room()
    g,d=r.fixed,r.close
    # Draw the house with the door to the right, then mirror the entire arrangement.
    # Keep the occupied side of the old screen and the 172 cm front opening intact.
    blind(r.at(3.718,0,-pi*.5,z=.862),2.322,1.773,Canvas)
    blind(r.at(-3.714,0,pi*.5,z=.893),2.278,1.806,Bone)
    handcut=plan in (0,3,5)
    homelife.bedside(r,plan)
    homelife.dining_set(r,plan)
    homelife.service(r)
    community.prepare(r)
    if handcut:
        cupboard(r.at(-3.619,2.951),.404,.463,.52,1,Ash,True)
        tasklight(d,-3.64,2.909,.536)
    else:
        cupboard(r.at(-1.056,3.274),.815,.453,.574,2,Oak)
        tasklight(d,-.914,3.246,.586)
        book(d,-1.215,3.146,.588,Night,.205,.177,.029)
    # The wash-basin and writing desk share a water-resistant work surface.
    if plan%2==0:
        g.box(38,Paper,(2.327,3.78,1.239),(1.531,.055,.371))
        mug(d,1.501,3.244,1.056,Teal)
    else:
        mug(d,2.036,3.26,1.056,Clay)
        tasklight(d,.748,3.306,1.057)
    for j in range(2):d.box(9,zinc,(.603+2.358*j,3.681,1.869),(.051,.194,.994))
    if plan in (0,2,4,6):
        # A stove, its worktop and the short return flue use the solid wall beyond the window.
        stove(r.at(3.352,-2.286,-pi*.5))
        cupboard(r.at(3.467,-3.189,-pi*.5),.778,.566,.907,1,Ash)
        lathe(d,22,Bone,(3.4,-3.328,.917),[(.089,0),(.126,.138),(.092,.212),(.082,.254),(.031,.257),(0,.269)],10)
    else:
        cupboard(r.at(3.526,-2.661,-pi*.5),1.753,.507,1.051,3,Ash)
        # Electric rice cooker, timber board, tin lid and steam valve.
        lathe(g,22,Paper,(3.486,-2.943,1.062),[(.172,0),(.198,.024),(.207,.194),(.196,.238),(.152,.251),(.074,.267),(0,.267)],12)
        d.box(26,Ink,(3.29,-2.955,1.18),(.051,.179,.126))
        d.box(20,iron,(3.461,-2.967,1.336),(.053,.162,.028))
        d.box(6,Oak,(3.454,-2.221,1.082),(.366,.521,.037))
        mug(d,3.415,-1.962,1.065,Teal)
    if plan in (1,2,6,7):
        cupboard(r.at(-3.219,-3.442,pi),1.034,.486,.758,2,Oak)
        lathe(d,22,Teal,(-3.375,-3.54,.771),[(.077,0),(.101,.185),(.053,.331),(.063,.387),(.038,.391),(.047,.319)],11)
    else:
        # Place the seat inside the screen, clear of the wall return.
        table(r.at(-2.91,-3.422,pi),1.264,.477,.476,Oak)
        homelife.last(r.at(-3.095,-3.039,.157),Night)
    return r

def upstairs(plan):
    r=Room()
    g,d=r.fixed,r.close
    homelife.mezzanine(r,plan)
    # A privacy return separates the bed from the table while leaving a 1.6 m approach.
    g.box(3,Bone,(-2.367,2.486,1.406),(.121,2.688,2.803))
    g.box(4,Oak,(-2.359,1.119,1.409),(.156,.137,2.82))
    # Bedside shelf and reading lamp attach to the partition.
    g.box(6,Ash,(-2.564,2.857,.694),(.316,.501,.051))
    d.box(9,zinc,(-2.481,2.894,.562),(.067,.071,.211))
    tasklight(d,-2.581,2.894,.721)
    # Fitted storage behind the dining bench.
    for i in range(2):
        g.box(6,Ash,(-.643,3.583,1.472+i*.412),(2.793,.377,.047))
        for s in [-1,1]:d.box(9,zinc,(-.643+s*.968,3.683,1.367+i*.412),(.044,.155,.198))
    shelf_books(r.at(0.,3.583,0.).close,-1.09,1.037,1.498,plan+3)
    lathe(d,22,Clay,(.12,3.543,1.501),[(.114,0),(.124,.183),(.082,.251),(.074,.279),(0,.283)],12)
    fixture(d,-.575,1.748,2.816,2.188,.219,Felt)
    mug(d,-.276,1.829,.729)
    book(d,-.893,1.667,.728,Night)
    blind(r.at(-3.405,-2.315,pi,z=.468),1.887,1.927,Paper)
    blind(r.at(3.405,-2.322,pi,z=.477),1.78,1.89,Canvas)
    if plan==1:
        kitchen(r.at(-4.375,-.641,pi*.5),Teal)
    elif plan==2:
        table(r.at(-4.191,-.776,pi*.5),1.932,.836,.76,Ash,True)
        tasklight(d,-4.236,-1.511,.774)
        screen(r.at(-4.286,-.768,pi*.5),.766,5)
        spun_chair(r.at(-3.379,-.821,pi*.5),Felt)
    else:
        sofa(r.at(-4.112,-.777,pi*.5),Clay,2.239)
        table(r.at(-2.817,-.683,pi*.5),1.21,.568,.412,Oak)
        mug(d,-2.794,-.421,.414)
        book(d,-2.823,-.983,.414,Teal)
    cupboard(r.at(2.724,-1.105,-pi/2),1.846,.476,2.303,3,Ash)
    # The upper slab is cut around the stair and balcony. Planks terminate at the jambs.
    g.planks((.91,.806,.678),-4.732,3.089,-2.421,3.792,.006,0.,1.408)
    return r

def trade_room(style,trade):
    """Street front, with the left service aisle separate from the dwelling stairs."""
    r=Room()
    g,b=r.fixed,r.close
    if style=='farm':
        # Barrels are retained to the right and stacked crates to the left.
        community.register(r,community.BENCH)
        workbench(r.at(-3.535,-1.989,pi/2))
        shelf(r.at(3.837,1.63,-pi/2),2.267,2.14,'store')
        for i in range(3):
            x=1.32+i*.598
            b.beam(4,Ash,(x,3.376,1.053),(x,3.592,2.69),.042,.044,(1,0,0))
            if i==0:
                b.box(20,zinc,(x,3.624,2.718),(.36,.067,.273))
            else:
                b.box(20,zinc,(x,3.624,2.724),(.337,.068,.042))
                for j in range(4):
                    b.box(20,zinc,(x-.135+j*.089,3.6,2.821),(.016,.015,.226))
        return r
    # Point of sale at the free end of the counter; separate reader and cable.
    from goods import goods
    from shopfront import shop_window
    community.register(r,community.TILL)
    goods(r,trade)
    shop_window(r,trade)
    if trade!=2:
        screen(r.at(.908,.769,pi),1.046,trade)
        b.box(26,Ink,(.546,.518,1.12),(.156,.186,.147))
        b.box(20,Steel,(.546,.512,1.2),(.121,.117,.016))
    if style=='shop':
        if trade==4:
            shelf(r.at(-4.424,-1.73,pi/2),2.57,1.707,'store')
            # Low bakery display with a glass front, two inclined trays and rear hatch.
            for k in (-1,1):
                g.box(20,Steel,(-1.52+k*1.718,.444,1.364),(.057,.059,.632))
            g.box(20,Steel,(-1.52,.731,1.678),(3.501,.664,.061))
            b.box(12,Light,(-1.52,.594,1.635),(3.417,.104,.026))
            g.face(18,Glass,[(-3.209,.41,1.046),(.168,.41,1.046),(.168,.414,1.674),(-3.209,.414,1.674)],normal=(0,-1,0))
        elif trade==5:
            shelf(r.at(-4.396,-1.36,pi/2),3.125,2.24,'store')
            shelf(r.at(1.68,3.368),1.531,2.23,'store')
        elif trade==6:
            table(r.at(-3.578,-1.676,pi*.5),1.663,.846,.774,Oak)
            for a in [-1,1]:
                chair(r.at(-3.573,-1.675+.999*a,pi if a==1 else 0),Oak,Teal)
                mug(b,-3.513,-1.676+a*.487,.777,Teal)
            lathe(b,22,Clay,(-3.674,-1.694,.776),[(.061,0),(.116,.125),(.073,.187),(.089,.202),(0,.246)])
            shelf(r.at(1.684,3.387),1.428,2.13,'tea')
        elif trade==7:
            workbench(r.at(-4.085,-1.571,pi/2))
            # Vice and labelled service drawers are inside the usable return of the bench.
            cupboard(r.at(1.789,3.453),1.494,.612,.856,2,Teal,True)
    elif trade==3:
        workbench(r.at(4.239,-.184,-pi/2))
        for s in [-1,1]:g.box(9,iron,(-4.819,1.56*s,1.325),(.103,.077,2.64))
        for k in range(3):
            g.box(4,Oak,(-4.518,.027,.23+1.141*k),(.729,3.364,.092))
            for i in range(3):b.box(6,Ash,(-4.479,.13,.319+1.141*k+i*.117),(.47,3.154,.106))
    elif trade==2:
        passenger(r.at(4.036,-.557,-pi*.5),False)
        passenger(r.at(-4.536,-.661,pi*.5),False)
        # Self-service ticket machine with a recessed display and ticket tray.
        cupboard(r.at(2.111,-3.415,pi),.688,.594,.896,1,Teal,True)
        g.box(20,Felt,(2.111,-3.509,1.285),(.684,.372,.798))
        screen_insert(r.at(2.111,-3.301,pi),1.384,.567,.333,0)
        g.box(26,Ink,(2.111,-3.246,1.054),(.343,.111,.068))
    elif trade==1:
        cupboard(r.at(4.491,-.386,-pi*.5),2.117,.814,.851,3,Sea,opening=(-.374,-.034,.597,.421))
        sink(r.at(4.496,-.012,-pi*.5,z=.857))
        g.box(38,Paper,(4.939,-.121,1.257),(.062,2.57,.779))
        shelf(r.at(-4.701,.041,pi*.5),2.81,1.766,'store')
    else:
        shelf(r.at(4.769,.086,-pi*.5),3.461,2.054,'store')
        for j in range(2):
            x=-4.543
            y=-1.691+1.471*j
            for i in range(3):
                g.box(6,Ash,(x,y,.188+i*.4),(.77,1.146,.387))
                b.box(4,Oak,(x+.406,y,.258+i*.4),(.054,1.131,.094))
                b.box(22,Paper,(x+.44,y-.219,.251+i*.4),(.013,.331,.084))
    return r

def furnish(p,pose,style,hand,trade,plan):
    def put(key,family,make,flip=1,dz=0):
        q=pose.copy()
        q[7]+=dz
        q[[0,8]]*=flip
        install(p,key,make)
        attach(p,key,family,q)
    if style=='home':
        put(('cottage',plan),'country_home',lambda:domestic_room(plan),hand)
    elif style=='farm':
        put(('shed',0),'farm_tools',lambda:trade_room(style,trade),hand)
    else:
        put(('trade',trade),'trade_'+str(trade),lambda:trade_room(style,trade))
        if style=='shop':
            put(('mezzanine',plan),'upstairs',lambda:upstairs(plan),dz=3.495)
