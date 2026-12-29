"""Low-entry B1 service bus. Door leaves and wheels move in vehicle space."""
from citywork import *
from rolling import RUBBER,BLACKOUT,BRUSH,GLOW,SEA,OYSTER,chair

BAY=(3.912,-.646)
AXLES=(2.004,-3.831)
FLOOR=.376
VIOLET=(.086,.087,.232)
PEEL=(.856,.314,.05)
TEAL=(.021,.267,.258)
IVORY=(.716,.732,.689)
DASH=(.066,.071,.068)
NAVY=(.038,.075,.103)
STOPRED=(.693,.054,.034)

def wheel(g,x=0.,y=0.,z=0.,side=1):
    def at(v):return x,y+v*side,z
    # Rolled tyre shoulders, rim, hub cap, bolts and ventilation slots.
    rings=[(.384,-.153),(.443,-.121),(.462,-.083),(.462,.083),(.443,.121),(.392,.144),(.291,.153)]
    start=g.start(59)
    for (r,v),(r1,v1) in zip(rings,rings[1:]):
        for k in range(20):
            def pt(k,r,d):
                a=2*pi*k/20
                return x+r*cos(a),y+d*side,z+r*sin(a)
            quad=[pt(k,r,v),pt(k,r1,v1),pt(k+1,r1,v1),pt(k+1,r,v)]
            g.face(59,RUBBER,quad if side>0 else quad[::-1])
    g.curve(59,start)
    tube(g,9,DASH,at(-.154),at(-.135),.398,16)
    tube(g,20,ZINC,at(.093),at(.155),.309,18,.278)
    tube(g,9,IRON,at(.154),at(.161),.244,18)
    tube(g,20,ALLOY,at(.159),at(.193),.164,13,.116)
    for j in range(9):
        a=2*pi*j/9
        for r,v,t,c in ((.203,.167,.032,BLACK),(.107,.196,.015,IRON)):
            dx=r*cos(a);dz=r*sin(a)
            tube(g,9,c,(x+dx,y+side*(v-.023),z+dz),(x+dx,y+side*v,z+dz),t,6)

def bus_seat(g,x,y,c,step=0.):
    # Front-facing moulded seat, reinforced textile insert and head grab.
    z=FLOOR+step
    box(g,20,ZINC,x,y,z+.211,.077,.164,.415)
    cap(g,59,BLACKOUT,x,y,z+.383,.492,.464,.063)
    cap(g,59,c,x+.012,y,z+.443,.454,.443,.063)
    g.beam(59,BLACKOUT,(x-.19,y,z+.421),(x-.301,y,z+1.169),.471,.109,(0,1,0))
    g.beam(59,c,(x-.14,y,z+.493),(x-.244,y,z+1.132),.392,.079,(0,1,0))
    for a in (-1,1):
        tube(g,59,YELLOW,(x-.294,y+a*.163,z+1.127),(x-.327,y+a*.163,z+1.263),.024,6)
    tube(g,59,YELLOW,(x-.327,y-.176,z+1.263),(x-.327,y+.176,z+1.263),.023,6)

def leaf(g,sign,livery):
    for center in BAY:
        x=center+.33*sign
        cap(g,59,livery,x,1.247,.341,.658,.069,.293)
        box(g,19,GLASS,x,1.241,1.529,.581,.016,1.725)
        for v in (-.296,.296):box(g,20,BLACKOUT,x+v,1.247,1.496,.071,.069,1.977)
        for z in (.657,1.287,2.402):box(g,20,BLACKOUT,x,1.247,z,.666,.074,.078)
        box(g,59,YELLOW,x,1.195,1.288,.598,.049,.036)

