"""Frontage design and the first occupied address in each new district.
A district has several supporting buildings. This file owns only the addresses
at the head of the household register, civic, trade and guest lots are separate.
"""
import sys
from rooms import *

# From the street outwards. U is measured along the street. Setback includes
# the public footpath. Unlike an origin at the building centre, this convention
# leaves the apron usable if the private depth or stair changes.
QUADS=((1,-1),(-1,-1),(-1,1),(1,1))
def frontage(plans,k,quad,u,setback,avenue=False,yaw=0.):
    return lot(island_plots(plans,k),quad,u,setback,avenue,yaw)

def lot(p,quad,u,setback,avenue=False,yaw=0.):
    sx,sy=QUADS[quad]
    if avenue:return p.shift(sx*setback,sy*u,0.,-pi*.5*sx+yaw)
    return p.shift(sx*u,sy*setback,0.,(0 if sy>0 else pi)+yaw)

def walk(p,d,w=3.89,surface=82,c=GREY,start=.176,lift=.0):
    if d<=.4:return
    def flagstone():
        a=Shape()
        a.block(surface,c,0.,-.5,-.274,1.,1.,.548)
        for side in (-1.,1.):
            a.block(-surface,tone(c,.77),side*.462,-.5,.004,.074,1.,.017)
            a.block(-90,tone(BRASS,.78),side*.394,-.5,.008,.009,1.,.018)
        return a
    p.model(('paving',surface,c),flagstone,0,-start,.053+lift,k=10,size=(w,d,1.))
    p.parcel(0,-start-d*.5,w,d,1)

def sunbed(k):
    a=Shape()
    timber=WOOD[k%8];cloth=FABRIC[k%8]
    for x in (-.333,.333):
        a.block(87,timber,x,.0,.32,.053,1.956,.097)
        for y in (-.75,.75):a.block(87,timber,x,y,.145,.061,.066,.29)
        a.strut(87,timber,(x,.317,.324),(x,.863,.926),.054,.073)
        a.strut(87,timber,(x,.799,.312),(x,.699,.725),.033)
    loft(a,97,cloth,0,-.329,.328,.723,1.252,.083,.037)
    a.strut(97,cloth,(0,.294,.376),(0,.811,.955),.717,.094)
    a.strut(-96,PAPER,(0,.574,.809),(0,.656,.907),.533,.15)
    return a

def shade(k):
    a=Shape()
    a.drum(81,GREY,0,0,0,.28,.081,12)
    a.drum(87,ASH,0,0,.082,.033,2.587,10)
    for j in range(10):
        def spoke(i):return (1.7*cos(i*pi/5),1.7*sin(i*pi/5),2.153)
        c=PAPER if j%2 else PAINT[k%9]
        x,y=spoke(j),spoke(j+1)
        a.face(96,c,[(0.,0.,2.683),x,y])
        a.face(-96,tone(c,.83),[y,x,(0.,0.,2.682)])
        a.face(-96,c,[x,(x[0],x[1],2.007),(y[0],y[1],2.007),y])
        a.pole(-87,ASH,(0,0,2.673),x,.019,n=6)
    return a

