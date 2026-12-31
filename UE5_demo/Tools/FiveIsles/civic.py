"""Civic workshops, public rooms and landscape fittings. Real clearances
are tested along the entrance, centre aisle, counter and landing. A roster
point sits behind the counter. A customer point always faces that employee.
"""
import sys
from houses import frontage,lot,walk,porch
from retail import *
from flights import frame_deck,steps
from collections import Counter

MARBLE=srgb('dbd5c5')
GALV=srgb('859099')
ALLEY=srgb('4b5152')
SEAL=srgb('243b42')
AMBER=srgb('eaa632')
FOREST=srgb('325348')
RED=srgb('ad3d35')
SLATE=srgb('414955')
SKY=srgb('6394a7')
FELT=srgb('657c63')
SOIL=srgb('695141')
ICE=srgb('b9dddf')
DAWN=srgb('e7bb88')
SAND=srgb('c09c70')
MINT=srgb('87bb99')
BASE=srgb('586265')
GRASS=srgb('667541')
SHUT=srgb('445569')

def motion(p,key,model,x,y,z,v=5.,mode=2,reach=341.,yaw=0.):
    f=p.plans
    if not hasattr(f,'movable'):f.movable=set()
    if key not in f.movable:
        f.b.put(model(),kind=20,solid=False,flag=key)
        f.movable.add(key)
    f.record('rotor',key,mode,*p.at(x,y,z),math.degrees(p.a+yaw),v,reach)

def path(p,x,y,w,d,c=GREY,m=81,h=.042):
    p.model(('public pavement',m,c),lambda:plank(m,c,1.,1.,.54),x,y,h-.27,k=10,size=(w,d,1.))
    p.parcel(x,y,w,d,1)

def wall(p,x,y,dx,dy,h,c,m=81,cap=MARBLE):
    a=Shape()
    a.block(m,c,x,y,h*.5-.215,dx,dy,h+.43)
    a.block(81,cap,x,y,h-.037,dx+.084,dy+.084,.135)
    p.put(a)

def station(p,drive,title,x,y,angle=90.,service='info',local=0,alt=None):
    code=2000000+drive*10+local
    p.site(code,'activity',title,x,y,.0,angle,extra=service+' '+str(drive))
    p.test('call'+str(code),x,y)
    if alt is not None:
        xx,yy=alt[:2]
        z=alt[2] if len(alt)>2 else .0
        p.site(code+200000,'shifts',title,xx,yy,z,angle+180,extra=str(code))
        p.test('staff'+str(code),xx,yy,z)

def signal(p,drive,title,x,y,service='info',theta=0.,variant=0):
    f=p.shift(x,y,theta=theta)
    from tradecraft import service_counter
    service_counter(f,service,variant,drive)
    station(f,drive,title,0.,-1.24,90.,service,alt=(.0,1.075))
    f.shot('counter'+str(drive),2.727,-3.371,.0,128,-12,hour=13.16)

def panel(m,c,w,h,u=0):
    # Map glazing, a scale ruler, corner bolts, and a tactile legend rail.
    p=Shape()
    p.block(m,c,0,.0,0.,w,.113,h)
    p.block(-96,PAPER,0,-.062,.0,w*.923,.019,h*.88)
    for i in range(8):
        y=-.085
        p.block(-96,(SEAL,RED,DENIM)[u%3],-.248*w,y,h*(.344-.086*i),
            w*(.187+.139*sin(i*5+u)**2),.01,.03 if i else .079)
    for j in range(11):
        x=.015*w+.037*w*j
        p.block(-96,(TEAL,AMBER,COPPER)[j%3],x,-.081,.0,w*.027,.019,h*(.32+.28*cos(u+.786*j)))
    for s in (-1.,1.):
        for t in (-1.,1.):p.drum(-91,BRASS,w*.475*s,-.083,h*.466*t,.016,.034,6)
    return p

def route_map(p,x,y,v,k=10,theta=0.):
    def plaque():
        a=Shape()
        for s in (-1.,1.):
            a.drum(91,SHUT,s*.967,0,-.32,.064,2.784,8)
            a.block(81,GREY,s*.967,0,.049,.331,.316,.213)
        a.extend(panel(91,SEAL,2.444,1.31,v),(0.,0.,1.598))
        a.block(-91,BRASS,0,-.133,.946,2.453,.27,.046)
        a.block(91,SEAL,.0,.0,2.431,2.746,.789,.109)
        return a
    p.model(('board',v%6),plaque,x,y,0,theta,k)

