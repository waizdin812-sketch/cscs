"""Physical, cyclic island hop. All coordinates in metres, times in real seconds.

The two taxiways and both runway rolls are part of the flight. The track is
baked at 10 Hz, with separate moving parts. A rider and a remote observer
sample the same timeline, including when the island clock fast-forwards.
"""
from region import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

# Each datum follows increasing runway station, V points out over the
# threshold lights. Parking is on the negative V side. North Bay already
# has a runway, its location and terminal have to stay fixed.
WEST=(-58.,2572.,10.282)
GATE=(-154.,-230.)
TAXI=(-137.,-213.)
LIFT=(302.,223.)
STAND=-136.
WAIT=-173.625
HERTZ=10
TURN=270
# A door attendant waits beside a shelter. Keep the boarding queue on
# the *terminal* side of the aircraft's turning circle.
def bases(p):
    return p.sites[2][1].sub(0.,233.),Local(p,WEST,-pi*.5)

def doors(p):
    return [s.sub(GATE[j]+9.,WAIT,.065) for j,s in enumerate(bases(p))]

def smoothstep(v):
    t=sat(v)
    return t*t*t*(10.+t*(-15.+6.*t))

def taxi(j,inbound):
    """Wheel path in the local runway frame. Use a progressive S for the
    parallel offset and circular turns onto and off the centreline."""
    gate,centre=GATE[j],TAXI[j]
    radius=28.
    xt=centre+radius
    a=np.linspace(.0,.5*pi,121)
    turn=np.c_[xt-radius*np.cos(a),radius*np.sin(a)-radius]
    if not inbound:
        v=np.linspace(STAND,-radius,251)
        u=gate+(centre-gate)*smoothstep((v-STAND-4.)/53.)
        return np.r_[np.c_[u,v][:-1],turn]
    v=np.linspace(-radius,-149.5,285)
    a=np.linspace(.0,pi,126)
    r=.5*(centre-gate)
    loop=np.c_[centre-r+r*np.cos(a),-149.5-r*np.sin(a)]
    end=np.linspace(-149.5,STAND,35)
    return np.r_[turn[:0:-1],np.c_[np.full(len(v),centre),v][:-1],
                 loop[:-1],np.c_[np.full(len(end),gate),end]]

def length(t):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(t,axis=0),axis=1))]

def airway(stations):
    # Long straight finals with a banking turn over the northern bay.
    a,b=(s.xy(LIFT[j],0.)for j,s in enumerate(stations))
    arc=np.linspace(0.,pi*.5,20)
    radius=710.
    q=np.c_[b[0]+radius*(1.-np.sin(arc)),a[1]+radius*(1.-np.cos(arc))]
    # Smooth the two changes of curvature on entry and rollout without
    # moving the final runway alignment.
    nodes=np.vstack((a,q,b))
    d=length(nodes)
    count=int(d[-1])+1
    u=np.linspace(.0,d[-1],count)
    route=np.stack([np.interp(u,d,k)for k in nodes.T],axis=-1)
    soft=gaussian_filter1d(route,83.,axis=0,mode='nearest')
    w=smoothstep(np.minimum(u,u[-1]-u)/207.)
    soft=route+w[:,None]*(soft-route)
    return soft

def seconds(pts,speed):
    return np.r_[.0,np.cumsum(np.diff(length(pts))*2./(speed[1:]+speed[:-1]))]

