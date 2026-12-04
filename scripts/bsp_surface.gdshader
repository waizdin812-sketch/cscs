shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D diffuse_map : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool use_surface_map = false;
uniform sampler2D surface_map : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D light_map : repeat_disable, filter_linear;
uniform vec3 bounce_color : source_color = vec3(0.839216, 0.807843, 0.768627);

float height_at(vec2 uv) {
	return dot(texture(diffuse_map, uv).rgb, vec3(0.2126, 0.7152, 0.0722));
}

void fragment() {
	vec4 surface = texture(diffuse_map, UV);
	if (surface.a < 0.5) {
		discard;
	}
	vec3 baked = min(2.0 * texture(light_map, UV2).rgb, vec3(1.0));
	ALBEDO = surface.rgb * mix(vec3(0.55), vec3(1.0), baked);
	EMISSION = surface.rgb * baked * bounce_color * 0.045;
	ROUGHNESS = 0.82;
	SPECULAR = 0.24;

	if (use_surface_map) {
		// RG encodes tangent-space normal XY. B stores linear roughness.
		vec3 detail = texture(surface_map, UV).rgb;
		NORMAL_MAP = vec3(detail.rg, 1.0);
		ROUGHNESS = detail.b;
	} else {
		vec2 pixel = 1.0 / vec2(textureSize(diffuse_map, 0));
		vec2 slope = vec2(
			height_at(UV + vec2(pixel.x, 0.0)) - height_at(UV - vec2(pixel.x, 0.0)),
			height_at(UV + vec2(0.0, pixel.y)) - height_at(UV - vec2(0.0, pixel.y))
		);
		NORMAL_MAP = normalize(vec3(-slope * 1.55, 1.0)) * 0.5 + 0.5;
	}
}
