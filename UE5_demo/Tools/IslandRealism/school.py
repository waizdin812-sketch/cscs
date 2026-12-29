"""An island school kit: open galleries, double-return stairs, classrooms,
canteens, a sports hall and fenced playing fields. All dimensions in metres.
"""
from civic_parts import *
from landform import terrace
from functools import lru_cache

# Wooden school desks, tubular legs and raked plywood seats, in rows facing -X.
@lru_cache(maxsize=128)
def classroom(width,level):
    b,g=Mesh(),Mesh()
    x=-width*.5+.24
    box(b,4,WOOD,x,3.36,1.63,.165,4.22,1.5)
    box(b,59,JADE,x+.086,3.36,1.63,.024,4.084,1.38)
    box(b,9,ZINC,x+.17,3.36,.912,.164,4.11,.046)
    for j in range(3):
        box(b,59,CREAM,x+.2,3.17+j*.22,.949,.026,.139,.026)
    cap(g,6,TEAK,x+.81,3.75,.018,.58,1.44,.9)
    cap(b,6,WOOD,x+.81,3.75,.918,.697,1.534,.066)
    n=min(6,max(2,int((width-1.56)/1.15)))
    for col in range(n):
        u=x+1.79+col*(width-2.96)/(n-1)
        for row,y in enumerate([1.58,3.36,5.14]):
            cap(g,6,WOOD,u,y,.632,.49,1.216,.056)
            box(b,4,TEAK,u-.17,y,.516,.048,1.143,.222)
            for sign in (-1,1):
                v=y+sign*.497
                box(b,9,IRON,u,v,.319,.046,.047,.626)
                box(b,9,IRON,u,v,.054,.449,.051,.057)
                a=y+sign*.296
                cap(b,6,WOOD,u+.414,a,.386,.376,.41,.054)
                box(b,9,IRON,u+.445,a,.204,.069,.092,.408)
                box(b,9,IRON,u+.566,a,.553,.032,.045,.342)
                box(b,6,WOOD,u+.593,a,.698,.041,.423,.186)
            if (col+row+level)%3:
                cap(b,59,(.18,.26,.39) if col%2 else CREAM,u,y+.186,.688,.179,.259,.023)
    for u in (-width*.217,width*.217):
        for v in (1.6,3.33,5.06):light(b,u,v,H-.274,1.12)
    return g,b

def commons(width,library):
    b,g=Mesh(),Mesh()
    for x in np.arange(-width*.5+1.34,width*.5-.78,2.78):
        for y in (1.66,3.94):
            cap(g,6,WOOD,x,y,.726,1.61,.741,.062)
            for s in (-1,1):
                box(b,9,IRON,x+s*.635,y,.36,.077,.586,.72)
                cap(g,4,TEAK,x,y+s*.674,.4,1.51,.29,.057)
                for t in (-1,1):box(b,9,ZINC,x+t*.62,y+s*.674,.21,.12,.249,.42)
            for i in range(2):
                if library:cap(b,59,RED if i else JADE,x+i*.413-.174,y,.788,.248,.314,.064)
                else:tube(b,22,CREAM,(x-.37+i*.74,y,.79),(x-.37+i*.74,y,.849),.082,8,.124)
    if library:
        for x in np.arange(-width*.5+1.25,width*.5-.51,2.35):
            box(g,4,TEAK,x,6.16,1.237,2.24,.38,2.47)
            for j in range(6):
                cap(b,6,WOOD,x,5.94,.12+j*.37,2.21,.285,.036)
                for a in range(17):cap(b,59,[JADE,TEAK,CREAM,RED,STONE][(a*j+a+j)%5],x-1+a*.124,5.904,.156+j*.37,.102,.184,.244+.036*sin(a*7+j))
    else:
        # Split the kitchen service counter into windows. Hood and utensils
        # make the kitchen visible from the court.
        box(g,38,LINEN,0,5.694,.47,width-.3,.644,.94)
        box(b,9,ZINC,0,5.694,.952,width-.24,.72,.083)
        box(b,9,ZINC,0,5.8,2.567,width-.24,.86,.399)
        for x in np.arange(-width*.5+.47,width*.5-.3,1.77):
            box(b,9,ZINC,x,5.43,1.65,.06,.053,1.46)
            box(b,9,IRON,x+.217,5.64,1.0,.313,.384,.062)
            tube(b,9,ZINC,(x+.65,5.72,1.),(x+.65,5.72,1.262),.18,11)
            box(b,59,JADE,x+.58,5.343,2.55,1.1,.061,.31)
    for u in np.arange(-width*.5+1.62,width*.5-.13,3.21):
        for v in (1.77,4.32):light(b,u,v,H-.262,1.42)
    return g,b


