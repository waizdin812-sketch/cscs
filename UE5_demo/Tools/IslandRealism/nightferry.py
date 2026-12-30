"""The Night Ferry. Fluted bar, stage, mixing desk, lounges and dance floor."""
from venues import *
from capepower import profile
import shopfit

VELVET=(.218,.044,.091)
CARAMEL=(.482,.217,.091)
BOTTLES=[(.019,.223,.112),(.386,.107,.036),(.49,.24,.15),(.026,.074,.143),(.044,.084,.09)]

@lru_cache(maxsize=5)
def drinks(k):
    b=Mesh()
    for i in range(6):
        x=.184*(i-2.5)
        if (k*5+i)%13==1:continue
        c=BOTTLES[(k+i//2)%5]
        h=.197+.028*cos(x*8.+k)
        tube(b,69,c,(x,.0,.0),(x,.0,h),.055,8,.049)
        tube(b,69,c,(x,.0,h),(x,.0,h+.054),.049,8,.021)
        tube(b,69,c,(x,.0,h+.05),(x,.0,h+.115),.022,7)
        tube(b,68,COPPER,(x,.0,h+.115),(x,.0,h+.149),.024,7)
        tube(b,69,MILK if i%2 else GOLD,(x,.0,.068),(x,.0,.132),.055,8)
    return b

@lru_cache(maxsize=3)
def stool(k):
    g,b=Mesh(),Mesh()
    tube(g,68,DEEP,(.0,.0,.0),(.0,.0,.071),.274,9,.152)
    tube(g,68,COPPER,(.0,.0,.071),(.0,.0,.72),.047,8)
    tube(g,69,VELVET,(.0,.0,.718),(.0,.0,.836),.24,10,.218)
    tube(b,68,COPPER,(.0,.0,.712),(.0,.0,.746),.25,12)
    tube(b,68,BRUSH,(.0,.0,.284),(.0,.0,.31),.207,8)
    return g,b

def bar(s):
    g,b,q=Mesh(),Mesh(),Mesh()
    cap(g,6,ONYX,.0,.0,.0,11.769,1.062,1.031)
    cap(g,0,PEARL,.0,.0,1.014,12.027,1.227,.102)
    cap(g,6,TIMBER,.0,2.672,.0,12.249,.643,1.019)
    for j in range(6):
        box(b,6,BLACK,.0,2.742,1.281+j*.45,12.366,.101,.443)
        box(b,68,COPPER,.0,2.471,1.073+j*.45,12.421,.527,.054)
        box(q,66,tint(PINK if j%2 else ICE,.79),.0,2.247,1.042+j*.45,12.134,.036,.031)
        if j<5:
            for i in range(10):
                s.sub((i-4.5)*1.183,2.42,1.106+j*.45).put(drinks((j+i)%5),3)
    for i in range(12):
        x=(i-5.5)*1.065
        cap(b,68,COPPER,x,2.324,1.06,.043,.274,2.824)
        for d in range(9):box(b,68,CARAMEL,x+.115*(d-4),-.55,.535,.049,.061,.834)
        if i%3!=1:
            a,d=stool(i%3);u=s.sub(x,-1.085)
            u.put(a,10,True);u.put(d,3)
        if i%3==0:shopfit.till(q,x,.0,1.128)
        if i%2==0:
            tube(b,68,COPPER,(x,.0,2.436),(x,.0,5.18),.013,7)
            tube(b,68,DEEP,(x,.0,2.343),(x,.0,2.71),.253,9,.056)
            tube(q,67,PINK if i%4 else ICE,(x,.0,2.28),(x,.0,2.355),.182,8,.234)
    box(b,68,DEEP,.0,.0,5.231,12.486,.448,.251)
    box(q,66,PINK,.0,-.57,.978,11.64,.057,.052)
    tube(g,68,COPPER,(-5.781,-.655,.226),(5.781,-.655,.226),.048,8)
    s.put(g,10,True);s.put(b,1);s.put(q,3)
    footprint(s,.0,.657,12.437,3.819,0)
    for hours in (EVENING,NIGHT):
        for j in range(3):spot(s,-4.17+3.74*j,1.391,-99.+8*j,4 if j%2 else 3,.011,hours,TALK)
        for x in (-3.117,-1.938,2.344):spot(s,x,-1.877,77.,-1,.014,hours)
    named(s.sub(.0,2.327,4.428),'甲 板 酒 廊   •   THE DECK',6.083,.783,'#280c26',material=68,kind=1)
    sound(s,'Trays',.0,.5,1.629,14.87,.182,4.,EVENING)

@lru_cache(maxsize=6)
def couches(k):
    g,b=Mesh(),Mesh()
    c=[VELVET,AMETHYST,DEEP][k%3]
    for j in range(3):
        x=(j-1)*.861
        cap(g,6,ONYX,x,.0,.0,.84,.887,.219)
        cap(g,69,c,x,-.04,.215,.851,.847,.257)
        g.beam(69,tint(c,1.114),(x,.318,.253),(x,.475,.932),.838,.242,(1.,.0,.0))
        box(b,68,COPPER,x,-.463,.16,.84,.031,.033)
        for d in (-1,1):
            tube(b,68,COPPER,(x+d*.191,.27,.746),(x+d*.191,.321,.746),.028,7)
    for a in (-1,1):cap(g,69,c,a*1.367,.0,.0,.188,.979,.632)
    cap(g,68,BLACK,.0,-1.19,.021,1.02,.464,.323)
    cap(g,68,COPPER,.0,-1.19,.335,1.629,.697,.043)
    cap(g,0,SMOKE,.0,-1.19,.369,1.74,.751,.061)
    for i in range(3):
        x=(i-1)*.329
        tube(b,70,GLASS,(x,-1.231,.433),(x,-1.231,.591),.044,8,.079)
        tube(b,69,CARAMEL,(x,-1.231,.433),(x,-1.231,.533),.037,8,.058)
    return g,b

def booth(t,k,occupied):
    g,b=couches(k%6)
    t.put(g,10,True);t.put(b,3)
    footprint(t,.0,-.511,3.039,2.078,0)
    for j in range(occupied):
        spot(t,(j-1)*.81,-.153,-74.-16*j,-1,.018,EVENING,CHAT if j==0 else SEATED)
        if k%2:spot(t,(j-1)*.81,-.153,-82.-11*j,3+j%2,.018,NIGHT,SEATED)

@lru_cache(maxsize=2)
def stack(k):
    g,b=Mesh(),Mesh()
    for j in range(4):
        z=.516+j*1.042
        box(g,68,DEEP,.0,.0,z,1.036,.93,1.02)
        tube(b,68,IRON,(.0,-.466,z),(.0,-.512,z),.431,14)
        tube(b,68,BLACK,(.0,-.517,z),(.0,-.546,z),.381,14,.336)
        tube(b,68,SMOKE,(.0,-.549,z),(.0,-.561,z),.143,9,.081)
        for a in (-1,1):
            box(b,68,BRUSH,a*.451,-.483,z,.041,.051,.938)
            box(b,68,BRUSH,.0,-.483,z+.486*a,.948,.051,.032)
        box(b,66,PINK if k else ICE,.0,-.499,z+.493,.324,.02,.027)
    return g,b

def show(s):
    g,b,q=Mesh(),Mesh(),Mesh()
    cap(g,6,DEEP,.0,28.79,.0,18.71,6.137,.861)
    cap(g,6,WOOD,.0,28.79,.856,18.821,6.199,.071)
    for j in range(5):
        cap(g,68,SMOKE,.0,24.366+j*.321,.0,4.793,.337,.163*(j+1))
        box(b,66,PINK,.0,24.187+j*.321,.158*(j+1),4.725,.034,.032)
    for j in range(8):
        box(b,68,COPPER,(j-3.5)*2.214,25.709,.464,.041,.112,.827)
    box(b,66,ICE,.0,25.698,.857,18.715,.063,.076)
    for a in (-1,1):
        for j in range(2):
            t=s.sub(a*(7.614-j*1.218),27.017,1.021,-.116*a)
            one,two=stack(j)
            t.put(one,10,True);t.put(two,1)
        for y in (12.131,20.641,26.613):
            box(b,68,BLACK,.0,y,6.68,20.431,.272,.223)
            for x in (1.415,4.173,6.193,9.241):
                i=int(x)
                tube(q,68,COAL,(a*x,y,6.639),(a*x,y,6.144),.129,9,.251)
                tube(q,66,PINK if i%2 else ICE,(a*x,y,6.146),(a*x,y,6.123),.225,9)
        box(g,6,ONYX,3.446*a,28.411,1.436,2.27,.986,1.053)
        for k in (0,1):
            x=3.446*a+k*.952-.461
            tube(b,68,DEEP,(x,28.411,1.982),(x,28.411,2.032),.342,16)
            tube(b,69,AMETHYST if k else PEARL,(x,28.411,2.033),(x,28.411,2.041),.1,9)
            for j in range(6):box(q,66,ICE if j%2 else PINK,x+j*.071-.213,27.953,2.03,.028,.036,.045)
    for j in range(44):
        x=(j-21.5)*.372
        h=1.861+abs(3.744*cos(1.411*j)+.721*sin(j*.27))
        box(b,68,DEEP,x,31.268,4.347,.357,.631,8.121)
        box(b,66,tint(ICE if j%4 else PINK,.481),x,30.908,4.473,.067,.091,h)
    for j in range(144):
        x=-7.087+(j%12)*1.281
        y=7.961+(j//12)*1.326
        patchtop(b,68,BLUEGLASS if j%4 else DEEP,x,y,.017,1.263,1.305)
        if (j*7+j//12)%5==1:
            patchtop(q,66,PINK if j%2 else ICE,x,y,.023,1.19,.023)
    s.put(g,10,True);s.put(b,1);s.put(q,3)
    named(s.sub(.0,30.772,4.777),'夜  航    /    NIGHT FERRY',8.738,1.642,'#100d25','#ffe1bd',material=68)
    footprint(s,.0,28.113,19.092,7.763,0)
    for hours in (EVENING,NIGHT):
        for a in (-1,1):
            spot(s,3.341*a,29.467,-93.+12.*a,3 if a>0 else 4,.951,hours,TALK)
        for j in range(17 if hours==EVENING else 9):
            x=(3.511+.378*(j%6))*(1 if j%2 else -1)
            y=9.118+.847*j
            spot(s,x+.278*cos(j*7.3),y,96.+49.*sin(j*3.7),-1,.023,hours,TALK if j%3==1 else 0)
        sound(s,'Pulse',.0,25.132,2.141,32.,.489,13.,hours)
    trace(s,'nightclub_stage',[(.0,4.318,.014),(.0,24.096,.017),
          (.0,24.294,.175),(.0,25.708,.936),(.0,29.87,.936)])

def club(p):
    s=pos(p,False)
    entry(s,False);shell(s,False)
    v=s.sub(.0,.0,.115)
    show(v)
    bar(v.sub(-16.337,16.339,.0,pi*.5))
    for j in range(5):booth(v.sub(17.141,6.324+5.371*j,.0,-pi*.5),j,1+j%3)
    for j in range(2):booth(v.sub(-15.714,5.178+21.99*j,.0,pi*.5),j+5,2)
    for j in range(2):
        walk(v,8.679-17.54*j,4.158,8.738-17.54*j,23.73,.013,9+j,(16,24))
    trace(v,'nightclub_bar',[(-1.312,5.431,.023),(-8.851,5.431,.023),(-8.851,17.73,.024),(-12.933,17.73,.027)])
    p.stats['cabaret_seats']+=21

def alcoves(p):
    # Fabric wall absorbers, slatted timber returns, reading lamps and
    # brass shelves break up the hard, empty masonry behind the booths.
    s=pos(p,False).sub(.0,.0,.115)
    for j in range(5):
        t=s.sub(19.561,6.324+5.371*j,.0,-pi*.5)
        g,b=Mesh(),Mesh()
        for a in (-1,1):
            x=a*2.338
            cap(g,6,ONYX,x,-.647,.0,.373,1.581,4.48)
            box(g,68,COPPER,x,-1.49,2.273,.248,.16,4.491)
            for v in range(6):
                box(g,6,TIMBER,a*(1.134+.178*v),-.147,2.639,.083,.276,4.711)
            for z in (.41,3.244):box(g,68,COPPER,a*1.341,-.191,z,1.875,.231,.123)
        for i in range(6):
            x=(i-2.5)*.711
            for k in range(3):
                z=.9+k*1.073
                box(b,69,tint(VELVET,.81+.28*sin(i*7.321+k)),x,-.138,z,.68,.395,1.061)
                for a in (-1,1):
                    b.beam(68,COPPER,(x-.311,-.351,z-a*.476),(x+.311,-.351,z+a*.476),.026,.032)
        box(g,6,TIMBER,.0,-1.441,4.067,4.857,3.326,.369)
        box(b,66,ICE if j%2 else PINK,.0,-3.041,3.96,4.643,.164,.117)
        tube(g,68,BLACK,(.0,-2.269,2.132),(.0,-2.269,4.218),.029,7)
        tube(b,68,DEEP,(.0,-2.269,2.043),(.0,-2.269,2.41),.358,10,.123)
        tube(b,67,FLAME,(.0,-2.269,2.014),(.0,-2.269,2.089),.333,10,.296)
        t.put(g,10,True);t.put(b,1)
    for a in (-1,1):
        t=s.sub(15.931*a,31.835)
        g=Mesh()
        for j in range(14):
            z=3.214+2.898*cos(j*.36+a)
            cap(g,68,COPPER,(j-6.5)*.541,.0,.0,.137,.352,z+1.537)
            cap(g,66,ICE if a>0 else PINK,(j-6.5)*.541,-.218,.0,.041,.097,z+1.437)
        t.put(g,1)
        border(t.sub(.0,-1.514),5.233,1.861,1,bushes=True,glow=True)
        for hours in (EVENING,NIGHT):
            for j in range(5):
                spot(s,(1.611+.26*cos(j*4.33))*a,10.76+j*2.471,89.+28*a,-1,.027,hours,0 if j%2 else TALK)
        v=s.sub(6.158*a,3.676)
        border(v,3.92,1.943,0,bushes=True,glow=False)
        v.plant(11,.0,.0,.251,3.97,.0,1)
