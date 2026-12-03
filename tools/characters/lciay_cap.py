"""The asymmetric peaked crown and die-struck officer's insignia in Studio bind space."""

import numpy as np
from scipy.interpolate import CubicSpline
from lciay_surface import unit
from lciay_details import curve, tube

# The twelve landmarks are the outside piping of this particular original cap.
RIM = np.array(
    [
        [-114.8, 1690.4, 80.8],
        [-111, 1669.2, 28.5],
        [-82.8, 1653.9, -17.7],
        [-34.8, 1645.6, -51.4],
        [32.8, 1655.2, -51],
        [76.2, 1676.5, -17],
        [98.6, 1699, 29.3],
        [96, 1720.1, 81.9],
        [70.4, 1741.8, 131.7],
        [17, 1761.1, 172.7],
        [-51.1, 1751.5, 172.3],
        [-96.5, 1717.8, 131.2],
    ]
)
CENTER = np.array([-7.0, 60.0])


def polar(p):
    return np.mod(np.arctan2(p[:, 0], p[:, 1]), 2 * np.pi)


REL = RIM[:, [0, 2]] - CENTER
ORDER = polar(REL).argsort()
REL = REL[ORDER]
ANG = polar(REL)
PERIOD = np.r_[ANG, ANG[0] + 2 * np.pi]
RAD = np.linalg.norm(REL, axis=1)
RADIUS = CubicSpline(PERIOD, np.r_[RAD, RAD[0]], bc_type="periodic")
HEIGHT = CubicSpline(PERIOD, np.r_[RIM[ORDER, 1], RIM[ORDER[0], 1]], bc_type="periodic")


def shape_cap(p, n):
    if not len(p):
        return p, n
    d = p[:, [0, 2]] - CENTER
    theta = polar(d)
    theta = np.where(theta < ANG[0], theta + 2 * np.pi, theta)
    i = np.searchsorted(PERIOD, theta, side="right") - 1
    i = np.clip(i, 0, len(ANG) - 1)
    b = REL[(i + 1) % len(ANG)]
    a = REL[i]
    ray = unit(d)

    def cross(left, right):
        return left[:, 0] * right[:, 1] - left[:, 1] * right[:, 0]

    chord = (
        cross(a, b)
        / np.maximum(abs(cross(ray, b - a)), 1.0e-6)
        * np.sign(cross(ray, b - a))
    )
    radius = np.linalg.norm(d, axis=1)
    correction = (RADIUS(theta) - chord) * np.clip(
        radius / np.maximum(chord, 1), 0, 1.1
    ) ** 3
    spread = np.clip((p[:, 1] - HEIGHT(theta) + 68) / 40, 0, 1)
    delta = ray * (correction * spread)[:, None]
    p = p.copy()
    p[:, 0] += delta[:, 0]
    p[:, 2] += delta[:, 1]
    p[:, 1] += 0.14 * delta[:, 0] + 0.45 * delta[:, 1]
    # A soft, slightly offset crown above the standing front; small tension folds
    # die out before reaching the dark band.
    crown = np.clip((p[:, 1] - HEIGHT(theta) + 10) / 15, 0, 1)
    p[:, 1] += (
        3.4 * np.exp(-(((p[:, 0] + 15) / 67) ** 2) - ((p[:, 2] - 61) / 82) ** 2)
        + 0.9 * np.cos(4 * theta + 0.3) * np.exp(-(((radius - 78) / 22) ** 2))
    ) * crown
    return p, n


def insignia(surface, level):
    if level < 2:
        return []
    parts = []

    def line(label, knots, radius, color):
        points = curve(knots, 7 if level == 2 else 18)
        if "Laurel" in label or "laurel" in label:
            points[:, 1] = 83 + (points[:, 1] - 63) * 0.72
            points[:, 0] += 3
            p, n, _, w = surface.query("band", points)
        else:
            p, n, _, w = surface.query("crown", points)
        t = np.linspace(0, 1, len(p))
        line = p + n * (2.75 + radius * 0.72)
        parts.append(
            tube(
                label,
                line,
                n,
                w,
                radius * (0.14 + 0.86 * np.sin(np.pi * t) ** 0.54),
                color,
                "metal",
                5 if level == 2 else 7,
                0.74,
            )
        )

    silver = [0.78, 0.79, 0.76]
    gilt = [0.78, 0.51, 0.13]
    # The source insignia has a spread silver eagle over twin gold wreaths.
    for sign in [-1, 1]:

        def mirror(coords):
            return [(453 + sign * (u - 453), v) for u, v in coords]

        line(
            "Eagle wing shoulder",
            mirror(
                [
                    (453, 50),
                    (456, 48.8),
                    (458.8, 45.6),
                    (461.1, 45.2),
                    (463.5, 47.5),
                    (466, 49.5),
                    (471, 52.7),
                ]
            ),
            0.77,
            silver,
        )
        for j in range(3):
            line(
                "Wing feather",
                mirror(
                    [
                        (460 + j * 1.5, 48 + j * 0.7),
                        (463.4 + j * 1.5, 51.3 + j * 0.45),
                        (465.8 + j * 1.45, 52.1 + j * 0.1),
                    ]
                ),
                0.43,
                silver,
            )
        line(
            "Laurel branch",
            mirror(
                [(453, 69.3), (456.4, 71.8), (462, 71.6), (465.9, 66), (467.3, 60.2)]
            ),
            0.73,
            gilt,
        )
        for j in range(3):
            u, v = [(460, 70.9), (463.3, 68.4), (465.2, 65.2)][j]
            line(
                "Gilt laurel leaf",
                mirror([(u, v), (u + 1.8, v - 1.6), (u + 3.0, v - 2.1)]),
                0.67,
                gilt,
            )
    line(
        "Central eagle breast",
        [(451.2, 48.7), (452.9, 50.4), (452.5, 54.4), (453.5, 58.3), (454.2, 60.3)],
        0.85,
        silver,
    )
    return parts
