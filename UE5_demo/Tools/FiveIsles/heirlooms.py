"""Small keepsakes over the wainscot and alternative arrangements in
back rooms. All surfaces face the actual partition rather than a window.
"""
from math import sin,cos,pi
from forms import (Shape,srgb,tone,BRASS,BRONZE,BLACK,ASH,WHITE,MIST,CREAM,
                   DARK,NUT,CEDAR,TEAL,PAPER,PLUM,GREY,LEAF,DENIM)
from rooms import light,pieces
from joinery import FABRIC,WOOD

INKS=[
    ('dde8df','687f87','374b58','202c39','d28f68'),
    ('d9c8b2','bd8764','865141','47373b','ffe7ab'),
    ('f1e2bd','8f9f85','42696c','224448','c35f42'),
    ('c2d4dd','709fa7','2f6566','1f4542','faf4ca'),
    ('d9af90','9d745f','784742','383240','e3d2a9'),
    ('ead2ae','b7ad83','627256','293e2b','da7b42')
]

def landscape(v):
    # Three registered ink runs, a different ridge and a setting sun.
    a=Shape();c=[srgb(x) for x in INKS[v%6]]
    wood=WOOD[(v+1)%5]
    w=1.513;h=.961
    a.block(-87,wood,.0,.0,.0,w,.061,h)
    a.block(-96,WHITE,.0,-.037,.0,w-.052,.029,h-.054)
    a.block(-96,c[0],.0,-.055,.0,1.326,.013,.756)
    a.pole(-96,c[4],(.266*(-1)**v,-.056,.146),(.266*(-1)**v,-.064,.146),.137,n=17)
    for j in range(3):
        def height(t):
            wave=sin(4.771*t+.461*v+j*.614)+.32*cos(15.521*t-.931*v+j*1.121)+.16*sin(37.887*t+v*.993)
            return (.139-.031*j)*wave+.018-.099*j
        for i in range(22):
            x=.059*(i-11);u=x+.059
            y=-.067-.004*j
            a.face(-96,c[j+1],[(x,y,-.377),(u,y,-.377),(u,y,height(u)),(x,y,height(x))])
    for s in (-1,1):
        a.block(-87,tone(wood,.674),.0,-.047,s*.469,w,.059,.049)
        a.block(-87,tone(wood,.674),s*.733,-.047,.0,.048,.059,h)
    return a

def calendar(v):
    a=Shape()
    c=FABRIC[(v+2)%8]
    a.block(-87,NUT,.0,.0,.0,.626,.049,.934)
    a.block(-96,PAPER,.0,-.034,.0,.584,.033,.895)
    a.block(-96,c,.0,-.054,.231,.584,.021,.414)
    a.pole(-96,CREAM,(.0,-.064,.219),(.0,-.074,.219),.146,n=16)
    a.strut(-96,c,(-.116,-.08,.151),(.021,-.08,.323),.019,.061)
    a.strut(-96,c,(-.031,-.08,.317),(.094,-.08,.14),.019,.059)
    for j in range(5):
        for k in range(7):
            if j==4 and k>v%4:continue
            col=PLUM if k>=5 else DARK
            x=(k-3)*.074;z=-.063-j*.076
            if j*7+k==7+2*v:
                a.pole(-96,srgb('a74732'),(x,-.062,z),(x,-.074,z),.034,n=12)
            else:a.block(-96,col,x,-.059,z,.032,.014,.026)
    a.block(-90,BRASS,.0,-.039,.45,.698,.07,.043)
    return a

def dial(v):
    a=Shape()
    c=WOOD[v%5]
    a.pole(-87,c,(.0,.04,.0),(.0,-.067,.0),.377,n=28)
    a.pole(-89,CREAM,(.0,-.066,.0),(.0,-.092,.0),.329,n=28)
    for j in range(12):
        t=pi*j/6
        a.strut(-91,DARK,(sin(t)*.259,-.096,cos(t)*.259),(sin(t)*.302,-.096,cos(t)*.302),.012,.017)
    for j in range(2):
        t=(v*1.738-.717 if j else v*.686+.379)
        r=.234 if j else .179
        a.strut(-91,DARK,(.0,-.113,.0),(sin(t)*r,-.113,r*cos(t)),.024)
    a.pole(-90,BRASS,(.0,-.09,.0),(.0,-.122,.0),.028,n=10)
    return a

