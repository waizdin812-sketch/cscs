"""Convert the three original hair maps to RGBA for import in UE."""
import sys
from pathlib import Path
from PIL import Image


def stage(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(('PillarWoman', 'Tifa', 'MHXX')):
        folder, = (source / str(i)).glob('*/Assets/Textures')
        color = Image.open(folder / (name+'_Hair_BaseColor.tga'))
        if name == 'MHXX':
            opacity = Image.open(folder / (name+'_Hair_Opacity.tga')).convert('L')
            assert opacity.size == color.size
            color.putalpha(opacity)
        assert color.mode == 'RGBA'
        mask = color.getchannel('A')
        assert mask.getextrema() == (0,255) and sum(mask.histogram()[1:255]) > 0
        target = destination / f'T_ResidentHair{i}.png'
        color.save(target)
        assert target.stat().st_size < 50000000
        assert Image.open(target).tobytes() == color.tobytes()
        print(name, color.size, target.name, target.stat().st_size)


if __name__ == '__main__':
    stage(*map(Path, sys.argv[1:]))
