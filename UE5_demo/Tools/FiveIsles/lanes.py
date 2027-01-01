"""Small lanes, drying courts and gardens inside the measured rights of way.
Pavement, thresholds and steps meet in metres. Exterior clutter goes on the
two shoulders. It never consumes a door swing, the approach or staff aisle.
"""
from civic import *
from gardens import Nursery
from neighbourhoods import QUARTERS
from random import Random

COAL=srgb('494949')
GRAIN=srgb('b18b5c')
BUFF=srgb('bfad98')
CINNABAR=srgb('c55437')
CHALK=srgb('e6e3d9')
BASKET=srgb('966344')
ZINC=srgb('7d8182')
EARTH=srgb('5b4738')
CLAY=srgb('aa6747')
CABLE=srgb('30343a')

def bollard(lit,profiles):
    a=Shape()
    base=(GALV,COAL,SEAL,SLATE)[profiles]
    a.drum(91,base,0.,0.,-.31,.121,1.18,8,top=.097)
    a.drum(91,tone(base,.86),0.,0.,.028,.179,.167,8)
    for h in (.56,.77):a.drum(-91,GALV,0,0,h,.122,.043,9)
    if lit:
        a.drum(-123,LAMP,0.,0.,.568,.086,.236,10)
        for side in (-1,1):
            a.block(-91,base,side*.094,0,.679,.021,.039,.249)
        a.drum(91,base,0.,0.,.791,.124,.064,10,top=.074)
    else:
        a.drum(-91,AMBER,0.,0.,.643,.107,.077,9)
        a.drum(-91,CINNABAR,0.,0.,.72,.107,.035,9)
    return a

def grate(v):
    a=Shape()
    w=.46+.051*(v%3)
    a.block(-92,SLATE,0.,0.,0.,w+.14,.869,.016)
    a.block(-92,BLACK,0.,0.,.009,w,.748,.01)
    for i in range(10):
        a.block(-91,GALV,0.,.34-i*.076,.017,w,.026,.013)
    for i in (-1.,1.):
        a.drum(-91,GALV,w*.547*i,.388,.008,.017,.01,7)
    return a

def passage(center,lane,g):
    p=center.shift(lane.x,lane.y,theta=lane.axis*pi*.5)
    w=lane.size;d=lane.length
    q=QUARTERS[lane.key]
    v=lane.key*127+lane.number
    town=q.numbers>=9
    freight=q.gardens=='freight'
    country=q.gardens in ('field','grain','fruit','needle','woodlot','stone','wind')
    tropical=DIST[lane.key].coast=='S'
    m=103 if country else 82 if not freight else 81
    c=(srgb('96826d') if country else ALLEY if freight else
       srgb('bcaa8f') if tropical else srgb('706e69') if town else srgb('827f79'))
    # Keep the outer 0.45 m flush with every front walk. At the junction
    # a row of dropped kerbs gives a level crossing into the main pavement.
    a=Shape()
    a.block(m,c,0,d*.5,-.637,w+.021,d+.046,1.442)
    for side in (-1,1):
        edge=(w*.5-.208)*side
        a.block(81,tone(c,.86),edge,d*.5,.011,.391,d,.171)
        a.block(-92,COAL,edge-side*.197,d*.5,.088,.065,d,.013)
        if town:
            for j in range(math.floor(d/3.41)):
                a.block(-81,ZINC,edge,1.71+3.41*j,.1,.353,.025,.01)
        if town or freight:
            for i in range(3):
                a.block(-81,CHALK,side*(w*.5-.84),1.31+i*.42,.09,.179,.287,.014)
        if country:
            for j in range(2):
                a.block(-103,tone(c,.94+j*.047),side*(.676+.255*j),d*.5,.088,.248,d,.014)
    if town and not freight:
        for i in range(7):
            a.block(-81,BUFF,(i-3)*(w-.92)/7,1.056,.089,(w-.92)*.087,1.31,.013)
    if not country:
        for j in range(1,math.floor(d/5.64)+1):
            a.block(-92,tone(c,.836),0,j*5.64,.086,w-.82,.021,.009)
    p.put(a)
    p.parcel(0,d*.5,w+.21,d+.32,1)
    if not country:
        for i in (-1,1):
            for j in np.arange(4.79,d-2,16.4):
                p.model(('drain',v%3),lambda:grate(v),i*(w*.5-.842),j,.096,k=10,hard=False)
    for yolk in (2.741,d-.396):
        for sign in (-1,1):
            lit=not freight and yolk>4
            p.model(('post-end',lit,v%4),lambda:bollard(lit,v%4),
                    sign*(w*.5-.177),yolk,.093,k=10)
    # Backstop: a low sandstone bench and trees in the last strip.
    back=p.shift(y=d+.883)
    if q.numbers>=6:
        a=Shape()
        a.block(103,SLATE,0.,.147,-.481,w-.419,1.041,1.703)
        a.block(85,BUFF,0.,-.098,.389,w-.229,.749,.119)
        a.block(100,EARTH,0.,.504,.389,w-.684,.485,.072)
        back.put(a)
        g.ground(back,lane.key,0,.481,w-.712,.343,int(w*4),.41,v)
    else:
        g.tree(back,0,0,lane.key,v,True,narrow=True)
        g.ground(back,lane.key,0.,0.,w-.36,1.16,12,0.,v)
    back.parcel(0,.174,w,1.624,4)
    label='lane'+str(lane.key)+'x'+str(lane.number)
    p.checkpath(label,[(0.,.65,.081),(0.,d-1.08,.081)],step=1.294)
    p.shot(label,.0,2.164,.089,90,-4,hour=16.07)

