"""The landslip at Konggu and the restored abbey further down the ridge.

The two old surveys consisted of an identical, roofless nave with a
different number on the door. Work on the original pages in hinge space.
Keep all thresholds, door animations, lot identifiers and nearby roads.
"""
from stonework import *
from mesh import place,transform
from region import height
import rockface,steeple,bogs

DUST=(.302,.286,.234)
SAGE=(.126,.176,.089)
OXIDE=(.286,.116,.059)

def split(v,faces,signed):
    """Cut a closed or open triangle soup by a shared plane.

    Interpolate UVs, colour and normals at every new edge. Keep the old
    triangle order on both sides of a corner or a hard shading break.
    """
    tris=faces.reshape(-1,3)
    half=signed[tris]<=0.
    good=tris[half.all(1)]
    partial=tris[half.any(1)&~half.all(1)]
    if len(good)==len(tris):return v,faces
    indices=good.tolist()
    new=[]
    crossings={}
    for tri in partial:
        ring=[]
        for j in range(3):
            a,b=tri[j-1],tri[j]
            if (signed[a]<=0)!=(signed[b]<=0):
                pair=tuple(sorted((int(a),int(b))))
                if pair not in crossings:
                    r=signed[a]/(signed[a]-signed[b])
                    u=v[a].astype(float)*(1.-r)+v[b]*r
                    u[3:6]/=max(1.e-7,np.linalg.norm(u[3:6]))
                    crossings[pair]=len(v)+len(new)
                    new.append(u)
                ring.append(crossings[pair])
            if signed[b]<=0:ring.append(int(b))
        for j in range(2,len(ring)):indices.append([ring[0],ring[j-1],ring[j]])
    if not indices:return None,None
    pts=np.vstack((v,new)) if new else v
    keep,f=np.unique(np.asarray(indices,dtype='i4').ravel(),return_inverse=True)
    pts=pts[keep].astype('<f4');f=f.reshape(-1,3)
    a,b,c=pts[f,:3].transpose(1,0,2)
    ok=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-7
    return pts,f[ok]

def cut(p,s):
    # Failure plane runs parallel to the building. Same exact cut on
    # collision, windows, timber frame, nave and tower. No phantom loft.
    def shutter(page,j,m,slot,keep=False):
        kind,_,_,rows=p.pages[page]
        raw=rows[j]
        assert tuple(raw[:2].view('<i4'))==(m,slot) and m<p.base,(page,j,m)
        assert np.linalg.norm(s.local(raw[[9,17]]))<37.
        for layout in (1,2,4):p.revisions[layout].append((page,j,m,slot))
        if not keep:return
        v,idx=p.models[m][:2]
        xyz=place(raw,v[:,[0,2,1]])
        x,y=s.local(xyz[:,:2]).T
        z=xyz[:,2]-s.origin[2]
        signed=z-12.877+.561*x-.023*y
        # The surviving north tower keeps its old lead cap. Remove the
        # opposite spire, whose foundation is below the failure plane.
        if m==3598:signed=x
        v,f=split(v,idx,signed)
        assert v is not None and f.size>0
        v=v.copy()
        if slot in (0,5,6):
            world=place(raw,v[:,[0,2,1]])
            dx,dy=s.local(world[:,:2]).T
            damp=np.exp(-np.maximum(.0,world[:,2]-s.origin[2])*.781)
            patina=.779+.113*np.sin(dx*3.147+dy*1.334)+.062*np.sin(dx*9.771)
            v[:,6:9]*=patina[:,None]*(1.-damp[:,None]*[.512,.368,.526])
        p.add(v,f,slot,raw[6:22],kind,kind==10)
        p.stats['collapsed_nave_faces']+=(idx.size-f.size)//3
    for a,j,m,slot in ((8338,1,3592,0),(8338,2,3593,1),(8339,0,3594,20),
                      (8339,2,3596,0),(8339,3,3597,6),(8339,4,3598,5)):
        shutter(a,j,m,slot,m!=3597)
    # Empty oculus. Its tracery is still part of the limestone ribs.
    shutter(8339,5,3599,18)
    for j,(model,material) in enumerate(((2147,22),(2148,24),(2756,20),
                (2757,9),(2758,12),(2147,22),(2148,24))):
        shutter(8311,j,model,material)
    # Exposed roof debris rests on the ground or leans on masonry.
    for a in (8322,8323,8332):
        kind,x,y,rows=p.pages[a]
        assert kind==1
        for j,r in enumerate(rows):
            m,slot=r[:2].view('<i4')
            if m==1411 and np.linalg.norm(s.local(r[[9,17]]))<37.:
                shutter(a,j,1411,13)

