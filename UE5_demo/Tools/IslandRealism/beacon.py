"""Westhaven lifeboat station. The quay deck slopes down from the station
yard to a steel finger pontoon. Model the channel in the seabed, leave
the harbour entrance clear of the wave return and its armour units.
"""
from workshed import *
import marine,quayside,refuge,fishing
from causeways import coast_noise

CHALK=(.713,.727,.651)
BRINE=(.132,.179,.182)
BASALT=(.089,.098,.096)
GUNMETAL=(.086,.103,.117)
EMERGENCY=(.79,.125,.024)
LEMON=(1.,.754,.297)
SIGNAL=(.044,.279,.917)

def lighthouse(t):
    g,b,d=Mesh(),Mesh(),Mesh()
    def band(z,z1,r,r1,m,c,n=32):
        tube(g if z1<3 else b,m,c,(0.,0.,z),(0.,0.,z1),r,n,r1)
    band(-.34,.71,5.01,4.779,0,GRANITE)
    band(.698,1.109,4.73,4.542,53,COBBLE)
    band(1.095,2.117,4.254,4.151,1,REDWOOD)
    for j in range(5):
        h=2.11+j*4.359
        r=4.116-j*.381
        band(h,h+4.361,r,r-.381,51 if j%2==0 else 59,CHALK if j%2==0 else RESCUE)
        band(h-.069,h+.086,r+.084,r+.061,0,CEMENT if j%2==0 else OXIDE)
        for a in (-1,1):
            angle=-pi/2+(j%2)*pi/2+(a+1)*pi*.5
            v=t.sub((r-.23)*cos(angle),(r-.23)*sin(angle),h+2.16,angle+pi/2)
            box0=Mesh()
            box(box0,0,GRANITE,.0,.0,.0,1.012,.394,1.679)
            box(box0,68,CHALK,.0,-.219,.0,.803,.079,1.47)
            box(box0,38,GUNMETAL,.0,-.279,.0,.649,.085,1.318)
            for k in (-1,1):
                box(box0,53,COBBLE,.0,-.134,k*.861,1.247,.498,.118)
                box(box0,68,BRUSH,.0,-.332,k*.236,.665,.033,.034)
            box(box0,68,BRUSH,.0,-.331,.0,.042,.044,1.371)
            v.put(box0,11)
    band(23.89,24.654,2.242,3.628,53,COBBLE)
    band(24.634,24.964,3.684,3.715,68,RAIL)
    band(24.956,26.355,2.249,2.086,59,RESCUE)
    band(26.346,26.521,2.232,2.255,68,GUNMETAL)
    band(26.47,28.741,.759,.729,67,LEMON,20)
    for i in range(9):
        band(26.589+i*.239,26.701+i*.239,.753,1.038,66,LEMON,20)
    for side in range(20):
        a=side*pi/10;an=a+pi/10
        def pos(aa,r,z):return r*cos(aa),r*sin(aa),z
        tube(b,68,RAIL,pos(a,3.552,24.926),pos(a,3.552,26.142),.052,6)
        for z in (25.264,25.681,26.117):
            tube(b,68,RAIL,pos(a,3.552,z),pos(an,3.552,z),.038,6)
        tube(b,68,RAIL,pos(a,2.189,26.486),pos(a,2.166,28.885),.046,6)
        # Thin mullions frame the lens without an opaque glass cap.
        tube(d,68,BRUSH,pos(a,2.18,27.47),pos(an,2.18,27.47),.023,5)
        d.beam(68,RAIL,pos(a,2.27,23.014),pos(a,3.533,24.711),.093,.143,(-sin(a),cos(a),.0))
    band(28.763,28.967,2.496,2.497,68,RAIL)
    band(28.937,30.61,2.526,.291,9,OXIDE)
    band(30.598,30.871,.317,.318,68,BRUSH)
    band(30.83,33.362,.082,.031,68,BRUSH,9)
    band(32.327,32.626,.119,.121,66,EMERGENCY,9)
    # Weather hut and bolted steel door below the upper lantern.
    box(g,1,REDWOOD,.0,-4.169,1.974,3.875,3.36,4.072)
    box(g,53,CHALK,.0,-4.289,4.072,4.381,3.971,.264)
    box(g,68,RAIL,.0,-5.915,1.527,2.513,.27,3.147)
    for side in (-1,1):
        x=.542*side
        box(d,69,MARINE,x,-6.061,1.481,1.058,.074,2.768)
        for j in range(3):box(d,68,BLUEGRAY,x,-6.113,.566+.811*j,.913,.032,.727)
        tube(d,68,BRUSH,(.14*side,-6.165,1.12),(.14*side,-6.165,1.711),.038,8)
        for j in range(3):box(d,68,STEELWORK,1.056*side,-6.137,.41+j*1.023,.172,.067,.068)
    named(t.sub(.0,-5.929,3.565),'西 汀 灯 塔    06',3.182,.638,'#172e3a',style='plain')
    t.put(g,10,True);t.put(b,0);t.put(d,11)
    footprint(t,.0,-.574,9.571,11.477,0,1,1)
    t.scene.stats['lighthouse']+=1
    outline(t,.0,.0,6.627,6.627,30.61)
    sound(t,'Pierbell',.0,-3.891,7.214,96.,.339,10.,gap=(31.,86.),pitch=.898)

