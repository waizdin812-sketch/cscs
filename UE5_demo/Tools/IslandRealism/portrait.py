"""Extract the approved, dressed Pose 01 figure from the owner-supplied FBX.
Run using Blender as a module, with the FBX path and output directory.
All displayed parts are cast, including the stand and hand-held prop.
"""
import sys,hashlib
from pathlib import Path
import numpy as np
from math import pi,sin,cos
from collections import defaultdict
import bpy

SOURCE='0801399b7c19988c3e0106c7a2357de7820b7a2f989674dc07692e9894e43e52'
def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SOURCE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.use_scripts_auto_execute=False
    bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False,use_anim=False)
    scene=bpy.context.scene
    graph=bpy.context.evaluated_depsgraph_get()
    parts={}
    keep={'MHXX_Body','MHXX_Hair_withHat','MHXX_Hat','MHXX_Jacket','MHXX_Bikini',
          'MHXX_Eyes','MHXX_Weapon','Cylinder001','MHXX_Eyelash'}
    for ob in scene.objects:
        if ob.type!='MESH'or ob.name not in keep:continue
        view=ob.evaluated_get(graph)
        m=view.to_mesh()
        v=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',v.ravel())
        tr=np.array(view.matrix_world)
        v=v@tr[:3,:3].T+tr[:3,3]
        n=np.empty((len(m.loops),3),'f')
        m.corner_normals.foreach_get('vector',n.ravel())
        n=n@np.linalg.inv(tr[:3,:3])
        n=n/np.maximum(1.e-8,np.linalg.norm(n,axis=1,keepdims=True))
        m.calc_loop_triangles()
        f=np.empty((len(m.loop_triangles),3),'i')
        u=np.empty_like(f)
        m.loop_triangles.foreach_get('vertices',f.ravel())
        m.loop_triangles.foreach_get('loops',u.ravel())
        for i,mat in enumerate(m.materials):
            if mat.name.endswith('Hide'):continue
            mask=np.array([t.material_index==i for t in m.loop_triangles])
            if not mask.any():continue
            nm=(ob.name,mat.name)
            parts[nm]=(v[f[mask]],n[u[mask]])
            print(nm,mask.sum())
        view.to_mesh_clear()
    assert keep=={k[0]for k in parts}
    return parts
def survey(parts):
    xyz=parts['MHXX_Body','MHXX_Body'][0]
    for z in np.arange(.43,1.456,.031):
        verts=xyz.reshape(-1,3)
        near=verts[np.abs(verts[:,2]-z)<.029]
        if not len(near):continue
        print(round(float(z),3),' '.join('%.3f'%p for p in np.r_[near.min(0)[:2],near.max(0)[:2],np.median(near,axis=0)[:2]]))
if __name__=='__main__' and sys.argv[3]=='inspect':survey(read(Path(sys.argv[1])))

# The sculpted outer coat follows the lean of the original counterpose.
# The pleats end clear of both calves. Double lines mark the belt and hem.
def regalia(parts):
    rows=np.array([
      [.594,.014,-.106,.231,.227],[.622,.013,-.111,.225,.224],
      [.701,.009,-.121,.211,.216],[.802,.012,-.129,.193,.202],
      [.884,.013,-.149,.182,.183],[.958,.001,-.165,.174,.171],
      [.996,.001,-.186,.159,.16],[1.024,-.006,-.213,.148,.157],
      [1.058,-.016,-.254,.153,.189],[1.098,-.033,-.284,.165,.204],
      [1.144,-.056,-.306,.174,.197],[1.191,-.072,-.322,.181,.171],
      [1.266,-.074,-.317,.17,.143],[1.305,-.071,-.313,.153,.143],
      [1.34,-.071,-.317,.126,.116],[1.37,-.076,-.331,.073,.075]])
    def point(z,t,dr=.0):
        x,y,w,d=[np.interp(z,rows[:,0],val)for val in rows.T[1:]]
        lower=np.clip((.996-z)/.431,0.,1.)**.83
        sculpt=(.013*cos(19*t+z*3.2)+.007*sin(11*t-z*3.8)+.0055*cos(26*t))*lower
        extra=.012*max(0.,1.-abs(z-1.16)/.174)*max(0.,cos(t))**3
        # Two raised lapels, the folds at the hem and a long windward side.
        angle=abs((t+pi)%(2.*pi)-pi)
        lapel=.011*max(.0,1.-abs(angle-.29-(z-1.145)*.951)*9.)*float(z>1.001)
        r=dr+sculpt+extra+lapel
        return np.array([x+(w+r)*sin(t),y-(d+r)*cos(t),z+lower*.072*(sin(t+.1)+.1*sin(3.*t))])
    def ribbon(name,levels,n=144):
        p=np.array([[point(z,2.*pi*i/n,x)for i in range(n)] for z,x in levels])
        a=np.gradient(p,axis=0);b=np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)
        normals=np.cross(b,a)
        normals/=np.maximum(1.e-7,np.linalg.norm(normals,axis=2,keepdims=True))
        def quads(v):
            u=np.roll(v,-1,axis=1)
            return np.stack([v[:-1],u[:-1],u[1:],v[:-1],u[1:],v[1:]],axis=-2).reshape(-1,3,3)
        parts['Art',name]=quads(p),quads(normals)
    ribbon('Drape',[(.605,-.018),(.592,-.013),(.591,-.003)]+[(h,.0)for h in np.linspace(.594,1.37,42)])
    ribbon('Sash',[(.955,-.007),(.956,.011),(.963,.014),(.997,.014),(1.005,.008),(1.011,-.007)])
    for i,z in enumerate((.6,.619,.9613,.9984)):
        r=.016 if z>.9 else .003
        ribbon('Piping'+str(i),[(z-.003,r-.004),(z-.002,r),(z+.002,r+.001),(z+.003,r-.004)])

