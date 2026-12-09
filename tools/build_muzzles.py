"""Extract Studio muzzle events and attachment coordinates for the playable gun models."""
import csv
import json
from pathlib import Path
import struct

from PIL import Image
from mdl_to_gltf import Studio, UNIT

PROJECT = Path(__file__).resolve().parents[1]
GAME = PROJECT.parent


def model_data(path):
    model = Studio(path)
    count, start = model.read(212, 'ii')
    points = []
    for i in range(count):
        bone, x, y, z = model.read(start + 88*i + 36, 'i3f')
        points.append([model.bones[bone][0], x*UNIT, z*UNIT, -y*UNIT])
    sequences, table = model.read(164, 'ii')
    events = {}
    for i in range(sequences):
        seq = table + 176*i
        count, start = model.read(seq+48, 'ii')
        for j in range(count):
            event = start + 76*j
            frame, code = model.read(event, 'ii')
            if code not in (5001, 5011, 5021, 5031):
                continue
            index = (code-5001)//10
            if index < len(points):
                option = model.name(event+12, 64)
                events.setdefault(model.name(seq, 32), []).append([index, int(option or 0), frame, round(frame/max(1,model.read(seq+32,'f')[0]),5)])
    return dict(source=str(path.relative_to(GAME)), attachments=points, events=events)


def sprites():
    # The weapon viewport composites with alpha. Preserve additive intensity
    # against transparent black by factoring brightness into the alpha channel.
    for index in range(1, 5):
        data = (GAME / f'cstrike/sprites/muzzleflash{index}.spr').read_bytes()
        palette = data[42:810]
        width, height, frames = struct.unpack_from('<3i', data, 20)
        atlas = Image.new('RGBA', (width * frames, height))
        offset = 810
        for frame in range(frames):
            group, _, _, w, h = struct.unpack_from('<5i', data, offset)
            if group or (w, h) != (width, height):
                raise ValueError(f'Unexpected muzzleflash{index} frame {frame}')
            offset += 20
            rgba = []
            for color in data[offset:offset + w*h]:
                rgb = palette[color*3:color*3+3]
                alpha = max(rgb)
                rgba.append(tuple(round(c*255/alpha) if alpha else 0 for c in rgb) + (alpha,))
            image = Image.new('RGBA', (w, h))
            image.putdata(rgba)
            atlas.paste(image, (frame*w, 0))
            offset += w*h
        atlas.save(PROJECT / f'assets/effects/studio_flash{index}.png')


if __name__ == '__main__':
    catalog = json.loads((PROJECT/'assets/catalog.json').read_text())
    records = {}
    with (PROJECT/'第六至九阶段装备总表.csv').open(encoding='utf-8-sig') as table:
        for row in csv.DictReader(table):
            if row['槽'] not in ('primary','secondary'):
                continue
            w = catalog['weapons'][row['规范ID']]
            for hand, path in w['view'].items():
                records[path] = model_data(GAME / row['手模'+hand])
                if 'alternate' in w:
                    main_model = GAME / row['手模0']
                    alternate_model = main_model.with_name(main_model.stem+'_2.mdl')
                    records[w['alternate']['view'][hand]] = model_data(alternate_model)
    for path in (GAME/'cstrike/models/shield').glob('v_shield_*.mdl'):
        records[f'res://assets/equipment/{path.stem}.glb'] = model_data(path)
    (PROJECT/'assets/effects/muzzles.json').write_text(json.dumps(records,ensure_ascii=False,separators=(',',':')))
    sprites()
