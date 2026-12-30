"""Dead cypress knees, twisted crowns, hanging moss and windfalls.
All stems come from one swept skeleton. Subdivide only at the first two
orders of forks, leaving the finest branches to the nearest stream cells.
"""
from interchange import *
from functools import lru_cache
BARK=(.132,.099,.067)
DEAD=(.167,.154,.121)
CHAR=(.056,.044,.034)
PITH=(.291,.237,.153)
WET=(.043,.056,.038)
LICHEN=(.161,.191,.118)
NIGHT=(.062,.093,.065)

def radial(a,r=1.,z=0.):return np.array([r*cos(a),r*sin(a),z])
def normal(x):return x/max(np.linalg.norm(x),.00001)

def bough(g,c,pts,radii,n,seed,m=4,growth=.0):
    """Parallel transport around bends. Long wood UV runs from root to tip."""
    pts=np.asarray(pts)
    axis=np.gradient(pts,axis=0)
    tangent=axis/np.maximum(.0001,np.linalg.norm(axis,axis=1,keepdims=True))
    ring=[]
    ix=g.start(m)
    dp=np.r_[0.,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
    b=np.array([0.,1.,.0]) if abs(tangent[0][1])<.78 else np.array([1.,.0,.0])
    for i,(p,t,r) in enumerate(zip(pts,tangent,radii)):
        v=normal(np.cross(t,b))
        b=normal(np.cross(v,t))
        loop=[]
        for j in range(n):
            a=2*pi*j/n
            w=r*(1.+.087*sin(j*9.634+.712*i+seed)+growth*.18*cos(a*5.+.32*i+seed))
            a+=.086*sin(dp[i]+seed)
            loop.append(p+w*(cos(a)*b+sin(a)*v))
        ring.append(loop)
    for i,(p,q)in enumerate(zip(ring,ring[1:])):
        for j in range(n):
            k=(j+1)%n
            edge=max(.022,radii[i])*pi*2./n
            uv=[(dp[i],j*edge),(dp[i],(j+1)*edge),(dp[i+1],(j+1)*edge),(dp[i+1],j*edge)]
            shade=.824+.143*cos(seed+j*1.873)+.092*sin(i*2.212+j*.389)
            if growth>0 and min(pts[i,2],pts[i+1,2])<1.53:shade*=.69
            g.face(m,tint(c,shade),[p[j],p[k],q[k],q[j]],uv)
    g.curve(m,ix,.48)
    if radii[-1]>.054:g.face(m,PITH,ring[-1],normal=tangent[-1])

def drape(g,p,origin,width,length,rng):
    # Narrow ribbons of Spanish moss, branches visible between clumps.
    u=rng.uniform
    for j in range(9):
        a=u(.0,6.28)
        bot=p+radial(a,u(.06,width),-length*u(.46,1.19))
        bot[2]=max(.173,bot[2])
        start=p+radial(a,u(.0,.08),-.028)
        mid=(bot+start)*.5+radial(a+.367,u(.0,.083),-.095)
        colour=tint(LICHEN if j%3 else NIGHT,u(.667,1.191))
        w=radial(a+1.,u(.023,.068))
        r=radial(a-1.,u(.014,.051))
        g.face(59,colour,[start-w*.41,start+w*.42,mid+r,mid-r])
        g.face(59,tint(colour,.72),[mid-r,mid+r,bot+w*.16,bot-w*.16])
    bough(g,NIGHT,[origin,p,bot],[.055,.044,.011],4,11,59)

@lru_cache(maxsize=24)
def oak(seed,swamp):
    rng=np.random.default_rng(seed*23+861104+int(swamp)*41)
    u=rng.uniform
    base,crown,small,moss=Mesh(),Mesh(),Mesh(),Mesh()
    h= u(7.91,16.71) if seed%5 else u(2.38,6.71)
    r=u(.224,.533)
    trunk=tint(DEAD if seed%4==1 else BARK,u(.715,1.281))
    heading=u(.0,2.*pi)
    lean=radial(heading,u(.036,.232))
    bend=radial(heading+1.571,u(.088,.281))
    def stem(t):
        return np.array([0.,0.,h*t])+t*h*lean+bend*(2.1*sin(t*5.32)+sin(t*12.137))
    ts=[-.038,.038,.127,.256,.39,.55,.718,.84,.957,1.]
    radii=np.array([1.98,1.526,1.112,.936,.86,.737,.54,.42,.316,.129])*r
    if h<7.:radii[-4:]=[.852*r,.813*r,.774*r,.732*r]
    pts=[stem(q)for q in ts]
    pts[0]=np.array([.0,.0,-.46]);pts[1]*=(.19,.19,1)
    bough(base,trunk,pts,radii,12,seed,4,.88)
    for j in range(6 if swamp else 4):
        a=heading+j*2.417+u(-.371,.36)
        length=u(2.04,5.32)*r
        root=[pts[1]+radial(a,.43*r,u(.12,.72)),radial(a,1.284*r,u(.23,.517)),
              radial(a-.198,length*.737,u(.0,.239)),radial(a+.137,length,-.264)]
        bough(base,trunk,root,[.41*r,.507*r,.321*r,.136*r],5,2*j,6,.72)
        if swamp:
            knee=radial(a+.1,length+.281,-.258)
            bough(crown,CHAR,[knee,knee+radial(a,.044,.571),knee+radial(a,.171,u(.74,1.613))],
                 [.187,.117,.048],6,j,4,.411)
    if h<7.:
        for j in range(9):
            a=j*.698
            lo=pts[-2]+radial(a,.69*r);tip=pts[-1]+radial(a,.774*r,u(-.352,.611))
            g=crown
            g.face(4,trunk,[lo-radial(a+1.58,.091),lo+radial(a+1.58,.081),tip])
        return base,crown,small,moss
    def fork(p,direction,length,rad,depth):
        count=4 if depth==2 else 3
        v=direction
        pts=[p]
        for i in range(count):
            v=normal(.87*v+radial(u(0.,6.28),u(.19,.539),u(-.331,.41)))
            pts.append(pts[-1]+v*(length/count))
        radii=np.linspace(rad,max(.008,rad*(.22 if depth>0 else .087)),len(pts))
        target=crown if depth>=1 else small
        bough(target,trunk,pts,radii,6 if depth==2 else 4,seed)
        if swamp and depth>0 and rng.random()<(.54 if depth==2 else .133):
            if pts[-2][2]>1.251:drape(moss,pts[-2],pts[1],u(.145,.392),u(1.43,4.183),rng)
        if depth==0:return
        for j in range(2+(int(depth==2 and rng.random()>.45))):
            idx=1+(j+int(rng.integers(0,2)))%(count-1)
            b=normal(pts[idx+1]-pts[idx])
            out=normal(.74*b+radial(u(0,pi*2),u(.37,.8),u(.06,1.) if j%2 else u(-.49,.63)))
            fork(pts[idx],out,u(.493,.827)*length,rad*.417,depth-1)
    for j in range(8 if swamp else 10):
        index=2+j%7
        t=ts[index]
        a=heading+2.399*j+u(-.52,.53)
        d=normal(radial(a,1.,t-.49+u(-.36,.526)))
        fork(pts[index],d,h*u(.119,.316),r*(1.-t*.644)*u(.292,.498),2)
    return base,crown,small,moss

def plant(t,k,swamp=True):
    g,b,c,d=oak(k,swamp)
    t.put(g,10,True)
    t.put(b,11)
    t.put(c,1)
    if swamp:t.put(d,1)
    footprint(t,0.,0.,1.392,1.392,0,0,1)
    t.scene.stats['cypresses' if swamp else 'deadwood']+=1
