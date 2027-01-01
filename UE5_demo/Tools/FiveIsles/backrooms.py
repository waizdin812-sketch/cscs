"""Short indoor routines in the five existing hideouts.

Each lane remains inside a room or takes an open arch. None can reveal a
secret passage by walking through its closed leaf. The yard route in ward
one meets the visitors to the old film archive on the exposed front walk.
"""
import numpy as np
from cellars import CAVES,DEPTH

# Individual work surfaces are kept apart and off the principal stair line.
TRAFFIC={
    1:[((-5.12,-3.36),(-5.12,-.53)),
       ((-2.25,1.121),(-2.25,-1.864)),
       ((3.931,3.12),(4.47,2.11),(5.6,1.55))],
    2:[((-1.813,3.927),(-1.813,1.577)),
       ((1.344,-1.287),(1.344,-2.29)),
       ((-3.272,-4.115),(1.446,-4.115))],
    3:[((-4.,-1.433),(-3.927,.392)),
       ((-2.814,-4.017),(1.973,-4.017)),
       ((4.,1.61),(4.,-1.86))],
    4:[((-6.,1.823),(-6.,-2.823)),
       ((-3.381,-4.026),(1.232,-4.026)),
       ((3.986,1.774),(3.986,-1.011),(2.974,-1.038))],
    5:[((-4.917,1.636),(-4.917,-2.142)),
       ((-3.212,-3.32),(-1.87,-3.32),(-.893,-3.506)),
       ((4.576,-3.623),(4.491,1.884))]
}

def local_trips(wards):
    routes={}
    for cell,(_,ward,(x,y,z),w,*other) in enumerate(CAVES,1):
        if ward!=1 and ward not in wards:continue
        site=8000+cell
        if cell==1:
            routes[ward*1000+200]=(site,8101,np.array([[x-w*.5-1.2,y-9.3,z],[x-3.,y-9.38,z],[x,y-9.38,z]]))
        for slot,points in enumerate(TRAFFIC[cell],1):
            track=np.array([[x+i,y+j,z-DEPTH] for i,j in points])
            routes[ward*1000+400+slot]=(site,site,track)
    return routes
