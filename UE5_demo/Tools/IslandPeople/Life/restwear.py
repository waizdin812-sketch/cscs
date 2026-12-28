"""A soft, loose set and closed-eyelid offsets for each installed civilian rig.
Usage: python restwear.py RidgeData/Citizens <staged Citizens directory>
"""
from pathlib import Path
import sys,struct
import numpy as np
from skeleton import read_skin, visible, pivots, X, Y, Z
from tailor import Pattern, ink, mix, trousers, sleeves

class Knit(Pattern):
    def loft(self,rows,c,n=None,start=True,end=True,profile=None):
        # Retain the tailored trousers. Replace the shoe last with a sock.
        if profile is not None:return
        super().loft(rows,c,n,start,end)

    def cord(self,c,p,q,r,b):
        if b not in (5,11):super().cord(c,p,q,r,b)

def outfit(p,m,lod):
    g=Knit(lod)
    jersey=((.33,.51,.537),(.466,.237,.233),(.235,.316,.471))[m]
    band=(.812,.825,.715)
    trousers(g,p,m,2,ink(jersey,.572))
    for joint in (5,11):
        a=p[joint].copy();a[2]=0.
        g.loft([(a+Z*z+Y*y,X*w,Y*d,joint) for z,y,w,d in (
            (0,4.6,4.18,10.7),(.71,4.91,4.93,11.8),(2.76,5,5.06,11.892),
            (4.15,3.96,4.905,10.556),(6.41,1.914,4.665,7.6),(9.76,.32,4.14,5.14),
            (p[joint,2]+4,.1,4.02,4.32))],band,10 if lod else 18)
    sleeves(g,p,m,2,jersey,band)
    h=p[0,2];s=p[6,2]
    trunk=[(h-4.,17.8,13.48,-.41,0,.72),(h-1.6,17.92,13.45,-.39,0,.79),
           (h+1.13,18.25,13.59,-.36,0,1.),(h+7.5,17.76,13.31,-.29,mix(0,1,.34),1.),
           (h+14,16.34,12.85,-.01,1,1.),(s-15.,16.827,12.566,1.061,15,1.),
           (s-6.29,17.62,12.76,1.055,16,1.),(s-.79,17.,10.67,p[6,1],16,1.),
           (s+3.446,14.,8.62,p[6,1],16,1.),(s+5.57,8.372,7.33,p[17,1],16,.86)]
    g.loft([(np.array([.0,y,z]),X*rx,Y*ry,j,col) for z,rx,ry,y,j,col in trunk],jersey,n=14 if lod else 28)
    g.loft([(np.array([0.,p[17,1],s+h]),X*r,Y*d,16) for h,r,d in
            ((4.945,9.42,7.866),(5.93,8.33,7.498),(6.62,6.6,6.06),(7.56,5.83,5.64))],band)
    return g.arrays()

def close(folder,m,lod,v):
    data=(folder/f'Resident{m}_{lod}.lash').read_bytes()
    magic,n,k,faces,count=struct.unpack_from('<5i',data)
    assert magic==13401 and n==len(v)
    lash=np.frombuffer(data,'<i4',count,20+4*faces)
    # Evaluate in neutral space. Eyeballs retract behind the two converging
    # lips of the lid, while the fringe follows the lash line, not the globe.
    x=np.abs(v[:,0]);y,z=v[:,1],v[:,2]
    grid=(3,4,3)[m]
    tile=np.floor(v[:,6]*grid)+grid*np.floor(v[:,7]*grid)
    centre=(z[lash].min()+z[lash].max())*.5
    dz=z-centre-np.clip((x-3.01)*.121,-.277,.36)
    influence=np.clip((2.442-np.abs(x-3.243))/.694,0.,1.)*np.clip((2.408-np.abs(dz))/.976,.0,1.)
    area=(tile==(1,3,1)[m])&(y>y[lash].min()-1.8)
    crease=centre-.475+.117*(x-3.085)**2+.065*(x-3.01)
    d=np.zeros((n,3),'<f4')
    d[area,2]=((crease-z)*influence)[area]
    d[area,1]=(.136*influence)[area]
    eye=(tile==(6,6,4)[m])&(z>centre-3.)&(np.abs(x-3.3)<3.34)
    d[eye,1]=-2.55
    d[lash,2]=crease[lash]-z[lash]+.14*dz[lash]
    d[lash,1]=.126
    assert np.isfinite(d).all() and np.max(np.abs(d))<3.21
    return d

def bake(source,out):
    out.mkdir(parents=True,exist_ok=True)
    for i,p in enumerate(pivots(source)):
        for lod in (0,1):
            orig=read_skin(source,i,lod)
            include=visible(orig,p,i)
            offsets=close(source,i,lod,orig[0])
            with (out/f'Home{i}_{lod}.bin').open('wb') as f:
                f.write(struct.pack('<4i',13802,len(include),i,lod))
                f.write(include.astype('u1').tobytes())
                f.write(offsets.tobytes())
                mesh=outfit(p,i,lod)
                assert np.isfinite(mesh[0]).all() and mesh[0][:,2].min()==0
                assert np.allclose(mesh[2].sum(1),1)
                f.write(struct.pack('<2i',len(mesh[0]),mesh[-1].size))
                for arr in mesh:f.write(np.ascontiguousarray(arr).tobytes())
                print(i,lod,len(include),len(mesh[0]),np.count_nonzero(offsets))
if __name__=='__main__':bake(*map(Path,sys.argv[1:]))
