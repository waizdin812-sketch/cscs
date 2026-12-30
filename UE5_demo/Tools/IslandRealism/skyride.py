"""Songyuan fair, on the original 27 m observation wheel site.

Frame and queue floor are fixed colliders. The two rims share a shaft.
Each of the twelve cars hangs from its own moving pin and stays upright.
The player and the chassis use the same clock in CoastWheel.h.
"""
from stonework import *
import machinery
from region import Local
from visitors import spot,walk,TALK,CHAT

AXLE_Z=13.614
ARM=11.216
CAR_FLOOR=-2.163
BAY=.235
assert abs((AXLE_Z-ARM+CAR_FLOOR)-BAY)<1.e-6

def rim():
    g=Mesh()
    for side in (-1,1):
        c=MARINE if side>0 else PATINA
        def at(t,r=ARM,y=1.396):
            return (r*sin(pi*t/24.),y*side,-r*cos(pi*t/24.))
        for j in range(48):
            a=at(j,11.218)
            b=at(j+1,11.218)
            d=at(j,10.381)
            e=at(j+1,10.381)
            g.beam(68,IVORY,a,b,.141,.176)
            g.beam(68,c,d,e,.106,.129)
            g.beam(68,c,a if j%2 else b,e if j%2 else d,.073,.071)
            g.beam(68,IVORY,d,a,.066,.089)
            if j%2==0:
                mid=at(j,10.836,1.496)
                g.beam(68,BRONZE,at(j,10.411,1.466),at(j,11.17,1.466),.073,.097)
                tube(g,67,BULB,mid,at(j,10.836,1.573),.147 if j%4==0 else .114,7)
                g.beam(68,c,at(j,.518,.884),d,.105,.121)
            if j%4==0:
                for sign in (-1,1):
                    g.beam(68,BRONZE,at(j+sign*1.899,1.361,1.088),at(j,10.42),.038,.047)
                # Tie bearing plates above the roof of the individual car.
                tube(g,68,INK,at(j,ARM,1.561),at(j,ARM,.0),.078,9)
        tube(g,68,INK,at(0,.0,.0),at(0,.0,2.918),.293,14)
        tube(g,68,c,at(0,.0,.819),at(0,.0,1.219),1.454,20)
        tube(g,68,BRONZE,at(0,.0,1.22),at(0,.0,1.437),1.017,20,.918)
        for j in range(12):
            tube(g,68,GOLD,at(j*4,1.263,1.22),at(j*4,1.263,1.317),.069,7)
    return g

