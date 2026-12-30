"""Fittings for the street service buildings in the current precinct survey.

Keep the hinge transforms, old signs, room numbers and paid posts. Nothing
in this module changes residents' home records or patrol route offsets.
"""
from workshed import *
from fittings import padded
import sys
from pathlib import Path
import guild

WINE=(.234,.031,.038)
MOSS=(.129,.143,.109)
CHARCOAL=(.037,.044,.051)
FLOSS=(.684,.638,.54)
CLOTH=(.078,.103,.124)
BRASS=(.571,.373,.126)
IVY=(.061,.204,.125)
BLUEGREY=(.144,.258,.298)
PETROL=(.036,.13,.169)
STAIN=(.084,.087,.061)

@lru_cache(maxsize=8)
def acoustical(width,style):
    # Leave the door, the original aisle lights and the lens clear.
    g,d=Mesh(),Mesh()
    shade=(WINE,MOSS,PETROL)[style]
    box(g,78,CHARCOAL,.0,.009,3.287,width*2-.436,6.842,.043)
    for j in range(23):
        x=(j-11)*.334
        if abs(x)>width-.714:continue
        box(d,78,CLOTH,x,.009,3.25,.314,6.82,.031)
        for y in (-2.994,-1.589,-.184,1.221,2.617):
            box(d,68,CHARCOAL,x,y,3.211,.352,.034,.049)
    # 4.28 by 2.4075 m screen within the original surround. A charcoal
    # reverse stays visible when there is no local public media catalogue.
    box(g,78,CHARCOAL,.0,2.95,1.875,5.459,.048,2.546)
    box(g,69,(.056,.058,.057),.0,2.917,1.875,4.317,.023,2.436)
    # Black-out curtains are set back from the hinge. Use two rows
    # of pleats so that there are no gaps from oblique viewing angles.
    box(g,78,CHARCOAL,.0,-3.372,2.893,2.768,.087,.719)
    for side in (-1,1):
        x=side*(width-.814)
        span=width-1.617
        mid=side*(1.317+span*.5)
        box(g,78,CHARCOAL,mid,-3.366,1.625,span+.044,.057,3.216)
        box(g,78,shade,side*1.163,-3.364,1.344,.349,.055,2.644)
        box(g,68,BRASS,side*1.304,-3.237,1.674,.058,.097,3.135)
        box(g,68,RAIL,mid,-3.236,3.102,span,.283,.189)
        folds=int(round(span/.151))
        for j in range(folds):
            xx=side*(1.317+span*(j+.5)/folds)
            z=.086+.021*sin(j*1.69+side*.916)
            tube(g,78,tint(shade,.69+.079*sin(j*3.742)),(xx,-3.233,z),(xx,-3.254,3.051),span*.559/folds,10,span*.509/folds)
        for xx in (2.883,3.412):
            if xx>width-.776:continue
            box(g,78,CHARCOAL,side*xx,2.923,1.815,.582,.076,2.966)
        box(g,78,CHARCOAL,side*(width-.844),.041,3.222,.285,6.493,.168)
        for j in range(7):
            y=-2.691+j*.867
            box(g,78,tint(shade,.86+.17*sin(j)),x,y,1.75,.085,.849,2.943)
            for l in range(6):
                box(d,78,tint(shade,.687+.077*sin(j)),x-.046*side,y-.357+l*.135,1.738,.041,.024,2.89)
            box(d,68,BRASS,x-.086*side,y,1.473,.029,.855,.038)
        for z in (.241,3.143):
            box(g,68,CHARCOAL,x-.046*side,.014,z,.148,5.892,.127)
        for j in range(4):
            u=2.276+.151*j
            tube(g,78,tint(shade,1.044-.071*j),(u*side,2.788,.297),(u*side,2.829,3.193),.113,10,.118)
        # Side speakers with woofer surrounds and brackets on the truss.
        xx=side*min(2.988,width-1.172)
        for y in (-1.217,2.146):
            box(g,68,CHARCOAL,xx,y,2.732,.418,.398,.681)
            box(d,68,RAIL,xx,y,3.138,.094,.087,.283)
            for z,r in ((2.593,.131),(2.894,.073)):
                tube(d,68,BRUSH,(xx,y-.189,z),(xx,y-.217,z),r,11)
                tube(d,78,CHARCOAL,(xx,y-.21,z),(xx,y-.241,z),r*.872,11,r*.804)
        for j in range(3):
            y=.394-j*1.198
            # Armrest trim and narrow aisle runners.
            for t in range(3):
                sx=side*(1.296+t*.924)
                box(d,69,BRASS,sx,y-.169,1.072,.136,.027,.062)
                for a in range(j+1):
                    box(d,68,CHARCOAL,sx+.024*(a-j*.5),y-.183,1.072,.007,.006,.042)
                for a in (-1,1):
                    tube(d,68,BRASS,(sx+.387*a,y+.413,.706),(sx+.387*a,y+.413,.736),.061,8)
                    tube(d,69,CHARCOAL,(sx+.387*a,y+.413,.731),(sx+.387*a,y+.413,.739),.046,8)
            box(d,66,(.389,.212,.083),side*.844,y,.138,.048,.157,.029)
    # Projection head, heat sinks and a recessed glass lens.
    box(g,68,RAIL,.0,-2.646,3.216,.237,.24,.214)
    box(g,68,CHARCOAL,.0,-2.649,2.911,.763,.776,.357)
    tube(g,68,BRUSH,(.0,-2.346,2.917),(.0,-2.091,2.917),.121,11)
    tube(d,66,(.36,.412,.419),(.0,-2.089,2.916),(.0,-2.069,2.916),.096,11)
    for j in range(11):
        for a in (-1,1):
            box(d,68,RIVET,.391*a,-2.983+.064*j,2.907,.024,.019,.221)
    return g,d

