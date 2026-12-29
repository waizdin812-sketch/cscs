"""Northport. Two-sided mercantile blocks with service alleys and walk-ups."""
from citywork import *
from shopfit import fit,fixtures,indoor
import visitors

# Sign, interior family, number of floors, masonry, coping, and enamel.
INKS=('#113e36','#713030','#183350','#943e1b','#25333a','#315754','#53394a','#5f533a')
BRICKS=[(.293,.083,.041),(.451,.179,.082),(.28,.129,.089),(.534,.309,.161),
        (.314,.224,.181),(.179,.109,.071),(.216,.071,.045),(.338,.147,.105)]
PAINT=[BOTTLE,PLUM,INDIGO,UMBER,IRON,AQUA,(.192,.069,.116),(.224,.167,.092)]
CUTSTONE=[(.702,.615,.484),(.474,.381,.283),(.674,.627,.555),(.574,.522,.436)]
BLOCKS=[
    [('BAY STREET DINER','diner',4,0,1),('BEACON BOOKS','book',5,4,0),('PARK ROW','lobby',8,2,2)],
    [('ORBIT MOBILE','phone',4,3,2),('NORTHPORT MARKET','mart',3,0,0),('PIER No. 9','diner',5,6,4)],
    [('HUDSON & CO.','lobby',7,1,0),('WINDWARD CAFE','diner',4,2,3),('LANTERN SUPPLY','mart',5,0,1)],
    [('PACIFIC CAMERA','phone',3,6,4),('CLIFTON HOTEL','lobby',8,4,6),('GRAND PHARMACY','mart',4,1,0)],
    [('CROSSING POST','lobby',3,3,0),('DOCKSIDE COFFEE','diner',2,0,4),('BAY PROVISIONS','mart',5,2,3)],
    [('OAK HOUSE','lobby',5,4,4),('REDWOOD BAKERY','diner',4,7,1),('PARKSIDE PRINT','book',3,6,6)],
    [('FOURTH ST. GIFTS','mart',3,5,6),('EASTERN BANK','lobby',5,2,0),('CARVER INN','lobby',4,1,4)],
    [('SANDWICH CLUB','diner',2,4,1),('SOUTH QUAY ARTS','book',4,6,3),('UNION LAUNDRY','lobby',3,0,0)]]
DEPTH=14.83
STAIR_X=-2.1
STAIR_Y=9.438

def water_tower(s,salt):
    g,b=Mesh(),Mesh()
    r=1.528+.211*(salt%2)
    for i in range(6):
        a=i*pi/3
        x=r*.737*cos(a);y=r*.737*sin(a)
        m=r*.737*cos(a+pi/3);n=r*.737*sin(a+pi/3)
        box(g,9,IRON,x,y,1.271,.118,.118,2.542)
        b.beam(9,IRON,(x,y,.246),(m,n,2.28),.047,.047)
        b.beam(9,IRON,(m,n,.246),(x,y,2.28),.047,.047)
        b.beam(9,ZINC,(x,y,2.386),(m,n,2.386),.141,.147,(0,0,1))
    tube(g,4,(.193,.099,.043),(0,0,2.405),(0,0,5.842),r,20)
    for z in (2.572,2.963,3.742,4.533,5.14,5.619):tube(b,9,IRON,(0,0,z),(0,0,z+.043),r+.028,22)
    tube(g,55,ASH,(0,0,5.821),(0,0,6.685),r+.17,20,.18)
    tube(g,9,ZINC,(0,0,.016),(0,0,2.4),.141,8)
    for a in (-1,1):
        box(b,9,ASH,a*.276,-r-.121,2.92,.038,.067,5.79)
    for k in range(18):
        box(b,9,ASH,0,-r-.121,.142+.315*k,.594,.049,.047)
    s.put(g,kind=11);s.put(b,kind=1)
    s.scene.stats['tanks']+=1

