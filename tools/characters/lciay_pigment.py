"""Repaint Lciay's indexed Studio artwork in its original atlas coordinate system."""

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def mix(image, paint, alpha):
    image += (paint - image) * alpha[..., None]


def chart_mask(surface, names):
    mask = np.zeros((512, 512), np.uint8)
    for tri in surface.uv[surface.f[surface.mask(names)]]:
        cv2.fillConvexPoly(
            mask, np.rint((tri - 0.5) * 16).astype(np.int32), 255, shift=4
        )
    return cv2.dilate(mask, np.ones((3, 3), np.uint8))


def area(rgb, box):
    k = rgb.shape[1] / 512
    left, top, right, bottom = [int(a * k) for a in box]
    v, u = np.mgrid[top:bottom, left:right].astype(np.float32)
    return rgb[top:bottom, left:right], (u + 0.5) / k, (v + 0.5) / k


def trace(points, density=5):
    points = np.asarray(points, float)
    dist = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return PchipInterpolator(dist, points)(
        np.linspace(0, dist[-1], max(4, int(dist[-1] * density)))
    )


class Drawing:
    """Composite subtexel strokes in Studio pixel coordinates, then area filter for the LOD."""

    def __init__(self, rgb, box):
        self.region, _, _ = area(rgb, box)
        self.offset = np.array(box[:2])
        self.scale = 8
        w, h = (np.array(box[2:]) - self.offset) * self.scale
        # Start from the current paint so overlapping translucent stitches composite normally.
        base = Image.fromarray(np.uint8(np.clip(self.region, 0, 255)))
        self.image = base.resize((w, h), Image.Resampling.BICUBIC)
        self.pen = ImageDraw.Draw(self.image, "RGBA")

    def coords(self, points):
        return [
            tuple(p)
            for p in np.rint((np.asarray(points) - self.offset) * self.scale).astype(
                int
            )
        ]

    def line(self, points, color, width):
        self.pen.line(
            self.coords(points),
            fill=color,
            width=max(1, round(width * self.scale)),
            joint="curve",
        )

    def polygon(self, points, color):
        self.pen.polygon(self.coords(points), fill=color)

    def ellipse(self, center, rx, ry, color):
        self.pen.ellipse(
            self.coords([np.array(center) - [rx, ry], np.array(center) + [rx, ry]]),
            fill=color,
        )

    def finish(self):
        h, w = self.region.shape[:2]
        self.region[:] = np.asarray(self.image.resize((w, h), Image.Resampling.LANCZOS))


def seam(draw, points, weight=1.0, double=False):
    """A turned edge with separate needle holes, interrupted thread, and a return row."""
    path = trace(points, 7)
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    side = np.stack([-tangent[:, 1], tangent[:, 0]], axis=1)
    draw.line(path, (51, 57, 71, 102), 0.74 * weight)
    draw.line(path + side * 0.37 * weight, (245, 244, 240, 135), 0.37 * weight)
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    for offset in [1.0, 2.15] if double else [1.0]:
        off = path + side * offset * weight
        for t in np.arange(0.45 * weight, dist[-1] - 1.05 * weight, 1.95 * weight):
            i, j = np.searchsorted(dist, [t, t + 1.05 * weight])
            end = off[j] + 0.14 * weight * side[j]
            draw.ellipse(off[i], 0.23 * weight, 0.18 * weight, (59, 61, 68, 129))
            draw.line([off[i], end], (246, 244, 234, 185), 0.33 * weight)


def braids(draw):
    # Black shoulder boards; two brass rows and the embroidered device follow the old paint.
    for a, b in [
        ((188.9, 123.6), (205.7, 143.3)),
        ((190.4, 122.3), (207.4, 142.0)),
        ((21.7, 12.7), (23.7, 19.1)),
        ((24.3, 12.2), (26.3, 18.5)),
    ]:
        a, b = np.array(a), np.array(b)
        d = b - a
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        draw.line([a, b], (113, 75, 27, 244), 1.18)
        draw.line([a + n * 0.19, b + n * 0.19], (227, 181, 73, 255), 0.74)
        for t in np.linspace(0.02, 0.98, max(4, int(np.linalg.norm(d) * 1.45))):
            c = a + t * d
            draw.line(
                [c - n * 0.45, c + n * 0.45 + d / np.linalg.norm(d) * 0.36],
                (252, 218, 121, 235),
                0.21,
            )
    # Two joined oak leaves and the stem on the existing facing.
    stem = trace([(201.0, 130.6), (202.8, 126.8), (206.8, 121.3)], 6)
    draw.line(stem, (213, 154, 59, 240), 0.52)
    for p, q, bend in [
        ((202.1, 128.9), (199.5, 126.3), -0.55),
        ((203.0, 127.0), (200.7, 124.0), -0.50),
        ((203.8, 125.9), (202.9, 122.1), -0.56),
        ((204.0, 125.5), (208.2, 125.6), 0.64),
        ((205.2, 123.7), (208.1, 122.1), 0.43),
    ]:
        p, q = np.array(p), np.array(q)
        v = q - p
        n = np.array([-v[1], v[0]]) / np.linalg.norm(v)
        mid = (p + q) * 0.5
        draw.polygon([p, mid + n * bend, q, mid - n * 0.35], (224, 173, 68, 235))
        draw.line([p, q], (250, 211, 110, 224), 0.20)