def cabin(k):
    g=Mesh()
    c=(MARINE,CARMINE,VINE,SHADES[6][1])[k]
    box(g,68,INK,.0,.0,-2.236,1.812,2.179,.148)
    box(g,6,OAK,.0,.0,-2.174,1.748,2.071,.037)
    for i in (-1,1):
        x=i*.847
        box(g,68,c,x,.0,-1.807,.082,2.163,.734)
        box(g,68,IVORY,x,.0,-1.386,.086,2.172,.118)
        box(g,68,INK,x,.0,-1.288,.099,2.213,.083)
        # Varnished seat slats on two cantilevered cast brackets.
        for j in range(5):
            tone=tint(OAK,.71+.231*cos(2.813*j+i+k))
            box(g,4,tone,i*(.481+.073*j),.0,-1.688,.068,1.729,.071)
            box(g,4,tone,x*.902,.0,-1.582+.071*j,.067,1.725,.065)
        for u in (-.67,.67):
            box(g,68,PITCH,i*.629,u,-1.749,.384,.074,.059)
            g.beam(68,SLATE,(i*.506,u,-1.741),(i*.82,u,-2.031),.049,.058)
            tube(g,68,BRONZE,(i*.564,u,-1.67),(i*.564,u,-1.647),.014,6)
            tube(g,68,BRONZE,(i*.744,u,-1.451),(i*.721,u,-1.451),.013,6)
        for sign in (-1,1):
            y=sign*1.049
            box(g,68,IVORY,x,y,-1.179,.093,.084,2.067)
            box(g,68,c,x*.734,y,-1.797,.491,.082,.701)
            box(g,68,PITCH,x*.734,y,-1.394,.521,.112,.112)
            g.beam(68,INK,(x,y,-.387),(i*.459,y*.415,-.004),.076,.093)
        # Latch and padded double rail across the end gate. Keep the top
        # below a seated sightline. Hinge hardware closes the old gap.
        y=1.042*i
        for z in (-1.421,-2.104):
            tube(g,68,c,(-.397,y,z),(.412,y,z),.041,8)
            tube(g,68,BRONZE,(-.387,y,z-.092),(-.387,y,z+.093),.056,8)
        tube(g,68,INK,(-.261,y,-1.421),(.219,y,-1.421),.047,9)
        for j in range(6):
            box(g,68,IVORY,(j-2.5)*.123,y,-1.765,.027,.032,.688)
        box(g,68,BRONZE,.376,y,-1.424,.161,.152,.172)
        box(g,68,SLATE,.374,y*.912,-1.421,.132,.052,.079)
        tube(g,68,GOLD,(.415,y*.896,-1.421),(.415,y*.876,-1.421),.021,6)
        for a in (-1,1):
            box(g,68,BRONZE,.846*a,i*1.041,-1.34,.12,.139,.182)
            tube(g,68,IVORY,(.845*a,i*.989,-1.352),(.845*a,i*.953,-1.352),.031,7)
    for j in range(12):
        box(g,68,SLATE,.0,.162*(j-5.5),-2.153,.811,.012,.01)
    # Open side windows, a rolled sun shield, lamp and shackle.
    box(g,68,IVORY,.0,.0,-.201,1.894,2.249,.101)
    box(g,68,c,.0,.0,-.14,1.729,2.191,.073)
    tube(g,68,BRONZE,(.0,-.781,.0),(.0,.771,.0),.137,9)
    box(g,68,BRONZE,.0,.0,-.261,.424,.207,.071)
    box(g,67,BULB,.0,.0,-.306,.351,.165,.037)
    for side in (-1,1):
        box(g,68,c,side*.924,.0,-.257,.055,2.243,.134)
        for j in range(5):
            box(g,68,BRONZE,side*.891,.461*(j-2),-1.861,.033,.031,.529)
    return g

@lru_cache(maxsize=1)
def support():
    g,b,d=Mesh(),Mesh(),Mesh()
    for sign in (-1,1):
        x=sign*6.831
        a=(x,.0,.158);v=(.0,.0,AXLE_Z)
        box(g,0,CINDER,x,.0,.247,2.112,1.783,.803)
        box(g,0,LIME,x,.0,.673,1.93,1.579,.126)
        box(g,68,SLATE,x,.0,.812,1.626,1.279,.162)
        g.beam(68,SKY,a,v,.579,.588)
        for y in (-.286,.286):
            b.beam(68,IVORY,(x,y,.142),(.0,y,AXLE_Z),.087,.711)
            for k in range(1,6):
                t=.172*k
                u=(x*(1.-t),y,.158+(AXLE_Z-.158)*t)
                b.beam(68,MARINE,(u[0]-.083,u[1],u[2]-.039),
                       (u[0]+.083,u[1],u[2]+.041),.131,.317)
                for h in (-1,1):
                    tube(d,68,INK,(u[0],u[1],u[2]+.058*h),(u[0],u[1]*1.366,u[2]+.058*h),.043,6)
            for t in (-.61,.61):
                tube(d,68,INK,(x+t,y*.93,.711),(x+t,y*.93,.986),.061,6)
    tube(g,68,SKY,(.0,-.373,AXLE_Z),(.0,.373,AXLE_Z),.911,16)
    return g,b,d

def barrier(s,width):
    count=max(1,round(width/1.57))
    g,d=Mesh(),Mesh()
    for i in range(count+1):
        x=width*(i/count-.5)
        box(g,68,INK,x,.0,.566,.083,.091,1.178)
        box(d,68,IVORY,x,.0,.0,.19,.183,.131)
    for z in (.15,.907,1.139):
        box(g,68,SKY,.0,.0,z,width,.071,.054)
    for i in range(8*count):
        x=width*((i+.5)/(8*count)-.5)
        box(d,68,STONE,x,.0,.539,.024,.03,.814)
    s.put(g,10,True);s.put(d,1);footprint(s,.0,.0,width,.282,0)

