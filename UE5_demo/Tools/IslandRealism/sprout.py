"""A fenced preschool wrapping a low playground on the east side of Mingwan."""
from publicworks import *
from marine import ring
from capepower import profile

PECAN=(.518,.327,.147)
VINE=(.107,.327,.176)
CARAMEL=(.689,.231,.048)
FOAM=(.371,.627,.584)
SALMON=(.819,.247,.173)
CORN=(.973,.613,.079)
CERULEAN=(.083,.312,.513)
CHALK=(.788,.791,.681)
RUBBER=(.241,.102,.068)
SEA=(.051,.262,.294)
COLORS=[CERULEAN,SALMON,CORN,VINE,FOAM]

@lru_cache(maxsize=4)
def desks(k):
    g,b=Mesh(),Mesh()
    tube(g,6,BEIGE,(.0,.0,.557),(.0,.0,.621),.761,15)
    for j in range(4):
        angle=j*pi/2.
        x,y=cos(angle),sin(angle)
        tube(g,68,BRUSH,(x*.519,y*.519,.0),(x*.386,y*.386,.58),.027,6)
        tube(g,69,COLORS[(j+k)%5],(x*.983,y*.983,.291),(x*.983,y*.983,.356),.204,9)
        for a in (-1,1):
            for q in (-1,1):
                tube(b,6,PECAN,(x*.983+.159*a,y*.983+.159*q,.0),(x*.983+.119*a,y*.983+.119*q,.322),.023,5)
        box(b,59,CHALK,x*.429,y*.429,.627,.227,.276,.011)
        for i in range(4):
            box(b,69,COLORS[(j+i)%5],x*.433+.04*sin(2.23*i),y*.421+.054*cos(i*1.23),.637,.027,.039,.003)
    tube(b,69,FOAM,(.0,.0,.623),(.0,.0,.761),.094,8,.104)
    for i in range(9):
        a=i*2.39
        tube(b,69,COLORS[i%5],(.04*cos(a),.04*sin(a),.74),(.118*cos(a),.117*sin(a),.925+.025*sin(i)),.011,5)
    return g,b

@lru_cache(maxsize=5)
def bins(k):
    g,d=Mesh(),Mesh()
    cap(g,6,PECAN,.0,.0,.0,2.887,.418,.098)
    for i in range(6):
        x=-1.392+i*.559
        cap(g,6,MAGNOLIA,x,.0,.0,.049,.432,1.363)
        if i==5:continue
        for j in range(3):
            z=.098+j*.406
            c=COLORS[(k+i+4*j)%5]
            cap(d,69,tint(c,.846),x+.277,-.024,z,.476,.368,.346)
            box(d,6,PECAN,x+.277,.0,z+.377,.527,.427,.053)
            box(d,68,RAIL,x+.277,-.209,z+.228,.121,.022,.042)
            box(d,22,CHALK,x+.277,-.213,z+.112,.191,.027,.081)
    return g,d

