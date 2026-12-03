"""Reduce the abdomen and match the shorts waist seam without changing height."""

import argparse
from pathlib import Path

import numpy as np

from build_hands import gltf_write
from glb import CharacterFile
from lciay_surface import unit


WAIST = {
    "Abdomen",
    "Striped undershirt",
    "Striped undershirt folded facing",
    "Covered skin - Striped undershirt",
    "shorts",
    "shorts folded facing",
    "Covered skin - shorts",
    "Turned shorts cuffs",
    "Waistband fastening",
    "Cotton belt keeper",
}


def smoothstep(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def inset(points):
    x, y, z = points.T
    height = np.clip((y - 1090) / np.where(y < 1090, 69, 101), -1, 1)
    waist = (1 - height**2) ** 3
    front = smoothstep((z - 5) / 106)
    influence = waist * front
    result = points.copy()
    result[:, 0] -= 0.05 * x * influence
    result[:, 2] -= 26.0 * influence
    result[:, 1] += 5.0 * influence * smoothstep((y - 1035) / 45)
    return result


def adjusted_normals(points, normals):
    axes = np.eye(3) * 0.1
    jacobian = np.stack([
        (inset(points + axis) - inset(points - axis)) / 0.2
        for axis in axes
    ], axis=2)
    return unit(np.linalg.solve(jacobian.transpose(0, 2, 1), normals[..., None])[..., 0])


def patch(model):
    changed = {}
    for mesh in model.doc["meshes"]:
        for primitive in mesh["primitives"]:
            components = primitive.get("extras", {}).get("components", [])
            if not components:
                continue
            faces = model.read(primitive["indices"]).reshape(-1, 3)
            attrs = primitive["attributes"]
            waist_faces = []
            for component in components:
                if component["name"] in WAIST:
                    start = component["first_triangle"]
                    waist_faces.append(faces[start:start + component["triangles"]])
            if not waist_faces:
                continue
            ids = np.unique(np.concatenate(waist_faces))
            positions = model.read(attrs["POSITION"])
            normals = model.read(attrs["NORMAL"])
            original = positions[ids].astype(float) * 1000
            moved = inset(original)
            active = np.any(moved != original, axis=1)
            affected = ids[active]
            positions[affected] = moved[active] / 1000
            normals[affected] = adjusted_normals(original[active], normals[affected])
            changed[attrs["POSITION"]] = positions
            changed[attrs["NORMAL"]] = normals

    for accessor, values in changed.items():
        spec = model.doc["accessors"][accessor]
        view = model.doc["bufferViews"][spec["bufferView"]]
        offset = view.get("byteOffset", 0)
        model.binary[offset:offset + values.nbytes] = values.tobytes()
        if "min" in spec:
            spec["min"], spec["max"] = values.min(axis=0).tolist(), values.max(axis=0).tolist()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() == args.source.resolve():
        parser.error("Use a separate output file.")
    model = CharacterFile(args.source)
    patch(model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    staging = args.output.with_suffix(".building")
    gltf_write(staging, model.doc, model.binary)
    staging.replace(args.output)
