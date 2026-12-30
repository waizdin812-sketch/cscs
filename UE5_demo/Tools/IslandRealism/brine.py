"""Swan Island sea intake, pre-treatment and reverse osmosis hall."""
from filterhouse import *
import beacon

DUST=(.549,.521,.414)
PALE=(.584,.662,.643)
STRIPE=(.09,.274,.287)
DUSK=(.167,.236,.247)
CLEAN=(.071,.217,.274)

@lru_cache(maxsize=8)
def bow(width,pitch,steel,glass,n):
    # The arch has a continuous concrete springer. Split the roof
    # into nine ribs and leave two clerestories for north light.
    g,b,d=Mesh(),Mesh(),Mesh()
    half=width*.5
    e=pitch*.5
    hi=6.676
    rise=width*.153
    def p(i,y,z=.0):
        u=i/8.
        return u*(half+.84),y,hi+z+rise*(1.-u*u)
    for i in range(-8,8):
        u,v=p(i,.0),p(i+1,.0)
        roof=70 if glass and i in (-6,-5,4,5) else 55
        g.beam(roof,GLASS if roof==70 else PALE,u,v,pitch+.004,.123)
        for y in (-e,e):
            a=p(i,y,-.231);c=p(i+1,y,-.231)
            b.beam(68,steel,a,c,.212,.183)
            b.beam(68,steel,p(i,y,-.853),p(i+1,y,-.853),.163,.127)
            d.beam(68,ZINC,a,p(i+1,y,-.853),.076,.087)
            d.beam(68,ZINC,a,p(i,y,-.853),.071,.057)
        b.beam(68,BLUEPIPE,p(i,e,.077),p(i,-e,.077),.103,.119,(1,0,0))
        if i%3==1:box(b,67,LAMP,*p(i,.0,-1.102),.179,2.18,.118)
    for a in (-1,1):
        x=a*half
        box(g,53,THERMAL,x,.0,1.045,.276,pitch,2.284)
        box(g,70,GLASS,x,.0,3.535,.171,pitch,2.667)
        box(g,51,PALE,x,.0,5.683,.226,pitch,1.673)
        cap(g,0,CEMENT,x,-e,-.042,.491,.561,6.744)
        for i in range(4):
            v=pitch*((i+.5)/4.-.5)
            box(b,68,steel,x,v,3.523,.219,.076,2.718)
        for j in (0,1):
            box(g,68,steel,x,.0,2.161+2.663*j,.427,pitch,.143)
        box(b,68,steel,x+a*.619,.0,6.524,.447,pitch,.317)
        for j in range(5):
            box(b,68,TILEBLUE,x+a*.166,.0,5.233+.137*j,.216,pitch*.888,.078)
        if n%2==0:
            tube(g,68,ZINC,(x+.632*a,-e,-.011),(x+.632*a,-e,6.531),.123,9)
            for z in (.57,2.338,4.813):
                box(d,68,BRUSH,x+a*.384,-e,z,.776,.299,.098)
    return g,b,d

