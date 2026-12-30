"""Rear elevations, the restored choir organ and the open roof at Konggu.
Plus Y is the inside of each window. Stone surrounds have a real reveal.
"""
from stonework import *
from functools import lru_cache

@lru_cache(maxsize=8)
def lancet(style):
    g,b,d=Mesh(),Mesh(),Mesh()
    rim=(TUFA,STONE,CINDER,LIME)[style]
    dark=(SOOT,SLATE,INK,MOSS)[style]
    glass=(.057,.101,.12)
    # Twin lights share a stone lintel and a deep sill.
    for side in (-1,1):
        x=side*.666
        box(g,68,dark,x,.0,2.806,1.311,.174,5.412)
        box(g,70,glass,x,-.097,2.791,1.188,.043,5.272)
        box(g,0,rim,side*1.427,-.104,2.754,.219,.37,5.491)
        for i in range(7):
            box(b,0,tint(rim,1.+.098*cos(3.341*i+style)),side*1.429,-.211,.437+.747*i,.283,.237,.714)
        for i in range(3):
            u=x+(i-1)*.297
            box(b,68,INK,u,-.142,2.772,.036,.054,5.427)
        for i in range(9):
            box(b,68,BRONZE if i in (2,5,8) else INK,x,-.132,.724+.576*i,1.18,.073,.047)
        base=(PATINA,MARINE,BRONZE,CARMINE)[style]
        for i in range(6):
            y=1.037+i*.607
            diamond=[(x-.245,-.159,y),(x,-.159,y+.268),(x+.245,-.159,y),(x,-.159,y-.268)]
            d.face(70,tint(base,.811+.217*cos(i*1.731)),diamond,normal=(0,-1,0))
            for j in range(4):
                d.beam(68,INK,diamond[j-1],diamond[j],.044,.028)
    box(g,0,rim,.0,-.181,2.734,.174,.383,5.549)
    box(g,0,STONE,.0,-.141,.131,3.278,.697,.281)
    box(g,0,LIME,.0,-.211,.316,3.413,.718,.114)
    box(g,0,rim,.0,-.182,5.522,3.168,.472,.256)
    arch(g,d,.0,-.131,5.623,1.331,1.89,.23,.457,rim,15)
    arch(b,d,.0,-.274,5.623,1.26,1.766,.085,.277,CINDER,14)
    o=(0,-.071,5.612)
    for j in range(16):
        def pt(i):return (1.367*cos(i*pi/16.),-.072,5.612+1.914*sin(i*pi/16.))
        g.face(68,dark,[o,pt(j),pt(j+1)],normal=(0.,-1.,.0))
        if j%2==0:b.beam(68,BRONZE,o,pt(j),.068,.061)
    tube(b,68,BRONZE,(0,-.114,6.418),(0,-.231,6.418),.51,16)
    tube(b,68,dark,(0,-.228,6.418),(0,-.259,6.418),.451,16)
    for j in range(6):
        a=j*pi/3.
        tube(d,70,base,(.273*cos(a),-.264,6.418+.273*sin(a)),(.273*cos(a),-.296,6.418+.273*sin(a)),.126,8)
    return g,b,d

@lru_cache(maxsize=4)
def pierback(k):
    g,d=Mesh(),Mesh()
    c=(CINDER,STONE,TUFA,LIME)[k]
    for j in range(16):
        z=j*.741
        deep=1.049-j*.029
        box(g,0,tint(c,.874+.153*sin(j*4.34+k)),.0,-deep*.48,z+.371,.813,deep,.736)
        if j in (0,6,11,15):
            box(d,0,tint(c,1.14),.0,-deep*.524,z+.771,.989,deep*1.163,.137)
    box(g,0,LIME,.0,-.323,12.064,.912,.738,.375)
    return g,d

