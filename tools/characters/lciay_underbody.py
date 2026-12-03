"""Fit a continuous upper-body skin surface inside Lciay's cropped service uniform."""

import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.spatial import cKDTree
from lciay_layers import _partition, _open_edges
from lciay_surface import Part, grid_faces, mesh_normals, unit


def _section_radius(part, height, origin, rays):
    """Intersect a horizontal plane and sample the resulting segments along radial rays."""
    tri = part.xyz[part.faces]
    active = (tri[:, :, 1].min(1) <= height) & (tri[:, :, 1].max(1) > height)
    tri = tri[active]
    if not len(tri):
        return np.full(len(rays), np.nan), np.zeros((len(rays), part.weights.shape[1]))
    a = tri
    b = np.roll(tri, -1, axis=1)
    crossed = (a[:, :, 1] > height) != (b[:, :, 1] > height)
    t = (height - a[:, :, 1][crossed]) / (b[:, :, 1][crossed] - a[:, :, 1][crossed])
    points = (a[crossed] + t[:, None] * (b[crossed] - a[crossed])).reshape(-1, 2, 3)[
        :, :, [0, 2]
    ] - origin
    p = points[:, 0]
    step = points[:, 1] - p

    def cross(x, y):
        return x[..., 0] * y[..., 1] - x[..., 1] * y[..., 0]

    denom = cross(rays[:, None], step[None])
    safe = np.where(abs(denom) > 1e-8, denom, 1.0)
    r = cross(p, step)[None] / safe
    span = cross(p[None], rays[:, None]) / safe
    valid = (abs(denom) > 1e-8) & (span >= -1e-6) & (span <= 1.000001) & (r > 0)
    r = np.where(valid, r, -np.inf)
    hit = r.argmax(1)
    rows = np.arange(len(rays))
    radius = r[rows, hit]
    source = part.weights[part.faces[active]]
    ends = (
        source[crossed]
        + t[:, None] * (np.roll(source, -1, axis=1)[crossed] - source[crossed])
    ).reshape(-1, 2, source.shape[-1])
    weights = ends[hit, 0] + span[rows, hit, None] * (ends[hit, 1] - ends[hit, 0])
    weights[~np.isfinite(radius)] = 0
    return np.where(np.isfinite(radius), radius, np.nan), weights


def _join_rings(a, b):
    """Stitch one clipped polygonal boundary to a uniformly sampled circular row."""
    i = j = 0
    n = len(a)
    m = len(b)
    tri = []
    # Both rings are sorted from the same angle; their final segment crosses 2π.
    a = np.r_[a, a[0] + 2 * np.pi]
    b = np.r_[b, b[0] + 2 * np.pi]
    while i < n or j < m:
        if j == m or (i < n and a[i + 1] < b[j + 1]):
            tri.append([i % n, (i + 1) % n, n + j % m])
            i += 1
        else:
            tri.append([i % n, n + (j + 1) % m, n + j % m])
            j += 1
    return np.asarray(tri)


