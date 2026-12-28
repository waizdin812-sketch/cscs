"""Playable ground floors along a precinct street. Keep the rear staff aisle
and the 1.50 m public approach continuous, including in the village version."""
from fittings import *
from ergonomics import task_seat,tube,computer,worktop,lcd_panel,Graphite,Alloy,Denim,Black,Powder
from offices import guest_seat
from workrooms import shelf,ceiling
from apartments import partition,opening
from public_rooms import dining,workbench
from goods import loaf,jar,apple
from civic import Blue,Marine

def service(r,police,small):
    g,b=r.fixed,r.close
    paint=Marine if small else Blue
    wood=Ash if not police else Paper
    # Counter with clear knee recess, locking file pedestal and lowered writing end.
    for x,w in [(-1.249,.449),(.418,.687),(1.268,.38)]:
        g.box(6,wood,(x,.0,.395),(w,.741,.746))
        g.box(20,Graphite,(x,.002,.052),(w+.02,.649,.104))
    g.box(6,wood,(0,-.369,.433),(2.964,.094,.758))
    g.box(6,Ash,(-.041,.0,.799),(3.117,.837,.049))
    g.box(20,paint if police else Teal,(0,-.426,.462),(2.833,.042,.539))
    g.box(20,white,(0,-.451,.564),(2.828,.012,.032))
    g.box(6,wood,(-.516,-.386,.972),(1.969,.084,.306))
    g.box(0,white,(-.516,-.431,1.132),(2.07,.334,.052))
    desk=r.at(-.532,.045,pi)
    # Street plots retain +X. Tower plates and the UE resident rig reflect
    # it. Reflect the terminal once, accounting for mirrored interview rooms.
    workstation=desk.at(flip=1 if desk.fixed.reverse else -1)
    computer(workstation,.826,10 if police else 3)
    seat=workstation.at(-.012,-.663)
    if police:seat.post('receive')
    task_seat(seat,Denim)
    book(b,.857,-.112,.833,Teal,.364,.247,.033)
    b.box(26,Ink,(1.261,.044,.858),(.194,.266,.085))
    if police:
        # A partition with two signing apertures. A protective screen stops
        # above the transaction tray, with a real opening on the client side.
        for x in (-1.443,.348,1.386):
            g.box(20,Graphite,(x,-.284,1.764),(.047,.054,1.532))
        for x1,x2,z in ((-1.422,.32,1.352),(.379,1.354,1.09)):
            g.face(18,Glass,[(x,-.284,h) for x,h in ((x1,z),(x2,z),(x2,2.481),(x1,2.481))],normal=(0,-1,0))
            for h in (2.489,z):g.box(20,Alloy,((x1+x2)*.5,-.284,h),(x2-x1,.043,.032))
        b.box(9,Steel,(.803,-.259,.851),(.659,.263,.026))
    b.box(12,(.75,.857,1.),(-.516,-.588,1.096),(1.988,.019,.02))

def dossier(r,urban,hand):
    # The interview room has a discrete door, acoustic wall, clerestory
    # and glazing to the public side. A rural post shares a compact file store.
    w=4.85 if urban else 4.15
    panel=r.at(0,0,0,0,hand)
    g,b=panel.fixed,panel.close
    d=-2.164 if urban else -1.916
    if urban:
        opening(panel.at(d,0,pi*.5),0,0,-3.342,3.336,-1.728,1.348,h=3.351,door=2.451)
        table(panel.at(-3.433,.068),1.461,.824,.759,Ash)
        for s in [-1,1]:
            guest_seat(panel.at(-3.442,.068+s*.855,pi if s>0 else 0))
        book(b,-3.116,.129,.762,Teal)
        g.box(23,Canvas,(-4.579,.098,1.689),(.065,2.398,1.197))
        for k in (-1,1):
            b.box(22,Paper,(-4.537,.146+.479*k,1.677),(.012,.754,.93))
        cupboard(panel.at(-3.366,3.082),2.157,.557,2.297,4,Sea,opening=(.09,.225,1.492,1.235))
        ceiling(b,3.315,-3.362,.118,1.39)
    else:
        partition(panel.at(d,1.32,pi/2),0,0,3.975,2.385,.137,3,Bone)
        shelf(panel.at(-2.943,3.087),1.778,2.56,'archive')
        cupboard(panel.at(-3.629,1.117,pi/2),2.047,.58,.952,3,Ash,True)
        book(b,-3.558,1.207,.959,Clay)
        guest_seat(panel.at(-2.797,-1.073,.096))
    active=panel.at(.123,.244)
    service(active,True,not urban)
    for sign in (-1,1):
        x=sign*.887
        cupboard(panel.at(x,3.059),1.662,.55,.983,3,Ash,True)
    # Patrol briefing wall, glazed clock and document sorting trays.
    g.box(20,Graphite,(0,3.323,1.922),(2.377,.098,1.395))
    lcd_panel(panel.at(0,3.255),1.928,2.246,1.26,14)
    for x in (1.36,1.585):
        for j in range(3):b.box(26,Ink,(x,2.949,1.036+j*.069),(.201,.313,.031))
    b.box(20,Graphite,(-1.058,2.904,1.39),(.083,.088,.885))
    for i in range(5):
        b.box(26,Black,(-1.469+.102*i,2.877,1.148),(.084,.098,.263))
        tube(b,26,Black,(-1.497+.102*i,2.896,1.243),(-1.497+.102*i,2.896,1.451),.009,6)
    shelf(panel.at(w-.493,1.873,-pi/2),2.487,2.407,'archive')
    # Back-to-wall seats keep a straight wheelchair route beside the desk.
    for i in range(3):
        guest_seat(panel.at(w-.717,-2.438+.75*i,pi/2))
    panel.fixed.box(23,Felt,(w-.88,-1.702,.006),(1.379,2.504,.012),omit=(-3,))
    ceiling(b,3.31,0,1.588)
    ceiling(b,3.31,1.379,-1.693,1.893)

