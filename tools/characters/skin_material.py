"""Embedded bilateral hand atlas in wrist-space millimetres; appearance varies by role."""

from io import BytesIO
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

# Wrist swatches from the corresponding original character atlas (sRGB).
SKIN = {
    "lciay": ((207, 160, 143), (0.027, 0.25, 0.24)),
    "jennifer": ((178, 117, 96), (0.55, 0.235, 0.20)),
}
XMIN, XSPAN, YSPAN = -12.0, 235.0, 195.0


def embed(asset, pixels, label):
    out = BytesIO()
    Image.fromarray(np.clip(pixels, 0, 255).astype("uint8")).save(out, format="PNG")
    data = out.getvalue()
    asset.binary.extend(bytes(-len(asset.binary) % 4))
    doc = asset.doc
    view = len(doc["bufferViews"])
    doc["bufferViews"].append(
        dict(buffer=0, byteOffset=len(asset.binary), byteLength=len(data))
    )
    asset.binary.extend(data)
    source = len(doc["images"])
    doc["images"].append(dict(name=label, bufferView=view, mimeType="image/png"))
    doc["textures"].append(dict(source=source))
    return {"index": len(doc["textures"]) - 1}


def texture_skin(asset, material, hand, role, wrists):
    """Paint perfusion, web and flexion creases, pores and a roughness map."""
    size = 512
    row, col = np.mgrid[:size, :size]
    x = XMIN + (col + 0.5) * XSPAN / size
    y = ((row + 0.5) / size - 0.5) * YSPAN
    phase = np.random.default_rng(5193)
    noise = phase.normal(size=x.shape)
    coarse = gaussian_filter(noise, 12)
    coarse /= max(coarse.std(), 0.001)
    maps = []
    rough_maps = []
    normal_maps = []
    for palm in (False, True):
        blush = np.zeros_like(x)
        fold = np.zeros_like(x)
        for i in range(5):
            p = hand.pivots[i]
            axis = (p[2] - p[0]) / 0.72
            t = ((x - p[0, 0]) * axis[0] + (y - p[0, 1]) * axis[1]) / sum(axis[:2] ** 2)
            lateral = (
                (x - p[0, 0]) * axis[1] - (y - p[0, 1]) * axis[0]
            ) / np.linalg.norm(axis[:2])
            zone = np.exp(-((lateral / 8.0) ** 2))
            blush += zone * (
                0.48 * np.exp(-(((t - 0.44) / 0.12) ** 2))
                + 0.7 * np.exp(-(((t - 0.89) / 0.17) ** 2))
            )
            for jt in [0.07, 0.44, 0.72]:
                for delta in [-0.021, 0.017]:
                    fold += zone * np.exp(
                        -(((t - jt - delta - 0.00027 * lateral**2) / 0.009) ** 2)
                    )
        if palm:
            # Softer warm pads and intermittent palmar creases, visible at close range.
            fold += 0.40 * np.exp(
                -(((x - 86 - 0.21 * y + 0.003 * y * y) / 0.9) ** 2) - (y / 28) ** 6
            )
            blush += 0.58 * np.exp(
                -(((x - 72) / 24) ** 2) - ((y + 20) / 18) ** 2
            ) + 0.28 * np.exp(-(((x - 81) / 23) ** 2) - ((y - 24) / 15) ** 2)
            fold += np.exp(
                -(((x - 97 - 0.24 * y + 0.004 * y * y) / 1.25) ** 2) - (y / 34) ** 6
            )
            fold += np.exp(
                -(((y + 4 + 0.010 * (x - 70) ** 2) / 1.15) ** 2) - ((x - 68) / 23) ** 4
            )
        fade = np.clip((x - 30) / 38, 0, 1)
        # A vein follows a shallow curved course across the dorsum and fades before the MCPs.
        vein = np.zeros_like(x)
        if not palm:
            for offset, slope, strength in [
                (-17, 0.24, 0.75),
                (7, -0.15, 0.50),
                (20, -0.46, 0.36),
            ]:
                path = offset + slope * (x - 56) + 2.4 * np.sin(x / 13 + offset * 0.1)
                vein += strength * np.exp(
                    -(((y - path) / 1.7) ** 2) - ((x - 72) / 31) ** 4
                )
        blush = np.clip(blush * fade, 0, 1)
        base = (
            np.array(SKIN[role][0], float)
            + np.array([2.0, -2.0, -1.0]) * fade[:, :, None]
        )
        grain = (0.9 * noise + 1.4 * coarse) * fade
        color = (
            base
            + blush[:, :, None] * [17, -13, -9]
            + vein[:, :, None] * [-5, 0, 2]
            + grain[:, :, None]
            - fold[:, :, None] * [8, 10, 8]
        )
        # Wrist swatches are blended into these charts below.
        join = wrist_fade(x)
        maps.append(color)
        height = fade * (
            0.048 * gaussian_filter(noise, 0.6)
            + 0.11 * coarse
            - 0.24 * fold
            + 0.21 * vein
        )
        dv, du = np.gradient(height)
        gradient = np.stack(
            [-du * size / XSPAN, -dv * size / YSPAN, np.ones_like(x)], axis=2
        )
        gradient /= np.linalg.norm(gradient, axis=2, keepdims=True)
        normal_maps.append((gradient + 1) * 127.5)
        rough = np.clip(
            0.54 + 0.045 * noise + 0.035 * coarse + 0.05 * fold - 0.035 * blush,
            0.34,
            0.80,
        )
        rough_maps.append(
            np.stack(
                [
                    np.full_like(x, 255),
                    (rough * (1 - join) + join) * 255,
                    np.zeros_like(x),
                ],
                axis=-1,
            )
        )
    maps = [
        color * (1 - join[:, :, None])
        + 255 * join[:, :, None] * wrist_pixels(y, rim, swatches, chart)
        for rim, swatches in wrists
        for chart, color in enumerate(maps)
    ]
    material["normalTexture"] = embed(
        asset, np.vstack(normal_maps * 2), role + "_HandNormal"
    )
    pbr = material["pbrMetallicRoughness"]
    pbr.update(
        baseColorFactor=[1, 1, 1, 1],
        roughnessFactor=1,
        baseColorTexture=embed(asset, np.vstack(maps), role + "_HandColor"),
        metallicRoughnessTexture=embed(
            asset, np.vstack(rough_maps * 2), role + "_HandRoughness"
        ),
    )


