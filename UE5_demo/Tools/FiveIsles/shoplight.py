"""Fascias, timber screens, hanging stock lights and street-facing trim.

All fittings above the path clear the high side of a fully open room door.
Lowest suspended fixture is 2.32 m. Wall relief fits between actual jambs.
"""
from shopware import *

def shades(mode,i):
    if mode in ('tea','soup','noodle','grill'):return (WALNUT,RED,PINE,LINEN)[i%4]
    if mode in ('fish','dive','tackle','sail'):return (SEA,FOIL,JADE,ICE)[i%4]
    if mode in ('book','coffee','basket','bake','cellar','record'):return (CHOC,OCHRE,WALNUT,ASH)[i%4]
    if mode in ('fresh','pharma','seed','floral'):return (JADE,PINE,CELADON,LINEN)[i%4]
    return (IRON,SEA,RED,OCHRE,JADE,ROYAL)[i%6]

def wall_insert(v,c,style):
    # Width one metre. Wall is at local y=0 and looks toward the door.
    g=Shape()
    g.block(-87,c,.0,-.016,1.558,.998,.043,2.647)
    for s in (-1,1):
        g.block(-90,BRONZE,s*.471,-.039,1.557,.029,.029,2.58)
    if style==0:
        # Reeded boarding and two strings of brass beading.
        for j in range(9):
            g.block(-87,tone(c,1.28+.12*(j%4)),(j-4)*.102,-.067,1.531,.061,.062,2.418)
        for z in (.416,2.646):
            g.block(-90,BRASS,.0,-.097,z,.951,.028,.036)
    elif style==1:
        # Framed relief of layers of mountains. Thin cut panels are mounted
        # parallel to the wall. The peak profiles differ by shop.
        g.block(-96,SEA,0.,-.071,1.718,.829,.056,1.823)
        g.pole(-123,LINEN,(-.112,-.116,2.266),(-.112,-.095,2.266),.14,n=16)
        for row in range(3):
            for col in range(6):
                x=-.393+.131*col
                def stop(i):return 1.751-.321*row+.215*sin(i*1.932+v+row*2.619)
                u=-.13-.009*row
                g.face(-87,(ICE,JADE,PINE)[row],[(x,u,.839),(x+.131,u,.839),
                       (x+.131,u,stop(col+1)),(x,u,stop(col))])
        for s in (-1,1):
            g.block(-90,BRASS,s*.422,-.118,1.717,.047,.043,1.865)
            g.block(-90,BRASS,.0,-.118,1.717+s*.922,.883,.045,.042)
    elif style==2:
        # A textile sample board rather than printed artwork.
        for row in range(5):
            for col in range(3):
                x=(col-1)*.29
                tint=(IVORY,SEA,JADE,RED,RICE,CANARY)[(v+row*3+col)%6]
                g.block(-97,tint,x,-.062,.711+row*.419,.251,.061,.369)
                g.block(-90,BRASS,x,-.106,.838+row*.419,.172,.024,.017)
    else:
        # Illuminated wire mesh.
        for j in range(11):
            g.block(-91,ALLOY,(j-5)*.083,-.044,1.54,.013,.031,2.471)
        for j in range(16):
            g.block(-91,BRONZE,.0,-.059,.356+j*.153,.917,.024,.017)
        for j in (1,4,9,11):
            g.block(-123,LAMP,.0,-.099,.356+j*.153,.881,.051,.041)
    return g

def walls(p,h,deed,back):
    # Storefronts have a toilet and a stock door. Upstairs properties have
    # a stair lobby between these rooms. Reuse the actual divider extents.
    half=h.width*.5
    seed=deed.bias;trade=deed.plan
    shade=shades(trade,seed)
    def insert(x,w,j):
        if w<.76:return
        w=min(1.589,w-.097)
        method=(seed+j+int(trade in MEALS))%4
        p.model(('wall trim',seed%3,shade,method),lambda:wall_insert(seed%3,shade,method),
            x,back-.117,.0,k=13,size=(w,1.,1.),dry=True,hard=False)
    if deed.floors>1:
        width=(half-2.427)*.5-1.212
        for j,s in enumerate((-1.,1.)):
            insert(s*(2.539+width*.5),width,j)
            insert(s*(half-.18-width*.5),width,j+3)
        # Finish the stair opening. Place the letter-box type lights in
        # line with its soffit. The column faces stay on existing walls.
        g=Shape()
        for side in (-1.,1.):
            g.block(-87,shade,side*2.421,.0,1.491,.207,.147,2.969)
            g.block(-90,BRASS,side*2.425,-.081,1.684,.094,.022,2.011)
            g.block(-123,LAMP,side*2.424,-.099,1.762,.041,.029,.795)
            g.block(-81,ALLOY,side*2.421,.0,.217,.256,.229,.434)
        g.block(-87,shade,.0,.0,2.881,5.097,.312,.378)
        g.block(-90,BRASS,.0,-.171,2.776,5.137,.04,.037)
        if trade in MEALS:
            for s in (-1.,1.):
                g.strut(-87,shade,(s*2.403,.0,2.233),(s*1.799,.0,2.814),.143,.164)
        p.put(g,y=back-.145,k=13,dry=True,hard=False)
    else:
        side=deed.lean
        wet=3.134+.173*(seed%3)
        cw=h.width-wet
        x=side*wet*.5
        centre=side*cw*.202
        glass=trade in ('tea','coffee','noodle','bake','grill','soup','camera','book','kiln','toy','sew')
        spans=[x-cw*.5+.15,x+cw*.5-.15]
        gaps=[x+centre]
        if cw>11.7 and seed%2:gaps.append(x-centre)
        start=spans[0]
        for j,end in enumerate(sorted(gaps)+[spans[1]+1.151]):
            w=end-1.151-start
            if w>1.2 and (w>3.13 or not glass):
                insert(start+.5*w,w,j)
                if w>5.653:
                    for t in (-1.,1.):insert(start+.5*w+t*2.,1.207,j+2)
            start=end+1.151
        for j,cx in enumerate(gaps+[-side*(half-wet*.5)]):
            g=Shape()
            g.block(-87,shade,.0,.0,2.768,2.134,.204,.188)
            g.block(-123,LAMP,.0,-.017,2.663,1.677,.184,.024)
            p.put(g,cx,back-.145,k=13,hard=False,dry=True)

