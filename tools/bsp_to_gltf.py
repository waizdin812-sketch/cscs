#!/usr/bin/env python3
"""Convert GoldSrc BSP v30 world geometry using its local WAD texture libraries."""
import json
import math
import re
import struct
import sys
from pathlib import Path

from PIL import Image


def gltf_write(path, document, binary):
    binary.extend(bytes(-len(binary) % 4))
    document['buffers'] = [dict(byteLength=len(binary))]
    encoded = json.dumps(document, separators=(',', ':')).encode()
    encoded += b' ' * (-len(encoded) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(encoded) + len(binary)) +
                     struct.pack('<II', len(encoded), 0x4E4F534A) + encoded +
                     struct.pack('<I4s', len(binary), b'BIN\0') + binary)


class LightmapAtlas:
    """Pack the static RGB samples with a border for bilinear filtering."""
    width = 1024

    def __init__(self):
        self.tiles = []
        self.x, self.y, self.row_height = 0, 0, 0

    def add(self, coordinates, offset, lighting):
        left, top = [math.floor(min(axis) / 16) for axis in zip(*coordinates)]
        right, bottom = [math.ceil(max(axis) / 16) for axis in zip(*coordinates)]
        width, height = right - left + 1, bottom - top + 1
        if offset < 0:
            width = height = 1
            pixels = bytes([128] * 3)
        else:
            pixels = lighting[offset:offset + width * height * 3]
        if self.x + width + 2 > self.width:
            self.y += self.row_height
            self.x = self.row_height = 0
        image = Image.frombytes("RGB", (width, height), pixels)
        x, y = self.x + 1, self.y + 1
        self.tiles.append((x, y, image))
        self.x += width + 2
        self.row_height = max(self.row_height, height + 2)
        return [(x + 0.5 + min(width-1, max(0, u/16-left)),
                 y + 0.5 + min(height-1, max(0, v/16-top))) for u, v in coordinates]

    def save(self, path):
        atlas = Image.new("RGB", (self.width, self.y + self.row_height))
        for x, y, tile in self.tiles:
            w, h = tile.size
            atlas.paste(tile, (x, y))
            atlas.paste(tile.crop((0, 0, w, 1)), (x, y-1))
            atlas.paste(tile.crop((0, h-1, w, h)), (x, y+h))
            atlas.paste(atlas.crop((x, y-1, x+1, y+h+1)), (x-1, y-1))
            atlas.paste(atlas.crop((x+w-1, y-1, x+w, y+h+1)), (x+w, y-1))
        atlas.save(path)
        return atlas.size


