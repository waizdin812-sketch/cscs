"""Fit animation poses to the actual project p_ meshes in character wrist space."""

from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from glb import CharacterFile
from hand import unit
from support_arm import carbine_wrist

SAMPLES = {
    "carbine": "m4a1",
    "onehanded": "deagle",
    "dualpistols": "elite",
    "knife": "knife",
    "rifle": "awp",
    "ak47": "ak47",
    "mp5": "mp5navy",
    "shotgun": "m3",
    "m249": "m249",
}
DIGIT_AXIS = np.array([0.0, 1.0, 0.0])
THUMB_AXIS = unit(np.array([-0.22, 0.62, 0.78]))


def global_pose(asset, clip=None, named_pose=None):
    """Studio sequence frame zero, with the same named-bone transfer as HeldModel."""
    nodes = asset.doc["nodes"]
    channels = {}
    if clip:
        seq = next(a for a in asset.doc["animations"] if a["name"] == clip)
        for channel in seq["channels"]:
            target = channel["target"]
            sample = seq["samplers"][channel["sampler"]]
            channels[target["node"], target["path"]] = asset.read(sample["output"])[0]
    transforms = {}

    def visit(idx, parent):
        node = nodes[idx]
        m = np.eye(4)
        m[:3, :3] = Rotation.from_quat(
            channels.get((idx, "rotation"), node.get("rotation", [0, 0, 0, 1]))
        ).as_matrix()
        m[:3, 3] = channels.get(
            (idx, "translation"), node.get("translation", [0, 0, 0])
        )
        world = parent @ m
        name = node.get("name", "")
        if named_pose and name in named_pose:
            world = named_pose[name]
        transforms[name] = world
        for child in node.get("children", []):
            visit(child, world)

    visit(0, np.eye(4))
    return transforms


def weapon_triangles(body, weapon, clip, side):
    owner = global_pose(body, "ref_aim_" + clip)
    nodes = weapon.doc["nodes"]
    held = global_pose(weapon, named_pose=owner)
    skin = weapon.doc["skins"][0]
    inverse = (
        weapon.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    )
    wrist = np.linalg.inv(owner["Bip01 " + side + " Hand"])
    matrices = np.array(
        [wrist @ held[nodes[n]["name"]] @ b for n, b in zip(skin["joints"], inverse)]
    )
    triangles = []
    for primitive in weapon.doc["meshes"][0]["primitives"]:
        attr = primitive["attributes"]
        p = weapon.read(attr["POSITION"])
        bones = weapon.read(attr["JOINTS_0"])[:, 0]
        m = matrices[bones]
        p = (np.einsum("ijk,ik->ij", m[:, :3, :3], p) + m[:, :3, 3]) * 1000
        if side == "R":
            p[:, 1] *= -1
        triangles.extend(p[weapon.read(primitive["indices"]).reshape(-1, 3)])
    return np.array(triangles)


class Surface:
    """Sample closed sections of the held mesh; outside samples retain their clearance."""

    step = 2.0

    def __init__(self, triangles):
        # Include the entire object when filling; cropping at the wrist first would open the hull.
        self.low = np.floor(triangles.min(axis=(0, 1)) / self.step) * self.step - 8
        high = triangles.max(axis=(0, 1)) + 8
        shape = np.ceil((high - self.low) / self.step).astype(int) + 1
        shell = np.zeros(shape, dtype=bool)
        for a, b, c in triangles:
            if np.linalg.norm(np.cross(b - a, c - a)) < 0.01:
                continue
            steps = max(
                1,
                int(
                    np.ceil(
                        max(
                            np.linalg.norm(b - a),
                            np.linalg.norm(c - a),
                            np.linalg.norm(c - b),
                        )
                        / 1.1
                    )
                ),
            )
            u, v = np.tril_indices(steps + 1)
            pts = a + ((u - v)[:, None] * (b - a) + v[:, None] * (c - a)) / steps
            ids = np.rint((pts - self.low) / self.step).astype(int)
            shell[tuple(ids.T)] = True
        solid = (
            ndimage.binary_fill_holes(ndimage.binary_closing(shell, iterations=1))
            | shell
        )
        self.field = (
            (
                ndimage.distance_transform_edt(~solid)
                - ndimage.distance_transform_edt(solid)
            )
            * self.step
        ).astype("f4")

    def __call__(self, p):
        coords = (np.asarray(p) - self.low) / self.step
        clipped = np.clip(coords, 0, np.array(self.field.shape) - 1)
        return ndimage.map_coordinates(
            self.field, clipped.T, order=1, mode="nearest"
        ) + self.step * np.linalg.norm(coords - clipped, axis=1)


