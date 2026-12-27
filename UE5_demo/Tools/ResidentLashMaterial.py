"""Run in the isolated Ridge editor to build the resident lash material."""
import unreal as u

path = '/Game/CSCS/Lobby'
name = 'M_ResidentLash'
lib = u.EditorAssetLibrary
me = u.MaterialEditingLibrary
mat = lib.load_asset(path+'/'+name) if lib.does_asset_exist(path+'/'+name) else (
    u.AssetToolsHelpers.get_asset_tools().create_asset(name,path,u.Material,u.MaterialFactoryNew()))
me.delete_all_material_expressions(mat)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
tex = me.create_material_expression(mat,u.MaterialExpressionTextureSampleParameter2D,-420,0)
tex.set_editor_property('parameter_name','Lashes')
tex.set_editor_property('texture',lib.load_asset('/Engine/EngineResources/WhiteSquareTexture'))
assert me.connect_material_property(tex,'RGB',u.MaterialProperty.MP_BASE_COLOR)
assert me.connect_material_property(tex,'A',u.MaterialProperty.MP_OPACITY)
for i,(slot,value) in enumerate([(u.MaterialProperty.MP_ROUGHNESS,.82),(u.MaterialProperty.MP_SPECULAR,.08)]):
    scalar=me.create_material_expression(mat,u.MaterialExpressionConstant,-310,350+110*i)
    scalar.set_editor_property('r',value)
    assert me.connect_material_property(scalar,'',slot)
me.recompile_material(mat)
assert lib.save_loaded_asset(mat,False)
u.log('LASH134 saved')
