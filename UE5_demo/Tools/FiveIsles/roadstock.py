"""Place new roadside fittings with byte-identical stock in the town bank.

A new home can use many locally designed fittings already made for its own
coast. Intern some of the larger pieces before the split required by the
per-file download limit. Keep all authored finishes, flags and locations.
Only newly authored indoor decoration is eligible. Do not split a doorway,
a moving part, a structural surface, or a page belonging to an old save.
"""
from collections import Counter
import hashlib
import struct

from atlas import store
from coastpack import INDEX, PAIR, PAGE, BYTES, read, unit


def open_bank(path):
    data = memoryview(read(path))
    n, m = PAIR.unpack_from(data)
    at = PAIR.size
    shapes = []
    for _ in range(n):
        length = unit(data, at)
        piece = data[at:at + length]
        shapes.append((hashlib.sha256(piece).digest(), piece))
        at += length

    def batches():
        pos = at
        for _ in range(m):
            kind, x, y, flags, count = PAGE.unpack_from(data, pos)
            pos += PAGE.size
            stop = pos + count * BYTES
            yield (kind, x, y, flags), data[pos:stop]
            pos = stop
        if pos != len(data):
            raise ValueError(('invalid object bank', path))

    return shapes, batches()


class Fittings:
    def __init__(self):
        self.models = {}
        self.meshes = bytearray()
        self.pages = bytearray()
        self.count = 0

    def append(self, header, records):
        if records:
            self.pages.extend(PAGE.pack(*header, len(records) // BYTES))
            self.pages.extend(records)
            self.count += 1

    def insert(self, shape, row, records):
        key, mesh = shape
        if key not in self.models:
            self.models[key] = (len(self.models), len(self.meshes))
            self.meshes.extend(mesh)
        index, pos = self.models[key]
        if mesh != memoryview(self.meshes)[pos:pos + len(mesh)]:
            raise ValueError('conflicting model fingerprints')
        records.extend(INDEX.pack(index))
        records.extend(row[INDEX.size:])

    def write(self, file):
        if not self.count:
            raise ValueError(('empty fitting bank', file))
        header = PAIR.pack(len(self.models), self.count)
        store(file, header + self.meshes + self.pages)


def signatures(root, names, selected):
    """Read back placements with absolute geometry, independent of local IDs.

    Compare in order for the original stream and the transferred stream.
    Include the tile coordinates, detail and service flags in every record.
    """
    checks = [hashlib.sha256(), hashlib.sha256()]
    for name in names:
        shapes, pages = open_bank(root / name)
        for info, rows in pages:
            header = struct.pack('<4i', *info)
            for start in range(0, len(rows), BYTES):
                key = shapes[INDEX.unpack_from(rows, start)[0]][0]
                sig = checks[int(key in selected)]
                sig.update(header)
                sig.update(key)
                sig.update(rows[start + INDEX.size:start + BYTES])
    return tuple(s.hexdigest() for s in checks)


def share(root, files, report):
    street = ('all', 'ZStreets.rdg')
    anchor = ('all', 'ZZAprons.rdg')
    district = ('all', 'Tidecourt.rdg')
    if not all(key in files for key in (street, anchor, district)):
        return
    start = files.index(street)
    before = files[files.index(district):files.index(anchor)]
    after = [name for mode, name in files[start:] if mode == 'all']
    # This pass works on the fresh assembly directory only.
    if any(mode != 'all' for mode, _ in before) or not after:
        return
    stock = {}
    for _, name in before:
        shapes, _ = open_bank(root / name)
        stock.update((key, len(v)) for key, v in shapes)
    uses = Counter()
    forbidden = set()
    owners = {}
    for name in after:
        shapes, pages = open_bank(root / name)
        owners[name] = {key for key, _ in shapes}
        for info, rows in pages:
            for pos in range(0, len(rows), BYTES):
                key = shapes[INDEX.unpack_from(rows, pos)[0]][0]
                if info[0] == 13:
                    uses[key] += 1
                else:
                    forbidden.add(key)
    # Prefer rarely instanced, large meshes to minimise additional batches.
    eligible = (uses.keys() & stock.keys()) - forbidden
    selected = set()
    saved = 0
    # Leave space for the four Classic approaches and their guards.
    # The cost of a split is one page header at most per occurrence.
    target = 4 * 1024 * 1024
    for key in sorted(eligible, key=lambda v: (-stock[v] / uses[v], v)):
        if saved >= target or stock[key] < 5 * BYTES * uses[key]:
            break
        saved += stock[key] - PAGE.size * uses[key]
        selected.add(key)
    if not selected:
        return
    changed = [name for name in after if selected.intersection(owners[name])]
    appendix = 'RoadFittings.rdg'
    if (root / appendix).exists():
        raise ValueError(('duplicate bank', appendix))
    original = signatures(root, changed, selected)
    shared = Fittings()
    for name in changed:
        path = root / name
        shapes, pages = open_bank(path)
        local = Fittings()
        for info, rows in pages:
            stay, move = bytearray(), bytearray()
            for start in range(0, len(rows), BYTES):
                row = rows[start:start + BYTES]
                piece = shapes[INDEX.unpack_from(row)[0]]
                if piece[0] in selected:
                    if info[0] != 13:
                        raise ValueError(('functional page', name, info))
                    shared.insert(piece, row, move)
                else:
                    local.insert(piece, row, stay)
            local.append(info, stay)
            shared.append(info, move)
        local.write(path)
    shared.write(root / appendix)
    result = signatures(root, changed + [appendix], selected)
    if result != original:
        raise ValueError('fitting placements or source geometry changed')
    files.insert(files.index(anchor), ('all', appendix))
    print('fittings', len(selected), 'minimum bytes saved', saved, 'batches', shared.count, flush=True)
    with (report / 'fittings.tsv').open('w', encoding='utf-8', newline='\n') as out:
        for key in sorted(selected):
            print(key.hex(), stock[key], uses[key], sep='\t', file=out)
    (report / 'placement.sha256').write_text('\n'.join(result) + '\n', encoding='ascii')
