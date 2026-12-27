"""Align the actual asphalt, the edge lines and the painted interrupted line.
The old across coordinate on the pass (2.255) measured texture repeats. Its
texture contains both shoulders, so it must have one paved centre per road.
"""
import numpy as np

def rise(t):
    # A shallow 1.3% fall from a 5.4 cm centre crown into each existing gutter.
    return .054*(1.-abs(2.*t-1.))

def crown(p,i):
    raw,f=p.models[i]
    assert len(raw)%2==0 and len(raw)>=4
    left,right=raw[::2],raw[1::2]
    span=right[:,:3]-left[:,:3]
    assert np.max(abs(np.linalg.norm(span[:,[0,2]],axis=1)-8.2))<.02
    # Duplicate the ridge for separate slope normals. No subdivisions along a plane.
    mesh=np.stack((left,left*.5+right*.5,left*.5+right*.5,right),1).copy()
    t=np.array([0,.5,.5,1.],dtype=float)
    mesh[:,:,1]+=rise(t)[None,:]
    mesh[:,:,9]=.174+.652*t
    # A ten-metre course, keyed to the station of this piece of the continuous strip.
    # Retain continuity across the 60 m seams, even when driving around a bend.
    mesh[:,:,10]*=.4
    indices=[]
    for j in (0,2):
        x=mesh[:,j,:3]
        y=mesh[:,j+1,:3]
        n=np.cross(np.gradient(.5*(x+y),axis=0),y-x)
        n*=np.sign(n[:,1,None])
        n/=np.maximum(1e-8,np.linalg.norm(n,axis=1)[:,None])
        mesh[:,j:j+2,3:6]=n[:,None,:]
        for a in range(j,len(mesh)*4-4,4):
            indices.extend([(a,a+4,a+1),(a+4,a+5,a+1)])
    def topped(v,tri):
        # Keep UE's front face on the road side. The mesh Y axis is vertical.
        tri=np.asarray(tri,dtype='<u4').copy()
        a,b,c=v[tri,:3].transpose(1,0,2)
        reverse=np.cross(b-a,c-a)[:,1]<0
        tri[reverse]=tri[reverse,::-1]
        return tri
    vertices=mesh.reshape(-1,11)
    p.replace(i,vertices,topped(vertices,indices))
    for j in range(1,4):
        # Registration uses the measured axis of the wearing course. Preserve all
        # intentional gaps in the centre stripe, including truncated end pieces.
        v,tri=p.models[i+j]
        if not len(tri):continue
        assert len(v)==len(raw),i+j
        w=v.copy().reshape(-1,2,11)
        fraction=((w[:,:,:3]-left[:,None,:3])*span[:,None,:]).sum(2)/(span*span).sum(1)[:,None]
        assert np.min(fraction)>-.02 and np.max(fraction)<1.02
        w[:,:,1]=left[:,1,None]+fraction*span[:,1,None]+rise(fraction)+.005
        w[:,:,3:6]=np.where((fraction<.5)[:,:,None],mesh[:,0:1,3:6],mesh[:,3:4,3:6])
        w[:,:,6:9]=([.973,.787,.329] if j==3 else [.928,.932,.891])
        w=w.reshape(-1,11)
        p.replace(i+j,w,topped(w,tri))

def build(p):
    # Only the separately surveyed mountain strip uses the paired-station format.
    # The lanes in Pine Square and the bridge decks have their own UVs.
    for i in range(6503,6572,4):crown(p,i)
    print('applied single cross-section with a 54 mm crown to the mountain pass',flush=True)
