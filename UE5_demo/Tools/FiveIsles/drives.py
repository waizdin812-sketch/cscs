"""Kerb-to-kerb daily movements, with a forward start and reversing bay.
Keep the body yaw independent of tangent while reversing. All elevations on
the interurban leg come from the paved sections used by the road renderer.
"""
import sys
from pathlib import Path
import math
import numpy as np
from parcels import Plans,Plot

def unit(a):
    return a/max(.0000001,np.linalg.norm(a[:2]))

def eased(stations):
    result=[]
    def line(p):
        if result:
            d=np.linalg.norm(p-result[-1])
            if d<.01:return
            result.extend(np.linspace(result[-1],p,1+math.ceil(d/1.82))[1:])
        else:result.append(p)
    line(stations[0])
    for i in range(1,len(stations)-1):
        a,b,c=stations[i-1:i+2]
        d=b-a;e=c-b
        ln,le=np.linalg.norm(d[:2]),np.linalg.norm(e[:2])
        if min(ln,le)<.005:continue
        reach=min(6.2,(.879 if i==1 else .468)*ln,(.879 if i+2==len(stations) else .468)*le)
        p=b-reach*unit(d);q=b+reach*unit(e)
        line(p)
        for f in np.linspace(0.,1.,math.ceil(reach/.441)+1)[1:]:
            result.append((1.-f)**2*p+f*f*q+(2.*f*(1.-f))*b)
    line(stations[-1])
    return np.asarray(result)

def allocate(chain):
    a=np.array(chain)
    d=a[-2]-a[-3]
    stop=a[-2]+unit(d)*5.723
    leave=eased(np.array([*a[:-2],stop]))
    dock=eased(np.array([stop,a[-2],a[-1]]))
    # Lane samples are not uniformly spaced. Measure a tangent over an
    # axle span rather than the two next knots (sometimes 5 cm apart).
    # Share the body direction, including at the stop to select reverse.
    from driveclock import tarmac,angle
    p=np.vstack((leave,dock[1:]))
    move=np.ones(len(p))
    move[len(leave)-1:]=-1.
    along,_,radians,_=tarmac(p,move)
    facing=angle(np.degrees(radians))
    assert (np.diff(along)>.00051).all()
    return p,facing,along

def connectors(roads):
    """Use the same surveyed lanes and turns as taxis and scheduled cars.

    Both club garages in the port are beyond the junction at ward 36.
    Continue into its western block, instead of aiming across the square.
    The last few metres in the manor and mill yards extend the lane
    tangents into the original private hardstands.
    """
    from motorgraph import motorways,junctions,joined
    from feeders import public_streets
    arms,original=motorways(roads)
    lanes=public_streets(arms,original)
    turns=junctions(lanes)
    paths={}
    for back in (False,True):
        sign='+' if back else '-'
        feeder=lanes['silver'+sign]
        link=next(v for v in lanes.values() if v.source=='36_37' and
                  (v.a,v.b)==((36,feeder.a) if back else (feeder.b,36)))
        block=lanes['35_36'+sign]
        first,last=(block,feeder) if back else (feeder,block)
        paths[back]=joined(first.xyz,turns[first.key,link.key],link.xyz,
                           turns[link.key,last.key],last.xyz)
    return paths,lanes['ridge+'].offset

