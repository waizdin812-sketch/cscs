// Decode the pinned CC0 carbine. All input paths relative to the external build directory.
const fs = require("node:fs");
const mesh = require("./meshopt_decoder.js");
const basis = require("./basis_transcoder.js");
async function decode() {
  const f = fs.readFileSync("carbine.glb");
  const n = f.readUInt32LE(12);
  const doc = JSON.parse(f.subarray(20, 20+n).toString());
  const bin = f.subarray(28+n);
  await mesh.ready;
  const basisModule = await basis({wasmBinary:fs.readFileSync("basis_transcoder.wasm")});
  basisModule.initializeBasis();
  const data=[];
  let offset=0;
  for(const view of doc.bufferViews) {
    const ex=view.extensions?.EXT_meshopt_compression;
    const first=ex?.byteOffset ?? view.byteOffset ?? 0;
    let payload=bin.subarray(first,first+(ex?.byteLength ?? view.byteLength));
    if(ex) {
      const bytes=Buffer.alloc(ex.count*ex.byteStride);
      mesh.decodeGltfBuffer(bytes,ex.count,ex.byteStride,payload,ex.mode,ex.filter||'NONE');
      payload=bytes;
      delete view.extensions;
    }
    view.buffer=0;
    view.byteOffset=offset;
    data.push(payload);
    offset+=payload.length;
    if(offset%4) {
      data.push(Buffer.alloc(4-offset%4));
      offset+=4-offset%4;
    }
  }
  const joined=Buffer.concat(data);
  for (const img of doc.images) {
    const v=doc.bufferViews[img.bufferView];
    const tex=new basisModule.KTX2File(joined.subarray(v.byteOffset,v.byteOffset+v.byteLength));
    const w=tex.getWidth(),h=tex.getHeight();
    console.log(img.name,w,h);
    const pix=Buffer.alloc(w*h*4);
    if(!tex.startTranscoding() || !tex.transcodeImage(pix,0,0,0,13,0,-1,-1)) throw Error(img.name);
    fs.writeFileSync(img.name.split('_').pop()+".rgba",pix);
    tex.close();tex.delete();
  }
  for(const k of ["textures","images","samplers","materials"]) delete doc[k];
  for(const m of doc.meshes) for(const p of m.primitives) delete p.material;
  doc.buffers=[{byteLength:joined.length,uri:"model.bin"}];
  doc.extensionsRequired=doc.extensionsUsed=["KHR_mesh_quantization"];
  fs.writeFileSync("model.bin",joined);
  fs.writeFileSync("model.gltf",JSON.stringify(doc));
}
decode().catch(e=>{console.error(e);process.exitCode=1;});