def lampstand(colour,design):
    a=Shape()
    a.drum(91,colour,0,0,-.284,.094,3.719,9,top=.063)
    a.drum(91,colour,0,0,-.129,.199,.613,10,top=.131)
    if design:
        for j in range(3):a.drum(-90,BRASS,0.,0.,.31+.081*j,.113,.031,9)
        a.drum(-91,colour,0.,0.,3.197,.23,.152,8,top=.308)
        # Slot 110 is picked up by StreetEmitters on load. Slot 123
        # only makes the lens itself glow.
        a.drum(-110,LAMP,0.,0.,3.336,.217,.471,8,top=.28)
        for dx in (-1.,1.):
            for dy in (-1.,1.):
                a.pole(-91,colour,(dx*.161,dy*.161,3.317),(dx*.214,dy*.214,3.796),.02,n=5)
        a.drum(91,colour,0.,0.,3.779,.392,.223,8,top=.088)
        a.drum(-90,BRASS,0,0,4.,.047,.128,7)
    else:
        a.block(91,colour,0.,-.379,3.368,.258,1.019,.124)
        a.block(-110,LAMP,0.,-.552,3.301,.157,.621,.041)
        a.strut(91,colour,(0.,0.,2.693),(0.,-.466,3.314),.074,.073)
    return a

def hinged_box(v):
    a=Shape()
    body=[GALV,DENIM,PLUM,FOREST][v%4]
    column=ASH if v%2 else CEDAR
    a.block(87,column,0.,0.,.39,.12,.139,1.552)
    a.block(87,column,0.,-.114,1.054,.135,.519,.079)
    a.strut(87,column,(0.,0.,.754),(0.,-.278,1.052),.078,.084)
    a.block(91,body,0.,-.152,1.19,.356,.449,.241)
    for i in range(7):
        a.strut(91,body,(.179*cos(pi*i/7),-.152,1.311+.179*sin(pi*i/7)),
                   (.179*cos(pi*(i+1)/7),-.152,1.311+.179*sin(pi*(i+1)/7)),.468,.016)
    for sign in (-1,1):
        a.pole(91,body,(0.,-.152+sign*.224,1.311),(0.,-.152+sign*.242,1.311),.18,n=14)
    a.block(-92,BLACK,0.,-.403,1.327,.261,.031,.029)
    a.block(-91,CINNABAR,.2,-.12,1.438,.026,.03,.41)
    a.block(-91,CINNABAR,.2,-.041,1.58,.028,.176,.104)
    a.block(-91,BRASS,0.,-.407,1.177,.193,.017,.077)
    return a

