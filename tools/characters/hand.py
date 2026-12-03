"""Subdivision hand cage in wrist space. Dimensions are millimetres."""

import numpy as np
from collections import defaultdict


def unit(v):
    return v / np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


class Hand:
    digits = ("Index", "Middle", "Ring", "Little", "Thumb")

    def __init__(self, glove=False):
        self.xyz, self.faces, self.weights = [], [], []
        self.pivots = {}
        self.nails = []
        self.glove = glove
        self.palm()

    def vertex(self, xyz, joint=0):
        self.xyz.append(np.array(xyz, float))
        self.weights.append(np.eye(16)[joint])
        return len(self.xyz) - 1

    def palm(self):
        # Across the hand: radial edge, knuckle, web, knuckle ... ulnar edge.
        self.rows = []
        for row, (x, half_width, top, pad) in enumerate(
            [
                (32, 30, 19, 14),
                (40, 32, 20, 15),
                (54, 39, 22, 18),
                (70, 43, 22, 18),
                (90, 45, 19, 15),
                (108, 44, 16, 11),
            ]
        ):
            if not self.glove:
                # Taper below the knuckles, preserving the measured wrist opening.
                half_width *= 1 - 0.088 * min(1, row / 3)
                top *= 0.91
                pad *= 0.94
            faces = []
            for layer in [1, -1]:
                line = []
                for col in range(9):
                    u = (col - 4) / 4
                    arch = 1 - u * u
                    # Metacarpal heads rise across the dorsum; valleys recede at the webs.
                    distal = (row / 5) ** 3
                    dx = distal * (7 * arch - 8 * u - (7 if col % 2 == 0 else 0))
                    dy = half_width * u + 3
                    bulge = 4 if col in (1, 7) and row in (2, 3) else 0
                    z = (
                        (top * (0.54 + 0.46 * arch) + (2 if col % 2 else 0))
                        if layer == 1
                        else -(pad * (0.6 + 0.4 * arch) + bulge)
                    )
                    line.append(self.vertex([x + dx, dy, z + 3]))
                faces.append(line)
            hi, lo = faces
            edge = [
                self.vertex((self.xyz[hi[i]] + self.xyz[lo[i]]) / 2) for i in (0, 8)
            ]
            self.rows.append((hi, lo, edge))
            if row == 0:
                continue
            ph, pl, pe = self.rows[-2]
            for c in range(8):
                self.faces.extend(
                    [
                        [ph[c], hi[c], hi[c + 1], ph[c + 1]],
                        [pl[c + 1], lo[c + 1], lo[c], pl[c]],
                    ]
                )
            for side, c in enumerate((0, 8)):
                if side == 0 and row in (2, 3):
                    continue  # opening for the thumb saddle
                self.faces.extend(
                    [
                        [ph[c], pe[side], edge[side], hi[c]],
                        [pe[side], pl[c], lo[c], edge[side]],
                    ]
                )
        hi, lo, edge = self.rows[-1]
        webs = (
            [edge[0]]
            + [self.vertex((self.xyz[hi[c]] + self.xyz[lo[c]]) / 2) for c in (2, 4, 6)]
            + [edge[1]]
        )
        for i, (length, radius, splay) in enumerate(
            [(80, 10.4, -5), (88, 10.7, -1), (81, 9.7, 4), (63, 8.3, 11)]
        ):
            c = i * 2
            loop = [
                hi[c],
                hi[c + 1],
                hi[c + 2],
                webs[i + 1],
                lo[c + 2],
                lo[c + 1],
                lo[c],
                webs[i],
            ]
            root = (self.xyz[hi[c + 1]] + self.xyz[lo[c + 1]]) / 2
            self.finger(i, loop, root, np.array([length, splay, -5.0]), radius)
        # Surface around the thumb socket follows the thenar pad into the palm.
        h1, l1, e1 = self.rows[1]
        h2, l2, _ = self.rows[2]
        h3, l3, e3 = self.rows[3]
        loop = [h1[0], h2[0], h3[0], e3[0], l3[0], l2[0], l1[0], e1[0]]
        self.finger(
            4, loop, np.array([55.0, -30.0, 0.0]), np.array([66.0, -44.0, -17.0]), 12
        )

    def finger(self, i, loop, root, axis, radius):
        if not self.glove:
            radius *= [0.83, 0.85, 0.82, 0.80, 0.87][i]
        base = 1 + i * 3
        # Independent local stations for MCP, PIP, DIP (CMC, MCP, IP on the thumb).
        fractions = np.array([0.0, 0.44, 0.72])

        def center(t):
            return root + axis * t + [0, 0, -4 * t * t]

        self.pivots[i] = np.array([center(t) for t in fractions])
        direction = unit(axis)
        lateral = unit(np.cross([0.0, 0.0, 1.0], direction))
        dorsal = unit(np.cross(direction, lateral))
        if i == 4:
            # Thumbnail faces outward around the radial side.
            dorsal = unit(dorsal * 0.66 - lateral * 0.75)
            lateral = unit(np.cross(dorsal, direction))
        theta = np.arange(8) * np.pi / 4
        ring_y = np.cos(theta)
        ring_z = np.sin(theta)
        circle = ring_y[:, None] * lateral + ring_z[:, None] * dorsal
        # Match the first cross-section to the actual perimeter of its socket.
        initial = unit(
            np.array([self.xyz[v] for v in loop])
            - np.mean([self.xyz[v] for v in loop], axis=0)
        )
        candidates = [
            np.roll(np.arange(8)[::sign], shift)
            for sign in (-1, 1)
            for shift in range(8)
        ]
        order = max(candidates, key=lambda order: np.sum(initial * circle[order]))
        for t, wide, thick in [
            (0.12, 1.0, 0.94),
            (0.30, 0.94, 0.88),
            (0.43, 1.04, 0.94),
            (0.51, 0.94, 0.87),
            (0.64, 0.81, 0.77),
            (0.72, 0.88, 0.82),
            (0.79, 0.78, 0.71),
            (0.91, 0.76, 0.70),
            (0.98, 0.57, 0.53),
            (1.02, 0.26, 0.25),
        ]:
            nxt = []
            joint = base + int(t >= 0.47) + int(t >= 0.75)
            for k in order:
                pad = 1.10 if ring_z[k] < 0 else 1.0
                p = center(t) + radius * (
                    ring_y[k] * wide * lateral + ring_z[k] * thick * pad * dorsal
                )
                nxt.append(self.vertex(p, joint))
            for a in range(8):
                b = (a + 1) % 8
                self.faces.append([loop[a], loop[b], nxt[b], nxt[a]])
            loop = nxt
        self.faces.append(loop)
        if not self.glove:
            self.nails.append(
                (center(0.874), direction, lateral, dorsal, radius, base + 2)
            )


