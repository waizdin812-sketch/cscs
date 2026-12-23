"""Check an exported CAST pistol take with Blender Python, in the bake directory."""
import csv
import math
from pathlib import Path

import bpy
import numpy as np

from cast_plant import STANDING, road_plane


def check(art):
    route = np.loadtxt(art/'route.csv', delimiter=',')
    with (art/'takes.csv').open(encoding='utf-8-sig') as stream:
        takes = list(csv.reader(stream))[1:]
    frames = [i for row in takes if row[2]=='UAL' and row[3] in STANDING
              for i in range(int(row[6]), int(row[7])+1)]
    neutral = next(int(row[7]) for row in takes if row[3]=='Pistol_Aim_Neutral')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.fbx(filepath=str((art/'SK_Sentry.fbx').resolve()))
    rig = next(o for o in scene.objects if o.type=='ARMATURE')
    body = max((o for o in scene.objects if o.type=='MESH'), key=lambda o:len(o.data.vertices))
    bones = rig.pose.bones
    duration = round(rig.animation_data.action.frame_range[1])+1-round(rig.animation_data.action.frame_range[0])
    if duration != len(route):
        raise ValueError(f'{duration} animation frames for {len(route)} route samples')
    if duration != int(takes[-1][7])+1:
        raise ValueError('Unexpected take length')

    def point(key):
        # FBX import turns the character 180 degrees around Blender Z.
        p = rig.matrix_world @ bones[key].head
        return np.array((p.y, p.x, p.z))*100 + route[i,:3]

    samples = []
    grip_errors = []
    for i in frames:
        scene.frame_set(i+1)
        samples.append([point(key+side) for side in 'LR' for key in ('Ankle','Toe')])
        # The sidearm's origin is authored 3 cm from the gripping wrist.
        grip_errors.append(abs(np.linalg.norm(point('WristR')-point('Sidearm'))-3))
    drift = np.linalg.norm(np.asarray(samples)-samples[0], axis=2).max()
    print('CONTACT', len(samples), 'frames, max ankle/toe drift cm', round(drift,5))
    if not math.isfinite(drift) or drift > .1:
        raise ValueError('Foot drift exceeds 1 mm')
    print('GRIP max distance error cm', round(max(grip_errors),5))
    if not np.all(np.asarray(grip_errors) < .1):
        raise ValueError('Sidearm lost wrist contact')

    i = neutral
    scene.frame_set(i+1)
    mesh = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    coords = np.empty((len(mesh.data.vertices),3), np.float32)
    mesh.data.vertices.foreach_get('co', coords.ravel())
    world = np.array(mesh.matrix_world)*100
    xyz = (coords @ world[:3,:3].T + world[:3,3])[:,[1,0,2]] + route[i,:3]
    for side in 'LR':
        angle = math.degrees(bones['Clavicle'+side].matrix_basis.to_quaternion().angle)
        angle = min(angle, 360-angle)
        if not 1 < angle < 60:
            raise ValueError(f'Check clavicle {side}: {angle} degrees')
        ankle = point('Ankle'+side)
        direction = (point('Toe'+side)-ankle)[:2]
        direction /= np.linalg.norm(direction)
        shoe = xyz[(np.linalg.norm(xyz[:,:2]-ankle[:2],axis=1)<32) & (xyz[:,2]<ankle[2]+3)]
        along = (shoe[:,:2]-ankle[:2]) @ direction
        a,b,c = road_plane(art,*ankle[:2])
        gap = shoe[:,2] - (shoe[:,0]*a+shoe[:,1]*b+c)
        heel = gap[along<1].min()
        ball = gap[along>7].min()
        flat = shoe[gap<4,:2]
        axis = (flat-ankle[:2]) @ direction
        delta = flat[axis>axis.max()-3].mean(0)-flat[axis<axis.min()+3].mean(0)
        yaw = math.degrees(math.atan2(-delta[1],delta[0]))
        print('AIM', side, 'clavicle deg %.2f boot deg %.2f heel/ball cm %.3f %.3f' %
              (angle,yaw,heel,ball))
        if not (max(abs(heel),abs(ball),abs(gap.min())) <= .5 and
                abs(yaw-(8 if side=='L' else -22)) < 12):
            raise ValueError(f'Check boot geometry on {side}')


if __name__ == '__main__':
    check(Path('scene/Ridge/Art'))