def airbox(s,d=1.):
    g,b=Mesh(),Mesh()
    for v in (-.334,.334):
        cap(g,9,IRON,v*d,0,0,.117*d,.638*d,.105*d)
        box(b,9,IRON,v*d,.241*d,-.178*d,.101*d,.083*d,.401*d)
        b.beam(9,ZINC,(v*d,-.28*d,0),(v*d,.225*d,-.38*d),.07*d,.049*d,(1,0,0))
    cap(g,20,(.597,.575,.491),0,0,.099*d,1.042*d,.506*d,.621*d)
    tube(b,9,IRON,(.134*d,-.251*d,.411*d),(.134*d,-.269*d,.411*d),.265*d,14)
    tube(b,20,ZINC,(.134*d,-.274*d,.411*d),(.134*d,-.292*d,.411*d),.077*d,9)
    for j in range(9):
        y=(j-4)*.051;w=2*np.sqrt(.257**2-y*y)
        box(b,20,ALLOY,.134*d,-.286*d,(.411+y)*d,w*d,.014*d,.016*d)
    box(b,59,PLUM,-.318*d,-.259*d,.551*d,.211*d,.026*d,.077*d)
    s.put(g,kind=1);s.put(b,kind=3)

def escape(s,drop=False):
    g,b=Mesh(),Mesh()
    # Railed landing with a 760 mm slot for the descending steel stair.
    for a in (-1,1):
        box(g,9,IRON,a*1.93,-.705,.088,.119,1.428,.153)
        g.beam(9,IRON,(a*1.93,-.076,-.672),(a*1.93,-1.312,.054),.083,.093,(1,0,0))
        for u in (.227,1.402):box(g,9,IRON,a*1.953,-u,.596,.071,.071,1.049)
        box(g,9,IRON,a*1.948,-.761,1.131,.067,1.391,.068)
        for j in range(7):box(b,9,IRON,a*1.945,-.333-j*.149,.62,.027,.022,.962)
        for z in (.139,.574,1.131):box(g,9,IRON,0,-1.405,z,3.975,.08,.062)
    for i in range(25):box(b,9,ASH,(i-12)*.151,-1.387,.605,.026,.028,1.039)
    cap(g,9,ASH,0,-.352,.071,3.82,.561,.061)
    for x in (-1.62,1.62):box(g,9,ASH,x,-.971,.1,.612,.921,.071)
    for y in (-.712,-1.286):
        g.beam(9,IRON,(-1.36,y,.041),(1.36,y,-H+.149),.067,.187)
        b.beam(9,ASH,(-1.36,y,.967),(1.36,y,-H+1.063),.049,.057)
        for j in range(5):
            t=j*.25
            box(b,9,IRON,-1.36+2.72*t,y,.546-H*t,.043,.043,.941)
    if drop:
        for x in (-1.918,-1.33):box(g,9,IRON,x,-1.402,-1.03,.051,.055,2.119)
        for j in range(7):box(b,9,IRON,-1.624,-1.403,-.31*j,.584,.053,.033)
    for j in range(17):
        t=(j+.5)/17
        box(b,9,IRON,-1.36+2.72*t,-1.,-H*t+.085,.174,.604,.062)
    s.put(g,kind=1);s.put(b,kind=3)

def balcony(s,w):
    g,b=Mesh(),Mesh()
    box(g,0,CURB,0,-.543,.069,w,1.06,.167)
    for a in (-1,1):
        box(g,9,IRON,a*(w*.5-.052),-.543,1.125,.057,1.065,.067)
    for z in (.27,1.113):box(g,9,IRON,0,-1.047,z,w,.062,.073)
    for x in np.linspace(.057-w*.5,w*.5-.057,round(w/.147)):
        box(b,9,IRON,x,-1.045,.679,.031,.032,.981)
    s.put(g,kind=1);s.put(b,kind=3)

def glow_sign(s,head,accent):
    g=Mesh()
    cap(g,9,IRON,0,0,-1.616,.36,1.429,3.243)
    for a in (-1,1):
        p=s.sub(a*.195,0,.006,a*pi/2)
        named(p,head,1.369,3.115,INKS[accent],'#ffe59a',style='ribbon')
        box(g,12,LAMP,a*.176,-.735,0,.059,.056,3.238)
        box(g,9,IRON,0,.842,a*1.159,.167,.385,.106)
    s.put(g,kind=1)

