"""Thermal spring public bathing hall, tea room and dressing gallery."""
from venues import *
from capepower import profile
import shopfit,steam

JADE=(.061,.241,.209)
RICE=(.782,.746,.66)
BLUEPOOL=(.147,.413,.367)
SEED=(.139,.132,.097)

@lru_cache(maxsize=4)
def lounger(k):
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        x=side*.421
        for y in (-.69,.51):cap(g,6,TIMBER,x,y,.0,.074,.072,.482)
        box(g,6,WOOD,x,-.058,.423,.088,1.942,.091)
        b.beam(6,WOOD,(x,.263,.42),(x,.786,1.164),.073,.082,(1.,0.,0.))
        box(b,6,TIMBER,x,-.012,.683,.114,.84,.096)
        box(b,6,TIMBER,x,-.324,.546,.074,.072,.273)
    cap(g,23,PEARL,.0,-.438,.444,.778,1.265,.096)
    g.beam(23,PEARL,(.0,.153,.49),(.0,.737,1.164),.754,.109,(1.,.0,.0))
    for j in range(3):
        tube(b,23,RICE,(-.327,-.738+.139*j,.623),(.341,-.738+.139*j,.623),.078,8)
    box(b,23,[JADE,COPPER,BLUEGLASS,SANDSTONE][k],.0,-.593,.711,.168,.445,.028)
    return g,b

@lru_cache(maxsize=4)
def dressing(k):
    g,b=Mesh(),Mesh()
    c=TIMBER if k%2 else (.327,.162,.048)
    cap(g,6,TIMBER,.0,.0,.0,4.712,.754,2.462)
    for i in range(8):
        x=(i-3.5)*.577
        for j in (0,1):
            z=.135+1.117*j
            cap(b,4,tint(c,.81+.349*sin(i*7.22+j)),x,-.422,z,.544,.054,1.084)
            cap(b,68,COPPER,x+.172,-.478,z+.427,.087,.073,.182)
            cap(b,69,DEEP,x+.173,-.527,z+.491,.053,.027,.071)
            for a in range(3):box(b,68,ONYX,x,-.457,z+.88+.039*a,.237,.014,.014)
    for j in range(9):cap(b,6,ONYX,(j-4)*.577,-.442,.062,.031,.14,2.317)
    box(g,6,WOOD,.0,-.458,2.441,4.78,.384,.136)
    box(b,67,HONEY,.0,-.536,2.341,4.483,.028,.048)
    return g,b

def wetdeck(s,k):
    dark=k==0
    rim=GRANITE if dark else RICE
    w=3.846
    g,b,q=Mesh(),Mesh(),Mesh()
    # The shallow basin is closed at the bottom, with three dry steps and
    # a narrow coping. Leave real clear water depth inside the tile lining.
    profile(g,38,rim,[(4.142,.0),(4.142,.456),(4.073,.528),
                       (3.829,.527),(3.787,.452),(3.787,.01)],44)
    profile(b,68,COPPER,[(4.148,.389),(4.15,.418)],44)
    for i in range(44):
        a=i*pi/22.
        b.beam(7,SMOKE,(3.844*cos(a),3.844*sin(a),.533),(4.052*cos(a),4.052*sin(a),.533),.011,.012,(0,0,1))
    tube(g,22,SEAFOAM,(0.,0.,-.082),(0.,0.,.084),3.835,44)
    tube(b,73,BLUEPOOL,(.0,.0,.378),(.0,.0,.413),3.781,44)
    for i in range(5):
        a=i*2.37+.31
        steam.jet(s.sub(1.91*cos(a),1.91*sin(a),.336,a),
                  1.631+.37*cos(a),2.847,.176+.05*k,.51,-.22,.481,3)
    for i in range(4):
        y=-4.739+.261*i
        box(g,38,rim,0.,y,.065*(i+1),2.325,.274,.13*(i+1))
        box(q,68,COPPER,.0,y-.151,.125*(i+1),2.31,.036,.029)
        box(g,38,SEAFOAM,.0,-3.675+.278*i,.063*(4-i),2.326,.291,.126*(4-i))
    for a in (-1,1):
        x=a*1.057
        for y,z in [(-4.723,1.046),(-4.054,1.465),(-2.902,1.091)]:
            tube(g,68,BRUSH,(x,y,.12),(x,y,z),.034,7)
        tube(g,68,BRUSH,(x,-4.723,1.046),(x,-4.054,1.464),.037,8)
        tube(g,68,BRUSH,(x,-4.054,1.464),(x,-2.902,1.091),.037,8)
        if a<0:box(g,38,rim,.0,4.127,.617,2.688,1.178,1.282)
        tube(g,68,COPPER,(a*.637,4.013,1.147),(a*.637,4.013,1.716),.121,8)
        tube(g,68,COPPER,(a*.637,4.013,1.711),(a*.637,3.19,1.711),.124,8)
        tube(g,68,COPPER,(a*.637,3.202,1.71),(a*.637,3.202,1.456),.128,8)
        for j in range(6):
            angle=pi/3.*j
            xx=a*.637+.049*cos(angle)
            tube(b,70 if j%2 else 68,GLASS if j%2 else SEAFOAM,(xx,3.203+.056*sin(angle),1.453),(xx+.034*cos(angle),3.21+.083*sin(angle),.374),.031,7,.044)
    for i in range(8):
        a=i*.78
        tube(q,70,GLASS,(3.441*cos(a),3.428*sin(a),.399),(3.441*cos(a),3.428*sin(a),.434),.084,7,.051)
    s.put(g,10,True);s.put(b,1);s.put(q,3)
    footprint(s,.0,.0,8.351,8.452,0)
    footprint(s,.0,-2.,1.375,6.76,2)
    named(s.sub(.0,3.527,.913),'竹影泉    39°' if k else '雪松泉    37°',1.943,.472,'#153733',material=68)
    sound(s,'Basin',.0,3.412,1.34,19.,.344,7.)
    sound(s,'Steam',1.28,-2.47,.872,12.,.26,4.,pitch=.9+k*.13)