@lru_cache(maxsize=3)
def covers(style):
    # Close-fitting removable covers, following each seam and the slanted
    # back of the fixed seats in IslandBorough/counters.py.
    g=Mesh()
    yarn=(WINE,(.255,.046,.033),(.092,.155,.149))[style]
    padded(g,tint(yarn,.922),(0.,0.,.437),(.761,.602,.231),.021)
    padded(g,yarn,(0.,-.298,.798),(.795,.211,.953),tilt=.166)
    for a in (-1,1):
        padded(g,CHARCOAL,(a*.389,.01,.695),(.128,.534,.096))
    padded(g,tint(yarn,1.16),(0.,-.29,1.085),(.546,.122,.24),tilt=.166)
    g.parts[78]=g.parts.pop(23)
    return g

def auditorium(s,plot,w,k):
    g,d=acoustical(w,k%3)
    s.put(g,11);s.put(d,1)
    named(s.sub(.0,2.889,.358),'海岛纪实   /   社区影院',3.481,.264,'#232525',style='plain',material=68,kind=1)
    named(s.sub(.0,-3.922,2.492),'放映中     12:00   –   22:00',2.642,.264,'#47252b',style='plain',material=68,kind=1)
    # No private file is eligible. Runtime fits the decoded image into
    # this frame using the same programme whitelist as the outdoor boards.
    screen=s.sub(.0,2.891,1.875)
    p=s.scene
    p.displays.append((15,*screen.origin*100.,degrees(s.angle)+90.,428.))
    for j in range(3):
        y=.68-j*1.198
        for side in (-1,1):
            for col in range(3):
                x=side*(1.296+col*.924)
                s.sub(x,y).put(covers(k%3),1)
                # The mapping is a permutation on all 18 seats. Stagger
                # admission and departure without cloning the same face.
                seat=j*6+col+(3 if side>0 else 0)
                ticket=(k*11+seat*7)%18
                if ticket>=8 or (col==2 and not plot.urban):continue
                low,high=((12,18),(12,21),(12,17),(14,20),(14,22),(15,21),(18,22),(17,22))[ticket]
                spot(s,x,y+.146,90.-side*(8.+4.*col),
                     (4,19,16,18,3,20,17,-2)[ticket],.116,(low,high),SEATED)
                p.stats['cinema_audience']+=1
    sound(s,'Duct',.0,-2.196,2.821,9.7,.086,1.91,(12,22),pitch=1.227)
    measured_path(s,'press_screen'+str(plot.door)+'_in',[(.0,-5.444,-.031),(.0,-4.061,.021),
                  (.0,-2.91,.018),(.0,1.753,.017),(-1.726,1.886,.013)],True)
    p.stats['community_cinemas']+=1

