"""Bake shared actions onto the selected skin. Work in centimetres, -Y forward."""
import bpy,json,math,sys,os
from pathlib import Path
from mathutils import Matrix as M,Vector as V,Quaternion as Q
from math import sin,cos,atan2,radians,sqrt
from cast_timeline import timeline,smooth
from cast_plant import STANDING, ground_pistol, validate_rig
art=Path('scene/Ridge/Art')
I=M.Identity(4)
T=M.Translation
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def frame(side,up):
    z=up.normalized()
    y=z.cross(side).normalized()
    return M((y.cross(z),y,z)).transposed().to_4x4()
def pivot(p,q,r):return T(q)@r@T(-p)
def aim(a,b,c,d,reference=None):
    # Swing alone loses axial rotation when the whole body turns in place.
    ref=reference if reference is not None else Q()
    swing=(ref@(b-a)).rotation_difference(d-c)
    return pivot(a,c,(swing@ref).to_matrix().to_4x4())
def chain(a,b,c,start,end,pole,upper=None,lower=None):
    l=(b-a).length;h=(c-b).length
    axis=(end-start).normalized()
    dist=min(l+h-.04,max(abs(l-h)+.2,(end-start).length))
    mid=(dist*dist+l*l-h*h)/(2*dist)
    bend=start+axis*mid+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-mid*mid))
    return aim(a,b,start,bend,upper),aim(b,c,bend,end,lower),start+axis*dist
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    return sc
sc=reset()
actor=os.environ.get('CAST_ACTOR','Gign')
orbit_take=os.getenv('CAST_ORBIT')=='1'
pistol_only=orbit_take or os.getenv('CAST_PISTOL_ONLY')=='1'
bpy.ops.import_scene.gltf(filepath=str(Path(actor+'.glb').resolve()))
r=next(o for o in sc.objects if o.type=='ARMATURE')
body=bpy.data.objects.get(actor+'_V2')
if body is None:
    skins=[o for o in sc.objects if o.type=='MESH' and o.find_armature()==r]
    if len(skins)!=1:
        raise ValueError(f'{actor}: expected one skinned body, found {[o.name for o in skins]}')
    body=skins[0]
validate_rig(actor,r)
r.animation_data_clear()
r.name='RigGign'
sc.unit_settings.scale_length=.01
body.data.transform(M.Scale(100,4))
r.data.transform(M.Scale(100,4))
body.data.materials[0].name='Gign'
bpy.context.view_layer.objects.active=r
bpy.ops.object.mode_set(mode='EDIT')
bones=r.data.edit_bones
for n in ['Origin','Carbine','Sidearm','Magazine','muzzle']+([] if pistol_only else ['Blade','Grenade']):
    b=bones.new(n);b.head=(0,0,0);b.tail=(0,0,10)
    if n!='Origin':b.parent=bones['Origin']
bones['Pelvis'].parent=bones['Origin']
bpy.ops.object.mode_set(mode='OBJECT')
J={b.name:b.head_local.copy() for b in r.data.bones}
rest={b.name:b.matrix_local.copy() for b in r.data.bones}
print('Pelvis',J['Pelvis'],body.dimensions)
def bind(o,tag,material):
    o.parent=r
    o.modifiers.new('Rig','ARMATURE').object=r
    o.vertex_groups.new(name=tag).add(list(range(len(o.data.vertices))),1,'REPLACE')
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.get(material) or bpy.data.materials.new(material))
    for poly in o.data.polygons:poly.material_index=0
    selection.append(o)
selection=[r,body]
bpy.ops.object.select_all(action='DESELECT')
standin=not Path('model.gltf').exists()
if not pistol_only and not standin:
    bpy.ops.import_scene.gltf(filepath=str(Path('model.gltf').resolve()))
    for ob in list(bpy.context.selected_objects):
        if ob.type=='MESH':
            world=ob.matrix_world.copy()
            ob.data=ob.data.copy()
            # glTF importer already applies scene.unit_settings.scale_length.
            ob.data.transform(T((0,-3,4.6))@world)
            if ob.name=='assault-rifle_body':
                ys=[v.co.y for v in ob.data.vertices]
                print('Rifle length (cm)',max(ys)-min(ys))
                assert 70 < max(ys)-min(ys) < 100
            ob.parent=None;ob.matrix_world=I
            bind(ob,'Carbine','Patrol')
