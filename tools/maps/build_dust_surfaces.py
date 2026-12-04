"""Build the cf_dust HD masonry set from its map colors and bundled GoldSrc detail tiles."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

PROJECT = Path(__file__).resolve().parents[2]
DETAIL = PROJECT.parent / "cstrike/gfx/detail"
OUTPUT = PROJECT / "assets/hd/cf_dust/surfaces"
# Broad relief, fine grain and the typical variation in 8-bit base color.
STONE = ("dt_stone3", "dt_stone1", 13)
PLASTER = ("dt_plaster2", "dt_conc", 10)
PAVING = ("pavement", "dt_ground3", 13)
SAND = ("sand", "dt_ground3", 12)
SURFACES = {
    "a-001": STONE, "a-002": STONE, "a-003": PLASTER, "a-004": STONE,
    "a-005": STONE, "a-006": PLASTER, "a-007": STONE, "a-008": PAVING,
    "a-011": PLASTER, "x-001": SAND, "x-002": SAND,
}


def sample_detail(name, y, x):
    tile = np.asarray(Image.open(DETAIL / f"{name}.tga").convert("L"), dtype=np.float32)
    tile -= gaussian_filter(tile, 20, mode="wrap")
    tile /= max(tile.std(), 1.0)
    return map_coordinates(tile, [y, x], order=1, mode="grid-wrap")


def write_png(path, pixels):
    Image.fromarray(np.clip(np.rint(pixels), 0, 255).astype(np.uint8)).save(path)


def build(key, recipe):
    source = Image.open(PROJECT / "assets/maps" / f"cf_dust_{key}.png").convert("RGB")
    broad, fine, contrast = recipe
    scale = 8 if max(source.size) <= 128 else 4
    w, h = source.width * scale, source.height * scale
    # Pad from the opposite edge before interpolation so repeat UVs do not gain a seam.
    padded = Image.fromarray(np.pad(np.asarray(source), ((3, 3), (3, 3), (0, 0)), mode="wrap"))
    base = padded.resize((w+6*scale, h+6*scale), Image.Resampling.LANCZOS)
    rgb = np.array(base.crop((3*scale, 3*scale, w+3*scale, h+3*scale)), dtype=np.float32)
    luma = rgb @ np.array([.2126, .7152, .0722], dtype=np.float32)
    local = luma - gaussian_filter(luma, 1.5 * scale, mode="wrap")
    recess = np.clip((-local - 1.5) / 15, 0, 1)
    # Integer repeat counts allow both layers to meet on all four borders.
    y, x = np.indices((h, w), dtype=np.float32)
    u, v = x * 128 / w, y * 128 / h
    phase = int(key[-3:]) * 19
    broad_grain = sample_detail(broad, v*max(1,round(h/275))+phase, u*max(1,round(w/275))-phase)
    fine_grain = sample_detail(fine, u*max(1,round(w/112))+phase, -v*max(1,round(h/112)))
    stone_face = 1.0 - 0.52 * recess
    grain = (0.78 * broad_grain + 0.48 * fine_grain) * stone_face
    # Remove the coarse component so distant mips converge to the original palette.
    grain -= gaussian_filter(grain, 10, mode="wrap")
    lift = contrast * grain + 0.42 * np.clip(local, -22, 22)
    write_png(OUTPUT / f"{key}.png", rgb + lift[:, :, None])

    # OpenGL tangent normal (positive Y points against increasing image row).
    height = 0.065*local + 0.80*broad_grain*stone_face + 0.26*fine_grain
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.5
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.5
    norm = np.sqrt(1 + dx*dx + dy*dy)
    roughness = np.clip(0.80 + 0.11*recess - 0.032*broad_grain, 0.64, 0.98)
    packed = np.stack((0.5-0.5*dx/norm, 0.5+0.5*dy/norm, roughness), axis=-1)
    write_png(OUTPUT / f"{key}_surface.png", 255 * packed)
    print(f"{key}: {source.size} -> {(w, h)}", flush=True)


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for key, recipe in SURFACES.items():
        build(key, recipe)
