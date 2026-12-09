shader_type spatial;
render_mode cull_back;

uniform sampler2D skin_color : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D skin_detail : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D skin_properties : filter_linear_mipmap_anisotropic;

uniform bool use_vertex_color = false;
uniform bool use_roughness_uv2 = false;
uniform float detail_depth = 0.84;

void fragment() {
	ALBEDO = texture(skin_color, UV).rgb * (use_vertex_color ? COLOR.rgb : vec3(1.0));
	NORMAL_MAP = texture(skin_detail, use_roughness_uv2 ? UV2 : UV).rgb;
	NORMAL_MAP_DEPTH = detail_depth;
	ROUGHNESS = clamp(texture(skin_properties, use_roughness_uv2 ? UV2 : UV).g, .43, .86);
	METALLIC = 0.0;
}

void light() {
	float nl = dot(NORMAL, LIGHT);
	float light_side = max(nl, 0.0);
	// A short diffuse roll-off models the transition into the skin terminator.
	// There is no camera-facing outline or emission in the diffuse term.
	vec3 spread = vec3(.215, .175, .15);
	vec3 wrapped = .5 * (sqrt(vec3(nl * nl) + spread * spread) + nl);
	wrapped /= .5 * (sqrt(vec3(1.0) + spread * spread) + vec3(1.0));
	DIFFUSE_LIGHT += wrapped * (LIGHT_COLOR * ATTENUATION / PI);

	float nv = max(dot(NORMAL, VIEW), 0.002);
	vec3 halfway = normalize(VIEW + LIGHT);
	float nh = max(dot(NORMAL, halfway), 0.0);
	float vh = max(dot(VIEW, halfway), 0.0);
	float a = max(ROUGHNESS * ROUGHNESS, .18);
	float square = a * a;
	float d = nh * nh * (square - 1.0) + 1.0;
	float distribution = square / max(PI * d * d, .001);
	float coverage = 0.5 / max(
		light_side * sqrt(nv * nv * (1.0 - square) + square) +
		nv * sqrt(light_side * light_side * (1.0 - square) + square), .001);
	float fresnel = .033 + .967 * pow(1.0 - vh, 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * (ATTENUATION * light_side * distribution * coverage * fresnel * SPECULAR_AMOUNT);
}
