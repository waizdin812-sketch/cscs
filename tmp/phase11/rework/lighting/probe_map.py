"""Sample the BSP shader light multiplier on area-weighted upward-facing map triangles."""
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
MAPS = ROOT / "assets/maps"
WIDTHS = {"SCALAR":1,"VEC2":2,"VEC3":3}
DTYPES = {5126:"<f4",5125:"<u4",5123:"<u2",5121:"u1"}


def lightmap_points(map_id):
    model = (MAPS / f"{map_id}.glb").read_bytes()
    json_size = struct.unpack_from("<I", model, 12)[0]
    doc = json.loads(model[20:20+json_size])
    data_start = 28 + json_size
    pixels = np.asarray(Image.open(MAPS / f"{map_id}_lightmap.png").convert("RGB"))
    h, w = pixels.shape[:2]

    def read(key):
        acc = doc["accessors"][key]
        view = doc["bufferViews"][acc["bufferView"]]
        dtype = np.dtype(DTYPES[acc["componentType"]])
        width = WIDTHS[acc["type"]]
        start = data_start + view.get("byteOffset",0) + acc.get("byteOffset",0)
        return np.ndarray((acc["count"],width), dtype=dtype, buffer=model, offset=start,
                          strides=(view.get("byteStride",dtype.itemsize*width),dtype.itemsize))

    values,weights = [],[]
    for node in doc["nodes"]:
        if "mesh" not in node or node.get("name","").startswith("brush_"):
            continue
        assert not any(k in node for k in ("translation","rotation","scale","matrix"))
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            attr = prim["attributes"]
            if "TEXCOORD_1" not in attr:
                continue
            faces = read(prim["indices"]).reshape(-1,3)
            faces = faces[read(attr["NORMAL"])[faces,1].mean(axis=1) > .9]
            if not len(faces):
                continue
            coords = read(attr["POSITION"])[faces]
            area = .5 * np.linalg.norm(np.cross(coords[:,1]-coords[:,0], coords[:,2]-coords[:,0]),axis=1)
            texels = np.clip(read(attr["TEXCOORD_1"])[faces].mean(axis=1)*[w,h]-.5,[0,0],[w-1,h-1])
            i = np.floor(texels).astype(int)
            f = texels-i
            rgb = np.zeros((len(faces),3))
            for a in (0,1):
                for b in (0,1):
                    sample = pixels[np.minimum(i[:,1]+b,h-1),np.minimum(i[:,0]+a,w-1)]
                    factor = (f[:,0] if a else 1-f[:,0]) * (f[:,1] if b else 1-f[:,1])
                    rgb += factor[:,None]*sample
            brightness = np.minimum(2*rgb/255,1)@[.2126,.7152,.0722]
            values.extend(brightness)
            weights.extend(area)
    values,weights = np.array(values),np.array(weights)
    order = np.argsort(values)
    cumulative = np.cumsum(weights[order])/weights.sum()
    qs = np.interp([.1,.5,.9],cumulative,values[order])
    return {"triangles":len(values),"area_m2":round(float(weights.sum()),2),
            "multiplier_p10_p50_p90":[round(float(v),3) for v in qs],
            "area_at_or_above_099":round(float(weights[values>=.99].sum()/weights.sum()),4)}


if __name__ == "__main__":
    paths = sorted(MAPS.glob("*_lightmap.png"))
    result = {p.stem.removesuffix("_lightmap"):lightmap_points(p.stem.removesuffix("_lightmap")) for p in paths if (MAPS/(p.stem.removesuffix("_lightmap")+".glb")).exists()}
    target = Path(__file__).resolve().with_name("地图烘焙亮度取样.json")
    target.write_text(json.dumps(result,indent=2)+"\n")
    print(target.read_text())