@lru_cache(maxsize=3)
def lathe(k):
    """Compact service lathe on the six-drawer cabinet at the rear.
    All handwheels sit behind the clerk's existing working strip."""
    g,b=Mesh(),Mesh()
    c=[IVY,BLUEGREY,guild.CLAMP][k%3]
    box(g,68,RIVET,.0,.0,.037,2.486,.653,.09)
    box(g,69,c,-.898,.0,.361,.545,.537,.583)
    box(g,69,c,.867,.0,.182,.482,.423,.243)
    tube(g,69,c,(.632,.0,.437),(1.116,.0,.437),.149,12,.123)
    tube(g,68,ALLOY,(-.668,.0,.441),(-.445,.0,.441),.211,14)
    tube(g,68,RAIL,(-.464,.0,.441),(-.437,.0,.441),.183,14)
    tube(g,68,BRUSH,(-.37,.0,.441),(.749,.0,.441),.052,10)
    for j in range(3):
        a=j*2*pi/3.
        b.beam(68,BRUSH,(-.407,.044*cos(a),.441+.044*sin(a)),(-.407,.176*cos(a),.441+.176*sin(a)),.052,.073,(1.,.0,.0))
    for a in (-1,1):tube(b,68,BRUSH,(-.719,.137*a,.154),(1.152,.137*a,.154),.049,9)
    box(g,68,c,.196,.0,.241,.412,.451,.139)
    box(g,68,BRUSH,.166,-.162,.344,.217,.191,.063)
    tube(b,68,RIVET,(.191,-.152,.373),(.191,-.152,.509),.048,6)
    box(b,69,FELT,-.886,-.277,.493,.426,.033,.196)
    for j in range(4):
        x=-1.046+j*.107
        tube(b,69,(GLINT,CIDER,RESCUE,IVY)[j],(x,-.28,.492),(x,-.315,.492),.031,8)
    for x,z in ((-.889,.221),(.317,.264),(1.011,.138)):
        tube(b,68,BRUSH,(x,-.13,z),(x,-.373,z),.027,7)
        tube(b,68,ALLOY,(x,-.369,z),(x,-.392,z),.073,11)
        tube(b,68,CHARCOAL,(x,-.391,z),(x,-.413,z),.057,9)
        tube(b,68,RAIL,(x+.032,-.405,z+.031),(x+.032,-.483,z+.031),.013,5)
    return g,b


def works(s,plot,w,k):
    # A separate low metal bed sits in front of the drawer cabinet.
    # The middle aisle and the old transverse attendant route stay open.
    c=(IVY,BLUEGREY,guild.CLAMP)[k%3]
    u=s.sub(-1.969,.811)
    g,b=Mesh(),Mesh()
    box(g,68,RIVET,.0,.0,.844,2.598,.684,.076)
    for a in (-1,1):
        x=a*.941
        cap(g,68,RAIL,x,.0,.0,.612,.66,.079)
        cap(g,69,c,x,.0,.072,.592,.645,.768)
        for j in range(4):
            z=.182+j*.173
            box(b,69,tint(c,1.26),x,-.336,z,.547,.037,.157)
            box(b,68,ALLOY,x,-.373,z+.037,.274,.058,.021)
    u.put(g,10,True);u.put(b,1)
    place(u.sub(.0,.0,.879),lathe(k))
    footprint(u,.0,.0,2.591,.755,0)
    # Supply trays and machine pointers on the original 1.52 m cabinet.
    g,b=Mesh(),Mesh()
    for n in range(6):
        x=(n-2.5)*.464
        box(g,69,(BLUEGREY,FELT,OXIDE)[n%3],x,2.896,1.621,.441,.522,.193)
        box(b,69,FLOSS,x,2.626,1.633,.225,.021,.062)
        for j in range(3):
            d=.076+j*.026
            tube(b,68,BRUSH,(x-.124+j*.121,2.831,1.684),(x-.124+j*.121,2.831,1.823+d),.048,8)
    for j in range(3):
        x=-1.052+j*1.051
        box(g,68,BLUEGREY,x,3.238,2.478,1.006,.222,.763)
        for q in range(6):
            b0=x+(q-2.5)*.16
            box(b,68,RAIL,b0,3.112,2.47,.124,.032,.569)
            box(b,69,FLOSS,b0,3.083,2.703,.084,.027,.05)
            for y in (2.32,2.496):
                tube(b,68,ALLOY,(b0,3.1,y),(b0,3.022,y),.04,9)
                tube(b,68,BRUSH,(b0,3.025,y),(b0,3.014,y),.048,8)
                tube(b,68,FELT,(b0,3.012,y),(b0,3.003,y),.022,8)
    for a in (-1,1):
        x=a*(w-.37)
        for j in range(3):
            box(b,68,RAIL,x,-.024,2.166+j*.129,.054,6.649,.068)
            tube(b,68,BRUSH,(x-.021*a,-3.,2.188+j*.129),(x-.021*a,3.,2.188+j*.129),.034,6)
        for j in range(5):
            y=-2.888+j*1.318
            box(b,68,RIVET,x,y,2.323,.124,.061,.398)
        # Inspection lamps above the two original work benches.
        box(g,68,FELT,x-.738*a,-.744,2.688,.287,2.725,.082)
        box(g,67,FLOSS,x-.738*a,-.744,2.637,.223,2.614,.026)
        for j in (-1,1):
            tube(b,68,RIVET,(x-.738*a,-.744+j,2.693),(x-.738*a,-.744+j,3.362),.015,6)
        # Wall-mounted hose reel.
        for off in (.0,.17):
            tube(b,69,RESCUE,(x-off*a,.729,1.779),(x-(off+.021)*a,.729,1.779),.287,12)
        for j in range(6):
            tube(b,69,RAIL,(x-(.021+j*.023)*a,.729,1.779),(x-(.045+j*.023)*a,.729,1.779),.241,12)
        for j in range(10):
            def line(t):return x-.091*a,.987+.196*sin(t*.432),1.761-.86*t*.1
            tube(b,69,RAIL,line(j),line(j+1),.018,6)
    s.put(g,11);s.put(b,1)
    named(s.sub(.0,3.301,3.044),'轴承   /   齿轮   /   密封件',3.157,.341,'#173a49',style='plain',material=68)
    named(s.sub(-2.944,-3.988,2.239),'车削   ·   维修',1.533,.296,'#184151',material=68,style='plain')
    spot(s,-1.868,-.071,91.,5+k%2,.014,(8,17))
    sound(s,'Workshop',-1.711,.649,1.252,17.2,.397,2.18,(8,18),pitch=.954+.024*(k%4))
    measured_path(s,'mend_door'+str(plot.door)+'_in',[(.0,-5.182,-.04),(.0,-3.094,.034),(.0,-.612,.042),
                    (.0,1.815,.036),(1.987,1.827,.034)],True)
    s.scene.stats['precinct_mechanics']+=1

