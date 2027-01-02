"""All-weather roads, strait crossings, working piers and freshwater banks."""
import numpy as np
import cv2
from pathlib import Path
from math import sin,cos,pi,atan2

from forms import *
from atlas import Batch,store
from land import pixel,ORIGIN,PITCH,EDGE,STREAMS,HAMLETS,sample_world
from routes import Route,arterials,ports,follow,DOCKS
from districts import DIST,WARDS

ASPHALT=srgb('4f5356')
ROADSTONE=srgb('83796c')
SAND=srgb('ccbfa5')
RUST=srgb('763c29')
SAFETY=srgb('e0ac46')
STEEL=srgb('637484')
FOAM=srgb('a6c6c1')

def cap(q,spacing):
    # Continuous normal at each joint keeps the outside of turns closed.
    t=np.gradient(q,axis=0)
    t[:,2]=0
    t=t/np.linalg.norm(t,axis=1,keepdims=True)
    r=np.column_stack((-t[:,1],t[:,0],np.zeros(len(q))))
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]
    return r,s

def band(shape,m,c,pts,vr,s,x,h,y,k,up=(0,0,1),phase=0.):
    a=pts+vr*x+[0,0,h];b=pts+vr*y+[0,0,k]
    v=shape.parts[m][0];f=shape.parts[m][1]
    width=np.hypot(x-y,h-k)
    if width<1e-4:raise ValueError('empty section')
    normals=np.cross(np.gradient(a,axis=0),b-a)
    normal_length=np.linalg.norm(normals,axis=1)
    if normal_length.min()<1.e-6:raise ValueError('coincident points')
    normals/=normal_length[:,None]
    inverse=np.mean(normals@np.array(up))<0
    if inverse:normals*=-1
    start=len(v)
    for j,(p,q,n,d) in enumerate(zip(a,b,normals,s)):
        v.append((p[0],p[2],p[1],n[0],n[2],n[1],*c,d+phase,x))
        v.append((q[0],q[2],q[1],n[0],n[2],n[1],*c,d+phase,x+width))
        if j:
            k=start+2*j
            if inverse:f.extend(((k-2,k,k-1),(k-1,k,k+1)))
            else:f.extend(((k-2,k-1,k),(k-1,k+1,k)))

def bollard(side):
    a=Shape()
    if side=='N':
        a.drum(79,GREY,0,0,-.14,.16,.44,6)
        a.block(86,CEDAR,0,0,.97,.12,.12,1.89)
        for i in range(3):a.block(-114,COPPER,0,0,1.19+i*.28,.127,.129,.139)
        a.block(-123,LAMP,0,0,1.79,.14,.13,.064)
    elif side=='W':
        a.block(80,ROADSTONE,0,0,.26,.32,.29,.98)
        a.block(81,WHITE,0,0,.81,.36,.34,.12)
        a.block(-90,BRASS,0,-.15,.51,.22,.016,.12)
    elif side=='E':
        a.drum(91,DARK,0,0,-.1,.142,.71)
        a.drum(90,MIST,0,0,.61,.16,.05)
        a.drum(-123,SAFETY,0,0,.66,.135,.075)
    else:
        a.drum(98,GREY,0,0,-.41,.205,.7,8,.16)
        a.drum(87,NUT,0,0,.27,.105,.55,9)
        for z in (.59,.625,.66):a.drum(-96,ASH,0,0,z,.11,.033,10)
    return a

def streetlight(side):
    a=Shape()
    high=dict(N=5.,E=7.4,S=4.6,W=5.3)[side]
    a.drum(81,ROADSTONE,0,0,-.38,.34,.65,8,.26)
    a.drum(91,DARK,0,0,.25,.187,.56,10,.138)
    a.pole(91,STEEL,(0,0,.72),(0,0,high),.122,.076,10)
    for z in (.3,.69,high-.43):
        a.drum(-90,BRASS,0,0,z,.145 if z>1 else .198,.04,12)
    if side=='E':
        for k in range(4):
            y=-2.6*k/4
            a.strut(-91,STEEL,(0,y,high-.12*(k-2)**2+.26),(0,y-.7,high-.12*(k-1)**2+.26),.106)
        a.block(-91,DARK,0,-2.62,high-.21,.48,1.12,.134)
        for i in range(4):a.block(-110,PAPER,0,-2.88+i*.18,high-.283,.36,.13,.03)
    else:
        a.strut(86 if side=='N' else 91,NUT if side=='N' else DARK,(0,.13,high),(0,-1.42,high),.11)
        a.strut(91,DARK,(0,0,high-.93),(0,-.97,high),.066)
        a.pole(-90,BRASS,(0,-1.26,high),(0,-1.26,high-.32),.033)
        a.drum(-91,DARK,0,-1.26,high-.48,.37,.19,12,.096)
        a.drum(-110,LAMP,0,-1.26,high-.84,.173,.352,8,.263)
        a.drum(-91,BRONZE,0,-1.26,high-.90,.195,.062,8)
        for i in (-1,1):
            a.strut(-91,DARK,(.17*i,-1.26,high-.87),(.258*i,-1.26,high-.47),.023)
    return a

