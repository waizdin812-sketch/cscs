"""Volume-preserving bend rings for Lciay's original Studio limbs.

The four anatomical joints and their original child chains remain authoritative.
Intermediate rotation frames keep a skinned section round through a sharp bend
with ordinary glTF linear blend skinning (including Blender and Godot).
"""

from dataclasses import dataclass

import numpy as np
from scipy.spatial.transform import Rotation
from lciay_surface import unit


@dataclass
class Hinge:
    title: str
    side: str
    proximal: int
    distal: int
    helpers: list
    pivot: np.ndarray
    axis: np.ndarray
    span: float


FRACTIONS = (0.0, 0.25, 0.50, 0.75, 1.0)


def ease(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def bend_shift(axis, span, rotation, intermediate, fraction, knee):
    # The section normal turns gradually but its centre stays near the bone
    # shafts. Rotating its axial offset around the joint alone bows both bones.
    direction = rotation.apply(axis)
    cosine = np.clip(direction @ axis, -1, 1)
    flexion = np.degrees(np.arccos(cosine))
    if knee:
        release = ease((flexion - 111) / 11)
        contact = 30 * ease((flexion - 114) / 21)
    else:
        release = ease((flexion - 125) / 14)
        contact = 24 * ease((flexion - 125) / 21)
    # At full flexion the calf/thigh or forearm/biceps touch. Displace the
    # contacting soft tissue towards its own shaft on each side of the fold.
    away = (
        cosine[:, None] * axis - direction
        if fraction < 0.5
        else axis - cosine[:, None] * direction
    )
    away /= np.maximum(np.linalg.norm(away, axis=1, keepdims=True), 1.0e-8)
    if fraction in (0, 1):
        return away * contact[:, None]
    # Invert smoothstep to find the section, then join the shaft axes with a
    # short quadratic fillet, releasing the inward travel for deep flexion.
    axial = -2 * span * np.sin(np.arcsin(1 - 2 * fraction) / 3)
    half = 0.43 * span
    u = np.clip((axial + half) / (2 * half), 0, 1)
    line = half * (u * u * direction - (1 - u) ** 2 * axis)
    line += min(axial + half, 0.0) * axis + max(axial - half, 0.0) * direction
    retained = 0.62 if knee else 0.0
    shift = (0.72 + (retained - 0.72) * release)[:, None] * (
        line - axial * intermediate.apply(axis)
    )
    if fraction != 0.5:
        shift += away * (0.45 * contact)[:, None]
    return shift


def add_hinges(asset, *, knees=True):
    nodes = asset.doc["nodes"]
    skin = asset.doc["skins"][0]
    joints = skin["joints"]
    indices = {nodes[n]["name"]: i for i, n in enumerate(joints)}
    inverse = list(asset.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4))
    rest_world = np.linalg.inv(np.array(inverse).transpose(0, 2, 1))
    bind = rest_world[:, :3, 3] * 1000
    hinges = []
    for side in ["L", "R"]:
        for title, names, span in [
            ("Knee", ("Thigh", "Calf", "Foot"), 140.0),
            ("Elbow", ("UpperArm", "Forearm", "Hand"), 112.0),
        ]:
            if title == "Knee" and not knees:
                continue
            upper, pivot, end = [indices[f"Bip01 {side} {n}"] for n in names]
            axis = bind[end] - bind[upper]
            axis = axis / np.linalg.norm(axis)
            local_axis = rest_world[upper, :3, :3].T @ axis
            source = nodes[joints[pivot]]
            rest = Rotation.from_quat(source["rotation"])
            helpers = []
            for fraction in FRACTIONS:
                helper = len(nodes)
                nodes[joints[upper]].setdefault("children", []).append(helper)
                nodes.append(
                    dict(
                        name=f"{side}_{title}_Bend_{round(fraction * 100)}",
                        rotation=source["rotation"].copy(),
                        translation=source["translation"].copy(),
                    )
                )
                helpers.append(len(joints))
                joints.append(helper)
                inverse.append(inverse[pivot])
            hinges.append(
                Hinge(title, side, upper, pivot, helpers, bind[pivot], axis, span)
            )
            for clip in asset.doc["animations"]:
                channels = {
                    ch["target"]["path"]: ch["sampler"]
                    for ch in clip["channels"]
                    if ch["target"]["node"] == joints[pivot]
                }
                if "rotation" not in channels:
                    continue
                sampler = clip["samplers"][channels["rotation"]]
                rotation = Rotation.from_quat(asset.read(sampler["output"]))
                relative = (rest.inv() * rotation).as_rotvec()
                times = asset.read(sampler["input"]).ravel()
                origins = np.tile(source["translation"], (len(times), 1))
                if "translation" in channels:
                    movement = clip["samplers"][channels["translation"]]
                    positions = asset.read(movement["output"])
                    keys = asset.read(movement["input"]).ravel()
                    origins = np.column_stack(
                        [np.interp(times, keys, component) for component in positions.T]
                    )
                for bone, fraction in zip(helpers, FRACTIONS):
                    middle = rest * Rotation.from_rotvec(relative * fraction)
                    values = middle.as_quat()
                    for k in range(1, len(values)):
                        if values[k - 1] @ values[k] < 0.0:
                            values[k] *= -1
                    track = len(clip["samplers"])
                    clip["samplers"].append(
                        dict(sampler, output=asset.add(values, "VEC4"))
                    )
                    clip["channels"].append(
                        dict(
                            sampler=track,
                            target=dict(node=joints[bone], path="rotation"),
                        )
                    )
                    shift = bend_shift(
                        local_axis,
                        span,
                        rotation * rest.inv(),
                        middle * rest.inv(),
                        fraction,
                        title == "Knee",
                    )
                    track = len(clip["samplers"])
                    clip["samplers"].append(
                        dict(sampler, output=asset.add(origins + shift * 0.001, "VEC3"))
                    )
                    clip["channels"].append(
                        dict(
                            sampler=track,
                            target=dict(node=joints[bone], path="translation"),
                        )
                    )
    skin["inverseBindMatrices"] = asset.add(inverse, "MAT4")
    return hinges


