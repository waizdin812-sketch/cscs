shader_type spatial;
render_mode cull_disabled,blend_mix;
uniform sampler2D street:filter_linear,repeat_disable;
uniform sampler2D dust:filter_linear_mipmap,repeat_enable;
uniform float weight=0.;
uniform bool door=false;
varying vec3 pos;
void vertex(){pos=VERTEX;}
void fragment(){
 vec2 sample_uv=vec2(.5-pos.x/40.,1.-pos.y/16.);
 float film=texture(dust,pos.xy/2.7).r;
 vec3 radiance=texture(street,sample_uv+vec2(.00042,-.00024)*(film-.5)).rgb;
 float edge=pow(1.-clamp(abs(dot(VIEW,NORMAL)),0.,1.),5.);
 float reflection=(door?.12:.32)+edge*.56;
 // The Compatibility viewport stores display-encoded radiance.
 if(OUTPUT_IS_SRGB)reflection=pow(reflection,1./2.2);
 ALBEDO=vec3(.018,.026,.031)*(.64+.43*film);
 // A camera texture already contains incident illumination. Do not relight it.
 EMISSION=radiance*weight*reflection*(FRONT_FACING?1.:0.);
 SPECULAR=.11*(1.-weight);
 ROUGHNESS=.11+.17*film;
 ALPHA=door?.29+edge*.51:.99;
}