def annex(p,code,title,jacket,w,d,name='utility',detail='配套设施',storeys=1,roof=False,entry=0.,inner=81):
    b=Shell(p,code,jacket,w,d,storeys,roof=roof,entry=entry,inner=inner)
    b.build(name,title,extra=detail)
    b.front.shot('secondary'+str(code),-3.756,-9.395,.25,70,4,hour=10.35)
    return b

def hall(f,key,jacket,w,d,n,kind,use,u=49.,setback=18.34,avenue=False,roof=False,shop=False,well=0.,
         quad=1,slot=10,inner=81,hours=(6,21),label=None,entry=0.,elevation=.099,lightwell=(),note=''):
    root=frontage(f,key,quad,u,setback,avenue)
    ward=DIST[key]
    code=100*key+slot
    v=key-15+{10:0,20:50,30:150,50:200}[slot]
    b=Shell(root,code,jacket,w,d,n,shop=shop,well=well,roof=roof,inner=inner,entry=entry,
        elevation=elevation,mezzanine=lightwell)
    title=label or ward.landmark
    b.build(kind,title,v,use,extra=' '.join((ward.name,ward.street,ward.industry,use,note)),hours=hours)
    walk(root.shift(x=entry),setback-(6.93 if ward.coast=='E' else 4.17),
        w=min(5.2,w*.313),surface=82 if ward.coast in ('E','N') else 81,c=MARBLE if key%2 else GREY)
    front=b.front
    front.shot('square'+str(code),-w*.467,-setback-6.2,2.184,69,min(29.,1.2+n*2.),hour=8.34+key%7*.987)
    front.shot('lobby'+str(code),entry,1.453,0,83,-6,hour=11.46)
    angle=42+(37*key)%80
    street=island_plots(f,key)
    street.shot('block'+str(code),-83.,9.,31.,-54.,-28,hour=16.12)
    return b

def loop(b,n=0,bend=0.):
    # Keep a direct, continuous path from the threshold to the stairs.
    p=b.floor(n)
    end=b.wy-4.291 if n<b.levels-1 or b.roof or n>0 else b.depth-1.983
    x=b.entry if n==0 else b.well
    route=[(x,1.341,0.),(x,3.984,0.)]
    if x!=bend:route.append((bend,3.984,0.))
    route.append((bend,end,0.))
    if b.well!=bend:route.append((b.well,end,0.))
    p.checkpath('axis'+str(b.code)+'_'+str(n),route)
    if n>0:p.shot('up'+str(b.code)+'_'+str(n),b.well,end,0.,-88,-6,hour=16.353)

def crane(p,x,y,h,v):
    # Galvanised lattice with an access cage, winch and counterweight.
    a=Shape();c=[BRASS,AMBER,TEAL,DENIM,RED][v%5]
    a.block(81,SLATE,0,0,-.223,3.25,3.214,.994)
    for s in (-1,1):
        for j in (-1,1):a.block(91,c,s*.83,j*.83,h*.5,.176,.176,h)
        for i in range(8):
            z=.33+i*(h-1.)/8
            a.strut(91,c,(-.84,s*.826,z),(.84,s*.826,z+h/8),.097)
            a.strut(91,c,(s*.826,.84,z),(s*.826,-.84,z+h/8),.097)
    for j in range(int(h*3.1)):a.block(-91,WHITE,0,-.939,j*.315,.724,.089,.069)
    for x0 in (-.32,.32):a.drum(-91,SLATE,x0,-.979,0,.043,h)
    a.drum(91,SEAL,.0,.0,h-.21,1.822,.819,16)
    a.block(91,c,0,-4.7,h+.659,1.619,20.,.237)
    for r in (-.694,.694):
        a.block(91,c,r,-4.7,h+1.668,.128,19.93,.135)
        for k in range(24):
            t=-14.69+.826*k
            a.strut(91,c,(r,t,h+(.78 if k%2 else 1.679)),(r,t+.83,h+(1.679 if k%2 else .78)),.064)
        for j in (-1,1):a.strut(91,SEAL,(r,0,h+5.3),(r,8.*j-3.52,h+1.686),.069)
    a.block(81,GREY,.0,3.88,h+1.64,1.826,2.43,1.874)
    a.block(91,c,0,0,h+3.59,.299,.31,4.19)
    a.block(91,c,1.627,-1.217,h+.145,1.799,2.272,.163)
    a.block(111,GLAZE,1.644,-1.215,h+1.149,1.738,2.168,1.934)
    a.block(91,c,1.64,-1.234,h+2.095,1.885,2.332,.211)
    a.block(91,BLACK,0,-12.34,h+.436,.734,1.187,.376)
    for u in (-.189,.189):a.drum(91,SEAL,u,-12.34,h-5.227,.024,5.62,6)
    a.block(91,AMBER,.0,-12.34,h-5.23,.643,.192,.327)
    p.pair(a,a,x,y,0,pi*.31)
    p.parcel(x,y,3.749,3.749)

