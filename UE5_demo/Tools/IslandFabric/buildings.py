"""Rebuild standard bays and cabinet assemblies in local coordinates, preserving the glass plane."""
import math
from pack import entries,Counter,defaultdict
from mesh import *
from village import stone,white,iron,cedar,zinc

def edit_wall(v):
    # Source comprises pairs of piers, head and apron boxes, and an optional doorway.
    out=v.copy()
    for p in out.reshape(-1,24,11):
        x,z,y=p[:,:3].T
        center=(x.min()+x.max())/2
        pier=np.ptp(z)>3.74
        broad=np.ptp(x)>2.
        door=abs(center)<1.36 and len(v)==456
        if pier:
            depth=.38 if abs(center)>6.55 else .302 if abs(center)>3 else .235
            if np.ptp(x)<.3:depth+=.095
            if door:depth=.153
        elif z.min()>2:
            depth=.35 if door else .277 if broad else .225
        else:depth=.148 if broad else .196
        # The inner plane and opening dimensions stay fixed. Each exterior return follows its own pier.
        y[y<-.11]=-depth
    return out

def wall(v):
    return len(v) in (456,480) and np.allclose(v[:,:3].min(0),[-7,0,-.115],atol=.001) and np.allclose(v[:,:3].max(0),[7,3.8,.115],atol=.001)

def bay(panes,solar,entrance):
    g=Mesh()
    for q in panes.reshape(-1,4,11):
        lo=q[:,1].min();top=q[:,1].max();w=np.ptp(q[:,0]);x=q[:,0].mean()
        if lo>.5:
            # A sloped sill with a hanging drip edge outside the built-up wall face.
            g.rail(0,stone,[(x-w/2-.092,0,lo),(x+w/2+.092,0,lo)],
                   [(.07,-.045),(.465,-.089),(.465,-.168),(.401,-.168),(.401,-.131),(.123,-.131)])
        if solar and not entrance:
            # Paired ribs cantilever off the window head; leave the old escape side free.
            g.box(0,white,(x,-.473,top+.183),(w+.26,.697,.114),omit=(2,))
            for s in (-1,1):
                g.beam(20,iron,(x+s*w*.41,-.74,top+.238),(x+s*w*.41,-.19,top+.53),.056,.053,(1,0,0))
    return g

def curtain(v):
    # Follow the polygonal perimeter, including chamfered/curved returns.
    g=Mesh()
    for panel in v.reshape(-1,4,11):
        a,b=panel[:2][:,[0,2]]
        d=b-a;w=np.linalg.norm(d)
        low,top=panel[:,1].min(),panel[:,1].max()
        if w<.31 or top-low<2.8:continue
        outward=np.array([d[1],-d[0]])/w
        if np.dot(outward,a+b)<0:outward=-outward
        u=(*tuple(d/w),0);n=(*outward,0);basis=[u,n,(0,0,1)]
        # A broken line of deep slab edges bridges the mullions on glazed storeys.
        center=(a+b)*.5
        depth=.44 if w>1.2 else .29
        g.box(0,(.66,.677,.68),(*(center+outward*depth*.5),top-.19),(w+.012,depth,.33),basis,omit=(-2,1,-1))
        if w>1.19 and abs(outward[0])>.62:
            g.box(20,(.36,.41,.43),(*(a+outward*.3),(top+low)/2),(.113,.634,top-low-.01),basis,omit=(-2,3,-3))
    return g

def threshold():
    g=Mesh()
    # Beside the outward-swinging leaf. Local -Y points out from threshold.
    for s in (-1,1):
        g.box(0,stone,(s*1.08,-.202,.302),(.287,.452,.604))
        g.box(0,white,(s*1.08,-.185,1.578),(.207,.32,1.948))
        g.beam(20,iron,(s*1.08,-.27,2.301),(s*1.08,-.867,2.894),.101,.11,(1,0,0))
        g.box(20,iron,(s*1.08,-.598,2.847),(.106,.95,.124))
    g.box(0,stone,(0,-.557,-.014),(1.88,1.13,.074))
    g.box(9,zinc,(0,-1.111,.019),(1.88,.07,.018))
    # The pitch directs water into the folded edge channel, clear of the leaf swing.
    g.beam(20,(.286,.311,.314),(0,-.083,3.005),(0,-1.185,2.923),2.538,.1,(1,0,0))
    g.box(9,zinc,(0,-.073,3.087),(2.618,.1,.162))
    g.rail(9,zinc,[(-1.296,-1.216,2.899),(1.296,-1.216,2.869)],
           [(-.084,.05),(-.067,-.052),(.055,-.052),(.072,.053)])
    return g

