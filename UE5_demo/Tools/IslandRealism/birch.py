"""White Birch cottage, original 151. Retain a tidal cut and cross it with
a timber footbridge. Both trails use the existing porch and the real end
of the town lane. The landing jetty is below the house on the lee side.
"""
from wildpaths import *
from causeways import coast_noise
from mesh import transform
import windbreak,rockface,stonecut,marine

# Centre, axes, bearing and highest point. Overlapping shingle spits,
# wind-cut bluffs and a few detached reefs interrupt the old straight
# waterline. The stock cottage and the adjacent trees sit on the old pad.
BANKS=(
  (-514,1037,34.,47.,-.391,3.35),
  (-538,1028,19.,34.,-.532,4.79),
  (-550,1017,20.,10.,-.74,2.183),
  (-546,1044,16.,11.,.727,2.413),
  (-531,1062,14.,26.,-.254,4.14),
  (-524,1077,9.,21.,-.561,2.394),
  (-512,1067,38.,12.,-.256,2.512),
  (-482,1059,12.,16.,-.548,2.192),
  (-480,1064,15.,7.,.743,1.377),
  (-491,1042,17.,21.,.331,2.973),
  (-491,1022,29.,12.,-.28,2.192),
  (-499,1000,24.,9.,-1.161,2.826),
  (-521,1002,15.,26.,.914,3.526),
  (-560,1031,8.,3.,-.394,.826),
  (-564,1062,5.,12.,.961,.651),
  (-499,1086,7.,4.,.579,.864),
  (-540,985,11.,5.,-.348,1.793))

def shore(p):
    s=Local(p,(-512.,1036.,3.),.0)
    h,xy,u,v=window(s,(-84.,71.,-91.,92.))
    x,y=np.moveaxis(xy,-1,0)
    before=h.copy()
    form,chips=coast_noise(h.shape,151663,(21.,14.,6.5,3.1))
    slope,slip=coast_noise(h.shape,77661,(13.,10.,5.,2.3))
    # Work on the shallow side of the cut. Do not dam the channel.
    crest=np.zeros_like(h)-16.
    for a,b,r,t,ang,z in BANKS:
        i=x-a+.914*form+.616*slip
        j=y-b+1.426*slope+.87*chips
        dist=np.hypot((i*cos(ang)+j*sin(ang))/r,(j*cos(ang)-i*sin(ang))/t)
        dist+=.072*form+.041*slip-.061*chips
        top=z*(1.-smooth((dist-.434)/.713))-.39-10.*smooth((dist-1.)/.643)
        top+=(.554*chips+.327*form+.63*slope)*(1.-smooth((dist-1.181)/.231))
        np.maximum(crest,top,out=crest)
    # Blend across the long old bevel, including the landward lip, so
    # neither the shadow line nor the breaking foam traces a square.
    influence=1.-smooth((np.hypot((u+2.)/74.,v/86.)-.735)/.251)
    influence*=1.-smooth((x+463.)/9.48)
    centre=np.hypot((x+515.)/20.2,(y-1037.31)/17.6)
    preserve=1.-smooth((centre-.89)/.56)
    preserve=np.maximum(preserve,1.-smooth((np.hypot(x+497.,y-1031.)-7.24)/6.))
    preserve=np.maximum(preserve,sample(p.roof,xy)!=0)
    lower=-5.36+.694*form
    upper=np.maximum(crest,lower)
    lift=np.maximum(upper,.357*before+.643*upper)
    lift=np.maximum(lift,3.-smooth((centre-1.)/1.042)*10.)
    # A shallow bed connects the dark slot in the stock sea floor to the
    # same water channel. Preserve deep water off the open western shore.
    lift-=smooth((-x-549.)/29.)*6.737
    h+=influence*(1.-preserve)*(lift-before)
    safe=np.minimum(.0,3.026-h)
    h+=safe*(1.-smooth((np.hypot(x+498.,y-1031.)-7.57)/4.))
    # Keep the old root circle at its measured level until the new
    # vegetation is placed. The terrain under the house stays unaltered.
    win,pt=bounds(np.array([[-568.,972.],[-463.,1108.]]),6.)
    z0=height(p.h,pt)
    slope=height(np.hypot(*np.gradient(h,2.)),pt-xy[0,0]-1024.)
    edited=(pt[:,:,0]<-458.)&(p.roof[win]==0)
    walk=edited&(z0>1.016)&(slope<.535)
    nav=p.nav[win]
    nav[edited]=0
    nav[walk]=4
    p.stats['birch_new_shore_metres2']=int(4*np.count_nonzero((h>.237)&(before<.16)))
    assert np.max(abs(h[sample(p.roof,xy)>0]-before[sample(p.roof,xy)>0]),initial=.0)<.011
    print('west islet',p.stats['birch_new_shore_metres2'],'walk',int(walk.sum()))

