"""Bake the editable character's sculpted surface normals into her Studio UV islands."""

import cv2
import numpy as np
from lciay_surface import unit


def sculpt_normal_bake(surface, size):
    # Sample the same smooth triangular patches and relief as the editable master.
    # For each chart, compare its welded high-poly normal with the interpolated
    # game normal in the tangent frame used by that chart. Shared left/right UVs
    # deliberately receive the same symmetrical anatomical relief.
    size = min(768, size)
    total = np.zeros((size, size, 2), np.float32)
    weights = np.zeros((size, size), np.float32)
    for name, div, strength in [
        ("legs", 4, 0.46),
        ("face", 5, 0.24),
        ("sleeves", 4, 0.27),
        ("jacket", 4, 0.20),
        ("shorts", 4, 0.26),
    ]:
        part = surface.retopology(name, div)
        f = part.faces
        xyz = part.xyz
        coord = part.uv
        tri = xyz[f]
        ab, ac = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        cross = np.cross(ab, ac)
        _, weld = np.unique(np.round(xyz, 3), axis=0, return_inverse=True)
        accumulated = np.zeros((weld.max() + 1, 3))
        for i in range(3):
            np.add.at(accumulated, weld[f[:, i]], cross)
        normal = unit(accumulated)[weld]
        normals = unit(normal[f].sum(1))
        baseline = unit(part.normals[f].sum(1))
        uv = coord[f]
        d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        tangent = unit(
            (ab * d2[:, 1, None] - ac * d1[:, 1, None]) * np.sign(det[:, None])
        )
        tangent = unit(tangent - baseline * (baseline * tangent).sum(1)[:, None])
        # The authored V coordinate grows down the Studio atlas.
        other = unit(np.cross(baseline, tangent)) * np.sign(det[:, None])
        delta = np.stack([(normals * tangent).sum(1), (normals * other).sum(1)], axis=1)
        delta = np.clip(delta, -0.5, 0.5) * strength
        polys = np.round(uv * size * 16).astype("int32")
        # The master includes symmetry seams and overlapping garment islands.
        # Accumulate rather than allowing their order to decide a seam value.
        layer = np.zeros_like(total)
        mask = np.zeros_like(weights)
        for i in np.flatnonzero(
            (abs(det) > 1.0e-10) & ((normals * baseline).sum(1) > 0.42)
        ):
            cv2.fillConvexPoly(layer, polys[i], tuple(map(float, delta[i])), shift=4)
            cv2.fillConvexPoly(mask, polys[i], 1.0, shift=4)
        total += layer
        weights += mask
    denominator = cv2.GaussianBlur(weights, (0, 0), 0.70)
    total = cv2.GaussianBlur(total, (0, 0), 0.70)
    return total / np.maximum(denominator, 0.25)[:, :, None]
