"""Road margins from three different source representations. Keep the road centre intact."""
from collections import defaultdict,Counter
from scipy.spatial import cKDTree
import numpy as np
from PIL import Image
from mesh import Mesh,transform,place
from sites import margins,height
from pack import entries
from village import bench,stone,zinc,iron,cedar
from math import hypot,atan2

def gully():
    """Cast frame at the invert. Bars run across the tyre path, spanning the gutter."""
    g=Mesh()
    col=(.223,.221,.199)
    for sign in (-1,1):
        g.box(20,col,(0,sign*.134,.024),(.717,.026,.033),omit=(-3,))
        g.box(20,col,(sign*.343,0,.023),(.032,.242,.037),omit=(-3,))
    # Recessed centre bearer and separate rounded crowns on the load bars.
    g.box(20,iron,(0,0,.018),(.658,.028,.018),omit=(-3,1,-1))
    for x in np.linspace(-.299,.299,12):
        section=[(-.014,.006),(-.014,.034),(-.009,.039),(.009,.039),(.014,.034),(.014,.006)]
        for (a,b),(c,d) in zip(section,section[1:]):
            g.face(20,col,[(x+a,-.122,b),(x+c,-.122,d),(x+c,.122,d),(x+a,.122,b)])
    return g

class Edges:
    def __init__(self,pack,lots):
        self.pack=pack
        self.pieces=defaultdict(Mesh)
        self.lengths=Counter()
        self.ramps=Counter()
        # Entrance positions on the street edge, and the public passage at the end of every block.
        self.inlets=cKDTree([[door[0]+(r[6]-4)*door[3],door[1]+(r[6]-4)*door[4]]
                            for door,r in zip(pack.portals,lots)])
        self.houses=cKDTree([r[1:3] for r in lots])
        self.entries=pack.near
        from banks import Banks
        self.banks=Banks(pack,self.houses,self.inlets)
        self.road=Counter()
        self.gullies=defaultdict(list)

    def inlets_at_grade(self,p,n,z,drop):
        # Intercept runoff before a crossing or at a local low point. Do not set
        # grates at changes of carriageway width, corners, or on a steep crossfall.
        for j in range(1,len(p)-1):
            if drop[j]>.5:continue
            prev,post=z[j-1]-z[j],z[j+1]-z[j]
            hollow=min(prev,post)>=0 and max(prev,post)>.003
            crossing=max(drop[j-1],drop[j+1])>.5 and max(prev,post)>-.003
            if not (hollow or crossing):continue
            length=np.linalg.norm(p[j-1:j+2:2]-p[j],axis=1)
            if length.min()<.83 or (abs(np.array([prev,post])/length)>.039).any():continue
            unit=n[j]/np.linalg.norm(n[j])
            if max(abs((p[j-1:j+2:2]-p[j])@unit)/length)>.116:continue
            pos=p[j]-.213*unit
            x,y=np.floor(pos/9).astype(int)
            if any(np.linalg.norm(pos-q)<9 for u in range(x-1,x+2) for v in range(y-1,y+2)
                   for q in self.gullies.get((u,v),())):continue
            self.gullies[x,y].append(pos)
            if 'grate' not in self.pack.cache:self.pack.register('grate',gully())
            pose=transform((*pos,z[j]),atan2(-unit[0],unit[1]))
            pose[4]=(post-prev)/np.sum(length)*np.sign((p[j+1]-p[j-1])@pose[[0,8]])
            self.pack.put('grate','grate',pose,1)

    def strip(self,profile,kind,finish,description,drop):
        # profile: stations x section x world XYZ. Avoid tiny degenerate end caps on sloped stretches.
        for j in range(len(profile)-1):
            a=profile[j];b=profile[j+1]
            length=np.linalg.norm(a[0]-b[0])
            if length<.04:continue
            if drop[j]:self.ramps[description]+=length
            mid=(a[0]+b[0])*.5
            key=(kind,description,*np.rint(mid[:2]/32).astype(int))
            mesh=self.pieces[key]
            for k,mat in enumerate(finish):
                p,q,r,s=a[k],b[k],b[k+1],a[k+1]
                # At tight turns a displaced edge can fold back on itself. Do not bridge that gap.
                if (s-r)@(p-q)<0:continue
                n=np.cross(q-p,s-p)
                if n@n<1e-9 or np.dot(np.cross(r-q,s-q),n)<0:continue
                tint=stone if mat==0 else (.8,.77,.69) if mat==7 else (.32,.32,.31)
                if description in ('verge','pass'):
                    tint=[(.32,.303,.258),(.456,.411,.316),(.356,.337,.308),(.276,.254,.228)][min(3,k)]
                mesh.face(mat,tint,[p,q,r,s],normal=(0,0,1))
            self.lengths[description]+=length

    def formed(self,p,n,z,style,drop,walk=0,kind=14):
        # Millimetre levels relative to the wearing surface. Channel invert is lower than both lips.
        # Curb fans out into a dropped crossing rather than stopping in front of an access.
        up=np.ones(len(p))
        a=np.clip(drop,0,1)
        if self.pack.aprons is not None:
            a=np.maximum(a,self.pack.aprons.cut(p))
        side=np.array([-.393,-.18,-.042,.005,.065,.268])
        levels=[.036*up,.009*up,.031*up,.05*up,.168-.117*a,.163-.112*a]
        finish=[0,0,0,0,0]
        if walk:
            side=np.r_[side,walk,walk+.043]
            levels.extend([.145-.098*a,-.145*up])
            finish.extend([7,0])
        else:
            side=np.r_[side,.354]
            levels.append(-.12*up)
            finish.append(0)
        xy=p[:,None]+n[:,None]*side[None,:,None]
        zz=z[:,None]+np.stack(levels,1)
        self.strip(np.dstack((xy,zz)),kind,finish,style,a>.55)
        self.inlets_at_grade(p,n,z,a)

    def land(self,mask):
        pack=self.pack
        h=pack.h
        for p,d,n in margins(mask):
            pick=np.arange(0,len(p),3)
            p=p[pick];n=n[pick]
            a,b=p.T
            z=height(h,p)
            road=height(h,p-n*1.5)
            back=height(h,p+n*1.85)
            ij=(p+1.6*n+1024).astype(int).clip(0,4095)
            valid=(z>1.35)&(np.abs(road-z)<.15)&(np.abs(back-z)<.23)&(mask[ij[:,1],ij[:,0]]<48)
            valid&=~((a>-769)&(a<-128)&(b>0)&(b<384))
            valid&=(np.roll(n,-1,0)*n).sum(1)>.86
            # Reject discontinuities at bridge ends. Elevated viaducts use their own section.
            valid&=(abs(z-np.roll(z,1))<.42)&(abs(z-np.roll(z,-1))<.42)
            near=self.houses.query(p)[0]
            use=self.entries.query(p)[0]
            town=(near<26)|(use<36)
            lowered=np.clip((5.8-self.inlets.query(p)[0])/2.5,0,1)
            lowered=np.maximum(lowered,np.clip((6-use)/3,0,1))
            for test,section in [(valid&town,'street'),(valid&~town,'verge')]:
                idx=np.flatnonzero(test)
                if len(idx)<2:continue
                for ix in np.split(idx,np.flatnonzero(np.diff(idx)>1)+1):
                    if len(ix)<3:continue
                    pts=p[ix];sides=n[ix]
                    self.banks.run(section,pts,sides,z[ix])
                    if section=='street':
                        levels=lowered[ix].copy()
                        levels[0]=levels[-1]=1.
                        self.formed(pts,sides,z[ix],section,levels,1.83,10)
                    else:
                        # Bound gravel shoulder with lower outer lip. Follow the cut instead of a city curb.
                        offsets=np.array([-.18,.19,.71,1.04])
                        xy=pts[:,None]+sides[:,None]*offsets[None,:,None]
                        zz=height(h,xy)+np.array([.043,.074,.036,-.102])
                        self.strip(np.dstack((xy,zz)),14,[0,0,0],section,np.zeros(len(ix)))
    def corridor(self,r,i,v):
        # Two source strips: single station pairs on the pass, and independent quads through town.
        if i>=6400:
            sides=[v[::2],v[1::2]]
        else:
            if len(v)%4:return
            sides=[np.vstack([v[::4],v[-3]]),np.vstack([v[3::4],v[-2]])]
        a,b=[place(r,q[:,[0,2,1]]) for q in sides]
        width=np.linalg.norm(a[:,:2]-b[:,:2],axis=1)
        if width.min()<5 or width.max()>15:return
        for x,y in [(a,b),(b,a)]:
            n=(x[:,:2]-y[:,:2])/width[:,None]
            p=x[:,:2]
            self.banks.run('pass' if i>=6400 else 'pine',p,n,x[:,2])
            if i>=6400:
                xy=p[:,None]+n[:,None]*np.array([-.08,.126,.348,.73,1.18])[None,:,None]
                zz=x[:,2:3]+np.array([.014,-.024,.022,-.094,-.39])
                self.strip(np.dstack((xy,zz)),14,[0,0,0,0],'pass',np.zeros(len(x)))
            else:
                # Side roads at Pine Square and the north cross street stay level for vehicles.
                u,y0=p.T
                drop=np.minimum.reduce([abs(u+318),abs(u+216),abs(y0-199),abs(y0-139)+np.where(abs(n[:,0])<.5,100.,0.)])
                keep=np.r_[np.arange(0,len(p)-1,3),len(p)-1]
                self.formed(p[keep],n[keep],x[keep,2],'pine',np.clip((8-drop[keep])/2.7,0,1),0,14)

    def boulevard(self,r,v):
        # The four solid through-streets precede one-sided junction fans.
        for q in v[:96].reshape(-1,24,11):
            lo=q[:,[0,2,1]].min(0);hi=q[:,[0,2,1]].max(0)
            span=hi-lo;i=int(span[1]>span[0]);j=1-i
            if span[i]<20 or span[j]<7 or span[j]>15:continue
            for side in [-1,1]:
                pts=np.tile((hi+lo)*.5,(int(span[i]/1.75)+1,1))
                pts[:,i]=np.linspace(lo[i]+5.3,hi[i]-5.3,len(pts))
                pts[:,j]+=side*span[j]/2
                pts[:,2]=hi[2]
                world=place(r,pts)
                pts[:,j]+=side
                n=(place(r,pts)-world)[:,:2]
                p=world[:,:2]
                # Through streets and storefront access share the same lowered transition.
                gap=self.entries.query(p)[0]
                for transverse in (803,845,975,1023):
                    if abs(n[0,0])>.75:gap=np.minimum(gap,abs(p[:,1]-transverse))
                gap=np.minimum(gap,np.minimum(np.arange(len(p)),np.arange(len(p))[::-1])*1.75+4)
                self.formed(p,n,world[:,2],'avenue',np.clip((7.55-gap)/3.,0,1),1.31,10)
    def finish(self):
        for (kind,family,x,y),g in self.pieces.items():
            if not g.parts:continue
            key=('edge',family,x,y)
            # Use a local origin to keep subcentimetre offsets on the long roadside runs.
            for verts,_ in g.parts.values():
                for i,v in enumerate(verts):
                    verts[i]=(v[0]-x*32,v[1],v[2]-y*32,*v[3:])
            self.pack.register(key,g)
            self.pack.put(key,family,transform((x*32,y*32,0)),kind,solid=kind==10)
        print('lengths_m',self.lengths,'dropped_m',self.ramps)

def roads(pack,mask,lots):
    import pavement
    pavement.build(pack)
    road=Edges(pack,lots)
    substrate=np.array(Image.open(mask).convert('RGB'))[:,:,0]
    road.land(substrate)
    for p,s,k,i,m,r in entries(pack.pages):
        v=pack.models[i][0]
        if k==5 and m==28:road.corridor(r,i,v)
        if k==10 and m==8 and i in (1009,1040,1227):
            road.boulevard(r,v)
    road.finish()
    road.banks.place(substrate)