BLUEGRAY=(.092,.184,.242)

@lru_cache(maxsize=4)
def tetrapod(i):
    # Three flared feet on the sloping face and a fourth pointing out.
    g=Mesh()
    rng=np.random.default_rng(160760+i)
    for j in range(4):
        a=2.094395*j+.339
        dist=1.241+rng.uniform(-.133,.071)
        u,v,z=(dist*cos(a),dist*sin(a),-.53) if j<3 else (.033,.047,1.28)
        tube(g,0,tint(COBBLE,rng.uniform(.61,1.018)),(.0,.0,.0),(u,v,z),.596,7,.338)
    return g

@lru_cache(maxsize=12)
def wallsection(w,k,corner):
    g,b,d=Mesh(),Mesh(),Mesh()
    # A full-depth toe prevents daylight showing below low tide level.
    for x in (-.25*w,.25*w):
        box(g,0,BRINE,x,.0,-9.69,w*.501,4.656,18.706)
        box(g,53,tint(COBBLE,.861+.042*k),x,.0,-.294,w*.498,4.774,.566)
        if not corner:
            box(g,0,CEMENT,x,2.092,.412,w*.5,.736,1.067)
            tube(b,53,COBBLE,(x-.25*w,1.937,.874),(x+.25*w,1.937,.874),.223,8,.223)
        box(b,53,CEMENT,x,-2.276,.048,w*.497,.352,.173)
        if corner:continue
        for i in range(3):
            u=x+.137*w*(i-1)
            tube(d,9,OXIDE,(u,1.611,.468),(u,1.777,.468),.051,7)
    if not corner:box(b,0,BRINE,.0,2.046,.37,.036,.771,1.163)
    for j in range(7):
        box(b,69,CHALK if j%2 else RAIL,(j-3)*w/7,-2.287,.147,w/7-.061,.327,.031)
    return g,b,d

def seawall(s,start,end,z,name,exposed=True):
    x,y=start
    a,b=end
    length=hypot(a-x,b-y)
    n=round(length/5.73)
    width=round(length/n,5)
    t=s.sub(x,y,z,atan2(b-y,a-x))
    rng=np.random.default_rng(163362+int(length))
    for j in range(n):
        u=t.sub(width*(j+.5),.0)
        corner=not exposed and j==0
        place(u,wallsection(width,j%4,corner),11)
        if corner:continue
        for k in range(13 if exposed else 9):
            z0=-1.49*(k%3)-.113+rng.uniform(-.363,.433)
            u.sub(rng.uniform(-.5,.5)*width,3.012+(k%3)*1.097,z0,rng.uniform(.0,6.28)).put(tetrapod(k%4),11)
        if j%4==1:
            lamp(u.sub(.41,1.307,.0,-.5*pi))
            marine.bollards(u.sub(1.974,-1.583,.0),True)
        if exposed and j%3==2:marine.bollards(u.sub(-.139,-1.71,.0))
    # A continuous concrete topping spans all expansion joints.
    slab=Mesh()
    box(slab,0,CEMENT,length*.5,.0,-.047,length+.182,3.976,.103)
    t.put(slab,10,True)
    footprint(t,length*.5,.0,length,4.592,2,0,1)
    footprint(t,length*.5,2.541,length,1.347,0,0,1)
    measured_path(t,name,[(.91,.0,.01),(length-.94,.0,.01)],True)
    s.scene.stats['breakwater_m'if exposed else 'seawall_m']+=round(length)
    sound(t,'Quay',length*.57,2.,.0,78.,.362,15.,pitch=.918 if exposed else 1.103)

