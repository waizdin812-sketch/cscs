"""Small work stands, built in the driver's parking frame.

All five sets have an open service side with shelter overhead and an
unobstructed space to stand and turn. Cable, drain, crate and roof details
are separate from the actor's contact surface. Worktops face the car.
"""
from math import pi,cos,sin
import numpy as np
from forms import (Shape,DARK,WHITE,TEAL,BRASS,BRONZE,LAMP,MIST,GLAZE,CREAM,PAPER,ASH,
                   CEDAR,NUT,COPPER,BLACK,GREY,srgb,tone)
from roads import SAFETY,STEEL
from depotlanes import DESK_X,DESK_Y

# Ward colours and roof structure are independent of which side of
# the public road the stand needs to occupy.
STANDS={
    'coconut':('palm','1a7c7e','ferry'),
    'lights':('bow','304262','ferry'),
    'repair':('shed','225c64','rope'),
    'grit':('ridge','465167','ferry'),
    'reef':('palm','a74b36','rope'),
    'ridge':('ridge','80382b','scale'),
    'silver':('bow','414d49','post'),
    'logyard':('shed','6f4e2c','scale'),
    'adit':('lean','87452c','rescue'),
    'arches':('shed','376958','post'),
    'exchange':('bow','703456','post'),
    'ice':('lean','225069','rescue'),
    'salt':('lean','955a30','tools'),
    'tideline':('palm','327884','post'),
    'paddle':('ridge','aa5631','scale'),
}

def shelter(form,far):
    """Structure in neutral colours so one casting can be enamelled locally."""
    g=Shape()
    timber=form in ('palm','ridge')
    c=WHITE
    m=87 if timber else 91
    post=ASH if timber else MIST
    h=2.727
    for i in (-1.,1.):
        x=i*1.624
        if form=='bow':
            g.strut(91,post,(x,1.134,0.),(x,.973,h),.166,.215)
        else:
            g.block(m,post,x,1.086,h*.5,.148,.144,h)
            if form!='lean':g.block(m,c,x,-.647,1.352,.128,.124,2.705)
        if not far:
            g.block(91,MIST,x,1.089,.179,.216,.224,.376)
            for y in ((1.022,) if form in ('lean','bow') else (-.646,1.086)):
                g.strut(-m,c,(x,y,1.95),(x,y+(.55 if y<0 else -.602),2.625),.087)
            if form in ('lean','bow'):
                g.strut(m,post,(x,1.089,1.812),(x,-.671,2.591),.097,.112)
        g.block(m,post,x,.147,2.631,.162,2.317,.14)
    g.block(m,c,.0,.998,1.134,3.18,.141,2.262)
    g.block(m,post,.0,-.857,2.589,3.641,.171,.218)
    if form=='bow':
        # Standing-seam arched steel, sloping into a gutter at each edge.
        n=4 if far else 12
        for s,t in zip(np.linspace(-.957,1.247,n+1),np.linspace(-.957,1.247,n+1)[1:]):
            arc=lambda y: 3.061-.29*(y-.145)**2
            g.strut(92,c,(.0,s,arc(s)),(.0,t,arc(t)),3.869,.11)
            if not far:
                for x in (-1.889,-1.194,.0,1.194,1.889):
                    g.strut(-91,MIST,(x,s,arc(s)+.066),(x,t,arc(t)+.066),.038,.039)
    elif form in ('palm','ridge'):
        n=2 if far else (11 if form=='palm' else 5)
        for i in (-1.,1.):
            for j in range(n):
                y0=1.281*j/n
                y1=y0+1.281/n+.023
                slope=.338 if form=='palm' else .591
                f=lambda y: (.0,.19+y*i,2.698+slope*(1.281-y))
                g.strut(93 if form=='palm' else 86,tone(c,1.06-.071*(j%3)),f(y0),f(y1),
                        3.92 if form=='palm' else 3.78,.094)
            if not far:
                for x in (-1.623,1.623):
                    g.strut(m,post,(x,.19,2.561+slope*1.279),(x,.19+i*1.201,2.581),.131)
        g.block(m,MIST,.0,.19,2.736+1.281*slope,4.013,.172,.107)
    else:
        y0,y1=-1.078,1.396
        z0,z1=(2.843,2.657) if form=='lean' else (2.676,3.153)
        g.strut(92,c,(.0,y0,z0),(.0,y1,z1),3.84,.122)
        if not far:
            for x in np.linspace(-1.861,1.861,15):
                g.strut(-91,MIST,(x,y0,z0+.061),(x,y1,z1+.061),.026,.042)
    return g