def stand(r,trade):
    # Perforated steel shop uprights with stepped shelves and a raised retaining lip.
    g,b=r.fixed,r.close
    for s in [-1,1]:
        g.box(20,Graphite,(s*1.264,.166,1.021),(.053,.049,2.042))
        g.box(20,Graphite,(s*1.264,-.009,.071),(.063,.604,.117))
    g.box(3,Bone,(0,.203,1.007),(2.536,.049,2.016))
    for k in range(4):
        h=.248+k*.439
        g.box(6,Ash,(0,-.029,h),(2.572,.435,.045))
        b.box(20,Paper,(0,-.261,h+.018),(2.516,.022,.063))
        for j in range(6):
            x=(j-2.5)*.408
            if (k==1 and j==4) or (j==5 and trade and k==3):continue
            c=[Clay,Felt,Paper,Teal,Canvas][(k+j//2+trade)%5]
            if (k+trade)%3==0:
                for i in (-1,1):
                    lathe(b,26,c,(x+.086*i,-.084,h+.024),[(.071,0),(.073,.16),(.041,.22),(.028,.263),(.006,.263)],8)
            else:
                b.box(26,c,(x,-.027,h+.173),(.351,.321,.301))
                b.box(22,Bone,(x,-.194,h+.17),(.216,.012,.109))
                b.box(26,Ink,(x,-.201,h+.192),(.123,.004,.017))

def booth(r,arcade):
    if not arcade:
        user=r.at(flip=-1)
        computer(user,worktop(r),19)
        task_seat(user.at(-.012,-.663).post('mouse'),Denim,True)
        return
    g,b=r.fixed,r.close
    # Shaped side cheeks support the raked control deck.
    for s in (-1,1):
        x=s*.49
        g.box(20,Night,(x,.144,.846),(.067,.655,1.689))
        g.beam(20,Teal,(x,-.52,.939),(x,.093,1.398),.066,.174,(1,0,0))
        g.box(20,Graphite,(x,.042,1.886),(.067,.835,.422))
    g.box(20,Night,(0,-.033,.531),(.927,.547,1.012))
    g.box(26,Graphite,(0,-.374,.973),(.988,.527,.096),[(1,0,0),(0,.967,.255),(0,-.255,.967)])
    g.box(20,Black,(0,.052,1.532),(.998,.218,.773))
    lcd_panel(r.at(0,-.061),1.535,.895,.606,19)
    g.box(20,Teal,(0,-.208,2.01),(1.022,.34,.197))
    b.box(12,Bone,(0,-.381,2.01),(.877,.013,.061))
    for a in (-1,1):
        tube(b,9,Alloy,(a*.241-.107,-.414,.971),(a*.241-.107,-.414,1.154),.016)
        lathe(b,26,Clay,(a*.241-.107,-.414,1.128),[(.016,0),(.042,.03),(.029,.064),(.003,.079)],9)
        for j in range(3):
            tube(b,26,Paper,(a*.241+j*.071,-.393,1.),(a*.241+j*.071,-.393,1.06),.027)
    b.box(20,Alloy,(0,-.316,.578),(.283,.017,.211))
    for x in (-.067,.067):b.box(26,Ink,(x,-.329,.596),(.029,.013,.101))

def fit(kind,urban,hand=1):
    r=Room()
    g,b=r.fixed,r.close
    w=4.85 if urban else 4.15
    if kind in ('station','post'):
        dossier(r,urban,hand)
        return r
    if kind=='flat':
        # Small single level dwelling with an actual bedroom, washroom and galley.
        floor=r.at(flip=hand)
        side=w*.57
        opening(floor,0,.283,-w+.18,-.463,-1.4,1.357,h=3.341)
        partition(floor.at(-.46,1.832,pi/2),0,0,3.135,3.341)
        bed(floor.at(-w+1.37,2.186),1.363,Denim)
        cupboard(floor.at(-1.231,3.037),1.339,.573,2.346,3,Ash)
        opening(floor,0,.439,1.597,w-.186,2.479,1.339,h=3.34)
        partition(floor.at(1.593,1.899,pi/2),0,0,2.963,3.341,material=7,tone=Paper)
        cupboard(floor.at(w-.733,3.045),1.075,.576,.829,2,Paper)
        sink(floor.at(w-.733,3.045,z=.837),bowl=True)
        floor.fixed.box(38,Paper,((w+1.403)/2,1.879,.003),(w-1.804,2.838,.006))
        sofa(floor.at(w-.771,-1.482,-pi/2),Sea,1.936)
        table(floor.at(w-1.867,-1.47,pi/2),1.194,.619,.469,Oak)
        book(floor.close,w-1.92,-1.428,.472)
        kitchen(floor.at(-w+.621,-1.507,pi/2),Felt)
        for x in (-side,side):ceiling(b,3.296,x,-1.378,1.563)
        ceiling(b,3.292,-hand*side,1.787,1.545)
        return r
    if kind in ('shop','net','arcade'):
        service(r.at(0,.447),False,False)
        shelf(r.at(-.173,3.092),3.534,2.481,'store')
    if kind=='shop':
        for s in (-1,1):
            stand(r.at(s*(w-.52),1.434,-s*pi/2),int(s>0))
            cupboard(r.at(s*(w-.902),-1.516,-s*pi/2),2.254,.974,.918,3,Oak)
            for k in range(4):
                spec=r.at(s*(w-.91),-2.307+k*.54,0,z=-.224)
                if s>0:loaf(spec.close,0.,0.,k*.419)
                else:
                    for i in range(3):jar(spec.close,-.318+.286*i,0,k+i)
    elif kind in ('net','arcade'):
        for s in (-1,1):
            for i in range(3):
                room=r.at(s*(w-1.186),-2.388+i*1.699,-s*pi/2)
                booth(room,kind=='arcade')
        g.box(41,Night,(0,-1.817,.006),(2*w-.669,2.711,.012))
    elif kind=='cinema':
        g.box(23,Night,(0,3.2,1.801),(2*w-.821,.203,2.937))
        g.box(26,Black,(0,3.069,1.891),(5.732,.124,2.721))
        g.box(0,Bone,(0,2.995,1.875),(5.334,.034,2.421))
        for s in (-1,1):
            g.box(23,Clay,(s*(w-.699),-.079,1.684),(.21,5.803,3.276))
            for i in range(3):
                for j in range(3):
                    x=s*(1.296+j*.924)
                    y=.68-1.198*i
                    a=r.at(x,y)
                    for d in (-1,1):
                        a.fixed.box(20,Black,(d*.389,0,.362),(.074,.417,.645))
                        padded(a.fixed,Night,(d*.389,.01,.695),(.122,.521,.083))
                    padded(a.fixed,Clay,(0.,0.,.436),(.748,.579,.217),.021)
                    padded(a.fixed,Clay,(0.,-.298,.798),(.775,.194,.925),tilt=.166)
                b.box(12,Clay,(s*.932,y-.289,.159),(.083,.148,.066))
        g.box(41,Night,(0,-.146,.006),(2*w-.49,6.319,.012))
        # Keep the house lights along the two side aisles.
        for s in (-1,1):ceiling(b,3.278,s*3.684,1.747,1.057)
        return r
    elif kind in ('kitchen','bar'):
        cupboard(r.at(0,.634),3.629,.854,.948,5,Oak,True)
        g.box(6,Ash,(0,.634,.986),(3.832,1.044,.078))
        if kind=='bar':
            shelf(r.at(0,3.069),3.7,2.475,'tea')
            for i in range(8):
                x=-1.592+i*.279
                lathe(b,22,Teal if i%3 else Clay,(x,.69,1.029),[(.074,0),(.079,.174),(.037,.216),(.031,.321),(.006,.325)],8)
        else:
            kitchen(r.at(0,2.971),Teal)
            for i in (-1,0,1):mug(b,.41*i,.532,1.025,Bone)
        for s in (-1,1):
            dining(r.at(s*(w-1.455),-1.591),True)
            cupboard(r.at(s*(w-.676),1.611,-s*pi/2),2.356,.646,.876,4,Ash)
    elif kind=='garage':
        for s in (-1,1):
            workbench(r.at(s*(w-1.234),-.731,-s*pi/2))
            shelf(r.at(s*(w-.65),2.313,-s*pi/2),1.496,1.914,'store')
        g.box(20,Alloy,(0,2.928,.766),(3.032,.761,1.505))
        for j in range(6):
            g.box(20,Powder,(0,2.539,.258+.205*j),(2.862,.038,.186))
            b.box(9,Alloy,(0,2.511,.284+.205*j),(2.477,.036,.039))
        for s in (-1,1):
            lathe(g,26,Black,(s*2.809,-2.575,0),[(.358,0),(.417,.052),(.417,.247),(.351,.298),(.25,.298),(.231,.068)],16)
    ceiling(b,3.302,0,.707)
    for s in (-1,1):ceiling(b,3.28,2.986*s,-1.61,1.564)
    return r
