"""Components of the former mutual-aid burial ground at Songya Ridge."""
from math import pi,sin,cos
import random
import numpy as np
from burial import SLAB,UP,unit
from craft import loft

def stamp(g,ground):
    """Encode local rising damp from the *actual* slope, including walls,
    eaves and steps. Negative atlas U indicates unlettered stone."""
    if 35 not in g.parts:return
    points,tr=g.parts.pop(35)
    target,triangles=g.parts[SLAB]
    start=len(target)
    heights={}
    for point in points:
        x,z,y=point[:3]
        key=(round(x*8),round(y*8))
        if key not in heights:heights[key]=ground(key[0]/8,key[1]/8)
        target.append((*point[:9],-1.,z-heights[key]))
    triangles.extend([(i+start,j+start,k+start) for i,j,k in tr])

def tablet(f,A):
    """The panel slots into the two jambs. Projecting drip, lipped stone
    tenons and recessed inscriptions remain legible under raking light."""
    grey=np.array([.318,.314,.278])
    # The upper inscription occupies the last row of the rubbing atlas.
    def loop(w,y,b,t,clip):
        return [A(x,y,z) for x,z in ((-w+clip,b),(w-clip,b),(w,b+clip),(w,t-clip),
                    (w-clip,t),(-w+clip,t),(-w,t-clip),(-w,b+clip))]
    for s in (-1,1):
        front=[loop(*a) for a in [(1.119,s*.139,3.677,4.338,.043),(1.09,s*.21,3.711,4.321,.039),
                                   (1.014,s*.204,3.753,4.277,.048),(.981,s*.174,3.791,4.238,.021)]]
        for j,(a,b) in enumerate(zip(front,front[1:])):
            for i in range(8):f.face(35,grey*[.923,1.143,.741][j],[a[i-1],a[i],b[i],b[i-1]])
        if s<0:
            uv=[(.5-p[0]*.493, .801+(4.238-p[2])*.429) for p in front[-1]]
            f.face(SLAB,grey*.924,front[-1],uv,normal=(0,-1,0))
        else:f.face(35,grey*.832,front[-1],normal=(0,1,0))
        # Load-spreading crescent shim cut in the long lower stone.
        for hand in (-1,1):
            x=1.936*hand
            outline=[(.0,.164),(.59,.164),(.623,.276),(.443,.314),(.376,.508),(.385,.657),
                     (.412,.735),(.371,.813),(.294,.839),(.281,1.218),(.119,1.422),(.0,1.463)]
            def shape(v,h):return A(x+v*hand,s*(.233+v*.919),h)
            # The old rear eastern buttress is broken below the seating.
            if s>0 and hand<0:continue
            mid=[shape(v,h) for v,h in outline]
            for k in (-1,1):
                rim=[p+k*A.X*.124 for p in mid]
                for j in range(1,len(rim)-1):
                    f.face(35,grey*.83,[rim[-1],rim[j-1],rim[j]],normal=k*A.X)
            for j,p in enumerate(mid):
                q=mid[j-1]
                f.face(35,grey*.87,[p-A.X*.124,p+A.X*.124,q+A.X*.124,q-A.X*.124])
    # Exposed ends of the two lower beam joints. Large bosses support the
    # central header, the capillary cut below them drains towards the sides.
    for sign in (-1,1):
        for x in (-1.232,1.232):
            rings=[]
            for d,w,h in [(.179,.138,.161),(.281,.127,.155),(.339,.097,.119)]:
                rings.append([A(x+a*w,sign*d,3.011+b*h) for a,b in
                          [(-1,-.744),(-.749,-1),(.782,-1),(1,-.764),(1,.735),(.745,1),(-.754,1),(-1,.722)]])
            loft(f,35,grey*.93,rings)
        for side in (-1,1):
            A.block(f,35,grey*.92,(.606*side,sign*.216,3.236),(1.195,.055,.064))
            A.block(f,35,grey*.789,(.569*side,sign*.216,2.813),(1.121,.029,.052))
        # The surviving binding stone has a small washed-out sunken field.
        for k in range(2):
            rim=loop(.985-.056*k,sign*(.229-.011*k),2.863+.023*k,3.193-.029*k,.072)
            if k:
                for i,p in enumerate(rim):f.face(35,grey*.861,[previous[i-1],previous[i],p,rim[i-1]])
                f.face(35,grey*.891,rim,normal=(0.,sign,0.))
            previous=rim

def vines(f,A,w,ridge):
    """Woody gable climbers rooted at the broken bay. Climbs on the
    lattice, hangs from exposed rafter ends and spans very short gaps."""
    from burial import skin
    rng=random.Random(161219)
    r=rng.uniform
    def stem(seq,start,tail=0.):
        rows=[]
        uv=[]
        d=0.
        prev=A.Y
        for i,p in enumerate(seq):
            t=i/(len(seq)-1)
            tangent=unit(seq[min(i+1,len(seq)-1)]-seq[max(0,i-1)])
            if abs(np.dot(tangent,prev))>.923:prev=UP if abs(tangent[2])<.83 else A.X
            normal=unit(np.cross(prev,tangent))
            prev=unit(np.cross(tangent,normal))
            rad=start*(1-t)+max(.0013,tail)*t
            n=4 if start<.017 else 6
            if i:d+=np.linalg.norm(p-seq[i-1])
            rows.append([p+rad*(cos(2*pi*j/n)*prev+sin(2*pi*j/n)*normal) for j in range(n)])
            uv.append([(d,2*pi*j*start/n) for j in range(n)])
        skin(f,48,rows,np.array([.211,.143,.091])*r(.663,1.278),uv,True)
    for j in range(6):
        u=w-.144+r(-.36,.131)
        def branch(t):
            return A(u+.216*sin(t*6.74+j)+.171*cos(6.17*t+j*.2)-.493*t*t,
                     -.566-.406*t-.057*sin(t*9.7+j),-.112+3.216*t)
        path=[branch(i/12) for i in range(13)]
        stem(path,r(.013,.039),.006)
        for k in range(2,12,2):
            a=path[k]
            e=path[k+1]
            shift=A.X*r(-.393,.288)-A.Y*r(.016,.146)
            stem([a,a+shift*.4+UP*.231,e+shift,e+shift*1.358-UP*.164],.0061)
        upper=path[-1]
        for k in range(4):
            a=u-r(.017,1.33)
            anchor=A(a,-1.22,3.189+max(0.,a/w)**4*.271)
            stem([upper,(anchor+upper)*.5-UP*r(.055,.24),anchor],.009)
            length=r(.31,1.73)
            pend=[anchor+A.X*(.136*sin(i*.888+k)-.136*sin(k)+i*.011)+A.Y*.091*sin(.609*i)
                  -UP*(length*i/9) for i in range(10)]
            stem(pend,.0067)
            if k%2:
                for i in (3,6):
                    off=A.X*r(-.224,.202)
                    stem([pend[i],pend[i+1]+off*.433,pend[i+1]+off-UP*.246],.0038)
    # A few vines travel over the unroofed bay, caught around surviving
    # battens. Keep the rafters visible through the centre of the gap.
    for j in range(9):
        x=w*r(.53,.987)
        line=[]
        for i in range(8):
            t=i/7
            z=ridge-1.161*(1.-max(0.,1.-t)**1.438)
            q=x+.158*cos(t*4.121+j)
            line.append(A(q,-1.23*t,z+.108+(.147+.193*t)*(q/(w+.29))**5))
        stem(line,r(.006,.013))
