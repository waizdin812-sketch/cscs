"""Redevelop the former south airfield as an aviation park.

The community building on the upper forecourt remains at address 179.
The actual air service operates at W1 and A5, never through this apron.
The inherited uphill slab is 5.4 m above the museum field at its south
edge. An undercroft, a stone ramp and two staircases connect both levels.
"""
from wildpaths import *
import porttown,headlands,stonecut,yards,publicworks,interchange,terminal
from region import rot
from functools import lru_cache

COVER=(.212,.311,.333)
CHAR=(.071,.084,.076)
SHELL=(.489,.445,.37)
DARK=(.026,.089,.116)
JADE=(.036,.214,.226)
LASER=(.875,.513,.061)
SKIN=(.684,.691,.628)
JACK=(.443,.104,.046)
ALLOY=(.363,.387,.387)
PEBBLE=(.332,.316,.277)
CLOUD=(.758,.812,.752)
ICE=(.103,.209,.246)
TRIM=(.662,.597,.417)
NAVAL='#133443'

def frames(p):
    # Stock coordinates on the upper plaza and the carrier paving.
    return Local(p,(2612.,2545.,14.75724),.16),Local(p,(2624.,2682.,9.356),-.17)

def surround(s,x1,y1,x2,y2,base=0.,style=0):
    # Lengths follow the level edge exactly even when the underlying
    # terrain has already risen to the back of the retaining wall.
    delta=np.asarray([x2-x1,y2-y1])
    run=np.linalg.norm(delta)
    t=s.sub(x1,y1,base,atan2(delta[1],delta[0]))
    g,d=Mesh(),Mesh()
    n=ceil(run/2.12)
    for i in range(n):
        L=run/n
        x=(i+.5)*L
        box(g,0,SHELL,x,.0,.134,L+.004,.372,.291)
        box(d,7,SKIN,x,.0,.274,L-.016,.381,.067)
        if style==1:
            box(d,70,ICE,x,.0,.728,L-.083,.043,.838)
        else:
            for j in range(1,10):
                xx=(i+j*.1)*L
                box(d,68,COVER,xx,.0,.715,.034,.034,.881)
    guard(g,d,(.0,.0,.229),(run,.0,.229),.991,DARK,True)
    footprint(t,run*.5,.0,run+.284,.854,0,0,1)
    t.put(g,10,True);t.put(d,1)