def chandelier(style,col):
    g=Shape()
    if style==0:
        g.drum(-91,IRON,0.,.0,.0,.397,.064,20)
        for i in range(16):
            a=i*pi/8;x=cos(a);y=sin(a)
            g.strut(-87,col,(x*.381,y*.381,.029),(x*.268,y*.268,-.258),.062,.026)
        g.globe(-123,LAMP,(.0,.0,-.171),.221,12,.58,6)
    if style==1:
        for j in (-1,1):
            g.drum(-90,BRONZE,.298*j,.0,-.224,.141,.198,12,.043)
            g.drum(-123,LINEN,.298*j,.0,-.241,.119,.028,12)
        g.block(-91,col,.0,.0,.0,.852,.147,.069)
    if style==2:
        for y in (-.12,.12):
            g.block(-91,col,.0,y,.0,1.198,.174,.153)
            g.block(-123,LINEN,.0,y,-.097,1.134,.14,.041)
    if style==3:
        g.lathe(-89,col,(.0,.0,.0),[(.381,-.252),(.381,-.219),(.169,-.067),(.094,.014),(.0,.014)],16)
        g.globe(-123,LAMP,(.0,.0,-.181),.151,12,1.,5)
    return g

def rails(p,h,deed,back):
    walls(p,h,deed,back)
    seed=deed.bias;mode=deed.plan
    colour=shades(mode,seed)
    kind=0 if mode in MEALS else 1 if mode in ('camera','record','book','toy','pearl') else (
        2 if mode in WORKGEAR or mode in CRATES else 3)
    half=h.width*.5
    span=min(half-.914,6.834)
    # Hold the middle clear where other lights are wired behind the till.
    for s in (-1,1):
        length=span-1.087
        x=s*(span-length*.5)
        y=3.19+(.097 if s==deed.lean else -.419)
        a=Shape()
        a.block(-87 if kind==0 else -91,colour,0.,0.,2.989,length,.161,.138)
        count=max(2,round(length/1.763))
        for j in range(count):
            xx=(j-(count-1)*.5)*length/count
            top=2.786-.082*((j+seed)%2)
            a.drum(-91,BRONZE,xx,.0,top,.021,.982+2.-top,7)
            a.drum(-91,BRONZE,xx,.0,2.997,.061,.087,8)
            a.extend(chandelier(kind,colour),(xx,.0,top))
        if kind==0 or (seed%3==1 and kind==3):
            for j in range(4):
                a.block(-87,tone(colour,1.+.087*j),.0,(j-1.5)*.235,3.035,length,.129,.059)
        p.put(a,x,y,k=13,hard=False,dry=True)
    # A narrow inlaid queue marker turns to the appropriate till.
    m=Shape()
    s=deed.lean
    run=min(back-2.933,4.681+seed%4*.31)
    if kind in (1,3) and seed%2:
        m.block(-97,colour,.0,1.776+run*.5,.032,1.481,run,.021)
        for j in (-1.,1.):
            m.block(-97,IVORY,.668*j,1.775+run*.5,.046,.031,run-.211,.006)
        for j in range(2,9):
            y=1.774+run*j/10
            m.block(-97,tone(colour,1.27),.0,y,.047,.27,.27,.006,pi/4)
    elif kind==2:
        for j in range(6):
            m.block(-92,tone(CANARY,1.391),s*.895,2.256+j*.316,.034,.071,.184,.009)
        for dy in (-.211,.211):
            m.strut(-92,CANARY,(s*.604,4.082+dy,.039),(s*.874,4.082,.039),.079,.009)
    if m.parts:p.put(m,k=13,dry=True,hard=False)

