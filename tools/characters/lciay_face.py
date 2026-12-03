"""Shape and shade Lciay's face on her own Studio geometry and mirrored UV chart."""

import numpy as np
from scipy.ndimage import gaussian_filter


def _bell(x, y):
    return np.exp(-np.minimum(x * x + y * y, 55.0))


def _smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def _displacement(points):
    # Millimetres in bind space. The alar bases, lip parting and brows follow the
    # original character's landmarks, including the slope of her closed mouth.
    x, y, z = points.T
    a = np.sqrt(x * x + 0.12)
    side = x / a
    out = np.zeros_like(points)
    bridge = _bell(x / 6.8, (y - 1598.5) / 17.5)
    sidewall = _bell((a - 9.6) / 4.9, (y - 1595.0) / 10.7)
    tip = _bell(x / 7.2, (y - 1580.2) / 5.6)
    ala = _bell((a - 10.6) / 4.5, (y - 1575.5) / 4.4)
    alar_groove = _bell((a - 14.0 + 0.11 * (y - 1576)) / 2.45, (y - 1577.4) / 4.0)
    out[:, 2] += (
        2.2 * bridge - 0.85 * sidewall + 2.5 * tip + 2.6 * ala - 1.4 * alar_groove
    )
    out[:, 0] += side * (1.15 * ala - 0.35 * sidewall)

    # The nares open down and slightly forwards. Displace along that axis so
    # the nostril has a rim, a recessed vestibule and a separating columella.
    along = (y - 1573.5) * 0.53 + (z - 160.2) * 0.85 + 0.18 * (a - 6.8)
    depth = -(y - 1573.5) * 0.85 + (z - 160.2) * 0.53
    radius = np.sqrt(((a - 6.8) / 3.5) ** 2 + (along / 3.05) ** 2)
    rim = np.exp(-(((radius - 1.06) / 0.31) ** 2))
    hollow = np.exp(-((radius / 0.75) ** 2))
    opening = (0.90 * rim - 2.35 * hollow) * np.exp(-((depth / 5.2) ** 2))
    septum = _bell(x / 2.5, (y - 1571.8) / 3.4)
    out[:, 1] -= 0.85 * opening + 0.55 * septum
    out[:, 2] += 0.53 * opening + 0.66 * septum

    # The upper lip has two peaks and a central tubercle. The lower vermilion
    # has a broader pad and rolls inward above the chin.
    width = _smooth((21.0 - a) / 7.6)
    upper_line = 1557.15 + 2.15 * np.exp(-(((a - 5.3) / 4.0) ** 2)) - 0.083 * a
    lower_line = 1549.55 + 0.016 * a * a
    upper = np.exp(-(((y - upper_line) / 2.45) ** 2)) * width
    lower = np.exp(-(((y - lower_line) / 3.15) ** 2)) * width
    parting = 1554.75 + 0.52 * np.exp(-(((a - 6.7) / 3.8) ** 2)) - 0.036 * a
    slit = np.exp(-(((y - parting) / 1.32) ** 2)) * width
    corner = _bell((a - 19.5) / 3.0, (y - 1554.3) / 2.5)
    columns = _bell((a - (3.8 + 0.12 * (1567 - y))) / 1.95, (y - 1565.4) / 5.7)
    philtrum = _bell(x / 2.55, (y - 1565.6) / 4.8)
    out[:, 2] += 2.1 * upper + 2.35 * lower - 1.15 * slit - 2.0 * corner
    out[:, 2] += 1.05 * columns - 0.70 * philtrum
    out[:, 1] += 0.32 * upper - 0.45 * lower - 0.24 * corner
    out[:, 2] -= 0.95 * _bell(x / 12.8, (y - 1543.45) / 2.8)
    out[:, 2] += 1.05 * _bell(x / 15.2, (y - 1533.0) / 7.2)

    # Broad planes around the eyes and cheekbones, tapering before the orbit.
    # Eyelid rims and the separate eye surface keep their original junction.
    brow_line = 1627.1 + 2.2 * np.exp(-(((a - 26) / 11) ** 2)) - 0.12 * (a - 22)
    brow = _bell((a - 25.5) / 14.4, (y - brow_line) / 4.85)
    brow *= _smooth((y - 1620.2) / 5.7)
    cheek_line = 1594.8 + 0.25 * (a - 32)
    malar = _bell((a - 34.2) / 12.5, (y - cheek_line) / 8.6)
    malar *= _smooth((1606.2 - y) / 6.8)
    cheek_hollow = _bell((a - 38.0) / 11, (y - 1576.4) / 11.5)
    mouth_plane = _bell((a - 21.5 + 0.24 * (y - 1567)) / 4.4, (y - 1567) / 8)
    out[:, 2] += 2.5 * brow + 3.55 * malar - 1.5 * cheek_hollow - 0.75 * mouth_plane
    out[:, 0] += side * (0.95 * malar - 0.36 * cheek_hollow)
    out[:, 1] += 0.40 * malar
    return out * _smooth((z - 103.0) / 22.0)[:, None]


