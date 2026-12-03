"""Build the phase 11 articulated hand samples from the phase 6 character exports."""

import argparse
import json
from collections import defaultdict, deque
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

from glb import CharacterFile
from glove import glove_material, map_glove, shape_knuckles
from hand import Hand, subdivide, unit
from support_arm import bake_arm
from skin_material import (
    SKIN,
    map_skin,
    texture_skin,
    sample_wrist,
    match_wrist_normals,
    texture_nails,
)

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "tools"))
from bsp_to_gltf import gltf_write  # noqa: E402 (project tool directory)


def orient(points, faces):
    """Consistent winding across the thumb socket, interdigital webs and wrist."""
    edges = defaultdict(list)
    for i, tri in enumerate(faces):
        for a, b in zip(tri, np.roll(tri, -1)):
            edges[min(a, b), max(a, b)].append((i, a < b))
    signs = {}
    for root in range(len(faces)):
        if root in signs:
            continue
        signs[root] = 1
        group = []
        queue = deque([root])
        while queue:
            i = queue.popleft()
            group.append(i)
            tri = faces[i]
            for a, b in zip(tri, np.roll(tri, -1)):
                for j, forward in edges[min(a, b), max(a, b)]:
                    if j not in signs:
                        signs[j] = signs[i] * (-1 if forward == (a < b) else 1)
                        queue.append(j)
        idx = np.array(group)
        for i in idx:
            if signs[i] < 0:
                faces[i] = faces[i, ::-1]
        a, b, c = points[faces[idx]].transpose(1, 0, 2)
        if np.einsum("ij,ij->", a, np.cross(b, c)) < 0:
            faces[idx] = faces[idx, ::-1]
    normals = np.zeros_like(points)
    a, b, c = points[faces].transpose(1, 0, 2)
    for col in range(3):
        np.add.at(normals, faces[:, col], np.cross(b - a, c - a))
    return unit(normals)


def collar(points, faces, weights, rim):
    edges = np.vstack((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]))
    edges, count = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    inner = np.unique(edges[count == 1])
    origin = points[inner, 1:].mean(0)

    def ordered(ids, coords):
        ang = np.arctan2(coords[:, 2] - origin[1], coords[:, 1] - origin[0])
        seq = ang.argsort()
        return ids[seq], ang[seq]

    # Ease the first palm rows into the actual sloping cuff. Sample the old
    # polygon along rays, preserving the outline through wrist rotation.
    def polar(q):
        return np.arctan2(q[:, 2] - origin[1], q[:, 1] - origin[0])

    def radial_profile(q, angles):
        t = polar(q)
        ids = t.argsort()
        q = q[ids]
        t = t[ids]
        a = np.searchsorted(t, angles, side="right") % len(t)
        v = q[a - 1, 1:] - origin
        edge = q[a, 1:] - q[a - 1, 1:]
        ray = np.column_stack((np.cos(angles), np.sin(angles)))

        def cross(u, v):
            return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

        return cross(v, edge) / cross(ray, edge)

    angles = polar(points)
    falloff = np.clip((75 - points[:, 0]) / 43, 0, 1) ** 1.5
    shift = (
        radial_profile(rim, angles) - radial_profile(points[inner], angles)
    ) * falloff
    points = points.copy()
    points[:, 1:] += shift[:, None] * np.column_stack((np.cos(angles), np.sin(angles)))
    a, ta = ordered(inner, points[inner])
    b, tb = ordered(len(points) + np.arange(len(rim)), rim)
    i = j = -1
    bridge = []
    while i + 1 < len(a) or j + 1 < len(b):
        if j + 1 == len(b) or (i + 1 < len(a) and ta[i + 1] < tb[j + 1]):
            bridge.append([a[i], b[j], a[i + 1]])
            i += 1
        else:
            bridge.append([a[i], b[j], b[j + 1]])
            j += 1
    return (
        np.vstack((points, rim)),
        np.vstack((faces, bridge)),
        np.vstack((weights, np.tile(np.eye(16)[0], (len(rim), 1)))),
    )


