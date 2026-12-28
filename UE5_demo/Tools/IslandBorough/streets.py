"""Construct sidewalk, gutter, bay and carriageway in the same terrain frame."""
from plots import *
from sites import height
from fittings import *
from roads import gully
from edges import lamp,fence,curb_bed,privet,streetside
from civic import Blue
from sentry import watch

def surface(profile,q,d,local):
    x=abs(q)
    # Blend to the common height field at the party boundaries. The doorway
    # stays level through the whole sweep of an outward-opening leaf.
    drop=max(0.,min(1.,(1.76-x)/.796))*max(0.,min(1.,(d-5.127)/.932))
    if d<=6.23:
        val=profile+.205-.099*drop
        landing=max(0.,min(1.,(d-4.503)/1.424,(5.696-x)/1.18))
        edge=min(1.,max(0.,(5.976-x)/1.301))
        val*=1.-edge+landing*edge
        return val
    if d<6.57:return profile+.052
    if d<13.54:return profile+.071+.038*max(0.,1.-abs(d-10)/3.52)
    if d>16.27:return profile-.041
    return profile+.082

def pavement(lot,h,bay):
    r=Room()
    g,b=r.fixed,r.close
    def z(x,d):
        profile=height(h,lot.at(x,-d)[:2][None])[0]-lot.p[2]
        return float(surface(profile,x,d,lot))
    police=lot.role==4
    xs=[-6,-4.62,-3.172,-1.76,-.96,.96,1.76,3.172,4.62,6]
    lines=[(3.828,7),(4.503,7),(5.127,7),(5.769,7),(6.066,0),(6.23,0),(6.257,0),
           (6.545,8),(6.83,8),(8.1,8),(10.,8),(11.95,8),(13.526,8)]
    if bay and bay[1]>13.56:lines+=[(13.664,8),(15.902,8),(16.32,0)]
    else:lines+=[(13.758,0),(16.32,36)]
    # A shared break line at each paving panel. No incidental subdivision
    # of the long profiles, vertices occur at the grade breaks.
    grid=np.array([[(x,-d,z(x,d)) for d,_ in lines] for x in xs])
    for i in range(len(xs)-1):
        for j,(d,m) in enumerate(lines[:-1]):
            tone=stone if m in (7,0) else (.719,.667,.517) if m==36 else (.497,.536,.578)
            if d==6.257:tone=(.416,.407,.372)
            pts=[grid[i,j+1],grid[i+1,j+1],grid[i+1,j],grid[i,j]]
            for k in [1,2]:g.face(m,tone,[pts[0],pts[k],pts[k+1]],normal=(0,0,1))
    # Cap the edge of the raised concrete strip under the sill.
    for i in range(len(xs)-1):
        a,c=grid[i,0],grid[i+1,0]
        g.face(0,stone,[a,c,c-[0,0,.621],a-[0,0,.621]])
    # One metre of runout at each end of the street.
    for s in lot.ends:
        a=grid[-1 if s>0 else 0]
        for j,p in enumerate(a[:-1]):
            q=a[j+1]
            def foot(c):
                x=c[0]+s*(2.02 if -c[1]>6.2 else 1.121)
                return np.array([x,c[1],height(h,lot.at(x,c[1])[:2][None])[0]-lot.p[2]-.028])
            g.face(8 if -q[1]>6.26 else 0,stone,[p,q,foot(q),foot(p)],normal=(0,0,1))
    def stripe(x,y,w,d,col=Paper):
        for a,c in zip(np.linspace(x-w/2,x+w/2,max(2,round(w/1.322)+1))[:-1],
                       np.linspace(x-w/2,x+w/2,max(2,round(w/1.322)+1))[1:]):
            pts=[(v,-u,z(v,u)+.009) for v,u in [(a,y-d/2),(a,y+d/2),(c,y+d/2),(c,y-d/2)]]
            for k in (1,2):b.face(0,col,[pts[0],pts[k],pts[k+1]],normal=(0,0,1))
    for x in (-4.472,4.472):stripe(x,10.,2.704,.098)
    if police:
        for j in range(10):stripe(0,6.993+j*.638,1.668,.268,Bone)
    return r,z,stripe

