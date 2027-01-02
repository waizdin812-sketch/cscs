"""Keep the centre's existing street lights clear of the expanded traffic.

IslandRealism/streetscape lights have a common base, a luminaire and
separate near trim. Work in metres on the as-built parking, not a lane
classified as open space on the older terrain map. The move list applies
only to the matching centre revision. Lamp type, rotation and spacing
between the lamp head and its light source are retained.
"""
from collections import defaultdict
from pathlib import Path
import struct
import sys
import zlib

import cv2
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

from atlas import DATA, TOOLS, store
from bridgeparking import driver_side, manoeuvre, spaces
from inventory import load, unpack
from town_doors import overlay, payload
from audit_landmarks import decode


def poles(raw):
    pages = []
    groups = defaultdict(list)
    for kind, mask, models, rows in overlay(raw, pages):
        if mask or kind not in (1, 3):
            continue
        finishes = rows[:, 1].view('<i4')
        for i in np.flatnonzero(np.isin(finishes, [66, 68, 69])):
            row = rows[i]
            mid = int(row[:1].view('<i4')[0])
            if mid < 0:
                continue
            key = tuple(row[[9, 17, 13]].astype(float))
            groups[key].append((pages[0], i, mid, kind, finishes[i]))
    stock = []
    for xyz, parts in groups.items():
        # The access plate is the only 48-vertex pair of boxes of
        # finish 69 on the four-part assemblies of streetscape.lights.
        if not any(kind == 3 and mat == 69 and len(models[m][0]) == 48
                   for _, _, m, kind, mat in parts):
            continue
        if sorted((p[3], p[4]) for p in parts) != [(1, 66), (1, 68), (3, 68), (3, 69)]:
            continue
        stock.append((xyz, parts))
    ids = {(part[0], part[1]): xyz for xyz, parts in stock for part in parts if part[4] == 66}
    poses = {}
    for kind, mask, _, rows in overlay(raw, pages):
        if mask or kind != 1:
            continue
        for i in np.flatnonzero(rows[:, 1].view('<i4') == 66):
            point = ids.get((pages[0], i))
            if point is not None:
                poses[point] = rows[i, [6, 14]].astype(float)
    if len(poses) != len(stock) or not stock:
        raise ValueError('street lamp set does not match the centre')
    return stock, poses


def aprons():
    # Sub-metre cells resolve the narrow islands between pairs of bays.
    hard = np.zeros((16384, 16384), 'u1')
    paved = np.zeros_like(hard)
    for label in ('Union', 'Survey', 'Classic'):
        fabric = unpack(DATA / label / 'Fabric.rdg')
        version, first, _, n, adjusted, retired, pages = fabric.ints(7)
        if version != (8132 if label == 'Classic' else 8133):
            raise ValueError(('driveway survey', label, version))
        lots = {}
        surfaces = {}
        for m in range(first, first + n):
            v, faces = fabric.model()
            surfaces[m] = (v[:, :3], faces)
            if faces.size not in (180, 186) or len(v) not in (100, 108, 110):
                continue
            x, y = v[:, 0], v[:, 2]
            if 6.5 < x.max() < 6.8 and 1.6 < y.max() < 1.9:
                lots[m] = np.array([[a, b] for a, b in (
                    (x.min(), y.min()), (x.max(), y.min()), (x.max(), y.max()), (x.min(), y.max()))])
        fabric.cursor += adjusted * 16 + retired * 12
        for _ in range(pages):
            kind, _, _, entries = fabric.page()
            if kind != 10:
                continue
            for row in entries[entries[:, 2] > 0]:
                mid, finish = map(int, row[:2].view('<i4'))
                # A raised pavement or a curb is not a verge. These can
                # have entirely different footprints in the older city.
                # Keep both sides of the plinth off the edge, even where
                # there is no parking bay on the other side of the walk.
                if mid in surfaces and finish in (0, 7):
                    points, faces = surfaces[mid]
                    world = points @ row[6:].reshape(4, 4)[[0, 2], :3].T + row[[9, 17]]
                    cells = np.rint((world + 1024.) * 4.).astype('i')
                    for triangle in cells[faces]:
                        cv2.fillConvexPoly(paved, triangle, 1)
                tile = lots.get(mid) if label != 'Classic' else None
                if tile is not None:
                    world = tile @ row[[6, 8, 14, 16]].reshape(2, 2).T + row[[9, 17]]
                    centre = np.rint((world + 1024.) * 4.).astype('i')
                    cv2.fillConvexPoly(hard, centre, 1)
    # Include the plinth radius and raster rounding at the boundary.
    cv2.dilate(hard, np.ones((3, 3), 'u1'), dst=hard)
    cv2.dilate(paved, np.ones((3, 3), 'u1'), dst=paved)
    return hard, paved


def align(xy, yaw, offsets):
    angle = np.deg2rad(yaw)
    direction = np.column_stack((np.cos(angle), np.sin(angle)))
    return np.vstack([xy + direction * k for k in offsets])