def fit(hand, surface, prior, support=False, grasp=False):
    """Pose in canonical left-wrist coordinates, in degrees. One palm and fifteen joint rotations."""
    prior = np.array(prior, float)
    piv = np.stack([hand.pivots[i] for i in range(5)])
    axes = np.array([DIGIT_AXIS] * 4 + [THUMB_AXIS])
    # Evaluate three pads per digit and the thenar/hypothenar regions.
    tips = np.stack([p[2] + (p[2] - p[1]) * 0.92 for p in piv])
    samples = np.stack(
        [piv[:, 0] * 0.16 + piv[:, 1] * 0.84, piv[:, 1] * 0.2 + piv[:, 2] * 0.8, tips],
        axis=1,
    )
    radii = np.array([9.0, 9.3, 8.7, 7.0, 10.5])[:, None] * np.array([0.92, 0.78, 0.62])
    palm = np.array([[74, -21, -10], [83, 19, -9], [101, -12, -8]])

    def evaluate(x):
        bend = x[11:].reshape(5, 3)
        palm_rotation = Rotation.from_rotvec(np.deg2rad(x[:3])).as_matrix()
        # Local phalanges flex sequentially about parent-space pivots.
        coords = samples.copy()
        for j in reversed(range(3)):
            matrices = Rotation.from_rotvec(
                np.deg2rad(bend[:, j, None]) * axes
            ).as_matrix()
            if j == 0:
                matrices = (
                    Rotation.from_euler("z", x[6:11], degrees=True).as_matrix()
                    @ matrices
                )
            coords[:, j:] = (
                np.einsum("ijk,ilk->ilj", matrices, coords[:, j:] - piv[:, j, None])
                + piv[:, j, None]
            )
        origin = np.array([32.0, 3.0, 3.0])
        shape = (
            (np.vstack([coords.reshape(-1, 3), palm]) - origin) @ palm_rotation.T
            + origin
            + x[3:6]
        )
        d = surface(shape)
        return d[:15].reshape(5, 3) - radii, d[15:]

    def residual(x):
        clearance, palm_dist = evaluate(x)
        # Contact is stronger at the fingertip. Penalise penetration on every pad.
        contact = clearance * np.array([0.31, 0.62, 1.15])
        contact[[0, 4], -1] *= 1.55 if grasp else 1
        curl = x[11:].reshape(5, 3)
        return np.r_[
            np.diff(curl[:4], axis=0).ravel() * (0.22 if support else 0),
            (curl[:4, 2] - 0.72 * curl[:4, 1]) * (0.17 if support else 0),
            contact.ravel(),
            np.minimum(clearance + 1, 0).ravel() * 1.8,
            palm_dist * 0.48,
            np.minimum(palm_dist + 2, 0) * 1.8,
            x[:3] * (0.21 if grasp else 0.30),
            x[3:6] * 0.46,
            x[6:11] * [0.36, 0.36, 0.36, 0.36, 0.22],
            (x[11:] - prior.ravel()) * 0.15,
        ]

    x0 = np.r_[np.zeros(11), prior.ravel()]

    # Central differences span a fraction of a voxel even at zero degrees.
    def jac(x):
        step = 0.5
        return np.stack(
            [
                (residual(x + row) - residual(x - row)) / (2 * step)
                for row in np.eye(len(x)) * step
            ],
            axis=1,
        )

    mins = np.tile([3, 4, 3], (5, 1))
    maxs = np.tile([90, 100, 80], (5, 1))
    mins[4] = [-42, -8, 0]
    mins[0, 0] = -14
    result = least_squares(
        residual,
        x0,
        jac=jac,
        bounds=(
            np.r_[[-32, -42, -35], [-18] * 3, [-20] * 4, -55, mins.ravel()],
            np.r_[[32, 42, 35], [18] * 3, [20] * 4, 60, maxs.ravel()],
        ),
        max_nfev=65,
    )
    before = evaluate(x0)[0][:, -1]
    after = evaluate(result.x)[0][:, -1]
    return dict(
        palm=result.x[:3].tolist(),
        shift=result.x[3:6].tolist(),
        splay=result.x[6:11].tolist(),
        bend=result.x[11:].reshape(5, 3).tolist(),
    ), np.stack([before, after])


def calibrate(asset, hand, directory, default_pose, families=SAMPLES):
    profiles = {}
    for clip in families:
        weapon_id = SAMPLES[clip]
        if not any(a["name"] == "ref_aim_" + clip for a in asset.doc["animations"]):
            continue
        prop = CharacterFile(Path(directory) / (weapon_id + ".glb"))
        for side in ["L", "R"]:
            if side == "L" and clip == "knife":
                continue
            tris = weapon_triangles(asset, prop, clip, side)
            support = clip == "carbine" and side == "L"
            if support:
                owner = global_pose(asset, "ref_aim_" + clip)
                left, right = [owner["Bip01 " + s + " Hand"] for s in ["L", "R"]]
                target = carbine_wrist(tris, left, right)
                wrist_to_target = np.linalg.inv(target) @ left
                tris = tris @ wrist_to_target[:3, :3].T + wrist_to_target[:3, 3] * 1000
            surface = Surface(tris)
            prior = [default_pose("ref_aim_" + clip, i, side) for i in range(5)]
            profile, stats = fit(
                hand, surface, prior, support, side == "R" or clip == "dualpistols"
            )
            if support:
                profile["wrist_in_right"] = (np.linalg.inv(right) @ target).tolist()
            print(
                weapon_id,
                side,
                "distal pad clearances before / after (mm)",
                stats.round(1).tolist(),
                flush=True,
            )
            profiles.setdefault(clip, {})[side] = profile
    return profiles


if __name__ == "__main__":
    import argparse
    import json
    from build_hands import PROJECT, rotations
    from hand import Hand

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role")
    parser.add_argument(
        "output", type=Path, help="Destination for the calibrated shared pose library"
    )
    args = parser.parse_args()
    body = CharacterFile(PROJECT / "assets/catalog/players" / (args.role + ".glb"))
    profiles = calibrate(
        body, Hand(args.role == "gsg9"), PROJECT / "assets/catalog/held", rotations
    )
    target = args.output
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(profiles, indent=2) + "\n")