def fit_hinge_weights(part, hinges):
    title = {"Sculpted leg sections": "Knee", "sleeves": "Elbow"}.get(part.name)
    if not title:
        return
    for h in hinges:
        if h.title != title:
            continue
        side = 1 if h.side == "L" else -1
        axial = (part.xyz - h.pivot) @ h.axis
        ids = np.flatnonzero((side * part.xyz[:, 0] > 0) & (abs(axial) < h.span + 15))
        along = axial[ids]
        offset = part.xyz[ids] - h.pivot
        radial = offset - along[:, None] * h.axis
        sagittal = radial[:, 2] / np.maximum(np.linalg.norm(radial, axis=1), 0.001)
        # The flat anterior patella travels as one small plate. The cloth at
        # the back of the elbow wraps the olecranon, riding slightly farther
        # with the ulna. The crease on the opposite side can still compress.
        if h.title == "Knee":
            prominence = np.clip((sagittal - 0.15) / 0.75, 0, 1)
            plate = 1 - ease((abs(along) - 17) / 47)
            along = along * (1 - 0.99 * prominence * plate)
        else:
            prominence = np.clip((-sagittal - 0.16) / 0.72, 0, 1)
            along = along - 0.46 * prominence * (along - 10) * np.exp(
                -(((along - 6) / 32) ** 2)
            )
        t = np.clip((along / h.span + 1) * 0.5, 0, 1)
        # Zero slope at the transition to each rigid shaft. Interpolating
        # adjacent frames bounds linear-blend flattening even in a deep crouch.
        t = t * t * (3 - 2 * t) * 4
        bones = np.array([h.proximal, *h.helpers[1:-1], h.distal])
        envelope = np.clip((h.span + 15 - abs(axial[ids])) / 15, 0, 1)
        # A quadratic blend at the boundary between adjacent frames avoids
        # a change of silhouette tangent where one rotation takes over.
        # Merge padded end hats into the two shaft bones.
        part.weights[ids] *= 1 - envelope[:, None]
        rounding = 0.44

        def softened_abs(v):
            a = np.abs(v)
            return a + np.maximum(rounding - a, 0) ** 2 / (2 * rounding)

        for k, bone in enumerate(bones):
            at = t - k
            if k == 0:
                gain = 0.5 * (softened_abs(at - 1) - softened_abs(at) + 1)
            elif k == len(bones) - 1:
                gain = 0.5 * (softened_abs(at + 1) - softened_abs(at) + 1)
            else:
                gain = 0.5 * (
                    softened_abs(at + 1) - 2 * softened_abs(at) + softened_abs(at - 1)
                )
            part.weights[ids, bone] += envelope * np.maximum(gain, 0)
        # Only the facing halves of the two shafts compress in a deep fold.
        # The end helpers coincide with the original shafts in ordinary poses.
        support = h.span + (100 if h.title == "Knee" else 80)
        ids = np.flatnonzero((side * part.xyz[:, 0] > 0) & (abs(axial) < support))
        offset = part.xyz[ids] - h.pivot
        radial = offset - axial[ids, None] * h.axis
        front = radial[:, 2] / np.maximum(np.linalg.norm(radial, axis=1), 0.001)
        facing = -front if h.title == "Knee" else front
        gain = ease(facing / 0.85) * ease((support - abs(axial[ids])) / 25)
        for source, target in [(h.proximal, h.helpers[0]), (h.distal, h.helpers[-1])]:
            transferred = part.weights[ids, source] * gain
            part.weights[ids, source] -= transferred
            part.weights[ids, target] += transferred


