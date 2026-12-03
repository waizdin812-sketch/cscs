"""Join the anatomical ankle to the exact shin boundary and skin the editable pump study."""

import numpy as np
from lciay_surface import Part, grid_faces, mesh_normals, unit
from lciay_details import skin
from shoes import outline, center, height

ROWS = {
    "Leather upper": 19,
    "Folded opening": 3,
    "Sock liner": 10,
    "Sole edge": 4,
    "Outsole": 17,
    "Curved heel": 39,
    "Replaceable heel tip": 4,
    "Opening piping": 9,
}


def shoe_parts(s, shoe, level):
    out = []
    for mesh in shoe.doc["meshes"]:
        name = mesh["name"]
        prim = mesh["primitives"][0]
        a = prim["attributes"]
        pos = shoe.read(a["POSITION"]) * 1000
        n = shoe.read(a["NORMAL"])
        rows = ROWS[name]
        cols = len(pos) // rows
        target_cols = [10, 16, 25, cols][level]
        if name in ("Folded opening", "Opening piping") and level == 0:
            continue
        target_rows = min(rows, [4, 6, 8, rows][level])
        if level == 2 and name in [
            "Opening piping",
            "Replaceable heel tip",
            "Sole edge",
        ]:
            target_cols = 21
        if name == "Opening piping" and level == 2:
            target_rows = 5
        if name == "Sole edge":
            target_rows = 4
        if name == "Sock liner" and level < 3:
            continue
        if name == "Outsole":
            target_rows = 2 if level < 3 else rows
        row = np.unique(np.rint(np.linspace(0, rows - 1, target_rows)).astype(int))
        col = (np.arange(target_cols) * cols / target_cols).astype(int)
        sel = (row[:, None] * cols + col[None, :]).ravel()
        uv = (
            shoe.read(a["TEXCOORD_0"])[sel]
            if "TEXCOORD_0" in a
            else np.zeros((len(sel), 2))
        )
        mat = shoe.doc["materials"][prim["material"]]
        pbr = mat["pbrMetallicRoughness"]
        for side, joint in [(-1, 28), (1, 22)]:
            mirror = [-side, 1, 1]
            x = pos[sel] * mirror
            if name == "Replaceable heel tip":
                x[:, 1] -= 0.78 * np.maximum(7.5 - x[:, 1], 0)
            normal = n[sel] * mirror
            f = grid_faces(len(row), len(col), True)
            mesh_normals(x, f, normal)
            color = np.tile(pbr["baseColorFactor"][:3], (len(x), 1))
            matkey = (
                "leather"
                if name == "Leather upper"
                else ("shoe_" + mat["name"] if level == 3 else "sole")
            )
            out.append(
                Part(
                    ("Right " if side < 0 else "Left ") + name,
                    matkey,
                    x,
                    f,
                    uv,
                    skin(len(x), joint, s),
                    normal,
                    np.clip(color / 0.040, 0.0, 1.0) if matkey == "sole" else None,
                )
            )
    if level >= 1:
        # Chevron grip bars cross the loaded ball of the shoe. The tread face
        # meets the heel cap on the ground while the instep retains its arch.
        for side, joint in [(-1, 28), (1, 22)]:
            for z0 in np.linspace(-12, 48, 7 if level == 1 else 10):
                half = np.interp(z0, [-12, 8, 27, 48], [16, 27, 26, 19])
                u = np.linspace(-1, 1, 5 if level < 3 else 13)
                rows = []
                for dz, offset in [
                    (-0.83, -0.05),
                    (-0.61, -0.76),
                    (0.61, -0.76),
                    (0.83, -0.05),
                ]:
                    z = z0 + 3.9 * np.abs(u) ** 1.3 + dz
                    rows.append(
                        np.stack(
                            [
                                -side * (center(z) + u * half),
                                height(z) - 3.7 + offset,
                                z,
                            ],
                            axis=1,
                        )
                    )
                xyz = np.concatenate(rows)
                f = grid_faces(4, len(u))
                normal = mesh_normals(xyz, f, np.tile([0, -1, 0], (len(xyz), 1)))
                out.append(
                    Part(
                        "Rubber forefoot tread",
                        "sole",
                        xyz,
                        f,
                        np.zeros((len(xyz), 2)),
                        skin(len(xyz), joint, s),
                        normal,
                        np.tile([0.82, 0.77, 0.71], (len(xyz), 1)),
                    )
                )
    return out