def backs(s,k):
    # The two public squares share a massing but the bell church has a
    # large west window and the old hall has three smaller side lights.
    t=s.sub(.0,36.112,-.04,pi)
    style={155:0,166:1,178:3}[k]
    g,b=Mesh(),Mesh()
    for x in (-9.741,-3.673,3.673,9.741):
        q=t.sub(x,.0)
        h,d=pierback(style)
        q.put(h,11);q.put(d,1)
        # The foot of a projection stops people walking through the base.
        box(g,0,TUFA,x,-.569,.361,1.016,1.264,.919)
        footprint(t,x,-.497,1.051,1.257,0)
        tube(b,68,INK,(x+.604,.0,.444),(x+.604,.0,12.46),.087,9)
        for z in (.773,3.414,6.209,9.47,12.258):
            tube(b,68,BRONZE,(x+.604,.0,z),(x+.604,.0,z+.118),.135,9)
    t.put(g,10,True)
    for j,x in enumerate((-6.797,.0,6.797)):
        at=t.sub(x,.0,2.461+(1.618 if j==1 and k!=155 else .0))
        a,r,d=lancet((style+2*(j==1))%4)
        at.put(a,11);at.put(r,11);at.put(d,1)
        if k==155:
            for sign in (-1,1):
                box(b,4,WOOD,x+sign*1.937,-.127,4.091,.683,.118,2.424)
                for i in range(6):box(b,68,INK,x+sign*1.937,-.211,3.209+.372*i,.637,.064,.043)
    for x in (-6.72,.0,6.72):
        box(b,0,LIME,x,-.051,1.511,6.608,.289,.282)
        if k==155:box(b,0,LIME,x,-.073,11.357,6.602,.347,.297)
    for sign in (-1,1):
        b.beam(0,STONE,(.0,-.143,17.788),(sign*11.01,-.143,12.872),.27,.434)
    box(b,0,TUFA,.0,-.154,12.511,22.214,.551,.463)
    tube(b,0,CINDER,(.0,-.021,14.697),(.0,-.317,14.697),1.49,24)
    tube(b,68,BRONZE,(.0,-.311,14.697),(.0,-.369,14.697),1.232,24)
    tube(b,68,INK,(.0,-.361,14.697),(.0,-.411,14.697),1.134,24)
    for j in range(9):
        q=pi/18.+j*pi/9.
        b.beam(68,PATINA,(-1.117*cos(q),-.429,14.697-1.117*sin(q)),
               (1.117*cos(q),-.429,14.697+1.117*sin(q)),.064,.089)
    tube(b,68,GOLD,(.0,-.409,14.697),(.0,-.491,14.697),.326,12)
    t.put(b,11)


@lru_cache(maxsize=4)
def rank(style):
    """One oak wind chest. The feet, mouths and lips are separate metal."""
    g,b,d=Mesh(),Mesh(),Mesh()
    scale=(.617,.88,1.,.712)[style]
    x0=1.173
    z0=2.671
    for side in (-1,1):
        u=side*x0
        box(g,4,WOOD,u,.0,1.498,.212,1.036,3.018)
        box(g,6,INK,u,-.353,z0+.236+scale*2.956,.182,.287,scale*6.313)
        for z in (.126,.76,2.52,2.88,z0+.227+scale*6.077):
            box(b,6,BRONZE,u,-.375,z,.271,.393,.162)
        box(g,4,OAK,u*.421,-.291,1.379,1.021,.208,2.317)
        for k in range(6):
            box(d,6,WOOD,u*.831-side*k*.174,-.429,1.38,.031,.06,1.67)
    box(g,6,PITCH,.0,.427,z0+.017+scale*2.943,2.262,.18,scale*5.897)
    for j in range(11):
        i=j-5
        x=i*.196
        z=z0+.592
        if style%2:r=.083-(5-abs(i))*.003
        else:r=.084-.003*abs(i)
        top=z0+scale*((5.85-.209*abs(i))if style%2==0 else (4.841+.196*abs(i)))
        metal=tint((.638,.559,.406)if style==3 else (.511,.496,.458),1.+.155*cos(i*2.711))
        tube(g,68,metal,(x,-.41,z0),(x,-.41,z),.022,9,r)
        tube(g,68,metal,(x,-.41,z+.003),(x,-.41,top),r,9)
        tube(b,68,BRONZE,(x,-.41,z+.122),(x,-.41,z+.181),r+.006,9)
        box(b,68,PITCH,x,-.412-r,z-.017,r*1.312,.021,.089)
        box(d,68,BRONZE,x,-.428-r,z-.051,r*1.423,.026,.017)
        tube(b,68,SOOT,(x,-.41,top),(x,-.41,top+.007),r*.9,9)
    for z,w in ((.357,2.587),(2.552,2.66),(2.728,2.571),(z0+scale*6.125,2.611)):
        box(g,4,WOOD,.0,-.044,z,w,1.243,.133)
        box(b,6,BRONZE,.0,-.678,z-.028,w+.062,.068,.093)
    arch(b,d,.0,-.541,z0+scale*6.156,1.,.567,.162,.291,TUFA,11)
    return g,b,d

