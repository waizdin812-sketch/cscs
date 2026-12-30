"""Heron Creek municipal plant. The settling basins, catch tanks, pump
headers and elevated tank follow a common inspection street. Basin walls
are structural, with non-solid process water below the coping.
"""
from waterworks import *

POND=(.038,.119,.097)
SILT=(.096,.124,.065)
MILKY=(.673,.668,.603)
RYE=(.386,.313,.162)
TILEBLUE=(.15,.277,.328)
PIPE=(.114,.22,.285)
ZINC=(.392,.447,.461)

def channel(g,b,x,y,z,u,v,w,r,c):
    a=np.array([x,y,z]);d=np.array([u,v,w])-a
    span=np.linalg.norm(d)
    tube(g,68,c,a,a+d,r,13)
    for j in range(max(1,int(span/5.167))):
        v=a+d*(j+.457)/max(1,int(span/5.167))
        tube(b,68,tint(c,.74),v-d*.057/span,v+d*.057/span,r*1.131,13)

def flume(t,width,length,depth=1.284,tone=POND,divisions=2):
    g,b,d=Mesh(),Mesh(),Mesh()
    w=width*.5;h=length*.5
    box(g,0,GRANITE,.0,.0,.069,width+.427,length+.427,.315)
    for j in range(divisions+1):
        x=j*width/divisions-w
        cap(g,60,COBBLE,x,.0,.0,.409,length+.369,depth)
        cap(b,53,MILKY,x,.0,depth,.571,length+.458,.157)
        if j==0 or j==divisions:guard(g,b,(x,-h,depth+.159),(x,h,depth+.159),.934,WARNING)
    for i in (-1,1):
        cap(g,0,CEMENT,.0,i*h,.0,width,.423,depth)
        cap(b,60,MILKY,.0,i*h,depth,width+.45,.577,.161)
        guard(g,b,(-w,i*h,depth+.159),(w,i*h,depth+.159),.934,BRUSH)
        for j in range(2*divisions):
            x=(j+.5)*width/(2*divisions)-w
            box(b,0,GRANITE,x,i*(h+.183),depth*.388,.39,.693,.837*depth)
            box(b,68,IRON,x,i*(h+.527),.572*depth,.173,.057,.311)
    water=depth-.304
    for j in range(divisions):
        x=(j+.5)*width/divisions-w
        w1=width/(2*divisions)-.081
        b.face(73,tint(tone,.91+.071*j),[(x-w1,-h,water),(x+w1,-h,water),(x+w1,h,water),(x-w1,h,water)],normal=(0,0,1))
        for u in np.linspace(-w1+.416,w1-.416,6):
            tube(b,68,BRUSH,(x+u,h-1.018,.42),(x+u,h-.479,depth+.349),.033,6)
        box(g,68,PIPE,x,h-.587,depth+.14,w1*1.884,.134,.183)
        for k in range(17):
            u=x+w1*(k/9.-.9)
            tube(d,68,RIVET,(u,h-1.673,.328),(u,h-.611,depth+.154),.028,6)
        v=x-w1*.56
        tube(g,68,JADEPIPE,(v,-h-1.271,.03),(v,-h-1.271,depth+.52),.129,9)
        tube(g,68,JADEPIPE,(v,-h-1.271,depth+.52),(v,-h+.947,depth+.52),.129,9)
        tube(g,68,JADEPIPE,(v,-h+.947,depth+.52),(v,-h+.947,depth+.19),.126,9)
        tube(b,68,RIVET,(v,-h-1.271,.749),(v,-h-1.271,.857),.213,12)
        for i in range(4):
            tube(b,70,(.267,.584,.629),(v+i*.032-.046,-h+.947,depth+.19),
                (v+.143*sin(i*2.),-h+1.062,water-.034),.036,5)
    place(t,(g,b,d),11)
    footprint(t,.0,-.537,width+1.,length+2.11,0)
    sound(t,'Spray',.0,-h+.841,water,24.,.24,3.,pitch=.934)
    t.scene.stats['channel_tanks']+=divisions

