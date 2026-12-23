"""Download CC0 scenery to an external build directory."""
from pathlib import Path
import subprocess, json, hashlib, concurrent.futures
root=Path('sources')
def fetch(url,p,sha=None):
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists() or (sha and hashlib.md5(p.read_bytes()).hexdigest()!=sha):
        subprocess.run(['curl','--retry','1','-fsSL','--max-time','720','-o',str(p)+'.part',url],check=True)
        Path(str(p)+'.part').replace(p)
    if sha and hashlib.md5(p.read_bytes()).hexdigest()!=sha: raise ValueError(p)
    return p
def asset(name):
    try:
        d=root/name
        a=json.loads(fetch('https://api.polyhaven.com/files/'+name,d/'meta.json').read_bytes())
        if 'gltf' in a:
            f=a['gltf']['1k']['gltf']
            print(name,f['size'],list(f['include']),flush=True)
            fetch(f['url'],d/(name+'.gltf'),f['md5'])
            for k,x in f['include'].items():
                if '..' in Path(k).parts or Path(k).is_absolute(): raise ValueError(k)
                fetch(x['url'],d/k,x['md5'])
        else:
            for role in ['Diffuse','nor_gl','Rough']:
                x=a[role]['2k']['jpg']
                fetch(x['url'],d/(role+'.jpg'),x['md5'])
        print('OK',name,flush=True)
    except Exception as e: raise RuntimeError(name) from e
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    list(pool.map(asset,'fir_tree_01 pine_sapling_medium grass_medium_01 wild_rooibos_bush forest_floor grass_path_2 rocky_trail_02'.split()))
