"""Curved patches between Lciay's original cap, jaw and leather pump cage vertices."""

import numpy as np
from scipy.interpolate import PchipInterpolator


# Each row is one circumferential row of the *original* cap, in the same order.
# The visor has a second pair of open curves along its upper and lower front edges.
_CROWN = [
    [1554, 1822, 1824, 1826, 1828, 2631, 2632, 1564, 1562, 1560, 1558, 1556],
    [1819, 1821, 1823, 1825, 1827, 2630, 2633, 1563, 1561, 1559, 1557, 1555],
    [1565, 1832, 1834, 1836, 1838, 2634, 3016, 1575, 1573, 1571, 1569, 1567],
    [1829, 1831, 1588, 1590, 1837, 1582, 1580, 1574, 1572, 1570, 1568, 1566],
]
_PEAK = [
    [1837, 1584, 1583, 1581, 1579, 1578, 1574],
    [1592, 1586, 1585, 1597, 1577, 1576, 1591],
]
_EDGES = [(0, 1), (1, 2), (2, 0)]


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def ring_edges(surface, welded, rings, closed):
    """Hermite tangent deviation from each old straight edge, including chart diagonals."""
    tracks = surface.x[rings]
    nodes = welded[rings]
    count = tracks.shape[1]
    ahead = unit(np.roll(tracks, -1, axis=1) - tracks)
    tangent = unit(ahead + np.roll(ahead, 1, axis=1))
    if not closed:
        tangent[:, 0] = ahead[:, 0]
        tangent[:, -1] = ahead[:, -2]
    edges = {}
    for i in range(count if closed else count - 1):
        j = (i + 1) % count
        d = tracks[:, j] - tracks[:, i]
        length = np.linalg.norm(d, axis=1, keepdims=True)
        start = tangent[:, i] * length - d
        end = d - tangent[:, j] * length
        for ra in range(len(rings)):
            for rb in range(len(rings)):
                # An inclined diagonal between two rings bends by the adjacent rings' average.
                a, b = nodes[ra, i], nodes[rb, j]
                k0 = 0.5 * (start[ra] + start[rb])
                k1 = 0.5 * (end[ra] + end[rb])
                edges[a, b] = (k0, k1)
                edges[b, a] = (k1, k0)
    return edges


