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


def unpack(stream, fmt):
    return struct.unpack("<" + fmt, stream.read(struct.calcsize("<" + fmt)))


def read_area(stream):
    area_id, flags, x0, y0, nw, x1, y1, se, ne, sw = unpack(stream, "IB8f")
    links = []
    for _ in range(4):
        count, = unpack(stream, "I")
        links.extend(unpack(stream, f"{count}I"))
    spots, = unpack(stream, "B")
    stream.seek(spots * 17, 1)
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
    return [area_id, flags, *[round(v * UNIT, 6) for v in geometry], links]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", nargs="?", choices=("cf_dust", "de_dust2"), default="cf_dust")
    name = parser.parse_args().map
    src = GAME / f"cstrike/maps/{name}.nav"
    bsp = src.with_suffix(".bsp")
    profile = GAME / "cstrike/BotProfile.db"
    dst = PROJECT / f"assets/maps/{name}_routes.json"
    stream = io.BytesIO(src.read_bytes())
    magic, version, bsp_size, places = unpack(stream, "IIIH")
    if (magic, version, bsp_size) != (0xFEEDFACE, 5, bsp.stat().st_size):
        raise ValueError("Unexpected NAV version or map size")
    for _ in range(places):
        size, = unpack(stream, "H")
        stream.read(size)
    count, = unpack(stream, "I")
    areas = [read_area(stream) for _ in range(count)]
    if stream.read():
        raise ValueError("Unparsed navigation data")
    ids = {row[0] for row in areas}
    if len(ids) != count or any(set(row[-1]) - ids for row in areas):
        raise ValueError("Duplicate area ID or broken link")
    dst.write_text(json.dumps(areas, separators=(",", ":")), encoding="utf-8")
    sources = [src, bsp, profile]
    manifest = {"sources": {str(p.relative_to(GAME)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
                "output": str(dst.relative_to(PROJECT)), "output_sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
                "version": version, "areas": count, "links": sum(len(row[-1]) for row in areas)}
    dst.with_name(f"{name}_routes_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(manifest)


if __name__ == "__main__":
    main()