def basement(s):
    g,b=Mesh(),Mesh()
    base=-5.397
    # Footings follow the terrain return, with a recessed ventilated
    # plinth against the bedrock and a parking hall under the south wing.
    box(g,0,SHELL,.0,.0,-.297,60.012,62.013,.588)
    box(g,0,PEBBLE,.0,-15.31,-4.31,59.69,31.027,7.483)
    box(g,0,PEBBLE,-26.41,14.861,-4.121,6.564,30.842,7.293)
    box(g,0,PEBBLE,-13.292,4.362,-4.214,20.669,8.977,7.38)
    box(g,8,(.217,.203,.179),.0,15.84,base-.152,59.794,30.281,.316)
    for i in range(12):
        x=-26.8+4.92*i
        for y in (1.63,10.314,20.538,29.652):
            if y==1.63 and x<-2.91:continue
            box(g,0,PEBBLE,x,y,-3.641,.473,.635,6.493)
            box(g,0,SHELL,x,y,-.793,1.161,1.026,.582)
            for z,c in ((.694,JACK),(1.177,CLOUD),(1.337,JACK)):
                box(b,69,c,x,y,base+z,.515,.675,.82 if z==.694 else .146)
            if y==29.652:
                # Sunlight reaches the parking floor between the piers.
                for j in range(7):
                    box(b,68,COVER,x-.193+.065*j,y+.371,-2.672,.038,.168,3.334)
    for x in (-27.85,-14.56,.0,14.52,27.67):
        box(b,0,PEBBLE,x,15.76,-.726,.462,29.115,.445)
        for y in (7.6,15.361,25.26):
            box(b,68,CHAR,x,y,-1.013,.278,2.622,.144)
            box(b,67,SKIN,x,y,-1.079,.202,2.459,.051)
    for y in (.693,9.741,20.51,29.523):
        box(b,0,PEBBLE,2.398,y,-.796,54.582,.542,.653)
        for j in range(2):
            tube(b,68,JACK if not j else JADE,(-24.113,y-.364-.213*j,-1.116),(29.21,y-.364-.213*j,-1.116),.104,9)
    # Expansion joints on the retaining walls and exposed drip edge.
    for sign in (-1,1):
        for y in np.arange(-30.174,30.74,3.707):
            if sign==1 and y>.4:continue
            x=sign*29.862
            box(b,0,SHELL,x,y,-3.381,.21,.267,5.952)
            box(b,68,CHAR,x+.113*sign,y,-3.379,.05,.048,5.957)
            if y<-18.:continue
            for j in range(3):
                box(b,68,BRUSH,x,y-1.81,-1.04-j*.172,.152,2.316,.102)
        box(b,68,CHAR,sign*30.046,.0,-.338,.163,61.973,.219)
        box(b,68,CHAR,.0,31.023*sign,-.338,60.012,.114,.219)
    for row in (3.984,24.687):
        # Every two spaces have a protected structural column.
        for i in range(20):
            if row<10 and i<9:continue
            x=-22.049+i*2.46
            box(b,59,SKIN,x,row,base+.026,.064,4.418,.013)
            if i%3 and i<19 and (row>10 or i>11):
                park(s,x+1.191,row,90 if row>10 else -90,i+int(row),base+.031)
            box(b,0,PEBBLE,x+1.128,row+(1.55 if row>10 else -1.52),base+.127,1.4,.179,.213)
    for x in (-15.,-2.,11.,24.):
        interchange.floorarrow(b,x,15.81,base+.034,pi,SKIN)
    for x in (28.713,-21.369):
        box(b,68,CHAR,x,15.671,-.873,.852,.182,.861)
    s.put(g,10,True);s.put(b,11)
    named(s.sub(30.018,15.731,-1.332,pi*.5),'P    邻里中心    /    限高  3.2 m',7.849,.965,NAVAL,
          second='CAR PARK    ·    KEEP CLEAR',style='transit',material=68,kind=11)
    named(s.sub(-13.46,31.032,-1.423,pi),'南场车库   /   P2',6.252,.954,NAVAL,material=68)
    walk(s,23.544,13.887,4.637,13.887,base+.033,4,(8,18))
    spot(s,26.751,17.888,14.,9,base+.022,(6,22))
    measured_path(s,'guild_oldpark_garage',[(34.9,15.6,base+.021),(28.779,15.53,base+.033),
                 (12.113,15.746,base+.032),(-19.164,15.723,base+.023)],True)
    sound(s,'Chiller',25.,7.381,base+2.14,24.71,.246,4.965,pitch=.794)

def steps(s,x,tag):
    # Leading edge and lower landing are horizontal. Dressed stone treads
    # sit on top of a smooth reinforced concrete flight for collision.
    t=s.sub(x,31.,.0,pi*.5)
    g,a,b=Mesh(),Mesh(),Mesh()
    width=3.671
    half=.5*width
    pitch=5.493
    length=3.*pitch
    change=(s.origin[2]-9.358)/3.
    trace=[(-1.48,.0,.024),(-.018,.0,.024)]
    for j in range(4):
        u=j*pitch
        z=-change*j
        box(g,7,SHELL,u,.0,z-.133,1.752,width,.264)
        if j:
            box(g,0,PEBBLE,u,.0,(z-5.921)*.5-.072,1.555,width-.471,z+5.921-.14)
        if j==3:break
        v=u+.869
        w=u+pitch-.869
        h=z-change
        g.face(0,SHELL,[(v,-half,z),(w,-half,h),(w,half,h),(v,half,z)],normal=(change,0.,w-v))
        trace.extend(((v,.0,z+.023),(w,.0,h+.023)))
        a.beam(0,PEBBLE,(v,.0,z-.239),(w,.0,h-.239),width,.448)
        for i in range(11):
            r=v+(w-v)*(i+.5)/11.
            q=z-i*change/11.
            box(b,7,SHELL,r,.0,q-.14,(w-v)/11.+.006,width-.121,.308)
            box(b,68,ALLOY,r+.116,.0,q+.018,.025,width-.227,.013)
            if i in (0,10):box(b,59,LASER,r+.052,.0,q+.024,.088,width-.239,.013)
        for sign in (-1,1):
            off=sign*(half-.056)
            stonecut.handrail(g,b,u-.869,v,off,z,z)
            stonecut.handrail(g,b,v,w,off,z,h)
            box(a,0,PEBBLE,u,off,z-.18,1.737,.25,.563)
            a.beam(0,PEBBLE,(v,off,z-.186),(w,off,h-.186),.244,.495)
            if j:
                stonecut.post(t.sub(u,off,z),j)
            # Filled side cheeks and poured joints under the stair.
            for m in range(10):
                xx=v+(m+.5)*(w-v)/10.;zz=z-(m+.5)*change/10.-.136
                box(a,0,PEBBLE,xx,off*.891,(zz-5.943)*.5,(w-v)/10.+.009,.218,zz+5.943)
    t.put(g,10,True);t.put(a,11);t.put(b,1)
    footprint(t,.5*length,.0,length+2.,width+1.059,0,0,1)
    footprint(t,.5*length,.0,length+2.691,width-.665,2,0,1)
    trace.extend([(length,.0,-3*change+.023),(length+1.561,.0,-3*change+.023)])
    measured_path(t,'guild_apron_steps_'+tag,trace,True)
    s.scene.stats['airpark_stairs']+=33

