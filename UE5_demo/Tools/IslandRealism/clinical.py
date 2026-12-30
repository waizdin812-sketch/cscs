"""Remains of the two sealed wards, plus period furniture salvaged on the way in."""
from sealedward import *

SURGICAL=(.067,.201,.162)
CANVAS=(.438,.407,.287)
SMOCK=(.416,.482,.426)
GAUZE=(.512,.495,.416)
WORN=(.211,.161,.114)
MERLOT=(.182,.056,.026)
CHROME=(.311,.317,.284)
STEEL=(.141,.177,.182)

def reverse(p):
    # Audit exit sweeps separately. Collisions, sound and the same articulate
    # leaf remain in use when returning from either sealed room.
    for n in ('operation_in','isolation_in','ward_bottom','ward_entry',*['ward_return%d'%i for i in range(4)]):
        p.harbour_paths['exit_'+n]=p.harbour_paths[n].reshape(-1,3)[::-1].ravel()

@lru_cache(maxsize=6)
def hanging_bag(seed=0):
    g,b=Mesh(),Mesh()
    for j in range(4):
        a=1.571*j+.32
        x=.293*cos(a);y=.293*sin(a)
        b.beam(9,RUST,(.0,.0,.114),(x,y,.071),.029,.031,(0,0,1))
        tube(b,9,CHAR,(x,y-.019,.039),(x,y+.019,.039),.04,7)
    tube(g,9,OXIDE,(.0,.0,.071),(.0,.0,1.131),.031,8)
    tube(g,20,CHROME,(.0,.0,1.124),(.044,.0,2.232),.018,8)
    tube(b,9,STEEL,(-.22,.0,2.23),(.28,.0,2.23),.016,6)
    ring(b,.226,.0,2.196,.034,.01,CHROME)
    tube(b,70,GAUZE,(.226,.0,1.937),(.226,.0,2.161),.068,9,.038)
    tube(b,9,WORN,(.226,.0,1.889),(.226,.0,1.932),.024,7,.046)
    for j in range(4):box(b,9,BLACK,.221,-.063,1.982+.028*j,.037,.003,.006)
    pts=[(.226,.0,1.89),(.232,-.12,1.42),(.11,-.273,.76),(.22,-.386,.51),(.493,-.433,.516),(.714,-.318,.721)]
    for u,v in zip(pts,pts[1:]):tube(b,70,SMOCK,u,v,.006,5)
    return g,b

def drip(s):
    g,b=hanging_bag()
    s.put(g,10,True);s.put(b,1)

def surgeon(s):
    g,b,f=Mesh(),Mesh(),Mesh()
    tube(g,9,CHAR,(.0,.0,.021),(.0,.0,.111),.581,12,.313)
    tube(g,9,STEEL,(.0,.0,.1),(.0,.0,.521),.214,10,.151)
    tube(g,20,CHROME,(.0,.0,.539),(.0,.0,.91),.121,9)
    for j in range(3):
        tube(b,9,CHAR,(.0,.0,.25+j*.091),(.0,.0,.278+j*.091),.226-.012*j,10)
    cap(g,9,ALGAE,.0,-.182,.817,.882,1.768,.103)
    cap(g,59,STAIN,.0,-.08,.922,.776,1.223,.098)
    cap(g,59,STEEL,.0,-.914,.916,.738,.361,.087)
    for side in (-1,1):
        x=.423*side
        tube(b,9,STEEL,(x,-1.071,.94),(x,.588,.94),.027,6)
        for y in (-.337,.322):box(b,9,RUST,x,y,.927,.13,.083,.147)
        g.beam(59,SURGICAL,(x,.061,.985),(side*.978,.034,.991),.271,.084)
        for y in (-.61,.392):
            box(b,9,WORN,.0,y,1.022,.773,.103,.022)
            box(b,9,OXIDE,x,y,1.042,.089,.136,.042)
            b.beam(59,CHAR,(x+.031*side,y,1.033),(x+.107*side,y+.019,.623),.039,.06)
    g.beam(59,SURGICAL,(.0,.516,.951),(.0,1.138,1.263),.628,.149,(1,0,0))
    b.beam(34,GAUZE,(.0,.796,1.214),(.0,1.029,1.323),.492,.119,(1,0,0))
    for x in (-.174,.176):
        b.beam(9,OXIDE,(x,.318,.823),(x,1.114,1.178),.047,.047,(1,0,0))
    for j in range(22):
        a=j*2.399
        x=.223*cos(a);y=.39*sin(a)
        f.face(36,tint(WORN,.48+.29*cos(j)),[(x-.046,y,1.023),(x+.074,y+.004,1.023),
            (x+.023,y+.027,1.023)],normal=UP)
    # Overhead reflector cluster on a two-joint ceiling arm, retaining
    # individual handles, damaged glass and one working bulb.
    tube(g,9,MORTAR,(-1.047,.0,3.487),(-1.047,.0,3.588),.21,9)
    tube(g,20,STEEL,(-1.047,.0,2.87),(-1.047,.0,3.517),.062,8)
    for a,z,c in [((-1.047,.0,2.921),(-.811,.984,2.903),STALE),
                  ((-.811,.984,2.934),(.043,.191,2.692),PEEL)]:
        g.beam(9,c,a,z,.086,.091,(0,0,1))
        tube(b,9,CHAR,np.array(a)-UP*.064,np.array(a)+UP*.082,.078,7)
    tube(b,9,ALGAE,(.0,.184,2.403),(.043,.191,2.698),.047,9,.061)
    tube(b,20,WAX,(.0,.184,2.291),(.0,.184,2.54),.587,19,.214)
    ring(b,.0,.184,2.296,.589,.029,CHROME,False,True)
    for j in range(7):
        a=j*pi*2/7
        x=.371*cos(a);y=.184+.371*sin(a)
        tube(b,9,OXIDE,(x,y,2.242),(x,y,2.319),.148,10,.151)
        tube(b,69,STEEL if j%3 else SMOCK,(x,y,2.198),(x,y,2.244),.114,10,.127)
        if j!=4:tube(b,70,HAZE,(x,y,2.182),(x,y,2.208),.091,10,.113)
    tube(b,67,HAZE,(.0,.184,2.211),(.0,.184,2.286),.123,12)
    tube(b,9,WAX,(.0,.184,2.097),(.0,.184,2.193),.023,7)
    s.put(g,10,True);s.put(b,1);s.put(f,3)