def block(site,title,width,floors,theme,style=0,use='class'):
    """Front edge of teaching space at Y=0. Gallery extends 1.94 m."""
    accent,wall_tone,mat,roof=theme
    a=width*.5
    stairs=3.38 if floors>1 else 0.
    teaching=width-stairs
    left=-a
    right=a-stairs
    units=max(1,round(teaching/7.85)) if use=='class' else 1
    room=teaching/units
    deep=6.72
    top=H*floors
    site.block(0,(deep-1.95)*.5,width,deep+1.95,top)
    site.nav(0,-.997,width-.6,1.975,3)
    site.scene.points.append((title,site.xy(0,-1.)))
    site.scene.stats['blocks.'+use]+=1
    site.scene.stats['stairs']+=floors-1
    if use=='class':site.scene.stats['classrooms']+=units*floors
    for level in range(floors):
        z=level*H+.061
        place=site.sub(0,0,z)
        g,b,far=Mesh(),Mesh(),Mesh()
        # Half-level landing and open stair throat, no slab in the well.
        cap(g,22,TILE,0,-.25,-.22,width+.21,3.49,.22)
        cap(g,22,TILE,-stairs*.5,4.155,-.22,teaching+.08,5.319,.22)
        if level==0 and stairs:cap(g,22,TILE,right+stairs/2,4.155,-.22,stairs,5.319,.22)
        if level<floors-1:stair(g,b,right+stairs*.5,1.5,0)
        if stairs:
            for pos in (right,a):
                box(g,mat,wall_tone,pos,3.382,(H-.2)*.5,.198,6.73,H-.2)
            for i in (0,1):
                x=right+i*stairs*.5
                wall(g,mat,accent,x,x+.49,deep,0,H-.2)
                window(g,far,mat,accent,x+.49,x+1.378,deep,0,.67,3.06,1)
                wall(g,mat,accent,x+1.378,x+stairs*.5,deep,0,H-.2)
            # Narrow vertical slit on facade of stair bay
            box(g,mat,wall_tone,a,-.911,H*.5,.198,1.944,H)
            for a0 in (right+.098,a-.104):
                box(g,mat,accent,a0,-1.974,H*.5,.234,.21,H)
            window(g,far,mat,accent,right+.213,a-.232,-1.974,0,.46,3.11)
            box(g,mat,accent,right+.282,-.18,H*.5,.542,.222,H)
            for u in np.arange(right+.46,a-.198,.54):
                box(far,59,accent,u,-2.181,H*.5,.087,.32,H)
        for s in ([-1] if stairs else [-1,1]):
            box(g,mat,wall_tone,a*s,3.32,H*.5,.217,6.86,H)
            if level:
                box(g,51,wall_tone,a*s,-.968,.467,.165,1.92,.934)
                box(far,9,IRON,a*s,-.968,1.035,.093,1.99,.092)
        for k in range(units):
            u=left+k*room
            v=u+room
            if k:box(g,51,LINEN,u,3.35,H*.5,.16,6.7,H)
            if use=='class':
                wall(g,mat,wall_tone,u,u+.41,0)
                door(g,far,mat,wall_tone,u+1.136,0,0,1.452)
                wall(g,mat,wall_tone,u+1.862,u+2.342,0)
                window(g,far,mat,wall_tone,u+2.342,v-.46,0,0,1.067,2.843,blind=.4 if (k+level)%3==2 else 0)
                wall(g,mat,wall_tone,v-.46,v,0)
                place.nav(u+1.136,.384,1.76,2.923,3)
                fit=classroom(round(room,4),level%3)
            else:
                # Broad two-sided glass front flanking the dining hall doors.
                center=(u+v)*.5
                door(g,far,mat,wall_tone,center,0,0,2.58)
                place.nav(center,0,2.46,2.34,3)
                for l,r in ((u,center-1.29),(center+1.29,v)):
                    bays=max(1,round((r-l)/3.1))
                    for j in range(bays):
                        low=l+(r-l)*j/bays
                        high=l+(r-l)*(j+1)/bays
                        wall(g,mat,wall_tone,low,low+.213,0)
                        window(g,far,mat,wall_tone,low+.213,high-.21,0,0,.39,2.984)
                        wall(g,mat,wall_tone,high-.21,high,0)
                fit=commons(room,use=='library')
            here=place.sub((u+v)*.5,0)
            here.put(fit[0],solid=True)
            here.put(fit[1],kind=3)
            count=max(2,round(room/3.14))
            for j in range(count):
                l=u+j*room/count
                r=l+room/count
                wall(g,mat,wall_tone,l,l+.2,deep)
                window(g,far,mat,wall_tone,l+.2,r-.223,deep,0,.92,2.88,1,sun=style in (0,2))
                wall(g,mat,wall_tone,r-.223,r,deep)
        gaps=max(3,round(teaching/3.64))
        for j in range(gaps+1):
            x=left+j*teaching/gaps
            box(g,51,wall_tone,x,-1.807,(H-.18)*.5,.267,.303,H-.18)
            if style==1 and (j%2 or j==0):
                box(far,59,accent,x,-2.051,H*.5,.13,.37,H)
            if j<gaps:
                if level:
                    u=x+teaching/gaps*.5
                    box(g,51,wall_tone,u,-1.883,.391,teaching/gaps,.175,.782)
                    box(g,9,IRON,u,-1.883,1.014,teaching/gaps,.079,.071)
                    box(far,9,ZINC,u,-1.883,.852,teaching/gaps,.229,.054)
                    for a0 in (-.7,0,.7):box(far,9,IRON,u+a0,-1.883,.924,.043,.044,.219)
                light(b,x+teaching/gaps*.5,-.946,H-.281,.725)
        box(g,59,accent,-stairs*.5,-1.946,H-.278,teaching+.24,.215,.425)
        box(far,9,CREAM,-stairs*.5,-2.072,H-.134,teaching+.36,.074,.046)
        box(far,59,accent,0,deep+.118,H-.219,width+.36,.145,.317)
        for side in (-1,1):
            box(far,59,accent,side*a,2.393,H-.22,.346,8.936,.319)
            drain(b,side*(a+.185),6.49,0,H)
        if level==0:
            for x in np.linspace(left,right,max(2,units+1)):
                box(far,0,STONE,x,-1.806,.27,.361,.404,.54)
        place.put(g,solid=True)
        place.put(far)
        place.put(b,kind=1)


    g,b=Mesh(),Mesh()
    cap(g,0,TILE,0,2.324,top-.144,width+.34,9.043,.212)
    if roof:
        pitched(g,b,0,2.31,top+.13,width+1.22,9.87,1.78,wall_tone,5,accent,min(width*.24,3.52) if roof==1 else 0.)
    else:
        parapet(g,wall_tone,0,2.31,top+.068,width+.26,8.98)
        cap(g,51,accent,a-2.147,3.9,top+.056,3.952,4.513,1.62)
        cap(g,9,ZINC,a-2.147,3.9,top+1.674,4.258,4.826,.162)
        for j in range(min(4,int(width*.17))):fan(b,-a+1.256+j*1.354,4.83,top+.54)
    plaque=3.07 if len(title)<=5 else 4.38
    px=right+stairs*.5 if stairs else 0
    box(g,9,IRON,px,-2.374,2.974,plaque+.092,.174,.737)
    site.scene.atlas.label(b,title,(px,-2.467,2.974),plaque,.659,'#203d40' if style!=1 else '#80311f')
    if use=='food':
        for x in (-a+.972,a-.972):
            tube(b,9,ZINC,(x,5.56,top+.06),(x,5.56,top+2.326),.237)
            tube(b,9,ZINC,(x,5.56,top+2.223),(x,5.56,top+2.49),.437,12,.284)
    site.put(g,solid=True)
    site.put(b,kind=1)

