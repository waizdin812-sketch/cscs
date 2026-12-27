"""Furniture specific to the coast. Every set is mounted once, in the room's
coordinate frame, so mirroring a porch also moves the inside of its front door.
"""
from fittings import *
from ergonomics import shell,tube,Graphite,Denim,Alloy,Black
from cabinetry import stile

def long_seat(r,length,paint=Oak):
    # The shaped ends are one continuous bent laminated frame.
    g,b=r.fixed,r.close
    for sign in (-1,1):
        x=sign*length*.4
        stile(g,paint,(x,-.243,.003),(x,-.14,.408),(.048,.057),(.067,.069))
        g.rail(4,paint,[(x,.223,.002),(x,.158,.29),(x,.164,.461),(x,.221,.71),(x,.254,.903)],
               [(-.031,-.029),(.031,-.029),(.031,.029),(-.031,.029),(-.031,-.029)],(1,0,0))
        g.box(4,cedar,(x,0,.383),(.068,.497,.072))
    g.box(4,cedar,(0,-.041,.346),(length*.801,.047,.096))
    for y,z in ((-.183,.444),(-.058,.427),(.067,.427),(.185,.441)):
        g.box(6,paint,(0,y,z),(length,.113,.043))
    for y,z in ((.213,.702),(.241,.844)):
        g.box(6,paint,(0,y,z),(length,.044,.128),[(1,0,0),(0,.985,-.171),(0,.171,.985)])
    for sign in (-1,1):
        for z in (.699,.851):
            tube(b,9,iron,(sign*length*.4,.177,z),(sign*length*.4,.271,z),.009,6)

def dining_set(r,plan):
    g,b=r.fixed,r.close
    # Three wall arrangements: free round table, built-in bench, folding leaf.
    # Leave the opposite side of the room for the path through to the rear basin.
    x=2.22+.105*(plan%4)
    if plan in (2,4,5):
        y=.55
        # A three-legged pedestal, central knee well and a dished foot casting.
        lathe(g,4,cedar,(x,y,0),[(.162,.046),(.173,.108),(.109,.17),(.084,.597),(.119,.682),(.232,.726),(.232,.752)],12)
        for k in range(3):
            q=r.at(x,y,k*2*pi/3)
            q.fixed.beam(4,Oak,(0,.074,.145),(0,.473,.053),.085,.082,(1,0,0))
            q.fixed.box(4,cedar,(0,.47,.031),(.107,.112,.062))
            q.fixed.beam(4,Oak,(0,.071,.639),(0,.466,.761),.064,.073,(1,0,0))
        edge=np.arange(24)*pi/12
        shell(g,6,Ash,[[(x+cos(a)*rad,y+sin(a)*rad,z) for a in edge]
                       for rad,z in ((.671,.749),(.691,.762),(.691,.81))])
        for s in [-1,1]:
            stool=r.at(x-.099*s,y+.948*s,s*.144+(pi if s==1 else 0))
            if plan==2:
                for k in range(3):
                    foot=stool.at(yaw=2*pi*k/3)
                    foot.fixed.beam(4,Oak,(0,.186,.002),(0,.11,.437),.043,.053,(1,0,0))
                lathe(stool.fixed,6,Oak,(0,0,0),[(0,.417),(.21,.417),(.22,.459),(.169,.466),(0,.458)],12)
            else:chair(stool,Oak,Sea if s>0 else Canvas)
        z=.811
    else:
        y=.593
        long_seat(r.at(x,1.519),1.84)
        table(r.at(x,y),1.791,.779,.813,Oak)
        if plan in (0,6):chair(r.at(x+.267,-.184,-.217),Oak,Felt)
        elif plan==3:chair(r.at(x+.191,-.142,.203),Ash,Clay)
        z=.814
    # Set places at seating positions, off the centre of the serving bowl.
    for s in (-1,1):
        mug(b,x+.407*s,y+.054*s,z,Teal if s>0 else Bone)
    lathe(b,22,Paper,(x,y,z),[(.077,0),(.087,.018),(.169,.068),(.157,.064),(.062,.022),(0,.022)],13)
    for v in (-1,1):
        b.beam(4,cedar,(x-.127,y+v*.014,z+.077),(x+.152,y+.092+v*.007,z+.088),.008,.007)
    fixture(b,x,y,3.057,2.147,.221,Clay if plan%2 else Teal)

def last(r,shade):
    # A pair of slip-on shoes. Different width at the heel, instep and toe,
    # with an open throat and a separate rubber sole.
    b=r.close
    for s in [-1,1]:
        q=r.at(s*.093,.0,-s*.131)
        ring=[(-.04,-.119),(.014*s,-.141),(.052,-.101),(.056,.004),(.045,.114),
              (.033,.138),(-.032,.137),(-.047,.103),(-.055,-.044)]
        shell(q.close,26,Ink,[[(x,y,k) for x,y in ring] for k in (.002,.021)])
        loops=[[(x*k,y*k+o,z+h*(np.clip(y+.115,0,.23)/.23)) for x,y in ring]
               for k,o,z,h in [(1.,0,.019,0),(.956,.006,.054,.024),(.813,.018,.069,.028),(.594,.051,.101,-.004),(.48,.058,.096,-.014),(.418,.056,.054,-.021)]]
        shell(q.close,23,shade,loops,False)
        q.close.face(26,Ink,loops[-1])

def bedside(r,plan):
    g,b=r.fixed,r.close
    if plan in (0,3,5):
        bed(r.at(-2.65,2.54),1.429,[Teal,Clay,Sea][(0,3,5).index(plan)])
        # Outermost panel sits against a shallow masonry return.
        cupboard(r.at(-1.345,1.579),1.081,.537,2.237,2,Oak)
    else:
        bed(r.at(-2.59,2.66,pi*.5),1.429,Denim if plan<4 else Clay)
    # A small runner stops at the end of the bed and leaves the main path clear.
    if plan in (0,3,5):
        b.box(23,Canvas,(-2.793,1.008,.012),(1.581,.762,.017),omit=(-3,))
    else:b.box(23,Canvas,(-1.279,2.23,.012),(.604,1.121,.017),omit=(-3,))

def mezzanine(r,plan):
    # Kitchen above a bakery, quiet study above a repair desk, or a family nook.
    # The rail and stair throat begin at X 3.09. Keep the landing and balcony clear.
    bed(r.at(-3.531,2.275),1.429,Teal if plan==2 else Clay)
    long_seat(r.at(-.534,2.674),2.218)
    table(r.at(-.534,1.74),2.083,.728,.716,Ash)
    if plan==2:chair(r.at(-1.045,.973,.213),Oak,Felt)

def service(r):
    # Rear service counter with the tap at the solid-wall edge.
    cupboard(r.at(1.747,3.321),3.153,.791,1.04,5,Oak)
