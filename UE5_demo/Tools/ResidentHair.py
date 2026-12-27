"""Build resident hair textures and a depth-writing, two-sided hair card material.

Stage the three source texture folders with ResidentHairSource.py before running
this in the UE Python commandlet. Both geometry LODs share the same mip chain.
"""
from pathlib import Path
import unreal as u

lib = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
me = u.MaterialEditingLibrary
folder = '/Game/CSCS/Lobby'
root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Art' / 'ResidentHair'


def props(obj, **values):
    for key, value in values.items():
        obj.set_editor_property(key, value)
    return obj


def texture(i):
    filename = root / f'T_ResidentHair{i}.png'
    task = props(u.AssetImportTask(), filename=str(filename), destination_path=folder,
                 automated=True, replace_existing=True, save=False)
    tools.import_asset_tasks([task])
    tex = lib.load_asset(task.imported_object_paths[0])
    props(tex, srgb=True, compression_settings=u.TextureCompressionSettings.TC_BC7,
          address_x=u.TextureAddress.TA_CLAMP, address_y=u.TextureAddress.TA_CLAMP,
          mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    assert lib.save_loaded_asset(tex, False)
    return tex


textures = [texture(i) for i in range(3)]
name = 'M_ResidentHair'
path = folder + '/' + name
mat = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(
    name, folder, u.Material, u.MaterialFactoryNew())
me.delete_all_material_expressions(mat)
# Temporal coverage preserves partial alpha without translucent card order artifacts.
props(mat, blend_mode=u.BlendMode.BLEND_MASKED, two_sided=True, dither_opacity_mask=True,
      opacity_mask_clip_value=.333, shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT)
sample = props(me.create_material_expression(mat, u.MaterialExpressionTextureSampleParameter2D, -480, 0),
               parameter_name='HairCards', texture=textures[0])
assert me.connect_material_property(sample, 'RGB', u.MaterialProperty.MP_BASE_COLOR)
assert me.connect_material_property(sample, 'A', u.MaterialProperty.MP_OPACITY_MASK)
for row, (slot, value) in enumerate([(u.MaterialProperty.MP_ROUGHNESS, .62),
                                     (u.MaterialProperty.MP_SPECULAR, .2)]):
    node = props(me.create_material_expression(mat,u.MaterialExpressionConstant,-310,350+110*row),r=value)
    assert me.connect_material_property(node, '', slot)
me.recompile_material(mat)
assert lib.save_loaded_asset(mat, False)
u.log('HAIR134 material saved')
