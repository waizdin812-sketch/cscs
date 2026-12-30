"""The stilt settlement. Houses list to opposite sides on waterlogged piles."""
from rottendock import *
import decay

DARK=(.061,.066,.051)
CEDAR=(.171,.113,.059)
SPLIT=(.232,.196,.113)
VERDIGRIS=(.061,.113,.094)
FELT=(.099,.104,.097)
WALLS=[ROTTEN,DARK,VERDIGRIS,DEAD,BARK]
RUST=(.261,.093,.041)
TURN=(.016,-.069,.041,-.071,.043)
HEIGHT=(3.38,3.16,2.93,3.41,3.225)

def origin(s,k):
    x,y,w,d=VILLAGE[k]
    angle=(pi,pi,.0,.0,pi*.5)[k]+TURN[k]
    if k==4:w,d=d,w
    t=s.sub(x,y,PLATFORM+.036,angle).sub(.0,-.5*d)
    return t,w,d

def footing(s,w,d,k,rng):
    g,b,m=Mesh(),Mesh(),Mesh()
    u=rng.uniform
    # The floor sits on discontinuous piles. Missing rows by a rear corner
    # and between two joists let the black water show through from above.
    for i in range(5):
        x=(w-.57)*(.25*i-.5)
        b.beam(4,CHAR,(x,-.443,-.266),(x,d+.35,-.314),.268,.297,(1,0,0))
        for j in range(4):
            y=(d-.537)*j/3+.219
            if i==1 and j==3:continue
            q=np.array([x,y,-.11])
            tip=q+np.array([u(-.372,.413),u(-.29,.294),-2.173])
            tube(g,4,CHAR,tip,q,u(.149,.241),8,.163)
            tube(b,4,DARK,q-.273*(q-tip),q-.226*(q-tip),.184,7)
            if i in (0,4):
                b.beam(6,ROTTEN,q-.438*(q-tip),q+np.array([.0,-1.93 if j else 1.82,.0]),.153,.136)
    for j in range(6):
        y=j*d/5
        b.beam(4,BARK,(-w*.566,y,-.117),(w*.534,y,-.137),.15,.216,(0,0,1))
    n=ceil(d/.254)
    for j in range(n):
        y=d*(j+.5)/n
        start=-w*.5
        end=.5*w
        if j in (7,9,11)or j>n-7:end-=1.218+u(.092,.561)
        if j%17 in (0,1,2)and y>6.286:start+=u(.544,1.761)
        piece=u(-1.141,1.417)
        if k in (0,4)and 6.211<y<8.513:piece=.623
        plank(b,rng,y,u(-.018,.009),start,piece-.014,d/n-.016,-1 if start>-w*.5 else 0,.003)
        if k in (0,4)and 6.211<y<8.513:piece+=1.77
        plank(b,rng,y,u(-.009,.018),piece+.014,end,d/n-.016,1 if end<w*.5 else 0,-.004)
        if j==6 or j==n-2:
            box(m,4,DARK,0.,y,-.17,w,.217,.199)
        # Only finished boards provide collision; don't bridge the broken sections.
        left=max(-w*.5,start)
        if k in (0,4)and 6.211<y<8.513:
            seg=[(left,.604),(2.436,end)]
        else:seg=[(left,end)]
        for a,c in seg:
            box(g,32,BLACK,(a+c)*.5,y,-.068,c-a,d/n+.003,.132)
    # Extend towards the middle walkway, leaving sight lines between fronts.
    reach=(2.143,2.246,2.493,2.663,4.947)[k]
    for i in range(ceil(reach/.286)):
        n=ceil(reach/.286)
        plank(b,rng,-reach*(i+.5)/n,-.023,-1.55,1.55,reach/n-.018,
              (-1)**i if i%5==1 else 0,.013*sin(i))
    box(g,32,BLACK,.0,-.5*reach,-.104,2.837,reach+.154,.155)
    for x in (-1.084,1.084):
        box(b,4,CHAR,x,-.5*reach,-.166,.149,reach+.16,.238)
        tube(g,4,ROTTEN,(x,-reach+.396,-1.966),(x+.058,-reach+.396,-.031),.14,7)
    footprint(s,.0,.5*d,w,d,2,1,1)
    footprint(s,.0,-.5*reach,2.728,reach+.827,2,0,1)
    s.put(g,10,True);s.put(b,11);s.put(m,1)