@lru_cache(maxsize=6)
def roundtank(r,dirty):
    g,b,d=Mesh(),Mesh(),Mesh()
    depth=1.7
    water=depth-.385
    n=48
    tone=SILT if dirty else POND
    def pos(i,scale,z):
        a=2*pi*i/n
        return scale*cos(a),scale*sin(a),z
    def band(mat,colour,g,u,q,v,p):
        k=g.start(mat)
        for i in range(n):
            g.face(mat,colour,[pos(i,u,q),pos(i+1,u,q),pos(i+1,v,p),pos(i,v,p)])
        g.curve(mat,k,.66)
    tube(g,0,GRANITE,(.0,.0,-.129),(.0,.0,.214),r+.354,n)
    band(60,CEMENT,g,r,.136,r,depth)
    band(0,COBBLE,g,r,depth,r-.391,depth)
    band(53,GRANITE,b,r-.391,depth,r-.391,.0)
    band(60,MILKY,g,r+.163,depth-.158,r+.163,depth+.106)
    band(60,MILKY,g,r+.163,depth+.106,r-.429,depth+.106)
    # A central inlet drum surrounded by a removable segmented weir.
    band(73,tone,b,r-.198,water,1.034,water)
    tube(g,0,COBBLE,(.0,.0,.08),(.0,.0,2.417),1.149,24)
    for i in range(n):
        if i%3==0:guard(g,b,pos(i,r-.144,depth+.08),pos(i+3,r-.144,depth+.08),.939,BLUEGREY,True)
        if i%2==0:
            tube(g,0,COBBLE,pos(i,r,-.109),pos(i,r,depth-.173),.217,7)
            tube(d,68,WARNING,pos(i,r,depth+.199),pos(i,r,depth+.476),.039,6)
        for q in (i,i+.5):
            d.face(68,BRUSH,[pos(q,r-.687,water-.05),pos(q+.3,r-.687,water-.05),
                pos(q+.26,r-.687,water+.12),pos(q+.04,r-.687,water+.12)])
        tube(b,68,PEWTER,pos(i,r-.704,water+.033),pos(i+1,r-.704,water+.033),.071,6)
    box(g,68,PEWTER,.0,.0,depth+.203,2*r,1.349,.203)
    for a in (-1,1):
        guard(g,b,(-r,a*.631,depth+.286),(r,a*.631,depth+.286),1.016,WARNING,True)
        box(b,68,PIPE,.0,a*.643,depth+.262,2*r,.107,.429)
        for i in range(9):
            x=a*r*(i+.5)/9.
            cap(d,68,RIVET,x,.0,1.262,.079,1.173,.577)
            d.beam(68,WARNING,(x,.0,1.603),(x+a*r/18.,.0,1.261),.077,.048)
    tube(g,68,SEAWHITE,(.0,.0,2.),(.0,.0,2.898),.942,22)
    tube(b,68,PEWTER,(.0,.0,2.872),(.0,.0,2.986),.983,22)
    tube(g,68,PIPE,(.0,.0,2.947),(.0,.0,3.791),.541,16)
    for j in range(19):
        a=j*2*pi/19
        tube(b,68,TILEBLUE,(.54*cos(a),.54*sin(a),3.114),(.54*cos(a),.54*sin(a),3.671),.037,6)
    tube(b,69,BLUEGREY,(.0,.0,3.726),(.0,.0,3.923),.594,19,.441)
    ladder(g,b,.0,-r-.472,.102,1.901,False)
    return g,b,d

def clarifier(t,r,j,dirty=False):
    place(t,roundtank(r,dirty),11)
    name='二 沉' if dirty else '沉 淀'
    named(t.sub(2.781,-r+.043,1.046,.36),name+'  /  %02d'%j,2.314,.667,'#195158',style='plain')
    footprint(t,.0,-.226,2*r+.841,2*r+1.887,0)
    sound(t,'Basin',1.,.0,1.628,29.,.193,5.,pitch=.881+.031*j)
    t.scene.stats['clarifiers']+=1

