"""North Bay regional terminal. The street is at y<0 and gates look +Y."""
from interchange import *
import shopfit
from halls import dial

OCEAN='#103745'
RUST='#883911'
SILVER=(.611,.663,.649)
PINE=(.052,.112,.129)
ACCENT=(.039,.242,.273)
BOARD=(.032,.068,.081)
CORE=(5,23)

def roof_at(y):
    return 9.23+2.71*cos((y-9.34)*.139)+1.013*sin((y+5.64)*.216)+.021*y

@lru_cache(maxsize=3)
def roofbay(side):
    # A deep built-up girder on a row of cast forks. Space between chords
    # remains open to daylight. Three continuous bands of clerestory glass.
    g,b,r=Mesh(),Mesh(),Mesh()
    ys=np.linspace(-8.5,38.,32)
    for j,(y,t) in enumerate(zip(ys,ys[1:])):
        h,k=roof_at(y),roof_at(t)
        slot=j in (2,3,10,11,20,21,27)
        if not slot:
            g.beam(68,SILVER,(0,y,h),(0,t,k),12.,.201,(1,0,0))
            for x in np.arange(-5.5,6.,1.):
                r.beam(6,(.574,.343,.155),(x,y,h-.137),(x,t,k-.137),.847,.077,(1,0,0))
        else:
            g.beam(70,GLASS,(0,y,h),(0,t,k),12.,.094,(1,0,0))
            for x in np.arange(-5.,6.,2.):b.beam(68,PINE,(x,y,h),(x,t,k),.074,.183,(1,0,0))
        g.beam(68,BRUSH,(-5.9,y,h),(-5.9,t,k),.211,.351,(1,0,0))
        if side==1:g.beam(68,BRUSH,(5.9,y,h),(5.9,t,k),.211,.351,(1,0,0))
        for x in (-5.89,0.):
            p0=(x,y,h-.298)
            t0=(x,t,k-.298)
            p1=(x,y,h-1.148)
            t1=(x,t,k-1.148)
            g.beam(69,PANEL,p0,t0,.176,.229,(1,0,0))
            g.beam(69,PANEL,p1,t1,.158,.154,(1,0,0))
            b.beam(68,SILVER,p0 if j%2 else p1,t1 if j%2 else t0,.091,.092,(1,0,0))
            if not j%3:b.beam(68,BRUSH,p1,p0,.089,.078,(1,0,0))
        box(g,68,PINE,0.,y,h-.233,12.,.149,.134)
        if side:
            # Triangular side closures rise to the exact formed soffit.
            x=side*5.946
            m=GLASS if y<35. and y>-.01 else NAVAL
            if 0<=y and t<=36.:
                g.face(70,m,[(x,y,6.114),(x,t,6.114),(x,t,k),(x,y,h)],normal=(side,0,0))
                cap(g,68,BRUSH,x,y,6.03,.203,.074,h-6.)
            g.beam(69,TEAL,(x,y,h-.147),(x,t,k-.147),.298,.553,(1,0,0))
    for y in (-8.5,38.):
        h=roof_at(y)
        box(g,69,TEAL,0.,y,h-.179,12.,.278,.548)
        box(g,68,BRUSH,0.,y,h-.492,12.,.294,.091)
        box(b,67,GLINT,0.,y,h-.57,11.973,.088,.069)
    return g,b,r

@lru_cache(maxsize=None)
def forked(column,y):
    g,b=Mesh(),Mesh()
    h=roof_at(y)
    stop=min(h-2.51,4.763)
    tube(g,0,STONE,(0,y,.016),(0,y,.232),.579,12,.493)
    tube(g,68,SILVER,(0,y,.229),(0,y,stop),.313,12,.194)
    for z in (.29,.424,stop-.155):
        tube(b,68,PINE,(0,y,z),(0,y,z+.104),.344 if z<1 else .232,12)
    for direction in (-1,1):
        tip=y+direction*(2.481 if y<0 else 3.385)
        a=(.0,y,stop-.103);end=(0,tip,roof_at(tip)-1.158)
        tube(g,69,PANEL,a,end,.189,8,.116)
        tube(b,68,BRUSH,(0,tip,end[2]-.202),(0,tip,end[2]+.108),.16,8)
        for u in (-1,1):
            tube(b,68,WEATHER,(u*.141,y,stop-.237),(u*.12,tip*.77+y*.23,end[2]-.323),.027,6)
        if column:box(b,69,CIDER,.312*direction,y,1.877,.031,.22,1.321)
    return g,b

