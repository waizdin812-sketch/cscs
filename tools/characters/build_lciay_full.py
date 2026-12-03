"""Build the editable Lciay mother model and animation-compatible near, mid and far GLBs."""

import argparse
from collections import defaultdict
import copy
import numpy as np
from build_hands import PROJECT, gltf_write
from glb import CharacterFile
from lciay_anatomy import split_sections
from lciay_leg_cage import LegCage
from lciay_surface import Part, StudioSurface, unit
from lciay_material import appearance, embedded_pixels, material
from lciay_details import LEVELS, eyes, trimmed_uniform
from lciay_sleeves import cut_rings
from lciay_badge import cap_badge
from lciay_contours import shoe_toplines
from lciay_underbody import smooth_upper_body
from lciay_joints import (
    add_hinges,
    blend_knee_weights,
    fit_hinge_weights,
    fit_patella_contour,
)
from lciay_layers import (
    brows,
    facial_parts,
    fit_shorts,
    garment_return,
    inner_body,
    separate_waist,
    shorts_edge,
    _partition,
    separate_chest,
    finish_underbody,
    ease_shorts_cuff,
)


def read_hands(asset, level, nj):
    result = []
    for p in asset.doc["meshes"][0]["primitives"][1:]:
        a = p["attributes"]
        is_nail = asset.doc["materials"][p["material"]]["name"] == "Nail"
        if is_nail and level == 0:
            continue
        f = asset.read(p["indices"]).reshape(-1, 3)
        x = asset.read(a["POSITION"]) * 1000
        n = asset.read(a["NORMAL"])
        w = np.zeros((len(x), nj))
        np.add.at(
            w,
            (np.arange(len(x))[:, None], asset.read(a["JOINTS_0"])),
            asset.read(a["WEIGHTS_0"]),
        )
        uv = asset.read(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else np.zeros((len(x), 2))
        color = asset.read(a["COLOR_0"])[:, :3] if "COLOR_0" in a else np.ones_like(n)
        name = ("Left" if x[:, 0].mean() > 0 else "Right") + (
            " nail plates" if is_nail else " articulated hand"
        )
        mat = "nail" if is_nail else "hand"
        if level < 2:
            if (
                "baseColorTexture"
                in asset.doc["materials"][p["material"]]["pbrMetallicRoughness"]
            ):
                img = embedded_pixels(asset, p["material"])
                samples = (
                    img[
                        (uv[:, 1] * img.shape[0]).astype(int).clip(0, img.shape[0] - 1),
                        (uv[:, 0] * img.shape[1]).astype(int).clip(0, img.shape[1] - 1),
                        :3,
                    ]
                    / 255
                )
                color *= samples
            else:
                color *= asset.doc["materials"][p["material"]]["pbrMetallicRoughness"][
                    "baseColorFactor"
                ][:3]
            mat = "trim"
            # Cluster in wrist space at a physical spacing. Each connected digit and
            # its nail is individually weighted and the wrist attachment stays fixed.
            spacing = 7.2 if level else 12.0
            dominant = (
                np.where(w.max(1) > 0.70, w.argmax(1), -1)
                if level
                else np.full(len(x), -1)
            )
            protect = np.isin(w.argmax(1), [12, 17]) & (w.max(1) > 0.9999)
            if not level:
                protect &= False
            cell = np.floor(x / spacing)
            cell[protect] = np.round(x[protect] * 500)
            key = np.c_[cell, dominant]
            _, ids = np.unique(key, axis=0, return_inverse=True)
            cnt = np.bincount(ids)
            reduced = []
            for arr in [x, n, w, uv, color]:
                target = np.zeros((len(cnt), arr.shape[1]))
                np.add.at(target, ids, arr)
                reduced.append(target / cnt[:, None])
            x, n, w, uv, color = reduced
            n = unit(n)
            f = ids[f]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        result.append(Part(name, mat, x, f, uv, w, n, color))
    return result


def primitive(asset, parts, mat, shapes=None, targets=()):
    x = np.concatenate([p.xyz for p in parts]) * 0.001
    n = unit(np.concatenate([p.normals for p in parts]))
    uv = np.concatenate([p.uv for p in parts])
    weights = np.concatenate([p.weights for p in parts])
    max_influences = np.count_nonzero(weights > 1e-7, axis=1).max()
    slots = 8 if max_influences > 4 else 4
    js = np.argsort(-weights, axis=1, kind="stable")[:, :slots]
    w = np.take_along_axis(weights, js, axis=1)
    if slots == 8:
        rounded = np.array(
            [
                asset.doc["nodes"][joint]["name"].split("_")[1:3] == ["Knee", "Bend"]
                for joint in asset.doc["skins"][0]["joints"]
            ]
        )
        knee_rows = np.any(rounded[js] & (w > 0), axis=1)
        w[~knee_rows, 4:] = 0
        js[~knee_rows, 4:] = 0
    w /= w.sum(1, keepdims=True)
    prior = np.cumsum([0] + [len(p.xyz) for p in parts[:-1]])
    f = np.concatenate([p.faces + offset for p, offset in zip(parts, prior)])
    attrs = dict(
        POSITION=asset.add(x, "VEC3", bounds=True),
        NORMAL=asset.add(n, "VEC3"),
        TEXCOORD_0=asset.add(uv, "VEC2"),
        JOINTS_0=asset.add(js[:, :4], "VEC4", 5123),
        WEIGHTS_0=asset.add(w[:, :4], "VEC4"),
    )
    if slots == 8:
        attrs["JOINTS_1"] = asset.add(js[:, 4:], "VEC4", 5123)
        attrs["WEIGHTS_1"] = asset.add(w[:, 4:], "VEC4")
    if any(p.color is not None for p in parts):
        col = np.concatenate(
            [p.color if p.color is not None else np.ones_like(p.xyz) for p in parts]
        )
        attrs["COLOR_0"] = asset.add(col, "VEC3")
    first_triangle = 0
    components = []
    for p in parts:
        components.append(
            dict(name=p.name, first_triangle=first_triangle, triangles=len(p.faces))
        )
        first_triangle += len(p.faces)
    result = dict(
        attributes=attrs,
        material=mat,
        extras=dict(components=components),
        indices=asset.add(f, "SCALAR", 5123 if len(x) < 65536 else 5125),
    )
    if targets:
        result["targets"] = []
        for name in targets:
            positions, normals = zip(*[
                shapes[name] if part.name == "Sculpted leg sections"
                else (np.zeros_like(part.xyz), np.zeros_like(part.normals))
                for part in parts
            ])
            result["targets"].append(dict(
                POSITION=asset.add(np.concatenate(positions) * 0.001, "VEC3", bounds=True),
                NORMAL=asset.add(np.concatenate(normals), "VEC3"),
            ))
    return result


def compact(asset):
    """Remove replaced Studio buffers and unused material images, keeping animation tracks intact."""
    d = asset.doc
    used = set()
    for mesh in d["meshes"]:
        for p in mesh["primitives"]:
            used.add(p["material"])
    materials = sorted(used)
    matmap = {v: k for k, v in enumerate(materials)}
    for mesh in d["meshes"]:
        for p in mesh["primitives"]:
            p["material"] = matmap[p["material"]]
    d["materials"] = [d["materials"][v] for v in materials]
    slots = []
    for mat in d["materials"]:
        for owner in [mat, mat["pbrMetallicRoughness"]]:
            slots.extend(
                val
                for key, val in owner.items()
                if key.endswith("Texture") and isinstance(val, dict)
            )
    textures = sorted({slot["index"] for slot in slots})
    texmap = {v: k for k, v in enumerate(textures)}
    for slot in slots:
        slot["index"] = texmap[slot["index"]]
    d["textures"] = [d["textures"][v] for v in textures]
    sources = sorted({tex["source"] for tex in d["textures"]})
    imgmap = {v: k for k, v in enumerate(sources)}
    for tex in d["textures"]:
        tex["source"] = imgmap[tex["source"]]
    d["images"] = [d["images"][v] for v in sources]
    refs = []
    for mesh in d["meshes"]:
        for p in mesh["primitives"]:
            refs.append((p, "indices"))
            refs.extend((p["attributes"], k) for k in p["attributes"])
            for target in p.get("targets", []):
                refs.extend((target, k) for k in target)
    refs.extend((s, "inverseBindMatrices") for s in d["skins"])
    for clip in d["animations"]:
        for sampler in clip["samplers"]:
            refs.extend([(sampler, "input"), (sampler, "output")])
    indices = sorted({v[k] for v, k in refs})
    amap = {v: k for k, v in enumerate(indices)}
    for v, k in refs:
        v[k] = amap[v[k]]
    d["accessors"] = [d["accessors"][v] for v in indices]
    items = d["accessors"] + d["images"]
    views = sorted({i["bufferView"] for i in items})
    vmap = {v: k for k, v in enumerate(views)}
    for i in items:
        i["bufferView"] = vmap[i["bufferView"]]
    binary = bytearray()
    spec = []
    for index in views:
        old = d["bufferViews"][index]
        binary.extend(bytes(-len(binary) % 4))
        spec.append(dict(old, byteOffset=len(binary)))
        off = old.get("byteOffset", 0)
        binary.extend(asset.binary[off : off + old["byteLength"]])
    d["bufferViews"] = spec
    asset.binary = binary


def build(lod, path=None):
    level = LEVELS[lod]
    path = path or (
        PROJECT / "art/phase11/lciay_full_master.glb"
        if level == 3
        else PROJECT / "assets/hd" / f"lciay_full_{lod}.glb"
    )
    asset = CharacterFile(
        PROJECT
        / (
            "art/phase11/lciay_hands_study.glb"
            if level == 3
            else "assets/hd/lciay_hands.glb"
        )
    )
    hinges = add_hinges(asset)
    s = StudioSurface(asset)
    leg_cage = LegCage(asset, s)
    original = appearance(asset, [512, 1024, 2048, 2048][level], s)
    d = asset.doc
    lookup = {"atlas": 0, "hand": 3, "nail": 4}
    hair_mat = copy.deepcopy(d["materials"][0])
    hair_mat.update(name="Lciay chestnut hair", alphaMode="MASK", alphaCutoff=0.48)
    for tag in ("alphaMode", "alphaCutoff"):
        d["materials"][0].pop(tag, None)
    pumps_mat = copy.deepcopy(d["materials"][0])
    pumps_mat["name"] = "Lciay calfskin pumps"
    for key, mat in [
        ("hair", hair_mat),
        ("leather", pumps_mat),
        ("trim", material("Skin and tailoring detail", rough=0.55)),
        ("metal", material("Raised brass fittings", rough=0.32, metal=0.76)),
    ]:
        lookup[key] = len(d["materials"])
        d["materials"].append(mat)

    layers = defaultdict(list)
    knee_shapes = {}
    layers["Hands"].extend(read_hands(asset, level, s.nj))
    div = [1, 1, 2, 4][level]
    for name in s.tags:
        detail = (
            [1, 2, 3, 5][level]
            if name in ("face", "mouth", "eyes", "crown", "band", "visor")
            else div
        )
        if name in ("crown", "band", "visor"):
            detail = [1, 2, 5, 7][level]
        if name == "old_pumps":
            detail = [1, 2, 4, 6][level]
        if name == "shorts":
            detail = 7
        part = (
            split_sections(s, level, detail, leg_cage)
            if name == "legs"
            else s.retopology(name, detail)
        )
        if name == "legs":
            blend_knee_weights(part, hinges)
            knee_shapes = fit_patella_contour(part, hinges)
            layers["Skin"].append(part)
        elif name == "waist":
            abdomen, striped = separate_waist(part, level)
            layers["Skin"].append(abdomen)
            layers["Uniform"].append(striped)
            if level >= 2:
                layers["Skin"].append(inner_body(striped, striped.name))
            layers["Uniform"].extend(garment_return(striped, striped.name, level))
        elif name in ("jacket", "collar", "sleeves", "shorts", "hem"):
            if name == "sleeves":
                cut_rings(part, level, hinges)
                fit_hinge_weights(part, hinges)
            if name == "shorts":
                fit_shorts(part)
            if level >= 2:
                layers["Skin"].append(inner_body(part, name))
            if name == "shorts":
                ease_shorts_cuff(part)
            if name in ("jacket", "hem"):
                upper, part = separate_chest(part)
                if upper is not None:
                    layers["Uniform"].append(upper)
            layers["Uniform"].append(part)
            if name == "shorts" and level:
                layers["Uniform"].append(shorts_edge(part))
            if name in ("jacket", "collar", "sleeves", "shorts"):
                layers["Uniform"].extend(garment_return(part, name, level))
        elif name == "face":
            for face in facial_parts(part, s, level):
                layers[
                    {"Upper lip": "UpperLip", "Lower lip": "LowerLip"}.get(
                        face.name, "Face"
                    )
                ].append(face)
        elif name == "eyes":
            left, right = _partition(part, part.xyz[:, 0], "Left eye", "Right eye")
            layers["Eyes_L"].append(left)
            layers["Eyes_R"].append(right)
        elif name == "old_pumps":
            part.mat = "leather"
            layers["Footwear"].append(part)
            layers["Footwear"].extend(shoe_toplines(s, level))
        elif name == "hair":
            part.mat = "hair"
            layers["Hair"].append(part)
        else:
            group = (
                "Headwear"
                if name in ("crown", "band", "visor")
                else "Face"
                if name in ("nostril", "mouth")
                else "Skin"
            )
            layers[group].append(part)

    layers["Headwear"].extend(cap_badge(s, level, original))
    if level:
        layers["Brows"].extend(brows(s, level))
        for p in eyes(s, level):
            group = "Eyelashes" if "lash" in p.name.lower() else "Face"
            layers[group].append(p)
        for p in trimmed_uniform(s, level, original):
            if p.name.startswith(
                (
                    "Cuff button",
                    "Embossed jacket button",
                    "Waistband fastening",
                    "Cotton belt keeper",
                    "Raised shoulder board",
                    "Shoulder board fastener",
                )
            ):
                layers["Uniform"].append(p)

    finish_underbody(layers["Skin"])
    smooth_upper_body(layers["Skin"])
    meshnode = next(i for i, n in enumerate(d["nodes"]) if n.get("mesh") == 0)
    geo = d["nodes"][meshnode]
    del geo["mesh"], geo["skin"]
    geo.update(name="Lciay editable layers", children=[])
    d["meshes"] = []
    parts = []
    for layer, pieces in layers.items():
        by_mesh = defaultdict(list)
        for p in pieces:
            if p is None:
                continue
            tri = p.xyz[p.faces] * 0.001
            area = np.linalg.norm(
                np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1
            )
            p.faces = p.faces[area > 1e-12]
            if not len(p.faces):
                continue
            by_mesh[layer + " - " + p.name if level == 3 else layer].append(p)
            parts.append(p)
        for name, components in by_mesh.items():
            by_mat = defaultdict(list)
            for p in components:
                by_mat[p.mat].append(p)
            targets = list(knee_shapes) if any(
                p.name == "Sculpted leg sections" for p in components
            ) else []
            primitives = [
                primitive(asset, items, lookup[key], knee_shapes, targets)
                for key, items in by_mat.items()
            ]
            geo["children"].append(len(d["nodes"]))
            d["nodes"].append(dict(name=name, mesh=len(d["meshes"]), skin=0))
            mesh = dict(name=name, primitives=primitives)
            if targets:
                mesh.update(weights=[0.0] * len(targets), extras={"targetNames": targets})
            d["meshes"].append(mesh)
    d["asset"]["generator"] = "CSCS Lciay original and articulated hands rework"
    d["asset"]["extras"] = dict(
        detail=lod,
        units="metres",
        source="Original Lciay Studio surfaces, portrait pigment and phase 11 articulated hands",
    )
    compact(asset)
    path.parent.mkdir(parents=True, exist_ok=True)
    staged = path.with_suffix(".building")
    gltf_write(staged, d, asset.binary)
    staged.replace(path)
    print(
        lod,
        path,
        sum(len(p.faces) for p in parts),
        "triangles;",
        len(d["meshes"]),
        "meshes;",
        len(d["materials"]),
        "materials;",
        len(d["animations"]),
        "clips",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lod", nargs="*", help="master near mid far (default is all)")
    args = parser.parse_args()
    for lod in args.lod or LEVELS:
        if lod not in LEVELS:
            parser.error(f"unknown LOD {lod!r}")
        build(lod)