def inclined(t,run,fall,width,posts=True,iron=False):
    g,b,d=Mesh(),Mesh(),Mesh()
    half=.5*width
    # Finish at the exact deck datums. The side fascia covers the gap
    # to the diagonal girders without creating an invisible collision step.
    g.face(68 if iron else 60,BRUSH if iron else CEMENT,[(-half,.0,.0),(half,.0,.0),(half,run,fall),
           (-half,run,fall)],normal=(0.,-fall,run))
    g.beam(0,GRANITE,(.0,.0,-.315),(.0,run,fall-.315),width-.063,.562,(1.,0.,0.))
    n=ceil(run/2.13)
    for i in range(n+1):
        u=i/n;v=u*run;z=u*fall
        box(b,68,RAIL,.0,v,z,width-.087,.035,.026)
        for a in (-1,1):
            x=a*(half-.159)
            if i%3==1 and posts:
                tube(g,9,OXIDE,(x,v,z-21.13),(x,v,z-.221),.248,9,.29)
                tube(d,0,GRANITE,(x,v,z-1.33),(x,v,z-.417),.39,9)
            box(g,68,GUNMETAL,x,v,z+.497,.062,.062,1.083)
            box(d,68,BRUSH,x,v,z+.052,.162,.162,.137)
            box(d,69,EMERGENCY if i%3==0 else CHALK,x,v,z+.957,.067,.067,.063)
            if i%5==3:
                tube(b,68,GUNMETAL,(x,v,z+.122),(x,v,z+1.5),.065,6)
                tube(b,66,LEMON,(x,v,z+1.466),(x,v,z+1.68),.065,6)
    for a in (-1,1):
        x=a*(half-.159)
        for z in (.091,.534,1.031):
            tube(b,68,CHALK if z>1 else BRUSH,(x,.0,z),(x,run,z+fall),.037,7)
        g.beam(0,GRANITE,(x,.0,.012),(x,run,fall+.012),.311,.161,(1.,0.,0.))
        if iron:
            for u in np.arange(.11,run,.214):box(d,68,RAIL,a*width*.251,u,u/run*fall+.009,width*.433,.025,.019)
    place(t,(g,b,d),11)
    footprint(t,.0,.5*run,width,run,2,0,1)
    for a in (-1,1):footprint(t,half*a,.5*run,.673,run,0,0,1)

def rescueboat(t,side):
    g,b,d=marine.boat(1 if side<0 else 2)
    place(t,(g,b,d),11)
    for a in (-1,1):
        name='西汀搜救   17' if side<0 else '海巡   03'
        named(t.sub(.68,a*1.537,1.766,pi if a>0 else .0),name,2.821,.478,
              '#ae3511' if side<0 else '#16466d',material=68,style='plain')
    b=Mesh()
    box(b,68,GUNMETAL,.174,.0,4.03,.381,1.533,.091)
    for i in (-1,1):
        marine.ring(b,-3.937,i*2.376,1.466,.366,.086,EMERGENCY,True)
        box(b,68,CHALK,.174,.534*i,3.907,.134,.13,.244)
        box(b,66,SIGNAL if i<0 else EMERGENCY,.173,.416*i,4.163,.371,.661,.191)
        for j in range(4):
            x=-6.11+j*2.721
            tube(b,69,GUNMETAL,(x,i*2.423,.18),(x,i*2.423,.839),.219,9)
        tube(b,68,CHALK,(-5.871,i*1.069,1.616),(-5.871,i*1.069,2.847),.218,10)
        marine.rope(b,(i*5.219,side*2.02,1.279),(i*7.2,side*4.008,1.661),.521,.043)
    t.put(b,1)
    footprint(t,.0,.0,16.9,5.161,0,0,1)
    spot(t,-4.537,-.181,8.,15,1.023,ALL,TALK)
    t.scene.stats['lifeboats']+=1