@lru_cache(maxsize=6)
def cot(k):
    g,b,q=Mesh(),Mesh(),Mesh()
    for x in (-.451,.451):
        for y in (-1.,1.):
            tube(g,9,STALE,(x,y,.074),(x,y,1.126 if y>0 else .817),.027,7)
            box(b,9,DARKMETAL,x,y,.092,.073,.101,.112)
            tube(b,9,CHAR,(x-.049,y,.061),(x+.049,y,.061),.062,8)
        for z in (.271,.461):
            g.beam(9,RUST,(x,-1.,z),(x,1.,z),.038,.051,(1,0,0))
        tube(b,9,OXIDE,(x,-.736,.517),(x+.014,.682,.862),.015,6)
    for y,h in [(-1.,.8),(1.,1.117)]:
        tube(b,9,ALGAE,(-.456,y,h),(.454,y,h),.036,7)
        for i in range(6):
            x=-.316+.126*i
            tube(b,9,RUST,(x,y,.499),(x+.011,y,h),.013,6)
    for j in range(11):box(g,9,STEEL,.0,(j-5)*.17,.474,.894,.051,.041)
    if k%4!=3:
        cap(g,34,tint(CANVAS,.64+.15*k),.0,.0,.487,.849,1.938,.148)
        cap(b,34,WAX if k%2 else GAUZE,.026,.716,.631,.677,.347,.119)
        for j in range(14):
            x=-.413+j*.062
            y=.26+.159*sin(j*.47+k)
            z=.649+.016*cos(j*2.5+k)
            b.face(34,tint(SURGICAL if k%2 else MOULD,1.13+.241*cos(j*5.)),[(x,-.943,z),
                (x+.064,-.941,z+.013),(x+.066,y,z+.016),(x,y-.073,z+.006)],normal=UP)
        for j in range(24):
            x=.287*cos(j*2.37);y=.389+.197*sin(j*3.261)
            q.face(36,tint(CHAR,.66+.24*sin(j)),[(x-.039,y,.639),(x+.062,y-.017,.639),(x+.029,y+.061,.639)],normal=UP)
    return g,b,q

DARKMETAL=(.071,.076,.066)
def bed(s,k=0):
    g,b,q=cot(k%5)
    s.put(g,10,True);s.put(b,1);s.put(q,3)