def tower(t):
    """An octagonal frame, a tapering tank, a central service riser
    and a full inspection gallery cantilevered from the tank skirt."""
    g,b,d=Mesh(),Mesh(),Mesh()
    def pos(j,r,z):
        a=(j+.5)*pi/4
        return (cos(a)*r,sin(a)*r,z)
    tube(g,0,GRANITE,(0,0,-.483),(0,0,.219),5.961,32)
    for j in range(8):
        x,y,z=pos(j,4.581,.0)
        box(g,0,CEMENT,x,y,.493,1.629,1.667,.719)
        tube(g,60,THERMAL,(x,y,.266),pos(j,3.973,19.823),.573,8,.476)
        for i in range(4):
            q=i*4.738;h=q+4.738
            r=4.581-.608*h/19.823;u=r+.608*4.738/19.823
            g.beam(0,COBBLE,pos(j,r,h),pos(j+1,r,h),.568,.638,(0.,0.,1.))
            if not (i==0 and j==5):
                g.beam(0,CEMENT,pos(j,u,q+.376),pos(j+1,r,h-.208),.324,.371,(0.,0.,1.))
            if i==0:
                for k in range(2):
                    a=1.051+.489*k
                    tube(b,69,WARNING,pos(j,u-.041,a),pos(j,u-.041,a+.162),.594,8)
    tube(g,68,BLUEPIPE,(.0,.0,.11),(.0,.0,21.417),.977,19)
    for side in (-1,1):
        x=side*1.389
        channel(g,b,x,.187,.173,x,.187,20.193,.223,JADEPIPE)
        for k in range(7):
            a=k*2.699+1.183
            tube(b,68,RIVET,(x,.187,a),(x,.187,a+.173),.288,13)
            box(b,68,BRUSH,x*.811,.091,a+.054,.733,.092,.093)
    ladder(g,b,.0,-1.369,.146,19.416)
    tube(g,0,GRANITE,(0,0,18.887),(0,0,19.749),4.696,36,5.116)
    tube(g,60,SEAWHITE,(0,0,19.721),(0,0,22.019),5.051,36,6.687)
    tube(g,51,MILKY,(0,0,21.963),(0,0,26.43),6.709,36)
    tube(g,0,CEMENT,(0,0,26.41),(0,0,27.046),6.747,36,5.687)
    tube(g,68,TILEBLUE,(0,0,27.022),(0,0,28.239),5.689,36,.996)
    tube(g,68,ZINC,(0,0,28.219),(0,0,28.734),1.051,18)
    for z,r,h in [(19.627,5.27,.302),(21.871,6.883,.339),(22.427,6.792,.187),
                  (25.949,6.827,.213),(26.417,6.883,.221)]:
        tube(b,68,BLUEPIPE,(.0,.0,z),(.0,.0,z+h),r,36)
    for j in range(36):
        def at(a,r,z):return cos(a*pi/18.)*r,sin(a*pi/18.)*r,z
        a,b1=at(j,7.468,22.09),at(j+1,7.468,22.09)
        b.beam(68,BRUSH,a,b1,.217,1.76,(.0,.0,1.))
        guard(b,d,at(j,8.263,22.169),at(j+1,8.263,22.169),1.217,SEAWHITE,True)
        if j%2==0:b.beam(68,TILEBLUE,at(j,7.971,22.164),at(j,5.844,20.716),.167,.178,(0,0,1))
        if j%4==0:tube(b,68,BRUSH,at(j,6.712,22.177),at(j,6.712,26.429),.084,7)
    for i in range(3):
        a=2*pi*i/3.
        v=t.sub(6.873*sin(a),-6.873*cos(a),24.267,a)
        named(v,'鹭 溪  /  01',5.581,1.421,'#17526a',style='plain',kind=11)
        q=pos(i*8./3.,6.754,26.527)
        tube(g,68,PEWTER,q,np.array(q)+(0.,0.,1.14),.078,8)
        tube(g,66,RESCUE,np.array(q)+(0.,0.,1.094),np.array(q)+(0.,0.,1.34),.145,8)
    place(t,(g,b,d),11)
    footprint(t,.0,.0,12.284,12.287,0)
    sound(t,'Liftpump',.0,.0,4.281,25.,.172,4.,pitch=1.161)
    t.scene.stats['water_towers']+=1