@lru_cache(maxsize=5)
def collapse(k):
    g,d=Mesh(),Mesh()
    rng=np.random.default_rng(4841+k)
    for j in range(47):
        a=rng.random()*2.*pi
        r=rng.random()**.7
        x,y=2.198*r*cos(a),1.49*r*sin(a)
        w,h=rng.uniform(.244,.771,2) if j<16 else rng.uniform(.126,.434,2)
        z=(1.-r)**1.86*.534+.013
        t=rng.uniform(.0,pi);b=rng.uniform(-.631,.873)
        ax=(cos(t),sin(t),.0)
        ay=(-sin(t)*cos(b),cos(t)*cos(b),sin(b))
        item=g if j<16 else d
        col=tint((DUST,CINDER,STONE,MOSS,TUFA,OXIDE)[(j//3+k)%6],rng.uniform(.571,1.044))
        item.box(0 if j%6 else 52,col,(x,y,z),(w,h*.68,w*.533),(ax,ay,np.cross(ax,ay)),omit=(-3,))
    for _ in range(4):
        x=rng.uniform(-1.06,1.06)
        y=rng.uniform(-.56,.56)
        d.beam(4,WOOD,(x-1.13,y,-.05),(x+.712,y+.61,.61),.11,.139)
    return g,d

def ruin(s):
    p=s.scene
    cut(p,s)
    for sign in (-1,1):
        pier(s.sub(sign*2.89,-.553,.0),3.262,CINDER,.514)
    rng=np.random.default_rng(7291)
    # The weathered fracture follows the clipped wall rather than a pile
    # of loose floating cubes. Vary the blocks, leave the old tracery open.
    b,d=Mesh(),Mesh()
    for side,x in enumerate((6.714,10.637)):
        for i in range(7):
            u=x+(i%3-1)*.29
            v=-1.662+(i//3)*.281
            z=12.777-.561*u+.023*v
            box(b,0,tint(TUFA,.612+.39*rng.random()),u,v,z,.31,.391,.183+rng.random()*.486)
            if i%3==0:s.plant(5,u,v,z+.033,rng.uniform(.4,.91),i,1)
    for i in range(36):
        y=i+.531
        x=11.012+.084*cos(i*.618)
        z=12.828-.561*x+.023*y
        if i%7:
            box(b,0,tint(CINDER,.72+.49*rng.random()),x,y,z,.854,.982,rng.uniform(.214,.754))
        if i%3==0:
            s.plant(16,x,y,z-.019,rng.uniform(.726,1.311),rng.random()*6.,1)
    for t in np.linspace(.42,5.81,14):
        # Six surviving shards of dark, coloured glass in the leadwork.
        if cos(3.34*t)<.06:continue
        def pt(a,r):return (r*sin(a),-.321,9.194+r*cos(a))
        q=[pt(t,2.97),pt(t+.173,2.953),pt(t+.086,rng.uniform(1.64,2.766))]
        for sign in (-1,1):d.face(70,GLASS,q,normal=(.0,sign,.0))
    s.put(b,11);s.put(d,1)
    for k,(x,y,a) in enumerate(((8.647,-2.942,.14),(5.697,-5.865,.13),(6.83,5.849,1.031),
             (6.277,12.76,-.941),(8.373,21.13,1.566),(7.29,28.66,.071),(-7.218,21.23,.712),
             (-6.667,27.511,2.031),(-6.367,9.351,.514),(-6.335,-2.318,-.711),
             (13.36,6.71,1.373),(14.795,14.632,1.69),(14.648,23.46,1.31))):
        z=max(.0,float(height(p.h,s.xy(x,y)[None,:])[0]-s.origin[2])) if y<.0 or x>11 else .0
        t=s.sub(x,y,z,a)
        g,d=collapse(k%5)
        t.put(g,10,True);t.put(d,1)
        footprint(t,.0,.0,3.921,2.794,0)
        for j in range(4):
            t.plant((4,6,16,3)[j],rng.uniform(-1.67,1.71),rng.uniform(-.942,1.341),
                    .077,rng.uniform(.398,.848),k+j,1)
    for j in range(3):
        side=(1.,-1.,1.)[j]
        y=(7.543,19.431,26.744)[j]
        g,b=Mesh(),Mesh()
        g.beam(4,WOOD,(side*3.612,y-1.782,.142),(side*10.821,y+1.516,5.63),.36,.327)
        g.beam(6,CINDER,(side*6.137,y+.337,.11),(side*9.483,y+1.014,4.567),.129,.229)
        for i in range(6):
            x=side*(5.604+i*.862)
            v=y-.907+i*.398
            z=1.668+i*.648
            b.beam(4,SOOT,(x-.193,v-1.349,z+.176),(x+.214,v+1.478,z+.063),.129,.14,(1.,.0,.0))
        s.put(g,10,True);s.put(b,11)
        footprint(s,side*5.067,y-.717,3.609,2.937,0)
    for i in range(2):
        t=s.sub(-5.731,9.164+i*14.17,.204,-.736+i*2.)
        g,b=bogs.blowdown(4+i)
        t.put(g,11);t.put(b,1)
    # Make the abandoned hall audible in the breaks between the gusts.
    sound(s,'Seep',6.381,6.331,2.321,24.71,.273,3.948,gap=(3.783,9.14),pitch=.716)
    sound(s,'Trestle',8.77,19.11,4.29,35.619,.218,5.127,gap=(18.71,42.26),pitch=.704)
    sound(s,'Rustle',13.87,-3.281,1.813,33.681,.257,5.327,pitch=.747)
    p.stats['ruined_trusses']+=3


@lru_cache(maxsize=3)
def choir(k):
    g,b,d=Mesh(),Mesh(),Mesh()
    c=(OAK,WOOD,CINDER)[k]
    for i in (-1,1):
        x=1.544*i
        box(g,4,c,x,.0,.382,.174,.694,.767)
        box(g,4,c,x,.25,.632,.162,.174,.786)
        box(b,4,WOOD,x,.0,.069,.248,.82,.139)
        box(b,6,tint(c,1.42),x,-.052,.733,.223,.539,.072)
        tube(d,68,BRONZE,(x-.103,-.224,.452),(x+.103,-.224,.452),.033,8)
    for j in range(4):
        box(g,6,tint(c,.86+.111*cos(j*2.839)),.0,-.268+j*.138,.474,3.114,.133,.063)
    box(g,4,c,.0,-.174,.314,3.14,.123,.176)
    box(b,4,WOOD,.0,.289,.921,3.429,.193,.113)
    for j in range(12):
        box(b,4,tint(c,.848+.216*cos(j*2.717)),(j-5.5)*.242,.241,.731,.229,.068,.398)
    if k in (0,1):
        for i in (-1,1):
            for j in range(k+1):
                box(d,78,INK if j==1 else CARMINE,i*.759+j*.291,.29,1.004,.226,.163,.056)
                box(d,22,PAPER,i*.759+j*.291,.288,1.003,.208,.165,.038)
    return g,b,d

@lru_cache(maxsize=1)
def lightwheel():
    g,d=Mesh(),Mesh()
    for i in range(24):
        a=i*pi/12.;u=a+pi/12
        x,y=1.368*cos(a),1.368*sin(a)
        g.beam(68,BRONZE,(x,y,.0),(1.368*cos(u),1.368*sin(u),.0),.106,.134,(.0,.0,1.))
        if i%6==0:
            d.beam(68,INK,(x,y,.06),(.0,.0,2.29),.039,.058)
            g.beam(68,INK,(x,y,.0),(.0,.0,.0),.044,.06,(.0,.0,1.))
        if i%2:continue
        tube(d,68,BRONZE,(x,y,.0),(x,y,.07),.065,8,.114)
        tube(g,67,BULB,(x,y,.09),(x,y,.343),.068,7,.048)
    tube(g,68,INK,(.0,.0,-.294),(.0,.0,2.351),.063,7)
    tube(d,68,BRONZE,(.0,.0,-.231),(.0,.0,-.087),.066,8,.216)
    return g,d

@lru_cache(maxsize=1)
def roofbay():
    g,b,d=Mesh(),Mesh(),Mesh()
    # The ridge is a metre above the old scissor trusses, with purlins,
    # lead caps and projecting eaves. Inside, leave the tie beam exposed.
    for side in (-1,1):
        e=11.964*side
        for i in range(2):
            a,c=(.0,.463) if i==0 else (.463,1.)
            def at(t,y):return (t*e,y,17.728-4.827*t)
            g.face(5,SLATE,[at(a,-3.),at(a,3.),at(c,3.),at(c,-3.)],
                normal=(.34*side,.0,1.))
            g.face(6,WOOD,[(x,y,z-.174)for x,y,z in (at(a,-3.),at(a,3.),at(c,3.),at(c,-3.))],
                normal=(-.34*side,.0,-1.))
        for j in range(7):
            t=.067+.146*j
            x,_,z=at(t,.0)
            box(b,4,WOOD,x,.0,z-.31,.229,6.,.324)
        for j in range(8):
            y=(j+.5)*.75-3.
            d.beam(68,SLATE,(.0,y,17.739),(e,y,12.916),.061,.056)
        box(g,68,PATINA,e,.0,12.807,.246,6.,.33)
        b.beam(4,OAK,(.0,.0,17.273),(side*11.348,.0,12.566),.417,.364)
        b.beam(4,WOOD,(.0,.0,12.243),(side*5.416,.0,14.847),.322,.248)
        b.beam(4,WOOD,(side*5.244,.0,12.237),(side*10.888,.0,10.542),.26,.267)
    box(b,4,WOOD,.0,.0,12.25,22.241,.389,.358)
    box(b,4,WOOD,.0,.0,14.791,.375,.417,4.956)
    box(d,68,BRONZE,.0,.0,12.213,.53,.518,.473)
    tube(g,68,PATINA,(.0,-3.,17.683),(.0,3.,17.683),.206,9)
    return g,b,d

def restored(s):
    steeple.mantle(s,178)
    steeple.rose(s,178)
    # Enclose the formerly open summit but leave the stained side lights.
    for j in range(6):
        t=s.sub(.0,3.+6*j)
        g,b,d=roofbay()
        t.put(g,11);t.put(b,11);t.put(d,1)
        if j%2:
            g,b=lightwheel()
            t.sub(.0,.0,5.446,.847*j).put(g,11)
            t.sub(.0,.0,5.446,.847*j).put(b,1)
            support=Mesh()
            tube(support,68,INK,(.0,.0,7.711),(.0,.0,12.279),.033,6)
            t.put(support,11)
    g,b=Mesh(),Mesh()
    for y in (.219,35.871):
        for sign in (-1,1):
            g.face(52,TUFA,[(-11.38,y,12.954),(11.38,y,12.954),(.0,y,17.677)],normal=(.0,sign,.0))
        b.beam(4,WOOD,(-11.361,y,12.939),(.0,y,17.521),.356,.487)
        b.beam(4,WOOD,(11.361,y,12.939),(.0,y,17.521),.356,.487)
        box(b,4,WOOD,.0,y,12.925,22.67,.276,.327)
    for sign in (-1,1):
        for j in range(6):
            x=sign*11.893;y=j*6.+3.0
            if j in (0,2,5):
                tube(g,68,PATINA,(x,y,-.081),(x,y,12.819),.114,10)
                for h in (.356,2.7,6.7,10.71):
                    tube(b,68,BRONZE,(x,y,h),(x,y,h+.101),.169,10)
                    b.beam(68,INK,(x,y,h),(sign*10.932,y,h),.083,.079)
    s.put(g,11);s.put(b,1)
    yards.jointed(s,.0,17.976,21.911,35.817,52,STONE,.022,1.219)
    yards.surface(s,.0,17.241,2.424,33.42,78,SHADES[10][1],.042)
    for x in (-1.07,1.07):yards.surface(s,x,17.241,.047,33.161,78,GOLD,.048)
    # Two blocks of short pews per side. Leave the aisle centre, aisles
    # under both windows and a processional route behind the last row.
    for j in range(10):
        y=6.742+j*1.748+(1.749 if j>=5 else .0)
        for k in (-1,1):
            q=s.sub(k*3.93,y,.036,pi)
            g,d,m=choir((j+k)%3)
            q.put(g,10,True);q.put(d,1);q.put(m,3)
            footprint(q,.0,.0,3.513,.857,0)
            if (j,k) in ((2,-1),(7,1),(7,-1),(4,1)):
                spot(q,.17*j-.831,-.111,-91.,-1,.049,(8,18),SEATED)
    for i in (-1,1):
        walk(s,i*8.473,6.479,i*8.473,29.776,.037,-1,(7,19))
        for j in (0,1):
            t=s.sub(i*8.793,3.736+26.297*j,.043)
            shopwares.show(t,'book' if j else 'pot',i+3*j+13)
    g,d=Mesh(),Mesh()
    box(g,0,LIME,.0,31.443,.457,4.514,1.608,.917)
    box(g,0,TUFA,.0,31.443,.933,4.807,1.779,.162)
    box(d,78,MARINE,.0,30.509,.679,1.183,.059,.688)
    box(d,78,MARINE,.0,31.336,1.026,1.184,1.729,.032)
    for side in (-1,1):
        for j in range(4):
            x=side*(1.083+.348*j)
            tube(d,68,BRONZE,(x,31.331,1.018),(x,31.331,1.202),.096,8,.054)
            tube(d,22,PAPER,(x,31.331,1.181),(x,31.331,1.531),.046,8)
            tube(d,67,BULB,(x,31.331,1.531),(x,31.331,1.621),.028,7,.006)
    s.put(g,10,True);s.put(d,1);footprint(s,.0,31.443,4.964,1.849,0)
    for j in range(2):
        # A small cloister garden beside the east aisle. Retain the two
        # existing residents' parking spaces west of the door.
        t=s.sub(-15.966,9.091+12.611*j,-.096,pi*.5)
        curbgarden.bed(t,9.744,2.897,471+j,.361,1,2)
        publicworks.bench(t.sub(-1.1,-2.262,.022),j,1-j)
        publicworks.bench(t.sub(1.671,-2.262,.022),j+2,j)
    sound(s,'Rustle',-16.417,21.671,2.216,31.761,.197,5.133,pitch=.764)
    sound(s,'Timber',-5.758,22.233,6.039,21.731,.096,4.231,gap=(15.,44.),pitch=.622)
    sound(s,'Counting',-8.653,30.337,1.433,14.718,.131,3.486,hours=(7,18),gap=(8.,24.),pitch=.734)

def doors(s,k):
    # Hand-laid flags over the grass and a short cart path. Break joints
    # to either side of a clear landing. Original door swings inwards.
    rng=np.random.default_rng(51+k)
    for j in range(20):
        t=-.588-j*.937
        side=0. if j<3 else .17*sin((j-3)*.473)
        z=-.007-.091*min(1.,j/9.)
        yards.surface(s,side,t,2.98,.942,52,DUST,z)
        g=Mesh()
        for i in (-1,1):
            c=(LIME,TUFA,SHELL,STONE)[rng.integers(4)]
            box(g,52,tint(c,rng.uniform(.571,.993)),side+i*.741,t,z+.002,1.454,.903,.016,omit=(-3,))
        s.put(g,1)
        if j<3:continue
        for sign in (1,-1):
            if k==178 and sign>0 and 3<=j<=9:continue
            x=sign*rng.uniform(1.817,2.617)
            if j%3==0:
                s.plant(4,x,t,z-.081,.664,j*2.3,1)
            if j%4==0:
                g=Mesh()
                box(g,0,STONE,sign*1.943,t,z+.261,.389,.419,.594)
                box(g,68,BRONZE,sign*1.943,t,z+.624,.311,.329,.213)
                box(g,67 if k==178 else 68,BULB if k==178 else PITCH,sign*1.943,t,z+.859,.292,.302,.267)
                box(g,68,INK,sign*1.943,t,z+1.034,.383,.387,.084)
                s.put(g,11)
    headlands.landing(s.sub(.74,.0,.0,pi*.5),'priory%d'%k,-4.31,2.176)
    measured_path(s,'guild_priory%d_road'%k,[(.0,-17.94,-.082),(.0,-2.119,.0)],True)
    measured_path(s,'guild_priory%d_passage'%k,[(.0,2.094,.0),(.0,28.591,.046)],True)

def rebuild(p):
    q=fronts(p)
    for k in (177,178):
        q.remove(k)
        t=q[k]
        if k==177:ruin(t)
        else:restored(t)
        doors(t,k)
    q.write()
