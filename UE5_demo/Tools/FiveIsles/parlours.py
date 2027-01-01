"""Upholstery, rugs and the architectural finish to the entrance hall.
Dimensions are taken around the free path between the stair and the street.
"""
from joinery import *

OCEAN=srgb('29505c')
SEA=srgb('65938b')
PEACOCK=srgb('2e5462')
SHELL=srgb('e8d3a9')
CINNAMON=srgb('9f583b')
CIGAR=srgb('673c30')
JUTE=srgb('bb9068')
BONE=srgb('eadbbc')
INK=srgb('1d2d37')
PETROL=srgb('344953')
MUSLIN=srgb('e8dbc6')
GRAPE=srgb('4e2a40')
SNOW=srgb('b8d1cf')
GOLD=srgb('ba8f4c')

def arch(a,m,tint,o,r,height,w,s,e,n):
    # A circular back rail or an inset foot. Vertical sides face the
    # balcony and the seat. The inner lining has a different sheen.
    def p(s,offset,h):return np.asarray(o)+[(r+offset)*sin(s),(r+offset)*cos(s),h]
    for j in range(n):
        t=s+(e-s)*j/n;u=s+(e-s)*(j+1)/n
        for side in (-1,1):
            v=side*.5*w
            a.face(m,tone(tint,1.032 if side<0 else .927),
                [p(t,v,0.),p(t,v,height),p(u,v,height),p(u,v,0.)][::side])
        for sign in (-1,1):
            h=height if sign>0 else 0.
            a.face(m,tint,[p(t,-w*.5,h),p(u,-w*.5,h),p(u,w*.5,h),p(t,w*.5,h)][::sign])
    for angle,side in ((s,1),(e,-1)):
        a.face(m,tint,[p(angle,-w*.5,0.),p(angle,-w*.5,height),p(angle,w*.5,height),p(angle,w*.5,0.)][::side])

def wrap(a,wood,fabric,buttons,short=False):
    # Curved, channel-tufted seat with a recessed plinth and bronze inlay.
    w=1.044 if short else 2.254
    radius=.464 if short else 1.673
    gap=1.514 if short else .695
    y=.413-radius
    count=8 if short else 13
    for dx in (-1,1):
        for dy in (-1,1):
            a.drum(90,BRONZE,dx*(w*.5-.193),dy*.263,.012,.041,.198,9,.053)
    loft(a,97,tone(fabric,.677),0.,0.,.157,w-.162,.782,.194,.075)
    for r,z,h,width,m,c in ((radius,.184,.546,.101,87,wood),(radius+.017,.206,.037,.082,-90,BRASS),
            (radius,.729,.048,.128,87,wood),(radius+.006,.769,.01,.122,-90,BRONZE)):
        arch(a,m,c,(0.,0.,z) if y==0 else (0.,y,z),r,h,width,-gap,gap,21)
    for j in range(count):
        yaw=-gap+2.*gap*(j+.5)/count
        slat=(radius-.11)*2*gap/count
        x=(radius-.11)*sin(yaw)
        z=.834-.142*(abs(yaw)/gap)**2
        back=Shape()
        loft(back,97,tone(fabric,.908+.066*(j%2)),0,0,.278,slat-.007,.139,z-.278,.041,3)
        a.extend(back,(x,y+(radius-.11)*cos(yaw),0.),-yaw)
        if buttons:
            c=np.asarray([(radius-.183)*sin(yaw),y+(radius-.183)*cos(yaw),.557])
            a.pole(-90,BRONZE,c,c-.01*np.array([sin(yaw),cos(yaw),0]),.014,n=6)
    loft(a,97,tone(fabric,1.082),0.,-.091,.308,w-.272,.605,.142,.057)
    if not short:
        loft(a,-96,BONE,-.691,-.011,.442,.372,.197,.309,.059)
        loft(a,-97,PEACOCK,.61,.034,.442,.382,.19,.286,.062)