def wheel(s):
    p=s.scene
    # Only the old static wheel in the common amusement survey. The ticket
    # hall, plaque and both entrance doors are still live on these pages.
    kind,_,_,rows=p.pages[8753]
    assert kind==10 and tuple(rows[1,:2].view('<i4'))==(3722,9)
    assert np.linalg.norm(s.local(rows[1,[9,17]]))<.021
    for layout in (1,2,4):p.revisions[layout].append((8753,1,3722,9))
    hub=s.sub(.0,.0,AXLE_Z)
    machinery.spin(hub,34,rim,0.,machinery.FERRIS,reach=817.)
    for i in range(12):
        machinery.spin(hub,35+i%4,lambda:cabin(i%4),.0,machinery.CABIN,reach=817.,phase=i*30.)
    for side in (-1,1):
        t=s.sub(.0,side*2.867)
        g,b,d=support()
        t.put(g,10,True);t.put(b,11);t.put(d,1)
        for x in (-6.832,6.832):footprint(t,x,.0,2.211,1.929,0)
        barrier(s.sub(12.969*side,.0,-.044,pi*.5),8.482)
        barrier(s.sub(side*8.058,-4.226,-.044),9.82)
        barrier(s.sub(side*1.654,-3.168,BAY,pi*.5),3.244)
        for j in range(2):
            barrier(s.sub(side*2.381,-(1.551 if not j else 4.814),BAY),1.462)
    barrier(s.sub(.0,-1.553,BAY),3.252)
    barrier(s.sub(.0,4.236,-.044),25.975)
    # Loading gate at the bottom. A short ramp carries both player and
    # queue to the car at the exact level of its floor.
    yards.jointed(s,.0,-2.96,6.338,3.762,52,STONE,BAY-.012,.671)
    g,d=Mesh(),Mesh()
    for i in range(6):
        y=-4.837-i*.636;z=BAY-.012-i*.044
        box(g,0,STONE,.0,y-.322,z-.147,4.692,.651,.294)
        if i%2==0:box(d,22,IVORY,.0,y-.616,z+.006,4.666,.061,.009)
    for side in (-1,1):
        for j in range(3):
            y=-5.001-j*1.781
            z=.211-j*.121
            box(g,68,INK,2.28*side,y,z+.451,.074,.078,1.086)
        g.beam(68,INK,(side*2.28,-4.847,1.217),(side*2.28,-8.692,.939),.081,.084,(1.,.0,.0))
        for j in range(8):
            box(d,22,SHADES[6][1],side*1.461,-1.232-.472*j,BAY-.006,.152,.374,.009)
    s.put(g,10,True);s.put(d,1)
    named(s.sub(.0,-4.943,2.951),'云 顶 摩 天 轮',5.13,.796,SHADES[2][0],
          second='登 乘   /   OBSERVATION   WHEEL',material=68,kind=11)
    g=Mesh()
    for sign in (-1,1):
        box(g,68,MARINE,sign*2.513,-4.922,1.678,.131,.15,3.441)
    s.put(g,10,True)
    footprint(s,.0,.026,25.843,8.621,0)
    footprint(s,.0,-3.409,2.72,4.519,2)
    sound(s,'Gondola',.0,-1.891,10.624,44.721,.448,14.241)
    measured_path(s,'guild_fair_entry',[(.0,-11.181,.0),(.0,-8.716,.0),(.0,-4.92,.242),(.0,-2.611,BAY)],True)
    p.stats['fair_cabins']+=12