def leg(p,j):
    dest=1-j
    stations=bases(p)
    # World XY, wheel datum, speed, pitch, roll, throttle, flap, phase.
    pieces=[]
    def push(xy,z,speed,phase,throttle,flap,pitch=.0,roll=.0):
        t=seconds(xy,speed)
        vals=np.stack(np.broadcast_arrays(t,xy[:,0],xy[:,1],z,speed,pitch,roll,throttle,flap,phase),axis=1)
        if pieces:
            assert np.max(abs(vals[0,1:5]-pieces[-1][-1,1:5]))<1.e-4
            vals[:,0]+=pieces[-1][-1,0]
            pieces[-1]=pieces[-1][:-1]
        pieces.append(vals)

    def rollway(k,inbound):
        s=stations[k]
        xy=taxi(k,inbound)
        d=length(xy)
        t=d[-1]-d if inbound else d
        v=np.minimum(np.sqrt(1.82*t),4.82)
        if inbound:v=np.minimum(v,2.381+2.439*smoothstep((t-46.)/22.))
        z=s.origin[2]+.027+.022*smoothstep((-xy[:,1]-71.)/9.)
        push(s.origin[:2]+xy@s.rot,z,v,7 if inbound else 1,.233+.034*v,
             .86*smoothstep(t/57.) if inbound else .54*smoothstep(t/57.))

    def runway(k,inbound):
        s=stations[k]
        u=np.linspace(TAXI[k]+28.,LIFT[k],741)
        if inbound:u=u[::-1]
        xy=np.c_[u,np.zeros(len(u))]
        a=(u-TAXI[k]-28.)/(LIFT[k]-TAXI[k]-28.)
        speed=np.sqrt(4.82**2+(35.4**2-4.82**2)*a)
        pitch=(3.54 if inbound else 6.81)*smoothstep((a-.751)/.249)
        v=smoothstep(a/.147)
        throttle=.39688+(.51 if not inbound else -.173)*v
        if inbound:throttle+=.136*smoothstep((a-.918)/.082)
        push(s.origin[:2]+xy@s.rot,s.origin[2]+.027,speed,6 if inbound else 2,throttle,.86 if inbound else .54,pitch)
    rollway(j,False)
    runway(j,False)
    flight=airway(stations)[::1 if j==0 else -1]
    d=length(flight)
    left=d[-1]-d
    rate=35.4+12.65*smoothstep(d/803.)*smoothstep(left/1194.)
    dx,dy=np.gradient(flight,d,axis=0).T
    bend=np.gradient(np.unwrap(np.arctan2(dy,dx)),d)
    # Positive yaw turns toward +Y in Unreal. Right wing dips on a
    # right turn, while pitch remains positive during the takeoff.
    bank=np.degrees(np.arctan(rate*rate*bend/9.80665))
    # The approach must clear the western ridge in *both* directions.
    z1=stations[j].origin[2]+.027
    z2=stations[dest].origin[2]+.027
    run=d[-1]
    h0=[.0,43.,173.,651.,1231.,1591.,run-1841.,run-1392.,run-686.,run-152.,run-53.,run]
    h1=[z1,z1+1.721,z1+21.61,z1+110.7,234.,258.,261.,241.,z2+104.2,z2+12.6,z2+2.91,z2]
    curve=PchipInterpolator(h0,h1)
    z=curve(d)
    angle=np.degrees(np.arctan(curve(d,1)))
    angle=angle+np.interp(d,[0.,250.,861.,run-1630.,run-818.,run-307.,run],[2.,1.72,.89,.91,4.31,6.202,6.3])
    angle=6.81+(angle-6.81)*smoothstep(d/132.)
    angle=3.54+(angle-3.54)*smoothstep(left/237.)
    angle=gaussian_filter1d(angle,47.,mode='nearest')
    power=.90688-.239*smoothstep((d-600.)/917.)-.308*smoothstep((d-run+1751.)/1226.)
    flap=.54*(1.-smoothstep((d-281.)/326.))+.86*smoothstep((d-run+1314.)/883.)
    stage=np.where(d<1438.,3,np.where(left<1632.,5,4))
    push(flight,z,rate,stage,power,flap,angle,bank)
    runway(dest,True)
    rollway(dest,True)
    rows=np.vstack(pieces)
    transit=rows[-1,0]
    dwell=TURN-transit
    assert 21.<dwell<115.,(dwell,transit)
    tick=np.arange(TURN*HERTZ+1)/HERTZ
    time=np.maximum(tick-dwell,.0)
    xyz=CubicSpline(rows[:,0],rows[:,1:4],bc_type='clamped')(time)
    # Heading is the direction of motion, also on the apron. Avoid
    # evaluating the tangent at a stopped wheel.
    delta=np.diff(xyz[:,:2],axis=0)
    yaw=np.unwrap(np.arctan2(delta[:,1],delta[:,0]))
    heading=np.interp(np.maximum(tick,dwell+.139),tick[:-1]+.05,yaw)
    heading[tick<dwell+.21]=np.pi*.5+stations[j].angle
    heading[-3:]=np.pi*.5+stations[dest].angle
    heading=np.unwrap(heading)
    pitch,roll,power,flap=(np.interp(time,rows[:,0],f)for f in rows[:,5:9].T)
    speed=np.interp(time,rows[:,0],rows[:,4])
    phase=rows[np.searchsorted(rows[:,0],time),9]
    phase[tick<dwell]=0.
    door=smoothstep((tick-.08)/2.68)*smoothstep((dwell-5.11-tick)/2.72)
    power*=smoothstep((tick-dwell+5.71)/5.71)*smoothstep((TURN-tick)/4.51)
    # Interpolate the pilot controls independently from position.
    power=gaussian_filter1d(power,5.,mode='nearest')
    pitch=gaussian_filter1d(pitch,4.,mode='nearest')
    flat=np.stack([*xyz.T,np.degrees(heading)%360.,pitch,roll,speed,power,flap,door,phase],axis=1)
    up=rows[rows[:,-1]==3,0].min()+dwell
    down=rows[rows[:,-1]==6,0].min()+dwell
    assert np.isfinite(flat).all() and np.max(abs(bank))<27.,np.max(abs(bank))
    ground=height(p.h,xyz[:,:2])
    clearance=xyz[:,2]-ground
    far=(tick>up+10)&(tick<down-10)
    bad=np.argmin(clearance+1.e4*(~far))
    assert np.min(clearance)>-.07 and clearance[bad]>16.,(clearance.min(),clearance[bad],flat[bad])
    p.stats['air_speed_kmh']=int(np.max(speed)*3.6)
    p.stats['flight_seconds.'+str(j)]=round(transit,2)
    p.stats['flight_length_m.'+str(j)]=round(float(np.sum(np.linalg.norm(np.diff(xyz,axis=0),axis=1))),2)
    p.stats['flight_min_clearance.'+str(j)]=round(float(clearance[bad]),3)
    p.stats['flight_bank_degrees']=round(float(max(abs(roll))),3)
    print('flight',j,'boarding',round(dwell,1),'lift',round(up,2),'touchdown',round(down,2),
          'airborne',round(down-up,2),'bank',round(max(abs(roll)),2),'clear',flat[bad,:3],clearance[bad])
    return flat[:-1],dwell,down

class Schedule:
    def __init__(self,p):
        self.nodes=[]
        self.rows=[]
        for j,s in enumerate(doors(p)):
            route,wait,down=leg(p,j)
            self.rows.extend(route)
            self.nodes.append([*s.origin,np.degrees(s.angle)+90.,wait,down])
        self.rows=np.array(self.rows)
    def save(self,p,baseline):
        master=self.rows.astype('<f4').tobytes()
        info=np.array(self.nodes,dtype='<f4').tobytes()
        packet=struct.pack('<iIIiii',16001,baseline,crc(info+master),TURN,HERTZ,len(self.rows))+info+master
        assert len(packet)<1<<20
        (p.out/'Flights.rdg').write_bytes(packet)
        (p.out.parent/'FlightTimes.tsv').write_text(''.join(
            '\t'.join(f'{float(x):.4f}'for x in (i/HERTZ,*r))+'\n'for i,r in enumerate(self.rows)))

def route(p):p.flights=Schedule(p)
