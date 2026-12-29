"""Small, individually versionable files for the loose region overlay."""
import struct
import zlib

MAX_ASSET_BYTES=50_000_000
PART_BYTES=46_000_000

def region_payload(root,packed,chunk_size=PART_BYTES):
    assert 0<chunk_size<MAX_ASSET_BYTES and 8<len(packed)<384*1024**2
    # The regular single file keeps its original size and CRC header. A
    # negative first value signals a short envelope of consecutive RDG parts.
    index=root/'Island.rdg'
    if len(packed)<=chunk_size:
        index.write_bytes(packed)
        return
    count=(len(packed)+chunk_size-1)//chunk_size
    assert count<=32
    for j in range(count):
        part=packed[j*chunk_size:(j+1)*chunk_size]
        (root/f'Island.{j:02d}.rdg').write_bytes(part)
    index.write_bytes(struct.pack('<iiIi',-16001,len(packed),zlib.crc32(packed),count))

def check_files(root):
    sizes=[(p.stat().st_size,p) for p in root.rglob('*') if p.is_file()]
    largest=max(sizes)
    if largest[0]>=MAX_ASSET_BYTES:raise ValueError(('asset size limit',largest))
    return largest
