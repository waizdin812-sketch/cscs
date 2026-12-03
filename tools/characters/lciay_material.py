"""Produce an embedded character atlas, tangent normals and packed material properties."""

from io import BytesIO
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from skin_material import embed
from lciay_pigment import area, author_colour, chart_mask, smooth
from lciay_bake import sculpt_normal_bake
from lciay_layers import NAVEL_SIZE


def embedded_pixels(asset, material=0):
    doc = asset.doc
    tex = doc["materials"][material]["pbrMetallicRoughness"]["baseColorTexture"][
        "index"
    ]
    image = doc["images"][doc["textures"][tex]["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    return np.array(
        Image.open(BytesIO(asset.binary[start : start + view["byteLength"]])).convert(
            "RGBA"
        )
    )


def material(name, color=(1, 1, 1), rough=0.5, metal=0.0):
    return dict(
        name=name,
        doubleSided=True,
        pbrMetallicRoughness=dict(
            baseColorFactor=[*color, 1], roughnessFactor=rough, metallicFactor=metal
        ),
    )


def appearance(asset, size, surface):
    original = embedded_pixels(asset)
    rgb, alpha = original[:, :, :3].copy(), original[:, :, 3]
    # Dilate valid hair colour into its transparent gutters before mipmapping.
    chroma = (
        rgb[:, :, 1].astype(float) > 1.7 * np.maximum(rgb[:, :, 0], rgb[:, :, 2])
    ) & (rgb[:, :, 1] > 80)
    holes = (alpha < 128) | chroma
    nearest = distance_transform_edt(holes, return_distances=False, return_indices=True)
    rgb[holes] = rgb[nearest[0][holes], nearest[1][holes]]
    color = author_colour(rgb, original, surface, size)
    # Warm occlusion confined to the sculpted umbilical floor. Both UV halves
    # meet at u=3.68 on this row and the adjacent abdomen keeps its own colour.
    local, u, v = area(color, (0, 196, 16, 224))
    center = 3.68 - .063 * (v - 206.13)
    hollow = np.exp(
        -((u - center) / (1.48 * NAVEL_SIZE)) ** 2
        - ((v - 206.3) / (3.54 * NAVEL_SIZE)) ** 2
    )
    hollow *= smooth((v - 196.5) / 2.5)
    local -= hollow[:, :, None] * [82, 94, 86]
    alpha = cv2.resize(
        np.where(holes, 0, alpha), (size, size), interpolation=cv2.INTER_LINEAR
    )
    # The colour has its own texel budget. The shared per-pixel material data is deliberately
    # calculated from the final base colour at the normal-map density of each LOD.
    detail = min(size, 1024)
    reference = cv2.resize(color, (detail, detail), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(reference, cv2.COLOR_RGB2GRAY)
    r, g, b = reference.transpose(2, 0, 1)
    y, x = (np.indices((detail, detail), dtype="float32") + 0.5) * 512 / detail

    def mask(names):
        return (
            cv2.resize(chart_mask(surface, names), (detail, detail)).astype("f") / 255
        )

    warm = np.clip((r - g - 7) / 14, 0, 1)
    skin = mask(["face", "neck", "waist", "legs", "mouth", "nostril"]) * warm
    hair = mask("hair")
    cloth = mask(["jacket", "sleeves", "shorts", "collar", "crown", "cuff", "hem"])
    cloth += mask("waist") * (1 - warm)
    cloth = np.clip(cloth, 0, 1)
    brass = (
        mask(["jacket", "band", "crown", "sleeves"])
        * np.clip((r - b - 31) / 36, 0, 1)
        * np.clip((g - b - 12) / 23, 0, 1)
        * np.clip((g - 36) / 49, 0, 1)
    )
    eye = mask("eyes")
    k = detail / 512
    yarn = np.cos(2 * np.pi * (x * 0.97 + y * 1.12) / 3) + 0.28 * np.sin(
        x * 5.98 - y * 0.32
    )
    rng = np.random.default_rng(1987)
    grain = gaussian_filter(rng.normal(size=gray.shape).astype("f"), 0.55)
    relief = 0.017 * skin * grain + 0.032 * cloth * yarn + 0.09 * brass
    relief += (
        0.0018
        * (gray - cv2.GaussianBlur(gray, (0, 0), 0.92 * k))
        * (cloth + 0.65 * hair)
    )
    dy, dx = np.gradient(relief)
    tangent = cv2.resize(
        sculpt_normal_bake(surface, detail),
        (detail, detail),
        interpolation=cv2.INTER_CUBIC,
    )
    norm = np.dstack([-dx * 0.59 * k, dy * 0.59 * k, np.ones_like(gray)])
    norm[:, :, :2] += tangent
    norm /= np.linalg.norm(norm, axis=2, keepdims=True)
    rough = (
        np.full_like(gray, 0.74)
        + 0.033 * cloth
        - 0.15 * skin
        - 0.19 * hair
        - 0.34 * brass
        + 0.018 * grain
    )
    rough = rough * (1 - eye) + 0.24 * eye
    packed = np.stack(
        [np.full_like(gray, 255), np.clip(rough, 0.18, 0.92) * 255, brass * 160], axis=2
    )
    pbr = asset.doc["materials"][0]["pbrMetallicRoughness"]
    pbr.update(
        baseColorTexture=embed(
            asset, np.dstack([color, alpha]), "Lciay identity and uniform colour"
        ),
        roughnessFactor=1,
        metallicFactor=1,
        metallicRoughnessTexture=embed(
            asset, packed, "Lciay fabric skin and insignia ORM"
        ),
    )
    asset.doc["materials"][0].update(
        name="Lciay uniform, face and coiffure",
        normalTexture=embed(
            asset, (norm + 1) * 127.5, "Lciay woven drill pores and badge normal"
        ),
        doubleSided=False,
    )
    return original


def transplant(asset, shoe):
    """Copy the leather material and its two embedded maps with fresh glTF indices."""
    import copy

    doc = asset.doc
    mat = copy.deepcopy(shoe.doc["materials"][0])
    mat["name"] = "Polished black calfskin"
    for owner, key in [
        (mat, "normalTexture"),
        (mat["pbrMetallicRoughness"], "metallicRoughnessTexture"),
    ]:
        old = owner[key]["index"]
        img = shoe.doc["images"][shoe.doc["textures"][old]["source"]]
        view = shoe.doc["bufferViews"][img["bufferView"]]
        start = view.get("byteOffset", 0)
        pixels = np.array(
            Image.open(BytesIO(shoe.binary[start : start + view["byteLength"]]))
        )
        owner[key] = embed(asset, pixels, img["name"])
    doc["materials"].append(mat)
    return len(doc["materials"]) - 1
