"""Anatomical surfaces, tailored seams and metalwork attached to actual atlas landmarks."""

import numpy as np
from scipy.interpolate import PchipInterpolator
from lciay_surface import Part, grid_faces, mesh_normals, unit

LEVELS = {"master": 3, "near": 2, "mid": 1, "far": 0}


def curve(points, count):
    p = np.array(points, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return PchipInterpolator(t, p)(np.linspace(0, t[-1], count))


def skin(n, bone, s):
    weights = np.zeros((n, s.nj))
    weights[:, bone] = 1
    return weights


def solid(name, mat, p, ref, w, cols, wrap=False, uv=None, color=None):
    p = np.asarray(p).reshape(-1, 3)
    f = grid_faces(len(p) // cols, cols, wrap)
    n = mesh_normals(p, f, np.asarray(ref).reshape(-1, 3))
    if uv is None:
        uv = np.zeros((len(p), 2))
    if color is not None:
        color = np.broadcast_to(color, (len(p), 3)).copy()
    return Part(name, mat, p, f, uv, w, n, color)


def tube(name, line, normal, weights, radius, color, mat="trim", sides=6, flatten=1.0):
    tangent = unit(np.gradient(line, axis=0))
    across = unit(np.cross(tangent, normal))
    outward = unit(np.cross(across, tangent))
    angle = 2 * np.pi * np.arange(sides) / sides
    direction = (
        np.cos(angle)[None, :, None] * across[:, None]
        + np.sin(angle)[None, :, None] * outward[:, None] * flatten
    )
    radius = np.broadcast_to(radius, len(line))
    p = line[:, None] + direction * radius[:, None, None]
    return solid(
        name, mat, p, direction, weights.repeat(sides, axis=0), sides, True, color=color
    )


def disc(name, p, normal, w, radius, mat, color, sides):
    n = unit(normal)
    tangent = unit(np.cross(n, [0, 1, 0.1]))
    bitangent = unit(np.cross(n, tangent))
    a = 2 * np.pi * np.arange(sides) / sides
    rim = np.cos(a)[:, None] * tangent + np.sin(a)[:, None] * bitangent
    rings = np.array(
        [
            p + rim * (r * radius) + n * (h * radius)
            for r, h in [
                (1, 0),
                (1, 0.13),
                (0.92, 0.26),
                (0.73, 0.27),
                (0.68, 0.19),
                (0.32, 0.25),
                (0.0005, 0.30),
            ]
        ]
    )
    if radius < 3.2 or sides <= 18:
        rings = rings[[0, 2, 4, 6]]
    return solid(
        name,
        mat,
        rings,
        np.broadcast_to(n, rings.shape),
        np.tile(w, (rings.size // 3, 1)),
        sides,
        True,
        color=color,
    )


def eyes(s, level):
    parts = []
    count = [0, 13, 17, 36][level]
    for side in (-1, 1):
        for role, points, width, depth in [
            (
                "Upper lid",
                [
                    (51, 388),
                    (58, 382.2),
                    (65, 379.3),
                    (71, 379.6),
                    (79, 382.2),
                    (84, 386.8),
                    (89, 397.2),
                    (91, 402.4),
                ],
                -3.8,
                1.45,
            ),
            (
                "Lower lid",
                [
                    (51, 388),
                    (57, 390.4),
                    (64, 394.7),
                    (73, 398.8),
                    (82, 400.6),
                    (88, 401.7),
                    (91, 402.4),
                ],
                3.1,
                0.95,
            ),
        ]:
            line = curve(points, count)
            t = np.linspace(0, 1, count)
            taper = np.sin(np.pi * t) ** 0.62
            q = np.array([line + [0, width * k] for k in [-0.18, 0, 0.25, 0.64, 1.16]])
            p, n, uv, w = s.query("face", q.reshape(-1, 2), "uv", side)
            h = (
                np.array([0.04, 0.70, 1.00, 0.53, -0.24])[:, None]
                * taper[None, :]
                * depth
            ).ravel()
            p += n * h[:, None]
            lid = solid(f"{role} {side}", "atlas", p, n, w, count, uv=uv / 512)
            lid.normals = unit(0.46 * lid.normals + 0.54 * n)
            parts.append(lid)
            if role == "Upper lid":
                center, dirs, _, ws = s.query("face", line, "uv", side)
                parts.append(
                    tube(
                        f"Lash margin {side}",
                        center + dirs * (0.25 * taper[:, None]),
                        dirs,
                        ws,
                        0.06 + 0.31 * taper,
                        [0.058, 0.028, 0.026],
                        sides=5 if level == 3 else 4,
                    )
                )
                if level >= 2:
                    for u in np.linspace(0.63, 0.92, 4 if level == 2 else 7):
                        i = int(u * (len(t) - 1))
                        base = center[i] + dirs[i] * 0.4
                        end = base + [side * (0.8 + u), 1.7 * u, 0.7]
                        lash = curve(
                            [base, base * 0.6 + end * 0.4 + [0, 0.16, 0.12], end], 5
                        )
                        parts.append(
                            tube(
                                "Outer lash",
                                lash,
                                np.tile(dirs[i], (5, 1)),
                                np.tile(ws[i], (5, 1)),
                                np.linspace(0.20, 0.015, 5),
                                [0.043, 0.025, 0.022],
                                sides=4,
                            )
                        )
        # Model the tear duct at the existing corner without altering the eye aperture.
        p, n, _, w = s.query("face", [(51.8, 388.0)], side=side)
        parts.append(
            disc(
                "Lacrimal papilla",
                p[0] + n[0] * 0.15,
                n[0],
                w[0],
                0.70,
                "trim",
                [0.39, 0.16, 0.135],
                8,
            )
        )
    return parts


def ears(s, level):
    parts = []
    for side in [-1, 1]:
        count = [10, 17, 22, 44][level]
        rows = [6, 10, 12, 27][level]
        angle = np.arange(count) * 2 * np.pi / count
        rr = np.linspace(0.008, 1.19, rows)[:, None]
        u = rr * (
            np.cos(angle) * (9.7 + 2.7 * np.sin(angle)) - 0.95 * np.cos(2 * angle)
        )
        v = rr * np.sin(angle) * 20.0
        z = 94.2 + u - 0.23 * v
        y = 1584.8 + v
        yz = np.stack([y, z], axis=-1).reshape(-1, 2)
        # The root is projected into her actual cheek and temporal skin at every
        # polar sample. The fleshy lobe and upper rim grow directly from that root.
        p, n, uv, w = s.query("face", yz, "yz", side)
        edge = np.exp(-(((rr - 0.84) / 0.12) ** 2))
        concha = np.exp(-(((u - 1.5) / 3.4) ** 2) - ((v - 1.5) / 6.6) ** 2)
        tragus = np.exp(-(((u - 5.0) / 2.1) ** 2) - ((v + 0.8) / 4.3) ** 2)
        antihelix = np.exp(
            -(((u - (-2.5 + 0.014 * (v + 3) ** 2)) / 1.55) ** 2)
            - ((v + 1.6) / 10.0) ** 4
        )
        fork = np.exp(-(((u - (-3.7 - 0.26 * v)) / 1.55) ** 2) - ((v - 7.2) / 6.3) ** 4)
        lobe = np.exp(-(((u - 0.6) / 5.4) ** 2) - ((v + 15) / 5.2) ** 2)
        root = np.clip((1.14 - rr) / 0.17, 0, 1)
        protrude = (
            root
            * (
                3.0
                + 1.4 * (1 - u / 12)
                + 5.3 * edge
                - 2.4 * concha
                + 2.7 * tragus
                + 2.4 * antihelix
                + 1.9 * fork
                + 2.1 * lobe
            )
            - 0.75
        )
        p[:, 0] += side * protrude.ravel()
        warmth = (concha * 0.11 + np.exp(-(((rr - 0.66) / 0.09) ** 2)) * 0.05) * root
        colors = np.stack(
            [np.ones_like(warmth), 1 - warmth * 0.58, 1 - warmth * 0.67], axis=-1
        ).reshape(-1, 3)
        part = solid(
            "Auricle, tragus and antihelix " + str(side),
            "atlas",
            p,
            n,
            w,
            count,
            True,
            uv=uv / 512,
            color=colors,
        )
        mix = np.broadcast_to(np.clip((rr - 0.98) / 0.18, 0, 1), (rows, count)).reshape(
            -1, 1
        )
        part.normals = unit(part.normals * (1 - mix) + n * mix)
        parts.append(part)
    return parts


def hair(s, level):
    parts = []
    recipes = [
        (
            [
                [-38, 1664, 144],
                [-28, 1649, 160],
                [-12, 1636, 166],
                [9, 1625, 158],
                [16, 1622, 149],
            ],
            1.05,
        ),
        (
            [
                [-46, 1664, 140],
                [-39, 1649, 154],
                [-27, 1634, 162],
                [-12, 1621, 157],
                [-6, 1618, 152],
            ],
            0.9,
        ),
        (
            [
                [-49, 1652, 130],
                [-54, 1631, 139],
                [-55, 1601, 140],
                [-53, 1585, 140],
                [-47, 1572, 139],
            ],
            1.13,
        ),
        (
            [
                [46, 1650, 130],
                [53, 1630, 141],
                [55, 1607, 142],
                [55, 1587, 138],
                [48, 1571, 141],
            ],
            1.3,
        ),
        (
            [
                [57, 1633, 118],
                [61, 1613, 125],
                [65, 1590, 130],
                [61, 1569, 132],
                [53, 1556, 136],
            ],
            1.6,
        ),
        (
            [
                [-60, 1635, 111],
                [-63, 1607, 123],
                [-65, 1588, 126],
                [-60, 1563, 131],
                [-52, 1553, 135],
            ],
            1.4,
        ),
    ]
    for side in (-1, 1):
        recipes.extend(
            [
                (
                    [
                        [side * 62, 1625, 50],
                        [side * 71, 1602, 47],
                        [side * 76, 1580, 45],
                        [side * 87, 1559, 42],
                        [side * 96, 1552, 41],
                    ],
                    1.5,
                ),
                (
                    [
                        [side * 61, 1617, 21],
                        [side * 67, 1590, 13],
                        [side * 74, 1570, 6],
                        [side * 80, 1559, 0],
                    ],
                    1.35,
                ),
            ]
        )
    for i, (key, width) in enumerate(recipes):
        line = curve(key, [8, 9, 9, 22][level])
        t = np.linspace(0, 1, len(line))
        n = unit(line - [0, 1600, 60])
        weights = skin(len(line), 7, s)
        parts.append(
            tube(
                "Tapered hair lock %02d" % i,
                line,
                n,
                weights,
                0.015 + 0.50 * width * np.sin(np.pi * t) ** 0.8,
                [
                    0.14 + (i % 3) * 0.015,
                    0.092 + (i % 3) * 0.009,
                    0.048 + (i % 3) * 0.005,
                ],
                "trim",
                4 if level == 2 else 6,
                0.67,
            )
        )
    return parts


def chart_seam(s, names, label, control, side, count, radius, color):
    line = curve(control, count)
    p, n, uv, w = s.query(names, line, "uv", side)
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 0.03]
    p, n, w = p[keep], n[keep], w[keep]
    return tube(
        label,
        p + n * 0.18,
        n,
        w,
        radius * (0.12 + 0.88 * np.sin(np.linspace(0, np.pi, len(p))) ** 0.25),
        color,
        sides=4,
        flatten=0.76,
    )


def trimmed_uniform(s, level, original):
    parts = []
    for side in [-1, 1]:
        # The angled jacket facing is different on Lciay's two front panels.
        tag = "jacket"
        for i, (pts, sd) in enumerate(
            [
                ([(85, 25), (85, 45), (84, 73), (83, 100)], 1),
                ([(222, 194), (244, 206), (268, 216), (295, 235)], -1),
            ]
        ):
            if sd != side:
                continue
            parts.append(
                chart_seam(
                    s,
                    tag,
                    "Jacket facing welt",
                    pts,
                    side,
                    10 + level * 3,
                    0.65,
                    [0.62, 0.64, 0.68],
                )
            )
        parts.append(
            chart_seam(
                s,
                "sleeves",
                "Sleeve outer seam",
                [(265, 8), (264, 40), (265, 74), (265, 118), (267, 167)],
                side,
                11 + level * 3,
                0.46,
                [0.61, 0.63, 0.67],
            )
        )
        parts.append(
            chart_seam(
                s,
                "sleeves",
                "Turned sleeve cuff",
                [(234, 162), (256, 168), (279, 171), (299, 169), (314, 166)],
                side,
                11 + level * 3,
                0.62,
                [0.67, 0.67, 0.70],
            )
        )
        for i, (u, v) in enumerate(
            [(294.5, 149.5), (294.5, 157), (294, 165), (294, 174)]
        ):
            p, n, _, w = s.query("sleeves", [(u, v)], side=side)
            parts.append(
                disc(
                    "Cuff button %d" % i,
                    p[0],
                    n[0],
                    w[0],
                    2.35,
                    "metal",
                    [0.49, 0.29, 0.115],
                    8 + level * 2,
                )
            )
        parts.append(
            chart_seam(
                s,
                "shorts",
                "Belt upper piping",
                [(7, 250), (35, 251), (73, 241), (113, 225), (143, 213)],
                side,
                13 + level * 4,
                0.67,
                [0.65, 0.66, 0.68],
            )
        )
        parts.append(
            chart_seam(
                s,
                "shorts",
                "Shorts turned hem",
                [(10, 287), (37, 284), (77, 281), (122, 278), (166, 281), (195, 288)],
                side,
                13 + level * 4,
                0.8,
                [0.63, 0.64, 0.65],
            )
        )
    for i, (u, v, r) in enumerate([(96, 31, 5), (122, 25, 5), (148, 23, 5)]):
        p, n, _, w = s.query("jacket", [(u, v)], side=1)
        parts.append(
            disc(
                "Embossed jacket button %d" % i,
                p[0] + n[0] * 0.30,
                n[0],
                w[0],
                r,
                "metal",
                [0.47, 0.242, 0.077],
                12 + level * 3,
            )
        )
    # A button and two belt keepers at the painted waistband.
    p, n, _, w = s.query("shorts", [(3, 260)], "uv", 1)
    parts.append(
        disc(
            "Waistband fastening",
            p[0] + n[0] * 0.6,
            n[0],
            w[0],
            4.3,
            "metal",
            [0.41, 0.228, 0.10],
            12 + level * 2,
        )
    )
    for side in (-1, 1):
        for cx in [51, 110]:
            xx = np.linspace(-3.1, 3.1, 5)
            yy = np.linspace(-7.5, 7.5, 6)
            q = np.array(
                [
                    [side * (cx + xv), 1073 + (cx / 51) ** 1.6 + v]
                    for v in yy
                    for xv in xx
                ]
            )
            p, n, uv, w = s.query("shorts", q, "xy")
            p += (
                n
                * (0.30 + np.tile(np.sin(np.linspace(0.1, 3.04, 5)) * 1.5, 6))[:, None]
            )
            parts.append(solid("Cotton belt keeper", "atlas", p, n, w, 5, uv=uv / 512))
    # Build the two padded shoulder boards on their painted UV chart, rolled
    # under at the edge. Each ridge of gold embroidery sits above the braid.
    for side in (-1, 1):
        rows = 9 + 2 * level
        cols = 5 + level
        t = np.linspace(0, 1, rows)
        center = np.stack([220.3 - 29.6 * t, 113.9 + 22 * t], axis=1)
        transverse = np.array([0.61, 0.79])
        breadth = 5.3 + 2.5 * np.sin(np.pi * np.minimum(t * 1.45, 1) / 2)
        q = (
            center[:, None, :]
            + breadth[:, None, None]
            * np.linspace(-1, 1, cols)[None, :, None]
            * transverse
        )
        p, n, uv, w = s.query("jacket", q.reshape(-1, 2), "uv", side)
        pad = (
            0.25
            + 1.85
            * np.sin(np.linspace(0.12, np.pi - 0.12, cols))[None, :]
            * np.sin(np.pi * (0.04 + 0.92 * t[:, None])) ** 0.29
        ).ravel()
        p += n * pad[:, None]
        board = solid(
            "Raised shoulder board " + str(side), "atlas", p, n, w, cols, uv=uv / 512
        )
        board.normals = unit(board.normals * 0.48 + n * 0.52)
        parts.append(board)
        p, n, uv, w = s.query("jacket", [(219, 115)], "uv", side)
        parts.append(
            disc(
                "Shoulder board fastener",
                p[0] + n[0] * 2.1,
                n[0],
                w[0],
                2.0,
                "metal",
                [0.63, 0.42, 0.15],
                10,
            )
        )
    for tag, box, title, mode in [
        ("crown", (430, 42, 476, 77), "Police cap embroidered crest", "badge"),
        ("band", (442, 80, 467, 91), "Peak cap lower badge", "badge"),
        ("jacket", (128, 35, 176, 80), "Enamel service ribbon and cross", "medal"),
    ]:
        step = [4, 3, 2, 1][level]
        us = np.arange(box[0], box[2] + 0.01, step)
        vs = np.arange(box[1], box[3] + 0.01, step)
        u, v = np.meshgrid(us, vs)
        q = np.column_stack((u.ravel(), v.ravel()))
        rgb = original[q[:, 1].astype(int), q[:, 0].astype(int), :3].astype(float)
        lum = rgb @ [0.299, 0.587, 0.114]
        if mode == "badge":
            # Oval crest is leather-backed with a raised gold and silver relief.
            valid = ((q[:, 0] - 453) / 22.5) ** 2 + ((q[:, 1] - 60) / 18.5) ** 2 < 1
            if tag == "band":
                valid = ((q[:, 0] - 454) / 12.0) ** 2 + ((q[:, 1] - 84) / 6.7) ** 2 < 1
            thickness = 0.9 + 1.9 * (lum / 255) ** 1.4
        else:
            valid = (rgb.max(1) - rgb.min(1) > 39) | (lum < 83)
            thickness = 1.25 + np.clip((235 - lum) / 200, 0, 1) * 1.85
        p, n, uv, w = s.query(tag, q, side=1 if mode == "medal" else 0)
        f = grid_faces(len(vs), len(us))
        f = f[valid[f].sum(1) >= 2]
        keep = (
            np.linalg.norm(
                np.cross((p[f[:, 1]] - p[f[:, 0]]), (p[f[:, 2]] - p[f[:, 0]])), axis=1
            )
            > 0.01
        )
        f = f[keep]
        p = p + n * thickness[:, None]
        if len(f):
            normals = mesh_normals(p, f, n)
            normals = unit(0.60 * normals + 0.40 * n)
            parts.append(Part(title, "atlas", p, f, uv / 512, w, normals))
    return parts
