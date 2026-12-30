"""Fit four influences per original LOD0 vertex against a set of representative grips."""
import struct

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from rig import Rig, norm, unit, unitrow


def sq(values):
    return np.sum(values * values, axis=-1)


def graph(r):
    v, idx = np.unique(r.v.round(3), axis=0, return_inverse=True)
    idx = idx.ravel()
    faces = idx[r.f]
    pairs = np.vstack([faces[:, [i, (i+1) % 3]] for i in range(3)])
    edges = np.unique(np.sort(pairs, axis=1), axis=0)
    edges = edges[edges[:, 0] != edges[:, 1]]
    dist = norm(v[edges[:, 0]] - v[edges[:, 1]])
    adj = coo_matrix((dist, edges.T), shape=(len(v), len(v))).tocsr()
    return v, idx, faces, edges, adj


def quantize(q):
    ids = np.argsort(-q, axis=1)
    np.put_along_axis(q, ids[:, 4:], 0., 1)
    q = np.round(255 * (q / q.sum(1)[:, None]))
    q[np.arange(len(q)), ids[:, 0]] += 255 - q.sum(1)
    assert q.min() >= 0.
    return q / 255.


def polar(a):
    shape=a.shape
    u,_,vt=np.linalg.svd(a.reshape(-1,3,3))
    u[:,:,2]*=np.sign(np.linalg.det(u@vt))[:,None]
    return (u@vt).reshape(shape)
def fitweights(r,poses,rad=.94,regular=.44,niter=130):
    pv,idx,tri,e,adj=graph(r)
    n=len(pv)
    nt=len(poses)
    w0=np.zeros((n,17))
    np.add.at(w0,idx,r.w)
    w0/=w0.sum(1)[:,None]
    dist=dijkstra(adj,directed=False,limit=3.*rad)
    spread=np.exp(-.5*(dist/rad)**2)
    spread=spread/spread.sum(1)[:,None]
    prior=spread@w0
    cand=np.argsort(-prior-.11*w0,axis=1)[:,:4]
    ok=(np.take_along_axis(prior+.11*w0,cand,1)>.00065)
    # Preserve the cuff, end of the arm and joints with no connected neighbours.
    lock=(pv[:,1]<-6.05)|(w0[:,0]>.01)|(ok.sum(1)<2)
    prior=prior+.14*(w0-prior)
    prior[lock]=w0[lock]
    seed=np.take_along_axis(prior,cand,axis=1)*ok
    seed/=seed.sum(1)[:,None]
    ok[lock]=False
    p=[];a=[]
    for g in poses:
        t,b=r.pose(g)
        p.append(t);a.append(b)
    p,a=np.array(p),np.array(a)
    # Per-candidate position from the original bind offset.
    delta=(pv[:,None]-r.p[cand])
    moved=p[:,cand]+(a[:,cand]@delta[None,:,:,:,None])[...,0]
    raw=np.einsum('tnij,ni->tnj',moved,seed)
    proj=prior@a.reshape(nt,17,9)
    i,j=e.T
    el=norm(pv[i]-pv[j])
    edge=polar((proj[:,i]+proj[:,j]).reshape(nt,-1,3,3))
    expect=(edge@(pv[i]-pv[j])[None,:,:,None])[...,0]
    wlen=np.clip(.5/(el+.24),.24,1.3)[None,:]/nt
    x,y,z=tri.T
    n0=np.cross(pv[y]-pv[x],pv[z]-pv[x])
    area=norm(n0)
    tg=area>.0007
    x,y,z=x[tg],y[tg],z[tg]
    n0=n0[tg]
    area=area[tg]
    face=polar((proj[:,x]+proj[:,y]+proj[:,z]).reshape(nt,-1,3,3))
    bn=(face@(n0/area[:,None])[None,:,:,None])[...,0]
    wf=1.21/(area[None,:]+.095)/nt
    # Accumulate gradients on the original vertices shared across UV islands.
    def scatter(ind,g):
        return np.array([np.bincount(ind,weights=h,minlength=n) for h in g.reshape(-1,len(ind),3).transpose(0,2,1).reshape(-1,len(ind))]).reshape(nt,3,n).transpose(0,2,1)
    def pack(par):
        w=seed.copy()
        w[ok]=par
        return w/np.maximum(1.e-6,w.sum(1)[:,None]),w.sum(1)[:,None]
    # Penalise edge stretch and triangles collapsing through the palm.
    def evaluate(par):
        w,scale=pack(par)
        v=np.einsum('tnij,ni->tnj',moved,w)
        diff=v-raw
        wdiff=w-seed
        E=.017/nt*np.sum(diff**2)+regular*np.sum(wdiff**2)
        G=.017/nt*diff
        length=v[:,i]-v[:,j]
        offset=length-expect
        span=np.maximum(1.e-8,norm(length))
        sedge=span-el[None,:]
        E+=np.sum(wlen*(sedge**2+.19*sq(offset)))
        grad=wlen[:,:,None]*(length*(sedge/span)[:,:,None]+.19*offset)
        G+=scatter(i,grad)-scatter(j,grad)
        c=v[:,y]-v[:,x];d=v[:,z]-v[:,x]
        f=np.sum(np.cross(c,d)*bn,axis=2)
        gap=np.minimum(f-.56*area[None,:],0.)
        E+=np.sum(wf*gap**2)
        dn=bn*(wf*gap)[:,:,None]
        dy=np.cross(d,dn);dz=np.cross(dn,c)
        G+=scatter(y,dy)+scatter(z,dz)-scatter(x,dy+dz)
        g=np.einsum('tnij,tnj->ni',moved,G)+regular*wdiff
        g=(g-np.sum(g*w,axis=1)[:,None])/np.maximum(scale,1.e-6)
        return .5*E,g[ok]
    opt=minimize(evaluate,seed[ok],jac=True,method='L-BFGS-B',bounds=[(0.,1.)]*ok.sum(),
             options={'gtol':5.e-6,'maxiter':niter,'ftol':1.e-8})
    q,_=pack(opt.x)
    table=np.zeros_like(w0)
    np.put_along_axis(table,cand,q,1)
    weights=quantize(table)[idx]
    print('relax',r.name,'E',round(opt.fun,4),'steps',opt.nit,'affected',int((abs(weights-r.w).max(1)>.002).sum()),'vertices',len(pv))
    return weights

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def smoothnorm(r,basis,strength=.89):
    axes=basis[r.raw,:9].reshape(-1,3,3)
    orig=unitrow(axes[:,2])
    # Smooth the normals across UV splits. Preserve sharp features of
    # buckles and the back of the wrist. Avoid averaging across shell faces.
    q=orig.copy()
    loc=r.v@r.basis.T
    ids=cKDTree(loc)
    for i,j in enumerate(ids.query_ball_point(loc,.055)):
        a=np.maximum(0.,orig[j]@orig[i]+.26)
        q[i]=unit((orig[j]*a[:,None]**.3).sum(0))
    v,lnk,tri,e,adj=graph(r)
    scatter=np.zeros_like(v)
    np.add.at(scatter,lnk,q)
    scatter=unitrow(scatter)
    base=unitrow((adj@scatter)[lnk])
    q=unitrow(q+.17*base)
    k=(strength*smooth(-9.,-6.,r.v[:,1])+.94*(1.-smooth(-16.,-10.,r.v[:,1])))
    q=unitrow(orig+(q-orig)*k[:,None])
    tc=unitrow((axes@q[:,:,None])[:,:,0])
    print('smooth',r.name,'tangent normal Z',np.round(np.quantile(tc[:,2],[0.,.10,.50,.90]),3),'changed',int((tc[:,2]<.99).sum()))
    return np.clip(np.round((tc+1.)*127.5),0,255).astype(np.uint8)

