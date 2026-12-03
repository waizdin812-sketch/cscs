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
