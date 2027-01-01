"""Pedestrian crossings and the boardwalk across the ditch in ward 41.
The same section is sampled for route planning and built as solid triangles.
The road, kerbs and the surveyed door coordinates retain their datums.
"""
import numpy as np
import cv2
from math import pi
from forms import Shape,ASH,GREY,CREAM,BRONZE,NUT,BRASS,srgb,tone
from atlas import Batch

COIR=srgb('a47745')
TAR=srgb('3a4040')
CHALK=srgb('ece3d2')
AMBER=srgb('c8983c')
CROSS=3.075
BOARD=54.5
END=22.52

def transition(h):
    return [(-1.142,h+.002),(-.073,h+.157),(.217,h+.157),(.997,h+.097)]

def top(m,colour,width,points,shine=True):
    a=Shape()
    r=width*.5
    for step,((y,z),(v,h)) in enumerate(zip(points,points[1:])):
        def quad(x0,x1,dy=0.):
            return [(x0,y,z+dy),(x1,y,z+dy),(x1,v,h+dy),(x0,v,h+dy)]
        a.face(m,tone(colour,.99+.017*(step%2)),quad(-r,r))
        for side in (-1,1):
            x=side*r
            a.face(m,tone(colour,.697),[(x,y,z),(x,y,z-.169),(x,v,h-.169),(x,v,h)][::side])
            if shine:a.face(-m,CHALK,quad(x-.096*side,x-.051*side,.0048)[::side])
    return a

def crossway(h):
    profile=transition(h)
    a=top(82,CREAM,1.667,profile)
    for j in range(-5,6):
        x=j*.122
        a.block(-82,AMBER,x,.078,h+.164,.114,.246,.012)
        for k in (-1,1):a.drum(-90,BRONZE,x,.078+.06*k,h+.169,.021,.009,6)
    return a

def ditch(width):
    e=width+3.073
    a=Shape()
    edges=[(e-.261,.123),(e+1.663,.114),(END-1.739,.082),(END,.004)]
    a.extend(top(88,ASH,2.77,edges,False))
    for j in np.arange(e+.136,END-.299,.193):
        h=float(np.interp(j,*zip(*edges)))
        a.block(-88,tone(COIR,1.031+.086*(int(j*6)%3)),0.,j,h+.003,2.72,.185,.009)
        for s in (-1,1):a.drum(-91,TAR,s*1.163,j,h+.007,.013,.004,5)
    for s in (-1,1):
        x=s*1.331
        for n,j in enumerate(np.linspace(e+.81,19.17,6)):
            a.block(87,NUT,x,j,-.063,.122,.155,2.304)
            a.block(-90,BRONZE,x,j,1.118,.163,.201,.076)
            a.block(-91,TAR,x,j,.18,.138,.16,.206)
            if n%2==0:
                a.block(-91,TAR,x,j,1.221,.141,.165,.16)
                a.block(-123,CHALK,x,j,1.228,.148,.173,.089)
        a.block(87,COIR,x,(e+.81+19.17)*.5,.995,.153,19.149-e,.091)
        for j in range(3):
            a.pole(91,BRONZE,(x,e+.81,.292+j*.227),(x,19.17,.292+j*.227),.019,n=7)
        a.block(87,NUT,x,(e+19.47)*.5,-.068,.201,19.47-e,.267)
    return a

# The salt yard runs east along the dike. Behind the pottery workshop
# the service walk runs south. The two approaches have different heights,
# materials and turns into their respective back doors.
# West and north lips of the common 32 m x 24 m yard top are respectively
# 60 m and 64 m from the intersection. Raise the walking surface to the slab
# before the leading edge, with a short overlap to prevent a hairline gap.
SETTS={20:(65.5,60.19,True),30:(65.5,60.19,True),37:(66.25,64.19,False)}
LIP=[(57.45,.003),(59.921,.114),(60.19,.114)]

def paving(zone):
    line,end,east=SETTS[zone.k]
    z=.122 if east else .116
    start=zone.street+2.869
    step=z+.004
    return line,[(start,step),(start+.264,step),(start+1.573,.028),(end-2.123,.028),
                 (end-.269,.114),(end,.114)],east

def handcart(zone):
    line,grades,east=paving(zone)
    if zone.k==20:
        # Gravel path on slate footing, wood edging and a narrower granite
        # ramp terminate at the storage yard, before the loading doors.
        m=top(103,srgb('9a9185'),2.173,grades,False)
        for sign in (-1,1):
            for u in np.arange(grades[2][0]+1.223,grades[-3][0]-1.233,2.492):
                m.block(-87,tone(COIR,.825),sign*1.019,u,.042,.105,2.452,.073)
                for end in (-1,1):m.drum(-91,TAR,sign*1.019,u+end*1.057,.075,.024,.011,6)
        return m
    colour=srgb('baaa90') if east else srgb('827d78')
    m=top(82,colour,2.173,grades,False)
    for j,y in enumerate(np.arange(grades[2][0],grades[-3][0]-.533,.537)):
        for s in (-1,1):
            m.block(-82,tone(colour,.951+.057*((j+s)%4)),s*.493,y+.253,.03,.951,.52,.007)
    for s in (-1,1):
        d=grades[-3][0]-grades[2][0]
        m.block(-81,BRONZE if east else TAR,s*1.032,grades[2][0]+.5*d,.037,.078,d,.018)
    return m