def classroom(t,k):
    g,b=Mesh(),Mesh()
    # Each classroom has a little art corner, cubbies, a display rail and
    # a low door to the sheltered outdoor walk, away from the street gate.
    for j in range(3):
        for a in (-1,1):
            x=3.301*a
            y=2.329+3.207*j
            q=t.sub(x,y)
            body,props=desks((j+k+int(a))%4)
            q.put(body,10,True);q.put(props,3)
            footprint(q,.0,.0,2.294,2.188,0)
    for a in (-1,1):
        for i in range(2):
            q=t.sub(5.831*a,3.321+i*4.094,.0,-a*.5*pi)
            u,v=bins((3*i+k)%5)
            q.put(u,10,True);q.put(v,1)
        box(b,6,BEIGE,4.558*a,10.926,1.314,2.734,.058,1.417)
        for i in range(6):
            x=4.551*a-.93+.368*i
            z=1.062+(i%2)*.309
            box(b,59,CHALK,x,10.889,z,.337,.031,.452)
            for j in range(3):
                tube(b,69,COLORS[(i+j+1)%5],(x+.067*sin(j*2.),10.858,z+.091*cos(j*2.)),
                       (x+.067*sin(j*2.),10.831,z+.091*cos(j*2.)),.054,6)
    box(g,6,PECAN,.0,10.893,1.346,4.739,.174,1.992)
    box(b,59,(.049,.162,.092),.0,10.782,1.346,4.519,.074,1.791)
    for n in range(9):
        a=n*.69813
        tube(b,59,CORN,(.941+.34*cos(a),10.721,1.551+.34*sin(a)),(.941+.221*cos(a),10.721,1.551+.221*sin(a)),.014,4)
    tube(b,59,CORN,(.941,10.743,1.551),(.941,10.719,1.551),.16,15)
    for i in range(3):
        x=-1.773+.776*i
        b.face(59,FOAM,[(x-.512,10.731,.862),(x,10.731,1.339+.408*sin(i)),(x+.516,10.731,.859)],normal=(0,-1,0))
    box(g,4,BEIGE,.0,10.674,.456,4.879,.376,.072)
    t.put(g,10,True);t.put(b,1)
    spot(t,1.597,9.177,-104.,18 if k else 3,.012,(7,17),TALK)
    walk(t,-1.339,3.149,-1.482,8.273,.018,19,(8,16))
    measured_path(t,'preschool_room%d'%k,[(.0,-3.026,-.021),(.0,.671,.037),(.0,9.23,.021)])
    t.scene.stats['kindergarten_places']+=24

@lru_cache(maxsize=4)
def playtower(k):
    g,b=Mesh(),Mesh()
    h=1.247+.28*k
    for x in (-.796,.796):
        for y in (-.819,.819):
            tube(g,69,CERULEAN,(x,y,-.06),(x,y,h+1.813),.079,10)
            tube(b,68,ALLOY,(x,y,.027),(x,y,.23),.089,7)
            tube(b,69,CORN,(x,y,h+1.282),(x,y,h+1.381),.093,8)
        for j in range(9):
            a=-.743+j*.189
            tube(b,69,COLORS[(j+k)%5],(x,a,h+.049),(x,a,h+1.073),.034,7)
        tube(g,69,CORN,(x,-.79,h+1.07),(x,.79,h+1.07),.057,9)
    cap(g,6,PECAN,.0,.0,h-.17,1.789,1.811,.211)
    profile(b,69,SALMON if k else VINE,[(.012,h+2.77),(1.298,h+1.713),(1.331,h+1.657),(1.276,h+1.611),(.091,h+2.66)],8)
    return g,b