def pier(s):
    p=s.scene
    # Remove the rocky sill below the harbour mouth. Keep the cut behind
    # the hospital road and the public ramp to the rescue station.
    h,world,x,y=window(s,(-123.,21.,2.,151.),9.)
    form,grit=coast_noise(x.shape,160644,(28.,12.,5.,2.))
    sea=pad(x,y,-62.,7.,62.,129.,11.)
    h[:]=np.minimum(h,h+(-4.372+1.251*form+.251*grit-h)*(1.-smooth(sea/18.)))
    # Retaining wall and the cobbled path from the watchtower foot.
    land=pad(x,y,-97.,-28.,1.,35.,4.4)
    h+=(s.origin[2]-.127-.043*np.maximum(0.,y)-h)*(1.-smooth(land/9.65))*smooth((-x-30.)/6.)
    aft=pad(x,y,-98.,-32.,32.,42.,1.6)
    h+=(3.559-h)*(1.-smooth(aft/5.781))
    footprint(s,-64.,20.,62.,35.,4,0,1)
    footprint(s,-32.,83.,79.,71.,0,0,1)
    promenade(s,-37.2,2.64,28.6,4.44,.097)
    t=s.sub(-46.,2.176,.097)
    down=3.889-t.origin[2]
    cut=1.-smooth((abs(x+46.)-2.933)/2.76)
    h[:]=np.minimum(h,h+(t.origin[2]+down*np.clip((y-2.176)/31.92,0.,1.)-.271-h)*cut)
    inclined(t,31.92,down,4.434,False)
    ground0=3.889-s.origin[2]
    seawall(s,(-95.,36.),(-33.,36.),ground0,'rescue_bay',False)
    seawall(s,(-95.,36.),(-95.,118.),ground0,'rescue_west')
    seawall(s,(-95.,118.),(-59.,118.),ground0,'rescue_head')
    measured_path(s,'rescue_join',[(-46.,36.,ground0+.011),(-95.,36.,ground0+.011),(-95.,118.,ground0+.011),(-59.381,118.,ground0+.011)],True)
    # Head light visible from the slip but clear of the deep-water entrance.
    q=s.sub(-56.837,118.,ground0)
    b=Mesh()
    tube(b,0,BRINE,(.0,.0,-21.224),(.0,.0,.008),3.647,16,2.941)
    footprint(q,.0,.0,3.627,4.237,0,0,1)
    for j in range(4):
        tube(b,59,CHALK if j%2 else RESCUE,(.0,.0,1.278*j),(.0,.0,1.278*(j+1)),1.341-.176*j,14,1.166-.176*j)
    tube(b,68,GUNMETAL,(.0,.0,5.078),(.0,.0,5.276),.924,15)
    tube(b,66,EMERGENCY,(.0,.0,5.23),(.0,.0,5.99),.374,12)
    q.put(b,10,True)
    landmark(s,'西汀海堤步道',-46.,34.979,ground0+.012)
    landmark(s,'灯台防波堤',-95.,78.187,ground0+.012)
    measured_path(s,'rescue_shore',[(-23.532,2.616,.101),(-46.,2.626,.074),(-46.,34.096,ground0),(-46.,36.,ground0)],True)
    # Cut back the high ground as the finger approaches the sea.
    q=s.sub(-8.842,13.631,.112)
    run=55.414;fall=1.447-q.origin[2]
    channel=1.-smooth((abs(x+8.842)-4.9)/7.31)
    z=q.origin[2]+fall*np.clip((y-13.631)/run,0,1)
    h[:]=np.minimum(h,h+(z-.327-h)*channel*smooth((y-10.1)/3.091))
    inclined(q,run,fall,6.014,True,True)
    pontoon=q.sub(.0,run,fall)
    yards.jointed(pontoon,.0,12.661,6.107,25.487,4,OAK,.012,1.337)
    g,d=Mesh(),Mesh()
    box(g,9,BRINE,.0,12.641,-.426,6.147,25.41,.792)
    rail(g,(-3.,25.276),(3.,25.276),.01,1.17,GUNMETAL)
    for a in (-1,1):
        for j in range(6):
            x=3.074*a;y=1.022+j*4.594
            tube(g,9,OXIDE,(x,y,-22.),(x,y,1.348),.214,9)
            tube(d,69,CHALK,(x,y,1.241),(x,y,1.441),.221,9)
            marine.ring(d,x,y,.149,.251,.053,GUNMETAL,flat=True)
        for j in (-1,1):marine.bollards(pontoon.sub(a*2.636,12.721+j*7.193,.021,pi*.5),True)
        rescueboat(pontoon.sub(6.637*a,12.718,-1.447,pi*.5),a)
    pontoon.put(g,10,True);pontoon.put(d,1)
    walk(pontoon,-.741,3.459,-.726,22.119,.041,6,DAILY)
    spot(pontoon,1.767,17.11,-9.,15,.047,ALL)
    sound(pontoon,'Hawser',1.66,9.213,.0,42.,.422,5.,gap=(8.,24.))
    sound(pontoon,'Quay',-3.91,19.136,.0,79.,.42,11.)
    measured_path(q,'rescue_pontoon',[(.0,-.648,.0),(.0,.0,.0),(.0,run,fall),(.0,run+23.491,fall+.039)],True)
    p.stats['rescue_ramp_cm']=int(100*run)
    # The outer port's rocks were laid down before this channel was
    # dredged. Test their centres in the station frame. They are
    # decorative instances and would evade pawn collision checks.
    count=0
    for key,records in list(p.groups.items()):
        kind,cx,cy,_=key
        if kind not in (1,3,11) or np.max(abs(s.local([cx,cy])))>184.:continue
        def keep(blob):
            row=np.frombuffer(blob,'<f4')
            if -1-row.view('<i4')[0] not in (8,9,20,22):return True
            u,v=s.local(row[[9,17]])
            return not (-66.<u<10. and 42.<v<133.)
        clean=[blob for blob in records if keep(blob)]
        count+=len(records)-len(clean)
        if clean:p.groups[key]=clean
        else:del p.groups[key]
    p.stats['rescue_dredged_rocks']=count
    p.stats['instances']-=count
    print('lifeboat channel rocks removed',count)