def join(zone):
    # The road reserve is raised above the field by up to 0.76 m at
    # the boat shed. Keep a clear, continuous deck over the low creek.
    size=zone.street
    axis=np.arange(len(zone.cost))*zone.cell-zone.grid_radius
    x=axis[None,:];y=axis[:,None]
    if zone.k in SETTS or zone.k==41:
        yard=(x>=60.)&(x<=92.)&(y>=64.)&(y<=88.)
        zone.level[yard]=.11
        zone.cost[yard]=1.39
    if zone.k in SETTS:
        line,surface,east=paving(zone)
        along,cross=(x,y) if east else (y,x)
        use=(np.abs(cross-line)<.626)&(along>=surface[0][0])&(along<=surface[-1][0])
        h=np.interp(along,*zip(*surface))
        np.copyto(zone.level,h,where=use,casting='unsafe')
        zone.cost[use]=1.074
    if zone.k==41:
        allowed=(np.abs(y-BOARD)<.867)&(x>size+2.878)&(x<END)
        level=np.interp(x,[size+2.812,size+4.736,END-1.739,END],[.123,.114,.082,.004])
        np.copyto(zone.level,level,where=allowed,casting='unsafe')
        zone.cost[allowed]=1.088
        # Use the short trail along the old haul road instead of wandering
        # into the mud between the salt sheds.
        link=(x>=END-.55)&(x<=58.)&(np.abs(y-BOARD-.301*(x-END))<.855)
        zone.cost[link]=1.571
        ramp=(x>=LIP[0][0])&(x<=LIP[-1][0])&(abs(y-65.38)<.76)
        np.copyto(zone.level,np.interp(x,*zip(*LIP)),where=ramp,casting='unsafe')
        zone.cost[ramp]=1.01

def corridors(zone):
    size=zone.street
    axis=np.abs(np.arange(len(zone.cost))*zone.cell-zone.grid_radius)
    x=axis[None,:]
    y=axis[:,None]
    first=np.minimum(x,y)-size
    second=np.maximum(x,y)-size
    mark=np.abs(second-CROSS)
    f=zone.cost
    # Keep the ordinary footpath off both lips of the kerb. Side streets
    # and level entrances can cross its outside edge at their own ramp.
    # The porch and alley meshes meet the kerb tangentially. Spread the
    # approach along the street normal, so its centre line can cross the
    # last 0.55 m of pavement rather than getting sealed by the verge.
    lx=(f<1.143).astype('u1')
    pad=int(np.ceil(.808/zone.cell))*2+1
    entrances=np.where(x<y,cv2.dilate(lx,np.ones((1,pad),'u1')),
                       cv2.dilate(lx,np.ones((pad,1),'u1')))>0
    f[(first>.53)&(first<2.91)&~entrances]=1.131
    f[(first>2.276)&(first<2.91)&~entrances]=1.549
    mid=(first>1.066)&(first<1.925)&~entrances
    f[mid]=.963
    # The striped crossing has two shallow approach ramps. Enter only via
    # their centre strip, leaving lateral room for each shoulder.
    zebra=(mark<.414)&(first<=.857)
    f[zebra]=1.425
    road=first<.577
    elbow=(second<4.33)&(first<2.575)
    outer=(first>2.518)&(first<3.596)&~entrances&~elbow
    lane=(~road|zebra)&~outer
    for i,corner in enumerate((y<x,x<=y)):
        h=.021+i*.006
        ramp=zebra&corner
        zone.level[ramp]=np.interp(first[ramp],*zip(*transition(h)))
    return lane

def build(zones,out):
    b=Batch()
    for zone in zones:
        size=zone.street
        centre=zone.origin
        for i in (0,1):
            h=.021+i*.006
            cross=b.family(('kerb',i),lambda:crossway(h))
            for u in (-1,1):
                for v in (-1,1):
                    step=(u*(size+CROSS),v*size,0.)
                    point=centre+((step[1],step[0],0.) if i else step)
                    angle=-pi*i*.5+(pi if v<0 else 0.)
                    b.put(cross,point,angle)
        for lane in zone.streets:
            edge_z=.122 if lane.axis%2 else .116
            foot=[(-.283,edge_z+.002),(.061,edge_z+.002),(.998,.091)]
            shape=top(82,GREY,lane.size-.213,foot,False)
            b.put(shape,centre+[lane.x,lane.y,0.],lane.axis*pi*.5)
        if zone.k in SETTS:
            line,_,east=paving(zone)
            b.put(handcart(zone),centre+([0.,line,0.] if east else [line,0.,0.]),-pi*.5 if east else 0.)
        if zone.k==41:
            b.put(ditch(size),centre+[0.,BOARD,0.],-pi*.5)
            b.put(top(88,ASH,2.731,LIP,False),centre+[0.,65.38,0.],-pi*.5)
    b.write(out/'Crossings.rdg')

