#!/usr/bin/env python3
"""Convert a local GoldSrc Studio model, including its body, skin and animation."""
import argparse
import io
import math
import struct
from pathlib import Path

from PIL import Image

from bsp_to_gltf import gltf_write


UNIT = 0.0254


def multiply(a, b):
    x, y, z, w = a
    X, Y, Z, W = b
    return (w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X,
            w*Z+x*Y-y*X+z*W, w*W-x*X-y*Y-z*Z)


def rotate(q, v):
    return multiply(multiply(q, (*v, 0)), inverse(q))[:3]


def inverse(q):
    x, y, z, w = q
    return (-x, -y, -z, w)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def pose(values):
    x, y, z = (angle / 2 for angle in values[3:])
    q = multiply(multiply((0, 0, math.sin(z), math.cos(z)),
                          (0, math.sin(y), 0, math.cos(y))),
                 (math.sin(x), 0, 0, math.cos(x)))
    return (values[0]*UNIT, values[2]*UNIT, -values[1]*UNIT), (q[0], q[2], -q[1], q[3])


class Studio:
    def __init__(self, path):
        self.path = path
        self.data = path.read_bytes()
        signature, self.version = self.read(0, '4si')
        if signature != b'IDST' or self.version not in (9, 10):
            raise ValueError(f'Expected GoldSrc Studio model in {path}')
        count, start = self.read(140, 'ii')
        self.bones = []
        for i in range(count):
            offset = start + i * 112
            self.bones.append((self.name(offset, 32), self.read(offset+32, 'i')[0],
                               self.read(offset+64, '6f'), self.read(offset+88, '6f')))

    def read(self, offset, fmt):
        return struct.unpack_from('<' + fmt, self.data, offset)

    def name(self, offset, size):
        return self.data[offset:offset+size].split(b'\0')[0].decode('ascii', 'replace')

    def channel(self, offset, frame):
        while True:
            valid, total = self.read(offset, 'BB')
            if not 0 < valid <= total:
                raise ValueError(f'Invalid Studio animation run at {offset}')
            if frame < total:
                return self.read(offset + min(frame+1, valid)*2, 'h')[0]
            frame -= total
            offset += (valid+1)*2

    def animation(self, entry, bone, frame):
        group, = self.read(entry+156, 'i')
        if group:
            raise ValueError('External sequence groups are unsupported')
        group_start, = self.read(176, 'i')
        data_offset, = self.read(group_start+100, 'i')
        blends, table = self.read(entry+120, 'ii')
        # CS player aim uses a 3-by-3 pitch/yaw grid. Bake the neutral pose.
        blend = 4 if blends == 9 else 0
        record = data_offset + table + (blend * len(self.bones) + bone) * 12
        offsets = self.read(record, '6H')
        _, _, values, scales = self.bones[bone]
        return pose([base + (self.channel(record + offset, frame) * scale if offset else 0)
                     for base, scale, offset in zip(values, scales, offsets)])

    def convert(self, output, body, sequences):
        if self.version == 9 and sequences:
            raise ValueError('Studio v9 supports static mesh conversion only')
        doc = {key: [] for key in ('nodes', 'meshes', 'materials', 'textures', 'images',
                                    'bufferViews', 'accessors', 'skins', 'animations')}
        doc.update(asset={'version': '2.0'}, scene=0, scenes=[{'nodes': [0]}])
        binary = bytearray()

        def append(key, value):
            index = len(doc[key])
            doc[key].append(value)
            return index

        def buffer(data):
            binary.extend(bytes(-len(binary) % 4))
            index = append('bufferViews', dict(buffer=0, byteOffset=len(binary), byteLength=len(data)))
            binary.extend(data)
            return index

        def accessor(rows, fmt, kind, component=5126, bounds=False):
            pack = struct.Struct('<' + fmt).pack
            obj = dict(bufferView=buffer(b''.join(pack(*row) for row in rows)),
                       componentType=component, type=kind, count=len(rows))
            if bounds:
                obj.update(min=list(map(min, zip(*rows))), max=list(map(max, zip(*rows))))
            return append('accessors', obj)

        root = dict(name=output.stem, children=[])
        doc['nodes'].append(root)
        transforms = []
        bind = []
        for i, (name, parent, values, _) in enumerate(self.bones):
            translation, rotation = pose(values)
            append('nodes', dict(name=name, translation=translation, rotation=rotation, children=[]))
            doc['nodes'][parent+1]['children'].append(i+1)
            if parent >= 0:
                position, orientation = transforms[parent]
                translation = add(position, rotate(orientation, translation))
                rotation = multiply(orientation, rotation)
            transforms.append((translation, rotation))
            inv = inverse(rotation)
            matrix = []
            for axis in ((1,0,0), (0,1,0), (0,0,1)):
                matrix.extend((*rotate(inv, axis), 0))
            bind.append((*matrix, *rotate(inv, tuple(-x for x in translation)), 1))
        append('skins', dict(joints=list(range(1, len(bind)+1)),
                             inverseBindMatrices=accessor(bind, '16f', 'MAT4')))

        textures = self
        if not self.read(180, 'i')[0]:
            textures = Studio(self.path.with_name(self.path.stem + 'T.mdl'))
        count, start = textures.read(180, 'ii')
        sizes = []
        for i in range(count):
            offset = start + i * 80
            name = textures.name(offset, 64)
            flags, width, height, image_offset = textures.read(offset+64, '4i')
            end = image_offset + width*height
            image = Image.frombytes('P', (width,height), textures.data[image_offset:end])
            image.putpalette(textures.data[end:end+768])
            masked = bool(flags & 0x40)
            if masked:
                image.info['transparency'] = 255
            stream = io.BytesIO()
            image.save(stream, 'PNG')
            append('images', dict(name=name, bufferView=buffer(stream.getvalue()), mimeType='image/png'))
            append('textures', dict(source=i))
            append('materials', dict(name=name, alphaMode='MASK' if masked else 'OPAQUE',
                                     pbrMetallicRoughness=dict(baseColorTexture=dict(index=i),
                                                               metallicFactor=0, roughnessFactor=1)))
            sizes.append((width,height))

        _, _, skin_offset = textures.read(192, '3i')
        count, start = self.read(204, 'ii')
        primitives = []
        for i in range(count):
            group = start + i*76
            models, base, model_offset = self.read(group+64, '3i')
            model = model_offset + (body // base % models) * 112
            mesh_count, meshes, _, vertex_bones, vertices, _, normal_bones, normals = self.read(model+72, '8i')
            for j in range(mesh_count):
                _, cursor, skin, _, _ = self.read(meshes+j*20, '5i')
                material, = textures.read(skin_offset+2*skin, 'H')
                width, height = sizes[material]
                points, directions, uv, joints, faces = [], [], [], [], []
                while True:
                    length, = self.read(cursor, 'h')
                    cursor += 2
                    if not length:
                        break
                    first = len(points)
                    for k in range(abs(length)):
                        vertex, normal, s, t = self.read(cursor, '4h')
                        cursor += 8
                        bone = self.data[vertex_bones+vertex]
                        position, orientation = transforms[bone]
                        x,y,z = self.read(vertices+vertex*12, '3f')
                        points.append(add(position, rotate(orientation, (x*UNIT,z*UNIT,-y*UNIT))))
                        x,y,z = self.read(normals+normal*12, '3f')
                        normal_bone = self.data[normal_bones+normal]
                        directions.append(rotate(transforms[normal_bone][1], (x,z,-y)))
                        joints.append((bone,0,0,0))
                        uv.append((s/width, t/height))
                        if k >= 2:
                            a, b = (k-2, k-1) if length > 0 else (0, k-1)
                            if length > 0 and k % 2:
                                a, b = b, a
                            faces.extend(((first+b,), (first+a,), (first+k,)))
                if points:
                    primitives.append(dict(
                        attributes=dict(POSITION=accessor(points,'3f','VEC3',bounds=True),
                                        NORMAL=accessor(directions,'3f','VEC3'),
                                        TEXCOORD_0=accessor(uv,'2f','VEC2'),
                                        JOINTS_0=accessor(joints,'4H','VEC4',5123),
                                        WEIGHTS_0=accessor([(1,0,0,0)]*len(points),'4f','VEC4')),
                        indices=accessor(faces,'I','SCALAR',5125), material=material))
        root['children'].append(append('nodes', dict(name='Geometry', mesh=0, skin=0)))
        append('meshes', dict(primitives=primitives))

        count, start = self.read(164, 'ii')
        pending = set(sequences)
        for i in range(count):
            entry = start+i*176
            name = self.name(entry,32)
            if name not in pending:
                continue
            pending.remove(name)
            fps, = self.read(entry+32, 'f')
            frames, = self.read(entry+56, 'i')
            times = accessor([(frame/fps,) for frame in range(frames)], 'f', 'SCALAR', bounds=True)
            endpoints = (accessor([(0,), ((frames-1)/fps,)], 'f', 'SCALAR', bounds=True)
                         if frames > 2 else times)
            clip = dict(name=name, samplers=[], channels=[])
            for bone in range(len(self.bones)):
                poses = [self.animation(entry,bone,frame) for frame in range(frames)]
                translations, rotations = map(list, zip(*poses))
                for frame in range(1, frames):
                    if sum(x*y for x,y in zip(rotations[frame-1], rotations[frame])) < 0:
                        rotations[frame] = tuple(-x for x in rotations[frame])
                for path, rows, fmt, kind in (('translation',translations,'3f','VEC3'),
                                               ('rotation',rotations,'4f','VEC4')):
                    time_axis = times
                    if len(rows) > 2 and all(row == rows[0] for row in rows[1:]):
                        time_axis, rows = endpoints, [rows[0], rows[-1]]
                    clip['channels'].append(dict(sampler=len(clip['samplers']),
                                                 target=dict(node=bone+1,path=path)))
                    clip['samplers'].append(dict(input=time_axis,output=accessor(rows,fmt,kind)))
            append('animations', clip)
        if pending:
            raise ValueError(f'Missing Studio sequences: {sorted(pending)}')
        if not doc['animations']:
            del doc['animations']
        output.parent.mkdir(parents=True, exist_ok=True)
        gltf_write(output, doc, binary)
        print(f'{output}: {len(primitives)} primitives')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--body', type=int, default=0)
    parser.add_argument('--sequences', nargs='*', default=[])
    args = parser.parse_args()
    Studio(args.source).convert(args.output, args.body, args.sequences)
