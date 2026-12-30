"""Five connected regional coaches. Preserves the old station's boarding
points at 22 m intervals and the original rails and sleepers below them."""
from functools import lru_cache
from interchange import *
from porttown import trace
import yards,wirework

FOREST=(.032,.198,.16)
DARK=(.047,.084,.089)
PEWTER=(.4,.454,.441)
BEIGE=(.724,.688,.558)
SILVER=(.614,.648,.621)
VELVET=(.097,.17,.234)
PLUSH=(.33,.097,.053)
GRAPHITE=(.098,.118,.122)
FROST=(.117,.191,.217)
TOOL=(.071,.119,.134)

@lru_cache(maxsize=3)
def seat(style):
    g,d=Mesh(),Mesh()
    colour=(VELVET,PLUSH,FOREST)[style]
    # One two-person bench faces -Y, the aisle falls between units.
    box(g,68,DARK,0.,.0,.234,.269,.267,.414)
    box(g,68,GRAPHITE,0.,.0,.107,.727,.409,.082)
    for a in (-1,1):
        x=.218*a
        for z0 in (.325,.411):
            box(g,51,colour,x,.0,z0,.419,.522,.096)
        g.beam(51,colour,(x,.207,.388),(x,.319,1.042),.411,.157,(1.,0.,0.))
        g.beam(51,tint(colour,1.278),(x,.279,.947),(x,.291,1.143),.389,.136,(1.,0.,0.))
        box(d,51,LINEN,x,.295,1.124,.304,.169,.103)
        d.beam(69,PEWTER,(x,.327,.576),(x,.385,.857),.308,.024,(1.,0.,0.))
        box(d,69,DARK,x,.395,.841,.11,.033,.024)
        box(d,68,PEWTER,a*.424,.067,.576,.043,.423,.052)
    box(d,68,GRAPHITE,.0,.039,.564,.039,.418,.046)
    return g,d

@lru_cache(maxsize=1)
def bogie():
    g,b=Mesh(),Mesh()
    box(g,68,DARK,0.,.0,-.293,1.774,3.514,.244)
    for a in (-1,1):
        x=.766*a
        box(g,68,GRAPHITE,1.007*a,.0,-.302,.159,3.85,.287)
        tube(g,68,IRON,(.0,1.248*a,-.349),(.0,-1.248*a,-.349),.092,9)
        for y in (-1.207,1.207):
            tube(g,68,IRON,(x-.117*a,y,-.341),(x+.107*a,y,-.341),.343,16)
            tube(g,68,BRUSH,(x+.101*a,y,-.341),(x+.119*a,y,-.341),.266,16)
            tube(b,68,PEWTER,(x+.225*a,y,-.341),(x+.327*a,y,-.341),.135,8)
            for i in range(6):
                z=-.288+.041*i
                tube(b,68,IRON,(1.019*a,y*.6,z),(1.019*a,y*.6,z+.032),.124,8)
    return g,b

