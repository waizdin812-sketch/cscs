"""Abandoned piles and weathered decking. Preserve a continuous line of
bearing planks on one side. Broken side stages have real gaps to the water.
"""
from blackwater import *
from decay import prism,sag
from marine import ring,rope

def plank(g,rng,y,z,left,right,w,broken=0,slip=0.,grade=.0):
    u=rng.uniform
    k=u(.52,1.391)
    c=tint(ROTTEN if k<.96 else BARK,k)
    theta=u(-.013,.013)
    def pt(x,q,zr=0.):return np.array([x,y+q+theta*x,z+zr+slip*x+q*grade])
    a,b=left,right
    p=[pt(a,-w*.5),pt(b,-w*.5)]
    if broken>0:
        p.append(pt(b-.163,-w*.27))
        p.append(pt(b+.052,-.013))
        p.append(pt(b-.237,w*.177))
    p.extend([pt(b,w*.5),pt(a,w*.5)])
    if broken<0:
        p.extend([pt(a+.212,w*.228),pt(a-.029,-w*.04),pt(a+.121,-w*.32)])
    # Split a jagged edge into a fan about an interior point to avoid
    # filling its missing wedges on either side of the saw line.
    pivot=pt((a+b)*.5,.0)
    for i,v in enumerate(p):
        q=p[(i+1)%len(p)]
        g.face(6,c,[pivot,v,q],normal=(.0,.0,1.))
        g.face(4,tint(c,.814),[v,q,q-(.0,.0,.069),v-(.0,.0,.069)])
    if rng.random()<.467:
        start=u(a+.11,b-.079)
        stop=max(a+.01,min(b-.018,start+u(.24,.891)))
        if stop>start+.041:
            offset=u(-w*.261,w*.261)
            g.face(6,CHARCOAL,[pt(start,offset,.003),pt(stop,offset+.005,.003),pt(.61*start+.39*stop,offset+.019,.003)],
                   normal=(0,0,1))

