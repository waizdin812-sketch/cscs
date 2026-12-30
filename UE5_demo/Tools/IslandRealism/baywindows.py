"""Re-use the seven old double-height brick halls without replacing
a single entrance or touching the furniture attached to saved tenancies.
The cut timber, display cabinets and ironwork here sit in the old blind
openings. Shutters are physical tilted boards with daylight in the gaps.
"""
from stonework import *
from thermal import CEDAR,ENAMEL,PINE,TEAL,BASALT,riverstone

SKIN=(.639,.317,.114)
CLOUD=(.741,.748,.701)
OXBLOOD=(.242,.036,.02)
COAL=(.052,.053,.059)
LAMP=(.837,.502,.131)
PARCHMENT=(.78,.631,.331)

# Entry, Chinese shop name, legend, colour, activity hours, valley sound
HALLS=(
    (133,'星 环 网 吧','ARCADE   /   24 H',8,(0,24),'Relay'),
    (134,'西 岭 木 料 仓','SAWN TIMBER    07 – 17',3,(7,17),'Joiner'),
    (135,'海 湾 咖 啡 馆','COFFEE   ·   PASTRY',7,(7,22),'Porcelain'),
    (136,'松 果 山 舍','PINECONE   /   西 岭',9,(7,22),'Rustle'),
    (137,'潮 声 阅 览 室','LIBRARY   /   08 – 20',1,(8,20),'Courtyard'),
    (138,'食 坊 巷   小 餐 馆','NOODLE HOUSE   10 – 22',0,(10,22),'Trays'),
    (139,'老 码 头 工 作 室','OLD QUAY    ·   帆 具 修 理',11,(7,18),'Workshop')
)

@lru_cache(maxsize=12)
def reveal(hue):
    """A glazed oriel. Direction of local -Y faces the pavement."""
    c=SHADES[hue][1]
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,0,CINDER,.0,-.767,.287,2.417,.919,.812)
    box(g,4,WOOD,.0,-.814,.693,2.434,.881,.097)
    box(g,0,LIME,.0,-1.215,.604,2.537,.348,.152)
    box(g,68,c,.0,-.87,3.737,2.544,1.032,.142)
    box(b,68,tint(c,.837),.0,-1.237,.31,2.321,.128,.457)
    box(b,68,BRONZE,.0,-1.318,.417,2.31,.042,.029)
    for i in (-1,1):
        x=i*1.143
        box(g,68,c,x,-1.262,2.052,.114,.149,3.329)
        box(g,6,WOOD,x,-.54,2.076,.148,.116,3.283)
        box(b,70,GLASS,x,-.868,2.186,.044,.711,2.944)
        for z in (.807,1.116,3.043,3.554):
            box(b,68,c,x,-.881,z,.083,.812,.048)
        for z in (.847,2.911,3.529):
            box(d,68,BRONZE,x,-1.271,z,.142,.166,.082)
            tube(d,68,INK,(x,-1.352,z),(x,-1.381,z),.026,6)
        # Ties under the rain hood with a slow outward flare.
        x*=.89
        tube(b,68,BRONZE,(x,-.411,4.258),(x,-1.302,3.781),.023,7)
        box(b,68,c,x,-.428,4.223,.122,.076,.213)
    for j in range(4):
        x=(j-1.5)*.552
        box(b,70,GLASS,x,-1.221,2.163,.536,.017,2.931)
        if j<3:box(b,68,c,x+.276,-1.245,2.18,.038,.069,2.972)
    for z in (.755,3.038,3.602):box(b,68,c,.0,-1.26,z,2.324,.093,.064)
    for j in range(8):
        x=(j-3.5)*.271
        d.beam(68,BRONZE,(x-.131,-1.268,3.076),(x+.13,-1.268,3.562),.034,.028)
        if j%2:d.beam(68,BRONZE,(x+.131,-1.277,3.076),(x-.13,-1.277,3.562),.037,.028)
    for z in (3.226,.818):
        box(b,67,BULB,.0,-.861,z,2.11,.072,.046)
    return g,b,d

