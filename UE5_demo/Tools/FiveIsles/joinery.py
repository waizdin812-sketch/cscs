"""Locally-built furniture for the new streets. One model per cutting list.
Centres on the floor, fronts face -Y. Soft goods, crockery and hardware
are decorative. Frames and carcasses are solid and testable in the game.
"""
from parcels import *
from hearth import hutch

PAINT=(DENIM,TEAL,COPPER,PLUM,LEAF,srgb('8d4e41'),srgb('527970'),srgb('475261'),srgb('dbb678'))
WOOD=(NUT,ASH,CEDAR,srgb('634835'),srgb('a36b44'),srgb('af9172'),srgb('aa865d'),srgb('694438'))
FABRIC=(srgb('686750'),srgb('827575'),srgb('b99473'),srgb('725544'),srgb('386979'),srgb('485061'),srgb('863e46'),srgb('7f6957'))
def loft(m,kind,c,x,y,z,w,d,rise,r=.04,steps=4):
    # Rolled edges and separately lifted corners for bedding, bench cushions
    # and the sprung pad of a dining chair. Flat base, convex top.
    r=min(r,rise*.38,min(w,d)*.16)
    rings=[]
    for cut,h in ((r,0),(.22*r,.4*r),(0,r),(0,rise-r),(.27*r,rise-.28*r),(r,rise)):
        coords=[]
        for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for theta in np.linspace(j*pi/2,(j+1)*pi/2,steps):
                coords.append((x+a*(w*.5-r)+(r-.91*cut)*cos(theta),y+b*(d*.5-r)+(r-.91*cut)*sin(theta),z+h))
        rings.append(coords)
    pos=m.start(kind)
    for top,low in zip(rings[1:],rings):
        for j in range(len(low)):m.face(kind,c,[low[j-1],low[j],top[j],top[j-1]])
    m.face(kind,c,rings[0][::-1]);m.face(kind,c,rings[-1])
    m.curve(kind,pos,.58)

def drink(m,x,y,z,cat=0):
    if cat%3==1:
        m.lathe(-89,PAPER,(x,y,z),[(0,0),(.079,0),(.122,.027),(.118,.031),(.084,.014),(0,.014)],n=15)
        for i in range(4):
            m.globe(-117,(BRONZE,ASH,COPPER,LEAF)[i],(x+.044*cos(i*1.5),y+.044*sin(i*1.5),z+.034),.037,8,high=.57,rows=3)
    elif cat%3==2:
        m.lathe(-114,PAINT[cat%len(PAINT)],(x,y,z),[(.035,0),(.043,.009),(.043,.174),(.02,.214),(.02,.278)],n=10)
        m.drum(-96,CREAM,x,y,z+.036,.044,.09)
        m.drum(-91,DARK,x,y,z+.254,.022,.024)
    else:
        m.lathe(-89,PAPER if cat==0 else MIST,(x,y,z),[(.033,0),(.044,.01),(.05,.099),(.044,.099),(.041,.075)],n=11)
        m.drum(-117,NUT,x,y,z+.073,.043,.004)
        points=[(x+.047+.031*cos(t),y,z+.05+.029*sin(t)) for t in np.linspace(-pi/2,pi/2,7)]
        for u,v in zip(points,points[1:]):m.pole(-89,PAPER,u,v,.007,n=6,cap=False)
def book(a,x,y,z,height,width,colour,vertical=True):
    if vertical:
        a.block(-115,colour,x,y,z+height*.5,width,.218,height)
        a.block(-96,PAPER,x,y+.006,z+height*.5,width-.012,.21,height-.015)
        for r in (.016,height-.027,height-.037):a.block(-90,BRASS,x,y-.11,z+r,width*.88,.002,.004)
    else:
        a.block(-96,PAPER,x,y,z+width*.5,height,.165,width)
        for r in (.0,width):a.block(-115,colour,x,y,z+r,height+.012,.179,.006)
        a.block(-115,colour,x,y-.09,z+width*.5,height+.012,.013,width+.005)