def box(tag,p,size,mat='Steel',rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0))
    obj=bpy.context.object
    obj.data.transform(T(p)@M.Rotation(rot,4,'X')@M.Diagonal(V((*size,1))))
    bevel=obj.modifiers.new('Edge','BEVEL');bevel.width=.14;bevel.segments=2
    bpy.ops.object.modifier_apply(modifier='Edge')
    bind(obj,tag,mat)
box('Sidearm',(0,-6,0),(3.4,5.1,11.8),'Black',.18)
box('Sidearm',(0,-12,5),(4,20,2.7),'Black')
box('Sidearm',(0,-12,8),(4.1,21,3.5))
box('Sidearm',(0,-11,1.3),(.7,6,.8),'Black')
box('Sidearm',(0,-14,2.7),(.7,.8,3.2),'Black')
box('Magazine',(0,-5,-4),(3.55,5.15,5),'Black')
for s in [-1,1]:
    for i in range(8):box('Sidearm',(2.08*s,-3-i*.59,8),(.21,.28,3),'Black',-.18)
    box('Sidearm',(1.23*s,-3,10),(.85,2,1),'Black')
box('Sidearm',(0,-21,10),(.8,1,1),'Black')
if not pistol_only:
    import cast_equipment, cast_gait
    from cast_library import EVENTS
    cast_equipment.equipment(box,bind,standin)
    soles=cast_equipment.soles(body,r,J)
    shoes={s:cast_gait.measure(pts) for s,pts in soles.items()}

def pistol_shoulder(m,s,goal):
    """Move the shoulder socket before arm IK, preserving clavicle length."""
    key='Clavicle'+s
    arm=J['Arm'+s]
    chest=m['Chest']
    if key not in J:
        return chest@arm
    # The source shoulder line already determines chest yaw. Use wrist reach
    # in chest space to add only the forward and upward shoulder motion.
    elbow=J['Elbow'+s]
    length=(arm-elbow).length+(elbow-J['Wrist'+s]).length
    local_goal=chest.inverted()@goal
    reach=(local_goal-arm)/length
    forward=smooth((-reach.y-.08)/.72)
    raised=smooth((reach.z+.68)/.86)
    pivot_point=J[key]
    axis=arm-pivot_point
    # Blend out as the arm drops or folds back. Both angles are in degrees.
    sign=1 if s=='L' else -1
    yaw=M.Rotation(radians(-sign*17*forward),3,'Z')
    lift=M.Rotation(radians(-sign*16*raised*forward),3,'Y')
    direction=yaw@lift@axis
    # For an extended arm, turn the clavicle toward the target just enough
    # to reach the same limit as chain(). Never stretch a bone to reach it.
    target=local_goal-pivot_point
    limit=length-.04
    if (target-direction).length>limit and target.length>1e-5:
        radius=axis.length
        cosine=(radius**2+target.length_squared-limit**2)/(2*radius*target.length)
        allowed=math.acos(max(-1.,min(1.,cosine)))
        toward=direction.rotation_difference(target)
        angle=toward.angle
        if angle>allowed:
            direction=Q().slerp(toward,min(angle-allowed,radians(15))/angle)@direction
    swing=axis.rotation_difference(direction).to_matrix().to_4x4()
    m[key]=chest@pivot(pivot_point,pivot_point,swing)
    return m[key]@arm

