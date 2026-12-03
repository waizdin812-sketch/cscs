"""Bake the support arm around a shared weapon-space wrist target."""

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from hand import unit


def carbine_wrist(triangles, left, right):
    # Find the underside at the rear of the M4A1 handguard from its actual
    # cross section. Coordinates are millimetres until the final transform.
    world = triangles @ left[:3, :3].T + left[:3, 3] * 1000
    points = np.unique(world.reshape(-1, 3).round(2), axis=0)
    center = points.mean(0)
    forward = np.linalg.svd(points - center, full_matrices=False)[2][0]
    forward *= np.sign((center - right[:3, 3] * 1000) @ forward)
    down = np.array([0.0, -1.0, 0.0])
    down = unit(down - forward * (down @ forward))
    cross_section = np.column_stack((np.cross(-forward, down), -forward, down))
    along = world @ forward
    plane = along.min() + 0.438 * np.ptp(along)
    mask = (along < plane) != (np.roll(along, -1, axis=1) < plane)
    start, end = world[mask], np.roll(world, -1, axis=1)[mask]
    cut = (
        start
        + (end - start)
        * ((plane - start @ forward) / ((end - start) @ forward))[:, None]
    )
    cut = cut @ cross_section
    contact = (cut.min(0) + cut.max(0)) * 0.5
    contact[2] = cut[:, 2].max()
    target = np.eye(4)
    target[:3, :3] = (
        cross_section @ Rotation.from_euler("z", -32, degrees=True).as_matrix()
    )
    target[:3, 3] = (cross_section @ contact - target[:3, :3] @ [82, 0, -9]) * 0.001
    return target


def align(a, b):
    a, b = unit(a), unit(b)
    axis = np.cross(a, b)
    sine = np.linalg.norm(axis)
    if sine < 1e-8:
        if a @ b > 0:
            return np.eye(3)
        axis = unit(np.cross(a, np.eye(3)[np.abs(a).argmin()]))
        return Rotation.from_rotvec(np.pi * axis).as_matrix()
    return Rotation.from_rotvec(axis / sine * np.arctan2(sine, a @ b)).as_matrix()


def solve(shoulder, elbow, wrist, target):
    s, e, w = [m[:3, 3] for m in [shoulder, elbow, wrist]]
    upper_len, fore_len = np.linalg.norm(e - s), np.linalg.norm(w - e)
    direction = unit(target[:3, 3] - s)
    distance = np.clip(
        np.linalg.norm(target[:3, 3] - s),
        abs(upper_len - fore_len) + 0.0001,
        upper_len + fore_len - 0.0001,
    )
    elbow_dir = e - s - direction * ((e - s) @ direction)
    if np.linalg.norm(elbow_dir) < 1e-7:
        elbow_dir = np.cross(direction, np.eye(3)[np.abs(direction).argmin()])
    length = (distance**2 + upper_len**2 - fore_len**2) / (2 * distance)
    new_elbow = (
        s
        + direction * length
        + unit(elbow_dir) * np.sqrt(max(0, upper_len**2 - length**2))
    )
    upper_turn = align(e - s, new_elbow - s)
    fore_turn = (
        align(upper_turn @ (w - e), s + distance * direction - new_elbow) @ upper_turn
    )
    return [upper_turn @ shoulder[:3, :3], fore_turn @ elbow[:3, :3], target[:3, :3]]


def bake_arm(asset, clip, relative):
    nodes = asset.doc["nodes"]
    parent = {n: i for i, node in enumerate(nodes) for n in node.get("children", [])}
    ids = {n.get("name"): i for i, n in enumerate(nodes)}
    arm = [ids["Bip01 L " + s] for s in ["UpperArm", "Forearm", "Hand"]]
    right = ids["Bip01 R Hand"]
    needed = set()
    for i in [right, arm[-1]]:
        while i not in needed:
            needed.add(i)
            if i not in parent:
                break
            i = parent[i]
    channels = {}
    for ch in clip["channels"]:
        target = ch["target"]
        if target["node"] in needed:
            channels[target["node"], target["path"]] = clip["samplers"][ch["sampler"]]
    times = np.unique(
        np.concatenate([asset.read(s["input"]).ravel() for s in channels.values()])
    )
    global_matrices = {}
    for i in sorted(needed):
        # Studio converter writes parents before children.
        m = np.tile(np.eye(4), (len(times), 1, 1))
        for key, default in [("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1])]:
            samp = channels.get((i, key))
            if samp:
                keys = asset.read(samp["input"]).ravel()
                values = asset.read(samp["output"])
                t = np.clip(times, keys[0], keys[-1])
                if len(keys) == 1:
                    val = values[0]
                elif key == "rotation":
                    val = Slerp(keys, Rotation.from_quat(values))(t).as_quat()
                else:
                    val = np.column_stack([np.interp(t, keys, v) for v in values.T])
            else:
                val = nodes[i].get(key, default)
            if key == "rotation":
                m[:, :3, :3] = Rotation.from_quat(val).as_matrix()
            else:
                m[:, :3, 3] = val
        global_matrices[i] = global_matrices[parent[i]] @ m if i in parent else m
    out = [[] for _ in arm]
    releasing = "reload" in clip["name"]
    target = global_matrices[right] @ relative
    for frame, t in enumerate(times):
        src = [global_matrices[i][frame] for i in arm]
        result = solve(*src, target[frame])
        weight = (
            np.interp(t / max(times[-1], 0.001), [0, 0.21, 0.74, 1], [1, 0, 0, 1])
            if releasing
            else 1
        )
        basis = global_matrices[parent[arm[0]]][frame, :3, :3]
        for j, rot in enumerate(result):
            # Blend world-space corrections so the original reload trajectory
            # takes over when the support hand releases the weapon.
            correction = Rotation.from_matrix(rot @ src[j][:3, :3].T).as_rotvec()
            rot = Rotation.from_rotvec(correction * weight).as_matrix() @ src[j][:3, :3]
            quat = Rotation.from_matrix(basis.T @ rot).as_quat()
            if out[j] and quat @ out[j][-1] < 0:
                quat = -quat
            out[j].append(quat)
            basis = rot
    key = asset.add(times, "SCALAR", bounds=True)
    for i, values in zip(arm, out):
        sampler = channels[i, "rotation"]
        sampler.update(input=key, output=asset.add(values, "VEC4"))