def apron(p):
    s,t=frames(p)
    # The former west ramp intersected the earth return at the abutment.
    # Both old approaches had a vertical bevel in the walking line.
    # Keep their original tie points but build a continuous bearing surface.
    retired_paths(p,[(10425,0,4173,*s.xy(-30.,.0)),(10424,0,4172,*s.xy(.0,-31.))])
    footprint(s,.0,.0,60.031,62.016,0,0,1)
    footprint(s,.0,.0,58.383,60.395,2,0,1)
    footprint(s,-6.,.0,27.221,33.014,0,1,1)
    footprint(s,8.26,.0,1.82,3.652,2,0,1)
    for i in (-1,1):
        for y in (13.3,21.5):
            footprint(s,17.286,y*i,3.327,8.76,0,0,1)
    link=[(*s.xy(u,v),h) for u,v,h in ((-29.364,.0,14.783),(-31.427,-.493,14.776),
        (-33.963,-2.331,14.727),(-36.379,-5.319,15.319),(-38.553,-7.617,15.62))]
    pave(p,'oldpark_side',link,2.861,7,772)
    north=[(*s.xy(u,v),h)for u,v,h in ((.0,-29.753,14.813),(-.032,-31.142,14.819),
         (-1.786,-32.946,14.827),(-3.629,-34.445,14.859),(-5.819,-36.136,15.103),
         (-7.478,-37.736,15.391))]
    pave(p,'oldpark_north',north,2.612,7,671)
    for u,v in ((-29.853,-1.71),(1.744,29.853)):
        surround(s,u,-30.865,v,-30.865)
    for u,v in ((-29.853,-18.483),(-14.466,3.936),(7.94,29.853)):
        surround(s,u,30.865,v,30.865,style=1)
    for u,v in ((-30.858,-1.953),(1.932,30.858)):
        surround(s,-29.841,u,-29.841,v)
    surround(s,29.857,-30.861,29.857,30.861,style=1)
    basement(s)
    steps(s,5.941,'east')
    steps(s,-16.471,'west')
    # The public deck bypasses the three glass plant areas. Link both
    # ramps to the actual door, in its original hinge space.
    headlands.landing(s.sub(7.,.74,.054,pi),'neighbours',-5.83,1.968)
    measured_path(s,'guild_park_entrance',[(-6.421,-36.592,.443),(-3.567,-34.233,.128),
        (.0,-30.212,.069),(.0,-20.443,.022),(11.363,-19.083,.022),(11.998,.0,.023),
        (8.526,.0,.024)],True)
    measured_path(s,'guild_park_plaza',[(-29.452,.0,.036),(-24.84,.0,.02),(-24.168,19.567,.018),
        (5.951,19.566,.023),(5.958,30.567,.023)],True)
    measured_path(s,'guild_park_east',[(5.947,29.576,.023),(6.487,19.791,.026),
        (11.861,17.53,.03),(12.348,.0,.021),(8.949,.0,.016)],True)
    measured_path(s,'guild_park_west',[(-16.473,30.194,.023),(-16.541,19.902,.019),
              (5.894,19.902,.016)],True)
    return s,t
