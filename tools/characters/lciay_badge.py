"""A single embossed backing for the eagle and wreath on Lciay's officer cap."""

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

from lciay_surface import Part, grid_faces, mesh_normals


# Outline of the black embroidered backing in the original 512-pixel crown
# painting. At its foot the black band continues into adjacent UV islands.
_OUTLINE = np.array(
    [
        [41.6, 450.0, 454.5],
        [42.6, 445.7, 460.3],
        [44.6, 440.8, 465.6],
        [47.6, 436.8, 469.6],
        [51.6, 433.4, 473.4],
        [54.6, 431.9, 474.6],
        [58.6, 432.8, 474.4],
        [62.6, 434.8, 472.4],
        [65.6, 437.0, 470.6],
        [68.6, 438.0, 470.1],
        [71.7, 438.0, 470.2],
        [73.7, 439.6, 469.9],
        [75.6, 443.0, 467.0],
        [76.7, 447.5, 463.5],
    ]
)


def cap_projection(surface, u, v):
    # Use both old charts to recover the position and tilt of the emblem.
    # Fit one UV-to-XY plane, so a new row never snaps to the adjacent chart.
    uu, vv = np.meshgrid([443, 449, 455, 461], [44, 50, 56, 61, 64, 70, 74, 76])
    uv = np.c_[uu.ravel(), vv.ravel()].astype(float)
    crown = uv[:, 1] <= 64
    p = np.empty((len(uv), 3))
    p[crown] = surface.query("crown", uv[crown])[0]
    band_uv = uv[~crown].copy()
    band_uv[:, 0] += 5.4
    band_uv[:, 1] = 82 + 0.84 * (band_uv[:, 1] - 66)
    p[~crown] = surface.query("band", band_uv)[0]
    design = np.c_[uv - [453.5, 60], np.ones(len(uv))]
    coefficients = np.linalg.lstsq(design, p[:, :2], rcond=None)[0]
    # A narrow black edge covers the old embroidery at oblique angles.
    return np.c_[1.025 * (u - 453.5), 1.025 * (v - 60), np.ones(len(u))] @ coefficients


def cap_depth(surface, xy, level):
    # Build the height field from the actual rendered tier, including the
    # rounded crown/band. Intersect a front-facing ray with every face whose
    # XY box overlaps the patch, retaining its foremost hit.
    shells = [
        surface.retopology(name, [1, 2, 3, 5][level]) for name in ("crown", "band")
    ]
    tri = np.concatenate([p.xyz[p.faces] for p in shells])
    tri = tri[
        (tri[:, :, 2].min(1) > 70)
        & (tri[:, :, :2].min(1) <= xy.max(0)).all(1)
        & (tri[:, :, :2].max(1) >= xy.min(0)).all(1)
    ]
    a, b, c = tri.transpose(1, 0, 2)
    plane = np.stack([(b - a)[:, :2], (c - a)[:, :2]], axis=2)
    ok = abs(np.linalg.det(plane)) > 1.0e-6
    a, b, c, plane = a[ok], b[ok], c[ok], plane[ok]
    inverse = np.linalg.inv(plane)
    depth = np.full(len(xy), -np.inf)
    for start in range(0, len(xy), 512):
        q = xy[start : start + 512]
        bary = np.einsum("fij,nfj->nfi", inverse, q[:, None] - a[None, :, :2])
        valid = (bary.min(2) >= -1.0e-6) & (bary.sum(2) <= 1.000001)
        heights = (
            a[:, 2]
            + bary[:, :, 0] * (b[:, 2] - a[:, 2])
            + bary[:, :, 1] * (c[:, 2] - a[:, 2])
        )
        depth[start : start + len(q)] = np.where(valid, heights, -np.inf).max(1)
    return depth


def cap_badge(surface, level, original):
    if level == 0:
        return []
    cols, rows = [(0, 0), (13, 15), (21, 24), (35, 39)][level]
    heights = np.linspace(_OUTLINE[0, 0], _OUTLINE[-1, 0], rows)
    left, right = PchipInterpolator(_OUTLINE[:, 0], _OUTLINE[:, 1:])(heights).T
    u = (left[:, None] + (right - left)[:, None] * np.linspace(0, 1, cols)).ravel()
    v = np.repeat(heights, cols)
    xy = cap_projection(surface, u, v)
    # Bridge the depression where the two cap panels meet with a continuous
    # bent plate. Its depth comes from the original cap on both sides.
    gx = np.arange(np.floor(xy[:, 0].min()) - 4, np.ceil(xy[:, 0].max()) + 5, 1.0)
    gy = np.arange(np.floor(xy[:, 1].min()) - 4, np.ceil(xy[:, 1].max()) + 5, 1.0)
    xx, yy = np.meshgrid(gx, gy)
    depth = cap_depth(surface, np.c_[xx.ravel(), yy.ravel()], level).reshape(xx.shape)
    finite = np.isfinite(depth)
    if not finite.all():
        from scipy.ndimage import distance_transform_edt

        nearest = distance_transform_edt(
            ~finite, return_distances=False, return_indices=True
        )
        depth = depth[tuple(nearest)]
    fitted = gaussian_filter(depth, (4.0, 2.3), mode="nearest")
    fitted += max(0, float((depth - fitted).max())) + 0.72
    z = RegularGridInterpolator((gy, gx), fitted)(xy[:, ::-1])
    rgb = original[:, :, :3].astype(float) / 255
    value = rgb.max(2)
    gilt = np.maximum(rgb[:, :, 0] - rgb[:, :, 2], 0)
    relief = gaussian_filter(0.73 * value + 0.30 * gilt, 0.55)
    z += map_coordinates(relief, [v - 0.5, u - 0.5], order=1, mode="nearest")
    pos = np.c_[xy, z]
    uv = np.c_[u, v] / 512
    face = grid_faces(rows, cols)
    reference = np.broadcast_to([0.0, 0.0, 1.0], pos.shape)
    normal = mesh_normals(pos, face, reference)
    weights = np.repeat(surface.query("crown", [[453, 52]])[3], len(pos), axis=0)
    top = Part("Embroidered eagle and laurel", "atlas", pos, face, uv, weights, normal)

    # The dark selvedge turns under the front face; the side is also opaque
    # when the camera sees the cap in profile.
    grid = np.arange(rows * cols).reshape(rows, cols)
    rim = np.r_[grid[0], grid[1:, -1], grid[-1, -2::-1], grid[-2:0:-1, 0]]
    outer = pos[rim]
    inner = outer.copy()
    inner[:, 2] = RegularGridInterpolator((gy, gx), depth)(xy[rim, ::-1]) - 0.25
    skin = np.vstack([outer, inner])
    faces = grid_faces(2, len(rim), True)
    sideways = np.tile(outer - outer.mean(0), (2, 1))
    sideways[:, 2] = 0
    sides = mesh_normals(skin, faces, sideways)
    edge_uv = np.tile([433.5 / 512, 55.5 / 512], (len(skin), 1))
    edge_weights = np.vstack([weights[rim], weights[rim]])
    return [
        top,
        Part(
            "Black cap badge edging", "atlas", skin, faces, edge_uv, edge_weights, sides
        ),
    ]
