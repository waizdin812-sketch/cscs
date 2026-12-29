"""Coastal working craft, deck hardware and the fishing floats.
Marine coordinates are metres. X is along the keel, Y is port/starboard,
and local Z is the actual still-water datum for a moored hull.
"""
from interchange import *
from functools import lru_cache
from math import ceil
import yards

TAR=(.038,.048,.055)
OXIDE=(.392,.092,.032)
KELP=(.14,.201,.143)
SALT=(.672,.671,.594)
RUST=(.449,.195,.109)
WAVE=(.044,.263,.283)
FLAME=(.807,.138,.044)
PILOT=(.828,.406,.044)
HEMP=(.374,.297,.186)
FOAM=(.767,.813,.797)
OCEAN=(.031,.128,.215)
GRIP=(.18,.208,.187)

def rope(b,start,end,drop=.17,r=.023,n=7,colour=HEMP):
    a=np.array(start);d=np.subtract(end,a)
    for i in range(n):
        def pt(t):return a+t*d-[0.,0.,4.*drop*t*(1.-t)]
        tube(b,4,colour,pt(i/n),pt((i+1)/n),r,5)

def ring(g,x,y,z,r,d,colour=BLACK,life=False,flat=False):
    # Torus with four contrasting grip patches on throwable rings.
    n=16 if life else 12
    def pt(a,t):
        radius=r+sin(t)*d
        delta=(radius*cos(a),d*cos(t),radius*sin(a))
        if flat:delta=delta[0],delta[2],delta[1]
        return np.array((x,y,z))+delta
    start=g.start(69)
    for j in range(n):
        a,b=(j-.5)*pi*2/n,(j+.5)*pi*2/n
        c=MILK if life and not j%4 else colour
        for k in range(6):
            t=k*pi/3;u=(k+1)*pi/3
            pts=[pt(a,t),pt(a,u),pt(b,u),pt(b,t)]
            g.face(69,c,pts if flat else pts[::-1])
    g.curve(69,start,.17)

@lru_cache(maxsize=4)
def cleat(heavy):
    g,b=Mesh(),Mesh()
    box(g,9,TAR,0.,.0,.099,.996,.663,.18)
    for a in (-1,1):
        for d in (-1,1):
            tube(b,68,BRUSH,(a*.39,d*.223,.178),(a*.39,d*.223,.224),.043,6)
        x=.241*a
        tube(g,9,OXIDE,(x,0.,.161),(x+.061*a,.0,.514),.142,9,.123)
        tube(g,9,TAR,(x+.061*a,.0,.479),(x+.073*a,.0,.581),.173,9,.19)
        if heavy:
            for j in range(3):ring(b,x+.033*a,0.,.228+j*.067,.166,.038,HEMP,flat=True)
    return g,b

def bollards(s,heavy=False):
    g,b=cleat(heavy)
    s.put(g,10,True);s.put(b,1)