def terrace_chair(v):
    a=Shape()
    c=FABRIC[v%6]
    for side in (-1,1):
        for flip in (-1,1):
            a.strut(91,GALV,(side*.233,flip*.27,.0),(side*.233,-flip*.26,.465),.043,.051)
        a.strut(91,GALV,(side*.244,.191,.312),(side*.244,.339,.954),.042,.046)
        a.block(87,ASH,side*.251,.013,.63,.075,.564,.044)
    a.block(96,c,0,0,.471,.474,.516,.052)
    for j in range(4):a.strut(96,tone(c,1.+.12*(j%2)),((j-1.5)*.124,.227,.475),
                                ((j-1.5)*.124,.337,.917),.124,.041)
    return a

def parasol(v):
    a=Shape()
    c=[CLAY,TEAL,PLUM,FELT,SAFFRON,DENIM][v%6]
    a.drum(85,GREY,0,0,-.127,.37,.293,9,top=.241)
    a.drum(91,GALV,0,0,0.,.039,2.542,9)
    for j in range(12):
        def corner(t,h):return (1.611*cos(t*pi/6),1.611*sin(t*pi/6),h)
        cloth=c if j%3 else tone(CREAM,.846)
        u=corner(j,2.246);b=corner(j+1,2.246)
        a.face(96,cloth,[(0.,0.,2.654),u,b])
        a.face(-96,cloth,[b,u,(0.,0.,2.647)])
        a.face(-96,cloth,[u,corner(j,2.094),corner(j+1,2.094),b])
        a.pole(-91,GALV,(.0,.0,2.611),u,.016,n=5)
        if j%2:a.strut(-91,GALV,(0.,0.,2.156),(u[0]*.574,u[1]*.574,2.401),.019,.027)
    a.drum(-91,BRASS,0,0,2.604,.069,.139,8)
    return a

def cafe(q,v,shade):
    t=Shape()
    t.drum(91,GALV,0.,0.,.0,.329,.038,10)
    t.drum(91,SLATE,0.,0.,.034,.062,.693,10)
    t.drum(85,CREAM,0.,0.,.711,.493,.077,18)
    t.drum(90,BRASS,0.,0.,.702,.504,.029,18)
    for sign in (-1,1):
        yy=sign*.227
        t.drum(85,WHITE,0.,yy,.753,.098,.026,11)
        t.drum(-85,WHITE,0.,yy,.772,.063,.116,10,top=.072)
        t.drum(-92,NUT,0.,yy,.887,.061,.006,10)
        t.pole(-85,CREAM,(.052,yy,.788),(.097,yy,.834),.012,n=6)
        t.pole(-85,CREAM,(.097,yy,.834),(.053,yy,.877),.012,n=6)
    q.put(t)
    for flip in (-1,1):
        q.model(('veranda',v%6),lambda:terrace_chair(v),-.07,flip*.92,0.,pi if flip<0 else .0,k=10)
    if shade:q.model(('umbrella',v%6),lambda:parasol(v),k=10)

def orchard_plot(p,v,k,width,depth,nursery):
    # Trellis along the outer edges, a real gap opposite the toolshed wall.
    trim=WOOD[v%5]
    q=p.shift(y=depth*.5)
    a=Shape()
    x=.461*width
    for i in (-1.,1.):
        for j in (-1.,1.):
            a.block(87,trim,i*x,j*depth*.446,.827,.128,.13,2.187)
        a.block(87,trim,i*x,.0,1.917,.138,depth*.976,.131)
        for n in range(3):
            a.block(87,tone(trim,.741),i*x,0,.327+n*.418,.058,depth*.916,.107)
        a.block(88,CEDAR,i*(x-.463),0,.104,.929,.795*depth,.281)
        a.block(-100,EARTH,i*(x-.463),0,.244,.807,.786*depth,.058)
        nursery.ground(q,k,i*(x-.463),0,.77,depth*.75,12,.256,3)
    for j in range(6):
        y=depth*.174*(j-2.5)
        a.block(87,ASH,.0,y,2.007,width,.089,.136)
        for n in range(3):
            t=(n+j*3+v)%7
            a.block(-91,CABLE,(t/8-.42)*width,y,1.857,.013,.014,.324)
            a.globe(-96,(RED,LEAF,SAFFRON)[t%3],((t/8-.42)*width,y,1.632),.081,n=6,high=1.21,rows=3)
    q.put(a)
    q.parcel(0,0,width,depth,4)

