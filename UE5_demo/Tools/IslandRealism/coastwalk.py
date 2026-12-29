"""Match port pedestrian costs to the actual glazing, queue and deck joint."""
from interchange import *
from porttown import trace
from seaport import D,R

def vestibules(p):
    for j in (4,5):
        s=p.sites[j][1]
        # Never route through the opaque kick plate under a window, the
        # projecting paired wind baffles or the X-ray luggage conveyor.
        for sign in (-1,1):
            for y in (.0,D):
                footprint(s,sign*(R+3.01)*.5,y,R-3.+.72,1.127,0)
                footprint(s,sign*3.424,y,1.143,6.316,0)
            footprint(s,R*sign,D*.5,.91,D,0)
        footprint(s,-5.217,4.349,3.873,5.348,0)
        footprint(s,-3.29,12.467,3.412,2.941,0)
        # Prefer the marked spine when entering from the road, including
        # on a diagonal. Passage remains two-way, both outer aisles connect.
        footprint(s,0.,(D+3.)*.5,2.18,D+8.77,1)
        for y in (.0,D):
            footprint(s,0.,y,2.183,3.5,1,0)
        trace(s,'port_arrival_'+str(j),[(0.,37.31,.089),(.0,26.311,.113),
            (0.,D+.482,.082),(0.,D-.814,.083),(.0,12.612,.101),(.0,.0,.094)])
    crossing(p)

def crossing(p):
    # A low, continuous pedestrian crossing straddles the cut line where
    # the old south-west road meets the port approach. The original
    # terrain and the tarmac use different triangulations at this joint.
    end=p.harbour_paths['packetrd'].reshape(-1,3)[-1]
    s=Local(p,end,0.)
    g,b=Mesh(),Mesh()
    x=np.linspace(-5.57,5.57,13)
    y=np.array([-2.571,-1.566,-.943,.0,1.718,2.536,3.541])
    pos=np.stack(np.meshgrid(x,y),axis=-1)
    scene=pos+end[:2]
    old=height(p.h,scene)
    # The raised table is level across the joint, with shallow ramps down
    # to the existing road on both sides. The final edge lies just below
    # the adjacent paving to avoid a loose open collision edge.
    raised=np.array([-.021,.031,.086,.089,.081,.024,-.018])[:,None]
    deck=p.harbour_paths['packetrd'].reshape(-1,3)
    z=np.interp(scene[:,:,1],deck[::-1,1],deck[::-1,2])-.03
    z=np.where(y[:,None]<-.25,old,np.maximum(z,old))
    zz=z-end[2]+raised
    def v(i,j):return (x[j],y[i],zz[i,j])
    for i in range(len(y)-1):
        for j in range(len(x)-1):
            q=np.array([v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)])
            g.face(8,ASPHALT,q,normal=(0,0,1))
            if i in (2,3) and j%2==0:
                b.face(59,MILK,q+np.array([.0,.0,.008]),normal=(0,0,1))
    s.put(g,10,True);s.put(b,1)
    trace(s,'old_road_joint',[(.0,-2.311,float(zz[0,6])),(.0,.011,float(zz[3,6])),(.0,3.521,float(zz[-1,6]))])

def clearances(p):
    # Keep the route centre away from the small reflective bollards in
    # front of both sentry boxes, especially when returning towards town.
    s=p.sites[0][1]
    for a in (-1,1):
        for x in (3.771,5.731,6.81,8.836):
            # One row at -140.5 m covers the 23 cm steel tube and
            # player radius. The next row is the approach pavement.
            footprint(s,x*a,-140.344,1.32,1.026,0)
        footprint(s,3.524*a,-134.34,1.261,7.53,0)
        footprint(s,5.144*a,-134.451,3.521,6.552,0)
    footprint(s,0.,-135.12,3.15,18.442,1,0,1)
    # Funnel the first two steps of an airport departure straight out of
    # the sliding doors before the turn across the taxi queue.
    s=p.sites[2][1]
    for x in (-38.,.0,38.):
        for a in (-1,1):
            footprint(s,x+2.631*a,.0,2.604,2.946,0)
        footprint(s,x,.0,1.682,5.9,1)

