shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never;

uniform float density = 1.0;
uniform float snow = 0.0;
uniform vec3 drift;
uniform mat3 billboard;
uniform int roof_count;
uniform vec3 boxes[256];
varying vec2 point;

void vertex() {
	point = UV;
	vec3 span = vec3(40.0,20.0,40.0);
	vec3 offset = mod(INSTANCE_CUSTOM.xyz * span + drift, span) - vec3(20.0,0.0,20.0);
	vec3 center = MODEL_MATRIX[3].xyz + offset;
	bool hidden = center.y < 0.2;
	for (int i = 0; i < roof_count; i++) {
		if (all(greaterThanEqual(center,boxes[2*i])) && all(lessThan(center,boxes[2*i+1]))) {
			hidden = true;
			break;
		}
	}
	vec2 dims = snow > 0.5 ? vec2(0.073) : vec2(0.031,0.55);
	VERTEX = offset + billboard * vec3(VERTEX.xy * (hidden ? vec2(0.0) : dims), 0.0);
}

void fragment() {
	vec2 p = abs(point * 2.0 - 1.0);
	if (snow > 0.5) {
		ALBEDO = vec3(0.92, 0.95, 1.0);
		ALPHA = (1.0 - smoothstep(0.18, 1.0, length(p))) * 0.9;
	} else {
		ALBEDO = vec3(0.73, 0.80, 0.87);
		ALPHA = (1.0 - p.y) * (1.0 - p.x) * 0.55;
	}
	ALPHA *= density;
}