def verge(add,origin,angle,width,station,hand):
    # Metal fence behind a double line of broad and upright evergreens.
    # One separate planter and gate shoulder on either side of the entrance.
    u=np.array([cos(angle),sin(angle),0.])
    v=np.array([-sin(angle),cos(angle),0.])
    def point(x,y,z):return origin+u*x+v*y+[0.,0.,z]
    n=round(width/1.224)
    add(('bed',width),lambda:curb_bed(width,True),'shrub_bed',origin,angle)
    add(('rail',n),lambda:fence(n),'gate_fence',point(0,.377,0),angle)
    count=round(width/.535)
    for k in range(count):
        tall=k==(0 if hand<0 else count-1)
        a=(k-(count-1)*.5)*width/count
        add(('privet',tall),lambda:privet(tall),'evergreen',
            point(a,.067*cos(k*1.89),.285),angle+2.39996*k,green=True)

def road(add,lot,h,roadside):
    r,z,stripe=pavement(lot,h,roadside)
    g,b=r.fixed,r.close
    if roadside and lot.role==4 and lot.door!=2311:
        bx,bd=roadside[:2]
        for s in (-1,1):
            stripe(bx,bd+s*1.146,5.345,.069,Bone)
            stripe(bx+s*2.68,bd,.071,2.281,Bone)
        # Stencilled chevrons at the two ends of the reserved pull-out.
        for k in (-1,1):
            stripe(bx+k*2.405,bd,.292,.076,Blue)
    add(('road',lot.door),lambda:r,'police_street',lot.p,lot.angle,civil=True)
    def inlet():
        u=Room()
        u.fixed=gully()
        return u
    q=-4.617
    add('inlet',inlet,'precinct_inlet',lot.at(q,-6.39,z(q,6.39)-.023),lot.angle,green=True)
    if lot.role==4:
        total=2.436 if lot.urban else 2.153
        centre=3.549 if lot.urban else 3.246
        side=-1 if roadside[0]>0 else 1
        for s in (-1,1):
            if lot.door==2311:
                # Huangying's operational yard already builds rails and
                # the front beds, with a reserved motor-pool exit opposite.
                for i in range(5):
                    add(('privet',i==4),lambda:privet(i==4),'evergreen',
                        lot.at(s*(2.286+i*.511),-4.752,.477),lot.angle+i*2.399,green=True)
            elif lot.urban and s==side:
                verge(add,lot.at(s*2.783,-4.483,.007),lot.angle,1.098,lot,s)
                add(('watch',False),lambda:watch(False),'duty_booth',
                    lot.at(s*4.976,-4.592,z(s*4.976,4.592)),lot.angle+s*pi/2)
            else:
                verge(add,lot.at(s*centre,-4.483,.007),lot.angle,total,lot,s)
            add(('side_rail',6),lambda:fence(6),'station_boundary',
                lot.at(s*(5.308 if lot.urban else 4.691),.183,-.053),lot.angle+pi/2)
        if lot.door==2311:
            add(('watch',True),lambda:watch(True),'duty_booth',lot.at(.716,-18.067,.21),lot.angle+pi)
    else:
        k={'shop':'produce','kitchen':'menu','bar':'menu','flat':'bicycle','net':'bicycle',
           'cinema':'bin','garage':'bicycle','arcade':'bin'}[lot.kind]
        x=-3.198 if k in ('bicycle','produce') else 2.874
        add(k,lambda:streetside(k),'street_'+k,lot.at(x,-4.284,z(x,4.284)),lot.angle)
    if lot.kind in ('station','post','shop','cinema','net','flat'):
        x=-5.517
        add('lamps',lamp,'precinct_lamp',lot.at(x,-5.834,z(x,5.834)),lot.angle)
    return z
