"""Read back a Services archive. Count through trips on the actual 3-D polylines."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import struct
import sys
import zlib

import numpy as np

from arrivals import Data
from bake import rows
from roadway import table


def sections(source):
    groups = defaultdict(list)
    for row in table(source, 'sections'):
        groups[row['name']].append([float(row[k]) for k in
            ('x', 'y', 'nx', 'ny', 'width', 'left', 'crown', 'right', 'distance')])
    return {name: np.array(lines) for name, lines in groups.items()}


def passage(path, section):
    """Require three ordered transverse crossings on the same carriageway.

    Use segment intersections so that decimation on long straights cannot
    skip a gate. Check both height and width to exclude a road underneath.
    """
    prev = None
    direction = 0
    for fraction in (.15, .5, .85):
        gate = section[np.argmin(abs(section[:, -1] - fraction * section[-1, -1]))]
        x, y, nx, ny, width, left, crown, right, _ = gate
        rel = path[:, :2] - [x, y]
        s = rel @ [ny, -nx]
        hits = np.flatnonzero((s[1:] >= 0) != (s[:-1] >= 0))
        # A winding route may cross the *extension* of the gate again
        # kilometres away. Only hits on the physical slab count.
        valid = []
        for i in hits:
            delta = s[i+1] - s[i]
            k = i - s[i] / delta
            side = (rel[i] + (k-i)*(rel[i+1]-rel[i])) @ [nx, ny]
            z = path[i, 2] + (k-i)*(path[i+1, 2]-path[i, 2])
            level = crown + ((left if side < 0 else right)-crown)*abs(side)/width
            if abs(side) <= width and abs(z-level) <= .37:
                valid.append((k,1 if delta > 0 else -1))
        if len(valid) != 1:
            return 0
        k, sign = valid[0]
        if prev is not None and (direction != sign or (k-prev)*sign <= 0):
            return 0
        direction, prev = sign, k
    return direction


def check(source, out, required=()):
    data = (source/'Services.rdg').read_bytes()
    raw = zlib.decompress(data[4:])
    assert len(raw) == struct.unpack_from('<I', data)[0]
    src = Data(raw)
    version, count, drives, people = src.fetch('4i')
    assert version in (13253, 13254)
    src.take(16)
    cells = np.frombuffer(src.take(src.fetch('i')[0]*4), '<i4')
    assert 1 < len(cells) < 180000 and 0 <= cells[0] and cells[-1] < 4096**2
    assert (np.diff(cells)>0).all()
    bays, used, desks, flats = set(), {}, set(), set()
    walks, positions, doors = [], [], []
    surveyed = 0
    for k in range(count):
        door, bay, n = src.fetch('3i')
        pos = np.array(src.fetch('4f')[:3])
        assert bay >= 0 and bay not in bays and 2 <= n <= 800
        bays.add(bay)
        doors.append(door)
        positions.append(pos)
        detail = 0
        if version == 13254:
            entrance, landing, level, detail = src.fetch('4i')
            assert 0 <= entrance < n and -1 <= landing < n and 1 <= level <= 100
            assert detail in (0, 1, 2)
            surveyed += detail > 0
        pts = src.positions(n)
        assert np.isfinite(pts).all() and np.linalg.norm(pts[0]-pos) <= 220
        steps = np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1)
        assert steps.min() >= .01 and steps.sum() <= (165000 if detail else 19000), k
        walks.append(float(steps.sum())/100)
    roads = sections(source)
    centres = np.array([s[len(s)//2, :2] for s in roads.values()])
    widths = np.array([s[:, 4].max() for s in roads.values()])[:, None]
    links, hits, directions = [], defaultdict(list), Counter()
    names = list(roads)
    for i in range(drives):
        a, b, n = src.fetch('3i')
        assert 0 <= a < count and 0 <= b < count and a != b and 2 <= n <= 5500
        line = np.frombuffer(src.take(32*n), '<f4').reshape(n, 8)
        assert np.isfinite(line).all() and line[0, 3] == 0 and np.diff(line[:, 3]).min() > 0
        assert np.max(abs(line[[0,-1], :3] - [positions[a],positions[b]])) <= .15
        path = line[:, :3].astype(float) / 100
        links.append((a,b,float(line[-1,3])))
        inside = (centres >= path[:, :2].min(0)-widths) & (centres <= path[:, :2].max(0)+widths)
        for j in np.flatnonzero(inside.all(1)):
            label = names[j]
            direction = passage(path, roads[label])
            if direction:
                hits[i].append((label, direction))
                directions[label,direction] += 1
    week, users = Counter(), defaultdict(set)
    assignments = []
    daily = Counter()
    for driver in range(people):
        home, work, role, model, desk, flat, rota, n, pace = src.fetch('8if')
        assert 2 <= n <= 24 and 0 <= rota < 7 and .88 <= pace <= 2
        for key, taken in ((desk,desks),(flat,flats)):
            if key >= 0:
                assert key not in taken
                taken.add(key)
        runs = [src.fetch('3if') for _ in range(n)]
        for day in range(7):
            pattern = 1 if (day+rota)%7 < 5 else 2
            here, end = home, -1.
            for drive, purpose, days, begin in runs:
                assert 0 <= drive < drives and 1 <= days <= 3 and 0 <= purpose <= 23
                if not days & pattern:
                    continue
                a, b, duration = links[drive]
                assert a == here and begin > end and begin >= 0, (driver,day,drive)
                for stop in (a,b):
                    assert used.setdefault(stop,driver) == driver
                here = b
                end = begin+24*((walks[a]+walks[b])/pace+4.6+duration)
                assert end <= 86220., (driver,day,end)
                daily[day] += 1
                for label, direction in hits.get(drive, ()):
                    week[label,direction] += 1
                    users[label].add(driver)
                    assignments.append((label,direction,day,driver,drive,doors[a],doors[b],purpose,
                                        round(begin),round(end)))
            assert here == home, (driver,day,here)
    assert src.at == len(raw) and len(used) == count
    out.mkdir(exist_ok=True)
    rows(out/'passages.tsv','name direction day driver drive from_door to_door purpose start end',assignments)
    rows(out/'through.tsv','name forward_routes reverse_routes drivers forward_week reverse_week',
         ((name,directions[name,1],directions[name,-1],len(users[name]),week[name,1],week[name,-1])
          for name in names))
    summary = dict(version=version, people=people, driver_days=people*7, daily_legs=dict(daily),
                   bays=count, surveyed=surveyed, desks=len(desks), flats=len(flats), drives=drives)
    (out/'week.json').write_text(json.dumps(summary,indent=2), encoding='utf8')
    print('week',summary,flush=True)
    for name in required:
        if not (week[name,1] and week[name,-1]):
            raise ValueError(('missing through traffic',name))


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