def honeycomb(g,x,y,z,h,w,rng):
    for i in range(3):
        t=x+(i-1)*.219
        g.beam(6,BARK,(t,y,z),(t+.083,y-.091,z+h),.069,.094)
    g.beam(4,DARK,(x-w*.5,y,z+h*.32),(x+w*.5,y-.106,z+h*.86),.106,.161,(0,0,1))

def skin(s,w,ht,lean,c,k,front,back,rng):
    g,b,d=Mesh(),Mesh(),Mesh()
    u=rng.uniform
    # Lean varies with wall elevation. Lower panels end at different lengths.
    z0=-.12
    def pt(x,z,off=.0):return np.array([x+z*lean,off-z*.023,z])
    def beam(x,z,v,h,r=.131,a=.0):
        g.beam(4,CHAR,pt(x,z,a),pt(v,h,a),r,r)
    def timbers(a1,a2,h1,h2,damage,c):
        n=max(1,round((a2-a1)/.242))
        for j in range(n):
            x=a1+(a2-a1)*(j+.50)/n
            w1=(a2-a1)/n-.013-u(.0,.018)
            low=h1-(u(.0,.15) if h1<0 else .0)
            if damage and u(.0,1.)<.281:low+=u(.213,.882)
            high=h2+u(-.109,.067)
            if high-low<.158:continue
            mat=4 if j%4 else 6
            b.beam(mat,tint(c,u(.456,1.126)),pt(x,low,0.),pt(x+u(-.029,.025),high,.0),w1,.106,(1,0,0))
            if j%3==0:
                q=min(low+u(.347,.811),high-.074)
                d.beam(6,DARK,pt(x-.046,low,-.057),pt(x+.036,q,-.061),.032,.016,(1,0,0))
                d.beam(6,CHAR,pt(x+.026,low,-.055),pt(x+.038,q+.037,-.061),.016,.013,(1,0,0))
            if j%4==0 and h1<0:
                d.face(36,VERDIGRIS,[pt(x-w1*.43,low,-.06),pt(x+w1*.41,low,-.06),pt(x,low+.45,-.062)])
    windows=[(-w*.291,1.751),(w*.281,1.583)] if w<11.831 else [(-w*.31,1.712),(.0,1.971),(w*.317,1.642)]
    holes=[]
    if front:
        windows=[(-w*.317,1.679),(w*.321,1.532)]
        holes=[(.0,2.416,.0,2.56)]
    for x,dw in windows:
        holes.append((x,dw,.914+.114*sin(x),2.231+.11*sin(k)))
    at=-w*.5
    for x,dw,low,high in sorted(holes):
        lo=x-dw*.5;hi=x+dw*.5
        if lo>at:timbers(at,lo,z0,ht,True,c)
        beam(lo,z0,lo,ht,.162)
        beam(hi,z0,hi,ht,.162)
        beam(lo-.14,high,hi+.154,high,.211)
        if low>0.:
            timbers(lo,hi,z0,low,False,c)
            beam(lo-.148,low,hi+.171,low,.156,-.072)
            if not front or x<0.:
                beam(x-.186,low,x-.15,high,.068)
                if rng.random()<.64:
                    d.beam(4,CHAR,pt(lo-.13,low+.187,-.222),pt(hi+.16,high-.367,-.217),.22,.073,(0,0,1))
            if rng.random()<.611:
                d.beam(4,CEDAR,pt(hi-.181,high-.012,-.123),pt(hi+.136,low-.721,-.313),.342,.058,(1,0,0))
                d.beam(4,BARK,pt(lo,high-.097,-.134),pt(lo+.752,high-.46,-.206),.124,.078)
        timbers(lo,hi,high,ht,False,c)
        at=hi
    if w*.5>at:timbers(at,w*.5,z0,ht,True,c)
    # A discontinuous cladding can never create an accidental full-width exit.
    for a in (-1,1):
        x=w*.5*a
        beam(x,-.327,x,ht+.136,.221)
    beam(-w*.5,ht-.103,w*.5,ht-.103,.189,-.048)
    if front:
        for a in (-1,1):
            box(g,32,BLACK,a*(w+2.322)*.25,.0,ht*.5,(w-2.322)*.5,.182,ht)
            footprint(s,a*(w+2.322)*.25,.0,(w-2.322)*.5,.539,0)
        footprint(s,.0,.0,1.912,1.712,2)
    else:
        box(g,32,BLACK,.0,.0,ht*.5,w,.19,ht)
        footprint(s,.0,.0,w,.674,0)
    s.put(g,10,True);s.put(b,11);s.put(d,1)