def solve(mode,name,i,c):
    off=T((0,0,-160))
    m={'Origin':I,'Sidearm':off,'Magazine':off,'Carbine':off,'muzzle':off}
    if not pistol_only:
        m.update(Blade=off,Grenade=off)
    library=mode=='Library'
    firing=library and name.endswith('_Fire')
    rifle=mode=='Rifle' or firing and name.startswith('Rifle_')
    pistol=mode=='Pistol' or name.startswith(('Pistol_','Stand_Idle_Break_'))
    handheld=name.startswith('Knife_') or name=='Grenade_Throw'
    dead=name=='Death01'
    floor_pose=library and (name.startswith(('Death_','Lie_')) or name=='LayToIdle')
    hips=(c['thigh_l']+c['thigh_r'])*.5
    hips.z+=4.5-(3*smooth((i-25)/12) if dead else 0)
    line=c['head']-c['pelvis']
    shoulders=c['upperarm_l']-c['upperarm_r']
    hipaxis=c['thigh_l']-c['thigh_r']
    chest=frame(shoulders,line)
    hipsR=frame(hipaxis,line if dead else Z.lerp(line.normalized(),.26))
    stepping=library and 'step' in c
    if stepping:
        hips=c['pelvis'].copy()
        contacts=cast_gait.legs(c,shoes,hips,hipsR,J)
    elif library and name in ('Relaxed','Squat_Down','Squat_Hold','Squat_Up'):
        contacts=cast_gait.stance(name,i,c,shoes,hips,hipsR,J)
    elif library:
        prone=smooth((52-hips.z)/34) if floor_pose else 0
        hipsR=hipsR.lerp(frame(hipaxis,line),prone)
        contacts={}
        for side in 'LR':
            foot,tilt=cast_equipment.shoe(soles[side],c,side,hipsR,prone)
            contacts[side]=foot,tilt
            # Keep stance contacts within reach without stretching a leg.
            a,b,h=[J[k+side] for k in ('Thigh','Knee','Ankle')]
            hip=hips+hipsR@(a-J['Pelvis'])
            reach=(b-a).length+(h-b).length-.2
            if not floor_pose and foot.z<16:
                height=sqrt(max(0,reach**2-(hip.xy-foot.xy).length_squared))
                hips.z-=max(0,hip.z-foot.z-height)
    m['Pelvis']=pivot(J['Pelvis'],hips,hipsR)
    prev='Pelvis'
    for key,w in [('Spine',.35),('SpineMid',.73),('Chest',1.)]:
        m[key]=pivot(J[key],m[prev]@J[key],hipsR.lerp(chest,w))
        prev=key
    # Preserve a stable gaze even with the forward lean in the sprint clips.
    headrot=chest if dead else frame(shoulders.lerp(hipaxis*2,.28),Z.lerp(line.normalized(),.45))
    if floor_pose:
        headrot=headrot.lerp(chest,prone)
    for key in ['Neck','Head']:
        m[key]=pivot(J[key],m[prev]@J[key],headrot)
        prev=key
    for s in 'LR':
        def j(k):return c[k+'_'+s.lower()]
        a,b,h=[J[k+s] for k in ('Thigh','Knee','Ankle')]
        foot=None if stepping else j('foot').copy()
        toe_rot=None
        if mode in ('Rifle','Pistol'):
            # Source rotations are world deltas from the donor's bind pose.
            # Use the full orientation even when the toe passes beneath the ankle.
            tilt=j('rot_foot').to_matrix().to_4x4()
            toe_rot=j('rot_ball').to_matrix().to_4x4()
            t=J['Toe'+s]-h
            heel=tilt@V((0,6,-12.6))
            fore=tilt@t+toe_rot@V((0,-9,-2.2))
            mid=tilt@t+toe_rot@V((0,0,-2.2))
            floor=-min(heel.z,mid.z,fore.z)
            foot.z=max(floor,foot.z+3.3)
        elif library:
            foot,tilt=contacts[s]
        elif dead:tilt=chest
        else:
            toe=j('ball')-foot
            pitch=atan2(-toe.z,math.hypot(toe.x,toe.y))-.49
            yaw=atan2(toe.x,-toe.y)
            tilt=M.Rotation(yaw,4,'Z')@M.Rotation(pitch,4,'X')
            foot.z+=3.8
            # Contact constraint uses both the heel and the toe.
            foot.z=max(foot.z,12.6*cos(pitch)+max(14*sin(pitch),-6*sin(pitch)))
        if stepping:
            outward=.27 if c['step'][0]=='Crouch' else .065
            pole=V((outward if s=='L' else -outward,-1,0))
        else:
            pole=j('calf')-(j('thigh')+j('foot'))*.5
        m['Thigh'+s],m['Knee'+s],end=chain(a,b,h,m['Pelvis']@a,foot,pole,
            c.get('rot_thigh_'+s.lower()),c.get('rot_calf_'+s.lower()))
        if stepping and (end-foot).length>.05:
            raise ValueError(f'Unreachable gait target {name} {i} {s}')
        m['Ankle'+s]=pivot(h,end,tilt)
        if toe_rot is not None:
            tip=J['Toe'+s]
            m['Toe'+s]=pivot(tip,m['Ankle'+s]@tip,toe_rot)
    right=c['hand_r'].copy();left=c['hand_l'].copy()
    if firing:
        grip=c['q'].to_matrix().to_4x4()
    elif rifle:
        diff=left-right
        # The supplied rifle has its axis along -Y.
        yaw=atan2(diff.x,-diff.y)-.37
        pitch=max(-.58,min(.9,atan2(-diff.z,math.hypot(diff.x,diff.y))+.18))
        grip=M.Rotation(yaw,4,'Z')@M.Rotation(pitch,4,'X')
        right.z+=2
    elif pistol:
        grip=c['q'].to_matrix().to_4x4() if 'q' in c else frame(shoulders.lerp(hipaxis*2,.52),Z.lerp(line.normalized(),.34))
    for s in 'RL':
        def j(k):return c[k+'_'+s.lower()]
        a,b,h=[J[k+s] for k in ('Arm','Elbow','Wrist')]
        goal=(right if s=='R' else left).copy()
        if s=='L' and (rifle or pistol):
            target=endR+grip@V((7.0,-23,5.8) if rifle else (7,-1.4,-2.1))
            release=smooth((i-2)/4)*smooth((46-i)/8) if name=='Pistol_Reload' else 0
            goal=target.lerp(goal,release)
        start=pistol_shoulder(m,s,goal) if pistol or firing or handheld else m['Chest']@a
        pole=j('lowerarm')-(j('upperarm')+j('hand'))*.5
        m['Arm'+s],m['Elbow'+s],end=chain(a,b,h,start,goal,pole,
            c.get('rot_upperarm_'+s.lower()),c.get('rot_lowerarm_'+s.lower()))
        if s=='R':
            endR=end
            if rifle:m['Carbine']=T(end)@grip@T((4,0,0))
            if pistol:
                m['Sidearm']=T(end)@grip@T((3,0,0))
                shift=14*smooth((i-3)/5)*smooth((26-i)/7) if name=='Pistol_Reload' else 0
                m['Magazine']=m['Sidearm']@T((0,0,-shift))
        v=J['Middle'+s]-h
        direction=grip@V((0,-9,1 if s=='L' else 0)) if rifle or pistol else end-(m['Elbow'+s]@b)
        if library and not (pistol or rifle):
            direction=j('middle_01')-j('hand')
        if stepping and not firing:
            forearm=end-(m['Elbow'+s]@b)
            direction=forearm.normalized().lerp(direction.normalized(),.36)
        if handheld and s=='R':
            cast_equipment.attach(m,name,i,end,direction)
        if firing and s=='R':
            m['muzzle']=m['Carbine']@T((0,-58,9)) if rifle else m['Sidearm']@T((0,-23,8))
        m['Wrist'+s]=pivot(h,end,v.rotation_difference(direction).to_matrix().to_4x4())
        if stepping or rifle or pistol or (handheld and s=='R' and (name!='Grenade_Throw' or i<=EVENTS[name][0][0])) or 'Punch' in name or 'Hook' in name:
            for digit in ['Middle','Little','Ring','Index']:
                k=digit+s
                pr=m['Wrist'+s]
                sign=1 if s=='L' else -1
                trigger=digit=='Index' and s=='R' and (rifle or pistol)
                relaxed=stepping and not firing
                flex=.68 if relaxed and c['step'][0] in ('Run','Sprint') else .26
                curl=M.Rotation(sign*(flex if relaxed else .56 if trigger else 1.37),4,'Y')
                m[k]=pr@T(J[k])@curl@T(-J[k])
                tip=digit+'Tip'+s
                m[tip]=m[k]@T(J[tip])@M.Rotation(sign*(flex if relaxed else .46 if trigger else 1.04),4,'Y')@T(-J[tip])
    # Convert the world transforms into Blender bone-local basis matrices.
    local={}
    for bone in r.data.bones:
        k=bone.name
        p=m[bone.parent.name] if bone.parent else I
        if k not in m:m[k]=p
        local[k]=rest[k].inverted()@p.inverted()@m[k]@rest[k]
    return local

