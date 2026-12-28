"""Pioneer growth, ferns, last year's sedges and windrows along the forest floor.

All centres are on the measured surface. Scatter in local tangent planes at the
litter line. The near plants share a handful of bend profiles and one batch per
material per cell. They do not take part in the path or marker collision.
"""
import random
from math import sin,cos,pi,hypot
from collections import Counter
import numpy as np
from mesh import Mesh,transform
from burial import UP,LEAF,unit

def vector(a):return np.array([cos(a),sin(a),0.])

def ribbon(g,rings,c,u=.0,normals=True):
    """Tapered, wind-bent leaves. Preserve the changing pitch at the bend.
    Normals follow the upright canopy rather than an inverted blade back."""
    v,t=g.parts[LEAF]
    start=len(v)
    for k,(p,w,h) in enumerate(rings):
        tangent=unit(rings[min(k+1,len(rings)-1)][0]-rings[max(0,k-1)][0])
        n=unit(np.cross(w,tangent))
        if n[-1]<0:n=-n
        n=unit(n*.46+UP*.87) if normals else n
        shade=.76+.24*h
        for side in (-1,1):
            q=p+side*w
            normal=unit(n+side*.227*unit(w))
            v.append((*q[[0,2,1]],*normal[[0,2,1]],*(c*shade),u+.5+.499*side,h))
        if k:
            a=start+2*k
            t.extend([(a-2,a,a-1),(a-1,a,a+1)])

def bunch(kind,phase):
    g=Mesh()
    rng=random.Random(12134+phase*191+kind*73)
    r=rng.uniform
    if kind<=2:
        # Cyperaceae at the foot, fine fescue on the dry bank and loose
        # golden oat heads on unvisited shoulders. The oldest leaves droop.
        count=(18,23,19)[kind]
        green=[(.197,.221,.059),(.133,.181,.039),(.251,.208,.087)][kind]
        for k in range(count):
            a=2.4*k+r(-.43,.43)
            mid=vector(a)
            cross=vector(a+pi/2)*r(.0038,.0081)
            old=r(0,1)<(.302,.146,.684)[kind]
            colour=np.array((.344,.261,.103) if old else green)*r(.64,1.19)
            h=r(.123,.286)*(1.37 if kind==1 else 1.)
            seed=kind==2 and k%6==1
            if seed:h+=.142
            d=r(.028,.225)*(.36 if seed else 1.)
            fall=r(.37,.78) if old and not seed else r(.072,.312)
            x=mid*r(.009,.091)-UP*.028
            b=x+mid*d*.283+UP*h*.572
            c=x+mid*d+UP*h*(1.-fall*.47)
            tip=x+mid*d*1.256+UP*h*(1.077-fall)
            ribbon(g,[(x,cross,.0),(b,cross*.85,.521),(c,cross*.46,.839),(tip,cross*.067,1.)],colour)
            if seed:
                head=unit(tip-c)
                ribbon(g,[(tip,cross*.271,.62),(tip+head*.022,cross*1.053,.78),
                          (tip+head*.061,cross*.124,1.)],np.array((.439,.321,.161)))
    elif kind==3:
        # Pinnate fronds on the damp sides of the rocks and around roots.
        for j in range(5):
            d=vector(j*2.404)
            o=d*.013-UP*.039
            side=vector(j*2.404+pi/2)
            h,l=r(.186,.314),r(.193,.391)
            c=np.array((.102,.177,.043))*r(.73,1.3)
            pt=lambda t:o+d*(l*t**1.37)+UP*h*sin(t*2.289)
            ribbon(g,[(pt(t),side*.0032,t) for t in [0.,.25,.5,.75,1.]],c)
            for k in range(5):
                fract=.257+k*.153
                for s in (-1,1):
                    b=pt(fract+.035*s)
                    offset=s*side*(.073-.031*fract)+d*.05+UP*(.047-fract*.062)
                    w=unit(d-s*side*.51)*.016*sin(fract*2.74)
                    ribbon(g,[(b,w*.74,.251),(b+offset*.411+UP*.012,w,.72),(b+offset,w*.076,.965)],c*r(.8,1.3))
    elif kind==4:
        # Fallen maple and poplar leaves catch in sheltered eddies. Petioles
        # point into the drift. Curl and broken edges read from a low camera.
        for k in range(8):
            a=r(-1.591,1.823)
            d=vector(a)
            w=vector(a+pi/2)
            centre=np.array([r(-.153,.173),r(-.101,.116),r(.005,.021)])
            l=r(.046,.134)
            side=w*l*r(.189,.339)
            c=np.array(rng.choice([(.314,.173,.064),(.233,.147,.067),(.483,.337,.211),(.231,.211,.118)]))*r(.671,1.079)
            ribbon(g,[(centre-d*l*.535+UP*.014,side*.109,.0),
                      (centre-d*l*.258+UP*.003,side*.875,.31),
                      (centre+d*l*.112+UP*.001,side,.643),
                      (centre+d*l*.462+UP*.013,side*.087,1.)],c,u=2.)
    else:
        # A cluster of schist flakes, with the broad face parallel to the
        # terrain at placement. No tall randomly scattered boulders.
        for i in range(5 if kind==5 else 2):
            axis=r(-pi,pi)
            x,y=vector(axis),vector(axis+pi/2)
            d=r(.031,.075) if kind==5 else r(.125,.229)
            z=d*r(.225,.513)
            o=vector(i*2.42)*d*r(.951,1.523)
            c=np.array(rng.choice([(.29,.248,.164),(.362,.319,.251),(.215,.206,.158),(.166,.154,.113)]))*r(.693,1.104)
            pts=[]
            for j in range(6):
                t=j*1.0472+r(-.18,.216)
                pts.append(d*r(.826,1.126)*(x*cos(t)+y*.711*sin(t)))
            tops=[o+p*r(.623,.877)+UP*z*r(.59,1.07) for p in pts]
            for j in range(6):
                g.face(35,c*.743,[o+pts[j-1]-UP*z,o+pts[j]-UP*z,tops[j],tops[j-1]])
                g.face(35,c*r(.92,1.081),[tops[j-1],tops[j],o+UP*z],normal=UP)
    return g