def extension(file):
    """The first table includes every public lane and every private turn."""
    packed = file.read_bytes()
    raw = zlib.decompress(packed[12:])
    if struct.unpack_from('<iiI', packed) != (18305, len(raw), zlib.crc32(raw)):
        raise ValueError(('damaged road table', file))
    version, _, _, _, _, count = struct.unpack_from('<i3Iii', raw)
    if version not in (18362, 18363):
        raise ValueError(('unsupported road table', file))
    values = np.frombuffer(raw, 'u1', count * 32, 44).reshape(32, count)
    route = values[:8].T.copy().view('<f4')
    return np.rint(route[np.all((route > -102400.) & (route < 307200.), axis=1)] * .04).astype('i')


def tracks(roads):
    """Tree samples bound door walks, parked bodies and moving lanes."""
    feet, cars, traffic = [], [], [extension(file) for file in roads]
    for label in ('Union', 'Survey'):
        buf = zlib.decompress((DATA / label / 'Services.rdg').read_bytes()[4:])
        version, stops, links = struct.unpack_from('<iii', buf)
        if version != 13254:
            raise ValueError(('street services', label, version))
        at = 36 + struct.unpack_from('<i', buf, 32)[0] * 4
        sites = []
        modified = {}
        bays = spaces(label == 'Survey')
        for site in range(stops):
            bay, n, x, y, z, yaw = struct.unpack_from('<ii4f', buf, at + 4)
            sites.append((x * .01, y * .01, yaw))
            path = np.frombuffer(buf, '<f4', 3 * n, at + 44).reshape(n, 3)[:, :2].astype(float) * .01
            at += 44 + 12 * n
            if bay in bays:
                space = bays[bay]
                new = np.array(space.target)
                modified[site] = (new - np.array((x, y, z)) * .01, space)
                sites.append((*new[:2], yaw))
                path = np.vstack((driver_side(new, yaw)[:2], np.array(space.walk)[:, :2], space.join))
            if n > 1:
                d = np.r_[0., np.linalg.norm(np.diff(path, axis=0), axis=1).cumsum()]
                t = np.linspace(0., d[-1], int(d[-1] / .32) + 2)
                feet.append(np.column_stack([np.interp(t, d, coord) for coord in path.T]))
        s = np.array(sites)
        cars.append(align(s[:, :2], s[:, 2], [-2., -.99, 0., .99, 1.91]))
        for _ in range(links):
            a, b, n = struct.unpack_from('<iii', buf, at)
            route = np.frombuffer(buf, '<f4', n * 8, at + 12).reshape(n, 8)
            if a in modified or b in modified:
                route = route.astype(float)
                route[:, :3] *= .01
                route = manoeuvre(route, *modified[a if a in modified else b], b in modified)
                route[:, :3] *= 100.
            traffic.append(np.rint(route[:, :2] * .04).astype('i'))
            at += 12 + n * 32
    # Quarter-metre cells prevent a shared arterial being inserted once
    # per household. Covers successive points on private parking turns too.
    lane = np.vstack(traffic)
    unique = np.unique((lane[:, 0] + 4096) * 16384 + (lane[:, 1] + 4096))
    centre = (np.column_stack((unique // 16384, unique % 16384)) - 4096) * .25
    return cKDTree(centre), cKDTree(np.vstack(cars)), cKDTree(np.vstack(feet))


def surroundings():
    """Keep the original restrictions on shoulders, doors and tree trunks."""
    height, _, clearance = decode(DATA, DATA / 'Weathered', include_clearance=True)
    road = cv2.imread(str(TOOLS / 'IslandFabric/Tide_R.png'), cv2.IMREAD_GRAYSCALE)
    if road is None or road.shape != (4096, 4096):
        raise ValueError('missing road survey')
    lane = np.uint8(road > 73)
    near = cv2.distanceTransform(1 - lane, cv2.DIST_L2, 5)
    interior = cv2.distanceTransform(lane, cv2.DIST_L2, 5)
    gy, gx = np.gradient(cv2.GaussianBlur(near - interior, (0, 0), 2.375))
    cost = np.fromfile(DATA / 'Lanwan/Route.bin', 'u1').reshape(road.shape)
    roof = np.fromfile(DATA / 'Lanwan/Navigator/Roof.bin', 'u1').reshape(road.shape)
    free = (cost == 4) & (road < 29) & (roof == 0) & (clearance == 0)
    doors = np.loadtxt(DATA / 'Lanwan/Doors.tsv', usecols=(2, 3), delimiter='\t')
    roots = []
    parked = []
    _, models, pages = load(DATA / 'Union')
    for kind, _, _, rows in pages:
        ids = rows[:, 0].view('<i4')
        if kind == 4:
            roots.append(rows[np.isin(ids, [-1, -2, -4])][:, [9, 17]])
        if kind == 1:
            for pos in np.flatnonzero(rows[:, 1].view('<i4') == 9):
                if ids[pos] >= 0 and len(models[ids[pos]][0]) == 7828:
                    parked.append(rows[pos, [9, 17]])
    return height, near, gx, gy, free, cKDTree(doors), cKDTree(np.vstack(roots)), cKDTree(parked)


def install_lights(raw, proof, roads):
    stock, poses = poles(raw)
    base = np.array([xyz for xyz, _ in stock])
    print('assembled lights', len(base), flush=True)
    hard, pavement = aprons()
    lane, cars, feet = tracks(roads)

    def margins(p):
        q = np.rint((p + 1024.) * 4.).astype(int).clip(0, 16383)
        return np.column_stack((hard[q[:, 1], q[:, 0]], cars.query(p)[0],
                                lane.query(p)[0], feet.query(p)[0]))

    gauge = margins(base[:, :2])
    sight = (gauge[:, 0] > 0) | (gauge[:, 1] < 1.46) | (gauge[:, 2] < 1.57) | (gauge[:, 3] < .64)
    print('occupied shoulders', sight.sum(), flush=True)
    ground, near, gx, gy, free, doors, trees, parked = surroundings()
    live = base[:, :2].copy()
    changes = []
    with (proof / 'shoulders.tsv').open('w', encoding='utf-8') as out:
        for i in np.flatnonzero(sight):
            xyz, parts = stock[i]
            tangent = poses[xyz]
            side = np.array([-tangent[1], tangent[0]])
            fixed = np.delete(live, i, axis=0)
            offset = None
            # At a continuous row of diagonal bays with no gaps between
            # aprons, put the light on the walkway behind the parking.
            for run, width, margin, setback in ((8., 1.5, 1., 3.35), (15., 3., .9, 3.35),
                                                (24., 4.5, .75, 3.35), (24., 6., .75, 8.5)):
                x, y = np.mgrid[-run:run+.001:.25, -width:width+.001:.25].reshape(2, -1)
                q = base[i, :2] + x[:, None] * tangent + y[:, None] * side
                u, v = np.floor(q.T + 1024.).astype(int).clip(0, 4095)
                # Preserve the lamp arm over the same side of the road.
                radial = gx[v, u] * side[0] + gy[v, u] * side[1]
                ok = free[v, u] & (near[v, u] >= 1.32) & (near[v, u] <= setback) & (radial > .57)
                q, bias = q[ok], (np.hypot(x, 2.2 * y) + abs(near[v, u] - 2.) + 2. * (1. - radial))[ok]
                if not len(q):
                    continue
                a, b, c, d = margins(q).T
                kerb = np.rint((q + 1024.) * 4.).astype(int).clip(0, 16383)
                fits = ((a == 0) & (pavement[kerb[:, 1], kerb[:, 0]] == 0) &
                        (b >= 1.52) & (c >= 1.7) & (d >= .72) &
                        (doors.query(q)[0] > margin * 3.8) & (trees.query(q)[0] > margin * 2.45) &
                        (parked.query(q)[0] > 3.73) & (cKDTree(fixed).query(q)[0] > margin * 18.))
                if not fits.any():
                    continue
                space = q[fits]
                score = bias[fits] + 1.36 * np.maximum(0., 2.04 - b[fits])
                for k in np.argsort(score):
                    at = space[k]
                    trace = at + np.array([[0., 0.], [-.5, 0.], [.5, 0.], [0., -.5], [0., .5]])
                    heights = map_coordinates(ground, (trace[:, ::-1].T + 1024.) * .5, order=1)
                    if np.ptp(heights) > .189 or abs(heights[0] - xyz[2]) > 2.45 or heights[0] <= 2.1:
                        continue
                    offset = np.rint((np.r_[at, heights[0] + .035] - base[i]) * 1000.).astype(int)
                    break
                if offset is not None:
                    break
            if offset is None:
                print('restricted', i, *base[i].round(4), *gauge[i].round(3), sep='\t', file=out)
                continue
            live[i] = base[i, :2] + offset[:2] * .001
            for page, slot, model, _, _ in parts:
                changes.append((page, slot, model, *offset))
            print('shift', i, *base[i].round(4), *gauge[i].round(3),
                  *(base[i] + offset * .001).round(4), *margins(live[i:i + 1])[0].round(3), file=out, sep='\t')
    print('lamp moves', len(changes) // 4, 'outstanding', sight.sum() - len(changes) // 4, flush=True)
    if len(changes) != 4 * sight.sum():
        raise ValueError('unresolved street light placement, see shoulders.tsv')
    return changes


def bake(dest, proof, *roads):
    proof.mkdir(exist_ok=True, parents=True)
    raw = payload(DATA / 'Weathered')
    changes = install_lights(raw, proof, roads)
    if len({pair[:2] for pair in changes}) != len(changes):
        raise ValueError('duplicate lamp move')
    buf = bytearray(struct.pack('<iIi', 18301, zlib.crc32(raw), len(changes)))
    for entry in sorted(changes):
        buf.extend(struct.pack('<6i', *entry))
    store(dest / 'VergePosts.bin', buf)


if __name__ == '__main__':
    bake(*map(Path, sys.argv[1:]))