seq=timeline(art,pistol_only=pistol_only)
sc.frame_start=0;sc.frame_end=len(seq)-1
poses=[]
for f,(mode,name,i,c,start,blend) in enumerate(seq):
    # A wrist travels along an arc when the shoulder turns. Interpolating a
    # separate gun in a straight line breaks the grip, especially at aim cuts.
    if mode=='UAL' and name in STANDING and f-start<blend:
        previous=seq[start-1][3]
        if f-start+1<blend:
            w=smooth((f-start+1)/blend)
            c={k:previous[k].slerp(v,w) if isinstance(v,Q) else previous[k].lerp(v,w)
               for k,v in c.items()}
        blend=0
    pose=solve(mode,name,i,c)
    if f-start<blend:
        w=smooth((f-start+1)/blend)
        for k in pose:
            if mode in ('Rifle','Pistol') and k.startswith(('Knee','Ankle','Thigh')) and name.split('/')[-1].startswith(('Crouch_Start','Crouch_Loop_F','Crouch_Stop','Walk_','Transition_Walk','Transition_Run','Sprint_','Run_','Traversal_','Jump_')):
                continue
            pose[k]=poses[start-1].get(k,I).lerp(pose[k],w)
    poses.append(pose)
if not pistol_only:
    cast_equipment.release(seq,poses,rest,EVENTS)
