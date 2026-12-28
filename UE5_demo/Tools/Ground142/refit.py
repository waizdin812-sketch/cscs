import mesh,sculpt,sys
from pathlib import Path
original=mesh.bevel
def refit(v,f,mat):
    if mat in (53,54):
        n=len(f)
        v,f=sculpt.detail(v,f,2 if mat==53 else 4)
        mesh.stats['added']+=(len(f)-n)//3
    return original(v,f,mat)
mesh.bevel=refit
mesh.convert(*map(Path,sys.argv[1:]))