def roof(s):
    for j,x in enumerate(range(-60,61,12)):
        t=s.sub(x,0)
        g,b,r=roofbay(-1 if not j else 1 if j==10 else 0)
        t.put(g,10,True);t.put(b,11);t.put(r,1)
        for y in (-4.897,4.11,11.396,21.41,32.158):
            lightwell(t.sub(0,y,roof_at(y)-1.711),6.13,.641)
        for y in (-6.03,14.31,32.):
            # Put feet on the desk divider, never in the centre of an aisle.
            if y>0 and abs(x)==60:continue
            g,b=forked(y<0,y)
            t.sub(5.89,0).put(g,10,True);t.sub(5.89,0).put(b,1)
    for y in (-6.03,14.31,32.):
        g,b=forked(y<0,y)
        s.sub(-65.89,0).put(g,10,True);s.sub(-65.89,0).put(b,1)

def curtain(s):
    for j,y in enumerate((0.,36.)):
        h=roof_at(y)-.109
        doors=[-38.,0.,38.]if j==0 else [-46.,-26.,26.,46.]
        width=6.892 if j==0 else 5.68
        start=-65.92
        for target in doors+[65.92+width*.5]:
            end=target-width*.5
            span=end-start
            if span>0:glazing(s.sub((start+end)*.5,y),span,h,.392,PINE,1.986)
            if target<65.92:
                t=s.sub(target,y,0,pi*j)
                portal(t,width,ACCENT)
                b=Mesh()
                cap(b,70,GLASS,0,0,3.322,width,.065,h-3.311)
                for a in (-1,0,1):cap(b,68,PINE,width*.285*a,0.,3.252,.118,.207,h-3.252)
                box(b,69,PINE,0.,0.,3.667,width,.307,.706)
                t.put(b,10,True)
                if not j:
                    label='航站楼   T1' if target==0 else '到达    ARRIVALS' if target<0 else '出发    DEPARTURES'
                    named(t.sub(0,-.219,3.667),label,width-.244,.578,OCEAN,style='transit',material=68)
                else:
                    label='登机口    %02d     GATE'%(doors.index(target)+1)
                    named(s.sub(target,y-.269,3.616),label,width-.267,.613,NAVY,fg=TIME,style='transit',material=68)
            start=end+width
    for a in (-1,1):
        glazing(s.sub(66.*a,18.,0.,a*pi/2),36.,6.181,.841,TEAL)
        for y0,y1 in [(0.,.5),(35.,36.)]:
            g=Mesh()
            x=66.*a
            zz=roof_at(y0)
            cap(g,68,TEAL,x,(y0+y1)*.5,6.,.234,y1-y0,zz-6.)
            s.put(g,11)
    g=Mesh()
    # Front lettering is clear of the shade roof and reads from the kerb.
    h=roof_at(-8.5)
    for x in (-8.,8.,0.):
        cap(g,68,PINE,x,-8.52,h-.3,.185,.253,2.123)
    box(g,69,TEAL,0.,-8.52,h+.938,19.886,.453,2.283)
    box(g,68,MIST,0.,-8.52,h+2.116,20.12,.542,.093)
    s.put(g,11)
    named(s.sub(0,-8.819,h+.938),'北 湾 区 域 机 场    T1',19.413,2.124,OCEAN,second='NORTH BAY    ·    REGIONAL AIRPORT',style='plain',material=68,kind=11)

@lru_cache(maxsize=4)
def checkdesk(a):
    g,b=Mesh(),Mesh()
    c=ACCENT if not a%2 else NAVAL
    # Baggage belt between two cast counters, rubber rollers, desk scales,
    # tag printer, bag stop, LCD monitor, receipt roll and inspection arch.
    for side in (-1,1):
        x=side*1.46
        box(g,69,c,x,0.,.56,1.797,1.049,.982)
        box(g,68,BRUSH,x,0.,.127,1.691,1.1,.152)
        box(g,22,WHITE,x,-.103,1.066,1.91,1.321,.101)
        box(g,6,WOOD,x,-.678,.894,1.89,.202,.282)
        for j in range(11):box(b,6,TEAK,x+(j-5)*.147,-.529,.459,.092,.051,.534)
        box(b,69,COAL,x,.05,1.139,.317,.18,.041)
        cap(b,68,IRON,x,.069,1.117,.048,.047,.217)
        box(b,69,BLACK,x,.081,1.453,.604,.071,.365)
        box(b,69,NAVAL,x,.122,1.453,.557,.016,.323)
        cap(b,69,MIST,x+.549*side,-.11,1.119,.288,.252,.155)
        box(b,69,BLACK,x+.549*side,-.115,1.272,.251,.082,.089)
        box(b,22,MILK,x+.549*side,-.117,1.304,.147,.018,.118)
    cap(g,68,BRUSH,0,.908,0,1.126,4.01,.303)
    box(g,69,COAL,0,.918,.314,1.007,3.97,.025)
    for k in range(21):
        y=k*.177-.918
        tube(b,68,WEATHER,(-.47,y,.326),(.47,y,.326),.074,6)
    for x in (-.515,.515):
        box(g,68,LIMESTONE,x,.926,.381,.061,4.,.178)
        cap(g,69,TEAL,x,1.651,.444,.094,.291,1.376)
    box(g,69,TEAL,0.,1.651,1.837,1.108,.291,.115)
    for j in range(7):box(b,69,BLACK,(j-3)*.13,1.752,1.286,.121,.034,.918)
    return g,b

