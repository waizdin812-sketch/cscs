"""Relief panels and metalwork for the civic galleries."""
from museum import *
from math import tau

def study(k):
    return [((.047,.09,.123),(.904,.629,.194),(.507,.252,.066),(.823,.773,.63),(.08,.262,.285)),
            ((.752,.623,.423),(.722,.079,.041),(.144,.173,.209),(.063,.231,.17),(.469,.32,.176)),
            ((.172,.252,.267),(.779,.692,.431),(.071,.159,.172),(.032,.077,.118),(.695,.296,.132))][k%3]

@lru_cache(maxsize=14)
def landscape(k):
    # Each relief is a stack of folded mountains, with a bronzed solar disc
    # behind the ridgeline. Keep the panel and its narrow frame as one mesh.
    g=Mesh()
    c=study(k)
    box(g,4,OBSIDIAN,.0,.027,.0,3.667,.126,1.994)
    box(g,51,c[0],.0,-.048,.0,3.497,.053,1.841)
    rng=np.random.default_rng(9908+k)
    x=rng.uniform(-1.071,.912);z=rng.uniform(.157,.49)
    tube(g,68,c[1],(x,-.073,z),(x,-.115,z),.372,33)
    for a in (-1,1):
        box(g,68,BRONZE,1.798*a,-.086,.0,.092,.094,1.924)
        box(g,68,COPPER,.0,-.086,.951*a,3.671,.094,.087)
    for j in range(3):
        col=c[2+j]
        h=.224-.298*j
        def pt(i,y):
            x=3.486*(i/27-.5)
            z=h+sin(x*(2.16+j*.643)+j*1.49+k)*.196+cos(5.63*x+k)*.081+.076*sin(i*2.36+k)
            return np.array([x,y,z])
        for i in range(27):
            u=-.121-.021*j
            v,w=pt(i,u),pt(i+1,u)
            g.face(51,tint(col,.92+rng.random()*.103),[v,w,(*w[:2],-.907),(*v[:2],-.907)],normal=(0,-1,0))
            g.beam(68,COPPER,v,w,.013,.021)
    box(g,22,LINEN,2.098,-.115,-.743,.355,.008,.217)
    for i in range(5):box(g,68,IRON,2.09-.011*i,-.127,-.686-.024*i,.28-.018*i,.011,.009)
    return g

@lru_cache(maxsize=8)
def figure(k):
    # An elliptical loop twists around a tapered stave. Offset companion
    # curves use a different alloy to catch diffuse light from the atrium.
    g=Mesh()
    for j in (1,2):
        def section(t):
            r=.876+.229*cos(3*t+k)
            x=sin(t)*r*(1.-j*.173)
            y=cos(t*2+k)*.32+sin(t*2)*.12
            z=.98*cos(t)
            a=t*(k%2+1)+k*.617
            def pt(v):
                b=v*tau/7.
                h=.057+.047*(1.+cos(t*3))
                return (x+sin(t)*h*cos(a+b),y+h*sin(a+b),z+cos(t)*h*cos(a+b)+1.152)
            return np.array([pt(v)for v in range(7)])
        m=g.start(68)
        for i in range(46):
            a,b=section(tau*i/46.),section(tau*(i+1)/46.)
            c=a.mean(0)
            for l in range(7):
                g.face(68,(COPPER,PATINA,BRONZE)[(j+k)%3],
                    [a[l-1],a[l],b[l],b[l-1]],normal=a[l]-c)
        g.curve(68,m,.53)
    tube(g,68,OBSIDIAN,(.0,.0,.0),(.0,.0,1.644),.061,9,.026)
    return g

def plinth(s,k):
    g=Mesh()
    cap(g,0,GRANITE,.0,.0,.0,1.357,1.344,.824)
    cap(g,0,OYSTER,.0,.0,.822,1.437,1.426,.063)
    s.put(g,10,True)
    s.sub(.0,.0,.889).put(figure(k%4),1)
    footprint(s,.0,.0,1.58,1.58,0)
    s.scene.stats['sculpture_studies']+=1

