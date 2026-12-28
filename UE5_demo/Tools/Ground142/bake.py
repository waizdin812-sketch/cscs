"""Reproduce final geometry from a 0048 Preview.bin without a UE installation."""
import sys
from pathlib import Path
import subprocess
import tempfile
import os

def bake(source,output):
    tools=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as scratch:
        d=Path(scratch)
        text=(tools/'mesh.py').read_text()
        coarse='(h.min(1)>1.9)&(h.max(1)>15)'
        final='(h.min(1)>3.2)&(np.median(h,axis=1)>9)&(h.max(1)>35)'
        assert text.count(coarse)==1 and text.count('+32*stats')==1
        (d/'mesh.py').write_text(text.replace(coarse,final).replace('+32*stats','+stats["added"]+32*stats'))
        for script in ('refit.py','sculpt.py'):
            (d/script).write_bytes((tools/script).read_bytes())
        subprocess.run([sys.executable,'-B',d/'refit.py',source,d/'shape.bin'],check=True)
        subprocess.run([sys.executable,'-B',tools/'coast.py',d/'shape.bin',output],check=True)

if __name__=='__main__':
    source,output=map(Path,sys.argv[1:])
    if output.exists():raise FileExistsError(output)
    bake(source,output)
