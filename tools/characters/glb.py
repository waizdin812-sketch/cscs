"""Edit the tightly packed accessors produced by the project's Studio converter."""

import json
import struct

import numpy as np

DTYPES = {5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class CharacterFile:
    def __init__(self, path=None):
        if path is None:
            self.doc = dict(
                asset={"version": "2.0"},
                scene=0,
                scenes=[{"nodes": []}],
                nodes=[],
                meshes=[],
                materials=[],
                accessors=[],
                bufferViews=[],
            )
            self.binary = bytearray()
            return
        data = path.read_bytes()
        (length,) = struct.unpack_from("<I", data, 12)
        self.doc = json.loads(data[20 : 20 + length])
        self.binary = bytearray(data[28 + length :])

    def read(self, index):
        spec = self.doc["accessors"][index]
        view = self.doc["bufferViews"][spec["bufferView"]]
        return (
            np.frombuffer(
                self.binary,
                DTYPES[spec["componentType"]],
                spec["count"] * WIDTHS[spec["type"]],
                view.get("byteOffset", 0),
            )
            .copy()
            .reshape(spec["count"], -1)
        )

    def add(self, data, kind, component=5126, bounds=False):
        data = np.asarray(data, dtype=DTYPES[component]).reshape(-1, WIDTHS[kind])
        self.binary.extend(bytes(-len(self.binary) % 4))
        views = self.doc["bufferViews"]
        spec = dict(
            bufferView=len(views), componentType=component, type=kind, count=len(data)
        )
        views.append(
            dict(buffer=0, byteOffset=len(self.binary), byteLength=data.nbytes)
        )
        self.binary.extend(data.tobytes())
        if bounds:
            spec.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        self.doc["accessors"].append(spec)
        return len(self.doc["accessors"]) - 1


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
