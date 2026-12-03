"""Construct Lciay's separate skin, uniform and facial pieces on her original Studio charts.

All distances are in bind-space mm. UVs and the fitted silhouette are inherited
from the original shell; the belly inset and the garment returns are actual faces.
"""

import numpy as np
from scipy.spatial import Delaunay, cKDTree

from lciay_surface import Part, unit


NAVEL_SIZE = 1.95
NAVEL_HEIGHT = 1147.0
NAVEL_HALF_WIDTH = 20 * NAVEL_SIZE
NAVEL_LOWER_REACH = 25 * NAVEL_SIZE
NAVEL_UPPER_REACH = 24.0


def _partition(part, signed, positive, negative):
    """Clip an indexed surface, sharing each edge intersection on both pieces."""
    records = np.column_stack((part.xyz, part.normals, part.uv, part.weights))
    new_rows, cuts = [], {}
    groups = [[], []]

    def edge_index(a, b):
        key = tuple(sorted((a, b)))
        if key not in cuts:
            t = signed[a] / (signed[a] - signed[b])
            cuts[key] = len(records) + len(new_rows)
            new_rows.append(records[a] * (1 - t) + records[b] * t)
        return cuts[key]

    for tri in part.faces:
        values = signed[tri]
        if values.min() >= 0 or values.max() <= 0:
            groups[int(values.min() < 0)].append(tri)
            continue
        for group, sign in enumerate([1, -1]):
            polygon = []
            for a, b in zip(tri, np.roll(tri, -1)):
                if signed[a] * sign >= 0:
                    polygon.append(a)
                if signed[a] * signed[b] < 0:
                    polygon.append(edge_index(a, b))
            groups[group].extend(
                [polygon[0], polygon[i], polygon[i + 1]]
                for i in range(1, len(polygon) - 1)
            )
    data = np.vstack([records, *new_rows]) if new_rows else records
    result = []
    for name, tris in zip([positive, negative], groups):
        if not tris:
            result.append(None)
            continue
        ids, inverse = np.unique(tris, return_inverse=True)
        v = data[ids]
        result.append(
            Part(
                name,
                part.mat,
                v[:, :3].copy(),
                inverse.reshape(-1, 3),
                v[:, 6:8].copy(),
                v[:, 8:].copy(),
                unit(v[:, 3:6]),
            )
        )
    return result