def walkway(s,key,pts,width=2.412):
    rng=np.random.default_rng(771617+sum(map(ord,key)))
    u=rng.uniform
    for k,(p,q)in enumerate(zip(pts,pts[1:])):
        x,y,z=p
        dx,dy,dz=np.subtract(q,p)
        turn=atan2(-dx,dy)
        span=np.hypot(dx,dy)
        t=s.sub(x,y,z,turn)
        g,b,q0=Mesh(),Mesh(),Mesh()
        plank_count=round(span/.267)
        unit=span/plank_count
        grade=dz/span
        side=width*.5
        wet=key=='blackpier'
        # Continuous collision on the sound core, with segmented real piles
        # and narrow, physical perimeter rails. No seal on the failed planks.
        def top(v,x,z0):return np.array([x,v,grade*v+z0])
        edge=.864 if wet else min(.95,side-.27)
        g.face(32,BLACK,[top(v,a,.0)for v,a in [(-.271,-edge),(-.271,edge),(span+.271,edge),(span+.271,-edge)]],normal=(.0,.0,1.))
        for a in (-1,1):
            b.beam(4,CHAR,top(-.056,a*(side-.351),-.16),top(span+.056,a*(side-.351),-.16),.171,.192,(1,0,0))
        footprint(t,.0,span*.5,width-.213,span+.818,2,0,1)
        for i in range(plank_count):
            v=(i+.5)*unit
            h=v*grade
            left=-side+u(-.133,.075)
            right=side+u(-.073,.118)
            bad=0
            if (i+3*k)%7 in (0,1)or rng.random()<.146:
                bad=1 if (i//7+k)%2 else -1
                if bad>0:right=max(edge-.074,right-u(.166,.791))
                else:left=min(-edge+.069,left+u(.166,.711))
            plank(b,rng,v,h+u(-.012,.026),left,right,unit-u(.009,.032),bad,u(-.024,.021),grade)
            if i%4==1:
                for a in (-1,1):
                    cap(q0,9,IRON_OXIDE,.711*a,v,h+.015,.026,.027,.021)
            if i%13==3:
                q0.beam(4,CHAR,top(v-unit*.61,-.71,-.104),top(v-.096,side+.073,-.191),.123,.111,(0,0,1))
        n=max(1,round(span/3.451))
        for a in (-1,1):
            last=None
            for j in range(n):
                v=(j+.5)*span/n
                r=u(.097,.164)
                x=(side-.056+u(-.091,.117))*a
                qx,qy=t.xy(x,v)-s.origin[:2]
                if (key=='blackcross' and min(abs(qx-d) for d in (-21.7,-14.637,-3.317,7.711,8.928))<2.79 or
                    key=='blackbranch' and abs(qy)<2.87 or
                    key in ('blackreturn','blackbranch','blackback') and abs(qx+8.62)<2.52 and abs(qy+25.4)<2.58):
                    last=None
                    continue
                h=u(.573,1.253) if rng.random()>.264 else u(-.107,.47)
                bottom=top(v,x,-1.889)
                tip=top(v+u(-.068,.061),x+u(-.112,.114),h)
                tube(g,4,CHAR,bottom,tip,r,7,r*.781)
                if h>.317:
                    m=tip-(0.,0.,.175)
                    for i in range(3):
                        tube(q0,4,ROPE,m+(0.,0.,.039*i),m+(0.,0.,.039*i+.043),r*.94,7)
                    if last is not None and rng.random()>.27:
                        if a<0 and (j+k)%4==1:
                            b.beam(4,ROTTEN,last,m,.089,.106,(0,0,1))
                        else:sag(q0,4,ROPE,last,m,u(.119,.377),.034,7)
                    last=m
                else:last=None
        t.put(g,10,True);t.put(b,11);t.put(q0,1)
        s.scene.stats['wetland_planks']+=plank_count
        s.scene.stats['wetland_boards_m']+=round(span)
    trace(s,key,pts)

def failed(s):
    rng=np.random.default_rng(174672)
    u=rng.uniform
    b,g,q=Mesh(),Mesh(),Mesh()
    for j in range(20):
        if j in (2,3,4,9,13,14,17):continue
        y=.26*j
        drop=.041*y+.017*y**2
        w=.19+u(-.03,.04)
        plank(g,rng,y,-drop-u(.0,.071),-u(.971,1.379),u(.467,1.146),w,1,.04*cos(y*2.1))
    for a in (-1,1):
        b.beam(4,CHAR,(a*.917,.0,-.14),(a*.814,6.173,-.679),.159,.274,(1,0,0))
        for y in (.543,2.87,6.174):
            end=(1.472*a,y,.787-.081*y)
            tube(b,4,BARK,(1.071*a,y,-1.481),end,.157,7,.117)
            if y<6.:
                for i in range(4):
                    z=end[2]-.218+i*.043
                    tube(q,4,ROPE,(1.423*a,y,z),(1.434*a,y,z+.048),.164,8)
                start=np.array((1.492*a,y,end[2]-.137))
                finish=np.array((1.914*a,y+.662,-.541))
                # Free end responds to the breeze at water level.
                for j in range(14):
                    def point(i):return start+(finish-start)*(i/14.)+radial(.52,.196*sin(i*pi/14.),-.119*sin(i*pi/14.))
                    tube(q,75,ROPE,point(j),point(j+1),.024,5)
    s.put(b,10,True);s.put(g,11);s.put(q,1)
    footprint(s,0.,3.14,2.91,5.416,0,0,1)
    s.scene.stats['collapsed_docks']+=1

def route(p):
    s=Local(p,OXBOW,.0)
    start=datum(s)
    for key,pts,w in [('blacklead',start,2.667),('blackcross',CROSS,3.24),('blackpier',PIER,2.343),
                       ('blackreturn',RETURN,2.471),('blackback',BACK,2.713),('blackbranch',BRANCH,3.026)]:
        walkway(s,key,pts,w)
    failed(s.sub(49.21,6.541,.151,-1.351))
    failed(s.sub(-43.11,-24.7,.351,pi*.5))
    failed(s.sub(-11.71,84.4,.642,pi*.5))
    failed(s.sub(9.621,-23.311,PLATFORM,-2.461))
    named(s.sub(-10.187,109.71,3.56,pi-.168),'黑 水 柏 沼',2.632,.71,'#252821',second='BLACKWATER CYPRESS',material=4)
    b=Mesh()
    for x in (-11.13,-9.26):
        tube(b,4,CHAR,(x,109.713,.822),(x,109.68,4.19),.097,6)
    s.put(b,11)
    p.destination('黑水柏沼 · 废弃水寨',s,-3.317,.0,PLATFORM+.061)