def buffer(side,bridge):
    a=Shape()
    if bridge:
        for j in (0.,3.):
            a.block(91,DARK,j,0,.57,.092,.15,1.13)
        for z in (.34,.58,.82,1.14):
            a.block(91,MIST,3,0,z,6.04,.097 if z>1 else .063,.094 if z>1 else .056)
    elif side=='S':
        for j in (0.,3.):
            a.drum(98,ROADSTONE,j,0,-.54,.154,1.49,8,.12)
        a.block(87,NUT,3,0,.87,6.04,.127,.13)
        a.block(91,DARK,3,0,.52,6.04,.057,.07)
    else:
        a.block(91,STEEL,0,0,.36,.112,.088,1.27)
        for z in (.61,.79):
            a.block(91,STEEL,3,0,z,6.12,.065,.124)
        a.block(-120,SAFETY,0,0,.96,.13,.104,.086)
    return a

def pad_lanes(B,w,pockets=None):
    # A crossing for a bus or grain trailer, with a continuous dropped kerb.
    wide={'N':4.4,'W':4.25,'E':7.,'S':4.3}[w.coast]
    for axis in range(2):
        q=Shape()
        h=.021+.006*axis
        q.block(106,ASPHALT,0,0,h-.24,240.,wide*2,.48)
        for side in (-1,1):
            for i in (-1,1):
                if pockets and (axis,side,i) in pockets:
                    from insets import pavement
                    pavement(q,w.coast,h,wide,side,i,pockets[axis,side,i])
                    continue
                q.block(82,CREAM if w.coast=='S' else GREY,side*(60.+wide*.5),i*(wide+1.54),h-.17,120.-wide,3.07,.53)
                q.block(81,MIST,side*(60.+wide*.5),i*(wide+.08),h+.09,120.-wide,.16,.119)
                q.block(-120,WHITE,side*(61.+wide*.5),i*(wide-.37),h+.011,116.-wide,.116,.018)
            for i in range(12):
                q.block(-120,WHITE,side*(wide+3.1),(i-5.5)*wide*.133,h+.014,2.22,wide*.074,.011)
            for i in range(12):
                q.block(-120,SAFETY,side*(wide+9+i*8),0,h+.017,3.91,.13,.014)
        B.put(q,w.point,axis*pi/2)
    for i in range(4):
        t=i*pi*.5
        for step in (20,68,100):
            p=local(w.point,t,(step,wide+2.21,.09))
            B.put(B.family(('streetlamp',w.coast),lambda:streetlight(w.coast)),p,t)
        B.put(B.family(('marker',w.coast),lambda:bollard(w.coast)),local(w.point,t,(wide+1.1,wide+1.,.109)),t)

def align(route,step=4.3):
    q=route.sample(step)
    if route.kind=='s8':return q
    cuts=[]
    for idx in [0,-1]:
        start=route.points[idx]
        ward=next((w for w in WARDS if np.linalg.norm(np.array(w.point)-start)<1),None)
        if ward is None:continue
        if idx<0:q=q[::-1].copy()
        axis=route.points[1 if idx==0 else -2]-start
        k=np.argmax(abs(axis[:2]))
        t=1-k
        sign=np.sign(axis[k])
        along=(q[:,k]-start[k])*sign
        j=np.flatnonzero(along>=119.8)[0]
        q=q[j-1:]
        q[0,k]=start[k]+119.9*sign;q[0,t]=start[t];q[0,2]=start[2]+.022
        c=np.clip((np.arange(len(q))*step)/65.,0.,1.)
        q[:,t]=start[t]+(q[:,t]-start[t])*c
        if np.linalg.norm(q[1,:2]-q[0,:2])<1.:q=np.delete(q,1,axis=0)
        if idx<0:q=q[::-1].copy()
    return q

