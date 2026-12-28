"""Short rows of produce behind the rural dwellings. Share meshes between
slopes. Only the timber edge, furrows and the cold frame follow the ground.
"""
from mesh import Mesh,cos,sin,pi

def leafy(g,y,size,turn):
    # A broad outer cup of leaves gives way to an upright central rosette.
    for j in range(8):
        a=j*2.4+turn
        tip=(.175 if j<5 else .093)*size
        height=(.113+.01*j if j<5 else .222)*size
        color=(.201,.387,.108) if j<5 else (.456,.636,.162)
        def q(d,w,z):return (cos(a)*d*tip-sin(a)*w*size,y+sin(a)*d*tip+cos(a)*w*size,z*height)
        root=q(.0,0.,-.2)
        left=q(.618,-.065,.68)
        right=q(.624,.066,.659)
        centre=q(.643,0.,.468)
        head=q(1.,.009,1.)
        for tri in ((root,left,centre),(centre,left,head),(root,centre,right),(centre,head,right)):
            g.face(3,color,tri,normal=(0,0,1))

def shallot(g,y,size,turn):
    # Narrow blades, naturally bent away from the group, on a shorter spacing.
    for j in range(7):
        a=j*2.4+turn
        dx,dy=cos(a),sin(a)
        x0=dx*.038
        y0=y+dy*.038
        z=(.221+j*.014)*size
        top=(dx*.113,y+dy*.113,z)
        mid=(dx*.062,y+dy*.062,z*.629)
        color=(.214,.383,.169) if j<4 else (.28,.527,.163)
        left=(mid[0]-.011*dy,mid[1]+.011*dx,mid[2])
        right=(mid[0]+.011*dy,mid[1]-.011*dx,mid[2])
        g.face(3,color,[(x0,y0,-.03),right,left])
        g.face(3,color,[left,right,top])

def build(type_):
    g=Mesh()
    count=6 if type_=='shallot' else 4
    for j in range(count):
        # The outside plants have fewer neighbours and broader crowns.
        fn=shallot if type_=='shallot' else leafy
        fn(g,(j-(count-1)*.5)*(1.87/count),1.06 if j in (0,count-1) else .832+.048*j,1.76*j)
    return g

def plant(p,pose,slope,x,z,kind):
    key=('garden',kind)
    if key not in p.cache:p.register(key,build(kind))
    q=pose.copy()
    q[[3,11]]+=pose[[0,8]]*x+pose[[2,10]]*6.04
    q[7]+=z+.108
    q[6]+=slope
    p.put(key,'row_'+kind,q,kind=14)
