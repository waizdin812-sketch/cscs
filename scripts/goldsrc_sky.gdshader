shader_type sky;
uniform sampler2D rt : source_color, repeat_disable, filter_linear;
uniform sampler2D lf : source_color, repeat_disable, filter_linear;
uniform sampler2D bk : source_color, repeat_disable, filter_linear;
uniform sampler2D ft : source_color, repeat_disable, filter_linear;
uniform sampler2D up : source_color, repeat_disable, filter_linear;
uniform sampler2D dn : source_color, repeat_disable, filter_linear;

void sky() {
	vec3 d = EYEDIR;
	vec3 a = abs(d);
	if (a.x >= a.y && a.x >= a.z) {
		vec2 uv = vec2(sign(d.x)*d.z, -d.y) / a.x * 0.5 + 0.5;
		COLOR = d.x > 0.0 ? texture(rt, uv).rgb : texture(lf, uv).rgb;
	} else if (a.z >= a.y) {
		vec2 uv = vec2(-sign(d.z)*d.x, -d.y) / a.z * 0.5 + 0.5;
		COLOR = d.z < 0.0 ? texture(bk, uv).rgb : texture(ft, uv).rgb;
	} else {
		vec2 uv = vec2(d.z, sign(d.y)*d.x) / a.y * 0.5 + 0.5;
		COLOR = d.y > 0.0 ? texture(up, uv).rgb : texture(dn, uv).rgb;
	}
}