def station(p):
    s=parcel(p,'breakwater',True,10.823,False)
    fence(s,[(-5.73,-31.19),(-31.71,-31.19),(-31.71,-1.472)])
    fence(s,[(5.73,-31.19),(31.71,-31.19),(31.71,30.229),(.411,30.229)])
    fence(s,[(-31.71,6.316),(-31.71,29.689),(-13.447,29.689)])
    yards.lane(s.sub(.0,-13.899,.0,pi*.5),34.746,9.794,.061,True,True,GOLD,((-6.,4.4),(9.,4.272)))
    yards.jointed(s,-17.747,-12.114,25.771,22.374,60,COBBLE,.078)
    yards.parking(s.sub(-18.814,-26.16,.0,pi),7,5.517,3.08,34,.478,.067)
    yards.jointed(s,16.991,-22.72,24.118,13.732,60,CEMENT,.072)
    yards.jointed(s,-13.149,5.883,35.991,13.973,60,COBBLE,.094)
    yards.jointed(s,16.881,6.147,24.798,13.256,60,CEMENT,.091)
    yards.jointed(s,-8.851,12.981,6.311,2.097,60,CEMENT,.106)
    avenues(s,17.481,-29.917,20.893,3)
    for y in (-21.413,-6.93,5.176,18.941):tree(s,30.211,y,4,7.3,False)
    for x,y in ((-6.18,-27.146),(-28.19,-14.),(-14.711,7.274),(5.81,-15.425),(28.713,3.41)):
        lamp(s.sub(x,y,.091))
    t=s.sub(16.346,-13.286,.141)
    gardenbuilding(t,'西汀海上救援站','SEARCH AND RESCUE   /   WATCH  06',20.,12.147,3,RESCUE,'#95260d',False,True,53,4.84)
    refuge.wallmap(t.sub(.0,11.706,2.421))
    for a in (-1,1):
        lockers(t.sub(a*9.271,3.427,.0,-a*pi*.5),7,a+2)
        cabinets(t.sub(a*9.172,9.081,.0,-a*pi*.5),4,1)
        for j in range(2):
            u=t.sub(a*(2.516+j*3.156),6.137,.0,pi)
            billets.desk(u,2)
            spot(u,.0,.959,-90.,15 if j else 9+a//2,.0,ALL,SEATED)
            footprint(u,.0,.21,2.376,1.479,0)
        seats(t.sub(a*5.833,1.533,.0,pi),4,1,2,DAILY)
        marine.bollards(s.sub(16.346+a*3.43,-16.357,.11))
    sound(t,'Relay',.0,6.071,2.022,24.,.413,3.,gap=(15.,34.))
    sound(t,'Duct',-4.12,8.571,3.827,15.,.178)
    landmark(s,'西汀海上救援站',16.349,-16.98)
    t=s.sub(15.216,12.106,.152)
    shed(t,'快艇抢修库','RESCUE EQUIPMENT   /   24 H',22.817,15.669,6.744,MARINE,'#16364a',9.88)
    for a in (-1,1):
        for j in range(3):
            u=t.sub(8.961*a,3.018+j*4.746,.0,-a*pi*.5)
            if j>0:freight.pallet(u,(j+a)%4)
            else:cabinets(u,3,2)
        lockers(t.sub(6.986*a,14.982),8,2 if a>0 else 3)
        # Red and yellow buoyancy collars and a row of paired dive tanks.
        u=t.sub(5.771*a,8.463,.0,-a*.5*pi)
        b=Mesh()
        for j in range(5):
            x=(j-2)*.384
            tube(b,69,CHALK if j%2 else CIDER,(x,.0,.0),(x,.0,1.043),.161,10)
            tube(b,68,BRUSH,(x,.0,1.),(x,.0,1.15),.149,9,.058)
            tube(b,68,GUNMETAL,(x-.079,.0,1.16),(x+.152,.0,1.16),.051,7)
            for z in (.279,.864):tube(b,69,RAIL,(x,.0,z),(x,.0,z+.053),.167,10)
        for j in range(3):
            x=(j-1)*.891
            tube(b,68,RIVET,(x,.241,.0),(x,.241,2.471),.04,6)
            marine.ring(b,x,.124,1.997,.349,.082,EMERGENCY,True)
        u.put(b,10,True)
        footprint(u,.0,.0,2.71,.732,0)
    logistics.generator(s.sub(-20.431,-13.941,.094),1)
    for j in range(3):
        fishing.crate(s.sub(-25.+1.199*j,-7.781,.083,.114*j),j)
    for i in range(2):
        park(s,-13.47-3.432*i,-8.694,87.,10+i,.092)
    lighthouse(s.sub(-20.,12.,.097))
    landmark(s,'西汀灯塔',-20.,4.279,.129)
    for j in range(3):
        tree(s,-28.854,10.741+j*7.08,j,6.1,False)
    spot(s,-23.448,4.083,-51.,6,.131,ALL)
    walk(s,-13.167,-4.776,-27.121,-4.771,.103,15)
    walk(s,14.189,-19.924,25.891,-19.943,.097,9)
    walk(t,-3.942,12.274,-3.942,1.446,.037,6)
    spot(t,5.943,6.347,115.,15,.029,ALL,TALK)
    sound(s,'Generator',-20.292,-13.941,1.141,21.,.218)
    sound(t,'Welding',7.435,9.33,1.278,32.,.282,4.,(8,18),(17.,53.))
    pier(s)
    measured_path(s,'rescue_main',[(.0,-31.49,.071),(.0,-18.89,.081),(16.346,-18.889,.089),(16.346,-8.043,.18)])
    measured_path(s,'rescue_tower',[(.0,-18.773,.077),(.0,2.632,.102),(-20.,2.632,.102),(-20.,4.417,.099)])
    measured_path(s,'rescue_launch',[(-8.842,2.627,.096),(-8.842,13.65,.122)])
    measured_path(s,'rescue_boathouse',[(.0,2.633,.111),(15.216,2.633,.11),(15.216,23.731,.169)])
