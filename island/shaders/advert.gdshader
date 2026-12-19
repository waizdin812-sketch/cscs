shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D print_art:source_color,filter_linear_mipmap;
void fragment(){
 vec2 st=UV;
 vec3 rgb=texture(print_art,st).rgb;
 vec2 pix=st*vec2(1220.,686.);
 float attenuation=1.-smoothstep(.16,.69,length(fwidth(pix)));
 float line=smoothstep(.01,.2,fract(pix.y));
 ALBEDO=rgb*(.88-.25*(1.-line)*attenuation)+vec3(.028,.031,.044);
}
