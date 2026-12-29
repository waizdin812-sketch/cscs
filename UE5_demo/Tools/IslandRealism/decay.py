"""Damaged masonry, loose objects and windblown growth in abandoned quarters."""
from interchange import *
from functools import lru_cache

FIREBRICK=(.268,.118,.067)
LIME=(.427,.401,.336)
DAMP=(.141,.143,.104)
SLATE=(.149,.164,.161)
OXIDE=(.174,.078,.044)
COBBLE=(.253,.214,.177)
BITUMEN=(.047,.044,.036)
FERN=(.079,.131,.043)
DIRT=(.096,.078,.047)

def prism(g,m,c,q,d):
    """A jagged low poly prism, raised from an oriented polygon."""
    q=np.asarray(q,float)
    q1=q+np.asarray(d)
    g.face(m,c,q1,normal=d);g.face(m,c,q,normal=-np.array(d))
    ctr=q.mean(0)
    for a,b in zip(q,np.roll(q,-1,axis=0)):
        g.face(m,c,[a,b,b+d,a+d],normal=(a+b)*.5-ctr)

def adjust(c,k):return tuple(v*k for v in c)

def ruin(g,b,x,y,w,z,h,left,rng,mat=1,col=FIREBRICK):
    # Dense bond at the foot, stepped fracture through the centre. A few
    # exposed bricks and curved rods remain proud of the broken edge.
    n=max(3,int(h/.194))
    bias=rng.uniform(.34,.87)
    e=x-w*.5*left
    for j in range(n):
        l=w*max(.064,min(1.,1.-bias*j/n+rng.uniform(-.112,.154)))
        a=z+j*h/n
        cap(g,mat,adjust(col,rng.uniform(.82,1.12)),e+l*.5*left,y,a,l,.316,h/n)
        if j%2==0:
            cap(b,1,adjust(FIREBRICK,rng.uniform(.64,1.19)),e+left*(l-.027),y-.043,a,.236,.291,h/n-.018)
    for j in range(3):
        u=e+left*rng.uniform(.04,.168)*w
        a=(u,y,z+h-.08);v=(u+.044,y+.014,z+h+rng.uniform(.09,.369))
        b.beam(9,OXIDE,a,v,.026,.024)
        b.beam(9,OXIDE,v,(v[0]+left*rng.uniform(.03,.172),y-.087,v[2]+rng.uniform(.052,.253)),.027,.024)

def openframe(b,x,y,z,w,h,n=3,m=9,c=OXIDE):
    for j in range(n+1):
        u=x+w*(j/n-.5)
        cap(b,m,c,u,y,z,.049,.118,h)
    for j in (0.,.711,1.):
        box(b,m,c,x,y,z+j*h,w+.042,.124,.053)

def sag(g,m,c,a,b,depth,r=.018,n=10):
    a=np.asarray(a);b=np.asarray(b)
    def pt(k):return a+(b-a)*k-(0.,0.,4*k*(1.-k)*depth)
    for j in range(n):
        g.beam(m,c,pt(j/n),pt((j+1)/n),r,r,(0,0,1))

@lru_cache(maxsize=12)
def broken(k,scale=1.):
    rng=np.random.default_rng(k+48199)
    g=Mesh()
    for j in range(31):
        a=rng.uniform(0.,pi*2.)
        r=rng.uniform(.121,1.731)*scale
        x,y=cos(a)*r,sin(a)*r*.61
        q=scale*(1.94-r/scale)*.63
        w,d,h=rng.uniform(.11,.57)*q,rng.uniform(.087,.36)*q,rng.uniform(.053,.343)*q
        n=5 if j<8 else 4
        s=np.arange(n)*(pi*2/n)+j*.21
        verts=np.array([x+w*np.cos(s),y+d*np.sin(s),np.zeros(n)-.009]).T
        top=[x+w*.21,y+d*.2,h]
        m,col=((1,FIREBRICK),(56,SLATE),(0,LIME),(60,COBBLE))[(j+k)%4]
        c=adjust(col,rng.uniform(.61,1.22))
        for i in range(n):g.face(m,c,[verts[i-1],verts[i],top],normal=(0,0,1))
        if j%7==1:
            g.beam(9,OXIDE,(x,y,h*.77),(x+r*.2,y+.33*q,h+.054),.024,.024,(0,0,1))
    return g

@lru_cache(maxsize=16)
def trail(k):
    """Small leafy shoots and dried seed heads growing through paving."""
    rng=np.random.default_rng(431+k)
    g=Mesh()
    for j in range(29):
        x,y=rng.uniform(-.647,.647),rng.uniform(-.341,.341)
        h=rng.uniform(.057,.596);a=j*1.946
        u=np.array([x,y,-.017]);t=np.array([h*cos(a),h*sin(a),0.])
        side=np.array([-sin(a),cos(a),.0])*rng.uniform(.012,.033)
        c=adjust((DAMP,FERN,(.27,.238,.078))[(k+j//6)%3],rng.uniform(.65,1.61))
        v=u+.171*t+(0.,0.,.674*h);w=v+.271*t+(0.,0.,.326*h)
        for face in ([u-side,u+side,v+.55*side,v-.55*side],[v-.55*side,v+.55*side,w]):
            g.face(36,c,face);g.face(36,c,face[::-1])
        if j%6==1:g.beam(4,adjust(c,1.13),w,v,.019,.012)
    return g

@lru_cache(maxsize=10)
def hanging(k):
    rng=np.random.default_rng(k+129)
    g=Mesh()
    for j in range(7):
        u=np.array([(j-3)*.173,.0,.0])
        for i in range(rng.integers(4,11)):
            v=u+rng.uniform([-.14,-.05,-.33],[.14,.04,-.13])
            v[1]=min(-.03,v[1])
            g.beam(4,DAMP,u,v,.022,.018)
            for side in (-1,1):
                a=v+(.15*side,-.093,-.098)
                b=v+(.086*side,-.143,.051)
                c=v+(.029*side,-.038,-.119)
                col=adjust(FERN,rng.uniform(.49,1.72))
                for f in ([v,b,a],[v,a,c]):g.face(36,col,f,normal=(0.,-1.,0.))
            u=v
    return g

def litter(t,k):
    t.put(broken(k%5),1)
    t.sub(.28,-.19).put(trail(k%9),3)
    if k%3==1:t.plant(2+k%3,-.241,.33,.013,.654+.171*(k%4),.655*k,1)
