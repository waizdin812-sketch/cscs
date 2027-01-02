"""Flared aprons where the wharf lane and the old logging road branch off.

On the logging road a square end on each verge left both wheel tracks
catching the unpaved inside corner. At the tidal cottages the road dropped
towards the water before it cleared the edge of the cross street. Use the
original survey for stationing and bring the wearing course up under the
wheels. No adjacent town, road centre, plot or pier changes address.
"""
from pathlib import Path
import sys
import numpy as np
from forms import Shape,tone,WHITE,DARK
from parcels import Plot,Plans
from roads import ASPHALT,ROADSTONE,STEEL
from roadbook import arms
from motorgraph import check

JUNCTIONS={
    'logyard':(18,165.301,4.75,12.541),
    'tideline':(43,17.036,6.249,26.085),
}

def grade(road,s):
    """Surface of the new slab, in absolute metres, at the survey station."""
    q=road.at(s)[...,2]
    if road.name not in JUNCTIONS:return q
    _,z,last,run=JUNCTIONS[road.name]
    # Keep the whole end of the major street flat. A short vertical
    # transition joins the old running grade well before the first house.
    if road.name=='logyard':return q+.020*np.clip((run-s)/(run-last),0.,1.)
    t=np.maximum(.0,np.asarray(s)-last)
    width=run-last
    r=np.clip(t/width,0.,1.)
    z1=float(road.at(run)[2])
    slope=width*(road.at(run+1.)[2]-road.at(run-1.)[2])*.5
    return np.where(s<run,z+(z1-z)*(r-.32*r*(1.-r)**2)+(slope-(z1-z))*(r**3-r*r),q)

def paint(book,road):
    key=road.name
    ward,z,last,run=JUNCTIONS[key]
    a=Shape()
    far=Shape()
    p=Plot(book,ward,road.at(.0))
    # Rejoin the minor verge flush and disappear just below the original
    # wearing course at the last cross section.
    s=np.unique(np.r_[.482,np.linspace(1.,run,46),last,road.s[(road.s>.9)&(road.s<run-.01)]])
    s=s[np.r_[True,np.diff(s)>.031]]
    z=grade(road,s)-.013*np.clip((s-(run-1.08))/1.08,.0,1.)
    if key=='logyard':
        s0,s1,s2=2.91,5.52,9.414
        color=tone(ASPHALT,.935)
    else:
        s0,s1,s2=3.01,6.64,11.499
        color=tone(ASPHALT,1.042)
    w=np.interp(s,(0.,s0,s1,s2,run),(8.322,7.172,4.786,road.edge-.108,road.edge-.169))
    axis=road.at(s)-p.p
    axis[:,2]=z-p.p[2]
    directions=np.c_[road.cross(s),np.zeros(len(s))]
    def lane(t,up=.0):
        return axis+directions*np.broadcast_to(t,s.shape)[:,None]+[.0,.0,up]
    def strip(sheet,mat,shade,x,y,start=.0,stop=1.e3):
        for j in range(1,len(s)):
            if s[j-1]<start or s[j]>stop:continue
            sheet.face(mat,shade,[x[j-1],x[j],y[j],y[j-1]])
    edge1,edge2=lane(-w),lane(w)
    for sheet in (a,far):
        strip(sheet,106,color,edge1,edge2)
    # Ends and the exposed outer faces of the fill. Mark the side road,
    # leaving a continuous straight lane at the foot of the curve.
    for side in (-1.,1.):
        edge=lane(side*w)
        bottom=edge-[.0,.0,.94]
        strip(a,81,ROADSTONE,edge if side<0 else bottom,bottom if side<0 else edge)
        left=side*(road.half-.167)-.046
        strip(a,-120,WHITE,lane(left,.009),lane(left+.092,.009),s1,run-.44)
        if key=='tideline':
            x=side*(w-.578)
            u=lane(x-.008,.012)
            for i in range(10,len(u)-3,9):
                c=u[i];v=u[i+2]
                length=np.linalg.norm(v-c)
                if length<.2:continue
                a.strut(-91,DARK,c,v,.233,.032)
                for t in np.linspace(.05,.95,11):
                    d=c+(v-c)*t
                    a.strut(-91,STEEL,d+[-.105,.0,.013],d+[.105,.0,.013],.016,.015)
    # The give-way line is only on the departing half of the side road.
    for i in range(4):
        mid=-(i+.538)*(road.half-.092)*.25
        k=int(np.searchsorted(s,s1))
        v0=lane(mid-.201,.013);v1=lane(mid+.201,.013)
        w0=v0[k]+(v0[k+1]-v0[k])*(.19/(s[k+1]-s[k]))
        w1=v1[k]+(v1[k+1]-v1[k])*(.19/(s[k+1]-s[k]))
        a.face(-120,WHITE,[v0[k],w0,w1,v1[k]])
    p.pair(a,far)
    p.parcel(.0,.0,17.5,15.5,1)
    for distance in (3.86,22.74,36.81):
        v=road.at(distance)
        d=p.at()-v
        b=np.degrees(np.arctan2(d[1],d[0]))
        book.stamp(key+'lip'+str(int(distance)),v+[.0,.0,.173],float(b),-14.86,hour=13.72)
    print(key,'surface',np.round(z[::5],3),'max grade',abs(np.diff(z)/np.diff(s)).max())
    assert abs(np.diff(z)/np.diff(s)).max()<.167

def install(data,target,proof):
    links=arms(data)
    b=Plans(target,proof,'ZZJunctions')
    with (proof/'truck.views').open('w') as out:
        print('qa183\twheel\t0\t0\t0\t0\t12\t0',file=out)
        for key in JUNCTIONS:
            road=links[key]
            paint(b,road)
            for way in (-1.,1.):
                s=np.linspace(.0,JUNCTIONS[key][-1]+6.,90)[::int(way)]
                p=road.at(s)
                p[:,:2]+=way*road.cross(s)*1.101
                p[:,2]=grade(road,s)+.018
                check(out,key+('out' if way>0 else 'in'),p,.211)
    b.end()

if __name__=='__main__':install(*map(Path,sys.argv[1:]))

