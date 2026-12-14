shader_type spatial;
render_mode cull_disabled;
uniform vec4 tint : source_color;
void fragment() {
	float a = UV.x * 16.0;
	float r = cos(UV.y * 1.570796);
	float sector = floor(a + 0.5 * step(r,0.62));
	float angle = sector * 0.392699;
	float facet = step(abs(fract(a)-0.5), abs(r-0.62)*1.3);
	vec3 offset = vec3(cos(angle),sin(angle),0.0);
	float glint = 0.5+0.5*sin(4.0*angle+4.5*dot(VIEW,offset)+facet*2.7+step(r,0.62)*3.9);
	float shade = mix(0.12,0.87,glint);
	ALBEDO = mix(tint.rgb*shade, vec3(0.92), pow(glint,12.0)*0.72);
	METALLIC = 0.16;
	ROUGHNESS = 0.12;
	SPECULAR = 0.8;
}