def subdivide(points, faces, levels):
    """Catmull-Clark using the same affine stencils for joint weights and geometry."""
    p = np.asarray(points)
    for _ in range(levels):
        around = defaultdict(list)
        adjacent = defaultdict(list)
        centres = np.array([p[f].mean(0) for f in faces])
        for fi, f in enumerate(faces):
            for a, b in zip(f, f[1:] + f[:1]):
                around[tuple(sorted((a, b)))].append(fi)
                adjacent[a].append(fi)
        mid = []
        order = {}
        neighbours = defaultdict(list)
        boundary = defaultdict(list)
        for pair, fs in around.items():
            a, b = pair
            order[pair] = len(p) + len(mid)
            neighbours[a].append(b)
            neighbours[b].append(a)
            if len(fs) == 1:
                boundary[a].append(b)
                boundary[b].append(a)
                mid.append((p[a] + p[b]) / 2)
            else:
                assert len(fs) == 2
                mid.append((p[a] + p[b] + centres[fs].sum(0)) / 4)
        smooth = p.copy()
        for a, nb in neighbours.items():
            if a in boundary:
                smooth[a] = 0.75 * p[a] + 0.25 * p[boundary[a]].mean(0)
            else:
                n = len(nb)
                smooth[a] = (
                    centres[adjacent[a]].mean(0) + p[nb].mean(0) + (n - 2) * p[a]
                ) / n
        offset = len(p) + len(mid)
        p = np.vstack([smooth, mid, centres])
        quads = []
        for j, f in enumerate(faces):
            for i, a in enumerate(f):
                b = f[(i + 1) % len(f)]
                c = f[i - 1]
                quads.append(
                    [
                        a,
                        order[tuple(sorted((a, b)))],
                        offset + j,
                        order[tuple(sorted((c, a)))],
                    ]
                )
        faces = quads
    return p, np.array(faces)
