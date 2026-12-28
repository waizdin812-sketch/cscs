"""Rooted road margins for the mask, the surveyed pine street and the high pass.

A transect has an edge point, an inland normal and a pavement elevation.
Use the *actual* fall across the verge. A dry road cutting, a silty
catchment and an occupied frontage must not use the same ground cover.
"""
from collections import Counter,defaultdict
from math import atan2,pi,cos,sin
from scipy.spatial import cKDTree
import numpy as np
from mesh import Mesh,transform
from sites import height

def strata(number):
    """Stone split on a bedding plane, with a buried foot and exposed broken face."""
    m=Mesh()
    rng=np.random.default_rng(76213+number)
    r=rng.uniform
    coat=np.array([(.374,.349,.282),(.3,.297,.271),(.421,.396,.344),(.329,.322,.287),(.342,.314,.265),(.358,.312,.254)][number])
    # Align long facets to the toe of the slope. The upper bed tapers
    # back into the cut. Small talus fragments share the orientation.
    for j in range((2,4,3,3,1,5)[number]):
        x,y=(0.,0.) if not j else (r(-.891,1.068),r(-.44,.33))
        width=(1.76 if number<4 else 1.092) if not j else r(.197,.744)
        thick=width*r(.355,.592)
        high=thick*r(.418,.823)
        outline=[(-.515,-.256),(-.225,-.563),(.295,-.427),(.493,-.191),(.469,.247),(.081,.521),(-.413,.361)]
        tilt=r(-.15,.15)
        foot,ledge,top=[],[],[]
        for u,v in outline:
            a,b=u*r(.79,1.181),v*r(.891,1.127)
            foot.append((x+a*width*.832,y+b*thick*.844,-thick*.52))
            ledge.append((x+a*width,y+b*thick,high*(r(-.17,.14)+.527+tilt*u)))
            top.append((x+(a*.743-.062)*width,y+(b*.636+.094)*thick,high*(.96+tilt*u+.143*v+r(-.071,.06))))
        for i in range(len(top)):
            m.face(35,coat*.672,[foot[i-1],foot[i],ledge[i],ledge[i-1]])
            m.face(35,coat*r(.876,1.074),[ledge[i-1],ledge[i],top[i],top[i-1]])
        for i in range(1,len(top)-1):m.face(35,coat,[top[0],top[i],top[i+1]])
    return m