def reminder(v):
    a=Shape()
    a.block(-87,NUT,.0,.0,.0,1.274,.049,.848)
    a.block(-96,CEDAR,.0,-.04,.0,1.208,.039,.782)
    for j in range(6):
        x=(j%3-1)*.374;z=(j//3-.5)*.361
        a.block(-96,CREAM if j!=v%6 else FABRIC[(v+3)%8],x,-.062,z,.307,.019,.254)
        a.pole(-90,BRASS,(x,-.064,z+.09),(x,-.111,z+.09),.021,n=6)
        for i in range(3):a.block(-96,GREY,x-.017,-.076,z+.017-.041*i,.174+.051*(i%2),.011,.012)
    return a

def on_wall(p,u,v,y,span,height=1.737):
    if span<.949:return
    names=[landscape,landscape,calendar,dial,reminder]
    if span<1.453:names=[calendar,dial]
    sew=names[v%len(names)]
    j=(v//2+p.key)%6
    n=.083 if sew is dial else .077
    scale=min(1.,span/1.68) if sew in (landscape,reminder) else .948
    p.model(('road.print',sew.__name__,j),lambda:sew(j),u,y-n,height,.0,13,
            hard=False,dry=True,size=(scale,1.,scale))

def transverse(p,w,d,role,v):
    # A wall-hugging day bed by the side window. The centre stays open
    # for the dressing stool, the clear entrance and the far writing table.
    side=-1 if v%2 else 1
    x=side*(w*.5-1.381)
    z=d-(1.648 if role in ('grand','queen') else 1.334)
    pieces(p,[(role,x,z,-side,v),('.nightstand',side*(w*.5-.619),z-1.482,-side,v+1)])
    opposite=-side*(w*.5-.652)
    if w>=5.232:
        pieces(p,[('desk',opposite,d-1.588,side,v),('bent',opposite+.889*side,d-1.621,-side,v+2)])
    else:pieces(p,[('case',opposite,d-1.231,side,v)])
    if d>=5.927:
        pieces(p,[('coat',opposite,1.477,side,v),('club',side*(w*.5-.962),1.538,-side*1.224,v+1)])
    if w>6.19:
        pieces(p,[('bench',-side*.369,d-.678,0,v)])
    light(p,.0,d*.529,3.058,'lamp' if v%2 else 'pendant')
    p.checkpath('daybed'+str(p.unit.key)+'_'+str(round(p.p[2])),[(.0,.836,.0),(.0,z-1.693,.0)])


def side_table(v):
    # Occupies the same 1.2 x 0.72 m return as the breakfast bar. In a
    # narrow apartment a baker's cart or a writing shelf leaves the passage
    # around the cooker clear. Everything sits on the serving board.
    from joinery import drink
    from hearth import jar
    a=Shape()
    oak=WOOD[(v+3)%6]
    metal=(BRONZE,DARK,TEAL)[v%3]
    wheels=v%2
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*.518,sy*.259
            if wheels:
                a.pole(91,DARK,(x,y-.036,.077),(x,y+.036,.077),.077,n=12)
                a.block(-91,metal,x,y,.147,.122,.13,.081)
            a.block(91,metal,x,y,.496 if wheels else .429,.059,.059,.743 if wheels else .854)
        a.block(-91,metal,sx*.518,.0,.874,.072,.591,.064)
    a.block(87,oak,.0,.0,.869,1.195,.724,.079)
    if wheels:
        a.block(87,oak,.0,.0,.233,1.121,.645,.054)
        for j in range(3):
            jar(a,-.33+j*.296,.013,.261,v+j,True)
        for s in (-1,1):
            a.block(91,metal,s*.551,.0,.954,.039,.631,.13)
            a.block(-91,metal,s*.551,.0,1.019,.058,.691,.051)
        a.block(-97,FABRIC[v%7],-.194,.0,.913,.511,.642,.015)
        for j in range(2):drink(a,-.248,.134-.242*j,.924,j+1)
        a.drum(-89,CREAM,.212,.012,.909,.187,.094,14,.227)
        for j in range(4):
            a.globe(-117,(PLUM,LEAF,CEDAR,BRONZE)[j],(.213+.107*cos(j*1.571),.114*sin(j*1.571),1.022),.081,n=8,rows=4)
    else:
        a.block(87,oak,.0,.0,.759,1.079,.568,.178)
        a.block(-87,tone(oak,.79),.0,-.299,.761,.983,.04,.14)
        a.block(-90,BRASS,.0,-.327,.766,.147,.029,.023)
        a.block(-96,FABRIC[(v+1)%7],.0,-.031,.914,.846,.423,.012)
        for j in range(4):
            a.block(-96,tone(PAPER,.92+j*.023),.069,-.031,.923+j*.006,.364,.289,.006,.097*j-.15)
        a.strut(-87,DARK,(.16,-.144,.95),(.299,-.031,.95),.019)
        for j in range(4):
            a.block(-96,FABRIC[(v+j)%7],-.287,.087,.94+j*.062,.247,.294,.054,.171*j-.113)
        drink(a,.386,.066,.911,3)
    return a