def barrelhall(t,title,english,w,d,steel=STRIPE,open_end=False):
    n=round(d/4.815)
    pitch=d/n
    outline(t,.0,.5*d,w,d,6.772+w*.153)
    yards.jointed(t,.0,d*.5,w,d,60,CEMENT,.018,3.143)
    for j in range(n):place(t.sub(.0,(j+.5)*pitch),bow(w,pitch,steel,j%2==0,j%2),11)
    footprint(t,.0,.5*d,w,d,2,1,1)
    for a in (-1,1):footprint(t,.5*a*w,.5*d,1.136,d,0)
    for j in range(2):
        v=t.sub(.0,d*j,.0,pi*j)
        g,b=Mesh(),Mesh()
        e=w*.5;h=6.67
        gap=3.716 if j==0 or open_end else 0.
        for side in (-1,1):
            x=side*(e+gap)*.5
            cap(g,1,DUST,x,.0,-.086,e-gap,.442,.827)
            cap(g,53,PALE,x,.0,.636,e-gap,.312,3.983)
            box(g,0,COBBLE,gap*side,.0,2.321,.631,.821,4.779)
            if e-gap>2.88:
                for a in (-1,1):
                    u=x+a*.213*(e-gap)
                    box(g,68,steel,u,-.174,2.471,.356*(e-gap),.146,2.931)
                    for i in range(20):
                        box(b,68,BLUEGREY,u,-.272,1.242+.132*i,.309*(e-gap),.128,.071)
                    box(g,0,CEMENT,u,-.209,1.064,.364*(e-gap),.427,.153)
            if gap:
                for q in range(12):
                    cap(b,69,WARNING if q%2 else BLACK,side*gap,-.429,.036+.19*q,.564,.069,.183)
        box(g,53,PALE,.0,.0,5.484,w,.362,2.11)
        box(g,68,steel,.0,-.112,4.747,w+.619,.667,.274)
        for i in range(-8,8):
            edge=e+.84
            a=i/8.;c=(i+1)/8.
            def point(r):
                return (edge*r,.0,6.667+.153*w*(1.-r*r))
            x,y,z=point(a)
            g.face(70,GLASS,[(x,.0,6.367),(edge*c,.0,6.367),point(c),point(a)],normal=(0,-1,0))
            cap(b,68,steel,x,-.083,6.356,.141,.163,z-6.334)
            g.beam(68,steel,point(a),point(c),.546,.414)
        if gap:
            box(g,68,steel,.0,-1.193,4.437,9.31,2.993,.232)
            for a in (-1,1):
                tube(g,68,BRUSH,(a*4.269,-.23,5.924),(a*4.269,-2.446,4.523),.059,7)
                box(b,67,LAMP,a*2.417,-1.721,4.289,1.531,.361,.066)
        place(v,(g,b),11)
        footprint(v,.0,.0,w+1.,1.017,0)
        if gap:footprint(v,.0,.0,gap*2-1.292,2.273,2)
    named(t.sub(.0,-.351,5.763),title,8.791,1.36,'#184758',second=english,style='plain',kind=11)
    t.scene.stats['barrel_halls']+=1

@lru_cache(maxsize=3)
def rack(k):
    # Removable membrane modules, behind a common high-pressure header.
    g,b,d=Mesh(),Mesh(),Mesh()
    tone=(BLUEPIPE,STRIPE,TILEBLUE)[k]
    cap(g,0,COBBLE,.0,.0,.0,2.63,8.813,.254)
    for a in (-1,1):
        x=1.113*a
        for y in (-3.531,.0,3.531):
            cap(g,68,tone,x,y,.227,.136,.133,3.581)
            for i in range(6):
                z=.641+.581*i
                box(b,68,tone,.0,y,z-.241,2.431,.147,.074)
                tube(b,68,BRUSH,(x,y,z+.116),(x,y,z+.281),.093,6)
        for z in (.332,3.783):box(g,68,tone,x,.0,z,.211,7.721,.114)
    for j in range(3):
        x=(j-1)*.626
        for i in range(6):
            z=.641+.581*i
            tube(g,69,PALE,(x,-3.846,z),(x,3.846,z),.236,11)
            for a in (-1,1):
                tube(b,68,CLEAN,(x,3.68*a,z),(x,3.937*a,z),.254,11)
                tube(b,68,MILKY,(x,3.937*a,z),(x,3.993*a,z),.179,11)
                tube(d,68,BLUEPIPE,(x,3.916*a,z),(x,4.212*a,z),.073,8)
                tube(d,68,BRUSH,(x,4.199*a,z),(x-.203,4.201*a,z),.068,8)
            for y in (-2.941,2.941):
                tube(b,68,BRUSH,(x,y,z),(x,y+.057,z),.249,11)
        tube(b,68,ZINC,(x-.196,-4.212,.034),(x-.196,-4.212,3.666),.067,9)
        tube(b,68,ZINC,(x-.196,4.212,.034),(x-.196,4.212,3.666),.067,9)
    for y in (-4.21,4.21):
        channel(g,b,-1.1,y,.394,1.219,y,.394,.132,tone)
        gauge(d,-.036,y-.091,3.971)
    return g,b,d