def blend_knee_weights(part, hinges):
    """Round the patella and keep the posterior contour close to the Studio cage."""
    cage = part.weights.copy()
    fit_hinge_weights(part, hinges)
    strength = np.zeros(len(part.xyz))
    for hinge in hinges:
        if hinge.title != "Knee":
            continue
        side = 1 if hinge.side == "L" else -1
        ids = np.flatnonzero(side * part.xyz[:, 0] > 0)
        offset = part.xyz[ids] - hinge.pivot
        radial = offset - (offset @ hinge.axis)[:, None] * hinge.axis
        posterior = -radial[:, 2] / np.maximum(np.linalg.norm(radial, axis=1), 0.001)
        knee = 1 - ease((np.abs(offset[:, 1]) - 44) / 59)
        # The authored hinge smooths the patella but pulls the popliteal
        # contour toward the joint. Preserve more of the Studio silhouette there.
        strength[ids] = knee * (1 - 0.42 * ease((posterior - 0.15) / 0.70))
    part.weights[:] = cage * (1 - strength[:, None]) + part.weights * strength[:, None]


def fit_patella_contour(part, hinges):
    """Build the left and right contour targets for deep knee flexion."""
    shapes = {}
    for hinge in (h for h in hinges if h.title == "Knee"):
        side = 1 if hinge.side == "L" else -1
        ids = np.flatnonzero(
            (side * part.xyz[:, 0] > 0)
            & (np.abs(part.xyz[:, 1] - hinge.pivot[1]) < 160)
        )
        points = part.xyz[ids]
        front = np.array([0.0, 0.0, 1.0])
        front -= (front @ hinge.axis) * hinge.axis
        front /= np.linalg.norm(front)

        def fitted_points(xyz):
            offset = xyz - hinge.pivot
            along = offset @ hinge.axis
            radial = offset - along[:, None] * hinge.axis
            depth = np.maximum(radial @ front, 0)
            # Compress the front profile monotonically through each section.
            # Turning a fixed offset on by angle can fold the medial faces.
            front_depth = np.where(depth < 8, depth**2 / 16, depth - 4)
            thigh_width = np.where(along < -48.4, 31.6, 27.4)
            thigh = .275 * np.exp(-((along + 48.4) / thigh_width) ** 2)
            shin_width = np.where(along < 36.3, 14.0, 32.6)
            shin = .703 * np.exp(-((along - 36.3) / shin_width) ** 2)
            shin += .045 * np.exp(-((along - 101) / 26) ** 2)
            taper = ease((141 - np.abs(along)) / 27)
            amount = (thigh + shin) * taper * front_depth
            return xyz - amount[:, None] * front

        vertices = np.zeros_like(part.xyz)
        vertices[ids] = fitted_points(points) - points
        jacobian = np.stack(
            [
                (fitted_points(points + step) - fitted_points(points - step)) / 0.2
                for step in np.eye(3) * 0.1
            ],
            axis=2,
        )
        normals = np.linalg.solve(
            jacobian.transpose(0, 2, 1), part.normals[ids, :, None]
        )[..., 0]
        normal_delta = np.zeros_like(part.normals)
        normal_delta[ids] = unit(normals) - part.normals[ids]
        shapes[hinge.side + "_Knee_Contour"] = (vertices, normal_delta)
    return shapes
