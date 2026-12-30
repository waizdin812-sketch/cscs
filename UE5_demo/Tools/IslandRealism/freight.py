"""Dock and apron freight. Box doors face -Y. Vehicle fronts face -Y."""
from functools import lru_cache
from interchange import *
from fleet import mould,tyre
from wirework import MOSS,OLIVE,SIGNAL
from region import transform

METAL=(.287,.277,.254)
BLACKRUBBER=(.029,.027,.022)
BLUEGREY=(.184,.241,.258)
FADE=(.639,.581,.452)
FLEETRED=(.577,.045,.019)
FREIGHT=[((.509,.122,.055),'岚 湾   ·   BAY  CARGO','#842e1a'),
         ((.038,.194,.227),'O C E A N   P A C I F I C','#12525e'),
         ((.452,.223,.041),'远 港   ·   L O G I S T I C S','#a85513'),
         ((.131,.239,.161),'S T R A I T   L I N E','#244f38'),
         ((.068,.112,.23),'东海航运   /   EAST SEA','#122660'),
         (OLIVE,'后 勤 保 障    /    SUPPLY','#25311c')]
@lru_cache(maxsize=3)
def iso():
    g,m,d=Mesh(),Mesh(),Mesh()
    cap(g,55,LINEN,0.,0.,.011,2.379,5.96,2.548)
    for a in (-1,1):
        for z in (.096,2.482):
            box(m,68,METAL,1.183*a,0.,z,.112,6.012,.157)
            box(m,68,METAL,0.,2.969*a,z,2.38,.137,.157)
            for b in (-1,1):
                box(d,68,BRUSH,1.141*b,2.971*a,z,.156,.162,.175)
                box(d,68,BLACKRUBBER,1.141*b,3.054*a,z,.067,.019,.083)
        for b in (-1,1):cap(m,68,METAL,1.186*a,b*2.945,.093,.122,.171,2.399)
        # Paired cargo doors, hinge straps and twist locks.
        cap(g,55,WHITE,a*.563,-2.99,.155,1.084,.055,2.254)
        for x in (.191,.914):
            tube(m,68,BRUSH,(a*x,-3.079,.132),(a*x,-3.079,2.427),.029,6)
            for z in (.272,1.781,2.308):
                box(d,68,METAL,x*a,-3.052,z,.114,.097,.076)
            box(d,68,ALLOY,(x-.112)*a,-3.096,.785,.289,.061,.052)
        for z in (.384,.869,1.663,2.263):
            box(d,68,ALLOY,a*1.069,-3.052,z,.214,.091,.064)
        for j in range(25):
            y=(j-12)*.221
            if -1.621<y<1.721:continue
            box(g,55,WHITE,1.199*a,y,1.27,.036,.119,2.286)
    return g,m,d

def container(s,k=0,serial=0,lower=True):
    c,name,brand=FREIGHT[k]
    g,m,d=iso()
    s.put(g,10,True,tint(c,.939+.036*(serial%4)))
    s.put(m,11);s.put(d,3)
    b=Mesh()
    for a in (-1,1):
        s.scene.atlas.label(b,name,(a*1.198,.0,1.486),3.321,.613,brand,'#e5e1cd',(a,0.,0.),'plain')
        box(b,69,LINEN,a*1.199,-1.341,.764,.032,.644,.251)
        for j in range(13):
            box(b,69,IRON,a*1.218,-1.596+.039*j,.773,.016,.013 if (j*7+serial)%3 else .032,.183)
    s.put(b,1)
    if lower:footprint(s,0.,0.,2.501,6.257,0,1,1)
    s.scene.stats['freight_containers']+=1

