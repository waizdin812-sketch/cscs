"""The closed rooms at the ends of the illegal extension and the original
return stair. Door leaves use the game's regular hinges and pawn sweeps.
"""
from undercroft import *
from marine import ring
from medical import cross

LANDING=2.08
LANE=.958

def descent(p):
    s=survey(p)
    g,b,m=Mesh(),Mesh(),Mesh()
    height0=PLANE-LOW
    # The cuts in both the footings and the terrain cap are open over precisely
    # this rectangle. Close only the three sides and the intermediate returns.
    for a in (-1,1):
        box(g,53,MINERAL,2.117*a,.0,(PLANE+LOW)*.5,.254,8.19,height0+.138)
    box(g,53,MINERAL,.0,4.111,(PLANE+LOW)*.5,4.476,.236,height0+.119)
    cap(g,53,MORTAR,.0,-4.115,LOW+CEIL,4.476,.24,height0-CEIL)
    cap(g,53,MORTAR,-1.144,-4.115,LOW,2.015,.24,CEIL+.014)
    box(g,9,RUST,.0,0.,(PLANE+LOW)*.5,.104,4.13,height0+.021)
    box(b,9,CABLE,.0,.0,PLANE+.121,.087,4.158,.426)
    for i in range(4):
        side=(-1)**i
        x=-side*LANE
        top=PLANE-i*FLIGHT
        end=top-FLIGHT
        if not i:cap(g,0,WAX,.0,-3.04,top-.184,4.,1.936,.184)
        for j in range(16):
            y=side*(-LANDING+.26*(j+.5))
            z=top-DOWN*(j+1)
            cap(g,0,tint(TILE,.871+.091*sin(i*11+j)),x,y,z-.183,1.941,.266,.183)
            box(b,9,CHAR,x,y+side*.103,z+.006,1.907,.041,.014)
            if j%3==0:
                box(m,9,OXIDE,-side*.137,y,z+.423,.051,.036,.824)
                box(m,9,OXIDE,-side*1.813,y,z+.411,.051,.036,.921)
            if j%4==1:
                box(m,59,STRIPE,x-side*.423,y+side*.132,z-.064,.39,.016,.034)
        # The free end is continuous between flights with no landing lip.
        cap(g,0,PEEL,.0,side*3.04,end-.191,4.012,1.933,.191)
        for rail in (.147,1.791):
            tube(b,9,RUST,(-rail*side,-side*LANDING,top+.833),(-rail*side,side*LANDING,end+.839),.043,8)
        for hand in (-1,1):
            x0=hand*1.986
            box(m,59,tint(STALE,.914+.24*sin(i)),x0,side*3.,end+.681,.027,2.019,1.351)
            box(m,9,CHAR,x0,side*3.,end+.04,.063,1.981,.076)
            tube(m,9,RUST,(hand*1.721,side*3.789,end),(hand*1.721,side*3.811,top),.098,8)
            box(m,9,ALGAE,hand*1.841,side*3.79,end+1.316,.271,.273,.091)
        if i<3:
            box(b,9,STALE,.0,side*3.985,end+1.353,1.437,.033,2.677)
            named(s.sub(.0,side*3.91,end+1.551,0. if side>0 else pi),'B%d'% (i+1),1.048,.532,
                '#173b30','#cdc7a7',second='旧 病 区',frame=OXIDE)
        s.sub(.0,3.391*side,end+2.323).put(luminaire(i,True),1)
        trace(s,'ward_return%d'%i,[(x,-side*3.15,top+.022),(x,-side*LANDING,top+.012),
                    (x,side*LANDING,end+.037),(x,side*3.,end+.022),(-x,side*3.,end+.021)])
    for xx in (-.134,2.117):
        box(g,1,MINERAL,xx,-5.197,LOW+CEIL*.5,.211,2.581,CEIL)
    box(g,0,TILE,.953,-5.226,LOW-.097,2.453,2.561,.194)
    box(g,53,MINERAL,.953,-5.226,LOW+CEIL+.083,2.453,2.571,.166)
    for xx in (-1.77,-1.43):
        tube(m,9,RUST,(xx,3.766,LOW),(xx,3.766,PLANE+2.931),.074,7)
    for yy in (-1.986,-.291,1.81):
        box(g,9,RUST,.0,yy,PLANE+.498,.073,.074,.994)
    box(g,9,CHAR,.0,.0,PLANE+.976,.079,4.108,.089)
    box(g,9,RUST,.0,3.967,PLANE+.992,4.239,.104,.071)
    for xx in (-1.956,1.956):
        box(g,9,OXIDE,xx,.0,PLANE+.992,.089,8.066,.091)
        for yy in (-3.88,-1.9,.237,2.132,3.947):
            box(g,9,OXIDE,xx,yy,PLANE+.482,.071,.079,1.014)
    # One emergency lamp at the bottom, with a dead tube beside it.
    named(s.sub(.96,-4.262,LOW+2.491,pi),'手术室    /    隔离区',1.719,.396,
          '#294035',second='B4    TREATMENT',frame=OXIDE)
    s.put(g,10,True);s.put(b,11);s.put(m,1)
    sound(s,'Duct',1.348,3.312,-5.296,14.,.256,2.,pitch=.653)
    sound(s,'Seep',-.86,-3.,-8.34,13.,.195,1.,pitch=.784)
    trace(s,'ward_bottom',[(LANE,-3.13,LOW+.03),(LANE,-5.017,LOW+.03),(LANE,-7.728,LOW+.03)])
    trace(s,'ward_entry',[(-LANE,-6.13,PLANE+.03),(-LANE,-3.134,PLANE+.03)])
    footprint(s,.0,.0,4.3,8.271,0,1,1)
    p.stats['old_stairs']=64

