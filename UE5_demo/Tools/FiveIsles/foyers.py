"""Joinery between the front door, stair landing and occupied rooms.

The hall is a real through route. Project furniture away from the middle,
preserve door arcs and put the small personal things on shelves or hooks.
Panels and lamps have local dimensions, independent of storey or plot size.
"""
from rooms import *
from homelife import runner
from math import pi,cos,sin

# Plaster, lower panels, edge band, carpet, picture sky and sun.
FINISHES=tuple(tuple(srgb(raw) for raw in group.split()) for group in (
    'd7c6ae 365248 805239 60433b 577a8c e6bd72',
    'afbab6 3f5264 694739 8b4f40 939c9f f0d2ac',
    'c4ae8f 7f5c41 b1895f 4a674c e39663 f6ce95',
    'b9c8ad 5b6f52 8a5531 695451 99b8bb f7db93',
    'aeb9bb 324b59 934a35 915044 4b707e d4b767',
    'd7c9c0 865a46 5b463b 395262 485874 cf9676',
    'e4d3b5 457366 b08959 6d795e 639eab efc367',
    'c9dcce 275a67 bb7b45 8c5549 77acb7 db9255'))
LOCALES='NWES'

def style(coast,seed):
    return LOCALES.index(coast)*2+((seed//7+seed//31)%2)

def dividing(plot,k,seed,*ends,**details):
    # Plaster and painted joinery above a half-height dado. Real low walls
    # are capped at elbow height, including the historical short dividers.
    wall,shade,timber,carpet,sky,disc=FINISHES[k]
    low=details.get('short',False)
    if low:details.update(top=1.114)
    details['mat']=(112,89,94,89,89,81,121,89)[k]
    details.setdefault('colour',wall)
    details.setdefault('trim',timber)
    divide(plot,*ends,**details)
    if details.get('glass',False):return
    x,y,tx,ty=ends[:4];length=hypot(ty-y,tx-x)
    gaps=ends[4] if len(ends)>4 else ()
    opening=bool(details.get('leaf',0))
    flip=seed%3
    def rails():
        a=Shape()
        for s in (-1.,1.):
            a.block(-89,shade,0.,s*.065,.476,1.,.018,.811)
            a.block(-87,timber,0.,s*.079,.122,1.,.018,.144)
            a.block(-87,timber,0.,s*.082,.903,1.,.021,.074)
            if k in (4,5,6):a.block(-90,BRASS,.0,s*.089,.859,1.,.014,.014)
            if k in (0,2,3,7):
                for i in (-1.,1.):a.block(-87,timber,.436*i,s*.079,.518,.044,.023,.642)
            if k in (1,4,5):
                for i in (-1.,1.):
                    a.block(-87,tone(shade,1.42),.371*i,s*.079,.512,.027,.014,.502)
                    a.block(-87,tone(shade,1.42),.0,s*.079,.514+.244*i,.754,.014,.027)
        if low:a.block(87,timber,0.,0.,1.137,1.,.209,.059)
        return a
    q=plot.shift(x,y,theta=atan2(ty-y,tx-x))
    stop=0.
    for center,width in list(gaps)+[(length,0.)]:
        width=1.639 if opening and width else width
        span=center-.5*width-stop-.127
        count=max(1,round(span/(1.018 if flip else .84)))
        if span>.147:
            for j in range(count):
                u=stop+.0635+span*(j+.5)/count
                q.model(('foyer.dado',k,low),rails,u,size=(span/count+.001,1.,1.),hard=low,dry=True)
        stop=center+.5*width

def printmaker(k,variation):
    # A shallow wooden frame encloses a print cut in separate colour runs.
    # Coast-specific ridgelines, stepped industrial skyline or sailboats.
    m=Shape()
    wall,leaf,timber,cloth,sky,sun=FINISHES[k]
    m.block(-87,timber,.0,.0,.0,1.368,.056,.963)
    m.block(-96,CREAM,.0,-.033,.0,1.299,.011,.906)
    m.block(-96,sky,.0,-.042,.0,1.179,.014,.776)
    def piece(c,level,points):
        m.face(-96,c,[(u,-.049-.002*level,v) for u,v in points])
    x=.288 if variation%2 else -.261
    m.pole(-96,sun,(x,-.046,.196),(x,-.052,.196),.111,n=18)
    for j in range(3):
        t=(j-.8)*.47
        m.block(-96,tone(wall,1.19),t,-.052,.113+j*.082,.286,.004,.021)
    if k<2:
        for layer in range(3):
            ridge=[-.584+i*.146 for i in range(9)]
            h=[.153-.161*layer+.103*sin(i*1.471+variation+layer*3.) for i in range(9)]
            for i in range(8):
                a,b=ridge[i:i+2]
                c,d=h[i:i+2]
                piece((wall,leaf,timber)[layer],layer+2,[(a,-.384),(b,-.384),(b,d),(a,c)])
                if layer==0 and c>d:piece(PAPER,3,[(a,c-.077),(b,d-.028),(b,d),(a,c)])
        for j in range(5):
            u=.216+j*.067;v=.12+.033*(j%3)
            piece(DARK,6,[(u-.046,-.331),(u+.046,-.331),(u,v-.142)])
    elif k<4:
        for layer in range(3):
            for i in range(11):
                a=-.584+i*.106
                u=.087-.141*layer
                h=u+.063*sin(.53*i+variation+layer*2)
                r=u+.063*sin(.53*(i+1)+variation+layer*2)
                piece((leaf,cloth,timber)[layer],layer+2,[(a,-.384),(a+.106,-.384),(a+.106,r),(a,h)])
        for j in range(3):
            u=-.169+j*.127
            piece(CREAM,6,[(u-.051,-.067),(u+.051,-.067),(u+.051,.049),(u-.051,.049)])
            piece(PLUM,7,[(u-.065,.049),(u+.065,.049),(u,.133)])
    else:
        piece(tone(sky,.66),2,[(-.584,-.381),(.584,-.381),(.584,-.088),(-.584,-.088)])
        if k<6:
            for i in range(12):
                u=-.566+i*.094
                t=-.046+.291*(.5+.5*cos(i*2.151+variation))**2
                piece(leaf if i%2 else DARK,3,[(u,-.098),(u+.084,-.098),(u+.084,t),(u,t)])
                for j in range(1,4):
                    if -.076+j*.053<t:
                        m.block(-96,wall,u+.037,-.059,-.087+j*.053,.04,.006,.01)
        else:
            for i in range(2):
                u=-.184+i*.41;r=.836 if i else 1.
                piece(cloth,3,[(u-.089,-.152),(u+.112,-.152),(u+.164,-.089),(u-.162,-.089)])
                piece(PAPER,4,[(u-.143,-.064),(u-.011,-.064),(u-.011,.254*r)])
                piece(wall,5,[(u+.01,-.064),(u+.132,-.064),(u+.01,.18*r)])
        for i in range(7):
            m.block(-96,sun if i%3 else wall,.092*cos(i*2.13)+x,-.061,-.168-i*.029,
                .139+.033*sin(i),.009,.009)
    for j in (-1,1):
        m.block(-90,BRASS,j*.645,-.042,.0,.011,.014,.912)
        m.block(-90,BRASS,.0,-.042,j*.451,1.292,.014,.011)
    return m

def artwork(p,k,v,x,y,angle,h=1.767,scale=1.):
    var=v%3
    p.model(('foyer.print',k,var),lambda:printmaker(k,var),x,y,h,angle,
            size=(scale,1.,scale),dry=True,hard=False)

def cabinet(k,kind):
    a=Shape()
    wall,shade,timber,cloth,sky,sun=FINISHES[k]
    for s in (-1,1):
        for t in (-1,1):a.block(87,timber,s*.586,t*.145,.113,.068,.071,.226)
    if kind==0:
        # Boot seat, two pairs put away under it. Poles and folding
        # umbrellas stand in a steel sleeve at the end of the seat.
        a.block(87,timber,.0,.0,.148,1.28,.395,.051)
        a.block(87,timber,.0,.0,.363,1.337,.411,.084)
        loft(a,97,cloth,.0,.0,.405,1.299,.407,.104,.044,3)
        for j in range(4):
            x=(j-1.5)*.231
            c=DARK if j>1 else shade
            a.block(-92,BLACK,x,.0,.194,.139,.328,.035)
            a.block(-97,c,x,.04,.239,.134,.232,.097)
            a.globe(-97,c,(x,-.086,.223),.068,8,.562,4)
            a.block(-97,c,x,.095,.266,.146,.121,.113)
        a.drum(-91,BRONZE,.786,.0,.0,.107,.397,12)
        for j in (-1,1):
            a.pole(-91,DARK,(.786,.0,.021),(.786+.084*j,.0,.858),.014,n=7)
            a.drum(-97,shade if j>0 else cloth,.786+.042*j,.0,.242,.027,.472,10,top=.051)
    elif kind==1:
        a.block(87,timber,0.,.0,.506,1.346,.37,.663)
        for j in (-1,1):
            for r in range(3):
                x=j*.327
                a.block(-89,shade,x,-.189,.292+r*.21,.621,.029,.188)
                a.block(-90,BRASS,x,-.226,.318+r*.21,.172,.042,.031)
        a.block(89,wall,.0,.0,.863,1.412,.421,.061)
        for i in (0,1):
            book(a,-.361,.0,.895+i*.034,.266,.034,cloth if i else timber,False)
        a.lathe(-85,shade,(.282,.0,.893),[(0.,.0),(.068,.0),(.11,.132),(.054,.237),(.059,.306),(.052,.319),(.04,.297),(.042,.172),(0.,.054)],13)
        for j in (-1,0,1):
            a.pole(-104,LEAF,(.282,.0,1.142),(.282+.116*j,-.014,1.479-.043*j*j),.006,n=5)
            a.globe(-104,(sun,CREAM,cloth)[j],(.282+.116*j,-.014,1.479-.043*j*j),.039,7)
    else:
        a.block(87,timber,0,.093,1.079,1.161,.118,2.081)
        for z in (.171,1.782,2.117):a.block(87,timber,.0,.0,z,1.24,.35,.042)
        for j in range(5):
            x=(j-2)*.224
            a.block(-89,shade,x,.027,1.097,.203,.021,1.783)
            a.block(-90,BRASS,x,-.023,1.676,.021,.136,.023)
            a.globe(-90,BRASS,(x,-.096,1.698),.023,8)
            if j%2:
                a.block(-97,cloth if j==1 else wall,x,-.093,1.101,.188,.092,1.029)
                a.block(-96,sun,x,-.143,.687,.191,.014,.043)
        for j in range(3):
            a.block(-96,(PAPER,cloth,shade)[j],-.413+j*.397,.0,1.929,.356,.311,.234)
            a.block(-91,DARK,-.413+j*.397,-.176,1.954,.116,.021,.029)
    return a

def hanging(k,shape):
    a=Shape()
    c,leaf,wood,cloth,sky,sun=FINISHES[k]
    a.drum(-91,BRONZE,0.,.0,-.057,.147,.067,14)
    if shape==0:
        a.drum(-90,BRASS,.0,.0,-.352,.021,.308,9)
        a.drum(-123,LAMP,.0,.0,-.521,.269,.147,21,top=.245)
        for j in range(14):
            t=pi*j/7
            a.pole(-88,wood,(.307*cos(t),.307*sin(t),-.535),(.138*cos(t),.138*sin(t),-.296),.014,n=5)
        for h,r in ((-.533,.318),(-.334,.169)):
            a.lathe(-90,BRASS,(.0,.0,h),[(r-.024,0),(r,.0),(r,.017),(r-.024,.017),(r-.024,0.)],18)
    elif shape==1:
        for i in (-1,0,1):
            t=-.285+.082*i
            x=i*.26
            a.strut(-90,BRASS,(0.,0.,-.048),(x,.0,t),.017)
            a.globe(-123,LAMP,(x,.0,t-.071),.129,10,.885)
            a.drum(-91,BRONZE,x,.0,t+.008,.079,.049,11)
    else:
        a.drum(-123,LAMP,0,0,-.243,.192,.159,16)
        for j in range(8):
            t=pi*j/4
            a.strut(-87,wood,(.249*cos(t),.249*sin(t),-.279),(.252*cos(t),.252*sin(t),-.134),.026)
        a.drum(-87,wood,0,0,-.161,.257,.052,14)
        a.drum(-90,BRASS,0,0,-.292,.253,.023,14)
    return a

def console(p,k,kind,x,y,a):
    p.model(('foyer.console',k,kind),lambda:cabinet(k,kind),x,y,.0,a,dry=True)

def canopy(p,k,v,middle,depth):
    # A timber casing with a shallow soffit. The rails stop before the
    # back cross-passage. Never drop a shade through the stair void.
    shade=FINISHES[k][1]
    wood=FINISHES[k][2]
    def beam():
        a=Shape()
        a.block(-87,wood,.0,.0,.0,1.,.141,.179)
        a.block(-89,shade,.0,.0,-.071,1.,.166,.039)
        if k in (4,5,6):
            a.block(-123,LAMP,0.,.0,-.093,.873,.026,.007)
        return a
    def use(x,y,t,span):
        p.model(('foyer.tie',k),beam,x,y,3.017,t,size=(span,1.,1.),dry=True,hard=False)
    if k in (0,1,3,6) or v%2:
        for side in (-1,1):use(side*(middle-.123),depth*.5,pi*.5,depth-.327)
        count=2+int(depth>=8.841)
        for y in np.linspace(.672,depth-.756,count):use(0,y,.0,middle*2.-.16)
    else:
        u=depth*.42
        for i in range(-3,4):use(0.,u+i*.274,.0,middle*2.-.163)
    variant=(k+v//5)%3
    p.model(('foyer.fixture',k,variant),lambda:hanging(k,variant),0.,depth*.28,3.071,0.,
            hard=False,dry=True)

def aisle(p,k,v,middle,depth,start,full=False):
    # Long wool runner, or pairs of coir mats resting on the actual floor.
    if depth<3.836:return
    variant=(k+v)%5
    if full or k in (0,1,4,5):
        span=min(1.76,middle*1.06)
        a=max(start+.938,1.74)
        stop=depth-.48
        if stop>a+1.62:
            count=2 if stop-a>7.919 and v%3 else 1
            for j in range(count):
                d=(stop-a)/count
                p.model(('foyer.runner',variant),lambda:runner(variant),
                        0.,a+(j+.5)*d,.0,size=(span,d-.31,1.),dry=True,hard=False)
    else:
        x=middle-.179
        p.model(('entry.tile',k),lambda:inlay(k),0.,depth*.5,.0,
                size=(x*2.,depth-.812,1.),dry=True,hard=False)

def inlay(k):
    a=Shape()
    for sign in (-1,1):
        a.block(-87,FINISHES[k][2],.485*sign,.0,.012,.022,1.,.013)
        a.block(-87,FINISHES[k][2],.0,.496*sign,.012,.972,.008,.013)
        a.block(-90,BRASS,.452*sign,.0,.012,.006,.946,.015)
    return a

def entry(p,k,v,sign,border,length,partitioned,glazed,low,height,level):
    # Fit one margin at a time. Every console is outside the central
    # circulation strip. Keep keys, hooks and framed prints off the glass.
    angle=-sign*pi*.5
    choice=(v//3+sign+level)%4
    if partitioned:
        if length>4.028:
            styleid=choice%3
            y=min(length*.47,3.904)
            if glazed and styleid==2:styleid=0
            console(p,k,styleid,border-.354*sign,y,angle)
            if styleid!=2 and not glazed:artwork(p,k,v,border-.113*sign,y,angle,1.984 if styleid else 1.646)
            if length>6.998 and not glazed:
                if choice in (0,2):
                    artwork(p,k,v+1,border-.119*sign,length-1.585,angle,1.839,.84)
                else:make(p,'planter',border-.516*sign,length-1.515,angle,var=v%5)
    elif height>=2.003:
        if choice!=3:
            styleid=(choice if not low else choice%2)
            y=height*.5+.074
            console(p,k,styleid,border-.349*sign,y,angle)
            if not low and styleid!=2:artwork(p,k,v,border-.116*sign,y,angle,1.949,.755)
        elif not low:artwork(p,k,v,border-.112*sign,height*.5,angle,1.818)
    elif not height and sign==(1 if v%2 else -1):
        # Open rooms have their own passage. At the edge of one sitting
        # room mark the entrance with a low shoe seat, no false doorway.
        console(p,k,0,border-.287*sign,2.496,angle)

def common(p,k,v,half,length,doors,level):
    canopy(p,k,v,half,length)
    aisle(p,k,v,half,length,1.,True)
    for j,s in enumerate((-1,1)):
        a=-s*pi*.5
        first=min(3.417,.47*doors[j])
        variant=(v//4+j+1)%3
        console(p,k,variant,(half-.396)*s,first,a)
        if variant!=2:artwork(p,k,v+j,(half-.113)*s,first,a,1.977,.974)
        if doors[j]-first>=3.35:
            if (v+j)%2:
                make(p,'palm' if k>=6 else 'planter',s*(half-.748),doors[j]-1.982,a,var=v%4)
            else:artwork(p,k,v+j+2,s*(half-.116),first+1.779,a,1.759,.804)
        if length-doors[j]>3.75:
            make(p,'bench',s*(half-.571),length-1.532,a,var=(v+j)%4)
            artwork(p,k,v-j,s*(half-.111),length-1.532,a,1.674)
        if length-doors[j]>5.68:make(p,'planter',s*(half-.514),doors[j]+1.979,a,var=v%4)

def deepwing(p,k,role,v,w,d,coast):
    # Separate pantries and the return of a workbench keep tools and
    # provisions beyond the public reception area in a long room.
    sign=1 if v%2 else -1
    if role in ('repair','drawing','desk'):
        from homelife import workroom
        workroom(p,w,d,v,role,coast)
        if d>10.42 and v%3==2:
            make(p,'case' if role=='drawing' else 'supply',w*.5-.681,1.724,-pi*.5,var=v%4)
    else:
        from homelife import hearthside
        if d>9.451:
            reserve=min(3.898,d-6.307)
            q=p.shift(y=reserve)
            hearthside(q,w,d-reserve,v+1,coast,k in (4,5))
            # Low pantry with a passage on the side nearest the stair.
            if reserve>=3.01:
                if w>5.861 and v%2:
                    make(p,'meal',-.076,reserve*.436,.0,var=v%4)
                    for s in (-1,1):make(p,'stool',1.129*s,reserve*.426,-s*pi*.5,var=v%4)
                else:
                    make(p,'case',sign*(w*.5-.588),1.353,-sign*pi*.5,var=v%4)
                make(p,'shelf',-sign*(w*.5-.547),1.557,sign*pi*.5,var=v%4)
                light(p,0.,reserve*.46,3.08,'lamp')
        else:hearthside(p,w,d,v,coast,k%2==1)