def offshore(s):
    # Walk from the backwash plant to the last inspection valve. The
    # upstream end is slightly higher than the local ground beyond the
    # fence. At sea, a submerged screen sits below the two lift columns.
    t=s.sub(-32.741,14.047,.102,pi*.5)
    def profile(v):
        if v<13.18:return v*.069
        if v<35.:return .90942
        return .90942-.111*min(34.,v-35.)
    span=[.0,13.18,35.,69.,75.]
    h,xy,x,y=window(t,(-5.,5.,-.1,44.),3.)
    z=np.interp(y,span,[profile(q)for q in span])
    within=pad(x,y,-2.36,2.36,.11,42.,.714)
    h-=np.maximum(h-(z+t.origin[2]-.53),.0)*(1.-smooth(within/3.476))
    for i,(start,end) in enumerate(zip(span,span[1:])):
        v=t.sub(.0,start,profile(start))
        beacon.inclined(v,end-start,profile(end)-profile(start),3.621,True,True)
        g,b=Mesh(),Mesh()
        for a in (-1,1):
            x=a*2.216
            fall=profile(end)-profile(start)
            colour=BLUEPIPE if a==1 else JADEPIPE
            channel(g,b,x,-.14,.516,x,end-start+.16,.516+fall,.349 if a==1 else .239,colour)
            for j in range(round((end-start)/4.237)+1):
                r=j/round((end-start)/4.237);u=(end-start)*r;h=fall*r
                box(b,68,BRUSH,x*.876,u,h+.065,1.361,.139,.284)
                tube(b,68,RIVET,(x,u-.063,h+.515),(x,u+.063,h+.515),.409 if a==1 else .311,9)
        v.put(g,11);v.put(b,1)
    for a in (-1,1):
        g,b=Mesh(),Mesh()
        channel(g,b,a*2.219,-.081,.518,a*2.219,-.081,-.366,.347 if a==1 else .24,BLUEPIPE if a==1 else JADEPIPE)
        t.put(g,10,True);t.put(b,1)
        footprint(t,2.276*a,37.573,1.397,76.,0,0,1)
    footprint(t,.0,37.431,2.374,77.272,2,0,1)
    v=t.sub(.0,79.676,profile(75.))
    level=-v.origin[2]
    g,b,d=Mesh(),Mesh(),Mesh()
    box(g,0,COBBLE,.0,.0,-.326,10.249,9.424,.65)
    for a in (-1,1):
        x=a*3.89
        for y in (-3.931,.0,3.931):
            tube(g,0,GRANITE,(x,y,-24.),(x,y,-.141),.491,13)
            tube(b,9,OXIDE,(x,y,level-.65),(x,y,level+.616),.547,11)
            cap(g,68,RIVET,x,y,-.097,.292,.279,4.473)
        box(g,68,MARINE,x,.0,4.079,.292,8.529,.552)
        box(g,68,WARNING,.0,a*4.11,3.918,8.296,.183,.417)
        for y in (-4.621,4.621):
            guard(g,b,(a*(1.878 if y<0 else 0.),y,.017),(a*5.012,y,.017),1.112,BRUSH)
        guard(g,b,(a*5.014,-4.601,.017),(a*5.014,4.601,.017),1.114,BRUSH)
        x=a*2.216
        c=BLUEPIPE if a==1 else JADEPIPE
        channel(g,b,x,-4.834,.513,x,.0,.513,.323,c)
        channel(g,b,x,.0,.513,x,.0,level-4.193,.32,c)
        for z in (.216,.727,level-3.34,level-4.164):
            tube(b,68,RIVET,(x,.0,z-.082),(x,.0,z+.078),.631,12)
        for i in range(20):
            r=i*.31416
            u=x+.584*cos(r);w=.584*sin(r)
            tube(d,68,BRUSH,(u,w,level-4.146),(u,w,level-3.357),.037,5)
        tube(g,68,c,(x,.0,.647),(x,.0,1.774),.487,14)
        tube(b,68,PEWTER,(x,.0,1.693),(x,.0,1.816),.556,14)
        tube(g,68,SEAWHITE,(x,.0,1.784),(x,.0,2.342),.472,14,.429)
        gauge(d,x,-.559,1.218)
        for i in range(12):
            r=i*.5236
            u=x+.48*cos(r);w=.48*sin(r)
            tube(b,68,ZINC,(u,w,.882),(u,w,1.666),.042,5)
        marine.ring(b,a*4.958,-1.796,1.094,.367,.087,life=True)
        lamp(v.sub(a*4.812,3.423,.0,-a*pi*.5))
    box(g,68,WARNING,.0,.227,3.964,7.891,.471,.477)
    box(b,68,BLUEPIPE,.0,.235,3.493,.881,.832,.596)
    box(g,55,STRIPE,.0,.0,4.463,8.519,8.952,.17)
    place(v,(g,b,d),11)
    cabinets(v.sub(.0,3.672,.0),3,2)
    footprint(v,.0,.0,10.185,9.412,0,0,1)
    footprint(v,.0,-1.189,2.118,7.397,2)
    named(v.sub(.0,-4.217,3.821),'取 水 平 台  02',4.12,.626,'#a03919',style='plain')
    sound(v,'Quay',.0,.0,level,66.,.42,14.)
    sound(v,'Liftpump',-2.248,.471,1.176,27.,.34,4.,pitch=.817)
    sound(t,'Hawser',-1.736,63.713,-3.772,38.,.174,4.,gap=(7.,29.))
    measured_path(t,'intake_piles',[(.0,-1.169,.016)]+[(.0,u,profile(u))for u in span]+[(.0,79.817,profile(75.))],True)
    s.scene.stats['sea_inlet_m']=80

