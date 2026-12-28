"""Losslessly pack or restore project assets, without changing the Git index."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "asset_parts"
INDEX = PARTS / "manifest.json"
LIMIT = 50_000_000
DISTRICT = "UE5_demo/Content/RidgeData/DistrictSurfaces.bin"
DISTRICT_INDEX = (ROOT / DISTRICT).with_suffix(".parts.json")


def index_for(name):
    return DISTRICT_INDEX if name == DISTRICT else INDEX


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pack(name):
    src = ROOT / name
    before = src.stat()
    checksum = hashlib.sha256()
    parts = []
    with src.open("rb") as f:
        while block := f.read(45_000_000):
            checksum.update(block)
            data = gzip.compress(block, compresslevel=5, mtime=0)
            if len(data) > LIMIT:
                raise ValueError(name)
            part = digest(data) + ".gz"
            path = index_for(name).parent / part
            if not path.exists():
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                    tmp.write(data)
                Path(tmp.name).chmod(0o644)
                Path(tmp.name).replace(path)
            if digest(path.read_bytes()) != part[:-3]:
                raise ValueError(part)
            parts.append(part)
    if before.st_mtime_ns != src.stat().st_mtime_ns:
        raise RuntimeError("Changed while packing: " + name)
    print("packed", name, flush=True)
    return dict(path=name, size=before.st_size, sha256=checksum.hexdigest(), parts=parts)


def restore(entry, base):
    dest = base / entry["path"]
    dest.resolve().relative_to(base.resolve())
    if dest.exists():
        with dest.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() == entry["sha256"]:
                return
        raise FileExistsError(f"Local edits preserved: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        h = hashlib.sha256()
        with tmp.open("wb") as f:
            for name in entry["parts"]:
                data = (index_for(entry["path"]).parent / name).read_bytes()
                if digest(data) + ".gz" != name:
                    raise ValueError(name)
                block = gzip.decompress(data)
                h.update(block)
                f.write(block)
        if tmp.stat().st_size != entry["size"] or h.hexdigest() != entry["sha256"]:
            raise ValueError(dest)
        tmp.chmod(0o644)
        if dest.exists():
            raise FileExistsError(dest)
        tmp.rename(dest)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pack", nargs="+", type=Path)
    mode.add_argument("--park", action="store_true", help="Remove only restored copies with verified parts")
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    entries = {e["path"]: e for index in (INDEX, DISTRICT_INDEX) if index.exists()
               for e in json.loads(index.read_text())}
    with ThreadPoolExecutor(6) as pool:
        if args.pack:
            paths = sorted({f.resolve().relative_to(ROOT).as_posix() for f in args.pack})
            for entry in pool.map(pack, paths):
                entries[entry["path"]] = entry
            for index in {index_for(path) for path in paths}:
                group = [entries[k] for k in sorted(entries) if index_for(k) == index]
                temp = index.with_suffix(".tmp")
                temp.write_text(json.dumps(group, indent=2) + "\n")
                temp.replace(index)
        elif args.park:
            for entry in entries.values():
                dest = args.output / entry["path"]
                dest.resolve().relative_to(args.output.resolve())
                if not dest.exists():
                    continue
                before = dest.stat()
                with dest.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != entry["sha256"]:
                        raise FileExistsError(f"Local edits preserved: {dest}")
                with tempfile.TemporaryDirectory(dir=args.output) as temp:
                    restore(entry, Path(temp))
                if dest.stat().st_mtime_ns != before.st_mtime_ns:
                    raise RuntimeError(f"Changed during verification: {dest}")
                dest.unlink()
        else:
            if not entries:
                raise ValueError("Empty or missing manifest")
            list(pool.map(lambda e: restore(e, args.output), entries.values()))
            print("Verified", len(entries), "assets")
