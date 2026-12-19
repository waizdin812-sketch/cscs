shader_type spatial;
uniform sampler2D fabric:source_color,repeat_enable,filter_linear_mipmap;
uniform sampler2D weave:hint_normal,repeat_enable,filter_linear_mipmap;
void fragment(){
 float h=texture(fabric,UV*6.).g;
 ALBEDO=mix(vec3(.205,.246,.23),vec3(.47,.48,.43),h);
 NORMAL_MAP=texture(weave,UV*6.).rgb;
 NORMAL_MAP_DEPTH=.12;
 ROUGHNESS=.78;
 SPECULAR=.19;
}