def _sculpt_edges(part, center, radius, spacing):
    """Split original cage edges inside a sculpt so the two incident faces bend together."""
    xy = part.xyz[:, :2]
    edges = part.faces[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    ends = xy[edges]
    low, high = center - radius, center + radius
    ends = ends[((ends.min(1) < high) & (ends.max(1) > low)).all(1)]
    q = []
    for a, b in ends:
        # Canonical direction across duplicated and mirrored triangle seams.
        a, b = sorted([a, b], key=tuple)
        count = max(1, int(np.ceil(np.linalg.norm(b - a) / spacing)))
        samples = np.linspace(a, b, count + 1)[1:-1]
        q.extend(samples[(np.abs(samples - center) < radius).all(1)])
    return np.unique(np.round(q, 8), axis=0) if q else np.empty((0, 2))


def _refine(part, xy, sample_xy):
    """Insert authored points into the existing triangles, preserving UV seams and rigging."""
    records = np.column_stack((part.xyz, part.normals, part.uv, part.weights))
    more, faces = [], []
    for f in part.faces:
        xy_tri = xy[f]
        lo, hi = xy_tri.min(0) - 1e-7, xy_tri.max(0) + 1e-7
        q = sample_xy[((sample_xy >= lo) & (sample_xy <= hi)).all(1)]
        basis = (xy_tri[1:] - xy_tri[0]).T
        if not len(q) or abs(np.linalg.det(basis)) < 1e-8:
            faces.append(f)
            continue
        coordinates = (q - xy_tri[0]) @ np.linalg.inv(basis).T
        bary = np.c_[1 - coordinates.sum(1), coordinates]
        bary = bary[(bary.min(1) > -1e-8) & (bary.max(1) < 1 - 1e-7)]
        if not len(bary):
            faces.append(f)
            continue
        bary[np.abs(bary) < 1e-8] = 0
        bary = np.unique(np.round(bary, 10), axis=0)
        bary /= bary.sum(1)[:, None]
        indices = np.r_[f, np.arange(len(bary)) + len(more) + len(records)]
        more.extend(bary @ records[f])
        local = np.vstack((np.eye(3), bary))[:, 1:]
        tris = Delaunay(local).simplices
        # Delaunay in barycentric coordinates has the source triangle's winding.
        faces.extend(indices[tris])
    data = np.vstack([records, *more]) if more else records
    return Part(
        part.name,
        part.mat,
        data[:, :3].copy(),
        np.array(faces),
        data[:, 6:8].copy(),
        data[:, 8:].copy(),
        unit(data[:, 3:6]),
    )


def _navel_depth(x, y):
    # A softly hooded vertical inset, gently tapering at the lower end. The
    # upper lip and lower floor have different depths, including in plain clay.
    dy = y - NAVEL_HEIGHT
    h = dy / (1.60 * NAVEL_SIZE)
    u = x / NAVEL_SIZE - 0.10 * h
    width = 4.7 + 0.8 * np.tanh(h / 5)
    pit = np.exp(-((u / width) ** 2 + (h / 7.4) ** 2))
    hood = np.exp(-((u / 5.9) ** 2 + ((h - 5.7) / 2.6) ** 2))
    floor = np.exp(-(((u + 0.45) / 2.5) ** 2 + ((h + 2.1) / 3.4) ** 2))
    # Blend back to the original surface before reaching the undershirt hem.
    fade = np.clip(np.minimum.reduce([
        (NAVEL_UPPER_REACH - dy) / 6,
        (NAVEL_LOWER_REACH + dy) / 9,
        (NAVEL_HALF_WIDTH - abs(x)) / 6,
    ]), 0, 1)
    return (-6.1 * pit + 1.8 * hood + 1.05 * floor) * fade**2 * (3 - 2 * fade)


def belly(part, level):
    if level == 0:
        return part
    # On the abdomen the front and back share XY coordinates. Refine only the
    # front surface. Each chart retains its own UVs at the mirrored centreline.
    front, back = _partition(part, part.xyz[:, 2] - 65, part.name, part.name)
    step = [0, 2.8, 1.6, 0.9][level]
    width, height = np.array([13, 17]) * NAVEL_SIZE
    u, v = np.meshgrid(
        np.arange(-width, width + .01, step),
        np.arange(-height, height + .01, step),
    )
    inside = (u / width) ** 2 + (v / height) ** 2 < 1
    q = np.c_[u[inside], v[inside] + NAVEL_HEIGHT]
    # A guard ring with neutral normal surrounds the sculpt. Without it Delaunay
    # can fan a changed lip normal across a long triangle into the flat abdomen.
    theta = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    guards = [
        np.c_[r * np.cos(theta), NAVEL_HEIGHT + 1.3 * r * np.sin(theta)]
        for r in np.array([14, 17, 21, 26]) * NAVEL_SIZE
    ]
    q = np.vstack(
        [
            q,
            *guards,
            _sculpt_edges(
                front, np.array([0, NAVEL_HEIGHT]), np.array([27, 34]) * NAVEL_SIZE, step
            ),
        ]
    )
    front = _refine(front, front.xyz[:, :2], q)
    x, y = front.xyz[:, :2].T
    dy = y - NAVEL_HEIGHT
    local = (
        (abs(x) < NAVEL_HALF_WIDTH)
        & (dy > -NAVEL_LOWER_REACH)
        & (dy < NAVEL_UPPER_REACH)
    )
    x, y = x[local], y[local]
    n = front.normals[local].copy()
    front.xyz[local, 2] += _navel_depth(x, y)
    for axis, (dx, dy) in enumerate(((0.10, 0), (0, 0.10))):
        grad = (_navel_depth(x + dx, y + dy) - _navel_depth(x - dx, y - dy)) / 0.20
        n[:, axis] -= n[:, 2] * grad
    front.normals[local] = unit(n)
    return join([front, back], part.name)


def join(parts, name):
    parts = [p for p in parts if p is not None and len(p.faces)]
    offsets = np.cumsum([0] + [len(p.xyz) for p in parts[:-1]])
    return Part(
        name,
        parts[0].mat,
        np.concatenate([p.xyz for p in parts]),
        np.concatenate([p.faces + o for p, o in zip(parts, offsets)]),
        np.concatenate([p.uv for p in parts]),
        np.concatenate([p.weights for p in parts]),
        np.concatenate([p.normals for p in parts]),
    )


def separate_waist(part, level):
    from lciay_abdomen import fit_waist

    fit_waist(part, _open_edges(part))
    u, v = (part.uv * 512).T
    # Edge of the blue/white top on Lciay's mirrored original waist chart.
    edge = np.interp(
        u,
        [0, 32, 53, 70, 84, 98, 108, 116, 126, 135, 146],
        [196.5, 196.5, 196.2, 194.8, 192.8, 189.6, 186.5, 182.8, 178.2, 175.2, 173],
    )
    abdomen, striped = _partition(part, v - edge, "Abdomen", "Striped undershirt")
    return belly(abdomen, level), striped


def _open_edges(p):
    _, welded = np.unique(np.round(p.xyz, 3), axis=0, return_inverse=True)
    edges = p.faces[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    keys = np.sort(welded[edges], axis=1)
    _, first, counts = np.unique(keys, axis=0, return_index=True, return_counts=True)
    return edges[first[counts == 1]]


def garment_return(p, kind, level):
    """Fold actual free hems towards the skin and back into the garment."""
    if level == 0:
        return []
    edges = _open_edges(p)
    mid = p.xyz[edges].mean(1)
    x, y, z = mid.T
    if kind == "Striped undershirt":
        select = y < 1210
    elif kind == "jacket":
        select = (y < 1262) | ((abs(x) < 62) & (z > 85))
    elif kind == "sleeves":
        select = (abs(x) > 325) & (y < 1100)
    elif kind == "collar":
        select = y > 1440
    else:
        select = (y > 1060) | (y < 1008)
    edges = edges[select]
    if not len(edges):
        return []
    ids, e = np.unique(edges, return_inverse=True)
    e = e.reshape(-1, 2)
    xyz, n, uv, w = p.xyz[ids], p.normals[ids], p.uv[ids], p.weights[ids]
    depth = {
        "Striped undershirt": 1.6,
        "jacket": 2.6,
        "sleeves": 2.0,
        "shorts": 2.2,
        "collar": 1.7,
    }[kind]
    axis = np.repeat([[0.0, 1.0, 0.0]], len(ids), axis=0)
    if kind == "shorts":
        axis[xyz[:, 1] > 1060, 1] = -1
    if kind == "collar":
        axis[:, 1] = -1
    axis = unit(axis - n * (axis * n).sum(1)[:, None])
    positions = np.concatenate(
        [
            xyz,
            xyz - 0.6 * depth * n - 0.28 * axis,
            xyz - depth * n + 0.45 * axis,
            xyz - (depth + 0.5) * n + 2.1 * axis,
        ]
    )
    norm = np.concatenate([n, unit(0.30 * n - axis), unit(-n - 0.62 * axis), -n])
    size = len(ids)
    faces = []
    for j in range(3):
        a, b = (e + size * j).T
        faces.extend(np.r_[np.c_[b, a, a + size], np.c_[b, a + size, b + size]])
    return [
        Part(
            kind + " folded facing",
            "atlas",
            positions,
            np.array(faces),
            np.tile(uv, (4, 1)),
            np.tile(w, (4, 1)),
            norm,
        )
    ]


def inner_body(part, name):
    # The old character contains only the outside of the garment. Continue its
    # bone weights under the edge, then recess the covered fitting surface.
    # Sample a clean, warm small area of Lciay's own flank away from the navel.
    x, y, z = part.xyz.T
    uv = np.c_[55 + 4 * np.sin(x / 73) + 2 * np.sin(z / 43), 215 + 4 * np.sin(y / 67)]
    return Part(
        "Covered skin - " + name,
        "atlas",
        part.xyz.copy(),
        part.faces.copy(),
        uv / 512,
        part.weights.copy(),
        part.normals.copy(),
    )


def finish_underbody(pieces):
    # Recess the fitting skin continuously underneath the entire outfit. Across
    # neighbouring clothes the same point receives one averaged displacement.
    # At an opening the real exposed skin provides the boundary condition.
    covered = [p for p in pieces if p.name.startswith("Covered skin")]
    exposed = [p for p in pieces if not p.name.startswith("Covered skin")]
    if not covered:
        return
    borders = []
    for p in exposed:
        e = _open_edges(p)
        for a, b in p.xyz[e]:
            n = max(2, int(np.linalg.norm(b - a) / 2.5) + 1)
            borders.append(np.linspace(a, b, n))
    tree = cKDTree(np.vstack(borders))
    vertices = np.concatenate([p.xyz for p in covered])
    _, unique, ids = np.unique(
        np.round(vertices, 4), axis=0, return_index=True, return_inverse=True
    )
    normals = np.zeros((len(unique), 3))
    np.add.at(normals, ids, np.concatenate([p.normals for p in covered]))
    normals = unit(normals)
    v = vertices[unique]
    d = tree.query(v)[0]
    t = np.clip(d / 16, 0, 1)
    depth = t * t * (3 - 2 * t) * (5.8 + 5.5 * np.clip((abs(v[:, 0]) - 112) / 75, 0, 1))
    moved = (v - normals * depth[:, None])[ids]
    start = 0
    for p in covered:
        p.xyz = moved[start : start + len(p.xyz)].copy()
        start += len(p.xyz)


def separate_chest(p):
    # The centre panel running from the shirt around the waist to the original
    # neckline spans two more charts. Its side edges follow the white plackets.
    x, y, z = p.xyz.T
    half = np.interp(
        y, [1226, 1251, 1275, 1300, 1330, 1356], [38, 36, 33.3, 32, 29, 25]
    )
    signed = np.minimum.reduce([half - abs(x + 0.14), 1356.3 - y, z - 119])
    upper, coat = _partition(p, signed, "Striped undershirt chest", p.name)
    return upper, coat


def fit_shorts(part):
    """Carry each leg opening with its original thigh and keep the belt on the pelvis."""
    edges = _open_edges(part)
    points = part.xyz
    heights = points[edges, 1].mean(1)
    rim = edges[heights < 1012]
    waist = edges[heights > 1060]

    def closest(edge):
        start = points[edge[:, 0]]
        delta = points[edge[:, 1]] - start
        rel = points[:, None] - start
        u = np.clip(np.einsum("nej,ej->ne", rel, delta) /
                    np.maximum(1e-9, np.einsum("ej,ej->e", delta, delta)), 0, 1)
        dist = np.linalg.norm(rel - u[:, :, None] * delta, axis=2)
        index = dist.argmin(1)
        rows = np.arange(len(points))
        return edge[index], u[rows,index,None], dist[rows,index]

    edge, u, lower = closest(rim)
    _, _, upper = closest(waist)
    follow = (1-u)*part.weights[edge[:,0]] + u*part.weights[edge[:,1]]
    t = lower / np.maximum(lower+upper, 1e-7)
    blend = t*t*(3-2*t)
    part.weights *= blend[:,None]
    part.weights += (1-blend[:,None])*follow


def ease_shorts_cuff(part):
    x, y, z = part.xyz.T
    # Cloth sits outside the bare thigh at the seam and becomes an overlapping
    # facing below it. Fade this allowance into the unchanged waist and seat.
    axis = np.c_[np.sign(x) * 90, np.zeros(len(x)), np.full(len(x), 12)]
    radial = part.xyz - axis
    radial[:, 1] = 0
    rim = 941 + 0.361 * abs(x)
    allowance = 2.5 * np.exp(-(((y - rim) / 19) ** 2))
    part.xyz += unit(radial) * allowance[:, None]


def shorts_edge(p):
    edges = _open_edges(p)
    edges = edges[p.xyz[edges, 1].mean(1) < 1012]
    ids, e = np.unique(edges, return_inverse=True)
    e = e.reshape(-1, 2)
    x = p.xyz[ids]
    weights = p.weights[ids]
    # Keep both free cuffs over the top of the thigh, including seen from the side.
    axis = np.column_stack(
        (np.sign(x[:, 0]) * 90, np.zeros(len(x)), np.full(len(x), 12))
    )
    radial = x - axis
    radial[:, 1] = 0
    radial = unit(radial)
    pos = np.concatenate(
        [
            x,
            x + 0.70 * radial - [0, 1.26, 0],
            x + 0.96 * radial - [0, 2.00, 0],
            x + 0.25 * radial - [0, 1.00, 0],
        ]
    )
    n = np.concatenate([p.normals[ids], radial, unit(radial - [0, 0.8, 0]), -radial])
    faces = []
    count = len(ids)
    for j in range(3):
        a, b = (e + count * j).T
        faces.extend(np.r_[np.c_[b, a, a + count], np.c_[b, a + count, b + count]])
    return Part(
        "Turned shorts cuffs",
        "atlas",
        pos,
        np.asarray(faces),
        np.tile(p.uv[ids], (4, 1)),
        np.tile(weights, (4, 1)),
        n,
    )


def facial_parts(face, s, level):
    # Use the original mouth corner, parting line and vermilion: partition the
    # face itself so the lips share their perimeter with the surrounding skin.
    if level:
        step = [0, 2.3, 1.35, 0.80][level]
        xs, ys = np.meshgrid(np.arange(-21, 21.01, step), np.arange(1547, 1563.1, step))
        face = _refine(face, face.xyz[:, :2], np.column_stack((xs.ravel(), ys.ravel())))
    x, y, z = face.xyz.T
    a = np.abs(x)
    parting = 1555.05 - 0.0009 * a * a
    taper = np.clip(1 - (a / 20.6) ** 2, 0, 1) ** 0.70
    upper = parting + (3.4 + 1.25 * np.exp(-(((a - 5.4) / 3.2) ** 2))) * taper
    lower = parting - 4.85 * taper
    d = np.minimum.reduce([upper - y, y - lower, 20.6 - a, z - 125])
    lips, skin = _partition(face, d, "Lips", "Face skin")
    if lips is None:
        return [skin]
    x, y, z = lips.xyz.T
    a = np.abs(x)
    center = 1555.05 - 0.0009 * a * a
    upperlip, lowerlip = _partition(lips, y - center, "Upper lip", "Lower lip")
    # A small rolled surface following the original mouth silhouette; its rim
    # and the centre split remain exactly shared in rest and animation.
    for piece, is_upper in [(upperlip, True), (lowerlip, False)]:
        if piece is None:
            continue

        def rise(x, y):
            a = np.abs(x)
            line = 1555.05 - 0.0009 * a * a
            t = np.clip(1 - (a / 20.6) ** 2, 0, 1) ** 0.70
            extent = (
                3.4 + 1.25 * np.exp(-(((a - 5.4) / 3.2) ** 2)) if is_upper else 4.85
            ) * t
            phase = np.clip(
                (y - line) * (1 if is_upper else -1) / np.maximum(extent, 0.001), 0, 1
            )
            return (0.63 if is_upper else 0.78) * t * np.sin(np.pi * phase) ** 2

        x, y = piece.xyz[:, :2].T
        n = piece.normals.copy()
        for axis, (dx, dy) in enumerate(((0.05, 0), (0, 0.05))):
            n[:, axis] -= n[:, 2] * (rise(x + dx, y + dy) - rise(x - dx, y - dy)) / 0.10
        piece.normals = unit(n)
        piece.xyz[:, 2] += rise(x, y)
    return [p for p in [skin, upperlip, lowerlip] if p is not None]


def brows(s, level):
    """Tapered brow hairs seated on the painted eyebrow of each original UV half."""
    if not level:
        return []
    from lciay_details import curve

    pieces = []
    for side in [-1, 1]:
        segments = [0, 12, 28, 58][level]
        # UV landmarks digitised along the real brow, from its medial head to tail.
        line = curve(
            [
                (43.8, 355.0),
                (54, 357),
                (66, 360.3),
                (78, 365.1),
                (89, 371.8),
                (98.5, 382.6),
            ],
            segments + 2,
        )
        vertices = []
        normals = []
        coords = []
        weights = []
        tris = []
        for i in range(segments):
            t = (i + 0.5) / segments
            root = line[i].copy()
            wave = 0.8 * np.sin(i * 2.4)
            root[1] += 0.6 + wave
            tangent = unit(line[i + 1] - line[i])
            cross = np.array([-tangent[1], tangent[0]])
            tip = root + tangent * (1.8 + 2.5 * t) - cross * (2.9 - 1.4 * t)
            axis = unit(tip - root)
            across = np.array([-axis[1], axis[0]])
            width = 0.24 + 0.18 * (1 - t)
            q = np.array(
                [
                    root - width * across,
                    root + width * across,
                    (root + tip) * 0.5 + 0.6 * width * across,
                    (root + tip) * 0.5 - 0.6 * width * across,
                    tip,
                ]
            )
            pos, n, uv, w = s.query("face", q, side=side)
            pos += n * np.array([0.09, 0.09, 0.30, 0.30, 0.10])[:, None]
            idx = len(vertices)
            f = np.array([[0, 1, 2], [0, 2, 3], [3, 2, 4]]) + idx
            if np.dot(np.cross(pos[1] - pos[0], pos[2] - pos[0]), n[0]) < 0:
                f = f[:, ::-1]
            vertices.extend(pos)
            normals.extend(n)
            coords.extend(uv / 512)
            weights.extend(w)
            tris.extend(f)
        color = np.tile([0.16, 0.080, 0.041], (len(vertices), 1))
        pieces.append(
            Part(
                "Brow " + ("left" if side == 1 else "right"),
                "trim",
                np.array(vertices),
                np.array(tris),
                np.array(coords),
                np.array(weights),
                np.array(normals),
                color,
            )
        )
    return pieces