def fence_at(site,length,theme):
    if length<=.1:return
    accent,c,m,_=theme
    n=max(1,int(round(length/3.27)))
    dx=length/n
    g,b=Mesh(),Mesh()
    box(g,0,STONE,0,0,.169,length,.342,.398)
    box(g,0,TILE,0,0,.409,length,.39,.083)
    for z in (.584,1.621,1.818):box(g,9,IRON,0,0,z,length,.067,.069)
    for i in range(n+1):
        x=i*dx-length*.5
        if i%3==0 or i==n:
            box(g,m,c,x,0,.958,.372,.354,1.977)
            box(g,0,TILE,x,0,1.974,.476,.462,.132)
            box(b,59,accent,x,0,1.796,.405,.388,.068)
        else:box(g,9,IRON,x,0,1.13,.086,.086,1.551)
        if i==n:continue
        # The bars are batched independently from the low collision walls.
        for j in range(1,18):
            u=x+j*dx/18
            box(b,9,IRON,u,0,1.174,.032,.04,1.427,omit=(-3,3))
    site.put(g,solid=True)
    site.put(b,kind=1)
    site.nav(0,0,length,.92)

def fence(site,l,r,front,rear,theme,gate=3.8):
    # A service gate opens at the back. Avoid creating a gated dead end.
    for y,opening in ((front,gate),(rear,1.935)):
        for u,v in ((l,-opening),(opening,r)):
            fence_at(site.sub((u+v)*.5,y),v-u,theme)
        site.nav(0,y,opening*2-1,3,3)
    for a in (l,r):
        fence_at(site.sub(a,(front+rear)*.5,0,pi*.5),rear-front,theme)