def smooth_upper_body(pieces):
    """Replace overlapping hidden torso panels while retaining the original exposed skin."""
    names = [
        "Covered skin - " + n for n in ["Striped undershirt", "jacket", "hem", "collar"]
    ]
    original = {p.name: p for p in pieces}
    if not all(n in original for n in [*names, "neck"]):
        return
    shirt, jacket, hem, collar = [original[n] for n in names]
    neck = original["neck"]
    # At this height the original undershirt is a single, complete closed section.
    # The abdomen ends below it. At the top the new fitting surface sits inside the complete neck.
    y0 = 1192.4
    heights = np.linspace(y0, 1535.2, 64)
    below, _ = _partition(shirt, y0 - shirt.xyz[:, 1], shirt.name, "upper")
    cut = np.flatnonzero(np.isclose(below.xyz[:, 1], y0, atol=1e-5, rtol=0))
    _, ix = np.unique(np.round(below.xyz[cut], 4), axis=0, return_index=True)
    cut = cut[ix]
    centers = np.interp(heights, [y0, 1280, 1390, 1470, 1535.2], [65, 62, 45, 26, 46])
    angles = np.linspace(0, 2 * np.pi, 76, endpoint=False)
    rays = np.c_[np.sin(angles), np.cos(angles)]

    def sample(part):
        samples = [
            _section_radius(part, y, np.array([-0.12, z]), rays)
            for y, z in zip(heights, centers)
        ]
        return tuple(np.stack(items) for items in zip(*samples))

    shell, shell_weights = sample(jacket)
    stripes, stripe_weights = sample(shirt)
    neckline, neck_weights = sample(neck)
    collar_radius, collar_weights = sample(collar)
    hem_radius, hem_weights = sample(hem)
    facings = np.fmax(collar_radius, hem_radius)
    # Where the composite cage ends at a sleeve opening, interpolate between the two armhole edges.
    proxy = np.where(np.isfinite(shell), shell, facings)
    proxy = np.where(np.isfinite(stripes), np.fmin(proxy, stripes), proxy)
    proxy = np.where(np.isfinite(neckline), neckline, proxy)
    for row in proxy:
        valid = np.isfinite(row)
        row[~valid] = np.interp(
            angles[~valid], angles[valid], row[valid], period=2 * np.pi
        )
    # Reconstruct the rib-to-waist transition from the two intact sections. This removes the
    # old hem's extra surfaces and discontinuous shelf in the 1230–1270 mm interval.
    bridge = (heights > 1206) & (heights < 1298)
    knots = (heights <= 1206) | ((heights >= 1298) & (heights < 1323))
    radii = proxy.copy()
    radii[bridge] = PchipInterpolator(heights[knots], proxy[knots], axis=0)(
        heights[bridge]
    )
    radii = gaussian_filter(radii, (1.30, 0.96), mode=("nearest", "wrap")) - 0.60
    # This is a fitting shell inside the original visible clothing and neck, including where
    # their coverage overlaps. It never substitutes its own surface for the exposed chest.
    cap = np.fmin(shell, stripes)
    radii = np.where(np.isfinite(cap), np.minimum(radii, cap + 0.45), radii)
    radii = np.where(np.isfinite(neckline), np.minimum(radii, neckline - 0.82), radii)
    # The underside of the standing collar comes close to the bare neck along its two sides.
    # Retain the cloth clearance at this short arc without moving the actual exposed neckline.
    radii -= (
        3.8
        * np.exp(-(((heights[:, None] - 1513.0) / 18.5) ** 2))
        * np.sin(angles[None, :]) ** 4
    )
    # The reconstructed skin and the tailored jacket distribute the spine and clavicle
    # weights over different triangles. Leave room for that shearing during aiming/reload.
    x_offset = np.abs(radii * rays[None, :, 0])
    outer = np.clip((x_offset - 60) / 38, 0, 1)
    radii -= 2.05 + 3.3 * outer * np.exp(-(((heights[:, None] - 1410) / 79.0) ** 2))
    cap_blend = np.clip((heights - y0) / 13, 0, 1)[:, None]
    radii = proxy * (1 - cap_blend) + radii * cap_blend
    x = radii * rays[None, :, 0] - 0.12
    z = radii * rays[None, :, 1] + centers[:, None]
    yy = np.broadcast_to(heights[:, None], x.shape)
    lattice = np.stack([x, yy, z], axis=-1)[1:].reshape(-1, 3)
    base = below.xyz[cut]
    bound_angles = np.mod(
        np.arctan2(base[:, 0] + 0.12, base[:, 2] - centers[0]), 2 * np.pi
    )
    order = np.argsort(bound_angles)
    cut = cut[order]
    base = base[order]
    pos = np.vstack([base, lattice])
    nbase = len(base)
    f = np.vstack(
        [
            _join_rings(bound_angles[order], angles),
            grid_faces(len(heights) - 1, len(angles), True) + nbase,
        ]
    )
    radial = unit(
        np.c_[
            pos[:, 0] + 0.12,
            np.zeros(len(pos)),
            pos[:, 2] - np.interp(pos[:, 1], heights, centers),
        ]
    )
    # Shade the continuous surface from its anatomical sections, suppressing the residual
    # relief of the underlying old fabric. Position constraints still determine its clearance.
    normals = mesh_normals(pos, f, radial)
    stencil = gaussian_filter(radii, (2.05, 1.32), mode=("nearest", "wrap"))
    coords = np.stack(
        [
            stencil * rays[None, :, 0] - 0.12,
            yy,
            stencil * rays[None, :, 1] + centers[:, None],
        ],
        axis=2,
    )
    dtheta = np.roll(coords, -1, axis=1) - np.roll(coords, 1, axis=1)
    dh = np.gradient(coords, axis=0)
    normal_grid = unit(np.cross(dtheta, dh))
    normals[nbase:] = normal_grid[1:].reshape(-1, 3)
    periodic = np.r_[angles, 2 * np.pi]

    def field(grid):
        return RegularGridInterpolator(
            (heights, periodic),
            np.concatenate([grid, grid[:, :1]], axis=1),
            bounds_error=False,
            fill_value=None,
        )

    radius_at = field(radii)
    normal_at = field(normal_grid)

    def cylindrical(points):
        height = points[:, 1].clip(heights[0], heights[-1])
        center = np.interp(height, heights, centers)
        xz = points[:, [0, 2]] - np.c_[np.full(len(center), -0.12), center]
        angle = np.mod(np.arctan2(xz[:, 0], xz[:, 1]), 2 * np.pi)
        return np.c_[height, angle], xz, center

    def smooth(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)

    def edge_samples(part):
        seg = part.xyz[_open_edges(part)]
        return (
            seg[:, 0, None, :]
            + np.linspace(0, 1, 8)[None, :, None] * (seg[:, 1] - seg[:, 0])[:, None, :]
        ).reshape(-1, 3)

    # Preserve the sleeve socket's measured original loop and its weights. A short annular
    # shoulder patch fades into the thorax, including around the back of the deltoid.
    sleeves = original["Covered skin - sleeves"]
    socket = edge_samples(sleeves)
    socket = socket[socket[:, 1] > 1325]
    armhole = cKDTree(socket)
    width = 47.0
    distance = armhole.query(jacket.xyz)[0]
    shoulder, _ = _partition(
        jacket, width - distance, "Covered skin - shoulder sockets", "covered chest"
    )
    if shoulder is not None:
        params, xz, center = cylindrical(shoulder.xyz)
        distance = armhole.query(shoulder.xyz)[0]
        outer = smooth((width - distance) / 24.0)
        rfit = radius_at(params) - 1.20
        fit = unit(xz) * rfit[:, None] + np.c_[np.full(len(center), -0.12), center]
        shoulder.xyz[:, [0, 2]] = fit + (shoulder.xyz[:, [0, 2]] - fit) * outer[:, None]
        nr = normal_at(params)
        final_xz = shoulder.xyz[:, [0, 2]] - np.c_[np.full(len(center), -0.12), center]
        separation = np.linalg.norm(final_xz, axis=1) - radius_at(params)
        visible = np.maximum(smooth((9 - distance) / 7), smooth(separation / 4.0))
        shoulder.normals = unit(
            nr + (shoulder.normals - nr) * (outer * visible)[:, None]
        )
    # Only the normal at the perimeter of the bare V needs to cross into the new skin.
    # Its original vertices, UVs, pigment and bone weights remain intact.
    border = edge_samples(neck)
    border = border[border[:, 1] < 1535]
    d = cKDTree(border).query(neck.xyz)[0]
    blend = smooth((22 - d) / 20) * smooth((1535 - neck.xyz[:, 1]) / 13)
    nr = normal_at(cylindrical(neck.xyz)[0])
    neck.normals = unit(neck.normals + (nr - neck.normals) * blend[:, None])
    # Interpolate the authentic torso, clavicle and shoulder skin weights symmetrically from rest space.
    drivers = [shirt, jacket, collar, neck]
    geos = np.concatenate([p.xyz for p in drivers])
    wsrc = np.concatenate([p.weights for p in drivers])
    ds, idx = cKDTree(geos).query(lattice, k=12)
    coef = 1 / (1 + ds**2)
    coef /= coef.sum(1, keepdims=True)
    fitted_weights = np.einsum("nk,nkj->nj", coef, wsrc[idx]).reshape(
        len(heights) - 1, len(angles), -1
    )
    # Transfer from the barycentric point on the clothing triangle above the fitting
    # surface. The outer jacket and the skin then follow the same shoulder and spine bones.
    continuous_weights = fitted_weights.copy()
    for radii_src, source_weights in [
        (hem_radius, hem_weights),
        (collar_radius, collar_weights),
        (stripes, stripe_weights),
        (neckline, neck_weights),
        (shell, shell_weights),
    ]:
        available = np.isfinite(radii_src[1:])
        fitted_weights[available] = source_weights[1:][available]
    # A small share of the underlying seam's literal weights follows the coat without
    # reproducing its rigid bone changes in the continuous skin.
    fitted_weights = continuous_weights * 0.94 + fitted_weights * 0.06
    weights = np.vstack([below.weights[cut], fitted_weights.reshape(len(lattice), -1)])

    # The two sleeve fronts sweep across this recess when the arms cross for a reload.
    # Keep the skin weights tied to the original outer reference while creating clearance.
    def movement_clearance(points):
        height = points[:, 1]
        xx = np.abs(points[:, 0])
        inset = 8.0 * np.exp(
            -(((xx - 91.0) / 32.0) ** 2) - ((height - 1412.0) / 68.0) ** 2
        )
        inset += 6.0 * np.exp(
            -(((xx - 35.0) / 18.0) ** 2) - ((height - 1524.0) / 20.0) ** 2
        )
        direction = unit(
            np.c_[
                points[:, 0] + 0.12, points[:, 2] - np.interp(height, heights, centers)
            ]
        )
        return direction * inset[:, None]

    clearance = movement_clearance(lattice)
    pos[nbase:, 0] -= clearance[:, 0]
    pos[nbase:, 2] -= clearance[:, 1]
    if shoulder is not None:
        clearance = movement_clearance(shoulder.xyz) * (1 - outer[:, None])
        shoulder.xyz[:, 0] -= clearance[:, 0]
        shoulder.xyz[:, 2] -= clearance[:, 1]
    uv = (
        np.c_[
            55 + 4 * np.sin(pos[:, 0] / 73) + 2 * np.sin(pos[:, 2] / 43),
            215 + 4 * np.sin(pos[:, 1] / 67),
        ]
        / 512
    )
    uv[:nbase] = below.uv[cut]
    normals[:nbase] = unit(normals[:nbase] + below.normals[cut])
    below.normals[cut] = normals[:nbase]
    # Keep the original armhole open. A continuous cylinder across its interior can lie
    # inside the sleeve at rest but escape the jacket as soon as the upper arm rotates.
    lateral = np.abs(rays[None, :, 0]) > 0.62
    opening = (
        (~np.isfinite(shell))
        & lateral
        & (heights[:, None] > 1340)
        & (heights[:, None] < 1488)
    )
    opening = maximum_filter(
        opening.astype(np.uint8), size=(3, 3), mode=("nearest", "wrap")
    ).astype(bool)
    clipped = np.r_[np.zeros(nbase, bool), opening[1:].ravel()]
    distance = armhole.query(pos)[0]
    pocket = (distance < 15.0) & (abs(pos[:, 0]) > 88.0) & (pos[:, 1] > 1340.0)
    socket_region = (
        (abs(pos[:, 0]) > 104.0) & (pos[:, 1] < 1460.0) & (pos[:, 1] > 1350.0)
    )
    f = f[~np.any(((clipped | pocket) & socket_region)[f], axis=1)]
    torso = Part("Covered skin - fitted torso", "atlas", pos, f, uv, weights, normals)
    pieces[:] = [p for p in pieces if p.name not in names] + [below, torso]
    if shoulder is not None:
        pieces.append(shoulder)