def bulkhead(s,k):
    g,b=Mesh(),Mesh()
    # Bearings and locks are fixed. The centre of the handle tracks the
    # leaf through its full rotation, including when opening from inside.
    for a in (-1,1):
        cap(g,9,OXIDE,a*.824,.0,.0,.13,.359,2.684)
        cap(b,9,STALE,a*.824,-.161,.0,.16,.062,2.655)
        for j in range(6):
            y=-.179
            z=.219+j*.428
            tube(b,9,RUST,(a*.822,y,z),(a*.822,y-.043,z),.033,6)
    cap(g,9,ALGAE,.0,.0,2.517,1.719,.36,.153)
    for z in (.431,1.352,2.156):
        tube(b,9,CHAR,(.74,-.013,z-.121),(.74,-.013,z+.135),.087,8)
    cross(b,-.94,-.269,1.874,.188,STRIPE)
    s.put(g,10,True);s.put(b,1)
    leaf=Mesh()
    box(leaf,9,STALE,0.,.74,1.251,.08,1.466,2.474)
    for a in (-1,1):
        box(leaf,9,ALGAE,.046*a,.74,.431,.032,1.223,.626)
        box(leaf,9,RUST,.045*a,.74,2.113,.034,1.173,.532)
        for j in range(11):
            z=.123+j*.216
            for y in (.094,1.397):
                tube(leaf,9,CHAR,(.04*a,y,z),(.067*a,y,z),.021,6)
        for z in (.155,.794,1.492,2.417):box(leaf,9,OXIDE,.052*a,.74,z,.038,1.393,.052)
        # The observation shutter has been welded shut. Recess the black
        # slit and leave the small threaded inspection bolts proud.
        box(leaf,9,CHAR,a*.062,.741,1.702,.052,.787,.299)
        box(leaf,9,TAR,a*.094,.741,1.688,.017,.636,.124)
        for i in range(6):box(leaf,9,MINERAL,a*.103,.493+i*.101,1.699,.019,.019,.153)
        for z in (.816,1.241):
            tube(leaf,9,RUST,(a*.053,1.201,z),(a*.229,1.201,z),.038,7)
        tube(leaf,9,OXIDE,(a*.216,1.201,.788),(a*.216,1.201,1.276),.042,9)
        for j in range(13):
            y=.16+j*.094
            z=.89+.068*sin(j*11.)
            leaf.face(9,OXIDE,[(.043*a,y,z),(.044*a,y+.046,z-.061),(.043*a,y+.051,z+.226)],normal=(a,0,0))
    s.scene.ward_gate(s.sub(.74,.0,.0,.5*pi),leaf)
    title=('旧手术室','隔离病房')[k]
    named(s.sub(.0,-.243,2.828),title,1.814,.389,'#4d1c15'if k else '#143932',
        '#bcb291',second=('OPERATING THEATRE   03','ISOLATION   06')[k],frame=OXIDE)
    trace(s,('operation_in','isolation_in')[k],[(.0,-1.743,.027),(.0,-.548,.026),(.0,.0,.027),(.0,2.391,.027)])
    sound(s,'Duct',-1.1,1.4,2.49,11.,.29,1.,pitch=.596+.019*k)

def shell(p):
    loc=tunnels()[0]
    site=survey(p)
    for k,end in enumerate(TARGETS):
        x,_,z=loc[end]
        s=site.sub(x,LEVEL,z)
        g,b=Mesh(),Mesh()
        width=(5.813 if not k else 6.45)
        d=8.62
        h=3.573
        cap(g,22,MORTAR,.0,d*.5,-.184,2*width,d+.134,.184)
        cap(g,53,PEEL,.0,d*.5,h,2*width,d+.173,.219)
        for a in (-1,1):
            cap(g,53,MORTAR,a*(width+.851)*.5,.0,-.136,width-.831,.234,h+.214)
            cap(g,53,MINERAL,a*width,d*.5,.0,.27,d+.161,h)
            box(b,22,STALE,a*(width-.142),d*.5,.811,.046,d,1.631)
            box(b,9,CHAR,a*(width-.127),d*.5,1.629,.133,d,.082)
            for j in range(50):
                y=.19+.17*j
                sz=.16+.961*(.5+.5*cos(j*1.472+a))
                b.face(36,tint(MOULD,.92+.249*sin(j)),[(a*(width-.132),y,h),
                    (a*(width-.139),y+.117,h),(a*(width-.14),y+.037,h-sz)],normal=(-a,0,0))
            for j in range(4):
                y=(j+.5)*2.126
                tube(b,9,OXIDE,(a*(width-.197),y,.027),(a*(width-.198),y,h),.044,7)
        cap(g,53,STALE,.0,d,.0,2*width,.266,h)
        cap(g,53,MORTAR,.0,.0,2.633,1.813,.23,h-2.597)
        s.put(g,10,True);s.put(b,1)
        bulkhead(s,k)
        sound(s,'Seep',-3.,4.19,1.732,11.,.24,2.,pitch=.783)
    descent(p)