@lru_cache(maxsize=1)
def coach():
    g,b,d=Mesh(),Mesh(),Mesh()
    cap(g,68,DARK,0.,.0,-.271,3.157,21.272,.239)
    cap(g,51,(.252,.231,.185),0.,.0,-.041,3.079,21.264,.093)
    # Central vestibule and safe boarding step. Train right remains shut.
    cap(g,68,PEWTER,-1.699,.0,-.061,.44,2.143,.097)
    box(b,69,AMBER,-1.852,.0,.048,.121,2.109,.027)
    g.box(69,LINEN,(1.524,0.,1.362),(.121,2.007,2.617))
    for a in (-1,1):
        box(g,68,FROST,1.462,a*.459,1.604,.041,.621,.793)
        box(g,69,FOREST,1.591,.462*a,.471,.041,.924,.725)
        box(g,68,GRAPHITE,1.592,.463*a,1.603,.037,.791,1.118)
        box(g,68,FROST,1.615,.463*a,1.624,.023,.673,.991)
        box(b,68,IRON,1.607,.952*a,1.21,.079,.068,2.312)
        y=10.529*a
        for j in (-1,1):
            box(g,68,PEWTER,1.052*j,y,1.443,.967,.148,2.784)
            box(g,69,BEIGE,1.053*j,y-a*.084,1.433,.911,.092,2.69)
            box(g,68,GRAPHITE,1.497*j,1.039*a,1.331,.137,.164,2.634)
            box(b,69,AMBER,1.418*j,.993*a,1.138,.02,.079,1.924)
            tube(b,68,BRUSH,(1.28*j,.875*a,.731),(1.28*j,.875*a,1.925),.031,8)
            for z in (.731,1.925):
                tube(b,68,BRUSH,(1.28*j,.875*a,z),(j*1.473,1.026*a,z),.026,7)
        box(g,68,PEWTER,0.,y,2.582,1.53,.162,.443)
        box(b,67,GLINT,.0,y-a*.123,2.423,.411,.062,.089)
        box(g,68,PEWTER,0.,8.747*a,2.979,2.367,2.943,.332)
        for j in range(-5,6):
            box(b,68,DARK,j*.18,8.734*a,3.149,.081,2.523,.037)
    for a in (-1,1):
        x=a*1.527
        box(g,69,FOREST,x,0.,2.517,.132,21.171,.481)
        # Two-piece fluted body sides and ribbon glazing.
        for side in (-1,1):
            y0=5.788*side
            box(g,69,BEIGE,x,y0,.529,.116,9.652,.984)
            box(g,69,FOREST,x+a*.051,y0,.491,.059,9.681,.778)
            box(g,69,AMBER,x+a*.079,y0,.899,.035,9.677,.068)
            box(g,68,IRON,x,y0,2.193,.149,9.667,.221)
            box(g,68,IRON,x,y0,1.058,.145,9.676,.155)
            box(g,70,GLASS,x,y0,1.609,.044,9.616,1.103)
            box(b,4,WOOD,x-a*.154,y0,1.013,.198,9.594,.082)
            for j in range(5):box(b,68,PEWTER,x+a*.092,y0,.181+j*.046,.021,9.56,.019)
            for j in range(6):
                u=side*(1.132+j*1.838)
                box(g,68,DARK,x,u,1.589,.157,.216,1.175)
                box(b,69,BEIGE,x-.088*a,u,1.601,.069,.167,1.098)
            for j in range(5):
                q=side*(1.149+j*1.838)
                for k in range(3):
                    box(d,51,(.487,.343,.206),1.392*a,q+.212*side+.049*k,1.623,.097,.048,.944)
            # Continuous parcel shelves with separate luggage and rails.
            box(g,68,PEWTER,a*1.169,y0,2.119,.568,9.444,.059)
            tube(b,68,BRUSH,(a*.878,side*1.221,2.247),(a*.878,side*10.413,2.247),.032,7)
            for i in range(6):
                u=side*(1.31+i*1.789)
                tube(b,68,BRUSH,(a*.893,u,2.133),(a*.893,u,2.671),.027,6)
                if (i+side-a)%4==0:continue
                box(b,69,(TEAL,PLUM,NAVAL,WOOD)[(i+a+side)%4],a*1.188,u+.363*side,2.298,.456,.691,.291)
                box(d,68,BLACK,a*.951,u+.368*side,2.27,.037,.238,.071)
            box(g,68,GRAPHITE,0.,side*3.893,-.369,2.349,3.519,.319)
        if a==1:box(g,68,PEWTER,0.,.0,2.851,2.728,21.333,.177)
        box(g,69,BEIGE,a*.609,.0,2.716,1.629,21.26,.101)
        g.beam(68,SILVER,(a*1.573,0.,2.592),(a*1.29,0.,2.899),21.296,.16)
        box(g,68,DARK,a*.601,.0,2.634,.206,20.69,.101)
        for j in range(10):
            box(b,67,GLINT,a*.608,(j-4.5)*2.037,2.571,.142,1.866,.041)
    return g,b,d