def body(p,g,key=0,detail=True):
    paint=(TEAL,VIOLET,PLUM)[key%3]
    accent=(PEEL,YELLOW,JADE)[key%3]
    cap(g,20,IRON,0,0,.162,11.34,1.867,.193)
    cap(g,59,DASH,0,0,.329,11.403,2.492,.047)
    box(g,59,IVORY,0,0,2.698,11.45,2.394,.177)
    box(g,9,BRUSH,-1.426,0,2.877,5.347,1.852,.25)
    for i in range(15):box(g,20,IRON,-3.84+i*.214,0,3.004,.101,1.437,.041)
    box(g,20,BRUSH,2.63,0,2.855,1.773,1.537,.161)
    for sign in (-1,1):
        y=sign*1.217
        g.beam(59,IVORY,(-5.668,y,2.669),(5.61,y,2.669),.172,.163,(0,1,sign))
        box(g,59,paint,0,y,2.547,11.351,.139,.174)
        # Riveted skirt with arched wheel cut-outs.
        gaps=[(x-.535,x+.535) for x in AXLES]
        if sign>0:gaps.extend((x-.661,x+.661) for x in BAY)
        t=-5.693
        for a,b in sorted(gaps)+[(5.691,5.691)]:
            if a>t:
                x=(t+a)*.5
                cap(g,59,paint,x,y,.254,a-t,.099,.741)
                cap(g,59,IVORY,x,y,.795,a-t,.106,.246)
                box(g,59,accent,x,y,.732,a-t,.112,.075)
                box(g,9,BLACKOUT,x,y,.284,a-t,.111,.073)
                box(g,9,ASH,x,y,.868,.016,.107,.33)
            t=b
        for x in AXLES:
            for j in range(11):
                a=pi*j/11;t=pi*(j+1)/11
                def rim(u,r):return np.array((x+r*cos(u),sign*1.279,.461+r*sin(u)))
                v=rim(a,.512);w=rim(t,.512)
                g.beam(59,BLACKOUT,v,w,.073,.068,(0,1,0))
                g.face(59,paint,[v,w,(w[0],w[1],1.048),(v[0],v[1],1.048)],normal=(0,sign,0))
            cap(g,59,DASH,x,sign*.942,FLOOR,1.07,.588,.612)
        # Continuous glazing is divided into sliding quarterlights.
        edges=[(-5.659,-1.309,3),(.017,3.251,2),(4.571,5.656,1)] if sign>0 else [(-5.67,3.922,6),(3.922,5.655,1)]
        for a,b,n in edges:
            step=(b-a)/n
            for j in range(n):
                x=a+(j+.5)*step
                box(g,19,GLASS,x,y,1.738,step-.055,.021,1.376)
                for z in (1.087,2.39):box(g,20,BLACKOUT,x,y,z,step,.108,.134)
                box(g,9,BLACKOUT,x,y,2.073,step,.077,.061)
                box(g,9,BLACKOUT,x,y,2.225,.049,.063,.293)
                for h in (-1,1):box(g,20,BLACKOUT,x+h*(step*.5-.033),y,1.741,.071,.139,1.414)
        for x in (-5.66,5.648):
            box(g,59,paint,x,sign*1.19,1.398,.176,.176,2.31)
            box(g,12,YELLOW,x*.945,y*1.043,.538,.169,.032,.094)
        # Mirror arms and pods.
        tube(g,9,BLACK,(5.412,y,2.341),(5.911,sign*1.547,2.279),.041,7)
        tube(g,9,BLACK,(5.908,sign*1.547,2.28),(5.908,sign*1.547,1.96),.032,6)
        box(g,9,BLACKOUT,5.913,sign*1.547,1.856,.114,.211,.368)
        box(g,20,ZINC,5.853,sign*1.547,1.856,.022,.167,.324)
        # Low beam clusters and rear brake stacks.
        for h in range(3):
            box(g,59,BLACKOUT,-5.731,sign*1.009,.551+h*.186,.091,.271,.188)
            box(g,12,STOPRED if h!=2 else YELLOW,-5.786,sign*1.009,.558+h*.186,.042,.222,.14)
        box(g,9,BLACKOUT,5.762,sign*.912,.674,.086,.459,.216)
        for h in (-.093,.093):
            tube(g,12,MILK,(5.787,sign*(.903+h),.673),(5.84,sign*(.903+h),.673),.086,9)
        box(g,12,LAMP,0,sign*.646,2.599,10.718,.122,.044)
        tube(g,59,YELLOW,(-5.138,sign*.514,2.257),(3.166,sign*.514,2.257),.024,7)
        for x in (-4.526,-2.776,-1.431,.127,1.373,3.091):
            tube(g,59,YELLOW,(x,sign*.514,FLOOR),(x,sign*.514,2.633),.022,8)
    cap(g,59,paint,5.688,0,.273,.137,2.47,.834)
    cap(g,20,IRON,5.749,0,.227,.182,2.491,.193)
    for z in (.502,.573,.644):box(g,9,BLACKOUT,5.77,0,z,.037,1.036,.032)
    g.beam(19,GLASS,(5.696,0,1.06),(5.633,0,2.358),2.264,.024,(0,1,0))
    for sign in (-1,1):
        g.beam(9,BLACK,(5.781,sign*.321,1.054),(5.738,sign*.888,1.423),.026,.026,(1,0,0))
        g.beam(9,BLACK,(5.738,sign*.332,1.411),(5.738,sign*1.003,1.423),.024,.033,(1,0,0))
    cap(g,59,paint,-5.656,0,.169,.146,2.384,1.636)
    box(g,19,GLASS,-5.638,0,2.033,.024,2.248,.706)
    for j in range(5):box(g,20,IRON,-5.739,0,.919+.085*j,.049,1.456,.054)
    label=('B1    中央车站   —   新港街','K6    城际快线','K3    西岭客运')[key%3]
    for sign in (-1,1):
        box(g,59,BLACKOUT,sign*5.65,0,2.457,.156,2.313,.391)
        p.atlas.label(g,label,(5.738*sign,0.,2.449),2.151,.331,'#121b1c','#ffb837',(sign,0,0),'plain')
        box(g,59,YELLOW,5.85*sign,0,.357,.024,.566,.157)
        p.atlas.label(g,('澜 A · 3172','澜 A · 6710','澜 A · 3067')[key%3],(5.871*sign,0,.357),.549,.145,'#d5870f','#171721',(sign,0,0),'plain')
        p.atlas.label(g,'澜 湾 公 交     /     LANWAN BUS',(-2.578,sign*1.274,.889),2.243,.193,'#144c4a','#fffbda',(0,sign,0),'plain')
    for x in BAY:
        box(g,59,YELLOW,x,1.086,.397,1.31,.231,.033)
        for a in (-1,1):
            box(g,20,BLACKOUT,x+a*.682,1.21,1.442,.058,.109,2.034)
            tube(g,59,YELLOW,(x+a*.732,.891,.367),(x+a*.732,.891,2.586),.027,7)
    # Driver, passenger information, card reader and wheelchair bay.
    box(g,59,DASH,5.261,-.742,.912,.619,.914,.343)
    box(g,20,BLACK,5.033,-.688,1.031,.248,.462,.143)
    tube(g,9,IRON,(4.892,-.697,.43),(4.899,-.697,1.086),.047,9)
    ring=[(4.862+.113*cos(a),-.697+.203*sin(a),1.087+.162*cos(a)) for a in np.linspace(0,2*pi,13)]
    for a,b in zip(ring,ring[1:]):tube(g,59,RUBBER,a,b,.017,7)
    bus_seat(g,4.38,-.693,DASH,.006)
    cap(g,19,GLASS,3.955,-.687,FLOOR,.037,.962,1.818)
    cap(g,20,IRON,3.926,-.178,FLOOR,.095,.093,1.862)
    cap(g,59,YELLOW,3.926,-.178,1.338,.183,.217,.269)
    box(g,59,NAVY,3.833,-.178,1.478,.015,.164,.141)
    box(g,9,BLACKOUT,3.654,0.,2.417,.17,1.472,.341)
    p.atlas.label(g,label,(3.561,0.,2.417),1.294,.294,'#182524','#ffb837',(-1,0,0),'plain')
    for x in (-4.764,-2.423,-1.594,-.776,.021,.786,2.931):
        for sign in (-1,1):
            if sign>0 and -1.6<x<.1:continue
            bus_seat(g,x,.907*sign,TEAL if x<0 else VIOLET)
    for x in (-3.894,1.922):
        for sign in (-1,1):bus_seat(g,x,.913*sign,VIOLET,.61)
    if detail:
        for j in range(8):
            x=-2.384+.773*j
            for a in (-1,1):
                y=a*.516
                tube(g,59,BLACK,(x,y,2.263),(x,y,2.087),.023,7)
                for m,n in [(-.088,.088),(.088,-.088)]:
                    tube(g,59,PEEL,(x,y,2.091),(x+m,y,1.949),.017,7)
                tube(g,59,PEEL,(x-.089,y,1.946),(x+.089,y,1.946),.017,7)
def models(p):
    p.transit_finish=True
    s=Local(p,(0.,0.,0.),0.)
    g=Mesh();body(p,g);s.put(g,86)
    for j,a in enumerate((-1,1)):
        g=Mesh();leaf(g,a,TEAL);s.put(g,87+j)
    g=Mesh();wheel(g);s.put(g,89)
    p.transit_finish=False

def parked(s,key=1):
    p=s.scene
    g=Mesh();body(p,g,key,False)
    paint=(TEAL,VIOLET,PLUM)[key%3]
    for a in (-1,1):
        leaf(g,a,paint)
        for x in AXLES:wheel(g,x,1.097*a,.46,a)
    p.transit_finish=True
    s.put(g,11)
    p.transit_finish=False
    # Hidden, full-height body hull keeps the glazing and wheel openings
    # visible while closing the interior of the parked long-distance coach.
    g=Mesh();cap(g,32,IRON,0.,0.,.171,11.173,2.369,2.443)
    s.put(g,21,True)
    footprint(s,0,0,11.92,2.61,0)

