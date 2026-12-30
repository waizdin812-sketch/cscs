"""Drainage, ballast and shelterbelts along the railway causeway.

A treeless section above the throat lets the pilot read the turnout signal
and leaves the electric clearance envelope including the banked branch.
"""
from waterworks import *
from region import height,sample
from bluffs import pitched
import sidings

SHELL=(.28,.263,.222)
SLAG=(.142,.158,.146)
LAST=(.327,.289,.241)

def verge(s,rng,x,y,scale,canopy=False):
    p=s.scene
    pos=s.xy(x,y)
    z=float(height(p.h,[pos])[0])
    if z<1.32 or sample(p.roof,pos)>0 or sample(p.road,pos)>42:return False
    grade=height(p.h,pos+np.array([[.92,0.],[-.92,0.],[.0,.92],[.0,-.92]]))
    if np.ptp(grade)>1.44:return False
    a=float(rng.random()*pi*2)
    if canopy:
        s.plant(int(rng.choice([10,11,11,12])),x,y,z-s.origin[2]-.129,scale,a,11)
        p.stats['rail_plantings']+=1
    else:
        s.plant(int(rng.choice([6,15,16,24,25])),x,y,z-s.origin[2]-.103,scale,a,1)
        p.stats['rail_shrubs']+=1
    return True

def riprap(s,rng):
    p=s.scene
    # Follow the low tide line. The abutment and pontoon use separate
    # profiles so no loose stones are left under the moving trains.
    for j in range(442):
        mode=j%3
        if mode==0:
            x,y=rng.uniform(-42.,113.),rng.uniform(-132.,-97.)
        elif mode==1:
            x,y=rng.uniform(118.,149.),rng.uniform(-103.,58.)
        else:
            x,y=rng.uniform(73.,134.),rng.uniform(60.,127.)
        q=s.xy(x,y)
        z=float(height(p.h,[q])[0])
        if not -.486<z<3.196 or sample(p.road,q)>14:continue
        slope=height(p.h,q+np.array([[2.,.0],[-2.,.0],[.0,2.],[.0,-2.]]))
        a=atan2(slope[2]-slope[3],slope[0]-slope[1])
        size=rng.uniform(.618,1.787)
        for k in range(int(rng.integers(3,8))):
            away=rng.normal(0.,.437)
            along=rng.normal(0.,1.297)*size
            boxpos=q+(away*cos(a)-along*sin(a),away*sin(a)+along*cos(a))
            w=size*rng.uniform(.421,1.391)
            base=float(height(p.h,[boxpos])[0])
            pitched(p,int(rng.choice([8,9,20,22])),(*boxpos,base-.467*w),
                a+rng.uniform(-.311,.334),rng.uniform(.0,.33),
                (w*1.164,w*1.277,w*1.392),11 if k<3 else 1)
            p.stats['rail_rocks']+=1

def beds(s,rng):
    # The narrow green strip between the two lines is a sloped cess.
    # Use the same half-spacing as the catenary masts and service track.
    for y in np.arange(-67.,49.,11.):
        t=s.sub(63.097,y+5.5)
        g=Mesh();b=Mesh()
        for side in (-1,1):
            a=side*.358
            # Lapped troughs channel the run-off under the axle counter.
            box(g,0,SHELL,a,.0,-.391,.141,11.063,.41)
            box(b,68,SLAG,a,.0,-.168,.139,11.053,.026)
            for j in range(11):
                box(b,0,LAST,a,j-4.923,-.167,.169,.024,.033)
        box(g,56,SLAG,.0,.0,-.454,.723,11.025,.178)
        for i in range(4):
            box(b,68,PEWTER,.0,-5.3+i*.089,-.138,.769,.042,.043)
        for x1,x2,h1,h2 in ((-1.867,-.417,-.887,-.211),(.394,1.934,-.227,-.242),
                            (1.934,2.136,-.242,-.337),(2.135,4.904,-.337,-.864)):
            g.face(56,SLAG if x1<0. else SHELL,[(x1,-5.516,h1),(x2,-5.516,h2),(x2,5.506,h2),(x1,5.506,h1)],normal=(h1-h2,.0,x2-x1))
        for j in range(19):
            x=rng.uniform(.604,2.677)
            r=rng.uniform(.034,.144)
            t.plant(int(rng.choice([8,9])),x,rng.uniform(-5.5,5.5),-.242-.226*max(.0,x-1.929)-.48*r,
                    (r*1.251,r*.874,r),rng.uniform(.0,6.24),3)
        t.put(g,11);t.put(b,1)
    for y in (-55.,-10.,18.,45.):
        q=s.sub(64.292,y)
        g,b=Mesh(),Mesh()
        box(g,0,LAST,.0,.0,-.413,.79,1.013,.862)
        box(g,68,PEWTER,.0,.0,.42,.43,.773,.797)
        for a in (-1,1):
            box(b,69,SLATE,a*.228,.0,.417,.04,.713,.706)
            box(b,69,WARNING,a*.258,.0,.387,.02,.197,.158)
        box(b,68,BRUSH,.0,.0,.829,.517,.846,.065)
        q.put(g,11);q.put(b,1)

def shelter(p):
    s=p.sites[3][1]
    rng=np.random.default_rng(360231)
    riprap(s,rng)
    beds(s,rng)
    # Keep the two seaward faces of the warehouses clear of tree crowns.
    # The gaps separate vehicle exits from the service track and leave
    # views through from the far end of the passenger platform.
    for x0,x1,y0,y1,n in ((-29.,82.,-105.8,-97.6,13),
                           (103.67,114.,-92.5,-75.5,5),
                           (119.1,126.4,-72.,43.,19),
                           (77.2,109.,57.4,88.,13),
                           (48.2,76.,-82.35,-79.787,4)):
        for j in range(n):
            wide=x1-x0>=y1-y0
            k=(j+rng.uniform(.23,.76))/n
            x=x0+(x1-x0)*(k if wide else rng.random())
            y=y0+(y1-y0)*(rng.random() if wide else k)
            if rng.random()>.124:verge(s,rng,x,y,rng.uniform(4.163,8.146),True)
            for q in range(int(rng.integers(5,18))):
                u=float(np.clip(x+rng.normal(.0,2.753),x0,x1))
                v=float(np.clip(y+rng.normal(.0,2.117),y0,y1))
                verge(s,rng,u,v,rng.uniform(.394,1.437))
    for j in range(6):
        t=s.sub(55.017+j*3.811,-80.922,-.036,.03*sin(j))
        g=Mesh()
        box(g,0,SHELL,.0,.0,-.031,3.514,.852,.384)
        box(g,36,SLAG,.0,.0,.142,3.346,.708,.127)
        t.put(g,11)
        hedge(t,3.281,j,.162)
    sound(s,'Rustle',97.613,54.947,2.6,64.,.224,pitch=1.058)
    sound(s,'Quay',109.217,-87.644,2.3,74.,.199,pitch=.938)
    sound(s,'Rustle',51.182,-100.656,2.891,49.,.267,pitch=1.17)
