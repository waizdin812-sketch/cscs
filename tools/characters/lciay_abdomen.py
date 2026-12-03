"""Interpolate the original abdominal wall between the belt and lower rib cage."""

import numpy as np
from lciay_surface import mesh_normals, unit


def fit_waist(part, open_edges):
    # The Studio waist is a single tube. Its two rings are also the independent
    # shorts and jacket boundaries, so their exact position and binding are fixed.
    points = part.xyz
    lower = points[open_edges, 1].mean(1) < 1160.0

    def ring_binding(edges):
        a = points[edges[:, 0]]
        d = points[edges[:, 1]] - a
        rel = points[:, None] - a
        t = np.clip(
            np.einsum("nij,ij->ni", rel, d) / np.maximum((d * d).sum(1), 1.0e-12),
            0.0,
            1.0,
        )
        distance = np.linalg.norm(rel - d * t[:, :, None], axis=2)
        index = distance.argmin(1)
        rows = np.arange(len(points))
        f = t[rows, index, None]
        a, b = edges[index].T
        return distance[rows, index], (1 - f) * part.weights[a] + f * part.weights[b]

    belt_distance, belt = ring_binding(open_edges[lower])
    rib_distance, ribs = ring_binding(open_edges[~lower])
    t = belt_distance / np.maximum(belt_distance + rib_distance, 1.0e-9)
    # The former central ring was rigidly attached to Spine, creating a kink
    # when the pelvis and the upper spine moved apart on the reload. Share this
    # motion through the full fabric-and-skin chart before separating its hem.
    low = (1 - t) ** 4
    high = t**1.1
    middle = 1 - low - high
    weights = belt * low[:, None] + ribs * high[:, None]
    weights[:, 2] += 0.68 * middle  # Bip01 Spine
    weights[:, 3] += 0.32 * middle  # Bip01 Spine1
    front = np.clip((part.normals[:, 2] + 0.1) / 0.85, 0, 1)
    # A shallow inward slope below the ribs preserves the lateral waist and
    # blends to zero at both seams, including their original tangent directions.
    inset = 8.5 * np.sin(np.pi * t) ** 2 * front
    original_normals = mesh_normals(points, part.faces.copy(), part.normals)
    points[:, 2] -= inset
    fitted_normals = mesh_normals(points, part.faces.copy(), part.normals)
    # Keep the original Studio smoothing while following the sculpted tangent.
    # On either sewn edge the adjacent garment keeps its own original normal.
    normal_blend = np.minimum(1.0, np.minimum(belt_distance, rib_distance) / 9.0)
    part.normals[:] = unit(
        part.normals + (fitted_normals - original_normals) * normal_blend[:, None]
    )
    part.weights[:] = weights