def awning(s,w,idx,full=True):
    g,b=Mesh(),Mesh()
    style=idx%2
    c=PAINT[idx]
    count=2*round(w*.87)+1 if full else 1
    for j in range(count):
        x=w*((j+.5)/count-.5)
        shade=c if (j+style)%3!=2 else SHELL
        g.beam(59,shade,(x,-.04,0),(x,-1.254,-.226 if style else -.446),w/count+.009,.046,(1,0,0))
        v=-.226 if style else -.446
        box(g,59,shade,x,-1.254,v-.132,w/count+.006,.036,.273)
    for x in (-w*.422,w*.422):
        tube(b,9,IRON,(x,-.084,.119),(x,-1.272,-.189 if style else -.431),.025,7)
        b.beam(9,ZINC,(x,0,-.981),(x,-1.203,-.331),.043,.046,(1,0,0))
    s.put(g,kind=1);s.put(b,kind=3)


def entrance(s,w,name,kind,idx,c,key):
    g,b=Mesh(),Mesh()
    half=w/2
    accent=PAINT[idx]
    frame=IRON if idx in (0,2,4,6) else accent
    # Set-back vestibule, transom, full-height showcases with solid kick plates.
    offset=.0 if key%2 else .653
    wide=1.985
    for a in (-1,1):
        q=half-.434
        box(g,0,c,q*a,.085,1.826,.848,.448,3.648)
        cap(g,0,CURB,q*a,.035,.014,.961,.551,.693)
        cap(g,0,c,q*a,.035,2.526,.986,.568,.171)
        left,right=.5*wide,half-.826
        center=a*.5*(left+right)
        span=right-left
        box(g,59,accent,center,.177,.261,span,.321,.522)
        box(g,19,GLASS,center,.164,1.659,span,.048,2.279)
        box(b,20,BRUSH,center,.068,.544,span,.402,.073)
        box(b,9,frame,center,.086,2.401,span,.139,.091)
        for x in np.linspace(left,right,max(3,round(span/1.53)+1)):
            box(b,9,frame,x*a,.131,1.668,.083,.173,2.362)
        if offset:
            box(g,19,GLASS,.5*wide*a,.171+offset*.5,1.243,.074,offset,2.486)
            box(g,59,accent,.5*wide*a,.149+offset*.5,2.664,.126,offset,.381)
    door(g,b,59,accent,0,.153+offset,0,wide,lead=frame)
    box(g,59,accent,0,.145,3.212,w-.688,.331,.843)
    box(b,20,ALLOY,0,-.041,2.844,w-.677,.172,.056)
    named(s.sub(0,-.106,3.271),name,min(w-2.187,8.131),.757,INKS[idx],style='plain',frame=accent)
    for x in (-2.468,0.,2.468):
        q=(x,-.745,3.733)
        tube(b,9,frame,(x,-.222,3.628),q,.024,7)
        tube(b,9,IRON,q,(x,-.714,3.575),.053,8,.219)
        tube(b,12,LAMP,(x,-.71,3.569),(x,-.71,3.552),.173,8)
    if kind=='diner':
        for a in (-1,1):awning(s.sub(a*(half*.5+.031),-.029,2.86),half-1.809,idx)
    elif kind in ('mart','book') or key%3==0:
        awning(s.sub(0,-.054,2.84),w-1.538,idx,False)
    else:
        cap(g,9,IRON,0,-.919,2.563,4.79,2.001,.182)
        cap(b,20,ZINC,0,-.942,2.714,4.901,2.093,.098)
        cap(b,67,LAMP,0,-.862,2.498,2.417,.516,.083)
        for a in (-1,1):
            tube(b,9,BRUSH,(a*1.906,-1.838,2.805),(a*1.906,-.16,3.998),.027,7)
    if key%3!=1:glow_sign(s.sub(half-.964,-.965,5.19),name.split()[0],idx)
    named(s.sub(-half+.461,-.233,1.577),str(101+key*4),.694,.251,'#263036',style='frame',kind=3)
    s.put(g,solid=True);s.put(b,kind=1)