def reach(house,office,crew,link,back):
    start,finish=(office,house) if back else (house,office)
    x,y,z=start
    u,v,h=finish
    if crew==1:
        # Both entrances are perpendicular to an east/west street.
        # Keep the start of the first bend clear of its gateposts.
        street=link[0][back]
        # The full street turns back on itself. Clip only its two
        # ends, on either side of the bend above the harbour.
        crown=int(np.argmax(street[:,0]))
        if back:
            mask=(street[:,0]>x+14.)&((np.arange(len(street))<=crown)|(street[:,0]>u+15.))
        else:
            mask=(street[:,0]>u+14.)&((np.arange(len(street))>=crown)|(street[:,0]>x+15.))
        path=street[mask]
        assert len(path)>100 and np.max(np.linalg.norm(np.diff(path,axis=0),axis=1))<5.
        # The westbound lane passes north of the median. Eastbound
        # traffic uses the garage side of the residential carriageway.
        near=path[0]
        far=path[-1]
        assert abs(near[1]-y)<36. and abs(far[1]-v)<36.
        return [start,(x,near[1],near[2]),*path,(u,far[1],far[2]),finish]
    if crew==2:
        # Private courtyard, entirely clear of the public route.
        a,b,c=house
        d,e,f=office
        # Give the rear overhang time to clear the last garage post
        # before starting the turn, including the long coupé in bay 203.
        road=[house,(4864.84,b,c),(4864.84,1500.04,f),(d,1500.04,f),office]
        return road[::-1] if back else road
    if crew==3:
        # A wide concrete apron serves the tavern and the petrol pumps.
        lane=-1744.+link[1]*(-1. if back else 1.)
        return [start,(lane,y,z),(lane,v,h),finish]
    # The mill's short narrow feeder widens to a two-way hammerhead.
    # Swing clear of the weigh house and keep both left turns inside
    # the stone apron. Its pickup bay also faces west on the way out.
    side=-1. if back else 1.
    a,b,c=house
    d,e,f=office
    first=-605.831+1.66*side
    second=-643.58+1.66*side
    across=-3232.-1.58*side
    road=[house,(first,b,c),(first,across,c),(second,across,f),(second,e,f),office]
    return road[::-1] if back else road

def paths(output,dest,source,chapters=None):
    f=Plans(output,dest,'Lanes')
    bays={}
    for s in ((chapters or output)/'Blocks_Chapters.tsv').read_text(encoding='utf-8').splitlines():
        r=s.split('\t')
        if r[0]!='site' or r[3] not in ('vehicle','park'):continue
        key=int(r[1])
        if 850100<=key<850500 or 860100<=key<860500:bays[key]=r
    assert len(bays)==32
    link=connectors(source)
    proof=[]
    for key in sorted(bays)[:16]:
        a=bays[key];b=bays[key+10000]
        code=key-850000
        crew=code//100
        house=tuple(map(float,a[5:8]))
        work=tuple(map(float,b[5:8]))
        q=Plot(f,int(a[2]),np.zeros(3))
        for home in (False,True):
            route=-code if home else code
            pts,facing,d=allocate(reach(house,work,crew,link,home))
            for y,slot in zip((facing[0],facing[-1]),((b,a) if home else (a,b))):
                assert abs((y-float(slot[8])+180)%360-180)<1,(slot,y)
            for j,(v,t,r) in enumerate(zip(pts,facing,d)):
                f.record('drive',route,*v,t,r)
                proof.append((route,*v,t,r))
                if home and j%5!=0:continue
                # Test the wheel corridors as well as the vehicle centre.
                if j%3==0 or j==len(pts)-1:
                    z=math.radians(t)
                    for w in (-.892,0.,.892):
                        destp=v+np.array([-math.sin(z)*w,math.cos(z)*w,0.])
                        f.test('wheels'+str(route)+'_'+str(j)+'_'+str(int(w*10)),destp)
            print('key',route,'distance',round(d[-1],2),'samples',len(pts),'steepest',abs(np.diff(pts[:,2])/np.diff(d)).max().round(3))
        x,y,z,aim=map(float,a[5:9]);t=math.radians(aim)
        for j,(dx,dy,eye) in enumerate(((5.2,-3.711,.161),(2.11,3.93,-.418),(-.57,-1.164,-.223))):
            q.shot('vehicle'+str(code)+'_'+str(j),x+dx*math.cos(t)-dy*math.sin(t),y+dx*math.sin(t)+dy*math.cos(t),
                z+eye,aim+math.degrees(math.atan2(-dy,-dx)),-9 if j<2 else -19,hour=7.01 if crew!=4 else 6.008)
    np.savetxt(dest/'route.tsv',proof,fmt='%d\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f')
    f.end()

if __name__=='__main__':paths(*map(Path,sys.argv[1:5]))