def stage(t):
    barrelhall(t,'天 鹅 岛 海 水 淡 化','SWAN KEY    /    REVERSE OSMOSIS',28.492,31.413,STRIPE,True)
    for i in (-1,1):
        for j in range(3):
            v=t.sub((4.232+j*3.549)*i,9.582,.034)
            place(v,rack((j+i)%3))
            footprint(v,.0,.0,2.739,9.544,0)
            serial=j+1+3*(i>0)
            named(v.sub(.0,-4.163,4.323),'RO   %02d'%serial,1.733,.486,'#21475e',style='plain')
            t.scene.stats['ro_tubes']+=18
        pumps(t.sub(i*8.1,20.111,.028),3,2)
        cabinets(t.sub(i*8.1,27.817,.014),7,0)
        g,b,d=Mesh(),Mesh(),Mesh()
        for x in (i*3.462,i*12.513):
            tube(g,68,BLUEPIPE,(x,15.617,.17),(x,15.617,5.416),.174,11)
            channel(g,b,x,15.617,5.414,x,22.648,5.414,.158,BLUEPIPE)
            tube(g,68,BLUEPIPE,(x,22.648,5.41),(x,22.648,.0),.163,11)
            cap(g,0,GRANITE,x,15.617,.0,.613,.619,.357)
        channel(g,b,i*3.442,15.617,1.239,i*12.51,15.617,1.239,.218,STRIPE)
        for j in range(3):valve(g,d,(4.243+3.521*j)*i,15.617,1.239,.206,STRIPE,WARNING)
        place(t,(g,b,d),1)
        footprint(t,i*7.938,15.617,10.147,.828,0)
        named(t.sub(i*8.1,27.546,2.983),'高 压 泵  /   '+('A' if i<0 else 'B'),3.747,.716,'#1f5363')
    walk(t,1.291,3.047,.973,29.203,.111,5,OFFICE)
    spot(t,8.232,3.873,94.,6,.07,OFFICE)
    spot(t,-7.619,25.573,82.,4,.071,OFFICE)
    spot(t,6.221,16.968,117.,5,.074,OFFICE)
    sound(t,'Duct',.0,21.773,5.9,26.,.27,4.,pitch=.861)
    sound(t,'Spray',6.431,10.546,1.209,18.,.133,3.,pitch=1.139)
    measured_path(t,'reverse_osmosis',[(.0,-3.414,.05),(.0,.186,.032),(.0,31.416,.039),(.0,33.676,.052)],True)
    landmark(t,'天鹅岛海水淡化厂',.0,-1.846,.034)

