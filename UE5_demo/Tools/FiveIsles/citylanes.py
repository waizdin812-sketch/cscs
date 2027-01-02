"""Use the centre's surveyed resident drives as the approaches to the islands.

The input is the shipping service file. A bay is a terminal. Reverse
manoeuvres are private to its owner. Through travel may switch tracks at
a matching heading on the same level, never at a bridge over a street.
"""
import struct,zlib,sys,math
from pathlib import Path
import numpy as np
from dataclasses import dataclass
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from motorgraph import chain,sample,unit,heading

@dataclass
class Address:
    door:int
    bay:int
    p:np.ndarray
    yaw:float
    foot:float

@dataclass
class Owner:
    number:int
    home:int
    work:int
    duty:int
    model:int
    role:int
    apartment:int
    rota:int
    pace:float
    legs:list

class City:
    survey=False
    classic=False
    def __init__(self,root,survey=False,*,classic=False):
        # Same stop numbering, different pavements and thresholds.
        # Classic never borrows a driveway cleared for the later survey.
        if classic and not survey:raise ValueError('Classic needs the original grid')
        self.survey=survey
        self.classic=classic
        packet=(root/('Survey' if survey else 'Union')/'Services.rdg').read_bytes()
        self.crc=zlib.crc32(packet)
        b=zlib.decompress(packet[4:])
        v,n,m,k=struct.unpack_from('<4i',b)
        assert v==13254
        self.stops=[]
        self.drivers=[]
        self.links=[]
        at=36+struct.unpack_from('<i',b,32)[0]*4
        for j in range(n):
            door,bay,count,x,y,z,yaw=struct.unpack_from('<3i4f',b,at)
            path=np.frombuffer(b,'<f4',3*count,at+44).reshape(-1,3).astype(float)
            self.stops.append(Address(door,bay,np.array([x,y,z])*.01,yaw,chain(path)[-1]*.01))
            at+=44+12*count
        for j in range(m):
            a,c,count=struct.unpack_from('<3i',b,at)
            p=np.frombuffer(b,'<f4',8*count,at+12).reshape(-1,8).astype(float)
            p[:,:3]*=.01
            at+=12+count*32
            self.links.append((a,c,p))
        for j in range(k):
            s,w,job,veh,desk,flat,rota,num,pace=struct.unpack_from('<8if',b,at)
            at+=36
            visits=[]
            for _ in range(num):
                t,reason,days,begin=struct.unpack_from('<3if',b,at)
                at+=16
                a,c,p=self.links[t]
                total=(self.stops[a].foot+self.stops[c].foot)/pace+4.6+p[-1,3]
                visits.append((t,reason,days,begin,begin+24.*total))
            self.drivers.append(Owner(j,s,w,job,veh,desk,flat,rota,pace,visits))
        assert at==len(b)
        self.express=[]
        r=(root/'Weathered/Express.rdg').read_bytes()
        self.express_crc=zlib.crc32(r)
        at=16
        for j in range(struct.unpack_from('<i',r,12)[0]):
            count=struct.unpack_from('<i',r,at)[0]
            self.express.append(np.frombuffer(r,'<f4',8*count,at+4).reshape(-1,8).astype(float))
            at+=4+32*count
        self.loop=np.frombuffer(r,'<f4',offset=at+4).reshape(-1,2).astype(float)

class Native:
    def __init__(self,city):
        self.city=city
        # Keep the complete reverse out of the home bay. Start merging only
        # on the forward run. The last parking manoeuvre is a separate stub.
        curves=[]
        tags=[]
        for a,b,p in city.links:
            f=int(np.flatnonzero((p[:,7].astype(int)&1)==0)[0])
            arc=chain(p)
            i=np.searchsorted(arc,arc[f]+9.52)
            j=np.searchsorted(arc,arc[-1]-9.52)
            if j-i<2:
                tags.append(None)
                continue
            tags.append((f,i,j))
            curves.append(p[i:j])
        raw=np.concatenate(curves)
        yaw=raw[:,4]
        key=np.floor(raw[:,:3]/[1.15,1.15,1.2]).astype('i8')+2048
        yawkey=np.round(yaw/22.5).astype('i4')%16
        id1=(((key[:,0]<<13)+key[:,1])<<11)+key[:,2]
        _,use,index=np.unique((id1<<4)+yawkey,return_index=True,return_inverse=True)
        index=index.ravel()
        self.p=raw[use]
        n=len(use)
        self.kd=cKDTree(self.p[:,:3])
        self.frombay={};self.tobay={}
        u=[];v=[]
        at=0
        for (a,b,p),part in zip(city.links,tags):
            if part is None:continue
            f,i,j=part
            keys=index[at:at+j-i];at+=j-i
            u.append(keys[:-1]);v.append(keys[1:])
            self.frombay.setdefault(a,[]).append((int(keys[0]),p[:i+1],f))
            self.tobay.setdefault(b,[]).append((int(keys[-1]),p[j-1:]))
        assert at==len(index)
        u,v=np.concatenate(u),np.concatenate(v)
        ids=np.unique(u*n+v)
        u=ids//n;v=ids%n
        different=u!=v
        u=u[different];v=v[different]
        a=self.p[:,4]*np.pi/180
        tang=np.column_stack((np.cos(a),np.sin(a)))
        self.tangent=tang
        # Add nearby continuations, and only continuations. A turning
        # movement needs an actual sampled junction.
        pairs=self.kd.query_pairs(3.84,output_type='ndarray')
        left,right=pairs.T
        dx=self.p[right,:3]-self.p[left,:3]
        moving=tang[left]+tang[right]
        along=np.sum(moving*dx[:,:2],axis=1)
        near=(np.sum(tang[left]*tang[right],axis=1)>.939)&(np.abs(dx[:,2])<.43)
        near&=(np.abs(along)>1.37)&(np.abs(along)>np.linalg.norm(dx[:,:2],axis=1)*1.864)
        start=np.where(along>0,left,right)[near]
        end=np.where(along>0,right,left)[near]
        new=~np.isin(start*n+end,ids,kind='sort')
        uu=np.r_[u,start[new]];vv=np.r_[v,end[new]]
        cost=np.linalg.norm(self.p[uu,:3]-self.p[vv,:3],axis=1)+.02
        cost[len(u):]+=2.617
        self.graph=coo_matrix((cost,(uu,vv)),shape=(n,n)).tocsr()
        self.gt=self.graph.T.tocsr()
        _,self.lab=connected_components(self.graph,connection='strong')
        self.core=np.argsort(np.bincount(self.lab))[::-1]
        print('survey',n,self.graph.nnz,'core',np.bincount(self.lab)[self.core[:15]])
    def nearest(self,xyz,going,k=1):
        ids=self.kd.query(xyz,k=218)[1]
        ids=ids[(self.tangent[ids]@going>.56)&(np.abs(self.p[ids,2]-xyz[2])<2.)]
        dv=self.p[ids,:3]-xyz
        priority=np.choose(1*(self.lab[ids]!=self.core[0]),[0.,3.])
        score=np.linalg.norm(dv,axis=1)+5.*(1.-self.tangent[ids]@going)+priority
        return ids[np.argsort(score)[:k]]
    def seek(self,id,back):
        cost,via=dijkstra(self.gt if back else self.graph,indices=id,return_predecessors=True)
        return cost,via
    def path(self,via,dest,back):
        assert via[dest]>=0
        ids=[dest]
        while via[ids[-1]]>=0:ids.append(int(via[ids[-1]]))
        return self.p[ids[::1 if back else -1]]

