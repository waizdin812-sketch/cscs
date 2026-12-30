"""Append to graph.py to import the distant Field canopy."""
start('Canopy')
# Every crossing shares one shade, independent of the orientation of
# the underlying sheets. A gradient and the tree's own shade are baked.
unlit=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
           if k.replace('_','').upper()=='MSMUNLIT')
props(mat,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED,
      opacity_mask_clip_value=.252,shading_model=unlit)
plate=texture('T_Canopy_A')
props(plate,do_scale_mips_for_alpha_coverage=True,alpha_coverage_thresholds=u.Vector4(.0,.0,.0,.252))
assert lib.save_loaded_asset(plate,False)
u.log('ALPHA160 coverage '+str(plate.get_editor_property('alpha_coverage_thresholds')))
uv=node('TextureCoordinate',-1924,0)
leaves=tex('T_Canopy_A',uv,0)
tone=node('VertexColor',-1532,411)
sun=node('ScalarParameter',-1532,658,parameter_name='DayVal',default_value=1.)
color=custom("""
float3 c=Albedo.rgb*Tint.rgb;
return c*lerp(float3(.057,.077,.097),float3(.868,.907,.884),Lighting);
""",dict(Albedo=leaves,Tint=tone,Lighting=sun),3,-641,118)
send(leaves,'OPACITY_MASK','A')
send(color,'EMISSIVE_COLOR')
save()
u.log('READY160 canopy')