def pine(v):
    g=Mesh()
    # Match the actual glazed rectangles of these shops, not accessories in the same mesh.
    for q in v.reshape(-1,4,11):
        x,z,y=q[:,:3].T;w=np.ptp(x);h=np.ptp(z)
        if w<1 or h<1 or np.ptp(y)>.01 or y.mean()<4.5:continue
        cx=x.mean();top=z.max();lo=z.min();back=y.mean()
        for a in (-1,1):
            g.box(4,cedar,(cx+a*(w/2+.09),back+.141,(top+lo)/2),(.139,.362,h+.196))
        g.box(0,stone,(cx,back+.192,lo-.102),(w+.51,.57,.19))
        g.beam(5,(.32,.36,.39),(cx,back,top+.42),(cx,back+.89,top+.095),w+.43,.106,(1,0,0))
        for s in (-1,1):
            g.beam(4,cedar,(cx+s*w*.49,back+.12,top-.35),(cx+s*w*.49,back+.72,top+.084),.084,.093,(1,0,0))
    return g

def roof():
    g=Mesh()
    for s in (-1,1):
        # Extension of the roof plane, boxed soffit and metal water collector.
        g.beam(5,stone,(s*7.12,0,.039),(s*7.77,0,-.493),14.84,.128)
        g.box(4,cedar,(s*7.744,0,-.596),(.158,14.86,.212))
        g.rail(9,zinc,[(s*7.89,-7.41,-.59),(s*7.89,7.41,-.66)],
               [(-.11,.081),(-.087,-.041),(0,-.079),(.087,-.041),(.11,.081)])
        for end in (-1,1):
            g.beam(4,cedar,(s*7.,7.33*end,-.038),(s*7.729,7.33*end,-.628),.134,.157)
    return g

def assembly(v,f,groups,construct):
    # Replace selected complete 24-vertex cuboids; leave unrelated geometry, UVs and placement intact.
    keep=np.ones(len(v),bool)
    g=Mesh()
    for a in groups:
        p=v[a:a+24]
        keep[a:a+24]=False
        lo=p[:,[0,2,1]].min(0);hi=p[:,[0,2,1]].max(0)
        construct(g,(lo+hi)*.5,hi-lo,p[0,6:9])
    mask=keep[f]
    assert (mask.all(1)==mask.any(1)).all()
    original=f[mask.all(1)]
    ids,ix=np.unique(original,return_inverse=True)
    parts=list(g.arrays());assert len(parts)==1
    m,points,faces=parts[0]
    return np.vstack((v[ids],points)),np.vstack((ix.reshape(-1,3),faces+len(ids)))

def trestle(g,center,size,rgb):
    x,y,z=center;a,b,h=size
    bottom=z-h/2;top=z+h/2
    # Tapered feet splay out from the table cleat, with a horizontal stretcher.
    for s in (-1,1):
        g.beam(20,rgb,(x,y+s*b*.448,bottom+.058),(x,y+s*b*.258,top-.068),a,.074,(1,0,0))
        g.box(20,rgb,(x,y+s*b*.412,bottom+.038),(a*1.18,b*.17,.076))
    g.box(20,rgb,(x,y,top-.043),(a*1.2,b,.086))
    g.box(20,rgb,(x,y,bottom+.282),(a*.74,b*.764,.058))

def desk(x,w,d,h,drawer):
    g=Mesh()
    for s in (-1,1):
        g.box(20,iron,(x,s*d*.36,h-.054),(w-.31,.047,.104))
    if drawer:
        for s in [-1,1]:
            cx=x+s*(w*.5-.52)
            g.box(6,cedar,(cx,d*.056,h-.166),(.56,.59,.285))
            for j in range(2):
                z=h-.098-.139*j
                g.box(6,stone,(cx,d*.056-.313,z),(.549,.033,.126))
                g.box(9,zinc,(cx,d*.056-.362,z),(.208,.066,.024))
    return g
