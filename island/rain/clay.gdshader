shader_type spatial;
render_mode cull_disabled;
uniform sampler2D slip:source_color,filter_linear_mipmap;
uniform sampler2D relief:hint_normal,filter_linear_mipmap;
uniform sampler2D grain:filter_linear_mipmap;
varying float h;
void vertex(){h=VERTEX.y;}
void fragment(){
 if(!FRONT_FACING){NORMAL=-NORMAL;}
 vec3 c=texture(slip,UV).rgb;
 float glaze=smoothstep(.286,.327,h);
 ALBEDO=vec3(.46,.429,.382)*(.49+.78*dot(c,vec3(.34,.5,.16)))*(.68+.32*smoothstep(.0,.065,h));
 NORMAL_MAP=texture(relief,UV).rgb;
 NORMAL_MAP_DEPTH=.55;
 ROUGHNESS=.51+.33*texture(grain,UV).g-.16*glaze;
}
