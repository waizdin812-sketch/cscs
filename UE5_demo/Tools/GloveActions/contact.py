"""Contact fitting for an authored grip on a CSCS hand. All distances are cm."""
import struct

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from rig import PROJECT, Z, frame, norm, unit, unitrow


def apply_profile(rig):
    """Use the same four byte weights as the in-game component."""
    if rig.model == 2:
        return
    table = PROJECT / f"Content/RidgeData/Lanwan/Gloves/knife_{rig.model}.weights"
    data = table.read_bytes()
    magic, count, _ = struct.unpack_from("<4sHH", data)
    assert magic == b"GVA1" and count == len(rig.default)
    rows = np.frombuffer(data, dtype=np.uint8, offset=8).reshape(count, 12)[rig.raw]
    ids = rows[:, :4].copy()
    if rig.model:
        ids[ids == (38 if rig.side > 0 else 20)] = 22 if rig.side > 0 else 2
    weights = np.zeros_like(rig.w)
    for k, joint in enumerate(rig.order[rig.ids]):
        weights[:, k] = ((ids == joint) * rows[:, 4:8]).sum(axis=1) / 255.
    if not np.allclose(weights.sum(axis=1), 1.):
        raise ValueError("Incorrect profile or skeleton")
    rig.w = weights


def skin(rig, shape):
    p, a = rig.pose(shape)
    coords = rig.deform(p, a)
    return coords @ (frame(*shape[1:3]) @ rig.flip).T + shape[0]


def case_distance(p):
    d = abs(p[:, 1:]) - [2.62, 6.75]
    corners = norm(np.maximum(d, 0)) + np.minimum(d.max(axis=1), 0) - .96
    q = np.column_stack([corners, abs(p[:, 0]) - .32])
    return norm(np.maximum(q, 0)) + np.minimum(q.max(axis=1), 0) - .12


def box_distance(p, half):
    d = abs(p) - half
    return norm(np.maximum(d, 0)) + np.minimum(d.max(axis=1), 0)


def fan(shape, digit, spread, twist=0.):
    # Splay about the metacarpal, leaving both distal joints articulated.
    j = 3 + 3 * digit
    axis = unit(np.cross(shape[j], Z))
    shape[j:j+3] = Rotation.from_rotvec(axis * np.deg2rad(spread)).apply(shape[j:j+3])
    shape[18+digit, 0] += twist


def samples(rig, digit):
    start = 2 + 3 * digit
    keep = ((rig.idx + 1)//3 == digit+1) | (rig.w[:, start:start+3].sum(axis=1) > .33)
    ends = rig.idx == start+2
    faces = rig.f[keep[rig.f].all(axis=1)]
    pairs = np.vstack([faces[:, [i, (i+1) % 3]] for i in range(3)])
    edges = np.unique(np.sort(pairs, axis=1), axis=0)
    edges = edges[norm(rig.v[edges[:, 1]] - rig.v[edges[:, 0]]) > .32]
    tip = np.r_[ends[keep], ends[edges].all(axis=1), ends[faces].all(axis=1)]
    return keep, tip, edges, faces


def fit(rig, shape, digit, distance, target=None, bias=1., pressure=1., margin=.024,
        clearance=None, spread=2.5):
    """Constrained hinge chain, with opposition at the thumb base."""
    keep, tip, edges, faces = samples(rig, digit)
    j = 3 + 3 * digit
    before = shape[j:j+3].copy()
    base = np.arctan2(before[0, 2], before[0, 1])
    angle = np.unwrap(np.arctan2(-before[:, 0],
        before[:, 1]*np.cos(base) + before[:, 2]*np.sin(base)))

    def apply(offset):
        if digit == 0:
            shape[j:j+3] = unitrow(before + offset.reshape(3, 3))
            return
        values = np.deg2rad(offset)
        bent = angle + np.cumsum(values[1:])
        shape[j:j+3] = np.c_[-np.sin(bent), np.cos(bent)*np.cos(base+values[0]),
                             np.cos(bent)*np.sin(base+values[0])]

    def error(offset):
        apply(offset)
        v = skin(rig, shape)
        points = np.vstack([v[keep], v[edges].mean(1), v[faces].mean(1)])
        gap = distance(points)
        terms = [penalty*offset, np.minimum(gap-.018, 0.)*26.]
        if pressure:
            terms.append([pressure*(gap[tip].min()-margin)*14.])
        if target is not None:
            terms.append((points[tip].mean(0)-target)*2.73)
        if clearance is not None:
            terms.append(clearance(points))
        return np.concatenate(terms)

    penalty = (np.array([.17, .106, .099, .092]) if digit else 3.9)*bias
    limits = ([-spread, -19, -12, -9], [spread, 28, 19, 14]) if digit else (-.45, .45)
    solved = least_squares(error, np.zeros(4 if digit else 9), bounds=limits,
                           max_nfev=29, ftol=1e-5)
    apply(solved.x)


def phone_grip(rig, shape):
    """Keep the thumb on the bezel while the other four pads support the back."""
    def clear_numbers(points):
        return np.maximum(0., points[:, 1]+3.05)*np.clip(.52-points[:, 0], 0., 1.)*5.

    fit(rig, shape, 0, case_distance, [-1.12, -3.98, .62], bias=1.24, clearance=clear_numbers)
    for d in range(1, 5):
        # The longest finger reaches past the far edge. Constrain its whole
        # pad to the back plane so the mesh edge cannot cut the rounded rail.
        surface = (lambda p: p[:, 0] - .44) if d == 2 else case_distance
        fit(rig, shape, d, surface, bias=1.32, margin=.03)


def align_pointer(rig, shape, degrees):
    """Rotate the hand around the actual pad contact rather than the nail joint."""
    shape[1:3] = Rotation.from_rotvec([0., -np.deg2rad(degrees), 0.]).apply(shape[1:3])
    tip = skin(rig, shape)[rig.idx == 7]
    shape[0] -= tip[tip[:, 0].argmax()]