def map_skin(points, normals, triangles, weights, hand_side):
    # Two planar charts keep palmar creases off the dorsum and share both hands' textures.
    side = (normals[triangles, 2].mean(axis=1) < 0).astype(int)
    corners = np.column_stack((triangles.ravel(), side.repeat(3)))
    unique, idx = np.unique(corners, axis=0, return_inverse=True)
    vertex, chart = unique.T
    p = points[vertex]
    uv = np.column_stack(
        (
            (p[:, 0] - XMIN) / XSPAN,
            (p[:, 1] / YSPAN + 0.5 + chart + 2 * hand_side) * 0.25,
        )
    )
    return p, normals[vertex], idx.reshape(-1, 3), weights[vertex], uv


def wrist_fade(x):
    t = np.clip((60 - x) / 32, 0, 1)
    return t * t * (3 - 2 * t)


def sample_wrist(asset, primitive, indices):
    """Read original texture in the same UV convention as the glTF sampler."""
    doc = asset.doc
    material = doc["materials"][primitive["material"]]["pbrMetallicRoughness"]
    texture = doc["textures"][material["baseColorTexture"]["index"]]
    view = doc["bufferViews"][doc["images"][texture["source"]]["bufferView"]]
    start = view.get("byteOffset", 0)
    pixels = (
        np.asarray(
            Image.open(
                BytesIO(asset.binary[start : start + view["byteLength"]])
            ).convert("RGB"),
            float,
        )
        / 255
    )
    uv = asset.read(primitive["attributes"]["TEXCOORD_0"])[indices]
    x, y = (uv * pixels.shape[1::-1] - 0.5).T
    col, row = np.floor(x).astype(int), np.floor(y).astype(int)
    rgb = np.zeros((len(indices), 3))
    for u in (0, 1):
        for v in (0, 1):
            weight = (1 - np.abs(x - col - u)) * (1 - np.abs(y - row - v))
            rgb += (
                weight[:, None]
                * pixels[(row + v) % pixels.shape[0], (col + u) % pixels.shape[1]]
            )
    return rgb


def match_wrist_normals(points, normals, rim, rim_normals):
    # Interpolate around the original cut loop. Reset to neutral before the
    # base material reaches the knuckles so finger and nail colours stay authored.
    center = rim[:, 1:].mean(0)

    def angles(p):
        q = p[:, 1:] - center
        return np.arctan2(q[:, 1], q[:, 0])

    a, b = angles(points), angles(rim)

    def around(values):
        return np.column_stack([np.interp(a, b, v, period=2 * np.pi) for v in values.T])

    # Preserve the source limb's shading on both sides of the join.
    seam = np.clip(1 - (points[:, 0] - around(rim[:, :1])[:, 0]) / 13, 0, 1)[:, None]
    blend = normals * (1 - seam) + seam * around(rim_normals)
    return blend / np.maximum(1.0e-8, np.linalg.norm(blend, axis=1, keepdims=True))


def wrist_pixels(y, rim, swatches, chart):
    """Intersect scanlines through the actual wrist polygon for each UV chart."""
    center = rim[:, 1:].mean(0)
    order = np.arctan2(rim[:, 2] - center[1], rim[:, 1] - center[0]).argsort()
    wire = rim[order, 1:]
    colors = swatches[order]
    ys = np.clip(y[:, 0], wire[:, 0].min() + 1.0e-5, wire[:, 0].max() - 1.0e-5)
    a, b = wire, np.roll(wire, -1, axis=0)
    span = b[:, 0] - a[:, 0]
    t = (ys[:, None] - a[:, 0]) / np.where(np.abs(span) < 1e-7, np.inf, span)
    z = a[:, 1] + t * (b[:, 1] - a[:, 1])
    valid = (t >= 0) & (t <= 1) & (np.abs(span) > 1e-7)
    edge = np.argmax(np.where(valid, z if chart == 0 else -z, -np.inf), axis=1)
    blend = t[np.arange(len(ys)), edge, None]
    return ((1 - blend) * colors[edge] + blend * colors[(edge + 1) % len(wire)])[
        :, None, :
    ]


def texture_nails(asset, material, tint, role):
    y, x = np.mgrid[:64, :64]
    t, u = (x + 0.5) / 32 - 1, (y + 0.5) / 32 - 1
    lunula = 0.14 * np.exp(-(((t + 0.71 + 0.25 * u * u) / 0.21) ** 2) - (u / 0.83) ** 4)
    free = np.clip((t - 0.77) / 0.23, 0, 1) * 0.22
    color = (
        np.asarray(tint) * (1 - lunula - free)[:, :, None]
        + [0.64, 0.46, 0.40] * lunula[:, :, None]
        + [0.73, 0.64, 0.53] * free[:, :, None]
    )
    srgb = np.where(
        color <= 0.0031308, 12.92 * color, 1.055 * color ** (1 / 2.4) - 0.055
    )
    material["pbrMetallicRoughness"]["baseColorTexture"] = embed(
        asset, 255 * srgb, role + "_Nail"
    )
