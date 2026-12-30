"""Public walking strips through the existing station and mall entrances.

The navigation raster used to reserve the whole block, including the floor
under the public passage. Keep the service counters and turnstiles blocked.
The physical test routes below are in the exact same frames as the doors.
"""
import numpy as np
from region import Local,pi
from publicworks import measured_path
from arcades import PORTALS
from halls import CENTRE,BAY

def aisle(s,left,right,near,far):
    p=s.scene
    corners=np.asarray([s.xy(x,y) for x in (left,right) for y in (near,far)])
    c,r=np.floor(corners.min(axis=0)+1024).astype(int)
    i,j=np.ceil(corners.max(axis=0)+1024).astype(int)
    yy,xx=np.mgrid[r:j,c:i]
    x,y=np.moveaxis(s.local(np.stack((xx,yy),axis=-1)-1023.5),-1,0)
    walk=(x>=left)&(x<=right)&(y>=near)&(y<=far)
    p.nav[r:j,c:i][walk]=3
    p.stats['indoor_links']+=int(walk.sum())

def concourses(p):
    # The two diagonal entrances touch a corner of the cell under a
    # turnstile. The centre of the cell lies on the open tiled apron.
    for key in (17,21):
        s=p.line.shaft[key]
        aisle(s,-1.454,1.454,-4.611,-2.606)
        # A skewed 1 m cell can have its centre as far as 49 cm
        # inside the marker. Continue down the step-free middle lane
        # without clipping the 82 cm offset to either gate housing.
        aisle(s,-.541,.541,-3.048,-.204)
        measured_path(s,'lobby_metro'+str(2410+key),[(0.,-4.497,.012),(.0,-3.019,.03),(.0,.04,.015)],True)
    for j,(pos,a) in enumerate(((CENTRE,.11),(BAY,.084))):
        u=Local(p,pos,pi*.5-a)
        # The parallel handrails are 7.56 m apart. Keep the posts and
        # gates in their own cells. Finish on the public side of the gate.
        aisle(u,-1.19,1.19,-27.,-12.576)
        aisle(u,-2.749,2.749,-18.124,-12.682)
        measured_path(u,'lobby_hall'+str(2457+j),[(0.,-25.587,.02),(.0,-21.23,.02),
            (.0,-13.03,.053),(.0,-9.761,.019)],True)
    for j,((x,y,z,a,*_),pin) in enumerate(zip(PORTALS,[(1.29,-3.63),(1.24,-3.43),(1.29,-3.38)])):
        s=Local(p,(x,y,z),pi*.5-a)
        # Leave clearance for the historic planters either side of the
        # vestibule. Widen into the central cross-aisle inside the atrium.
        aisle(s,-1.072,1.072,-27.5,-11.206)
        aisle(s,-2.261,2.261,-13.207,-2.683)
        measured_path(s,'lobby_shops'+str(2459+j),[(0.,-25.714,.033),(.0,-21.22,.039),
             (0.,-14.313,.045),(.0,-5.472,.046),(*pin,.041)],True)

