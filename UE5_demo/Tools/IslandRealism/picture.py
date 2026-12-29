"""Append to graph.py for the live set in Ridge, using Electra's 2D output."""
start('Broadcast')
props(mat,two_sided=False,shading_model=u.MaterialShadingModel.MSM_UNLIT)
img=node('TextureSampleParameter2D',-1024,-114,parameter_name='Programme',
    texture=lib.load_asset('/Engine/EngineResources/WhiteSquareTexture'),
    sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
code="""
float3 tone=clamp(float3(Picture.rgb),0.,1.);
return (.0016+tone*1.17)*Power;"""
power=node('ScalarParameter',-1024,219,parameter_name='Power',default_value=1.)
signal=custom(code,dict(Picture=img,Power=power),3,-590,-48)
send(signal,'EMISSIVE_COLOR')
save()
u.log('READY160 broadcast')
