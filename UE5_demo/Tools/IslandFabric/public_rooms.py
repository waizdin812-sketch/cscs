"""Service rooms sized for the existing stair cores and ground-floor shop bays."""
from workrooms import *

def mail(r):
    g,d=r.fixed,r.close
    g.box(6,Oak,(0,.129,1.29),(2.16,.337,1.566))
    g.box(0,stone,(0,.116,.263),(2.071,.29,.513))
    for i in range(5):
        for j in range(5):
            x=(i-2)*.416
            z=.706+.287*j
            g.box(20,Steel,(x,-.071,z),(.404,.054,.278),omit=(2,))
            d.box(26,Ink,(x,-.099,z+.064),(.302,.012,.027))
            d.box(9,zinc,(x+.126,-.115,z-.043),(.033,.034,.03))
            d.box(22,Paper,(x-.083,-.106,z-.044),(.131,.012,.05))
    g.box(6,Ash,(0,-.116,.536),(2.338,.352,.064))
    g.box(6,Oak,(0,.061,2.095),(2.26,.523,.055))
    d.box(12,Light,(0,-.132,2.056),(2.045,.038,.027))

def triage(r):
    g,d=r.fixed,r.close
    # Retractable track is fixed above the bed with the curtain drawn back.
    g.box(20,Steel,(0,.02,.497),(.837,1.947,.126))
    for x in [-.349,.349]:
        for y in [-.767,.767]:
            g.box(20,Steel,(x,y,.238),(.058,.058,.472))
            lathe(d,26,Ink,(x,y,0),[(.077,0),(.069,.067),(.031,.121)],7)
        d.box(9,zinc,(x*1.23,.124,.624),(.034,1.078,.068))
    padded(g,Bone,(0,0,.643),(.843,1.937,.215))
    padded(d,Paper,(0,.715,.795),(.643,.46,.116))
    linen(r,Sea,(0,-.261,.786),.954,1.23)
    g.box(3,Bone,(0,1.257,1.374),(3.112,.16,2.743))
    cupboard(r.at(1.,.784),.822,.581,.778,2,Paper,True)
    d.box(20,Steel,(0,1.11,1.427),(2.266,.121,.186))
    for i in range(4):d.box(26,Ink,(.069+.265*i,1.035,1.417),(.091,.033,.073))
    d.box(12,Paper,(-.2,1.035,1.824),(.702,.109,.054))
    d.box(9,zinc,(-1.24,.039,2.406),(.038,2.27,.033))
    for y in (-1.073,1.14):d.box(9,zinc,(-1.24,y,3.019),(.032,.032,1.216))
    for i in range(12):
        x=-1.24+.044*(-1)**i
        y=.277+i*.07
        d.face(23,Teal,[(x,y,.202),(-2.48-x,y+.07,.193),(-2.48-x,y+.068,2.38),(x,y,2.38)],normal=(1,0,0))

def dining(r,long=False):
    w=1.718 if long else 1.156
    table(r,w,.886,.766,Ash)
    for sign in (-1,1):
        for slot in ([-1,1] if long else [0]):
            x=.424*slot
            seat=r.at(x,sign*.795,pi if sign>0 else 0)
            if sign==slot:seat.post('listen' if sign>0 else 'discuss',1)
            chair(seat,Oak,Teal)
            mug(r.close,x-.267*sign,.196*sign,.768,Paper)
            lathe(r.close,22,Bone,(x,.207*sign,.767),[(.088,0),(.147,.038),(.145,.046),(.084,.012),(0,.012)],12)
    lathe(r.close,22,Clay,(0,0,.766),[(.068,0),(.095,.093),(.055,.157),(.042,.212),(.033,.209),(.042,.136)],9)
    fixture(r.close,0,0,3.61,2.121,.232,Teal)

def barber(r):
    g,d=r.fixed,r.close
    g.box(3,Bone,(0,1.027,1.385),(3.152,.162,2.767))
    cupboard(r.at(0,.691),3.012,.502,.796,6,Teal,True)
    for x in [-.745,.745]:
        g.box(4,Ash,(x,.914,1.581),(1.046,.108,1.237))
        g.box(20,(.508,.624,.629),(x,.849,1.591),(.947,.028,1.144))
        for s in [-1,1]:d.box(12,Light,(x+s*.508,.812,1.544),(.036,.068,1.136))
        lathe(g,9,zinc,(x,-.334,0),[(.346,0),(.348,.038),(.076,.144),(.076,.451),(.304,.489)],12)
        padded(g,Felt,(x,-.33,.553),(.647,.639,.137))
        padded(g,Felt,(x,-.618,.867),(.629,.149,.576),tilt=.179)
        for sign in (-1,1):
            d.box(9,zinc,(x+.327*sign,-.422,.641),(.068,.061,.286))
            d.box(23,Ink,(x+.327*sign,-.388,.79),(.109,.428,.083))
            lathe(d,26,Paper,(x+.342*sign,.655,.807),[(.055,0),(.046,.158),(.027,.172),(.023,.201),(0,.201)],8)