@lru_cache(maxsize=6)
def boat(k):
    # Riveted workboat with a high bow and a broad transom. Rub strake
    # follows every sheer station, the desk sits behind real wheelhouse glass.
    g,b,f=Mesh(),Mesh(),Mesh()
    main=(WAVE,FLAME,OCEAN,OXIDE)[k]
    upper=(SALT,LINEN,TILE,PILOT)[k]
    profile=[(-8.2,1.896,.917),(-7.681,2.278,.932),(-6.91,2.453,.963),(-4.5,2.461,.971),
           (0.,2.439,.987),(3.65,2.32,1.193),(5.97,1.761,1.603),(7.12,1.144,1.791),(8.471,.076,2.16)]
    def ribs(x,w,h):
        return [(x,w*y,z)for y,z in [(-.472,-1.71),(-.87,-.77),(-.971,-.029),(-.993,.184),
               (-1.,h-.199),(-1.,h),(-1.,h+.241),(-.94,h+.241),(-.938,h),(.938,h),(.94,h+.241),
               (1.,h+.241),(1.,h),(1.,h-.199),(.993,.184),(.971,-.029),(.87,-.77),(.472,-1.71)]]
    sections=[ribs(*q)for q in profile]
    for i,(a,b1)in enumerate(zip(sections,sections[1:])):
        for j,c in enumerate([TAR,OXIDE,TAR,main,upper,TAR,PILOT,main,GRIP,main,PILOT,TAR,upper,main,TAR,OXIDE,TAR,TAR]):
            u=(j+1)%len(a)
            m=4 if j==8 and k%2==0 else 68 if j==8 else 69
            g.face(m,c,[a[j],b1[j],b1[u],a[u]])
        for side in (-1,1):
            ix=6 if side<0 else 11
            tube(b,68,IRON,a[ix],b1[ix],.071,7)
            if i<=4:
                def at(row,t,z):
                    x,w,h=profile[row]
                    return x,side*(w-.107)*t,h+z
                tube(b,68,BRUSH,at(i,1,.243),at(i,1,1.034),.043,7)
                tube(b,68,WHITE,at(i,1,1.027),at(i+1,1,1.027),.041,7)
                for z in (.526,.789):tube(f,68,IRON,at(i,1,z),at(i+1,1,z),.019,6)
    for a,direction in ((sections[0],-1),(sections[-1],1)):
        g.face(69,main,a,normal=(direction,0.,0.))
    for side in (-1,1):
        for i,x in enumerate((-6.,-3.37,-.514,2.731,5.422)):
            y=side*(2.534 if i<3 else 2.442 if i==3 else 2.01)
            ring(b,x,y,.765+int(i>3)*.371,.379,.113,TAR)
            for dx in (-.103,.103):tube(f,4,HEMP,(x+dx,y,1.09+.327*int(i>3)),(x+dx,y-.22*side,1.351+.442*int(i>3)),.025,6)
        # Slender cabin piers, deep eyebrows, a removable life ring.
        for x in (-2.034,.742,2.961):
            cap(g,69,upper,x,side*1.452,1.147,.129,.181,2.551)
        box(g,69,upper,.45,side*1.452,1.661,5.151,.122,1.096)
        box(g,70,GLASS,.449,side*1.451,2.709,5.056,.068,1.211)
        for x in (-1.79,-.79,.249,1.194,2.241):box(b,68,TAR,x,1.461*side,2.718,.088,.174,1.198)
        box(g,69,main,.41,1.501*side,3.474,5.439,.188,.331)
        ring(b,-1.629,1.667*side,2.317,.32,.077,FLAME,True)
        box(g,68,TAR,-3.673,1.221*side,1.476,1.174,.97,.754)
        tube(b,68,IRON,(-3.67,side*1.227,1.852),(-3.67,side*1.227,3.012),.204,10)
        tube(b,68,TAR,(-3.67,side*1.227,2.838),(-3.853,side*1.227,3.533),.183,10)
    for x in (-2.034,2.961):
        box(g,69,upper,x,0.,1.661,.238,2.976,1.096)
        box(g,70,GLASS,x,0.,2.709,.054,2.884,1.211)
        for y in (-.591,.591):box(b,68,TAR,x,y,2.718,.168,.082,1.194)
    cap(g,4,WOOD,.0,.0,1.124,5.724,3.021,.111)
    cap(g,69,upper,.449,.0,3.381,5.644,3.453,.279)
    cap(g,68,main,.449,0.,3.646,5.625,3.462,.116)
    box(b,68,TAR,2.298,.0,1.863,.624,2.84,1.421)
    box(b,69,WAVE,2.143,.0,2.648,.182,.847,.4)
    for y in (-.715,.715):
        box(b,69,VELVET_BOAT,1.318,y,1.91,.618,.617,.113)
        box(b,69,VELVET_BOAT,1.048,y,2.157,.136,.623,.629)
        tube(b,68,BRUSH,(1.321,y,1.183),(1.321,y,1.919),.065,6)
    # Navigation lights, radar, working winch and aft A-frame.
    tube(g,68,WHITE,(.0,.0,3.729),(-.251,.0,7.921),.102,8,.064)
    for z,w in ((5.328,3.269),(6.334,1.809),(7.461,1.041)):
        box(g,68,SALT,-.134,.0,z,.107,w,.097)
    tube(b,69,FOAM,(-.134,0.,5.349),(-.134,0.,5.811),.224,9)
    box(b,69,MILK,-.119,.117,5.806,1.798,.194,.226)
    for a in (-1,1):
        tube(b,66,FLAME if a<0 else FOREST_LIGHT,(-.137,a*1.519,5.337),(-.137,a*1.519,5.621),.107,7)
        tube(b,68,DARK_BOAT,(-.233,.0,7.316),(-1.452,a*1.384,3.814),.016,5)
        if k in (0,3):
            tube(g,68,PILOT,(-6.784,a*1.714,1.),(-6.316,a*.947,5.983),.113,8)
            tube(b,68,IRON,(-6.672,a*1.535,1.762),(-4.917,a*2.07,1.184),.084,7)
        else:
            box(g,69,main,-6.112,a*.866,1.332,1.939,1.351,.779)
            ring(b,-6.144,a*.863,1.758,.421,.059,HEMP,flat=True)
    if k in (0,3):
        box(g,68,PILOT,-6.316,.0,5.873,.212,3.772,.176)
        tube(b,68,BRUSH,(-6.31,.0,5.884),(-6.33,.0,3.025),.027,6)
        tube(b,68,OXIDE,(-6.33,0.,3.014),(-6.33,.0,3.34),.087,6,.131)
    for x in (-5.14,5.416):
        tube(b,9,TAR,(x,.0,1.03),(x,.0,1.971),.356,9)
        for j in range(4):ring(f,x,.0,1.622+j*.08,.384,.044,HEMP,flat=True)
    return g,b,f

VELVET_BOAT=(.13,.22,.241)
FOREST_LIGHT=(.08,.753,.319)
DARK_BOAT=(.084,.079,.063)

def vessel(s,k):
    g,b,d=boat(k)
    s.put(g,10,True);s.put(b,11);s.put(d,1)
    name=['岚 渔  091','港  引   06','海 上 交 通','岚 渔  715'][k]
    for a in (-1,1):
        named(s.sub(.68,a*1.537,1.766,pi if a>0 else 0.),name,2.821,.478,'#123531' if k%2==0 else '#852b12',material=68,style='plain')
    if k!=2:
        spot(s,-4.578,-.493,7.,16 if k!=1 else 6,1.047,DAILY,TALK)
    footprint(s,0.,0.,16.342,5.02,0,0,1)
    s.scene.stats['working_boats']+=1
