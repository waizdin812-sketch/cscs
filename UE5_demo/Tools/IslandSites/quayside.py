"""Lanwan exterior studies. Coordinates in facade space, metres."""
from structures import (Mesh, box, beam, tube, rings, extrude, rails, pi, sin, cos,
                        cream, porcelain, chalk, sand, cement, slate, steel, ink,
                        brick, clay, brass, timber, sage, bay, ochre, teal, charcoal,
                        signal, nickel, pane, rubber, salt, ivory, np)
from estate import ROOM


def hall(b,title,w,d,h,colour,opening=4):
    b.cover('floor',0,0,0,w,d,2,cement,ROOM)
    m=Mesh()
    a=w/2
    y=-d/2
    air=title=='北湾机场'
    port=title.endswith('港')
    station=title=='涧口站'
    hangar=title in ('机库','维修库','体育馆')
    campus=title in ('南埠学校','图书馆','食堂')
    mil=not (port or air or campus or station or hangar)
    accent=ink if air else (teal if '西南' in title else clay) if port else brick if station or campus else sage
    wall=cream if campus or station else sand if mil else porcelain
    def part(c,x,v,z,l,t,k,mat=20):
        box(m,mat,c,x,v,z,l,t,k)
    def slope(x0,z0,x1,z1,front,back,t,c,mat=20):
        extrude(m,mat,c,[(x0,front,z0),(x1,front,z1),(x1,back,z1),(x0,back,z0)],(0,0,t))
    # Open clerestories, deep jambs and paired courses above a stone plinth.
    for s in (-1,1):
        part(wall,s*a,0,h/2,.32,d,h,2)
        part(slate,s*a,0,.38,.48,d,.76,1)
    for v in (y,-y):
        gap=opening/2 if v<0 else 0
        stop=a
        n=max(1,round((stop-gap)/(5.6 if campus else 4.4)))
        span=(stop-gap)/n
        sill=.94 if campus or mil else .36
        crown=h-(1.4 if mil else .75)
        if gap:
            part(accent,0,v,(h+3.6)/2,opening,.4,h-3.6,2)
        for s in (-1,1):
            part(slate,s*(a+gap)/2,v,sill/2,a-gap,.5,sill,1)
            part(wall,s*(a+gap)/2,v,(h+crown)/2,a-gap,.42,h-crown,2)
            for i in range(n):
                x=s*(gap+(i+.5)*span)
                pier=.92 if campus or mil else .38
                part(accent,x+s*(span-pier)/2,v,h/2,pier,.72,h,0 if campus or station else 2)
                u=x-s*pier/2
                if hangar:
                    part(steel,u,v,h/2,span-pier,.22,h,7)
                    for dx in np.arange(.15,span-pier,.45):
                        part(nickel,u+dx-(span-pier)/2,v,.5*h,.06,.32,h)
                    continue
                part(chalk,u,v,sill,span-pier,.64,.12)
                part(ink,u,v,crown-.84,span-pier,.23,.1)
                for k in (-1,0,1):
                    cx=u+k*(span-pier)/3
                    part(steel,cx-(span-pier)/6,v,(crown+sill)/2,.073,.24,crown-sill)
                    part(bay if k else pane,cx,v,crown-.42,(span-pier)/3,.08,.78)
                    if k!=0 or air:
                        part(pane,cx,v,(sill+crown-.85)/2,(span-pier)/3,.06,crown-sill-.85)
                if air or port:
                    part(steel,u,v,3.1,span-pier,.24,.1)
    if hangar:
        # Segmental clear-span steel shed with exposed bowstring ribs.
        xx=np.linspace(-a-.8,a+.8,25)
        rise=lambda x:h+.35*a*(1-(x/(a+.8))**2)
        for l,r in zip(xx,xx[1:]):
            slope(l,rise(l),r,rise(r),y-1,-y+1,.24,salt)
            for v in (y,-y):
                extrude(m,7,steel,[(l,v,h-.1),(r,v,h-.1),(r,v,rise(r)),(l,v,rise(l))],(0,.2,0))
                beam(m,20,ink,(l,v-.32,rise(l)),(r,v-.32,rise(r)),.4,.54)
        for s in (-1,1):
            for i in range(8):
                part(ochre if i%2 else charcoal,s*(opening/2+.28),y-.45,.27+i*.54,.55,.35,.54)
    elif air:
        # Asymmetrical wing with a lifted leading edge, V piers and sun fins.
        profile=[(y-10,h+3.8),(y-6,h+1.9),(y,h+.25),(0,h),(-y+2,h+2)]
        for (v,z),(v1,z1) in zip(profile,profile[1:]):
            extrude(m,20,porcelain,[(-a-2,v,z),(a+2,v,z),(a+2,v1,z1),(-a-2,v1,z1)],(0,0,.52))
        for x in range(-54,55,12):
            for s in (-1,1):
                beam(m,20,chalk,(x,y-5,.1),(x+s*4,y-7,h+2.5),.55,.55)
            beam(m,20,ink,(x,y-10,h+3.6),(x,y,h-.3),.24,.4)
        for x in range(-66,67,2):
            if abs(x)>6:part(nickel,x,y-.68,5.7,.12,1.55,5.5)
        part(ink,0,y-10,h+3.73,w+4,.28,.34)
    elif station or campus:
        g=10 if station else 7
        for s in (-1,1):
            slope(s*(a+1),h,0,h+3,y-1,-y+1,.34,slate,3)
            for v in (y,-y):
                extrude(m,2,cream,[(0,v,h+3),(s*a,v,h),(0,v,h-.15)],(0,.26,0))
            slope(s*g,h+.3,0,h+4.2,y-4,y+3,.44,brick,3)
            for x in np.arange(g-1,a,6):
                part(brick,s*x,y-3.16,1.96,.59,.65,3.92,0)
                part(cream,s*x,y-3.16,.48,.87,.91,.96,1)
                beam(m,4,timber,(s*x,y-3.16,2.8),(s*(x-1.25),y-3.16,3.96),.18,.22)
        part(cream,0,y-1.7,4,w+1,3.8,.27)
        part(accent,0,y-3.59,3.96,w+1,.15,.38)
        part(brick,0,y-3.25,(h+4)/2,2*g,.54,h-4,0)
        extrude(m,0,brick,[(-g,y-3.5,h),(g,y-3.5,h),(0,y-3.5,h+4.2)],(0,.48,0))
        if station:
            z=h+.6
            for c,r,v in [(brass,2.03,-3.7),(ivory,1.83,-3.83)]:
                tube(m,20,c,(0,y+v,z),(0,y+v+.14,z),r,48)
            for i in range(12):
                t=i*pi/6
                beam(m,20,ink,(1.4*cos(t),y-3.88,z+1.4*sin(t)),(1.7*cos(t),y-3.88,z+1.7*sin(t)),.11,.09)
            for dx,dz in [(-.83,.56),(1.15,.75)]:
                beam(m,20,ink,(0,y-3.91,z),(dx,y-3.91,z+dz),.13,.1)
        else:
            for x in range(-4,5):
                part(cream,x,y-3.58,h+.35,.48,.23,1.1)
    elif port:
        for left,right in zip([-33,-11,11],[-11,11,33]):
            for i in range(10):
                x=left+i*2.2
                z=lambda u:h+3.6*sin(pi*(u-left)/22)
                slope(x,z(x),x+2.2,z(x+2.2),y-5,-y+2,.29,porcelain)
                beam(m,20,accent,(x,y-5,z(x)),(x+2.2,y-5,z(x+2.2)),.39,.48)
        for x in (-33,-11,11,33):
            tube(m,20,accent,(x,y-4,0),(x,y-4,h+.2),.31)
            for s in (-1,1):
                beam(m,20,steel,(x,y-4,h-3),(x+3*s,y-4,h+.94),.18,.2)
        for s in (-1,1):
            rails(m,(s*5,y-3,0),(s*31,y-3,0),cap=timber)
    else:
        part(slate,0,0,h,w+1.4,d+1.6,.48)
        part(sage,0,y-.68,h-.5,w+1,.23,.54)
        if title=='值勤楼':
            part(sage,-13,1,h+2.3,9,10,4.6,2)
            part(charcoal,-13,1,h+5.4,10,11,1.8)
            part(chalk,-13,1,h+6.5,11,12,.36)
            for dx in (-3,0,3):
                tube(m,20,steel,(-13+dx,1,h+6.5),(-13+dx,1,h+14-abs(dx)),.1)
            rails(m,(-18,-4.8,h+6.7),(-8,-4.8,h+6.7))
    if not (station or campus or hangar):
        part(accent,0,y-2,3.85,opening+5,4.5,.35)
        for s in (-1,1):
            part(steel,s*(opening/2+.7),y-3.6,1.9,.28,.28,3.8)
    if title=='体育馆':
        for side in (-1,1):
            for v in range(-28,29,4):
                part(chalk,side*(a+.24),v,5.5,.45,.36,11)
                part(bay,side*(a+.18),v+1.65,7.6,.14,2.95,3.9)
                for z in (5.6,7.6,9.6):
                    part(nickel,side*(a+.29),v+1.65,z,.19,3,.12)
            part(brick,side*(a+.21),0,1.6,.18,d,2.8,0)
    if station or title=='南埠学校' or air or title=='值勤楼':
        forecourt(b,m,title,y,a)
    if station:
        platforms(m)
    if title=='值勤楼':
        checkpoint(m)
    if title=='南埠学校':
        goals(m)
    if port:
        for side in (-1,1):
            for x in range(5,96,6):
                part(ochre if x%4==1 else charcoal,x*side,-29.72,.12,5.96,.45,.24)
            for x in (23,43,63,83):
                lamp(m,x*side,-22)
    b.put(('facade',title),m)
    label=Mesh()
    # Looking into local +Y, UE camera right is local -X.
    width=min(9,w*.75)
    box(label,20,ink,0,0,0,width+.06,.1,1.12)
    uv=b.e.atlas.allocate(title,ratio=width/1.04)
    label.face(51,(1,1,1),[(-width/2,-.06,-.52),(width/2,-.06,-.52),
                           (width/2,-.06,.52),(-width/2,-.06,.52)],uv[[1,0,3,2]])
    b.put(('sign',title),label,0,y-(3.68 if station or campus else .56),5.08 if h>5 else 4.42,kind=14)
    b.leg(title,(0,y-3,.02),(0,0,.02))

