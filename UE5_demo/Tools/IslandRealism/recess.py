"""Public entrance, changing benches and spectator seating for Nanbu court."""
from workshed import *
from visitors import TALK
from math import sqrt

SEA=(.041,.157,.193)
PAPAYA=(.709,.187,.044)
LEMON=(.887,.653,.072)
ICE=(.721,.765,.702)
HARDWOOD=(.622,.388,.191)
PIPING=(.043,.046,.042)

@lru_cache(maxsize=2)
def ball(k):
    b=Mesh()
    r=.120
    n=16
    def point(j,a):
        sc=sqrt(max(0.,1.-j*j))*r
        return (sc*cos(a),sc*sin(a),j*r)
    start=b.start(34)
    for j in range(10):
        v,w=-cos(j*pi*.1),-cos((j+1)*pi*.1)
        for i in range(n):
            u,t=i*2*pi/n,(i+1)*2*pi/n
            ring=[point(v,u),point(v,t),point(w,t),point(w,u)]
            if not j:del ring[1]
            if j==9:del ring[2]
            b.face(34,PAPAYA if k==0 else OXIDE,ring)
    b.curve(34,start)
    for mode in range(4):
        def seam(a):
            if mode==0:return (.12*cos(a),.12*sin(a),.0)
            if mode==1:return (.0,.12*cos(a),.12*sin(a))
            off=(1 if mode==2 else -1)*(.071+.018*cos(2*a))
            y=sqrt(.0144-off*off)
            return (off,y*cos(a),y*sin(a))
        for j in range(19):
            tube(b,34,PIPING,seam(j*2*pi/19),seam((j+1)*2*pi/19),.003,4)
    return b

def kit(t):
    g=Mesh();d=Mesh()
    for a in (-1,1):
        x=.901*a
        for b in (-1,1):
            y=.281*b
            tube(g,68,BRUSH,(x,y,.117),(x,y,1.463),.021,6)
            tube(d,69,RAIL,(x-.021,y,.084),(x+.027,y,.084),.076,8)
            box(d,68,BRUSH,x,y,.161,.083,.097,.13)
        tube(g,68,BRUSH,(x,-.278,1.462),(x,.28,1.462),.026,7)
    for row in range(3):
        z=.291+row*.38
        for a in (-1,1):
            y=.099*a
            tube(g,68,SEA,(-.908,y,z),(.909,y,z),.024,6)
            tube(d,68,BRUSH,(-.904,.277*a,z+.118),(.902,.277*a,z+.118),.013,6)
            for x in (-.9,.9):tube(g,68,SEA,(x,-.296,z),(x,.296,z),.024,5)
        for j in range(6):
            if row*6+j in (6,14,15,17):continue
            t.sub((j-2.5)*.276,.0,z+.106,3.76*j+.73*row).put(ball((j+row)%2),3)
    place(t,(g,d),1)
    footprint(t,.0,.0,2.047,.913,0)

def board(t):
    g=Mesh();d=Mesh()
    box(g,68,PIPING,.0,.0,.0,6.386,.266,2.195)
    for a in (-1,1):
        box(g,68,BRUSH,a*3.183,-.044,.0,.048,.252,2.294)
        box(g,68,BRUSH,.0,-.044,a*1.11,6.423,.252,.049)
        box(g,69,SEA,a*2.093,-.144,.0,1.719,.04,1.872)
        named(t.sub(-2.101*a,-.216,.672),'南 埠' if a<0 else '榕 河',1.353,.401,'#183b47',material=68,style='plain')
    named(t.sub(.0,-.212,-.79),'第 三 节     /     PERIOD  3',1.971,.356,'#10171c',material=68,style='plain')
    # This end of the hall faces local -Y. Its screen-right vector
    # runs along -X, including for the individual seven-segment bars.
    for x,text,c,r in ((-2.101,'37',(.891,.162,.048),.419),(2.101,'32',LEMON,.419),(.0,'0642',ICE,.281)):
        z=-.168 if x else .231
        for j,char in enumerate(text):
            xx=x+(j-(len(text)-1)*.5)*r*1.54
            if not x:xx+=.078 if j>=2 else -.078
            seg=('abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abfgcd')[int(char)]
            for m,a,h in [('a',0,1),('b',1,.5),('c',1,-.5),('d',0,-1),('e',-1,-.5),('f',-1,.5),('g',0,0)]:
                box(d,66 if m in seg else 68,c if m in seg else FELT,-xx-.572*r*a,-.182,z+h*r,
                    r*(.155 if a else 1.02),.034,r*(.854 if a else .141))
    for a in (-1,1):box(d,66,ICE,.0,-.181,.242+.131*a,.057,.034,.062)
    t.put(g,11);t.put(d,1)

