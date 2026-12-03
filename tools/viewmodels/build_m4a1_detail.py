"""Build the first-person M4A1 samples without changing Studio poses or attachment frames."""

from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "tools/characters"))
sys.path.insert(0, str(PROJECT / "tools"))
from glb import CharacterFile  # noqa: E402
from hand import unit  # noqa: E402
from skin_material import embed  # noqa: E402
from bsp_to_gltf import gltf_write  # noqa: E402


def surface_maps(asset, material, index):
    pbr = material["pbrMetallicRoughness"]
    doc = asset.doc
    tid = pbr["baseColorTexture"]["index"]
    view = doc["bufferViews"][
        doc["images"][doc["textures"][tid]["source"]]["bufferView"]
    ]
    offset = view.get("byteOffset", 0)
    image = Image.open(
        BytesIO(asset.binary[offset : offset + view["byteLength"]])
    ).convert("RGB")
    w, h = image.size
    image = image.resize((w * 2, h * 2), Image.Resampling.LANCZOS)
    rgb = np.array(image, float) / 255
    y, x = np.indices(rgb.shape[:2])
    u, v = x / rgb.shape[1], y / rgb.shape[0]
    rand = np.random.default_rng(170 + index).normal(size=x.shape)
    fleck = gaussian_filter(rand, 0.65)
    fleck /= fleck.std()
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722])
    border = luminance - gaussian_filter(luminance, 1.6)
    label = material["name"].split(".")[0]
    if index == 2:
        skin = np.clip((rgb[:, :, 0] - rgb[:, :, 2] - 0.055) / 0.12, 0, 1) * np.clip(
            (luminance - 0.17) / 0.14, 0, 1
        )
        # The glove is leather on the male view and woven panels with leather trim on the female view.
        cloth = (1 - skin) * np.clip((luminance - 0.20) / 0.22, 0, 1)
        weave = np.cos(x * np.pi * 0.72) * np.cos(y * np.pi * 0.69) + 0.4 * np.sin(
            (x + y) * 2.01
        )
        height = skin * (0.11 * fleck + 0.30 * border) + (1 - skin) * (
            0.28 * fleck + cloth * 0.48 * weave + 1.8 * border
        )
        rough = 0.45 + 0.25 * cloth + 0.095 * skin + 0.03 * fleck
        metal = 0 * x
        rgb += (
            0.20 * border[:, :, None]
            + (0.004 * fleck + 0.012 * cloth * weave)[:, :, None]
        )
    else:
        # The ribbed polymer fore-end occupies the upper-left UV island of atlas 01.
        polymer = (
            ((u < 0.68) & (v < 0.53)).astype(float) if index == 1 else np.zeros_like(u)
        )
        wear = np.clip((luminance - gaussian_filter(luminance, 3)) * 4, 0, 1)
        milling = gaussian_filter(rand, (0.46, 6))
        height = (
            2.8 * border
            + 0.08 * fleck * (1 - polymer)
            + polymer
            * (5.5 * (luminance - gaussian_filter(luminance, 6)) + 0.19 * fleck)
        )
        rough = 0.43 + 0.22 * polymer + 0.05 * fleck - 0.12 * wear
        # Dark parkerised metal has a diffuse coating; wear exposes more metal along edges.
        metal = (1 - polymer) * np.clip(0.29 + 0.65 * wear, 0, 1)
        rgb += 0.33 * border[:, :, None] + (0.005 * fleck + 0.008 * milling)[:, :, None]
    pbr.update(
        baseColorTexture=embed(asset, 255 * rgb, label + "_Colour"),
        roughnessFactor=1.0,
        metallicFactor=1.0,
        metallicRoughnessTexture=embed(
            asset,
            np.stack(
                [255 + 0 * x, 255 * np.clip(rough, 0.12, 0.94), 255 * metal], axis=2
            ),
            label + "_Response",
        ),
    )
    gy, gx = np.gradient(height)
    normal = unit(np.stack([-gx, -gy, np.ones_like(height)], axis=2))
    material["normalTexture"] = embed(asset, 127.5 * (normal + 1), label + "_Relief")