def playground(s):
    # A continuous climb from low cedar treads to the enclosed bridge.
    # The second tower faces the slide. The risers end within the rails.
    g,b=Mesh(),Mesh()
    for j in range(2):
        a,d=playtower(j)
        t=s.sub(.0,4.993*j)
        t.put(a,10,True);t.put(d,1)
    for i in range(8):
        y=-3.319+i*.326
        cap(g,6,PECAN,.0,y,-.018,1.382,.346,.174+.16*i)
    for a in (-1,1):
        x=a*.644
        tube(g,69,CERULEAN,(x,-3.43,1.063),(x,-.87,2.213),.047,8)
        for j in range(7):
            y=-3.261+j*.399
            tube(b,69,CORN,(x,y,.142+j*.188),(x,y,1.168+j*.179),.033,6)
    g.beam(4,BEIGE,(.0,.822,1.22),(.0,4.184,1.483),1.531,.176,(1.,0.,0.))
    for a in (-1,1):
        x=.721*a
        tube(g,69,SEA,(x,.681,2.242),(x,4.319,2.549),.061,7)
        for i in range(17):
            y=.879+.201*i
            z=1.258+.017*i
            tube(b,69,COLORS[(i+2)%5],(x,y,z),(x,y,z+.974),.041,7)
    points=[(5.828,1.559),(6.382,1.491),(8.583,.298),(9.117,.157),(9.77,.182)]
    for (a,c),(d,e) in zip(points,points[1:]):
        g.beam(69,CORN,(.0,a,c-.042),(.0,d,e-.042),1.108,.106,(1.,0.,0.))
        for x in (-.501,.501):g.beam(69,SALMON,(x,a,c+.072),(x,d,e+.072),.12,.336,(1.,0.,0.))
    for v,x in enumerate((-5.753,5.761)):
        # Shaded swings with two suspended seats, flared A frames and chains.
        for side in (-1,1):
            xx=x+1.451*side
            for y in (-1.145,1.145):tube(g,69,CERULEAN,(xx,y+.681,.0),(xx,.681,2.799),.072,8)
        tube(g,69,SALMON,(x-1.673,.681,2.682),(x+1.673,.681,2.682),.088,8)
        for j in (-1,1):
            xx=x+.689*j
            box(g,69,CORN,xx,.682,.476,.774,.368,.086)
            for a in (-1,1):
                for k in range(16):
                    z=.56+k*.134
                    px=xx+.332*a
                    tube(b,68,STEELWORK,(px,.68,z-.043),(px,.68,z+.124),.013,5)
                    if not k%3:ring(b,px,.68,z,.035,.008,ALLOY)
        footprint(s,x,.681,3.476,2.731,0)
    s.put(g,10,True);s.put(b,1)
    footprint(s,.0,3.139,1.988,14.25,0)
    measured_path(s,'playground_walk',[(-3.079,-5.431,.035),(-3.079,6.158,.029),(-2.935,10.976,.026),
                                         (2.926,11.114,.029),(2.976,-4.133,.027)])


