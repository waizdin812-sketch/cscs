"""Export heel and forefoot support vertices from Lciay's skinned Studio pumps."""

import argparse
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

from glb import CharacterFile


def hull_vertices(points):
    # With a fixed pair of skin weights, every pose maps these vertices by
    # the same affine transformation. A plane can touch their convex hull
    # only at an extreme vertex, including for a flexed left toe.
    centered = points - points.mean(0)
    _, values, basis = np.linalg.svd(centered, full_matrices=False)
    dims = (values > 1.0e-7).sum()
    if dims == 0:
        return [0]
    if dims == 1:
        axis = centered @ basis[0]
        return np.unique([np.argmin(axis), np.argmax(axis)])
    return ConvexHull(centered @ basis[:dims].T).vertices


def samples(path):
    asset = CharacterFile(path)
    d = asset.doc
    skin = d["skins"][0]
    bones = [d["nodes"][i]["name"] for i in skin["joints"]]
    inverse = (
        asset.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    )
    mesh = next(m for m in d["meshes"] if m["name"] == "Footwear - old_pumps")
    result = {}
    for side, sign in [("R", -1), ("L", 1)]:
        foot = bones.index("Bip01 " + side + " Foot")
        toe_name = "Bip01 " + side + " Toe0"
        toe = bones.index(toe_name) if toe_name in bones else -1
        rows = []
        for primitive in mesh["primitives"]:
            a = primitive["attributes"]
            xyz = asset.read(a["POSITION"])
            joints = asset.read(a["JOINTS_0"])
            weights = asset.read(a["WEIGHTS_0"])
            selected = xyz[:, 0] * sign > 0
            toe_weight = np.where(joints == toe, weights, 0).sum(1)
            assert np.allclose(
                (np.where(joints == foot, weights, 0).sum(1) + toe_weight)[selected], 1
            )
            rows.append(np.c_[xyz, toe_weight][selected])
        points = np.unique(np.concatenate(rows).astype(float).round(7), axis=0)
        # The instep arches between the heel post and the ball of the foot.
        # A separate ground probe at each end can straddle a step edge.
        arch = (points[:, 2].min() * 2 + points[:, 2].max()) / 3
        for name, mask in [
            ("heel", points[:, 2] < arch),
            ("sole", points[:, 2] >= arch),
        ]:
            part = points[mask]
            support = []
            for weight in np.unique(part[:, 3]):
                group = part[part[:, 3] == weight]
                support.extend(group[hull_vertices(group[:, :3])])
            kept = np.array(support)
            xyz = kept[:, :3] @ inverse[foot, :3, :3].T + inverse[foot, :3, 3]
            result[side + name] = np.c_[xyz, kept[:, 3]]
            # The two weighted first moments keep the terrain ray centred on
            # the actual moving contact patch even when the front toe rolls.
            low = part[part[:, 1] < part[:, 1].min() + 0.007]
            xyz = low[:, :3] @ inverse[foot, :3, :3].T + inverse[foot, :3, 3]
            result[side + name + "_probe"] = xyz.mean(0)
            result[side + name + "_toe_probe"] = np.r_[
                (xyz * low[:, 3, None]).mean(0), low[:, 3].mean()
            ]
    return result


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "master",
        type=Path,
        default=project / "art/phase11/lciay_full_master.glb",
        nargs="?",
    )
    args = parser.parse_args()
    path = project / "scripts/lciay_pump_supports.gd"
    lines = [
        "extends RefCounted",
        "",
        "# Generated from Footwear - old_pumps by lciay_contact_points.py.",
        "# Vertices are ankle-local metres. Column four is the animated toe weight.",
        "const DATA := {",
    ]
    for group, points in samples(args.master).items():
        if group.endswith("_probe"):
            lines.append(
                f'\t"{group}": Vector{len(points)}('
                + ", ".join(f"{v:.7f}" for v in points)
                + "),"
            )
        else:
            lines.append(f'\t"{group}": [')
            lines.extend(
                "\t\t[" + ", ".join(f"{v:.7f}" for v in row) + "]," for row in points
            )
            lines.append("\t],")
    path.write_text("\n".join(lines + ["}", ""]))
