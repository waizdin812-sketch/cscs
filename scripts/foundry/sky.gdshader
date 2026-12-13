shader_type sky;

uniform vec4 zenith : source_color = vec4(0.29, 0.50, 0.73, 1.0);
uniform vec4 horizon : source_color = vec4(0.68, 0.75, 0.78, 1.0);
uniform vec4 clouds : source_color = vec4(0.86, 0.87, 0.85, 1.0);
uniform float drift = 0.0;
uniform float cover = 0.43;
uniform float sunshine = 1.0;

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(117.1, 63.7)),
		dot(i + vec2(1, 0), vec2(117.1, 63.7)),
		dot(i + vec2(0, 1), vec2(117.1, 63.7)),
		dot(i + 1.0, vec2(117.1, 63.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void sky() {
	vec3 ray = EYEDIR;
	float altitude = max(ray.y, 0.0);
	vec3 color = mix(horizon.rgb, zenith.rgb, pow(altitude, 0.5));
	if (!AT_CUBEMAP_PASS) {
		vec2 uv = (ray.xz / (altitude + 0.19)) * vec2(2.3, 1.85);
		uv.x += TIME * drift;
		uv += vec2(noise(uv * 1.7), noise(uv * 1.55 + 7.2)) * 0.58;
		float f = noise(uv) * 0.46 + noise(uv * 2.11 + 11.0) * 0.26
			+ noise(uv * 4.22) * 0.15 + noise(uv * 8.3) * 0.08 + noise(uv*16.5)*0.05;
		float mask = smoothstep(0.93 - cover, 1.10 - cover, f) * smoothstep(0.0, 0.21, ray.y);
		vec3 cloud_color = clouds.rgb * mix(0.70, 1.08, smoothstep(0.43, 0.73, f));
		color = mix(color, cloud_color, mask);
	}
	if (LIGHT0_ENABLED) {
		float facing = max(0.0, dot(ray, LIGHT0_DIRECTION));
		color += vec3(1.0, 0.82, 0.61) * pow(facing, 16.0) * sunshine * 0.14;
	}
	COLOR = color;
}