def cane(seat=0):
    # Individual curved back ribs, woven side panels and an overstuffed
    # loose cushion. Front stretcher is well behind the guest's heels.
    a=Shape()
    cloth=(MUSLIN,SEA,SHELL)[seat%3]
    for side in (-1,1):
        for end in (-1,1):
            a.strut(87,JUTE,(side*.414,end*.391,.012),(side*.362,end*.323,.437),.05,.054)
            a.drum(-90,BRONZE,side*.414,end*.391,0,.036,.034,8)
        a.strut(87,ASH,(side*.38,-.352,.326),(side*.38,.34,.339),.087,.088)
        a.strut(87,JUTE,(side*.373,-.343,.32),(side*.405,-.337,.634),.038)
        a.pole(87,JUTE,(side*.405,-.337,.634),(side*.414,.318,.681),.041,n=8)
        for j in range(7):
            y=-.303+.0855*j
            a.strut(-88,tone(ASH,.878),(side*.398,y,.369),(side*.411,y+.081,.628+.057*(y+.3)),.019,.024)
            a.strut(-88,JUTE,(side*.39,y+.081,.369),(side*.407,y,.628+.057*(y+.3)),.019,.024)
    for i in range(11):
        x=.076*(i-5)
        a.strut(87,JUTE,(x,.313,.318),(x*1.08,.426-.081*(x/.38)**2,.898),.036,.039)
    for n in range(3):
        z=.829+.034*n
        arch(a,-88,JUTE,(0.,-.609,z),1.011,.024,.028,-.436,.436,12)
    loft(a,97,cloth,0.,-.046,.347,.758,.69,.139,.064)
    loft(a,97,tone(cloth,1.082),0.,.223,.417,.712,.192,.391,.059)
    a.block(87,ASH,0.,-.003,.309,.791,.679,.069)
    for i in (-1,1):a.block(-90,BRONZE,i*.338,-.343,.311,.026,.006,.025)
    return a

def conversation(kind,variant):
    a=Shape()
    if kind=='cane':return cane(variant)
    tone0=(CIGAR,PEACOCK,GRAPE,SEA)[variant%4]
    wrap(a,NUT if variant%2 else CIGAR,tone0,variant%2,kind=='tub')
    return a

def tropical_table(sea,seed):
    a=Shape()
    if sea:
        a.drum(87,CEDAR,0.,0.,.011,.284,.052,20)
        for i in range(14):
            u=i*pi/7
            a.pole(88,JUTE,(.257*cos(u),.257*sin(u),.044),(.341*cos(u-.526),.341*sin(u-.526),.392),.018,n=5)
            a.pole(-88,ASH,(.247*cos(u),.247*sin(u),.044),(.327*cos(u+.526),.327*sin(u+.526),.392),.008,n=5)
        a.drum(87,JUTE,0.,0.,.379,.416,.058,24)
        a.drum(-85,SHELL,0.,0.,.431,.388,.015,24)
        drink(a,-.102,.136,.446,1)
        drink(a,.14,-.011,.446,3)
    else:
        for i in (-1,1):
            x=i*.302
            r=.44 if i<0 else .313
            height=.347 if i<0 else .501
            a.drum(90,BRONZE,x,.147*i,.012,r*.513,.041,18)
            a.drum(90,BRASS,x,.147*i,.047,.054,height-.05,13)
            a.drum(90,GOLD,x,.147*i,height-.042,r,.052,25)
            a.drum(85,BONE,x,.147*i,height,r-.013,.022,25)
            if i>0:
                drink(a,x,.108,height+.022,2)
                drink(a,x+.091,.233,height+.022,1)
            else:
                for j in range(2):book(a,x+.031*j,-.202,height+.022+.042*j,.258,.04,(INK,CINNAMON)[j],False)
    return a

def textile(a,w,d,c,h,formal):
    # Keep the pile, contrasting selvedge and woven motifs on independent
    # planes. None are included in the capsule blocker or the floor survey.
    a.block(-96,c,.0,0.,.005,w,d,.01)
    for i in (-1,1):
        a.block(-96,h,0.,i*(d*.5-.127),.011,w-.093,.086,.0015)
        a.block(-96,h,i*(w*.5-.114),0.,.012,.057,d-.151,.0015)
        for j in range(-6,7):
            x=j*w/15
            a.block(-96,BONE,x,i*(d*.5-.293),.013,.108,.108,.002,pi*.25 if formal else pi*.119)
    if formal:
        for j in (-1,1):
            a.block(-96,tone(h,.603),.0,j*(d*.5-.048),.013,w-.061,.012,.003)
            a.block(-96,h,j*(w*.5-.19),0.,.013,.024,d-.426,.0018)
    else:
        for j in range(-7,8):
            a.block(-96,tone(h,.884),j*w*.044,.0,.012,.036,d*.581,.002)

