"""Append to IslandRealism/graph.py after importing the Isles texture set.

One finish for the moving fleet. UV0 stays on the panel, UV1 holds paint
membership and local height in metres. Only rain and snow use world UVs.
"""
dest='/Game/Weathered/Isles'
start('Touring')
clear=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
           if k.replace('_','').upper()=='MSMCLEARCOAT')
data_sockets=[next((getattr(u.MaterialProperty,k) for k in dir(u.MaterialProperty)
                    if k.replace('_','').upper()=='MPCUSTOMDATA'+str(i)),None) for i in range(2)]
layered=all(k is not None for k in data_sockets)
# Some commandlet builds hide both custom data sockets. Bake a
# single dielectric finish with weather-dependent specular in that case.
props(mat,shading_model=clear if layered else u.MaterialShadingModel.MSM_DEFAULT_LIT,
      tangent_space_normal=True)
place=node('WorldPosition',-3100,540)
normal=node('VertexNormalWS',-3100,870)
colour=node('VertexColor',-3100,1190)
uv=node('TextureCoordinate',-3100,-310,coordinate_index=0)
panel=node('TextureCoordinate',-3100,60,coordinate_index=1)
field=custom('return saturate((float2(P.xy)*.01+5120.)/12288.);',
             dict(P=place),2,-2560,490)
coverage=node('TextureSampleParameter2D',-1830,444,
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,texture=texture('T_FI_Weather_M'),
        sampler_source=u.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS,parameter_name='Coverage')
wire(field,coverage,'UVs')
splash=custom('return float2(A)*float2(.876,1.423)+float2(.19,.04);',dict(A=uv),2,-2500,-380)
dust=tex('T_FI_Weather_M',splash,-450)
mica=tex('T_FI_Snow_M',uv,-81)
condition=custom("""
float finish=saturate(float2(Mark).x);
float height=float2(Mark).y;
float upward=smoothstep(.47,.92,normalize(float3(N)).z);
float wet=saturate(Storm.g*1.26)*saturate(.72+.3*Air.b);
float layer=40.*lerp(Storm.r,Storm.b,.45);
// A warm bonnet clears before the unheated roof, and the window
// masks never touch this graph. Small ridges break up the last frost.
float roof=smoothstep(.91,1.5,height);
float build=layer*(.65+.63*Air.g)+2.6*(Ice.r-.49)-lerp(7.8,1.4,roof);
float snow=finish*upward*smoothstep(0.,5.6,build);
float skirt=finish*smoothstep(.02,.68,.72-height+.095*(Air.g-.45));
return float4(finish,wet,snow,skirt);
""",dict(Mark=panel,N=normal,Storm=coverage,Air=dust,Ice=mica),4,-1010,-55)
surface=custom("""
float3 c=max(.002,float3(Enamel));
float scale=dot(c,float3(.26,.59,.15));
float chrome=smoothstep(.15,.47,scale)*(1.-Grade.x);
float pigment=Grade.x*(.983+.025*Grain.r+.015*Air.g);
float3 top=lerp(c,c*pigment,Grade.x);
float mud=Grade.w*(.124+.12*Air.b)*(1.-.67*Grade.y);
top=lerp(top,float3(.174,.124,.067),mud);
top*=1.-Grade.y*lerp(.21,.067,Grade.x);
float base=lerp(lerp(.548,.21,chrome),.276+.034*Grain.g,Grade.x);
float rough=lerp(base,.148,.54*Grade.y)+.24*mud;
float3 frost=float3(.754,.821,.895)*(.812+.26*Grain.r+.08*Air.b);
return float4(lerp(top,frost,Grade.z),lerp(rough,.773,Grade.z));
""",dict(Enamel=colour,Grade=condition,Air=dust,Grain=mica),4,-557,-496)
send(split(surface,True,-507),'BASE_COLOR')
send(split(surface,False,-239),'ROUGHNESS')
metal=custom("""
float scale=dot(float3(C),float3(.26,.59,.15));
return lerp(.015+.52*smoothstep(.22,.53,scale),.277,Q.x)*(1.-Q.z)*(1.-.45*Q.w);
""",dict(C=colour,Q=condition),1,-429,84)
send(metal,'METALLIC')
if layered:
    coat=custom('return lerp(.042*Q.y,.894,Q.x)*(1.-Q.z)*(1.-.42*Q.w);',
                dict(Q=condition),1,-450,370)
    finish=custom('return lerp(.179+.031*G.b,.083,Q.y)+.12*Q.w;',
                  dict(Q=condition,G=mica),1,-450,634)
    for value,parameter in zip((coat,finish),data_sockets):
        assert mel.connect_material_property(value,'',parameter)
else:
    specular=custom('return lerp(.391+.143*Q.x,.317,Q.z)+.065*Q.y-.065*Q.w;',
                    dict(Q=condition),1,-451,389)
    send(specular,'SPECULAR')
u.log('COACH183 layers='+str(layered))
save()
u.log('COACH183 finish ready')
