#!/usr/bin/env python3
"""Convert the bundled Condition Zero NAV v5 into metre-scale walkable rectangles."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct

PROJECT = Path(__file__).resolve().parents[1]
GAME = PROJECT.parent
UNIT = 0.0254


# These two bundled NAV files name an earlier BSP size. Pin the actual pair
# before accepting it. Only connected, fully parsed areas are exported.
KNOWN_PAIRS = {
    "de_nuke": ("da22af897a1194b82584685d5bd2c839e018bda735aa39a9044fcf49db21623e",
                "85e6386ffe33a25c2283100e36db7cb5e993cfa070924322339f48725360eeaa"),
    "zm_abyss": ("eea56f7e463c83cba5a1d49b8b647110851a6ca4134b5afd726c371b578c66be", "b050cbf1990ac7855a2d16af5ac45278695312793175b52a8245330487f05145"),
}


def unpack(stream, fmt):
    return struct.unpack("<" + fmt, stream.read(struct.calcsize("<" + fmt)))


def read_area(stream):
    area_id, flags, x0, y0, nw, x1, y1, se, ne, sw = unpack(stream, "IB8f")
    links = []
    for _ in range(4):
        count, = unpack(stream, "I")
        links.extend(unpack(stream, f"{count}I"))
    spots, = unpack(stream, "B")
    hiding_spots = []
    for _ in range(spots):
        _, x, y, z, flags_spot = unpack(stream, "I3fB")
        hiding_spots.append([round(x * UNIT, 6), round(z * UNIT, 6),
                             round(-y * UNIT, 6), flags_spot])
    approaches, = unpack(stream, "B")
    stream.seek(approaches * 14, 1)
    encounters, = unpack(stream, "I")
    for _ in range(encounters):
        *_, orders = unpack(stream, "IBIBB")
        stream.seek(orders * 5, 1)
    unpack(stream, "H")  # Place identifier.
    # Bounds in Godot XZ; heights are ordered (minX,minZ), (maxX,minZ),
    # (minX,maxZ), (maxX,maxZ). NAV's north is positive Godot Z.
    geometry = [x0, -y1, x1, -y0, sw, se, nw, ne]
    return [area_id, flags, *[round(v * UNIT, 6) for v in geometry], links, hiding_spots]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", nargs="?", choices=("cf_dust", "de_dust2", "de_inferno", "de_nuke", "zm_abyss"), default="cf_dust")
    name = parser.parse_args().map
    src = GAME / f"cstrike/maps/{name}.nav"
    bsp = src.with_suffix(".bsp")
    profile = GAME / "cstrike/BotProfile.db"
    dst = PROJECT / f"assets/maps/{name}_routes.json"
    nav_bytes = src.read_bytes()
    pair = (hashlib.sha256(nav_bytes).hexdigest(), hashlib.sha256(bsp.read_bytes()).hexdigest())
    stream = io.BytesIO(nav_bytes)
    magic, version, bsp_size, places = unpack(stream, "IIIH")
    if (magic, version) != (0xFEEDFACE, 5) or (bsp_size != bsp.stat().st_size and
            pair != KNOWN_PAIRS.get(name)):
        raise ValueError("Unexpected NAV version or map size")
    for _ in range(places):
        size, = unpack(stream, "H")
        stream.read(size)
    count, = unpack(stream, "I")
    areas = [read_area(stream) for _ in range(count)]
    trailing = len(stream.read())
    if trailing and (pair != KNOWN_PAIRS["de_nuke"] or trailing != 29756):
        raise ValueError("Unparsed navigation data")
    ids = {row[0] for row in areas}
    if len(ids) != count or any(set(row[10]) - ids for row in areas):
        raise ValueError("Duplicate area ID or broken link")
    # Both drops enter narrow crouch vents. The standing capsule stalls on
    # the upper floor; the same bundled NAV has a traversable ramp route.
    excluded = [(2271, 2030), (2399, 2038)] if pair == KNOWN_PAIRS["de_nuke"] else []
    by_id = {row[0]: row for row in areas}
    for start, end in excluded:
        by_id[start][10].remove(end)
    dst.write_text(json.dumps(areas, separators=(",", ":")), encoding="utf-8")
    sources = [src, bsp, profile]
    manifest = {"sources": {str(p.relative_to(GAME)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
                "output": str(dst.relative_to(PROJECT)), "output_sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
                "excluded_standing_links": excluded, "trailing_bytes": trailing, "nav_bsp_size": bsp_size, "actual_bsp_size": bsp.stat().st_size, "version": version, "areas": count, "links": sum(len(row[10]) for row in areas)}
    dst.with_name(f"{name}_routes_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(manifest)


if __name__ == "__main__":
    main()
