"""Fetch original CC0 road and stone maps into the isolated staging directory."""
import json, hashlib, subprocess
from pathlib import Path
def fetch(url):
    return subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','110',url])
for name in ['asphalt_02','rock_face_03']:
    d=Path('sources')/name/'textures'
    d.mkdir(parents=True,exist_ok=True)
    info=json.loads(fetch('https://api.polyhaven.com/files/'+name))
    for key,tag in [('Diffuse','diff'),('nor_gl','nor_gl'),('Rough','rough')]:
        item=info[key]['2k']['jpg']
        p=d/(name+'_'+tag+'_2k.jpg')
        data=p.read_bytes() if p.exists() else fetch(item['url'])
        if hashlib.md5(data).hexdigest()!=item['md5']:raise ValueError(p)
        p.write_bytes(data)
        print(p,flush=True)