def thickets(p):
    rng=np.random.default_rng(811513)
    locations=rng.uniform([-575.,972.],[-411.,1106.],(15389,2))
    x,y=locations.T
    onbank=((x<-461.)|(x>-453.))&((np.hypot(x+516.,y-1037.)>19.78)|(x>-493.))
    onbank&=(sample(p.clear,locations)==0)&(sample(p.roof,locations)==0)&(sample(p.road,locations)<20)
    onbank&=~np.isin(sample(p.nav,locations),[1,2,3])
    ground=height(p.h,locations)
    gy,gx=np.gradient(p.h,2.)
    dx,dy=(height(t,locations)for t in (gx,gy))
    grade=np.hypot(dx,dy)
    groves=.376+.33*np.sin(x*.235-y*.136)+.317*np.cos(y*.271+x*.079)
    tree=onbank&(ground>1.968)&(grade<.553)&(groves>.121)&(rng.random(len(x))<groves*.43)
    trees=[]
    distant=[p.intern(*windbreak.crown(k)) for k in range(3)]
    for j in np.flatnonzero(tree):
        pos=locations[j]
        if trees and np.min(np.square(locations[trees]-pos).sum(1))<21.71:continue
        k=int(rng.integers(0,3))
        z=ground[j]-.161-grade[j]*.334
        size=rng.uniform(4.751,10.91)
        a=rng.uniform(.0,6.28)
        p.instance(10+k,(*pos,z),a,size,10)
        sc=size/(2.*windbreak.CENTRES[k,2])
        p.record(distant[k],76,transform((*pos,z),a,(sc,)*3),22,False,(.736,.80,.694),False)
        keepoff(p,*pos,.582)
        trees.append(j)
    for j in np.flatnonzero(onbank&(ground>.814)&(grade<.831)&(rng.random(len(x))<.617*groves)):
        a=rng.uniform(0.,6.281)
        p.instance(int(rng.choice((2,3,4,16))),(*locations[j],ground[j]-.059-.133*grade[j]),a,
                   rng.uniform(.19,.98)*(.864+.39*groves[j]),1)
    # Scatter elongated mineral bands parallel to the local shoreline.
    shapes=[p.intern(*next(rockface.profile(k).arrays())[1:])for k in range(10)]
    test=onbank&(ground>-.912)&(ground<1.14)&(grade>.143)&(rng.random(len(x))<.312)
    for j in np.flatnonzero(test):
        pos=locations[j]
        a=atan2(dy[j],dx[j])-pi*.5+rng.uniform(-.34,.34)
        w=rng.uniform(.34,2.68)*(.73+.359*sin(.343*y[j]+.436*x[j]))
        t=transform((*pos,ground[j]-.113),a,(w,w*rng.uniform(.37,.981),w*rng.uniform(.319,.861)))
        c=rng.uniform(.423,.938)
        p.record(int(rng.choice(shapes)),10,t,10,w>1.06,(c,c*.962,c*.841),False)
        if w>1.06:keepoff(p,*pos,1.363)
    p.stats['birch_groves']=len(trees)
    p.stats['birch_lenses']=int(test.sum())