def entrance(site,title,theme,scale=1.,style=0):
    size=3.8*scale
    accent,c,m,_=theme
    g,b=Mesh(),Mesh()
    for sign in (-1,1):
        x=sign*size
        rise=(4.58 if style!=2 else 3.21)*scale
        cap(g,m,c,x,0,0,.874,1.28,rise)
        cap(g,0,STONE,x,0,0,1.075,1.45,.628)
        cap(g,59,accent,x,0,rise-.342,1.,1.43,.23)
        cap(g,0,TILE,x,0,rise,1.158,1.54,.175)
        if style==2:cap(g,12,WHITE,x,0,rise+.174,.565,.59,.339)
        # Gate leaves folded back into the grounds.
        leaf=size*.776
        for z in (.41,1.6,1.82):
            box(g,9,IRON,x-sign*.453,leaf*.5+.24,z,.088,leaf,.089)
        for p in np.arange(.255,leaf+.24,.148):
            box(b,9,IRON,x-sign*.453,p,1.109,.054,.038,1.637)
        site.nav(x,leaf*.5,1.3,leaf+.6)
        tube(b,9,IRON,(x,-.621,2.471),(x,-.947,2.471),.045,7)
        box(b,12,CREAM,x,-.902,2.339,.229,.18,.233)
    if style==2:
        x=-size-3.14
        cap(g,m,c,x,-.343,0,5.64,.894,2.55)
        cap(g,0,STONE,x,-.343,2.54,5.84,1.068,.146)
        site.scene.atlas.label(b,title,(x,-.801,1.469),5.26,1.028,'#54251b','#f6d293')
    else:
        box(g,m,c,0,0,4.39*scale,size*2,1.153,1.064*scale)
        cap(g,59,accent,0,0,4.921*scale,size*2+1.68,1.917,.188)
        box(b,9,IRON,0,-.607,4.399*scale,size*2-.92,.126,.92*scale)
        site.scene.atlas.label(b,title,(0,-.679,4.399*scale),size*2-1.04,.834*scale,'#203939' if style!=1 else '#732b20','#f8dfae')
        for j in (-1,0,1):light(b,j*size*.666,0,3.836*scale,.842)
    site.put(g,solid=True)
    site.put(b,kind=1)


def band(g,m,c,x,y,inner,outer,z,angle=0.,span=2*pi,count=48):
    def u(t,r):return (x+r*cos(t),y+r*sin(t),z)
    t=np.linspace(angle,angle+span,count+1)
    for a,b in zip(t,t[1:]):
        g.face(m,c,[u(a,inner),u(a,outer),u(b,outer),u(b,inner)],normal=(0,0,1))

