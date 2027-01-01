"""Merchandise islands, tool chests and fitting tables in the outer ports.

Near-view objects stay with their source table. Only its supporting wood,
steel, ceramic or counter glass takes part in body collision.
"""
from buffet import *
from specialties import stem
from guilds import exhibit
from functools import lru_cache

JADE=srgb('36715e')
SEA=srgb('305569')
ICE=srgb('a4dce1')
PINK=srgb('e595a8')
ROYAL=srgb('465097')
ACID=srgb('e2b746')
RUST=srgb('ac5033')
FOIL=srgb('a5b0b4')
STOCK={
    'sew':'stitch','pearl':'jewels','sail':'sail','camera':'camera','record':'sound',
    'book':'reader','tool':'mill','salvage':'motor','tackle':'chart','kiln':'clay',
    'floral':'bulb','post':'dispatch','tyre':'motor','seed':'bulb',
}
WORKGEAR=('climb','dive','sail','tackle')
GROCER=('dairy','fresh','fish','smoke','provision','pharma','seed','basket','floral')
CRATES=('scale','post','tyre','tool','salvage','kiln')

def pallet(g,width=1.581,depth=.931):
    for x in (-1.,1.,.0):
        g.block(87,ASH,x*width*.367,.0,.094,.116,depth,.168)
    for s in (-1.,1.):
        for j in range(7):
            x=(j-3)*width/7
            g.block(87,tone(ASH,.756+.1*(j%3)),x,.0,.091+s*.076,width/7-.027,depth,.039)

def boxes(mode,v):
    g=Shape()
    if mode=='tyre':
        for s in (-1,1):
            g.block(91,IRON,s*.716,0.,.836,.052,.78,1.654)
            for h in (.158,.964):
                g.block(91,RUST,.0,s*.257,h,1.526,.058,.076)
        for k in range(2):
            for j in range(5):
                x=(j-2)*.258
                if k and not j:continue
                profile=[(.211,-.098),(.313,-.113),(.359,-.083),(.361,.083),(.318,.112),(.207,.092),(.211,-.098)]
                # The tread is perpendicular to the axle.
                g.lathe(92,RUBBER,(x,.0,.441+.807*k),profile,18,
                        orient=((0,0,-1),(0,1,0),(1,0,0)))
                for dx in (-.059,.0,.061):
                    for i in range(14):
                        a=2*pi*i/14;b=2*pi*(i+1)/14
                        pts=[(x+dx,.363*sin(t),.441+.807*k+.363*cos(t)) for t in (a,b)]
                        g.pole(-92,tone(RUBBER,.61),*pts,.006,n=4,cap=False)
                if not (j+k+v)%3:g.block(-96,LINEN,x,-.362,.433+.807*k,.157,.016,.158)
        return g
    if mode in ('tool','salvage'):
        g.block(91,RED,0.,.0,.538,1.438,.742,.827)
        g.block(91,IRON,0.,.0,.962,1.522,.784,.086)
        for i in (-1,1):
            for j in (-1,1):
                g.pole(92,RUBBER,(.565*i,.278*j,.102),(.565*i,.336*j,.102),.094,n=10)
                g.block(-90,ALLOY,.565*i,.318*j,.162,.065,.075,.164)
            for row in range(6):
                g.block(91,tone(RED,1.3),0.,.391*i,.224+row*.113,1.361,.055,.096)
                g.block(-91,ALLOY,.0,.429*i,.239+row*.113,1.218,.022,.022)
        for i in range(7):
            x=(i-3)*.136-.135
            g.block(-91,ALLOY,x,-.095,1.022,.026,.332,.026)
            for s in (-1,1):g.drum(-91,ALLOY,x,s*.171-.096,1.009,.033+.003*i,.032,n=7)
            g.drum(-91,IRON,x,.071,1.037,.017+.003*i,.011,n=6)
        g.block(-87,ASH,.554,.0,1.084,.212,.533,.176)
        for i in range(5):g.drum(-91,BRONZE,.548,(i-2)*.092,1.171,.021,.117+.032*i,7)
        return g
    pallet(g)
    for s in (-1.,1.):
        for k in range(3):
            x=k*.475-.474
            z=.188
            for j in range((v+k+int(s))%3+2):
                h=.167+.076*((j+k+v)%3)
                x+=.0 if j==0 else .013*s
                y=.198*s
                g.block(96,(OAT,CLOVE,OCHRE,ASH)[(v+j+k)%4],x,y,z+h*.5,.459,.381,h,.017*j*s)
                g.block(-96,LINEN,x,y,z+h+.002,.071,.357,.011)
                g.block(-96,LINEN,x+.084,y+.193*s,z+h*.5,.159,.011,.083)
                for r in (0,1):
                    g.block(-96,IRON,x+.073,y+.202*s,z+h*.5+.031*r-.013,.099-.027*r,.009,.012)
                z+=h
    return g