def lamp(m,x,y):
    tube(m,20,slate,(x,y,0),(x,y,5.3),.086)
    tube(m,20,steel,(x,y,0),(x,y,.59),.185)
    beam(m,20,slate,(x,y,5.22),(x,y-.96,5.62),.1,.13)
    box(m,20,slate,x,y-1,5.6,.41,1.1,.12)
    box(m,20,ivory,x,y-1,5.51,.36,.91,.07)


def forecourt(b,m,title,y,a):
    from structures import bench
    travel=title in ('北湾机场','涧口站')
    band=ochre if travel else salt
    for side in (-1,1):
        # Flush paving, contrasting joints, slot drains and tactile approach.
        for x in np.arange(1,a,2):
            box(m,1,sand,x*side,y-7,.004,1.97,5.97,.008)
        for x in np.arange(3,a,1.5):
            box(m,20,slate,x*side,y-10,.009,1.48,.22,.018)
            for u in range(9):
                box(m,20,nickel,x*side+.15*(u-4),y-10,.024,.045,.213,.014)
        for x in (5,7,9):
            tube(m,20,slate,(x*side,y-9,0),(x*side,y-9,.85),.115)
            tube(m,20,band,(x*side,y-9,.62),(x*side,y-9,.76),.12)
        for x in range(12,int(a)-2,14):
            lamp(m,x*side,y-8.7)
            b.put('bench',bench,(x+1.75)*side,y-6,kind=18)
            for c,z,w,h in [(cement,.32,3.8,.64),(cream,.67,4,.13),(timber,.76,3.6,.06)]:
                box(m,1,c,(x-2)*side,y-7,z,w,1.4,h)
            for k in range(17):
                p=(x-2)*side+.19*(k-8)
                for j in range(5):
                    dx=.28*cos(2.4*j+k)
                    dy=.47*sin(2.4*j+k)
                    base=np.array([p,y-7,.78])
                    tip=base+[dx,dy,.32+.21*cos(k+j)]
                    beam(m,20,sage if j%2 else teal,base,tip,.096,.025)
        for z in (11,17):
            box(m,20,band,side*(a+3)/2,y-z,.017,a-3,.14,.024)
        for i in range(6):
            box(m,20,salt,side*(i+.5)*.54,y-14,.017,.32,4.7,.024)
    if travel:
        for x in (-16,-8,8,16):
            for v in (0,7):
                box(m,20,steel,x,v,2.5,.08,.08,5)
                box(m,20,ink,x,v-.09,2.36,2.7,.16,1.22)
                for k in range(5):
                    box(m,20,ochre,x-.2,v-.19,2.75-k*.18,1.89,.04,.045)
                box(m,20,teal,x,v,.63,2,.9,1.26)
                box(m,4,timber,x,v,1.3,2.18,1,.1)


