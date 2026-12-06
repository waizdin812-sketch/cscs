shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_map : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D normal_tile : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D snow_map : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D snow_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D light_map : repeat_disable, filter_linear;
uniform vec4 tint : source_color = vec4(1.0);
uniform float tile_m = 2.4;
uniform float snow_amount = 0.0;
uniform float detail_strength = 0.34;
uniform float emissive = 0.0;

varying vec3 map_position;
varying vec3 map_normal;

void vertex() {
	map_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	map_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

float hash(vec2 p) {
	vec3 v = fract(vec3(p.xyx) * 0.1031);
	v += dot(v, v.yzx + 33.33);
	return fract((v.x + v.y) * v.z);
}

float variation(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1, 0)), f.x),
		mix(hash(cell + vec2(0, 1)), hash(cell + vec2(1)), f.x), f.y);
}

// Derive the surface frame from the projected UV to handle walls and sloped BSP faces.
mat3 surface_frame(vec3 n, vec3 px, vec3 py, vec2 ux, vec2 uy) {
	vec3 t = cross(py, n) * ux.x + cross(n, px) * uy.x;
	vec3 b = cross(py, n) * ux.y + cross(n, px) * uy.y;
	float scale = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-10));
	return mat3(t * scale, b * scale, n);
}

void fragment() {
	vec3 axis = abs(map_normal);
	vec2 uv = (axis.y > max(axis.x, axis.z) ? map_position.xz :
		(axis.x > axis.z ? map_position.zy : map_position.xy)) / tile_m;
	vec2 snow_uv = map_position.xz * 0.46;
	vec3 px = dFdx(VERTEX);
	vec3 py = dFdy(VERTEX);
	vec3 n = NORMAL;
	vec3 baked = min(2.0 * texture(light_map, UV2).rgb, vec3(1.0));
	vec3 color = texture(albedo_map, uv).rgb * tint.rgb;
	color *= mix(0.79, 1.12, variation(uv * 0.65));
	vec3 detail = texture(normal_tile, uv).rgb * 2.0 - 1.0;
	detail.xy *= detail_strength;
	vec3 material_n = normalize(surface_frame(n, px, py, dFdx(uv), dFdy(uv)) * detail);

	float drift = 0.68 * variation(map_position.xz * 0.18)
		+ 0.32 * variation(map_position.xz * 0.54 + vec2(18.0, 6.0));
	float crust = smoothstep(0.34, 0.70, drift);
	float exposed = smoothstep(0.41, 0.88, dot(baked, vec3(0.2126, 0.7152, 0.0722)));
	float snow = snow_amount * smoothstep(0.33, 0.68, drift) * exposed
		* smoothstep(0.58, 0.96, map_normal.y);
	vec3 powder = mix(vec3(0.69, 0.74, 0.80), texture(snow_map, snow_uv).rgb,
		mix(0.22, 0.79, crust));
	vec3 snow_detail = texture(snow_normal, snow_uv).rgb * 2.0 - 1.0;
	snow_detail.xy *= mix(0.10, 0.68, crust);
	vec3 snow_n = normalize(surface_frame(n, px, py, dFdx(snow_uv), dFdy(snow_uv)) * snow_detail);
	NORMAL = normalize(mix(material_n, snow_n, snow));
	color = mix(color, powder, snow);
	ALBEDO = color * mix(vec3(0.53), vec3(1.0), baked);
	EMISSION = color * baked * (0.042 + emissive);
	ROUGHNESS = mix(0.83, 0.97, snow);
	SPECULAR = 0.22;
}