def lining(s,kind,w,k):
    # Washable ceilings and dados in the public shop strip. The existing
    # glass, shutters, tables, notices and serving hatch retain their depth.
    g=Mesh();b=Mesh()
    tint0=(BLUEGREY,MOSS,IVY,OXIDE,MARINE)[k%5]
    tone=(.624,.644,.613) if kind in ('station','post') else (.687,.645,.574)
    box(g,69,tone,.0,.014,3.317,2*w-.423,6.879,.027)
    for j in range(-5,6):
        x=.764*j
        if abs(x)>w-.314:continue
        box(b,68,RIVET,x,.0,3.298,.009,6.763,.01)
    for j in range(-4,5):
        y=.754*j
        box(b,68,RIVET,.0,y,3.298,2*w-.457,.009,.009)
    for x,y in [(-1.133,1.865),(1.879,-1.121)]:
        box(b,68,BRUSH,x,y,3.292,.567,.56,.018)
        for n in range(13):box(b,68,RIVET,x,y-.231+.039*n,3.276,.451,.012,.014)
    for side in (-1,1):
        x=side*(w-.239)
        box(g,69,tone,x,.0,2.192,.031,6.758,2.222)
        box(g,69,tint(tint0,1.237),x,.0,.635,.035,6.749,1.069)
        box(g,68,tint0,x-.028*side,.0,1.122,.065,6.746,.078)
        box(g,68,RAIL,x-.029*side,.0,.109,.071,6.764,.194)
        for j in range(6):
            box(b,68,RIVET,x-.024*side,-2.792+j*1.114,.618,.007,.011,.994)
    box(g,69,tone,.0,3.373,1.912,2*w-.43,.034,2.829)
    box(g,68,tint0,.0,3.342,3.124,2*w-.447,.056,.184)
    s.put(g,11);s.put(b,1)
    s.scene.stats['renovated_public_interiors']+=1

def equip(p):
    sys.path.append(str(Path(__file__).resolve().parents[1]/'IslandBorough'))
    from plots import Blocks
    blocks=Blocks(p.data/'Lanwan/PoliceRoads.bin')
    for k,plot in enumerate(blocks.plots):
        s=Local(p,plot.p,plot.angle)
        w=4.85 if plot.urban else 4.15
        if plot.kind=='cinema':auditorium(s,plot,w,k)
        if plot.kind=='garage':works(s,plot,w,k)
        if plot.kind in ('station','post','shop','kitchen','net','arcade','bar'):lining(s,plot.kind,w,k)
    train=p.sites[3][1]
    dock=train.sub(101.032,21.239,.062,-pi*.5)
    landmark(dock,'涧口站台零担仓库',-12.205,-2.525,.031)
    # Searchable pedestrian access on the original (eastbound) G2 kerb.
    k=int(np.argmin(abs(p.bay[:,-1]-58.)))
    x,y,z,dx,dy,lane,roll,_=p.bay[k]
    t=Local(p,(x,y,z),atan2(dy,dx))
    landmark(t,'G2 环岛公路 · 南浦北岸',.0,lane+1.12,.16+roll*(lane+1.12))
    print('precinct sites',p.stats['community_cinemas'],p.stats['precinct_mechanics'],p.stats['renovated_public_interiors'])
