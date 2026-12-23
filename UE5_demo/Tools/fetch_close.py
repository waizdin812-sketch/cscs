"""Fetch only pinned inputs into the target worker's private build folder."""
from pathlib import Path
import subprocess,hashlib,concurrent.futures,zipfile,shutil,json
here=Path(__file__).resolve().parent
pins={p:h for h,p in [row.split() for row in (here/'closeup.sha256').read_text().splitlines()]}
def get(url,name):
    dest=Path(name)
    if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==pins[name]:return
    tmp=dest.with_suffix(dest.suffix+'.part')
    subprocess.run(['curl','-fsSL','--retry','1','--max-time','180',url,'-o',str(tmp)],check=True)
    if hashlib.sha256(tmp.read_bytes()).hexdigest()!=pins[name]:raise ValueError(name)
    tmp.replace(dest)
def maps(key):
    spec=json.loads(subprocess.check_output(['curl','-fsSL','--max-time','60','https://api.polyhaven.com/files/'+key]))
    for role in ['Diffuse','nor_gl','Rough']:
        get(spec[role]['2k']['jpg']['url'],key+role+'.jpg')
get('https://tevy.dev/models/assault-rifle/v1/lod0.glb','carbine.glb')
get('https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.2.0.zip','human.zip')
with zipfile.ZipFile('human.zip') as f:f.extract('human_base_meshes_bundle.blend')
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(maps,['denim_fabric_05','metal_plate','brown_leather']))
get('https://cdn.jsdelivr.net/npm/meshoptimizer@0.24.0/meshopt_decoder.js','meshopt_decoder.js')
for ext in ['js','wasm']:
    name='basis_transcoder.'+ext
    get('https://cdn.jsdelivr.net/npm/three@0.171.0/examples/jsm/libs/basis/'+name,name)
shutil.copyfile(here/'decode_close.cjs','decode_close.cjs')
subprocess.run(['node','decode_close.cjs'],check=True)
