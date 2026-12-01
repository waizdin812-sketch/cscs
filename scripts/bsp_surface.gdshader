shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D diffuse_map : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D light_map : repeat_disable, filter_linear;

void fragment() {
	vec4 surface = texture(diffuse_map, UV);
	if (surface.a < 0.5) {
		discard;
	}
	ALBEDO = surface.rgb * min(2.0 * texture(light_map, UV2).rgb, vec3(1.0));
}