def bench():
    g=Shape()
    # Thick working top, foot rail, handed drawer bank and underside fixings.
    g.block(91,DARK,.04,.689,.445,2.79,.439,.829)
    g.block(87,CEDAR,.04,.663,.898,2.921,.515,.097)
    g.block(-90,BRASS,.04,.402,.899,2.945,.023,.027)
    for i in (-1.,1.):
        x=1.283*i
        g.block(91,STEEL,x,.644,.44,.124,.395,.886)
        g.block(-90,BRASS,x,.47,.129,.183,.086,.035)
    for j in range(4):
        z=.207+.175*j
        g.block(-87,tone(NUT,1.+j*.077),.689,.454,z,.863,.066,.156)
        g.block(-90,BRASS,.677,.406,z,.18,.052,.028)
    g.block(-91,MIST,-.527,.447,.478,1.143,.078,.586)
    for x in (-.978,-.113):
        g.block(-91,STEEL,x,.393,.428,.045,.11,.186)
    g.pole(-91,STEEL,(-1.18,.316,.161),(1.18,.316,.161),.031,n=6)
    for x in (-1.383,1.383):
        g.block(-91,BLACK,x,.482,2.294,.16,.314,.141)
        g.block(-110,LAMP,x,.401,2.208,.127,.159,.032)
    return g

def timetable(g):
    # Sailing board, six destinations in separate slots, analogue clock,
    # printed stubs and ticket guillotine on the ledge.
    g.block(-91,DARK,-.245,.865,1.668,1.722,.114,.97)
    for i in range(6):
        h=1.348+i*.128
        g.block(-91,STEEL,-.251,.794,h,1.637,.02,.101)
        for j,w in enumerate((.336,.224+(i%3)*.089,.179,.228)):
            x=-.839+j*.398
            g.block(-119,PAPER if j<3 else SAFETY,x,.774,h,w,.029,.039)
    # Fitted clock face looking out toward the road at -Y.
    for mat,col,r,y in ((91,DARK,.341,.856),(119,CREAM,.301,.79)):
        g.pole(-mat,col,(1.032,y,1.786),(1.032,y-.069,1.786),r,n=16)
    for j in range(12):
        x=1.032+.26*cos(j*pi/6)
        z=1.786+.26*sin(j*pi/6)
        g.block(-91,BLACK,x,.718,z,.014,.033,.032)
    for x,z in ((.91,1.856),(1.112,1.612)):
        g.strut(-91,DARK,(1.032,.68,1.786),(x,.68,z),.025)
    g.block(-91,STEEL,.533,.678,1.061,.304,.271,.239)
    g.block(-91,BLACK,.54,.536,1.09,.237,.019,.037)
    g.strut(-119,PAPER,(.52,.526,1.089),(.52,.416,.988),.181,.009)

def scale(g):
    # Platform scale with framed dial, suspended basket and spring.
    x=-.722
    g.block(-91,TEAL,x,.669,1.01,.472,.342,.126)
    g.drum(-91,STEEL,x,.683,1.039,.099,.256,8)
    g.lathe(-91,MIST,(x,.68,1.259),[(.02,-.07),(.198,-.06),(.336,.084),(.312,.1),(.195,-.032),(.0,-.041)],12)
    for color,r,y in ((TEAL,.123,.503),(CREAM,.105,.455)):
        g.pole(-91,color,(x,y,1.119),(x,y-.037,1.119),r,n=14)
    g.strut(-91,COPPER,(x,.398,1.119),(x+.069,.398,1.17),.012)
    g.pole(-90,BRASS,(.771,.798,2.319),(.771,.798,1.642),.013,n=6)
    g.drum(-91,DARK,.771,.789,1.578,.061,.339,8)
    for dx in (-.214,.214):
        g.strut(-91,STEEL,(.771,.791,1.573),(.771+dx,.746,1.208),.021)
    g.block(-91,BRONZE,.771,.746,1.209,.548,.311,.038)
    # Inspection forms with an indigo pencil.
    g.block(-119,PAPER,.07,.583,.958,.372,.286,.025)
    g.block(-91,TEAL,.18,.612,.983,.02,.171,.023,.295)