def storey(s,w,finish,c,accent,flavour,cornice=False):
    g,b,e=Mesh(),Mesh(),Mesh()
    h=w*.5;m=51 if flavour==2 else 1
    # Side walls return to the party line. Deep reveals and window heads
    # cast a separate shadow from the load-bearing brick pilasters.
    for a in (-1,1):
        cap(g,m,finish,a*(h-.126),DEPTH*.5,0,.252,DEPTH,H)
    bays=4 if w<15.6 else 5
    step=(w-.758)/bays
    for j in range(bays):
        x=(j-(bays-1)*.5)*step
        span=(1.29,1.78,1.89,1.42)[flavour]
        h1=.751 if flavour!=2 else .39
        h2=2.882 if flavour!=1 else 3.023
        a=step*.5
        v=span*.5
        for k in (-1,1):
            box(g,m,finish,x+k*(a+v)*.5,.123,H*.5,a-v,.246,H)
        window(g,b,m,finish,x-v,x+v,.123,0,h1,h2,lead=accent)
        box(e,0,c,x,-.061,h2+.088,span+.331,.348,.176)
        if flavour==2:
            box(g,0,c,x+a,-.086,H/2,.406,.373,H)
            for k in (-.098,.098):box(b,0,c,x+a+k,-.279,H/2,.067,.117,H)
            box(b,9,accent,x,-.058,.339,span+.063,.182,.069)
        elif flavour==1:
            for t in np.linspace(-1,1,7):
                box(b,0,c,x+t*span*.538,-.033,h2+.169+.084*(1.-t*t),span*.166,.274,.264)
        else:
            box(b,1,finish,x,-.048,h1-.216,span,.193,.112)
        if cornice:
            for u in (-.604,.604):
                cap(e,0,c,x+u,-.184,H-.412,.237,.341,.297)
    for a in (-1,1):
        cap(g,m,finish,a*(h-.19),.115,0,.381,.331,H)
        if flavour==3:cap(g,0,c,a*(h-.236),-.112,0,.422,.327,H)
    box(e,0,c,0,.014,H-.11,w-.011,.318,.074)
    # Rear paired warehouse windows. The stair is always kept behind a solid wall.
    rear=DEPTH-.124
    wall(g,1,finish,-h+2.871,h-2.871,rear)
    for a in (-1,1):
        x=a*(h-1.631)
        window(g,b,1,finish,x-1.239,x+1.239,rear,sign=1)
        box(g,1,finish,a*(h-.196),rear,H*.5,.397,.247,H)
    if cornice:
        for z,t,d in ((H-.174,.141,.559),(H-.059,.116,.768),(H+.049,.107,.556)):
            box(e,0,c,0,-.109,z,w,d,t)
    s.put(g,10,True);s.put(e,11);s.put(b,1)