def fitting(style,var=0):
    a=Shape();hue=PAINT[var%len(PAINT)];grain=WOOD[var%len(WOOD)];cloth=FABRIC[var%len(FABRIC)]
    rng=np.random.default_rng(6300+var)
    steel=(91,DARK);birch=(112,grain)
    if style in ('stool','chair','bent','school','dine'):
        back=style!='stool'
        mm,tint=steel if style in ('bent','school') else birch
        for i in (-1,1):
            for j in (-1,1):
                a.strut(mm,tint,(i*.201,j*.192,0),(i*.175,j*.166,.434),.036,.045)
                a.block(-91,RUBBER,i*.2,j*.191,.014,.042,.046,.028)
            a.block(-mm,tint,0,i*.169,.394,.35,.025,.066)
            a.block(-mm,tint,i*.186,0,.177,.025,.35,.031)
            if back:a.strut(mm,tint,(i*.177,.16,.395),(i*.179,.255,.92),.032,.044)
        a.block(87,grain,0,0,.436,.457,.443,.039)
        if back:
            if style in ('chair','school'):
                for k in range(2):
                    a.block(mm,tint,0,.207+.024*k,.727+.129*k,.411,.035,.094)
                if style=='school':
                    for j in (-1,1):a.drum(-91,GREY,j*.145,.18,.879,.006,.021)
            elif style=='bent':
                for j in (-1,0,1):a.strut(-91,hue,(j*.103,.163,.444),(j*.106,.242,.897),.018,.013)
                a.block(112,grain,0,.24,.886,.445,.048,.072)
            else:
                loft(a,97,cloth,0,.206,.602,.462,.071,.35,.018)
            if style in ('bent','dine'):loft(a,-97,cloth,0,-.011,.456,.436,.395,.056,.025)
        else:a.strut(-mm,tint,(-.172,.0,.177),(.172,.0,.177),.026)
    elif style in ('meal','bench','desk','repair','drawing','wash'):
        w,d,h=(1.94,.88,.767) if style=='meal' else (1.68,.684,.778)
        if style=='bench':w,d,h=1.63,.41,.46
        if style=='wash':w,d,h=1.31,.55,.838
        mm,tint=steel if style in ('repair','wash','drawing') else birch
        for i in (-1,1):
            for j in (-1,1):
                a.block(mm,tint,i*(w*.5-.096),j*(d*.5-.082),(h-.05)*.5,.062,.062,h-.05)
            a.block(mm,tint,i*(w*.5-.096),0,.174,.046,d-.15,.062)
            a.block(mm,tone(tint,.87),0,i*(d*.5-.082),h-.091,w-.238,.044,.086)
        if style!='desk':a.block(mm,tint,0,0,.172,w-.174,.036,.072)
        a.block(87 if style!='wash' else 89,grain if style!='wash' else WHITE,0,0,h-.03,w,d,.06)
        for j in range(1,4):
            a.block(-87,tone(grain,.64),0,-d*.5+j*d*.25,h+.001,w-.006,.004,.002)
        if style=='meal':
            if var%3==2:a.block(-96,hue,0,.0,h+.003,.406,d+.045,.005)
            for i in (-1,1):
                drink(a,.503*i,-.21,h+.006,1)
                drink(a,.628*i,.173,h+.006,var%3)
                drink(a,.229*i,.235,h+.006,3)
                a.pole(-90,GREY,(.504*i+.169,-.317,h+.011),(.504*i+.169,-.102,h+.011),.007,n=6)
            drink(a,.0,0,h+.007,2)
        if style=='wash':
            a.lathe(89,PAPER,(.0,.0,h),[(.155,0),(.231,.117),(.225,.127),(.138,.03),(.025,.023)],n=24)
            a.drum(-91,DARK,0,0,h+.019,.032,.007)
            a.pole(-90,GREY,(0,.24,h),(0,.24,h+.258),.016)
            a.pole(-90,GREY,(0,.24,h+.258),(0,.082,h+.258),.017)
            a.pole(91,GREY,(0,0,.05),(0,0,h-.027),.044)
            a.block(-89,hue,-.4,.12,h+.017,.144,.086,.033)
            a.block(-96,cloth,.462,0,h+.011,.217,.56,.022)
            a.block(-96,cloth,.462,-.287,h-.185,.217,.024,.42)
        if style=='desk' and var%5 in (0,3):
            a.block(-96,cloth,.066,.0,h+.009,.813,.423,.016)
            a.block(-96,PAPER,.059,-.051,h+.019,.283,.207,.007,-.071)
            for i in range(6):
                a.block(-96,DENIM,.036,-.013-.021*i,h+.024,.119+.031*cos(i),.006,.003,-.071)
            a.pole(-87,NUT,(.237,-.13,h+.027),(.298,.037,h+.027),.006,n=6)
            for i in range(3):
                book(a,-.592,.076,h+.052*i,.322,.047,PAINT[(var+i*3)%9],False)
            a.drum(-91,BRONZE,.524,.107,h,.148,.046,14)
            a.pole(-91,BRASS,(.523,.107,h+.046),(.598,.153,h+.391),.019)
            a.pole(-91,BRASS,(.598,.153,h+.391),(.389,.041,h+.533),.022)
            a.drum(-91,hue,.388,.04,h+.404,.136,.132,12,top=.079)
            a.drum(-123,LAMP,.388,.04,h+.399,.104,.015,10)
        elif style=='desk' and var%5==2:
            a.block(91,GREY,-.032,-.024,h+.012,.464,.302,.024)
            a.block(-91,DARK,-.032,-.013,h+.026,.413,.109,.007)
            a.block(-91,MIST,-.032,-.116,h+.026,.123,.065,.006)
            a.strut(91,DARK,(-.032,.113,h+.025),(-.032,.185,h+.307),.464,.021)
            a.strut(-118,DENIM,(-.032,.102,h+.044),(-.032,.167,h+.287),.439,.012)
            for j in range(3):
                book(a,.523,.069,h+.036*j,.282,.034,PAINT[4-j],False)
            drink(a,-.536,-.118,h,2)
        elif style=='desk':
            a.block(91,DARK,.002,.131,h+.017,.358,.217,.028)
            a.block(91,GREY,.002,.171,h+.12,.066,.071,.205)
            a.block(91,DARK,0,.124,h+.339,.612,.045,.357)
            a.block(-118,TEAL,0,.098,h+.339,.582,.008,.323)
            for i in range(9):a.block(-118,PAINT[i],-.115,.092,h+.46-i*.024,.18+.104*sin(i),.002,.01)
            a.block(91,BLACK,0,-.153,h+.015,.417,.144,.026)
            for j in range(5):
                for k in range(14):
                    a.block(-114,DARK,k*.028-.183,-.209+j*.026,h+.032,.023,.021,.009)
            a.globe(-91,GREY,(.308,-.155,h+.014),.049,n=12,high=.6)
            drink(a,-.45,-.2,h,0)
            for i in range(3):book(a,-.545,.094,h+.031*i,.254,.029,PAINT[i+var%4],False)
        if style in ('repair','drawing'):
            a.block(-96,TEAL,-.224,-.031,h+.006,.856,.44,.008)
            for j in range(4):
                a.block(-96,PAPER,-.224+j*.02,-.04,h+.014+j*.006,.415,.27,.004,.01*j)
            for i in range(3):a.pole(-91,BRASS,(.13,.16+i*.033,h+.016),(.39,.14+i*.033,h+.016),.01,n=6)
            drink(a,-.739,-.092,h)
            if style=='repair':
                a.block(91,hue,.55,.13,h+.1,.436,.29,.2)
                for j in (-1,1):a.block(-91,DARK,.55+j*.14,-.02,h+.104,.04,.014,.069)
                a.block(91,BLACK,.55,.13,h+.235,.267,.032,.048)
    elif style in ('cot','bunks','single','queen','grand','mattress'):
        width={'grand':2.05,'queen':1.68,'single':1.13}.get(style,.94)
        broad=width>1.15
        industrial=style in ('cot','bunks')
        base,c=steel if industrial else birch
        alone=style=='mattress'
        layers=(.347,1.716) if style=='bunks' else (.347 if industrial else .396,)
        if alone:layers=(.0,)
        if not alone:
            for i in (-1,1):
                for j in (-1,1):a.block(base,c,i*(width*.5-.028),j*.999,layers[-1]*.5+.133,.058,.056,layers[-1]+.266)
                if not industrial:
                    a.block(87,tone(grain,.82),i*(width*.5-.039),0,.209,.089,1.976,.316)
            a.block(base,c,0,1.012,.538,width+.09,.071,.776)
            if broad:
                loft(a,97,hue,0,.985,.543,width-.04,.105,.63,.046)
                for j in range(-3,4):a.block(-90,BRASS,j*width/7.8,.925,.845,.021,.015,.02)
        for hh in layers:
            if not alone:a.block(base,c,0,0,hh-.045,width+.019,2.013,.09)
            m=.126 if industrial else .178
            loft(a,96,CREAM,0,0,hh,width,1.98,m,.042)
            loft(a,-97,cloth,0,-.268,hh+m-.001,width+.028,1.473,.068,.024)
            loft(a,-96,PAPER,0,.477,hh+m+.036,width,.133,.055,.018)
            for i in range(1+int(broad)):
                x=(i-.5)*width*.47 if broad else 0
                loft(a,-96,WHITE,x,.729,hh+m,width*.42 if broad else .613,.344,.135,.055)
            for i in range(3):a.block(-96,tone(cloth,.68+.12*i),0,-.849+i*.055,hh+m+.069,width-.049,.022,.007)
        if style=='bunks':
            for i in (-1,1):a.block(91,DARK,i*width*.5,.12,2.01,.037,1.72,.044)
            for j in range(5):a.block(91,DARK,-.236,-1.053,.29+j*.312,.387,.03,.04)
            for i in (-1,1):a.block(91,DARK,-.233+.184*i,-1.055,.875,.037,.042,1.75)

    elif style in ('shelf','locker','case','bookcase','supply','store','kitchen','coat','archive'):
        closed=style in ('locker','case','coat','archive')
        w=1.416 if style=='archive' else 1.182
        d=.57 if closed or style=='kitchen' else .448
        h=2.12 if closed or style=='bookcase' else 1.824
        material,tint=(91,hue) if style in ('locker','archive','supply') else (112,grain)
        if style!='supply':
            a.block(material,tone(tint,.73),0,d*.5-.014,h*.5,w,.027,h)
        for i in (-1,1):a.block(material,tint,i*(w-.044)*.5,0,h*.5,.044,d,h)
        shelves=6 if style in ('bookcase','archive') else 4
        for i,z in enumerate(np.linspace(.104,h-.024,shelves+1)):
            a.block(material,tint,0,0,z,w-.064,d-.036,.042)
            if i>=shelves or closed:continue
            z+=.022
            if style in ('shelf','bookcase'):
                for k in range(int(rng.integers(6,14))):
                    book(a,-.466+k*.073,rng.uniform(-.052,-.023),z,rng.uniform(.194,.286),.064,PAINT[int(rng.integers(9))])
            elif style=='kitchen':
                hutch(a,i,z,var)
            else:
                for k in range(3):
                    col=(ASH,BRONZE,GREY,TEAL)[(k+i+var)%4]
                    q=.351*(k-1);r=rng.uniform(.207,.346)
                    a.block(-96,col,q,0,z+r*.5,.314,.382,r)
                    a.block(-96,tone(col,1.23),q,0,z+r-.037,.327,.398,.068)
                    a.block(-96,PAPER,q,-.192,z+.112,.174,.009,.058)
                    for j in range(2):a.block(-91,DARK,q-.017,-.2,z+.11+j*.012,.1+j*.013,.008,.005)
        if closed:
            count=3 if style in ('locker','archive') else 2
            rows=6 if style=='archive' else 1
            for i in range(count):
                x=((i+.5)/count-.5)*(w-.091)
                for n in range(rows):
                    y=-d*.5-.006;z=.109+(n+.5)*(h-.14)/rows
                    a.block(material,tint,x,y,z,(w-.091)/count-.011,.034,(h-.14)/rows-.009)
                    if style=='locker':
                        for j in range(5):a.block(-91,DARK,x,y-.02,1.758+j*.046,.215,.013,.016)
                        a.block(-91,BRASS,x-.102,y-.04,1.159,.041,.046,.171)
                        a.block(-97,PAPER,x,y-.026,1.591,.156,.015,.071)
                    elif rows>1:
                        a.block(-91,GREY,x,y-.041,z-.073,.162,.061,.023)
                        a.block(-96,PAPER,x,y-.023,z+.036,.184,.012,.065)
                    else:
                        a.block(-90,BRASS,x-.218*(1-2*i),y-.046,z,.027,.063,.21)
                        for j in range(3):a.block(-112,tone(grain,.88),x,y-.021,.45+j*.577,.428,.016,.51)
    elif style in ('sofa','club','settee'):
        w={'sofa':2.11,'club':.97,'settee':1.68}[style]
        n=round(w*1.37)
        for i in (-1,1):
            for j in (-1,1):a.block(112,grain,i*(w*.5-.083),j*.321,.104,.063,.064,.208)
        loft(a,97,cloth,0,0,.141,w,.843,.188)
        for i in (-1,1):
            loft(a,97,tone(cloth,.89),i*(w*.5-.083),0,.304,.169,.851,.329)
        for k in range(n):
            b=(w-.342)/n;x=(k-(n-1)*.5)*b
            loft(a,97,tone(cloth,1.11),x,-.096,.31,b-.019,.679,.158,.062)
            loft(a,97,tone(cloth,1.06),x,.301,.314,b-.004,.236,.587,.084)
            a.drum(-90,BRASS,x,.162,.672,.014,.009,7)
            if k==0 and style=='sofa':
                loft(a,-96,hue,x-.064,.097,.479,.314,.16,.303,.05)
    elif style in ('lamp','tube','pendant'):
        if style=='tube':
            a.block(-91,DARK,0,0,-.039,1.251,.238,.078)
            a.block(-110,PAPER,0,0,-.082,1.18,.176,.03)
            for j in range(-5,6):a.block(-91,GREY,j*.108,0,-.106,.012,.18,.015)
        elif style=='pendant':
            a.drum(-91,DARK,0,0,-.061,.106,.055)
            a.drum(-90,BRONZE,0,0,-.446,.014,.396,8)
            a.lathe(-90,BRONZE,(0,0,-.56),[(.306,0),(.284,.046),(.12,.126),(.067,.172),(.02,.188)],n=18)
            a.drum(-110,LAMP,0,0,-.579,.287,.023,16)
        else:
            a.drum(-91,DARK,0,0,-.063,.257,.063,16)
            a.drum(-110,LAMP,0,0,-.125,.201,.062,14)
            for i in (-1,0,1):a.block(-91,GREY,.114*i,0,-.126,.016,.413,.013)
    elif style in ('planter','palm','flowers'):
        from interiorplants import nursery
        nursery(a,style,var,hue)
    elif style in ('box','crate','basket'):
        if style=='crate':
            a.block(87,grain,0,0,.285,.782,.626,.57)
            for i in (-1,1):
                for j in (-1,1):a.block(-87,ASH,i*.382,j*.312,.29,.094,.073,.58)
                for k in (.053,.537):a.block(-87,ASH,0,i*.327,k,.766,.052,.093)
                a.strut(-87,ASH,(-.34,i*.331,.095),(.34,i*.331,.503),.08,.038)
        elif style=='box':
            a.block(96,ASH,0,0,.207,.586,.412,.414)
            a.block(-96,BRONZE,0,0,.211,.063,.414,.423)
            a.block(-96,PAPER,.138,-.208,.266,.161,.005,.086)
        else:
            a.drum(93,ASH,0,0,.0,.223,.39,16,.318)
            a.drum(-93,BRONZE,0,0,.377,.332,.047,16)
            for i in range(10):a.globe(-117,PAINT[(var+i)%9],(.19*sin(i*2.4),.19*cos(i*2.4),.416+.046*sin(i*1.7)),.093,n=8,high=.8,rows=4)
    elif style=='curtain':
        for i in range(18):
            a.drum(97,cloth,(i-8.5)*.094,.033*(-1)**i,.068,.071,2.371,9,.057)
            a.drum(-90,BRASS,(i-8.5)*.094,0,2.43,.03,.053,7)
        a.pole(90,BRONZE,(-.967,0,2.49),(.967,0,2.49),.025,n=8)
    else:raise KeyError(style)
    return a

def make(plot,style,x,y,a=0,z=0,var=None,k=13,**kw):
    key=plot.key if var is None else var
    if style in ('lamp','pendant','tube'):key=0
    if style in ('palm','flowers'):key%=3
    if style=='planter':key%=6
    # Small fittings and trim are hidden beyond the windows. Keep the
    # furniture and all of the blocking geometry at the room distance.
    plot.model(('fit',style,key),lambda:fitting(style,key),x,y,z,a,k,dry=True,**kw)

def dining(plot,x,y,a=0,seat='chair',var=None,people=4):
    sub=plot.shift(x,y,0,a)
    make(sub,'meal',0,0,var=var)
    for sign in (-1,1):
        for i in (-1,1):make(sub,seat,.489*i,sign*.708,pi if sign==-1 else 0,var=var)
        if people>=6:make(sub,seat,sign*1.241,.0,-sign*pi*.5,var=var)

def light(plot,x,y,top=3.,style='lamp'):
    make(plot,style,x,y,z=top,hard=False)