def grouping(p,x,y,yaw,kind,v):
    q=p.shift(x,y,0.,yaw)
    sea=kind=='lagoon'
    def carpet():
        a=Shape()
        textile(a,3.632,3.34,JUTE if sea else INK,SEA if sea else GOLD,not sea)
        return a
    q.model(('parlour',kind,'rug'),carpet,k=13,dry=True,hard=False)
    q.model(('parlour',kind,'table'),lambda:tropical_table(sea,v),.026,.014,dry=True)
    if sea:
        for side in (-1,1):
            q.model(('cane',side),lambda:cane(1+side),side*.604,1.035,0.,-side*.277,dry=True)
        q.model(('cane',0),lambda:cane(1),.16,-1.213,.0,pi+.366,dry=True)
        make(q,'palm',-1.386,-.553,var=v)
    else:
        key=v%3
        q.model(('channel',key),lambda:conversation('channel',key),0.,1.171,.0,0.,dry=True)
        q.model(('tub',key),lambda:conversation('tub',key+1),1.143,-.764,0.,-2.33,dry=True)
        q.model(('tub',key),lambda:conversation('tub',key+1),-1.073,-.97,0.,2.395,dry=True)
        make(q,'planter',-1.483,1.063,var=v)


# A runner leads guests from the road to the stair. Serviceable inserts
# protect the surface at the two wet thresholds, not the entire floor.
def welcome(b,theme,staff_x,staff_y,grade):
    p=b.front
    width=b.width
    span=b.depth-8.642
    half=width*.5
    timber=theme in ('family','boots','refuge','ski','pilot','boat')
    beachfront=theme in ('boat','resort','springs','thermal')
    functional=theme in ('watch','seafarer','capsule','laundry','hostel','conference')
    treatment=1 if timber else 2 if beachfront else 3 if functional else 4
    linen=(SHELL,GRAPE,SEA,PETROL,INK)[treatment]
    trim=(ASH,JUTE,BONE,SNOW,GOLD)[treatment]
    a=Shape()
    # Interrupted coir mats and the strip that collects runoff at the sill.
    if grade<3:
        w=2.463 if not timber else 2.041
        a.block(-97,CIGAR if timber else INK,0,1.394,.007,w,1.768,.014)
        for i in range(13):a.block(-96,tone(trim,.582),0.,.562+i*.137,.015,w-.13,.029,.009)
        for i in (-1,1):a.block(-91,BRONZE,i*(w*.5-.027),1.392,.017,.055,1.784,.012)
    else:
        w=2.954 if grade==5 else 2.334
        d=span-1.829
        piece=Shape()
        textile(piece,w,d,linen,trim,theme not in ('resort','ski'))
        a.extend(piece,(0.,span*.5,.008))
        for side in (-1,1):
            x=side*(w*.5+.084)
            a.block(-90,trim,x,span*.5,.009,.033,d+.226,.011)
    # Wood-fibre ceiling rafts on staggered iron clips. The high end uses
    # a coffer grid with recessed warm brass trim, the inns expose joists.
    if timber:
        for i,t in enumerate(np.linspace(.921,span-.336,max(4,round(span/2.57)))):
            a.block(-87,CIGAR,0.,t,2.991,width-.242,.162,.214)
            if i%2==0:
                for side in (-1,1):
                    x=side*(half-.25)
                    a.strut(-87,ASH,(x,t,2.216),(x-1.019*side,t,2.956),.14,.126)
                    a.block(-91,INK,x-side*.412,t,2.515,.083,.187,.199)
        for side in (-1,1):
            a.block(-87,NUT,side*1.922,span*.5,2.949,.117,span-.247,.157)
    elif beachfront:
        for side in (-1,1):
            for j in range(9):
                x=side*(.46+.16*j)
                a.block(-88,tone(ASH,.759+.039*j),x,span*.5,2.976,.106,span-.578,.137)
            a.block(-87,NUT,side*1.944,span*.5,2.977,.097,span-.479,.148)
        for j in range(5):
            a.block(-87,ASH,0.,.613+j*.25*(span-1.217),3.047,4.04,.071,.072)
    elif functional:
        for j in range(2):
            y=span*(.2+j*.55)
            for i in (-1,1):
                x=i*1.42
                a.block(-91,INK,x,y,3.048,.144,span*.374,.066)
                a.block(-123,MUSLIN,x,y,3.012,.068,span*.356,.014)
        # Return air grills exposed by the screen.
        for side in (-1,1):
            u=side*width*.34
            a.block(-91,PAPER,u,span-1.082,3.047,1.76,.581,.066)
            for j in range(7):a.block(-91,INK,u,span-1.284+j*.069,3.007,1.621,.033,.019)
    else:
        for side in (-1,1):
            for m,tone1,w,z in ((91,INK,.243,2.974),(90,GOLD,.169,2.928),(-123,MUSLIN,.031,2.923)):
                a.block(-abs(m),tone1,side*(2.094-.049*(m<0)),span*.5,z,w,span-.327,.182 if m==91 else .03)
            for i in range(6):
                y=1.054+.169*(span-1.647)*i
                a.block(-90,GOLD,side*1.923,y,2.965,.167,.213,.068)
                a.drum(-123,LAMP,side*1.912,y,2.922,.058,.029,9)
        for y in (.382,span-.356):a.block(-91,INK,0,y,2.991,4.321,.187,.178)
    # The door line to the left wing is also the line on which guests
    # stop to read the room numbers. Keep both pull directions clear.
    for side in (-1,1):
        x=side*2.22
        a.block(-87 if timber else -91,trim,x,span+.041,1.544,.232,.204,3.079)
        for z in (.263,2.736):a.block(-90,BRONZE,x,span+.043,z,.242,.228,.039)
    p.put(a,k=13,dry=True,hard=False)
    if grade>=2:
        q=p.shift(staff_x,staff_y)
        a=Shape()
        r=1.928 if grade>3 else 1.65
        a.block(-96,tone(linen,.82),0.,-.907,.006,r*2.,2.138,.012)
        for i in range(3):a.block(-96,tone(trim,.68),.0,-1.89+.051*i,.014,2.*r-.034,.02,.003)
        for j in (-1,1):a.block(-96,tone(trim,.73),j*(r-.05),-.917,.014,.03,2.077,.003)
        q.put(a,k=13,dry=True,hard=False)