def lantern(t,level,key):
    g=Mesh()
    tube(g,6,WOOD,(0.,0.,level+.64),(0.,0.,8.413),.019,6)
    tube(g,67,AMBER if key else HONEY,(0.,0.,level),(0.,0.,level+.812),.329,14)
    for h,r in ((.0,.346),(.027,.336),(.778,.338),(.811,.349)):
        tube(g,6,TIMBER,(.0,.0,level+h),(.0,.0,level+.028+h),r,14)
    for a in np.arange(0.,6.28,pi/4.):
        x=.331*cos(a);y=.331*sin(a)
        cap(g,6,ONYX,x,y,level,.023,.021,.834)
    t.put(g,1)

def spa(p):
    t=pos(p,True);entry(t,True);shell(t,True)
    s=t.sub(.0,.0,.116)
    g,b=Mesh(),Mesh()
    # Privacy returns, wet-room doors and foot wash at the transition.
    for a in (-1,1):
        x=a*10.969
        cap(g,51,SANDSTONE,x,10.951,.0,17.418,.41,5.422)
        box(g,6,TIMBER,x,10.942,5.449,17.738,.623,.336)
        for j in range(42):
            box(b,6,TIMBER,x+(j-20)*.399,10.699,2.683,.072,.104,5.171)
        footprint(s,x,10.951,17.573,.771,0)
        v=s.sub(a*8.163,20.561)
        wetdeck(v,(a+1)//2)
        for j in range(3):
            r=s.sub(a*18.521,12.513+6.863*j)
            border(r,1.738,1.414,j,bushes=True,glow=False)
            r.plant(11+j%2,.0,.0,.189,4.273+.57*cos(j),2.38*j,1)
        for j in range(4):
            k=s.sub(a*19.379,13.491+4.156*j,.0,pi*.5*a)
            wood=Mesh()
            for v0 in range(7):cap(wood,6,TEAK,1.512-.504*v0,.0,.0,.19,.263,7.671)
            k.put(wood,1)
        spot(s,14.593*a,21.384,180. if a>0 else 0.,13 if a>0 else 14,.024,DAY)
        for j in range(2):
            spot(s,(8.951+1.692*j)*a,28.73,-92.,4 if j==0 else 19,.019,(7,23),SEATED if j else CHAT)
        spot(s,2.674*a,13.211,82.+16.*a,3 if a<0 else 4,.026,DAY)
        for j in range(5):
            k=s.sub(a*16.923,14.173+2.591*j,.0,-a*pi*.5)
            bed,d= lounger((j+int(a))%4)
            k.put(bed,10,True);k.put(d,1)
            footprint(k,.0,.0,1.113,2.19,0)
            if j%2:lantern(k,3.048,1)
        for j in range(3):
            r=s.sub(a*(14.676-5.374*j),30.514)
            one,two=dressing(j);r.put(one,10,True);r.put(two,3)
            bench(r.sub(.0,-1.611),3.642)
            footprint(r,.0,.0,4.71,1.,0)
            footprint(r,.0,-1.611,3.77,.664,0)
            lantern(r.sub(.0,-1.761),3.451,0)
        for j in range(3):lantern(s.sub(a*2.237,4.416+j*4.535),3.28+.41*j,j%2)
        t2=s.sub(a*4.662,9.317)
        border(t2,4.18,1.61,2,1,True,False)
    box(g,6,TIMBER,.0,10.87,3.832,5.713,.735,.437)
    box(g,6,WOOD,.0,31.571,4.614,39.157,.912,4.33)
    for j in range(36):
        cap(b,6,TIMBER,-18.972+j*1.079,31.027,2.36,.138,.292,4.281)
    for y in (10.113,14.012,26.012):
        for j in range(7):patchtop(b,38,GRANITE,.0,y+j*.043,.015,4.297,.018)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(0.,10.468,3.217),'汤    泉    /    BATHS',3.392,.698,'#352214',material=68)
    named(s.sub(0.,30.834,3.968),'观 海 汤    /    更 衣 区',6.241,1.051,'#321f18',material=68)
    shopfit.simple_lobby(s.sub(-11.286,.521),12.671,9.34,JADE)
    shopfit.bistro(s.sub(11.52,.529),12.211,9.13,JADE)
    for j in range(3):spot(s,-14.029+1.734*j,6.243,-90.,3+j%2,.015,DAY,TALK if j%2 else 0)
    walk(s,.62,1.846,.634,23.791,.014,4,(11,23))
    walk(s,-13.942,26.89,14.341,26.866,.014,19,(9,22))
    sound(s,'Trays',12.318,5.104,1.617,18.,.217,3.,DAY)
    trace(s,'baths_through',[(0.,1.,.016),(0.,26.712,.016),(14.781,26.711,.016)])
    trace(s,'baths_tea',[(.0,3.711,.024),(-4.151,3.711,.026)])
    for a in (-1,1):
        trace(s,'baths_pool_'+str(a),[(8.163*a,y,z) for y,z in
            [(14.415,.021),(15.67,.028),(15.823,.155),(16.602,.536),(16.91,.526),(17.766,.142),(18.048,.098),(20.411,.109)]])
    p.stats['thermal_baths']=2
