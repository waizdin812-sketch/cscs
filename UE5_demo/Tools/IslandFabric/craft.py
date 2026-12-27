"""Hand drawn profiles for island farmsteads, wake grounds and tidal kiln."""
from mesh import *
from math import atan2,sqrt
from village import iron,zinc,stone,cedar,white,slate
from sites import height,cv2
import random,struct

def loft(g,m,c,rings):
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)):
            for tri in [(a[i-1],a[i],b[i]),(a[i-1],b[i],b[i-1])]:
                g.face(m,c,tri)
    g.face(m,c,rings[0][::-1])
    g.face(m,c,rings[-1])

def lathe(g,m,c,p,profile,n=10):
    loft(g,m,c,[[np.array(p)+(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for i in range(n)] for z,r in profile])

def roof(g,f,w,d,h,rise,mat,tone,plan):
    # Ridge offset, bellcast eave, half hip and clipped gable profiles.
    pitch=[1.56,2.66,2.08,2.83,1.75,2.26,2.55,1.93][plan]
    rise=pitch+(rise-2.24)*.7
    apex=[0,-.95,.6,0,1.42,-.47,0,-1.23][plan]
    inset=[1.4,0,2.1,1.8,0,1.05,0,1.4][plan]
    shade=[(.25,.31,.34),(.52,.22,.13),(.22,.31,.26),(.31,.33,.38)][plan%4]
    # Wall closes at the actual roof slope. Under the hip is a horizontal soffit.
    for s in [-1,1]:
        if not inset:
            g.face(mat,tone,[(-w,s*d,h),(w,s*d,h),(apex,s*d,h+rise)],normal=(0,s,0))
        else:
            g.face(5,shade,[(-w-.54,s*(d+.55),h-.11),(w+.54,s*(d+.55),h-.11),(apex,s*(d+.55-inset),h+rise)],normal=(0,s*rise,inset))
            g.face(4,cedar,[(-w-.54,s*(d+.55),h-.13),(w+.54,s*(d+.55),h-.13),(w,s*(d-inset),h-.13),(-w,s*(d-inset),h-.13)],normal=(0,0,-1))
        def edge(v,k):
            return (apex+(s*(w+.54)-apex)*v,k*(d+.55-inset*(1-v)),h+rise-(rise+.11)*v)
        a,b=edge(0,-1),edge(1,-1)
        g.face(5,shade,[a,b,edge(1,1),edge(0,1)],normal=(s*rise,0,w-s*apex))
        for k in [-1,1]:
            f.beam(5,shade,edge(0,k),edge(1,k),.175,.16)
        f.beam(4,cedar,b,edge(1,1),.127,.226,(1,0,0))
        for v in np.arange(.1,.98,.10):
            f.beam(5,np.array(shade)*.82,edge(v,-1),edge(v,1),.045,.048,(1,0,0))
        for y in np.linspace(-3.65,3.65,9):
            f.beam(4,cedar,(s*(w-.12),y,h-.44),(s*(w+.47),y,h-.155),.094,.114)
    f.rail(5,shade,[(apex,-d-.63+inset,h+rise),(apex,d+.63-inset,h+rise)],[(.155*cos(a),.155*sin(a)) for a in np.linspace(0,pi,9)])
    return rise

def equip(g,f,fit,style,plan,w,h,hand):
    # Brise soleil, wing screens, pantry, fitted nook and crockery.
    if style=='home':
        x=-hand*(1.35+.13*plan)
        y=[-2.84,-2.16,-1.32,-2.4,-1.8,-2.7,-1.42,-2.26][plan]
        if plan%2:
            g.box(3,stone,(x,y,1.43),(.109,2*(y+3.84),2.86))
            for i in range(5):f.box(6,cedar,(x,y+.055*i,.19+i*.455),(.43,.072,.075))
        else:
            g.box(3,stone,(-hand*2.77,y,1.13),(2.17,.125,2.26))
            for j in range(8):f.box(4,cedar,(-hand*(1.83+j*.26),y,2.69),(.058,.16,.86))
        for j in range(3):
            f.box(6,cedar,(hand*1.8,3.55,1.45+j*.44),(2.68,.46,.048))
            for i in range(3+(plan+j)%4):
                lathe(f,22,(.65,.81,.77),(hand*(.72+i*.395),3.52,1.477+j*.44),[(0,.078),(.13,.13),(.205,.082),(.23,.088)],8)
        lathe(f,22,stone,(hand*2.09,.611,.816),[(0,.12),(.034,.13),(.087,.18),(.092,.154),(.054,.085)],12)
    elif style=='shop':
        # Timber arcade with a different bay count and rooftop cold frame.
        for side in [-1,1]:
            for i in range(3+plan):
                x=side*(.93+i*(w-1)/(2+plan))
                f.box(4,cedar,(x,-5.423,h+.69),(.055,.066,.83))
        x=hand*2.33
        for j in range(3+plan):
            u=x+(j-plan*.5-1)*.49
            f.beam(20,iron,(u,.1,h+3.25),(u,2.01,h+4.03),.05,.07,(1,0,0))
            f.beam(26,(.09,.18,.28),(u+.21,.1,h+3.25),(u+.21,2.01,h+4.03),.425,.06,(1,0,0))
            f.box(9,zinc,(u,2.,h+3.55),(.055,.052,.965))
    elif style=='farm':
        for i in range(2+plan%3):
            lathe(fit,4,cedar,(hand*2.93,-2.53+i*.92,0),[(0,.32),(.12,.36),(.55,.41),(.94,.36),(1,.33)],12)
            for z,r in [(.12,.378),(.8,.397)]:lathe(f,9,iron,(hand*2.93,-2.53+i*.92,z),[(0,r),(.048,r)],12)

def frontage(pack,index,pose,style,w,center,half,plan):
    # Independently spaced scalloped blinds and offset timber wind screens.
    x=-1 if index%2 else 1
    key=('awning',style,center,index//2%7,x)
    if key not in pack.cache:
        f=Mesh()
        a,b=(-w+.21,center-half-.16) if x<0 else (center+half+.16,w-.21)
        color=[(.28,.39,.34),(.43,.23,.17),(.24,.29,.36)][index//2%7%3]
        n=5+index//2%7
        for i in range(n):
            u=a+(b-a)*i/n;v=a+(b-a)*(i+1)/n
            shade=color if i%3 else stone
            f.face(23,shade,[(u,-4.19,2.81),(u,-4.91,2.47),(v,-4.91,2.47),(v,-4.19,2.81)],normal=(0,-1,1))
            f.face(23,shade,[(u,-4.91,2.47),(u,-4.91,2.35),((u+v)/2,-4.91,2.292),(v,-4.91,2.35),(v,-4.91,2.47)],normal=(0,-1,0))
        for u in [a,b]:f.beam(9,iron,(u,-4.13,2.17),(u,-4.89,2.47),.036,.039,(1,0,0))
        pack.register(key,f)
    pack.put(key,'windbreak',pose,1)
    key=('lattice',style,index//14%6,index//84%2)
    if key not in pack.cache:
        f=Mesh();s=1 if index//84%2 else -1
        u=s*(w+.066)
        for i in range(4+index//14%6):
            y=-3.53+i*.226
            f.box(4,cedar,(u,y,1.554),(.125,.09,2.61))
        for z in [.44,2.69]:f.box(4,iron,(u,-2.64,z),(.17,1.98,.12))
        pack.register(key,f)
    pack.put(key,'lattice',pose,1)


def abandoned(pack):
    rnd=random.Random(1948)
    r=rnd.uniform
    lan=pack.out
    route=np.fromfile(lan/'Route.bin','u1').reshape(4096,4096)
    rocks=(.44,.406,.345)
    def ground(x,y):
        return float(height(pack.h,np.array([[X+x,Y+y]]))[0])-Z
    def block(a,b,thickness=2):
        cv2.line(route,(round(X+a[0])+1024,round(Y+a[1])+1024),(round(X+b[0])+1024,round(Y+b[1])+1024),0,thickness)
    def wall(a,b,top,wide=.58):
        # Stepped broken headers, individual shifted stones, irregular fractures.
        v=np.array(b)-a;length=np.linalg.norm(v)
        u=v/length;n=np.array([-u[1],u[0]])
        for j in range(int(max(top)/.32)+1):
            start=0
            while start<length-.045:
                end=min(length,start+r(.49,1.13))
                h=np.interp((start+end)/2/length,np.linspace(0,1,len(top)),top)
                if j*.32<h and end-start>.09:
                    z=j*.32
                    ring=[np.r_[a+u*t+n*(w*wide+r(-.042,.042)),z+(-.58 if j==0 else .003)] for t,w in [(start,-.49),(end-.014,-.49),(end-.014,.49),(start,.49)]]
                    loft(g,35 if wide<.5 or j<3 else 37,np.array(rocks)*r(.72,1.38),[ring,[np.r_[p[:2],z+r(.18,.35) if h-z<.33 else z+.318] for p in ring]])
                start=end
        block(a,b,1)
    def rubble(x,y,size):
        z=ground(x,y)
        c=r(.3,.88)
        rr=[[np.array([x+size*w*cos(k*pi/3),y+size*w*.65*sin(k*pi/3),z+size*(t+r(-.085,.085))]) for k in range(6)] for t,w in [(-.22,.7),(.15,1),(.53,c)]]
        loft(f,35,np.array(rocks)*r(.6,1.2),rr)
    import heritage
    for kind,X,Y,Z in [('burial',-460,1322,7.16),('kiln',2834,692,7.03)]:
        g=Mesh();f=Mesh()
        if kind=='burial':
            wall((-12,-9),(-2,-9),[1,.4,1.1,.44,.92],.42)
            wall((2,-9),(12,-9),[.75,1.22,.7,.3],.42)
            wall((-12,-9),(-12,6),[.9,.22,1,.2],.41)
            # Paired stone gate piers with inset caps and a decayed lintel.
            for x in [-2,2]:
                lathe(g,35,rocks,(x,-9,0),[(-.62,.6),(.4,.6),(.54,.4),(3.1,.386),(3.19,.57),(3.34,.57),(3.51,.34)],8)
            heritage.gate(f,ground)
            f.beam(4,(.21,.13,.09),(-3.03,-9,3.09),(3.2,-9,3.134),.33,.25)
            # Burial mounds, freestanding profile-carved stelae, offering bowls.
            graves=[]
            for i in range(450):
                x,y=r(-10.7,11.7),r(-6.75,11.5)
                if abs(x)<1.9 or any(((x-a)/2.02)**2+((y-b)/3.19)**2<1 for a,b in graves):continue
                graves.append((x,y))
                angle=r(-.44,.44);u=np.array([cos(angle),sin(angle)]);v=np.array([-u[1],u[0]])
                def at(a,b,z):
                    px,py=np.array([x,y])+a*u+b*v
                    return np.array([px,py,z+ground(px,py)])
                rings=[]
                for radius,z in [(1,-.115),(.87,.14),(.59,.33),(.18,.41)]:
                    rings.append([at(.71*radius*cos(t),1.34*radius*sin(t),z+r(-.04,.04)) for t in np.arange(13)*2*pi/13])
                loft(f,36,(.286,.232,.173),rings)
                heritage.mound(f,at,len(graves))
                if len(graves)%6==0:continue
                tilt=r(-.32,.32)
                w=r(.27,.44);high=r(.56,1.38)
                profile=[(-.34,w+.09),(.14,w+.09),(.23,w),(.28,w*.88),(high,w*.88)]
                if len(graves)%3:profile.extend([(high+.09,w),(high+.14,w*.94),(high+.25,w*.54),(high+.29,.061)])
                rings=[[at(z*tilt+a*t,1.06+b,z) for a,b in [(-1,-.115),(1,-.115),(1,.115),(-1,.115)]] for z,t in profile]
                loft(g,35,np.array(rocks)*r(.58,1.5),rings)
                heritage.socket(f,at,w,tilt)
                loc=at(0,1.06,0)
                block(loc,loc,1)
                if len(graves)%3==1:lathe(f,22,stone,at(.46,.44,.15),[(0,.11),(.06,.12),(.17,.18),(.19,.14),(.11,.06)],12)
            print('mounds',len(graves))
        else:
            # Detached firing hall with open central aisle, arched mouths and collapsed rafters.
            wall((-12,-9),(-3,-9),[4.6,4,2,.63,1.4])
            wall((3,-9),(12,-9),[1.2,.3,2.2,3.4])
            wall((-12,-9),(-12,10),[4.5,3.9,2,1,3.1,5.3])
            wall((-12,10),(12,10),[5.6,4.5,3,2,4,3.6,2])
            wall((12,-9),(12,-2),[3.55,.22,1])
            wall((12,4),(12,10),[1.2,1.83,2.1])
            for x in [-7,0,7]:
                if x!=0:
                    heritage.chamber(g,f,x,loft)
                    block((x,6),(x,6),5)
                for s in [-1,1]:
                    wall((x+s*1.82,-.6),(x+s*1.82,.6),[2.8,2.8],.72)
                for i in range(17):
                    a,b=i*pi/17+.005,(i+1)*pi/17-.005
                    def arch(t,d,y):return (x+cos(t)*d,y,2.78+sin(t)*d)
                    loft(g,37,(.756,.579,.427),[[arch(t,d,y) for t,d in [(a,1.45),(b,1.45),(b,2.2),(a,2.2)]] for y in [-.57,.57]])
                if x!=0:
                    for i in range(4):
                        f.beam(4,cedar,(x-1.66+i*.81,0,4.8),(x-1.32+i*.88+r(-1,1),-5.2+r(-2,1.8),r(.01,.37)),.14,.21,(1,0,0))
                    block((x,0),(x,-5),4)
            for j in range(155):
                x,y=r(-13,13),r(-10,11)
                if abs(x)>3:rubble(x,y,r(.13,.88))
        decay(pack,kind,X,Y,Z,g,f,ground,block)
        for tag,mesh,k in [('main',g,10),('weathering',f,1)]:
            pack.register((kind,tag),mesh)
            pack.put((kind,tag),kind,transform((X,Y,Z)),k,solid=k==10)
        for p,(k,_,_,rows) in enumerate(pack.pages):
            plants=np.flatnonzero(rows.view('<i4')[:,0]<0)
            if not len(plants):continue
            local=rows[plants][:,[9,17]]-[X,Y]
            for s in plants[(abs(local)<14).all(1)]:
                pack.cull.append((p,s,int(rows[s].view('<i4')[0])))
    from scipy.ndimage import label
    regions,_=label(route!=0)
    small=np.bincount(regions.ravel())<100
    discard=small[regions]
    assert np.all(route[discard]==4)
    print("unreachable yard pockets",int(discard.sum()))
    route[discard]=0
    route.tofile(lan/'Route.bin')


def threshold(pack,pose,style,center,w,half,serial,plan):
    # Separate courtyard craft by household. Keep the central two metres clear.
    code=serial%9
    key=('yard',style,code)
    if key not in pack.cache:
        f=Mesh()
        if code in (0,3,7):
            # Linen drying rack, slack line and pegged cloth hems.
            for side in [-1,1]:
                lathe(f,4,cedar,(side*1.18,0,0),[(-.98,.072),(1.98,.071),(2.11,.052)],7)
            def pt(t,h=0):
                return (t*2.34-1.17,.044*sin(23*t+h*3)+h*.134,1.92-.39*t*(1-t)-h)
            for i in range(18):f.beam(4,iron,pt(i/18),pt((i+1)/18),.013,.013)
            for a,b,drop,col in [(.06,.47,.79+.06*code,white),(.53,.75,.66,(.35,.48,.52)),(.78,.95,.43,cedar)]:
                for t in [a,b]:f.box(4,stone,pt(t),(.023,.027,.115))
                for t in np.linspace(a,b,6,endpoint=False):
                    k=t+(b-a)/6
                    f.face(23,col,[pt(t),pt(t,drop),pt(k,drop),pt(k)])
        elif code in (1,4,5):
            # Terra cotta storage jars, dark recessed mouths, fitted wooden lids.
            for i in range(2+int(code==4)):
                x=-.85+i*.85
                size=1+.2*sin(i+code)
                lathe(f,1,(.61,.32,.187),(x,0,0),[(z*size,r*size) for z,r in [(-.36,.21),(.15,.24),(.54,.365),(.73,.31),(.81,.19),(.89,.19),(.91,.22),(.95,.21),(.95,.173),(.78,.163)]],12)
                if i==1:lathe(f,4,cedar,(x,0,size*.951),[(0,.26),(.04,.26),(.044,.057),(.114,.054)],12)
                else:lathe(f,26,iron,(x,0,size*.79),[(0,.159),(.01,.159)],12)
        else:
            # Split logs in a lean-to drying crib.
            for side in [-1,1]:
                for t in [-.34,.34]:
                    f.box(4,cedar,(side*1.11,t,.35),(.093,.091,2.04))
            f.beam(9,zinc,(0,-.49,1.25),(0,.49,1.54),2.61,.057,(1,0,0))
            for j in range(4):
                for i in range(8-j):
                    x=(i-(7-j)/2)*.26;z=.08+j*.229
                    loft(f,4,cedar,[[(x+.129*cos(t),y,z+.122*sin(t)) for t in np.arange(7)*2*pi/7] for y in [-.34-.055*sin(i+code),.32]])
        pack.register(key,f)
    side=-1 if center>0 or (not center and serial%2) else 1
    world=place(np.r_[0,0,0,0,0,0,pose],(side*(w-1.04),-5.11,0))
    world[2]=height(pack.h,world[None,:2])[0]
    pack.put(key,'courtyard',transform(world,atan2(pose[8],pose[0])),1)


def dress(pack,index,pose,style,w,center,half,plan,key):
    # Distribute work and weather protection independently of the roof/floor plan.
    if not hasattr(pack,'used_fronts'):pack.used_fronts=set()
    for trial in range(168):
        serial=(index*43+trial)%168
        if (key,serial) not in pack.used_fronts:break
    else:raise ValueError('exhausted frontage combinations')
    pack.used_fronts.add((key,serial))
    frontage(pack,serial,pose,style,w,center,half,plan)
    if style in ('home','farm'):threshold(pack,pose,style,center,w,half,serial,plan)
    # Lighting fixtures identify the function of a room. Keep the shade above head height.
    room=serial%4
    k=('pendant',style,room)
    if k not in pack.cache:
        f=Mesh()
        high={'shop':3.26,'market':3.75,'home':3.12,'farm':3.12}[style]
        bottom=2.35+.085*room
        if style in ('home','farm'):
            f.beam(4,cedar,(-w,-.32,high-.1),(w,-.32,high-.1),.178,.18)
        if style=='market':
            f.beam(4,cedar,(-w,-.32,high-.13),(w,-.32,high-.13),.179,.16)
        for x in [[0],[-1.7,1.7],[-1,0,1],[-2.7,2.7]][room]:
            lathe(f,9,iron,(x,-.32,bottom),[(.164,.012),(high-bottom,.012)],6)
            lathe(f,22,white,(x,-.32,bottom),[(-.035,.028),(.036,.065),(.094,.04)],8)
            lathe(f,20,slate,(x,-.32,bottom),[(.044,.213),(.073,.219),(.142,.091),(.178,.054),(.231,.051)],12)
        pack.register(k,f)
    pack.put(k,'task_lights',pose,13)


def decay(pack,kind,X,Y,Z,g,f,ground,block):
    from PIL import Image
    rng=random.Random(189 if kind=='kiln' else 6904)
    r=rng.uniform
    def v(x,y,z=0):return np.array([x,y,z+ground(x,y)])
    def taper(mesh,a,b,ra,rb,tint,sides=7):
        n=b-a;n/=np.linalg.norm(n)
        u=np.cross(n,[1,0,0] if abs(n[0])<.82 else [0,1,0]);u/=np.linalg.norm(u)
        side=np.cross(n,u)
        loft(mesh,4,tint,[[p+radius*(u*cos(i*pi*2/sides)+side*sin(i*pi*2/sides)) for i in range(sides)] for p,radius in [(a,ra),(b,rb)]])
    def brush(x,y,h):
        v0=v(x,y,-.065)
        for k in range(16):
            a=r(0,pi*2)
            dr=np.array([cos(a),sin(a),0])
            tangent=np.array([-dr[1],dr[0],0])*r(.012,.036)
            p=v0+r(.03,.145)*dr
            q=p+dr*h*.13+[0,0,r(.36,.78)*h]
            top=q+dr*r(.13,.38)*h+[0,0,.32*h]
            col=np.array(rng.choice([(.42,.36,.157),(.275,.321,.143),(.36,.39,.19)]))*r(.61,1.4)
            f.face(4,col,[p-tangent,p+tangent,q+tangent*.68,q-tangent*.68])
            f.face(4,col,[q-tangent*.68,q+tangent*.68,top])
    def snag(x,y,h):
        base=v(x,y,-.35)
        bark=(.19,.128,.081)
        def grow(a,d,radius,age):
            b=a+d
            taper(g if radius>.17 else f,a,b,radius,radius*.68,bark,8 if age>2 else 5)
            if age:
                drift=np.array([r(-.18,.18),r(-.18,.18),.08])
                length=np.linalg.norm(d)
                grow(b,d*.78+drift*length,radius*.71,age-1)
                for j in range(1+(age in (2,4))):
                    phi=r(0,2*pi)
                    grow(a+d*r(.64,.99),length*np.array([cos(phi)*.62,sin(phi)*.62,r(-.08,.69)]),radius*.44,age-1)
        grow(base,np.array([-.27,.17,h*.29]),.44,5)
        for i in range(7):
            a=i*2*pi/7
            tip=v(x+cos(a)*1.37,y+sin(a)*1.37,-.14)
            taper(g,base+[0,0,1.04],tip,.249,.061,bark)
        block((x,y),(x,y),2)
    path=pack.out/'LW_Courts.png'
    im=np.array(Image.open(path).convert('RGB'))
    def patch(x,y,size,col):
        cv2.circle(im,(round(X+x)+1024,round(Y+y)+1024),size,col,-1)
    if kind=='burial':
        for x,y,h in [(-9,8,8.9),(9.7,-4.25,6.3),(-6,-10.8,5.3),(3.6,12.4,7.5)]:snag(x,y,h)
        # Broken timber grave markers and lengths of faded hanging cloth.
        for j in range(17):
            x=r(3.3,11)*rng.choice([-1,1]);y=r(-8.5,11.7)
            p=v(x,y,-.14);end=p+[r(-.46,.46),0,r(1.24,1.84)]
            taper(f,p,end,.073,.051,(.32,.19,.086),5)
            if j%2:
                a=end+np.array([-.18,0,-.16]);b=end+np.array([.31,0,-.16])
                taper(f,a,b,.039,.03,cedar)
                for side in [-1,1]:
                    last=b
                    for i in range(6):
                        t=last+np.array([.078*side,.042*cos(i),-.113])
                        f.face(23,(.59,.45,.31),[last,last+[.055,0,0],t+[.051,0,0],t])
                        last=t
        for j in range(135):
            x=r(2,11.8)*rng.choice([-1,1]);y=r(-9,12.5)
            brush(x,y,r(.26,.76));patch(x,y,1,(0,0,rng.randint(86,220)))
        for y in range(-13,10):patch(.46*sin(y*.36),y,1,(95,5,81))
    else:
        snag(-13,2.2,7.6)
        # Purlins torn away at varying points, partial roof courses on the north wall.
        for x in [-11.2,-9,-6,-2,2.4,4,7.7,10.6]:
            a=np.array([x,10.,r(3.6,4.2)])
            b=np.array([x+r(-.43,.57),r(5.2,7.53),r(2.94,4.87)])
            if abs(x)>5 and abs(x)<8:continue
            f.beam(4,(.29,.206,.126),a,b,.21,.17,(1,0,0))
        for j in range(15):
            x=-11.2+j*.46
            for i in range(rng.randint(1,6)):
                y=10.1-i*.38
                f.beam(5,slate,(x,y,4.04-i*.066),(x,y-.41,3.96-i*.066),.453,.077,(1,0,0))
        # Loose fired bricks, chipped storage crocks and collapsed iron hoops.
        for j in range(83):
            x=r(3.3,11.7)*rng.choice([-1,1]);y=r(-10.6,8)
            if j<20:
                lathe(f,37,(.64,.434,.297),v(x,y,-.08),[(0,.22),(.31,.39),(.6,.316),(.64,.37),(.702,.34),(.702,.286),(.29,.26)],10)
            else:
                a=r(-pi,pi)
                f.box(37,(.61,.434,.353),v(x,y,.054),(.35,.156,.112),[[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
            brush(x,y,r(.34,.73));patch(x,y,1,(85,36,87))
        for x in [-7,7]:
            patch(x,4,3,(38,210,35))
        for y in range(-10,9):patch(0,y,2,(163,96,11))
    u=X+1024;v0=Y+1024
    area=im[v0-19:v0+20,u-19:u+20]
    area[:]=cv2.GaussianBlur(area,(5,5),.76)
    Image.fromarray(im).save(path)


def living(f,fit,g,w,hand,plan):
    # Alternate alcoves with a small study, screen wall, a breakfast room or a washstand.
    from domestic import bed
    from village import bench
    z=0
    if plan in (0,3,5):
        g.box(3,white,(-hand*1.26,2.64,1.48),(.142,2.46,2.96))
        bed(fit,-hand*2.65,2.54,z)
        # Wardrobe return, panelled oak double doors and metal pulls.
        for i in [-1,1]:
            x=hand*(-1.34+i*.27)
            f.box(6,(.42,.23,.12),(x,1.299,1.125),(.526,.088,2.13))
            f.box(9,iron,(x-hand*i*.189,1.237,1.12),(.043,.053,.24))
        g.box(4,cedar,(-hand*1.34,1.58,1.12),(1.094,.511,2.237))
    else:
        # Bed rotated against side wall. Keep passage in from the foot.
        from mesh import Mesh
        m=Mesh();bed(m,0,0,0)
        for slot,(vertices,indices) in m.parts.items():
            a,b=fit.parts[slot];offset=len(a)
            for x,z,y,nx,nz,ny,*rest in vertices:
                a.append((-hand*(2.59+y),z,2.66+hand*x,-hand*ny,nz,hand*nx,*rest))
            b.extend(tuple(index+offset for index in tri) for tri in indices)
        for i in range(6):
            x=-hand*(3.67-i*.315)
            f.box(4,cedar,(x,1.51,1.71),(.069,.104,2.43))
        g.box(3,stone,(-hand*2.96,1.51,.385),(1.826,.119,.77))
        f.box(6,cedar,(-hand*2.96,1.51,.802),(1.926,.22,.08))
    x=hand*(2.22+.105*(plan%4))
    if plan in (2,4,5):
        # Carved pedestal table and foot ring.
        lathe(fit,6,cedar,(x,.55,0),[(0,.404),(.082,.427),(.153,.294),(.21,.112),(.59,.093),(.69,.318),(.73,.826),(.811,.842)],20)
        for j in [-1,1]:
            lathe(fit,4,cedar,(x,.55+j*1.13,0),[(0,.223),(.39,.169),(.415,.297),(.474,.31)],12)
    else:
        bench(fit,x,1.59,0,1.98)
        for s in (-1,1):
            fit.box(4,cedar,(x+s*.688,.593,.377),(.068,.601,.754))
        fit.box(6,(.66,.492,.32),(x,.593,.78),(1.794,.78,.065))
    # Different pantry use, including a reading desk and built-in wash niche.
    if plan%2:
        for j in range(3):
            f.box(6,cedar,(1.52*hand,3.183,1.03+j*.053),(.42,.318,.046))
            f.box(23,white,(1.52*hand,3.158,1.04+j*.053),(.401,.303,.031))
        lathe(f,9,iron,(2.62*hand,3.294,1.05),[(0,.085),(.18,.088),(.197,.099)],10)
        for j in range(4):f.beam(4,cedar,(2.62*hand+.03*j,3.291,1.15),(2.54*hand+.057*j,3.32,1.44),.013,.015)
    else:
        lathe(f,22,stone,(2.53*hand,3.23,1.044),[(0,.22),(.151,.295),(.187,.28),(.173,.25),(.039,.158)],16)
        f.rail(9,zinc,[(2.53*hand,3.62,1.04),(2.53*hand,3.62,1.35),(2.53*hand,3.39,1.35),(2.53*hand,3.39,1.29)],[(.024*cos(z),.024*sin(z)) for z in np.linspace(0,2*pi,9)],up=(1,0,0))

