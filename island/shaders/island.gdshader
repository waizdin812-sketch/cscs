shader_type spatial;
render_mode cull_disabled;
uniform sampler2D chassis_map:filter_nearest,repeat_disable;
uniform sampler2D cast_shadows:filter_linear,repeat_disable;
uniform sampler2D routes:filter_linear_mipmap,repeat_disable;
uniform sampler2D altitude:filter_linear,repeat_disable;
uniform bool early;
uniform sampler2D horizon:filter_linear_mipmap,repeat_disable;
uniform float shadow_reach=112.;
uniform bool afternoon=false;
uniform sampler2D low_sun:filter_linear_mipmap,repeat_disable;
uniform sampler2D blocks:filter_linear_mipmap,repeat_disable;
uniform sampler2D canopy:filter_linear,repeat_disable;
uniform sampler2D turf:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D loam:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D leaves:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D loam_n:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D rock:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D beach:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D street:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D street_n:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D kerb:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D grit:source_color,filter_linear_mipmap,repeat_enable;
#include "res://island/shaders/relief.gdshaderinc"
uniform sampler2D slab:filter_linear_mipmap,repeat_enable;
uniform sampler2D slab_n:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D tarmac:filter_linear_mipmap,repeat_enable;
uniform sampler2D outcrop:filter_linear_mipmap,repeat_enable;
uniform sampler2D outcrop_n:hint_normal,filter_linear_mipmap,repeat_enable;
float chassis(vec2 p){
 vec2 d=abs(p)-vec2(.71,1.69);
 float gap=length(max(d,vec2(0.)));
 return .28+.54*smoothstep(.0,.49,gap)+.18*smoothstep(.2,1.24,gap);
}
varying vec3 wp;
varying float slope;
void vertex(){
 wp=VERTEX;
 slope=NORMAL.y;
 TANGENT=normalize(vec3(NORMAL.y,-NORMAL.x,0.001));
 BINORMAL=normalize(cross(TANGENT,NORMAL));
}
void fragment(){
 vec2 p=wp.xz, st=(p+1024.)/4096.;
 float dist=length(wp-CAMERA_POSITION_WORLD);
 vec4 road=texture(routes,st);
 vec3 level=texture(altitude,st).rgb;
 float trees=texture(canopy,st).r;
 vec2 b=mat2(vec2(.8,.6),vec2(-.6,.8))*p;
 float patch=texture(loam,b*.0032).g;
 float noise=texture(grit,b*.017).g;
 float turf_factor=clamp(patch*.87+noise*.24,.0,1.);
 vec3 grass=texture(turf,b*.32).rgb*vec3(.69,1.07,1.04);
 vec3 far=mix(vec3(.35,.39,.24),vec3(.24,.32,.19),turf_factor)*(.74+.53*noise);
 grass=mix(grass,far,smoothstep(7.,95.,dist)*.83);
 vec3 earth=mix(texture(loam,p*.42).rgb,texture(leaves,b*.43).rgb,smoothstep(.31,.72,noise));
 vec3 col=mix(grass,earth*.78,clamp(trees*.91+.34*(1.-smoothstep(.19,.46,patch)),0.,1.));
 vec3 ray=vec3(dot(VIEW,TANGENT),dot(VIEW,BINORMAL),dot(VIEW,NORMAL));
 vec2 stone_uv=vec2(.82*p.x+.54*p.y,-wp.y*.91-.27*p.x+.21*p.y)*.133;
 vec3 stone=relief_hit(outcrop,stone_uv,ray,.018,dist);
 vec3 cliff=texture(rock,stone.xy).rgb*stone.z*mix(.61,.91,noise);
 float steep=1.-smoothstep(.55,.86,slope+.09*(noise-.45));
 col=mix(col,cliff*(.75+.4*patch),max(steep,.54*smoothstep(88.,163.,wp.y)));
 col=mix(texture(beach,p*.28).rgb*(.56+.6*smoothstep(0.,1.7,wp.y)),col,smoothstep(.45,3.15,wp.y+steep*2.+noise));
 col*=mix(.86,1.12,turf_factor)*(.73+.51*level.b)*mix(1.,level.g,smoothstep(42.,83.,dist));
 vec4 lot=texture(blocks,st);
 lot.a*=smoothstep(.86,.984,slope);
 vec3 cut=relief_hit(slab,p*.387,ray,.0043,dist);
 vec3 pavement=texture(kerb,cut.xy).rgb*cut.z;
 if(abs(p.x-1910.)<46. && abs(p.y-78.)<17.){
  float x=abs(p.x-1910.);
  float dx=min(min(abs(x-8.),abs(x-17.)),min(abs(x-27.),abs(x-37.)));
  float dz=min(abs(p.y-71.),abs(p.y-84.));
  pavement*=.31+.69*smoothstep(1.16,1.78,length(vec2(dx,dz)));
 }
 pavement=mix(pavement,vec3(dot(pavement,vec3(.26,.61,.13))),.51);
 col=mix(col,pavement*.74,lot.a);
 float path=smoothstep(.1,.76,road.g);
 float asphalt=smoothstep(.12,.75,max(road.r,road.b));
 col=mix(col,texture(grit,b*.43).rgb*.85,path);
 col=mix(col,pavement*.80,road.a);
 vec3 chip=relief_hit(tarmac,p*.185,ray,.0017,dist);
 vec3 tar=texture(street,chip.xy).rgb*chip.z;
 tar=mix(tar,texture(street,b*.237).rgb,.34);
 col=mix(col,tar*.72*(.88+.18*noise),asphalt);
 float baked=texture(cast_shadows,st).r;
 vec4 sky_field=texture(horizon,(p+1025.)/4098.);
 float hill=afternoon?sky_field.a:(early?sky_field.g:sky_field.b);
 float distant=smoothstep(.85*shadow_reach,shadow_reach,dist);
 float shade=(afternoon?texture(low_sun,st).r:(early?lot.r:lot.g))*distant;
 // Only take over terrain cast shadows where the cascades end.
 shade=max(shade,hill*distant*.86);
 float sky_open=1.-.62*sky_field.r;
 AO=sky_open;
 col*=1.-.18*sky_field.r;
 col*=(1.-.68*shade)*(1.-.52*lot.b);
 col*=chassis(p-vec2(4.39,55.))*chassis(p-vec2(-4.31,14.));
 if(dist<118.){
  vec4 axle=texture(chassis_map,st);
  if(axle.a>0.){
   vec2 delta=fract(p)-.5-(axle.rg*255.-128.)/31.;
   float a=axle.b*3.14159265;
   vec2 local=vec2(dot(delta,vec2(cos(a),-sin(a))),dot(delta,vec2(sin(a),cos(a))));
   float wheel=length((abs(local)-vec2(.798,1.367))*vec2(1.,.63));
   float exposure=chassis(local)*(.53+.47*smoothstep(.014,.28,wheel));
   col*=mix(exposure,1.,smoothstep(85.,118.,dist));
  }
 }
 // Sky access under the ticket canopy and at the bases of the two bench pairs.
 vec2 apron=vec2(abs(p.x-2540.),p.y-2468.);
 if(apron.x<22. && apron.y>0. && apron.y<10.){
   float shade_lip=1.-smoothstep(1.,4.15,apron.y);
   float cover=shade_lip*(1.-smoothstep(6.9,8.,apron.x));
   float foot=min(abs(apron.x-4.89),abs(apron.x-13.34));
   vec2 bench=vec2(foot,abs(apron.y-6.45));
   float gap=length(max(bench-vec2(.61,.14),vec2(0.)));
   float bed=length(vec2(min(abs(apron.x-8.15),min(abs(apron.x-10.94),abs(apron.x-13.24))),apron.y-7.4));
   float access=(1.-.36*cover)*(.48+.52*smoothstep(.0,.42,gap))*(.37+.63*smoothstep(.52,1.,bed));
   col*=mix(.59,1.,access);
   AO=access*sky_open;
 }
 ALBEDO=col*mix(1.,baked,distant)*.88;
 NORMAL_MAP=mix(texture(loam_n,p*.42).rgb,texture(street_n,chip.xy).rgb,asphalt);
 NORMAL_MAP=mix(NORMAL_MAP,texture(outcrop_n,stone.xy).rgb,steep*(1.-asphalt));
 NORMAL_MAP=mix(NORMAL_MAP,texture(slab_n,cut.xy).rgb,max(lot.a,road.a)*(1.-asphalt));
 NORMAL_MAP_DEPTH=(1.-smoothstep(12.,74.,dist))*(.48+.36*trees+.48*steep+.34*asphalt);
 ROUGHNESS=mix(.87,.51+.33*noise,asphalt);
 SPECULAR=.21;
}