def patch(g,m,c,x,y,w,d,z):
    g.face(m,c,[(x-w*.5,y-d*.5,z),(x+w*.5,y-d*.5,z),(x+w*.5,y+d*.5,z),(x-w*.5,y+d*.5,z)])

def court(where,width,length,full=True):
    g,b=Mesh(),Mesh()
    cap(g,64,(.348,.083,.054),0,0,-.027,width,length,.053)
    shade=(.071,.213,.169)
    u=width*.5-.58;v=length*.5-.93
    patch(b,64,shade,0,0,u*2,v*2,.033)
    patch(b,59,WHITE,0,0,2*u,.065,.051)
    band(b,59,WHITE,0,0,1.18,1.247,.053)
    for sign in (-1,1):
        patch(b,59,WHITE,u*sign,0,.063,2*v,.052)
        patch(b,59,WHITE,0,v*sign,2*u,.063,.052)
        if not full and sign==-1:continue
        y=sign*(v+.412)
        h=3.049 if full else 2.798
        k=min(4.62,v-.77)
        patch(b,64,(.354,.114,.081),0,sign*(v-k*.5),3.2,k,.041)
        for s in (-1,1):patch(b,59,WHITE,s*1.61,sign*(v-k*.5),.066,k,.054)
        patch(b,59,WHITE,0,sign*(v-k),3.246,.064,.054)
        band(b,59,WHITE,0,sign*(v-k),1.54,1.61,.055)
        r=min(5.76,u-.184,v-.32)
        band(b,59,WHITE,0,sign*(v-.94),r-.06,r,.056,pi if sign>0 else 0,pi)
        box(g,59,JADE,0,y,1.43,.213,.213,2.86)
        cap(g,0,STONE,0,y,.031,.515,.51,.237)
        g.beam(59,JADE,(0,y,1.923),(0,y-sign*1.462,h+.332),.137,.152,(1,0,0))
        box(g,9,IRON,0,y-sign*.736,h+.34,.13,1.482,.176)
        board=y-sign*1.52
        box(g,59,WHITE,0,board,h+.396,1.776,.071,1.034)
        for j in (-1,1):
            box(b,59,RED,.293*j,board-sign*.047,h+.24,.041,.024,.481)
            box(b,59,RED,0,board-sign*.047,h+.24+j*.221,.599,.024,.037)
        ring=board-sign*.302
        for i in range(12):
            a=i*pi/6
            def pos(a,r=.232,h=h):return (.232*cos(a),ring+r*sin(a),h)
            b.beam(59,RED,pos(a),pos(a+pi/6),.032,.036,(0,0,1))
            for d in (-1,1):
                b.beam(59,WHITE,pos(a),(.154*cos(a+d*.53),ring+.154*sin(a+d*.53),h-.343),.01,.01)
        where.nav(0,y,.86,.86)
    where.put(g,solid=True)
    where.put(b,kind=1)
    where.scene.stats['basketball']=where.scene.stats['basketball']+1

def track(site):
    # Oval with two 40 m straights, a football pitch and six lanes.
    g,b=Mesh(),Mesh()
    for s in (-1,1):
        sign=0 if s>0 else pi
        y=s*20.
        band(g,64,(.356,.091,.061),0,y,23.5,31.5,.039,sign,pi,56)
        patch(g,64,(.356,.091,.061),27.5*s,0,8,40,.039)
        for j in range(7):
            r=23.84+1.216*j
            band(b,59,WHITE,0,y,r,r+.058,.066,sign,pi,56)
            patch(b,59,WHITE,s*(r+.029),0,.058,40,.066)
        patch(b,59,WHITE,27.5*s,y,7.5,.122,.071)
        for j in range(1,6):patch(b,59,WHITE,(23.84+j*1.216)*s,y-s*(j*2.26),1.216,.104,.069)
    patch(g,65,(.148,.276,.058),0,0,41,40,.059)
    for s in (-1,1):
        angle=0 if s>0 else pi
        y=20*s
        for i in range(44):
            a=angle+pi*i/44
            p=[(23.5*cos(t),y+23.5*sin(t),.048) for t in (a,a+pi/44)]
            g.face(65,(.143,.257,.058),[(0,y,.048),*p],normal=(0,0,1))
        patch(g,65,(.148,.276,.058),22.*s,0,3,40,.059)
        patch(b,59,WHITE,s*15.5,0,.124,68,.076)
        patch(b,59,WHITE,0,s*34,31,.124,.076)
        for u in (-1,1):
            patch(b,59,WHITE,u*7.1,s*30,.108,8,.076)
            tube(b,59,WHITE,(u*2.96,s*34,.058),(u*2.96,s*34,2.32),.06,7)
            b.beam(9,ZINC,(u*2.96,s*34,2.2),(u*2.96,s*35.7,.08),.061,.059)
        tube(b,59,WHITE,(-2.96,s*34,2.32),(2.96,s*34,2.32),.06,7)
        patch(b,59,WHITE,0,s*26,14.2,.108,.076)
        for x in np.arange(-2.94,2.98,.168):
            b.beam(20,TILE,(x,s*34,2.27),(x,s*35.7,.08),.014,.014)
    band(b,59,WHITE,0,0,4.41,4.518,.077)
    patch(b,59,WHITE,0,0,31,.108,.076)
    site.put(g)
    site.put(b,kind=1)
    site.scene.stats['track']+=1