def add_surface(
    asset,
    pos,
    normal,
    triangles,
    weights,
    bone_ids,
    material,
    transform,
    mirror,
    colors=None,
    uv=None,
):
    local = pos * np.array([1, mirror, 1]) * 0.001
    xyz = local @ transform[:3, :3].T + transform[:3, 3]
    normals = normal * np.array([1, mirror, 1]) @ transform[:3, :3].T
    ranked = np.argsort(-weights, axis=1)[:, :4]
    w = np.take_along_axis(weights, ranked, axis=1)
    w /= w.sum(1)[:, None]
    attrs = dict(
        POSITION=asset.add(xyz, "VEC3", bounds=True),
        NORMAL=asset.add(unit(normals), "VEC3"),
        JOINTS_0=asset.add(np.array(bone_ids)[ranked], "VEC4", 5123),
        WEIGHTS_0=asset.add(w, "VEC4"),
    )
    if uv is not None:
        attrs["TEXCOORD_0"] = asset.add(uv, "VEC2")
    if colors is not None:
        attrs["COLOR_0"] = asset.add(colors, "VEC3")
    if mirror < 0:
        triangles = triangles[:, ::-1]
    asset.doc["meshes"][0]["primitives"].append(
        dict(
            attributes=attrs,
            indices=asset.add(triangles, "SCALAR", 5125),
            material=material,
        )
    )


def add_nails(
    asset, hand, ids, material, matrix, mirror, skin, triangles, weights
):
    verts = []
    faces = []
    ws = []
    nail_uv = []
    for center, axis, side, top, r, joint in hand.nails:
        start = len(verts)
        # Project onto the subdivided dorsal surface; inherit its exact skin weights
        # so the cuticle stays attached during flexion at either subdivision level.
        local = skin - center
        uv = np.column_stack((local @ axis, local @ side))
        chosen = triangles[(np.linalg.norm(local[triangles].mean(1), axis=1) < 3 * r)]
        a, b, c = uv[chosen].transpose(1, 0, 2)
        det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (
            c[:, 0] - a[:, 0]
        )
        keep = np.abs(det) > 1e-7
        a, b, c, chosen, det = a[keep], b[keep], c[keep], chosen[keep], det[keep]
        # Curved nail plate with a lunula end and a rounded, thin free edge.
        for t in np.linspace(-1, 1, 9):
            width = r * (0.55 - 0.16 * abs(t) ** 3)
            for u in np.linspace(-1, 1, 7):
                nail_uv.append([0.02 + 0.96 * (t + 1) / 2, 0.02 + 0.96 * (u + 1) / 2])
                q = np.array([r * 0.77 * t * (1 - 0.23 * u * u), width * u])
                v = (
                    (q[0] - a[:, 0]) * (c[:, 1] - a[:, 1])
                    - (q[1] - a[:, 1]) * (c[:, 0] - a[:, 0])
                ) / det
                w = (
                    (b[:, 0] - a[:, 0]) * (q[1] - a[:, 1])
                    - (b[:, 1] - a[:, 1]) * (q[0] - a[:, 0])
                ) / det
                bary = np.column_stack((1 - v - w, v, w))
                depth = np.sum(bary * (local[chosen] @ top), axis=1)
                depth[bary.min(axis=1) < -0.00001] = -np.inf
                face = int(np.argmax(depth))
                if np.isfinite(depth[face]):
                    verts.append(
                        center
                        + q[0] * axis
                        + q[1] * side
                        + top * (depth[face] + 0.22 + 0.27 * (1 - u * u))
                    )
                    ws.append(bary[face] @ weights[chosen[face]])
                    continue
                verts.append(
                    center
                    + axis * r * (0.70 * t * (1 - 0.22 * u * u))
                    + side * width * u
                    + top * r * (0.665 - 0.17 * u * u - 0.065 * t)
                )
                ws.append(np.eye(len(ids))[joint])
        for i in range(8):
            for j in range(6):
                k = start + i * 7 + j
                faces.extend([[k, k + 7, k + 1], [k + 1, k + 7, k + 8]])
        perimeter = (
            [start + i * 7 for i in range(9)]
            + [start + 56 + j for j in range(1, 7)]
            + [start + i * 7 + 6 for i in range(7, -1, -1)]
            + [start + j for j in range(5, 0, -1)]
        )
        lower = len(verts)
        for i, k in enumerate(perimeter):
            verts.append(verts[k] - top * 0.48)
            ws.append(ws[k])
            nail_uv.append(nail_uv[k])
            j = (i + 1) % len(perimeter)
            faces.extend(
                [[k, lower + i, perimeter[j]], [perimeter[j], lower + i, lower + j]]
            )
    v = np.array(verts)
    f = np.array(faces)
    a, b, c = v[f].transpose(1, 0, 2)
    n = np.zeros_like(v)
    for col in range(3):
        np.add.at(n, f[:, col], np.cross(b - a, c - a))
    add_surface(
        asset, v, unit(n), f, np.array(ws), ids, material, matrix, mirror, uv=nail_uv
    )


