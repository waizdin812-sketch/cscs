#!/usr/bin/env python3
"""Verify the embedded Godot 4.4 or 4.8 PCK in a Windows export, including member hashes."""
import argparse
import hashlib
import struct
from pathlib import Path


def check(exe: Path) -> None:
    with exe.open('rb') as handle:
        handle.seek(-12, 2)
        length, magic = struct.unpack('<Q4s', handle.read(12))
        if magic != b'GDPC' or length > handle.tell()-12:
            raise ValueError('Missing embedded Godot PCK trailer')
        handle.seek(-12-length, 2)
        start = handle.tell()
        signature, version, _, _, _, flags, base = struct.unpack('<4s5IQ', handle.read(32))
        if signature != b'GDPC' or flags != 2 or version not in (2, 4):
            raise ValueError('Unsupported PCK format')
        if version == 4:
            directory, = struct.unpack('<Q', handle.read(8))
            if not base <= directory <= length - 4:
                raise ValueError('Invalid PCK directory offset')
            handle.seek(start + directory)
        else:
            handle.seek(64, 1)
        count, = struct.unpack('<I',handle.read(4))
        entries = []
        for _ in range(count):
            size, = struct.unpack('<I',handle.read(4))
            name = handle.read(size).rstrip(b'\0').decode()
            offset,size,md5,member_flags = struct.unpack('<QQ16sI',handle.read(36))
            if member_flags:
                raise ValueError('Unsupported encrypted member '+name)
            entries.append((name,offset,size,md5))
        errors = []
        settings = False
        for name,offset,size,expected in entries:
            if offset+base+size>length:
                errors.append(name+' exceeds PCK payload')
                continue
            handle.seek(start+base+offset)
            content = handle.read(size)
            if hashlib.md5(content).digest()!=expected:
                errors.append(name+' MD5 mismatch')
            if name=='project.binary':
                settings = content.startswith(b'ECFG')
        if not settings:
            errors.insert(0,'project.binary missing ECFG header')
        if errors:
            raise ValueError(f'{len(errors)} package errors. First failure: '+errors[0])
        print(f'{exe.name} has a readable ECFG and {count} verified PCK members')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe',type=Path)
    check(parser.parse_args().exe)