def coldframe(q):
    a=Shape()
    a.block(87,CEDAR,0.,0.,.113,2.197,1.38,.318)
    a.block(-100,EARTH,0.,0.,.276,2.054,1.261,.032)
    for side in (-1.,1.):
        a.block(87,ASH,side*1.023,0.,.412,.09,1.45,.55)
        a.block(87,ASH,.0,side*.651,.499+side*.156,2.217,.098,.459+side*.302)
    for x in (-1.,0.,1.):
        a.strut(87,CREAM,(x,-.705,.538),(x,.705,.939),.074,.046)
    a.strut(111,GLAZE,(-.50,-.703,.538),(-.50,.704,.939),.961,.029)
    a.strut(111,GLAZE,(.50,-.351,1.796),(.50,.705,.939),.961,.029)
    for x in (.023,.977):
        a.strut(87,CREAM,(x,-.351,1.796),(x,.705,.939),.074,.046)
    for y,z in ((-.351,1.796),(.705,.939)):
        a.block(87,CREAM,.50,y,z,1.045,.072,.047)
    a.pole(91,GREY,(.993,-.421,.621),(.993,-.311,1.74),.014,n=6)
    q.put(a)


def wicket(p,x,width,skin,finish,v):
    # Continuous border on each side with a clear carriage opening.
    y=0.
    a=Shape()
    if skin=='wall':
        a.block(103,finish,x,y,.341,width,.236,1.137)
        a.block(81,BUFF,x,y,.914,width+.115,.301,.106)
        for sign in (-1.,1.):
            u=x+(width*.5-.068)*sign
            a.block(103,finish,u,y,.509,.414,.414,1.532)
            a.block(81,BUFF,u,y,1.239,.461,.487,.106)
            a.block(91,ZINC,u,y,1.334,.321,.307,.074)
            a.block(-123,LAMP,u,y,1.447,.236,.265,.172)
            a.block(91,SLATE,u,y,1.552,.344,.328,.052)
    elif skin=='wire':
        for u in np.linspace(x-width*.5,x+width*.5,1+math.ceil(width/2.41)):
            a.drum(91,COAL,u,y,-.278,.045,1.518,7)
            a.drum(-91,ZINC,u,y,1.231,.058,.046,7)
        for z in (.28,.691,1.073):
            a.block(91,GALV,x,y,z,width,.037,.033)
        for i in range(math.floor(width/.421)):
            a.block(-92,COAL,x-width*.5+.209+i*.421,y,.671,.014,.025,.816)
    else:
        # Broad cap rail at resting height. Local carpenter's board ends
        # alternate on weathered fences, and stay square on painted versions.
        rails=max(2,math.ceil(width/2.719))
        for u in np.linspace(x-width*.5,x+width*.5,rails+1):
            a.block(87,finish,u,y,.486,.13,.15,1.512)
        for z in (.253,.904):
            a.block(87,tone(finish,.846),x,y,z,width,.107,.127)
        if skin=='lattice':
            for h in range(rails):
                u=x-width*.5+h*width/rails
                for sign in (-1.,1.):
                    a.strut(87,finish,(u,-.047*sign,.307),(u+width/rails,-.047*sign,.848),.085,.087)
        else:
            count=round(width/.247)
            for i in range(count):
                u=x+width*((i+.5)/count-.5)
                top=1.174-.106*((i+v)%3) if skin=='old' else 1.145
                a.block(87,tone(finish,.917+.056*((v*7+i)%4)),u,-.079,top*.5,.178,.063,top)
                a.strut(-87,finish,(u,-.079,top-.011),(u-.083,-.079,top+.083),.068,.061)
    p.put(a)

def dry(q,v,width):
    # Paired cedar props, two taut washing lines and individual hems.
    a=Shape();x=width*.5
    for flip in (-1.,1.):
        a.drum(87,ASH,flip*x,.0,-.313,.067,2.493,8)
        a.block(87,CEDAR,flip*x,0.,2.128,.121,1.267,.133)
        a.strut(87,ASH,(flip*x,.0,1.483),(flip*x,.438,2.116),.06,.079)
    for j in (-1,1):
        y=j*.53
        a.block(-91,SLATE,0.,y,2.144,width,.011,.011)
        for i in range(math.floor(width/.824)-1):
            u=-x+(.963+.813*i)
            if (v+i+2*j)%5==0:continue
            tone0=FABRIC[(j+v+i)%len(FABRIC)]
            h=.616+.113*((v+j+i)%5)
            for n in range(4):
                x1=u+(n-1.5)*.163
                a.strut(-96,tone(tone0,.846+.043*n),(x1,y,2.137),(x1,y-.115-.079*cos(n*2.),2.132-h),.179,.027)
            a.block(-96,tone(tone0,1.271),u,y-.134,2.166-h,.639,.029,.047)
            for f in (-.216,.216):a.block(-87,ASH,u+f,y,2.15,.027,.033,.12)
    q.put(a)

