shader_type spatial;
render_mode cull_disabled;
uniform sampler2D altitude:filter_linear,repeat_disable;
uniform sampler2D ripple:hint_normal,filter_linear_mipmap,repeat_enable;
varying vec2 p;
void vertex(){
 p=VERTEX.xz;
}
void fragment(){
 float d=clamp((.875-texture(altitude,(p+1024.)/4096.).r)*40.,0.,36.);
 vec2 w=vec2(.028,.015)*TIME;
 float range=length(p-CAMERA_POSITION_WORLD.xz);
 vec2 a=texture(ripple,p*vec2(.19,.34)+w).rg-.5;
 vec2 b=texture(ripple,p*vec2(.032,.054)-w*.45).gr-.5;
 float foam=(1.-smoothstep(.06,.72,d+.35*sin(TIME+p.x*.3+p.y*.22)))*(.46+a.x);
 vec3 water=mix(vec3(.121,.225,.208),vec3(.041,.112,.132),smoothstep(.1,8.,d+1.1*b.x));
 water=mix(water,vec3(.035,.072,.098),smoothstep(6.,28.,d));
 ALBEDO=water+max(0.,foam)*.58;
 NORMAL_MAP=vec3(.5+(a*.63+b*.58)*(1.-.37*smoothstep(50.,410.,range)),1.);
 ROUGHNESS=.39+.17*b.y;
 SPECULAR=.24;
}