@lru_cache(maxsize=1)
def driving_end():
    g,b=Mesh(),Mesh()
    # Gentle tumblehome and raked glazing at the two outside cab ends.
    from aeroplanes import shell
    shell(g,69,FOREST,[(-3.439,0.,.822,.224,.178),(-3.232,0.,.849,1.087,.501),
        (-2.874,0.,.912,1.331,.796),(-1.681,0.,1.278,1.492,1.361),
        (-.743,0.,1.38,1.562,1.479),(.04,0.,1.375,1.576,1.516)],24)
    box(g,68,PEWTER,0.,-1.31,.191,2.351,2.611,.289)
    for a in (-1,1):
        for k in range(3):
            x0=a*(.032+.391*k);x1=x0+.388*a
            def window(x):return [(x,-3.161+x*x*.328,1.432),(x*.886,-1.771+x*x*.298,2.708-.238*x*x)]
            l,r=window(x0);q,t=window(x1)
            g.face(68,FROST,[l,r,t,q],normal=(x0*.21,-1,1.08))
            if k==0 or k==2:tube(b,68,DARK,l,q,.037,7)
            tube(b,68,DARK,r,t,.037,7)
            tube(b,68,BEIGE,q,t,.049,7)
            tube(b,69,SILVER,l,r,.047,7)
        tube(b,68,IRON,(a*.832,-3.163,1.447),(a*.269,-2.761,1.792),.02,6)
        for x in (.619,.928):
            tube(g,68,BLACK,(a*x,-3.13,.89),(a*x,-3.391,.89),.156,10)
            tube(b,66,GLINT,(a*x,-3.384,.89),(a*x,-3.408,.89),.116,10)
    box(g,68,DARK,0.,-3.263,.234,1.439,.277,.342)
    box(g,68,IRON,0.,-3.586,.22,.511,.493,.279)
    return g,b

def sleeper(s,i):
    g,b,d=coach()
    s.put(g,10,True);s.put(b,11);s.put(d,3)
    footprint(s,0.,0.,3.072,21.148,0,1,1)
    footprint(s,-.967,.0,2.78,1.891,2,1,1)
    footprint(s,.0,.0,1.181,20.396,2,1,1)
    for a in (-1,1):
        g,b=bogie()
        t=s.sub(.0,7.102*a)
        t.put(g,11);t.put(b,1)
    # There is one continuous through aisle. End coaches have a closed
    # driver's cabin. Intermediate ends are joined by a bellows below.
    for sign in (-1,1):
        if (i==0 and sign<0)or(i==4 and sign>0):
            g,b=driving_end()
            t=s.sub(0,10.612*sign,.0,0. if sign<0 else pi)
            t.put(g,10,True);t.put(b,11)
            g=Mesh()
            cap(g,69,BEIGE,.0,.123,.01,1.276,.166,2.542)
            box(g,68,DARK,.0,.207,1.583,.54,.058,.776)
            box(g,68,BRUSH,.376,.236,.978,.163,.068,.047)
            t.put(g,10,True)
            named(t.sub(0.,.217,2.109,pi),'司 机 室',.737,.187,'#155452',style='plain',material=68)
        elif sign>0:
            g,b=Mesh(),Mesh()
            cap(g,68,SILVER,.0,11.,-.174,1.348,.821,.216)
            cap(g,68,GRAPHITE,.0,11.,2.352,1.348,.821,.219)
            for a in (-1,1):cap(g,68,GRAPHITE,.637*a,11.,-.126,.117,.852,2.524)
            for j in range(7):
                y=10.67+.11*j
                for a in (-1,1):
                    box(b,69,DARK,a*.726,y,1.062,.132,.054,2.759)
                box(b,69,DARK,.0,y,2.521,1.532,.061,.121)
            s.put(g,10,True);s.put(b,1)
        for side in (-1,1):
            for j in range(7):
                y=(2.147+1.196*j)*sign
                t=s.sub(1.011*side,y,.042,pi if sign<0 else 0.)
                g,d=seat((i+int(side<0))%3)
                t.put(g,10,True);t.put(d,3)
                if (i*13+side*7+j*5-sign)%6==2 and (j<4 or j==6):
                    spot(s,side*(1.21 if j%2 else .822),y-sign*.136,-90.*sign,z=.096,hours=DAILY,clip=SEATED)
                s.scene.stats['coach_seats']+=2
    t=s.sub(-1.631,1.967,2.514,-pi*.5)
    named(t,'C    /    0'+str(i+1),1.129,.419,'#17302e',style='plain',material=68,kind=11)
    named(s.sub(-1.631,-3.029,2.521,-pi*.5),'涧 口   /   JIAN KOU',3.771,.422,'#183936','#f1d984',style='plain',material=68)
    for sign in (-1,1):
        named(s.sub(.0,sign*1.209,2.363,pi if sign<0 else 0.),'0'+str(i+1)+'   车    /    COACH',1.678,.344,'#124842',style='plain',material=68)
    if i==2:spot(s,1.024,.253,193,4,.056,DAILY,TALK)
    s.scene.stats['regional_coaches']+=1