def award(draw):
    # The transverse red/black ribbon supports her original white eight-point cross.
    def ribbon(p, q, r, s, u, v):
        return (1 - v) * ((1 - u) * p + u * q) + v * ((1 - u) * s + u * r)

    def quad(corners, u0, u1, v0, v1, col):
        draw.polygon(
            [
                ribbon(*corners, u, v)
                for u, v in [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            ],
            col,
        )

    red = np.array([(145.1, 38.6), (163.3, 47.0), (157.4, 59.2), (143.2, 50.0)])
    draw.polygon(red + [0.43, 0.72], (71, 63, 61, 89))
    quad(red, 0, 1, 0, 1, (63, 37, 34, 252))
    quad(red, 0.025, 0.98, 0.055, 0.96, (191, 48, 45, 255))
    quad(red, 0.025, 0.98, 0.30, 0.68, (35, 33, 34, 255))
    # Resolve the woven tape rolling over the pin. The shallow fold crosses both dyes.
    steps = np.linspace(0.04, 0.965, 37)
    for a, b in zip(steps[:-1], steps[1:]):
        phase = np.cos(np.pi * (a - 0.37) * 1.85)
        tint = (
            (250, 214, 183, int(21 * phase))
            if phase > 0
            else (36, 19, 18, int(-28 * phase))
        )
        quad(red, a, b, 0.085, 0.93, tint)
    for u in np.linspace(0.065, 0.94, 34):
        draw.line(
            [ribbon(*red, u, 0.065), ribbon(*red, u, 0.945)], (239, 195, 162, 59), 0.16
        )
    for v in [0.075, 0.928]:
        draw.line(
            [ribbon(*red, 0.04, v), ribbon(*red, 0.95, v)], (243, 126, 103, 172), 0.21
        )
    # Narrow service bars, each woven with the same colours and order as her original.
    bars = np.array([(166.0, 36.7), (175.0, 43.2), (159.0, 80.4), (150.3, 77.4)])
    draw.polygon(bars + [0.45, 0.60], (64, 58, 54, 97))
    quad(bars, 0, 1, 0, 1, (57, 48, 42, 250))
    schemes = [
        [(0.48, (180, 39, 36)), (0.65, (243, 219, 161)), (1, (196, 57, 40))],
        [
            (0.29, (30, 51, 102)),
            (0.52, (234, 227, 202)),
            (0.81, (175, 122, 47)),
            (1, (237, 219, 176)),
        ],
        [(0.34, (213, 52, 46)), (0.68, (235, 226, 201)), (1, (29, 66, 140))],
        [
            (0.26, (241, 235, 209)),
            (0.43, (29, 57, 110)),
            (0.72, (235, 224, 180)),
            (1, (213, 143, 57)),
        ],
        [(0.27, (189, 44, 44)), (0.52, (242, 229, 203)), (1, (38, 68, 152))],
        [
            (0.19, (101, 128, 86)),
            (0.58, (226, 193, 84)),
            (0.76, (242, 230, 176)),
            (1, (32, 62, 138)),
        ],
    ]
    for i, pal in enumerate(schemes):
        start = 0.033 + i * 0.157
        stop = start + 0.144
        prior = 0.065
        for end, col in pal:
            end = 0.065 + 0.87 * end
            quad(bars, prior, end, start, stop, (*col, 255))
            prior = end
        for t in np.linspace(start + 0.012, stop - 0.01, 6):
            draw.line(
                [ribbon(*bars, 0.07, t), ribbon(*bars, 0.93, t)],
                (245, 224, 183, 90),
                0.15,
            )
        draw.line(
            [ribbon(*bars, 0.06, stop), ribbon(*bars, 0.94, stop)],
            (67, 49, 35, 215),
            0.32,
        )
    for u in [0.045, 0.955]:
        draw.line(
            [ribbon(*bars, u, 0.03), ribbon(*bars, u, 0.961)],
            (228, 206, 143, 214),
            0.26,
        )
    # The small folded metal suspension joins the end of the ribbon to the cross.
    hook = trace(
        [
            (144.4, 44.8),
            (142.8, 44.2),
            (141.7, 43.2),
            (141.7, 42.3),
            (142.6, 41.9),
            (143.8, 42.8),
        ]
    )
    draw.line(hook, (69, 63, 59, 247), 1.02)
    draw.line(hook + [0.03, -0.20], (218, 213, 197, 244), 0.45)
    center = np.array([136.9, 41.3])
    angle = np.arange(4) * np.pi * 0.5 - 0.02
    draw.ellipse(center, 4.2, 4.1, (80, 74, 67, 230))
    for t in angle:
        along = np.array([np.cos(t), np.sin(t)])
        side = np.array([-along[1], along[0]])
        arm = [
            center + along * a + side * b
            for a, b in [
                (1.2, -0.92),
                (5.75, -2.8),
                (4.95, 0),
                (5.75, 2.8),
                (1.2, 0.92),
            ]
        ]
        draw.polygon(arm, (67, 66, 65, 255))
        draw.polygon([center + along * 1.2, arm[1], arm[2]], (151, 147, 135, 252))
        draw.line(arm + [arm[0]], (207, 201, 180, 255), 0.48)
        draw.line(
            [center + along * 1.5, center + along * 4.8], (202, 199, 187, 235), 0.32
        )
    draw.ellipse(center, 1.55, 1.5, (229, 221, 195, 255))
    draw.ellipse(center, 1, 1, (109, 101, 82, 255))


def button(draw, x, y, r):
    for radius, dy, col in [
        (1, 0, (72, 48, 32)),
        (0.83, -0.03, (171, 125, 65)),
        (0.67, -0.04, (215, 166, 90)),
        (0.54, 0.01, (138, 88, 42)),
    ]:
        draw.ellipse([x, y + dy * r], radius * r, radius * r * 0.95, (*col, 245))
    draw.line(
        [
            [x - 0.31 * r, y],
            [x, y - 0.25 * r],
            [x + 0.31 * r, y],
            [x, y + 0.18 * r],
            [x - 0.31 * r, y],
        ],
        (231, 187, 109, 228),
        0.22 * r,
    )


def tailoring(rgb):
    d = Drawing(rgb, (0, 0, 328, 331))
    for pts, w, two in [
        ([(14, 22), (17.5, 40), (21.6, 54), (21.9, 65)], 0.84, False),
        ([(43, 4), (50, 6.9), (63, 10.2), (78.2, 13.4)], 0.86, False),
        ([(7, 122), (28, 117.5), (53, 118), (72, 117.2)], 0.91, True),
        (
            [
                (79.3, 95.8),
                (82.6, 81.1),
                (86.3, 59.1),
                (87.5, 39.8),
                (87.7, 25.0),
                (90, 22.0),
                (111, 20.4),
                (131, 18.5),
                (149, 18.6),
            ],
            0.84,
            True,
        ),
        (
            [(156.8, 22.3), (169, 35.5), (182.3, 54.9), (194.8, 73.6), (207.1, 90.1)],
            0.91,
            False,
        ),
        ([(84, 98.2), (96, 100), (111, 106), (127.6, 113.8)], 0.83, False),
        (
            [
                (245, 235.5),
                (252.5, 241.6),
                (260, 245.2),
                (270, 246.9),
                (280, 245.9),
                (291, 243.7),
                (303, 239.6),
                (314.4, 237.5),
            ],
            0.77,
            False,
        ),
        (
            [
                (232.2, 18.8),
                (239.0, 12),
                (248.6, 7.7),
                (258.9, 5.1),
                (276, 4.5),
                (292, 9.1),
                (308, 18.0),
            ],
            0.91,
            True,
        ),
        ([(301, 178.0), (300.1, 168.8), (299.9, 157.4), (300.2, 147.3)], 0.87, True),
        (
            [
                (234.2, 178.4),
                (254, 179.5),
                (270, 179.3),
                (284.7, 179.6),
                (299.4, 180.1),
                (315, 180.2),
            ],
            0.78,
            False,
        ),
        ([(10.5, 255.6), (18.7, 255.4), (25, 255.1)], 0.72, False),
        (
            [(31.8, 254.5), (44.5, 253.1), (60.7, 249.5), (73, 246.3), (81.7, 243.8)],
            0.73,
            False,
        ),
        ([(85, 242.8), (104.2, 236.5), (123.8, 228.4), (141, 219.9)], 0.72, False),
        ([(10, 265), (18, 264.1), (25, 263.2)], 0.68, False),
        (
            [(31.6, 262.4), (45, 260.1), (62, 256.8), (76.2, 253.4), (82.5, 251.8)],
            0.73,
            False,
        ),
        (
            [
                (86.3, 251.1),
                (105, 245.8),
                (120.4, 240.3),
                (134.4, 234.2),
                (143.0, 230.0),
            ],
            0.71,
            False,
        ),
        (
            [
                (82.5, 245.7),
                (84.6, 252),
                (86.6, 259.4),
                (87.4, 267.7),
                (89.1, 275.4),
                (91.0, 282.7),
            ],
            0.76,
            True,
        ),
        (
            [
                (116.2, 254.1),
                (125, 252.2),
                (135, 249.1),
                (145, 246.3),
                (155.9, 243.2),
                (155.2, 239.7),
                (146, 242.1),
                (135, 245.2),
                (124.8, 248.1),
                (116.1, 250.3),
                (116.2, 254.1),
            ],
            0.69,
            False,
        ),
        (
            [
                (5, 321),
                (11, 310.0),
                (18.5, 302),
                (31.6, 294.2),
                (48, 288.4),
                (76, 282.2),
                (108.4, 278.1),
                (141, 276.5),
                (165, 278.8),
                (189.3, 285.8),
                (207, 290.4),
            ],
            0.88,
            True,
        ),
        ([(78.6, 105.9), (78.0, 124.9), (78.8, 144.1), (78.1, 155.6)], 0.77, False),
    ]:
        seam(d, pts, w, two)
    for x, y, r in [
        (96.0, 30.7, 3.15),
        (122.4, 26.2, 3.25),
        (147.9, 24.1, 3.0),
        (294.1, 150.0, 1.93),
        (294.1, 157.4, 1.96),
        (294.0, 165.6, 1.93),
        (293.8, 173.5, 1.94),
    ]:
        button(d, x, y, r)
    braids(d)
    award(d)
    d.finish()


def lower_shirt(rgb, source, waist):
    # These five painted blue bands curve upwards at the side of the waist. The measured
    # lower edge supplies a shared pattern coordinate across all stripes and their turned hem.
    region, u, v = area(rgb, (0, 142, 145, 237))
    k = rgb.shape[1] / 512
    xs = [0, 12, 26, 43, 57, 69, 82, 93, 103, 112, 120, 127, 135, 145]
    hem = PchipInterpolator(
        xs,
        [
            196.2,
            196.2,
            196.2,
            195.8,
            194.9,
            193.8,
            192.1,
            189.8,
            186.7,
            183.0,
            179.1,
            175.9,
            172.2,
            167.6,
        ],
    )(u).astype("f")
    depth = hem - v
    periods = (depth - 9.38) / 10.03
    # A soft, wide shadow belongs to the mounting of the jacket at the side, not each weave cell.
    navy = (1 - smooth((np.abs((periods + 0.5) % 1 - 0.5) - 0.261) / 0.075)) * smooth(
        (depth - 4.6) / 1.05
    )
    old = region.copy()
    mean = old.mean(2)
    source_shading = cv2.GaussianBlur(mean, (0, 0), 3.8 * k)
    tone = (
        17 * np.cos((u - 20) * 0.044)
        + 5 * np.sin((u + v) * 0.10)
        + 0.22 * (source_shading - 128)
    )
    # Single jersey rows with interlocking V stitches, fine wale and courses visible only up close.
    course = v * 0.93
    leg = np.abs((u * 1.33 + 0.055 * np.sin(v * 0.37)) % 1 - 0.5)
    loops = np.cos(2 * np.pi * (course + leg * 0.92))
    wale = np.cos(2 * np.pi * u * 1.33)
    yarn = (2.9 * loops + 1.1 * wale) * min(k / 2, 1)
    white = np.array([214, 215, 222]) + (tone * 0.56 + yarn)[:, :, None]
    blue = np.array([36, 55, 98]) + (tone * 0.31 + yarn)[:, :, None] * [0.7, 0.85, 1.05]
    paint = white + (blue - white) * navy[:, :, None]
    # Original body silhouette and upper overlap derive from the actual Studio UV polygon.
    mask = (
        cv2.resize(waist, (rgb.shape[1],) * 2)[
            int(142 * k) : int(237 * k), : int(145 * k)
        ]
        / 255.0
    )
    mix(region, paint, smooth((depth - 0.48) / 0.57) * mask * 0.96)
    hemline = np.exp(-(((depth - 1.19) / 0.43) ** 2))
    threads = np.clip(1.9 * np.cos(u * 3.03) - 0.18, 0, 1)
    region += ((hemline * (threads * 14 - 5)) * mask)[:, :, None]
    # At the mirror edge the source bakes a six-pixel dark mark into both halves of the belly.
    # Carry the adjacent skin across the seam per row, preserving the soft cast shadow of the hem.
    xx = np.broadcast_to((np.arange(region.shape[1]) + 0.5)[None, :] / k, u.shape)
    donor = np.exp(-(((xx - 15.3) / 3.1) ** 2))
    donor_rgb = (old * donor[:, :, None]).sum(1) / donor.sum(1)[:, None]
    weight = (
        (1 - smooth((u - 7) / 6.4))
        * smooth((v - hem + 0.05) / 0.48)
        * smooth((227 - v) / 9)
    )
    # Preserve a gently mottled surface across the repaired centre. Avoid duplicating the
    # dark spot, the adjacent palette defects, or a hard vertical join at the mirror seam.
    micro = (
        0.55 * np.cos(v * 0.61 + u * 1.11)
        + 0.36 * np.sin(u * 0.37 + v * 1.8)
        + 0.52 * np.cos(v * 0.31 - u * 0.23)
    )
    donor_rgb = donor_rgb.astype(np.float32)
    mix(region, donor_rgb[:, None, :] + micro[:, :, None] * [1.0, 1.17, 1.15], weight)


def coordinate_field(surface, name):
    """Sample height and local anterior direction on one mirrored physical leg."""
    # World coordinates only modulate low-frequency pigment; 512² suffices for interpolation.
    field = np.zeros((512, 512, 3), np.float32)
    for tri in surface.f[surface.tags[name]]:
        xy = surface.uv[tri] - 0.5
        pos = surface.x[tri]
        if pos[:, 0].mean() < 0:
            continue
        lo = np.maximum(np.floor(xy.min(0)).astype(int), 0)
        hi = np.minimum(np.ceil(xy.max(0)).astype(int) + 1, 512)
        n = hi - lo
        if n.min() < 1:
            continue
        mat = np.column_stack([xy[1] - xy[0], xy[2] - xy[0]])
        if abs(np.linalg.det(mat)) < 1.0e-5:
            continue
        yy, xx = np.mgrid[lo[1] : hi[1], lo[0] : hi[0]]
        uv = np.stack([xx - xy[0, 0], yy - xy[0, 1]], axis=2) @ np.linalg.inv(mat).T
        inside = (uv.min(2) >= -0.01) & (uv.sum(2) <= 1.01)
        xyz = pos[0] + uv @ np.stack([pos[1] - pos[0], pos[2] - pos[0]])
        field[lo[1] : hi[1], lo[0] : hi[0]][inside] = xyz[inside]
    mask = (field[:, :, 1] > 0).astype(np.uint8)
    index = cv2.distanceTransformWithLabels(
        1 - mask, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL
    )[1]
    nearest = field[mask.astype(bool)][index - 1]
    return nearest


def skin_colour(rgb, surface, skin_mask):
    k = rgb.shape[1] / 512
    # Local diffusion removes a 256-colour dither pattern of unrelated reds, grey and yellow.
    # Original contours and colour transitions (hairline, eyelids, lips) are protected by colour distance.
    for box in [
        (0, 194, 147, 239),
        (126, 110, 247, 283),
        (108, 279, 259, 512),
        (0, 325, 140, 512),
    ]:
        region, u, v = area(rgb, box)
        left, top, right, bottom = [int(c * k) for c in box]
        m = skin_mask[top:bottom, left:right].astype(np.float32)
        filt = cv2.bilateralFilter(region.astype("f"), -1, 30, 1.65 * k)
        diff = region - filt
        blend = m * 0.86 * (1 - smooth((np.max(np.abs(diff), axis=2) - 22) / 35))
        mix(region, filt, blend)
        cells = (
            np.sin(32.19 * np.floor(u * 0.98) + 78.37 * np.floor(v * 0.98)) * 6547.84
        )
        jitter = cells - np.floor(cells)
        cx = (u * 0.98) % 1 - 0.22 - 0.55 * jitter
        cy = (v * 0.98) % 1 - 0.3 - 0.29 * ((jitter * 6.71) % 1)
        pores = np.exp(-(cx * cx / 0.015 + cy * cy / 0.024))
        palette = 0.6 + np.cos(u * 0.059 - v * 0.083) * 0.20
        region += ((0.7 - 3.7 * pores) * palette * m * min(k / 2, 1))[:, :, None] * [
            0.66,
            1,
            1.08,
        ]
    region, u, v = area(rgb, (108, 279, 259, 512))
    xyz = coordinate_field(surface, "legs")[279:512, 108:259]
    xyz = cv2.resize(xyz, (u.shape[1], u.shape[0]))
    ax, h, z = xyz.transpose(2, 0, 1)
    mask = chart_mask(surface, "legs")[279:512, 108:259]
    mask = cv2.resize(mask, (u.shape[1], u.shape[0])) / 255.0
    center = np.interp(h, [150, 385, 585, 825, 977], [-72, -64, -26, -4, 11])
    ant = smooth((z - center + 8) / 43)
    rear = 1 - smooth((z - center + 42) / 43)
    knee = np.exp(-(((h - 585) / 35) ** 2)) * ant
    hollow = np.exp(-(((h - 585) / 24) ** 2)) * rear
    ankle = np.exp(-(((h - 205) / 38) ** 2))
    thigh = np.exp(-(((h - 867) / 92) ** 2))
    calf = np.exp(-(((h - 405) / 86) ** 2))
    vascular = (
        np.sin(0.061 * u + np.sin(0.052 * v)) * 0.54
        + np.cos(0.037 * v - 0.049 * u) * 0.46
    )
    region += mask[:, :, None] * (
        (knee * 0.90 + hollow * 0.48 + ankle * 0.54)[:, :, None] * [8.4, -3.7, -3.0]
        + (thigh * vascular)[:, :, None] * [2.6, -1.35, -1.3]
        + (calf * rear * 0.64)[:, :, None] * [-1.3, 0.4, 2]
    )


def portrait(rgb):
    region, u, v = area(rgb, (0, 339, 137, 510))
    k = rgb.shape[1] / 512
    # Colour zones on the actual half-face chart. Protect the eye aperture, nares and hairline.
    cheek = np.exp(
        -(((u - 65.0) / 28.0) ** 2) - ((v - 415.0 - 0.20 * (u - 62)) / 15.0) ** 2
    )
    nose = np.exp(-(((u - 13) / 15) ** 2) - ((v - 408) / 9) ** 2)
    skin = smooth((region[:, :, 0] - 128) / 47) * smooth(
        (region[:, :, 0] - region[:, :, 2] - 15) / 22
    )
    rng = np.random.default_rng(2385)
    mottle = np.zeros_like(u)
    for spacing, strength in [(1.6, 1.1), (3.4, 1.25), (7.9, 0.94)]:
        colors = rng.normal(
            size=(int(171 / spacing) + 2, int(137 / spacing) + 2)
        ).astype(np.float32)
        mottle += (
            cv2.resize(colors, (u.shape[1], u.shape[0]), interpolation=cv2.INTER_CUBIC)
            * strength
        )
    region += (skin * mottle * (0.48 + 0.54 * cheek + 0.35 * nose))[:, :, None] * [
        0.58,
        0.98,
        1.09,
    ]
    region += skin[:, :, None] * (
        cheek[:, :, None] * [6.8, -3.7, -2.4] + nose[:, :, None] * [2.9, -1.5, -1.5]
    )
    # Both vermilion borders, Cupid's peak, and the mouth line are sampled from the source.
    xs = [0, 4, 8, 11.5, 16, 20.5, 25.5, 29, 32.2, 36]
    upper = PchipInterpolator(
        xs, [435.5, 435.2, 433.8, 434.5, 436.3, 439.1, 442.5, 445.5, 449.2, 451.2]
    )(u)
    middle = PchipInterpolator(
        xs, [444, 444.4, 444.4, 444.5, 445.9, 447.4, 449.1, 450.6, 451.2, 451.9]
    )(u)
    lower = PchipInterpolator(
        xs, [457.4, 457.7, 457.6, 457.1, 456.1, 454.2, 453.5, 453.1, 452.2, 451.95]
    )(u)
    hi = smooth((v - upper + 0.63) / 1.4) * smooth((middle - v + 1.3) / 1.7)
    lo = smooth((v - middle + 1.1) / 1.9) * smooth((lower - v + 0.43) / 1.42)
    taper = 1 - smooth((u - 30.6) / 3.0)
    fraction = np.clip((v - upper) / np.maximum(middle - upper, 1), 0, 1)
    top = np.array([192.0, 97.0, 83.0]) + fraction[:, :, None] * [-64, -44, -39]
    lower_x = np.clip((v - middle) / np.maximum(lower - middle, 1), 0, 1)
    centre = np.sin(np.pi * lower_x) ** 0.85
    bottom = np.array([157.0, 77.0, 66.0]) + centre[:, :, None] * [60, 59, 54]
    ridges = (
        0.72 * u
        + 0.14 * (v - middle)
        + 0.32 * np.sin(u * 0.83)
        + 0.21 * np.sin(v * 0.69 + u * 0.4)
    )
    striae = (np.clip(np.cos(ridges * 5.8), 0, 1) ** 7) * (
        0.42 + 0.58 * np.sin(v * 0.42 - u * 0.34) ** 2
    )
    top -= striae[:, :, None] * [11, 9, 8]
    bottom -= striae[:, :, None] * [17, 12, 10]
    mix(region, top, hi * taper * 0.66)
    mix(region, bottom, lo * taper * 0.57)
    wet = np.exp(-(((v - middle) / (0.46 + 1.0 * smooth((u - 15) / 15))) ** 2)) * taper
    mix(region, np.array([88.0, 38.0, 35.0]), 0.62 * wet)
    shine = (
        np.exp(-(((lower_x - 0.51) / 0.19) ** 2))
        * lo
        * (1 - smooth((u - 13) / 11))
        * (0.46 + 0.54 * np.cos(ridges * 5.8 + 0.65) ** 2)
    )
    region += shine[:, :, None] * [18, 20, 18]
    # Rebuild the coarse eyebrow with its original chestnut colour, path and taper.
    bx = [51, 54, 58, 62, 68, 74, 80, 85, 90, 95, 99, 104]
    by = [
        357.7,
        357.9,
        359.4,
        360.7,
        363,
        365.0,
        366.8,
        369.5,
        372.9,
        377.8,
        383.4,
        391.2,
    ]
    brow = PchipInterpolator(bx, by)
    pos = brow(np.clip(u, bx[0], bx[-1]))
    thick = np.interp(
        u, [51, 59, 68, 80, 87, 97, 104], [0.35, 2.0, 2.05, 1.9, 1.23, 0.59, 0.15]
    )
    dist = v - pos
    gate = smooth((u - 51) / 6) * smooth((104 - u) / 4)
    foundation = np.exp(-0.5 * (dist / np.maximum(thick, 0.20)) ** 2) * gate
    skin_sample = cv2.GaussianBlur(region.astype("f"), (0, 0), 3.5 * k)
    erase = np.exp(-0.5 * (dist / (thick + 1.0)) ** 2) * gate
    mix(region, skin_sample, 0.72 * erase)
    mix(region, np.array([101.0, 70.0, 59.0]), 0.68 * foundation)
    d = Drawing(rgb, (46, 352, 106, 410))
    rng = np.random.default_rng(1987)
    for start in np.arange(53, 101, 0.54):
        w = np.interp(
            start,
            bx,
            [0.3, 0.75, 1.45, 2.0, 2.25, 2.13, 1.95, 1.5, 1.15, 0.69, 0.42, 0.18],
        )
        span = rng.uniform(2.4, 4.5) * min(1, (104 - start) / 4)
        yy = brow(start)
        end = start + span
        s = rng.uniform(-0.20, 0.88) * w
        x0 = np.array([start, yy + s])
        x1 = np.array([start + span * 0.38, brow(start + span * 0.38) + s - w * 0.68])
        x2 = np.array([end, brow(end) + s - w * 1.02])
        tint = rng.choice(
            [(79, 57, 50), (90, 63, 54), (114, 81, 65), (130, 95, 79)],
            p=[0.24, 0.34, 0.30, 0.12],
        )
        col = (*map(int, tint), int(rng.integers(84, 160)))
        d.line(trace([x0, x1, x2]), col, rng.uniform(0.17, 0.41))
    # Along the source's upper eyelid the lash line is dense at the outside and broken at the tear duct.
    lid = trace(
        [
            (51.5, 387.8),
            (57.5, 382.7),
            (63.6, 379.5),
            (69.3, 379.3),
            (75.8, 381.2),
            (81.4, 384.9),
            (86.7, 391.8),
            (91.2, 401.9),
        ]
    )
    d.line(lid, (68, 44, 41, 181), 0.72)
    for i in range(15):
        f = 0.17 + 0.76 * i / 14
        ix = int(f * (len(lid) - 1))
        root = lid[ix]
        lng = 1.15 + f * 0.84 + rng.uniform(-0.26, 0.24)
        d.line(
            trace([root, root + [0.53, -0.62], root + [0.68 + 0.72 * f, -lng]]),
            (70, 48, 43, int(95 + f * 83)),
            0.16 + 0.09 * f,
        )
    d.finish()
    # Preserve both original catchlights, asymmetric sclera/corners and native dark iris colour.
    region, u, v = area(rgb, (61, 289, 111, 339))
    dx = (u - 87.45) / 11.85
    dy = (v - 313.18) / 12.0
    rad = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    iris = smooth((1.0 - rad) / 0.085)
    rays = 0.72 * np.sin(61 * ang + rad * 5 + 1.7 * np.sin(9 * ang)) + 0.28 * np.cos(
        123 * ang - rad * 8
    )
    ring = np.exp(-(((rad - 0.68) / 0.21) ** 2))
    limbus = np.exp(-(((rad - 0.91) / 0.073) ** 2))
    pupil = np.exp(-((rad / 0.42) ** 6))
    region += iris[:, :, None] * (
        (ring * rays)[:, :, None] * [9.0, 6.6, 5.4]
        - limbus[:, :, None] * [6.6, 5.1, 4.0]
        - pupil[:, :, None] * [3.4, 3.1, 2.7]
    )
    # The upper glint is a wide dark-grey reflection in Lciay's eye. Resolve its soft edge in place.
    gl = np.exp(-(((u - 88.1) / 1.55) ** 2) - ((v - 308.65) / 0.68) ** 2)
    region += gl[:, :, None] * [17, 17, 18]


def textile(rgb, source, surface):
    k = rgb.shape[1] / 512
    fabric = chart_mask(
        surface,
        ["jacket", "sleeves", "collar", "shorts", "crown", "band", "hem", "cuff"],
    )
    # Cloth islands carry sewn metal/ribbons too. Neutral fibre response follows the actual paint.
    for box in [
        (0, 0, 330, 150),
        (198, 150, 329, 251),
        (0, 206, 215, 333),
        (329, 20, 512, 174),
    ]:
        region, u, v = area(rgb, box)
        x0, y0, x1, y1 = box
        patch = (
            cv2.resize(fabric[y0:y1, x0:x1], (u.shape[1], u.shape[0])).astype("f")
            / 255.0
        )
        luma = region.mean(2)
        neutral = smooth((48 - (region.max(2) - region.min(2))) / 28)
        cloth = patch * neutral * smooth((luma - 60) / 60)
        # Cotton drill has two picks over one, with a stagger at each warp thread. Longitudinal
        # yarn spacing and stitch scale follow the chart orientation at the rotated facing.
        rot = np.where((u > 210) & (u < 330), 0.11, np.where(v > 205, -0.19, 0.27))
        s = u * np.cos(rot) + v * np.sin(rot)
        t = v * np.cos(rot) - u * np.sin(rot)
        warp = s * 0.99 + 0.055 * np.sin(t * 0.69)
        weft = t * 1.13 + 0.045 * np.sin(s * 0.60)
        twill = (
            0.52 * np.cos(2 * np.pi * (warp + weft) / 3)
            + 0.31 * np.cos(2 * np.pi * warp)
            + 0.17 * np.cos(2 * np.pi * weft)
        )
        slub = np.sin(0.65 * s + 0.14 * np.sin(0.45 * t)) ** 11 * (
            0.36 + 0.64 * np.sin(0.072 * t + 0.5) ** 2
        )
        region += ((5.65 * twill + 1.7 * slub) * cloth * min(k / 2, 1))[:, :, None] * [
            0.97,
            1.0,
            1.04,
        ]
    lower_shirt(rgb, source, chart_mask(surface, "waist"))
    tailoring(rgb)


def strands(rgb, source, surface):
    # Short individual filaments follow the structure tensor of the source locks. They inherit
    # the hue at their own root so all chestnut, honey and deep brown masses keep their placement.
    mask = chart_mask(surface, "hair").astype(bool) & (source[:, :, 3] > 220)
    lum = cv2.cvtColor(source[:, :, :3], cv2.COLOR_RGB2GRAY).astype("f")
    lum = cv2.GaussianBlur(lum, (0, 0), 1.1)
    dx = cv2.Sobel(lum, cv2.CV_32F, 1, 0)
    dy = cv2.Sobel(lum, cv2.CV_32F, 0, 1)
    field = (
        0.5
        * np.arctan2(
            cv2.GaussianBlur(2 * dx * dy, (0, 0), 2.25),
            cv2.GaussianBlur(dx * dx - dy * dy, (0, 0), 2.25),
        )
        + np.pi * 0.5
    )
    direction = np.stack([np.cos(field), np.sin(field)], axis=-1)
    rng = np.random.default_rng(3893)
    d = Drawing(rgb, (258, 140, 512, 512))
    ys, xs = np.nonzero(mask)
    for i in rng.integers(0, len(ys), size=3800):
        y, x = ys[i], xs[i]
        p = np.array([x + rng.random(), y + rng.random()])
        pts = [p.copy()]
        direct = direction[y, x].copy()
        for _ in range(int(rng.integers(3, 11))):
            p = p + direct * 0.97
            xx, yy = p.astype(int)
            if xx < 258 or xx > 511 or yy < 140 or yy > 511 or not mask[yy, xx]:
                break
            tangent = direction[yy, xx]
            direct = direct * 0.37 + 0.63 * tangent * (
                1 if np.dot(direct, tangent) > 0 else -1
            )
            pts.append(p.copy())
        if len(pts) < 3:
            continue
        bias = rng.choice([-1, 1]) * rng.uniform(24, 53)
        tone = np.clip(
            source[y, x, :3] + bias * np.array([1, 0.85, 0.64]), 0, 253
        ).astype(int)
        d.line(
            pts, (*map(int, tone), int(rng.integers(74, 154))), rng.uniform(0.16, 0.46)
        )
    d.finish()


def headwear(rgb):
    # Original crowned wing and gold wreath, inside the original leather escutcheon.
    # Trace the silver quills and veins on top of the old emblem so the negative spaces survive.
    d = Drawing(rgb, (396, 24, 512, 141))
    cx = 453.55
    for side in [-1, 1]:

        def stroke(points, tint, width):
            d.line(trace([(cx + side * x, y) for x, y in points]), tint, width)

        stroke(
            [
                (0.7, 52.9),
                (1.8, 47.2),
                (3.3, 45.1),
                (6.0, 44.9),
                (9.5, 47.3),
                (13.7, 51.4),
                (17.4, 53.1),
            ],
            (222, 220, 209, 238),
            0.69,
        )
        for j in range(4):
            stroke(
                [
                    (2.7 + j * 1.1, 50.1 + j * 0.04),
                    (3.5 + j * 1.95, 48 + j * 0.34),
                    (5.1 + j * 2.57, 48.1 + j * 0.86),
                    (6.7 + j * 3.05, 50.4 + j * 0.78),
                ],
                (237, 231, 213, 225),
                0.42,
            )
        stroke(
            [
                (1.0, 71.0),
                (5.0, 71.9),
                (9.0, 69.9),
                (10.7, 66.1),
                (10.1, 61.2),
                (13.0, 55.7),
            ],
            (223, 173, 70, 228),
            0.65,
        )
        for x, y, tilt in [
            (3, 71.5, -0.65),
            (5, 71.6, -0.32),
            (7.7, 70.6, 0.2),
            (9.7, 68.5, 0.65),
            (10.4, 66, 1.0),
            (10.3, 63.2, 1.16),
            (11.7, 59.6, 1.26),
        ]:
            for leaf in [-1, 1]:
                stroke(
                    [
                        (x, y),
                        (x + 0.62 + leaf * 0.93, y - 0.78),
                        (x + 1 + leaf * 1.37, y - 1.54 - tilt * 0.3),
                    ],
                    (247, 204, 95, 211),
                    0.45,
                )
    for base_y in [95.8, 132.0]:
        x = np.linspace(407, 507, 220)
        base = base_y + 0.0009 * (x - 456.5) ** 2
        d.line(np.c_[x, base], (210, 159, 63, 244), 0.48)
        for i in np.arange(407, 506, 0.97):
            y = base_y + 0.0009 * (i - 456.5) ** 2
            d.line([[i, y - 0.68], [i + 0.66, y + 0.41]], (243, 202, 107, 207), 0.21)
    seam(
        d,
        [
            (399.4, 47.4),
            (416, 38.2),
            (432, 32.0),
            (449.8, 29.0),
            (468, 30.6),
            (488, 38.1),
            (506, 46.0),
        ],
        0.83,
    )
    d.finish()


def author_colour(rgb, original, surface, size):
    # Start each bake from the palette pixels of Lciay's own Studio model.
    # Denoise only colour-quantisation speckle; source silhouettes are retained as paint guides.
    base = cv2.bilateralFilter(rgb, 5, 24, 1.8)
    emblem = np.zeros((512, 512), np.uint8)
    for outline in [
        [
            (130, 37),
            (137, 33),
            (143, 36),
            (144, 39),
            (147, 37),
            (162, 44),
            (165, 34),
            (170, 37),
            (176, 44),
            (160, 82),
            (149, 80),
            (155, 60),
            (141, 51),
            (140, 48),
            (137, 48),
            (133, 50),
            (129, 46),
        ]
    ]:
        cv2.fillPoly(emblem, [np.asarray(outline, np.int32)], 255)
    base = cv2.inpaint(base, emblem, 4.2, cv2.INPAINT_TELEA)
    out = cv2.resize(base, (size, size), interpolation=cv2.INTER_CUBIC).astype(
        np.float32
    )
    skin = chart_mask(surface, ["waist", "face", "neck", "legs", "nostril", "mouth"])
    typical = (rgb[:, :, 0].astype("f") > rgb[:, :, 1] + np.float32(10)) & (
        rgb[:, :, 0].astype("f") > rgb[:, :, 2] + np.float32(15)
    )
    skin = cv2.resize((skin / 255 * typical).astype("f"), (size, size))
    skin_colour(out, surface, skin)
    textile(out, original, surface)
    portrait(out)
    headwear(out)
    strands(out, original, surface)
    return out
