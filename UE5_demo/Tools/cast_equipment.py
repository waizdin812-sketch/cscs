"""Rigid CAST equipment, named attachment bones and flat-ground contact helpers."""
import math
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M
from cast_timeline import smooth

T=M.Translation


def equipment(box,bind,standin):
    if standin:
        # Local grip at (0,-4,0), stock towards +Y.
        for p,size,mat in [((0,-12,8),(5,29,9),'Steel'),((0,12,7),(4,21,5),'Black'),
                           ((0,23,6),(5,5,13),'Black'),((0,-4,0),(3.5,5,12),'Black'),
                           ((0,-17,-2),(4,7,15),'Black'),((0,-37,9),(4,25,6),'Black'),
                           ((0,-52,9),(2,12,2),'Steel'),((0,-13,15),(3,8,5),'Black')]:
            box('Carbine',p,size,mat)
    box('Blade',(0,0,0),(3,3,13),'Black')
    box('Blade',(0,0,6),(1.5,8,1),'Steel')
    mesh=bpy.data.meshes.new('Edge')
    verts=[(x,y,z) for x in (-.34,.34) for y,z in [(-2,6),(2,6),(2,23),(-1,30),(-2,20)]]
    faces=[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)]
    mesh.from_pydata(verts,[],faces)
    ob=bpy.data.objects.new('Knife',mesh)
    bpy.context.collection.objects.link(ob)
    bind(ob,'Blade','Steel')
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=3.8)
    grenade=bpy.context.object
    grenade.data.transform(M.Diagonal(V((1,1,1.18,1))))
    bind(grenade,'Grenade','Steel')
    box('Grenade',(0,0,4),(3,3,3),'Black')
    box('Grenade',(0,-2,5),(2,6,1),'Steel')


def attach(m,name,i,end,direction):
    # Handle origin follows the palm. Cutting direction stays perpendicular
    # to the metacarpals, with a small bias toward the outside of the hand.
    palm=end+direction.normalized()*7
    if name=='Grenade_Throw':
        m['Grenade']=T(palm)
    else:
        y=-direction.normalized()
        fwd=V((-.28,-1,.25))
        x=y.cross(fwd).normalized()
        m['Blade']=T(palm)@M((x,y,x.cross(y))).transposed().to_4x4()


def release(seq,poses,rest,events):
    for f,(_,name,i,_,start,_) in enumerate(seq):
        if name!='Grenade_Throw':continue
        frame=events[name][0][0]
        if i<=frame:continue
        ref=rest['Grenade']
        at=ref@poses[start+frame]['Grenade']@ref.inverted()
        t=(i-frame)/30
        p=at.translation+V((0,-745*t,310*t-490*t*t))
        poses[f]['Grenade']=ref.inverted()@T(p)@M.Rotation(-12*t,4,'X')@ref


def soles(body,rig,joints):
    cloud=np.empty((len(body.data.vertices),3),np.float32)
    body.data.vertices.foreach_get('co',cloud.ravel())
    tr=np.array(rig.matrix_world.inverted()@body.matrix_world)
    cloud=cloud@tr[:3,:3].T+tr[:3,3]
    result={}
    for s in 'LR':
        ankle=joints['Ankle'+s]
        points=cloud[(cloud[:,2]<ankle.z+2)&(cloud[:,0]*ankle.x>0)]-ankle
        # Keep the lowest point per 1 cm column for fast per-frame queries.
        order=points[:,2].argsort()
        _,ix=np.unique(np.floor(points[order,:2]),axis=0,return_index=True)
        result[s]=points[order[ix]]
    return result


def shoe(points,c,s,hips,prone):
    suffix='_'+s.lower()
    foot=c['foot'+suffix].copy()
    toe=c['ball'+suffix]-foot
    yaw=math.atan2(toe.x,-toe.y)
    pitch=math.atan2(-toe.z,math.hypot(toe.x,toe.y))-.49
    pitch*=smooth((foot.z-10)/4)
    tilt=M.Rotation(yaw,4,'Z')@M.Rotation(pitch,4,'X')
    tilt=tilt.lerp(hips,prone)
    floor=-float(np.min(points@np.array(tilt[2][:3])))
    lifted=floor+max(0,foot.z-11.5-7*abs(math.sin(pitch)))
    foot.z=max(floor,lifted*(1-prone)+(foot.z+3.2)*prone)
    return foot,tilt


def settle(sc,rig,body,seq,act):
    """Fit the actual skinned silhouette for ground-level contacts only."""
    corrections={}
    for f,(mode,name,i,*_) in enumerate(seq):
        if mode!='Library' or not (name.startswith(('Lie_','Death_')) or
                                    name in ('LayToIdle','Fixing_Kneeling')):
            continue
        sc.frame_set(f)
        obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        points=np.empty((len(obj.data.vertices),3),np.float32)
        obj.data.vertices.foreach_get('co',points.ravel())
        plane=np.array(obj.matrix_world)[2]
        low=float((points@plane[:3]).min()+plane[3])
        # Preserve the airborne phase of the knockback. The body slides in
        # world XY via the route. Keep the root and equipment tracks intact.
        airborne=name=='Death_Blast' and 7<=i<=32
        corrections[f]=max(0.,-low) if airborne else -low
    axis=rig.data.bones['Pelvis'].matrix_local.to_3x3().inverted()@V((0,0,1))
    path=rig.pose.bones['Pelvis'].path_from_id('location')
    for curve in act.fcurves:
        if curve.data_path==path:
            for f,z in corrections.items():
                curve.keyframe_points[f].co.y+=z*axis[curve.array_index]
            curve.update()
    print('Ground samples',len(corrections))
