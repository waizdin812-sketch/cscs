"""Editable shoe last, leather upper, sole, piping and heel for the Lciay study."""

from pathlib import Path
import argparse
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from skin_material import embed

from glb import CharacterFile
from hand import unit
from build_hands import gltf_write


def curve(t, knots, values):
    return PchipInterpolator(knots, values)(np.clip(t, knots[0], knots[-1]))


def center(z):
    # Lciay's right shoe in the original glTF bind frame, all dimensions in mm.
    return -218.0 - 0.132 * (z + 60)


def height(z):
    return curve(
        z,
        [-128, -112, -92, -74, -55, -36, -12, 16, 40, 66],
        [81, 69, 61, 54, 39, 21, 8, 5, 8, 14],
    )


def outline(a, inner=False):
    sin, cos = np.sin(a), np.cos(a)
    if inner:
        z = -50 + 66 * cos
        wid = curve(z, [-116, -98, -75, -45, -15, 16], [19, 26, 29, 27, 22, 19])
        y = curve(z, [-116, -95, -65, -30, -10, 16], [109, 95, 73, 48, 44, 47])
    else:
        z = -31 + 96 * cos
        wid = curve(
            z, [-127, -108, -82, -48, -12, 14, 44, 65], [22, 29, 29, 29, 36, 39, 33, 23]
        )
        y = height(z)
    x = center(z) + np.sign(sin) * np.abs(sin) ** 0.72 * wid
    return np.stack([x, y, z], axis=-1)


