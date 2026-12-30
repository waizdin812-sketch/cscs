"""Cast Pose 01 directly from the owner-supplied FBX, without its optional jacket.
Run using Blender as a module, with the FBX path and output directory.
All displayed parts are cast, including the stand and hand-held prop.
"""
import sys,hashlib
from pathlib import Path
import numpy as np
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
    keep={'MHXX_Body','MHXX_Hair_withHat','MHXX_Hat','MHXX_Bikini',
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
            # Pose 01 hides upper-arm panels to clear the optional sleeves.
            # Restore them with the jacket removed. The other hidden surfaces
            # stay covered by the original swimsuit.
            if mat.name.endswith('Hide') and mat.name!='MHXX_Body_ArmsHide':continue
            mask=np.array([t.material_index==i for t in m.loop_triangles])
            if not mask.any():continue
            nm=(ob.name,mat.name)
            parts[nm]=(v[f[mask]],n[u[mask]])
            print(nm,mask.sum())
        view.to_mesh_clear()
    assert keep=={k[0]for k in parts}
    return parts
if __name__=='__main__' and sys.argv[3]=='inspect':read(Path(sys.argv[1]))

def forge(parts,out):
    from math import cos,sin
    angle=.38
    turn=np.array([[cos(angle),sin(angle),0],[-sin(angle),cos(angle),0],[0.,0.,1.]])
    triangles=[];title={}
    for (ob,m),(points,directions)in parts.items():
        # Keep the entire visible surface, including all three original
        # swimwear materials and the body triangles previously under the drape.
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
        deep=m in ('MHXX_Hair','MHXX_Hat','MHXX_Eyes','MHXX_Eyelash','Core')
        gold=m=='Rim'
        bronze=np.array([.32,.163,.057]if deep else [.847,.497,.145] if gold else
                        [.434,.208,.079]if m in ('MHXX_Bikini','MHXX_Bikini_Bra','MHXX_Bikini_Panties','MHXX_Weapon') else [.576,.302,.119])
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
            triangles.append(vertices);title[m]=title.get(m,0)+len(vertices)
    assert all(title[n]==count for n,count in {'MHXX_Body':11430,'MHXX_Body_ArmsHide':1040,'MHXX_Bikini':3976,
        'MHXX_Bikini_Bra':3024,'MHXX_Bikini_Panties':3256}.items())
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