@indoor
def office_floor(s,w,style):
    # The return stair remains visible and usable at every landing.
    g,b=Mesh(),Mesh()
    x=0.;h=w*.5;u=h+STAIR_X
    for px,py,dx,dy in ((x,STAIR_Y*.5,w,STAIR_Y),((u-1.595-h)*.5,STAIR_Y+2.456,u-1.595+h,4.912),
                           ((h+u+1.595)*.5,STAIR_Y+2.456,h-u-1.595,4.912),(0,(DEPTH+STAIR_Y+4.912)*.5,w,DEPTH-STAIR_Y-4.912)):
        cap(g,33 if style%2 else 22,WOOD if style%2 else TILE,px,py,-.197,dx,dy,.197)
    wall(g,3,LINEN,-h,-1.114,6.874)
    wall(g,3,LINEN,1.114,h,6.874)
    door(g,b,3,LINEN,0,6.874,0,2.228,TEAK)
    # Floor-level radiators, recessed storage and a work bench facing the light.
    for side in (-1,1):
        for t in range(5):
            y=1.294+t*.807
            box(b,4,TEAK,(h-.638)*side,y,1.096,.694,.802,2.192)
            box(b,4,WOOD,(h-1.)*side,y,1.118,.061,.731,2.063)
            box(b,9,ZINC,(h-1.07)*side,y-.216,1.118,.129,.041,.194)
        for j in range(11):box(b,20,CREAM,side*(.291*w+(j-5)*.132),.427,.36,.108,.213,.568)
        x=side*w*.222
        y=2.53 if style%2 else 3.561
        cap(g,4,WOOD,x,y,.768,3.012,.983,.079)
        for a in (-1,1):
            cap(g,4,TEAK,x+a*1.319,y,.006,.142,.774,.764)
            cap(b,9,IRON,x+a*.592,y+.107,.842,.199,.179,.327)
            cap(b,9,IRON,x+a*.592,y+.107,.997,.656,.113,.406)
            cap(b,59,BLUE,x+a*.592,y+.171,1.011,.617,.032,.368)
            cap(b,59,ASH,x+a*.592,y+.842,.358,.453,.477,.117)
            cap(b,59,ASH,x+a*.592,y+1.036,.43,.448,.117,.434)
            cap(b,9,ZINC,x+a*.592,y+.842,0,.181,.244,.365)
        if style%3==0:box(b,67,LAMP,x,3.096,H-.286,1.86,.386,.093)
    s.put(g,10,True);s.put(b,3)
    s.scene.stats['walkup_floors']+=1

def building(s,w,spec,key):
    name,kind,floors,wallkey,idx=spec
    h=w*.5;finish=BRICKS[wallkey]
    trim=CUTSTONE[key%4];accent=PAINT[idx];style=(key+wallkey*3)%4
    if floors>=7:style=2;finish=(.528,.462,.357)
    s.block(0,DEPTH*.5,w,DEPTH,H*floors+.661)
    # Two separate doors connect each store to its service alley.
    footprint(s,0,-.03,1.8,1.4,4)
    footprint(s,0,DEPTH,1.8,1.76,4)
    footprint(s,0,DEPTH*.5,1.56,DEPTH,4)
    entrance(s,w,name,kind,idx,trim,key)
    g,b=Mesh(),Mesh()
    cap(g,22,TILE,0,DEPTH*.5,-.096,w,DEPTH,.104)
    for a in (-1,1):
        cap(g,1,finish,a*(h-.14),DEPTH*.5,.0,.281,DEPTH,H)
        wall(g,1,finish,(-h if a<0 else 1.),(-1. if a<0 else h),DEPTH-.147,0,H,.284)
    door(g,b,1,finish,0,DEPTH-.147,0,2.)
    box(b,9,IRON,0,DEPTH+.328,2.645,2.764,.921,.092)
    for a in (-1,1):
        tube(b,9,IRON,(a*1.15,DEPTH+.732,2.691),(a*1.15,DEPTH,3.087),.03,6)
    s.put(g,10,True);s.put(b,1)
    # A side aisle on each side of the show room is wide enough for a
    # standing capsule to reach the service door and the stair.
    fit(s,kind,w-3.824,8.397,accent)
    visitors.shop(s,kind,w,key)
    for j in range(floors):
        q=s.sub(0,0,j*H)
        if j:
            storey(q,w,finish,trim,IRON if style!=1 else CREAM,style,j==floors-1)
            office_floor(q,w,style)
            if style in (0,1):escape(q.sub(w*.099,-.013),j==1)
            elif style==3 and j%2:balcony(q.sub(-w*.15,0.),4.736)
            if (j+key)%3:
                airbox(q.sub(.283*w,DEPTH+.292,1.19,pi))
            if style==1 and not j%2:airbox(q.sub(-w*.353,-.314,.629))
        if j+1<floors:
            g,b=Mesh(),Mesh()
            stair(g,b,h+STAIR_X,STAIR_Y,0)
            q.put(g,10,True);q.put(b,kind=3)
    roof=s.sub(0,0,H*floors)
    g,b=Mesh(),Mesh()
    cap(g,8,ASH,0,DEPTH*.5,-.236,w,DEPTH,.236)
    parapet(g,finish,0,DEPTH*.5,0,w,DEPTH,.553)
    for a in (-1,1):drain(b,a*(h-.473),DEPTH+.063,-H*floors,H*floors)
    for x in (-h+1.115,-h+2.141):
        cap(g,1,finish,x,DEPTH-.875,0,.73,.838,1.42)
        cap(g,0,CURB,x,DEPTH-.875,1.42,.841,.931,.133)
    if style==2:
        for j in range(3):
            cap(g,51,finish,0,7.188,1.359*j,w-2.91-2*j,9.-1.11*j,1.359)
            cap(b,0,trim,0,7.188,1.359*(j+1)-.119,w-2.74-2*j,9.13-1.11*j,.163)
        tube(g,9,BRUSH,(0,7.188,3.92),(0,7.188,9.633),.145,8,.056)
        tube(g,12,RED,(0,7.188,9.63),(0,7.188,9.886),.082,8)
    elif key%3==0:water_tower(roof.sub(1.119,6.831),key)
    else:
        for j in range(3):airbox(roof.sub((j-1)*2.482,6.95+1.326*(j%2)),1.8)
    roof.put(g,10,True);roof.put(b,1)
    if key<12:
        en=('海湾街餐馆','航标书店','公园路公寓','新港手机专卖店','新港百货','九号码头餐厅',
            '海湾商务楼','迎风咖啡','灯塔杂货铺','街角相机行','克利夫顿酒店','中心药房')[key]
        s.scene.destination(en,s,0,-1.246)
    s.scene.stats['mercantile']+=1