def motorhall(t):
    shed(t,'鹭溪加压泵站','HIGH LIFT    /    P - 04',29.618,14.861,6.34,TILEBLUE,
        '#184c5e',6.311,False,1)
    for a in (-1,1):
        pumps(t.sub(7.261*a,6.241,.146),3,2 if a==1 else 0)
        cabinets(t.sub(6.718*a,13.94,.064),7,0)
        named(t.sub(6.719*a,14.737,3.451),'水 泵  /   '+('01 - 03' if a<0 else '04 - 06'),
            5.217,.672,'#1b4a5c')
        tube_hoist(t.sub(7.614*a,6.241))
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,0,COBBLE,.0,8.729,.187,26.416,.621,.473)
    channel(g,b,-13.793,8.679,1.718,13.793,8.679,1.718,.306,BLUEPIPE)
    for a in (-1,1):
        x=7.261*a
        channel(g,b,x,7.536,1.089,x,8.697,1.089,.238,BLUEPIPE)
        channel(g,b,x,8.69,1.074,x,8.696,1.729,.241,BLUEPIPE)
        for u in (2.692,11.29):
            valve(g,d,a*u,8.679,1.718,.312)
            gauge(d,a*(u+1.231),8.654,2.144)
            cap(g,0,GRANITE,a*(u+.838),8.679,.326,.347,.449,1.176)
        channel(g,b,13.793*a,8.679,.03,13.793*a,8.679,1.734,.308,BLUEPIPE)
    place(t,(g,b,d),11)
    footprint(t,.0,8.471,28.46,1.087,0)
    landmark(t,'鹭溪加压泵站',-.38,1.418)
    measured_path(t,'lift_hall',[(.0,-3.861,.047),(.0,1.347,.027),(.0,6.831,.041)],True)
    walk(t,8.143,2.218,-9.489,2.318,.063,6,OFFICE)
    spot(t,-4.418,10.973,98.,5,.081,OFFICE)

def tube_hoist(t):
    g,b=Mesh(),Mesh()
    for i in (-1,1):
        x=i*5.627
        box(g,68,PEWTER,x,.0,5.366,.173,13.27,.383)
        box(b,68,WARNING,x,.0,5.176,.329,13.27,.066)
        box(b,68,RIVET,x,.0,5.558,.329,13.27,.067)
        for j in range(4):
            y=4.872-3.461*j
            cap(b,68,BRUSH,x,y,5.571,.087,.104,1.917)
    box(g,68,CIDER,.0,.0,5.093,11.738,.351,.503)
    box(g,68,TILEBLUE,.0,.0,4.523,1.46,.934,.721)
    for i in (-1,1):
        tube(b,68,RIVET,(i*.093,.0,4.27),(i*.093,.0,3.537),.026,6)
        box(b,67,LAMP,4.117*i,2.117,5.711,1.311,.36,.068)
    cap(b,69,WARNING,.0,.0,3.243,.376,.284,.296)
    for i in range(10):
        a=1.57+i*.479;b1=a+.479
        tube(b,68,BRUSH,(.105*cos(a),.0,3.137+.129*sin(a)),(.105*cos(b1),.0,3.137+.129*sin(b1)),.038,6)
    t.put(g,11);t.put(b,1)