def desks(s):
    for j,x in enumerate((-44.,-34.,-23.,-12.,12.,23.,34.,44.)):
        t=s.sub(x,14.,.043)
        g,b=checkdesk(j%2)
        t.put(g,10,True);t.put(b,3)
        footprint(t,0,0,4.74,1.19,0)
        footprint(t,0,1.,1.156,4.,0)
        for a in (-1,1):
            u=1.45*a
            if (j+a)%5:spot(t,u,.99,-86.,[3,4,20,3,4][(j+a)%5],.012,CORE,TALK if j%2 else 0)
            client=(4,18,0,20,16,19,4,0,18,17,20,19,0,4,18,16)[2*j+int(a>0)]
            spot(t,u+.068,-1.479,91.,mesh=client if client else -2,z=.013,hours=(6,22))
            if (j+a)%3==0:
                spot(t,u-.179,-2.906,83.,z=.014,hours=(7,20))
                suitcase(t.sub(u+.491*a,-2.731,.015,.25),j)
            suitcase(t.sub(u+.494*a,-1.249,.018,-.127),j+int(a))
        if j%3!=2:suitcase(t.sub(0.,-.66,.391,.15),j)
        for dx in (-2.524,0.,2.524):barrier(t.sub(dx,-3.047,.0,pi/2),3.599)
        code='A' if x<0 else 'B'
        text=code+str(j%4+1)+'   '+('行李托运' if j%4==3 else '办理登机')
        screen(t.sub(0,0,3.21),2.668,text,'BAG DROP' if j%4==3 else 'CHECK-IN   /   OPEN',NAVY)
        b=Mesh()
        for u in (-.851,.851):
            cap(b,68,PINE,u,.091,1.11,.121,.144,2.726)
            box(b,68,BRUSH,u,.011,1.832,.048,.026,1.422)
        box(b,69,COAL,0.,.104,3.21,2.73,.115,1.416)
        box(b,68,PINE,0.,.116,2.438,2.871,.223,.117)
        box(b,67,GLINT,0.,.088,2.371,2.492,.143,.036)
        t.put(b,1)
    for x in (-27.9,27.9):
        walk(s,x-13.32,7.314,x+13.46,7.811,.056,hours=CORE)
        walk(s,x+8.118,19.121,x-12.442,19.364,.056,hours=DAILY)
    hanging(s.sub(0.,7.261,4.835),'←  A    值机柜台    /    安检 ↑     /    B  →',8.772,roof_at(7.26)-4.91,'CHECK-IN       /       SECURITY       /       BAG DROP',back='出口     EXIT     /    M1    环岛地铁')

