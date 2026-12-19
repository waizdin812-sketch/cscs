shader_type spatial;
render_mode cull_disabled;
uniform sampler2D pattern:source_color,filter_linear_mipmap;
uniform sampler2D linen:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D nap:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D rough:filter_linear_mipmap,repeat_enable;
void fragment(){
 if(!FRONT_FACING){NORMAL=-NORMAL;}
 // Keep the scan's unfolded pattern at the selvage and around the draped corners.
 vec2 weave=UV*17.0;
 vec3 plaid=texture(pattern,UV).rgb;
 float thread=texture(linen,weave).b;
 ALBEDO=mix(vec3(.35,.32,.27),plaid,.52)*(.74+.29*thread);
 NORMAL_MAP=texture(nap,weave).rgb;
 NORMAL_MAP_DEPTH=.24;
 ROUGHNESS=.72+.24*texture(rough,weave).r;
 SPECULAR=.16;
}