def writing(p,x,y,k,j=0):
    pieces(p,[('desk',x,y,0,k),('chair',x,y+.921,2,k),('.rug',x,y+.313,j,k)])
    light(p,x,y,3.054,'pendant')

def helpdesk(b,matter,action='info',side=-1):
    p=b.front
    x=side*(b.width*.253)
    signal(p,b.code,matter,x,4.681,action,variant=b.code%7)
    pieces(p,[('bench',-x,2.08,2,b.code),('flowers',-x+side*1.622,2.13,0,b.code+1)])
    p.model(('graph',b.code%6),lambda:panel(91,DARK,2.2,1.122,b.code%6),
        -x,.234,1.671,pi,13,dry=True)
    light(p,.0,4.52,3.069,'pendant')

def lecture(p,x0,y0,w,d,m,grade=1):
    q=p.shift(x0,y0)
    tone0=(FELT,FOREST,TEAL,SEAL,DENIM)[m%5]
    a=Shape()
    scale=min(5.29,w-.761)
    a.block(87,ASH,0,.171,1.647,scale,.18,1.655)
    a.block(-96,tone0,0,.267,1.662,scale-.112,.02,1.524)
    a.block(-87,NUT,0,.311,.828,scale-.141,.193,.055)
    for j in range(3):
        for k in range(10):
            z=2.155-.116*k
            dx=.329+.163*sin(j*5+k+m)
            a.block(-96,CREAM,(j-1)*scale*.306,.281,z,dx,.011,.019)
    for s in (-1,1):a.block(-96,AMBER,scale*s*.164,.283,1.624,.014,.011,1.393)
    q.put(a,k=13,dry=True)
    count=max(1,min(4,int((w-1.752)/3.074)))
    for side in (-1,1):
        for j in range(count):
            for i in range(min(6,int((d-2.783)/1.749))):
                x=side*(1.541+j*1.514);y=d-1.647-i*1.741
                q.model('pupil-desk',pupil,x,y,k=13,dry=True)
                make(q,'school',x,y+.647,0.,var=(grade+i)%5)
    if w>=6.2:writing(q,1.739,1.628,m)
    for t in (-.27,.27):light(q,w*t,d*.51,3.072,'tube')
    q.checkpath('class'+str(m),[(0.,d-.857,0.),(0.,1.572,0.)])
    q.shot('school'+str(m),-.217,d-1.143,0.,-85,-5,hour=11.16)

def supplies(p,x,y,n,k,turn=0.,kinds=('locker','supply','crate','repair')):
    for i in range(n):make(p,kinds[(i+k)%len(kinds)],x,y+2.394*i,turn,var=(k+i)%4)

def safety(p,x,y,orientation=0.,v=0):
    def pack():
        a=Shape()
        for s in (-1.,1.):
            a.lathe(91,RED,(s*.181,.0,.027),[(.0,0.),(.134,0.),(.134,.472),(.112,.539),(.023,.559)],12)
            a.drum(91,SLATE,s*.181,0,.564,.026,.071)
            a.block(-91,SEAL,s*.181,.0,.648,.228,.048,.043)
            a.drum(-96,WHITE,s*.181,0,.25,.136,.139)
            a.pole(-91,BLACK,(s*.181+.187,0,.229),(s*.181+.068,0,.619),.022)
        a.block(91,MIST,0,.101,1.61,.72,.208,.641)
        for dx,dz in ((.103,.394),(.394,.103)):
            a.block(-96,RED,.0,-.009,1.597,dx,.018,dz)
        return a
    p.model('first aid',pack,x,y,0.,orientation,13,dry=True)


def pupil():
    a=Shape()
    for x in (-.53,.53):
        a.block(91,BASE,x,0,.358,.041,.421,.696)
        a.block(91,SLATE,x,0,.035,.069,.557,.07)
    a.block(86,ASH,0,0,.726,1.212,.592,.056)
    a.block(-91,DENIM,0,-.264,.511,1.092,.023,.321)
    a.block(-86,NUT,.0,.009,.593,1.118,.472,.039)
    a.block(-96,RED,.19,.053,.765,.243,.297,.029,.06)
    a.block(-96,PAPER,.19,.053,.773,.221,.267,.024,.06)
    a.block(-91,AMBER,-.172,.032,.761,.177,.014,.014,-.165)
    return a

