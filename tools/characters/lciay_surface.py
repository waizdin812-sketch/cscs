"""Sample Lciay's indexed Studio geometry and its painted UV landmarks in bind-space mm."""

from dataclasses import dataclass
from lciay_contours import Contours
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def unit(v):
    v = np.asarray(v)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.0e-12)


@dataclass
class Part:
    name: str
    mat: str
    xyz: np.ndarray
    faces: np.ndarray
    uv: np.ndarray
    weights: np.ndarray
    normals: np.ndarray
    color: np.ndarray | None = None


def mesh_normals(x, f, reference=None):
    v = x[f]
    cross = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    if reference is not None and (cross * reference[f].mean(1)).sum() < 0:
        f[:] = f[:, ::-1]
        cross = -cross
    normals = np.zeros_like(x, dtype=float)
    for c in range(3):
        np.add.at(normals, f[:, c], cross)
    return unit(normals)


def grid_faces(rows, cols, wrap=False):
    row, col = np.meshgrid(
        np.arange(rows - 1), np.arange(cols if wrap else cols - 1), indexing="ij"
    )
    a = row * cols + col
    b = row * cols + (col + 1) % cols
    return np.stack(
        [np.stack([a, b, a + cols], -1), np.stack([b, b + cols, a + cols], -1)], -2
    ).reshape(-1, 3)


# UV islands are selected by immutable original Studio vertex IDs, including separately
# mirrored charts. This avoids guessing identity from colour or recomputing cluster IDs.
ISLANDS = {
    "face": [1],
    "nostril": [1020],
    "mouth": [2937],
    "eyes": [520, 500],
    "jacket": [99, 1115, 253, 809, 3535, 4181],
    "collar": [1296, 3285, 3237],
    "sleeves": [346, 300, 2112, 2022],
    "cuff": [782, 759],
    "neck": [181],
    "waist": [205],
    "shorts": [156, 3291],
    "hem": [1730, 1102],
    "legs": [323, 277],
    "old_pumps": [597, 2909, 1180, 3635, 540, 2755, 1076, 3480],
    "crown": [2193, 2631],
    "band": [1820, 1555, 3014],
    "visor": [1577, 1588],
}


