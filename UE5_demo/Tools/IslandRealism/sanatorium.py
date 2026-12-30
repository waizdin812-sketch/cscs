"""The broken three-storey hillside hospital above the extension.
Chipped brick piers alternate with old lime-washed window bays. Keep the
intake hall, return stairs and covered convalescent verandas walkable.
"""
from clinical import *

BAY=3.62
REPEAT=3.78
SIDE=BAY*7.5
REAR=ENTRANCE+9*REPEAT
H=3.696
ASH=(.318,.292,.244)
ENAMEL=(.137,.21,.181)
OCHRE=(.396,.291,.182)
FOUNDATION=(.213,.202,.181)
RUBBLE=(.129,.113,.097)
CARMINE=(.412,.069,.046)
STAIR=18.419
DEPTH=3.481

@lru_cache(maxsize=40)
def bay(w,k):
    rng=np.random.default_rng(7612+k)
    u=rng.uniform
    g,b,d=Mesh(),Mesh(),Mesh()
    colour=tint(MORTAR if k%4 else ASH,u(.681,1.187))
    reveal=2.391 if k%4 else 1.729
    width=(w-reveal)*.5
    z=.821+u(-.086,.043)
    h=2.23
    ruined=k in (4,9,11)
    for side in (-1,1):
        x=(w+reveal)*.25*side
        if ruined and side==1:
            decay.ruin(g,d,x,.0,width,.0,H-.24,side,rng,1,FOUNDATION)
        else:
            cap(g,53,colour,x,.0,.0,width+.014,.375,H)
            for j in range(5):
                dx=x+u(-.281,.231)
                top=u(2.079,3.691)
                d.face(36,tint(MOULD,u(.511,1.171)),[(dx,-.192,top),(dx+u(.041,.138),-.192,top),
                    (dx+u(-.074,.164),-.191,top-u(.29,1.973))],normal=(0,-1,0))
        if side<0:
            box(b,1,tint(MINERAL,.9),-w*.5,-.192,H*.5,.39,.24,H)
            box(b,0,PEEL,-w*.5,-.213,H-.32,.54,.37,.327)
        cap(b,9,ALGAE,reveal*.501*side,.0,z,.067,.21,h+.074)
    cap(g,1,PEEL,.0,.0,.0,reveal+.047,.311,z)
    cap(g,53,colour,.0,.0,z+h,reveal+.061,.349,H-z-h)
    box(g,32,BLACK,.0,.0,z+h*.5,reveal,.132,h)
    box(b,0,PEEL,.0,-.067,z,reveal+.296,.612,.112)
    box(b,0,PEEL,.0,-.153,H-.092,w,.316,.151)
    for j in range(4):
        x=reveal*(j/3-.5)
        if j not in (1,2)or k%5:
            b.beam(9,OXIDE,(x,.0,z+.062),(x+u(-.123,.111),.01,z+h),.053,.072)
    for dz in (.067,1.643,h):
        box(b,9,STEEL,.0,.0,z+dz,reveal,.078,.061)
    for j in range(3):
        x0=reveal*(j/3-.5)+.027
        x1=x0+reveal/3-.046
        # Surviving safety glass, triangular shards and an empty sash.
        if (k+j)%4:
            d.face(70,ENAMEL,[(x0,.0,z+1.663),(x1,.0,z+1.663),(x1,.0,z+h-.023),
                (x0,.0,z+h-.023)],normal=(0,-1,0))
        x2=u(x0,x1)
        d.face(70,WAX,[(x0,.0,z+.082),(x1,.0,z+.082),(x2,.0,z+u(.091,1.023))],normal=(0,-1,0))
    if ruined or k in (0,2,7):
        for j in range(1+k%3):
            x=u(.44,.781)*reveal
            b.beam(4,tint(BARK,u(.71,1.181)),(-x,-.169,z+u(.27,1.91)),(x,-.191-j*.061,z+u(.37,2.023)),.071,.261)
    if k in (1,5,6):
        decay.sag(d,9,CABLE,(-w*.5,-.316,H-.41),(w*.5,-.387,H-.75),1.172 if k==5 else .439,.023)
    for j in range(5):
        dx=-w*.5+u(.254,.57)
        z1=u(.368,H-.498)
        d.face(1,RUBBLE,[(dx,-.202,z1-.067),(dx+.093,-.202,z1+.181),(dx+.392,-.201,z1)],normal=(0,-1,0))
    return g,b,d

