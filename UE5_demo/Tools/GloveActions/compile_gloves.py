"""Compile the authored CSCS hand poses and, optionally, the vertex profiles."""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from rig import PROJECT, SAVED, Rig, frame


def vector(values):
    return "{" + ",".join(f"{v:.9f}" if abs(v) > 5e-10 else "0." for v in values) + "}"


def pose_text(rig, shape):
    if shape.shape != (23, 3) or not np.all(np.isfinite(shape)):
        raise ValueError(f"Invalid hand pose for {rig.name}")
    _, rotations = rig.pose(shape)
    # The component already reflects Y. Move the authored rotations into the
    # actual left / right bind bases, with no reflection in the quaternions.
    turns = rig.flip @ rotations[2:] @ rig.flip
    joints = Rotation.from_matrix(turns).as_quat()
    facing = Rotation.from_matrix(frame(shape[1], shape[2])).as_quat()
    rows = ["    {" + vector(shape[0]) + "," + vector(facing) + ",{"]
    for i in range(0, len(joints), 3):
        rows.append("        " + ",".join(vector(v) for v in joints[i:i+3]) + ",")
    rows.append("    }},")
    return "\n".join(rows)


def header(gestures, folder):
    rigs = [[Rig(model, side, folder) for model in range(3)] for side in (1, -1)]
    rows = ["// CSCS knife rig poses, in order: male gloves, grey/red gloves, bare skin.",
            "// Rows below each palm are the thumb, index, middle, ring and little finger."]
    for label, pose in gestures.items():
        if not label.isascii() or not label.isidentifier() or pose["hand"] not in ("R", "L"):
            raise ValueError(f"Invalid pose {label}")
        rows.append("static const FGrip " + label + "[]={")
        for rig in rigs[int(pose["hand"] == "L")]:
            rows.append(pose_text(rig, np.asarray(pose[rig.name[0]], float)))
        rows.append("};")
    return "\n".join(rows) + "\n"


def compile_data(source, inputs, weights=False):
    data = json.loads(source.read_text(encoding="utf-8"))
    files = {Path("Source/Ridge/GlovePoses.inl"): header(data["poses"], inputs).encode("utf-8")}
    if weights:
        from fit_surface import assemble
        examples = {k: np.asarray(v, float) for k, v in data["calibration"].items()}
        for i in (0, 1):
            path = Path(f"Content/RidgeData/Lanwan/Gloves/knife_{i}.weights")
            files[path] = assemble(i, examples, inputs)
    return files


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SAVED, help="Directory exported by the glove editor test")
    parser.add_argument("--poses", type=Path, default=Path(__file__).with_name("poses.json"))
    parser.add_argument("--weights", action="store_true", help="Re-fit skinning and tangent corrections")
    parser.add_argument("--check", action="store_true", help="Compare against the project without writing")
    args = parser.parse_args()
    files = compile_data(args.poses, args.input, args.weights)
    for name, payload in files.items():
        dest = PROJECT / name
        if args.check:
            current = dest.read_bytes()
            if dest.suffix == ".inl":
                current = current.replace(b"\r\n", b"\n")
            if current != payload:
                raise ValueError(f"Generated data differs from {name}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
        print("Checked" if args.check else "Wrote", name, len(payload))


if __name__ == "__main__":
    main()
