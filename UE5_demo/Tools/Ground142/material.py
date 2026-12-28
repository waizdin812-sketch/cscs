import unreal as u
me=u.MaterialEditingLibrary
lib=u.EditorAssetLibrary
mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_Wear142','/Game/Review142',u.Material,u.MaterialFactoryNew())
assert mat
mat.set_editor_property('two_sided',True)
def node(kind,x,y,**options):
    obj=me.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
    for k,v in options.items():obj.set_editor_property(k,v)
    return obj
def link(a,b,p,out=''):
    assert me.connect_material_expressions(a,out,b,p)
def prop(a,p,out=''):
    assert me.connect_material_property(a,out,getattr(u.MaterialProperty,'MP_'+p))
white=lib.load_asset('/Engine/EngineResources/WhiteSquareTexture')
base=node('TextureSampleParameter2D',-720,-320,parameter_name='Pigment',texture=white)
vc=node('VertexColor',-720,-590)
mul=node('Multiply',-310,-260)
link(base,mul,'A','RGB')
link(vc,mul,'B')
prop(mul,'BASE_COLOR')
relief=node('TextureSampleParameter2D',-720,150,parameter_name='Relief',texture=white)
twice=node('Multiply',-420,180,const_b=2.)
link(relief,twice,'A','RGB')
dec=node('Subtract',-230,180,const_b=1.)
link(twice,dec,'A')
prop(dec,'NORMAL')
prop(relief,'ROUGHNESS','A')
me.recompile_material(mat)
assert lib.save_loaded_asset(mat,False)
u.log('WEAR142 saved')