def trolley(s,k):
    g,b=Mesh(),Mesh()
    for x in (-.452,.452):
        for y in (-.262,.262):
            cap(g,9,STEEL,x,y,.042,.035,.035,.91)
            tube(b,9,BLACK,(x-.034,y,.059),(x+.034,y,.059),.061,8)
    for z in (.254,.836):
        cap(g,9,tint(WAX,.81),.0,.0,z,.956,.591,.026)
        for a in (-1,1):
            cap(b,9,STEEL,.0,a*.281,z,.932,.021,.061)
            cap(b,9,STEEL,.46*a,.0,z,.022,.584,.061)
    for j in range(6):
        x=-.312+.077*j
        y=.032*(j%3)
        tube(b,20,CHROME,(x,-.186+y,.881),(x+.046,.093+y,.893),.011,6)
        if j%2==0:
            ring(b,x,-.147+y,.891,.021,.009,STEEL,False,True)
            tube(b,9,CHROME,(x-.043,-.144+y,.881),(x+.074,.136+y,.919),.009,5)
    for j in range(2):
        x=.229+j*.117
        tube(b,70,BARK,(x,.12,.871),(x,.12,1.133),.048,7,.042)
        tube(b,9,SMOCK,(x,.12,.969),(x,.12,1.057),.051,7)
        tube(b,9,OXIDE,(x,.12,1.122),(x,.12,1.162),.032,7)
    if not k:
        tube(b,9,RUST,(.23,-.091,.871),(.23,-.091,.949),.141,11,.151)
        tube(b,9,CHAR,(.23,-.091,.939),(.23,-.091,.951),.121,11)
    s.put(g,10,True);s.put(b,1)

def partition(s,k):
    # Ceiling-mounted, rucked privacy screens. A few torn panels leave a
    # line of sight into the room. The bent lower edges are water-stained.
    g,m=Mesh(),Mesh()
    tube(g,9,CHAR,(0.,-.51,2.896),(.0,2.623,2.896),.027,8)
    for y in (.0,2.264):tube(g,9,RUST,(.0,y,2.873),(.0,y,3.612),.021,8)
    def point(j,h):
        x=.071*cos(1.247*j+k)+.035*sin(h*.761+j*.52)
        return np.array([x,-.241+j*.071,h])
    def hem(j):return .421+.132*cos(j*.67+k)+.129*sin(j*.142)+.764*max(.0,.6*cos(j*1.761))
    for j in range(37):
        if 12+k<=j<=17+k:continue
        c=tint(SMOCK,.61+.291*sin(j*1.233+k))
        if j%3==0:tube(m,9,RUST,point(j,2.713),(.0,-.241+j*.071,2.896),.009,6)
        for z1,z2,t in ((0.,.124,.474),(.124,.167,.817),(.167,.819,1.),(.819,1.,.87)):
            def pp(i,z):return point(i,(1.-z)*hem(i)+2.764*z)
            v=[pp(j,z1),pp(j+1,z1),pp(j+1,z2),pp(j,z2)]
            m.face(34,tint(c,t),v)
            m.face(34,tint(c,t),v[::-1])
    s.put(g,11);s.put(m,1)

@lru_cache(maxsize=6)
def locker(k):
    g,b=Mesh(),Mesh()
    cap(g,9,STEEL,.0,.0,.097,.997,.532,1.919)
    for x in (-.414,.414):
        cap(b,9,OXIDE,x,.0,.0,.047,.481,.241)
        box(b,9,WAX,x,-.29,1.054,.063,.054,1.896)
    for j in range(4):
        z=.814+j*.277
        box(b,9,STALE,.0,-.321,z,.938,.141,.047)
        for i in range(5):
            if (i+j+k)%4==0:continue
            x=-.317+i*.151
            tube(b,9,ALGAE if i%2 else OXIDE,(x,-.326,z+.027),(x,-.326,z+.21),.041,6)
            tube(b,9,GAUZE,(x,-.326,z+.101),(x,-.326,z+.164),.046,6)
            tube(b,9,OXIDE,(x,-.326,z+.21),(x,-.326,z+.231),.029,6)
    for j in range(3):
        z=.246+j*.216
        box(b,9,PEEL,.0,-.308,z,.86,.074,.194)
        box(b,9,CHAR,.0,-.364,z,.236,.067,.029)
    return g,b

def dispensary(s,k):
    g,b=locker(k%6)
    s.put(g,10,True);s.put(b,1)