def outside(s):
    for floor in range(3):
        for row,(x,y,n,w,a) in enumerate([(.0,ENTRANCE,15,BAY,.0),(.0,REAR,15,BAY,pi),
                (-SIDE,(ENTRANCE+REAR)*.5,9,REPEAT,-pi*.5),(SIDE,(ENTRANCE+REAR)*.5,9,REPEAT,pi*.5)]):
            origin=s.sub(x,y,H*floor,a)
            for i in range(-n//2+1,n//2+1):
                if row==0 and not floor and abs(i)<2:continue
                t=origin.sub(w*i,.0)
                k=(3121+floor*17+row*311+i*247+i*i*11+int(cos(i*.642+row*3.24)*37))%12
                if (row==0 and floor==2 and i in (-7,-6,-5)) or (row==2 and floor==2 and i>2):
                    g,b=Mesh(),Mesh()
                    decay.ruin(g,b,.0,.0,w,.0,.92+.54*cos(i),(-1)**i,np.random.default_rng(528+i))
                    t.put(g,10,True);t.put(b,1)
                else:
                    g,b,d=bay(w,k)
                    t.put(g,10,True);t.put(b,11);t.put(d,1)
                    if k in (1,3,4):t.sub(-.672,-.31,2.691).put(decay.hanging(k%6),1)
    for x in (-22.61,-12.41,9.47,21.413):
        g=Mesh()
        p=(x,ENTRANCE-.451,3*H+.12)
        q=(x+.16*sin(x),ENTRANCE-.438,3.14)
        tube(g,9,RUST,p,q,.073,8)
        tube(g,9,RUST,q,(q[0]+.44,q[1]-.53,1.741),.071,7)
        for j in range(3):tube(g,9,CHAR,(x,ENTRANCE-.462,3.6+j*3.691),(x,ENTRANCE-.462,3.721+j*3.691),.106,7)
        s.put(g,11)

def slab(s,j):
    g,b=Mesh(),Mesh()
    def lay(a,d,left,right):
        if d<=a or right<=left:return
        cap(g,0,FOUNDATION if j==3 else PEEL,.5*(left+right),.5*(a+d),-.192,right-left+.012,d-a+.012,.192)
    if not j:
        lay(ENTRANCE,-4.,-SIDE,SIDE);lay(4.,REAR,-SIDE,SIDE)
        lay(-4.,4.,-SIDE,-2.);lay(-4.,4.,2.,SIDE)
    else:
        # An open central lobby, the movement joints around the stair core,
        # and a genuine missing roof section over the western treatment hall.
        left=-SIDE if j<3 else -16.71
        lay(ENTRANCE,-16.,left,SIDE)
        lay(-16.,-8.,left,-3.761);lay(-16.,-8.,3.761,SIDE)
        if j==3:lay(-16.,-8.,-3.761,3.761)
        y0,y1=DEPTH-4.731,DEPTH+4.731
        lay(-8.,y0,left,SIDE)
        lay(y0,y1,left,STAIR-2.112)
        lay(y0,y1,STAIR+2.112,SIDE)
        lay(y1,REAR,left,SIDE)
        if j<3:
            for side in (-1,1):
                x=side*3.78
                for i in range(12):cap(g,9,RUST,x,-15.96+.716*i,.0,.047,.073,1.046)
                for z in (.413,1.054):box(g,9,STEEL,x,-12.,z,.056,8.041,.073)
            for y in (-15.974,-7.991):
                for i in range(12):cap(g,9,RUST,-3.649+.661*i,y,.0,.056,.067,1.044)
                for z in (.397,1.041):box(g,9,ALGAE,.0,y,z,7.436,.064,.078)
        if j==3:
            for i in range(13):
                y=-17.91+i*2.736
                gap=.81+sin(i*3.127+.33)*.639
                g.beam(0,ASH,(-16.61,y,-.147),(-16.91-gap*4.,y+.421,-.219-.391*sin(i)),.283,.342)
                for h in (.0,.091):
                    b.beam(9,RUST,(-16.66,y+h,-.084),(-18.36-gap*4.,y+.429+h,-.478-.611*sin(i)),.023,.029)
    s.put(g,10,True);s.put(b,11)

def front(s):
    t=s.sub(.0,ENTRANCE)
    g,b,d=Mesh(),Mesh(),Mesh()
    for a in (-1,1):
        cap(g,1,MINERAL,3.662*a,.0,.0,3.656,.349,H)
        box(b,53,ASH,3.574*a,-.171,1.184,3.111,.16,2.349)
        cap(g,53,PEEL,a*1.869,.0,.0,.224,.553,3.164)
        for x in (a*5.12,a*2.217):
            cap(g,0,PEEL,x,-4.39,-.219,.371,.462,3.947)
            cap(b,1,ASH,x,-4.39,-.194,.652,.696,.914)
            cap(b,53,MINERAL,x,-4.39,3.091,.593,.589,.351)
            for j in range(5):
                y=-4.632
                v=.974+.432*j
                b.face(36,RUBBLE,[(x-.083,y,v),(x+.113,y,v+.051),(x+.027,y,v-.422)],normal=(0,-1,0))
        for k,z in enumerate((3.712,7.338,10.882)):
            dec=-.11 if not k else -.392
            box(b,53,PEEL,5.366*a,dec,z,.481,.341,1.38)
        # Broken jambs and remains of double leaves, safely outside the walk.
        door=t.sub(a*1.79,-.303,.0,a*.947)
        u=Mesh()
        dx=-a*.754
        box(u,9,ENAMEL,dx,.0,.471,1.529,.116,.963)
        decay.openframe(u,dx,.0,.949,1.477,1.609,2)
        box(u,9,OXIDE,dx,.0,2.61,1.561,.133,.102)
        for v in (.541,.947):
            tube(u,9,CHAR,(-1.263*a,-.071,v),(-1.263*a,-.249,v),.032,6)
        tube(u,9,RUST,(-1.263*a,-.236,.517),(-1.263*a,-.236,1.019),.033,7)
        door.put(u,10,True)
    cap(g,53,MORTAR,.0,.0,2.991,3.811,.374,H-2.931)
    box(g,53,MINERAL,.0,-2.493,3.584,11.747,5.673,.28)
    box(b,0,STALE,.0,-5.239,3.522,12.011,.32,.578)
    box(b,9,RUST,.0,-5.452,3.774,12.096,.163,.109)
    cross(b,-4.786,-5.563,4.576,.784,CARMINE)
    # A raised, corroded letter board with one end off its bearing.
    box(b,9,STEEL,.0,-5.181,4.38,8.071,.147,1.273)
    for x in (-3.76,-2.98,-1.841,1.873,2.798,3.687):
        b.beam(9,RUST,(x,-5.127,4.941),(x,-3.448,3.731),.079,.061,(1,0,0))
    for k,letter in enumerate('松岭疗养院'):
        # One square tile per original letter, without rotating the text
        # as would be appropriate for a long vertical shop sign.
        tile=t.sub(2.683-k*1.36,-5.373,4.419 if k!=3 else 4.139,-.092 if k==3 else .0)
        board=Mesh()
        box(board,9,OXIDE,.0,.0,.0,1.218,.152,1.291)
        tile.scene.atlas.label(board,letter,(.0,-.081,.0),1.157,1.207,'#313d3c','#d9cea4',
                                style='square')
        tile.put(board,11)
    named(t.sub(.0,-5.462,3.432),'门 诊 部    /    旧 住 院 楼',5.884,.601,'#283c35','#ceccab',frame=RUST)
    named(t.sub(-3.601,-.294,1.568),'危 房  禁 入',1.313,.622,'#662519',second='UNSAFE',frame=RUST)
    named(t.sub(3.311,-.338,1.694),'松 岭    1953',1.436,.583,'#514831',second='SANATORIUM',frame=RUST)
    for j in range(7):
        z=.19+.401*j
        d.beam(9,RUST,(-3.681,-.262,z),(-3.718,-.273,z+.237),.019,.019)
    for i in range(6):
        x=-4.7+i*1.917
        decay.sag(d,9,CABLE,(x,-5.138,3.313),(x+1.171,-3.491,3.303),.446+.427*sin(i*.714))
        t.sub(x,-2.11,3.303).put(luminaire(i,i==3),1)
    t.put(g,10,True);t.put(b,11);t.put(d,1)
    # A broken ambulance turn-out, with a continuous line for the patient path.
    rng=np.random.default_rng(5828)
    g=Mesh()
    for j in range(8):
        for i in range(-4,5):
            if abs(i)>1 and rng.random()<.126:continue
            c=tint(MINERAL,rng.uniform(.66,1.071))
            z=rng.uniform(-.031,.013)
            x=i*1.738
            y=-1.073-j*2.084
            box(g,60,c,x,y,z-.163,1.716,2.058,.103)
            if abs(i)>1 and rng.random()<.4:
                t.sub(x,y+1.016,-.087,rng.uniform(.0,3.14)).put(decay.trail((i+j)%9),1)
    t.put(g,11)
    for x,y in ((-3.144,-3.676),(-2.12,-6.369),(6.422,-7.411),(3.041,-.631),(7.537,-1.041)):
        t.sub(x,y,-.037,x*.74).put(decay.broken(int(abs(x)*11)%7,.976),1)
    trace(t,'sanatorium_arrival',[(.0,-17.428,-.046),(.0,-4.61,-.042),(.0,-.47,-.052),(.0,.0,.072),
        (.0,1.677,.031),(-.958,4.761,.031),(-.958,11.89,.031)])

def upperstairs(s):
    # Two equal return flights separated by a thin iron newel. The holes
    # extend over the landings. Each landing is filled exactly once.
    t=s.sub(STAIR,DEPTH)
    g,b=Mesh(),Mesh()
    climb=H/22
    run=.32
    for side in (-1,1):
        x=side*2.151
        cap(g,53,MINERAL,x,.0,.0,.193,9.641,H*3.0)
        for j in range(3):
            cap(b,59,tint(ENAMEL,1.414),x*.948,.0,H*j,.037,9.51,1.42)
            cap(b,9,CABLE,x*.942,.0,H*j+.11,.029,9.51,.133)
    cap(g,53,ASH,.0,4.802,.0,4.435,.22,H*3.0)
    for j in range(3):
        z=j*H
        if j:
            cap(g,0,ASH,.0,-3.239,z-.173,4.227,3.016,.173)
        cap(g,0,TILE,.0,3.24,z+H*.5-.171,4.217,3.031,.171)
        route=[(-1.,-5.991,z+.028)]
        for q in range(2):
            side=(-1)**q
            x=-side*1.021
            low=z+.5*H*q
            high=low+H*.5
            route.extend([(x,-3.18*side,low+.028),(x,-1.76*side,low+.028),(x,1.76*side,high+.027),(x,3.18*side,high+.028)])
            for n in range(11):
                y=side*(n-5)*run
                top=low+(n+1)*climb
                cap(g,0,tint(PEEL,.88+.125*cos(n*1.761+j)),x,y,top-.246,2.05,run+.006,.246)
                box(b,59,STALE,x,y-side*.131,top+.003,2.031,.049,.008)
                box(b,9,OXIDE,x,y-side*.159,top-.013,2.041,.031,.027)
                for r in (.096,1.913):
                    cap(g,9,RUST,-r*side,y,top,.043,.046,.981)
            for r in (.096,1.913):
                for d in (.926,.389):
                    tube(g,9,MILD if d>.5 else OXIDE,(-r*side,-side*1.781,low+d+.061),
                         (-r*side,side*1.781,high+d+.061),.043 if d>.5 else .028,7)
        trace(t,'manor_up%d'%j,route)
        trace(t,'manor_down%d'%j,route[::-1])
        named(t.sub(.0,4.631,z+3.321),'0%d  /  %s'%(j+1,('旧门诊','住院部','楼顶')[j]),1.687,.412,'#34352e',frame=RUST)
        t.sub(.0,3.866,z+4.719).put(luminaire(j,not j),1)
    cap(g,0,ASH,.0,-3.239,3*H-.173,4.227,3.016,.173)
    # The penthouse roof is gone. Short remnants of the guarding follow
    # the stair curb. Leave only the last return open on the south side.
    for i in (-1,1):
        box(g,1,RUBBLE,2.082*i,.0,3*H+.56,.273,9.594,1.132)
    box(g,1,RUBBLE,.0,4.688,3*H+.573,4.291,.301,1.173)
    box(g,9,RUST,-1.021,-1.812,3*H+1.061,1.988,.08,.079)
    for j in range(5):cap(g,9,RUST,-1.961+.451*j,-1.811,3*H,.06,.067,1.064)
    t.put(g,10,True);t.put(b,1)
    s.scene.stats['upper_stair_treads']=66

@lru_cache(maxsize=12)
def dividing(w,k):
    # Reused dado panelling. Real reveals allow a stretcher through,
    # panels have damaged edges, grubby paint and cracked fanlights.
    g,d=Mesh(),Mesh()
    rng=np.random.default_rng(378+11*k)
    for a in (-1,1):
        x=(w+2.138)*.25*a
        span=w*.5-1.069
        cap(g,53,PEEL,x,.0,.0,span+.021,.193,H-.06)
        for face in (-1,1):
            box(d,59,STALE,x,face*.099,.696,span,.028,1.369)
            box(d,4,ENAMEL,x,face*.13,1.356,span,.074,.066)
            box(d,9,CHAR,x,face*.121,.079,span,.067,.148)
            for j in range(8):
                u=x+rng.uniform(-.43,.44)*span
                v=rng.uniform(.261,1.313)
                y=face*.125
                d.face(36,MOULD,[(u,y,v),(u+.046,y,v+.12),(u+.124,y,v-.211)],normal=(0,face,0))
        cap(g,4,BARK,a*1.062,.0,.0,.139,.271,2.783)
    cap(g,53,ASH,.0,.0,2.79,2.221,.222,H-2.788)
    box(g,4,ENAMEL,.0,.0,2.362,2.176,.226,.096)
    decay.openframe(d,.0,.0,2.436,2.024,.33,5)
    if k%3:
        box(d,9,RUST,-1.018,.423,1.11,.086,.841,2.171)
        box(d,9,STALE,-.972,.444,1.134,.017,.646,1.741)
        box(d,9,CABLE,-.889,.742,.983,.152,.043,.077)
    return g,d

@lru_cache(maxsize=4)
def bench(k=0):
    g,b=Mesh(),Mesh()
    for a in (-1,1):
        for j in (-1,1):cap(g,9,RUST,a*.91,j*.18,.0,.04,.046,.46)
        g.beam(9,OXIDE,(a*.91,.184,.398),(a*.91,.331,1.013),.043,.049)
    for i in range(5):
        if not(i==3 and k==1):box(g,4,WORN,.0,.089*(i-2),.457,2.224,.078,.061)
    for j in range(3):
        box(g,4,tint(ENAMEL,.88+j*.127),.0,.24+.021*j,.67+.137*j,2.247,.06,.118)
        for a in (-1,1):box(b,9,RUST,a*.912,.204+.021*j,.672+.137*j,.028,.019,.027)
    return g,b

def intake(s):
    g,b=Mesh(),Mesh()
    for side in (-1,1):
        for j in range(4):
            t=s.sub(side*6.151,-15.381+j*2.088,.0,.161*(j%2)+.139*side)
            one,two=bench((j+side)%2)
            t.put(one,10,True);t.put(two,1)
        cap(g,1,MINERAL,4.118*side,-8.221,.0,.44,.421,H)
        cap(g,0,ASH,4.118*side,-8.221,.0,.637,.631,.797)
        cap(g,0,PEEL,4.118*side,-8.221,H-.623,.583,.601,.539)
    # Narrow registration grille and partially emptied prescription bins.
    box(g,4,BARK,5.38,-3.936,.516,5.407,.73,1.041)
    box(g,22,PEEL,5.38,-3.936,1.076,5.566,.934,.113)
    for j in range(4):
        x=2.768+j*1.759
        cap(b,9,RUST,x,-3.817,1.079,.071,.089,1.783)
        if j!=3:
            for u in range(16):
                k=x+.126+u*.101
                z=1.656 if 4<u<12 else 1.126
                cap(b,9,OXIDE,k,-3.843,z,.021,.032,2.611-z)
            box(b,9,CABLE,x+.841,-3.843,2.637,1.757,.069,.093)
            box(b,59,CANVAS,x+.823,-4.13,1.152,.432,.347,.043)
    s.put(g,10,True);s.put(b,1)
    named(s.sub(5.339,-3.911,2.863),'挂号    取药',3.248,.411,'#324d44',second='REGISTRATION',frame=OXIDE)
    for j in range(4):dispensary(s.sub(3.34+j*1.234,-.742),j+4)
    # Clutter near the basement stairs is pushed against the returned wall.
    bed(s.sub(-3.153,-2.611,.0,.126),3)
    drip(s.sub(-3.87,-3.373))
    trolley(s.sub(-3.317,-.911,.0,.712),1)
    named(s.sub(-2.953,-4.263,1.481),'↓ 地下通道',1.286,.422,'#381e16',frame=RUST)
    b=Mesh()
    cap(b,4,CHAR,-2.951,-4.138,.0,.093,.082,1.427)
    s.put(b,1)
    s.sub(.0,-4.23,3.236).put(luminaire(2),1)
    sound(s,'Tin',.713,-13.422,2.467,21.,.147,2.,gap=(28.,46.),pitch=.812)

def wing(t,k,floor,sign):
    # An east and a west pavilion off the cross-hall. Three window bays
    # per room. Original drip stands, privacy rails and morphine safes.
    g,d=dividing(9.,k%4)
    t.put(g,10,True);t.put(d,1)
    named(t.sub(1.937,-.142,1.878),sign,1.293,.417,'#253f39' if k%2 else '#37332c',
          second='%d%02d'%(floor+1,k+1),frame=RUST)
    g,d=Mesh(),Mesh()
    for a in (-1,1):
        x=a*4.478
        cap(g,53,ASH,x,4.511,.0,.113,9.066,H)
        box(d,59,MILD,x*.981,4.528,.72,.094,8.974,1.411)
        box(d,9,CHAR,x*.97,4.511,.041,.039,9.044,.083)
    for side in (-1,1):
        tube(d,9,OXIDE,(side*3.437,.052,3.208),(side*3.437,9.241,3.208),.047,7)
        for i in range(4):
            box(d,9,CABLE,side*3.437,1.446+2.267*i,3.262,.19,.071,.35)
    t.put(g,10,True);t.put(d,1)
    if k in (1,3) and not floor:
        wash(t.sub(2.932,8.511))
        for n in range(3):dispensary(t.sub(-2.974+n*1.164,8.546,.0,.0),n)
        trolley(t.sub(-2.814,3.786,.0,-.381),k%2)
        bed(t.sub(2.831,4.314,.0,.479),k+2)
        partition(t.sub(2.331,2.513,.0,-.063),k)
    else:
        for j in range(2):
            for side in (-1,1):
                seed=13*floor+j+3*k+int(side)
                y=2.386+4.346*j
                if (seed%11==1 or (floor==2 and k==0 and side>0)):
                    t.sub(2.761*side,y).put(decay.broken(seed%7,1.12),1)
                    continue
                bed(t.sub(2.896*side,y,.0,-side*1.571+.137*cos(seed)),seed)
                t.scene.stats['convalescent_beds']+=1
                if seed%5==0:drip(t.sub(1.718*side,y-.836))
                if seed%3==2:trolley(t.sub(3.611*side,y+1.067,.0,.37),seed%2)
            if (k+j+floor)%2:partition(t.sub(-2.809,y+.94),k+j)
        if k%3:dispensary(t.sub(-1.643,8.509),k)
    for j in range(2):
        if floor!=2 or k not in (0,4):t.sub(.0,2.831+j*4.086,3.346).put(luminaire(k,not (k+j+floor)%4),1)
        t.sub((-1)**(k+j)*2.84,.762+4.253*j,.006,j*.781).put(decay.broken((k+j)%7,.62),1)
    trace(t,'infirmary_room%d_%d'%(floor,k),[(.0,-1.612,.026),(.0,.448,.021),(.0,6.103,.024)])


def inside(s,j):
    frontnames=[('锅炉房','门诊室','观察室','理疗室'),('西病房','输液室','康复室','东病房'),('旧病房','北病房','值班室','护士站')][j]
    backnames=[('留观室','配药室','换药室','检验室'),('一病区','二病区','三病区','四病区'),('五病区','六病区','七病区','八病区')][j]
    for i,x in enumerate((-22.5,-13.5,-4.5,4.5)):
        wing(s.sub(x,6.959),i,j,backnames[i])
    for i,x in enumerate((-22.5,-13.5,13.5,22.5)):
        wing(s.sub(x,-8.969,.0,pi),4+i,j,frontnames[i])
    # East stair hall, central aisle to the north wards and open loggia
    # floor on the rain side. Wall paint is pulled back from the jambs.
    rng=np.random.default_rng(42186+j)
    u=rng.uniform
    g,b=Mesh(),Mesh()
    for i in range(8):
        x=-25.124+i*7.173
        y=-1.279
        if abs(x)<5.61 or x>15.:continue
        cap(g,53,MINERAL,x,y,.0,.432,.419,H)
        cap(b,59,ENAMEL,x,y,.0,.461,.468,1.338)
        box(b,0,ASH,x,y,3.283,.741,.741,.463)
        tube(b,9,OXIDE,(x-.336,y,.0),(x-.331,y,3.478),.046,6)
    for x in (-23.611,-13.291,-5.083,.0,6.291,12.166,19.117,24.551):
        if j==2 and x<-16.71:continue
        s.sub(x,-6.531,3.437).put(luminaire(int(abs(x))%12,x in (-5.083,12.166)),1)
        s.sub(x,5.318,3.437).put(luminaire(int(abs(x))%12,x in (.0,6.291)),1)
        decay.sag(b,9,CABLE,(x-2.74,-6.829,3.457),(x+2.81,-6.831,3.423),u(.166,.771))
        x1=x+.227
        for z in (3.252,3.322):
            tube(b,9,OXIDE,(x1-2.667,-7.941,z),(x1+2.666,-7.941,z),.043,6)
        box(b,9,CHAR,x,-7.933,3.369,.073,.201,.357)
    for y in (.217,3.213,6.164):
        t=s.sub(-25.938,y,.0,1.543)
        if j==2:
            t.put(decay.broken(int(y)%5,1.16),1)
            t.sub(.0,.0,.037).put(decay.trail(int(y)),1)
        else:
            one,two=bench(j)
            t.put(one,10,True);t.put(two,1)
    # Remnants of the old hydrotherapy bathhouse on the east side.
    for i in range(4):
        x=11.714+i*3.961
        y=12.144
        cap(g,1,ASH,x,15.541,.0,.481,.48,H)
        cap(g,22,STALE,x,y,.0,1.436,2.713,.411)
        for a in (-1,1):
            box(g,22,PEEL,x+.649*a,y,.587,.147,2.631,.433)
            box(g,22,PEEL,x,y+1.246*a,.576,1.349,.141,.45)
        if i%2==j%2:patchtop(b,72,WATER,x,y,.673,1.24,2.411)
        tube(b,9,RUST,(x-.472,y+1.348,.214),(x-.472,y+1.443,1.166),.034,8)
        tube(b,9,RUST,(x-.472,y+1.443,1.166),(x-.351,y+.961,1.108),.036,7)
        box(b,9,OXIDE,x-.47,y+1.39,1.214,.211,.047,.029)
        if i!=3:partition(s.sub(x+1.569,y-1.037),i+j)
    for i in range(47):
        x,y=u(-26.,26.),u(-8.66,6.73)
        if (abs(x)<3.6 or abs(x-STAIR)<3.15) and y>-5.:continue
        t=s.sub(x,y,.012,u(.0,6.28))
        t.put(decay.broken((i+j)%7,.52 if i%3 else .82),1)
        if i%5==0:t.put(decay.trail(i%8),3)
    for y in (-4.45,2.55,7.85):
        x=25.511
        trolley(s.sub(x,y,.0,u(.0,1.57)),1)
        s.sub(x-.89,y,.0).put(decay.broken(int(abs(x+y))%5,.62),1)
    if j==0:intake(s)
    else:
        for t0 in (-5.739,5.749):
            for i in range(2):
                one,two=bench(i)
                r=s.sub(t0,-13.143+2.987*i,.0,pi*.5*(1 if t0<0 else -1))
                r.put(one,10,True);r.put(two,1)
        bed(s.sub(-5.994,1.479,.0,.813),j+1)
        drip(s.sub(-4.6,1.871))
        trolley(s.sub(3.136,-2.411,.0,.847),0)
    s.put(g,10,True);s.put(b,1)
    trace(s,'infirmary_front%d'%j,[(-23.45,-6.012,.026),(23.149,-6.012,.026)])
    trace(s,'infirmary_back%d'%j,[(-22.552,5.372,.023),(13.259,5.372,.024)])
    trace(s,'infirmary_east%d'%j,[(STAIR-1.,-5.994,.025),(STAIR-1.,-2.515,.034),(STAIR+1.,-2.515,.034)])
    trace(s,'infirmary_join%d'%j,[(-7.891,-6.013,.026),(-7.891,5.338,.022)])
    trace(s,'hydrotherapy%d'%j,[(12.832,5.372,.027),(12.839,9.326,.021),(24.681,9.376,.028)])
    sound(s,'Seep',23.893,11.475,1.233,12.,.157,2.,pitch=.89+.097*j)
    sound(s,'Tin',-21.19,-7.37,2.442,19.,.173,3.,gap=(24.,57.),pitch=.702+.082*j)

def hospital(p):
    s=survey(p).sub(.0,.0,PLANE)
    outside(s)
    front(s)
    upperstairs(s)
    for j in range(4):
        k=s.sub(.0,.0,H*j)
        slab(k,j)
        if j<3:inside(k,j)
    roof=s.sub(.0,.0,H*3.)
    g,d=Mesh(),Mesh()
    for x in (-12.772,1.104,24.241):
        cap(g,1,RUBBLE,x,11.721,.0,1.414,1.941,2.641)
        box(g,53,PEEL,x,11.721,2.58,1.688,2.143,.184)
        for y in (11.298,12.131):
            tube(d,9,OXIDE,(x,y,2.612),(x+.018,y+.031,3.237),.233,8)
            tube(d,9,CHAR,(x+.018,y+.031,3.226),(x+.018,y+.031,3.25),.181,8)
    for side in (-1,1):
        box(g,53,ASH,5.104,(REAR if side>0 else ENTRANCE),.412,43.741,.317,.894)
    box(g,1,MINERAL,SIDE,-.93,.43,.367,34.141,.887)
    for i in range(13):
        y=-16.326+2.74*i
        t=roof.sub(-16.338,y,.0)
        t.put(decay.broken(i%7,1.01),1)
        if i%3!=2:
            cap(g,9,RUST,-16.691,y,.0,.071,.079,1.123)
            d.beam(9,RUST,(-16.691,y,1.047),(-16.652,y+2.659,.994),.076,.062,(1,0,0))
    roof.put(g,10,True);roof.put(d,1)
    trace(roof,'infirmary_roof',[(STAIR+1.,-2.531,.021),(STAIR+1.,-7.184,.027),(-13.,-7.159,.027)])
    footprint(s,.0,(ENTRANCE+REAR)*.5,2*SIDE,REAR-ENTRANCE,.0,1,1)
    footprint(s,.0,-11.873,2.442,14.473,2,1,1)
    p.stats['infirmary_floors']=3
    p.stats['infirmary_rooms']=24
