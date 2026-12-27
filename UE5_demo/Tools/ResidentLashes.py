"""Extract skinned lash sections from both compiled LODs without rewriting resident rigs."""
from pathlib import Path
import io, struct, sys, zlib
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix, csgraph


def extract(i, lod, grid, hair, low, high, source, citizens, dest):
    stem = f'Resident{i}_{lod}'
    with (citizens / (stem+'.rig')).open('rb') as f:
        magic, n, count, size = struct.unpack('<4i', f.read(16))
        assert magic == 7201
        data = zlib.decompress(f.read(size))
    a = np.frombuffer(data, '<f4', n*12).reshape(n, 12)
    tris = np.frombuffer(data, '<i4', count, offset=n*68).reshape(-1, 3)
    cell = np.array([hair % grid, hair // grid])
    indices = np.flatnonzero(((a[tris[:, 0], 6:8]*grid).astype(int) == cell).all(1))
    t = tris[indices]
    p = a[:, :3]
    # Group connected cards, including UV seams. Reject bangs crossing the eyelid.
    _, weld = np.unique(p.round(3), axis=0, return_inverse=True)
    w = weld.reshape(-1)[t]
    graph = coo_matrix((np.ones(t.size), (w.ravel(), np.roll(w, 1, axis=1).ravel())), shape=(n,n))
    groups = csgraph.connected_components(graph, directed=False)[1][w[:, 0]]
    keep = []
    for g in np.unique(groups):
        mask = groups == g
        xyz = p[t[mask]].reshape(-1,3)
        if xyz[:,2].min() > low and xyz[:,2].max() < high and xyz[:,1].min() > 4:
            keep.extend(indices[mask])
    keep = np.sort(np.array(keep, dtype='<i4'))
    if not lod:
        assert len(keep) == [228,448,312][i], (stem, len(keep))
    assert 12 <= len(keep) <= 500
    vertices = np.unique(tris[keep])
    assert p[vertices,0].min() < -4 and p[vertices,0].max() > 4
    tile = 512 if lod else 1024
    uv = ((a[vertices,6:8]*grid-cell)*tile-4)/(tile-8)
    folder, = (source/str(i)).glob('*/Assets/Textures')
    color, = folder.glob('*_Hair_BaseColor.tga')
    img = Image.open(color).convert('RGBA')
    if i == 2:
        alpha, = folder.glob('*_Hair_Opacity.tga')
        img.putalpha(Image.open(alpha).convert('L').resize(img.size))
    coords = uv*np.array(img.size)
    origin = np.maximum(np.floor(coords.min(0)).astype(int)-4,0)
    end = np.minimum(np.ceil(coords.max(0)).astype(int)+4,img.size)
    patch = img.crop((*origin,*end))
    uv = (coords-origin)/(end-origin)
    if lod:
        patch = patch.resize(tuple(max(1,s//2) for s in patch.size),Image.Resampling.LANCZOS)
    mask = np.asarray(patch.getchannel('A'))
    assert mask.min()<20 and mask.max()>128 and np.any((mask>0)&(mask<255))
    packed = io.BytesIO()
    patch.save(packed, 'PNG')
    output = struct.pack('<5i', 13401,n,count,len(keep),len(vertices))
    output += keep.tobytes()+vertices.astype('<i4').tobytes()+uv.astype('<f4').tobytes()+packed.getvalue()
    assert len(output)<50000000
    (dest/(stem+'.lash')).write_bytes(output)
    print(stem,len(keep),patch.size,len(output))


if __name__=='__main__':
    source, citizens, dest = map(Path, sys.argv[1:])
    dest.mkdir(exist_ok=True)
    for i, params in enumerate([(3,7,165,168.5),(4,5,157,160),(3,3,149,152)]):
        for lod in range(2):
            extract(i,lod,*params,source,citizens,dest)