def forge(parts,out):
    regalia(parts)
    from math import cos,sin
    angle=.38
    turn=np.array([[cos(angle),sin(angle),0],[-sin(angle),cos(angle),0],[0.,0.,1.]])
    triangles=[];title={}
    for (ob,m),(points,directions)in parts.items():
        # Hair and the hat are the matching pose pair. Retain all exterior
        # clothing; faces fully inside the mantle do not need to be streamed.
        if ob=='MHXX_Body'and m=='MHXX_Body':
            lo=points[:,:,2].min(1);hi=points[:,:,2].max(1)
            centre=points.mean(1)
            keep=(lo<.677)|(hi>1.31)|(centre[:,1]>.027)|(abs(centre[:,0])>.177)
            points=points[keep];directions=directions[keep]
        raw=(points.reshape(-1,3)@turn)*9.08
        normals=directions.reshape(-1,3)@turn
        n=raw.shape[0]
        if not n:continue
        xyz=raw.reshape(-1,3,3)
        geom=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
        ok=np.linalg.norm(geom,axis=1)>1.e-9
        flip=np.sum(geom*normals.reshape(-1,3,3).mean(1),axis=1)<0.
        # Pigment describes the alloy, while normals and local oxidation
        # pick up the ridges of the face, casting, trim and shaft.
        deep=m in ('MHXX_Hair','MHXX_Hat','MHXX_Eyes','MHXX_Eyelash','Core','Sash')
        gold=m.startswith('Piping')or m=='Rim'
        bronze=np.array([.32,.163,.057]if deep else [.847,.497,.145] if gold else
                        [.434,.208,.079]if m in ('MHXX_Jacket','Drape','MHXX_Weapon') else [.576,.302,.119])
        x,y,z=raw.T
        q=.571*np.sin(x*3.213+y*2.018+z*.782)+.351*np.sin(y*7.18-z*4.314)+.181*np.sin(z*9.241+x*11.91)+.12*np.cos(21.682*y)
        slope=normals[:,2]
        green=np.clip(.149+.284*q-.173*slope,.0,.533)**1.31
        rgb=bronze[None,:]*(1.+q*.148+slope*.114-green[:,None].ravel())[:,None]+green[:,None]*[.049,.236,.17]
        tex=np.c_[x+.285*y,z-.367*y+.31*x]*.58
        vertices=np.c_[raw[:,[0,2,1]],normals[:,[0,2,1]],rgb,tex].astype('<f4').reshape(-1,3,11)
        vertices[flip]=vertices[flip,::-1]
        vertices=vertices[ok]
        if len(vertices):
            triangles.append(vertices);title[m]=len(vertices)
    a=np.concatenate(triangles).reshape(-1,11)
    assert np.isfinite(a).all()
    _,idx,inv=np.unique(a.view('V44').ravel(),return_index=True,return_inverse=True)
    v=a[idx]
    tr=inv.astype('<i4').reshape(-1,3)[:,::-1].copy()
    lo=v[:,:3].min(0);hi=v[:,:3].max(0)
    print('kept',title)
    print('mesh',v.shape,tr.shape,lo,hi)
    assert -1.e-3<lo[1]<1.e-3 and 15.5<hi[1]<16.2 and 49000<len(tr)<151000
    file=out/'CapeFigure.npz'
    np.savez_compressed(file,vertices=v,triangles=tr)
    print(file.name,file.stat().st_size,hashlib.sha256(file.read_bytes()).hexdigest())

if __name__=='__main__'and sys.argv[3]=='cast':
    forge(read(Path(sys.argv[1])),Path(sys.argv[2]))