def boats():
    """Turning stage and eight little varnished harbour launches.

    Both chines and the rolled gunnels follow the sheer. Seats, wheels
    and safety rails rotate with the deck, below the fixed spoked roof.
    """
    g=Mesh()
    tube(g,68,MARINE,(0,0,.202),(0,0,.364),4.718,48)
    tube(g,4,OAK,(0,0,.363),(0,0,.412),4.711,48)
    for i in range(8):
        a=i*pi*.25
        c=(CARMINE,VINE,MARINE,SHADES[6][1])[i%4]
        def p(x,y,z):
            return ((3.579+x)*cos(a)-y*sin(a),(3.579+x)*sin(a)+y*cos(a),z)
        def pt(j,t,side):
            # t = seat riser, chine, waterline or top edge.
            step=(-.991,-.455,.234,.672,.963,1.091)[j]
            f=(.853,1.,1.,.768,.336,.043)[j]
            r=(.291,.417,.489,.515)[t]*f
            return p(side*r,step,.495+(.0,.142,.391,.468)[t]+.116*max(.0,step))
        for side in (-1,1):
            for j in range(5):
                for t in range(3):
                    face=[pt(j,t,side),pt(j+1,t,side),pt(j+1,t+1,side),pt(j,t+1,side)]
                    if side<0:face.reverse()
                    g.face(68,(INK,c,IVORY)[t],face)
                tube(g,68,BRONZE,pt(j,3,side),pt(j+1,3,side),.038,7)
            tube(g,68,INK,p(side*.409,-.24,.867),p(side*.409,-.24,1.193),.027,6)
            tube(g,68,BRONZE,p(side*.266,.496,.641),p(side*.266,.496,1.193),.021,6)
            tube(g,68,IVORY,p(side*.394,-.741,.917),p(side*.394,-.741,1.255),.047,8)
        for j in (0,5):
            for t in range(3):
                face=[pt(j,t,-1),pt(j,t,1),pt(j,t+1,1),pt(j,t+1,-1)]
                if j>0:face.reverse()
                g.face(68,(INK,c,IVORY)[t],face)
        for j in range(2,5):
            g.face(6,OAK,[pt(j,3,1),pt(j+1,3,1),pt(j+1,3,-1),pt(j,3,-1)],normal=(0,0,1))
        for y,z,h,d,color in ((-.423,.576,.269,1.14,INK),(-.549,.862,.112,.456,WOOD),
                                (-.852,1.047,.417,.101,BRONZE),(-.213,1.143,.067,.071,IVORY)):
            g.beam(68,color,p(-.424,y,z),p(.424,y,z),d,h,(.0,.0,1.))
        tube(g,68,BRONZE,p(.0,.027,.621),p(.0,.027,1.138),.038,7)
        tube(g,68,INK,p(.0,.022,1.11),p(.0,.048,1.17),.146,9)
        tube(g,68,IVORY,p(.0,.891,.895),p(.0,.891,1.536),.028,7)
        g.face(59,c,[p(.0,.888,1.526),p(.0,.521,1.441),p(.0,.888,1.348)])
    return g