def tender(s):
    """A shallow clinker-built rowing boat tied to the leeward edge."""
    g,b=Mesh(),Mesh()
    cream=(.668,.584,.427)
    paint=(.047,.227,.244)
    sections=((-2.196,.429,.541),(-1.72,.69,.443),(-.93,.801,.387),(.16,.852,.347),
              (.95,.798,.38),(1.564,.611,.459),(2.13,.284,.598),(2.51,.021,.696))
    ribs=[]
    for x,a,z in sections:
        rib=[]
        for v,h in ((.0,-.237),(.46,-.177),(.81,.034),(.91,z*.42),(.972,.697*z),(1.,z)):
            rib.append(np.array([x,v*a,h]))
        ribs.append(rib)
    for sign in (-1,1):
        for j,(a,b0)in enumerate(zip(ribs,ribs[1:])):
            for k in range(5):
                q=np.array([a[k],b0[k],b0[k+1],a[k+1]])*(1,sign,1)
                c=(CREOSOTE,paint,paint,cream,paint)[k]
                g.face(6,c,q,normal=(0.,sign,-.33))
                g.face(6,DRIFT,q-(0.,sign*.041,0.),normal=(.0,-sign,.3))
                if k>=2:b.beam(6,tint(c,.781),q[2],q[3],.034,.041)
            a1,b1=np.array([a[-1],b0[-1]])*(1,sign,1)
            g.beam(4,cream,a1,b1,.079,.068)
        for x in (-.847,.491):
            box(g,6,CEDAR,x,.0,.227,.302,1.413,.065)
            tube(b,68,BRUSH,(x,.773*sign,.343),(x,.773*sign,.483),.024,7)
    g.face(6,paint,[(-2.196,-.431,.539),(-2.196,-.223,-.172),(-2.196,.223,-.172),(-2.196,.431,.539)])
    for j in range(2):
        a=(-1.63,-.246+j*.281,.314)
        q=(1.137,.041+j*.298,.315)
        tube(b,4,HONEY,a,q,.034,7)
        b.beam(6,cream,q,(1.732,.108+j*.298,.329),.179,.044)
    s.put(g,10,True);s.put(b,3)

def jetty(p,s):
    # Transverse mooring alongside the private garden. The first posts
    # are on the bank, the outer ones reach the surveyed bottom.
    g,d,b=Mesh(),Mesh(),Mesh()
    rng=np.random.default_rng(704)
    length=19.476
    box(g,4,CREOSOTE,length*.5,.0,-.149,length,2.419,.296)
    box(g,4,CREOSOTE,length-1.845,-.806,-.145,3.693,4.018,.288)
    for i in range(98):
        u=length/98.
        x=(i+.5)*u
        m=-.783 if i>=80 else .0
        w=4.073 if i>=80 else 2.494
        box(d,6,tint(CEDAR if i%4==0 else DRIFT,rng.uniform(.768,1.124)),x,m,.011,
            u-.011,w+rng.uniform(-.011,.019),.064)
        for side in (-1,1):
            y=m+side*(w*.5-.161)
            tube(b,68,FERRULE,(x,y,.038),(x,y,.049),.024,6)
    for i in range(7):
        x=.291+i*3.135
        pile(s,d,b,x,.0,2.452,rng,False)
        if i in (5,6):
            heel=survey(p,*s.xy(x,-2.519))-s.origin[2]
            tube(g,4,CREOSOTE,(x,-2.519,min(heel-.911,-1.37)),(x,-2.519,-.227),.181,9)
            box(d,4,CREOSOTE,x,-1.941,-.417,.358,1.831,.232)
        for e in (-1,1):
            if i in (5,6) and e==-1:continue
            y=1.247*e
            z=rng.uniform(.681,.939)
            tube(g,4,CREOSOTE,(x,y,-.785),(x,y,z),.143,8,.144)
            for j in range(3):
                tube(d,68,PATINA,(x,y,z-.098*j-.114),(x,y,z-.098*j-.072),.15,9)
            if i and i<=4:marine.rope(d,(x-3.135,y,.67),(x,y,.67),.234,.03,9)
    s.put(g,10,True);s.put(d,11)
    footprint(s,length*.5,.0,length+1.,4.476,0,0,1)
    footprint(s,length*.5,.0,length+.463,1.798,2,0,1)
    footprint(s,17.514,-1.595,2.912,1.67,2,0,1)
    for v in (15.977,18.934):marine.bollards(s.sub(v,-2.493,.064),False)
    tender(s.sub(17.178,-4.091,-s.origin[2]+.017,-.114))
    for i in (-1,1):
        marine.rope(b,(17.459+1.479*i,-2.51,.319),(17.171+2.054*i,-4.084-.233*i,-s.origin[2]+.521),.238,.024,10)
    marine.ring(b,10.633,1.278,.684,.398,.047,(.87,.172,.05),True)
    s.put(b,3)
    spot(s,17.884,-.761,53.,17,.048,(6,11))
    spot(s,16.849,-1.122,121.,19,.049,(15,19),TALK)
    sound(s,'Hawser',17.847,-2.693,-.411,21.,.318,4.21,gap=(9.,27.),pitch=1.064)
    sound(s,'Spray',18.,2.31,-1.016,37.,.227,4.61)
    measured_path(s,'guild_birch_pier',[(.025,.0,.018),(12.045,.0,.018),(16.936,.0,.017),(17.067,-1.846,.013)],True)