def leaf(s,k):
    u=s.sub(-1.164,-.225,.0,-.733-.14*k)
    m,b=Mesh(),Mesh()
    for j in range(5):
        x=.207*j
        h=2.481-.241*j/5
        m.beam(4,tint(VERDIGRIS,.73+.19*sin(j)),(x,.0,.376-.08*j),(x+.149,.0,h),.18,.101,(1,0,0))
    for z in (.653,2.097):
        m.beam(6,CHAR,(.0,-.063,z),(.972,-.072,z-.154),.111,.173)
        b.beam(9,RUST,(.0,-.14,z),(.447,-.157,z-.082),.047,.076)
    m.beam(4,DARK,(.119,-.098,.617),(.88,-.124,1.941),.119,.064,(1,0,0))
    tube(b,9,RUST,(.881,-.076,1.14),(.888,-.234,1.14),.066,7)
    u.put(m,11);u.put(b,1)

def weatherroof(s,w,d,h,k,rng):
    g,b,m=Mesh(),Mesh(),Mesh()
    u=rng.uniform
    upper=k in (0,4)
    rise=3.731 if upper else 2.418-.243*(k%3)
    ridge=u(-.863,.942)
    hand=(-1)**k
    def pt(a,y,r):
        valley=.37*sin(pi*y/d+.741*k)+.27*cos(2.17*pi*y/d)
        x=(1-r)*(ridge+.113*sin(.378*y))+a*(.5*w+.78)*r
        return np.array([x,y,h+.247+(1.-r)*rise-valley*.61+hand*x*.062])
    for a in (-1,1):
        for r in (.04,.5,.986):
            for j in range(4):
                g.beam(4,CHAR,pt(a,d*j/4,r),pt(a,d*(j+1)/4,r),.187,.143,(1,0,0))
        for j in range(9):
            y=d*j/8
            g.beam(6,BARK,pt(a,y,.0),pt(a,y,1.053),.177,.219,(0,1,0))
            if j%2==0:
                p=pt(a,y,.677)
                q=pt(a,y,.677)+(.041,.112,-.758)
                g.beam(6,CHAR,p,q,.15,.136)
        for j in range(23):
            # Runs of missing shakes. Broken strips cluster by collapsed truss.
            y0=-.619+(d+1.34)*j/23
            y1=y0+(d+1.34)/23-.037
            for i in range(9):
                if (j-(6+4*(k%3)))**2/17.+(i-5)**2/8.<1. and a==hand:continue
                if rng.random()<.112:continue
                start=(i-.02)/9
                end=(i+1.12)/9
                corners=[pt(a,y0,start),pt(a,y1,start),pt(a,y1,end),pt(a,y0,end)]
                col=tint((FELT,BARK,CHAR,ROTTEN)[k%4],u(.56,1.314))
                v=np.array(corners)+(.0,.0,.103+.067*(i%2))
                b.face(4 if k%2==0 else 55,col,v,normal=(0,0,1))
                if rng.random()<.68:b.face(4,CHAR,v-(.0,.0,.078),normal=(0,0,-1))
                if j%3==0 and i>6:
                    endp=corners[3]
                    strand=endp+radial(u(.0,6.28),u(.05,.32),-u(.29,.95))
                    m.beam(59,LICHEN,endp,strand,.075,.083)
        for y in (0.,d):
            # Boarded gable with a jagged break in the face of the loft.
            tri=[pt(a,y,.01),pt(a,y,.975),pt(a,y,.01)-(.0,.0,rise+.23)]
            if not upper or y==d:
                b.face(6,tint(BARK,.776),tri)
            else:
                for i in range(12):
                    r=i*.071+.15
                    top=pt(a,y,r)
                    bottom=top.copy()
                    bottom[2]=h-.06+.03*r
                    if top[2]>bottom[2]+.241 and i%6!=2:
                        b.beam(4,DEAD,top,bottom,.263,.069,(1,0,0))
    if not upper:
        for y in (.0,d*.43,d):
            b.beam(6,CHAR,pt(-1,y,.877),pt(1,y,.877),.21,.249)
    s.put(g,10,True);s.put(b,11);s.put(m,1)