def gymnasium(site,theme):
    """Barrel vault with standing seams and exposed steel roof trusses."""
    accent,c,m,_=theme
    g,b=Mesh(),Mesh()
    site.block(0,0,24.,37.,11.24)
    for sign in (-1,1):
        y=18.5*sign
        for a in (-1,1):wall(g,m,c,*sorted((1.9*a,12.18*a)),y,0,7.42,.29)
        wall(g,m,c,-1.9,1.9,y,3.25,4.17,.29)
        box(g,59,accent,0,sign*19.181,4.231,9,1.642,.35)
        site.nav(0,y,3.48,5.,3)
        x=sign*12
        box(g,m,c,x,0,1.968,.297,37,3.936)
        box(g,19,GLASS,x,0,5.519,.083,37.,3.17)
        box(g,51,c,x,0,7.272,.323,37.,.344)
        for j in range(25):
            p=-18.48+j*1.54
            box(g,9,IRON,x,p,5.52,.221,.096,3.18)
            if j%3==0:
                box(g,51,c,x,p,3.75,.628,.439,7.5)
                box(g,59,accent,x+sign*.329,p,3.76,.122,.286,7.48)
    def z(u):return 11.23-3.80*(u/12)**2
    def top(u,t):return (u,t,z(u))
    for a in range(-12,12):
        r=a+1
        g.face(55,ZINC,[top(a,-19.),top(r,-19.),top(r,19.),top(a,19.)],normal=(0,0,1))
        b.face(9,CREAM,[top(a,-19.),top(r,-19.),top(r,19.),top(a,19.)],normal=(0,0,-1))
        for s in (-1,1):
            y=s*18.5
            g.face(51,c,[(a,y,7.396),(r,y,7.396),top(r,y),top(a,y)],normal=(0,s,0))
        b.beam(9,IRON,top(a,-19),top(a,19),.056,.083,(1,0,0))
    for y in np.linspace(-18.48,18.48,9):
        b.beam(9,IRON,(-12,y,7.412),(12,y,7.412),.202,.193)
        for j in range(-12,12,2):
            b.beam(9,IRON,top(j,y),top(j+2,y),.166,.144)
            b.beam(9,ZINC,(j,y,7.412),top(j+1,y),.102,.11)
            b.beam(9,ZINC,top(j+1,y),(j+2,y,7.412),.102,.11)
        for x in (-7,0,7):light(b,x,y,7.196,1.381)
    site.scene.atlas.label(b,'体育馆',(0,-18.673,5.384),5.64,1.16,'#203939')
    site.put(g,solid=True);site.put(b,kind=1)
    court(site,17.,30.)
    site.scene.stats['gym']+=1

def base(site,l,r,front,rear,m=52,fade=6.):
    terrace(site,l,r,front,rear,fade)
    x=(l+r)/2;y=(front+rear)/2
    # A solid, shallow cap with real edges. Do not flatten through a road.
    g=Mesh()
    cap(g,m,TILE,x,y,-.321,r-l,rear-front,.321)
    site.put(g,solid=True)
    site.nav(x,y,r-l,rear-front,4,0,1)
    for boundary in (front,rear):
        site.nav(0,boundary,5,5,3,0,1)
    # A drainage slot down each side, line of stone coping to the enclosure.
    b=Mesh()
    for u in (l+1.03,r-1.03):
        patch(b,0,STONE,u,y,.463,rear-front-.14,.012)
        patch(b,9,IRON,u,y,.073,rear-front-.14,.018)
    site.put(b,kind=1)

