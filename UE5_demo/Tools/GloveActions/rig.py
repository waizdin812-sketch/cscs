"""Read CSCS reference data and transport each finger's local frame along its bones.

Authoring only. The game reads GlovePoses.inl and the two LOD0 weight profiles.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

PROJECT = Path(__file__).resolve().parents[2]
SAVED = PROJECT / "Saved" / "GloveRig"
# Same order as RidgeHands::ArmBone. Canonical 20 is unused on the male rig.
MALE_ORDER = [0, 3, 4, 5, 6, 19, 20, 21, 10, 11, 12, 7, 8, 9, 13, 14, 15,
              16, 17, 18, 1, 22, 23, 34, 35, 36, 31, 32, 33, 28, 29, 30, 25,
              26, 27, 37, 38, 39, 24]
X, Y, Z = np.eye(3)


def norm(values):
    return np.linalg.norm(values, axis=-1)


def unit(vec):
    mag = norm(vec)
    if mag < 1e-9:
        raise ValueError("A joint has zero length")
    return vec / mag


def unitrow(values):
    return values / np.maximum(1e-9, norm(values)[:, None])


def frame(along, up):
    # Match the game's FRotationMatrix::MakeFromZY.
    z = unit(up)
    x = unit(np.cross(along, z))
    return np.stack((x, np.cross(z, x), z), axis=1)


def aim(old, new):
    a, b = unit(old), unit(new)
    if a @ b < -.999999:
        raise ValueError("A finger would turn back on itself")
    return Rotation.from_quat(np.r_[np.cross(a, b), 1 + a @ b]).as_matrix()


@lru_cache(None)
def read_source(path, model):
    vertices, weights, triangles, tangents, default = [], [], [], [], []
    order = np.array(MALE_ORDER if model == 0 else range(39))
    lookup = {bone: i for i, bone in enumerate(order)}
    joints = np.zeros((39, 3))
    keep = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *values = line.split()
        if tag == "b":
            index = lookup.get(int(values[0]))
            if index is not None:
                joints[index] = values[1:4]
        elif tag == "s":
            keep = int(values[0]) == int(model != 2)
        elif tag == "v":
            vertices.append(values[:3])
            row = np.zeros(39)
            for bone, weight in zip(values[3::2], values[4::2]):
                row[lookup.get(int(bone), 0)] = int(weight) / 65535.
            weights.append(row)
        elif tag == "f" and keep:
            triangles.append(values)
        elif tag == "tbn":
            tangents.append(values[:9])
        elif tag == "gpu":
            default.append(int(values[-1]))
    v = np.array(vertices, float)
    if model < 2 and (len(tangents) != len(v) or len(default) != len(v)):
        raise ValueError(f"Missing LOD0 tangent or skin data in {path}")
    if not len(triangles):
        raise ValueError(f"No hand faces in {path}")
    return (v, np.stack(weights), np.array(triangles, int), joints, order,
            np.array(tangents, float), np.array(default, int))


class Rig:
    """One hand expressed in a common right-handed palm frame."""

    def __init__(self, model, side, folder=SAVED):
        self.model = model
        self.side = side
        self.name = ("M", "F", "B")[model] + ("R" if side > 0 else "L")
        v, w, faces, ref, self.order, self.tangents, self.default = read_source(
            folder / f"knife_{model}.txt", model)
        if model:
            w = w.copy()
            for child, parent in ((20, 2), (38, 22)):
                w[:, parent] += w[:, child]
                w[:, child] = 0.
        first = 23 if side > 0 else 5
        self.ids = np.r_[[21, 22] if side > 0 else [1, 2], np.arange(first, first + 15)]
        origin = ref[self.ids[5:15:3]].mean(0)
        self.flip = np.diag([float(side), 1., 1.])
        self.basis = frame(origin - ref[self.ids[1]], ref[first+3] - ref[first+12]) @ self.flip
        self.p = (ref[self.ids] - origin) @ self.basis
        keep = w[:, self.ids].sum(1) > .5
        self.raw, reverse = np.unique(faces[keep[faces].all(1)], return_inverse=True)
        self.f = reverse.reshape(-1, 3)
        self.v = (v[self.raw] - origin) @ self.basis
        self.w = w[self.raw][:, self.ids]
        self.idx = self.w.argmax(1)
        if not np.allclose(self.w.sum(1), 1.):
            raise ValueError("Unexpected weight from a different arm")
        links = []
        for j in range(2, 17, 3):
            links.extend(np.diff(self.p[j:j+3], axis=0))
            # The terminal bone has no child. Estimate the pad direction from
            # the outer quarter of the corresponding original vertices.
            tips = self.v[self.idx == j+2] - self.p[j+2]
            far = tips[norm(tips) >= np.quantile(norm(tips), .77)]
            axis = unit(far.mean(0))
            links.append(axis * (tips @ axis).max())
        self.link = np.stack(links)
        self.dir = unitrow(self.link)
        self.length = norm(self.link)

    def pose(self, shape):
        """Forward kinematics in palm space. Positions are measured in cm."""
        p = self.p.copy()
        rotations = np.tile(np.eye(3), (17, 1, 1))
        for finger in range(5):
            parent = np.eye(3)
            for k in range(3):
                joint = 2 + finger * 3 + k
                target = unit(shape[joint+1])
                delta = aim(parent @ self.dir[joint-2], target) @ parent
                roll = shape[18+finger, k]
                if abs(roll) > 1e-5:
                    delta = Rotation.from_rotvec(target * np.deg2rad(roll)).as_matrix() @ delta
                rotations[joint] = delta
                if k < 2:
                    p[joint+1] = p[joint] + self.length[joint-2] * target
                parent = delta
        return p, rotations

    def deform(self, p, rotations):
        """Apply linear blend skinning in the source hand's palm frame."""
        blend = (self.w @ rotations.reshape(17, 9)).reshape(-1, 3, 3)
        coords = np.einsum("ijk,ik->ij", blend, self.v)
        coords += self.w @ (p - (rotations @ self.p[:, :, None])[:, :, 0])
        return coords