def street_lines(s,d):
    f,g=Mesh(),Mesh()
    for a in (-1,1):
        line(f,a*.128,10,a*.128,d,.111,.017,YELLOW)
        line(f,a*5.626,10,a*5.626,d,.121)
        for y in range(14,d-3,7):line(f,a*3.184,y,a*3.184,y+2.23,.097)
        for j in range(5):
            y=14.4+j*8.1
            if y+7<d:
                if j==0:line(f,a*3.184,y,a*5.665,y,.107)
                line(f,a*3.184,y+7.893,a*5.665,y+7.893,.113)
        line(f,a*.239,11.291,a*3.185,11.291,.344)
    for x in np.arange(-5.438,5.662,.968):
        box(g,59,MILK,x,8.526,.015,.528,3.226,.009)
    s.put(f,1);s.put(g,1)
    grate(s.sub(1.996,4.931,0.),True)
    for a in (-1,1):
        for y in (12.85,33.129,53.899):grate(s.sub(5.895*a,y,0.,pi/2))

class MirroredCorner:
    """Reflect the pavement and street furniture, never the shop graphics."""
    def __init__(self,base):self.base=base
    def sub(self,x,y,z=0.,turn=0.):return self.base.sub(-x,y,z,-turn)
    def put(self,g,kind=10,solid=False):
        for m,v,f in g.arrays():
            v[:,[0,3]]*=-1
            self.base.scene.add(v,f[:,::-1],m,self.base.coord(),kind,solid)

