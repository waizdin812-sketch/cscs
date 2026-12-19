shader_type spatial;
render_mode cull_disabled;
uniform sampler2D grain : source_color,filter_linear_mipmap,repeat_enable;
varying vec3 tint;
void vertex(){
 tint=pow(max(COLOR.rgb,vec3(0.)),vec3(.455));
}
void fragment(){
 vec4 leaf=texture(grain,UV);
 ALPHA=leaf.a;
 ALPHA_SCISSOR_THRESHOLD=.38;
 vec3 c=tint*leaf.rgb;
 ALBEDO=mix(c,vec3(dot(c,vec3(.24,.66,.10))),.21)*.87;
 if(!FRONT_FACING)NORMAL=-NORMAL;
 BACKLIGHT=ALBEDO*.26;
 ROUGHNESS=.92;
 SPECULAR=.16;
}