@lru_cache(maxsize=2)
def mast(side):
    g,d=Mesh(),Mesh()
    cap(g,0,STONE,.0,0.,-1.529,.931,.953,1.834)
    for x in (-.12,.12):
        for y in (-.126,.126):
            cap(g,68,PEWTER,x,y,.0,.061,.061,6.719)
    for j in range(10):
        z=.441+j*.611
        for a in (-1,1):
            d.beam(68,BRUSH,(-.111,a*.124,z),(.111,.124*a,z+.38),.031,.033)
            d.beam(68,BRUSH,(a*.117,-.12,z+.38),(a*.117,.12,z+.617),.032,.031,(1,0,0))
        box(g,68,BRUSH,0.,0.,z,.312,.345,.044)
    box(g,68,BRUSH,-1.973,0.,5.734,4.324,.166,.156)
    g.beam(68,BRUSH,(-.113,.0,6.573),(-3.56,.0,5.798),.086,.099)
    g.beam(68,BRUSH,(-.114,.0,4.637),(-1.448,.0,5.597),.08,.078)
    for j in range(6):
        z=5.263+.065*j
        tube(d,22,FOREST,(-3.375,.0,z),(-3.375,.0,z+.045),.096,7)
    tube(g,68,DARK,(-3.375,.0,5.204),(-3.375,.0,5.842),.056,6)
    box(d,68,PEWTER,-3.429,.0,5.219,.856,.097,.104)
    box(g,69,BLACK,.0,.0,.882,.338,.357,.977)
    for i in range(3):box(d,69,AMBER,0.,0.,.513+.327*i,.353,.366,.153)
    return g,d

def rails(s):
    # Reuse the actual rail heads and ballast. Beyond the platform the
    # old line was a single sheer block of concrete down to the sea.
    # Open up the spans, retain the top rail datum and tie each pier
    # into the lower edge of the new bridge girder.
    p=s.scene
    for j,y in enumerate(range(-66,398,22)):
        q=s.sub(60.,y)
        # Keep the switch at the north end clear for the parallel goods road.
        t=q.sub(-3.376,0.,0.,pi) if y in (66,88) else q.sub(3.376,0.)
        g,b=mast(j%2)
        t.put(g,10,True);t.put(b,1)
        if j>=21:continue
        g,b=Mesh(),Mesh()
        tube(g,68,GRAPHITE,(0.,.0,5.196),(0.,22.,5.196),.024,5)
        for i in range(4):
            h=lambda k:5.897-.298*sin(k*pi/4.)
            tube(g,68,GRAPHITE,(0.,5.5*i,h(i)),(.0,5.5*(i+1),h(i+1)),.029,5)
            tube(b,68,GRAPHITE,(0.,5.5*i,5.198),(0.,5.5*i,h(i)),.02,5)
        q.put(g,11);q.put(b,1)
    for y,a in ((-70.1,pi),(402.1,.0)):
        t=s.sub(60.,y,.0,a)
        g,b=Mesh(),Mesh()
        for x in (-.719,.719):
            g.beam(68,DARK,(x,1.221,-.761),(x,.0,.631),.169,.131,(1,0,0))
            box(g,68,IRON,x,.0,-.034,.123,.172,1.332)
        box(g,69,SIGNAL_RED,0.,0.,.518,2.947,.268,.337)
        for j in (-2,0,2):box(b,69,MILK,.512*j,-.149,.513,.301,.026,.317)
        t.put(g,10,True);t.put(b,1)
    for i in range(5):
        sleeper(s.sub(60.,17.5+(i-2)*22.,.0),i)
        trace(s,'jk_board%d'%i,[(53.11,17.5+(i-2)*22.,.051),(60.,17.5+(i-2)*22.,.057)])
    trace(s,'jk_aisle',[(60.,-35.638,.061),(60.,70.424,.061)])
    p.destination('涧口站 · 1 站台',s,52.,17.446,.072)