@lru_cache(maxsize=12)
def slats(k):
    g,b=Mesh(),Mesh()
    for x in (-.516,0,.516):
        for y in (-.407,.0,.407):box(b,4,TEAK,x,y,.069,.129,.143,.117)
        box(b,4,WOOD,x,0.,.013,.145,.974,.026)
    for j in range(7):
        box(b,4,WOOD,0.,(j-3)*.139,.143,1.196,.115,.034)
    for a in (-1,1):
        if k==1:
            tube(g,68,BLUEGREY,(a*.289,0.,.154),(a*.289,.0,1.061),.281,14)
            for z in (.213,.534,.806,1.042):tube(b,68,METAL,(a*.289,.0,z-.021),(a*.289,.0,z+.021),.295,14)
            tube(b,68,BRUSH,(a*.289,.17,1.062),(a*.289,.17,1.084),.051,7)
            box(b,69,GOLD,a*.284,-.271,.694,.195,.034,.148)
    if k==0:
        cap(g,4,WOOD,.0,.0,.156,1.133,.885,.876)
        for a in (-1,1):
            for z in (.265,.926):box(b,4,TEAK,0.,a*.451,z,1.136,.054,.106)
            for x in (-.479,.479):
                box(b,4,TEAK,x,a*.456,.587,.122,.039,.67)
                box(b,68,IRON,x*.741,a*.458,.599,.036,.055,.879)
            b.beam(4,TEAK,(-.45,a*.475,.897),(.45,.475*a,.329),.08,.071)
            box(b,68,IRON,a*.349,0.,1.041,.037,.953,.017)
    elif k in (2,3):
        for j in range(k+1):
            for i in (-1,1):
                for a in (-1,1):
                    x=a*.274+.023*sin(j*2.);y=i*.231+.015*cos(j*4.)
                    z=.157+j*.342
                    cap(g,51,FADE if (i+a+2*j)%3 else CREAM,x,y,z,.537,.449,.337)
                    cap(b,4,LINEN,x,y,z+.326,.057,.461,.019)
                    box(b,69,MILK,x-.071,y+i*.228,z+.223,.189,.017,.079)
        for a in (-1,1):
            for i in (-1,1):
                cap(b,69,JADE,a*.368,i*.481,.072,.029,.019,(k+1)*.342+.097)
            box(b,69,JADE,a*.368,.0,(k+1)*.342+.172,.032,.98,.015)
    # It still has collision when carrying only a pair of drums.
    cap(g,4,WOOD,0.,0.,.132,1.19,.732,.017)
    return g,b

def pallet(s,k=0):
    g,d=slats(k)
    s.put(g,10,True);s.put(d,1)
    s.scene.stats['pallets']+=1

@lru_cache(maxsize=4)
def lift(k):
    g,b=Mesh(),Mesh()
    c=(AMBER,MOSS,CORAL)[k]
    mould(g,c,[(.17,.564,-1.141,1.17),(.343,.623,-1.124,1.26),
               (.684,.611,-1.112,1.264),(.741,.566,-1.091,1.227)],69)
    mould(g,c,[(.711,.578,.54,1.215),(1.014,.571,.571,1.179),(1.073,.504,.664,1.121)],69)
    for a in (-1,1):
        for y in (-.738,.863):tyre(g,a,.609,y,.316 if y<0 else .266)
        for y in (-.643,.609):
            cap(g,68,IRON,a*.464,y,.719,.072,.084,1.491)
        box(g,68,IRON,a*.466,-.039,2.21,.113,1.426,.086)
        box(g,68,METAL,a*.483,-1.232,1.213,.129,.134,2.38)
        cap(b,68,BRUSH,a*.399,-1.254,.186,.049,.087,1.994)
        cap(g,68,IRON,a*.38,-1.347,.055,.094,.093,.997)
        box(g,68,IRON,a*.38,-1.985,.087,.129,1.343,.063)
        box(b,69,AMBER,a*.549,.465,2.206,.154,.145,.172)
        box(b,68,ZINC,a*.522,-.41,1.547,.089,.253,.134)
    for i in range(-3,4):
        box(g,68,IRON,i*.139,-.025,2.202,.07,1.351,.059)
        box(b,68,BLACK,i*.092,1.195,.912,.063,.023,.235)
    box(g,68,IRON,0.,-1.272,1.314,.847,.07,.125)
    box(g,69,BLACK,0.,.066,.931,.547,.503,.102)
    box(g,69,BLACK,0.,.334,1.207,.547,.11,.525)
    tube(b,68,BRUSH,(0.,-.557,.573),(0.,-.445,1.271),.04,7)
    tube(b,68,BLACK,(0.,-.447,1.269),(0.,-.44,1.306),.196,10)
    tube(b,68,IRON,(.413,.84,1.05),(.413,.843,1.681),.054,7)
    return g,b

@indoor
def forklift(s,colour=0,load=2):
    g,b=lift(colour)
    s.put(g,10,True);s.put(b,1)
    if load>=0:pallet(s.sub(0.,-1.979,.101),load)
    footprint(s,.0,-.592,1.613,3.986,0)
    s.scene.stats['forklifts']+=1