def wash(s):
    g,b=Mesh(),Mesh()
    for j in range(2):
        x=(j-.5)*1.06
        cap(g,22,SMOCK,x,.0,.688,1.034,.637,.193)
        tube(b,9,CHAR,(x,.0,.876),(x,.0,.894),.283,10)
        ring(b,x,.0,.891,.261,.019,CHROME,False,True)
        tube(b,9,RUST,(x,.0,.087),(x,.0,.719),.05,7)
        for a in (-1,1):
            tube(b,9,CHROME,(x+.339*a,.196,.884),(x+.339*a,.196,.983),.019,7)
            tube(b,9,ALGAE,(x+.339*a,.196,.97),(x+.339*a,.196,1.012),.049,8)
        tube(b,9,STEEL,(x,.227,.877),(x,.227,1.261),.028,7)
        tube(b,9,CHROME,(x,.23,1.261),(x,.02,1.261),.029,7)
        tube(b,9,CHROME,(x,.021,1.27),(x,.021,1.172),.029,7)
        box(b,9,STALE,x,.294,1.76,.82,.09,.833)
        box(b,20,STEEL,x,.24,1.76,.722,.041,.751)
        for i in range(7):
            b.beam(9,TAR,(x,.217,1.62),(x+.337*cos(i*2.39),.214,1.672+.304*sin(i*2.39)),.011,.009)
    s.put(g,10,True);s.put(b,1)

def restraints(s):
    g,b=Mesh(),Mesh()
    # Dividing bars stop at the aisle. A chain and hasp are still suspended.
    for a in (-1,1):
        box(g,32,BLACK,3.76*a,2.574,1.407,4.726,.183,2.841)
        for i in range(18):
            x=a*(1.456+.274*i)
            tube(b,9,OXIDE,(x,2.57,.0),(x+.061*cos(i),2.595,3.542),.039,6)
        for z in (.161,1.122,2.273,3.164):
            box(b,9,ALGAE,3.821*a,2.577,z,4.956,.134,.082)
    cap(g,9,CHAR,.0,2.579,2.273,2.93,.211,.116)
    for j in range(7):
        ring(b,-1.276+.031*sin(j*.823),2.58,2.313-.084*j,.052,.012,RUST)
    s.put(g,10,True);s.put(b,1)

def furnished(p):
    reverse(p)
    loc=tunnels()[0]
    for k,node in enumerate(TARGETS):
        x,_,z=loc[node]
        s=survey(p).sub(x,LEVEL,z)
        if not k:
            surgeon(s.sub(.0,4.857,.0,.171))
            trolley(s.sub(-1.832,4.966,.0,1.431),0)
            trolley(s.sub(3.286,3.617,.0,-.413),1)
            drip(s.sub(1.126,5.87))
            for j in range(3):dispensary(s.sub(-4.118+j*.991,8.061),j)
            wash(s.sub(2.641,8.04))
            bed(s.sub(-4.196,2.723,.0,-.186),3)
            named(s.sub(.0,8.429,2.617),'无 菌 区',1.421,.582,'#134031',second='THEATRE  03',frame=RUST)
            trace(s,'operating_round',[(0.,1.841,.022),(1.924,2.14,.022),(1.818,5.446,.021),
                  (1.718,6.987,.021),(-2.814,6.911,.028),(-2.871,3.891,.021)])
        else:
            restraints(s)
            for j,x in enumerate((-4.981,-2.442,2.416,4.914)):
                bed(s.sub(x,6.73,.0,.078*sin(j*2.81)),j)
                drip(s.sub(x-.742,7.13))
                named(s.sub(x,8.422,1.946),str(6+j).zfill(2),.689,.337,'#1b3833',frame=RUST)
            for j,x in enumerate((-3.741,1.25,3.641)):partition(s.sub(x,5.769),j)
            wash(s.sub(-5.87,1.34,.0,pi*.5))
            dispensary(s.sub(5.871,1.238,.0,-pi*.5),2)
            trolley(s.sub(-3.,3.933,.0,-.375),1)
            trace(s,'isolation_aisle',[(.0,1.359,.027),(.0,7.57,.017),(-.291,4.817,.023),
                (-4.57,4.931,.024),(.0,4.922,.021),(5.172,4.623,.021)])
        for i,(xx,y) in enumerate(((-3.25,2.537),(-2.273,6.129),(.0,2.),(3.326,6.533),(3.108,2.322))):
            s.sub(xx,y,3.394,.291*k).put(luminaire(i,(i+k)%2==0),1)
        for i in range(5):
            v=(1 if i%2 else -1)*(.124+.941*i)
            s.sub(v,7.987,.048,.617*i).put(decay.broken(i,.46),1)
        b=Mesh()
        leak(b,np.array([.0,1.,.0]),np.array([.0,7.53,.0]),X*1.34,115+k)
        for x in (-4.7,-1.9,2.86):
            for j in range(3):
                a=(x,1.,3.217-.08*j)
                d=(x+.19*cos(x),8.223,3.263-.11*j)
                decay.sag(b,9,CHAR,a,d,.417+.12*j,.027)
        s.put(b,1)
    p.stats['sealed_wards']=2