def serviceyard(p,deed,yard,v):
    k=deed.key
    back=deed.garden
    w=deed.width
    d=deed.depth
    side=deed.lean
    town=QUARTERS[k].numbers>=10
    farm=deed.plan=='farm' or QUARTERS[k].gardens in ('grain','field','woodlot','fruit')
    if back<2.69:return
    p.parcel(0,d+back*.5,w,back,4)
    z=p.shift(0,d+back*.5)
    # Every private boundary is inside the surveyed lot on all sides. Skip
    # solid back walls on the densest blocks for alley-to-alley walk through.
    if back>=5.985 and farm:
        a=z.shift(-side*(w*.5-2.583))
        orchard_plot(a.shift(0,-back*.312),v,k,4.091,back*.624,yard)
        coldframe(z.shift(side*2.09,-back*.101))
        yard.ground(z,k,side*2.09,-back*.101,1.843,.992,8,.292,2)
        if w>14:yard.tree(z,side*(w*.5-1.276),.251,v=v,k=k,small=True)
    elif back>4.13 and v%3!=1 and not town:
        span=min(w*.439,5.327)
        dry(z.shift(-side*w*.188,.42),v,span)
        yard.tree(z,side*(w*.5-1.514),back*.14,k,v,True,narrow=True)
        make(z,'basket',span*.52*side,.0,var=v,k=10)
    elif v%5!=0:
        for sign in (-1,1):
            if sign<0 and v%4==3:continue
            u=(w*.5-1.415)*sign
            y=back*.206
            yard.tree(z,u,y,k,17*v+sign,True,narrow=back<4.51)
            yard.ground(z,k,u,y,2.056,back*.391,6,flavour=v)
    if back>4.18 and v%3!=1:
        wicket(z.shift(0,back*.5-.28),0.,w,'lattice' if farm else 'wire',WOOD[v%8],v)

