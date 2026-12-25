"""Extract upper-body targets for CAST, from the specified Mixamo snapshot.
Run with Blender Python 4.3: cast_mixamo.py /path/to/animation output.json
All vectors are in CAST working axes, +X left, -Y forward, +Z up, in cm.
"""
import json
import sys
from pathlib import Path

import bpy

# Each offset is the left support passing position in the donor cycle,
# relative to the first sample. No foot Euler angles are imported.
SOURCES = {
    'male': {'Walk': ('Walking_21', 17), 'Run': ('Running_6', 10),
             'Sprint': ('Sprint', 6), 'Crouch': ('Sneak_Walk', 15)},
    'female': {'Walk': ('Walking_6', 15), 'Run': ('Run_Forward', 7.5),
               'Sprint': ('Fast_Run', 6), 'Crouch': ('Sneak_Walk_2', 17)},
}


def sample(folder, name, mid):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=str((folder/(name+'.fbx')).resolve()))
    rig = next(o for o in sc.objects if o.type == 'ARMATURE')
    start, end = map(round,rig.animation_data.action.frame_range)
    bones = rig.pose.bones
    def point(key):
        return (rig.matrix_world @ bones['mixamorig:'+key].head)*100

    frames = []
    for t in range(start,end+1):
        sc.frame_set(t)
        base = point('Hips')
        targets = dict(hip=base, head=point('Head')-base, neck=point('Neck')-base)
        for short, side in [('l','Left'),('r','Right')]:
            for key,bone in [('thigh','UpLeg'),('upperarm','Arm'),('lowerarm','ForeArm'),
                             ('hand','Hand'),('middle_01','HandMiddle1')]:
                targets[key+'_'+short] = point(side+bone)-base
        frames.append(targets)
    delta = frames[-1]['hip']-frames[0]['hip']
    assert -delta.y > 100, (name,delta)
    # Remove global motion, including lateral drift, before cycling.
    period = len(frames)-1
    for i,f in enumerate(frames):
        f['hip'] = f['hip']-delta*(i/period)
    mean = sum((f['hip'] for f in frames[:-1]),frames[0]['hip']*0)/period
    for f in frames:
        f['hip'] -= mean
    print(name,period,round(-delta.y,2))
    return dict(source=name,mid=mid,frames=[
        {key:[round(x,4) for x in v] for key,v in f.items()} for f in frames[:-1]])


if __name__=='__main__':
    folder,output = map(Path,sys.argv[1:])
    clips = {profile:{gait:sample(folder,*source) for gait,source in sources.items()}
             for profile,sources in SOURCES.items()}
    with output.open('x') as stream:
        json.dump(clips,stream,separators=(',',':'))