class Contours:
    def __init__(self, surface, welded):
        self.active = surface.mask(["crown", "band", "visor", "face", "old_pumps"])
        self.coeff = np.zeros((len(surface.f), 3, 2, 3))
        table = ring_edges(surface, welded, _CROWN, True)
        table.update(ring_edges(surface, welded, _PEAK, False))
        cap = surface.mask(["crown", "band", "visor"])
        for fi in np.flatnonzero(cap):
            tri = welded[surface.f[fi]]
            for i, (a, b) in enumerate(_EDGES):
                pair = table.get((tri[a], tri[b]))
                if pair is not None:
                    self.coeff[fi, i] = pair
        face = surface.tags["face"]
        shoe = surface.tags["old_pumps"]
        self.face = face
        self.shoe = shoe
        adjacent = welded[surface.f[~(face | shoe)]]
        fixed_edges = {
            tuple(sorted((int(a), int(b))))
            for ia, ib in _EDGES
            for a, b in adjacent[:, [ia, ib]]
        }
        for i, (a, b) in enumerate(_EDGES):
            p = surface.x[surface.f[:, a]]
            q = surface.x[surface.f[:, b]]
            d = q - p
            n = surface.pn[surface.f[:, a]]
            m = surface.pn[surface.f[:, b]]
            delta = -(d * n).sum(1)[:, None] * n + (d * m).sum(1)[:, None] * m

            # At joint boundaries both endpoints participate in the taper. Underside/heel-tip,
            # ankle, and all source cage vertices retain their locations. No new heel height.
            def support(x):
                jaw = smooth((1588 - x[:, 1]) / 25) * np.maximum(
                    smooth((abs(x[:, 0]) - 22) / 14), smooth((1541 - x[:, 1]) / 12)
                )
                vamp = (
                    smooth((x[:, 1] - 22) / 15)
                    * smooth((115 - x[:, 1]) / 16)
                    * smooth((x[:, 2] + 67) / 25)
                )
                counter = (
                    0.63
                    * smooth((x[:, 1] - 79) / 19)
                    * smooth((128 - x[:, 1]) / 17)
                    * smooth((-x[:, 2] - 55) / 25)
                )
                return np.where(
                    face,
                    jaw * 0.87,
                    np.where(shoe, np.maximum(vamp, counter) * 0.86, 0),
                )

            amount = np.minimum(support(p), support(q))
            delta *= amount[:, None]
            # Bounds are applied to the control vector, leaving a continuously curved mid-edge.
            length = np.linalg.norm(delta, axis=1)
            delta *= np.minimum(
                1.0, np.where(face, 8.0, 15.0) / np.maximum(length, 1e-7)
            )[:, None]
            shared = np.array(
                [
                    tuple(sorted((a, b))) in fixed_edges
                    for a, b in welded[surface.f[:, [a, b]]]
                ]
            )
            selected = (face | shoe) & ~shared
            self.coeff[selected, i, 0] = delta[selected]
            self.coeff[selected, i, 1] = delta[selected]

        # The toe's welt sits above the outsole. Trace each original welt through the toe;
        # its horizontal arc is independent of the height of every ground-contact vertex.
        for ring in [
            [1414, 1416, 1418, 804, 805, 555, 553, 551, 549],
            [920, 922, 924, 926, 928, 598, 600, 602, 604],
        ]:
            edges = ring_edges(surface, welded, [ring], False)
            for fi in np.flatnonzero(shoe):
                tri = welded[surface.f[fi]]
                for i, (a, b) in enumerate(_EDGES):
                    pair = edges.get((tri[a], tri[b]))
                    if pair is not None:
                        self.coeff[fi, i] = pair
                        self.coeff[fi, i, :, 1] = 0

    def apply(self, fi, b, pos):
        active = self.active[fi]
        if not np.any(active):
            return
        coords = b[active]
        coef = self.coeff[fi[active]]
        offset = np.zeros((len(coords), 3))
        for i, (a, c) in enumerate(_EDGES):
            wa, wc = coords[:, a], coords[:, c]
            t = wc / np.maximum(wa + wc, 1e-12)
            off = coef[:, i, 0] + (coef[:, i, 1] - coef[:, i, 0]) * t[:, None]
            offset += off * (wa * wc)[:, None]
        # An interior sample can cross a height boundary on a sloping original triangle.
        # Evaluate the final masks at the sample as well as at its edge controls.
        base = pos[active]
        shoes = self.shoe[fi[active]]
        offset[shoes] *= (
            smooth((base[shoes, 1] - 19) / 6.5) * smooth((130 - base[shoes, 1]) / 9)
        )[:, None]
        face = self.face[fi[active]]
        offset[face] *= np.maximum(
            smooth((abs(base[face, 0]) - 22) / 10), smooth((1540 - base[face, 1]) / 8)
        )[:, None]
        pos[active] += offset


def shoe_toplines(surface, level):
    """Roll the existing thin leather binding around the throat of the two pumps."""
    from lciay_surface import Part, grid_faces, mesh_normals

    if level < 1:
        return []
    path = np.array(
        [
            (225.6, 444.5),
            (227.9, 451),
            (229.0, 465),
            (228.8, 476.2),
            (229.7, 482.0),
            (232.2, 486.2),
            (237.2, 490.6),
            (242.8, 493.1),
            (249.5, 494.0),
            (256.6, 493.2),
            (261.7, 490.7),
            (264.7, 486.6),
            (266.5, 481.8),
            (267.6, 471.6),
            (268.5, 457.5),
            (269.1, 448.3),
        ]
    )
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    s = np.linspace(0, arc[-1], [0, 30, 57, 93][level])
    uv = PchipInterpolator(arc, path)(s)
    tangent = unit(np.gradient(uv, axis=0))
    toward = np.c_[-tangent[:, 1], tangent[:, 0]]
    across = np.array([-0.48, -0.26, 0.03, 0.32, 0.55])
    section = np.array([-0.34, 0.32, 0.73, 0.30, -0.36])
    result = []
    for side in [-1, 1]:
        points = (uv[:, None] + toward[:, None] * across[None, :, None]).reshape(-1, 2)
        p, n, tex, w = surface.query("old_pumps", points, "uv", side)
        taper = np.minimum(smooth(s / 4), smooth((s[-1] - s) / 4))
        p += n * (section[None, :] * taper[:, None]).reshape(-1, 1)
        f = grid_faces(len(s), len(across))
        nr = mesh_normals(p, f, n)
        result.append(
            Part(
                "Rolled original pump topline " + str(side),
                "leather",
                p,
                f,
                tex / 512,
                w,
                unit(n * 0.35 + nr * 0.65),
            )
        )
    return result