def barrow(mode,v):
    """Produce on two inclined tiers, including perforated baskets."""
    g=Shape()
    clean=mode in ('dairy','fish','pharma')
    colour=SEA if mode in ('smoke','fish') else JADE if mode in ('fresh','seed','floral') else CLOVE
    mat=91 if clean else 87
    for s in (-1,1):
        for t in (-1,1):
            g.block(mat,colour,.763*s,.332*t,.469,.086,.074,.916)
            g.block(-91,FOIL,.763*s,.332*t,.096,.102,.091,.132)
    for j in range(2):
        y=j*.433-.222
        z=.676+.307*j
        g.block(mat,colour,.0,y,z-.043,1.866,.427,.092)
        for i in range(4):
            x=(i-1.5)*.451
            for s in (-1,1):
                g.block(-mat,ASH if not clean else FOIL,x,y+s*.199,z+.067,.438,.027,.152)
                g.block(-mat,NUT if not clean else IVORY,x+s*.209,y,z+.079,.021,.372,.157)
            if mode in ('pharma','dairy'):
                for n in (-1,1):
                    for h in (-1,1):
                        col=(PINE,IVORY,LINEN,SEA)[(i+j+v)%4] if mode=='pharma' else LINEN
                        stem(g,x+n*.101,y+h*.092,z,.231+.073*((i+v)%2),col,2)
            elif mode in ('smoke','fish'):
                for s in (-1.,1.):
                    # Tin ice tray, silvery belly, tail and eyes.
                    xx=x-.016*s;yy=y+s*.091
                    g.block(-89,ICE,x,yy,z+.088,.393,.153,.147)
                    g.pole(-114,FOIL,(xx-.114,yy,z+.209),(xx+.074,yy,z+.211),.051,.078,8)
                    g.pole(-114,SEA,(xx+.074,yy,z+.211),(xx+.15,yy,z+.211),.078,.021,8)
                    g.pole(-114,SEA,(xx-.099,yy,z+.21),(xx-.171,yy,z+.215),.026,.051,8)
                    g.globe(-91,IRON,(xx+.1,yy,z+.273),.013,6,.75,3)
            elif mode in ('floral','seed'):
                g.drum(-94,RED,x,y,z,.133,.245,10,.169)
                g.drum(-98,CHOC,x,y,z+.24,.158,.013,10)
                for q in range(6):
                    a=q*2.401+v;xx=x+.128*cos(a);yy=y+.088*sin(a)
                    end=(xx,yy,z+.365+.095*(q%3))
                    g.pole(-104,LEAF,(x,y,z+.227),end,.008,.004,5)
                    g.pole(-104,JADE,(x,y,z+.3),(x+.119*sin(a),y+.117*cos(a),z+.353),.031,.006,5)
                    g.globe(-114,(PINK,LINEN,CANARY,RED)[(i+q+v)%4],end,.049,7,.91,3)
            elif mode=='provision':
                for q in range(3):
                    g.block(-96,(OAT,LINEN,JADE)[(q+i)%3],x+(q-1)*.126,y,z+.159,.113,.326,.31)
                    g.block(-96,RED,x+(q-1)*.126,y-.164,z+.217,.082,.013,.042)
            elif mode=='basket':
                g.lathe(-87,ASH,(x,y,z+.071),[(.115,.0),(.172,.172),(.163,.172),(.105,.013),(.0,.013)],10)
                for h in (.114,.157,.211):g.drum(-88,BRONZE,x,y,z+h,.14+(h-.111)*.31,.011,10)
            else:
                for q in range(9):
                    g.globe(-117,(TOMATO,CANARY,CELERY,OCHRE)[(i+j+v)%4],
                        (x+(q%3-1)*.121,y+(q//3-1)*.111,z+.133+.045*(q==4)),.068,6,1.25,4)
            g.block(-96,LINEN,x,y-.221,z+.066,.153,.023,.08)
            g.block(-96,IRON,x,y-.239,z+.063,.096,.008,.014)
    g.block(mat,colour,.0,.412,.79,1.758,.032,.383)
    return g

def dummies(mode,v):
    """A pair of racks fitted with shop-specific sport or work clothing."""
    g=Shape()
    g.block(91,IRON,.0,0.,.043,1.639,.827,.079)
    for j in (-1,1):
        x=j*.411
        c=(PINE,SEA,RED,OCHRE) if mode=='climb' else (JADE,IRON,BLUE,RUBBER) if mode=='dive' else (
            ASH,OCHRE,LINEN,ROYAL)
        cloth=c[(j+v)%4]
        g.drum(90,BRASS,x,.0,.062,.039,.982,9)
        g.lathe(97,cloth,(x,.0,.77),[(.184,.0),(.181,.203),(.233,.453),(.228,.571),(.102,.667),(.089,.749)],12)
        g.drum(-97,LINEN,x,.0,1.417,.108,.087,10,.127)
        g.block(-97,BRONZE,x,-.204,1.049,.023,.041,.512)
        for s in (-1,1):
            g.pole(97,cloth,(x+.175*s,.0,1.286),(x+.316*s,-.071,.952),.099,.068,n=9)
            g.pole(-97,LINEN,(x+.305*s,-.066,.977),(x+.326*s,-.072,.923),.071,n=8)
            if mode=='dive':
                g.drum(-90,FOIL,x+.091*s,.263,.805,.081,.484,9)
                g.drum(-91,BLACK,x+.091*s,.263,1.299,.047,.069,9)
                g.block(-97,ACID,x+.108*s,-.196,1.237,.056,.071,.326)
            elif mode=='climb':
                g.pole(-91,BLACK,(x+.192*s,-.157,1.365),(x+.029*s,-.205,.956),.027,n=5)
                g.block(-97,ACID,x+.135*s,-.177,1.115,.122,.044,.071,.297*s)
        if mode=='climb':
            g.globe(-92,(RED,ACID,SEA)[(v+j)%3],(x,.0,1.595),.169,12,.778,6)
            g.drum(-91,IRON,x,-.029,1.544,.18,.019,13)
            g.block(-91,IRON,x,-.159,1.593,.247,.063,.085)
        else:
            g.drum(-87,ASH,x,.0,1.462,.044,.112,8)
            g.drum(-90,BRASS,x,.0,1.554,.059,.024,9)
    return g


def playland(v):
    """Working-height slotted play table, village railway and a viaduct."""
    g=Shape()
    for s in (-1,1):
        for t in (-1,1):
            g.block(87,(ROYAL,JADE,RED)[v],s*.887,t*.496,.341,.129,.122,.679)
            g.block(-87,ACID,s*.887,t*.496,.052,.157,.158,.079)
    g.block(87,NUT,.0,.0,.661,2.133,1.311,.091)
    g.block(-96,tone(LEAF,1.316),.0,.0,.712,2.087,1.256,.02)
    a,b=.877,.456
    def pt(u,k=.0):return ((a+k)*cos(u),(b+k)*sin(u),.746+.075*max(.0,-sin(u)))
    for i in range(40):
        t=i*pi/20
        for k in (-.034,.034):g.pole(-91,IRON,pt(t,k),pt(t+pi/20,k),.009,n=5,cap=False)
        g.strut(-87,CEDAR,pt(t,-.059),pt(t,.059),.026,.02)
        if i>20 and i%2==0:
            x,y,z=pt(t)
            g.block(-81,ASH,x,y,(.723+z)*.5,.024,.101,z-.723,t-pi/2)
    for i,col in enumerate((IRON,RED,ACID,FOIL)):
        t=.483+i*.312
        x,y,z=pt(t)
        yaw=atan2(b*cos(t),-a*sin(t))
        g.block(-87,col,x,y,z+.079,.165,.101,.112,yaw)
        for s in (-1,1):
            g.pole(-91,BLACK,(x+.05*s*cos(yaw),y+.05*s*sin(yaw),z+.028),
               (x+.05*s*cos(yaw)+.048*sin(yaw),y+.05*s*sin(yaw)-.048*cos(yaw),z+.028),.029,n=7)
        if i==0:
            g.drum(-91,BLACK,x,y,z+.133,.026,.067,7)
            g.drum(-91,BRASS,x,y,z+.181,.039,.019,7)
    for j in range(4):
        x=(j-1.5)*.229
        y=.07*(-1)**j
        h=.093+.127*(j==v)
        g.block(-87,(LINEN,RED,SEA,ACID)[j],x,y,.721+h/2,.171,.147,h)
        for s in (-1.,1.):
            g.strut(-87,(WALNUT,ROYAL,NUT,OCHRE)[j],(x,y,.787+h),(x+.106*s,y,.71+h),.196,.021)
        g.block(-87,CHOC,x,y-.076,.764,.046,.021,.085)
        g.drum(-87,ASH,x+.083,y-.139,.723,.014,.11,6)
        g.drum(-87,JADE,x+.083,y-.139,.783,.066,.166,7,.002)
    return g

def poster(mode,v):
    """Two-sided free-standing A-frame for a secondary short display."""
    g=Shape()
    colour=(JADE,SEA,RED,WALNUT,IRON)[v%5]
    g.block(87,colour,0.,.0,.064,.909,.556,.121)
    for s in (-1,1):
        for j in (-1,1):
            g.strut(87,NUT,(j*.381,s*.229,0.),(j*.381,.0,1.337),.064,.057)
        for j in range(3):
            z=.251+j*.339
            y=(.202-.051*j)*s
            g.block(87,colour,.0,y,z,.756,.191,.061)
            # Shallow ledges on both faces hold swatches, sample
            # packages or tilted guidebooks for the featured trade.
            for i in range(3):
                x=(i-1)*.222
                line=PAINT[(i*2+j*3+v)%len(PAINT)]
                g.block(-96,line,x,y,z+.157,.204,.109,.246)
                g.block(-96,LINEN,x,y+.057*s,z+.176,.159,.013,.093)
                g.block(-96,colour,x,y+.066*s,z+.195,.119,.009,.026)
        g.block(91,BRONZE,.0,s*.029,1.285,.915,.065,.104)
    return g

def island_key(mode,v,i):
    """Choose merchandise and scale before positioning it. Lower counters
    usually face the door. Deep fixtures keep their narrow edge on the aisle."""
    if mode in MEALS:
        return ['counter','booth','high','booth','counter','menu'][i%6]
    if mode=='toy':return ['train','facing','train','menu'][i%4]
    if mode in GROCER:return ['market','facing','market','menu','market'][i%5]
    if mode in WORKGEAR:return ['outerwear','table','facing','menu'][i%4]
    if mode in CRATES:return ['boxes','table','boxes','menu'][i%4]
    if mode=='design':return ['living','facing','living','menu'][i%4]
    return ['table','facing','menu','table'][i%4]

@lru_cache(None)
def suite(key,mode,v):
    v=v%3
    if key=='counter':return service_island(mode,v)
    if key=='booth':return alcove(v+(3 if mode in ('grill','tea') else 0))
    if key=='high':return high_table(v)
    if key=='market':return barrow(mode,v)
    if key=='outerwear':return dummies(mode,v)
    if key=='train':return playland(v)
    if key=='boxes':return boxes(mode,v)
    if key=='menu':return poster(mode,v)
    if key=='table':return exhibit(STOCK.get(mode,'reader'),v%2)
    if key=='living':
        g=Shape()
        g.extend(fitting('sofa',v),(.0,.425,0.))
        g.extend(fitting('bench',v+1),(.0,-.544,0.))
        g.extend(fitting('flowers',v),(.47,-.541,.491))
        return g
    if key=='facing':
        # Back-to-back cabinets use one timber spine.
        style='bookcase' if mode=='book' else 'archive' if mode=='post' else (
            'supply' if mode in ('pharma','climb','salvage') else 'store')
        g=Shape()
        for i,s in enumerate((1,-1)):
            g.extend(fitting(style,i+v),(0.,-.287*s,.0),i*pi,(1.14,1.,.919))
        return g
    raise ValueError(key)