def workbench(r):
    g,b=r.fixed,r.close
    table(r,2.477,.971,.892,Oak)
    g.box(6,cedar,(0,.434,1.449),(2.477,.106,1.125))
    for z in (1.076,1.651):g.box(20,iron,(0,.321,z),(2.372,.113,.047))
    # Vise with separate jaws and lead-screw handle.
    g.box(20,Teal,(.769,-.392,.948),(.242,.323,.108))
    for y in [-.512,-.378]:b.box(9,Steel,(.769,y,1.067),(.208,.055,.162))
    b.box(9,zinc,(.769,-.517,.949),(.051,.329,.053))
    b.box(9,zinc,(.769,-.672,.948),(.036,.038,.263))
    for j in range(6):
        x=-.98+j*.23
        b.box(20,iron,(x,.284,1.443),(.036,.042,.344+.034*j))
        b.box(4,Ash,(x,.284,1.253),(.059,.061,.264))
        b.box(9,zinc,(x,.241,1.648),(.108,.051,.042))
    tasklight(b,-1.006,.124,.898,Teal)
    for i in range(3):b.box(6,Ash,(-.446,-.117,.919+i*.054),(1.084,.29,.051))

def small_suite(programme,side,upper=False):
    """Each 4.6 x 13.3 m bay reserves a cross-aisle beside the stair landing."""
    r=Room()
    if programme in ('physio','consult','supply','catalogue'):
        from specialties import arrange
        return arrange(r,programme,side)
    if programme not in ('entry','foyer','clinic','books','store','workshop','salon','food','exhibit','studio','dispatch'):
        from wings import place
        return place(r,programme,side)
    left=side<0
    if programme in ('entry','foyer'):
        if left:
            welcome(r.at(0,-.587))
            mail(r.at(-1.71,3.647,pi*.5))
            ceiling(r.close,3.607,0,-.532)
        else:
            lounge(r.at(0,-.717))
            shelf(r.at(.03,4.435),2.74,1.631,'book')
            fixture(r.close,0,-.56,3.604,2.38,.248,Clay)
    elif programme=='clinic':
        if left and not upper:
            welcome(r.at(0,-.35),True)
            shelf(r.at(0,4.213),2.843,2.129,'store')
        else:
            triage(r.at(0,.087))
            if not upper:sofa(r.at(.417,-4.658,pi),Sea,2.042)
            cupboard(r.at(-.312,4.963),2.525,.572,.861,4,Paper,opening=(-.56,-.039,.597,.421))
            sink(r.at(-.872,4.963,z=.867))
        ceiling(r.close,3.62)
    elif programme in ('books','store','workshop','salon'):
        if left:
            from service_bays import shop_counter
            shop_counter(r,programme)
            shelf(r.at(0,3.413),2.782,2.166,'book' if programme=='books' else 'store')
        elif programme=='workshop':
            workbench(r.at(-.122,.123))
            shelf(r.at(1.718,3.424,-pi*.5),2.956,1.886,'store')
        elif programme=='salon':
            barber(r.at(-.13,.01))
            sofa(r.at(.223,4.927),Teal,2.384)
        else:
            stock='book' if programme=='books' else 'store'
            shelf(r.at(1.73,.164,-pi*.5),3.15,2.18,stock)
            shelf(r.at(-.81,2.68),1.88,1.376,stock)
            table(r.at(-.582,-.834,pi*.5),1.846,.775,.741,Oak)
            for i in range(4):book(r.close,-.624,-1.343+i*.364,.745,[Teal,Clay,Night,Bone][i])
        ceiling(r.close,3.624)
    elif programme=='food':
        if left:
            welcome(r.at(0,-.69))
            shelf(r.at(0,2.866),3.22,2.051,'tea')
            kitchen(r.at(.123,5.291))
        else:
            dining(r.at(.222,-.727),True)
            dining(r.at(.222,3.047))
            sofa(r.at(.019,-4.711,pi),Canvas,2.618)
    elif programme=='exhibit':
        gallery(r.at(0,-1.467),3.782,int(left))
        gallery(r.at(.07,3.165),3.313,2-int(left))
        ceiling(r.close,3.625,0,-1.367)
    else:
        if left:
            deskbank(r.at(0,-.481))
            shelf(r.at(0,4.258),3.141,2.184)
        else:
            if programme=='dispatch':deskbank(r.at(.036,-.272,pi*.5))
            else:private_office(r.at(-.067,-.37))
            meeting(r.at(-.09,4.33),False)
        ceiling(r.close,3.603,0,-.128)
    return r