def refine(asset, primitive, levels, is_hand):
    a = primitive["attributes"]
    p, n, uv = [
        asset.read(a[k]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0")
    ]
    joints = asset.read(a["JOINTS_0"])
    weights = asset.read(a["WEIGHTS_0"])
    influence = np.zeros((len(p), len(asset.doc["skins"][0]["joints"])))
    np.add.at(influence, (np.arange(len(p))[:, None], joints), weights)
    tri = asset.read(primitive["indices"]).reshape(-1, 3)
    for level in range(levels):
        edges, idx = np.unique(
            np.sort(tri[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1),
            axis=0,
            return_inverse=True,
        )
        # UV islands can duplicate vertices along the same physical edge. Share the same
        # displacement there; retain sharp edges where the adjacent surfaces disagree.
        pa, pb = p[edges[:, 0]], p[edges[:, 1]]
        na, nb = n[edges[:, 0]], n[edges[:, 1]]
        vec = pb - pa
        delta = 0.125 * (
            nb * (nb * vec).sum(1)[:, None] - na * (na * vec).sum(1)[:, None]
        )
        limit = 0.0028 if is_hand else 0.0016
        delta *= np.minimum(
            1.0, limit / np.maximum(1e-9, np.linalg.norm(delta, axis=1))
        )[:, None]
        delta[(na * nb).sum(1) < 0.35] = 0
        unique, vertex_id = np.unique(p.round(6), axis=0, return_inverse=True)
        _, group = np.unique(
            np.sort(vertex_id[edges], axis=1), axis=0, return_inverse=True
        )
        summed = np.zeros((group.max() + 1, 3))
        np.add.at(summed, group, delta)
        delta = (summed / np.bincount(group)[:, None])[group]
        mid = len(p) + idx.reshape(-1, 3)
        p = np.vstack((p, (pa + pb) * 0.5 + delta))
        n = np.vstack((n, unit(na + nb)))
        uv = np.vstack((uv, uv[edges].mean(1)))
        influence = np.vstack((influence, influence[edges].mean(1)))
        x, y, z = mid.T
        i, j, k = tri.T
        tri = np.vstack(
            [
                np.stack(es, axis=1)
                for es in [(i, x, z), (x, j, y), (z, y, k), (x, y, z)]
            ]
        )
    ids = np.argsort(-influence, axis=1)[:, :4]
    w = np.take_along_axis(influence, ids, axis=1)
    a.update(
        POSITION=asset.add(p, "VEC3", bounds=True),
        NORMAL=asset.add(n, "VEC3"),
        TEXCOORD_0=asset.add(uv, "VEC2"),
        JOINTS_0=asset.add(ids, "VEC4", 5123),
        WEIGHTS_0=asset.add(w / w.sum(1)[:, None], "VEC4"),
    )
    primitive["indices"] = asset.add(tri, "SCALAR", 5125)


def build(group):
    asset = CharacterFile(PROJECT / "assets/catalog/view" / f"m4a1_{group}.glb")
    primitives = asset.doc["meshes"][0]["primitives"]
    for index, primitive in enumerate(primitives):
        refine(asset, primitive, 1 if index == 2 else 2, index == 2)
        surface_maps(asset, asset.doc["materials"][primitive["material"]], index)
    target = PROJECT / "assets/hd/view" / f"m4a1_{group}.glb"
    target.parent.mkdir(parents=True, exist_ok=True)
    gltf_write(target, asset.doc, asset.binary)
    print(
        target,
        sum(asset.doc["accessors"][p["indices"]]["count"] // 3 for p in primitives),
        "triangles",
    )


if __name__ == "__main__":
    for group in [0, 1]:
        build(group)
