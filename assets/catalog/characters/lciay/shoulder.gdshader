shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float display_gamma = 0.76;
uniform float shaded_brightness = 0.78;
uniform float sun_weight = 0.64;
global uniform float survival_daylight;
uniform bool studio_preview = false;
varying vec3 compensated_color;
varying float shoulder_crease;

void vertex() {
	shoulder_crease = UV2.x;
}

void fragment() {
	vec3 color = texture(color_map, UV, studio_preview ? -0.5 : 0.0).rgb;
	float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
	color += vec3(max(0.0, 0.44 - luminance) * shoulder_crease * 0.88);
	compensated_color = pow(color, vec3(1.0 / display_gamma));
	ALBEDO = vec3(1.0);
	EMISSION = (studio_preview ? 1.0 : survival_daylight) * compensated_color * pow(shaded_brightness, 1.0 / display_gamma);
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float floor_light = pow(shaded_brightness, 1.0 / display_gamma);
		DIFFUSE_LIGHT += (studio_preview ? 1.0 : survival_daylight) * compensated_color * (1.0 - floor_light) * (ATTENUATION * sun_weight / PI);
	} else {
		DIFFUSE_LIGHT += compensated_color * LIGHT_COLOR * ATTENUATION * max(dot(NORMAL,LIGHT),0.0) / PI;
	}
}