@lru_cache(maxsize=12)
def stock(kind):
    g,b=Mesh(),Mesh()
    things=(PARCHMENT,CARMINE,VINE,SKY,OAK,MARINE,BRONZE,IVORY)
    if kind in ('books','cards','charts'):
        # Stagger spine colour, fill and inclination across successive shelves.
        for j in range(5):
            z=.776+.427*j
            box(g,4,WOOD,.0,-.816,z,2.253,.446,.037)
            x=-1.037
            for i in range(23):
                k=(11*i+5*j+(kind=='cards'))%17
                h=.221+.136*(.5+.5*cos(3.875*k+j))
                w=.069+.057*(.5+.5*sin(k*3.177+1.618*j))
                if x+w>1.065:break
                if j%2 and i>14:break
                c=things[(i*3+j*5+k)%8] if kind!='charts' else tint(IVORY,.767+.179*cos(k))
                shift=.021*cos(2.457*k)
                if (i+3*j)%7!=3:
                    box(b,4,c,x+w*.5,-.89+shift,z+.021+h*.5,w-.009,.263,h)
                    if i%3!=1:box(b,22,IVORY,x+w*.5,-1.025+shift,z+.136,.49*w,.008,.038)
                else:
                    b.beam(4,c,(x+w*.5+.052,-.86,z+.03),(x+w*.5-.011,-.86,z+h),.239,w*.774)
                    x+=.054
                x+=w
        if kind=='charts':
            for j in range(12):
                x=.432+.166*(j%4);z=1.268+.154*(j//4)
                tube(b,22,IVORY,(x,-.651,z),(x,-1.049,z),.078,8)
                tube(b,22,CINDER,(x,-1.042,z),(x,-1.052,z),.049,8)
    elif kind in ('roast','dishes','flask'):
        for j in range(3):
            z=.769+.731*j
            box(g,4,OAK,.0,-.829,z,2.24,.437,.057)
            for i in range(7):
                if (i+j)%6==5:continue
                x=(i-3)*.302
                c=things[(i*3+j)%8] if kind!='dishes' else (CLOUD,MARINE,IVORY)[j]
                if kind=='roast' and j==1:
                    if i<4:shopwares.loaf(b,(i-1.5)*.472,-.843,z+.107,i)
                    continue
                if kind=='dishes' and j%2==0:
                    for a in range(2+(3*i+j)%4):
                        h=z+.026+a*.041
                        tube(b,22,c,(x,-.879,h),(x,-.879,h+.082),.061,8,.131)
                else:
                    shopwares.vessel(b,x,-.863,z+.029,.097,.458+.113*cos(j+i*2.34),i%4,c)
    elif kind in ('arcade','lan'):
        # Desktop consoles with tiered ventilation, an angled control panel
        # and physical illuminated score pips above the tube.
        for j in (-1,1):
            x=j*.536
            c=(CARMINE if j>0 else MARINE) if kind=='arcade' else ENAMEL
            box(g,68,COAL,x,-.742,1.83,.918,.422,2.122)
            box(g,68,c,x,-.927,2.177,.891,.168,1.372)
            box(g,68,INK,x,-1.037,2.149,.842,.044,.684)
            box(g,70,GLASS,x,-1.068,2.139,.781,.016,.611)
            box(b,68,c,x,-1.016,1.643,.92,.282,.13)
            box(b,67,(.41,.694,.913) if j==1 else (.843,.247,.076),x,-1.027,2.72,.811,.046,.168)
            tube(b,68,TIN,(x-.278,-1.094,1.688),(x-.281,-1.081,1.815),.023,6)
            tube(b,68,CARMINE,(x-.281,-1.081,1.787),(x-.281,-1.081,1.862),.053,8)
            for i in range(6):
                xx=x-.321+.127*i
                box(b,68,SLATE,xx,-.971,1.259,.057,.089,.263)
                tube(b,67,things[(j+i)%8],(x+.033+.097*(i%3),-1.044-.063*(i//3),1.708),
                     (x+.033+.097*(i%3),-1.044-.063*(i//3),1.727),.028,6)
            for i in range(17):
                px=x+(-.317+.104*(i%7))
                py=1.911+.094*(i//7)
                box(b,67,things[(i+2*j)%8],px,-1.081,py+.08*cos(i+j),.081,.016,.04)
    elif kind=='timber':
        for i in range(11):
            x=(i-5)*.18
            box(g,4,tint(CEDAR,.91+.231*cos(i*1.85)),x,-.791,1.841,.157,.291,2.187)
            for j in range(2):box(b,6,WOOD,x,-.938,.951+1.542*j,.183,.116,.176)
        for j in range(2):g.beam(6,WOOD,(-.936,-1.057,.957+1.531*j),(.944,-1.052,2.514-j*1.58),.094,.137)
    elif kind=='hike':
        for j in range(7):
            x=(j-3)*.294
            c=things[j]
            b.beam(4,c,(x-.079,-.929,.756),(x+.092,-.727,2.884),.077,.141)
            g.beam(68,INK,(x+.061,-.982,.833),(x-.126,-.891,2.467),.021,.025)
            box(b,68,IVORY,x-.124,-.891,2.441,.047,.048,.216)
            box(b,68,INK,x,-.996,1.829,.163,.166,.243)
            box(b,68,BRONZE,x,-1.017,1.639,.192,.061,.071)
        box(g,4,CEDAR,.0,-.741,1.92,2.241,.139,.071)
    elif kind=='sail':
        for j in range(6):
            x=(j-2.5)*.334
            c=(CARMINE,IVORY,TEAL)[j%3]
            tube(g,4,WOOD,(x,-.824,.742),(x-.053,-.817,3.141),.023,6)
            for m in range(2):
                top=2.97-.956*m-.067*(j%2)
                tube(b,68,c,(x,-.849,top-.693),(x,-.849,top-.476),.063,8,.146)
                tube(b,68,c,(x,-.849,top-.476),(x,-.849,top-.242),.146,8)
                tube(b,68,c,(x,-.849,top-.242),(x,-.849,top),.146,8,.057)
                tube(b,68,BRONZE,(x,-.849,top-.411),(x,-.849,top-.336),.153,9)
    else:raise KeyError(kind)
    return g,b

@lru_cache(maxsize=8)
def fanlight(hue):
    """Recessed fan with a central louvre wheel and a rubbed stone margin."""
    g,b,d=Mesh(),Mesh(),Mesh()
    c=SHADES[hue][1]
    arch(g,d,.0,-.386,.0,1.041,1.084,.168,.41,STONE,13)
    for i in range(12):
        def at(t,r=1.,y=-.573):return (r*cos(t*pi/12.),y,r*sin(t*pi/12.))
        g.face(70,GLASS,[(0,-.452,.0),at(i,1.072,-.452),at(i+1,1.072,-.452)],normal=(0,-1,0))
        b.beam(68,c,at(i,1.),at(i+1,1.),.073,.086)
        b.beam(68,BRONZE,at(i,.39),at(i+1,.39),.073,.049)
        if i>0:b.beam(68,c,at(i,.146),at(i,1.),.069,.043)
        d.beam(68,BRONZE,at(i,.872),at(i+1,.872),.032,.032)
    tube(g,68,BRONZE,(.0,-.673,.016),(.0,-.447,.016),.157,12)
    tube(b,68,INK,(.0,-.687,.016),(.0,-.612,.016),.088,10)
    return g,b,d

@lru_cache(maxsize=5)
def loft(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=CEDAR if k else SLATE
    for side in (-1,1):
        a=(.0,-.697,10.631);t=(10.128*side,-.696,5.872)
        g.beam(4,c,a,t,.437,.292)
        b.beam(4,WOOD,(.0,-.623,9.831),(8.383*side,-.62,5.852),.273,.196)
        g.beam(0,BASALT,(.0,-.896,10.915),(11.093*side,-.897,5.786),.379,.17)
        b.beam(68,BRONZE,(.0,-1.081,10.851),(11.096*side,-1.081,5.731),.095,.146)
        g.beam(4,c,(.0,-.519,6.232),(side*4.318,-.519,8.347),.327,.247)
        for i in range(1,5):
            x=1.949*i*side
            u=10.536-.466*abs(x)
            box(g,4,c,x,-.491,(5.923+u)*.5,.192,.304,u-5.923)
            box(b,68,INK,x,-.711,6.094,.351,.132,.34)
            for h in (-.109,.109):
                tube(d,68,BRONZE,(x,-.724,6.087+h),(x,-.799,6.087+h),.041,6)
        for j in range(22):
            x=side*(j+.5)*.446;h=10.311-abs(x)*.471
            if h>5.967:box(b,4,tint(c,1.+.23*cos(1.338*j)),x,-.179,(h+5.95)*.5,.421,.097,h-5.95)
    box(g,6,c,.0,-.638,5.933,20.92,.339,.318)
    box(g,6,WOOD,.0,-.559,8.161,.226,.321,4.521)
    r=1.257 if k else .982
    tube(g,68,PITCH,(.0,-.872,7.959),(.0,-.525,7.959),r,24)
    tube(g,70,GLASS,(.0,-.904,7.959),(.0,-.879,7.959),r*.917,24)
    for j in range(21):
        z=(j-10)*r*.086
        w=2.*((r*.918)**2-z*z)**.5
        box(b,6,WOOD,.0,-.961,7.957+z,w,.112,.053)
    for i in range(24):
        def point(t):return (r*cos(t*pi/12.),-.948,7.959+r*sin(t*pi/12.))
        g.beam(68,BRONZE,point(i),point(i+1),.163,.148)
        if i%3==1:
            a,y,h=point(i)
            tube(d,68,INK,(a,-1.069,h),(a,-1.017,h),.046,7)
    return g,b,d

@lru_cache(maxsize=6)
def chimney(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    size=.246+k*.021
    c=BRONZE if k%2 else TIN
    box(g,0,CINDER,.0,.0,.386,1.259,1.282,.961)
    tube(g,68,c,(.0,.0,.65),(.0,.0,3.721),size,12)
    for z in (1.041,1.277,2.169,3.671):
        tube(b,68,SLATE,(.0,.0,z),(.0,.0,z+.063),size*1.17,12)
    for a in range(4):
        t=a*pi*.5
        x,y=cos(t),sin(t)
        tube(b,68,TIN,(x*.193,y*.193,3.615),(x*.193,y*.193,4.067),.026,6)
        tube(d,68,INK,(x*1.841,y*1.841,.0),(x*.234,y*.234,2.169),.014,5)
    tube(g,68,SLATE,(.0,.0,4.096),(.0,.0,4.295),.618,12,.091)
    tube(b,68,BRONZE,(.0,.0,4.069),(.0,.0,4.108),.631,12)
    return g,b,d

@lru_cache(maxsize=4)
def vent(k):
    """Condensers with flexible conduits and pitched grilles."""
    g,b,d=Mesh(),Mesh(),Mesh()
    c=tint((SHELL,SLATE,IVORY,TIN)[k%4],.784)
    box(g,68,INK,.0,.0,.151,3.412,1.732,.374)
    box(g,68,c,.0,.0,.812,3.176,1.581,1.146)
    box(g,68,SLATE,.0,.0,1.421,3.318,1.699,.134)
    for i in (-1,1):
        x=i*.784
        tube(b,68,COAL,(x,.0,1.471),(x,.0,1.598),.667,18)
        tube(b,68,c,(x,.0,1.571),(x,.0,1.653),.188,12)
        for j in range(12):
            t=j*pi/6
            d.beam(68,TIN,(x+.133*cos(t),.133*sin(t),1.617),
              (x+.612*cos(t+.16),.612*sin(t+.16),1.621),.059,.093,(.0,.0,1.))
        for j in range(11):
            box(b,68,SLATE,x,-.811,.421+.083*j,1.391,.059,.041)
        for v in (-1,1):
            box(b,68,BRONZE,x+.716*v,-.821,.83,.041,.089,1.016)
    return g,b,d

def crown(s,key,hue):
    """Unbroken old slab is the datum for all roof equipment."""
    if key in (134,136):
        g,b,d=loft(int(key==136))
        s.put(g,11);s.put(b,11);s.put(d,1)
        return
    c=SHADES[hue][1]
    g,b,d=Mesh(),Mesh(),Mesh()
    for sign in (-1,1):
        x=sign*9.986
        box(g,0,CINDER,x,12.,6.038,.421,24.346,.649)
        box(g,68,c,x,12.,6.373,.581,24.399,.097)
        for i in range(7):
            y=i*3.93+.199
            box(b,68,TIN,x,y,6.382,.62,.049,.119)
        y=12.+sign*12.175
        box(g,0,tint(LIME,.87),.0,y,6.027,20.42,.384,.621)
        box(g,68,c,.0,y,6.334,20.52,.524,.137)
        for i in range(2):
            xx=x*.954
            yy=-.489 if i==0 else 24.472
            tube(g,68,c,(xx,yy,.195),(xx,yy,5.731),.083,7)
            for j in range(4):
                h=.461+1.573*j
                tube(b,68,BRONZE,(xx,yy,h),(xx,yy,h+.089),.103,7)
            tube(b,68,TIN,(xx,yy,.299),(xx,yy+(.348 if i else -.348),.111),.086,7)
    for i in range(3):
        t=s.sub(-6.1+4.441*i,14.113+1.63*i,5.798)
        u,v,f=vent((i+hue)%4)
        t.put(u,11);t.put(v,1);t.put(f,3)
    if key in (135,138,139):
        for j in range(2 if key==138 else 1):
            t=s.sub(6.819-j*5.117,6.791,5.803)
            u,v,f=chimney((key+j)%4)
            t.put(u,11);t.put(v,1);t.put(f,3)
    # The rooftop plant has its own quiet compressor hum.
    s.put(g,11);s.put(b,1)
    sound(s,'Chiller',2.651,17.247,6.672,21.134,.121,4.616,pitch=.827+.031*(key%6))


@lru_cache(maxsize=1)
def saw_trestle():
    g,b,d=Mesh(),Mesh(),Mesh()
    for side in (-1,1):
        x=1.134*side
        for sign in (-1,1):
            y=sign*.477
            g.beam(6,WOOD,(x,y,.0),(x,.0,.764),.115,.131,(1.,0.,0.))
        box(g,6,CEDAR,x,.0,.714,.169,1.269,.14)
        box(g,6,OAK,x,.0,.293,.093,.938,.087)
    for i in range(6):
        for j in range((4,5,5,4,3,2)[i]):
            x=.196*sin(i*5+j*3)
            w=3.554+.592*cos(j*2.452+i*.714)
            z=.862+.178*i
            y=(j-1.982)*.22+.112*(i>3)
            box(b,4,tint(OAK,.87+.287*cos(i+3*j)),x,y,z,w,.202,.156)
            for hand in (-1,1):
                box(d,6,CEDAR,x+w*.5*hand,y,z,.008,.198,.149)
                box(d,69,BRONZE,x+w*.5*hand+.007*hand,y,z,.009,.077,.035)
    for x in (-1.216,1.183):
        for z,y,w in ((1.308,-.564,1.063),(1.118,.553,.696)):
            box(b,68,INK,x,y,z,.058,.018,w)
    return g,b,d

@lru_cache(maxsize=3)
def neon(streak):
    """Bent linear tube signs supported on standoffs, on a dark backplate."""
    g,b,d=Mesh(),Mesh(),Mesh()
    for j in range(9):
        x=(j-4)*.362
        c=(MARINE,INK,VINE)[(j+streak)%3]
        box(g,68,c,x,-.396,2.692,.375,.233,5.411)
        for k in range(4):
            a=(x,-.52,.385+1.513*k)
            tube(d,68,TIN,a,(x,-.7,a[2]),.042,6)
        c=(PARCHMENT,(.877,.182,.442),(.153,.554,.94))[(streak+j)%3]
        z=1.317 if j<6 else .926
        y=4.737-.294*cos(j*1.911)
        tube(b,67,c,(x,-.711,z),(x,-.711,y),.037,7)
        tube(b,67,c,(x,-.711,z),(x-.281,-.711,z-.441),.037,7)
    return g,b,d

@lru_cache(maxsize=2)
def rollup(k):
    """Perforated steel gate, roller hood and a low steel weatherstrip."""
    c=(TEAL,SHELL)[k]
    g,b,d=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        box(g,68,INK,1.197*a,-.627,1.979,.139,.313,3.946)
    box(g,68,SLATE,.0,-.662,3.781,2.556,.602,.492)
    for j in range(27):
        z=.1+.126*j
        box(b,68,tint(c,.966+.158*cos(j*1.13)),.0,-.618,z,2.302,.082,.117)
        box(b,68,tint(c,.771),.0,-.664,z-.034,2.304,.036,.036)
        if j in (12,13,14):
            for i in range(13):box(d,68,INK,(i-6)*.161,-.677,z+.013,.101,.011,.038)
    box(g,68,SLATE,.0,-.671,.043,2.391,.198,.123)
    box(d,68,BRONZE,.0,-.713,.934,.471,.158,.174)
    tube(d,68,INK,(.0,-.764,.932),(.0,-.809,.932),.043,6)
    return g,b,d

def window(t,hue,kind,light=True):
    if kind=='neon':
        g,b,d=neon(hue%3)
        t.put(g,10,True);t.put(b,11);t.put(d,3)
        footprint(t,.0,-.314,3.293,.661,0)
        return
    if kind=='roll':
        g,b,d=rollup(hue%2)
    else:
        g,b,d=reveal(hue)
        u,v=stock(kind)
        t.put(u,1);t.put(v,3)
        # One thin sheet at the front and a darker return, inside
        # the sill line. The display does not occupy a standing place.
    t.put(g,10,True);t.put(b,1);t.put(d,3)
    footprint(t,.0,-.716,2.422,1.287,0)
    if light:
        g,b,d=fanlight(hue)
        a=t.sub(.0,.0,3.727)
        a.put(g,11);a.put(b,1);a.put(d,3)

def gables(s,site):
    key,name,legend,hue,hours,noise=site
    country=key in (134,136)
    rows={
      133:('lan','arcade','lan','arcade','lan','arcade'),
      134:('roll','timber','roll','timber','roll','timber'),
      135:('flask','roast','dishes','roast','dishes','flask'),
      136:('hike','flask','charts','hike','cards','flask'),
      137:('books','cards','charts','books','cards','books'),
      138:('dishes','flask','roast','dishes','flask','dishes'),
      139:('roll','charts','sail','sail','charts','roll')
    }[key]
    for j,kind in enumerate(rows):
        x=(2.832,5.672,8.381)[j%3]*(1 if j>=3 else -1)
        window(s.sub(x,.0),hue,kind,key!=134)
    crown(s,key,hue)
    style={133:4,134:5,135:2,136:5,137:1,138:0,139:3}[key]
    if key==133:
        # Preserve the original vertical sign tubes above the shopfront.
        # A shallow aluminium brow collects them above the display glass.
        for sign in (-1,1):
            window(s.sub(sign*10.197,4.172,.0,sign*pi*.5),hue,'neon')
    facade(s,4.194,style,hue,key,3.201,2.452 if country else 2.291)
    shopboard(s,hue,name,style,legend,2.576 if country else 2.427,key,0,5.676)
    if key in (135,137,138,139):
        for sign in (-1,1):
            facade(s.sub(sign*6.119,-.996),7.478,style,hue,key+1,3.534,1.848)
    # The path to the mountain lodge is the top landing of the two
    # external stair flights, rather than a second floating forecourt.
    if key!=136:
        yards.jointed(s,.0,-3.686,19.741,5.678,52,CINDER if key%2 else STONE,-.026,1.011)
        if key==137:
            # Continue the paving around the library's west corner, across
            # the old foundation lip on the residents' approach.
            yards.jointed(s,-11.967,-2.164,4.316,3.784,52,CINDER,.012,1.011)
        for hand in (-1,1):
            x=6.351*hand
            if key==134:
                t=s.sub(x,-2.671,-.018)
                g,b,d=saw_trestle()
                t.put(g,10,True);t.put(b,1);t.put(d,3)
                footprint(t,.0,.0,4.481,1.387,0)
            elif key==133:
                curbgarden.bed(s.sub(x,-2.722,-.031),5.311,1.32,2152+hand,.391,0,1)
                publicworks.bench(s.sub(x,-3.876,-.012),1,2 if hand==1 else 1)
            elif key==137:
                publicworks.bench(s.sub(x,-2.376,-.018),0,int(hand==1))
                curbgarden.bed(s.sub(9.146*hand,-3.515,-.019,pi*.5),3.68,1.323,2492+hand,.387,0,3)
            elif key==139:
                shopwares.show(s.sub(x,-2.526,-.019),'reel' if hand<0 else 'tools',key)
            else:
                yards.patio(s.sub(x,-3.327,-.026,.113*hand),key+hand,3 if hand>0 else 1)
            lamp(s.sub(9.284*hand,-5.974,-.018),1 if key in (133,139)else 0,.87)
        if key in (134,137,139):
            spot(s,4.189,-3.561,-139.,-1,.007,hours,TALK)
            spot(s,3.269,-4.172,39.,-1,.003,hours)
        walk(s,-8.566,-5.718,7.989,-5.652,.002,-1,hours)
        measured_path(s,'guild_front%d'%key,[(-8.697,-5.821,.0),(-1.433,-5.811,.0),
                      (.0,-5.218,.0),(1.433,-5.716,.0),(8.718,-5.7,.0)],True)
    headlands.landing(s.sub(.74,.0,.0,pi*.5),'gabled%d'%key,-3.077,1.907)
    sound(s,noise,-3.322,1.836,1.763,18.315,.247,4.546,hours,
          (14.,38.) if key in (134,135,139,133,137) else (0.,0.),.842+.052*(key%6))
    s.scene.stats['converted_halls']+=1

def halls(p):
    q=fronts(p)
    for row in HALLS:
        key=row[0]
        q.remove(key)
        gables(q[key],row)
        if key!=136:
            if not hasattr(p,'walk_districts'):p.walk_districts=[]
            p.walk_districts.append(('hall%d'%key,q[key].sub(.0,4.),(14.9,14.9)))
    q.write()
