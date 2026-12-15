shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;

uniform float density = 1.;
uniform float snow = 0.0;
uniform float wet = 0.0;
uniform bool road_surface = false;
varying vec3 world_position;
varying float top_facing;

float noise(vec2 point) {
	vec2 i = floor(point);
	vec2 f = smoothstep(vec2(0.0), vec2(1.0), fract(point));
	vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i+vec2(1,0), vec2(127.1,311.7)),
		dot(i+vec2(0,1), vec2(127.1,311.7)), dot(i+1.0, vec2(127.1,311.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	top_facing = (MODEL_NORMAL_MATRIX * NORMAL).y;
}

void fragment() {
	if (top_facing < 0.70) { discard; }
	vec2 p = world_position.xz;
	float drift = noise(p * 0.21) * 0.70 + noise(p * 1.23) * 0.30;
	float grain = noise(p * 55.0);
	float clearing = 0.0;
	if (road_surface) {
		if (world_position.y > 0.27 && abs(p.x-196.0) < 5.65) {
			float lane_center = abs(p.x-196.0)-2.58;
			float ruts = 1.0-smoothstep(0.13,0.49,abs(abs(lane_center)-0.77));
			clearing = max(ruts, (1.0-smoothstep(3.75, 5.24, abs(p.x-196.0)))*0.81);
		} else {
			vec2 grid = abs(mod(p, vec2(56.0))-vec2(28.0));
			float lane = min(grid.x, grid.y);
			clearing = (1.0-smoothstep(2.3,5.3,lane)) * 0.82;
		}
	}
	if (snow > 0.0 && wet < 0.5) {
		ALBEDO = mix(vec3(0.63, 0.69, 0.73), vec3(0.89, 0.91, 0.93), 0.48 + 0.38 * grain);
		ROUGHNESS = 0.88;
		ALPHA = mix(0.21, 0.94, smoothstep(0.19, 0.53, drift)) * (1.0-clearing * (0.80 + 0.19 * grain));
	} else {
		float pooling = smoothstep(0.40, 0.70, drift);
		ALBEDO = vec3(0.09, 0.12, 0.14) + vec3(0.11, 0.14, 0.16) * pooling;
		ROUGHNESS = mix(0.47, 0.16, pooling);
		SPECULAR = 0.74;
		float ring = sin((length(fract(p * 2.8) - 0.5) * 42.0) - TIME * 9.0);
		NORMAL_MAP = vec3(vec2(0.5 + 0.045 * ring * pooling), 1.0);
		ALPHA = wet * (0.22 + 0.24 * pooling);
	}
	ALPHA *= density;
}