def pool(p,w,d,temperature=False,finish=0):
    # Finished floor below the water. Coping can be climbed from either side.
    # A ladder spanning the infinity channel is kept clear of the step lane.
    a=Shape()
    tile=srgb('6baba9') if not temperature else srgb('558789')
    water=srgb('449cb0') if not temperature else srgb('90b5ab')
    lip=PAPER
    if finish:
        # Keep the threshold and all step heights at the original datum.
        # The viewing edge, lining and coping vary independently of it.
        tile,water,lip=map(srgb,{
            1:('345868','357893','cec7b6'),2:('30948d','3dabaa','ece4c8'),
            3:('a27955','849f89','c19a69'),4:('44484c','51868b','9c8b78'),
            5:('355982','517ea4','cbc6b7'),6:('71a3af','5ea7b5','e4e1d9')
        }[finish])
    for side in (-1.,1.):
        for mat,col,z,h,extra in ((89,tile,.482,.958,.0),(85,lip,.989,.087,.081)):
            a.block(mat,col,(w*.5+.119)*side,0,z,.237+extra,d+.448+extra,h)
            if side<0:
                if mat==89 and finish in (1,2):
                    a.block(81,tile,.0,-d*.5-.127,.136,w,.267,.272)
                    a.block(111,GLAZE,.0,-d*.5-.047,.616,w,.091,.694)
                    n=math.ceil(w/1.816)
                    for j in range(n+1):
                        x=w*(j/n-.5)
                        a.block(91,BRONZE,x,-d*.5-.171,.618,.072,.149,.712)
                else:
                    a.block(mat,col,0,(d*.5+.12)*side,z,w,.239+extra,h)
            else:
                gap=1.739
                for x in (-1.,1.):a.block(mat,col,x*(w+gap)*.25,(d*.5+.12)*side,z,(w-gap)*.5,.239+extra,h)
        a.block(-123,LAMP,side*(w*.5-.012),0,.59,.054,d-.117,.066)
        a.block(-90,BRASS,side*(w*.5+.289),0,.881,.093,d+.466,.058)
        for j in range(max(2,round(d/.18))):
            a.block(-85,GREY,side*(w*.5+.333),j*.18-d*.5,.966,.136,.057,.029)
    # Basin floor. A full-width lip would block the path to the pool.
    a.block(89,tile,0,0,.062,w,d,.112)
    if finish in (1,5):
        for sign in (-1.,1.):
            y=sign*d*.241
            a.block(-89,DENIM,0.,y,.127,w-.786,.126,.024)
            for edge in (-1.,1.):
                a.block(-89,DENIM,edge*(w*.5-.442),y,.127,.116,.819,.024)
                a.block(-89,lip,edge*(w*.5-.023),y,.476,.047,.129,.697)
    elif not temperature:
        for j in range(1,6):
            a.block(-89,tone(tile,.63),w*(j/6.-.5),0,.124,.042,d,.016)
    if finish:
        from sundecks import apron
        apron(a,w,d,finish,lip)
    # The shared water shader can change with light and snow.
    a.block(-108,water,0,.0,.869,w-.008,d-.008,.029)
    peak=d*.5+.119
    step=lip if finish else CREAM
    a.block(-85,step,0,peak,.5145,1.726,.371,1.029)
    for direction,level,run in [(-1,.119,2.314),(1,.008,2.518)]:
        for j in range(1,7):
            z=1.029+(level-1.029)*j/7.
            a.block(-85,step,0,peak+direction*run*j/7.,z*.5,1.726,run/7.+.009,z)
        ramp(a,85,step,1.726,peak,1.029,peak+direction*run,level)
    for side in (-1.,1.):
        x=side*.756
        for y in (-2.05,2.05):
            a.drum(91,MIST,x,y+d*.5+.117,.16,.026,1.006,8)
            a.pole(91,MIST,(x,y+d*.5+.117,1.166),(x,d*.5+.118,1.988),.031,n=8)
    for x in (w*.5-1.48,w*.5-.867):
        y=-d*.5
        a.pole(91,MIST,(x,y-.192,.9),(x,y-.192,1.412),.032)
        a.pole(91,MIST,(x,y-.192,1.412),(x,y+.341,1.412),.032)
        a.pole(91,MIST,(x,y+.341,1.412),(x,y+.341,.166),.032)
    for j in range(4):a.block(91,MIST,w*.5-1.166,-d*.5+.34,.223+j*.226,.669,.136,.031)
    p.put(a)
    p.parcel(0,0,w+.6,d+.6)
    p.checkpath('pool.steps',[(0,d*.5+2.577,0),(0,d*.5+.142,1.01),(0,d*.5-2.044,.159)])

def spa(shell,hot=False):
    from sundecks import terrace
    terrace(shell,hot,pool,sunbed,shade)

def porch(shell,reach,cover=0,back=False):
    base=shell.floor(cover)
    p=base if not back else base.shift(0,shell.depth,0,pi)
    s=shell.s;w=shell.width-.566
    a=Shape()
    a.block(88,ASH,0,-reach*.5,-.111,w,reach,.209)
    for x in np.linspace(-w*.5+.187,w*.5-.187,max(4,round(w/3.1)+1)):
        if abs(x-(0. if back else shell.entry))<1.736:continue
        if not cover:a.drum(87,s.trim,x,-reach+.179,-2.055,.111,2.013,8)
        a.block(s.rail,s.trim,x,-reach+.189,1.388,.152,.155,2.89)
        for side in (-1,1):
            if abs(x+side*.671)<w*.5:a.strut(-s.rail,s.trim,(x,-reach+.189,2.136),(x+side*.642,-reach+.189,2.796),.093,.127)
    a.block(s.rail,s.trim,0,-reach+.167,2.848,w+.315,.188,.206)
    for sign in (-1.,1.):
        x=(w*.5-.186)*sign
        a.baluster(s.rail,s.trim,(x,-.084,.0),(x,-reach+.186,.0))
        gate=(0. if back else shell.entry)+sign*1.649 if not cover else 0.
        a.baluster(s.rail,s.trim,(x,-reach+.186,.0),(gate,-reach+.186,.0))
    a.strut(s.roof,s.tile,(0,-.092,3.115),(0,-reach-.325,2.919),w+.639,.112)
    if not cover:
        for sign in (-1,1):
            for j in range(2):
                y=-(j+1)*.689
                for x in np.arange(1.878,w*.5-.16,.237):
                    a.block(-87,tone(ASH,.81),x*sign,y,-.01,.01,1.379,.018)
    p.put(a)
    for sign in (-1,1):
        make(p,'bench',sign*(w*.5-1.669),-.67,0,var=3,k=10)
    p.parcel(0,-reach*.5,w,reach,1)