def merry(s):
    machinery.spin(s,39,boats,2.43,machinery.SLEW,reach=388.)
    g,b,d=Mesh(),Mesh(),Mesh()
    tube(g,0,STONE,(.0,.0,-.117),(.0,.0,.178),4.982,48)
    tube(g,68,INK,(0,0,.168),(0,0,.439),.736,16)
    tube(g,68,PATINA,(0,0,.415),(0,0,4.736),.692,16)
    for z in (.631,1.153,2.984,3.481,4.289):
        tube(g,68,BRONZE,(0,0,z),(0,0,z+.126),.742,16)
    tube(g,68,BRONZE,(0,0,4.513),(0,0,5.333),.567,12,.188)
    tube(g,68,GOLD,(0,0,5.308),(0,0,6.467),.041,8)
    g.face(59,CARMINE,[(.0,.0,5.709),(.0,.0,6.46),(-1.484,-.277,6.186),(-1.498,-.297,5.591)])
    for j in range(24):
        c=(IVORY,CARMINE,IVORY,MARINE)[j%4]
        def at(r,z,t=.0):
            u=(j+t)*pi/12
            return (r*cos(u),r*sin(u),z)
        a=at(.39,4.98)
        f=at(5.442,3.603)
        g.face(59,c,[a,f,at(5.442,3.603,1),at(.39,4.98,1)],normal=(0,0,1))
        g.face(68,c,[f,at(5.442,3.061),at(5.442,3.061,1),at(5.442,3.603,1)])
        for z in (2.987,3.611):
            b.beam(68,BRONZE,at(5.425,z),at(5.425,z,1),.092,.091)
        for i in range(4):
            t=(i+.5)*.25
            tube(d,67,BULB,at(5.403,3.290,t),at(5.499,3.290,t),.073,7)
        if j%2==0:
            b.beam(68,INK,at(.517,3.569),at(5.425,3.587),.141,.138)
            b.beam(68,TIN,at(.6,2.91),at(3.492,3.618),.064,.076)
            b.beam(68,INK,a,f,.085,.038)
            tube(g,68,MARINE,at(5.329,-.057),at(5.329,3.483),.071,9)
            tube(g,68,IVORY,at(5.329,.037),at(5.329,.401),.126,9)
        for z in (.181,.968):
            g.beam(68,SKY,at(5.323,z),at(5.323,z,1),.073,.064)
        if j%2:
            for i in (1,2,3):
                tube(d,68,BRONZE,at(5.33,.173,i*.25),at(5.33,.972,i*.25),.019,6)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    footprint(s,.0,.0,10.684,10.684,0)
    sound(s,'Funfair',.0,-1.718,1.371,63.22,.482,14.724,(8,22))
    named(s.sub(.0,-5.439,2.867),'小 水 手',3.815,.691,'#742719',
          second='海 港 转 船   /   08:00 – 22:00',material=68,kind=11)
    s.scene.stats['merryboats']+=8


def booths(q):
    # Remove generic raised letters and the repeated painted wall tag.
    # The brickwork, queues, sconces, address plate and door stay in use.
    p=q.p
    for row,slot,model,finish in [(8812,4,3724,21),(8818,4,3724,21)]+[
            (group,j+(7 if group==8813 else 4),2922+j,(3,9,23)[j])for group in (8813,8821)for j in range(3)]:
        assert tuple(p.pages[row][3][slot,:2].view('<i4'))==(model,finish)
        for layout in (1,2,4):p.revisions[layout].append((row,slot,model,finish))
    for i,k in enumerate((182,183)):
        title,face,label,hue=(('童梦乐园售票厅','售 票 处','TICKETS     08:00 – 22:00',0),
                               ('童梦游客服务站','游 客 服 务','失 物   /   寄 存   /   INFO',2))[i]
        t=q[k]
        q.remove(k);q.call(k,title)
        facade(t,12.89,2-i,hue,k,2.897,1.681)
        woodwork(t,13.326,hue,k)
        shopboard(t,hue,face,2-i,label,1.681,k,0,5.211)
        yards.jointed(t,.0,-1.873,13.889,3.711,52,CINDER,.012,1.162)
        g,d=Mesh(),Mesh()
        for sign in (-1,1):
            # Stepped parapet with a lead cap and glazed clerestory.
            for j in range(3):
                c=(LIME,CINDER,BRONZE)[j]
                if sign>0:box(g,0 if j<2 else 68,c,.0,.0,3.917+j*.186,14.539-.016*j,.345,.197)
                box(g,0 if j<2 else 68,c,sign*7.116,7.,3.917+j*.186,.345,13.796,.197)
            x=sign*4.364
            box(g,68,INK,x,-.733,1.408,2.253,.392,.154)
            for j in (-1,0,1):
                box(g,68,BRONZE,x+j*1.046,-.751,1.021,.061,.113,.727)
            # Helpers inside the booths look out toward their visitors.
            spot(t,x,.831,-90.,-1,.023,(8,22),TALK)
            if i*sign<=0:spot(t,x,-1.539,91.,-1,.027,(9,20),TALK)
            for j in range(6):
                x=(.5+j)*.693*sign
                box(d,68,IVORY,x,6.232,4.439,.659,2.986,.94)
                box(d,68,GLASS,x,4.719,4.441,.573,.077,.796)
                box(d,68,GLASS,x,7.751,4.441,.573,.077,.796)
        box(g,68,SHADES[hue][1],.0,6.224,4.991,8.747,3.478,.197)
        box(g,0,CINDER,.0,14.,4.02,14.445,.327,.427)
        box(g,68,BRONZE,.0,14.,4.269,14.471,.376,.104)
        t.put(g,11);t.put(d,1)
        sound(t,'Counting',4.287,-.216,1.398,14.154,.176,2.,(8,22),(7.,21.),1.-.13*i)
        headlands.landing(t.sub(.74,.0,.0,pi*.5),'fair%d'%k,-3.53,1.928)

