"""Build two ResidentPose-compatible meshes per Rocketbox GLB in a fresh output directory.

Use the CPU worker's bpy environment. Source and installed assets are read only.
IDs match task 156, not the order of files returned by a dataset listing.
"""
import sys, re, io, struct, zlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from skeleton import aim, read_skin

IDS = [f'{job}-{sex}-01' for job in ('medical','business','construction','police','security','military','sports')
       for sex in ('female','male')] + ['fire-male-02','gardener-male-01','wood-male-01',
                                         'female-adult-01','female-adult-02','female-adult-04']


def slot(name):
    name=re.sub(r'[^a-z0-9]','',name.lower())
    name=re.sub(r'^.*?bip\d*','',name)
    center={'pelvis':0,'spine':1,'spine1':15,'spine2':16,'spine3':16,'neck':17,'head':2}
    if name in center:return center[name]
    for i,side in enumerate(('l','r')):
        if not name.startswith(side):continue
        part=name[1:]
        for j,label in enumerate(('thigh','calf','foot','upperarm','forearm','hand')):
            if part==label:return 3+6*i+j
        if part=='clavicle':return 18+i
        if part.startswith('toe'):return 20+i
        digit=re.fullmatch('finger([0-4])([12]?)',part)
        if digit:return 22+15*i+3*int(digit[1])+int(digit[2] or 0)
    return None


def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)


def binding(rig,target):
    src={}
    lookup={}
    for bone in rig.data.bones:
        j=slot(bone.name)
        if j is not None:
            src[j]=np.array(rig.matrix_world@bone.head_local)
        cursor=bone
        while cursor and slot(cursor.name) is None:cursor=cursor.parent
        if cursor:lookup[bone.name]=slot(cursor.name)
    missing=set(range(15))-src.keys()
    if missing:raise ValueError(('Unmapped joints',missing,list(lookup)[:20]))
    # Source coordinates -> centimetres, +Y forward, left at -X.
    x=unit(src[9]-src[3])
    y=unit(np.cross(src[2]-src[0],x))
    z=np.cross(x,y)
    basis=np.stack([x,y,z])
    if np.dot(y,src.get(20,src[5])-src[5])<0:raise ValueError('Check toe orientation')
    scale=np.linalg.norm(target[2]-target[0])/np.linalg.norm(src[2]-src[0])
    src={k:basis@v*scale for k,v in src.items()}
    child={0:1,1:15,15:16,16:17,17:2,18:6,19:12,3:4,4:5,5:20,9:10,10:11,11:21,
           6:7,7:8,8:28,12:13,13:14,14:43}
    transforms={}
    for j,start in src.items():
        end=child.get(j)
        if j>=22 and (j-22)%3!=2:end=j+1
        m=np.eye(3)
        if end in src:
            a,b=src[end]-start,target[end]-target[j]
            if min(np.linalg.norm(a),np.linalg.norm(b))>.1:
                axis=unit(a)
                m=aim(a,b)@(np.eye(3)+(np.linalg.norm(b)/np.linalg.norm(a)-1)*np.outer(axis,axis))
        transforms[j]=(m,target[j]-m@start)
    return lookup,transforms,basis*scale


def textures(path):
    data=path.read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+length])
    def image(ref):
        item=doc['images'][doc['textures'][ref['index']]['source']]
        view=doc['bufferViews'][item['bufferView']]
        start=28+length+view.get('byteOffset',0)
        return Image.open(io.BytesIO(data[start:start+view['byteLength']]))
    return {m['name']:(image(m['pbrMetallicRoughness']['baseColorTexture']).convert('RGBA'),
                       image(m['normalTexture']).convert('RGB') if 'normalTexture' in m else None,
                       m.get('alphaMode')=='MASK') for m in doc['materials']}


def block(data):
    return struct.pack('<i',len(data))+data


