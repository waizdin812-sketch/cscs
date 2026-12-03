"""Subdivide Lciay's animated Studio cage without pulling its surface off the femur.

GoldSrc assigns one bone to each original corner. Interpolating positions and
weights separately in bind space introduces a cross term wherever two bones
rotate differently. Anchors keep each such corner on its original bone while
sharing a rotation frame. Their linear blend therefore reproduces the point
on the *posed* original triangle, including between animation keys.
"""

import numpy as np
from scipy.spatial.transform import Rotation


class LegCage:
    def __init__(self, asset, surface):
        doc = asset.doc
        skin = doc["skins"][0]
        joints = skin["joints"]
        nodes = doc["nodes"]
        inverse = list(asset.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4))
        rest = np.linalg.inv(np.array(inverse).transpose(0, 2, 1))
        parent = {
            child: i
            for i, node in enumerate(nodes)
            for child in node.get("children", [])
        }
        bones = surface.w[surface.f].argmax(2)
        names = {nodes[node]["name"]: i for i, node in enumerate(joints)}
        self.corner = bones.copy()
        self.mixed = np.zeros(len(bones), dtype=bool)
        anchors = {}
        groups = {}
        for fi in np.flatnonzero(surface.tags["legs"]):
            source = bones[fi]
            if not np.allclose(surface.w[surface.f[fi], source], 1):
                raise ValueError("Expected one original Studio bone at each leg corner")
            if np.all(source == source[0]):
                continue
            side = "L" if surface.x[surface.f[fi], 0].mean() > 0 else "R"
            calf = names[f"Bip01 {side} Foot"] in source
            frame = names[f"Bip01 {side} {'Calf' if calf else 'Thigh'}"]
            self.mixed[fi] = True
            for k, (joint, vertex) in enumerate(zip(source, surface.f[fi])):
                if joint == frame:
                    continue
                pt = surface.x[vertex] * 0.001
                key = (joint, frame, tuple(pt))
                if key not in anchors:
                    jnode, fnode = joints[joint], joints[frame]
                    # Each participating source is a direct child or parent of the frame.
                    inverse_track = parent[jnode] == fnode
                    if not inverse_track and parent[fnode] != jnode:
                        raise ValueError("Leg corner is outside the original joint chain")
                    track_node = jnode if inverse_track else fnode
                    world = rest[frame].copy()
                    world[:3, 3] = pt
                    local = np.linalg.inv(rest[joint]) @ world
                    idx = len(nodes)
                    nodes[jnode].setdefault("children", []).append(idx)
                    mode = "inverse" if inverse_track else "copy"
                    name = (
                        f"LegCage__{mode}__{nodes[track_node]['name']}__{len(anchors)}"
                    )
                    nodes.append(
                        dict(
                            name=name,
                            translation=local[:3, 3].tolist(),
                            rotation=Rotation.from_matrix(local[:3, :3])
                            .as_quat()
                            .tolist(),
                        )
                    )
                    anchors[key] = len(joints)
                    groups.setdefault((track_node, inverse_track), []).append(idx)
                    joints.append(idx)
                    inverse.append(np.linalg.inv(world).T)
                self.corner[fi, k] = anchors[key]
        for clip in doc["animations"]:
            rotations = {
                c["target"]["node"]: c["sampler"]
                for c in clip["channels"]
                if c["target"]["path"] == "rotation"
            }
            for (driver, inv), targets in groups.items():
                if driver not in rotations:
                    continue
                idx = rotations[driver]
                if inv:
                    sampler = clip["samplers"][idx]
                    rotations_inv = asset.read(sampler["output"]).copy()
                    rotations_inv[:, :3] *= -1
                    idx = len(clip["samplers"])
                    clip["samplers"].append(
                        dict(sampler, output=asset.add(rotations_inv, "VEC4"))
                    )
                clip["channels"].extend(
                    dict(sampler=idx, target=dict(node=n, path="rotation"))
                    for n in targets
                )
        skin["inverseBindMatrices"] = asset.add(inverse, "MAT4")
        surface.w = np.pad(surface.w, ((0, 0), (0, len(joints) - surface.nj)))
        surface.nj = len(joints)

    def apply(self, surface, faces, bary, points, weights):
        # Keep every straight original segment in position. A short normal offset
        # at the curved knee is capped in mm and fades to zero along the shafts.
        corners = surface.x[surface.f[faces]]
        linear = np.einsum("nk,nkj->nj", bary, corners)
        h = linear[:, 1]
        knee = np.clip((h - 481.0) / 65.0, 0, 1) * np.clip((682.0 - h) / 65.0, 0, 1)
        points[:] = linear + (points - linear) * knee[:, None]
        ids = np.flatnonzero(self.mixed[faces])
        weights[ids] = 0
        np.add.at(weights, (ids[:, None], self.corner[faces[ids]]), bary[ids])
