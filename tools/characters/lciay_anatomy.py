"""Section the original Studio legs for smooth bending without moving their silhouette."""

import numpy as np


def split_sections(surface, level, divisions, cage):
    """Place close-spaced sections through both original knee charts.

    Compute cuts in original barycentric coordinates, preserving every animated
    UV seam and the original loops where the skin meets the pump and shorts.
    """
    from lciay_surface import Part

    levels = [
        [424, 579, 644, 768],
        [280, 378, 453, 522, 552, 576, 599, 624, 653, 718, 795, 861],
        [
            226,
            277,
            330,
            379,
            420,
            460,
            507,
            540,
            554,
            568,
            581,
            594,
            608,
            627,
            652,
            685,
            725,
            767,
            813,
            858,
            901,
        ],
        list(range(212, 531, 16))
        + list(range(535, 651, 8))
        + list(range(655, 919, 13)),
    ][level]
    if level >= 2:
        levels = sorted(set(levels) | set(range(498, 674, 7 if level == 2 else 5)))
    # The shorts and thigh share the same deformation at all distances. Keep
    # the same sampling at the upper leg; refine only its interface edges on
    # the coarse neighbour so the lower calf still uses the tier's own budget.
    from scipy.spatial import Delaunay
    from functools import lru_cache

    levels = sorted(set(h for h in levels if h < 735) | set(range(746, 919, 13)))
    face_ids = np.flatnonzero(surface.tags["legs"])
    ids = surface.f[face_ids]
    high = surface.x[ids, 1].max(1) > 740
    _, weld = np.unique(np.round(surface.x, 3), axis=0, return_inverse=True)
    facets = weld[ids]
    edges = ((0, 1), (1, 2), (2, 0))
    dense = {tuple(sorted((v[a], v[b]))) for v in facets[high] for a, b in edges}

    @lru_cache(None)
    def grid_cells(resolution, fine):
        grid = {
            (i, j): np.array([1 - (i + j) / resolution, i / resolution, j / resolution])
            for i in range(resolution + 1)
            for j in range(resolution + 1 - i)
        }
        if any(fine) and resolution < 4:
            coords = list(grid.values())
            for (a, b), upgrade in zip(edges, fine):
                if upgrade:
                    for t in (0.25, 0.50, 0.75):
                        q = np.zeros(3)
                        q[a] = 1 - t
                        q[b] = t
                        coords.append(q)
            uv = np.unique(coords, axis=0)
            return uv[Delaunay(uv[:, 1:]).simplices]
        cells = []
        for i in range(resolution):
            for j in range(resolution - i):
                cells.append([grid[i, j], grid[i + 1, j], grid[i, j + 1]])
                if i + j + 1 < resolution:
                    cells.append([grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]])
        return cells

    parents, coordinates, triangles = [], [], []
    for fi, rich, v in zip(face_ids, high, facets):
        heights = surface.x[surface.f[fi], 1]
        fine = tuple(tuple(sorted((v[a], v[b]))) in dense for a, b in edges)
        for cell in grid_cells(4 if rich else divisions, fine):
            coords = np.array(cell)
            y = coords @ heights
            polys = [coords]
            for h in levels:
                if h <= min(y) + 0.0001 or h >= max(y) - 0.0001:
                    continue
                top = polys.pop()
                above, below = [], []
                for a, b in zip(top, np.roll(top, -1, axis=0)):
                    ha, hb = a @ heights - h, b @ heights - h
                    if ha <= 1e-7:
                        below.append(a)
                    if ha >= -1e-7:
                        above.append(a)
                    if ha * hb < 0 and min(abs(ha), abs(hb)) > 1e-7:
                        edge = a + (b - a) * (ha / (ha - hb))
                        above.append(edge)
                        below.append(edge)
                polys.extend((below, above))
            for poly in polys:
                offset = len(coordinates)
                coordinates.extend(poly)
                parents.extend([fi] * len(poly))
                triangles.extend(
                    (offset, offset + i, offset + i + 1)
                    for i in range(1, len(poly) - 1)
                )
    parents, coordinates = np.asarray(parents), np.asarray(coordinates)
    pos, n, uv, w = surface.eval(parents, coordinates)
    cage.apply(surface, parents, coordinates, pos, w)
    _, pick, inv = np.unique(
        np.round(np.c_[pos, n, uv], 5), axis=0, return_index=True, return_inverse=True
    )
    return Part(
        "Sculpted leg sections",
        "atlas",
        pos[pick],
        inv[np.asarray(triangles)],
        uv[pick] / 512,
        w[pick],
        n[pick],
    )