def goals(m):
    for x in (-72,10):
        sign=-1 if x<0 else 1
        for y in (57.34,64.66):
            tube(m,20,salt,(x,y,0),(x,y,2.44),.065)
            beam(m,20,salt,(x,y,2.44),(x+sign*1.6,y,0),.044,.044)
        tube(m,20,salt,(x,57.34,2.44),(x,64.66,2.44),.065)
        for y in np.linspace(57.34,64.66,35):
            beam(m,20,chalk,(x,y,2.44),(x+sign*1.6,y,0),.014,.014)
        for k in range(12):
            u=x+sign*k*1.6/12
            z=2.44*(1-k/12)
            beam(m,20,chalk,(u,57.34,z),(u,64.66,z),.014,.014)
    for i in range(72):
        def at(k):return (-31+9.15*cos(k*pi/36),61+9.15*sin(k*pi/36),.026)
        beam(m,20,chalk,at(i),at(i+1),.023,.115)


def checkpoint(m):
    for s in (-1,1):
        x=s*6
        box(m,1,cement,x,-120,.42,1.1,5,.84)
        box(m,20,ochre,x,-121,1.3,.6,.7,1.15)
        for i in range(10):
            box(m,20,signal if i%2 else chalk,x,-121,2+i*.5,.18,.17,.5)
        for x in range(9,49,4):
            box(m,20,steel,x*s,-124,3.45,.08,.08,1.3)
            for k in range(5):
                box(m,20,nickel,(x+2)*s,-124,2.98+.21*k,4,.022,.022)
        for y in range(-115,-25,12):
            lamp(m,7*s,y)
            box(m,20,ochre,4.8*s,y,.013,.18,11.85,.026)