def rotations(name, i, side):
    # Degrees of flexion at the three pivots. Axes are in mirrored wrist space.
    if name == "hand_open":
        return [0, 0, 0]
    if name == "hand_fist":
        return [42, 56, 57] if i == 4 else [69, 83, 52]
    if name == "hand_half":
        return [18, 27, 25] if i == 4 else [27, 40, 22]
    if i == 4:
        return [27, 43, 35]
    if name.endswith("knife"):
        return [61, 76, 47]
    if i == 0 and (side == "R" or "dualpistols" in name):
        return [18, 34, 22]
    return [41 + i * 3, 62 + i * 2, 36 + i * 2]


def animate(asset, chains, palms, profiles):
    d = asset.doc
    for name in ["hand_open", "hand_half", "hand_fist"]:
        d["animations"].append(dict(name=name, samplers=[], channels=[]))
    for clip in d["animations"]:
        name = clip["name"]
        if clip["samplers"]:
            time = asset.read(clip["samplers"][0]["input"]).ravel()
            duration = max(float(time[-1]), 0.001)
        else:
            duration = 1.0
        releasing = "reload" in name
        phase = (
            np.array([0.0, 0.22, 0.44, 0.70, 1.0])
            if releasing
            else np.array([0.0, 1.0])
        )
        time = asset.add(phase * duration, "SCALAR", bounds=True)
        family = name.split("_")[-1]
        poses = profiles.get(family, {}) if name.startswith("ref_") else {}
        wrist_target = poses.get("L", {}).get("wrist_in_right")
        if wrist_target is not None:
            bake_arm(asset, clip, np.asarray(wrist_target))
        for side, index in palms.items():
            sign = 1 if side == "L" else -1
            profile = poses.get(side)
            turn = np.asarray(profile["palm"] if profile else [0, 0, 0]) * [
                sign,
                1,
                sign,
            ]
            offset = (
                np.asarray(profile["shift"] if profile else [0, 0, 0])
                * [1, sign, 1]
                * 0.001
            )
            base = np.asarray(d["nodes"][index]["translation"])
            influence = (
                np.array([1, 0.4, 0.2, 0.65, 1])
                if releasing and side == "L"
                else np.ones(len(phase))
            )
            rotation = Rotation.from_rotvec(
                np.deg2rad(turn) * influence[:, None]
            ).as_quat()
            for prop, values, kind in [
                ("translation", base + influence[:, None] * offset, "VEC3"),
                ("rotation", rotation, "VEC4"),
            ]:
                clip["channels"].append(
                    dict(
                        sampler=len(clip["samplers"]),
                        target=dict(node=index, path=prop),
                    )
                )
                clip["samplers"].append(
                    dict(input=time, output=asset.add(values, kind))
                )
        for side, i, nodes in chains:
            mirror = 1 if side == "L" else -1
            for k, node in enumerate(nodes):
                profile = poses.get(side)
                degrees = (
                    profile["bend"][i][k] if profile else rotations(name, i, side)[k]
                )
                scale = (
                    np.array([1, 0.35, 0.18, 0.7, 1])
                    if releasing and (side == "L" or "dualpistols" in name)
                    else np.ones(len(phase))
                )
                axis = (
                    unit(np.array([-0.22 * mirror, 0.62, 0.78 * mirror]))
                    if i == 4
                    else np.array([0.0, 1.0, 0.0])
                )
                quats = Rotation.from_rotvec(
                    np.deg2rad(degrees * scale)[:, None] * axis
                ).as_quat()
                if profile and k == 0:
                    spread = Rotation.from_euler(
                        "z", mirror * profile["splay"][i] * scale, degrees=True
                    )
                    quats = (spread * Rotation.from_quat(quats)).as_quat()
                sampler = len(clip["samplers"])
                clip["samplers"].append(
                    dict(input=time, output=asset.add(quats, "VEC4"))
                )
                clip["channels"].append(
                    dict(sampler=sampler, target=dict(node=node, path="rotation"))
                )