# Skin, storeys, depth and width, dominant front and separate rear rooms,
# architectural amenity. Upper storeys have their own programme.
HOMES=[
 ('pine',2,16,15,'salon','queen','bath','log'),
 ('slate',2,14,16,'trade','bunks','bath',''),
 ('lodge',2,17,16,'studio','desk','bath',''),
 ('timber',2,16,18,'trade','bunks','bath','log'),
 ('villa',2,22,20,'salon','hearth','bath','spa'),
 ('row',2,14,14,'share','kitchen','bath',''),
 ('alpine',2,16,18,'work','kitchen','bath',''),
 ('weather',1,14,16,'dorm','bunks','repair','porch'),
 ('orchard',2,19,17,'salon','bath','repair','porch'),
 ('ochre',2,16,15,'trade','twin','bath',''),
 ('winery',3,21,19,'salon','bath','library','porch'),
 ('brick',2,18,18,'trade','bath','queen',''),
 ('precast',3,18,14,'dorm','bath','cot',''),
 ('brick',1,16,14,'salon','twin','queen','garden'),
 ('stilt',1,14,16,'trade','mattress','single','high'),
 ('rust',1,16,14,'dorm','repair','bunks',''),
 ('modern',3,21,19,'salon','library','bath','balcony'),
 ('tower',9,22,21,'work','library','bath','spa'),
 ('school',4,17,18,'share','kitchen','bath',''),
 ('terra',5,21,19,'salon','grand','bath','balcony'),
 ('row',2,14,18,'studio','bath','cot',''),
 ('villa',3,24,19,'salon','desk','bath','spa'),
 ('loft',3,19,18,'studio','drawing','bath',''),
 ('pier',3,16,17,'trade','bath','twin','porch'),
 ('precast',4,16,15,'dorm','cot','bath',''),
 ('loft',3,18,17,'trade','bath','desk','balcony'),
 ('stilt',1,16,14,'salon','twin','single','high'),
 ('shell',1,17,18,'trade','queen','single','porch'),
 ('tropic',2,17,18,'salon','bath','queen','porch'),
 ('villa',2,23,19,'salon','bath','drawing','spa'),
 ('pier',2,18,16,'trade','twin','bath','porch'),
 ('palapa',1,14,14,'salon','single','cot',''),
 ('reef',2,18,17,'work','bath','kitchen','balcony'),
 ('timber',1,15,14,'trade','cot','repair',''),
 ('stilt',1,17,15,'studio','twin','single','high'),
 ('shell',1,16,18,'salon','desk','queen','high'),
 ('pier',1,16,15,'trade','queen','drawing','porch'),
 ('reef',2,17,14,'trade','bath','single','high'),
 ('slate',1,14,15,'work','kitchen','cot',''),
 ('modern',2,23,19,'salon','bath','grand','spa'),
 ('tropic',1,15,14,'trade','single','cot','porch'),
 ('pier',2,17,16,'trade','bath','single','porch'),
 ('reef',2,14,14,'salon','twin','bath',''),
 ('pine',1,16,15,'work','twin','kitchen','log'),
 ('slate',2,15,14,'share','bath','kitchen',''),
 ('lodge',1,14,14,'salon','twin','desk','log'),
 ('pier',2,14,16,'trade','bath','cot','porch'),
 ('row',2,16,18,'dorm','bath','twin',''),
 ('alpine',1,14,15,'work','cot','kitchen',''),
 ('pine',1,15,16,'salon','desk','single','log')]


