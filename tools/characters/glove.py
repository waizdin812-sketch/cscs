"""UV charts, leather, sewn panels and moulded knuckle protection for GSG9."""

import numpy as np
from scipy.ndimage import gaussian_filter

from skin_material import embed


# Dorsum, palm, both finger sides, fingertips and the cuff end share one atlas.
# Choose the dominant face normal to give the thin side walls their own UV area.
CHART_AXES = [(0, 1), (0, 1), (0, 2), (0, 2), (1, 2), (1, 2)]
CHART_ROWS = [0, 256, 512, 640, 768, 896, 1024]
LOW = np.array([-9, -87, -42])
SPAN = np.array([226, 153, 96])


def map_glove(points, normals, triangles, weights):
    average = normals[triangles].mean(1)
    axis = np.abs(average).argmax(1)
    chart = 2 * (2 - axis) + (average[np.arange(len(axis)), axis] < 0)
    corners = np.stack((triangles.ravel(), chart.repeat(3)), axis=1)
    pairs, indices = np.unique(corners, axis=0, return_inverse=True)
    vertex, charts = pairs.T
    normalized = (points[vertex] - LOW) / SPAN
    uv = np.zeros((len(vertex), 2))
    for i, (u, v) in enumerate(CHART_AXES):
        sel = charts == i
        uv[sel, 0] = normalized[sel, u]
        height = CHART_ROWS[i + 1] - CHART_ROWS[i]
        uv[sel, 1] = (CHART_ROWS[i] + normalized[sel, v] * height) / CHART_ROWS[-1]
    return points[vertex], normals[vertex], indices.reshape(-1, 3), weights[vertex], uv


def knuckles(hand, x, y):
    """Elliptical protectors taper into the leather on each side of the joint."""
    shell = np.zeros_like(x)
    lip = np.zeros_like(x)
    for digit in range(4):
        for joint, length, width in [(0, 13.0, 8.5), (1, 6.5, 5.2)]:
            cx, cy, _ = hand.pivots[digit][joint]
            radius = np.sqrt(((x - cx + 2) / length) ** 2 + ((y - cy) / width) ** 2)
            shell = np.maximum(shell, np.clip((1 - radius) / 0.26, 0, 1))
            lip = np.maximum(lip, np.exp(-(((radius - 0.88) / 0.11) ** 2)))
    return shell, lip


def shape_knuckles(points, hand):
    x, y, z = points.T
    shell, lip = knuckles(hand, x, y)
    facing = np.clip((z - 5) / 9, 0, 1)
    points[:, 2] += facing * (2.8 * shell + 0.65 * lip)


def glove_material(asset, material, hand):
    rng = np.random.default_rng(2261)
    colors, normals, packed = [], [], []
    for i, (u_axis, v_axis) in enumerate(CHART_AXES):
        height = CHART_ROWS[i + 1] - CHART_ROWS[i]
        row, col = np.indices((height, 512), dtype=float)
        u = LOW[u_axis] + (col + 0.5) / 512 * SPAN[u_axis]
        v = LOW[v_axis] + (row + 0.5) / height * SPAN[v_axis]
        rand = rng.normal(size=u.shape)
        hide = gaussian_filter(rand, 1.2)
        hide /= hide.std()
        mottling = gaussian_filter(rand, 5.6)
        mottling /= mottling.std()
        seam = np.zeros_like(u)
        thread = np.zeros_like(u)
        shell = np.zeros_like(u)
        lip = np.zeros_like(u)
        wear = np.zeros_like(u)
        grip = np.zeros_like(u)

        def sew(distance, along, extent):
            seam[:] = np.maximum(seam, extent * np.exp(-((distance / 1.16) ** 2)))
            dash = np.clip((np.cos(along * 2 * np.pi / 3.8) + 0.48) * 1.7, 0, 1)
            thread[:] = np.maximum(
                thread, extent * dash * np.exp(-(((distance - 1.2) / 0.56) ** 2))
            )

        if i == 0:
            # A bound back panel divides at the four fingers; the seam curves
            # inward at the wrist and opens out around the metacarpal heads.
            shell, lip = knuckles(hand, u, v)
            for digit in range(4):
                x, y, _ = hand.pivots[digit][0]
                t = np.clip((u - 53) / (x - 55), 0, 1)
                track = 2 + (y - 2) * (0.42 + 0.58 * t) - 5.2
                extent = np.clip((u - 46) / 6, 0, 1) * np.clip((x - 5 - u) / 7, 0, 1)
                sew(v - track, u, extent)
            sew(u - 40 + 0.07 * v, v, np.clip((39 - abs(v)) / 5, 0, 1))
            wear = 0.45 * lip + 0.18 * shell
        elif i == 1:
            # The palm overlays support the heel and pad below the finger roots.
            sew(u - 86 - 0.19 * v + 0.003 * v**2, v, np.exp(-((v / 32) ** 6)))
            sew(u - 54 + 0.008 * v**2, v, np.exp(-((v / 31) ** 6)))
            grip = np.clip((0.2 + np.sin(1.45 * u + 0.85 * v)) * 2, 0, 1)
            grip *= np.clip((0.2 + np.sin(1.45 * u - 0.85 * v)) * 2, 0, 1)
            grip *= np.clip((u - 49) / 20, 0, 1)
            wear = np.exp(-(((u - 78) / 26) ** 2) - ((v + 16) / 17) ** 2) * 0.72
        elif i in (2, 3):
            sew(v - 3, u, np.clip((u - 38) / 10, 0, 1))

        scuff = np.clip(mottling + 0.35 * rand, 0, 2) * wear
        leather = 65 + 2.0 * rand + 3.8 * hide + 2 * mottling + 11 * scuff
        rgb = np.stack((leather, leather - 5, leather - 10), axis=2)
        rgb += (-seam * 24 + thread * 50 - grip * 11)[:, :, None]
        rubber = 43 + 1.7 * rand + 3 * hide + 13 * lip + 12 * scuff
        rgb = (
            rgb * (1 - shell[:, :, None])
            + np.stack((rubber, rubber + 1, rubber), axis=2) * shell[:, :, None]
        )
        colors.append(rgb)
        relief = 0.13 * hide + 0.07 * rand - 0.37 * seam + 0.50 * thread
        relief += 0.44 * lip + 0.43 * grip
        dv, du = np.gradient(relief, SPAN[v_axis] / height, SPAN[u_axis] / 512)
        normal = np.stack((-du, -dv, np.ones_like(du)), axis=2)
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        normals.append((normal + 1) * 127.5)
        rough = np.clip(
            0.70 - 0.20 * wear + 0.09 * shell + 0.08 * thread + 0.035 * hide, 0.38, 0.92
        )
        packed.append(
            np.stack((np.full_like(u, 255), rough * 255, np.zeros_like(u)), axis=2)
        )

    material["name"] = "Hand"
    material["normalTexture"] = embed(asset, np.vstack(normals), "GSG9_GloveNormal")
    material["pbrMetallicRoughness"].update(
        baseColorFactor=[1, 1, 1, 1],
        roughnessFactor=1,
        baseColorTexture=embed(asset, np.vstack(colors), "GSG9_GloveLeather"),
        metallicRoughnessTexture=embed(asset, np.vstack(packed), "GSG9_GloveRoughness"),
    )