def bake(objects,fit,output,lod,sole,maps):
    import bpy
    lookup,transforms,basis=fit
    materials=list(dict.fromkeys(m for o in objects for m in o.data.materials if m))
    side=int(np.ceil(np.sqrt(len(materials))))
    tile=(512 if lod else 1024)//side
    atlas=Image.new('RGBA',(side*tile,side*tile))
    detail=Image.new('RGB',atlas.size,(128,128,255))
    masked=[]
    for k,mat in enumerate(materials):
        albedo,normal,cut=maps[mat.name]
        for sheet,source in ((atlas,albedo),(detail,normal)):
            if source is None:continue
            image=source.resize((tile-8,tile-8),Image.Resampling.LANCZOS)
            sheet.paste(Image.fromarray(np.pad(np.asarray(image),((4,4),(4,4),(0,0)),mode='edge')),
                        (k%side*tile,k//side*tile))
    points=[];weights=[];uv=[];tri=[]
    for ob in objects:
        if lod and len(ob.data.polygons)>500:
            mod=ob.modifiers.new('Distance','DECIMATE')
            mod.ratio=.36
            mod.use_collapse_triangulate=True
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=ev.to_mesh()
        mesh.calc_loop_triangles()
        if not mesh.uv_layers.active:raise ValueError(ob.name)
        local={}
        for face in mesh.loop_triangles:
            k=materials.index(ob.data.materials[face.material_index])
            ids=[]
            for index,loop in zip(face.vertices,face.loops):
                u,v=mesh.uv_layers.active.data[loop].uv
                key=(index,k,round(u,6),round(v,6))
                if key not in local:
                    vertex=mesh.vertices[index]
                    w=np.zeros(52)
                    for g in vertex.groups:
                        j=lookup.get(ob.vertex_groups[g.group].name)
                        if j is not None:w[j]+=g.weight
                    if w.sum()<1.e-5:raise ValueError(('unbound',ob.name,index))
                    w[np.argsort(-w)[4:]]=0
                    w/=w.sum()
                    p=basis@np.array(ob.matrix_world@vertex.co)
                    fitted=sum(w[j]*(transforms[j][0]@p+transforms[j][1]) for j in w.nonzero()[0])
                    local[key]=len(points)
                    points.append(fitted);weights.append(w)
                    uv.append((np.clip([u,1-v],0,1)*(tile-8)+4+np.array([k%side,k//side])*tile)/(side*tile))
                ids.append(local[key])
            if maps[materials[k].name][2]:masked.append(len(tri))
            tri.append(ids)
        ev.to_mesh_clear()
    p,w,uv,t=map(np.asarray,(points,weights,uv,tri))
    # Correct each shoe independently, without offsetting the hips or the head.
    for foot,toe in ((5,20),(11,21)):
        mask=w[:,foot]+w[:,toe]
        delta=sole[foot]-p[mask>.5,2].min()
        if abs(delta)>12:raise ValueError(('shoe',foot,delta))
        p[:,2]+=delta*mask
    a,b,c=p[t].transpose(1,0,2)
    q,r=b-a,c-a
    x,y,z=uv[t].transpose(1,0,2)
    s,d=y-x,z-x
    normal=np.zeros_like(p);tangent=np.zeros_like(p)
    n=np.cross(q,r)
    tan=unit(q*d[:,1:]-r*s[:,1:])*np.sign(s[:,0:1]*d[:,1:]-s[:,1:]*d[:,0:1])
    for i in range(3):
        np.add.at(normal,t[:,i],n)
        np.add.at(tangent,t[:,i],tan)
    normal=unit(normal)
    tangent=unit(tangent-normal*(normal*tangent).sum(1,keepdims=True))
    vertices=np.c_[p,normal,uv,tangent,np.ones(len(p))].astype('<f4')
    joints=np.argsort(-w,axis=1)[:,:4]
    values=np.take_along_axis(w,joints,axis=1).astype('<f4')
    if not (np.isfinite(vertices).all() and np.allclose(values.sum(1),1) and
            0<len(p)<=500000 and 0<t.size<=3000000):raise ValueError(output)
    raw=vertices.tobytes()+joints.astype('u1').tobytes()+values.tobytes()+t[:,::-1].astype('<i4').tobytes()
    with output.open('xb') as f:
        f.write(struct.pack('<iii',7201,len(p),t.size)+block(zlib.compress(raw)))
        for image in (atlas.convert('RGB'),detail,Image.new('RGB',(8,8),(255,166,0))):
            stream=io.BytesIO()
            image.save(stream,'PNG')
            f.write(block(stream.getvalue()))
    if masked:
        ids=np.unique(t[masked]).astype('<i4')
        with output.with_suffix('.lash').open('xb') as f:
            f.write(struct.pack('<5i',13401,len(p),t.size,len(masked),len(ids)))
            f.write(np.asarray(masked,'<i4').tobytes()+ids.tobytes()+uv[ids].astype('<f4').tobytes())
            atlas.save(f,'PNG')
    print(output.name,len(p),len(t),p.min(0),p.max(0),flush=True)


def main(src,dest,citizens):
    import bpy
    dest.mkdir(parents=True,exist_ok=False)
    # Rotations around a single axis do not uniquely determine finger pivots.
    # Use the original measured rest positions, including all finger offsets.
    bind=np.load(Path(__file__).parent/'Life'/'ResidentBind.npy')
    assert bind.shape==(4,52,3)
    soles={}
    for palette in (0,3):
        v,j,w,_=read_skin(citizens,palette,0)
        soles[palette]={foot:v[(w*np.isin(j,[foot,toe])).sum(1)>.5,2].min() for foot,toe in ((5,20),(11,21))}
    for i,name in enumerate(IDS,1):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(src/(name+'.glb')))
        objects=list(bpy.context.scene.objects)
        rig,=[o for o in objects if o.type=='ARMATURE']
        rig.data.pose_position='REST'
        bpy.context.view_layer.update()
        meshes=[o for o in objects if o.type=='MESH' and o.find_armature()==rig]
        if not meshes:raise ValueError(name)
        palette=3 if 7<=i<=12 else 0
        fit=binding(rig,bind[palette])
        maps=textures(src/(name+'.glb'))
        for lod in (0,1):
            bake(meshes,fit,dest/f'RB{i:02d}_{lod}.rig',lod,soles[palette],maps)
    (dest/'LICENSE.md').write_bytes((src.parent/'LICENSE.md').read_bytes())
    (dest/'models.txt').write_text('Microsoft Rocketbox | https://github.com/microsoft/Microsoft-Rocketbox\n'
        'GLB | https://huggingface.co/datasets/rxr1/rocketbox-avatars-glb\n'+
        ''.join(f'RB{i:02d} {name}\n' for i,name in enumerate(IDS,1)),encoding='utf-8')


if __name__=='__main__':
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