def plant(p):
    s=parcel(p,'seawater',width=8.344,fenced=False)
    fence(s,[(-4.878,-33.517),(-38.548,-33.517),(-38.548,10.843)])
    fence(s,[(4.859,-33.517),(38.538,-33.517),(38.538,33.549),(-38.548,33.549),(-38.548,17.226)])
    yards.lane(s.sub(.0,-6.173,.0,.5*pi),55.719,8.549,.047,True,True,GOLD,[(9.152,5.78),(-12.631,7.439)])
    for x,y,w,d in ((-19.786,-12.281,28.864,32.074),(-16.716,16.121,23.331,12.977),
                      (19.145,-19.426,31.712,19.384),(20.418,26.236,29.831,7.184)):
        yards.jointed(s,x,y,w,d,60,COBBLE,.061,5.45)
    for i in (-1,1):
        yards.surface(s,4.879*i,13.638,4.1,4.641,8,ASPHALT,.048)
        yards.surface(s,4.983*i,-17.548,3.86,4.33,8,ASPHALT,.048)
    stage(s.sub(20.404,-9.947,.083))
    # Raw-water sediment traps and gravity filters on the intake side.
    flume(s.sub(-20.341,-18.781,.062),20.841,11.976,1.122,(.062,.112,.101),3)
    manifold(s.sub(-20.841,-1.462,.077),6,0)
    yards.jointed(s,-26.361,13.991,14.293,6.838,60,GRANITE,.069)
    offshore(s)
    q=s.sub(-19.721,27.491,.0)
    for i in (-1,1):
        v=q.sub(7.129*i,.0)
        g,b,d=Mesh(),Mesh(),Mesh()
        tube(g,0,COBBLE,(0.,.0,-.058),(.0,.0,.462),4.869,22)
        tube(g,68,SEAWHITE,(0.,.0,.416),(.0,.0,5.471),4.232,26)
        tube(g,68,STRIPE,(0.,.0,5.47),(.0,.0,6.118),4.278,26,.838)
        tube(b,68,PEWTER,(.0,.0,6.102),(.0,.0,6.403),.616,15)
        for z in (.651,1.793,2.984,4.117,5.321):
            # Follow the same 26 facets as the tank. A low-sided torus
            # disappears into the wall halfway between its corners.
            tube(b,68,BRUSH,(0.,0.,z-.039),(0.,0.,z+.04),4.291,26)
            tube(b,68,PEWTER,(0.,0.,z-.071),(0.,0.,z-.042),4.283,26)
            for j in range(13):
                a=2*pi*j/13.
                tube(d,68,PEWTER,(4.216*cos(a),4.216*sin(a),z),
                     (4.301*cos(a),4.301*sin(a),z),.051,6)
        ladder(g,b,.0,-4.548,.169,5.649)
        place(v,(g,b,d),11)
        named(v.sub(2.175,-3.914,3.364,.481),'淡水   /   0'+str(1+int(i>0)),2.452,.631,'#245461')
        footprint(v,.0,-.23,9.712,10.341,0)
    for y in (-21.496,4.877,19.731):
        for a in (-1,1):lamp(s.sub(5.47*a,y,.037,a*.5*pi),1)
    for i in range(6):tree(s,36.94,-24.637+10.259*i,i,5.617)
    yards.parking(s.sub(28.229,-24.831,.0),4,key=2,rate=.62,z=.082)
    cabinets(s.sub(-28.631,8.686,.055,pi),5,2)
    yards.post(s.sub(-8.721,18.432,.067,-pi*.5),'取水平台','SALT WATER PIER','#224961')
    walk(s,-10.146,12.978,-30.837,12.957,.079,6,(6,19))
    spot(s,-24.137,-6.629,89.,5,.061,OFFICE)
    sound(s,'Basin',-19.736,-18.731,.958,27.,.196,3.)
    sound(s,'Quay',-36.718,31.174,3.427,57.,.147,12.)
    measured_path(s,'membrane_hall',[(.0,-33.33,.073),(.0,-16.937,.052),(20.404,-16.937,.05),
         (20.404,-8.661,.111)],True)
    measured_path(s,'brine_header',[(.0,-16.637,.062),(.0,14.047,.06),
         (-33.037,14.047,.093)],True)