def loft(s):
    # Keep the altar and the through route clear at the foot of the organ.
    for i in range(5):
        x=(i-2)*2.659
        k=(3,1,2,1,3)[i]
        y=35.11-(.138 if i==2 else .0)
        t=s.sub(x,y,.018)
        g,b,d=rank(k)
        t.put(g,10,True);t.put(b,11);t.put(d,1)
        footprint(t,.0,.0,2.631,1.537,0)
    g,b=Mesh(),Mesh()
    for i in (-1,1):
        t=s.sub(i*8.947,35.821,1.464)
        a,h,d=lancet(1)
        t.put(a,11);t.put(h,1);t.put(d,3)
    for j in range(2):
        z=1.01+j*.145
        y=34.068+j*.144
        box(g,4,WOOD,.0,y,z-.103,2.274,.271,.146)
        for i in range(36):
            x=(i-17.5)*.0573
            box(b,22,IVORY,x,y,z,.053,.278,.049)
            if i%7 not in (2,6):
                box(b,68,PITCH,x+.028,y+.054,z+.03,.037,.169,.051)
    for i in (-1,1):box(g,4,WOOD,i*.861,34.068,.517,.142,.337,1.022)
    s.put(g,10,True);s.put(b,1)
    s.scene.stats['pipe_organ_ranks']+=5

def rafters(s):
    """Retain the old sockets along the colonnade, break each timber at
    a different length and leave a sloping remnant of the left roof."""
    rng=np.random.default_rng(617129)
    g,b,d=Mesh(),Mesh(),Mesh()
    beamcol=(.141,.09,.052)
    for j in range(6):
        for side in (-1,1):
            length=((5.922,4.341,1.037,.0,3.891,1.899),
                    (1.73,.0,1.421,1.087,.0,.0))[int(side>0)][j]
            if not length:continue
            y=.0+j*6.
            sag=(.131,.031,.264,.306,.0,.489)[j]
            lean=rng.uniform(-.096,.097)
            def point(t,v=.0,z=.0):
                return (side*(7.-t),y+t*lean+v,8.008+t*(.927-sag)+z)
            g.beam(6,beamcol,point(-.249),point(length),.379,.371)
            b.beam(68,INK,point(.051),point(.501),.441,.418)
            for i in range(8):
                x=length+rng.uniform(-.151,.617)
                v=rng.uniform(-.172,.172)
                z=rng.uniform(-.126,.129)
                d.beam(4,WOOD,point(length-.221,v,z),point(x,v*1.26,z*.969),.074,.049)
            if length>=3.81:
                b.beam(6,SOOT,point(.0),point(2.516,.0,-1.661),.23,.176)
                b.beam(6,SOOT,point(2.434,.0,-1.641),point(2.917),.172,.198)
                b.beam(4,CINDER,point(2.816),point(2.907,rng.uniform(1.2,2.817),-.311),.113,.089,(1,0,0))
    for j in range(13):
        y=-.427+.553*j
        z=.219-.041*y
        w=rng.uniform(1.422,3.641)
        if j in (1,8,10):continue
        for i in range(2):
            x0=-7.151+i*w*.5
            x1=x0+w*.5-.022
            def upper(x,v):
                return (x,v,8.311+(x+7.)*.796-.036*v+z)
            p=[upper(x0,y),upper(x1,y),upper(x1,y+.538),upper(x0,y+.538)]
            for sign in (-1,1):b.face(5,tint(SLATE,.662+.61*rng.random()),p,normal=(-sign,.0,sign))
        if j%5==0:
            g.beam(6,beamcol,upper(-7.386,y),upper(-3.881,y),.153,.22)
    for x,z in ((-6.87,8.411),(-5.982,9.12)):
        g.beam(4,WOOD,(x,-.631,z),(x,6.619,z-.226),.184,.216,(1.,0.,0.))
    s.put(g,11);s.put(b,1);s.put(d,3)
    # Remnants of a blind arcade, stepping down with the surviving wall.
    for j in range(4):
        t=s.sub(-7.842+4.543*j,35.758,.127)
        h,e,d=lancet((j+2)%4)
        t.put(h,11);t.put(e,1)
        for i in range(4):
            t.plant((3,4,16,6)[i],rng.uniform(-1.395,1.341),-.298,rng.uniform(-.137,.113),rng.uniform(.428,1.313),1.16*i,1)
    for j in range(3):
        t=s.sub((-7.,-3.32,6.43)[j],32.84,.013,j*1.711)
        from priory import collapse
        g,d=collapse((j+2)%5)
        t.put(g,10,True);t.put(d,1);footprint(t,.0,.0,4.073,2.803,0)

def details(p):
    q=fronts(p)
    for key in (155,166,178):backs(q[key],key)
    loft(q[178])
    rafters(q[177])