def station(p):
    s=parcel(p,'supply',width=9.381)
    yards.lane(s.sub(.0,-2.418,.0,pi*.5),81.116,9.167,.057,True,True,GOLD,
            [(4.672,5.271),(-20.617,5.979)])
    for x,y,w,d in ((-25.,14.038,31.791,53.798),(-24.,-26.781,30.613,21.927),
                      (25.,-24.276,35.186,25.811),(25.131,-5.374,35.883,11.11),(25.,17.352,35.91,5.217)):
        yards.jointed(s,x,y,w,d,60,COBBLE,.046,4.227)
    for y in (-5.643,17.397):
        yards.surface(s,5.735,y,4.,6.331,8,ASPHALT,.049)
        yards.crossing(s.sub(.0,y,0.,pi*.5),9.357,4.881,.065)
    for y in (2.22,27.97,-26.882):
        yards.surface(s,-6.689,y,4.491,4.867,52,SANDSTONE,.068)
    tower(s.sub(-27.194,-26.882,.053))
    landmark(s,'鹭溪水塔',-16.273,-26.882)
    clarifier(s.sub(-25.923,.042,.073),9.831,1)
    clarifier(s.sub(-25.923,27.342,.064),10.216,2)
    for y in (.042,27.342):
        u=s.sub(-12.814,y,.082)
        cabinets(u.sub(.0,2.903,.0,-.5*pi),2,0)
        yards.post(u.sub(1.161,-3.147,.0,-.5*pi),'沉淀区','CLARIFIER','#113956')
    q=s.sub(25.031,-24.617,.064)
    flume(q,29.794,18.71,1.373,POND,3)
    landmark(s,'鹭溪集雨池',8.696,-23.134)
    named(q.sub(-14.979,.0,1.177,-pi*.5),'雨 水 回 收',4.631,.663,'#2a5f67')
    for i in range(4):
        v=s.sub(-40.826,-36.419+20.743*i,.049)
        tree(v,.0,.0,i+2,5.773)
        lamp(v.sub(2.437,1.191,.0,-pi*.5),1)
    # Draw the elevated trunk along the high side of the works. Lateral
    # connections duck under both inspection paths.
    g,b,d=Mesh(),Mesh(),Mesh()
    for i in range(2):
        x=-38.715-i*.875
        c=(JADEPIPE,BLUEPIPE)[i]
        y=-28.119-i*.775
        channel(g,b,x,y,1.164,x,37.231,1.164,.267,c)
        channel(g,b,x,37.231,1.168,x,37.231,.026,.267,c)
        channel(g,b,x,y,1.164,-31.231,y,1.164,.267,c)
        for j in range(13):
            v=-26.764+j*5.189
            cap(g,0,GRANITE,x,v,.0,.718,.421,.979)
            tube(b,68,BRUSH,(x,v-.059,1.164),(x,v+.069,1.164),.313,11)
        for j in (0,1):
            v=j*27.3+i*1.689-.97
            channel(g,b,x,v,1.164,-34.676,v,1.164,.207,c)
            valve(g,d,-37.44,v,1.164,.214,c)
    place(s,(g,b,d))
    footprint(s,-39.038,4.119,2.028,67.914,0)
    footprint(s,-35.267,-28.343,7.926,2.219,0)
    for v in (.0,27.3):footprint(s,-36.823,v,4.227,3.081,0)
    motorhall(s.sub(24.715,-.427,.081))
    t=s.sub(24.715,20.044,.084)
    shed(t,'鹭 溪 净 水 厂','HERON    /    FILTER GALLERY',33.759,18.817,8.318,
         BLUEPIPE,'#1c4851',7.116,False,53)
    for side in (-1,1):
        manifold(t.sub(8.676*side,6.718,.014),3,1 if side<0 else 0)
        manifold(t.sub(8.676*side,14.41,.014),3,2 if side>0 else 1)
        cabinets(t.sub(15.842*side,9.731,.0,-side*pi*.5),8)
    sound(t,'Duct',.0,14.678,6.027,27.,.294,6.)
    sound(t,'Seep',9.413,5.625,.136,8.9,.148,2.,gap=(5.,21.))
    landmark(t,'鹭溪净水厂',.093,.831)
    measured_path(t,'filter_gallery',[(.0,-2.411,.048),(.0,.483,.027),(.0,16.349,.028)],True)
    walk(t,1.138,3.19,1.438,15.926,.051,5,OFFICE)
    spot(t,-5.319,3.61,95.,6,.071,OFFICE)
    spot(t,7.696,10.221,-87.,6,.078,OFFICE)
    for y in (-34.112,-12.8,14.739,36.674):
        for i in (-1,1):lamp(s.sub(5.232*i,y,.037,i*pi*.5),1)
    for i in range(5):tree(s,44.583,-35.469+i*17.61,4+i,6.23+.38*i)
    measured_path(s,'waterworks_drive',[(.0,-42.6,.059),(.0,-.126,.059),(.0,37.2,.059)],True)
    measured_path(s,'rain_pond',[(.0,-23.134,.06),(8.696,-23.134,.075),
                   (8.721,-5.813,.066),(24.715,-5.813,.073),(24.715,.032,.089)],True)
    measured_path(s,'crest_to_tower',[(.0,-26.882,.069),(-16.273,-26.882,.089)],True)
    measured_path(s,'filter_step',[(.0,17.441,.066),(24.715,17.441,.061),(24.715,22.,.081)],True)
    walk(s,-2.791,-29.473,-2.681,32.491,.071,4,OFFICE)
    walk(s,13.807,17.867,35.918,17.734,.067,6,(7,20))
    sound(s,'Rubber',.0,-17.513,.167,28.,.086,3.,(6,20),(17.,49.))
