shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, depth_test_disabled, fog_disabled;

uniform sampler2D frame_color : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D frame_depth : hint_depth_texture, repeat_disable, filter_nearest;

uniform float occlusion_radius = 0.22;
uniform float occlusion_strength = 0.55;
uniform vec2 occlusion_view_height_range = vec2(0.0);
const int SAMPLE_COUNT = 16;
uniform vec4 haze_color = vec4(0.52, 0.55, 0.58, 1.0);
uniform float haze_density = 0.004;
uniform float haze_start = 7.0;
uniform float daylight_contrast = 0.0;

vec3 view_position(vec2 uv, float depth, mat4 inv_projection) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(uv, depth) * 2.0 - 1.0;
#else
	vec3 ndc = vec3(uv * 2.0 - 1.0, depth);
#endif
	vec4 p = inv_projection * vec4(ndc, 1.0);
	return p.xyz / p.w;
}

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	float depth = texture(frame_depth, uv).r;
	vec3 color = texture(frame_color, uv).rgb;
	vec3 p = view_position(uv, depth, INV_PROJECTION_MATRIX);
	vec3 face = cross(dFdx(p), dFdy(p));
	vec3 normal = face / max(length(face), 1e-10);
	if (dot(normal, -p) < 0.0) {
		normal = -normal;
	}

	float distance_from_camera = -p.z;
	float occlusion_fade = 1.0;
	if (occlusion_view_height_range.y > occlusion_view_height_range.x) {
		float projection_depth = PROJECTION_MATRIX[3][3] > 0.5 ? 1.0 : distance_from_camera;
		float view_height = 2.0 * projection_depth / abs(PROJECTION_MATRIX[1][1]);
		occlusion_fade = smoothstep(occlusion_view_height_range.x, occlusion_view_height_range.y, view_height);
	}
	if (depth > 0.0001 && distance_from_camera < 34.0 && occlusion_fade > 0.0) {
		float jitter = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		vec2 radius = min(vec2(0.12), occlusion_radius *
			vec2(PROJECTION_MATRIX[0][0], PROJECTION_MATRIX[1][1]) / max(2.0 * distance_from_camera, 0.1));
		float occlusion = 0.0;
		for (int i = 0; i < SAMPLE_COUNT; i++) {
			float angle = float(i) * 2.39996323 + 6.2831853 * jitter;
			float ring = sqrt((float(i) + 0.5) / float(SAMPLE_COUNT));
			vec2 sample_uv = clamp(uv + ring * radius * vec2(cos(angle), sin(angle)), vec2(0.001), vec2(0.999));
			float sample_depth = texture(frame_depth, sample_uv).r;
			vec3 delta = view_position(sample_uv, sample_depth, INV_PROJECTION_MATRIX) - p;
			float sample_distance = length(delta);
			float horizon = max(0.0, dot(delta, normal) / max(sample_distance, 0.001) - 0.16);
			occlusion += horizon * (1.0 - smoothstep(0.015, occlusion_radius, sample_distance));
		}
		color *= 1.0 - min(occlusion * occlusion_strength * 0.25, 0.35) * occlusion_fade;
	}
	if (depth > 0.0001) {
		float haze = 1.0 - exp(-haze_density * max(distance_from_camera - haze_start, 0.0));
		color = mix(color, haze_color.rgb, haze);
	}
	if (daylight_contrast > 0.0 && depth > 0.0001) {
		// Shape display luminance while preserving the material's hue.
		vec3 display_color = clamp(color, vec3(0.0), vec3(1.0));
		if (!OUTPUT_IS_SRGB) {
			display_color = pow(display_color, vec3(1.0 / 2.2));
		}
		float luma = dot(display_color, vec3(0.2126, 0.7152, 0.0722));
		float curved = luma * luma * (3.0 - 2.0 * luma);
		float gain = mix(1.0, curved / max(luma, 0.001), daylight_contrast);
		color *= OUTPUT_IS_SRGB ? gain : pow(gain, 2.2);
	}
	ALBEDO = color;
	ALPHA = 1.0;
}