SIGNAL_RED=(.637,.067,.024)

@lru_cache(maxsize=1)
def viaduct():
    g,b,d=Mesh(),Mesh(),Mesh()
    # One 30m bay. The rails, ties and ballast remain part of the survey.
    cap(g,0,STONE,0,.0,-1.34,5.228,30.,.443)
    for side in (-1,1):
        x=side*2.087
        box(g,68,TOOL,x,.0,-1.944,.186,30.,1.478)
        for z in (-1.344,-2.586):box(g,68,FOREST,x,.0,z,.468,30.,.149)
        cap(g,0,PEWTER,side*2.878,.0,-1.211,1.071,30.,.319)
        for z,w in ((-.249,.053),(.184,.078)):
            box(g,68,DARK,side*3.383,0.,z,.061,30.,w)
        for j in range(13):
            y=(j-6)*2.5
            cap(b,68,DARK,side*3.382,y,-.999,.062,.062,1.221)
            box(g,68,TOOL,x,y,-1.934,.366,.11,1.323)
            if j==12:continue
            b.beam(68,GRAPHITE,(x-side*.051,y,-1.461),(x-side*.051,y+2.5,-2.556),.167,.147,(1,0,0))
            box(b,68,BRUSH,side*2.773,y,-1.264,1.343,.117,.101)
            b.beam(68,DARK,(side*3.289,y,-1.251),(x,y,-2.389),.161,.121)
            for z in (-1.681,-1.944,-2.2):
                tube(d,68,BRUSH,(x+.116*side,y,z),(x+.198*side,y,z),.036,7)
    for j in range(6):
        y=j*5.-12.5
        box(b,68,DARK,0.,y,-1.982,4.138,.108,.779)
    return g,b,d

def spans(s):
    p=s.scene
    # Only the deep side faces of the ballast block over water are
    # retired. The upper surface and both approach abutments are retained.
    _,v,f=p.legacy[0]
    xy=s.local(v[:,:2]*.01)
    z=v[:,2]*.01-s.origin[2]
    x,y=xy.T
    zone=(x>=57.994)&(x<=62.006)&(y>=107.493)&(y<=407.507)&(z<-.871)
    take=zone[f].all(1)&(z[f].min(1)<-10.)
    count=int(take.sum())
    assert 40<=count<=100,count
    p.stats['track_wall_removed']=count
    if 0 in p.removals:take|=np.unpackbits(np.frombuffer(p.removals[0],dtype='u1'),bitorder='little')[:len(f)].astype(bool)
    p.removals[0]=np.packbits(take,bitorder='little').tobytes()
    for i in range(10):
        q=s.sub(60.,122.5+i*30.)
        g,b,d=viaduct()
        q.put(g,10,True);q.put(b,11);q.put(d,1)
        footprint(q,0.,.0,6.843,30.012,0,None,1)
    from sealink import foundation
    for i in range(11):
        t=s.sub(60.,107.5+i*30.,0.,pi*.5)
        foundation(t,4.07,-2.613)
    # The ground beneath the north buffer stop is graded with the airport.
    # A small workshop and a platform shelter serve the inspection siding.
    yards.jointed(s,51.476,389.277,12.842,38.116,60,STONE,.046,4.217)
    wirework.fence(s,45.19,370.23,45.19,407.644,False,True)
    for j in range(2):
        t=s.sub(51.391,382.917+j*16.272,.047)
        g=Mesh()
        cap(g,55,(.348,.361,.301),0.,0.,.0,8.942,10.673,3.859)
        cap(g,55,DARK,.0,.0,3.842,9.617,11.374,.309)
        for y in (-2.394,2.132):
            cap(g,68,BRUSH,4.509,y,.0,.14,3.841,3.298)
            for k in range(8):box(g,68,TOOL,4.583,y,.269+.382*k,.071,3.474,.046)
        t.put(g,10,True)
        footprint(t,0.,0.,8.943,10.673,0,1,1)
    s.scene.stats['rail_viaduct_m']+=300

def track(p):
    import causeways
    s=retire(p,3)
    causeways.railhead(p)
    spans(s)
    rails(s)