def rack(s,n=3,key=0):
    # Storage rack with five separate longitudinal aisles in large sheds.
    g,b=Mesh(),Mesh()
    for j in range(n+1):
        x=(j-n*.5)*2.83
        for a in (-1,1):
            cap(g,68,BLUEGREY,x,a*.594,.0,.126,.122,4.742)
            cap(b,69,AMBER,x,a*.594,.012,.182,.17,.403)
            b.beam(68,METAL,(x,-.562,1.219),(x,.562,2.628),.044,.051,(1.,0.,0.))
    for i in range(3):
        z=i*1.518
        box(g,4,WOOD,0.,0.,z+.139,n*2.83,1.236,.103)
        for a in (-1,1):box(g,69,CIDER,0.,a*.626,.118+z,2.83*n,.077,.154)
        for j in range(n*2):
            if (i*7+key+j*5)%11==1:continue
            t=s.sub((j-n+.5)*1.415,.029*cos(j),z+.191,.047*sin(j+key))
            pallet(t,(j+key+i)%3)
    s.put(g,10,True);s.put(b,1)
    footprint(s,0,0,n*2.83,1.27,0,None,1)
    s.scene.stats['pallet_racks']+=1

@lru_cache(maxsize=4)
def carriage(k):
    # Three-axle chassis. k=0 fire & rescue, 1/2 covered logistics,
    # 3 refrigerated airport catering, or 4 an open troop carrier.
    c=(FLEETRED,MOSS,OLIVE,MILK,OLIVE)[k]
    g,b,d=Mesh(),Mesh(),Mesh()
    cap(g,68,IRON,0.,.0,.462,1.839,8.367,.497)
    for a in (-1,1):
        for y in (-2.725,1.876,3.211):
            tyre(b,a,1.077,y,.531)
            box(b,68,IRON,a*1.034,y,1.129,.411,1.277,.097)
        box(b,68,ALLOY,a*.974,-.85,.74,.437,1.523,.687)
        for r in (-.598,-1.167):box(b,68,IRON,a*1.193,r,.779,.063,.104,.707)
        for i in (0,1):box(b,68,BRUSH,a*1.173,-1.955,.531+.273*i,.261,.47,.053)
    mould(g,c,[(.691,1.108,-4.248,-1.811),(1.175,1.194,-4.231,-1.612),(1.809,1.184,-4.112,-1.618)],69,.171)
    mould(g,BLACKRUBBER,[(1.781,1.166,-4.081,-1.687),(2.834,1.139,-3.784,-1.697)],69,.152)
    mould(g,c,[(2.789,1.168,-3.853,-1.651),(2.98,1.164,-3.812,-1.665),(3.057,1.064,-3.648,-1.72)],69)
    box(g,68,IRON,0.,-4.26,.757,2.392,.239,.332)
    box(g,68,IRON,0.,4.152,.682,2.374,.269,.268)
    box(g,69,BLACKRUBBER,0.,-4.173,1.452,1.284,.163,.554)
    for j in range(6):box(b,68,BRUSH,0.,-4.269,1.227+.083*j,1.169,.051,.031)
    for a in (-1,1):
        # Two slightly canted windscreens and separate rubber gaskets.
        x=a*1.194
        p=lambda y,z:(x,y,z)
        g.face(68,BLUEGREY,[(a*.032,-4.073,1.886),(a*.995,-4.073,1.886),(a*.957,-3.817,2.724),(a*.032,-3.817,2.724)],normal=(0.,-.954,.291))
        g.face(68,BLUEGREY,[p(-3.826,1.939),p(-2.233,1.934),p(-2.229,2.674),p(-3.592,2.678)],normal=(a,0,0))
        box(b,69,c,a*1.15,-2.,2.289,.125,.456,1.026)
        box(b,69,BLACK,a*1.207,-2.239,1.599,.037,.293,.079)
        for z in (2.07,2.467):
            tube(b,68,IRON,(x,-3.695,z),(x+a*.223,-3.929,z),.027,6)
        box(b,68,IRON,a*1.444,-3.924,2.237,.095,.168,.559)
        box(d,68,BRUSH,a*1.444,-3.83,2.245,.072,.04,.496)
        box(b,68,BLACK,a*.914,-4.261,1.083,.516,.151,.261)
        box(b,69,LINEN,a*.839,-4.346,1.081,.277,.019,.18)
        box(b,69,AMBER,a*1.076,-4.347,1.08,.102,.018,.174)
        box(b,68,IRON,a*.899,4.293,.735,.476,.069,.194)
        for i in range(3):box(b,69,(SIGNAL,AMBER,LINEN)[i],a*(.761+.139*i),4.333,.735,.11,.04,.141)
        if k==0:
            for z in (1.359,1.473):
                box(b,69,LINEN,x,-2.773,z,.027,2.219,.087)
            box(b,69,AMBER,a*.704,-3.401,3.137,.553,.27,.218)
        for q in range(3):box(d,69,AMBER,x,-1.21+q*2.31,1.232,.11,.145,.098)
        tube(d,68,BLACK,(a*.879,-4.084,1.933),(a*.109,-4.066,2.017),.021,6)
    box(b,69,INDIGO,0.,-4.386,.804,.61,.024,.184)
    cap(g,68,IRON,0.,1.241,1.014,2.422,5.629,.184)
    if k==0:
        cap(g,69,c,0.,1.231,1.158,2.417,5.588,1.997)
        box(b,69,BRUSH,0,4.049,2.178,1.176,.056,1.608)
        for j in range(8):
            box(d,68,IRON,.961,4.161,.726+j*.316,.448,.073,.058)
        for a in (-1,1):
            box(b,68,BRUSH,.963+.241*a,4.169,1.887,.057,.061,2.638)
            for y in (-.528,1.231,2.978):
                box(b,68,ALLOY,a*1.214,y,2.176,.029,1.536,1.541)
                for j in range(13):
                    box(d,68,METAL,a*1.232,y,1.498+j*.114,.028,1.467,.021)
                box(b,68,BLACK,a*1.249,y,1.597,.071,.544,.083)
                box(b,69,AMBER,a*1.239,y,1.891,.034,1.517,.122)
            for x in (.49,.849):
                tube(b,68,IRON,(a*x,-1.199,3.264),(a*x,3.897,3.264),.046,6)
            for i in range(16):box(d,68,BRUSH,a*.67,-1.127+i*.323,3.264,.39,.043,.045)
        tube(b,68,BRUSH,(0.,-.884,3.104),(0.,-.884,3.414),.142,9)
        tube(b,69,FLEETRED,(0.,-.721,3.407),(0,-2.537,3.732),.097,10,.066)
    elif k==3:
        cap(g,69,MILK,0.,1.265,1.143,2.411,5.756,2.393)
        box(b,69,COAL,0.,-1.771,3.337,1.858,.419,.502)
        for i in range(7):box(d,68,BRUSH,0.,-1.996,3.167+.052*i,1.807,.026,.021)
        for a in (-1,1):
            box(b,69,TEAL,1.212*a,1.276,1.644,.037,5.712,.471)
            box(b,68,BRUSH,.562*a,4.162,2.354,1.107,.066,2.144)
            for x in (.184,.847):
                box(d,68,IRON,a*x,4.213,2.364,.053,.057,2.049)
    else:
        for j in range(5):
            for a in (-1,1):
                box(g,55,c,1.146*a,1.239,1.246+j*.151,.077,5.56,.144)
                box(g,55,c,0,1.24+2.742*a,1.246+j*.151,2.321,.077,.144)
        for j in range(7):
            y=-1.471+j*.905
            for a in (-1,1):
                box(b,68,IRON,1.205*a,y,1.56,.064,.084,.814)
                if k!=4:
                    tube(b,68,IRON,(a*1.172,y,1.925),(a*1.151,y,2.971),.031,6)
                    tube(b,68,IRON,(a*1.151,y,2.971),(0.,y,3.31),.031,6)
        if k!=4:
            for j in range(6):
                y=-1.524+.926*j
                for a in (-1,1):
                    def ring(q):
                        return [(x*a,q,z)for x,z in [(1.159,1.812),(1.197,2.625),(1.184,2.953),(1.071,3.096),(.73,3.211),(0.,3.349)]]
                    left=ring(y);right=ring(y+.926)
                    for l in range(5):
                        p=[left[l],left[l+1],right[l+1],right[l]]
                        g.face(51,tint(c,.863+.089*sin(j)),p if a<0 else p[::-1])
            for a in (-1,1):
                g.face(51,c,[(x,1.254+2.778*a,z) for x,z in [(-1.147,1.862),(1.147,1.862),(1.147,3.018),(0.,3.312),(-1.147,3.018)]],normal=(0.,a,0.))
        else:
            for a in (-1,1):box(g,4,TEAK,a*.85,1.241,1.539,.421,5.218,.114)
    return g,b,d

@indoor
def truck(s,k=0,branding='北湾   /   航空配餐'):
    g,b,d=carriage(k)
    s.put(g,10,True);s.put(b,11);s.put(d,3)
    footprint(s,0.,.0,2.582,8.741,0,None,1)
    if k in (0,3):
        a=Mesh()
        for side in (-1,1):
            if k:
                s.scene.atlas.label(a,branding,(side*1.214,.962,2.514),3.824,.689,'#174557','#fffadd',(side,0.,0.),'plain')
            else:
                s.scene.atlas.label(a,'消 防',(side*1.221,-2.916,1.632),.796,.162,'#951d13','#f6ebcf',(side,0.,0.),'plain')
        s.put(a,1)
    s.scene.stats['rescue_engines' if not k else 'service_trucks']+=1