def platforms(m):
    for s in (-1,1):
        for y in range(3,84,6):
            box(m,20,ochre,56.5,y*s,.017,.44,5.95,.034)
        for y in range(4,69,8):
            for dx in (-4,4):
                beam(m,20,chalk,(48,y*s-4*s,3),(48+dx,y*s-4*s,4.91),.18,.25)
    for center in range(-44,45,22):
        for s in (-1,1):
            for i in range(1,6):
                y=center+s*(i*1.74-.09)
                for across in (-1,1):
                    x=60+across*1.55
                    box(m,20,ink,x,y,1.72,.18,.15,1.28)
                    box(m,20,ochre,x,y,1.02,.18,1.74,.065)
                    u=60+across*1.02
                    box(m,20,steel,u,y,.29,.11,.29,.58)
                    box(m,20,teal,u,y,.57,.75,1.58,.16)
                    box(m,20,bay,u+across*.36,y,.96,.13,1.58,.79)
                    tube(m,20,nickel,(u,y+.75,.68),(u,y+.75,2.94),.031)
            for x in (59.48,60.52):
                box(m,20,ivory,x,center+5*s,2.93,.23,9.9,.07)


def ship(e):
    from shipping import RIBS
    hull=Mesh()
    # Sheer at the bow, tumblehome below water and an unbroken boot stripe.
    def rib(x,w):
        rise=5*max(0,(x-76)/37)**2
        return [(x,-w,3.6+rise),(x,-w,2.9+rise),(x,-w,2.45+rise),
                (x,-w,.35),(x,-.94*w,-1.4),(x,-.72*w,-6),
                (x,.72*w,-6),(x,.94*w,-1.4),(x,w,.35),
                (x,w,2.45+rise),(x,w,2.9+rise),(x,w,3.6+rise)]
    sections=[rib(x,w) for x,w in RIBS]
    for p,q in zip(sections,sections[1:]):
        for i,c in enumerate([porcelain,ochre,ink,signal,ink,ink,ink,signal,ink,ochre,porcelain,timber]):
            j=(i+1)%12
            hull.face(4 if i==11 else 20,c,np.array([p[i],p[j],q[j],q[i]]))
    for k in (0,-1):
        for i in range(5):
            q=np.array(sections[k])[[i,i+1,10-i,11-i]]
            hull.face(20,ink,q[::-1] if k==0 else q)
    e.mobilepart(0,'hull',hull,solid=True)
    for level,(aft,bow,w) in enumerate([(-90,73,10),(-87,72,10),(-81,71,10),(-70,67,9),(-54,65,8)]):
        m=Mesh()
        # Build separate wraps for the glazing and apron. Rounded ends avoid a vertical box at the bow.
        def loop(r,z):
            return [(x+r*cos(t),r*sin(t),z) for x,start in [(bow,-pi/2),(aft,pi/2)]
                    for t in np.linspace(start,start+pi,17)]
        for r,z,t,c in [(w,0,1,porcelain),(w,1,1.94,ink),(w,2.94,.86,porcelain),(w+2.9,3.51,.29,chalk)]:
            extrude(m,20,c,loop(r,z),(0,0,t))
        for s in (-1,1):
            for x in range(aft+1,bow,3):
                box(m,20,porcelain,x,s*w,1.93,.29,.28,2.12)
            rails(m,(aft,s*(w+2.68),.06),(bow,s*(w+2.68),.06),cap=timber)
            for x in range(aft+3,bow,9):
                tube(m,20,chalk,(x,s*(w+2.55),0),(x,s*(w+2.55),3.6),.085,8)
        e.mobilepart(0,('promenade',level),m,(0,0,3.6+level*3.8),solid=True)
    m=Mesh()
    for s in (-1,1):
        for x in range(-60,43,17):
            for dx in (-4,4):
                beam(m,20,chalk,(x+dx,s*10,14.6),(x+dx,s*14.6,13.8),.36,.44)
                tube(m,20,steel,(x+dx,s*14.6,13.8),(x+dx,s*14.6,11.5),.055)
            for z,r,c in [(11.4,1.48,ochre),(12.12,1.1,porcelain)]:
                rings(m,20,c,[(x+u,s*14,z) for u in (-6,-4,4,6)],[.3,r,r,.25],12)
        for x in range(-88,60,8):
            tube(m,20,ink,(x,s*15.5,2),(x,s*16.14,2),.32)
    for z,w,c in [(22.6,13,porcelain),(23.4,13.5,bay),(24.2,14,ink),(25,14.3,porcelain)]:
        extrude(m,20,c,[(46,-w,z),(60,-w,z),(70,-7,z),(70,7,z),(60,w,z),(46,w,z)],(0,0,.82))
    for y in (-7,7):
        tube(m,20,salt,(40,y,22.6),(40,y,27),1.6)
        rings(m,20,salt,[(40,y,z) for z in (26,27,28.8,29.6)],[2,2.6,1.9,.5],20)
    rings(m,20,signal,[(-19,0,22.6),(-22,0,30),(-24,0,33)],[5,4.8,4.4],28)
    rings(m,20,ink,[(-24,0,33),(-25,0,35)],[4.45,4.4],28)
    for z,w in ((30,6),(33,4),(36,2)):
        tube(m,20,chalk,(54,-w,z),(54,w,z),.15)
    tube(m,20,porcelain,(54,0,25),(54,0,38),.32)
    e.mobilepart(0,'bridge and launches',m,solid=True)