def baggage(s):
    g,b=Mesh(),Mesh()
    # Oval-return conveyor. Each face is individually lapped and the ends
    # have radial blades instead of clipped straight rollers.
    angles=np.linspace(-pi*.5,pi*.5,23)
    track=[(2.72,k)for k in angles]+[(-2.72,k+pi)for k in angles]
    def xyz(i,r,z):
        a,k=track[i%len(track)]
        return np.array([a+cos(k)*r,sin(k)*r,z])
    for i in range(len(track)):
        n=15 if i in (22,45)else 1
        for j in range(n):
            def seg(r,z,q):return xyz(i,r,z)*(1-q/n)+xyz(i+1,r,z)*(q/n)
            a=seg(1.636,.494,j);e=seg(1.636,.494,j+1)
            g.face(68,MIST,[a,e,seg(1.636,0.,j+1),seg(1.636,0.,j)],normal=(cos(track[i][1]),sin(track[i][1]),0.))
            g.face(69,COAL,[a,e,seg(.841,.679,j+1),seg(.841,.679,j)],normal=(0.,0.,1.))
            g.face(68,WEATHER,[seg(.841,.679,j),seg(.841,.679,j+1),seg(.841,.207,j+1),seg(.841,.207,j)])
            b.beam(68,BRUSH,a,seg(.841,.679,j),.013,.017,(0.,0.,1.))
            b.beam(68,BRUSH,a,e,.059,.063,(0.,0.,1.))
    box(g,69,PINE,0,0,.168,6.08,1.607,.34)
    for x in (-1.52,1.52):
        cap(g,68,BRUSH,x,0,.321,.106,.106,3.166)
    screen(s.sub(0,0,3.014),3.779,'行李提取     01','BAGGAGE CLAIM',OCEAN)
    s.put(g,10,True);s.put(b,3)
    footprint(s,0,0,8.722,3.473,0)
    for j,(x,y,a) in enumerate([(-2.,-1.234,.27),(.512,-1.306,-.182),(3.959,.47,-1.64),(-.441,1.208,2.881),(1.64,1.182,2.739)]):
        suitcase(s.sub(x,y,.577,a),j)
    for j,x in enumerate((-3.18,.146,1.12,2.896)):
        spot(s,x,-2.396,84.+j*5.,hours=(6,23))
    spot(s,3.7,2.412,-122.,18,hours=CORE,clip=TALK)
    spot(s,4.491,2.116,-156.,4,hours=CORE)

def screening(t):
    for x in (-4.31,-1.779,1.779,4.31):
        g,b=Mesh(),Mesh()
        for a in (-1,1):
            cap(g,68,SILVER,x+a*.697,0.,0.,.136,.617,2.46)
            box(g,69,PINE,x+a*.648,0.,1.163,.07,.413,1.795)
            for j in range(7):
                box(b,69,CIDER if j==4 else MIST,x+a*.676,-.313,.443+j*.213,.067,.012,.095)
        box(g,69,BOARD,x,0,2.443,1.529,.617,.295)
        box(b,67,GLINT,x,0,2.288,1.139,.216,.029)
        for side in (-1,1):box(b,69,JADE,x+side*.334,-.318,2.456,.131,.019,.089)
        t.put(g,10,True);t.put(b,1)
    for a in (-1,1):
        g,b=Mesh(),Mesh()
        cap(g,69,TEAL,a*3.04,.451,.093,.801,3.741,.69)
        box(g,68,SILVER,a*3.04,.451,.764,.858,3.812,.077)
        cap(g,69,MIST,a*3.04,.828,.846,.865,1.644,.891)
        box(g,69,BLACK,a*3.04,-.008,1.238,.688,.088,.561)
        for i in range(13):
            box(b,69,COAL,a*3.04+(i-6)*.052,-.073,1.238,.041,.035,.527)
        for j in range(11):
            y=-1.256+.11*j
            tube(b,68,ALLOY,(a*3.04-.374,y,.822),(a*3.04+.374,y,.822),.037,7)
        t.put(g,10,True);t.put(b,3)
        spot(t,a*4.42,1.218,-105. if a>0 else -72.,9 if a<0 else 10,.013,ALL)
        spot(t,a*1.82,-1.206,92.,hours=DAILY)
        barrier(t.sub(a*5.31,-1.133,0.,pi/2),2.97)
    hanging(t.sub(0,0,3.596),'安 检    /    SECURITY',5.467,roof_at(14.67)-3.74,back='到达出口     /    ARRIVALS')

def information(s):
    for x in (-8.04,8.04):
        t=s.sub(x,3.69,.046)
        g=Mesh()
        for a in (-1,1):
            cap(g,68,BRUSH,a*1.359,0.,.0,.109,.118,4.181)
            box(g,0,STONE,a*1.359,0.,.04,.419,.719,.081)
        box(g,69,COAL,0.,.0,2.701,4.638,.281,3.152)
        t.put(g,10,True)
        for sign in (0,1):
            face=t.sub(0.,-.162 if sign==0 else .162,0.,pi*sign)
            # Flight board and local connections on opposite faces.
            names=(['航班     出发   DEPARTURES','NB 801    海峡    01    登机','NB 337    河口    02    候机','NC 162    青港    03    准点','NV 903    望海    04    准点','北湾航空    /    T1'],
                ['地面交通    TRANSPORT','M1     环岛线    /    出门向左','酒店接送   /   HOTEL SHUTTLE','出租车      /      TAXI     2','巴士站      /      BUS     3','行李寄存    /    LOCKERS'])[sign]
            for j,row in enumerate(names):
                named(face.sub(0.,0.,3.909-j*.485),row,4.441,.419,NAVY if j%2 else OCEAN,
                      TIME if j==0 or j==1 else '#d7e5dd',style='plain',material=68)
        spot(t,.456,1.951,-92.,z=.016,hours=CORE)
        suitcase(t.sub(.98,1.913,.008,.15),2)

