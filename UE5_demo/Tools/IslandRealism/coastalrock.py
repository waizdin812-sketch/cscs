"""Weathered bedrock aprons around reclaimed headlands. The lower shore
breaks into asymmetric shelves before it meets the soundings. Mask the
active quays, rail clearances, the inherited island and every approach.
"""
import numpy as np
from math import pi,sin,cos
from causeways import window,coast_noise
from region import smooth, height,sample
from bluffs import pitched
import cv2

# u, v, half-length along strike, width, angle, crest above sea
TONGUES={
    0:[(-182.,201.,99.,22.7,-.212,3.86),(-76.,196.,58.,19.,.28,2.89),
       (71.,196.,71.,28.,.156,3.06),(198.,184.,67.,27.,-.302,4.16),
       (249.,138.,64.,31.,-1.002,3.53),(256.,27.,41.,31.,-.366,4.27),
       (255.,-32.,73.,18.,1.013,2.28),(242.,-91.,70.,31.,-.772,4.18),
       (-261.,71.,68.,40.,-1.131,3.42),(-267.,-21.,56.,31.,.693,2.67)],
    2:[(-691.,242.,73.,47.,-.758,6.24),(-572.,281.,99.,52.,-.176,5.32),
       (-362.,297.,97.,37.,-.183,4.91),(-263.,289.,88.,31.,.33,4.33),
       (-108.,309.,75.,38.,.064,2.72),(170.,282.,136.,46.,.123,4.122),
       (431.,303.,142.,42.,.104,6.77),(626.,277.,75.,43.,-.29,3.32),
       (697.,205.,71.,48.,-.282,4.12),(493.,145.,154.,42.,-.038,4.96),
       (286.,113.,78.,56.,.446,5.33),(-251.,47.,68.,49.,.421,5.64),
       (-538.,148.,127.,46.,.086,4.63),(-183.,-137.,76.,38.,.626,4.43),
       (-97.,-160.,62.,33.,.371,2.18),(58.,-172.,69.,34.,.074,2.072)],
    3:[(86.,77.,49.,26.,.896,2.414),(96.,13.,34.,22.,.23,2.86),
       (82.,-69.,52.,25.,.821,3.39),(18.,-94.,38.,26.,.072,2.17)],
    4:[(-154.,58.,35.,23.,-1.004,2.14),(-104.,91.,47.,26.,.29,1.86),
       (123.,79.,44.,14.,.141,1.62),(159.,36.,26.,19.,1.017,2.42)],
    5:[(-156.,56.,43.,21.,-.764,2.92),(152.,27.,28.,19.,-.47,1.83)]
}

def shelves(p):
    rng=np.random.default_rng(162283)
    for j,arcs in TONGUES.items():
        s=p.sites[j][1]
        u0,v0,r,_,_,_=np.array(arcs).T
        h,world,u,v=window(s,((u0-r).min(),(u0+r).max(),(v0-r).min(),(v0+r).max()),46.)
        form,rubble=coast_noise(u.shape,167237+j,(45.,19.,8.,3.7))
        outer=np.full_like(h,-41.)
        for a,b,length,width,yaw,high in arcs:
            x=(u-a)*cos(yaw)+(v-b)*sin(yaw)
            y=(v-b)*cos(yaw)-(u-a)*sin(yaw)
            sigma=np.hypot(x/length,(y+.064*width*np.sin(.083*x))/width)
            bank=sigma+.20*form+.038*rubble
            land=high*(1.-smooth((bank-.26)/.86))-.28
            land-=13.1*smooth((bank-1.)/.32)
            land+=(rubble*.88+form*.69)*(1.-smooth((bank-1.11)/.156))
            np.maximum(outer,land,out=outer)
        fit=smooth((np.minimum(world+1024,3072-world).min(axis=2)-4.)/10.)
        fit*=1.-smooth((h-2.46)/4.6)
        # Dry shelves merge into, never over, the original high ground.
        prev=height(p.orig,world)
        safe=(sample(p.clear,world)==0)&(sample(p.road,world)<44)&(sample(p.roof,world)==0)
        fit*=safe*(1.-smooth((prev+.71)/3.21))
        if j in (4,5):fit*=smooth((v-5.)/13.)
        if j==3:fit*=smooth((abs(u-60.)-6.)/11.)
        # Ease back into deep water outside each tongue.
        fit*=smooth((outer+12.)/6.)
        lift=fit*np.maximum(outer-h,0.)
        h+=lift
        p.stats['tidal_shelf_cells']+=int(np.count_nonzero((lift>.8)&(h>.06)))
        # Small shore-cut rock bands cross the water line. Align their
        # sloping faces with the local strike instead of the road axes.
        gy,gx=np.gradient(h,2.)
        valid=(h<2.01)&(h>-.94)&(h>prev+1.66)&(fit>.75)&safe
        valid&=cv2.distanceTransform(np.uint8(safe),cv2.DIST_L2,5)>4.
        for iy,ix in np.argwhere(valid)[::7]:
            if rng.random()>.62:continue
            x,y=world[iy,ix]
            tilt=np.arctan2(gy[iy,ix],gx[iy,ix])+rng.uniform(-.26,.26)
            n=int(rng.integers(3,8))
            power=rng.uniform(.56,1.69)
            for k in range(n):
                t=(k-(n-1)*.5)*power*.59
                q=rng.uniform(-.46,.46)
                pos=(x+q*cos(tilt)-t*sin(tilt),y+q*sin(tilt)+t*cos(tilt))
                scale=power*rng.uniform(.462,1.323)
                z=height(p.h,[pos])[0]-.5*scale
                pitched(p,int(rng.choice([8,9,20,22])),(*pos,z),tilt+rng.uniform(-.32,.32),
                        rng.uniform(.073,.42),(scale*1.02,scale*.78,scale*1.488),11 if k<2 else 1)
                p.stats['shore_rocks']+=1
