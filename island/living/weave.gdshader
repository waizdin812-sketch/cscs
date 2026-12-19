shader_type spatial;
render_mode cull_disabled;
uniform sampler2D cloth:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D nap:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform sampler2D pattern_map:source_color,filter_linear_mipmap,repeat_disable;
uniform sampler2D ground_pass:filter_linear,repeat_disable;
uniform vec3 dye;
uniform int kind;
varying vec3 world;
void vertex(){world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-vec3(-60.,36.,386.);}
void fragment(){
 if(!FRONT_FACING){NORMAL=-NORMAL;}
 vec2 st=kind==1?UV*.58:UV;
 vec2 texels=fwidth(st)*vec2(textureSize(nap,0));
 float thread=smoothstep(1.8,10.,max(texels.x,texels.y));
 vec3 yarn=dye;
 if(kind==2){yarn*=vec3(.72,.739,.76);}
 if(kind==1){yarn=vec3(.448,.411,.344);}
 float val=dot(texture(cloth,st).rgb,vec3(.27,.48,.25));
 ALBEDO=yarn*(.38+1.3*sqrt(val));
 if(kind==0){
  vec3 print_color=texture(pattern_map,vec2(.028,.02)+vec2(.945,.96)*UV.yx).rgb;
  float l=dot(print_color,vec3(.32,.53,.15));
  vec3 wool=mix(l*vec3(1.15,.99,.78),print_color,.42);
  vec3 contact=texture(ground_pass,(world.xz+vec2(4.8,3.25))/vec2(6.,6.5)).rgb;
  ALBEDO=(wool*.81+vec3(.125,.099,.064))*(.58+.82*val)*(.26+.74*contact.r);
 }
 NORMAL_MAP=texture(nap,st,.34).rgb;
 NORMAL_MAP_DEPTH=mix(kind==1?.65:.43,.18,thread);
 ROUGHNESS=.72+.23*texture(grain,st).r;
 SPECULAR=.19;
}
