"""Sample shared UAL joints and prepare the selected character texture."""
from pathlib import Path
import json,bpy,os
from PIL import Image
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    for track in rig.animation_data.nla_tracks:track.mute=True
    return rig,sc
def sample(rig,sc,action):
    rig.animation_data.action=action
    for i in range(round(action.frame_range[1])+1):
        sc.frame_set(i)
        yield i
names=['pelvis','Head','neck_01']+[k+'_'+s for s in 'lr' for k in ('thigh','calf','foot','ball','upperarm','lowerarm','hand','middle_01')]
data={}
actor=os.environ.get('CAST_ACTOR','Gign')
for version in (1,2):
    rig,sc=load(f'UAL{version}_Standard.glb')
    for action in bpy.data.actions:
        n=action.name.removesuffix('_Armature')
        if n == "A_TPose":continue
        frames=[]
        for i in sample(rig,sc,action):
            d={}
            for key in names:
                m=rig.matrix_world@rig.pose.bones[key].matrix
                x,y,z=m.translation
                d[key.lower()]=[-100*y,100*x,100*z]
                if key=='hand_r':d['quat']=list(m.to_quaternion())
            d['root']=[0,0,0]
            frames.append(d)
        data[n]=frames
print('UAL',list(data))
if data:Path('ual.json').write_text(json.dumps(data))
if os.environ.get('CAST_SAMPLES_ONLY')=='1':
    raise SystemExit
im=Image.open(actor+'_Albedo8K.png').convert('RGB')
im.resize((4096,4096),Image.Resampling.LANCZOS).save('scene/Ridge/Art/GignColor.png',compress_level=1)