def pavement(B,r,field,others):
    q=align(r,3.36 if r.kind=='s8' else 4.76)
    right,s=cap(q,0.)
    half=r.width*.5
    trail=r.kind=='trail'
    shoulder=.34 if trail else 2.31 if r.side=='E' else 1.26
    centre=field.height(q[:,0],q[:,1])
    inset=field.height(q[:,0]+right[:,0]*half,q[:,1]+right[:,1]*half)
    outer=field.height(q[:,0]-right[:,0]*half,q[:,1]-right[:,1]*half)
    # A short spline, capped at the kerb, prevents the old camber poking up
    # through the first few metres of new tarmac.
    under=np.maximum(np.maximum(inset,outer),centre)
    clearance=under-q[:,2]+.072
    if np.max(clearance)>.09:
        adjust=np.maximum(0.,clearance)
        for _ in range(22):
            adjust=np.maximum(adjust,np.r_[adjust[1:],0.]-.18)
            adjust=np.maximum(adjust,np.r_[0.,adjust[:-1]]-.18)
        if np.max(adjust)>1.:
            print('audit bank',r.name,np.round(q[np.argmax(adjust)],1),round(float(np.max(adjust)),3))
        q[:,2]+=adjust
    # The quarry fork enters the same west apron from opposite hillside
    # grades. Share one level ease-in slab over the whole width of both
    # carriageways. A 7 mm wearing course prevents coplanar flicker.
    if r.name in ('17_20','19_20'):
        blend=np.clip((q[:,0]-1683.)/30.,0.,1.)
        runout=np.clip((q[:,0]-1729.)/38.,0.,1.)
        capz=91.+.81*(1.-runout*runout*(3.-2.*runout))
        if r.name=='17_20':capz+=.007
        q[:,2]+=blend*(capz-q[:,2])
    # The T-junctions are level for a turn across both wheel tracks. Link
    # the two branches to one shared crown before fitting the approach grades.
    if r.name in ('51_45','42_45'):
        ease=np.clip((q[:,0]-412.)/65.,0.,1.)
        drop=np.clip((q[:,0]-556.)/48.,0.,1.)
        crown=9.019+.70*(1.-drop*drop*(3.-2.*drop))
        if r.name=='42_45':crown+=.006
        q[:,2]+=ease*ease*(3.-2.*ease)*(crown-q[:,2])
    for links,hub,z in [(('46_47','baygate'),(2208,5244),22.2),(('53_54','whaletip'),(6324,3972),37.32),
                        (('18_22','logyard'),(-343,-3356),165.274),
                        (('36_37','silver'),(5440,-199),18.516),
                        (('46_47','leaf'),(1884,5638),63.958)]:
        if r.name not in links:continue
        turn=np.clip((np.linalg.norm(q[:,:2]-hub,axis=1)-17.)/39.,0.,1.)
        q[:,2]+=(1.-turn*turn*(3.-2.*turn))*(z+(.007 if r.name==links[1] else .0)-q[:,2])
    if r.name=='ridge':
        # The street beyond the plaza begins on the last full-width
        # cross section, never on a corner of the raised sidewalk.
        runout=np.clip((q[:,0]+1868.)/29.,0.,1.)
        q[:,1]=-360.+(q[:,1]+360.)*runout
        q[:,2]=54.033+(q[:,2]-54.033)*runout
        right,s=cap(q,0.)
    # Refit the final deck, including both wheel paths, to a continuous
    # gradient after raising any segment that touches the previous survey.
    for j in range(1,len(q)):
        q[j,2]=max(q[j,2],q[j-1,2]-.108*(s[j]-s[j-1]))
    for j in range(len(q)-2,-1,-1):
        q[j,2]=max(q[j,2],q[j+1,2]-.108*(s[j+1]-s[j]))
    tidal=r.kind=='bridge'
    height=q[:,2]-centre
    # Continuous asphalt across each T-junction and shared feeder.
    # Do not leave the adjoining road's kerb or post across a traffic lane.
    def branches(samples):
        near=np.zeros(len(samples),dtype=bool)
        for key,tree,width in others:
            if key==r.name:continue
            margin=width*.5+half+5.6
            distance,_=tree.query(samples[:,:2],distance_upper_bound=margin)
            near |= distance<margin
        return near
    crossing=branches(q)
    # The last block of these feeders is a shared forecourt. Keep both
    # kerbs and signposts away from the garage mouths and turning areas.
    if r.name in ('ridge','silver','logyard'):
        crossing |= (s[-1]-s)<105.
    for i in range(0,len(q)-1,11):
        end=min(len(q),i+12)
        subset=slice(i,end)
        section=q[subset]
        p=section[len(section)//2].copy()
        p[2]=round(float(p[2]),1)
        bridge=tidal and 2522<p[0]<3716
        water=bridge or np.max(height[subset])>1.3
        merge=bool(np.any(crossing[subset]))
        raised=1.22 if bridge else .82
        m=Shape();distant=Shape()
        def strip(sheet,mat,c,x,z,y,w,n=(0,0,1)):
            band(sheet,mat,c,section-p,right[subset],s[subset],x,z,y,w,n)
        # Adjacent procedural tiles quantise their local origin independently.
        # Overlap the deck by 3 cm at expansion joints and add a narrow
        # bevel to retain a continuous wheel contact in both directions.
        if i==0 and r.kind=='land':
            section=section.copy()
            # Extend the join under the old asphalt. Contact at the outer
            # shoulder must never start on the cut edge of a triangle.
            section[0]+=(section[0]-section[1])*.28
        if i>0:
            section=section.copy()
            section[0]+=(section[0]-section[1])*.008
        if end<len(q):
            if i==0 and r.kind!='land':section=section.copy()
            section[-1]+=(section[-1]-section[-2])*.008
        strip(m,84 if trail else 106,ROADSTONE if trail else ASPHALT,-half,0,half,0)
        strip(distant,84 if trail else 106,ROADSTONE if trail else ASPHALT,-half-shoulder,.03,half+shoulder,.03)
        for sign in (-1,1):
            a=sign*half;b=a+sign*shoulder
            c=CREAM if r.side=='S' else ROADSTONE
            if trail:
                kerb=.003 if merge else .036
                strip(m,87,CEDAR,a,kerb,b,kerb)
                strip(m,-79 if merge else 79,ROADSTONE,b,kerb,b,-.77,tuple(sign*right[i]))
            elif merge:
                strip(m,106,ASPHALT,a,.0,b,-.017)
                strip(m,-81,ROADSTONE,b,-.017,b,-raised,tuple(sign*right[i]))
            else:
                strip(m,82 if r.side in ('E','S') else 103,c,a,.078,b,.078)
                strip(m,81,MIST,a,-.18,a,.078,tuple(-sign*right[i]))
                strip(m,81,ROADSTONE,b,.078,b,-raised,tuple(sign*right[i]))
                strip(m,-120,WHITE,sign*(half-.38),.016,sign*(half-.25),.016)
            if water:
                strip(distant,81,GREY,b,.03,b,-raised,tuple(sign*right[i]))
                strip(m,91,STEEL,b,-.39,b-sign*.27,-raised,tuple(sign*right[i]))
            if tidal and r.name!='viaduct':
                strip(m,-120,WHITE,sign*(half*.5),.022,sign*(half*.5+.108),.022)
        if water:
            strip(m,81,GREY,-half-shoulder,-raised,half+shoulder,-raised,(0,0,-1))
            strip(distant,81,GREY,-half-shoulder,-raised,half+shoulder,-raised,(0,0,-1))
        for j in range(i,end-1):
            if r.name=='viaduct':
                # The east deck carries two lanes each way. Keep the
                # road edge solid, distinguish the opposing flow in amber,
                # and let each pair of parallel lanes merge over a broken
                # white stripe. Use global stations across page boundaries.
                if crossing[j] or crossing[j+1] or s[j]<18.7:continue
                run=slice(j,j+2)
                for sign in (-1,1):
                    band(m,-120,SAFETY,q[run]-p,right[run],s[run],
                         sign*.071,.022,sign*.192,.022)
                    if j%2==0:
                        centre_stripe=half*.5
                        band(m,-120,WHITE,q[run]-p,right[run],s[run],
                             sign*(centre_stripe-.064),.022,sign*(centre_stripe+.064),.022)
                continue
            if trail or j%3 or crossing[j]:continue
            a=q[j]-p+[0,0,.019];b=q[j+1]-p+[0,0,.019]
            m.strut(-120,SAFETY if r.side in ('N','W') else WHITE,a,b,.142,.02)
        B.put(m,p,exposure=0. if r.kind=='tube' else 1.)
        if r.kind!='tube':B.put(distant,p,kind=11,flag=1,solid=False)
    if r.kind=='tube':
        from subsea import gallery
        gallery(B,r,q,right,s,shoulder,band)
        return q
    for at in np.arange(0,s[-1]-1,6.):
        j=max(0,min(np.searchsorted(s,at,side='right')-1,len(s)-2))
        f=(at-s[j])/(s[j+1]-s[j])
        p=q[j]+(q[j+1]-q[j])*f
        if np.any(crossing[max(0,j-1):j+3]):continue
        axis=right[j];t=atan2(-axis[0],axis[1])
        bridge=tidal and 2500<p[0]<3718
        water=p[2]-field.height(*p[:2])>1.19
        edge=half+shoulder
        for sign in (1,-1):
            loc=p+axis*((edge-.12)*sign)+[0,0,.071]
            # A short chord on a tight bend used to cut across the inside
            # wheel track. Match the end posts to the actual parallel curve.
            if trail:
                if at>s[-1]-5.:continue
                route_post=Shape()
                route_post.drum(87,NUT,0,0,-.68,.074,1.69,8)
                route_post.drum(-90,BRASS,0,0,.9,.081,.1,8)
                for rail_height in (.48,.83):
                    stop=min(s[-1],at+6.)
                    axis_end=np.array([np.interp(stop,s,q[:,i]+(edge-.12)*sign*right[:,i]) for i in range(3)])
                    endp=axis_end-loc+[0,0,rail_height+.071]
                    route_post.pole(-96,ASH,(0,0,rail_height),endp,.024,n=6,cap=False,soft=False)
                B.put(route_post,loc)
                continue
            if r.kind=='s8' and at>s[-1]-11.:
                continue
            if r.kind=='s8':
                stop=min(at+6.,s[-1])
                j2=max(0,min(np.searchsorted(s,stop,side='right')-1,len(s)-2))
                mix=(stop-s[j2])/(s[j2+1]-s[j2])
                endp=q[j2]*(1.-mix)+q[j2+1]*mix+(right[j2]*(1.-mix)+right[j2+1]*mix)*((edge-.12)*sign)+[0,0,.071]
                loc=p+(right[j]*(1.-f)+right[j+1]*f)*((edge-.12)*sign)+[0,0,.071]
                diff=endp-loc
                rail=Shape()
                for rate in (0.,.5):
                    anchor=diff*rate
                    rail.drum(98,ROADSTONE,*anchor[:2],anchor[2]-.47,.144,1.45,9,.12)
                for high,m,tint in ((.87,87,NUT),(.52,91,DARK)):
                    rail.strut(m,tint,(0.,0.,high),diff+[0.,0.,high],.127 if m==87 else .063)
                B.put(rail,loc)
            elif bridge or water:
                B.put(B.family(('buffer',r.side,bridge),lambda:buffer(r.side,bridge)),loc,t)
            elif int(at)%36==0:
                B.put(B.family(('marker',r.side),lambda:bollard(r.side)),loc,t)
            if (bridge or r.side=='E' or r.kind=='pier') and int(at)%48==0:
                B.put(B.family(('streetlamp',r.side),lambda:streetlight(r.side)),loc,t+(pi if sign<0 else 0))
        if water and not bridge and int(at)%18==0:
            a=Shape()
            for k in (-1,1):
                a.drum(81,GREY,0,k*half*.64,-max(2.,p[2]-field.height(*p[:2])+2),.65,
                       max(2.,p[2]-field.height(*p[:2])+2)-.78,8)
            a.block(81,GREY,0,0,-1.1,1.75,2*edge-.56,.83)
            B.put(a,p,t)
    return q


def strait(B):
    path=next(r for r in arterials() if r.name=='viaduct').sample(1.1)
    for x in (2556,2608,2660,2712,2764,2816,2868,2920,2972,3032,3328,3388,3440,3492,3544,3596,3648,3700):
        y,z=[np.interp(x,path[:,0],path[:,k]) for k in (1,2)]
        tower=x in (3032,3328)
        root=(x,y,0.)
        base=Shape()
        for side in (-1,1):
            dy=side*(10.8 if tower else 4.8)
            base.drum(81,GREY,0,dy,-13,3.3 if tower else 1.98,14.86,12,2.89 if tower else 1.56)
            base.drum(91,DARK,0,dy,.12,3.41 if tower else 2.08,.94,12)
            base.drum(120,SAFETY,0,dy,1.13,3.18 if tower else 2.03,.245,12)
            base.drum(81,CREAM,0,dy,.85,2.28 if tower else 1.31,z-2.54,10,2.2 if tower else 1.13)
        base.block(81,GREY,0,0,z-1.81,4.1,26.1 if tower else 17,.96)
        base.block(91,STEEL,0,0,z-1.28,4.,17.3,.27)
        if tower:
            for sign in (-1,1):
                base.strut(89,WHITE,(0,sign*11.13,z-3),(0,sign*3.92,103.3),3.33,3.54)
                base.strut(91,STEEL,(1.81,sign*11.14,z-3),(1.81,sign*3.92,103.3),1.17,.19)
                base.block(123,COPPER,0,sign*3.92,103.65,.82,1.61,1.32)
                base.block(89,WHITE,0,sign*2.7,101.86,3.28,5.2,2.76)
                for side in (-1,1):
                    for j in range(1,10):
                        u=x+side*j*15.9
                        y1,z1=[np.interp(u,path[:,0],path[:,k]) for k in (1,2)]
                        # The heavy stay and sheathing meet above the outside
                        # rail, never the pedestrian deck or vehicle envelope.
                        base.pole(-91,MIST,(0,sign*(7.86-.4*j),60.+j*4.25),
                            (u-x,sign*9.31+y1-y,z1-.16),.136,n=6,cap=False,soft=False)
        B.put(base,root)
        B.put(base,root,kind=11,flag=1,solid=False)

def dock_model(which):
    a=Shape()
    vehicle=which in ('southwest','coconut')
    length=37 if vehicle else 24
    breadth=19 if vehicle else 10
    a.block(81,ROADSTONE,length*.5-.2,0,-.524,length+.54,breadth,.987)
    if vehicle:
        a.block(106,ASPHALT,length*.5-.12,0,-.035,length+.3,9.2,.088)
        for y in (-4.06,0,4.06):
            a.block(-120,WHITE,length*.5,y,.017,length-.11,.159,.015)
        for x in (10.,14.,18.,22.):a.block(-120,SAFETY,x,-2.02,.018,.132,3.7,.02)
    for side in (-1,1):
        dy=side*(breadth*.5-.56)
        for x in np.arange(6 if which=='s8' else 3,length+1.,6.):
            a.drum(81,GREY,x,dy,-9.,.55,8.5,9)
            a.drum(91,RUBBER,x,dy,-3.5,.69,.57,10)
            a.drum(91,DARK,x,dy,-.21,.166,.62,10)
            a.drum(-90,BRASS,x,dy,.4,.27,.063,9)
            a.drum(-120,SAFETY,x,dy,.31,.17,.065,10)
        a.baluster(91,STEEL,(4.6 if which=='s8' else .62,dy,.04),(length-2.7,dy,.04),1.09,2.1)
        a.block(82,CREAM,length*.5,dy-side*.84,-.075,length,2.69,.22)
        a.block(91,STEEL,length*.5,dy+side*.54,-.85,length,.17,.44)
    # Distinct landing surfaces and roof framing for each shore.
    salt=which in ('coconut','reef','s8')
    m=87 if salt else 91
    c=CEDAR if salt else STEEL
    for x in (5.,10.,15.):
        a.block(m,c,x,breadth/2-.94,1.75,.175,.17,3.43)
        a.strut(m,c,(x,breadth/2-.94,2.28),(x,breadth/2-3.22,3.02),.129)
        a.strut(m,c,(x,breadth/2-.1,3.51),(x,breadth/2-3.77,2.93),.152)
    for y in np.linspace(.5,3.71,9):
        a.block(93 if salt else 92,ASH if salt else TEAL,10.,breadth/2-y,3.62-.16*y,11.6,.428,.1)
    a.block(87,CEDAR,10.,breadth/2-1.36,.51,4.6,.57,.1)
    for x in (8.1,11.9):
        a.block(91,DARK,x,breadth/2-1.36,.27,.104,.46,.51)
    a.block(-110,PAPER,10.,breadth/2-2.66,2.93,3.,.21,.09)
    return a

def docks(B):
    for name,(x,y,z,deg) in DOCKS.items():
        a=dock_model(name)
        B.put(a,(x,y,z),deg*pi/180)
        B.put(a,(x,y,z),deg*pi/180,flag=1,kind=11,solid=False)

def running_water(B,field):
    # Expand the open channel into the bank under the terrain. One shared
    # sample on either side of each seam prevents holes in the ripples.
    wet=field.wet
    present=(wet>.001).astype('u1')
    h=cv2.dilate(wet,np.ones((3,3),'u1'))
    z=np.where(wet>0,wet,h)
    for v in range(0,EDGE-1,24):
        for u in range(0,EDGE-1,24):
            mask=present[v:v+25,u:u+25]
            if not mask.any():continue
            base=np.array((ORIGIN+(u+12)*4.,ORIGIN+(v+12)*4.,0.))
            mesh=Shape()
            ys,xs=np.nonzero(mask[:-1,:-1]|mask[1:,:-1]|mask[:-1,1:]|mask[1:,1:])
            for y,x in zip(ys,xs):
                col=srgb('337877') if z[v+y,u+x]>40 else srgb('326769')
                mesh.face(-108,col,[((x+i-12)*4.,(y+j-12)*4.,float(z[v+y+j,u+x+i]))
                    for i,j in ((0,0),(1,0),(1,1),(0,1))],
                    uv=[((x+i+u)*4.,(y+j+v)*4.) for i,j in ((0,0),(1,0),(1,1),(0,1))])
            B.put(mesh,base,solid=False)
            B.put(mesh,base,kind=11,flag=1,solid=False)

class Survey:
    def __init__(self,src):
        self.__dict__.update(dict(np.load(src/'fields.npz')))
    def height(self,x,y):
        return sample_world(self.top,x,y)

def build(source,dest,review):
    dest.mkdir(parents=True,exist_ok=True);review.mkdir(parents=True,exist_ok=True)
    fields=Survey(source)
    B=Batch()
    from scipy.spatial import cKDTree
    others=[(r.name,cKDTree(r.sample(2.)[:,:2]),r.width) for r in arterials()+ports()]
    with (dest/'Roads.tsv').open('w',encoding='utf-8',newline='\n') as out, (dest/'Tunnels.tsv').open('w',encoding='utf-8',newline='\n') as tunnels:
        for r in arterials()+ports():
            q=pavement(B,r,fields,others)
            if r.kind=='tube':
                for p in q[5:-5]:print(r.name,*[round(float(i),3) for i in p],round(r.width*.5+(.97 if r.side!='E' else 2.02),3),sep='\t',file=tunnels)
            slope=np.diff(q[:,2])/np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1)
            print(r.name,'grade',round(abs(slope).max(),4),np.round(q[abs(slope).argmax()],1))
            for p in q:print(r.name,*[round(float(i),3) for i in p],r.width,sep='\t',file=out)
    easement=np.zeros((4096,4096),'u1')
    for link in arterials():
        if link.name not in ('west','stone','viaduct','s8','oyster','basalt'):continue
        pixels=np.rint(link.sample(1.)[:,:2]+1024.).astype('i4')
        radius=link.width*.5+(4.8 if link.name=='viaduct' else 3.27)
        cv2.polylines(easement,[pixels],False,1,round(radius*2))
    for dock in ('s8','southwest','north_east'):
        x,y,z,_=DOCKS[dock]
        cv2.circle(easement,(x+1024,y+1024),13,1,-1)
    store(dest/'Clearance.bin',np.packbits(easement,bitorder='little').tobytes())
    for w in WARDS:pad_lanes(B,w)
    strait(B)
    docks(B)
    B.write(dest/'Roads.rdg')
    W=Batch()
    running_water(W,fields)
    W.write(dest/'Water.rdg')

if __name__=='__main__':
    import sys
    build(*map(Path,sys.argv[1:]))