class Banks:
    def __init__(self,pack,plots,approaches):
        self.p,self.plots,self.entry=pack,plots,approaches
        self.sections=defaultdict(list)
    def run(self,kind,p,n,z):
        if len(p)<2:return
        delta=p[1:]-p[:-1]
        spans=np.linalg.norm(delta,axis=1)
        # Sample in road metres, irrespective of vertex density.
        ends=np.r_[0.,np.cumsum(spans)]
        step={'verge':3.272,'pine':1.473,'pass':1.741,'street':4.438}[kind]
        if ends[-1]<step*1.5:return
        d=np.arange(.769,ends[-1]-.571,step)
        i=np.searchsorted(ends,d,side='right')-1
        a=(d-ends[i])/np.maximum(.001,spans[i])
        u=n[i]+a[:,None]*(n[i+1]-n[i])
        length=np.linalg.norm(u,axis=1)
        ok=(length>.811)&(spans[i]<14.9)
        if not ok.any():return
        q=np.c_[p[i]+a[:,None]*delta[i],u/np.maximum(length[:,None],.001),z[i]+a*(z[i+1]-z[i])]
        self.sections[kind].append(q[ok])

    def place(self,mask):
        p=self.p
        p.cache['sedge']= [(-5,0)]
        p.cache['hawthorn']=[(-3,0)]
        for i in range(6):p.register(('strata',i),strata(i))
        # A cleared plot, its steps and its connection to the road are
        # never populated. Include the two playable ruins' approach gates.
        entrances=cKDTree([[x+nx*j,y+ny*j] for x,y,_h,nx,ny in p.portals
                          for j in range(0,19,2)])
        emitted=Counter()
        used=set()
        stones=set()
        masks=np.asarray(mask)
        for idx,kind in enumerate(('pine','pass','street','verge')):
            if not self.sections[kind]:continue
            rng=np.random.default_rng(idx*47+524978)
            r=rng.uniform
            road=np.vstack(self.sections[kind])
            uv,normal,alt=road[:,:2],road[:,2:4],road[:,4]
            pivot=height(p.h,uv)
            slope=height(p.h,uv+normal*4.)-pivot
            toe=height(p.h,uv+normal*1.45)-pivot
            # Terrain masked roads use the same surface as the simulation.
            # Freestanding meshes above the cut can be bridges. Leave these
            # and any retaining structure alone.
            wild=kind!='street'
            passroad=kind in ('pine','pass')
            near=p.near.query(uv)[0]
            open_edge=(near>(14.5 if passroad else 20.75))&(alt>1.453)
            open_edge&=(abs(alt-pivot)<(.945 if passroad else .245))
            open_edge&=(self.entry.query(uv)[0]>4.85)
            if kind=='pine':
                # Preserve the two junction fans.
                open_edge&=np.minimum(abs(uv[:,0]+318),abs(uv[:,0]+216))>6.224
            print('bank',kind,'transects',len(uv),'clear',open_edge.sum(),'height gap',np.round(np.percentile(abs(alt-pivot),[5,50,95]),2))
            if not open_edge.any():continue
            # Grazed margins form connected drifts. Swales feed the fern
            # patches. Convex, dry slopes expose shale at the road cut.
            a,b=uv.T
            stand=np.clip(.522+.279*np.sin(.132*a+.093*b)+.158*np.cos(.63*a-.287*b)
                           +.21*np.sin(.066*b-.063*a)-.15*toe+.224*(toe<slope*.24),0,1)
            candidates=[]
            for i in np.flatnonzero(open_edge):
                cut=abs(slope[i])>.478
                start=2.394 if not wild else 1.446 if passroad else 1.283
                seasonal=stand[i]
                if seasonal<.178 and not cut:continue
                rich=(passroad or cut)
                frequency=3.81 if rich else 2.18 if wild else 1.129
                width=5.627 if passroad else 2.752 if wild else 1.65
                offset=start+r(.025,width)
                for j in range(int(.612+frequency*seasonal+r(.0,.694))):
                    d=max(start,offset+r(-1.054,1.113))
                    lateral=r(-1.351,1.512)
                    x,y=uv[i]+d*normal[i]+lateral*np.array([-normal[i,1],normal[i,0]])
                    species=1 if not j and seasonal>.416 and d>start+.519 and r(0,1)<(.637 if rich else .283) else 0
                    size=r(.421,1.041) if not species else r(.472,.909) if wild else r(.309,.59)
                    candidates.append((x,y,i,species,size))
                if wild and slope[i]>.471 and r(.0,1.)<min(.611,.258*slope[i]+.063):
                    x,y=uv[i]+normal[i]*(start+r(.621,2.976))
                    candidates.append((x,y,i,2,r(.581,1.351)))
            if not candidates:continue
            arr=np.array(candidates)
            q=arr[:,:2]
            z=height(p.h,q)
            x,y=q.T
            near=p.near.query(q)[0]
            ok=(x>-1020)&(x<3068)&(y>-1020)&(y<3068)&(z>1.29)&(near>12.24)
            ok&=(self.plots.query(q)[0]>8.16)&(entrances.query(q)[0]>2.05)
            if p.aprons is not None:
                ok&=p.aprons.clear.query(q,distance_upper_bound=1.82)[0]>1.82
            ok&=~((abs(x+460)<22.)&(abs(y-1322)<22.))
            ok&=~((abs(x-2834)<26.)&(abs(y-687)<27.))
            ix,iy=np.rint(q+1024).astype(int).clip(0,4095).T
            if not passroad:ok&=masks[iy,ix]<41
            else:
                own=road[:,0:2]
                # No foliage on the carriageway on the inside of a hairpin.
                ok&=cKDTree(own).query(q)[0]>1.197
            for k in np.flatnonzero(ok):
                x,y,i,species,size=candidates[k]
                cell=int(np.floor(x*1.64)),int(np.floor(y*1.64))
                if cell in used:continue
                used.add(cell)
                if species==2:
                    cell=int(np.floor(x*.292)),int(np.floor(y*.292))
                    if cell in stones:continue
                    stones.add(cell)
                    key=('strata',int(rng.integers(0,6)))
                    rot=atan2(-normal[i,0],normal[i,1])+r(-.269,.243)
                    p.put(key,'bank_rock',transform((x,y,z[k]-.067),rot,(size,size,size)),14)
                else:
                    key='hawthorn' if species else 'sedge'
                    yaw=r(-pi,pi)
                    # These field instances have no collision. Bury brush
                    # collars on the steeper bank.
                    at=(x,y,z[k]-.042*min(1.,abs(slope[i]))*species)
                    p.put(key,'bank_bush' if species else 'bank_tuft',transform(at,yaw,(size,)*3),1)
                emitted[kind,key]+=1
        print('road bank cover',emitted)
