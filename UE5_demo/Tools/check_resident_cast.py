"""Post-bake checks for the two shared resident rigs. Coordinates in cm, local +Y forward."""
from pathlib import Path
import struct
import sys
import zlib
import numpy as np


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(directory):
    clips = []
    with (directory / 'OriginalCast.bin').open('rb') as stream:
        for clip in range(13):
            frames, = struct.unpack('<i', stream.read(4))
            require(3 <= frames <= 360, f'clip {clip}: bad length')
            transforms = np.fromfile(stream, '<f4', frames * 768).reshape(frames, 64, 3, 4)
            require(np.isfinite(transforms).all(), f'clip {clip}: invalid bone')
            clips.append(transforms)
        require(not stream.read(1), 'unexpected extra clips')

    def landmark(clip, index, pos):
        return clips[clip][:, index] @ np.r_[pos, 1.]

    for level in (0, 1):
        with (directory / f'Original{level}.rig').open('rb') as stream:
            magic, n, count, size = struct.unpack('<4i', stream.read(16))
            require(magic == 7201 and 0 < n < 500000, 'bad mesh header')
            raw = zlib.decompress(stream.read(size))
        require(len(raw) == n * 68 + count * 4, 'bad mesh size')
        p = np.frombuffer(raw, '<f4', n*12).reshape(n, 12)[:, :3]
        joints = np.frombuffer(raw, 'u1', n*4, 48*n).reshape(n, 4)
        weights = np.frombuffer(raw, '<f4', n*4, 52*n).reshape(n, 4)
        require(np.allclose(weights.sum(1), 1., atol=.001) and joints.max() < 64, 'invalid skin')
        for side, base in ((-1, 3), (1, 9)):
            for offset in (3, 4, 5):
                wrong = (p[:, 0] * side < -8)[:, None] & (joints == base + offset)
                require(not (weights[wrong] > .01).any(), f'LOD {level}: arm on wrong side')
            sole = p[(p[:, 2] < 6) & (side*p[:, 0] > 5)]
            require(len(sole) and sole[:, 1].max() > 7, 'shoe does not point toward +Y')
            wrist = landmark(0, base+5, (side*44.26, -2.54, 107.77))
            require((side*wrist[:, 0] > 0).all(), 'idle wrists crossed')
            seated = landmark(12, base+1, (side*11.88, -1.90, 56.23))
            hip = landmark(12, 0, (0, -.75, 97.66))
            reach = np.median(seated[:, 1] - hip[:, 1])
            hand = landmark(3, base+5, (side*44.26, -2.54, 107.77))
            front = np.median(hand[:, 1] - landmark(3, 0, (0, -.75, 97.66))[:, 1])
            print('LOD', level, 'side', side, 'talk wrist offset', round(front, 2), 'seated knee offset', round(reach, 2))
            require(front > 5 and reach > 18, 'CAST forward axis reversed')
            for clip in (1, 2, 6):
                ankle = landmark(clip, base+2, (side*15.69, -4.40, 11.13))
                lift = ankle[:, 2]
                velocity = np.roll(ankle[:, 1], -1) - np.roll(ankle[:, 1], 1)
                contact = lift <= np.percentile(lift, 35)
                motion = np.median(velocity[contact])
                print('clip', clip, 'stance travel', round(motion, 2))
                require(motion < 0, f'clip {clip}: support foot slides forward')
    print('PASS: 13 clips, both LODs, hands, knees, bilateral support phase')


if __name__ == '__main__':
    validate(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'Content/RidgeData/Citizens')

