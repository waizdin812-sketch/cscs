"""The 8132 centre has the original suspension span but no approach decks.

Use exactly the cross sections already surveyed on these same city streets.
The reference is IslandTraffic/streetworks.py, drawn by IslandFabric/driveways.py.
The old buildings, porches, police precincts and road numbers stay in place.
Only the earlier centre consumes this bank. No changes to other islands.
"""
import struct
import zlib

import numpy as np

from atlas import Batch, DATA
from roads import ASPHALT

# Ends of the wearing courses, in metres. Check both endpoints on the
# crown rather than selecting everything in a rectangle around the road.
SECTIONS = {
    'west': ((922., -18.8), (982., -69.)),
    'east': ((1227., -23.5), (1166., -69.)),
    'embankment': ((835., 2101.), (1048., 2094.2)),
    'incline': ((2031.5, 1212.5), (1953.5, 1294.)),
}
FINISH = {0: 81, 3: 120, 8: 106, 20: 91}


def road_parts(file):
    """Read only the zero-datum civil works and their surface details."""
    encoded = file.read_bytes()
    raw = zlib.decompress(encoded[4:])
    if len(raw) != struct.unpack_from('<i', encoded)[0]:
        raise ValueError(('bad street survey length', file))
    version, base, _, count, changed, hidden, pages = struct.unpack_from('<7i', raw)
    if version != 8133 or not 1 <= count <= 50000 or not 1 <= pages <= 30000:
        raise ValueError(('unexpected street survey', file, version))
    at = 28
    models = {}
    for index in range(base, base + count):
        nv, nt = struct.unpack_from('<ii', raw, at)
        models[index] = (at + 8, nv, nt)
        at += 8 + 44 * nv + 4 * nt
    at += 16 * changed + 12 * hidden
    for _ in range(pages):
        kind, x, y, items = struct.unpack_from('<4i', raw, at)
        at += 16
        start = at
        at += 88 * items
        if kind not in (10, 14):
            continue
        for offset in range(start, at, 88):
            model, material, solid = struct.unpack_from('<iif', raw, offset)
            if material not in FINISH or model not in models:
                continue
            tint = np.frombuffer(raw, '<f4', 3, offset + 12)
            pose = np.frombuffer(raw, '<f4', 16, offset + 24)
            if pose[7] != 0. or not np.array_equal(pose[:12].reshape(3, 4)[:, :3], np.eye(3)):
                continue
            pos, nv, nt = models[model]
            v = np.frombuffer(raw, '<f4', 11 * nv, pos).reshape(nv, 11)
            f = np.frombuffer(raw, '<u4', nt, pos + nv * 44).reshape(-1, 3)
            yield (float(pose[3]), float(pose[11])), kind, material, v, f, solid, tint


def restore(dest, proof, names=tuple(SECTIONS)):
    """Bind rails, drainage and piers to the same origin as each carriageway."""
    parts = {}
    found = {}
    for origin, kind, material, vertices, faces, solid, tint in road_parts(DATA / 'Union/Fabric.rdg'):
        parts.setdefault(origin, []).append((kind, material, vertices, faces, solid, tint))
        if kind != 10 or material != 8:
            continue
        points = vertices[:, [0, 2]] + origin
        for name in names:
            ends = SECTIONS[name]
            if all(np.min(np.linalg.norm(points - end, axis=1)) < .003 for end in ends):
                if name in found:
                    raise ValueError(('ambiguous approach', name))
                found[name] = origin
    batch = Batch()
    with (proof / 'bridgeworks.tsv').open('w', encoding='utf-8', newline='\n') as report:
        for name in names:
            if name not in found:
                raise ValueError(('missing surveyed approach', name))
            origin = found[name]
            kit = parts[origin]
            expected = {(10, 8), (10, 0), (10, 20), (14, 3), (14, 20)}
            if name != 'incline':
                expected.add((14, 0))
            if len(kit) != len(expected) or {(k, m) for k, m, *_ in kit} != expected:
                raise ValueError(('check approach sections', name, [(k, m) for k, m, *_ in kit]))
            for kind, material, v, triangles, solid, tint in kit:
                if (solid > 0) != (kind == 10):
                    raise ValueError(('unexpected deck collision', name, material))
                if material == 8:
                    # The shared bitumen shader reads a linear albedo.
                    # The older street shader took a much lighter mask.
                    # Match the approach lanes without fading the paint.
                    tint = tint * np.array(ASPHALT) / np.mean(v[:, 6:9], axis=0)
                index = batch.model(v, triangles)
                batch.put([(index, FINISH[material])], (*origin, 0.), kind=kind,
                          solid=solid > 0, tint=tint)
                print(name, *origin, kind, material, FINISH[material], len(v), len(triangles),
                      sep='\t', file=report)
    batch.write(dest / 'ZZBridgeClassic.rdg')