def seat_support(mesh,center,size,color):
    if size[2]>.53:
        trestle(mesh,center,size,color)
        return
    x,y,z=center
    sign=1 if y>0 else -1
    rear=abs(y)>1.19 and abs(abs(y)-1.393)>.065
    # Bent steel frames carry the backrest as a continuation of the rear legs.
    # The front shoe meets the floor while the upper joint tucks under the cushion.
    inward=sign*(1 if rear else -1)
    mesh.beam(20,color,(x,y+.035*inward,.019),(x,y-.031*inward,.433),.055,.055,(1,0,0))
    if rear:
        mesh.beam(20,color,(x,y-.031*sign,.413),(x,y+.065*sign,.94),.045,.047,(1,0,0))
        mesh.box(20,color,(x,y-.204*sign,.399),(.054,.368,.041))

def rebuild(pack):
    M=pack.models
    replaced={}
    for i,(v,f) in enumerate(M):
        if wall(v):
            pack.replace(i,edit_wall(v),f)
            replaced[i]='recessed_wall'
    # Recover the freestanding leg boxes in the seating sets. The monitor arms and
    # small props share this buffer, so work only on verified groups of 24 vertices.
    chair_ids=set()
    for i in [6575,6579,6584,6587]+list(range(6900,7128)):
        v,f=M[i]
        if i>=6900 and len(v) not in (384,432):continue
        groups=[]
        if i<6900:
            start={6575:216,6579:24,6584:180,6587:24}[i]
            for a in range(start,len(v)-23,24):
                q=v[a:a+24]
                if np.allclose(np.ptp(q[:,:3],axis=0),(.0844,.409,.093),atol=.003) and .02<q[:,1].min()<.04:
                    groups.append(a)
                    chair_ids.add(i)
        for a in range(0,len(v)-23,24):
            if i in (6575,6584):continue
            q=v[a:a+24];w,h,d=np.ptp(q[:,:3],axis=0)
            if .045<w<.222 and .70<h<.75 and .72<d<1.24 and -.005<q[:,1].min()<.012:
                groups.append(a)
        if groups:
            pack.replace(i,*assembly(v,f,groups,seat_support))
            if i not in (6575,6584):replaced[i]='trestle'
    # Keep original shape of wood parts but project their long grain across consecutive intact quads.
    for p,s,k,i,m,r in entries(pack.pages):
        if i in replaced:pack.record(replaced[i],r[[9,17,13]],i)
        if i in chair_ids:pack.record('chair',r[[9,17,13]],i)
    def instance(key,family,make,r,k=14):
        if key not in pack.cache:pack.register(key,make())
        if pack.cache[key]:pack.put(key,family,r[6:22],k)
    pack.register('porch',threshold())
    for page,(k,x,y,rows) in enumerate(pack.pages):
        if k!=12:continue
        r=rows[0]
        yaw=math.atan2(r[14],r[6])
        center=r[[9,17,13]]+np.array([-sin(yaw),cos(yaw),0])*.74
        pack.put('porch','entry',transform(center,yaw-pi/2))
    for p,s,k,i,m,r in entries(pack.pages):
        v,_=M[i]
        if k==10 and m in (18,19) and len(v)%4==0 and len(v):
            if len(v) in (16,20) and abs(v[:,2]).max()<.01 and np.ptp(v[:,0])>12:
                solar=bool(-r[16]>.41 or -r[8]>.7)
                instance(('bay',i,solar),'sill',lambda:bay(v,solar,len(v)==16),r,1)
            elif m==18 and len(v)>120 and np.ptp(v[:,0])>11 and np.ptp(v[:,2])>11 and abs(np.ptp(v[:,1])-3.8)<.04:
                instance(('curtain',i),'tower',lambda:curtain(v),r,1)
        if k==0 and m==11 and len(v)%4==0:instance(('pine',i),'pine_shop',lambda:pine(v),r,1)
        if k==11 and i==2860:instance('gable','roof',roof,r,1)
        if k in (3,13) and i in (6578,6586):
            w,d,h=(3.61,1.306,.743) if i==6578 else (2.5,1.38,.716)
            instance(('cleat',i),'table',lambda:desk(0,w,d,h,i==6578),r,15)
        if k==16 and m==6 and len(v)==48 and abs(v[:,1].min()-.737)<.003:
            def fit():
                g=desk(-2,2.747,.864,.737,True)
                b=desk(2,2.747,.864,.737,True)
                for mat,(verts,idx) in b.parts.items():
                    orig,faces=g.parts[mat];off=len(orig);orig.extend(verts)
                    faces.extend(tuple(a+off for a in face) for face in idx)
                return g
            instance('work','workstation',fit,r,15)
