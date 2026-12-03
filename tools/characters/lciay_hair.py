"""Local sideburn topology and anisotropic pigment for Lciay's chestnut bob."""

import cv2
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def tuck(part, surface):
    """Sweep the side locks behind the ear while keeping the original fringe intact."""
    # The double-sided Studio cards have separate normals at coincident UV edges.
    # Weld those edges for chart identification only. The two fringe charts are
    # the only hair islands that extend past row 430 of the original 512px atlas.
    coordinates = np.c_[part.xyz, part.uv * 512]
    _, welded = np.unique(np.round(coordinates, 3), axis=0, return_inverse=True)
    faces = welded[part.faces]
    edges = coo_matrix(
        (np.ones(faces.size), (faces.ravel(), np.roll(faces, 1, axis=1).ravel())),
        shape=(int(welded.max()) + 1,) * 2,
    )
    _, components = connected_components(edges, directed=False)
    chart = components[welded]
    fringe = np.isin(chart, chart[part.uv[:, 1] * 512 > 430])

    def smoothstep(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)

    x, y, z = part.xyz.T.copy()
    sweep = (
        (~fringe)
        * smoothstep((1622 - y) / 45)
        * smoothstep((z - 43) / 54)
        * smoothstep((np.abs(x) - 17) / 32)
    )
    # Bend each side layer from its anchored root. Its tip stays outside the
    # jaw as it passes behind the ear. Keep the left side slightly fuller.
    asymmetry = np.where(x > 0, 1.0, 0.86)
    part.xyz[:, 2] -= sweep * asymmetry * (np.maximum(z - 66, 0) * 0.82 + 4)
    part.xyz[:, 0] += np.sign(x) * sweep * 4


def hair_pigment(color, mask, scale):
    """Integrate a fine deterministic noise field along painted lock directions."""
    ys, xs = np.where(mask)
    if not len(ys):
        return
    box = np.s_[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    sample = color[box]
    region = mask[box]
    lum = cv2.cvtColor(sample, cv2.COLOR_RGB2GRAY)
    base = cv2.GaussianBlur(lum, (0, 0), 1.1 * scale)
    dx = cv2.Sobel(base, cv2.CV_32F, 1, 0)
    dy = cv2.Sobel(base, cv2.CV_32F, 0, 1)

    def filt(v):
        return cv2.GaussianBlur(v, (0, 0), 2.15 * scale)

    ang = 0.5 * np.arctan2(filt(2 * dx * dy), filt(dx * dx - dy * dy)) + np.pi * 0.5
    ex = np.cos(ang)
    ey = np.sin(ang)
    yy, xx = np.indices(lum.shape, dtype=np.float32)
    seed = np.random.default_rng(196).normal(size=lum.shape).astype(np.float32)
    fibers = seed.copy()
    for sign in [-1, 1]:
        u = xx.copy()
        v = yy.copy()
        tx = sign * ex
        ty = sign * ey
        for _ in range(10):
            u = u + tx * 0.88
            v = v + ty * 0.88
            vx = cv2.remap(ex, u, v, cv2.INTER_LINEAR)
            vy = cv2.remap(ey, u, v, cv2.INTER_LINEAR)
            same = np.where(vx * tx + vy * ty >= 0, 1.0, -1.0).astype(np.float32)
            tx = vx * same
            ty = vy * same
            fibers += cv2.remap(seed, u, v, cv2.INTER_LINEAR)
    fibers /= max(fibers[region].std(), 0.001)
    amount = np.clip(fibers, -2.2, 2.2) * np.clip(lum / 80, 0.37, 1) * 4.2
    sample[region] += amount[region, None] * [1.0, 0.82, 0.52]
