"""Check glove poses on the original UE LOD0, including slerp between grips."""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from contact import apply_profile, case_distance, skin
from rig import Rig, SAVED, norm


def dot(a, b):
    return np.sum(a * b, axis=-1)


def crosses(edges, triangles):
    """Open segment / triangle intersection. Exclude shared edges and grazing contacts."""
    origin, end = edges[:, 0], edges[:, 1]
    ray = end - origin
    a, b, c = triangles.transpose(1, 0, 2)
    h = np.cross(ray, c - a)
    det = dot(b - a, h)
    inv = np.divide(1., det, out=np.zeros_like(det), where=abs(det) > 1.e-10)
    q = np.cross(origin - a, b - a)
    u, v = dot(origin - a, h) * inv, dot(ray, q) * inv
    along = dot(c - a, q) * inv
    eps = .0001
    return (u > eps) & (v > eps) & (u + v < 1. - eps) & (along > eps) & (along < 1. - eps)


class Surface:
    def __init__(self, rig):
        self.rig = rig
        # Use the original bind labels. Joint weight blending must never
        # silently turn a failing fingertip into a palm or a web triangle.
        labels = (rig.idx[rig.f] + 1) // 3
        select = (labels.min(1) > 0) & (labels.min(1) == labels.max(1))
        self.fingers = labels[select, 0]
        self.tri = rig.f[select]
        self.foreign = np.triu(self.fingers[:, None] != self.fingers[None, :], 1)

    def intersections(self, points):
        p = points[self.tri]
        low, high = p.min(1), p.max(1)
        active = self.foreign.copy()
        for d in range(3):
            active &= low[:, None, d] < high[None, :, d]
            active &= high[:, None, d] > low[None, :, d]
        a, b = np.nonzero(active)
        hits = np.zeros(len(a), bool)
        for edge in ((0, 1), (1, 2), (2, 0)):
            hits |= crosses(p[a][:, edge], p[b])
            hits |= crosses(p[b][:, edge], p[a])
        return sorted(set(zip(self.fingers[a[hits]].tolist(), self.fingers[b[hits]].tolist())))

    def blend(self, start, end, steps):
        # The runtime uses slerp on cumulative finger rotations. A rigid change
        # of palm frame or reflection leaves finger intersections unchanged.
        rig = self.rig
        a, b = rig.pose(start)[1], rig.pose(end)[1]
        weight = np.linspace(0., 1., steps + 2)[1:-1]
        rotations = np.stack([Slerp([0., 1.], Rotation.from_matrix([i, j]))(weight).as_matrix()
                              for i, j in zip(a, b)], axis=1)
        for turn in rotations:
            p = rig.p.copy()
            for joint in range(2, 17, 3):
                for j in (joint, joint + 1):
                    p[j+1] = p[j] + turn[j] @ rig.link[j-2]
            yield rig.deform(p, turn)


def check(folder):
    poses = json.loads(Path(__file__).with_name("poses.json").read_text(encoding="utf-8"))["poses"]
    problems = []
    total = 0
    pairs = [("Hover", "Press"), ("Rest", "Brace"), ("Offer", "Card"),
             ("Bottle", "Release"), ("Fruit", "Release"), ("ParcelR", "OpenR"), ("ParcelL", "OpenL")]
    for model in (0, 1):
        for side in (-1, 1):
            rig = Rig(model, side, folder)
            apply_profile(rig)
            test = Surface(rig)
            table = {k: np.asarray(v[rig.name[0]]) for k, v in poses.items() if v["hand"] == rig.name[1]}
            samples = {name: skin(rig, shape) for name, shape in table.items()}
            for start, end in pairs:
                if start in table:
                    for i, xyz in enumerate(test.blend(table[start], table[end], 9), 1):
                        samples[f"{start}/{end} {i}/10"] = xyz
            for name, points in samples.items():
                if not np.all(np.isfinite(points)):
                    raise ValueError(f"Nonfinite position in {rig.name} {name}")
                hits = test.intersections(points)
                if hits:
                    problems.append((rig.name, name, hits))
            if side > 0:
                p = samples["Phone"]
                thumb = p[(rig.idx >= 2) & (rig.idx <= 4) & (p[:, 0] < -.425)]
                if not len(thumb) or thumb[:, 1].max() > -2.82:
                    problems.append((rig.name, "thumb occludes keypad"))
                if np.min(case_distance(p)) < -.005:
                    problems.append((rig.name, "phone intersects hand"))
            else:
                tip = samples["Press"][rig.idx == 7]
                if norm(tip[tip[:, 0].argmax()]) > .005:
                    problems.append((rig.name, "index pad off target"))
            print(rig.name, len(table), "poses,", len(samples) - len(table), "intermediate poses")
            total += len(samples)
    print("Checked", total, "hand poses")
    if problems:
        raise ValueError(f"Glove contact failures {problems}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SAVED)
    check(parser.parse_args().input)