class StudioSurface:
    def __init__(self, asset):
        p = asset.doc["meshes"][0]["primitives"][0]
        a = p["attributes"]
        self.x = asset.read(a["POSITION"]).astype(float) * 1000
        self.n = unit(asset.read(a["NORMAL"]).astype(float))
        self.uv = asset.read(a["TEXCOORD_0"]).astype(float) * 512
        self.f = asset.read(p["indices"]).reshape(-1, 3)
        self.nj = len(asset.doc["skins"][0]["joints"])
        self.w = np.zeros((len(self.x), self.nj))
        np.add.at(
            self.w,
            (np.arange(len(self.x))[:, None], asset.read(a["JOINTS_0"])),
            asset.read(a["WEIGHTS_0"]),
        )
        _, iv = np.unique(
            np.round(np.c_[self.x * 0.001, self.uv / 512], 6),
            axis=0,
            return_inverse=True,
        )
        fi = iv[self.f]
        _, labels = connected_components(
            coo_matrix(
                (np.ones(fi.size), (fi.ravel(), np.roll(fi, 1, axis=1).ravel())),
                shape=(iv.max() + 1,) * 2,
            ),
            directed=False,
        )
        self.tags = {
            name: np.isin(labels[fi[:, 0]], labels[iv[anchor]])
            for name, anchor in ISLANDS.items()
        }
        self.tags["hair"] = ~np.any(list(self.tags.values()), axis=0)
        _, id3 = np.unique(np.round(self.x, 3), axis=0, return_inverse=True)
        smooth = np.zeros((id3.max() + 1, 3))
        np.add.at(smooth, id3, self.n)
        self.pn = unit(smooth)[id3]
        # Do not round over the rim geometrically shared with the independent hand.
        self.bend = 1 - np.clip((np.abs(self.x[:, 0]) - 330) / 20, 0, 1) * np.clip(
            (1067 - self.x[:, 1]) / 12, 0, 1
        )
        # Curvature belongs to a welded edge, so adjacent tessellation densities can
        # meet on a straight shared boundary without opening the lips or nose shell.
        tags = list(self.tags)
        tag = np.argmax(np.stack(list(self.tags.values())), axis=0)
        # Subdivision samples the Studio mesh. Use just enough curvature to
        # soften its angular limb cross-sections while keeping the measured
        # outline. Other charts and shared boundaries keep the original cage.
        strength = {"legs": 0.40, "sleeves": 0.43, "jacket": 0.24,
                    "shorts": 0.24, "waist": 0.22}
        fac = self.f
        pairs = [(0, 1), (1, 2), (2, 0)]
        edge_tags = {}
        for ti, tri in enumerate(id3[fac]):
            for a, b in pairs:
                key = tuple(sorted((tri[a], tri[b])))
                edge_tags.setdefault(key, set()).add(tag[ti])
        self.curves = []
        for a, b in pairs:
            direction = self.x[fac[:, b]] - self.x[fac[:, a]]
            na = self.pn[fac[:, a]]
            nb = self.pn[fac[:, b]]
            offset = (direction * na).sum(1)[:, None] * na - (direction * nb).sum(1)[
                :, None
            ] * nb
            amounts = np.array(
                [
                    strength.get(tags[t], 0.0)
                    if len(edge_tags[tuple(sorted((v[a], v[b])))]) == 1
                    else 0.0
                    for t, v in zip(tag, id3[fac])
                ]
            )
            amounts *= np.minimum(self.bend[fac[:, a]], self.bend[fac[:, b]])
            self.curves.append(offset * amounts[:, None])
        self.contours = Contours(self, id3)
        self._queries = {}

    def mask(self, names):
        if isinstance(names, str):
            names = [names]
        return np.any([self.tags[n] for n in names], axis=0)

    def query(self, names, points, mode="uv", side=0):
        """Barycentric projection on the selected atlas charts or frontmost XY surface."""
        key = (tuple([names] if isinstance(names, str) else names), mode, side)
        if key not in self._queries:
            ids = np.flatnonzero(self.mask(names))
            face = self.f[ids]
            if side:
                ids = ids[self.x[face, 0].mean(1) * side >= -0.01]
            face = self.f[ids]
            coord = self.uv[face] if mode == "uv" else self.x[face][:, :, [1, 2] if mode=="yz" else [0, 1]]
            a, b, c = coord.transpose(1, 0, 2)
            mat = np.stack([b - a, c - a], -1)
            ok = np.abs(np.linalg.det(mat)) > 1.0e-6
            self._queries[key] = ids[ok], a[ok], np.linalg.inv(mat[ok])
        ids, a, inv = self._queries[key]
        points = np.atleast_2d(points)
        result = []
        for q in points:
            vw = np.einsum("ijk,ik->ij", inv, q - a)
            w = np.c_[1 - vw.sum(1), vw]
            valid = w.min(1) >= -0.00001
            if valid.any():
                if mode in ["xy","yz"]:
                    depth = (w * self.x[self.f[ids], 0 if mode=="yz" else 2]).sum(1)*(side if mode=="yz" else 1)
                    tri = int(np.argmax(np.where(valid, depth, -np.inf)))
                else:
                    tri = np.argmax(w.min(1))
            else:
                tri = np.argmax(w.min(1))
            bary = np.clip(w[tri], 0, 1)
            result.append((ids[tri], bary / bary.sum()))
        fi = np.array([t[0] for t in result])
        bary = np.array([t[1] for t in result])
        return self.eval(fi, bary)

    def eval(self, fi, b):
        faces = self.f[fi]
        p = self.x[faces]
        pos = (p * b[:, :, None]).sum(1)
        # Project a point in the triangle onto the tangent planes at its corners;
        # shared edges evaluate identically across UV and material boundaries.
        curvature = np.zeros_like(pos)
        for (a, c), offset in zip([(0, 1), (1, 2), (2, 0)], self.curves):
            curvature -= (b[:, a] * b[:, c])[:, None] * offset[fi]
        length = np.linalg.norm(curvature, axis=1, keepdims=True)
        pos += curvature * np.minimum(1.0, 2.0 / np.maximum(length, 1.0e-10))
        self.contours.apply(fi, b, pos)
        normal = unit((self.n[faces] * b[:, :, None]).sum(1))
        crown=(self.tags["crown"]|self.tags["band"])[fi]
        normal[crown]=unit((self.pn[faces[crown]]*b[crown,:,None]).sum(1))
        uv = (self.uv[faces] * b[:, :, None]).sum(1)
        weights = (self.w[faces] * b[:, :, None]).sum(1)
        return pos, normal, uv, weights

    def retopology(self, name, div):
        ids = np.flatnonzero(self.tags[name])
        coords = [(i, j) for i in range(div + 1) for j in range(div - i + 1)]
        corner = {v: k for k, v in enumerate(coords)}
        tris = []
        for i in range(div):
            for j in range(div - i):
                a, b, c = corner[(i, j)], corner[(i + 1, j)], corner[(i, j + 1)]
                tris.append((a, b, c))
                if i + j + 1 < div:
                    tris.append((b, corner[(i + 1, j + 1)], c))
        bc = np.array([[1 - (i + j) / div, i / div, j / div] for i, j in coords])
        fi = np.repeat(ids, len(bc))
        x, n, uv, w = self.eval(fi, np.tile(bc, (len(ids), 1)))
        f = (
            np.array(tris)[None] + np.arange(len(ids))[:, None, None] * len(bc)
        ).reshape(-1, 3)
        # Index the resulting UV charts. Hard normals and mirrored UVs stay editable.
        _, pick, inv = np.unique(
            np.round(np.c_[x, uv, n], 5), axis=0, return_index=True, return_inverse=True
        )
        return Part(name, "atlas", x[pick], inv[f], uv[pick] / 512, w[pick], n[pick])