def lounge(s):
    # Main glazed dividers leave the screening strip in the middle free and
    # separate inbound baggage traffic on the west side of the building.
    for sign in (-1,1):
        for mid,w in [(21.,30.),(44.,16.)]:
            glazing(s.sub(sign*mid,17.726),w,3.013,.333,TEAL)
        for j,x in enumerate([8.354,14.911,21.552,32.927,39.131,52.811,60.646]):
            for k,y in enumerate((23.389,25.351,29.562)):
                occupied=(5,12,2,0,9,4,19,1,0,0,6,8)[(7*j+5*k+(sign+1)*2)%12]
                seats(s.sub(sign*x,y,.044,pi if k else 0),5,j%4,occupied,CORE)
        for x in (26.,46.):
            t=s.sub(sign*x,32.657,.047)
            a=1.91*sign
            b,g=Mesh(),Mesh()
            cap(g,69,ACCENT,a,.0,0,1.994,.872,1.02)
            box(g,22,WHITE,a,-.038,1.071,2.042,1.004,.114)
            till(b,a,0.,1.129)
            t.put(g,10,True);t.put(b,3)
            spot(t,a,.792,-90.,20,.015,CORE,TALK)
            spot(t,a,-1.033,90.,hours=CORE)
            barrier(t.sub(-1.011*sign,.073,.0,pi*.5),2.87)
        walk(s,sign*13.011,27.491,sign*48.142,27.178,.056,hours=CORE)
        walk(s,sign*.854,16.371,sign*.891,31.133,.053,hours=(6,21))
        walk(s,sign*48.182,4.941,sign*53.473,5.528,.054,hours=DAILY)
        t=s.sub(sign*58.79,21.671,.045,pi)
        shopfit.bistro(t,10.988,9.437,ACCENT if sign==1 else PLUM)
        g=Mesh()
        box(g,6,TEAK,0,4.66,3.607,11.416,9.456,.235)
        for x in (-5.64,5.64):cap(g,68,PINE,x,0.,0.,.273,.29,3.64)
        t.put(g,10,True)
        named(t.sub(0,-.125,3.365),'云端咖啡   /   CLOUD CAFE' if sign==1 else '候机茶室   /   TEA HOUSE',7.14,.731,INK if sign==1 else RUST,style='plain',material=68)
        spot(t,-4.172,3.876,0.,18,.01,CORE)
        for j,y in enumerate((1.978,4.17,6.368)):
            for a in (-1,1):
                if a<0 and j==0:continue
                spot(t,3.54,y+a*.562,-90.*a,z=.063,clip=CHAT if j%2 else SEATED,hours=RETAIL)
    dial(s.sub(0.,35.578,4.174),1.051)
    hanging(s.sub(0.,23.,4.3),'←    01  ·  02     /    登机口     /     03  ·  04    →',8.132,roof_at(23.)-4.391,'GATES     /    PASSENGERS ONLY',OCEAN)

def hall(p):
    s=retire(p,2)
    footprint(s,0.,12.,132.6,48.6,2,0,1)
    floor(s,0.,18.,132.,36.,22,(.572,.546,.476),1.722,ACCENT)
    curtain(s)
    roof(s)
    desks(s)
    screening(s.sub(0.,14.42,.043))
    information(s)
    baggage(s.sub(-58.077,8.514,.044))
    lounge(s)
    g=Mesh()
    for a in (-1,1):
        for y in (6.81,10.21,18.46,22.064,27.4):
            floorarrow(g,a*1.217,y,.062,a*pi/2,ACCENT,1.496)
        for x in range(11,54,8):floorarrow(g,x*a,5.36,.063,0 if a>0 else pi,ACCENT,1.17)
        strip(g,69,ACCENT,2.151*a,.184,2.151*a,35.794,.192,.061)
        strip(g,69,BRUSH,2.393*a,.184,2.393*a,35.794,.038,.061)
    s.put(g,1)
    p.destination('北湾机场 · 国内出发',s,.031,4.161,.074)
    p.destination('北湾机场 · 行李厅',s,-52.757,7.241,.08)
    p.stats['airport_desks']=8
    p.stats['airport_gates']=4
    p.stats['departure_seats']=210
