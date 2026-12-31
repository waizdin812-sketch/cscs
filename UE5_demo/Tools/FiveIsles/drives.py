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
        reach=min(6.2,.468*ln,.468*le)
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
    def yaw(points,sign):
        tangent=sign*np.gradient(points[:,:2],axis=0)
        return np.degrees(np.arctan2(tangent[:,1],tangent[:,0]))
    p=np.vstack((leave,dock[1:]))
    facing=np.r_[yaw(leave,1),yaw(dock,-1)[1:]]
    along=np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    assert (np.diff(along)>.00051).all()
    return p,facing,along

def connectors(roads):
    table={'silver':[],'36_37':[]}
    for row in (roads/'Roads.tsv').read_text().splitlines():
        v=row.split('\t')
        if v[0] in table:table[v[0]].append(list(map(float,v[1:4])))
    path=np.asarray(table['silver'])[::-1]
    main=np.asarray(table['36_37'])
    entry=int(np.argmin(np.linalg.norm(main[:,:2]-path[-1,:2],axis=1)))
    # Approach the actual T junction from the feeder and leave on the
    # western carriageway. No straight line is drawn through the hill.
    path=path[path[:,0]>5266.]
    main=main[0:entry][::-1]
    main=main[(main[:,0]>5100.)&(np.linalg.norm(main[:,:2]-path[-1,:2],axis=1)>11.)]
    middle=np.vstack((path,main))
    print('arcs',len(path),len(main),'samples',middle[0],path[-1],main[0],middle[-1])
    return middle

def reach(start,finish,crew,link):
    x,y,z=start
    u,v,h=finish
    if crew==1:
        return [start,(x,12.,z),*link,(5071.,-288.,11.081),(u,-288.,h),finish]
    if crew==2:
        return [start,(4863.87,y,z),(4863.87,1500.04,h),(u,1500.04,h),finish]
    if crew==3:
        return [start,(-1743.9,y,z),(-1743.9,v,h),finish]
    # Along and across the road through the mill yard.
    return [start,(-605.831,y,z),(-605.831,-3229.17,h),(-643.58,-3229.17,h),(-643.58,v,h),finish]

def paths(output,dest,source,chapters=None):
    f=Plans(output,dest,'Lanes')
    bays={}
    for s in ((chapters or output)/'Blocks_Chapters.tsv').read_text().splitlines():
        r=s.split('\t')
        if r[0]=='site' and r[3] in ('vehicle','park'):bays[int(r[1])]=r
    assert len(bays)==32
    link=connectors(source)
    proof=[]
    for key in sorted(bays)[:16]:
        a=bays[key];b=bays[key+10000]
        code=key-850000
        crew=code//100
        chain=reach(tuple(map(float,a[5:8])),tuple(map(float,b[5:8])),crew,link)
        q=Plot(f,int(a[2]),np.zeros(3))
        for home in (False,True):
            route=-code if home else code
            pts,facing,d=allocate(chain[::-1] if home else chain)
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
