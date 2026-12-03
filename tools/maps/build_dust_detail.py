"""Rebuild the cf_dust side passage's visual surfaces, keeping BSP UVs and lightmap UVs."""

from pathlib import Path
import sys
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "tools/characters"))
sys.path.insert(0, str(PROJECT / "tools"))
from glb import CharacterFile  # noqa: E402
from bsp_to_gltf import gltf_write  # noqa: E402

# Alley from the pair of timber crates to the recessed doors.
MATERIALS = {
    "a-001": "brick",
    "a-002": "brick",
    "a-004": "brick",
    "a-003": "plaster",
    "a-008": "ground",
    "w-003": "crate",
    "w-004": "crate",
    "w-007": "door",
    "w-008": "door",
}
TARGET = PROJECT / "assets/hd/cf_dust"


def paint(key, kind):
    original = Image.open(PROJECT / "assets/maps" / f"cf_dust_{key}.png").convert("RGB")
    w, h = original.size
    scale = min(4, 1024 / max(w, h))
    w, h = round(w * scale), round(h * scale)
    rgb = np.asarray(original.resize((w, h), Image.Resampling.LANCZOS), float)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722])
    random = np.random.default_rng(zlib.crc32(key.encode())).normal(size=(h, w))

    def field(sigma):
        f = gaussian_filter(random, sigma, mode="wrap")
        return f / max(f.std(), 1.0e-8)

    if kind in ("crate", "door"):
        y, x = np.indices((h, w))
        warp = 3.5 * field((28, 24)) + 1.7 * field((44, 9))
        fibres = map_coordinates(
            field((15, 0.52)), [y, x + warp], order=1, mode="grid-wrap"
        )
        pores = np.maximum(-fibres - 1.2, 0)
        grain = 3.7 * fibres - 6.0 * pores + 1.8 * field((3.8, 0.95))
        tint = np.array([1.0, 0.85, 0.66])
    else:
        strata = field((1.9, 4.2)) if kind == "brick" else field(2)
        grains = field(0.44)
        pits = np.clip((-field(1.1) - 1.30) * 0.95, 0, 1)
        grain = 2.8 * grains + 2.4 * strata + 2.0 * field(5) - 9.2 * pits
        if kind == "ground":
            grain += 1.8 * field(1.2)
        tint = np.array([1.0, 0.94, 0.83])
    # Enhance the existing relief, preserving board boundaries and mortar spacing.
    edge = luminance - gaussian_filter(luminance, max(1, scale), mode="wrap")
    output = rgb + (grain + 0.56 * edge)[:, :, None] * tint
    Image.fromarray(np.uint8(np.clip(output, 0, 255))).save(
        TARGET / (key + ".png"), optimize=True
    )


def moulding(points, normal, uv, light, tris, kind):
    # Only exposed edges of coplanar polygons receive trim. Ignore triangle
    # diagonals and BSP subdivisions on flat faces using position + plane keys.
    edge_count = {}
    for tri in tris:
        a, b, c = points[tri]
        if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
            continue
        for i in range(3):
            edge = np.roll(tri, -i)
            key = (
                tuple(normal[tri[0]].round(3)),
                *sorted(tuple(points[j].round(4)) for j in edge[:2]),
            )
            edge_count.setdefault(key, []).append(edge)
    data = []
    for edges in edge_count.values():
        if len(edges) != 1:
            continue
        i, j, k = edges[0]
        a, b, c = points[[i, j, k]]
        length = np.linalg.norm(b - a)
        if not 0.5 < length < 5 or abs(normal[i, 1]) > 0.35:
            continue
        axis = (b - a) / length
        inward = c - a - axis * np.dot(c - a, axis)
        if np.linalg.norm(inward) < 1e-5:
            continue
        inward /= np.linalg.norm(inward)
        n = normal[i]
        width = 0.042 if kind == "door" else 0.024
        # Chamfered wooden lip. The adjacent texture and lightmap continue onto the trim.
        shape = [
            (0, 0.001),
            (0.18, 0.012 if kind == "door" else 0.007),
            (0.76, 0.012 if kind == "door" else 0.007),
            (1, 0.001),
        ]
        rows = []
        weights = np.linalg.pinv(np.column_stack([b - a, c - a]))
        for base in [a + 0.002 * axis, b - 0.002 * axis]:
            row = []
            for q, rise in shape:
                surface = base + width * q * inward
                st = weights @ (surface - a)
                bc = np.r_[1 - st.sum(), st]
                row.append(
                    np.r_[
                        surface + rise * n, n, bc @ uv[[i, j, k]], bc @ light[[i, j, k]]
                    ]
                )
            rows.append(row)
        for m in range(len(shape) - 1):
            data.extend(
                [
                    rows[0][m],
                    rows[1][m],
                    rows[0][m + 1],
                    rows[0][m + 1],
                    rows[1][m],
                    rows[1][m + 1],
                ]
            )
    return data


def build():
    TARGET.mkdir(parents=True, exist_ok=True)
    src = CharacterFile(PROJECT / "assets/maps/cf_dust.glb")
    out = CharacterFile()
    out.doc["materials"] = [
        dict(name=label, doubleSided=True) for label in ("Legacy", "Detail")
    ]
    for mesh in src.doc["meshes"]:
        name = mesh["name"]
        if name not in MATERIALS:
            continue
        prop = mesh["primitives"][0]
        a = prop["attributes"]
        points, n, uv, light = [
            src.read(a[key])
            for key in ("POSITION", "NORMAL", "TEXCOORD_0", "TEXCOORD_1")
        ]
        tris = src.read(prop["indices"]).reshape(-1, 3)
        centers = points[tris].mean(1)
        near = (
            (np.abs(centers[:, 0] + 34.0) < 9.8)
            & (np.abs(centers[:, 2] + 16.5) < 9)
            & (centers[:, 1] < -3.4)
        )
        if not near.any():
            continue
        paint(name, MATERIALS[name])
        components = []
        for label, t in enumerate((tris[~near], tris[near])):
            if not len(t):
                continue
            v, indices = np.unique(t, return_inverse=True)
            raw = np.column_stack([points[v], n[v], uv[v], light[v]])
            if label and MATERIALS[name] in ("door", "crate"):
                trim = moulding(points, n, uv, light, t, MATERIALS[name])
                if trim:
                    indices = np.r_[indices.ravel(), len(raw) + np.arange(len(trim))]
                    raw = np.vstack((raw, trim))
            components.append(
                dict(
                    material=label,
                    indices=out.add(indices, "SCALAR", 5125),
                    attributes=dict(
                        POSITION=out.add(raw[:, :3], "VEC3", bounds=True),
                        NORMAL=out.add(raw[:, 3:6], "VEC3"),
                        TEXCOORD_0=out.add(raw[:, 6:8], "VEC2"),
                        TEXCOORD_1=out.add(raw[:, 8:10], "VEC2"),
                    ),
                )
            )
        out.doc["scenes"][0]["nodes"].append(len(out.doc["nodes"]))
        out.doc["nodes"].append(dict(name=name, mesh=len(out.doc["meshes"])))
        out.doc["meshes"].append(dict(name=name, primitives=components))
        print(name, int(near.sum()), "original triangles in detail region")
    gltf_write(TARGET / "passage.glb", out.doc, out.binary)


if __name__ == "__main__":
    build()