def attic(s,w,d,k):
    g,b=Mesh(),Mesh()
    levels=17;step=.232;h=2.892
    y0=4.277
    stair=-1.769
    z0=h/levels
    for j in range(levels):
        y=y0+step*(j+.5)
        box(g,4,tint(CEDAR,.73+.27*cos(j)),stair,y,(j+1)*z0-.058,1.217,.245,.116)
        for a in (-1,1):
            cap(b,9,RUST,stair+.472*a,y,(j+1)*z0,.024,.029,.011)
    at=y0+levels*step
    for a in (-1,1):
        x=stair+a*.61
        g.beam(6,CHAR,(x,y0,.0),(x,at,h),.139,.217,(1,0,0))
        for i in [0,5,11,16]:
            y=y0+step*(i+.56)
            q=z0*(i+.39)
            b.beam(6,BARK,(x,y,q),(x+.073,y,q+.947),.074,.063)
        if a<0:
            b.beam(4,DARK,(x,y0,.899),(x,at,h+.946),.064,.088,(1,0,0))
        else:
            b.beam(4,DARK,(x,y0,.891),(x,y0+step*6.1,1.942),.084,.068)
    for j in range(38):
        y=d*(j+.5)/38
        # Void over the collapsed first-floor joists. Look all the way down
        # to the dark water from the surviving rim of the upper deck.
        seg=[(-.5*w,.51),(2.617,.5*w)] if 5.824<y<8.811 else[(-.5*w,.5*w)]
        if 3.481<y<at:seg=[(-.5*w,-2.523),(-.983,.433),(2.611,.5*w)] if y>5.67 else [(-.5*w,-2.523),(-.981,.5*w)]
        for left,right in seg:
            if right-left<.1:continue
            if j%13 in (4,5)and right>2.71:right-=.79
            # Bridge the 19 mm expansion seams for floor probes, but keep
            # the stairwell and the collapsed section physically open.
            box(g,32,BLACK,.5*(left+right),y,h-.081,right-left,d/38+.002,.161)
            box(b,6,tint(ROTTEN,.744+.23*sin(j)),.5*(left+right),y,h-.081,right-left,d/38-.019,.161)
    for x in (-4.38,-2.694,-.882,.459,2.738,4.431):
        box(b,4,CHAR,x,d*.5,h-.216,.21,d+.7,.266)
    for x in (-2.48,-1.012):
        box(b,4,CHAR,x,5.931,h+.436,.091,4.542,.087)
        for y in (3.671,5.472,7.141):cap(b,6,DARK,x,y,h,.091,.091,.648)
    s.put(g,10,True);s.put(b,1)
    footprint(s,stair,(y0+at)*.5,1.473,at-y0+.248,0)
    trace(s,'blackattic%d'%k,[(stair,3.243,.031),(stair,y0-.099,.012),
         (stair,at,h+.037),(stair,at+1.441,h+.02),(.014,at+1.441,h+.02),(.0,7.377,h+.024)])
    s.scene.stats['water_lofts']+=1

@lru_cache(maxsize=3)
def traps(k):
    g,b=Mesh(),Mesh()
    for j in range(9):
        x=(j-4)*.143
        for y in (-.411,.411):
            b.beam(9,RUST,(x,y,.01),(x,y*.5,.632),.021,.017)
            for h in (.0,.211,.416,.623):
                b.beam(9,RUST,(-.612,y*(1.-.731*h),h),(.611,y*(1.-.731*h),h),.021,.014)
    for x in (-.604,.604):
        for z in (.018,.63):
            b.beam(9,RUST,(x,-.422+.294*z,z),(x,.422-.294*z,z),.033,.032,(1,0,0))
    for y in (.0,.124,-.122):box(b,9,RUST,.0,y,.631,1.276,.027,.026)
    ring(b,-.316,.0,.67,.277,.026,ROPE,False,True)
    rope(b,(-.317,.23,.669),(.839,.117,.0),.281,.017,8,ROPE)
    cap(g,4,CHAR,.0,.0,.011,1.213,.896,.061)
    return g,b