def wings(shell,use,seed):
    kind,level,w,d,face,left,right,benefit=use
    luxe=benefit=='spa'
    apartment(shell,0,seed,(left,right),face,luxe=luxe)
    upper=[('queen','twin','work'),('desk','queen','salon'),('twin','single','studio'),
           ('grand','bath','quiet'),('single','bath','salon'),('bath','twin','studio'),
           ('desk','single','rent'),('bath','studio','salon'),('queen','bath','work'),
           ('grand','bath','salon'),('bath','grand','quiet'),('screen','bath','rent')]
    for i in range(1,level):
        a,b,f=upper[(seed+i*3)%len(upper)]
        if i==level-1 and luxe:a,b,f='grand','bath','quiet'
        elif level>2:
            if shell.node.key==33:
                a,b,f=[('bunks','bath','share'),('bath','studio','dorm'),('twin','bath','studio')][(i-1)%3]
            elif shell.node.key==39:
                a,b,f=[('cot','bath','rent'),('bath','twin','share'),('bunks','bath','dorm')][(i-1)%3]
            elif shell.node.key==37:a,b,f=('studio','bath','work') if i==1 else ('grand','bath','studio')
            elif 'bath' not in (a,b):
                if i%2:a='bath'
                else:b='bath'
        apartment(shell,i,seed+i,(a,b),f,luxe=luxe)
    if luxe:spa(shell,shell.node.key in (19,54))
    elif benefit in ('porch','high','log'):porch(shell,2.039)
    elif benefit=='balcony':porch(shell,2.56,cover=level-1)
    if benefit=='log':
        p=shell.front
        for j in range(5):
            for i in range(5-j):
                x=w*.5+.49+i*.264+j*.134
                a=Shape()
                a.pole(86,NUT,(0,-1.117,0),(0,.947,0),.145,n=9)
                a.pole(-87,ASH,(0,-1.142,0),(0,-1.113,0),.119,n=9)
                p.put(a,x,1.533,-.023+j*.247)
        p.parcel(w*.5+1.,1.533,1.531,2.02)
    if benefit=='garden':
        porch(shell,1.92,back=True)
        p=shell.front.shift(0,d+3.84)
        for side in (-1.,1.):
            for i in range(3):
                b=Shape();c=ASH
                b.block(87,c,0,0,.057,4.2,1.07,.222)
                b.block(100,tone(NUT,.43),0,0,.163,4.06,.934,.074)
                p.put(b,4.249*side,i*1.712)
                for j in range(6):
                    make(p,'flowers',4.25*side+(j-2.5)*.621,i*1.712,z=.19,var=j%3,k=10)

def create(plans,k,code,point,use,name,serial,v,kind='home',text=None,reach=8.2,photos=True):
    skin,levels,w,d,face,left,right,perk=use
    z=1.236 if perk=='high' else .098
    b=Shell(point,code,skin,w,d,levels,elevation=z,entry=((v%3)-1)*.439,
            roof=perk=='spa',yard=perk=='garden',terrace=levels-1 if perk=='balcony' else -1,
            inner=85 if perk=='spa' else 112)
    b.build(kind,name,serial,text or DIST[k].street,extra='住宅 '+DIST[k].street+' '+str(levels)+'层'+
            (' 屋顶泳池' if b.roof else '')+(' 豪宅' if perk=='spa' or kind=='manor' else ''))
    walk(point.shift(b.entry),reach,3.66,88 if perk=='high' else 82,c=ASH if perk=='high' else CREAM)
    wings(b,use,v)
    if photos:point.shot(str(code)+'_home',-w*.84,-15.1,2.16,48,min(18,levels*3-2),hour=14.47)
    return b

def main(f):
    assert len(HOMES)==50
    for j,use in enumerate(HOMES):
        k=15+j
        w=DIST[k]
        # Deep lots at holiday villas, exposed row houses on the industrial
        # edge and tight alleys on the narrow islands out to sea.
        compact=k in (57,61,59,63,53)
        avenue=k in (16,20,21,23,27,29,32,33,34,36,38,39,41,42,44,48,50,51,54,55,58,62,64)
        road=(7. if w.coast=='E' else 4.4)
        setback=road+[11.6,10.92,12.4,13.05,11.2,12.9,14.1][(k+2)%7]
        u=(29.93 if compact else (34.,30.3,36.4,33.2,38.2,31.4,35.7)[k%7])
        angle=(0.,.0,.0,.043,-.073,.0,.0,.086,-.034,.0)[k%10]
        p=frontage(f,k,0,u,setback,avenue,angle)
        name=(w.name if not w.home.startswith(w.name) else '')+w.home
        create(f,k,k*100+1,p,use,name,100+j,k,reach=setback-road-2.)
    f.end()

if __name__=='__main__':main(Plans(*sys.argv[1:3],'Homes'))