def cottage(p):
    retired_paths(p,[(8004,2,4158,-495.49,1031.04),(10416,0,4159,-506.6,1063.24)])
    shore(p)
    # The western entrance path ends on the old doorstep. The outside
    # line starts beyond the white paving stones at the cottage.
    a=(-490.374,1029.466,3.142)
    b=(-438.271,1036.931,12.15)
    road=(-422.5,1068.5)
    z=survey(p,*road)
    print('birch mainland road',z,'bridge ends',survey(p,*a[:2]),survey(p,*b[:2]))
    line=[b,(-433.6,1038.04,12.926),(-428.4,1041.973,13.982),
          (-425.424,1048.934,14.987),(-423.61,1057.721,(15.66+z)*.5),(*road,z+.061)]
    pave(p,'birch_approach',line,3.129,7,367)
    posts(p,line,'白桦小筑',1)
    garden=[(-502.96,1033.876,3.076),(-499.251,1032.432,3.081),(-496.081,1030.323,3.087),a]
    pave(p,'birch_porch',garden,2.229,7,367,False)
    j=(-490.924,1063.643,1.753)
    fork=[(-494.477,1030.058,3.111),(-490.317,1034.738,3.093),
          (-487.093,1044.258,2.717),(-490.23,1057.874,1.929),j]
    pave(p,'birch_landing',fork,2.413,56,883)
    jetty(p,Local(p,j,pi*.5-.154))
    # First a gradual timber deck over water, then three short flights
    # with level landings where the shore rises to the village road.
    s=span(p,'birch',a,b,[(1.247,.0,0),(11.138,.887,0),(14.971,.887,0),(31.952,2.438,0),
           (33.61,2.438,0),(38.38,4.628,14),(39.944,4.628,0),(44.721,6.818,14),
           (46.31,6.818,0),(51.078,9.008,14),(-1.,None,0)],3.385,151)
    sign=s.sub(-1.912,-2.796,-.143,-pi*.5)
    board=Mesh()
    for i in (-1,1):box(board,6,CREOSOTE,i*.802,.0,.923,.14,.13,2.136)
    sign.put(board,10,True)
    named(sign.sub(.0,.0,1.734),'白桦小筑',2.267,.496,'#49382b',second='BIRCH  ·  151',material=6,back=True)
    named(sign.sub(.0,.0,1.181),'船坞    45 m    →',1.913,.31,'#20493e',material=68,back=True)
    spot(s,12.325,-1.006,-111.,20,.914,(10,16))
    sound(s,'Rustle',-23.6,6.981,1.763,48.,.261,5.173,pitch=.849)
    sound(s,'Spray',23.112,-6.37,-2.526,31.7,.383,5.147,pitch=1.136)
    thickets(p)
    print('birch forest',p.stats['birch_groves'],p.stats['birch_lenses'])