def school(p):
    s=parcel(p,'sprout',False,5.654)
    yards.jointed(s,.0,-10.436,5.321,29.343,52,BEIGE,.068,1.87)
    yards.jointed(s,.0,4.892,48.425,7.211,7,MAGNOLIA,.081,2.384)
    yards.surface(s,-13.846,-10.72,19.476,21.72,8,RUBBER,.074,2)
    yards.surface(s,13.963,-10.73,18.627,21.684,56,BEIGE,.066,2)
    playground(s.sub(-13.723,-14.821,.091))
    # Side classroom doors are covered by a deep canopy along the facade.
    for i,a in enumerate((-1,1)):
        q=s.sub(a*14.978,8.169,.146)
        gardenbuilding(q,('小海星班','小鲸鱼班')[i],('ART ROOM','STORY ROOM')[i],
                       13.228,11.17,i,(VINE,CERULEAN)[i],('#39553d','#1c5373')[i],True)
        classroom(q,i)
        yards.jointed(s,a*3.911,-6.282,3.411,3.018,52,BEIGE,.094,1.486)
        for n in range(4):
            y=-16.782+n*5.131
            tree(s,25.176*a,y,5*i+n,6.342,False)
        bench(s.sub(a*5.267,2.323,.082),0,int(i==0))
        binbox(s.sub(a*19.726,.993,.043))
        for n in range(6):
            x=(1.147+n*3.86)*a
            g=Mesh()
            cap(g,6,PECAN,.0,.0,-.061,.169,.171,3.296)
            cap(g,69,COLORS[n%5],.0,.0,.037,.219,.221,1.024)
            cap(g,69,COLORS[(n+3)%5],.0,1.838,3.177,3.877,3.991,.143)
            s.sub(x,4.673,.023).put(g,10,True)
        measured_path(s,'sprout%d'%i,[(.0,3.623,.092),(a*14.978,3.625,.096),(a*14.978,8.89,.176)])
    t=s.sub(.0,10.586,.134)
    yards.surface(s,.0,10.5,13.342,5.127,52,BEIGE,.079)
    gardenbuilding(t,'朝晖幼儿园','EARLY LEARNING CENTRE',12.448,10.5,1,REDWOOD,'#954124',True)
    lockers(t.sub(-5.443,5.693,.0,.5*pi),10,2)
    bench(t.sub(4.178,3.193,.0,-.5*pi),2)
    bench(t.sub(4.178,6.369,.0,-.5*pi),1,1)
    g,d=Mesh(),Mesh()
    box(g,6,PECAN,.0,7.48,.447,4.271,.827,.927)
    cap(g,0,CHALK,.0,7.48,.91,4.428,.931,.067)
    shopfit.till(d,.0,7.533,.994)
    for i in range(8):
        x=-1.786+.476*i
        box(d,69,COLORS[i%5],x,7.051,.471,.326,.048,.74)
    # Seven short shade sails in the sand yard, a low bead frame and
    # two horizontal runs of a balance beam with separate end grain.
    t.put(g,10,True);t.put(d,1)
    p.stats['preschool_classrooms']=2
    spot(t,.314,8.419,-91.,18,.023,(7,18))
    spot(t,-1.426,5.974,65.,4,.02,(7,12),TALK)
    q=s.sub(13.824,-9.578,.063)
    g,d=Mesh(),Mesh()
    for i in range(7):
        x=(i%3-1)*4.813
        y=4.373*(i//3-1)+1.311*cos(i*2.16)
        cap(g,6,PECAN,x,y,.0,.122,.116,3.403)
        for a in (-1,1):
            d.face(34,COLORS[i%5],[(x+2.083*a,y-1.754,2.471),(x+2.083*a,y+1.757,2.517),
                (x,y,3.425)],normal=(.0,.0,1.))
            d.face(34,COLORS[(i+1)%5],[(x-2.081,y+1.755*a,2.496),(x+2.081,y+1.756*a,2.517),
                (x,y,3.424)],normal=(.0,.0,1.))
    for k,a in enumerate((-1,1)):
        y=-8.11+1.718*k
        box(g,6,PECAN,.0,y,.394,6.024,.213,.183)
        for x in (-2.63,.0,2.63):cap(g,69,CERULEAN,x,y,.0,.171,.517,.337)
        cap(g,6,BEIGE,4.621+1.536*a,5.336,.0,.187,.171,1.411)
    for i in range(3):
        z=.487+i*.342
        tube(g,68,ALLOY,(3.067,5.34,z),(6.191,5.34,z),.023,8)
        for j in range(10):
            x=3.316+.233*j+(.448 if j>=3+2*i else .0)
            tube(d,69,COLORS[(i+j)%5],(x-.072,5.34,z),(x+.071,5.34,z),.112,8)
    q.put(g,10,True);q.put(d,1)
    for x in (-16.942,-9.636,6.147,14.32,22.721):
        lamp(s.sub(x,-22.631,.0))
    for j in range(4):
        border(s.sub((-1)**j*(12.377+6.731*(j//2)),-22.421,.041),6.469,1.432,j)
    for a in (-1,1):
        g=Mesh()
        tube(g,69,CERULEAN,(.0,.0,.0),(.0,.0,3.211),.149,11)
        tube(g,69,CORN,(.0,.0,3.122),(.0,.0,3.476),.214,11,.081)
        s.sub(a*2.857,-24.55).put(g,10,True)
    named(s.sub(.0,-24.724,3.251),'朝 晖 幼 儿 园',5.431,.841,'#155c70',style='ribbon',frame=CERULEAN,back=True)
    walk(s,-.718,-21.989,-.652,1.533,.097,18,(7,17))
    spot(s,1.974,-21.444,-117.,9,.087,(6,19))
    spot(s,13.471,1.944,87.,4,.087,(15,18))
    walk(s,3.253,3.12,12.7,3.241,.114,3,(8,17))
    landmark(t,'朝晖幼儿园',.0,-2.461,-.03)
    measured_path(s,'sprout_entry',[(.0,-24.827,.073),(.0,3.591,.098),(.0,9.431,.091),(.0,11.637,.187),(.0,16.131,.169)],True)
    sound(s,'Classbell',.81,9.823,3.184,35.,.191,5.,(8,17),(109.,171.),1.251)
    sound(s,'Village',-14.831,-6.427,1.039,28.,.177,4.,(7,18),pitch=1.089)
    sound(s,'Rustle',17.441,-7.836,2.42,37.,.184)
