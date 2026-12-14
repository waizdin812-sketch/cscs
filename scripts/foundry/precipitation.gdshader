shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never;

uniform float density = 1.0;
uniform float snow = 0.0;
varying vec2 point;

void vertex() {
	point = UV;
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