def fronts(p,deed,plants):
    k=deed.key;v=deed.bias
    w=deed.width;d=deed.depth;reach=deed.reach
    district=QUARTERS[k]
    shop=deed.person<2
    board=deed.skin in ('pier','stilt','hut','timber','rust','shell','palapa')
    port=district.gardens in ('freight','port','wharf')
    city=district.numbers>=9
    side=deed.lean
    layout=deed.plan
    col=WOOD[v%8] if board or not city else CREAM
    u=w*.5-1.242
    strip=reach-1.139
    if deed.raised:
        # Fill the cut at the road edge and carry both garden and paving
        # at sidewalk grade. Existing terrain and water profiles stay put.
        cover=Shape()
        palette=GREY if port else SAND if board else BUFF
        spread=w+.734
        length=d+reach+deed.garden-.24
        cover.block(103,COAL,0.,length*.5-reach,-.712,spread,length,1.354)
        cover.block(82 if city or shop else 103,palette,0.,length*.5-reach,-.063,spread+.046,length,.175)
        for sign in (-1,1):
            edge=sign*(w*.5+.304)
            cover.block(81,SLATE,edge,length*.5-reach,-.611,.264,length,1.194)
            cover.block(81,BUFF,edge,length*.5-reach,.006,.284,length,.074)
        if city or shop:
            for j in range(1,1+int(reach/1.413)):
                cover.block(-81,tone(palette,.71),0.,-j*1.413,.026,w+.48,.023,.012)
        p.put(cover)
        p.parcel(0.,length*.5-reach,spread+.19,length,4)
    # A recessed entry and a bracketed letter box leave room for the door
    # apron even on the 4 m streets. Nothing at y < -reach lies in this lot.
    if not shop and layout!='yard':
        if reach>6.224 and v%4!=3:
            kind='old' if board else 'wall' if city or layout=='terrace' else 'lattice' if v%4 else 'slat'
            span=w*.5-2.543
            for sign in (-1,1):
                wicket(p.shift(0,-strip),sign*(w*.5-span*.5),span,kind,
                       SLATE if kind=='wall' else col,v+sign)
        if layout!='lantern':
            p.model(('mailbox',v%4),lambda:hinged_box(v),2.102*side,-reach+1.474,k=10)
        if reach>4.88 and (v%3!=1 or city):
            p.model(('frontlight',city,v%2),lambda:lampstand(SEAL if city else COAL,v%2),
                  -2.682*side,-reach+1.956,0.,pi*.5*side,k=10)
        for sign in (-1,1):
            x=sign*u
            if reach>5.686:
                plants.tree(p,x,-reach+2.913,k,v+sign,reach<8.8 or w<12.2,narrow=True)
            elif reach>4.7 and sign!=side:
                plants.pins(p,x,-reach+2.36,'Heath',.731,height=.752)
            if abs(x)>3.363:
                plants.ground(p,k,x,-reach*.49,min(w*.5-3.542,1.737),max(.41,reach-4.627),6,.0,v)
            if w>=11.98 and reach>9.028 and sign==side and not (board and layout=='glen'):
                bench=p.shift(sign*(w*.5-2.047),-2.219)
                make(bench,'bench',0.,0.,side*.116,var=v,z=.073,k=10)
                a=Shape()
                a.block(82,BUFF,0,0,-.131,2.512,1.514,.41)
                bench.put(a)
        serviceyard(p,deed,plants,v)
    else:
        al_fresco=layout in ('coffee','noodle','soup','tea','grill','bake','preserve','cellar','dairy')
        for sign in (-1,1):
            occupy=p.shift(sign*(w*.25+1.656),-.5*(reach+1.344))
            if al_fresco and reach>=5.671:
                a=Shape()
                a.block(82,BUFF,0.,0.,-.124,w*.5-3.264,reach-2.63,.403)
                for j in (-1,1):
                    a.block(-81,tone(BUFF,.772),j*(w*.25-1.813),0.,.082,.084,reach-2.611,.023)
                occupy.put(a)
                cafe(occupy.shift(z=.077),v+sign,reach>=8.42 and v%2==0)
            elif layout in ('yard','tyre','salvage','tool','sail') and reach>6.22:
                make(occupy,'supply' if sign==side else 'crate',0.,0.,sign*pi*.5,var=v,k=10)
                if reach>7.4:make(occupy,'crate',0.,1.682,sign*.198,var=v+3,k=10)
            elif w>12.144:
                a=Shape()
                a.block(103,SLATE,0.,0.,.159,w*.5-4.031,1.312,.894)
                a.block(81,CREAM,0.,0.,.594,w*.5-3.953,1.38,.093)
                a.block(100,SOIL,0.,0.,.647,w*.5-4.281,1.131,.037)
                occupy.put(a)
                plants.ground(occupy,k,.0,.0,w*.5-4.386,.94,14,.66,v)
                if reach>6.25:
                    plants.tree(occupy,0.,0.,k,v+sign,True,.656,narrow=True)
                else:plants.pins(occupy,0.,0.,'Heath',.581,.663,.638)
        if shop and w>17.6 and reach>6.01:
            p.model(('frontlight',True,0),lambda:lampstand(SEAL,0),
                    3.969*side,-reach+1.237,.0,side*pi*.5,k=10)
    for sign in (-1,1):
        p.parcel(sign*(w*.25+1.069),-reach*.5,w*.5-2.116,reach-.89,4)

def outside(center,k,deeds,roads,nursery):
    for road in roads:passage(center,road,nursery)
    for p in deeds:
        spot=center.shift(p.x,p.y,theta=p.axis*pi*.5)
        fronts(spot,p,nursery)
        if p.person in (0,2):
            r=1 if p.axis%2 else -1
            spot.shot(str(p.code)+'_front',r*p.width*.537,-p.reach-1.37,.067,
                      90+33*r,-3,hour=7.93 if p.person else 13.781)
            spot.shot(str(p.code)+'_walk',r*p.width*.49,-p.reach-.901,.087,
                      90+58*r,2,hour=19.84)

