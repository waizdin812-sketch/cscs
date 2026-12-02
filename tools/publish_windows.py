#!/usr/bin/env python3
"""Publish a verified embedded Windows export and its independent phase entry points."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("candidate", type=Path)
args = parser.parse_args()
source = args.candidate.resolve(strict=True)
with source.open("rb") as stream:
    if stream.read(2) != b"MZ":
        raise ValueError("Expected a Windows executable")
targets = [root / "build/windows-x64/CSCS.exe"]
targets.extend(root / f"build/milestones/CSCS-Phase{stage}.exe" for stage in ("2", "3", "4", "5A", "5B"))
for target in targets:
    if source == target:
        continue
    target.parent.mkdir(exist_ok=True, parents=True)
    pending = target.with_suffix(".pending")
    if pending.exists():
        pending.unlink()
    try:
        os.link(source, pending)
    except OSError:
        shutil.copyfile(source, pending)
    os.replace(pending, target)
with source.open("rb") as stream:
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024*1024), b""):
        h.update(chunk)
print(h.hexdigest(), source)