def bunting(s,l,h,sag):
    g,b=Mesh(),Mesh()
    n=round(l/.512)
    for sign in (-1,1):
        x=l*.5*sign
        tube(g,68,INK,(x,0.,-.166),(x,0.,h+.342),.081,8,.046)
        tube(g,68,IVORY,(x,.0,-.026),(x,.0,.324),.178,8,.103)
        tube(g,68,BRONZE,(x,.0,h+.247),(x,.0,h+.516),.091,8,.013)
    def pt(i):
        t=i/n
        return (l*(t-.5),.0,h-4.*sag*t*(1.-t))
    for j in range(n):
        b.beam(68,INK,pt(j),pt(j+1),.017,.021)
        a=pt(j+.444)
        if j%2:
            tube(g,67,BULB,a,(a[0],.0,a[2]-.169),.087,6,.047)
        else:
            g.face(59,(CARMINE,GOLD,MARINE,IVORY)[(j//2)%4],
                   [pt(j+.139),pt(j+.926),(a[0]-.027,.158*sin(2.31*j),a[2]-.497)])
    s.put(g,11);s.put(b,1)

def kiosk(s,i):
    title,extra,kind,hue=(('现 烤 甜 筒','ICE CREAM','bread',0),
                          ('青 柠 汽 水','FRESH SODA','fruit',1),
                          ('漂 流 邮 局','明信片  /  纪念品','post',2),
                          ('咖 啡 列 车','ESPRESSO','roast',6))[i]
    c=SHADES[hue][1]
    g,b=Mesh(),Mesh()
    box(g,4,c,.0,.788,1.197,3.812,.139,2.572)
    for x in (-1.837,1.837):
        box(g,4,c,x,-.436,.553,.091,2.348,1.294)
        box(g,4,IVORY,x,-1.571,1.617,.124,.127,3.209)
        for z in (1.187,1.375):
            box(b,68,GOLD,x,-.491,z,.147,2.455,.087)
    for j in range(5):
        box(b,4,WOOD,.0,.55,.158+.461*j,3.557,.439,.062)
        for k in range(11):
            if j==4 or k%6==1:continue
            x=(k-5)*.296
            shopwares.vessel(b,x,.463,.189+.461*j,.084,.263,(k+2*j)%4,(CARMINE,GLASS,GOLD,PAPER)[(k+j)%4])
    box(g,68,c,.0,.12,2.931,3.914,1.698,.239)
    s.put(g,10,True);s.put(b,3)
    facade(s,4.118,3+i%3,hue,i,2.603,1.887)
    named(s.sub(.0,-2.386,2.987),title,3.768,.715,SHADES[hue][0],second=extra,material=68,kind=11)
    shopwares.show(s.sub(.0,-1.492),kind,i)
    footprint(s,.0,-.366,3.86,2.964,0)
    spot(s,.0,-.474,-89.,-1,.019,(8,22),TALK)
    if i!=1:spot(s,-.263,-2.572,92.,-1,.018,(10,21),0)
    sound(s,('Trays','Grocer','Counting','Porcelain')[i],.0,-1.002,1.143,13.352,.196,2.45,(8,22),(9.,26.),1.095-.062*i)

def fair(p):
    q=fronts(p)
    s=q[182]
    wheel(s.sub(-23.,29.))
    merry(s.sub(-42.957,29.926,-.046,.011))
    booths(q)
    # Finish above both bevels of the old crossing. A narrow exposed
    # bevel here can leave the capsule on a non-walkable triangle.
    yards.jointed(s,-14.,1.517,6.626,38.107,52,LIME,.073,1.184)
    yards.jointed(s,-23.02,17.602,25.737,3.823,52,SHELL,.016,1.153)
    for side in (-1,1):
        for j in range(2):
            t=s.sub(-14.+side*5.192,3.433+7.102*j,-.037,pi*.5)
            curbgarden.bed(t,5.784,1.954,3821+j+17*side,.331,1,1)
            publicworks.bench(t.sub(.04,1.498*side,.0,pi if side>0 else .0),j+side,int(side!=1 or j==0))
        for j in range(3):
            x=-14.+side*(9.531+j*8.57)
            curbgarden.bed(s.sub(x,-15.747,-.042),7.75,2.752,1782+j+11*side,.417,1 if j!=1 else 0,j%3)
            publicworks.bench(s.sub(x+.843,-13.642,-.036,pi),j,int(j==0))
            if j!=1:lamp(s.sub(x-2.452,-13.631,-.041),1,.914)
        lamp(s.sub(-14.+side*4.697,15.252,-.037),0,.964)
    for j in range(3):bunting(s.sub(-14.,.373+6.914*j,-.011),8.91,4.383,.614)
    for i,x in enumerate((-32.,-26.,-20.,-14.)):
        kiosk(s.sub(x,43.476,-.047),i)
        yards.patio(s.sub(x,36.87,-.047,.27*i),i,(3,1,0,3)[i])
        if i in (0,3):lamp(s.sub(x-2.35,37.821,-.04),0)
    bunting(s.sub(-23.,39.442,-.04),23.274,5.23,1.381)
    curbgarden.bed(s.sub(-4.936,30.617,-.042,pi*.5),10.955,2.864,6974,.556,2,2)
    curbgarden.bed(s.sub(-3.061,42.033,-.04),11.631,2.369,6975,.433,2,3)
    curbgarden.bed(s.sub(-42.887,41.337,-.043),8.917,2.711,6976,.369,2,3)
    for i,(x,y) in enumerate(((-38.787,16.161),(-34.639,20.221),(-11.115,20.266),(-7.232,28.817))):
        publicworks.bench(s.sub(x,y,-.043,pi if i!=3 else -pi*.5),i,int(i!=1))
    lamp(s.sub(-37.315,20.416,-.032),0)
    for i in range(4):
        x=-15.729+1.117*i
        walk(s,x,-21.282+.513*i,x,15.371+.713*i,.041,-1,(8+i,22))
        walk(s,-17.618,16.387+.621*i,-32.336,16.309+.621*i,.041,-1,(8+i,21))
        if i<2:walk(s,-36.188,38.67+i,-11.145,38.718+i,-.027,-1,(8+i,22))
    for j in range(4):spot(s,-22.414-.643*(j%2),19.671-.671*j,82.+j*7,-1,.041,(8+j,20),TALK if j==3 else 0)
    for i in range(3):
        spot(s,-42.337-i*1.041,23.107,98.-i*9.,-1,-.032,(9+i,21))
    sound(s,'Funfair',-14.774,-5.712,2.197,37.106,.381,6.77,(8,22),pitch=.918)
    measured_path(s,'guild_fair_gate',[(-14.711,-23.843,-.029),(-14.714,15.771,.0),
                  (-15.236,17.48,.0),(-22.961,17.614,.0),(-23.04,26.412,BAY)],True)
    measured_path(s,'guild_fair_carousel',[(-30.241,17.421,.0),(-37.415,17.481,.0),(-40.554,20.33,.0),
                  (-43.134,21.23,.0),(-42.93,23.76,.0)],True)
    measured_path(s,'guild_fair_refreshments',[(-13.118,15.864,.0),(-9.887,17.382,.0),
                  (-8.237,23.971,.0),(-8.29,37.572,.0),(-11.269,39.26,.0),(-33.,39.012,.0)],True)
    p.stats['fair_booths']+=6
    q.write()