# Apply contact after clip transitions so blending cannot pull the feet loose.
route=ground_pistol(art,seq,poses,r,body,chain)
if orbit_take:
    from cast_orbit import orbit
    poses=orbit(art,seq,poses,route)
    sc.frame_end=len(poses)-1
r.animation_data_create()
act=bpy.data.actions.new('Movement')
r.animation_data.action=act
for b in r.pose.bones:
    b.rotation_mode='QUATERNION'
    q=Q();values=[]
    for pose in poses:
        m=pose.get(b.name,I)
        rot=m.to_quaternion()
        if rot.dot(q)<0:rot.negate()
        q=rot
        values.append((*m.translation,*rot))
    for j,channel in enumerate(zip(*values)):
        path='location' if j<3 else 'rotation_quaternion'
        curve=act.fcurves.new(b.path_from_id(path),index=j if j<3 else j-3,action_group=b.name)
        curve.keyframe_points.add(len(channel))
        curve.keyframe_points.foreach_set('co',[v for pair in enumerate(channel) for v in pair])
        for key in curve.keyframe_points:key.interpolation='LINEAR'
        curve.update()
if not pistol_only:
    cast_equipment.settle(sc,r,body,seq,act)
sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT')
for ob in selection:ob.select_set(True)
bpy.context.view_layer.objects.active=r
for f in [0,165,232,365,510,670,782,841,1188,1301,1679]:
    if f>sc.frame_end:continue
    sc.frame_set(f)
    print(f,[(n,tuple(round(v,1) for v in r.pose.bones[n].head)) for n in ['Pelvis','Head','WristR','Carbine','AnkleL']])
sc.frame_set(0)
print('Export',len(selection),len(poses))
bpy.ops.export_scene.fbx(filepath=str((art/'SK_Sentry.fbx').resolve()),use_selection=True,
    object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,add_leaf_bones=False,
    axis_forward='-Y',axis_up='Z',use_space_transform=False,mesh_smooth_type='FACE',
    bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
    bake_anim_simplify_factor=0,bake_anim_step=1)

# Standalone animation-only clips for an already imported CAST skeleton.
# Keep global motion in route.csv, just as in the skinned review take.
if os.getenv('CAST_SPLIT')=='1':
    import csv
    clips=art/'Clips'
    clips.mkdir()
    bpy.ops.object.select_all(action='DESELECT')
    r.select_set(True)
    bpy.context.view_layer.objects.active=r
    for ob in selection:
        if ob!=r:ob.hide_set(True)
    with (art/'takes.csv').open(encoding='utf-8-sig') as stream:
        takes=list(csv.reader(stream))[1:]
    for row in takes:
        if row[2]!='Library':continue
        sc.frame_end=int(row[7])
        sc.frame_start=int(row[6])
        sc.frame_set(sc.frame_start)
        bpy.ops.export_scene.fbx(filepath=str((clips/(row[3]+'.fbx')).resolve()),
            use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,
            axis_forward='-Y',axis_up='Z',use_space_transform=False,
            bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
            bake_anim_simplify_factor=0,bake_anim_step=1)