THEMES={
  1:((.414,.135,.065),(.671,.568,.427),51,1),
  6:((.043,.17,.137),(.694,.643,.498),51,2),
  12:((.166,.203,.23),(.538,.298,.167),1,0),
  15:((.596,.185,.062),(.814,.704,.473),51,1),
  18:((.052,.28,.332),(.78,.714,.562),3,0),
  24:((.423,.156,.066),(.422,.248,.161),1,2)}
# Local extents follow the surveyed road, mountain cut and next-door lots.
SITES={
   6:(-16.,12.,-9.,34.,3,2,0),
   12:(-23.,29.,-11.,47.,5,4,1),
   15:(-24.,27.,-12.,45.,3,2,0),
   18:(-20.,20.,-8.,37.,2,3,2),
   24:(-15.,18.,-9.,36.,3,3,1)}


def neighbourhood(index,title,site):
    l,r,y,t,levels,wing,style=SITES[index]
    theme=THEMES[index]
    mid=(l+r)*.5
    street=y+.82
    back=t-1
    base(site,l,r,y,t,fade=7. if index!=6 else 4.8)
    fence(site,l+.6,r-.6,street,back,theme)
    entrance(site.sub(0,street),title.replace('教学楼',''),theme,1.,style)
    main_y=t-10.25
    main_width=min(38.,r-l-5.6)
    block(site.sub(mid,main_y),'第一教学楼',main_width,levels,theme,style)
    left=l+8.722
    right=r-8.722
    # The second wing and the refectory face each other across the yard.
    # The cliff edge at Haifeng puts both the side court and its gate off
    # centre. Preserve the administrative waypoint on the central axis.
    food_left=index in (12,18)
    a,b=(right,left) if food_left else (left,right)
    wide=index in (12,15)
    length=min(27.2,main_y-street-7.96)
    near=street+3.642
    block(site.sub(a,near+length/2,0,pi/2 if a<0 else -pi/2),'第二教学楼',length,wing,theme,(style+1)%3)
    k=18.54 if wide else 13.52
    # Leave enough room at the narrow end for a five-metre passage.
    block(site.sub(b,main_y-4.33-k*.5,0,pi/2 if b<0 else -pi/2),'学生食堂',k,1,theme,style,'food')
    if index==12:
        block(site.sub(b,near+6.2,0,pi/2),'图书阅览室',12.4,2,theme,2,'library')
    clear=(right-left)-5.6
    if clear>6.2:
        w=min(clear-1.18,15.6)
        length=min(27.8,main_y-street-12.)
        where=site.sub(mid,street+6.74+length*.5)
        court(where,w,length,w>11 and length>20)
    else:
        # On the mountain site the yard holds a badminton practice court.
        bld=Mesh()
        x=mid;v=street+12.96
        patch(bld,64,(.054,.178,.138),x,v,5.59,13.64,.027)
        for s in (-1,1):
            patch(bld,59,WHITE,x+2.55*s,v,.064,12.862,.04)
            for z in (2.04,6.418):patch(bld,59,WHITE,x,v+s*z,5.123,.066,.041)
            patch(bld,59,WHITE,x,v+s*4.236,.059,4.326,.04)
        site.put(bld,kind=1)
    site.nav(0,2,1.97,12.5,3)
    # Trees in setback beds, with real clearances for both gates and stairs.
    for s in (-1,1):
        x=s*(7.74 if index==6 else 8.6)
        if not (style==2 and s<0):
            plantbed(site.sub(x,street+1.794),4.783,5.69+s*.57,index+s)
        if wide:
            plantbed(site.sub(s*10.578,street+10.7,0,pi*.5),5.8,6.92,index+s)
            plantbed(site.sub(s*10.578,main_y-9.19,0,pi*.5),4.34,5.994,index+4+s)
            bench(site.sub(s*10.578,street+16.23,0,-s*pi*.5))
        elif clear>7.6:bench(site.sub(mid+s*3.303,main_y-3.247))
    site.scene.stats['schools']+=1

