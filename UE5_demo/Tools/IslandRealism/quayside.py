"""Passenger quay with worn coping, ladders and fenders on the original
concrete pier. The same face of the pier receives the passenger gangway."""
from marine import *
from porttown import trace
import causeways

@lru_cache(maxsize=4)
def edge(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    # Each section has a tyre and rope buffer, inlaid warning patches,
    # chipped coping, drains and expansion strips.
    t=(-1.347,.751,-1.033,1.663)[k]
    box(g,0,STONE,.0,.114,-1.65,6.984,.698,3.279)
    box(g,9,OXIDE,.0,-.223,-1.589,6.972,.172,2.881)
    box(g,0,SALT,.0,-.107,.034,6.983,.691,.184)
    for i in range(12):
        x=-3.173+i*.576
        if (k*5+i*7)%13!=6:
            box(b,69,TAR if i%2 else PILOT,x,-.113,.119,.581,.709,.138)
    for x in (-2.736,.0,2.736):
        tube(g,9,UMBER,(x,-.362,-.372),(x,-.362,-5.313),.133,8,.153)
    ring(b,t,-.627,-1.136,.733,.199,TAR)
    for a in (-1,1):
        rope(b,(t+.42*a,-.624,-.719),(t+.796*a,-.411,.128),.035,.04,6,GRIP)
        tube(b,68,RUST,(t+.796*a,-.511,.12),(t+.796*a,-.358,.126),.079,7)
        tube(b,68,IRON,(3.487*a,.229,.135),(3.487*a,.768,.135),.033,6)
    box(d,9,TAR,-t,1.235,.037,.573,.434,.022)
    for i in range(8):box(d,9,BRUSH,-t-.248+i*.07,1.235,.051,.04,.413,.021)
    return g,b,d

def ladder(s):
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        x=.323*a
        tube(g,68,BRUSH,(x,-.811,-4.464),(x,-.811,.932),.051,7)
        tube(g,68,BRUSH,(x,-.811,.932),(x,.246,.932),.051,7)
        tube(g,68,BRUSH,(x,.246,.932),(x,.246,.119),.051,7)
        box(b,68,SALT,x,.246,.161,.227,.234,.147)
    for j in range(15):tube(g,68,PILOT,(-.347,-.811,.346-j*.319),(.347,-.811,.346-j*.319),.042,7)
    s.put(g,10,True);s.put(b,1)

def rebuild(p):
    for j in (4,5):
        s=retire(p,j)
        causeways.grade(p,j)
        # Landing stays just clear of the old berth, with no kerb in
        # front of the gangway. Continue the resurfacing to the bus bays.
        yards.jointed(s,.0,3.972,210.,45.94,60,yards.CONCRETE,.032,4.81)
        g,b=Mesh(),Mesh()
        box(g,0,STONE,.0,-18.57,-1.309,6.963,.816,2.558)
        for a in (-1,1):
            # Each wing will be built on a shorter wooden or container pier.
            for i in range(15):
                x=(6.967+i*7.)*a
                t=s.sub(x,-18.728,.0)
                q,v,d=edge((i*3+j)%4)
                t.put(q,10,True);t.put(v,1);t.put(d,3)
                if i in (1,4,10,13):bollards(s.sub(x,-17.67,.048),True)
                if i in (2,7,12):ladder(t.sub(2.969,.0,.0))
                if i%3==1:ring(b,x+2.72,-16.894,.986,.374,.062,FLAME,True)
                if i%3==1:
                    box(g,68,BRUSH,x+2.72,-17.017,.72,.12,.139,1.381)
                    box(g,68,TAR,x+2.72,-17.017,.144,.286,.317,.198)
                for m,c,y in ((.142,PILOT,-16.833),(.068,SALT,-16.586)):
                    strip(b,69,c,x-3.461,y,x+3.454,y,m,.057)
            for x in np.arange(3.54,104.93,1.18):
                if int(x*39)%17!=5:strip(b,69,PILOT,a*x,-16.859,a*(x+.46),-18.313,.228,.065)
            strip(b,69,PILOT,a*2.466,-17.876,a*2.466,-4.312,.096,.062)
            strip(b,69,SALT,a*2.649,-17.856,a*2.649,-4.316,.053,.062)
            for i in range(7):
                tube(g,68,BRUSH,(a*2.46,-16.486+i*1.711,.031),(a*2.46,-16.486+i*1.711,.892),.049,7)
                tube(g,68,BRUSH,(a*2.46,-16.486+i*1.711,.032),(a*2.46,-16.486+i*1.711,.103),.139,8)
            for z in (.574,.896):
                tube(g,68,BRUSH,(a*2.46,-16.486,z),(a*2.46,-6.225,z),.042,7)
            walk(s,a*4.014,-7.118,a*17.992,-7.103,.054,4 if a<0 else 18)
            walk(s,a*38.631,-10.572,a*11.636,-10.613,.053,6)
        floorarrow(b,-.881,-9.179,.066,-pi*.5,MILK)
        floorarrow(b,.821,-12.406,.066,pi*.5,MILK)
        s.put(g,10,True);s.put(b,1)
        trace(s,'port'+str(j)+'gate',[(0.,26.631,.048),(0.,2.811,.071),(0.,-15.23,.06),(0.,-18.273,.066)])
