"""Concatenate with surfaces.py or plants.py for a UE 5.6 PythonScript commandlet.
Art160 contains the PNGs produced by bake.py and the plant mesh imports.
"""
import json
from pathlib import Path
import unreal as u
lib=u.EditorAssetLibrary
mel=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art160'
dest='/Game/Weathered'
meta=json.loads((root/'surfaces.json').read_text())

def props(obj,**kwargs):
    for k,v in kwargs.items():obj.set_editor_property(k,v)
    return obj

def texture(name):
    kind=name.split('_')[-1]
    target=dest+('/Plants' if name.startswith('T_Wild') else '/Maps')
    path=target+'/'+name
    if lib.does_asset_exist(path):return lib.load_asset(path)
    filename=root/(name+'.png')
    assert filename.exists(),filename
    task=props(u.AssetImportTask(),filename=str(filename),destination_path=target,replace_existing=False,automated=True,save=False)
    tools.import_asset_tasks([task])
    obj=lib.load_asset(task.imported_object_paths[0])
    mode={'C':'TC_DEFAULT','A':'TC_DEFAULT','N':'TC_NORMALMAP','M':'TC_MASKS','H':'TC_GRAYSCALE'}[kind]
    props(obj,srgb=kind in 'CA',lod_group=u.TextureGroup.TEXTUREGROUP_WORLD,compression_settings=getattr(u.TextureCompressionSettings,mode))
    if kind=='H':props(obj,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    if kind=='N':props(obj,flip_green_channel=False)
    assert lib.save_loaded_asset(obj,False)
    return obj

def start(name,original=None):
    global mat
    path=dest+'/M_'+name
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        if not original:mel.delete_all_material_expressions(mat)
        else:
            # A duplicated road graph must retain its authored paint mask, exactly once.
            raise ValueError('Use a clean destination when duplicating '+path)
    else:
        mat=lib.duplicate_asset(original,path) if original else tools.create_asset('M_'+name,dest,u.Material,u.MaterialFactoryNew())
    assert mat,name
    props(mat,two_sided=True,tangent_space_normal=False)
def save():
    mel.recompile_material(mat)
    assert lib.save_loaded_asset(mat,False)
    u.log('SURFACE160 '+mat.get_name())
def node(cls,x,y,**kw):
    return props(mel.create_material_expression(mat,getattr(u,'MaterialExpression'+cls),x,y),**kw)
def wire(a,b,k='',ch=''):
    assert mel.connect_material_expressions(a,ch,b,k),(k,ch)
def send(a,k,ch=''):
    assert mel.connect_material_property(a,ch,getattr(u.MaterialProperty,'MP_'+k)),k
def custom(code,args,dim,x,y):
    obj=node('Custom',x,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)),inputs=[props(u.CustomInput(),input_name=k) for k in args])
    for k,v in args.items():
        if isinstance(v,tuple):wire(v[0],obj,k,v[1])
        else:wire(v,obj,k)
    return obj
def split(a,rgb,y):
    obj=node('ComponentMask',-250,y,r=rgb,g=rgb,b=rgb,a=not rgb)
    wire(a,obj)
    return obj
def tex(name,uv,y,kind=None):
    kind=kind or name.split('_')[-1]
    sm={'C':'COLOR','A':'COLOR','N':'NORMAL','M':'MASKS','H':'LINEAR_GRAYSCALE'}[kind]
    asset=lib.load_asset(name) if name.startswith('/') else texture(name)
    assert asset,name
    sampler=u.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS if kind=='H' else u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS
    s=node('TextureSample',-1260,y,texture=asset,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sm),sampler_source=sampler)
    wire(uv,s,'UVs')
    return s
def emit(col,norm,metal=None):
    send(split(col,True,0),'BASE_COLOR')
    send(split(col,False,220),'ROUGHNESS')
    send(norm,'NORMAL')
    if metal:send(metal,'METALLIC')
    save()
def foliage():
    shading=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel) if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    props(mat,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.39,shading_model=shading)