def shape_face(points, normals):
    """Return the sculpted positions and their transported original smooth normals."""
    if len(points) == 0:
        return points, normals
    # Apply the differential of the actual sculpt to the source smooth normals.
    # Using cofactors retains coherent shading on the underside and UV seams.
    step = 0.14
    axes = np.eye(3)
    columns = [
        axis
        + (_displacement(points + step * axis) - _displacement(points - step * axis))
        / (2 * step)
        for axis in axes
    ]
    dx, dy, dz = columns
    n = (
        np.cross(dy, dz) * normals[:, 0, None]
        + np.cross(dz, dx) * normals[:, 1, None]
        + np.cross(dx, dy) * normals[:, 2, None]
    )
    return points + _displacement(points), n / np.maximum(
        np.linalg.norm(n, axis=1, keepdims=True), 1e-8
    )


def finish_face(color, norm, rough, x, y):
    """Add lip striae, T-zone sheen and cheek pores within the source face UVs."""
    # The chart contains a mirrored half-face. Work only on its rectangle to
    # keep memory proportional to the portrait area at every texture resolution.
    scale = x.shape[1] / 512
    region = np.s_[int(342 * scale) : int(487 * scale), : int(117 * scale)]
    u, v = x[region], y[region]
    rgb, n, response = color[region], norm[region], rough[region]
    # The slanted lips and separate eye island nearly touch other UV islands.
    # Use the existing paint to select the visible vermilion and skin.
    redness = rgb[:, :, 0] - 0.52 * rgb[:, :, 1] - 0.48 * rgb[:, :, 2]
    lip_mid = 446.0 + 0.20 * u
    lip = _smooth((redness - 25) / 23) * _smooth((33 - u) / 8)
    lip *= _smooth((11.2 + 0.03 * u - abs(v - lip_mid)) / 3.4)
    # Reconstruct the local colour where the indexed original encoded the lip
    # highlight as isolated yellow palette entries. Preserve its existing edge.
    lip_zone = _smooth((36 - u) / 8) * _smooth((19 - abs(v - lip_mid)) / 4)
    yellow = _smooth((rgb[:, :, 1] - rgb[:, :, 2] - 23) / 26)
    yellow *= _smooth((rgb[:, :, 1] - 175) / 30) * lip_zone
    sigma = 1.35 * scale
    valid = 1 - yellow
    local = gaussian_filter(rgb * valid[:, :, None], (sigma, sigma, 0))
    local /= np.maximum(gaussian_filter(valid, sigma), .05)[:, :, None]
    repair = np.maximum(yellow, .64 * lip)
    rgb += repair[:, :, None] * (local - rgb)
    cheek = _bell((u - 61.0) / 25.0, (v - 426.0) / 15.0)
    nose = _bell((u - 13.5) / 10.5, (v - 403.0) / 10.5)
    chin = _bell((u - 13.0) / 13.0, (v - 472.0) / 7.0)
    tzone = np.clip(nose + 0.42 * chin, 0, 1)
    cheek *= _smooth((rgb[:, :, 0] - 90) / 60)
    # Fine vertical folds on the vermilion, with irregular spacing and length.
    # Taper them at the wet line and compose with the baked tangent normal.
    ridge = (
        u
        + 0.18 * (v - lip_mid)
        + 0.35 * np.sin(v * 0.40 + u * 0.29)
        + 0.41 * np.sin(u * 0.77)
    )
    line = np.maximum(0, np.cos(2.47 * ridge + 0.32 * np.sin(u * 1.17))) ** 5
    line *= 0.40 + 0.60 * np.sin(v * 0.46 - u * 0.26) ** 2
    # A deterministic jittered cell field gives sparse pores of uneven depth
    # without embedding illumination in the diffuse texture.
    cell_x = np.floor(u / 1.68)
    cell_y = np.floor(v / 1.68)

    def jitter(a, b):
        value = np.sin(31.137 * a + 73.841 * b) * 15731.553
        return value - np.floor(value)

    px = (u / 1.68) - cell_x - 0.26 - 0.48 * jitter(cell_x, cell_y)
    py = (v / 1.68) - cell_y - 0.26 - 0.48 * jitter(cell_y, cell_x + 8.4)
    pore = np.exp(-(px * px / 0.020 + py * py / 0.028))
    relief = -0.095 * lip * line - 0.060 * (cheek + tzone) * pore
    dv, du = np.gradient(relief)
    n[:, :, 0] -= du * scale
    n[:, :, 1] += dv * scale
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-8)
    rgb += (cheek * 0.7)[:, :, None] * [2.0, -1.1, -0.7]
    rgb -= lip[:, :, None] * line[:, :, None] * [4.0, 3.0, 2.3]
    response += cheek * 0.022 - tzone * 0.065 - lip * (0.10 - 0.035 * line)