def bleachers(t,k):
    # Short banks in three colours, with breaks to enter from either end.
    g=Mesh();d=Mesh()
    for row in range(3):
        y=.747*row;z=.371*row
        cap(g,0,GRANITE,.0,y,-.033,6.456,.733,.081+z)
        for j in range(11):
            x=(j-5)*.571
            colour=(SEA,RESCUE,MARINE,SEA,SEA)[(j//3+k+row)%5]
            cap(g,68,RIVET,x,y,z+.051,.084,.139,.35)
            box(g,69,colour,x,y,z+.427,.524,.452,.075)
            box(g,69,colour,x,y+.227,z+.628,.512,.058,.416)
            for a in (-1,1):box(d,69,colour,x+a*.244,y,z+.466,.042,.406,.069)
            box(d,68,RAIL,x,y+.193,z+.749,.135,.012,.039)
            box(d,69,ICE,x,y+.184,z+.747,.093,.009,.011)
        box(d,59,LEMON,.0,y-.333,z+.057,6.386,.068,.01)
        box(d,68,RIVET,.0,y-.164,z+.232,6.077,.074,.068)
    t.put(g,10,True);t.put(d,1)
    footprint(t,.0,.714,6.677,2.316,0)
    for j in range(k%3+1):
        spot(t,-1.704+j*.571,-.059,-91.,(19,4,18)[j],.019,(9,18),SEATED if k%3==0 else CHAT)
    t.scene.stats['gym_seats']+=33

def stadium(p):
    t=p.sites[1][1].sub(59.,-16.)
    # Restore free floor, retain the two basket posts and walls.
    footprint(t,.0,.0,22.611,35.411,2,1,1)
    for a in (-1,1):
        footprint(t,.0,18.538*a,3.073,3.543,3,1,1)
        footprint(t,.0,14.482*a,1.148,1.131,0)
        edge=t.sub(9.658*a,.0,.0,-a*pi*.5)
        for j in range(3):bleachers(edge.sub((j-1)*8.447,.0,.016),j+int(a)+1)
        for y in (-15.628,15.628):
            kit(t.sub(10.716*a,y,.039,-a*pi*.5))
        # Acoustic strips above the padded run-off zone at each end.
        end=t.sub(.0,a*18.295,.0,.0 if a>0 else pi)
        d=Mesh();g=Mesh()
        for side in (-1,1):
            for j in range(10):
                x=side*(2.552+j*.967)
                box(g,34,SEA if j%4 else MARINE,x,-.031,1.012,.954,.137,1.956)
                box(g,69,ICE,x,.0,2.161,.97,.044,.333)
                for n in range(5):
                    box(d,6,tint(HARDWOOD,.75+.194*cos(1.43*(j*5+n))),x-.382+n*.193,-.04,4.739,.143,.116,4.766)
            named(end.sub(side*6.892,-.171,3.413),'南埠学校   /   运动社' if side<0 else '友谊赛   •   校际联赛',4.276,.721,'#16404e',material=68,style='plain')
        end.put(g,11);end.put(d,1)
    board(t.sub(.0,17.841,5.567))
    named(t.sub(.0,-18.265,4.068,pi),'安全出口     /     EXIT',2.321,.478,'#135331',style='plain',material=68)
    bench(t.sub(5.741,-17.216,.039,pi),0,2)
    spot(t,-4.633,-2.362,31.,19,.038,(9,17),TALK)
    spot(t,-3.571,-1.542,213.,18,.038,(9,17))
    walk(t,7.947,-9.117,7.974,7.182,.038,4,(7,17))
    t.sub(-4.43,-1.834,.153,-.72).put(ball(0),3)
    sound(t,'Practice',2.736,-6.218,1.121,26.7,.547,8.,(8,18),gap=(18.,45.))
    sound(t,'Duct',-8.72,4.747,6.742,24.7,.092,pitch=1.183)
    landmark(t,'南埠学校体育馆',.041,-20.69,.043)
    measured_path(t,'garden_gym',[(.0,-24.884,.042),(.0,-17.309,.033),(2.271,-15.649,.052),
                    (2.263,15.724,.058),(.0,17.215,.033),(.0,20.726,.047)],True)
    measured_path(t,'garden_bleachers',[(-8.719,.0,.052),(8.708,.0,.047)],True)