def furniture(s,w,d,k,rng):
    u=rng.uniform
    g,b,q=Mesh(),Mesh(),Mesh()
    x=-w*.5+1.661
    for a in (-1,1):
        for z in (1.634,3.558):cap(g,6,ROTTEN,x+a*.509,z,.0,.083,.078,.723)
        box(g,4,BARK,x+a*.535,2.572,.341,.111,2.141,.204)
    for i in range(14):
        if i in (1,7,8,11):continue
        y=1.637+i*.146
        g.beam(4,tint(DEAD,u(.58,1.021)),(x-.528,y,.422),(x+.571,y+u(-.034,.034),.461 if i%3 else .31),.113,.061,(0,1,0))
    box(b,23,DARK,x,3.219,.521,.791,.326,.157)
    box(b,23,FELT,x,2.461,.481,.764,.987,.071)
    # Wet canvas hangs clear of the slat ends. Rusted crab pots lie stacked
    # under the window, with a long-handled gaff and floats on the wall.
    for j in range(3):
        t=s.sub(w*.5-1.298,1.918+.947*j,.04,.53*j+.091)
        one,two=traps((j+k)%3)
        t.put(one,10,True);t.put(two,1)
        if j==1:t.sub(.0,.0,.694,.15).put(two,1)
    v=w*.5-.832
    g.beam(4,BARK,(v-.611,4.42,.022),(v,4.21,2.431),.056,.056)
    b.beam(9,RUST,(v,4.21,2.347),(v-.124,4.2,2.638),.029,.036)
    b.beam(9,RUST,(v-.124,4.2,2.638),(v-.258,4.18,2.422),.026,.031)
    for j in range(10):
        a=-w*.5+.523+u(.0,.469)
        y=d-1.728+u(.0,.923)
        z=u(.144,2.041)
        q.face(36,tint(DARK,u(.3,.971)),[(-.5*w+.144,y-z*.237,.071),(-w*.5+.169,y+.863,.0),
                  (-w*.5+.151,y+.34,z)],normal=(1,0,0))
    for i in range(9):
        y=u(.786,d-1.631);x=u(-w*.41,w*.437)
        if abs(x)<1.42:continue
        a=u(.134,.721)
        b.beam(6,DARK,(x,y,.024),(x+.49,y+a,.074),.114,.049)
    for j in range(4):
        x=-w*.5+.513+j*.117
        y=d*.581
        tube(q,9,RUST,(x,y,.012),(x+.183,y+.617,.377),.052,7,.058)
    for x in (-w*.5+.414,w*.5-.444):
        for j in range(5):
            y=4.796+j*.857
            q.face(72,SLICK,[(x-.327,y,.023),(x+.286,y-.438,.027),(x+.39,y+.224,.034),(x-.24,y+.434,.025)],normal=(.0,.0,1.))
    s.put(g,10,True);s.put(b,1);s.put(q,3)
    footprint(s,-w*.5+1.627,2.599,1.328,2.431,0)
    footprint(s,w*.5-1.313,2.777,1.926,3.931,0)
    sound(s,'Seep',-.619,d-1.246,1.191,10.,.143,2.)

def hamlet(p):
    site=Local(p,OXBOW,0.)
    rng=np.random.default_rng(4734072)
    for k in range(len(VILLAGE)):
        s,w,d=origin(site,k)
        h=HEIGHT[k]
        footing(s,w,d,k,rng)
        for j,(x,y,angle,size) in enumerate([(.0,.0,.0,w),(.0,d,pi,w),(-w*.5,d*.5,-pi*.5,d),(w*.5,d*.5,pi*.5,d)]):
            skin(s.sub(x,y,.0,angle),size,h,.021*(-1)**k,WALLS[k],k,j==0,j==1,rng)
        weatherroof(s,w,d,h,k,rng)
        leaf(s,k)
        if k in (0,4):attic(s,w,d,k)
        furniture(s,w,d,k,rng)
        start=(2.141,2.21,2.42,2.59,4.93)[k]
        trace(s,'waterdoor%d'%k,[(.0,-start,-.012),(.0,.0,.024),(.0,5.668,.021)])
        p.stats['marsh_houses']+=1