def parcels(g):
    # Slotted parcel bins contain cartons of different heights. Tape,
    # folded labels and open gaps break up the silhouettes.
    for row in range(3):
        z=.95+row*.366
        g.block(-87,NUT,.0,.769,z,2.638,.331,.035)
        for j in range(6):
            x=-1.294+j*.517
            g.block(-87,CEDAR,x,.766,z+.179,.044,.296,.366)
            if j>=5 or (j+row*2)%4==1:continue
            h=.138+.061*((j*2+row)%4)
            d=.266+.042*(j%2)
            g.block(-119,tone(ASH,.65+.21*((row+j)%3)),x+.255,.728,z+h*.5+.016,.401,d,h)
            g.block(-119,CREAM,x+.255,.725-d*.5,z+h*.5+.019,.046,.015,h)
            g.block(-119,PAPER,x+.357,.713-d*.5,z+h*.5+.042,.113,.012,.068)
    g.block(-91,STEEL,.0,.776,2.058,2.631,.32,.043)
    g.block(-91,DARK,-1.376,.634,1.185,.137,.192,.433)
    g.block(-110,GLAZE,-1.376,.531,1.213,.095,.012,.102)

def linegear(g):
    # Rope reel and capstan, orange life ring and grab line.
    for side in (0,1):
        x=-.76+side*.624
        g.drum(-91,DARK,x,.658,.949,.205,.032,12)
        for j in range(6):g.drum(-89,tone(ASH,1.-.035*j),x,.658,.971+j*.041,.169,.039,12)
        g.drum(-91,STEEL,x,.658,1.203,.218,.031,12)
        g.drum(-90,BRASS,x,.658,1.235,.073,.092,10)
    for j in range(20):
        def pos(t):
            return (.757+.364*cos(t),.743,1.631+.364*sin(t))
        g.pole(-96,WHITE if j%5==0 else srgb('ef5c32'),pos(j*pi/10.),pos((j+1)*pi/10.),.074,n=7,cap=False)
    for side in (-1.,1.):
        g.strut(-89,CREAM,(.757,.694,2.),(.757+.451*side,.585,1.788),.033)

def supplies(g,emergency):
    g.block(-91,BLACK,-.042,.875,1.614,2.498,.064,1.23)
    for i in range(8):
        x=-1.128+.147*i
        j=i%3
        g.strut(-91,STEEL,(x,.779,1.269),(x,.773,1.931-j*.14),.037+.003*i,.028)
        g.block(-91,SAFETY if i%2 else COPPER,x,.757,1.256,.059,.112,.202)
        g.block(-91,STEEL,x,.83,1.492,.077,.186,.043)
    if emergency:
        g.block(-91,srgb('ab3021'),.627,.641,1.835,.841,.274,.619)
        for d in (-1.,1.):
            g.block(-119,SAFETY,.64+d*.088,.488,1.819,.053,.029,.296,-d*.118)
            g.block(-119,SAFETY,.642,.465,1.83,.326,.047,.059)
        for i in (0,1):
            x=.426+.438*i
            g.drum(-91,WHITE,x,.641,.953,.125,.371)
            g.drum(-91,COPPER,x,.641,1.247,.13,.079)
            g.drum(-91,STEEL,x,.641,1.327,.049,.063)
    else:
        for row in range(4):
            x=.266+.281*row
            z=1.394+.069*(row%2)
            g.drum(-91,BRONZE,x,.656,.946,.082,z-.941)
            g.drum(-91,BLACK,x,.656,z,.117,.103)
            g.strut(-91,MIST,(x,.455,z-.08),(x+.13,.747,z+.362),.039)
        g.block(-91,COPPER,.742,.827,2.001,1.06,.156,.152)

def interior(trade):
    a=Shape()
    if trade=='ferry':timetable(a)
    elif trade=='post':parcels(a)
    elif trade=='rope':linegear(a)
    elif trade=='scale':scale(a)
    elif trade in ('rescue','tools'):supplies(a,trade=='rescue')
    else:raise ValueError(trade)
    return a

def install(q,slot):
    from outfittings import furnish
    form,color,trade=STANDS[slot.route]
    p=q.shift(DESK_X,DESK_Y,.0)
    tint=srgb(color)
    enamel=tone(tint,1.791)
    for far in (False,True):
        p.model(('stand',form,far),lambda:shelter(form,far),
                k=11 if far else 10,tint=enamel,hard=not far,flag=int(far))
    p.model('service desktop',bench,k=10)
    p.model(('tools',trade),lambda:interior(trade),k=13,hard=False,dry=True)
    # A deep fascia, rivets, and a separately switched luminaire.
    w=2.81
    a=Shape()
    a.block(91,DARK,.0,-.901,2.445,w+.164,.146,.458)
    for x in (-w*.5,w*.5):
        a.block(-90,BRASS,x,-.993,2.441,.043,.059,.412)
    a.block(-110,LAMP,.0,-.838,2.207,w*.81,.056,.034)
    p.model('service fascia',lambda:a,k=10)
    furnish(p,slot.route)
    return p