def main():
    bsp_path, game_root, output_root = map(Path, sys.argv[1:4])
    bsp = bsp_path.read_bytes()
    version, = struct.unpack_from('<i', bsp)
    if version != 30:
        raise ValueError(f'Expected BSP v30, got {version}')
    lumps = [bsp[o:o+n] for o, n in
             (struct.unpack_from('<ii', bsp, 4 + i * 8) for i in range(15))]
    entity_text = lumps[0].decode('latin1', 'replace')
    entities = []
    for block in re.findall(r'\{([^}]*)\}', entity_text):
        entity = dict(re.findall(r'"([^"]*)"\s*"([^"]*)"', block))
        if entity:
            entities.append(entity)
    interactive = bsp_path.stem in ("cf_dust", "de_dust2", "de_inferno", "de_nuke", "zm_abyss")
    brush_faces = {}
    for entity in entities:
        if entity.get('model', '').startswith('*') and (interactive or entity.get('classname') in ('func_buyzone', 'func_bomb_target')):
            model = int(entity['model'][1:])
            if interactive:
                first, count = struct.unpack_from('<ii', lumps[14], model * 64 + 56)
                for face in range(first, first + count):
                    brush_faces[face] = model
            bounds = struct.unpack_from('<6f', lumps[14], model * 64)
            x0, y0, z0, x1, y1, z1 = bounds
            entity['bounds_min'] = [x0*.0254, z0*.0254, -y1*.0254]
            entity['bounds_max'] = [x1*.0254, z1*.0254, -y0*.0254]
    world = next((e for e in entities if e.get('classname') == 'worldspawn'), {})

    wad_textures = {}
    for wad_ref in world.get('wad', '').split(';'):
        if not wad_ref.strip():
            continue
        wad_name = Path(wad_ref.replace('\\', '/')).name
        wad_path = game_root / wad_name
        if not wad_path.exists():
            wad_path = game_root.parent / "valve" / wad_name
        if not wad_path.exists():
            continue
        wad = wad_path.read_bytes()
        magic, count, directory = struct.unpack_from('<4sii', wad)
        if magic not in (b'WAD2', b'WAD3'):
            continue
        for item in range(count):
            entry = directory + item * 32
            pos, stored, _, kind, compressed, _ = struct.unpack_from('<iiiBBH', wad, entry)
            name = wad[entry + 16:entry + 32].split(b'\0')[0].decode('latin1').lower()
            if not pos or compressed or kind != 0x43:
                continue
            tex = wad[pos:pos + stored]
            width, height = struct.unpack_from('<ii', tex, 16)
            offsets = struct.unpack_from('<4i', tex, 24)
            if width < 1 or height < 1 or not offsets[0]:
                continue
            pixels = tex[offsets[0]:offsets[0] + width * height]
            palette_pos = offsets[3] + width * height // 64
            if palette_pos + 2 > len(tex):
                continue
            palette_count, = struct.unpack_from('<H', tex, palette_pos)
            palette = tex[palette_pos + 2:palette_pos + 2 + 3 * min(palette_count, 256)]
            palette = palette[:768]
            palette += bytes([0, 0, 0]) * (256 - len(palette) // 3)
            image = Image.frombytes('P', (width, height), pixels)
            image.putpalette(palette)
            if name.startswith('{'):
                image.info['transparency'] = 255
                image = image.convert('RGBA')
            else:
                image = image.convert('RGB')
            wad_textures[name] = image

    texture_lump = lumps[2]
    texture_count, = struct.unpack_from('<i', texture_lump)
    texture_images, texture_names, texture_sizes = [], [], []
    for index in range(texture_count):
        offset, = struct.unpack_from('<i', texture_lump, 4 + index * 4)
        if offset < 0:
            texture_images.append(None)
            texture_names.append('missing')
            texture_sizes.append((1, 1))
            continue
        name = texture_lump[offset:offset + 16].split(b'\0')[0].decode('latin1').lower()
        width, height = struct.unpack_from('<ii', texture_lump, offset + 16)
        mip_offsets = struct.unpack_from('<4i', texture_lump, offset + 24)
        palette_pos = offset + mip_offsets[3] + width * height // 64
        if mip_offsets[0] == 0 or palette_pos + 2 > len(texture_lump):
            image = wad_textures.get(name, Image.new('RGB', (64, 64), (255, 0, 255)))
        else:
            pixels = texture_lump[offset + mip_offsets[0]:offset + mip_offsets[0] + width * height]
            mip_size = width * height + width * height // 4 + width * height // 16 + width * height // 64
            palette_count, = struct.unpack_from('<H', texture_lump, palette_pos)
            palette = texture_lump[palette_pos + 2:palette_pos + 2 + min(palette_count, 256) * 3]
            palette = palette[:768]
            palette += bytes([0, 0, 0]) * (256 - len(palette) // 3)
            image = Image.frombytes('P', (width, height), pixels)
            image.putpalette(palette)
            if name.startswith('{'):
                image.info['transparency'] = 255
                image = image.convert('RGBA')
            else:
                image = image.convert('RGB')
        texture_images.append(image)
        texture_names.append(name)
        texture_sizes.append((width, height))

    vertices = [struct.unpack_from('<3f', lumps[3], i) for i in range(0, len(lumps[3]), 12)]
    planes = [struct.unpack_from('<4fi', lumps[1], i) for i in range(0, len(lumps[1]), 20)]
    texinfos = [struct.unpack_from('<8fii', lumps[6], i) for i in range(0, len(lumps[6]), 40)]
    faces = [struct.unpack_from('<Hhihh4Bi', lumps[7], i) for i in range(0, len(lumps[7]), 20)]
    lighting = lumps[8]
    edges = [struct.unpack_from('<HH', lumps[12], i) for i in range(0, len(lumps[12]), 4)]
    surfedges = [struct.unpack_from('<i', lumps[13], i)[0] for i in range(0, len(lumps[13]), 4)]

    document = {'asset': {'version': '2.0', 'generator': 'CSCS local GoldSrc BSP reader'},
                'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [],
                'materials': [], 'textures': [], 'images': [], 'bufferViews': [], 'accessors': []}
    binary = bytearray()

    def add(kind, value):
        document[kind].append(value)
        return len(document[kind]) - 1

    def view(data):
        binary.extend(bytes(-len(binary) % 4))
        idx = add('bufferViews', dict(buffer=0, byteOffset=len(binary), byteLength=len(data)))
        binary.extend(data)
        return idx

    def accessor(values, component, type_name, bounds=False):
        width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[type_name]
        fmt = {5125: 'I', 5126: 'f'}[component] * width
        data = b''.join(struct.pack('<' + fmt, *row) for row in values)
        entry = dict(bufferView=view(data), componentType=component, count=len(values), type=type_name)
        if bounds:
            entry['min'] = list(map(min, zip(*values)))
            entry['max'] = list(map(max, zip(*values)))
        return add('accessors', entry)

    for name, image in zip(texture_names, texture_images):
        if image is None:
            image = Image.new('RGB', (1, 1), (255, 0, 255))
        import io
        stream = io.BytesIO()
        image.save(stream, format='PNG')
        image_id = add('images', dict(name=name, bufferView=view(stream.getvalue()), mimeType='image/png'))
        texture_id = add('textures', dict(source=image_id))
        material = dict(name=name, doubleSided=True,
                         pbrMetallicRoughness=dict(baseColorTexture=dict(index=texture_id),
                                                   metallicFactor=0, roughnessFactor=1))
        if name.startswith('{'):
            material['alphaMode'] = 'MASK'
        add('materials', material)

    atlas = LightmapAtlas()
    grouped = {}
    for face_index, face in enumerate(faces):
        plane_id, side, first_edge, edge_count, texinfo_id = face[:5]
        if edge_count < 3 or texinfo_id >= len(texinfos):
            continue
        texinfo = texinfos[texinfo_id]
        texture_id = texinfo[8]
        if texture_id >= len(texture_names):
            continue
        if texture_names[texture_id] in ('sky', 'aaatrigger', 'missing'):
            continue
        width, height = texture_sizes[texture_id]
        points, uvs, texture_coordinates = [], [], []
        for j in range(edge_count):
            directed = surfedges[first_edge + j]
            edge = edges[abs(directed)]
            point = vertices[edge[0] if directed >= 0 else edge[1]]
            u = sum(texinfo[k] * point[k] for k in range(3)) + texinfo[3]
            v = sum(texinfo[k + 4] * point[k] for k in range(3)) + texinfo[7]
            points.append((point[0] * .0254, point[2] * .0254, -point[1] * .0254))
            uvs.append((u / width, v / height))
            texture_coordinates.append((u, v))
        light_pixels = atlas.add(texture_coordinates, face[9], lighting)
        positions, texcoords, normals, light_uvs, indices = grouped.setdefault(
            (brush_faces.get(face_index, 0), texture_id), ([], [], [], [], []))
        x, y, z = planes[plane_id][:3]
        sign = -1 if side else 1
        normals.extend([(sign*x, sign*z, -sign*y)] * edge_count)
        base = len(positions)
        positions.extend(points)
        texcoords.extend(uvs)
        light_uvs.extend(light_pixels)
        for j in range(1, edge_count - 1):
            indices.extend((base, base + j + 1, base + j))

    output_root.mkdir(parents=True, exist_ok=True)
    atlas_width, atlas_height = atlas.save(output_root / f"{bsp_path.stem}_lightmap.png")
    for (brush, texture_id), (positions, texcoords, normals, light_uvs, indices) in grouped.items():
        primitive = dict(attributes=dict(POSITION=accessor(positions, 5126, 'VEC3', True),
                                         NORMAL=accessor(normals, 5126, 'VEC3'),
                                         TEXCOORD_0=accessor(texcoords, 5126, 'VEC2'),
                                         TEXCOORD_1=accessor([(u/atlas_width, v/atlas_height) for u,v in light_uvs], 5126, 'VEC2')),
                         indices=accessor([(index,) for index in indices], 5125, 'SCALAR'),
                         material=texture_id)
        mesh_id = add('meshes', dict(name=texture_names[texture_id], primitives=[primitive]))
        node_name = f'brush_{brush}_{texture_id}' if brush else texture_names[texture_id]
        node_id = add('nodes', dict(name=node_name, mesh=mesh_id))
        document['scenes'][0]['nodes'].append(node_id)

    output_root.mkdir(parents=True, exist_ok=True)
    output = output_root / f'{bsp_path.stem}.glb'
    gltf_write(output, document, binary)
    (output_root / f'{bsp_path.stem}_entities.json').write_text(json.dumps(entities, indent=2))
    print(f'Converted {len(grouped)} textured face groups to {output}')


if __name__ == '__main__':
    main()