def add_missing_dual_clips(asset, donor):
    """Retarget missing dual-pistol actions between named Studio bind frames."""

    def bones(file):
        joint_ids = file.doc["skins"][0]["joints"]
        inverse = (
            file.read(file.doc["skins"][0]["inverseBindMatrices"])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        return {
            file.doc["nodes"][i]["name"]: (i, np.linalg.inv(m)[:3, :3])
            for i, m in zip(joint_ids, inverse)
        }

    source, dest = bones(donor), bones(asset)
    source_nodes, dest_nodes = donor.doc["nodes"], asset.doc["nodes"]
    parents = {
        child: node.get("name")
        for node in source_nodes
        for child in node.get("children", [])
    }
    existing = {a["name"] for a in asset.doc["animations"]}
    for original in donor.doc["animations"]:
        name = original["name"]
        if not name.endswith("_dualpistols") or name in existing:
            continue
        clip = dict(name=name, samplers=[], channels=[])
        times = {}
        for channel in original["channels"]:
            src = channel["target"]["node"]
            bone = source_nodes[src]["name"]
            if bone not in dest:
                continue
            dst, target_basis = dest[bone]
            parent = parents[src]
            parent_basis = (
                dest[parent][1].T @ source[parent][1]
                if parent in dest and parent in source
                else np.eye(3)
            )
            sampler = original["samplers"][channel["sampler"]]
            src_time = sampler["input"]
            if src_time not in times:
                times[src_time] = asset.add(donor.read(src_time), "SCALAR", bounds=True)
            data = donor.read(sampler["output"])
            key = channel["target"]["path"]
            if key == "rotation":
                basis = (
                    parent_basis
                    @ Rotation.from_quat(data).as_matrix()
                    @ source[bone][1].T
                    @ target_basis
                )
                values = Rotation.from_matrix(basis).as_quat()
                # Keep successive keys on the same quaternion hemisphere.
                for i in range(1, len(values)):
                    if values[i] @ values[i - 1] < 0:
                        values[i] *= -1
                kind = "VEC4"
            elif key == "translation":
                delta = data - source_nodes[src].get("translation", [0, 0, 0])
                values = (
                    dest_nodes[dst].get("translation", [0, 0, 0])
                    + delta @ parent_basis.T
                )
                kind = "VEC3"
            else:
                raise ValueError(key)
            clip["channels"].append(
                dict(sampler=len(clip["samplers"]), target=dict(node=dst, path=key))
            )
            clip["samplers"].append(
                dict(input=times[src_time], output=asset.add(values, kind))
            )
        asset.doc["animations"].append(clip)


def build(role, levels, path):
    asset = CharacterFile(PROJECT / "assets/catalog/players" / f"{role}.glb")
    if role in SKIN and role != "lciay":
        add_missing_dual_clips(
            asset, CharacterFile(PROJECT / "assets/catalog/players/lciay.glb")
        )
    d = asset.doc
    skin = d["skins"][0]
    rig = skin["joints"]
    old_bones = rig.copy()
    bind = list(
        asset.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    )
    hand = Hand(role == "gsg9")
    grip_file = "gsg9.json" if hand.glove else "female.json"
    profiles = json.loads((Path(__file__).parent / "grips" / grip_file).read_text())
    mat = len(d["materials"])
    for name, col, rough in [
        (
            "Hand",
            [0.057, 0.047, 0.037] if hand.glove else [0.77, 0.456, 0.351],
            0.83 if hand.glove else 0.55,
        ),
        ("Nail", [1, 1, 1], 0.25),
    ]:
        d["materials"].append(
            dict(
                name=name,
                pbrMetallicRoughness=dict(
                    baseColorFactor=col + [1], metallicFactor=0, roughnessFactor=rough
                ),
            )
        )
    if role in SKIN:
        texture_nails(asset, d["materials"][mat + 1], SKIN[role][1], role)
    wrists = []
    palms = {}
    cage = np.column_stack((hand.xyz, hand.weights))
    result, quads = subdivide(cage, hand.faces, levels)
    faces = np.vstack((quads[:, [0, 1, 2]], quads[:, [2, 3, 0]]))
    primitives = d["meshes"][0]["primitives"].copy()
    chains = []
    for side, mirror in [("L", 1), ("R", -1)]:
        prefix = f"Bip01 {side} "
        wrist = next(
            k
            for k, n in enumerate(old_bones)
            if d["nodes"][n]["name"] == prefix + "Hand"
        )
        removed = [
            k
            for k, n in enumerate(old_bones)
            if d["nodes"][n]["name"].startswith((prefix + "Hand", prefix + "Finger"))
        ]
        rim = []
        source_colors, source_normals = [], []
        for primitive in primitives:
            attrs = primitive["attributes"]
            js = asset.read(attrs["JOINTS_0"])[:, 0]
            faces0 = asset.read(primitive["indices"]).reshape(-1, 3)
            mask = np.isin(js, removed)
            mixed = faces0[mask[faces0].any(1) & ~mask[faces0].all(1)]
            if not len(mixed):
                continue
            cut = np.unique(mixed[mask[mixed]])
            xyz = asset.read(attrs["POSITION"])[cut]
            rim.extend(
                (xyz @ bind[wrist][:3, :3].T + bind[wrist][:3, 3])
                * 1000
                * [1, mirror, 1]
            )
            if role in SKIN:
                source_colors.extend(sample_wrist(asset, primitive, cut))
                source_normals.extend(
                    asset.read(attrs["NORMAL"])[cut]
                    @ bind[wrist][:3, :3].T
                    * [1, mirror, 1]
                )
            primitive["indices"] = asset.add(
                faces0[~mask[faces0].all(1)], "SCALAR", 5125
            )
        rim, group = np.unique(np.round(rim, 4), axis=0, return_inverse=True)
        if role in SKIN:
            swatches = np.array(
                [
                    np.mean(np.asarray(source_colors)[group == i], axis=0)
                    for i in range(len(rim))
                ]
            )
            cuff_normals = unit(
                np.array(
                    [
                        np.mean(np.asarray(source_normals)[group == i], axis=0)
                        for i in range(len(rim))
                    ]
                )
            )
        wrist_world = np.linalg.inv(bind[wrist])
        ids = [wrist]
        anchor = np.array([0.032, 0.003 * mirror, 0.003])
        if profiles:
            palms[side] = len(d["nodes"])
            d["nodes"][old_bones[wrist]].setdefault("children", []).append(palms[side])
            d["nodes"].append(dict(name=side + "_Palm", translation=anchor.tolist()))
            palm_matrix = np.eye(4)
            palm_matrix[:3, 3] = anchor
            palm_bind = len(rig)
            rig.append(palms[side])
            bind.append(np.linalg.inv(wrist_world @ palm_matrix))
        for i, name in enumerate(hand.digits):
            parent = palms.get(side, old_bones[wrist])
            last = anchor if side in palms else np.zeros(3)
            nodes = []
            for k, pivot in enumerate(hand.pivots[i]):
                p = pivot * [1, mirror, 1] * 0.001
                index = len(d["nodes"])
                nodes.append(index)
                d["nodes"][parent].setdefault("children", []).append(index)
                d["nodes"].append(
                    dict(name=f"{side}_{name}_{k + 1}", translation=(p - last).tolist())
                )
                relative = np.eye(4)
                relative[:3, 3] = p
                bind.append(np.linalg.inv(wrist_world @ relative))
                ids.append(len(rig))
                rig.append(index)
                parent = index
                last = p
            chains.append((side, i, nodes))
        pts, tri, w = collar(result[:, :3], faces.copy(), result[:, 3:], rim)
        # Low-relief features in wrist space. The silhouette, tendon ridges and
        # thenar/hypothenar pads remain visible in the neutral clay material.
        x, y, z = pts.T

        def bump(cx, cy, rx, ry):
            return np.exp(-(((x - cx) / rx) ** 2) - ((y - cy) / ry) ** 2)

        palmar = np.clip((4 - z) / 12, 0, 1)
        dorsal = np.clip((z - 4) / 12, 0, 1)
        relief = (
            6 * bump(69, -21, 25, 13)
            + 4.8 * bump(76, 26, 34, 11)
            - 3 * bump(83, 3, 28, 13)
        )
        crease = np.exp(
            -(((x - (96 + 0.24 * y - 0.004 * y * y)) / 3.2) ** 2) - (y / 34) ** 6
        )
        thenar = np.exp(
            -(((y - (-4 - 0.010 * (x - 70) ** 2)) / 2.8) ** 2) - ((x - 68) / 23) ** 4
        )
        relief -= 1.7 * crease + 1.25 * thenar
        back = np.zeros(len(x))
        for digit in range(4):
            pivot = hand.pivots[digit][0]
            track = pivot[1] * (0.48 + 0.52 * np.clip((x - 35) / 75, 0, 1))
            back += 1.55 * np.exp(-(((y - track) / 3.6) ** 2) - ((x - 80) / 32) ** 4)
            back += 2.65 * bump(pivot[0] - 2, pivot[1], 8.5, 6.5)
        pts[: -len(rim), 2] += (dorsal * back - palmar * relief)[: -len(rim)]
        if hand.glove:
            shape_knuckles(pts, hand)
        normals = orient(pts, tri)
        if profiles:
            influence = np.clip((pts[:, 0] - 32) / 36, 0, 1)
            palm_weight = w[:, 0] * influence * influence * (3 - 2 * influence)
            w[:, 0] -= palm_weight
            w = np.column_stack((w, palm_weight))
            ids.append(palm_bind)
        if role in SKIN:
            wrists.append((rim, swatches))
            mapped, n, faces_mapped, weights_mapped, uv = map_skin(
                pts, normals, tri, w, len(wrists) - 1
            )
            n = match_wrist_normals(mapped, n, rim, cuff_normals)
        else:
            mapped, n, faces_mapped, weights_mapped, uv = map_glove(pts, normals, tri, w)
        add_surface(asset, mapped, n, faces_mapped, weights_mapped, ids, mat, wrist_world, mirror, uv=uv)
        if hand.nails:
            add_nails(
                asset,
                hand,
                ids,
                mat + 1,
                wrist_world,
                mirror,
                pts,
                tri,
                w,
            )
    if role in SKIN:
        texture_skin(asset, d["materials"][mat], hand, role, wrists)
    else:
        glove_material(asset, d["materials"][mat], hand)
    skin["inverseBindMatrices"] = asset.add(np.array(bind).transpose(0, 2, 1), "MAT4")
    animate(asset, chains, palms, profiles)
    path.parent.mkdir(parents=True, exist_ok=True)
    gltf_write(path, d, asset.binary)
    print(
        path,
        sum(
            d["accessors"][p["indices"]]["count"] // 3
            for p in d["meshes"][0]["primitives"]
        ),
        "triangles",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["gsg9", *SKIN])
    parser.add_argument("output", type=Path)
    parser.add_argument("--levels", type=int, choices=[1, 2, 3], default=2)
    args = parser.parse_args()
    build(args.role, args.levels, args.output)