def harbour(title,site):
    theme=THEMES[1]
    base(site,-86.,86.,-102.,126.,56,15.)
    fence(site,-85.,85.,-100.51,124.51,theme,5.7)
    entrance(site.sub(0,-100.51),title,theme,1.5)
    # A shaded pedestrian axis separates the playing fields and classroom
    # quadrangle and leads to the old attendance point at (0,0).
    g=Mesh()
    for x,y,w,d in ((0,11.5,12.,226.),(0,-87.,160.,8.4),(0,18.,158.,7.2),(0,81.,158.,7.),(0,117.,158.,6.)):
        patch(g,52,TILE,x,y,w,d,.018 if d>w else .029)
    for x in (-6.12,6.12):patch(g,0,STONE,x,11.5,.24,224.,.035)
    for x,y,w,d in ((-45,-27,72.,108.),(44,-64.,66.,33.),(24.,-18.,29.,38.),(60.,-16.,39.,45.),(46.,50.,66.,49.),(-44.,50.,71.,49.),(0.,99.,156.,28.)):
        patch(g,65,(.16,.232,.082),x,y,w,d,.012)
    # Spurs to teaching galleries, playing courts, dining and sports doors.
    for x,y,w,d in ((-42.,26.11,71.,3.58),(42.,26.11,71.,3.58),
                    (-43.,51.84,69.,4.08),(42.,59.92,69.,4.08),
                    (-43.,92.98,68.,3.55),(42.,92.98,69.,3.55),
                    (35.,-41.,58.,3.31),(13.,-17.,14.,3.71)):
        patch(g,52,TILE,x,y,w,d,.031)
    for x in (-14.27,14.27,-72.48,75.92):
        patch(g,7,STONE,x,60.,2.44,80.,.033)
    patch(g,52,TILE,59.,-37.51,3.64,6.94,.034)
    patch(g,33,WOOD,59.,-16.,24.,37.,.019)
    for x in (23.,44.,65.):
        patch(g,52,TILE,x,-44.8,3.18,6.97,.035)
        patch(g,52,TILE,x,-82.55,3.18,7.96,.035)
    site.put(g)
    track(site.sub(-45.,-27.))
    for x in (23.,44.,65.):court(site.sub(x,-64.),16.7,30.)
    gymnasium(site.sub(59.,-16.),theme)
    block(site.sub(23.,-17.,0,-pi/2),'学生食堂',35.54,1,theme,2,'food')
    block(site.sub(44.,32.),'明德楼',57.92,4,theme,0)
    block(site.sub(44.,65.),'知行楼',57.92,4,theme,1)
    block(site.sub(-44.,57.),'实验教学楼',56.12,3,THEMES[12],1)
    block(site.sub(-44.,31.),'图书馆',41.22,2,theme,2,'library')
    block(site.sub(-44.,99.),'综合教学楼',48.72,3,theme,1)
    block(site.sub(41.,99.),'艺术教学楼',43.,2,THEMES[18],2)
    for s in (-1,1):
        for j,y in enumerate([-92.,-78.,-61.,-44.,-27.,-10.,7.,29.,45.,61.,92.,107.]):
            plantbed(site.sub(s*7.91,y,0,pi*.5),6.76,7.84+sin(y)*1.24,j+1+s)
            bench(site.sub(s*7.111,y+4.93,0,-s*pi*.5))
        for j in range(13):
            y=j*16.5-89.
            plantbed(site.sub(s*81.18,y,0,pi*.5),8.73,8.2+cos(j)*1.24,j+4+s)
        for y in (-94.,12.36,75.47,121.12):
            if s<0 and y==12.36:continue
            for j in range(4):plantbed(site.sub(s*(19.+j*17),y),8.27,7.15+.94*sin(y+j),j+2+s)
    for x in (-44.,44.):
        for j in range(3):
            plantbed(site.sub(x+(j-1)*16.,46.6),8.92,6.14,j+3)
            bench(site.sub(x+(j-1)*16.,45.33))
    site.scene.stats['schools']+=1

def schools(plan):
    for i in SITES:neighbourhood(i,*plan.sites[i])
    harbour(*plan.sites[1])

