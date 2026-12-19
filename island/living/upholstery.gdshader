shader_type spatial;
uniform sampler2D base:source_color,filter_linear_mipmap;
uniform sampler2D normal_tex:hint_normal,filter_linear_mipmap;
uniform int kind;
void fragment(){
 vec3 c=texture(base,UV).rgb;
 float grey=dot(vec3(.34,.52,.14),c);
 if(kind==0){
  ALBEDO=mix(vec3(.164,.166,.156),sqrt(c)*vec3(.95,.91,.87),.56);
 }else if(kind==1){
  ALBEDO=mix(vec3(.253,.195,.152),mix(vec3(grey),c,.65)*.79,.64);
 }else{
  ALBEDO=(kind==2?vec3(.414,.352,.255):vec3(.28,.126,.091))*(.831+.29*sqrt(grey));
 }
 vec2 texels=fwidth(UV)*vec2(textureSize(normal_tex,0));
 float micro=smoothstep(1.6,9.,max(texels.x,texels.y));
 NORMAL_MAP=texture(normal_tex,UV,.26).rgb;
 NORMAL_MAP_DEPTH=mix(kind==0?.55:.38,.21,micro);
 ROUGHNESS=kind==0?.62:(kind==1?.69:.89);
 SPECULAR=kind==0?.36:.22;
}