def assemble(model,examples,folder):
    original=Rig(model,1,folder)
    default, basis = original.default, original.tangents
    mapping=original.order
    width=[2721,3080][model]
    knife=[764,344][model]
    if len(default)!=width:
        raise ValueError("Reimported mesh has a different LOD0 layout")
    data=np.zeros((width,12),np.uint8)
    data[:,0]=default
    data[:,4]=255
    data[:,8:11]=[128,128,255]
    mask=np.zeros(width,bool)
    allowed=set(default[knife:])
    for side in [1,-1]:
        r=Rig(model,side,folder)
        keys=r.raw
        assert min(keys)>=knife and not mask[keys].any()
        mask[keys]=True
        target=fitweights(r,examples[r.name])
        assert target.shape==r.w.shape and np.allclose(target.sum(1),1.)
        idx=np.argsort(-target,axis=1)[:,:4]
        joints=mapping[r.ids][idx]
        q=np.round(np.take_along_axis(target,idx,1)*255.).astype(int)
        assert set(joints[q>0].ravel())<=allowed
        data[keys,:4]=np.where(q,joints,0)
        data[keys,4:8]=q
        if model:
            seam=default[keys]==(38 if side>0 else 20)
            data[keys[seam],:8]=0
            data[keys[seam],0]=default[keys[seam]]
            data[keys[seam],4]=255
        data[keys,8:11]=smoothnorm(r,basis)
        data[keys,11]=np.where(r.idx==0,255,0)
    assert mask[knife:].all()
    assert (data[:,4:8].sum(1)==255).all()
    assert (data[:knife,0]==default[:knife]).all()
    return struct.pack('<4sHH',b'GVA1',width,knife)+data.tobytes()