def entrance_side(q,theme,v):
    # Stand-alone pieces in the bag drop bay, close to the windows. Their
    # scale is independent of the size of the registration counter.
    shade=SEA if theme=='resort' else GRAPE if theme in ('ski','boots') else INK
    a=Shape()
    if theme in ('executive','conference','atrium'):
        # Brass newspaper tree. Folded newspapers lean on their supports.
        for side in (-1,1):
            a.strut(90,BRONZE,(.44*side,-.279,.033),(.44*side,.178,1.266),.034)
            a.strut(90,BRONZE,(.44*side,.264,.033),(.44*side,-.132,.422),.034)
            a.block(87,NUT,.44*side,-.011,.035,.093,.684,.067)
        for i in range(3):
            y=-.152+i*.115;z=.243+.331*i
            a.block(87,CIGAR,0.,y,z,.919,.192,.036)
            for j in (-1,1):
                x=j*.194
                a.strut(-96,MUSLIN,(x,y,z),(x,y+.086,z+.347),.355,.043,up=(0,1,0))
                a.block(-96,(CINNAMON,PEACOCK,PETROL)[(i+j)%3],x,y+.039,z+.279,.314,.009,.041)
                for n in range(4):a.block(-96,shade,x,y+.015-.005*n,z+.21-n*.023,.273-.021*n,.013,.006)
            a.block(-90,BRASS,0.,y-.07,z+.057,.917,.022,.064)
        q.put(a,k=13,dry=True)
    elif theme in ('springs','thermal','ski','resort'):
        # Hand towels are rolled with the spiral visible through the open shelf.
        for side in (-1,1):
            a.block(87,CEDAR,side*.43,0.,.466,.058,.453,.9)
        for i in range(3):
            z=.112+.394*i
            a.block(87,ASH,.0,.0,z,.89,.441,.053)
            if i!=2:
                for j in range(4):
                    x=(j-1.5)*.189
                    a.pole(97,BONE if j%3 else shade,(x,-.195,z+.126),(x,.176,z+.126),.089,n=12)
                    a.pole(-97,tone(SHELL,.736),(x,-.198,z+.126),(x,-.194,z+.126),.047,n=10)
                    a.pole(-97,MUSLIN,(x,-.202,z+.126),(x,-.197,z+.126),.038,n=10)
        q.put(a,k=13,dry=True)
        make(q,'flowers',0.,0.,z=.936,var=v)