def create(output, samples):
    asset = CharacterFile()
    doc = asset.doc
    doc["asset"]["generator"] = "CSCS phase 11 footwear study"
    materials = dict(
        upper=([0.019, 0.021, 0.024], 1.0),
        sole=([0.018, 0.016, 0.017], 0.68),
        lining=([0.073, 0.046, 0.033], 0.71),
        piping=([0.041, 0.031, 0.03], 0.39),
        heel=([0.023, 0.019, 0.021], 0.32),
        tip=([0.014, 0.012, 0.014], 0.81),
    )
    for name, (color, roughness) in materials.items():
        doc["materials"].append(
            dict(
                name=name,
                doubleSided=True,
                pbrMetallicRoughness=dict(
                    baseColorFactor=color + [1],
                    metallicFactor=0,
                    roughnessFactor=roughness,
                ),
            )
        )
    doc.update(images=[], textures=[])
    random = np.random.default_rng(1102).normal(size=(256, 256))
    grain = gaussian_filter(random, 0.95, mode="wrap")
    grain /= grain.std()
    soft = gaussian_filter(grain, 4, mode="wrap")
    roughness = np.clip(88 + grain * 6 + soft * 15, 64, 115)
    orm = np.stack([np.full_like(grain, 255), roughness, np.zeros_like(grain)], axis=2)
    doc["materials"][0]["pbrMetallicRoughness"]["metallicRoughnessTexture"] = embed(
        asset, orm, "Pump leather roughness"
    )
    du = np.roll(grain, 1, axis=1) - np.roll(grain, -1, axis=1)
    dv = np.roll(grain, 1, axis=0) - np.roll(grain, -1, axis=0)
    grain_normal = unit(np.stack([0.065 * du, 0.065 * dv, np.ones_like(grain)], axis=2))
    doc["materials"][0]["normalTexture"] = embed(
        asset, (1 + grain_normal) * 127.5, "Pump leather grain"
    )
    root = {"name": "Lciay pumps (bind pose, metres)", "children": []}
    doc["nodes"].append(root)
    doc["scenes"][0]["nodes"].append(0)
    a = np.linspace(0, 2 * np.pi, samples, endpoint=False)
    outer, opening = outline(a), outline(a, True)

    def component(name, mat, rings, reference):
        rings = np.asarray(rings)
        rows, n = rings.shape[:2]
        verts = rings.reshape(-1, 3)
        u, v = np.meshgrid(np.arange(rows - 1), np.arange(n), indexing="ij")
        first = u * n + v
        next_col = u * n + (v + 1) % n
        faces = np.concatenate(
            [
                np.stack([first, next_col, first + n], axis=-1).reshape(-1, 3),
                np.stack([next_col, next_col + n, first + n], axis=-1).reshape(-1, 3),
            ]
        )
        pts = verts[faces]
        normals = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
        if np.sum(normals * reference(pts.mean(1))) < 0:
            faces = faces[:, ::-1]
            normals = -normals
        smooth = np.zeros_like(verts)
        for j in range(3):
            np.add.at(smooth, faces[:, j], normals)
        index = len(doc["meshes"])
        doc["meshes"].append(
            dict(
                name=name,
                primitives=[
                    dict(
                        attributes=dict(
                            POSITION=asset.add(verts * 0.001, "VEC3", bounds=True),
                            NORMAL=asset.add(unit(smooth), "VEC3"),
                        ),
                        indices=asset.add(faces, "SCALAR", 5125),
                        material=list(materials).index(mat),
                    )
                ],
            )
        )
        if mat == "upper":
            uv = (
                np.stack(
                    [
                        verts[:, 0] + 0.55 * verts[:, 1],
                        verts[:, 2] + 0.31 * verts[:, 1],
                    ],
                    axis=1,
                )
                / 42
            )
            doc["meshes"][index]["primitives"][0]["attributes"]["TEXCOORD_0"] = (
                asset.add(uv, "VEC2")
            )
        for side in ["R", "L"]:
            root["children"].append(len(doc["nodes"]))
            doc["nodes"].append(
                dict(
                    name=side + " " + name,
                    mesh=index,
                    scale=[1 if side == "R" else -1, 1, 1],
                )
            )

    def outside(p):
        return np.stack(
            [p[:, 0] - center(p[:, 2]), np.full(len(p), 5.0), 0.15 * (p[:, 2] + 45)],
            axis=1,
        )

    def up(p):
        return np.array([0, 1, 0])

    def down(p):
        return np.array([0, -1, 0])

    def shell(t):
        q = outer * (1 - t) + opening * t
        q[:, 0] += np.sin(a) * 2.5 * np.sin(np.pi * t)
        q[:, 1] += 4 * (1 + 0.7 * np.cos(a)) * np.sin(np.pi * t)
        # Shallow flex marks where the upper curves over the forefoot.
        line = q[:, 2] - 0.15 * (q[:, 0] - center(q[:, 2]))
        folds = np.exp(-(((line - 23) / 3.8) ** 2)) + 0.6 * np.exp(
            -(((line - 31) / 3.4) ** 2)
        )
        q[:, 1] -= 0.65 * folds * np.sin(np.pi * t)
        return q

    component(
        "Leather upper", "upper", [shell(t) for t in np.linspace(0, 1, 19)], outside
    )
    edge = opening.copy()
    inside = edge.copy()
    inside[:, 0] = center(inside[:, 2]) + 0.94 * (inside[:, 0] - center(inside[:, 2]))
    inside[:, 2] = -50 + 0.97 * (inside[:, 2] + 50)
    inside[:, 1] -= 1.4
    component(
        "Folded opening",
        "piping",
        [edge, (edge + inside) * 0.5 + [0, 0.45, 0], inside],
        up,
    )
    lining = []
    for t in np.linspace(0, 1, 10):
        q = inside.copy()
        q[:, 0] = center(q[:, 2]) + (q[:, 0] - center(q[:, 2])) * (1 - 0.999 * t**3)
        q[:, 1] = (1 - t) * inside[:, 1] + t * (height(q[:, 2]) + 1)
        lining.append(q)
    component("Sock liner", "lining", lining, up)
    outsole = []
    for spread, dy in [(1, 0), (1.016, -0.6), (1.018, -2.7), (1, -3.7)]:
        q = outer.copy()
        q[:, 0] = center(q[:, 2]) + (q[:, 0] - center(q[:, 2])) * spread
        q[:, 2] = -31 + (q[:, 2] + 31) * spread
        q[:, 1] += dy
        outsole.append(q)
    component("Sole edge", "sole", outsole, outside)
    bottom = []
    for t in np.linspace(1, 0.001, 17):
        q = outsole[-1].copy()
        q[:, 0] = center(q[:, 2]) + t * (q[:, 0] - center(q[:, 2]))
        bottom.append(q)
    component("Outsole", "sole", bottom, down)
    heel = []
    for y in np.linspace(7.5, 74, 39):
        width = curve(y, [7.5, 15, 38, 53, 66, 74], [5.0, 5.2, 6.2, 9.3, 17.5, 21.0])
        depth = curve(y, [7.5, 22, 45, 58, 74], [6.4, 6.6, 8.5, 12.4, 20.6])
        x = curve(y, [7.5, 45, 74], [-201, -204, -212])
        z = curve(y, [7.5, 40, 74], [-101, -99, -99])
        rim_z = z + depth * np.cos(a)
        seat_y = 7.5 + ((y - 7.5) / (74 - 7.5)) * (height(rim_z) - 2 - 7.5)
        heel.append(
            np.stack(
                [x + width * np.sin(a), seat_y, rim_z],
                axis=1,
            )
        )

    def heel_out(p):
        return np.stack([p[:, 0] + 206, np.zeros(len(p)), p[:, 2] + 100], axis=1)

    component("Curved heel", "heel", heel, heel_out)
    tip = heel[0]
    heel_cap = [tip + np.array([0, dy, 0]) for dy in [0, -2, -3.8]]
    capcenter = heel_cap[-1].mean(0)
    heel_cap.append(capcenter + (heel_cap[-1] - capcenter) * 0.001)
    component("Replaceable heel tip", "tip", heel_cap, heel_out)
    # Fine leather piping at the opening, carried by its own editable mesh.
    line = shell(0.965)
    tangent = unit(np.roll(line, -1, axis=0) - np.roll(line, 1, axis=0))
    across = unit(np.cross(tangent, [0, 1, 0]))
    vertical = unit(np.cross(across, tangent))
    rim = [
        line + 0.68 * (np.cos(b) * across + np.sin(b) * vertical)
        for b in np.linspace(0, 2 * np.pi, 9)
    ]
    component("Opening piping", "piping", rim, outside)
    output.parent.mkdir(parents=True, exist_ok=True)
    gltf_write(output, doc, asset.binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=128)
    args = parser.parse_args()
    create(args.output, args.samples)