def lay(pack,origin,cover,ground,cap,plots):
    X,Y,Z=origin
    rng=random.Random(502473)
    r=rng.uniform
    kinds=('fescue','sedge','oats','bracken','fallen_leaf','shale','step')
    count=Counter()
    for i in range(7):
        for j in range(3):pack.register(('drift',i,j),bunch(i,j))
    for label,slot in [('pine_shrub',-3),('tuft',-5)]:
        pack.cache[label]=[(slot,0)]
    def stamp(i,x,y,z,width,high,angle,gx=0.,gy=0.,lum=1.):
        # Shear the root plane on a bank so neither leaf beds nor loose
        # clods float on one side or sink through on the other.
        mat=transform((X+x,Y+y,Z+z),angle,(width,width,high))
        mat[4]=gx*mat[0]+gy*mat[8]
        mat[6]=gx*mat[2]+gy*mat[10]
        amt=np.asarray([lum,lum,lum])
        pack.put(('drift',i,rng.randrange(3)),'woodland_'+kinds[i],mat,15,amt)
        count[kinds[i]]+=1
    def base(x,y):return ground(x,y)+cap(x,y,cover(x,y))
    def land(i,x,y,scale=1.,spin=None,lift=0.,light=1.):
        z=base(x,y)
        gx=(base(x+.095,y)-z)/.095
        gy=(base(x,y+.095)-z)/.095
        stamp(i,x,y,z+lift,scale,scale*r(.741,1.161),r(-pi,pi) if spin is None else spin,gx,gy,light)
    shrubs=[]
    # Broken colonies with dense edges, open mineral soil on the main
    # path. Most of each bank remains visible through the shorter grass.
    for _ in range(2650):
        x,y=r(-14.32,14.32),r(-14.83,14.48)
        growth,shade,tread=cover(x,y)
        if cap(x,y,(growth,shade,tread))<.003:continue
        dx,dy=abs(x+12),abs(y+9)
        if dx<.42 and -10.1<y<6.5 or dy<.3 and 1.67<abs(x)<12.5:continue
        if dx<.894 and -1.38<y<5.245 or dy<.82 and 3.351<x<6.776:continue
        if hypot(abs(x)-2,y+9)<.647:continue
        if abs(x)<1.58 and abs(y+9)<.78:continue
        p=min(plots,key=lambda q:((q.x-x)*1.417)**2+(q.y-y)**2)
        u,v=p.uv(x,y)
        radius=hypot(u/(p.w+.038),(v+.142)/1.257)
        if abs(u)<.437 and .48<v<1.316 or radius<.823:continue
        margin=r(.01,.509)
        if tread>.414 or abs(x)<.719:
            # Traffic removes most litter except against the uphill edge.
            if r(0,1)<.238+.186*shade:land(4,x,y,r(.574,1.213),r(-.917,.841))
            elif r(0,1)<.169:land(5,x,y,r(.419,1.21),lift=-.009)
            continue
        side=(dx<1.173 and y<6.) or (dy<1.519 and abs(x)>2) or shade>.33 or y>10.41
        if growth<margin and not side:continue
        if side and radius>1.373 and r(0,1)<.154 and min([12.]+[hypot(x-a,y-b) for a,b in shrubs])>1.192:
            size=r(.723,1.387) if abs(x)>8.02 else r(.628,.896)
            pack.put('pine_shrub','woodland_shrub',transform((X+x,Y+y,Z+base(x,y)),r(-pi,pi),(size,)*3),1)
            shrubs.append((x,y))
            count['shrubs']+=1
        if r(.0,1.)<.371+.246*shade:
            land(4,x,y,r(.711,1.329),r(-1.344,.714))
        if r(.0,1.)<.132:land(5,x,y,r(.644,1.397),lift=-.006)
        if abs(x)<.917:continue
        # A native tuft carries 6422 triangles. Reserve the scan for
        # irregular clumps. The blades on the bank are swept ribbons.
        if r(.0,1.)<.091:
            size=r(.712,1.384)*(.89+.19*shade)
            pack.put('tuft','woodland_tuft',transform((X+x,Y+y,Z+base(x,y)),r(-pi,pi),(size,)*3),1)
            count['tufts']+=1
        patch=.57+.29*sin(1.48*y+.981*x)+.21*sin(x*.57-y*.41)
        kind=3 if shade>.433 and r(.0,1.)<.759 else 1 if patch>.66 and growth>.39 else 2 if patch<.42 and shade<.6 else 0
        width=r(.584,1.262)*(.732+growth*.518+.234*shade)
        for j in range(1 if kind==3 else int(1.55+r(0,2.6))):
            a=r(-pi,pi)
            d=r(.081,.231) if j else 0.
            tx,ty=x+d*cos(a),y+d*sin(a)
            if abs(tx)<.787 or cover(tx,ty)[2]>.416:continue
            land(kind,tx,ty,width*(r(.49,.862) if j else 1.),light=r(.761,1.146))
    for p in plots:
        # Colonisation starts at the foot of the filled bank. The downhill
        # toe slips first. Only a few crowns remain completely bare.
        for _ in range(int(13+33*p.age)):
            a=r(-pi,pi)
            t=r(max(.04,.598-.609*p.age),.886)
            u,b,z=p.bankpoint(t,a)
            if b>.294 and abs(u)<.461:continue
            x,y=p.xy(u,b)
            h=p.z(u,b)+z
            if h<base(x,y)+.012:continue
            def point(rt,q):
                up,bp,hp=p.bankpoint(rt,q)
                return np.array([*p.xy(up,bp),p.z(up,bp)+hp])
            norm=unit(np.cross(point(t+.01,a)-point(t-.01,a),point(t,a+.022)-point(t,a-.022)))
            if abs(norm[2])<.595:continue
            gx,gy=-norm[:2]/norm[2]
            k=4 if r(0,1)<.161 else 5 if r(0,1)<.166 else 2 if p.age>.518 else 0
            size=r(.414,.867) if k<4 else r(.361,.853)
            stamp(k,x,y,h-(.004 if k==4 else .017),size,size*r(.613,1.102),r(-pi,pi),gx,gy,r(.644,.927))
        if not p.bank or p.age>.452:
            for sign in (-1,1):
                x,y=p.xy(sign*(p.width+.201),1.08)
                land(2 if p.shade<.471 else 3,x,y,r(.558,1.093))
    # Paving fragments emerge on the worn path. Leave missing treads and a
    # narrow seam of wet clay between consecutive slabs, widest at the gate.
    for y in np.arange(-14.4,12.4,.524):
        if abs(y+9)<1.018:continue
        if r(.0,1.)>(.828 if y<-4 else .389):continue
        u=.272*sin(.413*y)+r(-.169,.157)
        land(6,u,y,r(.739,1.041),r(-.463,.684),lift=-.027)
        if r(.0,1.)<.45:land(5,u+r(-.572,.572),y+r(-.33,.33),.928,lift=-.01)
    print('woodland drifts',sum(count.values()),count)
