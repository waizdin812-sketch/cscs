"""Extract source-space joints and root movement from selected GaspFix takes."""
import bpy,json,sys,zipfile,collections,csv
from pathlib import Path
p=Path(sys.argv[1])
wanted={
 'Rifle':"""Stand_Idle_Loop Stand_Turn_090_R Stand_Turn_090_L Walk_Start_F_Lfoot Walk_Loop_F Walk_Stop_F_Lfoot Walk_Stop_F_Rfoot Crouch_Idle_Loop Crouch_Start_F_Lfoot Crouch_Loop_F Crouch_Stop_F_Lfoot Crouch_Stop_F_Rfoot Run_Start_F_Lfoot Run_Loop_F Run_Stop_F_Lfoot Run_Stop_F_Rfoot Sprint_Start_F Sprint_Loop_F Sprint_Stop_F Transition_Run_to_Sprint Transition_Walk_to_Run Jump_F_Start_Stand_Lfoot Jump_F_Land_Stand_Heavy_Lfoot Traversal_Vault_1_0_run_F Traversal_Hurdle_1_0_run_F""",
 'Pistol':"""Stand_Idle_Loop Stand_Turn_180_L Walk_Start_LL_Lfoot Walk_Loop_LL Walk_Stop_LL_Rfoot Walk_Stop_LL_Lfoot Run_Start_F_Rfoot Run_Loop_F Run_Pivot_F_B_Rfoot Run_Pivot_F_B_Lfoot Run_Loop_B Run_Stop_B_Rfoot Run_Stop_B_Lfoot Crouch_Start_RR_Rfoot Crouch_Loop_RR Crouch_Stop_RR_Rfoot Crouch_Stop_RR_Lfoot Jump_F_Land_Roll_Lfoot Jump_F_Start_Run_Lfoot Jump_F_Land_Run_Light_Rfoot"""}
if '--cast' in sys.argv:
    wanted['Pistol']+=' '+' '.join(f'Stand_Idle_Break_v{i:02d}' for i in range(1,7))
    for weapon in wanted:
        wanted[weapon]+=' Transition_Stand_to_Crouch Transition_Crouch_to_Stand Stand_Turn_045_L Stand_Turn_045_R'
keys=['pelvis','head','neck_01','spine_05']+[b+'_'+s for s in 'lr' for b in ('thigh','calf','foot','ball','upperarm','lowerarm','hand','weapon','middle_01')]
def joint(v):
 return [round(x*100,4) for x in (-v.y,v.x,v.z)]
cache=Path('samples.json')
out=json.loads(cache.read_text()) if cache.exists() else {}
with zipfile.ZipFile(p.parent/'017_动作库/gaspfix.zip') as z:
 names={Path(n).stem:n for n in z.namelist() if n.endswith('.FBX')}
 with (p/'inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['武器','分类','文件','包内路径'])
    for k,n in names.items():w.writerow([n.split('/')[1].replace('_Fixed',''),n.split('/')[2],k,n])
 print('unique',len(names))
 for weapon,clips in wanted.items():
    for name in clips.split():
        key='M_Neutral_'+name+'_'+weapon
        if key not in names:
            name+='_Lfoot'
            key='M_Neutral_'+name+'_'+weapon
        saved=out.get(weapon+'/'+name)
        if saved and ('--cast' not in sys.argv or ('rot_ball_r' in saved[0] and ('_Turn_' not in name or saved[0].get('world_turn')))):continue
        Path('clip.fbx').write_bytes(z.read(names[key]))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene;sc.render.fps=30
        bpy.ops.import_scene.fbx(filepath=str(Path('clip.fbx').resolve()))
        rig=next(o for o in sc.objects if o.type=='ARMATURE')
        a=rig.animation_data.action
        frames=[]
        for i in range(round(a.frame_range[0]),round(a.frame_range[1])+1):
            sc.frame_set(i)
            d={k:joint(rig.matrix_world@rig.pose.bones[k].head) for k in keys}
            if '--cast' in sys.argv:
                if '_Turn_' in name:d['world_turn']=True
                for side in 'lr':
                    bones=['foot_', 'ball_']
                    if '_Turn_' in name:
                        bones+=['thigh_', 'calf_', 'upperarm_', 'lowerarm_']
                    for bone in bones:
                        k=bone+side
                        # Retain twist and roll across vertical toe directions.
                        now=(rig.matrix_world@rig.pose.bones[k].matrix).to_quaternion()
                        # GaspFix has identity bind orientation on the armature.
                        # Applying animated root yaw to the bind would cancel the turn.
                        ref=rig.data.bones[k].matrix_local.to_quaternion()
                        d['rot_'+k]=list(now@ref.inverted())
            d['root']=joint(rig.matrix_world.translation)
            d['face']=joint((rig.matrix_world@rig.pose.bones['head'].matrix).to_3x3().col[0].normalized())
            frames.append(d)
        out[weapon+'/'+name]=frames
        print(weapon,name,len(frames),*[tuple(round(v) for v in c[k]) for c in [frames[0],frames[-1]] for k in ('root','pelvis')],round(max(c['pelvis'][2] for c in frames)))
Path('samples.json').write_text(json.dumps(out))
