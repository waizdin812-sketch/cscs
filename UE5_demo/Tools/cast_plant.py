"""Shared stationary pistol contacts, in centimetres, for compatible CAST rigs."""
import csv
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector


STANDING = frozenset(('Pistol_Idle_Loop', 'Pistol_Aim_Down', 'Pistol_Aim_Neutral',
                      'Pistol_Aim_Up', 'Pistol_Shoot', 'Pistol_Reload'))


def validate_rig(actor, rig):
    bones = rig.data.bones
    required = {'Pelvis', 'Spine', 'SpineMid', 'Chest', 'Neck', 'Head'}
    for side in 'LR':
        for chain in (('Chest', 'Clavicle', 'Arm', 'Elbow', 'Wrist'),
                      ('Pelvis', 'Thigh', 'Knee', 'Ankle', 'Toe')):
            names = [chain[0]] + [key+side for key in chain[1:]]
            required.update(names)
            for parent, child in zip(names, names[1:]):
                if child in bones and getattr(bones[child].parent, 'name', None) != parent:
                    raise ValueError(f'{actor}: expected {parent} -> {child}')
        for digit in ('Middle', 'Little', 'Ring', 'Index'):
            required.update((digit+side, digit+'Tip'+side))
    missing = required.difference(bones.keys())
    if missing:
        raise ValueError(f'{actor}: missing CAST bones {sorted(missing)}')


def neutral_frame(seq):
    # Last blended sample of the first level aim, independent of other chapters.
    for f, (mode, name, _, _, start, blend) in enumerate(seq):
        if mode == 'UAL' and name == 'Pistol_Aim_Neutral' and f-start+1 >= blend:
            return f
    raise ValueError('No settled Pistol_Aim_Neutral in the take')


def road_plane(art, x, y):
    # Optional UE visibility trace grid in world cm: X,Y,Z,actor.
    path = art / 'height.csv'
    if path.exists():
        samples = np.loadtxt(path, delimiter=',', usecols=(0, 1, 2))
        near = samples[np.hypot(samples[:, 0]-x, samples[:, 1]-y) < 23]
        if len(near) < 6:
            raise ValueError('Insufficient road samples beneath boot')
        A = np.c_[near[:, :2], np.ones(len(near))]
        plane, _, rank, _ = np.linalg.lstsq(A, near[:, 2], rcond=None)
        if rank != 3 or np.max(abs(A @ plane - near[:, 2])) > .5:
            raise ValueError('Foot placement requires an unobstructed, locally planar road')
        return plane
    # Ridge road is one quad across, so the roadbed interpolates between
    # its two outer edges (field.py), not the higher centre-line marking.
    def edge(t):
        return 150*math.sin(t*.00045)+70*math.sin(t*.00023)+7.2-.007*496-.018*166
    start = math.floor(x/50)*50
    slope = (edge(start+50)-edge(start))/50
    return slope, 0, edge(start)-start*slope