def exhibit_room(s,k,level):
    g,b=Mesh(),Mesh()
    wallcolor=OYSTER if k%2 else (.338,.415,.434)
    for j,y in enumerate((8.376,18.227,27.681)):
        cap(g,51,wallcolor,.0,y,.0,8.439,.254,3.331)
        for a in (-1,1):
            t=s.sub(.0,y,0.,pi if a<0 else .0)
            box(b,68,RAIL,.0,y+.812*a,3.129,8.472,.112,.153)
            for i in (-1,1):
                u=t.sub(i*2.03,-.131,1.815)
                u.put(landscape((k*5+j*4+a*2+i+level*6)%9),1)
                tube(b,68,RAIL,(2.061*i,y+a*.878,3.13),(2.061*i,y+a*.532,2.873),.11,7)
                tube(b,67,GLINT,(2.061*i,y+a*.532,2.873),(2.061*i,y+a*.49,2.855),.1,7)
        if not level:footprint(s,0,y,8.6,.681,0)
    for i in range(2):
        t=s.sub((i*2-1)*2.832,13.441+i*9.726)
        plinth(t,k*2+i+level)
        if not level:spot(t,-1.38,2.287,52.,3+k,.023,(8,21))
    s.put(g,10,True);s.put(b,1)
    s.scene.stats['gallery_reliefs']+=12

def rooms(s):
    for k,a in enumerate((-1,1)):
        t=s.sub(22.619*a,.0,.0)
        for j in range(2):
            f=t.sub(.0,.0,H*j)
            exhibit_room(f,k,j)
            if not j:walk(f,5.611*a,3.517,5.611*a,29.367,.031,10-k,DAILY)
            for x in (-7.31,7.31):
                w=Mesh()
                for y in range(4,39,5):
                    cap(w,0,GRANITE,x,y,.0,.652,.613,H-.087)
                    cap(w,68,COPPER,x,y,.14,.673,.667,.093)
                f.put(w,10,True)
        # A landing between the two wings overlooks the main exhibition.
        g,b=Mesh(),Mesh()
        stair(g,b,.0,32.,.0,22,COPPER)
        for z in (H,):
            cap(g,0,GRANITE,.0,16.05,z-.237,17.2,32.,.237)
            for side in (-1,1):cap(g,0,GRANITE,side*5.096,34.474,z-.237,6.957,4.92,.237)
            cap(g,0,GRANITE,.0,39.122,z-.237,17.2,4.456,.237)
            for x in (-1.619,1.619):rail(g,(x,32.13),(x,36.912),z,.982,BRONZE)
            rail(g,(-1.612,36.897),(1.612,36.897),z,.982,BRONZE)
            for low,high in ((.231,15.761),(20.125,41.141)):
                rail(g,(-8.494*a,low),(-8.494*a,high),z,.968,COPPER)
        cap(g,0,GRANITE,.0,20.654,H*2-.309,17.274,41.467,.31)
        t.put(g,10,True);t.put(b,1)
        footprint(t,.0,34.218,3.41,5.441,0)
        trace(t,'gallery_wing_'+str(k),[(5.672*a,2.205,.056),(5.672*a,30.591,.059),(-.813,30.581,.07)])
        trace(t,'gallery_stair_'+str(k),[(-.813,31.24,.047),(-.813,32.,.054),(-.813,35.256,1.883),
              (-.813,35.924,1.893),(.813,35.924,1.893),(.813,35.256,1.883),(.813,32.,3.719),(.813,30.433,3.716)])
    # Elevated bridge between the two mezzanines.
    g,b=Mesh(),Mesh()
    cap(g,4,TEAK,.0,17.923,H-.23,28.143,4.346,.23)
    for j in (15.794,20.053):
        rail(g,(-14.062,j),(14.062,j),H,1.,BRONZE)
        box(g,68,BRONZE,.0,j,H-.213,28.271,.236,.531)
        box(b,67,HONEY,.0,j,H-.497,26.71,.07,.062)
    s.put(g,10,True);s.put(b,1)
    trace(s,'gallery_bridge',[(-15.298,17.976,3.72),(15.298,17.976,3.72)])
    walk(s,-13.,18.122,13.024,18.122,3.698,20,(9,20))