def corner(s,idx,side):
    # +X is parallel to Bay Street inside a given quadrant.
    h,b=Mesh(),Mesh()
    cap(h,52,CURB,32.521,16.475,0.,52.642,20.554,.151)
    cap(h,52,CURB,32.521,41.648,0.,52.642,17.674,.151)
    cap(h,52,CURB,32.521,53.421,0.,52.642,5.841,.151)
    for y,d in ((6.19,20.56),(32.789,23.54)):kerb(b,6.209,y,0,d,.015)
    for y in (6.194,56.34):kerb(b,6.213,y,52.631,0,.014)
    for y in (26.755,32.79):kerb(b,6.256,y,52.526,0,.014)
    if side:
        h.box(52,CURB,(60.52,31.215,.069),(3.33,50.023,.14))
        kerb(b,62.187,6.195,0,50.029,.017)
    s.put(h,10,True);s.put(b,kind=1)
    # Walkable breaks between the two sidewalks are service lanes.
    for j,x in enumerate((15.017,23.43,35.103,46.681,55.918)):
        pit(s.sub(x,7.848,.152),idx+j,5.859+1.734*sin(x))
    for x in (12.446,29.614,42.667,53.787):lamp(s.sub(x,6.892,.152),0,1.1)
    for y in (14.33,23.104,36.187,48.882):lamp(s.sub(6.947,y,.152,-pi*.5),0,.997)
    for y in (17.585,39.218,45.899):pit(s.sub(7.921,y,.152),idx+round(y),6.743)
    b=Mesh()
    for a in (-1,1):
        box(b,9,IRON,8.44,10.1+a*.32,.707,.073,.043,1.141)
    s.put(b,3)
    hydrant(s.sub(9.282,6.836,.152))
    binbox(s.sub(10.083,7.174,.152))
    for t in (13.37,23.628,29.671,44.246,53.772):
        binbox(s.sub(t,27.627,.012,pi),True,PAINT[(idx*3+int(t))%6])
        grate(s.sub(t+1.64,30.544),False)
        bollard(s.sub(t+1.311,26.791,.051))
    for t in (12.16,21.73,41.383,55.149):
        binbox(s.sub(t,31.952,.012),False,IRON)
    # Overhead service drops across the alley with a visible sag.
    b=Mesh()
    for t in (13.,30.,47.266):
        for j in range(3):
            path=[(t+.28*j,y,5.461+.049*(y-29.65)**2-.039*j) for y in np.linspace(25.874,34.99,9)]
            for a,v in zip(path,path[1:]):b.beam(9,BLACK,a,v,.019,.019,(1,0,0))
    s.put(b,3)

def northport(p):
    s=Local(p,(2360,240,8.816),0.)
    terrace(s,-61.74,61.74,-61.92,61.92,fade=6.38,drop=.252)
    footprint(s,0,0,124.34,124.34,4,0,1)
    g=Mesh()
    cap(g,8,ASPHALT,0,0,-.637,124.384,124.373,.637)
    s.put(g,10,True)
    # Approach the EW coast road, including its original camber at the join.
    for angle,length in ((-pi/2,52.73),(pi/2,23.),(0.,77.24),(pi,51.)):
        q=s.sub(0,0,0.,angle)
        footprint(q,0,31.02,12.361,62.04,1,0,1)
        grade_strip(q.sub(0,62.12),length,12.368,ramp=.31,lane=True)
        street_lines(q,62)
    for i,(a,b) in enumerate(((1,1),(-1,-1),(-1,1),(1,-1))):
        # Work on the natural plan axes. Opposite corners have half-turn symmetry.
        if i<2:corner(s.sub(0,0,0.,i*pi),i,True)
        else:corner(MirroredCorner(s.sub(0,0,0.,(i-2)*pi)),i,True)
        signal(s.sub(a*6.902,b*8.746,.152,pi if a>0 else 0),'BAY ST' if i%2 else '4TH AVE',i>=2)
        edges=(11.47,26.66,43.146,58.699)
        for j,(l,r) in enumerate(zip(edges,edges[1:])):
            x=a*(l+r)*.5
            for row in range(2):
                u=i+4*row
                lot=s.sub(x,b*(11.432 if row==0 else 49.653),.159,pi if (b<0)^(row>0) else 0.)
                building(lot,r-l-.073,BLOCKS[u][j],u*3+j)
    for i,q in enumerate((s.sub(0,0),s.sub(0,0,0.,pi))):
        for x in (-58.55,-44.616,-29.446,-11.932,11.221,24.119,40.163,54.54):
            lamp(q.sub(x,55.5,.153,pi),1)
        for x in (-35.899,-18.16,32.321,51.442):
            pit(q.sub(x,54.944,.153),i+int(x))
        for x in (-31.71,18.423):kiosk(q.sub(x,9.936,.154,pi),'NEWS')
    p.destination('新港街 · 第四大道',s,-9.07,-9.28,.21)
    p.destination('海湾街 · 灯塔巷',s,9.481,29.073,.03)
    visitors.port_street(s)

