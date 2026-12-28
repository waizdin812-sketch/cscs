import numpy as np
def detail(v,f,slot):
    tri=f.reshape(-1,3)
    if slot==2:
        # Midpoint subdivision in the two adits. Use the same spatial field
        # for opposing faces and UV splits to keep edges sealed.
        p=v[tri,:3].mean(1)/100
        mask=(np.hypot(p[:,0]+737,p[:,1]+384)<26)|(np.hypot(p[:,0]-286,p[:,1]-1292)<26)
        if not mask.any():return v,f
        t=v[tri[mask]]
        for step in range(2):
            a,b,c=t.transpose(1,0,2)
            ab,bc,ca=(a+b)*.5,(b+c)*.5,(c+a)*.5
            t=np.concatenate([np.stack(q,axis=1) for q in [(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]])
        x,y,z=t[:,:,:3].transpose(2,0,1)/100
        t[:,:,:3]+=np.stack([5*np.sin(4*y+z)*np.cos(3*z+x),6*np.sin(5*z+x)*np.cos(3*x+y),7*np.sin(3*x+y)*np.cos(5*y+z)],2)
        a,b,c=t[:,:,:3].transpose(1,0,2)
        n=np.cross(c-a,b-a)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
        n[(n*t[:,0,3:6]).sum(1)<0]*=-1
        t[:,:,3:6]=n[:,None]
        vein=np.sin(z*13+x*2+y+np.cos(3*y))
        t[:,:,6:9]*=(.89+.14*vein+.21*(vein>.91))[:,:,None]
        print('mine',mask.sum(),len(t))
        return np.vstack([v,t.reshape(-1,11)]),np.r_[tri[~mask].ravel(),len(v)+np.arange(t.size//11)]
    if slot!=4 or len(v)!=4336:return v,f
    # The first 760 separate 4 m top quads span the seaward promenade.
    q=v[:3040].reshape(760,4,11)
    assert np.allclose(q[:,:,0],np.array([2564,2568,2568,2564])*100)
    rng=np.random.default_rng(441)
    q[:,1:3,0]+=rng.uniform(-4,4,(760,1))
    q[:,:,2]+=rng.uniform(-.38,.38,(760,1))
    q[:,:,9:]=q[:,:,:2]*.01
    pieces=[v];faces=[f];start=len(v)
    def add(t):
        nonlocal start
        pieces.append(t.reshape(-1,11))
        faces.append((start+4*np.arange(len(t))[:,None]+[0,2,1,0,3,2]).ravel())
        start+=4*len(t)
    for i in range(4):
        side=q[:,[i,i,(i+1)%4,(i+1)%4]].copy()
        side[:,1:3,2]-=11
        side[:,1:3,10]-=.11
        side[:,:,3:6]=[(0,-1,0),(1,0,0),(0,1,0),(-1,0,0)][i]
        side[:,:,6:9]*=.59
        add(side)
    # Two dark countersunk fasteners at each end of every plank.
    for end,sign in [(0,1),(1,-1)]:
        for frac in [.24,.76]:
            a=q[:,end];b=q[:,3-end]
            p=a*(1-frac)+b*frac
            p[:,0]+=sign*8
            p[:,2]+=.19
            p[:,6:9]=[.095,.083,.068]
            head=np.repeat(p[:,None],4,axis=1)
            head[:,:,:2]+=np.array([[0,-.91],[.91,0],[0,.91],[-.91,0]])
            head[:,:,9:]=head[:,:,:2]*.01
            add(head)
    print('deck',len(q))
    return np.vstack(pieces),np.concatenate(faces)