def fit_stance(art, pose, rig, body, x, y, z):
    # Working axes are +X left, -Y forward. UE world XY = (x-Y,y-X).
    bones = rig.data.bones
    for b in rig.pose.bones:
        b.matrix_basis = pose[b.name]
    bpy.context.view_layer.update()
    joints = {b.name:b.head.copy() for b in rig.pose.bones}
    vertices = np.empty((len(body.data.vertices), 3), np.float32)
    body.data.vertices.foreach_get('co', vertices.ravel())
    local = np.array(rig.matrix_world.inverted() @ body.matrix_world)
    vertices = vertices @ local[:3, :3].T + local[:3, 3]
    base_z = z
    feet = {}
    for side in 'LR':
        ankle = joints['Ankle'+side].copy()
        h = bones['Ankle'+side].head_local
        a, b, c = road_plane(art, x-ankle.y, y-ankle.x)
        normal = Vector((b, a, 1)).normalized()
        align = Vector((0,0,1)).rotation_difference(normal).to_matrix()
        # Measure boot geometry instead of treating the ankle-to-toe bone
        # as the longitudinal shoe axis. Retain a staggered stance.
        cloud = vertices[(vertices[:,2] < h.z+2) & (vertices[:,0]*h.x > 0)] - h
        heel = cloud[:,1] > 0
        fore = cloud[:,1] < -7
        if not heel.any() or not fore.any():
            raise ValueError(f'{body.name}: missing heel or forefoot on {side}')
        sole = cloud[cloud[:,2] < cloud[:,2].min()+4]
        if np.ptp(sole[:,1]) < 7:
            raise ValueError(f'{body.name}: cannot measure sole heading on {side}')
        rear = sole[sole[:,1] > sole[:,1].max()-3].mean(axis=0)
        front = sole[sole[:,1] < sole[:,1].min()+3].mean(axis=0)
        heading = math.atan2(front[0]-rear[0], rear[1]-front[1])
        target = math.radians(8 if side=='L' else -22)
        yaw = Matrix.Rotation(target-heading, 3, 'Z')
        # Pitch the whole foot about the ankle until heel and ball both touch.
        lo, hi = -.35, .35
        for _ in range(16):
            pitch = (lo+hi)/2
            turn = yaw @ Matrix.Rotation(pitch, 3, 'X')
            heights = cloud @ np.array(turn[2])
            if heights[heel].min() < heights[fore].min():
                lo = pitch
            else:
                hi = pitch
        world_z = a*(x-ankle.y)+b*(y-ankle.x)+c
        ankle.z = world_z - heights.min()/normal.z
        hip = joints['Thigh'+side]
        knee = bones['Knee'+side].head_local
        reach = (bones['Thigh'+side].head_local-knee).length+(knee-h).length-.5
        # Lower the whole actor just enough to avoid a locked rear knee.
        vertical = reach**2-(hip.xy-ankle.xy).length_squared
        if vertical <= 0:
            raise ValueError(f'{body.name}: stance too wide on {side}')
        base_z = min(base_z, ankle.z-hip.z+math.sqrt(vertical))
        pole = joints['Knee'+side] - (hip+joints['Ankle'+side])*.5
        feet[side] = ankle, (align @ turn).to_4x4(), pole
    for ankle, _, _ in feet.values():
        ankle.z -= base_z
    return feet, base_z


def solve_legs(pose, rest, feet, chain):
    # Recompute hip locations for each frame, keeping both boot targets fixed.
    root = pose['Origin'] @ rest['Pelvis'] @ pose['Pelvis'] @ rest['Pelvis'].inverted()
    for side, (ankle, rotation, pole) in feet.items():
        thigh, knee, foot = [k+side for k in ('Thigh','Knee','Ankle')]
        a, b, h = [rest[k].translation for k in (thigh,knee,foot)]
        hip = root @ a
        upper, lower, end = chain(a,b,h,hip,ankle,pole)
        if (ankle-end).length > .05:
            raise ValueError(f'Unreachable planted ankle {side}')
        shoe = Matrix.Translation(end) @ rotation @ Matrix.Translation(-h)
        for key, prev, current in ((thigh,root,upper),(knee,upper,lower),(foot,lower,shoe)):
            pose[key] = rest[key].inverted() @ prev.inverted() @ current @ rest[key]
        pose['Toe'+side] = Matrix.Identity(4)


def ground_pistol(art, seq, poses, rig, body, chain):
    path = art / 'route.csv'
    with path.open(newline='') as stream:
        rows = list(csv.reader(stream))
    if len(rows) != len(poses) or len(rows) != len(seq):
        raise ValueError('Mismatched route and animation lengths')
    frames = [f for f, (mode, name, *_) in enumerate(seq)
              if mode == 'UAL' and name in STANDING]
    if not frames:
        return rows
    level = neutral_frame(seq)
    ref = rows[level]
    if float(ref[3]) != 0 or any(rows[f][:4] != ref[:4] for f in frames):
        raise ValueError('Stationary pistol contacts require a fixed forward-facing route')
    feet, base_z = fit_stance(art, poses[level], rig, body, *map(float, ref[:3]))
    rest = {b.name:b.matrix_local.copy() for b in rig.data.bones}
    for f in frames:
        solve_legs(poses[f], rest, feet, chain)
        rows[f][2] = base_z
    with path.open('w', newline='') as stream:
        csv.writer(stream).writerows(rows)
    print('PLANT', body.name, len(frames), 'frames, base_z', base_z)
    return rows