def anatomical_feet(s, div, level):
    out = []
    ids = np.flatnonzero(s.tags["legs"])
    for side, joint in [(-1, 28), (1, 22)]:
        # Evaluate exactly the same boundary segments as the retopologised leg.
        points = []
        for i in ids:
            tri = s.f[i]
            selected = np.flatnonzero((s.x[tri, 1] < 161) & (s.x[tri, 0] * side > 0))
            if len(selected) != 2:
                continue
            bary = np.zeros((div + 1, 3))
            bary[:, selected[0]] = np.linspace(0, 1, div + 1)
            bary[:, selected[1]] = 1 - bary[:, selected[0]]
            p, n, uv, _ = s.eval(np.repeat(i, len(bary)), bary)
            points.extend(np.c_[p, n, uv])
        ring = np.asarray(points)
        _, ix = np.unique(np.round(ring[:, :3], 4), axis=0, return_index=True)
        ring = ring[ix]
        angle = np.arctan2((ring[:, 0] * -side + 222) / 22, (ring[:, 2] + 73) / 30)
        ids_angle = np.argsort(angle)
        angle, ring = angle[ids_angle], ring[ids_angle]
        # Split the existing straight edges to meet the shoe opening accurately.
        top = []
        normals = []
        tex = []
        angles = []
        for i in range(len(ring)):
            k = (i + 1) % len(ring)
            a, b = angle[i], angle[k]
            if b < a:
                b += 2 * np.pi
            for frac in np.arange(max(1, 4 // div)) / max(1, 4 // div):
                interp = ring[i] * (1 - frac) + ring[k] * frac
                top.append(interp[:3])
                normals.append(interp[3:6])
                tex.append(interp[6:])
                angles.append(a + (b - a) * frac)
        top = np.array(top)
        normals = np.array(normals)
        tex = np.array(tex)
        a = np.array(angles)
        opening = outline(a, True) * [-side, 1, 1]
        # Terminate just beneath the folded topline, meeting its outside wall.
        opening[:, 0] += (-side) * 0.65 * np.sin(a)
        opening[:, 2] += 0.85 * np.cos(a)
        opening[:, 1] -= 1.9
        p = []
        uv = []
        rows = [6, 8, 9, 20][level]
        for t in np.linspace(0, 1, rows):
            # The heel counter is high; over the front of the shoe the instep slopes
            # down and forward gradually. The Achilles tendon narrows behind the ankle.
            fore = (1 + np.cos(a)) / 2
            blend = t ** (1.32 + 0.35 * fore)
            q = top * (1 - blend[:, None]) + opening * blend[:, None]
            q[:, 1] = top[:, 1] * (1 - t) + opening[:, 1] * t
            ankle = np.exp(-(((t - 0.27) / 0.17) ** 2))
            tibia = ankle * (
                3.4 * np.exp(-(((np.sin(a) - 0.92) / 0.24) ** 2))
                + 2.9 * np.exp(-(((np.sin(a) + 0.88) / 0.23) ** 2))
            )
            q[:, 0] += -side * np.sin(a) * (tibia - 2.2 * np.sin(np.pi * t))
            q[:, 2] += (1 - fore) ** 3 * (3.2 * np.sin(np.pi * t) - 2.4 * ankle)
            q[:, 1] += fore * 3.5 * np.sin(np.pi * t)
            p.append(q)
            uv.append(
                np.c_[tex[:, 0], tex[:, 1] - np.sin(np.pi * t) * 6.0 - t * 2.0] / 512
            )
        # A narrow internal flange closes sub-pixel T-junctions after mobile
        # vertex quantisation at the separately shaded shin/foot boundary.
        overlap = top.copy()
        overlap[:, 0] = overlap[:, 0] * 0.988 + 0.012 * top[:, 0].mean()
        overlap[:, 2] = overlap[:, 2] * 0.988 + 0.012 * top[:, 2].mean()
        overlap[:, 1] += 1.6
        p.insert(0, overlap)
        uv.insert(0, uv[0])
        rows += 1
        x = np.concatenate(p)
        f = grid_faces(rows, len(a), True)
        radial = np.tile(
            np.stack([-side * np.sin(a), np.zeros_like(a), np.cos(a)], axis=1),
            (rows, 1),
        )
        normal = mesh_normals(x, f, radial)
        normal[: 2 * len(a)] = np.tile(unit(normals), (2, 1))
        out.append(
            Part(
                "Instep, malleoli and Achilles " + str(side),
                "atlas",
                x,
                f,
                np.concatenate(uv),
                skin(len(x), joint, s),
                normal,
            )
        )
    return out
