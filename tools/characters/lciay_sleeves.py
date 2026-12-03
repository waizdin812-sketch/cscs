"""Cut continuous sleeve sections normal to the original elbow's hinge axis."""

import numpy as np
from lciay_surface import unit


def cut_rings(part, level, hinges):
    x, n, uv, weights = part.xyz, part.normals, part.uv, part.weights
    # Keep all UV and normal splits at matching positions on both sleeve charts.
    elbows = {h.side: h for h in hinges if h.title == "Elbow"}
    distance = np.empty(len(x))
    for side, mask in [("L", x[:, 0] > 0), ("R", x[:, 0] < 0)]:
        elbow = elbows[side]
        distance[mask] = (x[mask] - elbow.pivot) @ elbow.axis
    data = np.c_[x, n, uv, weights, distance]
    faces = part.faces
    steps = [5, 9, 15, 23][level]
    for plane in np.linspace(-105, 105, steps):
        offsets = data[:, -1] - plane
        values = offsets[faces]
        split = (values.min(1) < -1.0e-5) & (values.max(1) > 1.0e-5)
        if not split.any():
            continue
        additions, replacements, cache = [], [], {}

        def intersect(a, b):
            if abs(offsets[a]) < 1.0e-5:
                return a
            if abs(offsets[b]) < 1.0e-5:
                return b
            key = tuple(sorted((a, b)))
            if key not in cache:
                t = offsets[a] / (offsets[a] - offsets[b])
                cache[key] = len(data) + len(additions)
                additions.append((1 - t) * data[a] + t * data[b])
            return cache[key]

        for face in faces[split]:
            for sign in [1, -1]:
                poly = []
                for a, b in zip(face, np.roll(face, -1)):
                    if offsets[a] * sign >= -1.0e-5:
                        poly.append(a)
                    if offsets[a] * offsets[b] < 0:
                        poly.append(intersect(a, b))
                poly = list(dict.fromkeys(poly))
                replacements.extend(
                    (poly[0], poly[j], poly[j + 1]) for j in range(1, len(poly) - 1)
                )
        if additions:
            data = np.vstack([data, additions])
        faces = np.vstack([faces[~split], replacements])
    part.xyz = data[:, :3]
    part.normals = unit(data[:, 3:6])
    part.uv = data[:, 6:8]
    part.weights = data[:, 8:-1]
    part.faces = faces
